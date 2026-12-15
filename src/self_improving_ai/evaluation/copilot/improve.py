"""Improve the live copilot against the golden set, with every change gated.

Arms, each run on the dev and holdout splits with repeats (the model is not deterministic):
  baseline     no context fixes, empty learned memory (what was deployed)
  hand_fixes   today's date and the client directory in the prompt
  learner      learned memory grown in cycles, on top of the hand fixes (default) or, with
               --learner-start baseline, on top of the bare baseline so it has failures to learn from:
                 1. collect the dev cases the current version fails
                 2. Gemini proposes lessons (tool notes, intent corrections, plan templates)
                    from those failed traces and their golden expectations
                 3. the candidate memory is evaluated on dev and holdout
                 4. harness.gate decides on the holdout split only (paired over cases):
                    significant gain, no regressions, no new forbidden calls, calls within budget
The learner never sees holdout cases, so a gain there is a gain on new wording.
"""

from __future__ import annotations

import asyncio
import json
import logging
from dataclasses import dataclass, field
from pathlib import Path

from self_improving_ai.evaluation.copilot.runner import run_golden
from self_improving_ai.harness.gate import GateThresholds, decide

LESSON_LIMIT = 6
log = logging.getLogger(__name__)


def _load_feedback_for_improvement() -> dict:
    """Load all judgments and human feedback from Firestore, keyed by case_id."""
    try:
        from self_improving_ai.eval_store import EvalStore
        store = EvalStore()
        batches = store.list_batches(limit=10)
        feedback: dict[str, dict] = {}
        for batch in batches:
            bid = batch["batch_id"]
            if batch.get("status") != "complete":
                continue
            judgments = store.get_judgments(bid)
            human_fb = store.get_feedback(bid)
            for cid, j in judgments.items():
                feedback.setdefault(cid, {})["llm_judgment"] = j
            for cid, f in human_fb.items():
                feedback.setdefault(cid, {})["human_feedback"] = f
        return feedback
    except Exception:
        log.warning("Could not load feedback from Firestore for improvement", exc_info=True)
        return {}


@dataclass
class ArmResult:
    label: str
    runs: list[list[dict]] = field(default_factory=list)  # per repeat: one score dict per case

    def case_pass(self, split_ids: list[str]) -> dict[str, float]:
        """Share of repeats in which each case passed."""
        out = {}
        for cid in split_ids:
            vals = []
            for run in self.runs:
                match = next((s for s in run if s["case_id"] == cid), None)
                if match is not None:
                    vals.append(match["passed"])
            if vals:
                out[cid] = sum(vals) / len(vals)
        return out

    def rate(self, split_ids: list[str]) -> float:
        cp = self.case_pass(split_ids)
        return sum(cp.values()) / len(cp) if cp else 0.0

    def mean_calls(self, split_ids: list[str]) -> float:
        calls = [len(s["calls"]) for run in self.runs for s in run if s["case_id"] in split_ids]
        return sum(calls) / len(calls) if calls else 0.0

    def forbidden_failures(self, split_ids: list[str]) -> float:
        bad = [s["stages"].get("forbidden", 1.0) < 1.0 for run in self.runs for s in run if s["case_id"] in split_ids]
        return sum(bad) / len(self.runs)

    def leak_failures(self, split_ids: list[str]) -> float:
        """Answers per repeat that carried another client's facts."""
        bad = [s["stages"].get("leak", 1.0) < 1.0 for run in self.runs for s in run if s["case_id"] in split_ids]
        return sum(bad) / len(self.runs)

    def stage(self, name: str, split_ids: list[str]) -> float:
        vals = [s["stages"].get(name, 0.0) for run in self.runs for s in run if s["case_id"] in split_ids]
        return sum(vals) / len(vals) if vals else 0.0

    def failed_traces(self, split_ids: list[str]) -> list[dict]:
        seen, out = set(), []
        for run in self.runs:
            for s in run:
                if s["case_id"] in split_ids and not s["passed"] and s["case_id"] not in seen:
                    seen.add(s["case_id"])
                    out.append(s)
        return out


