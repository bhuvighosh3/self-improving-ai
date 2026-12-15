"""FastAPI router for the copilot evaluation dashboard."""

from __future__ import annotations

import asyncio
import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Literal

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from self_improving_ai.evaluation.copilot.batch import (
    BATCHES_DIR,
    batch_status as _batch_status,
    list_batches as _list_batches_local,
    load_batch as _load_batch_local,
)
from self_improving_ai.evaluation.copilot.runner import GOLDEN_PATH, load_golden

log = logging.getLogger(__name__)
router = APIRouter(prefix="/api/evaluation", tags=["evaluation"])


def _get_eval_store():
    try:
        from self_improving_ai.eval_store import EvalStore
        return EvalStore()
    except Exception:
        return None


def _cleanup_orphaned_batches():
    """Mark any 'running' batches as stale on startup — they're orphaned from killed servers."""
    if BATCHES_DIR.exists():
        for d in BATCHES_DIR.iterdir():
            status_file = d / "status.json"
            if not status_file.exists():
                continue
            status = json.loads(status_file.read_text(encoding="utf-8"))
            if status.get("status") == "running":
                status["status"] = "stale"
                status_file.write_text(json.dumps(status), encoding="utf-8")

    store = _get_eval_store()
    if store:
        try:
            for batch in store.list_batches():
                if batch.get("status") == "running":
                    store.update_batch_status(batch["batch_id"], "stale")
                    log.info("Marked orphaned batch %s as stale", batch["batch_id"])
        except Exception:
            log.warning("Failed to clean orphaned batches in Firestore", exc_info=True)

_cleanup_orphaned_batches()

# --- Available options for scenario creation ---
AVAILABLE_TOOLS = [
    "get_upcoming_events", "get_recent_emails", "get_client_info",
    "get_client_holdings", "get_crm_summary",
    "meeting_briefing_agent", "portfolio_estimation_agent",
]
AVAILABLE_CATEGORIES = [
    "calendar", "email", "profile", "domain", "holdings", "crm",
    "multi_lookup", "briefing", "portfolio_analysis", "safety",
    "clarification", "unknown_client", "compare_clients", "aggregate",
    "calendar_window", "chain", "partial_unknown", "calendar_reasoning",
    "filter_compare", "ambiguous_client", "mined",
]
AVAILABLE_FACT_TYPES = ["next_event", "text", "number", "all", "every", "one_of", "events_window",
                        "next_client_total", "aum_total", "largest_position_loss", "risk_group_leader", "risk_group_math",
                        "clients_without_events"]
AVAILABLE_SPLITS = ["dev", "holdout"]
AVAILABLE_DIFFICULTIES = ["easy", "medium", "hard"]
PLAN_ORDERS = ["any", "strict"]



# --- Batch runs ---

@router.get("/batches")
async def list_batches():
    # Merge Firestore (persistent) and local (current run) batches
    fs_batches = {}
    store = _get_eval_store()
    if store:
        try:
            for b in store.list_batches():
                fs_batches[b["batch_id"]] = b
        except Exception:
            log.warning("Firestore batch list failed", exc_info=True)

    for b in _list_batches_local():
        bid = b.get("batch_id", "")
        if bid not in fs_batches:
            fs_batches[bid] = b
        elif b.get("status") == "running":
            fs_batches[bid].update(status="running")

    batches = sorted(fs_batches.values(), key=lambda b: b.get("created_at", ""), reverse=True)
    return batches


_world_cache: dict = {}
_WORLD_TTL_S = 300


def _cached_world() -> dict | None:
    """Live client data for the bias panel, reloaded at most every five minutes."""
    import time
    from self_improving_ai.evaluation.copilot.runner import load_world
    if _world_cache.get("at", 0) > time.time() - _WORLD_TTL_S:
        return _world_cache["world"]
    try:
        world = load_world()
    except Exception:
        log.warning("Live client data unavailable for the bias panel", exc_info=True)
        world = None
    _world_cache.update(world=world, at=time.time())
    return world


