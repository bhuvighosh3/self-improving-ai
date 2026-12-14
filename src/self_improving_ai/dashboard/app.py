"""FastAPI backend for the self-improving AI dashboard."""

from __future__ import annotations

import asyncio
import json
import logging
from pathlib import Path
from contextlib import asynccontextmanager
from datetime import datetime
from zoneinfo import ZoneInfo

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[3] / ".env")

from self_improving_ai.connection_store import restore_connections

restore_connections()

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from starlette.concurrency import run_in_threadpool
from google.adk import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types
from google.genai.errors import APIError

from self_improving_ai.agents.orchestrator.agent import orchestrator
from self_improving_ai.agents.orchestrator.runtime import run_copilot
from self_improving_ai.config import settings
from self_improving_ai.display_language import contains_non_latin_text
from self_improving_ai.agents.briefing.schemas import BriefExportRequest, MeetingBriefRequest
from self_improving_ai.agents.briefing.pdf import render_brief_pdf
from self_improving_ai.agents.briefing.service import generate_meeting_brief
from self_improving_ai.dashboard.meeting_requests import (
    collect_meeting_details, is_meeting_request, resolve_calendar_meeting, short_preparation_target,
)
from self_improving_ai.agents.briefing.workflow_models import CheckRequest, ReviewRequest
from self_improving_ai.agents.briefing.store import DraftStore
from self_improving_ai.agents.briefing.review import check_draft
from self_improving_ai.agents.briefing.application import (
    BriefingPreparationError, briefing_request_scope, prepare_brief,
)
from self_improving_ai.agents.model_errors import (
    ModelOutputLimitError, model_error_code, model_error_message,
)

log = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app):
    from self_improving_ai.agents.portfolio.demo import initialize_demo
    from self_improving_ai.dashboard.preparation import MeetingPreparationMonitor
    from self_improving_ai.telemetry import init_telemetry

    init_telemetry()
    log.info("Telemetry initialized (exporter=%s)", settings.otel_exporter)

    await run_in_threadpool(initialize_demo)
    app.state.preparations = MeetingPreparationMonitor(settings.db_path, create_meeting_brief)
    worker = asyncio.create_task(app.state.preparations.serve())
    try:
        yield
    finally:
        worker.cancel()
        await asyncio.gather(worker, return_exceptions=True)


app = FastAPI(title="Self-Improving AI Dashboard", version="0.1.0", lifespan=lifespan)

from self_improving_ai.dashboard.preparation import router as preparation_router
app.include_router(preparation_router)

from self_improving_ai.dashboard.portfolio import router as portfolio_router

app.include_router(portfolio_router)

from self_improving_ai.dashboard.connections import router as connections_router

app.include_router(connections_router)

from self_improving_ai.dashboard.calendar import router as calendar_router

app.include_router(calendar_router)

from self_improving_ai.dashboard.email import router as email_router

app.include_router(email_router)

from self_improving_ai.dashboard.learning import router as learning_router
app.include_router(learning_router)

from self_improving_ai.dashboard.sessions import router as sessions_router
app.include_router(sessions_router)

from self_improving_ai.dashboard.evaluation import router as evaluation_router
app.include_router(evaluation_router)

from self_improving_ai.client_store import load_households as _load_clients

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

_DATA_DIR = Path(__file__).resolve().parents[1] / "data"

_session_service = InMemorySessionService()

_runner = Runner(
    app_name=orchestrator.name,
    agent=orchestrator,
    session_service=_session_service,
)

_fallback_runner = None


