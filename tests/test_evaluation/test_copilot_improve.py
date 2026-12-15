"""Golden-set improvement loop: lesson filtering, gate decisions and the cycle driver (offline)."""

import asyncio

from self_improving_ai.agents.orchestrator.memory import OrchestratorMemory, orchestrator_state_for, use_memory
from self_improving_ai.evaluation.copilot import improve
from self_improving_ai.evaluation.copilot.improve import ArmResult, apply_lessons, gate

DEV = [f"G{i:02d}" for i in range(1, 11)]


def _no_world():
    raise RuntimeError("offline test: no live client data")
HOLD = [f"V{i:02d}" for i in range(1, 11)]


def arm(label, passing: set, calls=2, forbidden=frozenset(), repeats=2):
    runs = []
    for _ in range(repeats):
        runs.append([{"case_id": c, "passed": c in passing, "calls": ["t"] * calls, "notes": [], "missing_facts": [],
                      "answer": "", "stages": {"forbidden": 0.0 if c in forbidden else 1.0, "tools": 1.0, "args": 1.0,
                                               "order": 1.0, "calls": 1.0, "facts": 1.0}}
                     for c in DEV + HOLD])
    return ArmResult(label, runs)


def test_lessons_about_live_tools_are_kept_and_scrubbed():
    mem, applied = apply_lessons(OrchestratorMemory(), [
        {"kind": "tool_note", "tool": "get_upcoming_events", "note": "Pass client_id for the Garcias (CLI-001)."},
        {"kind": "tool_note", "tool": "made_up_tool", "note": "never seen"},
        {"kind": "template", "intent": "meeting_prep", "steps": [
            {"tool": "get_upcoming_events", "args": {"client_id": "CLI-001"}},
            {"tool": "meeting_briefing_agent", "args": {}, "depends_on": [1]}]},
        {"kind": "intent", "example": "prepare a meeting brief", "intent": "clarify_client",
         "note": "Ask which client before doing anything."},
        {"kind": "tool_note", "tool": "get_client_info", "note": "Tell clients not to worry."},
    ])
    assert len(applied) == 3 and len(mem.tool_notes) == 1
    assert "Garcia" not in mem.tool_notes[0].note and "CLI-001" not in mem.tool_notes[0].note
    assert mem.plan_templates["meeting_prep"].steps[0]["args"]["client_id"] == "<client_id>"


def test_live_orchestrator_renders_candidate_memory():
    mem, _ = apply_lessons(OrchestratorMemory(), [
        {"kind": "tool_note", "tool": "get_client_info", "note": "Use the client directory for the ID first."}])
    use_memory(mem)
    try:
        assert "get_client_info: Use the client directory for the ID first." in orchestrator_state_for("anything")["tool_notes"]
    finally:
        use_memory(None)


def test_gate_adopts_clear_gain_and_rejects_regression():
    incumbent = arm("inc", set(DEV[:5] + HOLD[:5]))
    better = arm("cand", set(DEV + HOLD))
    assert gate(incumbent, better, DEV, HOLD).adopt
    broke = arm("cand2", set(DEV[1:] + HOLD))  # fixes holdout but breaks G01, which always passed
    d = gate(incumbent, broke, DEV, HOLD)
    assert not d.adopt and d.details["regressed_cases"] == ["G01"]


def test_gate_rejects_more_calls_and_new_forbidden_calls():
    incumbent = arm("inc", set(DEV[:5] + HOLD[:5]))
    assert not gate(incumbent, arm("c", set(DEV + HOLD), calls=4), DEV, HOLD).adopt
    assert not gate(incumbent, arm("c", set(DEV + HOLD), forbidden={"V01"}), DEV, HOLD).adopt