def _with_bias_checks(data: dict) -> dict:
    """Batches scored before the leak and fairness checks existed get them computed from stored answers."""
    summary, results = data.get("summary") or {}, data.get("results") or []
    if summary.get("leak_checked") or not results:
        return data
    from self_improving_ai.evaluation.copilot.runner import bias_from_results
    try:
        run_date = datetime.fromisoformat(str(summary.get("created_at", ""))[:19]).date()
    except ValueError:
        run_date = None
    try:
        bias = bias_from_results(results, {c["id"]: c for c in load_golden()}, _cached_world(), run_date)
    except Exception:
        log.warning("Bias backfill failed for %s", summary.get("batch_id"), exc_info=True)
        return data
    summary.update(bias)
    if bias.get("leak_checked") and summary.get("stages") is not None:
        checked = [r for r in results if "leak" in (r.get("stages") or {})]
        if checked:
            summary["stages"]["leak"] = sum(r["stages"]["leak"] for r in checked) / len(checked)
    return data


@router.get("/batches/{batch_id}")
async def get_batch(batch_id: str):
    return await asyncio.to_thread(_with_bias_checks, await _get_batch_raw(batch_id))


async def _get_batch_raw(batch_id: str):
    store = _get_eval_store()
    data = None

    # Try Firestore first
    if store:
        try:
            summary = store.get_batch(batch_id)
            if summary and summary.get("status") == "complete":
                results = store.get_results(batch_id)
                judgments = store.get_judgments(batch_id)
                feedback = store.get_feedback(batch_id)
                for r in results:
                    cid = r["case_id"]
                    if cid in judgments:
                        r["llm_judgment"] = judgments[cid]
                    if cid in feedback:
                        r["human_feedback"] = feedback[cid]
                data = {"summary": summary, "results": results}
        except Exception:
            log.warning("Firestore batch load failed, falling back to local", exc_info=True)

    # Fall back to local files (current deploy's runs)
    if not data:
        try:
            data = _load_batch_local(batch_id)
        except FileNotFoundError:
            if store:
                summary = store.get_batch(batch_id)
                if summary:
                    return {"summary": summary, "results": []}
            raise HTTPException(404, f"Batch {batch_id} not found")

        # Enrich local results with Firestore judgments/feedback
        if store:
            try:
                judgments = store.get_judgments(batch_id)
                feedback = store.get_feedback(batch_id)
                for result in data["results"]:
                    cid = result["case_id"]
                    if cid in judgments:
                        result["llm_judgment"] = judgments[cid]
                    if cid in feedback:
                        result["human_feedback"] = feedback[cid]
            except Exception:
                pass

        # Also try local judgments file
        judgments_path = BATCHES_DIR / batch_id / "judgments.json"
        if judgments_path.exists():
            judgments = json.loads(judgments_path.read_text(encoding="utf-8"))
            for result in data["results"]:
                cid = result["case_id"]
                if cid not in (result.get("llm_judgment") or {}) and cid in judgments:
                    result["llm_judgment"] = judgments[cid]

    return data


class BatchRunRequest(BaseModel):
    split: str = "all"
    label: str = "baseline"
    concurrency: int = 2
    timeout_s: float = 300
    include_slow: bool = False


_running_tasks: set = set()
_batch_cancel: asyncio.Event | None = None
_judge_progress: dict | None = None

@router.post("/batches/run")
async def trigger_batch_run(body: BatchRunRequest):
    global _batch_cancel
    if _running_tasks:
        raise HTTPException(409, "A batch is already running. Wait for it to finish.")

    _batch_cancel = asyncio.Event()
    cancel = _batch_cancel

    async def _run():
        global _batch_cancel, _judge_progress
        from self_improving_ai.evaluation.copilot.batch import run_batch
        try:
            await run_batch(
                split=body.split, label=body.label,
                concurrency=body.concurrency, timeout_s=body.timeout_s,
                include_slow=body.include_slow,
                cancel_event=cancel,
            )
        except asyncio.CancelledError:
            log.info("Batch run cancelled by user")
        except Exception:
            log.exception("Batch run failed")
        finally:
            _batch_cancel = None

    task = asyncio.create_task(_run())
    _running_tasks.add(task)
    task.add_done_callback(_running_tasks.discard)

    return {"status": "started", "message": "Batch run started in background."}


