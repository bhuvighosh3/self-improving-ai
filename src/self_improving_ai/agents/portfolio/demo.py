"""Install synthetic rehearsal records without changing shared client documents."""
from __future__ import annotations

import logging
import os
import sqlite3
from pathlib import Path
from tempfile import TemporaryDirectory

from self_improving_ai.client_store import ClientStore
from self_improving_ai.tools.portfolio.holdings import household_snapshot

from .learning import DEFAULT_FACTORY, Journal, event_from, learner_factory, record_finish
from .preference_learning.adapter import create_adapter
from .preference_learning.parser import FixtureParser
from .service import execute_task

log = logging.getLogger(__name__)

CONSERVATIVE = "The client is very conservative overall and is unwilling to accept large losses."
LOSS_LIMIT = "Keep the hypothetical portfolio loss below $17,000 under a 20% stock shock."
GROWTH = "The client is willing to accept more volatility in exchange for higher long-term returns."

# Operations in the same group share a round. The recorded notes have exact,
# scripted interpretations so this rehearsal requires no model credentials.
DEMO = (
    ("CLI-001", "garcia-trial-60", "garcia-ratio", "allocation", 0.60),
    ("CLI-001", "garcia-trial-95", "garcia-ratio", "allocation", 0.95),
    ("CLI-001", "garcia-trial-60-again", "garcia-ratio", "allocation", 0.60),
    ("CLI-001", "garcia-willingness", "garcia-note", "note", CONSERVATIVE),
    ("CLI-001", "garcia-loss-limit", "garcia-budget", "note", LOSS_LIMIT),
    ("CLI-001", "garcia-explores-growth", "garcia-second-round", "allocation", 0.95),
    ("CLI-001", "garcia-holdings", "garcia-second-round", "holdings", None),
    ("CLI-002", "thompson-holdings", "thompson-round", "holdings", None),
    ("CLI-002", "thompson-willingness", "thompson-note", "note", GROWTH),
    ("CLI-002", "thompson-risk", "thompson-round", "risk", 0.65),
)
PREFIX = "portfolio-demo-v1-"
HOUSEHOLDS = {"CLI-001": "Garcia Family", "CLI-002": "Thompson Trust"}


def interpretation(text, kind, dimension, value, reason, **extra):
    return {"kind": kind, "dimension": dimension, "value": value, "assertion": "affirmed",
            "scope": None, "evidence_text": text, "reason": reason, **extra}


def _fixture_parser():
    return FixtureParser({
        CONSERVATIVE: [interpretation(CONSERVATIVE, "explicit_statement", "risk_tilt", "conservative",
                                     "The advisor directly describes the client's overall willingness to take risk.",
                                     risk_basis="declared_attitude", risk_intensity="strong")],
        LOSS_LIMIT: [interpretation(LOSS_LIMIT, "constraint", "constraint", "max_loss_limit",
                                   "The advisor supplied an explicit hypothetical loss limit.")],
        GROWTH: [interpretation(GROWTH, "explicit_statement", "risk_tilt", "growth",
                               "The advisor describes the client's trade-off between risk and expected return.",
                               risk_basis="risk_return_tradeoff")],
    })


def _build(directory, client):
    # Only the temporary learner sees scripted notes. The live parser never changes.
    adapter = create_adapter(workspace_dir=directory / "learner")
    adapter.learner.parser = _fixture_parser()
    journal = Journal(directory, adapter=adapter)
    for owner, key, group, task, value in DEMO:
        if client != owner:
            continue
        event_id = PREFIX + key
        meta = {"event_id": event_id, "evidence_group_id": PREFIX + group}
        if task == "note":
            event = event_from(client, "client_statement", {}, {**meta, "text_source": "manual"},
                               value, "advisor_note")
            run = {"run_id": event_id, "status": "success", "mode": "client_note",
                   "result": {"status": "success", "message": "Synthetic rehearsal note."}}
        else:
            args = {"client_id": client}
            if value is not None:
                args["target_stock_weight"] = value
                meta["parameter_sources"] = {"target_stock_weight": "manual"}
            event = event_from(client, "allocation_drift" if task == "allocation" else task, args, meta)
            run = execute_task(task, args)
        row = journal.begin(client, event_id, {k: v for k, v in event.items() if k != "occurred_at"})
        event["occurred_at"] = row["created"]
        if run["status"] != "success" or record_finish(journal, event, run)["learning"]["status"] != "connected":
            raise RuntimeError(f"Could not prepare demo operation {key}.")
    view = journal.view(client)
    if (view["total_events"] != sum(row[0] == client for row in DEMO)
            or view["review_count"] or view["pending_count"]
            or not (view.get("context") or {}).get("working_risk_index")):
        raise RuntimeError(f"Incomplete demo history for {client}.")
    return journal