def _get_fallback_runner():
    global _fallback_runner
    if _fallback_runner is None:
        from google.adk import Agent
        from google.adk.tools.agent_tool import AgentTool
        from self_improving_ai.agents.orchestrator.instructions import ORCHESTRATOR_INSTRUCTION
        from self_improving_ai.agents.portfolio.agent import create_portfolio_agent
        from self_improving_ai.agents.briefing.agent import briefing_agent
        from self_improving_ai.tools.briefing.capped_agent_tool import CappedBriefingAgentTool

        from self_improving_ai.tools.orchestrator.workspace import (
            get_client_holdings, get_client_info, get_crm_summary,
            get_recent_emails, get_upcoming_events,
        )
        fallback_orchestrator = Agent(
            name="request_orchestrator",
            model=settings.agent_model_fallback,
            instruction=ORCHESTRATOR_INSTRUCTION,
            tools=[
                get_upcoming_events, get_recent_emails, get_client_info,
                get_crm_summary, get_client_holdings,
                AgentTool(agent=create_portfolio_agent(settings.agent_model_fallback)),
                CappedBriefingAgentTool(agent=briefing_agent),
            ],
            output_key="orchestrator_result",
        )
        _fallback_runner = Runner(
            app_name=fallback_orchestrator.name,
            agent=fallback_orchestrator,
            session_service=_session_service,
        )
    return _fallback_runner


async def _get_or_create_session(user_id: str, session_id: str | None = None) -> tuple[str, bool]:
    """Return (session_id, is_new). If session_id is given, reuse or recreate it; otherwise create new."""
    from self_improving_ai.dashboard.sessions import _INITIAL_STATE
    if session_id:
        try:
            existing = await _session_service.get_session(
                app_name=orchestrator.name, user_id=user_id, session_id=session_id,
            )
            if existing:
                return session_id, False
        except Exception:
            pass
        # ADK session lost (server restart) but Firestore metadata exists — recreate it
        await _session_service.create_session(
            app_name=orchestrator.name, user_id=user_id, session_id=session_id,
            state=dict(_INITIAL_STATE),
        )
        return session_id, False
    session = await _session_service.create_session(
        app_name=orchestrator.name,
        user_id=user_id,
        state=dict(_INITIAL_STATE),
    )
    return session.id, True


def _load(relpath: str):
    path = _DATA_DIR / relpath
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return []


class ChatRequest(BaseModel):
    message: str
    client_id: str | None = None
    meeting: MeetingBriefRequest | None = None
    session_id: str | None = None


def _generation_error(exc: BaseException, status: int, detail: str) -> HTTPException:
    owner = exc if getattr(exc, "briefing_run_id", None) else exc.__cause__
    run_id = getattr(owner, "briefing_run_id", None)
    if run_id:
        detail += (" Progress is saved. Retry the same meeting details to continue."
                   if getattr(owner, "briefing_run_resumable", False)
                   else " Draft progress and quality findings were saved for inspection.")
    return HTTPException(status_code=status, detail=detail,
                         headers={"X-Briefing-Run-ID": run_id} if run_id else None)


def _preparation_clock():
    """Use the same simulated date for all B entry points in this process."""
    monitor = getattr(app.state, "preparations", None)
    if monitor is None:
        return None
    with monitor.db() as db:
        return json.loads(db.execute("SELECT state FROM calendar_simulation WHERE id=1").fetchone()[0])["now"][:10]


@app.post("/api/briefings")
async def create_meeting_brief(req: MeetingBriefRequest):
    try:
        return await prepare_brief(req, as_of=_preparation_clock(), store=DraftStore(),
                                   offline_generator=generate_meeting_brief)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ModelOutputLimitError as exc:
        raise _generation_error(exc, 502, model_error_message("output_token_limit")) from exc
    except ValueError as exc:
        raise _generation_error(exc, 422, str(exc)) from exc
    except TimeoutError as exc:
        raise _generation_error(exc, 504, "Agent timed out; no approved brief was created.") from exc
    except APIError as exc:
        if exc.code in (503, 504):
            raise _generation_error(exc, exc.code, "Gemini is temporarily busy or timed out. Please retry later; no approved brief was created.") from exc
        if exc.code == 429:
            raise _generation_error(exc, 429, "Gemini quota or rate limit reached. Check your project's usage limits before retrying.") from exc
        if exc.code == 404:
            raise _generation_error(exc, 502, "The configured Gemini model is unavailable for this account. Update SIA_AGENT_MODEL in the backend configuration.") from exc
        raise _generation_error(exc, 502, "Gemini rejected the request. Check backend configuration and account access.") from exc
    except Exception as exc:
        raise _generation_error(exc, 502, "Agent service unavailable. Check backend credentials or explicitly select Offline demo.") from exc