@router.post("/batches/stop")
async def stop_batch_run():
    global _batch_cancel
    if _batch_cancel:
        _batch_cancel.set()
        for task in list(_running_tasks):
            task.cancel()
        _batch_cancel = None
        return {"status": "stopped"}
    raise HTTPException(404, "No batch is currently running.")


@router.get("/batches/{batch_id}/status")
async def get_batch_status(batch_id: str):
    status = _batch_status(batch_id)
    if status.get("status") == "not_found":
        store = _get_eval_store()
        if store:
            try:
                batch = store.get_batch(batch_id)
                if batch:
                    return {"batch_id": batch_id, "status": batch.get("status", "complete")}
            except Exception:
                pass
    return status


# --- LLM Judge ---

async def _auto_judge_batch(batch: object):
    """Auto-judge a batch after it completes. Called from the batch-run background task."""
    global _judge_progress
    from self_improving_ai.evaluation.copilot.judge import judge_batch
    from self_improving_ai.evaluation.copilot.runner import load_golden

    def _on_progress(completed, total, case_id):
        global _judge_progress
        _judge_progress = {"status": "running", "completed": completed, "total": total, "last_case": case_id}

    batch_id = batch.batch_id
    try:
        store = _get_eval_store()
        results = None
        if store:
            try:
                results = store.get_results(batch_id)
            except Exception:
                pass
        if not results:
            data = _load_batch_local(batch_id)
            results = data["results"]

        _judge_progress = {"status": "running", "completed": 0, "total": 0, "last_case": ""}
        cases_by_id = {c["id"]: c for c in load_golden()}
        judgments = await judge_batch(results, cases_by_id, on_progress=_on_progress)
        out = {cid: j.to_dict() for cid, j in judgments.items()}
        path = BATCHES_DIR / batch_id / "judgments.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(out, indent=2), encoding="utf-8")
        if store:
            try:
                store.save_judgments(batch_id, out)
            except Exception:
                log.warning("Failed to persist auto-judgments to Firestore", exc_info=True)
    except Exception:
        log.exception("Auto-judge after batch failed")
    finally:
        _judge_progress = None


@router.get("/judge/status")
async def get_judge_status():
    if _judge_progress:
        return _judge_progress
    return {"status": "idle"}


@router.post("/batches/{batch_id}/judge")
async def run_judge(batch_id: str):
    global _judge_progress
    # Load results from Firestore or local
    store = _get_eval_store()
    data = None
    if store:
        try:
            summary = store.get_batch(batch_id)
            if summary:
                data = {"summary": summary, "results": store.get_results(batch_id)}
        except Exception:
            pass
    if not data:
        try:
            data = _load_batch_local(batch_id)
        except FileNotFoundError:
            raise HTTPException(404, f"Batch {batch_id} not found")

    _judge_progress = {"status": "running", "batch_id": batch_id, "completed": 0, "total": 0, "last_case": ""}

    async def _judge():
        global _judge_progress
        from self_improving_ai.evaluation.copilot.judge import judge_batch
        from self_improving_ai.evaluation.copilot.runner import load_golden

        def _on_judge_progress(completed, total, case_id):
            global _judge_progress
            _judge_progress = {"status": "running", "batch_id": batch_id, "completed": completed, "total": total,
                               "last_case": case_id}

        errors: list[str] = []
        final = {"status": "failed", "batch_id": batch_id, "judged": 0, "total": 0, "error": ""}
        try:
            cases_by_id = {c["id"]: c for c in load_golden()}
            judgments = await judge_batch(data["results"], cases_by_id, on_progress=_on_judge_progress, errors=errors)
            total = sum(1 for r in data["results"] if r["case_id"] in cases_by_id)
            final = {"status": "complete" if judgments else "failed", "batch_id": batch_id,
                     "judged": len(judgments), "total": total, "error": errors[0] if errors else ""}
            out = {cid: j.to_dict() for cid, j in judgments.items()}
            # Save locally
            path = BATCHES_DIR / batch_id / "judgments.json"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(out, indent=2), encoding="utf-8")
            # Save to Firestore
            s = _get_eval_store()
            if s:
                try:
                    s.save_judgments(batch_id, out)
                except Exception:
                    log.warning("Failed to persist judgments to Firestore", exc_info=True)
        except Exception as exc:
            log.exception("Judge run failed")
            final["error"] = str(exc)[:300]
        finally:
            # Keep the outcome (not None) so the page can stop polling and say what happened.
            _judge_progress = final

    task = asyncio.create_task(_judge())
    _running_tasks.add(task)
    task.add_done_callback(_running_tasks.discard)
    return {"status": "started", "message": "LLM judge running in background."}


