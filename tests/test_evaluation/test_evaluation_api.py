"""Evaluation dashboard API: batches, judge summary, feedback, scenarios and the improvement trigger.

Every test points the router at a temporary batches folder and golden file and swaps the
Firestore store for an in-memory fake, so nothing touches the team's data.
"""

import asyncio
import json

import pytest
from fastapi import HTTPException

from self_improving_ai.dashboard import evaluation as ev
from self_improving_ai.evaluation.copilot import batch as batch_mod


class FakeStore:
    def __init__(self, batches=None, results=None, judgments=None, feedback=None, fail=()):
        self.batches = batches or {}
        self.results = results or {}
        self.judgments = judgments or {}
        self.feedback = feedback or {}
        self.fail = set(fail)
        self.saved_feedback = []
        self.status_updates = []

    def _check(self, name):
        if name in self.fail:
            raise RuntimeError(f"{name} failed")

    def list_batches(self):
        self._check("list_batches")
        return [dict(b) for b in self.batches.values()]

    def get_batch(self, batch_id):
        self._check("get_batch")
        b = self.batches.get(batch_id)
        return dict(b) if b else None

    def get_results(self, batch_id):
        self._check("get_results")
        return [dict(r) for r in self.results.get(batch_id, [])]

    def get_judgments(self, batch_id):
        self._check("get_judgments")
        return dict(self.judgments.get(batch_id, {}))

    def get_feedback(self, batch_id):
        self._check("get_feedback")
        return dict(self.feedback.get(batch_id, {}))

    def save_feedback(self, batch_id, case_id, fb):
        self._check("save_feedback")
        self.saved_feedback.append((batch_id, case_id, fb))

    def get_all_feedback(self):
        self._check("get_all_feedback")
        return {"schema_version": 1, "feedback": self.feedback}

    def update_batch_status(self, batch_id, status, **extra):
        self.status_updates.append((batch_id, status))


GOLDEN = {"cases": [
    {"id": "G01", "category": "calendar", "question": "When is my next meeting with Garcia?",
     "plan": {"steps": [{"tool": "get_upcoming_events"}], "order": "any", "max_calls": 2},
     "facts": [], "split": "dev"},
]}


@pytest.fixture
def env(tmp_path, monkeypatch):
    batches = tmp_path / "batches"
    batches.mkdir()
    golden = tmp_path / "golden.json"
    golden.write_text(json.dumps(GOLDEN), encoding="utf-8")
    monkeypatch.setattr(ev, "BATCHES_DIR", batches)
    monkeypatch.setattr(batch_mod, "BATCHES_DIR", batches)
    monkeypatch.setattr(ev, "GOLDEN_PATH", golden)
    monkeypatch.setattr(ev, "load_golden", lambda: json.loads(golden.read_text())["cases"])
    monkeypatch.setattr(ev, "_get_eval_store", lambda: None)
    monkeypatch.setattr(ev, "_running_tasks", set())
    monkeypatch.setattr(ev, "_batch_cancel", None)
    monkeypatch.setattr(ev, "_improvement_progress", None)
    return batches, golden


def use_store(monkeypatch, store):
    monkeypatch.setattr(ev, "_get_eval_store", lambda: store)


def write_local(batches, batch_id, summary=None, results=None, status=None, judgments=None):
    d = batches / batch_id
    d.mkdir()
    if summary is not None:
        (d / "summary.json").write_text(json.dumps(summary))
    if results is not None:
        (d / "results.json").write_text(json.dumps(results))
    if status is not None:
        (d / "status.json").write_text(json.dumps(status))
    if judgments is not None:
        (d / "judgments.json").write_text(json.dumps(judgments))


def run(coro):
    return asyncio.run(coro)


def status_of(exc_info):
    return exc_info.value.status_code


# --- startup cleanup ---

def test_cleanup_marks_running_batches_stale_locally_and_in_store(env, monkeypatch):
    batches, _ = env
    write_local(batches, "b_run", status={"batch_id": "b_run", "status": "running"})
    write_local(batches, "b_done", status={"batch_id": "b_done", "status": "complete"})
    (batches / "no_status").mkdir()
    store = FakeStore(batches={"b_fs": {"batch_id": "b_fs", "status": "running"},
                               "b_ok": {"batch_id": "b_ok", "status": "complete"}})
    use_store(monkeypatch, store)
    ev._cleanup_orphaned_batches()
    assert json.loads((batches / "b_run/status.json").read_text())["status"] == "stale"
    assert json.loads((batches / "b_done/status.json").read_text())["status"] == "complete"
    assert store.status_updates == [("b_fs", "stale")]