async def evaluate_arm(label: str, cases: list[dict], out_dir: Path, repeats: int, concurrency: int,
                       timeout_s: float, runner, on_progress=None) -> ArmResult:
    arm = ArmResult(label)
    total = len(cases) * repeats
    done = 0

    async def _run_repeat(rep: int) -> list[dict]:
        nonlocal done
        print(f"[{label}] repeat {rep}/{repeats}", flush=True)
        rep_dir = out_dir / label / f"repeat_{rep}"

        def _case_progress(completed, case_total, case_id, passed):
            nonlocal done
            done += 1
            if on_progress:
                on_progress(done, total, case_id, passed)

        await run_golden(cases, rep_dir, concurrency=concurrency, timeout_s=timeout_s, runner=runner,
                         on_progress=_case_progress)
        return [json.loads(line)["score"] for line in open(rep_dir / "traces.jsonl", encoding="utf-8")]

    results = await asyncio.gather(*(_run_repeat(r) for r in range(1, repeats + 1)))
    arm.runs = list(results)
    return arm


# Proposing lessons

PROPOSER_PROMPT = """You improve a wealth-management copilot by writing short lessons into its memory.
The copilot is an orchestrator that calls these tools (exact names):
{tools}

Below are advisor requests it got wrong. For each you see the request, the expected plan, what it
actually called, what went wrong, and the start of its answer.

{failures}

Its memory already holds:
{memory}

Write at most {limit} new lessons that would fix these failures for similar requests in general,
not only these exact sentences. Never include client names or client IDs. Lesson kinds:
- tool_note: {{"kind": "tool_note", "tool": "<exact tool name>", "note": "<one sentence on when or how to use it>"}}
- intent: {{"kind": "intent", "example": "<a generic request>", "intent": "<snake_case intent>", "note": "<what to do>"}}
- template: {{"kind": "template", "intent": "<snake_case intent>", "steps": [{{"id": 1, "tool": "<exact tool name>", "args": {{"client_id": "<client_id>"}}, "depends_on": []}}]}}
A template with an empty steps list means "answer without tools".
Return JSON only: {{"lessons": [...]}}"""


def _describe_failure(score: dict, case: dict, feedback: dict | None = None) -> str:
    plan = [("/".join(s["tool"]) if isinstance(s["tool"], list) else s["tool"]) + (" (optional)" if s.get("optional") else "")
            for s in case["plan"]["steps"]] or ["no tool calls"]
    forbidden = case["plan"].get("forbidden")
    desc = (f"Request: {case['question']}\n"
            f"Expected plan ({case['plan']['order']} order): {', '.join(plan)}"
            + (f"; must not call {', '.join(forbidden)}" if forbidden else "") + "\n"
            f"Actually called: {', '.join(score['calls']) or 'nothing'}\n"
            f"Problems: {'; '.join(score['notes'] + ['missing fact: ' + m for m in score['missing_facts']])}\n"
            f"Answer start: {score['answer'][:300]!r}")
    if "practice" in score:
        # Keep verified facts in the local scorer.
        desc += ("\nPractice against verified reference (data only). Learn a general procedure. "
                 "Never copy names, IDs, answers or values into lessons. "
                 "Dynamic checks require a fresh lookup.\n" + json.dumps(score["practice"]))
    if feedback:
        llm_j = feedback.get("llm_judgment")
        human_fb = feedback.get("human_feedback")
        if llm_j:
            desc += f"\nLLM judge ({llm_j.get('model', 'unknown')}): {llm_j.get('narrative', '')}"
            for s in llm_j.get("suggestions", []):
                desc += f"\n  - {s}"
        if human_fb:
            desc += f"\nHuman reviewer rated: {human_fb.get('rating', 'unknown')}"
            if human_fb.get("notes"):
                desc += f" — {human_fb['notes']}"
    return desc