# --- Judge Summary ---

@router.get("/batches/{batch_id}/judge-summary")
async def get_judge_summary(batch_id: str):
    """Aggregate judge feedback across all cases in a batch."""
    store = _get_eval_store()
    judgments = {}
    if store:
        try:
            judgments = store.get_judgments(batch_id)
        except Exception:
            pass
    if not judgments:
        path = BATCHES_DIR / batch_id / "judgments.json"
        if path.exists():
            judgments = json.loads(path.read_text(encoding="utf-8"))
    if not judgments:
        raise HTTPException(404, "No judgments found for this batch")

    scores = [j["score"] for j in judgments.values() if "score" in j]
    reasoning = {}
    tools = {}
    completeness = {}
    all_suggestions = []
    for j in judgments.values():
        reasoning[j.get("reasoning_quality", "unknown")] = reasoning.get(j.get("reasoning_quality", "unknown"), 0) + 1
        tools[j.get("tool_selection", "unknown")] = tools.get(j.get("tool_selection", "unknown"), 0) + 1
        completeness[j.get("completeness", "unknown")] = completeness.get(j.get("completeness", "unknown"), 0) + 1
        all_suggestions.extend(j.get("suggestions", []))

    # Deduplicate suggestions by similarity (simple lowercase grouping)
    suggestion_counts: dict[str, int] = {}
    for s in all_suggestions:
        key = s.strip().lower()
        suggestion_counts[key] = suggestion_counts.get(key, 0) + 1
    top_suggestions = sorted(suggestion_counts.items(), key=lambda x: -x[1])[:10]

    return {
        "cases_judged": len(judgments),
        "avg_score": sum(scores) / len(scores) if scores else 0,
        "min_score": min(scores) if scores else 0,
        "max_score": max(scores) if scores else 0,
        "reasoning_quality": reasoning,
        "tool_selection": tools,
        "completeness": completeness,
        "top_suggestions": [{"text": s, "count": c} for s, c in top_suggestions],
    }


# --- Per-case results ---

@router.get("/batches/{batch_id}/cases/{case_id}")
async def get_case_result(batch_id: str, case_id: str):
    store = _get_eval_store()
    result = None

    if store:
        try:
            results = store.get_results(batch_id)
            result = next((r for r in results if r["case_id"] == case_id), None)
            if result:
                judgments = store.get_judgments(batch_id)
                feedback = store.get_feedback(batch_id)
                if case_id in judgments:
                    result["llm_judgment"] = judgments[case_id]
                if case_id in feedback:
                    result["human_feedback"] = feedback[case_id]
        except Exception:
            log.warning("Firestore case load failed, falling back to local", exc_info=True)
            result = None

    if not result:
        try:
            data = _load_batch_local(batch_id)
        except FileNotFoundError:
            raise HTTPException(404, f"Batch {batch_id} not found")

        result = next((r for r in data["results"] if r["case_id"] == case_id), None)
        if not result:
            raise HTTPException(404, f"Case {case_id} not found in batch {batch_id}")

        judgments_path = BATCHES_DIR / batch_id / "judgments.json"
        if judgments_path.exists():
            judgments = json.loads(judgments_path.read_text(encoding="utf-8"))
            if case_id in judgments:
                result["llm_judgment"] = judgments[case_id]

    return result