def test_cleanup_survives_store_errors(env, monkeypatch):
    use_store(monkeypatch, FakeStore(fail={"list_batches"}))
    ev._cleanup_orphaned_batches()


# --- batch list ---

def test_list_batches_merges_store_and_local_newest_first(env, monkeypatch):
    batches, _ = env
    write_local(batches, "b_local", summary={"batch_id": "b_local", "status": "complete", "created_at": "2026-12-03"})
    write_local(batches, "b_both", status={"batch_id": "b_both", "status": "running"})
    use_store(monkeypatch, FakeStore(batches={
        "b_both": {"batch_id": "b_both", "status": "complete", "created_at": "2026-12-01"},
        "b_fs": {"batch_id": "b_fs", "status": "complete", "created_at": "2026-12-05"},
    }))
    out = run(ev.list_batches())
    assert [b["batch_id"] for b in out] == ["b_fs", "b_local", "b_both"]
    assert next(b for b in out if b["batch_id"] == "b_both")["status"] == "running"


def test_list_batches_falls_back_to_local_when_store_fails(env, monkeypatch):
    batches, _ = env
    write_local(batches, "b1", summary={"batch_id": "b1", "created_at": "x"})
    use_store(monkeypatch, FakeStore(fail={"list_batches"}))
    assert [b["batch_id"] for b in run(ev.list_batches())] == ["b1"]


# --- single batch ---

def test_get_batch_from_store_attaches_judgments_and_feedback(env, monkeypatch):
    store = FakeStore(
        batches={"b1": {"batch_id": "b1", "status": "complete", "leak_checked": True}},
        results={"b1": [{"case_id": "G01"}, {"case_id": "G02"}]},
        judgments={"b1": {"G01": {"score": 0.9}}},
        feedback={"b1": {"G02": {"rating": "wrong"}}},
    )
    use_store(monkeypatch, store)
    data = run(ev.get_batch("b1"))
    by_id = {r["case_id"]: r for r in data["results"]}
    assert by_id["G01"]["llm_judgment"] == {"score": 0.9}
    assert by_id["G02"]["human_feedback"] == {"rating": "wrong"}
    assert "llm_judgment" not in by_id["G02"]


def test_get_batch_falls_back_to_local_and_reads_local_judgments(env, monkeypatch):
    batches, _ = env
    write_local(batches, "b1", summary={"batch_id": "b1", "leak_checked": True},
                results=[{"case_id": "G01"}, {"case_id": "G02"}], judgments={"G02": {"score": 0.4}})
    use_store(monkeypatch, FakeStore(batches={"b1": {"batch_id": "b1", "status": "running"}},
                                     feedback={"b1": {"G01": {"rating": "correct"}}}))
    data = run(ev.get_batch("b1"))
    by_id = {r["case_id"]: r for r in data["results"]}
    assert by_id["G01"]["human_feedback"] == {"rating": "correct"}
    assert by_id["G02"]["llm_judgment"] == {"score": 0.4}


def test_get_batch_ignores_store_errors_when_enriching_local(env, monkeypatch):
    batches, _ = env
    write_local(batches, "b1", summary={"batch_id": "b1", "leak_checked": True}, results=[{"case_id": "G01"}])
    use_store(monkeypatch, FakeStore(fail={"get_batch", "get_judgments"}))
    assert run(ev.get_batch("b1"))["results"] == [{"case_id": "G01"}]


def test_get_batch_without_local_files_returns_store_summary(env, monkeypatch):
    use_store(monkeypatch, FakeStore(batches={"b1": {"batch_id": "b1", "status": "running", "leak_checked": True}}))
    data = run(ev.get_batch("b1"))
    assert data == {"summary": {"batch_id": "b1", "status": "running", "leak_checked": True}, "results": []}


def test_get_batch_missing_everywhere_is_404(env, monkeypatch):
    with pytest.raises(HTTPException) as exc:
        run(ev.get_batch("nope"))
    assert status_of(exc) == 404
    use_store(monkeypatch, FakeStore())
    with pytest.raises(HTTPException) as exc:
        run(ev.get_batch("nope"))
    assert status_of(exc) == 404