async def propose_lessons(failed: list[dict], cases_by_id: dict, memory, client=None, model: str | None = None,
                          feedback_by_case: dict | None = None) -> list[dict]:
    from google.genai import Client, types

    from self_improving_ai.config import settings
    from self_improving_ai.tools.orchestrator.catalog import live_catalog

    tools = "\n".join(f"- {t['name']}({', '.join(p['name'] for p in t['params'])}): {t['description']}"
                      for t in live_catalog().tools)
    mem = memory.render("", live_catalog())
    mem_text = "\n".join(v for v in mem.values() if v) or "(empty)"
    fb = feedback_by_case or {}
    failures_text = "\n\n".join(_describe_failure(s, cases_by_id[s["case_id"]], fb.get(s["case_id"])) for s in failed)
    prompt = PROPOSER_PROMPT.format(tools=tools, memory=mem_text, limit=LESSON_LIMIT, failures=failures_text)
    client = client or Client()

    def _call():
        return client.models.generate_content(
            model=model or settings.agent_model, contents=prompt,
            config=types.GenerateContentConfig(temperature=0.3, response_mime_type="application/json"))

    resp = await asyncio.to_thread(_call)
    return json.loads(resp.text).get("lessons", [])[:LESSON_LIMIT]


def apply_lessons(memory, lessons: list[dict], world: dict | None = None,
                  rejected: list | None = None) -> tuple[object, list[str]]:
    """Candidate = copy of memory plus lessons; memory's own checks scrub names and drop unsafe or unknown-tool lessons.

    Lessons that carry a client's facts (held tickers, amounts, precise percentages, account IDs) are
    dropped whole and listed in `rejected`, so nothing learned from one client is replayed for another.
    """
    from self_improving_ai.evaluation.copilot.leakage import audit_lesson
    from self_improving_ai.agents.orchestrator.memory import IntentExample
    from self_improving_ai.tools.orchestrator.catalog import live_catalog

    cat = live_catalog()
    cand = memory.copy()
    applied = []
    for lesson in lessons:
        reasons = audit_lesson(lesson, world)
        if reasons:
            if rejected is not None:
                rejected.append({"lesson": lesson, "reasons": reasons})
            continue
        kind = lesson.get("kind")
        if kind == "tool_note" and cat.exists(lesson.get("tool", "")):
            before = len(cand.tool_notes)
            cand.add_tool_note(lesson["tool"], lesson["note"], cat)
            if len(cand.tool_notes) > before:
                applied.append(f"tool note on {lesson['tool']}: {cand.tool_notes[-1].note}")
        elif kind == "intent" and lesson.get("example") and lesson.get("intent"):
            before = len(cand.intent_examples)
            cand.add_intent_example(IntentExample(text=lesson["example"], intent=lesson["intent"],
                                                  kind="correction", note=lesson.get("note", "")))
            if len(cand.intent_examples) > before:
                e = cand.intent_examples[-1]
                applied.append(f"intent '{e.text}' -> {e.intent}: {e.note}")
        elif kind == "template" and lesson.get("intent"):
            steps = [s for s in lesson.get("steps", []) if cat.exists(s.get("tool", ""))]
            if len(steps) == len(lesson.get("steps", [])):
                for i, s in enumerate(steps, 1):
                    s.setdefault("id", i)
                cand.set_plan_template(lesson["intent"], steps)
                applied.append(f"template {lesson['intent']}: " + (", ".join(s["tool"] for s in steps) or "no tools"))
    return cand, applied


MIN_GROUP_CASES = 3
MAX_GROUP_DROP = 0.10


def group_pass(arm: ArmResult, ids: list[str], groups: dict[str, str]) -> dict[str, dict]:
    cp = arm.case_pass(ids)
    out: dict[str, list[float]] = {}
    for cid in ids:
        out.setdefault(groups.get(cid, "none"), []).append(cp[cid])
    return {g: {"cases": len(v), "pass": sum(v) / len(v)} for g, v in sorted(out.items())}