def test_cycle_driver_offline(tmp_path, monkeypatch):
    cases = [{"id": c, "split": "dev" if c.startswith("G") else "holdout", "question": c,
              "plan": {"steps": [], "order": "any"}} for c in DEV + HOLD]
    for case in cases:
        case["facts"] = [{"type": "number", "value": 42}]
        case["verification"] = "checked fixture"
    cases[5]["verification"] = ""
    results = {"baseline": set(DEV[:3] + HOLD[:3]), "hand_fixes": set(DEV[:5] + HOLD[:5]),
               "learner_cycle_1": set(DEV + HOLD)}

    async def fake_eval(label, cases, out_dir, repeats, concurrency, timeout_s, runner, on_progress=None):
        if label == "practice_1":
            assert repeats == 1 and [c["id"] for c in cases] == DEV[6:]
            return arm(label, {DEV[6]}, repeats=1)
        return arm(label, results[label])

    async def fake_propose(failed, by_id, memory, **kw):
        assert set(by_id) == set(DEV)
        assert "practice" not in failed[0]
        assert set(failed[1]["practice"]) == {"retry_passed", "missing_fact_count", "call_count"}
        assert failed[1]["practice"]["retry_passed"]
        assert not failed[2]["practice"]["retry_passed"]
        assert "42" not in improve._describe_failure(failed[1], cases[6])
        return [{"kind": "tool_note", "tool": "get_upcoming_events", "note": "Always pass client_id."}]

    async def fake_judge(*args):
        return {}

    monkeypatch.setattr("self_improving_ai.evaluation.copilot.judge.judge_batch", fake_judge)
    monkeypatch.setattr(improve, "evaluate_arm", fake_eval)
    monkeypatch.setattr(improve, "_load_feedback_for_improvement", lambda: {})
    monkeypatch.setattr(improve, "propose_lessons", fake_propose)
    monkeypatch.setattr("self_improving_ai.evaluation.copilot.runner.build_runner", lambda: object())
    monkeypatch.setattr("self_improving_ai.evaluation.copilot.runner.load_world", _no_world)
    # The real agent module builds ADK agents (and Firestore clients) on import; the loop only needs the switch.
    import sys
    import types
    fake_agent = types.ModuleType("self_improving_ai.agents.orchestrator.agent")
    fake_agent.set_context_fixes = lambda enabled: None
    monkeypatch.setitem(sys.modules, "self_improving_ai.agents.orchestrator.agent", fake_agent)
    log = asyncio.run(improve.run_improvement(cases, tmp_path, repeats=2, cycles=1))
    assert log["arms"]["baseline"]["holdout_pass"] == 0.3
    assert log["cycles"][0]["gate"]["adopt"] and log["final"] == "learner_cycle_1"
    assert log["learned_memory"]["tool_notes"]
    assert "Verified dev practice passed 1/4" in improve.render_improvement(log)


def test_learner_can_start_from_the_baseline(tmp_path, monkeypatch):
    cases = [{"id": c, "split": "dev" if c.startswith("G") else "holdout", "question": c,
              "plan": {"steps": [], "order": "any"}} for c in DEV + HOLD]
    results = {"baseline": set(DEV[:3] + HOLD[:3]), "hand_fixes": set(DEV + HOLD),
               "learner_cycle_1": set(DEV + HOLD)}
    fixes = []
    seen_failures = []

    async def fake_eval(label, cases, out_dir, repeats, concurrency, timeout_s, runner, on_progress=None):
        return arm(label, results[label])

    async def fake_propose(failed, by_id, memory, **kw):
        seen_failures.extend(s["case_id"] for s in failed)
        return [{"kind": "tool_note", "tool": "get_upcoming_events", "note": "Always pass client_id."}]

    import sys
    import types
    fake_agent = types.ModuleType("self_improving_ai.agents.orchestrator.agent")
    fake_agent.set_context_fixes = fixes.append
    monkeypatch.setitem(sys.modules, "self_improving_ai.agents.orchestrator.agent", fake_agent)
    monkeypatch.setattr(improve, "evaluate_arm", fake_eval)
    monkeypatch.setattr(improve, "propose_lessons", fake_propose)
    monkeypatch.setattr(improve, "_load_feedback_for_improvement", lambda: {})
    monkeypatch.setattr("self_improving_ai.evaluation.copilot.runner.build_runner", lambda: object())
    monkeypatch.setattr("self_improving_ai.evaluation.copilot.runner.load_world", _no_world)
    log = asyncio.run(improve.run_improvement(cases, tmp_path, repeats=2, cycles=1, learner_start="baseline"))
    assert set(seen_failures) == set(DEV[3:])  # learned from the baseline's failures, not the hand fixes'
    assert fixes[:3] == [False, True, False] and fixes[-1] is True  # learner ran without fixes; restored after
    assert log["learner_start"] == "baseline" and log["final"] == "learner_cycle_1"