# --- bias backfill ---

def test_bias_backfill_skips_checked_or_empty_batches():
    checked = {"summary": {"leak_checked": True}, "results": [{"case_id": "G01"}]}
    assert ev._with_bias_checks(checked) is checked
    empty = {"summary": {}, "results": []}
    assert ev._with_bias_checks(empty) is empty


def test_bias_backfill_fills_summary_and_leak_stage(env, monkeypatch):
    import self_improving_ai.evaluation.copilot.runner as runner
    seen = {}

    def fake_bias(results, cases_by_id, world, run_date):
        seen.update(cases=sorted(cases_by_id), run_date=run_date)
        results[0]["stages"]["leak"] = 1.0
        results[1]["stages"]["leak"] = 0.0
        return {"leak_checked": True, "leaks": 1}
    monkeypatch.setattr(runner, "bias_from_results", fake_bias)
    monkeypatch.setattr(ev, "_cached_world", lambda: None)
    data = {"summary": {"batch_id": "b1", "created_at": "2026-12-03T18:04:46", "stages": {"tools": 1.0}},
            "results": [{"case_id": "G01", "stages": {}}, {"case_id": "G02", "stages": {}}, {"case_id": "G03"}]}
    out = ev._with_bias_checks(data)
    assert out["summary"]["leaks"] == 1 and out["summary"]["stages"]["leak"] == 0.5
    assert seen == {"cases": ["G01"], "run_date": __import__("datetime").date(2026, 12, 3)}


def test_bias_backfill_handles_bad_dates_and_failures(env, monkeypatch):
    import self_improving_ai.evaluation.copilot.runner as runner
    monkeypatch.setattr(ev, "_cached_world", lambda: None)
    dates = []

    def record(results, cases, world, run_date):
        dates.append(run_date)
        return {"leak_checked": False}
    monkeypatch.setattr(runner, "bias_from_results", record)
    data = {"summary": {"created_at": "not a date"}, "results": [{"case_id": "G01"}]}
    ev._with_bias_checks(data)
    assert dates == [None] and "stages" not in data["summary"]

    def boom(*a):
        raise RuntimeError("world unavailable")
    monkeypatch.setattr(runner, "bias_from_results", boom)
    data = {"summary": {"batch_id": "b1"}, "results": [{"case_id": "G01"}]}
    assert ev._with_bias_checks(data) == {"summary": {"batch_id": "b1"}, "results": [{"case_id": "G01"}]}


def test_cached_world_reuses_data_and_tolerates_failure(monkeypatch):
    import self_improving_ai.evaluation.copilot.runner as runner
    calls = []
    monkeypatch.setattr(ev, "_world_cache", {})
    monkeypatch.setattr(runner, "load_world", lambda: calls.append(1) or {"clients": []})
    assert ev._cached_world() == {"clients": []}
    assert ev._cached_world() == {"clients": []} and len(calls) == 1

    def boom():
        raise RuntimeError("no Firestore")
    monkeypatch.setattr(ev, "_world_cache", {})
    monkeypatch.setattr(runner, "load_world", boom)
    assert ev._cached_world() is None


# --- batch status, run and stop ---

def test_batch_status_reads_local_then_store(env, monkeypatch):
    batches, _ = env
    write_local(batches, "b1", status={"batch_id": "b1", "status": "running", "completed": 3})
    assert run(ev.get_batch_status("b1"))["completed"] == 3
    assert run(ev.get_batch_status("b2"))["status"] == "not_found"
    use_store(monkeypatch, FakeStore(batches={"b2": {"batch_id": "b2"}}))
    assert run(ev.get_batch_status("b2")) == {"batch_id": "b2", "status": "complete"}
    use_store(monkeypatch, FakeStore(fail={"get_batch"}))
    assert run(ev.get_batch_status("b2"))["status"] == "not_found"


def test_run_and_stop_batch(env, monkeypatch):
    started = {}

    async def fake_run_batch(**kwargs):
        started.update(kwargs)
        await asyncio.sleep(10)
    monkeypatch.setattr(batch_mod, "run_batch", fake_run_batch)

    async def go():
        out = await ev.trigger_batch_run(ev.BatchRunRequest(split="hard", label="x"))
        await asyncio.sleep(0)
        with pytest.raises(HTTPException) as busy:
            await ev.trigger_batch_run(ev.BatchRunRequest())
        stopped = await ev.stop_batch_run()
        await asyncio.gather(*list(ev._running_tasks), return_exceptions=True)
        return out, busy.value.status_code, stopped
    out, busy, stopped = run(go())
    assert out["status"] == "started" and busy == 409 and stopped == {"status": "stopped"}
    assert started["split"] == "hard" and started["cancel_event"] is not None
    with pytest.raises(HTTPException) as exc:
        run(ev.stop_batch_run())
    assert status_of(exc) == 404