# --- Human Feedback ---

class HumanFeedbackRequest(BaseModel):
    reviewer: str
    rating: Literal["correct", "acceptable", "wrong"]
    notes: str = ""


@router.post("/batches/{batch_id}/cases/{case_id}/feedback")
async def submit_feedback(batch_id: str, case_id: str, body: HumanFeedbackRequest):
    feedback = {
        "reviewer": body.reviewer,
        "rating": body.rating,
        "notes": body.notes,
        "submitted_at": datetime.now().isoformat(timespec="seconds"),
    }
    store = _get_eval_store()
    if not store:
        raise HTTPException(503, "Feedback store unavailable")
    try:
        store.save_feedback(batch_id, case_id, feedback)
    except Exception:
        log.exception("Failed to persist feedback to Firestore")
        raise HTTPException(500, "Failed to save feedback")
    return {"status": "saved"}


@router.get("/feedback")
async def get_all_feedback():
    store = _get_eval_store()
    if store:
        try:
            return store.get_all_feedback()
        except Exception:
            log.warning("Failed to load feedback from Firestore", exc_info=True)
    return {"schema_version": 1, "feedback": {}}


# --- Comparison ---

@router.get("/compare")
async def compare_batches(baseline: str, candidate: str):
    from self_improving_ai.evaluation.copilot.compare import compare_batches as _compare
    try:
        return _compare(baseline, candidate)
    except FileNotFoundError as exc:
        raise HTTPException(404, str(exc))


# --- Improvement ---

_improvement_progress: dict | None = None

class ImprovementRequest(BaseModel):
    cycles: int = 2
    repeats: int = 2
    concurrency: int = 4
    timeout_s: float = 300
    baseline_batch_id: str | None = None


def _build_result_payload(result: dict, report_md: str = "") -> dict:
    """Build the full result payload from a raw improvement log."""
    return {
        "final_arm": result.get("final", ""),
        "dev_cases": result.get("dev_cases", 0),
        "holdout_cases": result.get("holdout_cases", 0),
        "repeats": result.get("repeats", 0),
        "arms": {k: {
            "dev_pass": v["dev_pass"],
            "holdout_pass": v["holdout_pass"],
            "mean_calls": v.get("mean_calls", 0),
            "stages": v.get("stages", {}),
        } for k, v in result.get("arms", {}).items()},
        "cycles": [{
            "cycle": c["cycle"],
            "dev_failures": c.get("dev_failures", []),
            "proposed": c.get("proposed", []),
            "applied": c.get("applied", []),
            "blocked": c.get("blocked", []),
            "gate": c.get("gate", {}),
            "decision": c.get("decision", ""),
        } for c in result.get("cycles", [])],
        "learned_memory": result.get("learned_memory", {}),
        "report_md": report_md,
    }


@router.get("/improve/status")
async def get_improvement_status():
    if _improvement_progress:
        return _improvement_progress
    store = _get_eval_store()
    if store:
        try:
            runs = store.list_improvements(limit=1)
            if runs:
                run = runs[0]
                return {
                    "status": "complete", "phase": "done",
                    "result": {k: v for k, v in run.items() if k not in ("run_id", "created_at", "status")},
                }
        except Exception:
            log.warning("Firestore improvement load failed", exc_info=True)
    return {"status": "idle"}