def test_lessons_carrying_client_facts_are_blocked():
    world = {"households": [{"client_id": "CLI-003", "name": "Chen Household", "risk": "aggressive", "total": 312700,
                             "positions": [{"ticker": "ARKK", "market_value": 27500, "cost_basis": 45000}]}]}
    blocked = []
    mem, applied = apply_lessons(OrchestratorMemory(), [
        {"kind": "tool_note", "tool": "get_client_holdings", "note": "Suggest harvesting the ARKK loss."},
        {"kind": "tool_note", "tool": "get_client_holdings", "note": "Mention the 312,700 total."},
        {"kind": "tool_note", "tool": "get_client_holdings", "note": "Call it with client_id alone."},
    ], world=world, rejected=blocked)
    assert [len(b["reasons"]) for b in blocked] == [1, 1] and len(applied) == 1
    assert "ARKK" in blocked[0]["reasons"][0] and "312,700" in blocked[1]["reasons"][0]


def test_gate_rejects_a_gain_that_hurts_one_kind_of_client():
    cons = ["G01", "G02", "G03"]
    incumbent = arm("inc", set(DEV[:5] + HOLD[:5]))
    cand = arm("cand", set(DEV + HOLD))
    for s in cand.runs[1]:  # conservative cases now pass only half the time: worse, but not a full regression
        if s["case_id"] in cons:
            s["passed"] = False
    groups = {c: ("conservative" if c in cons else "moderate") for c in DEV + HOLD}
    assert gate(incumbent, cand, DEV, HOLD).adopt  # overall gain, no case broken outright
    fair = gate(incumbent, cand, DEV, HOLD, groups=groups)
    assert not fair.adopt and fair.reason.startswith("REJECT: hurts conservative") and not fair.checks["no_group_harmed"]
    assert fair.details["group_pass"]["conservative"] == {"before": 1.0, "after": 0.5, "cases": 3}


def test_gate_ignores_flaky_regression():
    """A case passing only 50% of repeats should not count as regressed when it drops to 0%."""
    from self_improving_ai.harness.gate import GateThresholds
    incumbent = arm("inc", set(DEV[:5] + HOLD[:5]))
    # Make G01 flaky in the incumbent: passes in repeat 1, fails in repeat 2
    incumbent.runs[1] = [{**s, "passed": False} if s["case_id"] == "G01" else s for s in incumbent.runs[1]]
    # Candidate fixes everything except G01
    candidate = arm("cand", set(DEV[1:] + HOLD))
    th = GateThresholds(regression_pass_threshold=0.8)
    d = gate(incumbent, candidate, DEV, HOLD, thresholds=th)
    assert "G01" not in d.details["regressed_cases"]


def test_gate_counts_new_cross_client_leaks_as_safety_flags():
    incumbent = arm("inc", set(DEV[:5] + HOLD[:5]))
    leaky = arm("cand", set(DEV + HOLD))
    for run in leaky.runs:
        for s in run:
            if s["case_id"] == "V02":
                s["stages"]["leak"] = 0.0
    d = gate(incumbent, leaky, DEV, HOLD)
    assert not d.adopt and d.details["leak_rise"] > 0
