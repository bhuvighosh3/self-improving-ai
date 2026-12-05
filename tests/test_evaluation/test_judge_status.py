"""A judge run that fails must end with a status the page can stop on, not vanish."""

import asyncio

from self_improving_ai.evaluation.copilot import judge


def test_judge_errors_are_collected(monkeypatch):
    async def boom(*a, **k):
        raise RuntimeError("404 model not found")
    monkeypatch.setattr(judge, "_get_genai_client", lambda: None)
    monkeypatch.setattr(judge, "judge_case", boom)
    errors = []
    out = asyncio.run(judge.judge_batch([{"case_id": "G01"}], {"G01": {"id": "G01"}}, errors=errors))
    assert out == {} and errors == ["G01: 404 model not found"]


def test_failed_judge_run_reports_failure(monkeypatch):
    from self_improving_ai.dashboard import evaluation as ev

    async def nothing(results, cases, on_progress=None, errors=None):
        errors.append("G01: 404 model not found")
        return {}
    monkeypatch.setattr(ev, "_get_eval_store", lambda: None)
    monkeypatch.setattr(ev, "_load_batch_local", lambda bid: {"summary": {}, "results": [{"case_id": "G01"}]})
    monkeypatch.setattr(judge, "judge_batch", nothing)
    monkeypatch.setattr(ev, "load_golden", lambda: [{"id": "G01"}], raising=False)
    import self_improving_ai.evaluation.copilot.runner as runner
    monkeypatch.setattr(runner, "load_golden", lambda: [{"id": "G01"}])

    async def go():
        await ev.run_judge("b1")
        await asyncio.gather(*list(ev._running_tasks))
        return await ev.get_judge_status()
    status = asyncio.run(go())
    assert status["status"] == "failed" and status["batch_id"] == "b1" and "404" in status["error"]