def _require_current_calendar(brief):
    event = brief.get("calendar_event")
    monitor = getattr(app.state, "preparations", None)
    if event and monitor is not None and not any(
        current["id"] == event["id"] and current["version"] == event["version"] for current in monitor.events
    ):
        raise ValueError("This meeting changed. Open its updated preparation before reviewing.")


@app.post("/api/briefings/check")
async def check_meeting_draft(req: CheckRequest):
    try:
        original = DraftStore().get(req.brief["id"])["brief"]
        await asyncio.to_thread(_require_current_calendar, original)
        return await asyncio.wait_for(check_draft(req.brief, original), timeout=90)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except (ValueError, KeyError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=502, detail="Quality reviewer unavailable; draft was not approved.") from exc


@app.get("/api/briefings/runs/{run_id}")
async def get_briefing_run(run_id: str):
    from self_improving_ai.agents.briefing.runs import BriefRunStore

    try:
        return await asyncio.to_thread(BriefRunStore().get, run_id)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.post("/api/briefings/review")
async def review_meeting_draft(req: ReviewRequest):
    try:
        store = DraftStore()
        original = store.get(req.brief["id"])["brief"]
        await asyncio.to_thread(_require_current_calendar, original)
        report = await asyncio.wait_for(check_draft(req.brief, original), timeout=90)
        if req.decision == "approve" and report["verdict"] != "pass":
            raise ValueError("Quality check requires revision before approval")
        # Browser-provided workflow/sources can never replace the retained originals.
        retained = {**original, "sections": req.brief["sections"]}
        retained["workflow"] = {**original["workflow"], "quality": report}
        return store.review(retained, req.revision, req.expected_revision,
                            req.decision, req.feedback)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except (ValueError, KeyError) as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=502, detail="Review failed; no approval was recorded.") from exc


@app.get("/api/briefings/{brief_id}/approved")
async def get_approved_brief(brief_id: str):
    try:
        result = DraftStore().get(brief_id)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    if result["status"] != "approve":
        raise HTTPException(status_code=409, detail="This draft has not been approved")
    return result


@app.get("/api/briefings/{brief_id}")
async def get_saved_meeting_brief(brief_id: str):
    try:
        return await asyncio.to_thread(lambda: DraftStore().get(brief_id)["brief"])
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.post("/api/briefings/export")
async def export_meeting_brief(req: BriefExportRequest):
    try:
        pdf = render_brief_pdf(req)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return Response(content=pdf, media_type="application/pdf", headers={
        "Content-Disposition": f'attachment; filename="meeting-brief-{req.brief.meeting_date}.pdf"',
    })


@app.get("/api/health")
async def health():
    return {"status": "ok", "model": settings.agent_model}


@app.get("/api/clients")
async def list_clients():
    return await run_in_threadpool(_load_clients)


@app.get("/api/clients/{client_id}")
async def get_client(client_id: str):
    for h in await run_in_threadpool(_load_clients):
        if h.get("client_id") == client_id:
            return h
    return {"error": "Client not found"}


def _requests_from_sessions(sessions: list[dict]) -> list[dict]:
    """Extract request entries from real copilot sessions stored in Firestore."""
    requests = []
    for s in sessions:
        raw = s.get("ui_messages", "[]")
        msgs = json.loads(raw) if isinstance(raw, str) else (raw or [])
        for i, m in enumerate(msgs):
            if m.get("role") != "ai":
                continue
            user_msg = msgs[i - 1].get("text", "") if i > 0 and msgs[i - 1].get("role") == "user" else ""
            if not user_msg:
                continue
            requests.append({
                "id": f"{s.get('session_id', '?')[:8]}-{i}",
                "request_text": user_msg,
                "intent": m.get("intent", "unknown"),
                "agents_used": m.get("agents_used", []),
                "session_id": s.get("session_id", ""),
                "time": m.get("time", ""),
            })
    return requests