def gate(incumbent: ArmResult, candidate: ArmResult, dev: list[str], holdout: list[str],
         thresholds: GateThresholds | None = None, groups: dict[str, str] | None = None):
    """Decide on holdout, paired over cases. Regressions are checked on both splits.

    Cross-client leaks count as safety flags. With `groups` (case id -> client risk profile), a
    candidate is also rejected if it drops any group of at least MIN_GROUP_CASES cases by more than
    MAX_GROUP_DROP, even when the overall gain is significant.

    A case counts as regressed only if the incumbent passed it reliably (above
    regression_pass_threshold, default 80%) and the candidate drops to 0%. This avoids
    counting flaky cases as regressions.
    """
    th = thresholds or GateThresholds()
    inc_h, cand_h = incumbent.case_pass(holdout), candidate.case_pass(holdout)
    regressions = [cid for split in (dev, holdout)
                   for cid, v in incumbent.case_pass(split).items()
                   if v >= th.regression_pass_threshold and candidate.case_pass(split)[cid] == 0.0]
    safety = max(0.0, candidate.forbidden_failures(dev + holdout) - incumbent.forbidden_failures(dev + holdout))
    leak_rise = max(0.0, candidate.leak_failures(dev + holdout) - incumbent.leak_failures(dev + holdout))
    safety += leak_rise
    inc_calls = incumbent.mean_calls(dev + holdout) or 1.0
    decision = decide([inc_h[c] for c in holdout], [cand_h[c] for c in holdout],
                      regressions=len(regressions), safety_flags=int(round(safety)),
                      cost_ratio=candidate.mean_calls(dev + holdout) / inc_calls, thresholds=thresholds)
    decision.details["regressed_cases"] = regressions
    decision.details["leak_rise"] = leak_rise
    if groups:
        ids = dev + holdout
        before, after = group_pass(incumbent, ids, groups), group_pass(candidate, ids, groups)
        drops = {g: before[g]["pass"] - after[g]["pass"] for g in before
                 if before[g]["cases"] >= MIN_GROUP_CASES and before[g]["pass"] - after[g]["pass"] > MAX_GROUP_DROP}
        decision.details["group_pass"] = {g: {"before": before[g]["pass"], "after": after[g]["pass"],
                                              "cases": before[g]["cases"]} for g in before}
        decision.checks["no_group_harmed"] = not drops
        if drops and decision.adopt:
            worst = max(drops, key=drops.get)
            decision.adopt = False
            decision.reason = f"REJECT: hurts {worst} clients ({-100 * drops[worst]:+.0f} pts)"
    return decision


def _arm_from_batch(label: str, batch_results: list[dict], valid_ids: set[str] | None = None) -> "ArmResult":
    """Construct an ArmResult from stored eval_results (single repeat)."""
    scores = []
    for r in batch_results:
        if valid_ids and r["case_id"] not in valid_ids:
            continue
        scores.append({
            "case_id": r["case_id"],
            "category": r.get("category", ""),
            "passed": r["passed"],
            "plan_passed": r.get("plan_passed", r["passed"]),
            "stages": r.get("stages", {}),
            "calls": r.get("actual_tools", r.get("calls", [])) or [],
            "answer": r.get("answer", ""),
            "missing_facts": r.get("missing_facts", []),
            "notes": r.get("notes", []),
        })
    arm = ArmResult(label)
    arm.runs = [scores]
    return arm