def _untouched(db, client):
    return not any(db.execute(f"SELECT 1 FROM {table} WHERE client=? LIMIT 1", (client,)).fetchone()
                   for table in ("requests", "deliveries", "risk_calibrations", "learning_resets",
                                 "portfolio_learner.events", "portfolio_learner.profiles",
                                 "portfolio_learner.retractions"))


def _install(journal, staged, client):
    # Publish both stores atomically, checking again for a concurrent edit or reset.
    with journal.db() as db:
        journal.adapter().attach_reset_storage(db)
        db.execute("ATTACH DATABASE ? AS demo", (str(staged.path),))
        db.execute("ATTACH DATABASE ? AS demo_learner", (str(staged.adapter().learner.db),))
        db.execute("BEGIN IMMEDIATE")
        if not _untouched(db, client):
            return False
        db.execute("INSERT INTO requests SELECT * FROM demo.requests WHERE client=?", (client,))
        # Allocate fresh UNI numbers in the destination, preserving the order of both revisions.
        columns = "client,event,revision,kind,payload,status,response,processed_at"
        db.execute(f"INSERT INTO deliveries({columns}) SELECT {columns} FROM demo.deliveries "
                   "WHERE client=? ORDER BY seq", (client,))
        for table in ("events", "profiles"):
            db.execute(f"INSERT INTO portfolio_learner.{table} SELECT * FROM demo_learner.{table} "
                       "WHERE client=?", (client,))
    return True


def seed():
    """Read the two synthetic households once and prepare only untouched profiles."""
    if learner_factory() != DEFAULT_FACTORY:
        return []
    journal = Journal()
    with journal.db() as db:
        journal.adapter().attach_reset_storage(db)
        candidates = [cid for cid in HOUSEHOLDS if _untouched(db, cid)]
    if not candidates:
        return []
    store = ClientStore()
    docs = store.db.get_all([store.collection.document(cid) for cid in candidates],
                            timeout=5, retry=None)
    rows = {doc.id: {**doc.to_dict(), "client_id": doc.id} for doc in docs if doc.exists}
    installed, failed = [], []
    for client in candidates:
        row = rows.get(client, {})
        if (row.get("profile") or {}).get("name") != HOUSEHOLDS[client] or not row.get("accounts"):
            log.warning("Skipping demo for %s. Synthetic name or holdings did not match.", client)
            continue
        try:
            with household_snapshot([row]), TemporaryDirectory() as directory:
                staged = _build(Path(directory), client)
                if _install(journal, staged, client):
                    installed.append(client)
        except (OSError, sqlite3.Error, RuntimeError, ValueError, TypeError, KeyError) as exc:
            log.warning("Could not prepare %s (%s).", client, type(exc).__name__)
            failed.append(client)
    if failed:
        raise RuntimeError(f"Failed to prepare demo history for {failed}.")
    return installed


def initialize_demo():
    if os.getenv("SIA_PORTFOLIO_DEMO_SEED", "").strip().lower() in {"1", "true", "yes", "on"}:
        try:
            log.info("Portfolio demo records installed for %s", seed())
        except Exception as exc:  # noqa: BLE001 - optional startup task, including provider errors
            # Optional rehearsal data must never stop the rest of the dashboard.
            log.warning("Portfolio demo initialization failed (%s). Check Firestore and the learning directory.",
                        type(exc).__name__)
