"""Canary rollback: auto-rollback when pass rate drops below threshold."""

import asyncio
import json

import pytest

from self_improving_ai.agents.orchestrator.memory import MemoryStore, OrchestratorMemory
from self_improving_ai.harness.canary import CanaryResult, _best_version, run_canary


def _setup_store(tmp_path, versions=2):
    """Create a MemoryStore with adopted versions and audit entries."""
    store = MemoryStore(tmp_path / "memory")
    for v in range(1, versions + 1):
        mem = OrchestratorMemory()
        gate = {"adopt": True, "mean_gain_pp": v * 3.0, "p_value": 0.01} if v > 1 else {}
        store.adopt(mem, reason=f"test v{v}", gate=gate)
    return store


def test_best_version_picks_highest_gain(tmp_path):
    store = _setup_store(tmp_path, versions=3)
    assert _best_version(store) == 3


def test_best_version_falls_back_without_gate_data(tmp_path):
    store = MemoryStore(tmp_path / "memory")
    store.adopt(OrchestratorMemory(), reason="v1")
    store.adopt(OrchestratorMemory(), reason="v2")
    # No gate data in audit log — should pick the non-active version
    best = _best_version(store)
    assert best == 1  # active is 2, so best fallback is 1


def test_best_version_returns_none_for_empty_store(tmp_path):
    store = MemoryStore(tmp_path / "memory")
    assert _best_version(store) is None


def _patch_canary(monkeypatch, store, pass_rate, num_cases=5):
    """Patch the deferred imports that run_canary uses."""
    monkeypatch.setattr("self_improving_ai.agents.orchestrator.memory.default_store", lambda: store)
    monkeypatch.setattr("self_improving_ai.evaluation.copilot.runner.build_runner", lambda: object())
    monkeypatch.setattr("self_improving_ai.evaluation.copilot.runner.load_golden", lambda: [
        {"id": f"G{i:02d}", "question": f"q{i}", "plan": {"steps": [], "order": "any"}, "split": "dev"}
        for i in range(1, num_cases + 1)])

    async def fake_run_golden(cases, out_dir, **kw):
        out_dir.mkdir(parents=True, exist_ok=True)
        return {"pass_rate": pass_rate, "cases": len(cases)}

    monkeypatch.setattr("self_improving_ai.evaluation.copilot.runner.run_golden", fake_run_golden)


def test_canary_ok_when_above_threshold(tmp_path, monkeypatch):
    store = _setup_store(tmp_path)
    _patch_canary(monkeypatch, store, pass_rate=0.9)

    result = asyncio.run(run_canary(threshold=0.75, out_dir=tmp_path / "out"))
    assert result.action == "ok"
    assert result.pass_rate == 0.9
    assert result.rolled_back_to is None
    assert (tmp_path / "out" / "canary.json").exists()


def test_canary_rollback_when_below_threshold(tmp_path, monkeypatch):
    # 3 versions: v1 (no gate), v2 (gain 6.0), v3 (gain 9.0, active).
    # Best is v3 == active, so canary should roll back to v2 (next best).
    store = _setup_store(tmp_path, versions=3)
    # Manually set active to v3, make v2 the best by giving v3 a lower gain
    # Rewrite: v2 has gain 6.0, v3 has gain 9.0. We need best != active.
    # Simplest: adopt a v4 with no gate data so it becomes active but has no gain score.
    store.adopt(OrchestratorMemory(), reason="v4 regression")
    active_before = store.active_version()
    assert active_before == 4
    _patch_canary(monkeypatch, store, pass_rate=0.4)

    result = asyncio.run(run_canary(threshold=0.75, out_dir=tmp_path / "out"))
    assert result.action == "rollback"
    assert result.rolled_back_to is not None
    assert result.rolled_back_to != active_before
    assert store.active_version() == result.rolled_back_to


def test_canary_no_rollback_flag(tmp_path, monkeypatch):
    store = _setup_store(tmp_path)
    _patch_canary(monkeypatch, store, pass_rate=0.3, num_cases=1)

    active_before = store.active_version()
    result = asyncio.run(run_canary(threshold=0.75, auto_rollback=False, out_dir=tmp_path / "out"))
    assert result.action == "fail"
    assert result.rolled_back_to is None
    assert store.active_version() == active_before


def test_canary_no_active_version(tmp_path, monkeypatch):
    store = MemoryStore(tmp_path / "memory")
    monkeypatch.setattr("self_improving_ai.agents.orchestrator.memory.default_store", lambda: store)

    result = asyncio.run(run_canary(out_dir=tmp_path / "out"))
    assert result.action == "ok"
    assert result.cases_run == 0