@app.get("/api/requests")
async def list_requests():
    from self_improving_ai.session_store import list_sessions_meta
    sessions = await run_in_threadpool(list_sessions_meta, "default_user")
    return _requests_from_sessions(sessions)


@app.get("/api/news")
async def list_news():
    from self_improving_ai.tools.briefing.news import search_market_news
    result = await run_in_threadpool(search_market_news, "market outlook", 20)
    return result.get("results", [])


@app.get("/api/prices")
async def get_prices():
    return _load("prices/price_history.json")


def _count_agent_tools():
    """Count tools registered on each agent at runtime."""
    from self_improving_ai.agents.briefing.agent import briefing_agent
    from self_improving_ai.agents.portfolio.agent import PORTFOLIO_TOOLS

    orchestrator_direct = [t for t in (orchestrator.tools or [])
                           if not hasattr(t, "agent")]
    return {
        "request_orchestrator": len(orchestrator_direct),
        "meeting_briefing_agent": len(briefing_agent.tools or []),
        "portfolio_estimation_agent": len(PORTFOLIO_TOOLS),
    }


@app.get("/api/stats")
async def get_stats():
    from self_improving_ai.session_store import list_sessions_meta

    clients = await run_in_threadpool(_load_clients)
    sessions = await run_in_threadpool(list_sessions_meta, "default_user")
    requests = _requests_from_sessions(sessions)
    agent_tool_counts = _count_agent_tools()
    total_tools = sum(agent_tool_counts.values())

    total_aum = 0
    total_accounts = 0
    for c in clients:
        for acct in c.get("accounts", []):
            total_accounts += 1
            for h in acct.get("holdings", []):
                total_aum += h.get("market_value", 0)

    intent_counts = {}
    agent_counts = {}
    for r in requests:
        intent = r.get("intent", "unknown")
        intent_counts[intent] = intent_counts.get(intent, 0) + 1
        for a in r.get("agents_used", []):
            agent_counts[a] = agent_counts.get(a, 0) + 1

    return {
        "total_aum": total_aum,
        "total_clients": len(clients),
        "total_accounts": total_accounts,
        "total_requests": len(requests),
        "total_tools": total_tools,
        "intent_breakdown": intent_counts,
        "agent_usage": agent_counts,
        "agents": [
            {
                "name": "Portfolio Estimation Agent",
                "id": "portfolio_estimation_agent",
                "status": "active",
                "model": settings.agent_model,
                "tools": agent_tool_counts.get("portfolio_estimation_agent", 0),
            },
            {
                "name": "Meeting Briefing Agent",
                "id": "meeting_briefing_agent",
                "status": "active",
                "model": settings.agent_model,
                "tools": agent_tool_counts.get("meeting_briefing_agent", 0),
            },
            {
                "name": "Request Orchestrator",
                "id": "request_orchestrator",
                "status": "active",
                "model": settings.agent_model,
                "tools": agent_tool_counts.get("request_orchestrator", 0),
            },
        ],
    }