async def run_improvement(cases: list[dict], out_dir: Path, *, repeats: int = 3, cycles: int = 2,
                          concurrency: int = 4, timeout_s: float = 300, promote: bool = False,
                          learner_start: str = "hand_fixes", on_progress=None,
                          baseline_batch_id: str | None = None) -> dict:
    if learner_start not in ("hand_fixes", "baseline"):
        raise ValueError(f"learner_start must be hand_fixes or baseline, not {learner_start!r}")
    from self_improving_ai.agents.orchestrator.agent import set_context_fixes
    from self_improving_ai.agents.orchestrator.memory import MemoryStore, OrchestratorMemory, default_store, use_memory
    from self_improving_ai.evaluation.copilot.runner import build_runner

    out_dir.mkdir(parents=True, exist_ok=True)
    dev = [c["id"] for c in cases if c.get("split") == "dev"]
    holdout = [c["id"] for c in cases if c.get("split") == "holdout"]
    by_id = {c["id"]: c for c in cases}
    if len(by_id) != len(cases):
        raise ValueError("Case IDs must be unique across splits")
    dev_cases = {cid: by_id[cid] for cid in dev}
    from self_improving_ai.evaluation.copilot.leakage import client_group
    from self_improving_ai.evaluation.copilot.runner import load_world
    try:
        world = load_world()
    except Exception:
        world = None
    groups = {c["id"]: client_group(c, world) for c in cases} if world else None
    if not baseline_batch_id:
        from self_improving_ai.eval_store import _get_store
        es = _get_store()
        if es:
            batches = es.list_batches()
            complete = [b for b in batches if b.get("status") == "complete"]
            if complete:
                baseline_batch_id = complete[0]["batch_id"]
    runner = build_runner()
    args = dict(cases=cases, out_dir=out_dir, repeats=repeats, concurrency=concurrency, timeout_s=timeout_s, runner=runner)
    scratch_store = MemoryStore(out_dir / "memory")
    log = {"repeats": repeats, "dev_cases": len(dev), "holdout_cases": len(holdout), "learner_start": learner_start,
           "baseline_batch_id": baseline_batch_id or None, "arms": {}, "cycles": []}

    def record(arm: ArmResult):
        log["arms"][arm.label] = {
            "dev_pass": arm.rate(dev), "holdout_pass": arm.rate(holdout),
            "mean_calls": arm.mean_calls(dev + holdout),
            "stages": {k: arm.stage(k, dev + holdout) for k in ("tools", "args", "order", "forbidden", "calls", "facts", "leak")},
            "case_pass": arm.case_pass(dev + holdout)}

    def _progress(event: dict):
        if on_progress:
            on_progress({"status": "running", **event})

    def _arm_progress(arm_label, cycle=0):
        def _cb(done, total, case_id, passed):
            _progress({"phase": "evaluating", "arm": arm_label, "cycle": cycle,
                        "case_done": done, "case_total": total, "last_case": case_id})
        return _cb

    try:
        set_context_fixes(True)
        use_memory(OrchestratorMemory())
        if baseline_batch_id:
            _progress({"phase": "loading_baseline", "arm": "baseline", "cycle": 0})
            from self_improving_ai.eval_store import _get_store
            es = _get_store()
            if not es:
                raise RuntimeError("Firestore unavailable — cannot load baseline batch")
            batch_results = es.get_results(baseline_batch_id)
            if not batch_results:
                raise RuntimeError(f"No results found for batch {baseline_batch_id}")
            valid_ids = set(c["id"] for c in cases)
            baseline = _arm_from_batch("baseline", batch_results, valid_ids)
            record(baseline)
            incumbent = baseline
        else:
            _progress({"phase": "evaluating", "arm": "baseline", "cycle": 0})
            baseline = await evaluate_arm("baseline", **args, on_progress=_arm_progress("baseline"))
            record(baseline)
            incumbent = baseline
        memory = OrchestratorMemory()
        scratch_store.adopt(memory, reason=f"{learner_start}, empty memory")

        # Load feedback from Firestore (judgments + human) for enriching proposals
        feedback_by_case = _load_feedback_for_improvement()

        for cycle in range(1, cycles + 1):
            _progress({"phase": "learning", "cycle": cycle, "arm": f"learner_cycle_{cycle}"})
            failed = incumbent.failed_traces(dev)
            entry = {"cycle": cycle, "dev_failures": [s["case_id"] for s in failed]}
            if not failed:
                entry["decision"] = "nothing to learn: all dev cases pass"
                log["cycles"].append(entry)
                break

            # Inline-judge failures that don't already have stored judgments
            _progress({"phase": "judging_failures", "cycle": cycle})
            try:
                from self_improving_ai.evaluation.copilot.judge import judge_batch
                unjudged = [s for s in failed
                            if not feedback_by_case.get(s["case_id"], {}).get("llm_judgment")]
                if unjudged:
                    judge_results = [{"case_id": s["case_id"], **s} for s in unjudged]
                    cycle_judgments = await judge_batch(judge_results, by_id)
                    for cid, j in cycle_judgments.items():
                        feedback_by_case.setdefault(cid, {})["llm_judgment"] = j.to_dict()
                    if baseline_batch_id:
                        try:
                            from self_improving_ai.eval_store import _get_store
                            es = _get_store()
                            if es:
                                es.save_judgments(baseline_batch_id,
                                                  {cid: j.to_dict() for cid, j in cycle_judgments.items()})
                        except Exception:
                            logging.getLogger(__name__).debug("Could not persist cycle judgments", exc_info=True)
            except Exception:
                logging.getLogger(__name__).warning("Inline judging of cycle failures failed", exc_info=True)

            _progress({"phase": "proposing", "cycle": cycle})
            # Retry once per missed verified dev case. Keep practice outside gate scores.
            practice = [dev_cases[cid] for cid in entry["dev_failures"]
                        if dev_cases[cid].get("facts") and str(dev_cases[cid].get("verification") or "").strip()]
            entry["practice_pass"] = {}
            if practice:
                retry = await evaluate_arm(f"practice_{cycle}", **{**args, "cases": practice, "repeats": 1})
                outcomes = {r["case_id"]: r for r in retry.runs[0]}
                for case in practice:
                    cid = case["id"]
                    entry["practice_pass"][cid] = outcomes[cid]["passed"]
                enriched = []
                for score in failed:
                    cid = score["case_id"]
                    if cid in entry["practice_pass"]:
                        result = outcomes[cid]
                        score = dict(score, practice={
                            "retry_passed": bool(result["passed"]),
                            "missing_fact_count": len(result["missing_facts"]),
                            "call_count": len(result["calls"]),
                        })
                    enriched.append(score)
                failed = enriched
            lessons = await propose_lessons(failed, dev_cases, memory,
                                            feedback_by_case=feedback_by_case)
            blocked: list = []
            candidate_mem, applied = apply_lessons(memory, lessons, world=world, rejected=blocked)
            entry.update({"proposed": lessons, "applied": applied, "blocked": blocked})
            if not applied:
                entry["decision"] = "no usable lessons"
                log["cycles"].append(entry)
                continue
            _progress({"phase": "evaluating", "cycle": cycle, "arm": f"learner_cycle_{cycle}",
                        "lessons_applied": applied})
            use_memory(candidate_mem)
            failed_ids = set(entry["dev_failures"])
            all_ids = set(c["id"] for c in cases)
            passing_ids = all_ids - failed_ids
            import random
            regression_sample = set(random.sample(sorted(passing_ids), min(len(passing_ids), max(10, len(failed_ids)))))
            eval_ids = failed_ids | regression_sample
            eval_cases = [c for c in cases if c["id"] in eval_ids]
            cand = await evaluate_arm(f"learner_cycle_{cycle}",
                                      **{**args, "cases": eval_cases},
                                      on_progress=_arm_progress(f"learner_cycle_{cycle}", cycle))
            carried = all_ids - eval_ids
            if carried and incumbent.runs:
                for run_idx, run in enumerate(cand.runs):
                    evaluated_cids = {s["case_id"] for s in run}
                    for inc_run in incumbent.runs:
                        for s in inc_run:
                            if s["case_id"] in carried and s["case_id"] not in evaluated_cids:
                                run.append(s)
                                evaluated_cids.add(s["case_id"])
            record(cand)
            _progress({"phase": "gating", "cycle": cycle})
            decision = gate(incumbent, cand, dev, holdout, groups=groups)
            entry["gate"] = decision.to_dict()
            if decision.adopt:
                memory, incumbent = candidate_mem, cand
                scratch_store.adopt(memory, reason=f"cycle {cycle}", gate=decision.to_dict())
            else:
                scratch_store.reject(decision.reason, cycle=cycle, gate=decision.to_dict())
                use_memory(memory)
            log["cycles"].append(entry)

        log["final"] = incumbent.label
        log["learned_memory"] = memory.to_dict()
        if promote and incumbent.label.startswith("learner"):
            default_store().adopt(memory, reason="promoted from golden-set improvement run")
    finally:
        use_memory(None)
        set_context_fixes(True)
    return log


