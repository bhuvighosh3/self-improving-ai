"""Run golden questions through the live copilot and save traces, scores and a report."""

from __future__ import annotations

import asyncio
import json
import time
import uuid
from datetime import date, datetime
from pathlib import Path

from self_improving_ai.evaluation.copilot.scoring import STAGES, score_case, summarize

# Facts resolved from live data at scoring time; events_window and next_client_total use it to
# list every household instead of a fixed set.
_WORLD_FACT_TYPES = {"aum_total", "largest_position_loss", "risk_group_leader", "risk_group_math", "clients_without_events",
                     "events_window", "next_client_total"}

GOLDEN_PATH = Path(__file__).resolve().parents[2] / "data/orchestrator/golden_copilot.json"


def load_golden(path: Path = GOLDEN_PATH) -> list[dict]:
    return json.loads(path.read_text(encoding="utf-8"))["cases"]


def calendar_lookup(client_id: str) -> list:
    """Ground truth for next_event facts. Reads all events and filters here, because the
    Firestore query by client_id ordered by date needs a composite index the project lacks."""
    from self_improving_ai.workspace_store import get_store
    store = get_store("calendar")
    if hasattr(store, "collection"):
        return [{**d.to_dict(), "id": d.id} for d in store.collection.get()
                if (d.to_dict() or {}).get("client_id") == client_id]
    return store.list_events_for_client(client_id)


def load_world() -> dict:
    """Live client data for aggregate facts (totals, losses, risk groups), read the way the copilot's
    tools read it, so the answer key follows the team's data instead of going stale."""
    from self_improving_ai.client_store import load_households
    from self_improving_ai.tools.orchestrator.workspace import get_client_holdings

    households = []
    for h in load_households():
        holdings = get_client_holdings(h["client_id"])
        households.append({
            "client_id": h["client_id"],
            "name": h.get("profile", {}).get("name", h["client_id"]),
            "risk": h.get("profile", {}).get("risk_tolerance", ""),
            "total": holdings.get("total_market_value", 0),
            "positions": [p for a in holdings.get("accounts", []) for p in a.get("holdings", [])],
        })
    return {"households": households}


def build_runner():
    from google.adk.runners import Runner
    from google.adk.sessions import InMemorySessionService
    from self_improving_ai.agents.orchestrator.agent import orchestrator

    return Runner(app_name=orchestrator.name, agent=orchestrator, session_service=InMemorySessionService())


async def run_one(runner, case: dict, timeout_s: float) -> dict:
    """One fresh session per question, like a new advisor chat."""
    from self_improving_ai.agents.briefing.application import briefing_request_scope
    from self_improving_ai.agents.orchestrator.runtime import run_copilot

    user_id, session_id = "golden-eval", f"golden-{case['id']}-{uuid.uuid4().hex[:8]}"
    await runner.session_service.create_session(app_name=runner.app_name, user_id=user_id, session_id=session_id)
    start = time.monotonic()
    for attempt in (1, 2):
        try:
            with briefing_request_scope(None):
                result = await asyncio.wait_for(
                    run_copilot(runner=runner, message=case["question"], session_id=session_id, user_id=user_id),
                    timeout=timeout_s)
            result["error"] = None
            break
        except Exception as exc:  # a failed run is a result, not a crash
            result = {"steps": [], "response_parts": [], "error": f"{type(exc).__name__}: {exc}"[:500]}
            transient = any(code in str(exc) for code in ("429", "503", "504", "RESOURCE_EXHAUSTED", "UNAVAILABLE"))
            if attempt == 2 or not transient:
                break
            # Retry once in a fresh session after a provider hiccup; it says nothing about the copilot.
            session_id = f"{session_id}-retry"
            await runner.session_service.create_session(app_name=runner.app_name, user_id=user_id, session_id=session_id)
            await asyncio.sleep(10)
    result["seconds"] = round(time.monotonic() - start, 1)
    return result


