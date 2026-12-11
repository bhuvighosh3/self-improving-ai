"""Batch runs write their status, results and summary, and compare two runs case by case."""

import asyncio
import json
import sys
import types

import pytest

from self_improving_ai.evaluation.copilot import batch as batch_mod
from self_improving_ai.evaluation.copilot import compare


CASES = [
    {"id": "G01", "category": "calendar", "question": "Next Garcia meeting?", "split": "dev",
     "plan": {"steps": [{"tool": "get_upcoming_events"}]}},
    {"id": "G02", "category": "holdings", "question": "Garcia holdings?", "split": "holdout",
     "plan": {"steps": [{"tool": ["get_client_holdings", "get_client_info"]}, {"tool": "get_crm_summary"}]}},
    {"id": "H01", "category": "aggregate", "question": "Total AUM?", "split": "dev", "difficulty": "hard",
     "plan": {"steps": []}},
    {"id": "S01", "category": "briefing", "question": "Prepare a brief", "split": "dev", "slow": True,
     "plan": {"steps": [{"tool": "meeting_briefing_agent"}]}},
]


class RecordingStore:
    calls = []
    fail = False

    def __init__(self):
        if RecordingStore.fail:
            raise RuntimeError("no Firestore")

    def save_batch(self, batch_id, summary):
        RecordingStore.calls.append(("save_batch", batch_id, summary["status"]))

    def save_results(self, batch_id, results):
        RecordingStore.calls.append(("save_results", batch_id, len(results)))

    def update_batch_status(self, batch_id, status, **extra):
        RecordingStore.calls.append(("status", batch_id, status))


@pytest.fixture
def env(tmp_path, monkeypatch):
    RecordingStore.calls, RecordingStore.fail = [], False
    monkeypatch.setitem(sys.modules, "self_improving_ai.eval_store",
                        types.SimpleNamespace(EvalStore=RecordingStore))
    monkeypatch.setattr(batch_mod, "BATCHES_DIR", tmp_path)
    monkeypatch.setattr(batch_mod, "load_golden", lambda: [dict(c) for c in CASES])
    return tmp_path


def fake_run_golden(seen):
    async def run_golden(cases, out_dir, *, concurrency, timeout_s, on_progress, cancel_event):
        seen["ids"] = [c["id"] for c in cases]
        with open(out_dir / "traces.jsonl", "w", encoding="utf-8") as fh:
            for i, case in enumerate(cases, 1):
                score = {"case_id": case["id"], "category": case["category"], "stages": {"tools": 1.0},
                         "passed": i % 2 == 1, "plan_passed": True, "calls": ["get_upcoming_events"],
                         "answer": "Dec 10", "missing_facts": [], "notes": []}
                fh.write(json.dumps({"case": case, "run": {"seconds": 2.5}, "score": score}) + "\n")
                on_progress(i, len(cases), case["id"], score["passed"])
        return {"created": "2026-12-03T18:04:46", "cases": len(cases), "pass_rate": 0.5,
                "stages": {"tools": 1.0}, "leak_checked": True}
    return run_golden


@pytest.mark.parametrize("split,include_slow,expected", [
    ("all", False, ["G01", "G02", "H01"]),
    ("all", True, ["G01", "G02", "H01", "S01"]),
    ("core", False, ["G01", "G02"]),
    ("hard", False, ["H01"]),
    ("dev", False, ["G01", "H01"]),
    ("holdout", False, ["G02"]),
])
def test_run_batch_filters_cases_by_split(env, monkeypatch, split, include_slow, expected):
    seen = {}
    monkeypatch.setattr(batch_mod, "run_golden", fake_run_golden(seen))
    asyncio.run(batch_mod.run_batch(split=split, include_slow=include_slow))
    assert seen["ids"] == expected


def test_run_batch_writes_results_summary_and_persists(env, monkeypatch):
    monkeypatch.setattr(batch_mod, "run_golden", fake_run_golden({}))
    batch = asyncio.run(batch_mod.run_batch(label="hand_fixes", parent_batch_id="batch_prev"))
    out = env / batch.batch_id
    results = json.loads((out / "results.json").read_text())
    assert [r["case_id"] for r in results] == ["G01", "G02", "H01"]
    g02 = results[1]
    assert g02["expected_tools"] == ["get_client_holdings", "get_client_info", "get_crm_summary"]
    assert g02["passed"] is False and g02["seconds"] == 2.5 and g02["question"] == "Garcia holdings?"
    summary = json.loads((out / "summary.json").read_text())
    assert summary["label"] == "hand_fixes" and summary["parent_batch_id"] == "batch_prev"
    assert summary["leak_checked"] is True and summary["cases_count"] == 3
    assert json.loads((out / "status.json").read_text()) == {"batch_id": batch.batch_id, "status": "complete"}
    assert RecordingStore.calls == [("status", batch.batch_id, "running"),
                                    ("save_batch", batch.batch_id, "complete"),
                                    ("save_results", batch.batch_id, 3)]