def _meeting_chat_response(brief, *, event=None):
    sections = {section["id"]: section for section in brief["sections"]}
    highlights = sections["portfolio"]["items"]
    response_text = (
        f"**Meeting brief prepared: {brief['client_name']}**\n\n"
        f"{brief['meeting_date']} at {brief['meeting_time']} · New York\n\n"
        f"**Focus:** {brief['focus']}\n\n"
        f"**Portfolio:** {highlights[0]['text'] if highlights else 'See the full brief for portfolio context.'}\n\n"
        + (highlights[1]["text"] + "\n\n" if len(highlights) > 1 else "")
        + "**Discussion priorities:**\n"
        + "\n".join(f"- {item['title']}" for item in sections["priorities"]["items"])
        + "\n\nOpen this brief to inspect sources, edit, review, or export it."
    )
    steps = []
    if event:
        response_text = f"I found **{event['title']}** on your calendar and prepared the brief for that appointment.\n\n" + response_text
        steps.append({"agent": "meeting_briefing_agent", "action": "resolve_calendar_meeting",
                      "detail": "Found the matching client appointment and loaded its meeting details",
                      "tools_called": [], "origin": "backend_calendar_lookup"})
    if contains_non_latin_text(response_text):
        response_text = "The meeting brief is ready. Open it to review the draft and its sources."
    return {
        "response": response_text, "intent": "meeting_briefing",
        "client_id": brief["client_id"], "mode": brief["mode"], "brief": brief,
        "agents_used": ["meeting_briefing_agent"],
        "steps": steps + [{"agent": "meeting_briefing_agent", "action": "build_briefing",
                   "detail": f"Prepared six sections from {len(brief['sources'])} retained sources",
                   "tools_called": brief["tools_called"]}],
    }


def _meeting_workspace():
    monitor = getattr(app.state, "preparations", None)
    if monitor is not None:
        return monitor.state()
    from self_improving_ai.workspace_store import workspace_snapshot
    return {"now": datetime.now(ZoneInfo("America/New_York")).isoformat(),
            "mode": "agent", "events": workspace_snapshot("calendar")}


