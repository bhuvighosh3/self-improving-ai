"""Offline first-draft, transfer, validation and rollback tests."""

import asyncio
import json
from copy import deepcopy
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from self_improving_ai.agents.briefing import lessons, runtime
from self_improving_ai.agents.briefing.contract import SECTIONS
from self_improving_ai.agents.briefing.instructions import briefing_instructions
from self_improving_ai.agents.briefing.schemas import MeetingBriefRequest
from self_improving_ai.config import settings
from self_improving_ai.evaluation import meeting_lessons as evaluation


def suite():
    path = Path(__file__).resolve().parents[2] / "examples/meeting-lessons/document-follow-up.json"
    return [evaluation.ReplayCase.model_validate(c) for c in json.loads(path.read_text())]


def lesson():
    return lessons.WritingLesson(
        keywords=["document", "submission"],
        source_kinds=["email", "tasks"],
        instruction="Compare the task with the latest correspondence and verify receipt when submission is reported.",
    )


def training_brief():
    before = {
        "work": {"sections": ["Original action"]},
        "objective": {"verdict": "pass", "findings": []},
        "semantic": {"verdict": "revise", "findings": [{"reason": "Overlooked a reported upload"}]},
    }
    after = {
        "work": {"sections": ["Verify receipt"]},
        "objective": {"verdict": "pass"},
        "semantic": {"verdict": "pass"},
    }
    return {
        "id": "train",
        "client_id": "training-client",
        "mode": "agent",
        "meeting_date": "2026-12-01",
        "meeting_time": "14:00",
        "workflow": {
            "quality_history": [before, after],
            "evidence": {"sources": [{"kind": "email"}, {"kind": "tasks"}]},
        },
    }


def checked_edit(remember=True):
    return {
        "id": "edit-2",
        "kind": "edit",
        "revision": 2,
        "payload": {
            "remember": remember,
            "quality": "pass",
            "changes": [{"before": "A", "after": "B"}],
        },
    }


@pytest.fixture
def store(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "db_path", tmp_path / "meeting.db")
    return lessons.LessonStore()


async def test_extracts_only_checked_and_consented_examples_once(store, monkeypatch):
    brief = training_brief()
    reflect = AsyncMock(return_value=lesson())
    monkeypatch.setattr(lessons, "reflect", reflect)
    events = [checked_edit(), checked_edit(False)]
    keys = await lessons.mine_brief(brief, events, store, "test")
    assert len(keys) == 2
    assert await lessons.mine_brief(brief, events, store, "test") == keys
    assert reflect.await_count == 2
    assert store.entries("active") == []
    brief["workflow"]["quality_history"][-1]["semantic"]["verdict"] = "revise"
    assert not list(lessons.revision_examples(brief, []))
    assert not list(lessons.revision_examples(dict(brief, mode="simulation"), events))


async def test_extractor_schema_skips_one_off_and_rejects_invented_sources(monkeypatch):
    brief = training_brief()
    runner = AsyncMock(return_value=({"lessons": []}, {}))
    monkeypatch.setattr(runtime, "run_adk", runner)
    assert await lessons.reflect({}, brief["workflow"]["evidence"], "test") is None
    proposed = lesson().model_dump()
    proposed["source_kinds"] = ["invented"]
    runner.return_value = ({"lessons": [proposed]}, {})
    with pytest.raises(ValueError, match="absent source"):
        await lessons.reflect({}, brief["workflow"]["evidence"], "test")


async def test_automatic_job_writes_candidate(store, monkeypatch):
    monkeypatch.setattr(lessons, "reflect", AsyncMock(return_value=lesson()))
    lessons.schedule_reflection(training_brief(), [], store.path)
    await asyncio.gather(*lessons._pending_reflections)
    assert len(store.entries("candidate")) == 1


def content(text):
    item = {
        "title": "Review paperwork",
        "text": text,
        "kind": "unknown",
        "source_ids": ["TASKS", "MAIL"],
        "calculation_ids": [],
        "rationale": "Compare both records.",
        "uncertainty": "Status needs confirmation.",
        "why": "Resolve open work.",
        "question": "What is the next step?",
    }
    return {
        "change_status": "insufficient_information",
        "context_summary": "Paperwork update.",
        "changes": [],
        "client_agenda": ["Review next steps"],
        "findings": [
            {
                "claim": "Review paperwork",
                "origin": "routine",
                "source_ids": ["TASKS"],
                "rationale": "Open task.",
                "uncertainty": "Check status.",
                "priority": "routine",
                "question": "What remains?",
            }
        ],
        "sections": {k: [deepcopy(item)] for k in SECTIONS},
    }


def scripted_writer(agent, message, state, trace):
    prompt = json.loads(message)
    assert set(prompt) == {"task"}
    instruction = briefing_instructions(SimpleNamespace(state=state))
    guided = lesson().instruction in instruction
    sources = state["meeting_evidence"]["sources"]
    mail = next(s["content"] for s in sources if s["kind"] == "email")
    if "reports the signed" in mail:
        answer = "Verify receipt." if guided else "Remind client to upload."
    elif "Only page" in mail:
        answer = "Request the signature page."
    else:
        answer = "Follow up on the timeline."
    return content(answer), state