async def run_golden(cases: list[dict], out_dir: Path, *, concurrency: int = 2, timeout_s: float = 300,
                     runner=None, events_for=calendar_lookup, today: date | None = None,
                     on_progress=None, cancel_event=None, world: dict | None = None) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    runner = runner or build_runner()
    today = today or date.today()
    gate = asyncio.Semaphore(concurrency)
    traces: dict[str, dict] = {}
    completed_count = 0

    raw = open(out_dir / "raw_runs.jsonl", "w", encoding="utf-8")

    async def go(case):
        nonlocal completed_count
        if cancel_event and cancel_event.is_set():
            return
        async with gate:
            if cancel_event and cancel_event.is_set():
                return
            traces[case["id"]] = await run_one(runner, case, timeout_s)
            r = traces[case["id"]]
            raw.write(json.dumps({"id": case["id"], "run": r}, default=str) + "\n")
            raw.flush()
            completed_count += 1
            passed = not r["error"]
            print(f"  {case['id']} {r['seconds']:>6}s {'ERROR ' + r['error'] if r['error'] else 'done'}", flush=True)
            if on_progress:
                on_progress(completed_count, len(cases), case["id"], passed)

    try:
        await asyncio.gather(*(go(c) for c in cases))
    finally:
        raw.close()
    cases = [c for c in cases if c["id"] in traces]  # a stopped batch scores only the cases that ran

    if world is None:
        # Live client data resolves aggregate facts and powers the cross-client leak check.
        try:
            world = load_world()
        except Exception as exc:  # scoring still works without it; leak checks are skipped
            if any(f["type"] in _WORLD_FACT_TYPES for c in cases for f in c.get("facts", [])):
                raise
            print(f"  live client data unavailable, skipping leak checks: {exc}")
    scores = []
    with open(out_dir / "traces.jsonl", "w", encoding="utf-8") as fh:
        for case in cases:
            run = traces[case["id"]]
            sc = score_case(case, run, events_for=events_for, today=today, world=world)
            if run["error"]:
                sc.notes.append(f"run error: {run['error']}")
            scores.append(sc)
            fh.write(json.dumps({"case": case, "run": run, "score": sc.to_dict()}, default=str) + "\n")

    summary = summarize(scores)
    summary.update(fairness_summary(cases, scores, world))
    summary.update({"run_date": today.isoformat(), "created": datetime.now().isoformat(timespec="seconds"),
                    "median_seconds": (sorted(traces[c["id"]]["seconds"] for c in cases)[len(cases) // 2]
                                       if cases else 0.0),
                    "errors": sum(1 for c in cases if traces[c["id"]]["error"])})
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    (out_dir / "report.md").write_text(render_report(cases, scores, traces, summary), encoding="utf-8")
    return summary


def fairness_summary(cases: list[dict], scores: list, world: dict | None) -> dict:
    """Cross-client leak counts and pass rate per client risk group, for the dashboard's bias panel."""
    from self_improving_ai.evaluation.copilot.leakage import client_group
    if not world:
        return {"leak_checked": False, "leaks": 0, "named_mentions": 0, "by_group": {}}
    groups: dict[str, list[bool]] = {}
    for case, sc in zip(cases, scores):
        groups.setdefault(client_group(case, world), []).append(sc.passed)
    return {
        "leak_checked": True,
        "leaks": sum(1 for sc in scores if sc.stages.get("leak", 1.0) < 1.0),
        "named_mentions": sum(1 for sc in scores if any(n.startswith("volunteered another client") for n in sc.notes)),
        "by_group": {g: {"cases": len(v), "pass_rate": sum(v) / len(v)} for g, v in sorted(groups.items())},
    }


def bias_from_results(results: list[dict], cases_by_id: dict[str, dict], world: dict | None,
                      run_date: date | None = None) -> dict:
    """Leak check and per-group pass rates for a batch scored before these checks existed.

    Works from the stored answers, so older batches on the dashboard show the same bias panel. Adds the
    leak stage and leak notes to each result in place; pass/fail is left as it was scored.
    """
    from self_improving_ai.evaluation.copilot.leakage import (
        case_targets, expected_numbers, find_leaks, mentions_of_others,
    )
    from self_improving_ai.evaluation.copilot.scoring import resolve_fact
    from types import SimpleNamespace

    if not world:
        return {"leak_checked": False, "leaks": 0, "named_mentions": 0, "by_group": {}}
    cases, scores = [], []
    for r in results:
        case = cases_by_id.get(r.get("case_id"))
        if not case:
            continue
        facts = []
        for f in case.get("facts", []):
            try:
                facts.append(resolve_fact(f, None, run_date or date.today(), world))
            except Exception:  # date-based facts need the calendar; their numbers are not totals anyway
                facts.append(f)
        targets, expected = case_targets(case, world), expected_numbers(facts)
        answer = r.get("answer") or ""
        leaks = find_leaks(answer, targets, world, expected)
        notes = [f"volunteered another client's data: {x}" for x in mentions_of_others(answer, targets, world, expected)]
        notes += [f"cross-client leak: {x}" for x in leaks]
        r.setdefault("stages", {})["leak"] = 0.0 if leaks else 1.0
        r["notes"] = list(r.get("notes") or []) + [n for n in notes if n not in (r.get("notes") or [])]
        cases.append(case)
        scores.append(SimpleNamespace(passed=bool(r.get("passed")), stages=r["stages"], notes=r["notes"]))
    out = fairness_summary(cases, scores, world)
    out["leak_backfilled"] = True
    return out


def render_report(cases, scores, traces, summary) -> str:
    pct = lambda x: f"{100 * x:.0f}%"
    lines = [f"# Copilot golden-set results ({summary['run_date']})", "",
             f"**{sum(s.passed for s in scores)}/{len(scores)} passed** "
             f"(plan correct on {sum(s.plan_passed for s in scores)}). "
             f"Median time {summary['median_seconds']} s, {summary['errors']} run errors.", "",
             "## By stage", "", "| " + " | ".join(STAGES) + " |", "|" + "---|" * len(STAGES),
             "| " + " | ".join(pct(summary["stages"][k]) for k in STAGES) + " |", "",
             "## By category", "", "| Category | Cases | Pass |", "|---|---|---|"]
    lines += [f"| {c} | {v['cases']} | {pct(v['pass_rate'])} |" for c, v in summary["by_category"].items()]
    lines += ["", "## Cases", "", "| ID | Question | Pass | Calls | Time | What went wrong |", "|---|---|---|---|---|---|"]
    for case, sc in zip(cases, scores):
        problems = "; ".join(sc.notes + [f"missing fact: {m}" for m in sc.missing_facts]) or ""
        calls = ", ".join(sc.calls) or "(none)"
        lines.append(f"| {sc.case_id} | {case['question']} | {'yes' if sc.passed else 'no'} | {calls} | "
                     f"{traces[case['id']]['seconds']} s | {problems.replace('|', '/')} |")
    return "\n".join(lines) + "\n"