@app.post("/api/chat")
async def chat(req: ChatRequest):
    if req.meeting is not None:
        return _meeting_chat_response(await create_meeting_brief(req.meeting))

    clients = None
    if is_meeting_request(req.message) or short_preparation_target(req.message):
        clients = await run_in_threadpool(_load_clients)
    if is_meeting_request(req.message, clients):
        try:
            workspace = await run_in_threadpool(_meeting_workspace)
        except Exception as exc:
            raise HTTPException(503, "I couldn't read your calendar. Check the workspace connection and try again.") from exc
        now = datetime.fromisoformat(workspace["now"])
        details = collect_meeting_details(req.message, clients, req.client_id, today=now.date())
        resolved = resolve_calendar_meeting(details, workspace["events"], now)
        if resolved["reason"] == "resolved":
            meeting = MeetingBriefRequest(**resolved["details"], mode=workspace["mode"])
            brief = await create_meeting_brief(meeting)
            return _meeting_chat_response(brief, event=resolved.get("event"))
        messages = {
            "client_required": "Which client should I prepare for? Choose the client and I can look up their next meeting.",
            "meeting_not_found": "I couldn't find a matching upcoming appointment for this client. Add the meeting details below to save it to Calendar and prepare its brief.",
            "multiple_meetings": "I found multiple matching appointments. Which one should I prepare for?",
        }
        return {
            "response": messages[resolved["reason"]],
            "intent": "meeting_briefing", "client_id": details["client_id"] or None,
            "meeting_details": {**details, "mode": workspace["mode"]},
            "meeting_resolution": resolved["reason"],
            "meeting_choices": [{"calendar_event_id": event["id"], "client_id": event["client_id"],
                "title": event["title"], "meeting_date": event["date"], "meeting_time": event["start_time"][:5],
                "focus": details["focus"] or (event.get("notes") or "").strip() or event["title"],
                "meeting_type": event.get("meeting_type", "general_meeting"), "mode": workspace["mode"]}
                for event in resolved.get("choices", [])],
            "agents_used": [], "steps": [], "mode": "confirmation",
        }

    user_id = "advisor-001"
    session_id, is_new = await _get_or_create_session(user_id, req.session_id)

    if is_new and not req.session_id:
        from self_improving_ai.session_store import create_session_meta
        title = req.message[:60].strip() or "New conversation"
        await run_in_threadpool(create_session_meta, user_id, session_id, title)

    message = req.message
    if req.client_id:
        message += f" (client_id: {req.client_id})"

    steps = []
    response_parts = []
    error_code = None

    with briefing_request_scope(_preparation_clock()) as preparation:
        try:
            result = await run_copilot(
                runner=_runner, message=message, session_id=session_id, user_id=user_id,
            )
            steps = result["steps"]
            response_parts = result["response_parts"]
        except Exception as exc:
            code = model_error_code(exc)
            if code in {"service_busy", "timeout"} and not isinstance(exc, BriefingPreparationError):
                log.warning("Primary model unavailable or timed out, trying fallback model")
                try:
                    result = await run_copilot(
                        runner=_get_fallback_runner(), message=message,
                        session_id=session_id, user_id=user_id,
                    )
                    steps = result["steps"]
                    response_parts = result["response_parts"]
                except Exception as fallback_exc:
                    log.exception("Fallback model also failed")
                    error_code = model_error_code(fallback_exc)
                    response_parts.append(model_error_message(error_code))
            else:
                log.exception("Copilot request failed (%s)", code)
                error_code = code
                response_parts.append(model_error_message(code))

    prepared = next(reversed(preparation.briefs.values()), None)

    agents_used = list({s["agent"] for s in steps})
    if not agents_used:
        agents_used = ["Copilot"]

    response_text = response_parts[-1] if response_parts else "I'm not sure how to help with that. Could you rephrase?"
    if contains_non_latin_text(response_text):
        response_text = ("The meeting brief is ready. Open it to review the draft and its sources." if prepared else
                         "The model did not return an English answer. Please try the request again.")
        if not prepared:
            error_code = "output_language_mismatch"

    # Persist UI messages and metadata to Firestore
    try:
        from self_improving_ai.session_store import update_session_meta, get_session_meta
        meta = await run_in_threadpool(get_session_meta, user_id, session_id)
        if meta:
            ui_msgs = json.loads(meta.get("ui_messages", "[]")) if isinstance(meta.get("ui_messages"), str) else (meta.get("ui_messages") or [])
            ui_msgs.append({"role": "user", "text": req.message, "time": datetime.now(ZoneInfo("America/New_York")).strftime("%I:%M %p")})
            ai_msg = {"role": "ai", "text": response_text, "intent": "meeting_briefing" if prepared else "gemini",
                       "agents_used": agents_used, "steps": steps, "mode": "live",
                       "time": datetime.now(ZoneInfo("America/New_York")).strftime("%I:%M %p")}
            if prepared:
                ai_msg["brief_id"] = prepared.get("id")
            ui_msgs.append(ai_msg)
            ui_msgs = ui_msgs[-200:]
            updates = {
                "last_message_preview": response_text[:100],
                "message_count": meta.get("message_count", 0) + 1,
                "ui_messages": json.dumps(ui_msgs),
            }
            if meta.get("message_count", 0) == 0:
                updates["title"] = req.message[:60].strip()
            await run_in_threadpool(update_session_meta, user_id, session_id, **updates)
    except Exception:
        log.warning("Failed to update session metadata", exc_info=True)

    return {
        "response": response_text,
        "intent": "meeting_briefing" if prepared else "gemini",
        "agents_used": agents_used,
        "client_id": req.client_id,
        "steps": steps,
        "mode": "live",
        "session_id": session_id,
        **({"brief": prepared} if prepared else {}),
        **({"error_code": error_code} if error_code else {}),
    }


_FRONTEND_DIR = Path.cwd() / "dashboard" / "dist"
if not _FRONTEND_DIR.is_dir():
    _FRONTEND_DIR = Path(__file__).resolve().parents[3] / "dashboard" / "dist"
if _FRONTEND_DIR.is_dir():
    app.mount("/assets", StaticFiles(directory=_FRONTEND_DIR / "assets"), name="static")

    @app.get("/")
    async def serve_frontend():
        """Serve the dashboard entry page."""
        return FileResponse(_FRONTEND_DIR / "index.html")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=settings.fastapi_port)