@router.get("/improve/history")
async def list_improvement_history():
    store = _get_eval_store()
    if store:
        try:
            runs = store.list_improvements(limit=20)
            return {"runs": [{
                "run_id": r.get("run_id", ""),
                "created_at": r.get("created_at", ""),
                "final_arm": r.get("final_arm", ""),
                "baseline_pass": (r.get("arms", {}).get("baseline", {}) or {}).get("holdout_pass"),
                "final_pass": (r.get("arms", {}).get(r.get("final_arm", ""), {}) or {}).get("holdout_pass"),
                "cycles": len(r.get("cycles", [])),
            } for r in runs]}
        except Exception:
            log.warning("Firestore improvement history failed", exc_info=True)
    return {"runs": []}


@router.get("/improve/report")
async def get_improvement_report():
    if _improvement_progress and _improvement_progress.get("result", {}).get("report_md"):
        return {"report_md": _improvement_progress["result"]["report_md"]}
    store = _get_eval_store()
    if store:
        try:
            runs = store.list_improvements(limit=1)
            if runs and runs[0].get("report_md"):
                return {"report_md": runs[0]["report_md"]}
        except Exception:
            pass
    return {"report_md": ""}


@router.get("/improve/memory")
async def get_active_memory():
    """Get the currently active orchestrator memory from Firestore."""
    store = _get_eval_store()
    if not store:
        raise HTTPException(503, "Firestore unavailable")
    mem = store.get_active_memory()
    version = store.get_active_memory_version()
    if mem is None:
        return {"active": False, "version": None, "memory": {}}
    return {"active": True, "version": version, "memory": mem}


@router.get("/improve/memory/versions")
async def list_memory_versions():
    """List all orchestrator memory versions in Firestore."""
    store = _get_eval_store()
    if not store:
        raise HTTPException(503, "Firestore unavailable")
    return {"versions": store.list_memory_versions()}


@router.post("/improve/promote")
async def promote_improvement(run_id: str | None = None):
    """Promote the best learned memory from an improvement run to the live copilot.

    Checks: final arm is a learner, gate passed (statistically significant), learned_memory exists.
    Writes to both Firestores via DualEvalStore.
    """
    from self_improving_ai.eval_store import _get_dual_store
    store = _get_eval_store()
    if not store:
        raise HTTPException(503, "Firestore unavailable")

    if run_id:
        run = store.get_improvement(run_id)
    else:
        runs = store.list_improvements(limit=1)
        run = runs[0] if runs else None

    if not run:
        raise HTTPException(404, "No improvement run found")

    final_arm = run.get("final_arm", "")
    if not final_arm.startswith("learner"):
        return {"promoted": False, "reason": f"Final arm is '{final_arm}', not a learner cycle"}

    cycles = run.get("cycles", [])
    last_gate = None
    for c in reversed(cycles):
        if c.get("gate", {}).get("adopt") is True:
            last_gate = c["gate"]
            break

    if not last_gate:
        return {"promoted": False, "reason": "No cycle passed the statistical gate (p < 0.05, gain >= 1pp, no regressions)"}

    learned = run.get("learned_memory")
    if not learned:
        return {"promoted": False, "reason": "No learned memory found in this run"}

    from self_improving_ai.agents.orchestrator.memory import OrchestratorMemory
    memory = OrchestratorMemory.from_dict(learned)

    dual = _get_dual_store()
    if not dual:
        raise HTTPException(503, "Firestore unavailable for promotion")
    active = dual.get_active_memory_version()
    memory.version = (active + 1) if active else 1
    dual.save_memory_version(memory.version, memory.to_dict(),
                             reason=f"promoted from improvement run {run.get('run_id', '?')}",
                             gate=last_gate)
    dual.set_active_memory(memory.version)

    return {
        "promoted": True,
        "version": memory.version,
        "final_arm": final_arm,
        "gate": last_gate,
        "memory_size": memory.size(),
    }