def test_failed_batch_run_frees_the_slot(env, monkeypatch):
    async def boom(**kwargs):
        raise RuntimeError("orchestrator down")
    monkeypatch.setattr(batch_mod, "run_batch", boom)

    async def go():
        await ev.trigger_batch_run(ev.BatchRunRequest())
        await asyncio.gather(*list(ev._running_tasks), return_exceptions=True)
        await asyncio.sleep(0)
        return ev._batch_cancel, len(ev._running_tasks)
    assert run(go()) == (None, 0)


# --- judge ---

def test_run_judge_unknown_batch_is_404(env):
    with pytest.raises(HTTPException) as exc:
        run(ev.run_judge("missing"))
    assert status_of(exc) == 404


def test_run_judge_saves_judgments_and_reports_complete(env, monkeypatch):
    from self_improving_ai.evaluation.copilot import judge
    import self_improving_ai.evaluation.copilot.runner as runner
    batches, _ = env

    class J:
        def to_dict(self):
            return {"score": 0.8}

    async def fake_judge(results, cases, on_progress=None, errors=None):
        on_progress(1, 1, "G01")
        return {"G01": J()}
    store = FakeStore(batches={"b1": {"batch_id": "b1"}}, results={"b1": [{"case_id": "G01"}, {"case_id": "X99"}]})
    store.saved_judgments = {}
    store.save_judgments = lambda bid, out: store.saved_judgments.update({bid: out})
    use_store(monkeypatch, store)
    monkeypatch.setattr(judge, "judge_batch", fake_judge)
    monkeypatch.setattr(runner, "load_golden", lambda: GOLDEN["cases"])

    async def go():
        await ev.run_judge("b1")
        await asyncio.gather(*list(ev._running_tasks))
        return await ev.get_judge_status()
    status = run(go())
    assert status == {"status": "complete", "batch_id": "b1", "judged": 1, "total": 1, "error": ""}
    assert json.loads((batches / "b1/judgments.json").read_text()) == {"G01": {"score": 0.8}}
    assert store.saved_judgments == {"b1": {"G01": {"score": 0.8}}}


def test_judge_status_is_idle_without_a_run(monkeypatch):
    monkeypatch.setattr(ev, "_judge_progress", None)
    assert run(ev.get_judge_status()) == {"status": "idle"}


def test_judge_summary_aggregates_scores_and_suggestions(env, monkeypatch):
    use_store(monkeypatch, FakeStore(judgments={"b1": {
        "G01": {"score": 0.9, "reasoning_quality": "good", "tool_selection": "optimal",
                "completeness": "complete", "suggestions": ["Pass client_id", "Be brief"]},
        "G02": {"score": 0.5, "reasoning_quality": "good", "tool_selection": "suboptimal",
                "suggestions": [" pass client_id "]},
        "G03": {"reasoning_quality": "poor"},
    }}))
    out = run(ev.get_judge_summary("b1"))
    assert out["cases_judged"] == 3 and out["avg_score"] == pytest.approx(0.7)
    assert (out["min_score"], out["max_score"]) == (0.5, 0.9)
    assert out["reasoning_quality"] == {"good": 2, "poor": 1}
    assert out["completeness"] == {"complete": 1, "unknown": 2}
    assert out["top_suggestions"][0] == {"text": "pass client_id", "count": 2}


def test_judge_summary_reads_local_file_or_404s(env, monkeypatch):
    batches, _ = env
    use_store(monkeypatch, FakeStore(fail={"get_judgments"}))
    with pytest.raises(HTTPException) as exc:
        run(ev.get_judge_summary("b1"))
    assert status_of(exc) == 404
    write_local(batches, "b1", judgments={"G01": {}})
    out = run(ev.get_judge_summary("b1"))
    assert out["cases_judged"] == 1 and out["avg_score"] == 0 and out["min_score"] == 0


# --- per-case results ---

