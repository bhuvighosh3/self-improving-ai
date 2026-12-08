"""Session management API for copilot chat sessions."""

from __future__ import annotations

import logging

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from starlette.concurrency import run_in_threadpool

from self_improving_ai.session_store import (
    create_session_meta,
    delete_session_meta,
    get_session_meta,
    list_sessions_meta,
    update_session_meta,
)

log = logging.getLogger(__name__)

router = APIRouter(prefix="/api/sessions", tags=["sessions"])

DEFAULT_USER = "advisor-001"

_INITIAL_STATE = {
    "intent_corrections": "",
    "tool_notes": "",
    "plan_templates": "",
    "advisor_corrections": "",
    "context_preferences": "",
    "relevant_lessons": "",
    "skill_procedures": "",
    "tool_preferences": "",
    "ui_messages": "[]",
}


class CreateSessionRequest(BaseModel):
    title: str | None = None


class RenameSessionRequest(BaseModel):
    title: str


def _get_session_service():
    from self_improving_ai.dashboard.app import _session_service
    return _session_service


def _get_app_name():
    from self_improving_ai.agents.orchestrator.agent import orchestrator
    return orchestrator.name


@router.get("")
async def list_sessions(user_id: str = DEFAULT_USER):
    return await run_in_threadpool(list_sessions_meta, user_id)


@router.post("")
async def create_session(req: CreateSessionRequest | None = None):
    user_id = DEFAULT_USER
    title = (req and req.title) or "New conversation"
    svc = _get_session_service()
    app_name = _get_app_name()
    session = await svc.create_session(
        app_name=app_name,
        user_id=user_id,
        state=dict(_INITIAL_STATE),
    )
    meta = await run_in_threadpool(create_session_meta, user_id, session.id, title)
    return meta


@router.get("/{session_id}")
async def get_session(session_id: str, user_id: str = DEFAULT_USER):
    meta = await run_in_threadpool(get_session_meta, user_id, session_id)
    if not meta:
        raise HTTPException(404, "Session not found")
    import json
    ui_messages = []
    raw = meta.pop("ui_messages", "[]")
    if raw:
        try:
            ui_messages = json.loads(raw) if isinstance(raw, str) else raw
        except (json.JSONDecodeError, TypeError):
            pass
    return {**meta, "messages": ui_messages}


@router.patch("/{session_id}")
async def rename_session(session_id: str, req: RenameSessionRequest):
    user_id = DEFAULT_USER
    meta = await run_in_threadpool(get_session_meta, user_id, session_id)
    if not meta:
        raise HTTPException(404, "Session not found")
    await run_in_threadpool(update_session_meta, user_id, session_id, title=req.title)
    return {"ok": True, "title": req.title}


@router.delete("/{session_id}")
async def delete_session(session_id: str):
    user_id = DEFAULT_USER
    try:
        svc = _get_session_service()
        await svc.delete_session(app_name=_get_app_name(), user_id=user_id, session_id=session_id)
    except Exception:
        pass
    await run_in_threadpool(delete_session_meta, user_id, session_id)
    return {"ok": True}
