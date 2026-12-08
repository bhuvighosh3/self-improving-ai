"""Firestore-backed metadata for copilot chat sessions."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from self_improving_ai.firestore_connection import get_firestore_client

COLLECTION = "copilot_sessions"


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _doc_ref(user_id: str, session_id: str):
    db = get_firestore_client()
    return db.collection(COLLECTION).document(user_id).collection("sessions").document(session_id)


def create_session_meta(user_id: str, session_id: str, title: str = "New conversation") -> dict:
    now = _now()
    doc = {
        "session_id": session_id,
        "user_id": user_id,
        "title": title,
        "created_at": now,
        "updated_at": now,
        "last_message_preview": "",
        "message_count": 0,
        "ui_messages": "[]",
    }
    _doc_ref(user_id, session_id).set(doc)
    return doc


def list_sessions_meta(user_id: str) -> list[dict]:
    db = get_firestore_client()
    col = db.collection(COLLECTION).document(user_id).collection("sessions")
    docs = col.order_by("updated_at", direction="DESCENDING").stream()
    return [d.to_dict() for d in docs]


def get_session_meta(user_id: str, session_id: str) -> dict | None:
    snap = _doc_ref(user_id, session_id).get()
    return snap.to_dict() if snap.exists else None


def update_session_meta(user_id: str, session_id: str, **fields: Any) -> None:
    fields["updated_at"] = _now()
    _doc_ref(user_id, session_id).update(fields)


def delete_session_meta(user_id: str, session_id: str) -> None:
    _doc_ref(user_id, session_id).delete()
