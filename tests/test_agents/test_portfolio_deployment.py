"""Regression checks for fresh Portfolio deployments using synthetic Firestore data."""
import json
from pathlib import Path
from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient

from self_improving_ai.agents.portfolio import demo, learning
from self_improving_ai.agents.portfolio.application import calculate_for_client
from self_improving_ai.agents.portfolio.preference_learning.adapter import PortfolioParser
from self_improving_ai.dashboard.app import app
from self_improving_ai.tools.portfolio import holdings
from self_improving_ai.tools.portfolio.allocation import calculate_allocation_drift
from self_improving_ai.tools.portfolio.projection import project_financial_goal
from self_improving_ai.tools.portfolio.risk import estimate_portfolio_risk
from self_improving_ai.tools.portfolio.scenarios import get_portfolio_scenarios

ROOT = Path(__file__).resolve().parents[2]
NEW_ACCOUNTS = json.loads((ROOT / "scripts/demo_client_accounts.json").read_text(encoding="utf-8"))


@pytest.fixture
def fresh(tmp_path, monkeypatch):
    monkeypatch.setenv("SIA_PORTFOLIO_LEARNING_DIR", str(tmp_path))
    monkeypatch.delenv("SIA_PORTFOLIO_LEARNER_FACTORY", raising=False)
    monkeypatch.delenv("SIA_PORTFOLIO_DEMO_SEED", raising=False)
    rows = {}
    for cid, name, stock, bonds in (("CLI-001", "Garcia Family", 117200, 29550),
                                    ("CLI-002", "Thompson Trust", 30800, 111900)):
        rows[cid] = {"client_id": cid, "profile": {"name": name}, "accounts": [{
            "account_id": "ACC-" + cid[4:] + "A",
            "holdings": [{"ticker": "VTSAX", "market_value": stock},
                         {"ticker": "BND", "market_value": bonds}]}]}
    for cid, accounts in NEW_ACCOUNTS.items():
        rows[cid] = {"client_id": cid, "profile": {"name": cid}, "accounts": accounts}
    monkeypatch.setattr(holdings, "load_households", lambda: list(rows.values()))
    store = MagicMock()
    docs = []
    for cid in demo.HOUSEHOLDS:
        doc = MagicMock(id=cid, exists=True)
        doc.to_dict.return_value = rows[cid]
        docs.append(doc)
    store.db.get_all.return_value = docs
    monkeypatch.setattr(demo, "ClientStore", lambda: store)
    return rows


@pytest.mark.parametrize("cid", [f"CLI-{i:03}" for i in range(6, 14)])
def test_all_added_households_and_accounts(fresh, cid):
    assert get_portfolio_scenarios(cid)["status"] == "success"
    total = holdings.get_holdings(cid)["total_market_value"]
    assert project_financial_goal(cid, num_simulations=20)["initial_value"] == total
    for account in [""] + [a["account_id"] for a in fresh[cid]["accounts"]]:
        for target in (None, .34):
            allocation = calculate_allocation_drift(cid, account, target)
            risk = estimate_portfolio_risk(cid, account, target)
            assert allocation["status"] == risk["status"] == "success"
            assert risk["scenario_comparison"]["status"] == "success"
            assert sum(risk["weights"].values()) == pytest.approx(1)
            classes = allocation["asset_classes"]
            assert sum(r["hypothetical_adjustment_usd"] for r in classes.values()) == pytest.approx(0, abs=1e-8)
            if target is not None:
                assert classes["stock"]["target_weight"] == target
                assert risk["scenario_comparison"]["weights"]["stock"] == target


def test_smith_manual_trial_and_mixed_funds(fresh):
    result = calculate_for_client("allocation", {"client_id": "CLI-007", "target_stock_weight": .34},
                                  "CLI-007", {"parameter_sources": {"target_stock_weight": "manual"}})
    assert result["learning"]["status"] == "connected"
    assert result["result"]["total_market_value"] == 114750
    assert result["result"]["asset_classes"]["stock"]["hypothetical_adjustment_usd"] == pytest.approx(-61135)
    assert result["result"]["personalized_analysis"]["score_used"] == 50
    assert learning.Journal().view("CLI-007")["context"]["working_risk_index"]["effective"] < 50
    mixed = calculate_allocation_drift("CLI-012")
    assert mixed["asset_classes"]["stock"]["market_value"] == pytest.approx(35000 + 95400 * .65)
    assert "VGSTX" in mixed["warnings"][0]
    cash = estimate_portfolio_risk("CLI-013", "ACC-013C")
    assert cash["weights"]["cash"] == 1
    assert cash["annual_volatility"] == cash["annual_expected_return"] == 0
    assert "VMFXX" in project_financial_goal("CLI-013", num_simulations=20)["warnings"][0]


def test_future_unknown_assets_are_reported(fresh):
    fresh["CLI-001"]["accounts"][0]["holdings"][0]["ticker"] = "UNKNOWN"
    for tool in (calculate_allocation_drift, estimate_portfolio_risk, project_financial_goal):
        error = tool("CLI-001")["error"]
        assert error["code"] == "UNCLASSIFIED_ASSET" and "UNKNOWN" in error["message"]