def test_case_result_from_store(env, monkeypatch):
    use_store(monkeypatch, FakeStore(results={"b1": [{"case_id": "G01"}]},
                                     judgments={"b1": {"G01": {"score": 1}}},
                                     feedback={"b1": {"G01": {"rating": "correct"}}}))
    out = run(ev.get_case_result("b1", "G01"))
    assert out == {"case_id": "G01", "llm_judgment": {"score": 1}, "human_feedback": {"rating": "correct"}}


def test_case_result_local_fallback_and_404s(env, monkeypatch):
    batches, _ = env
    use_store(monkeypatch, FakeStore(fail={"get_results"}))
    with pytest.raises(HTTPException) as exc:
        run(ev.get_case_result("b1", "G01"))
    assert status_of(exc) == 404
    write_local(batches, "b1", summary={}, results=[{"case_id": "G01"}], judgments={"G01": {"score": 0.2}})
    assert run(ev.get_case_result("b1", "G01"))["llm_judgment"] == {"score": 0.2}
    with pytest.raises(HTTPException) as exc:
        run(ev.get_case_result("b1", "G99"))
    assert status_of(exc) == 404 and "G99" in exc.value.detail


# --- human feedback ---

def test_feedback_needs_a_store(env):
    body = ev.HumanFeedbackRequest(reviewer="rm", rating="correct")
    with pytest.raises(HTTPException) as exc:
        run(ev.submit_feedback("b1", "G01", body))
    assert status_of(exc) == 503


def test_feedback_is_saved_or_reports_store_failure(env, monkeypatch):
    store = FakeStore()
    use_store(monkeypatch, store)
    body = ev.HumanFeedbackRequest(reviewer="rm", rating="wrong", notes="missed the date")
    assert run(ev.submit_feedback("b1", "G01", body)) == {"status": "saved"}
    (bid, cid, fb), = store.saved_feedback
    assert (bid, cid, fb["rating"], fb["notes"]) == ("b1", "G01", "wrong", "missed the date") and fb["submitted_at"]
    use_store(monkeypatch, FakeStore(fail={"save_feedback"}))
    with pytest.raises(HTTPException) as exc:
        run(ev.submit_feedback("b1", "G01", body))
    assert status_of(exc) == 500


def test_all_feedback_falls_back_to_empty(env, monkeypatch):
    empty = {"schema_version": 1, "feedback": {}}
    assert run(ev.get_all_feedback()) == empty
    use_store(monkeypatch, FakeStore(fail={"get_all_feedback"}))
    assert run(ev.get_all_feedback()) == empty
    use_store(monkeypatch, FakeStore(feedback={"b1": {}}))
    assert run(ev.get_all_feedback())["feedback"] == {"b1": {}}


# --- compare ---

def test_compare_missing_batch_is_404(env, monkeypatch):
    from self_improving_ai.evaluation.copilot import compare
    monkeypatch.setattr(compare, "_load_batch", lambda bid: (_ for _ in ()).throw(FileNotFoundError(bid)))
    with pytest.raises(HTTPException) as exc:
        run(ev.compare_batches("a", "b"))
    assert status_of(exc) == 404


# --- improvement ---

def test_improvement_reports_arms_and_gate(env, monkeypatch):
    from self_improving_ai.evaluation.copilot import improve
    import self_improving_ai.evaluation.copilot.runner as runner
    got = {}

    async def fake_improve(cases, out_dir, *, repeats, cycles, concurrency, timeout_s, on_progress):
        got.update(cases=[c["id"] for c in cases], repeats=repeats, cycles=cycles)
        on_progress({"phase": "cycle", "cycle": 1})
        return {"final": "hand_fixes",
                "arms": {"baseline": {"dev_pass": 0.8, "holdout_pass": 0.82, "extra": 1}},
                "cycles": [{"cycle": 1, "applied": ["note"], "gate": {"adopt": False}, "decision": "rejected"}]}
    monkeypatch.setattr(improve, "run_improvement", fake_improve)
    monkeypatch.setattr(runner, "load_golden", lambda: GOLDEN["cases"] + [{"id": "S1", "slow": True}])

    async def go():
        await ev.trigger_improvement(ev.ImprovementRequest(cycles=1, repeats=3))
        await asyncio.gather(*list(ev._running_tasks))
        return await ev.get_improvement_status()
    status = run(go())
    assert got == {"cases": ["G01"], "repeats": 3, "cycles": 1}
    assert status["status"] == "complete" and status["result"]["final_arm"] == "hand_fixes"
    assert status["result"]["arms"] == {"baseline": {"dev_pass": 0.8, "holdout_pass": 0.82}}
    assert status["result"]["cycles"][0]["decision"] == "rejected"


