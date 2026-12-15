"""Firestore-backed evaluation store for batch results, judgments, and feedback."""

from __future__ import annotations

import logging
from datetime import datetime

from self_improving_ai.firestore_connection import get_firestore_client

log = logging.getLogger(__name__)

_BATCHES = "eval_batches"
_RESULTS = "eval_results"
_JUDGMENTS = "eval_judgments"
_FEEDBACK = "eval_feedback"


class EvalStore:
    def __init__(self, project: str | None = None):
        self.db = get_firestore_client(project)

    # --- Batches ---

    def save_batch(self, batch_id: str, summary: dict) -> None:
        self.db.collection(_BATCHES).document(batch_id).set(summary)

    def list_batches(self, limit: int = 50) -> list[dict]:
        try:
            docs = (self.db.collection(_BATCHES)
                    .order_by("created_at", direction="DESCENDING")
                    .limit(limit).get())
        except Exception:
            docs = self.db.collection(_BATCHES).limit(limit).get()
        batches = [{"batch_id": d.id, **d.to_dict()} for d in docs]
        batches.sort(key=lambda b: b.get("created_at", ""), reverse=True)
        return batches

    def get_batch(self, batch_id: str) -> dict | None:
        doc = self.db.collection(_BATCHES).document(batch_id).get()
        return {"batch_id": doc.id, **doc.to_dict()} if doc.exists else None

    def update_batch_status(self, batch_id: str, status: str, **extra) -> None:
        ref = self.db.collection(_BATCHES).document(batch_id)
        ref.set({"status": status, **extra}, merge=True)

    # --- Case results ---

    def save_results(self, batch_id: str, results: list[dict]) -> None:
        batch = self.db.batch()
        col = self.db.collection(_RESULTS)
        for r in results:
            doc_id = f"{batch_id}__{r['case_id']}"
            batch.set(col.document(doc_id), {**r, "batch_id": batch_id})
        batch.commit()

    def get_results(self, batch_id: str) -> list[dict]:
        docs = (self.db.collection(_RESULTS)
                .where("batch_id", "==", batch_id).get())
        results = [d.to_dict() for d in docs]
        results.sort(key=lambda r: r.get("case_id", ""))
        return results

    # --- Judgments ---

    def save_judgments(self, batch_id: str, judgments: dict[str, dict]) -> None:
        batch = self.db.batch()
        col = self.db.collection(_JUDGMENTS)
        for case_id, judgment in judgments.items():
            doc_id = f"{batch_id}__{case_id}"
            batch.set(col.document(doc_id), {
                **judgment, "batch_id": batch_id, "case_id": case_id,
            })
        batch.commit()

    def get_judgments(self, batch_id: str) -> dict[str, dict]:
        docs = (self.db.collection(_JUDGMENTS)
                .where("batch_id", "==", batch_id).get())
        return {d.to_dict()["case_id"]: d.to_dict() for d in docs}

    # --- Human feedback ---

    def save_feedback(self, batch_id: str, case_id: str, feedback: dict) -> None:
        doc_id = f"{batch_id}__{case_id}"
        self.db.collection(_FEEDBACK).document(doc_id).set({
            **feedback, "batch_id": batch_id, "case_id": case_id,
        })

    def get_feedback(self, batch_id: str) -> dict[str, dict]:
        docs = (self.db.collection(_FEEDBACK)
                .where("batch_id", "==", batch_id).get())
        return {d.to_dict()["case_id"]: d.to_dict() for d in docs}

    def get_all_feedback(self) -> dict:
        docs = self.db.collection(_FEEDBACK).get()
        result: dict[str, dict[str, dict]] = {}
        for d in docs:
            data = d.to_dict()
            bid = data.get("batch_id", "")
            cid = data.get("case_id", "")
            result.setdefault(bid, {})[cid] = data
        return {"schema_version": 1, "feedback": result}

    # --- Improvement runs ---

    _IMPROVEMENTS = "improvement_runs"

    def save_improvement(self, run_id: str, payload: dict) -> None:
        self.db.collection(self._IMPROVEMENTS).document(run_id).set(payload)

    def list_improvements(self, limit: int = 20) -> list[dict]:
        try:
            docs = (self.db.collection(self._IMPROVEMENTS)
                    .order_by("created_at", direction="DESCENDING")
                    .limit(limit).get())
        except Exception:
            docs = self.db.collection(self._IMPROVEMENTS).limit(limit).get()
        runs = [{"run_id": d.id, **d.to_dict()} for d in docs]
        runs.sort(key=lambda r: r.get("created_at", ""), reverse=True)
        return runs

    def get_improvement(self, run_id: str) -> dict | None:
        doc = self.db.collection(self._IMPROVEMENTS).document(run_id).get()
        return {"run_id": doc.id, **doc.to_dict()} if doc.exists else None


def _get_store() -> EvalStore | None:
    try:
        return EvalStore()
    except Exception:
        log.warning("Firestore unavailable for eval store")
        return None