def test_run_batch_failure_is_recorded_and_raised(env, monkeypatch):
    async def boom(*a, **k):
        raise RuntimeError("Vertex quota exceeded")
    monkeypatch.setattr(batch_mod, "run_golden", boom)
    with pytest.raises(RuntimeError):
        asyncio.run(batch_mod.run_batch())
    (out,) = list(env.iterdir())
    status = json.loads((out / "status.json").read_text())
    assert status["status"] == "failed" and "quota" in status["error"]
    assert RecordingStore.calls[-1] == ("status", out.name, "failed")


def test_run_batch_still_finishes_without_firestore(env, monkeypatch):
    RecordingStore.fail = True
    monkeypatch.setattr(batch_mod, "run_golden", fake_run_golden({}))
    batch = asyncio.run(batch_mod.run_batch())
    assert batch.status == "complete" and RecordingStore.calls == []


def test_list_load_and_status_read_local_files(env, monkeypatch):
    assert batch_mod.batch_status("batch_x") == {"batch_id": "batch_x", "status": "not_found"}
    (env / "batch_a").mkdir()
    (env / "batch_a/summary.json").write_text(json.dumps({"batch_id": "batch_a", "pass_rate": 0.9}))
    (env / "batch_b").mkdir()
    (env / "batch_b/status.json").write_text(json.dumps({"batch_id": "batch_b", "status": "running"}))
    (env / "batch_c").mkdir()
    listed = batch_mod.list_batches()
    assert [b["batch_id"] for b in listed] == ["batch_b", "batch_a"]
    assert listed[0]["status"] == "running" and listed[0]["cases_count"] == 0
    assert batch_mod.load_batch("batch_a") == {"summary": {"batch_id": "batch_a", "pass_rate": 0.9}, "results": []}
    assert batch_mod.batch_status("batch_b")["status"] == "running"
    with pytest.raises(FileNotFoundError):
        batch_mod.load_batch("batch_b")
    monkeypatch.setattr(batch_mod, "BATCHES_DIR", env / "missing")
    assert batch_mod.list_batches() == []


# --- compare ---

def batch_data(passes, stages, cats):
    return {"summary": {"stages": stages, "by_category": cats},
            "results": [{"case_id": cid, "passed": p, "category": "calendar", "question": f"q {cid}"}
                        for cid, p in passes.items()]}


def test_compare_finds_regressions_improvements_and_deltas(monkeypatch):
    data = {
        "base": batch_data({"G01": True, "G02": False, "G03": True, "G04": True},
                           {"tools": 0.75, "facts": 0.5}, {"calendar": {"pass_rate": 0.5}}),
        "cand": batch_data({"G01": False, "G02": True, "G03": True, "G05": True},
                           {"tools": 1.0}, {"calendar": {"pass_rate": 1.0}, "email": {"pass_rate": 0.5}}),
    }
    monkeypatch.setattr(compare, "_load_batch", data.__getitem__)
    out = compare.compare_batches("base", "cand")
    assert out["common_cases"] == 3
    assert out["regressions"] == ["G01"] and out["improvements"] == ["G02"]
    assert [c["status"] for c in out["by_case"]] == ["regressed", "improved", "unchanged"]
    assert out["overall"] == {"baseline_pass": 0.6667, "candidate_pass": 0.6667, "delta": 0.0}
    assert out["stage_deltas"] == {"tools": 0.25, "facts": -0.5}
    assert out["by_category"]["email"] == {"baseline": 0, "candidate": 0.5, "delta": 0.5}


def test_compare_with_no_shared_cases(monkeypatch):
    data = {"a": batch_data({"G01": True}, {}, {}), "b": batch_data({"G02": True}, {}, {})}
    monkeypatch.setattr(compare, "_load_batch", data.__getitem__)
    out = compare.compare_batches("a", "b")
    assert out["common_cases"] == 0 and out["overall"]["delta"] == 0 and out["by_case"] == []


def test_compare_loads_from_firestore_then_local(monkeypatch):
    class Store:
        def get_batch(self, bid):
            return {"batch_id": bid} if bid == "fs" else None

        def get_results(self, bid):
            return [{"case_id": "G01", "passed": True}]
    monkeypatch.setitem(sys.modules, "self_improving_ai.eval_store", types.SimpleNamespace(EvalStore=Store))
    monkeypatch.setattr(compare, "_load_local", lambda bid: {"summary": {"local": bid}, "results": []})
    assert compare._load_batch("fs")["results"] == [{"case_id": "G01", "passed": True}]
    assert compare._load_batch("other") == {"summary": {"local": "other"}, "results": []}

    def broken():
        raise RuntimeError("no credentials")
    monkeypatch.setitem(sys.modules, "self_improving_ai.eval_store", types.SimpleNamespace(EvalStore=broken))
    assert compare._load_batch("fs") == {"summary": {"local": "fs"}, "results": []}
