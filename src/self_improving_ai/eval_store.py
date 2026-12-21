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

    # --- Orchestrator memory (Firestore-backed versioned store) ---

    _MEMORY = "orchestrator_memory"

    def save_memory_version(self, version: int, memory_dict: dict, reason: str, **details) -> None:
        self.db.collection(self._MEMORY).document(f"v{version:03d}").set({
            "version": version, "memory": memory_dict,
            "reason": reason, "created_at": datetime.now().isoformat(timespec="seconds"),
            **details,
        })

    def set_active_memory(self, version: int) -> None:
        self.db.collection(self._MEMORY).document("ACTIVE").set({"version": version})

    def get_active_memory_version(self) -> int | None:
        doc = self.db.collection(self._MEMORY).document("ACTIVE").get()
        return doc.to_dict()["version"] if doc.exists else None

    def get_active_memory(self) -> dict | None:
        version = self.get_active_memory_version()
        if version is None:
            return None
        doc = self.db.collection(self._MEMORY).document(f"v{version:03d}").get()
        return doc.to_dict()["memory"] if doc.exists else None

    def get_memory_version(self, version: int) -> dict | None:
        doc = self.db.collection(self._MEMORY).document(f"v{version:03d}").get()
        return doc.to_dict()["memory"] if doc.exists else None

    def list_memory_versions(self, limit: int = 20) -> list[dict]:
        docs = self.db.collection(self._MEMORY).limit(limit + 1).get()
        out = []
        for d in docs:
            if d.id == "ACTIVE":
                continue
            data = d.to_dict()
            out.append({"version": data.get("version", 0), "reason": data.get("reason", ""),
                        "created_at": data.get("created_at", "")})
        out.sort(key=lambda r: r.get("version", 0), reverse=True)
        return out[:limit]


_DUAL_PROJECTS = ("self-improving-ai-513000", "self-improving-ai-513915")


class DualEvalStore:
    """Writes to both Firestore projects; reads from the first that succeeds."""

    def __init__(self):
        self.stores = []
        for p in _DUAL_PROJECTS:
            try:
                self.stores.append(EvalStore(project=p))
            except Exception:
                log.debug("Could not connect to project %s", p)
        if not self.stores:
            raise RuntimeError("No Firestore projects available")

    def _dual_write(self, method: str, *args, **kwargs):
        last_exc = None
        for s in self.stores:
            try:
                getattr(s, method)(*args, **kwargs)
            except Exception as exc:
                log.warning("DualEvalStore.%s failed on %s: %s", method, s.db.project, exc)
                last_exc = exc
        if last_exc and len(self.stores) == 1:
            raise last_exc

    # --- write methods: fan out to all stores ---
    def save_batch(self, batch_id: str, summary: dict) -> None:
        self._dual_write("save_batch", batch_id, summary)

    def save_results(self, batch_id: str, results: list[dict]) -> None:
        self._dual_write("save_results", batch_id, results)

    def save_judgments(self, batch_id: str, judgments: dict[str, dict]) -> None:
        self._dual_write("save_judgments", batch_id, judgments)

    def save_feedback(self, batch_id: str, case_id: str, feedback: dict) -> None:
        self._dual_write("save_feedback", batch_id, case_id, feedback)

    def update_batch_status(self, batch_id: str, status: str, **extra) -> None:
        self._dual_write("update_batch_status", batch_id, status, **extra)

    # --- read methods: first store wins ---
    def __getattr__(self, name):
        if name.startswith("_") or name in (
            "save_batch", "save_results", "save_judgments",
            "save_feedback", "update_batch_status", "stores",
        ):
            raise AttributeError(name)
        return getattr(self.stores[0], name)


def _get_store() -> DualEvalStore | EvalStore | None:
    try:
        return DualEvalStore()
    except Exception:
        log.debug("DualEvalStore unavailable, trying single store")
    try:
        return EvalStore()
    except Exception:
        log.warning("Firestore unavailable for eval store")
        return None


class DualEvalStore:
    """Writes to both Firestore projects for consistency. Reads from primary only."""

    def __init__(self):
        from self_improving_ai.config import settings
        self.primary = EvalStore()
        try:
            proj = settings.google_cloud_project or ""
            other = "self-improving-ai-513000" if "513915" in proj else "self-improving-ai-513915"
            self.secondary = EvalStore(project=other)
        except Exception:
            self.secondary = None

    def __getattr__(self, name):
        return getattr(self.primary, name)

    def _dual_write(self, method: str, *args, **kwargs):
        getattr(self.primary, method)(*args, **kwargs)
        if self.secondary:
            try:
                getattr(self.secondary, method)(*args, **kwargs)
            except Exception:
                log.warning("Secondary Firestore %s failed", method)

    def save_improvement(self, run_id: str, payload: dict) -> None:
        self._dual_write("save_improvement", run_id, payload)

    def save_memory_version(self, version: int, memory_dict: dict, reason: str, **details) -> None:
        self._dual_write("save_memory_version", version, memory_dict, reason, **details)

    def set_active_memory(self, version: int) -> None:
        self._dual_write("set_active_memory", version)

    def save_batch(self, batch_id: str, summary: dict) -> None:
        self._dual_write("save_batch", batch_id, summary)

    def save_results(self, batch_id: str, results: list[dict]) -> None:
        self._dual_write("save_results", batch_id, results)

    def save_judgments(self, batch_id: str, judgments: dict[str, dict]) -> None:
        self._dual_write("save_judgments", batch_id, judgments)

    def save_feedback(self, batch_id: str, case_id: str, feedback: dict) -> None:
        self._dual_write("save_feedback", batch_id, case_id, feedback)


def _get_dual_store() -> DualEvalStore | None:
    try:
        return DualEvalStore()
    except Exception:
        log.warning("Firestore unavailable for dual eval store")
        return None
