"""Failures become draft golden questions, and only a reviewer can add them, to the dev split only."""

import json

import pytest

from self_improving_ai.evaluation.copilot import mine


@pytest.fixture
def files(tmp_path):
    golden = tmp_path / "golden.json"
    golden.write_text(json.dumps({"cases": [
        {"id": "G01", "category": "calendar", "question": "When is my next meeting with Garcia?",
         "plan": {"steps": [{"tool": "get_upcoming_events"}], "order": "any"},
         "facts": [{"type": "next_event", "client_id": "CLI-001"}], "split": "dev"},
        {"id": "V01", "category": "calendar", "question": "When do I see the Garcias next?",
         "plan": {"steps": [{"tool": "get_upcoming_events"}], "order": "any"},
         "facts": [{"type": "next_event", "client_id": "CLI-001"}], "split": "holdout"}]}))
    return golden, tmp_path / "candidates.json"


def _rec(**kw):
    base = {"source": "run1", "case_id": None, "question": "q", "calls": [], "answer": "", "notes": [],
            "missing_facts": [], "passed": True}
    return {**base, **kw}


def test_only_real_problems_are_queued():
    assert mine.reasons_for(_rec(passed=False)) == ["failed the golden check"]
    assert mine.reasons_for(_rec(human_feedback={"rating": "wrong"}))
    assert mine.reasons_for(_rec(llm_judgment={"reasoning_quality": "partial", "completeness": "complete"}))
    assert mine.reasons_for(_rec(notes=["24 calls, budget 3"]))
    assert not mine.reasons_for(_rec(notes=["4 calls, budget 3"]))  # small overrun is noise
    assert not mine.reasons_for(_rec(passed=False, error="TimeoutError"))  # infrastructure, not behavior
    assert not mine.reasons_for(_rec(human_feedback={"rating": "correct"}))


def test_golden_failure_is_reworded_and_keeps_its_answer_key(files):
    golden, cands = files
    added = mine.propose([_rec(case_id="G01", question="When is my next meeting with Garcia?", passed=False)],
                         golden_path=golden, cand_path=cands, rewording=lambda q: "What's my next Garcia meeting?")
    (c,) = added
    assert c["question"] == "What's my next Garcia meeting?" and c["origin_case"] == "G01"
    assert c["draft"]["facts"] == [{"type": "next_event", "client_id": "CLI-001"}]
    # the same failing case is not queued twice while a draft is pending
    assert not mine.propose([_rec(case_id="G01", question="x", passed=False)], golden_path=golden, cand_path=cands)


def test_real_request_needs_facts_before_it_can_join(files):
    golden, cands = files
    (c,) = mine.propose([_rec(question="Which client has the most cash?", calls=["get_client_holdings"] * 13,
                              rating="wrong")], golden_path=golden, cand_path=cands)
    assert c["draft"]["plan"]["steps"] == [{"tool": "get_client_holdings"}] and c["draft"]["facts"] == []
    with pytest.raises(ValueError, match="at least one fact"):
        mine.approve(c["candidate_id"], verification="checked", reviewer="r", golden_path=golden, cand_path=cands)
    case = mine.approve(c["candidate_id"], facts=[{"type": "text", "any": ["Chen"]}], verification="holdings",
                        reviewer="rishika", golden_path=golden, cand_path=cands)
    assert case["id"] == "M01" and case["split"] == "dev" and case["source"] == "mined"
    data = json.loads(golden.read_text())
    assert [c["split"] for c in data["cases"] if c["id"].startswith("V")] == ["holdout"]  # holdout untouched
    assert json.loads(cands.read_text())["candidates"][0]["status"] == "approved"


def test_unreworded_duplicate_cannot_be_approved(files):
    golden, cands = files
    (c,) = mine.propose([_rec(case_id="G01", question="When is my next meeting with Garcia?", passed=False)],
                        golden_path=golden, cand_path=cands)
    assert "reword it" in c["review_guidance"]
    with pytest.raises(ValueError, match="already in the golden set"):
        mine.approve(c["candidate_id"], verification="calendar", reviewer="r", golden_path=golden, cand_path=cands)
    mine.reject(c["candidate_id"], reason="duplicate", cand_path=cands)
    assert json.loads(cands.read_text())["candidates"][0]["status"] == "rejected"


def test_traces_file_round_trip(tmp_path):
    t = tmp_path / "traces.jsonl"
    t.write_text(json.dumps({"case": {"id": "G01", "question": "Q"}, "run": {"error": None},
                             "score": {"calls": ["a"], "answer": "A", "notes": [], "missing_facts": ["m"],
                                       "passed": False}}) + "\n")
    (r,) = mine.records_from_traces(t)
    assert r["case_id"] == "G01" and r["passed"] is False and mine.reasons_for(r)