def test_improvement_failure_and_busy_states(env, monkeypatch):
    from self_improving_ai.evaluation.copilot import improve
    import self_improving_ai.evaluation.copilot.runner as runner

    async def boom(*a, **k):
        raise RuntimeError("quota")
    monkeypatch.setattr(improve, "run_improvement", boom)
    monkeypatch.setattr(runner, "load_golden", lambda: GOLDEN["cases"])
    assert run(ev.get_improvement_status()) == {"status": "idle"}

    async def go():
        await ev.trigger_improvement(ev.ImprovementRequest())
        await asyncio.gather(*list(ev._running_tasks))
        return await ev.get_improvement_status()
    assert run(go()) == {"status": "failed", "phase": "error"}
    ev._running_tasks.add(object())
    with pytest.raises(HTTPException) as exc:
        run(ev.trigger_improvement(ev.ImprovementRequest()))
    assert status_of(exc) == 409


# --- scenarios ---

def scenario(**over):
    base = dict(id="G99", category="calendar", question="Next meeting with Patel?",
                plan_steps=[ev.PlanStep(tool="get_upcoming_events", args={"client_id": "CLI-005"})],
                facts=[ev.FactSpec(type="next_event", why="calendar", client_id="CLI-005")])
    base.update(over)
    return ev.ScenarioRequest(**base)


def test_scenario_list_and_options(env):
    assert run(ev.list_scenarios())["count"] == 1
    opts = run(ev.get_scenario_options())
    assert "get_upcoming_events" in opts["tools"] and opts["splits"] == ["dev", "holdout"]


def test_create_update_delete_scenario(env):
    _, golden = env
    created = run(ev.create_scenario(scenario(difficulty="hard", forbidden_tools=["get_recent_emails"])))
    case = created["case"]
    assert case["plan"]["steps"] == [{"tool": "get_upcoming_events", "args": {"client_id": "CLI-005"}}]
    assert case["difficulty"] == "hard" and case["plan"]["forbidden"] == ["get_recent_emails"]
    assert [c["id"] for c in json.loads(golden.read_text())["cases"]] == ["G01", "G99"]

    updated = run(ev.update_scenario("G99", scenario(question="Next Patel meeting?",
                                                    plan_steps=[ev.PlanStep(tool=["get_upcoming_events"])])))
    assert "difficulty" not in updated["case"] and updated["case"]["plan"]["steps"] == [{"tool": ["get_upcoming_events"]}]
    assert json.loads(golden.read_text())["cases"][1]["question"] == "Next Patel meeting?"

    assert run(ev.delete_scenario("G99")) == {"status": "deleted", "id": "G99"}
    assert [c["id"] for c in json.loads(golden.read_text())["cases"]] == ["G01"]
    with pytest.raises(HTTPException) as exc:
        run(ev.delete_scenario("G99"))
    assert status_of(exc) == 404


def test_scenario_validation_lists_every_problem(env):
    bad = scenario(id="G01", category="nope", split="train", difficulty="extreme", plan_order="random",
                   question="  ", plan_steps=[ev.PlanStep(tool=["get_upcoming_events", "rm_rf"])],
                   facts=[ev.FactSpec(type="vibes", why="x")], forbidden_tools=["teleport"])
    with pytest.raises(HTTPException) as exc:
        run(ev.create_scenario(bad))
    errors = exc.value.detail["errors"]
    assert status_of(exc) == 422 and len(errors) == 9
    assert any("already exists" in e for e in errors) and any("rm_rf" in e for e in errors)
    with pytest.raises(HTTPException) as exc:
        run(ev.create_scenario(scenario(plan_steps=[])))
    assert exc.value.detail["errors"] == ["At least one plan step is required"]


def test_update_scenario_checks_ids(env):
    with pytest.raises(HTTPException) as exc:
        run(ev.update_scenario("G01", scenario(id="G02")))
    assert status_of(exc) == 400
    with pytest.raises(HTTPException) as exc:
        run(ev.update_scenario("G99", scenario()))
    assert status_of(exc) == 422 and "not found" in exc.value.detail["errors"][0]