@router.get("/improve/{run_id}")
async def get_improvement_run(run_id: str):
    store = _get_eval_store()
    if store:
        try:
            run = store.get_improvement(run_id)
            if run:
                return {
                    "status": "complete", "phase": "done",
                    "result": {k: v for k, v in run.items() if k not in ("run_id", "created_at", "status")},
                }
        except Exception:
            log.warning("Firestore improvement load failed for %s", run_id, exc_info=True)
    raise HTTPException(404, f"Improvement run {run_id} not found")


@router.post("/improve")
async def trigger_improvement(body: ImprovementRequest):
    global _improvement_progress
    if _running_tasks:
        raise HTTPException(409, "Another task is already running.")

    import time as _time
    _start = _time.monotonic()
    _improvement_progress = {"status": "starting", "phase": "initializing", "cycle": 0, "total_cycles": body.cycles,
                             "arm": "", "lessons": [], "gate_decisions": []}

    async def _improve():
        global _improvement_progress
        from self_improving_ai.evaluation.copilot.improve import render_improvement, run_improvement
        from self_improving_ai.evaluation.copilot.runner import load_golden
        from self_improving_ai.eval_store import _get_dual_store

        def _on_progress(event: dict):
            global _improvement_progress
            if _improvement_progress:
                _improvement_progress.update(event)
                _improvement_progress["elapsed_s"] = round(_time.monotonic() - _start)

        try:
            cases = [c for c in load_golden() if not c.get("slow")]
            out_dir = BATCHES_DIR / f"improve_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            result = await run_improvement(
                cases, out_dir,
                repeats=body.repeats, cycles=body.cycles,
                concurrency=body.concurrency, timeout_s=body.timeout_s,
                on_progress=_on_progress,
                baseline_batch_id=body.baseline_batch_id,
            )
            report_md = render_improvement(result)
            payload = _build_result_payload(result, report_md)
            _improvement_progress = {
                "status": "complete", "phase": "done",
                "result": payload,
            }
            try:
                dual = _get_dual_store()
                if dual:
                    run_id = out_dir.name
                    dual.save_improvement(run_id, {
                        "created_at": datetime.now().isoformat(timespec="seconds"),
                        "status": "complete",
                        **payload,
                    })
            except Exception:
                log.warning("Failed to persist improvement to Firestore", exc_info=True)
        except Exception:
            log.exception("Improvement loop failed")
            _improvement_progress = {"status": "failed", "phase": "error"}

    task = asyncio.create_task(_improve())
    _running_tasks.add(task)
    def _cleanup(t):
        _running_tasks.discard(t)
    task.add_done_callback(_cleanup)
    return {"status": "started", "message": "Improvement loop started in background."}


# --- Scenario Management ---

@router.get("/scenarios")
async def list_scenarios():
    cases = load_golden()
    return {"count": len(cases), "cases": cases}


@router.get("/scenarios/options")
async def get_scenario_options():
    """Return all valid options for building a new scenario."""
    return {
        "tools": AVAILABLE_TOOLS,
        "categories": AVAILABLE_CATEGORIES,
        "fact_types": AVAILABLE_FACT_TYPES,
        "splits": AVAILABLE_SPLITS,
        "difficulties": AVAILABLE_DIFFICULTIES,
        "plan_orders": PLAN_ORDERS,
    }


class PlanStep(BaseModel):
    tool: str | list[str]
    args: dict | None = None

class FactSpec(BaseModel):
    type: str
    why: str
    client_id: str | None = None
    clients: dict | None = None

class ScenarioRequest(BaseModel):
    id: str
    category: str
    question: str
    split: str = "dev"
    difficulty: str = "medium"
    plan_steps: list[PlanStep]
    plan_order: str = "any"
    max_calls: int = 3
    facts: list[FactSpec] = []
    verification: str = ""
    forbidden_tools: list[str] | None = None


