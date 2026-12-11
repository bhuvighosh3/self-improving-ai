"""Component C: Advisor Request Orchestrator."""

from __future__ import annotations

import logging

from google.adk import Agent
from google.adk.tools.agent_tool import AgentTool

from self_improving_ai.agents.briefing.agent import briefing_agent
from self_improving_ai.tools.briefing.capped_agent_tool import CappedBriefingAgentTool
from self_improving_ai.agents.orchestrator.instructions import ORCHESTRATOR_INSTRUCTION
from self_improving_ai.agents.orchestrator.memory import orchestrator_state_for
from self_improving_ai.agents.portfolio.agent import portfolio_agent
from self_improving_ai.config import settings
from self_improving_ai.tools.orchestrator.workspace import (
    get_client_holdings,
    get_client_info,
    get_crm_summary,
    get_recent_emails,
    get_upcoming_events,
    search_clients,
)

log = logging.getLogger(__name__)
_MEMORY_KEYS = ("intent_corrections", "tool_notes", "plan_templates")


def today_line() -> str:
    from datetime import datetime
    from zoneinfo import ZoneInfo

    now = datetime.now(ZoneInfo("America/New_York"))
    return (f"## Today\nToday is {now:%A, %B} {now.day}, {now.year} (New York). Meetings before today have already "
            "happened; \"next\" or \"upcoming\" means today or later.")


_CLIENT_LOOKUP_INSTRUCTION = (
    "## Client lookup\n"
    "Use the search_clients tool to find a client's ID from their name.\n"
    "Never guess a client ID — always look it up first."
)


def inject_learned_memory(callback_context):
    """Before each turn, load the lessons relevant to the advisor's new message.

    Fills the {intent_corrections}, {tool_notes} and {plan_templates} placeholders in the
    instruction from the active version of the orchestrator's learned memory, plus the
    {current_date} and {client_directory} context.
    """
    text = ""
    content = getattr(callback_context, "user_content", None)
    if content and content.parts:
        text = " ".join(p.text for p in content.parts if getattr(p, "text", None))
    try:
        blocks = orchestrator_state_for(text)
    except Exception:  # memory is an enhancement; never block a request on it
        log.exception("Could not load orchestrator memory")
        blocks = {}
    for key in _MEMORY_KEYS:
        callback_context.state[key] = blocks.get(key, "")
    callback_context.state["current_date"] = today_line()
    callback_context.state["client_directory"] = _CLIENT_LOOKUP_INSTRUCTION


orchestrator = Agent(
    name="request_orchestrator",
    model=settings.agent_model,
    instruction=ORCHESTRATOR_INSTRUCTION,
    tools=[
        # Direct lookup tools (fast, no sub-agent overhead)
        search_clients,
        get_upcoming_events,
        get_recent_emails,
        get_client_info,
        get_crm_summary,
        get_client_holdings,
        # Sub-agents for complex tasks
        AgentTool(agent=portfolio_agent),
        CappedBriefingAgentTool(agent=briefing_agent),
    ],
    before_agent_callback=inject_learned_memory,
    output_key="orchestrator_result",
)