def test_clean_setup_and_opt_out(fresh, monkeypatch):
    journal = learning.Journal()
    assert journal.view("CLI-001")["context"]["working_risk_index"]["effective"] == 50
    monkeypatch.setenv("SIA_PORTFOLIO_LEARNER_FACTORY", "")
    assert journal.view("CLI-001")["status"] == "connected"
    demo.initialize_demo()
    assert journal.rows("CLI-001") == []
    monkeypatch.setenv("SIA_PORTFOLIO_LEARNER_FACTORY", "off")
    monkeypatch.setenv("SIA_PORTFOLIO_DEMO_SEED", "1")
    demo.initialize_demo()
    assert journal.view("CLI-001")["status"] == "waiting_for_module"
    assert journal.rows("CLI-001") == []


def test_image_defaults_bootstrap_and_restart(fresh, monkeypatch):
    dockerfile = (ROOT / "Dockerfile").read_text()
    for key, value in (("SIA_PORTFOLIO_LEARNER_FACTORY", learning.DEFAULT_FACTORY),
                       ("SIA_PORTFOLIO_DEMO_SEED", "1")):
        assert f"ENV {key}={value}" in dockerfile
        monkeypatch.setenv(key, value)
    with TestClient(app) as api:
        for cid, count, focus in (("CLI-001", 7, "downside"), ("CLI-002", 3, "upside")):
            view = api.get(f"/api/portfolio/learning/{cid}").json()
            assert view["status"] == "connected" and view["pending_count"] == 0
            assert view["total_events"] == count
            assert all(e["score_effects"] for e in view["events"])
            run = api.post("/api/portfolio/execute", json={
                "client_id": cid, "task": "allocation", "target_stock_weight": .60}).json()
            assert run["result"]["personalized_analysis"]["focus"] == focus
        assert api.get("/api/portfolio/learning/CLI-007").json()["total_events"] == 0
    journal = learning.Journal()
    assert isinstance(journal.adapter().learner.parser, PortfolioParser)
    before = journal.rows("CLI-001")
    journal.clear("CLI-002", 0)
    learning.adapter_for.cache_clear()
    with TestClient(app):
        assert journal.rows("CLI-001") == before
        assert journal.view("CLI-002")["total_events"] == 0
        assert journal.view("CLI-002")["generation"] == 1


def test_seed_protects_adjustments_and_identity(fresh):
    journal = learning.Journal()
    journal.calibrate("CLI-001", 74, 0, 0, mode="fixed")
    fresh["CLI-002"]["profile"]["name"] = "Different family"
    assert demo.seed() == []
    assert journal.view("CLI-001")["context"]["working_risk_index"]["effective"] == 74
    assert not journal.rows("CLI-002")


def test_seed_never_publishes_partial_history(fresh, monkeypatch):
    with monkeypatch.context() as broken:
        broken.setattr(demo, "execute_task", lambda *_: {"status": "error"})
        with pytest.raises(RuntimeError):
            demo.seed()
    journal = learning.Journal()
    assert not journal.rows("CLI-001")
    assert demo.seed() == ["CLI-001", "CLI-002"]
    assert demo.seed() == []
    assert journal.view("CLI-001")["total_events"] == 7


def test_demo_does_not_replace_existing_user_history_or_duplicate_other_profiles(fresh):
    run = calculate_for_client("holdings", {"client_id": "CLI-001"}, "CLI-001",
                               {"event_id": "advisor-existing"})
    assert run["status"] == "success"
    journal = learning.Journal()
    before = journal.rows("CLI-001")
    assert demo.seed() == ["CLI-002"]
    assert journal.rows("CLI-001") == before
    assert demo.seed() == []
    assert journal.view("CLI-002")["total_events"] == 3


def test_missing_accounts_do_not_break_another_client(fresh):
    from self_improving_ai.agents.portfolio.application import require_matching_message

    fresh["CLI-007"].pop("accounts")
    require_matching_message("Show current holdings.", "CLI-001")
    assert calculate_allocation_drift("CLI-001")["status"] == "success"
    assert calculate_allocation_drift("CLI-007")["error"]["code"] == "MISSING_ACCOUNTS"


def test_seed_failure_is_isolated_to_the_affected_household(fresh, monkeypatch):
    fresh["CLI-001"]["accounts"][0]["holdings"][0]["ticker"] = "NOT_CONFIGURED"
    monkeypatch.setenv("SIA_PORTFOLIO_DEMO_SEED", "1")
    demo.initialize_demo()
    assert not learning.Journal().rows("CLI-001")
    assert learning.Journal().view("CLI-002")["total_events"] == 3


def test_single_snapshot_per_calculation(fresh, monkeypatch):
    fetch = MagicMock(return_value=list(fresh.values()))
    monkeypatch.setattr(holdings, "load_households", fetch)
    calculate_for_client("risk", {"client_id": "CLI-007"}, "CLI-007", {})
    fetch.assert_called_once_with()
    calculate_for_client("holdings", {"client_id": "CLI-012"}, "CLI-012", {})
    assert fetch.call_count == 2