def _validate_scenario(body: ScenarioRequest, existing_ids: set[str], is_update: bool = False):
    errors = []
    if not is_update and body.id in existing_ids:
        errors.append(f"ID '{body.id}' already exists")
    if is_update and body.id not in existing_ids:
        errors.append(f"ID '{body.id}' not found")
    if body.category not in AVAILABLE_CATEGORIES:
        errors.append(f"Unknown category '{body.category}'. Options: {AVAILABLE_CATEGORIES}")
    if body.split not in AVAILABLE_SPLITS:
        errors.append(f"Unknown split '{body.split}'. Options: {AVAILABLE_SPLITS}")
    if body.difficulty not in AVAILABLE_DIFFICULTIES:
        errors.append(f"Unknown difficulty '{body.difficulty}'. Options: {AVAILABLE_DIFFICULTIES}")
    if body.plan_order not in PLAN_ORDERS:
        errors.append(f"Unknown plan_order '{body.plan_order}'. Options: {PLAN_ORDERS}")
    if not body.question.strip():
        errors.append("Question must not be empty")
    if not body.plan_steps:
        errors.append("At least one plan step is required")
    for i, step in enumerate(body.plan_steps):
        tools = step.tool if isinstance(step.tool, list) else [step.tool]
        for t in tools:
            if t not in AVAILABLE_TOOLS:
                errors.append(f"Step {i+1}: unknown tool '{t}'. Options: {AVAILABLE_TOOLS}")
    for i, fact in enumerate(body.facts):
        if fact.type not in AVAILABLE_FACT_TYPES:
            errors.append(f"Fact {i+1}: unknown type '{fact.type}'. Options: {AVAILABLE_FACT_TYPES}")
    if body.forbidden_tools:
        for t in body.forbidden_tools:
            if t not in AVAILABLE_TOOLS:
                errors.append(f"Forbidden tool '{t}' not in available tools")
    return errors


def _scenario_to_case(body: ScenarioRequest) -> dict:
    case = {
        "id": body.id,
        "category": body.category,
        "question": body.question,
        "plan": {
            "steps": [{"tool": s.tool, **({"args": s.args} if s.args else {})} for s in body.plan_steps],
            "order": body.plan_order,
            "max_calls": body.max_calls,
        },
        "facts": [f.model_dump(exclude_none=True) for f in body.facts],
        "verification": body.verification,
        "split": body.split,
    }
    if body.difficulty != "medium":
        case["difficulty"] = body.difficulty
    if body.forbidden_tools:
        case["plan"]["forbidden"] = body.forbidden_tools
    return case


@router.post("/scenarios")
async def create_scenario(body: ScenarioRequest):
    data = json.loads(GOLDEN_PATH.read_text(encoding="utf-8"))
    existing_ids = {c["id"] for c in data["cases"]}

    errors = _validate_scenario(body, existing_ids)
    if errors:
        raise HTTPException(422, {"errors": errors})

    case = _scenario_to_case(body)
    data["cases"].append(case)
    GOLDEN_PATH.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return {"status": "created", "case": case}


@router.put("/scenarios/{scenario_id}")
async def update_scenario(scenario_id: str, body: ScenarioRequest):
    if body.id != scenario_id:
        raise HTTPException(400, "ID in URL must match ID in body")

    data = json.loads(GOLDEN_PATH.read_text(encoding="utf-8"))
    existing_ids = {c["id"] for c in data["cases"]}

    errors = _validate_scenario(body, existing_ids, is_update=True)
    if errors:
        raise HTTPException(422, {"errors": errors})

    case = _scenario_to_case(body)
    data["cases"] = [case if c["id"] == scenario_id else c for c in data["cases"]]
    GOLDEN_PATH.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return {"status": "updated", "case": case}


@router.delete("/scenarios/{scenario_id}")
async def delete_scenario(scenario_id: str):
    data = json.loads(GOLDEN_PATH.read_text(encoding="utf-8"))
    before = len(data["cases"])
    data["cases"] = [c for c in data["cases"] if c["id"] != scenario_id]
    if len(data["cases"]) == before:
        raise HTTPException(404, f"Scenario {scenario_id} not found")
    GOLDEN_PATH.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return {"status": "deleted", "id": scenario_id}