async def test_paired_replay_real_writer_contract_promotion_and_live_entry(store, monkeypatch):
    monkeypatch.setattr(runtime, "run_adk", AsyncMock(side_effect=scripted_writer))
    pass_review = AsyncMock(return_value={"verdict": "pass", "findings": []})
    monkeypatch.setattr(evaluation, "semantic_check", pass_review)
    monkeypatch.setattr(runtime, "semantic_check", pass_review)
    store.record("test-id", training_brief(), "repair", "scripted", lesson())
    (candidate,) = store.entries("candidate")
    cases = suite()
    report = await evaluation.replay(cases, candidate, [], None, "test")
    assert report["eligible"] and len(report["rows"]) == 6 and not report["regressions"]
    assert report["target_fixes"] == ["reported-upload"] * 2
    store.transition("test-id", "promote", report)
    snap = cases[0].snapshot
    monkeypatch.setattr(settings, "briefing_discovery", "backend")
    from self_improving_ai.tools.briefing import context

    monkeypatch.setattr(
        context, "load_context", lambda client: {"as_of": snap["evidence"]["as_of"]}
    )
    monkeypatch.setattr(runtime, "prepare_context", lambda *args: deepcopy(snap["evidence"]))
    result = await runtime.generate_agent_brief(MeetingBriefRequest(**snap["task"], mode="agent"))
    assert result["workflow"]["writing_lesson"]["id"] == "test-id"
    assert (
        result["workflow"]["quality_history"][0]["work"]["sections"][0]["items"][0]["text"]
        == "Verify receipt."
    )
    store.transition("test-id", "retire")
    assert not store.entries("active")
    assert (await runtime.generate_agent_brief(MeetingBriefRequest(**snap["task"], mode="agent")))[
        "workflow"
    ]["writing_lesson"] is None


@pytest.mark.parametrize(
    "fault",
    ["regression", "unchanged", "one_repeat", "same_client", "duplicate", "unmatched_contrast"],
)
async def test_gate_blocks_faults(store, monkeypatch, fault):
    store.record("candidate", training_brief(), "repair", "model", lesson())
    (candidate,) = store.entries()
    cases = suite()

    async def grade(snapshot, selected, assertions, model):
        target = snapshot == cases[0].snapshot
        passed = bool(selected) if target and fault != "unchanged" else True
        if fault == "regression" and selected and not target:
            passed = False
        return {"objective": True, "semantic": True, "assertions": [passed]}

    monkeypatch.setattr(evaluation, "grade_first_draft", grade)
    if fault == "same_client":
        cases[0].snapshot["task"]["client_id"] = candidate["source_client"]
    if fault == "duplicate":
        cases.append(cases[0])
    if fault in {"same_client", "duplicate"}:
        with pytest.raises(ValueError):
            await evaluation.replay(cases, candidate, [], None, "test")
        return
    if fault == "unmatched_contrast":
        for c in cases[1:]:
            c.snapshot["evidence"]["sources"] = c.snapshot["evidence"]["sources"][:1]
    report = await evaluation.replay(
        cases, candidate, [], None, "test", 1 if fault == "one_repeat" else 2
    )
    assert not report["eligible"]
    with pytest.raises(ValueError):
        store.transition("candidate", "promote", report)


def test_temporal_relevance_and_stale_promotion(store):
    store.record("first", training_brief(), "repair", "model", lesson())
    store.record("second", training_brief(), "advisor_edit", "model", lesson())
    snap = suite()[0].snapshot
    candidates = store.entries("candidate")
    assert (
        lessons.choose_lesson(
            candidates, dict(snap["task"], meeting_date="2026-11-29"), snap["evidence"]
        )
        is None
    )
    report = {"eligible": True, "baseline_ids": [], "candidate": "first"}
    store.transition("first", "promote", report)
    with pytest.raises(ValueError, match="current active pool"):
        store.transition("second", "promote", dict(report, candidate="second"))


async def test_failed_provider_can_be_retried_and_abstention_is_durable(store, monkeypatch):
    fake = AsyncMock(side_effect=[TimeoutError("unavailable"), None])
    monkeypatch.setattr(lessons, "reflect", fake)
    with pytest.raises(TimeoutError):
        await lessons.mine_brief(training_brief(), [], store, "test")
    assert store.entries() == []
    for _ in range(2):
        await lessons.mine_brief(training_brief(), [], store, "test")
    assert fake.await_count == 2
    assert len(store.entries("skipped")) == 1


@pytest.mark.parametrize("unsafe", ["wrong_client", "future_source"])
async def test_frozen_sources_are_checked_before_writer_calls(store, monkeypatch, unsafe):
    store.record("candidate", training_brief(), "repair", "test", lesson())
    cases = suite()
    source = cases[0].snapshot["evidence"]["sources"][0]
    source.update(
        {"client_id": "other"} if unsafe == "wrong_client" else {"recorded_at": "2099-01-01"}
    )
    writer = AsyncMock()
    monkeypatch.setattr(evaluation, "grade_first_draft", writer)
    with pytest.raises(ValueError, match="frozen source"):
        await evaluation.replay(cases, store.entries()[0], [], None, "test")
    writer.assert_not_awaited()


async def test_a_lucky_single_repeat_cannot_promote(store, monkeypatch):
    store.record("candidate", training_brief(), "repair", "test", lesson())
    cases = suite()
    target_baselines = iter([False, True])

    async def grade(snapshot, selected, assertions, model):
        passed = (
            next(target_baselines) if selected is None and snapshot == cases[0].snapshot else True
        )
        return {"objective": True, "semantic": True, "assertions": [passed]}

    monkeypatch.setattr(evaluation, "grade_first_draft", grade)
    report = await evaluation.replay(cases, store.entries()[0], [], None, "test")
    assert report["target_fixes"] == ["reported-upload"] and not report["eligible"]