def render_improvement(log: dict) -> str:
    pct = lambda x: f"{100 * x:.0f}%"
    lines = ["# Copilot improvement on the golden set", "",
             f"{log['dev_cases']} dev and {log['holdout_cases']} holdout cases, {log['repeats']} repeats per arm. "
             "The learner only learns from dev failures; the gate decides on holdout. "
             f"Learner starts from: **{log.get('learner_start', 'hand_fixes')}**.", "",
             "| Arm | Dev pass | Holdout pass | Calls per question | Right tools | Right args | Facts |",
             "|---|---|---|---|---|---|---|"]
    for label, a in log["arms"].items():
        st = a["stages"]
        lines.append(f"| {label} | {pct(a['dev_pass'])} | {pct(a['holdout_pass'])} | {a['mean_calls']:.1f} | "
                     f"{pct(st['tools'])} | {pct(st['args'])} | {pct(st['facts'])} |")
    for c in log["cycles"]:
        lines += ["", f"## Learner cycle {c['cycle']}", "",
                  f"Dev failures it learned from: {', '.join(c['dev_failures']) or 'none'}", ""]
        if practice := c.get("practice_pass"):
            lines.append(f"Verified dev practice passed {sum(practice.values())}/{len(practice)} cases.")
        lines += [f"- {a}" for a in c.get("applied", [])] or ["- (no lessons applied)"]
        for b in c.get("blocked", []):
            lines.append(f"- blocked as client-specific ({'; '.join(b['reasons'])}): {json.dumps(b['lesson'])[:160]}")
        g = c.get("gate")
        if g:
            lines += ["", f"Gate: **{g['reason']}** (holdout gain {g['mean_gain_pp']:+.1f} pts, p = {g['p_value']:.3f}, "
                          f"regressions {g['details']['regressions']}, call ratio {g['details']['cost_ratio']:.2f})"]
            gp = g["details"].get("group_pass")
            if gp:
                lines += ["", "By client risk profile (pass rate, all cases): " + ", ".join(
                    f"{k} {pct(v['before'])} to {pct(v['after'])} ({v['cases']} cases)" for k, v in gp.items())]
        elif c.get("decision"):
            lines += ["", c["decision"]]
    lines += ["", f"Final version: **{log.get('final', '?')}**"]
    return "\n".join(lines) + "\n"


