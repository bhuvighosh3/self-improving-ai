"""Batch orchestration: run golden cases and produce structured output."""

from __future__ import annotations

import asyncio
import json
import logging
import time
from datetime import datetime
from pathlib import Path

from self_improving_ai.evaluation.copilot.models import BatchRun, CaseResult
from self_improving_ai.evaluation.copilot.runner import build_runner, load_golden, run_golden
from self_improving_ai.evaluation.copilot.scoring import CaseScore

log = logging.getLogger(__name__)

BATCHES_DIR = Path(__file__).resolve().parents[2] / "data/evaluation/batches"


def _extract_expected_tools(case: dict) -> list[str]:
    tools = []
    for step in case.get("plan", {}).get("steps", []):
        t = step["tool"]
        if isinstance(t, list):
            tools.extend(t)
        else:
            tools.append(t)
    return tools


def _build_case_result(batch_id: str, case: dict, score: CaseScore, run: dict) -> CaseResult:
    return CaseResult(
        batch_id=batch_id,
        case_id=score.case_id,
        category=score.category,
        question=case["question"],
        passed=score.passed,
        plan_passed=score.plan_passed,
        stages=score.stages,
        expected_tools=_extract_expected_tools(case),
        actual_tools=score.calls,
        answer=score.answer,
        missing_facts=score.missing_facts,
        notes=score.notes,
        seconds=run.get("seconds", 0.0),
        error=run.get("error"),
    )


async def run_batch(
    *,
    split: str = "all",
    label: str = "baseline",
    concurrency: int = 2,
    timeout_s: float = 300,
    include_slow: bool = False,
    parent_batch_id: str | None = None,
    cancel_event: asyncio.Event | None = None,
) -> BatchRun:
    batch_id = f"batch_{time.strftime('%Y%m%d_%H%M%S')}"
    out_dir = BATCHES_DIR / batch_id
    out_dir.mkdir(parents=True, exist_ok=True)

    status_path = out_dir / "status.json"

    def _write_status(completed: int = 0, total: int = 0, last_case: str = "", last_passed: bool = True):
        status_path.write_text(json.dumps({
            "batch_id": batch_id, "status": "running",
            "completed": completed, "total": total,
            "last_case": last_case, "last_passed": last_passed,
        }), encoding="utf-8")

    _write_status()
    _persist_batch_status(batch_id, "running", label=label,
                          created_at=datetime.now().isoformat(timespec="seconds"))

    cases = load_golden()
    if not include_slow:
        cases = [c for c in cases if not c.get("slow")]
    if split == "core":
        cases = [c for c in cases if c.get("difficulty") != "hard"]
    elif split == "hard":
        cases = [c for c in cases if c.get("difficulty") == "hard"]
    elif split == "dev":
        cases = [c for c in cases if c.get("split") == "dev"]
    elif split == "holdout":
        cases = [c for c in cases if c.get("split") == "holdout"]

    _write_status(0, len(cases))

    def _on_progress(completed, total, case_id, passed):
        _write_status(completed, total, case_id, passed)

    try:
        summary = await run_golden(cases, out_dir, concurrency=concurrency, timeout_s=timeout_s,
                                   on_progress=_on_progress, cancel_event=cancel_event)

        traces_path = out_dir / "traces.jsonl"
        case_results = []
        by_id = {c["id"]: c for c in cases}
        for line in traces_path.read_text(encoding="utf-8").strip().splitlines():
            entry = json.loads(line)
            case = entry["case"]
            score = CaseScore(**{k: v for k, v in entry["score"].items() if k != "to_dict"})
            run = entry.get("run", {})
            case_results.append(_build_case_result(batch_id, case, score, run))

        (out_dir / "results.json").write_text(
            json.dumps([cr.to_dict() for cr in case_results], indent=2, default=str), encoding="utf-8"
        )

        batch = BatchRun.from_summary(summary, batch_id, label=label, parent_batch_id=parent_batch_id)
        (out_dir / "summary.json").write_text(json.dumps(batch.to_dict(), indent=2), encoding="utf-8")
        status_path.write_text(json.dumps({"batch_id": batch_id, "status": "complete"}), encoding="utf-8")

        _persist_to_firestore(batch, case_results)
        return batch

    except Exception as exc:
        status_path.write_text(
            json.dumps({"batch_id": batch_id, "status": "failed", "error": str(exc)[:500]}), encoding="utf-8"
        )
        _persist_batch_status(batch_id, "failed", error=str(exc)[:500])
        raise


def list_batches() -> list[dict]:
    if not BATCHES_DIR.exists():
        return []
    batches = []
    for d in sorted(BATCHES_DIR.iterdir(), reverse=True):
        summary = d / "summary.json"
        status_file = d / "status.json"
        if summary.exists():
            batches.append(json.loads(summary.read_text(encoding="utf-8")))
        elif status_file.exists():
            status = json.loads(status_file.read_text(encoding="utf-8"))
            batches.append({
                "batch_id": status["batch_id"],
                "status": status.get("status", "unknown"),
                "created_at": "",
                "cases_count": 0,
                "pass_rate": 0,
                "plan_pass_rate": 0,
                "stages": {},
                "by_category": {},
                "median_seconds": 0,
                "errors": 0,
            })
    return batches


def load_batch(batch_id: str) -> dict:
    d = BATCHES_DIR / batch_id
    summary = json.loads((d / "summary.json").read_text(encoding="utf-8"))
    results = json.loads((d / "results.json").read_text(encoding="utf-8")) if (d / "results.json").exists() else []
    return {"summary": summary, "results": results}


def batch_status(batch_id: str) -> dict:
    status_path = BATCHES_DIR / batch_id / "status.json"
    if not status_path.exists():
        return {"batch_id": batch_id, "status": "not_found"}
    return json.loads(status_path.read_text(encoding="utf-8"))


# --- Firestore persistence ---

def _persist_to_firestore(batch: BatchRun, case_results: list[CaseResult]) -> None:
    try:
        from self_improving_ai.eval_store import EvalStore
        store = EvalStore()
        store.save_batch(batch.batch_id, batch.to_dict())
        store.save_results(batch.batch_id, [cr.to_dict() for cr in case_results])
    except Exception:
        log.warning("Failed to persist batch to Firestore", exc_info=True)


def _persist_batch_status(batch_id: str, status: str, **extra) -> None:
    try:
        from self_improving_ai.eval_store import EvalStore
        store = EvalStore()
        store.update_batch_status(batch_id, status, **extra)
    except Exception:
        log.warning("Failed to persist batch status to Firestore", exc_info=True)
