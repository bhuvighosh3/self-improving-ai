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
    list_batches as _list_batches,
    load_batch as _load_batch,
)
from self_improving_ai.evaluation.copilot.models import HumanFeedback
from self_improving_ai.evaluation.copilot.runner import GOLDEN_PATH, load_golden

log = logging.getLogger(__name__)
router = APIRouter(prefix="/api/evaluation", tags=["evaluation"])

FEEDBACK_PATH = Path(__file__).resolve().parents[1] / "data/evaluation/human_feedback.json"


def _cleanup_orphaned_batches():
    """Mark any 'running' batches as stale on startup — they're orphaned from killed servers."""
    if not BATCHES_DIR.exists():
        return
    for d in BATCHES_DIR.iterdir():
        status_file = d / "status.json"
        if not status_file.exists():
            continue
        status = json.loads(status_file.read_text(encoding="utf-8"))
        if status.get("status") == "running":
            status["status"] = "stale"
            status_file.write_text(json.dumps(status), encoding="utf-8")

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
    "filter_compare",
]
AVAILABLE_FACT_TYPES = ["next_event", "text", "number", "all", "events_window", "next_client_total"]
AVAILABLE_SPLITS = ["dev", "holdout"]
AVAILABLE_DIFFICULTIES = ["normal", "hard"]
PLAN_ORDERS = ["any", "strict"]


def _load_feedback() -> dict:
    if not FEEDBACK_PATH.exists():
        return {"schema_version": 1, "feedback": {}}
    return json.loads(FEEDBACK_PATH.read_text(encoding="utf-8"))


def _save_feedback(data: dict) -> None:
    FEEDBACK_PATH.parent.mkdir(parents=True, exist_ok=True)
    FEEDBACK_PATH.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


# --- Batch runs ---

@router.get("/batches")
async def list_batches():
    return _list_batches()


@router.get("/batches/{batch_id}")
async def get_batch(batch_id: str):
    try:
        data = _load_batch(batch_id)
    except FileNotFoundError:
        raise HTTPException(404, f"Batch {batch_id} not found")

    fb = _load_feedback().get("feedback", {}).get(batch_id, {})
    for result in data["results"]:
        cid = result["case_id"]
        if cid in fb:
            result["human_feedback"] = fb[cid]

    judgments_path = BATCHES_DIR / batch_id / "judgments.json"
    if judgments_path.exists():
        judgments = json.loads(judgments_path.read_text(encoding="utf-8"))
        for result in data["results"]:
            cid = result["case_id"]
            if cid in judgments:
                result["llm_judgment"] = judgments[cid]

    return data


class BatchRunRequest(BaseModel):
    split: str = "all"
    label: str = "baseline"
    concurrency: int = 2
    timeout_s: float = 300
    include_slow: bool = False


_running_tasks: set = set()

@router.post("/batches/run")
async def trigger_batch_run(body: BatchRunRequest):
    if _running_tasks:
        raise HTTPException(409, "A batch is already running. Wait for it to finish.")

    async def _run():
        from self_improving_ai.evaluation.copilot.batch import run_batch
        try:
            await run_batch(
                split=body.split, label=body.label,
                concurrency=body.concurrency, timeout_s=body.timeout_s,
                include_slow=body.include_slow,
            )
        except Exception:
            log.exception("Batch run failed")

    task = asyncio.create_task(_run())
    _running_tasks.add(task)
    task.add_done_callback(_running_tasks.discard)

    return {"status": "started", "message": "Batch run started in background. Poll /batches for results."}


@router.get("/batches/{batch_id}/status")
async def get_batch_status(batch_id: str):
    return _batch_status(batch_id)


# --- LLM Judge ---

@router.post("/batches/{batch_id}/judge")
async def run_judge(batch_id: str):
    try:
        data = _load_batch(batch_id)
    except FileNotFoundError:
        raise HTTPException(404, f"Batch {batch_id} not found")

    async def _judge():
        from self_improving_ai.evaluation.copilot.judge import judge_batch
        from self_improving_ai.evaluation.copilot.runner import load_golden

        try:
            cases_by_id = {c["id"]: c for c in load_golden()}
            judgments = await judge_batch(data["results"], cases_by_id)
            out = {cid: j.to_dict() for cid, j in judgments.items()}
            path = BATCHES_DIR / batch_id / "judgments.json"
            path.write_text(json.dumps(out, indent=2), encoding="utf-8")
        except Exception:
            log.exception("Judge run failed")

    task = asyncio.create_task(_judge())
    _running_tasks.add(task)
    task.add_done_callback(_running_tasks.discard)
    return {"status": "started", "message": "LLM judge running in background."}


# --- Per-case results ---

@router.get("/batches/{batch_id}/cases/{case_id}")
async def get_case_result(batch_id: str, case_id: str):
    try:
        data = _load_batch(batch_id)
    except FileNotFoundError:
        raise HTTPException(404, f"Batch {batch_id} not found")

    result = next((r for r in data["results"] if r["case_id"] == case_id), None)
    if not result:
        raise HTTPException(404, f"Case {case_id} not found in batch {batch_id}")

    fb = _load_feedback().get("feedback", {}).get(batch_id, {}).get(case_id)
    if fb:
        result["human_feedback"] = fb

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
    data = _load_feedback()
    data.setdefault("feedback", {}).setdefault(batch_id, {})[case_id] = {
        "reviewer": body.reviewer,
        "rating": body.rating,
        "notes": body.notes,
        "submitted_at": datetime.now().isoformat(timespec="seconds"),
    }
    _save_feedback(data)
    return {"status": "saved"}


@router.get("/feedback")
async def get_all_feedback():
    return _load_feedback()


@router.post("/feedback/commit")
async def commit_feedback():
    import subprocess

    if not FEEDBACK_PATH.exists():
        raise HTTPException(400, "No feedback file to commit")

    try:
        subprocess.run(["git", "add", str(FEEDBACK_PATH)], check=True, capture_output=True, text=True)
        subprocess.run(
            ["git", "commit", "-m", "eval: update human feedback"],
            check=True, capture_output=True, text=True,
        )
        return {"status": "committed"}
    except subprocess.CalledProcessError as exc:
        if "nothing to commit" in (exc.stdout or "") + (exc.stderr or ""):
            return {"status": "no_changes"}
        raise HTTPException(500, f"Git commit failed: {exc.stderr[:300]}")


# --- Comparison ---

@router.get("/compare")
async def compare_batches(baseline: str, candidate: str):
    from self_improving_ai.evaluation.copilot.compare import compare_batches as _compare
    try:
        return _compare(baseline, candidate)
    except FileNotFoundError as exc:
        raise HTTPException(404, str(exc))


# --- Improvement ---

class ImprovementRequest(BaseModel):
    cycles: int = 2
    repeats: int = 2
    concurrency: int = 4
    timeout_s: float = 300


@router.post("/improve")
async def trigger_improvement(body: ImprovementRequest):
    async def _improve():
        from self_improving_ai.evaluation.copilot.improve import run_improvement
        from self_improving_ai.evaluation.copilot.runner import load_golden

        try:
            cases = [c for c in load_golden() if not c.get("slow")]
            out_dir = BATCHES_DIR / f"improve_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            await run_improvement(
                cases, out_dir,
                repeats=body.repeats, cycles=body.cycles,
                concurrency=body.concurrency, timeout_s=body.timeout_s,
            )
        except Exception:
            log.exception("Improvement loop failed")

    task = asyncio.create_task(_improve())
    _running_tasks.add(task)
    task.add_done_callback(_running_tasks.discard)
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
    difficulty: str = "normal"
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
    if body.difficulty != "normal":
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