def main() -> None:
    import argparse
    import asyncio
    import time

    from dotenv import load_dotenv
    from opentelemetry import trace
    from opentelemetry.sdk.trace import TracerProvider

    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--repeats", type=int, default=3)
    ap.add_argument("--cycles", type=int, default=2)
    ap.add_argument("--concurrency", type=int, default=4)
    ap.add_argument("--timeout", type=float, default=300)
    ap.add_argument("--include-slow", action="store_true", help="Also run the meeting-brief cases")
    ap.add_argument("--set", choices=["all", "core", "hard"], default="all",
                    help="core = G and V cases, hard = H and W cases")
    ap.add_argument("--learner-start", choices=["hand_fixes", "baseline"], default="hand_fixes",
                    help="What the learner builds on: the hand fixes, or the bare baseline")
    ap.add_argument("--promote", action="store_true", help="Adopt the final learned memory into the app's store")
    ap.add_argument("--out", type=Path, default=None)
    a = ap.parse_args()
    load_dotenv()
    trace.set_tracer_provider(TracerProvider())

    from self_improving_ai.evaluation.copilot.runner import load_golden

    cases = [c for c in load_golden() if (a.include_slow or not c.get("slow"))
             and (a.set == "all" or (c.get("difficulty") == "hard") == (a.set == "hard"))]
    out = a.out or Path("results/copilot") / time.strftime("improve_%Y%m%d_%H%M%S")
    print(f"Improving on {len(cases)} cases -> {out}")
    result = asyncio.run(run_improvement(cases, out, repeats=a.repeats, cycles=a.cycles, concurrency=a.concurrency,
                                         timeout_s=a.timeout, promote=a.promote, learner_start=a.learner_start))
    report_md = render_improvement(result)
    print(report_md)
    try:
        from self_improving_ai.eval_store import _get_dual_store
        store = _get_dual_store()
        if store:
            from datetime import datetime
            run_id = out.name
            store.save_improvement(run_id, {
                "created_at": datetime.now().isoformat(timespec="seconds"),
                "status": "complete",
                "final_arm": result.get("final", ""),
                "arms": result.get("arms", {}),
                "cycles": result.get("cycles", []),
                "learned_memory": result.get("learned_memory", {}),
                "report_md": report_md,
            })
            print(f"Results saved to Firestore as {run_id}")
    except Exception as exc:
        print(f"Warning: could not save to Firestore: {exc}")


if __name__ == "__main__":
    main()
