---
theme: default
colorSchema: light
title: 'Self-Improving AI for Wealth Management'
fonts:
  sans: 'Times New Roman'
  serif: 'Times New Roman'
  provider: none
highlighter: shiki
drawings:
  persist: false
transition: slide-left
mdc: true
css: style.css
---

<div style="display:flex;flex-direction:column;align-items:center;justify-content:center;height:100%;background:linear-gradient(135deg, #0f2b46 0%, #1a3d5c 50%, #0d6e6e 100%);margin:-1.2rem -1.8rem;padding:2rem">

<div style="background:rgba(255,255,255,0.95);border:none;border-radius:14px;padding:2.2rem 3.5rem;text-align:center;box-shadow:0 8px 32px rgba(0,0,0,0.2)">

<div style="font-size:2.5rem;font-weight:700;color:#0f2b46;line-height:1.1;letter-spacing:-0.02em">Self-Improving AI<br/>for Wealth Management</div>

<div style="margin-top:0.8rem;font-size:1.1rem;font-weight:600;color:#0d6e6e;letter-spacing:0.03em">Penny — The Wealth Management Copilot</div>

<div style="margin-top:0.8rem;width:80px;height:3px;background:linear-gradient(90deg, #0f2b46, #0d6e6e);border-radius:2px;margin-left:auto;margin-right:auto"></div>

<div style="margin-top:0.8rem;font-size:0.95rem;color:#555;line-height:1.6;font-style:italic">Can an AI copilot learn from its own failures<br/>to serve financial advisors better — without retraining?</div>

</div>

<div style="margin-top:2rem;font-size:0.85rem;font-weight:600;color:white;letter-spacing:0.05em">LPL Financial</div>

</div>

<!--
Welcome to our presentation on self-improving AI for wealth management.
We built a copilot that orchestrates CRM, calendar, email, portfolio, and meeting prep tools
for financial advisors — and critically, it learns from its own failures without retraining.
-->

---

# Executive summary & project objectives

<div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:6px;height:90%">
<div style="display:flex;flex-direction:column">

**The problem:**

<div style="margin-top:6px">

Wealth management advisors juggle **multiple systems** for every client interaction — CRM, calendar, email, holdings, market data. Manual meeting prep takes 30–60 minutes. Portfolio analysis requires separate tools. There is no institutional memory across sessions.

</div>

<div class="p-2 rounded" style="background: #0f2b46; color: white; border-left: 3px solid #0d6e6e;margin-top:12px">

**Our solution:**

1. **One copilot** that orchestrates all advisor tools via natural language
2. **Self-improving** — learns from failures and advisor feedback without retraining
3. **Safety-gated** — every improvement is leak-checked, fairness-audited, and statistically validated

</div>

</div>
<div style="display:flex;flex-direction:column">

**What we built:**

<div class="p-2 rounded mt-1 text-xs" style="background: #e4eaf1; border-left: 3px solid #0f2b46">

- **Multi-agent system** — 3 specialized agents (orchestrator, portfolio, briefing) on Google ADK
- **13 synthetic client households** with full CRM, holdings, calendar, and email data in Firestore
- **62-case evaluation suite** — deterministic scoring across 7 dimensions (tools, args, order, forbidden, calls, facts, leak)
- **LLM-as-judge** — Gemini evaluates reasoning, tool selection, and completeness independently
- **Improvement harness** — propose → apply → evaluate → gate → promote cycle

</div>


</div>
</div>

<!--
Two-minute overview. The core insight: the copilot doesn't just answer questions —
it learns from failures and advisor feedback to get better over time, without retraining the base model.
All improvements are stored as structured memory injected into prompts at runtime.
-->

---
background: '#f5f5f5'
---

# System architecture

<div style="display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-top:2px">
<div>

<div style="font-size:0.65rem;font-weight:700;color:#333;border-bottom:2px solid #555;padding-bottom:2px">Agent wiring (Google ADK)</div>

```mermaid {htmlLabels: false, flowchart: {htmlLabels: false}}
flowchart LR
    UI["React<br/>SPA"] --> API["FastAPI"]
    API --> ORC["Orchestrator<br/>5 tools"]
    ORC --> PORT["Portfolio<br/>8 tools"]
    ORC --> BRIEF["Briefing<br/>9 tools"]
    PORT --> FS["Firestore"]
    BRIEF --> FS
    ORC --> FS
    PORT --> TD["Twelve<br/>Data"]
    ORC -.-> MEM["Memory"]
```

<div class="compact-table" style="margin-top:2px">

| Agent | Delegation | ADK Callback |
|-------|-----------|-----------|
| **C** | `AgentTool` · `CappedBriefingAgentTool` | `inject_learned_memory` |
| **A** | called by C | `guard_client` per tool |
| **B** | called by C (output capped) | `before_model` turn budget |

</div>

</div>
<div>

<div style="font-size:0.65rem;font-weight:700;color:#333;border-bottom:2px solid #555;padding-bottom:2px">Tool registry per agent</div>

<div style="font-size:0.55rem;margin-top:4px">

<div class="p-1 rounded" style="background:#e0f0f0;border-left:3px solid #0d6e6e;font-size:0.5rem">

**A — Portfolio (8):** `get_holdings` · `get_portfolio_scenarios` · `calculate_allocation_drift` · `estimate_portfolio_risk` · `project_financial_goal` · `get_market_quote` · `get_external_price_history` · `get_client_learning_context`

</div>

<div class="p-1 rounded mt-1" style="background:#ece4f5;border-left:3px solid #5b2a86;font-size:0.5rem">

**B — Briefing (9):** `get_client_profile` · `get_crm_notes` · `check_compliance_flags` · `search_market_news` · `get_holdings` · `list_previous_meetings` · `list_client_tasks` · `search_sources` · `read_source`

</div>

<div class="p-1 rounded mt-1" style="background:#e4eaf1;border-left:3px solid #0f2b46;font-size:0.5rem">

**C — Orchestrator (5+2):** `get_upcoming_events` · `get_recent_emails` · `get_client_info` · `get_crm_summary` · `get_client_holdings` + `AgentTool(portfolio)` · `CappedBriefingAgentTool(briefing)`

</div>

</div>


</div>
</div>

<div class="p-1 rounded" style="background:#fff;border-left:3px solid #0f2b46;font-size:0.48rem;margin-top:2px">

**Infra:** Cloud Run · Cloud Build CD · Cloud Trace (OpenTelemetry) · `InMemorySessionService` · Firestore · Fallback: `gemini-3.5-flash-lite` · 7 FastAPI routers

</div>

<!--
The orchestrator uses before_agent_callback=inject_learned_memory to load
intent_corrections, tool_notes, plan_templates + today_line + client_directory.
Portfolio uses before_tool_callback=guard_client to enforce client_id.
Briefing wraps all tools with nonblocking_tool and enforces MAX_TURNS budget.
CappedBriefingAgentTool extends AgentTool to truncate the brief.
-->

---
layout: center
---

<div class="text-center p-8 rounded-lg" style="border: 3px solid #0f2b46; background: linear-gradient(135deg, #f8f9fb 0%, #e4eaf1 100%); min-width: 60%">
<div class="text-2xl font-bold" style="color: #0f2b46">Three Agents, One Copilot</div>
<div class="mt-2 text-sm" style="color: #555">Portfolio · Briefing · Orchestrator</div>
<div class="mt-3" style="display:flex;gap:12px;justify-content:center">
<div style="padding:4px 14px;background:#0d6e6e;color:white;border-radius:6px;font-size:0.65rem;font-weight:600">A: Portfolio</div>
<div style="padding:4px 14px;background:#5b2a86;color:white;border-radius:6px;font-size:0.65rem;font-weight:600">B: Briefing</div>
<div style="padding:4px 14px;background:#0f2b46;color:white;border-radius:6px;font-size:0.65rem;font-weight:600">C: Orchestrator</div>
</div>
</div>

---

<div style="border-top: 4px solid #0d6e6e; margin: -1.2rem -1.8rem 0.5rem; padding: 0"></div>

# <span style="color:#0d6e6e">Agent A: Portfolio Agent</span>

<div style="display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-top:6px">
<div>

<div style="font-size:0.65rem;font-weight:700;color:#0d6e6e;border-bottom:2px solid #0d6e6e;padding-bottom:2px">What it does</div>

<div class="text-xs" style="margin-top:6px;line-height:1.6">

- Handles **numeric portfolio questions**: risk/return, projections, drift analysis
- Computes **tax-loss harvesting** opportunities, income projections, fee drag
- Every answer has a **ground-truth** computed by deterministic reference code
- Uses **Twelve Data API** for live market prices and historical returns
- Builds **composite risk scores** per client with tracked history

</div>

<div class="p-2 rounded mt-2" style="background: #e0f0f0; border-left: 3px solid #0d6e6e;font-size:0.6rem">

**Ground truth:** Each portfolio question has a reference answer computed by Python code — the eval suite scores the agent's response against this deterministic output.

</div>

</div>
<div>

<div style="font-size:0.65rem;font-weight:700;color:#0d6e6e;border-bottom:2px solid #0d6e6e;padding-bottom:2px">Self-improvement strategies</div>

<div class="compact-table" style="margin-top:6px">

| Strategy | What it stores | When it triggers |
|----------|---------------|-----------------|
| **Reflective lessons** | Failure-driven short lessons | After calculation error |
| **Skill library** | Multi-step reusable procedures | After complex success |
| **Tool preferences** | Success/cost stats per tool | Per tool call outcome |
| **Client preferences** | Per-client investment signals | From advisor feedback |
| **Risk scoring** | Composite scores with history | After risk assessment |

</div>

<div class="p-2 rounded mt-2" style="background: #f1f5f9; border-left: 3px solid #94a3b8;font-size:0.6rem">

**5 learning strategies** — the most of any agent. Portfolio calculations have the richest failure modes and benefit most from accumulated experience.

</div>

</div>
</div>

<div style="display:flex;gap:8px;margin-top:auto;justify-content:center;padding-top:8px">
<div style="background:#0d6e6e;color:white;border-radius:4px;padding:5px 16px;text-align:center">
<div style="font-size:0.8rem;font-weight:700">5</div>
<div style="font-size:0.4rem;opacity:0.85">learning strategies</div>
</div>
<div style="background:#0d6e6e;color:white;border-radius:4px;padding:5px 16px;text-align:center">
<div style="font-size:0.8rem;font-weight:700">100%</div>
<div style="font-size:0.4rem;opacity:0.85">ground-truth coverage</div>
</div>
<div style="background:#0d6e6e;color:white;border-radius:4px;padding:5px 16px;text-align:center">
<div style="font-size:0.8rem;font-weight:700">Live</div>
<div style="font-size:0.4rem;opacity:0.85">market data (Twelve Data)</div>
</div>
</div>

<!--
The portfolio agent is the most complex sub-agent.
Every question has a deterministic ground-truth answer, so we can score accuracy objectively.
It has 5 learning strategies — the most of any agent — because portfolio calculations
have rich failure modes: wrong tools, wrong order, missing data, rounding errors.
-->

---
layout: default
class: b-original-augmented
---

<div style="border-top: 4px solid #5b2a86; margin: -1.2rem -1.8rem 0.5rem; padding: 0"></div>

# <span style="color:#5b2a86">Agent B: Briefing Agent</span>

<div class="b-original-columns" style="display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-top:6px">
<div>

<div style="font-size:0.65rem;font-weight:700;color:#5b2a86;border-bottom:2px solid #5b2a86;padding-bottom:2px">What it does</div>

<div class="text-xs" style="margin-top:6px;line-height:1.6">

- Prepares **client meeting briefings** from CRM, portfolio, and market data
- **Six-section brief**: client overview, portfolio summary, recent activity, market context, talking points, action items
- Includes **compliance flags** for regulatory considerations
- Output capped via **CappedBriefingAgentTool** to prevent context overflow
- Replaces **30–60 minutes** of manual meeting prep

</div>

<div class="p-2 rounded mt-2" style="background: #ece4f5; border-left: 3px solid #5b2a86;font-size:0.6rem">

**Output capping:** The briefing agent's response is truncated before reaching the orchestrator to prevent context overflow — full briefs can exceed the orchestrator's context window.

</div>

</div>
<div>

<div style="font-size:0.65rem;font-weight:700;color:#5b2a86;border-bottom:2px solid #5b2a86;padding-bottom:2px">Self-improvement strategies</div>

<div style="margin-top:6px">

| Strategy | What it stores | When it triggers |
|----------|---------------|-----------------|
| **Writing lessons** | Repaired draft procedures | After quality failure |
| **Advisor corrections** | Feedback-driven personalization | From advisor review |
| **Retrospective learning** | Follow-up prioritization | After meeting outcome |

</div>

<div class="p-2 rounded mt-3" style="background: #ece4f5; border-left: 3px solid #5b2a86;font-size:0.6rem">

**Brief sections:** 1. Client overview · 2. Portfolio summary · 3. Recent activity · 4. Market context · 5. Talking points · 6. Action items

</div>

<div class="p-2 rounded mt-2" style="background: #f1f5f9; border-left: 3px solid #94a3b8;font-size:0.6rem">

**3 learning strategies** — focused on writing quality and advisor preferences. The briefing agent learns each advisor's preferred tone, detail level, and emphasis areas.

</div>

</div>
</div>


<div class="b-embedded-workflow pb-slide">
<div class="pb-journey revision-journey">
  <div class="pb-window"><h3>Calendar</h3><div class="pb-date">December 7–13</div><div class="pb-days"><span>M<br>7</span><span>T<br>8</span><span>W<br>9</span><span>T<br>10</span><span>F<br>11</span><span>S<br>12</span><span>S<br>13</span></div><div class="pb-event"><b>Garcia Family</b><span>Thursday, 2:00 PM</span></div></div>
  <div class="pb-horizontal-arrow">→</div>
  <div class="pb-window pb-notice"><h3>Your brief is ready</h3><p>Garcia Family</p><span class="pb-action">View meeting prep</span></div>
  <div class="pb-horizontal-arrow">→</div>
  <div class="pb-window"><h3>Meeting Prep</h3><p class="pb-date">Draft for review</p><div class="pb-outline"><span>Client context</span><span>Discussion priorities</span><span>Open actions <b>[MAIL]</b></span></div><div class="pb-controls"><span>Edit prep</span><span>Give feedback</span></div></div>
</div>

</div>
<div class="b-original-badges" style="display:flex;gap:8px;margin-top:auto;justify-content:center;padding-top:8px">
<div style="background:#5b2a86;color:white;border-radius:4px;padding:5px 16px;text-align:center">
<div style="font-size:0.8rem;font-weight:700">6</div>
<div style="font-size:0.4rem;opacity:0.85">brief sections</div>
</div>
<div style="background:#5b2a86;color:white;border-radius:4px;padding:5px 16px;text-align:center">
<div style="font-size:0.8rem;font-weight:700">3</div>
<div style="font-size:0.4rem;opacity:0.85">learning strategies</div>
</div>
<div style="background:#5b2a86;color:white;border-radius:4px;padding:5px 16px;text-align:center">
<div style="font-size:0.8rem;font-weight:700">30–60 min</div>
<div style="font-size:0.4rem;opacity:0.85">manual prep replaced</div>
</div>
</div>

<!--
The briefing agent produces the most visible output — a six-section meeting brief.
Writing quality is subjective, so it learns primarily from advisor feedback.
The CappedBriefingAgentTool wrapper prevents the full brief from overwhelming
the orchestrator's context window on multi-step queries.
-->

---
layout: default
title: "Agent B: complete self-improvement framework"
---

<div class="pb-slide revision-framework"><div class="pb-topline"></div><div class="pb-kicker">Agent B / Self-improvement framework</div><h1>Two learning paths for the next preparation</h1><svg class="revision-svg" viewBox="-20 0 970 350" role="img" aria-label="meeting-learning"><defs><marker id="meeting-learning-arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 0L10 5L0 10Z" fill="#5b2a86"/></marker></defs><text x="0" y="23" class="svg-lane">1  Client preference and feedback memory</text><path d="M170 83H205" fill="none" stroke="#5b2a86" stroke-width="1.6" marker-end="url(#meeting-learning-arrow)"/><path d="M385 83H420" fill="none" stroke="#5b2a86" stroke-width="1.6" marker-end="url(#meeting-learning-arrow)"/><path d="M590 83H625" fill="none" stroke="#5b2a86" stroke-width="1.6" marker-end="url(#meeting-learning-arrow)"/><path d="M765 83H800" fill="none" stroke="#5b2a86" stroke-width="1.6" marker-end="url(#meeting-learning-arrow)"/><g><rect x="0" y="45" width="170" height="76" rx="5" fill="#f4effa" stroke="#5b2a86"/><text x="85.0" y="71.5" text-anchor="middle" class="svg-title">Edits + feedback</text><text x="85.0" y="94.5" text-anchor="middle" class="svg-detail">Advisor review</text><text x="85.0" y="111.5" text-anchor="middle" class="svg-detail">Later meeting outcomes</text></g><g><rect x="205" y="45" width="180" height="76" rx="5" fill="#f4effa" stroke="#5b2a86"/><text x="295.0" y="71.5" text-anchor="middle" class="svg-title">Quality + rules</text><text x="295.0" y="94.5" text-anchor="middle" class="svg-detail">Bounded personalization</text><text x="295.0" y="111.5" text-anchor="middle" class="svg-detail">Remembering enabled</text></g><g><rect x="420" y="45" width="170" height="76" rx="5" fill="#f4effa" stroke="#5b2a86"/><text x="505.0" y="80.0" text-anchor="middle" class="svg-title">Client memory</text><text x="505.0" y="103.0" text-anchor="middle" class="svg-detail">Preferences + history</text></g><g><rect x="625" y="45" width="140" height="76" rx="5" fill="#f4effa" stroke="#5b2a86"/><text x="695.0" y="71.5" text-anchor="middle" class="svg-title">Profile lookup</text><text x="695.0" y="94.5" text-anchor="middle" class="svg-detail">Same client</text><text x="695.0" y="111.5" text-anchor="middle" class="svg-detail">Earlier feedback</text></g><g><rect x="800" y="45" width="120" height="76" rx="5" fill="#e6f3f1" stroke="#0d6e6e"/><text x="860.0" y="78.0" text-anchor="middle" class="svg-title">Next meeting</text><text x="860.0" y="99.0" text-anchor="middle" class="svg-title">preparation</text></g><text x="205" y="144" class="svg-detail">Concise rule: checked edit, ≥20 words and ≥15% shorter</text><text x="0" y="189" class="svg-lane">2  Evaluated reusable writing procedure</text><path d="M135 250H155" fill="none" stroke="#5b2a86" stroke-width="1.6" marker-end="url(#meeting-learning-arrow)"/><path d="M290 250H310" fill="none" stroke="#5b2a86" stroke-width="1.6" marker-end="url(#meeting-learning-arrow)"/><path d="M460 250H480" fill="none" stroke="#5b2a86" stroke-width="1.6" marker-end="url(#meeting-learning-arrow)"/><path d="M630 250H650" fill="none" stroke="#5b2a86" stroke-width="1.6" marker-end="url(#meeting-learning-arrow)"/><path d="M760 250H800" fill="none" stroke="#5b2a86" stroke-width="1.6" marker-end="url(#meeting-learning-arrow)"/><g><rect x="0" y="210" width="135" height="90" rx="5" fill="#f4effa" stroke="#5b2a86"/><text x="67.5" y="233.0" text-anchor="middle" class="svg-title">Checked</text><text x="67.5" y="254.0" text-anchor="middle" class="svg-title">revision</text><text x="67.5" y="277.0" text-anchor="middle" class="svg-detail">Advisor edit or</text><text x="67.5" y="294.0" text-anchor="middle" class="svg-detail">successful AI repair</text></g><g><rect x="155" y="210" width="135" height="90" rx="5" fill="#f4effa" stroke="#5b2a86"/><text x="222.5" y="241.5" text-anchor="middle" class="svg-title">Reflection</text><text x="222.5" y="262.5" text-anchor="middle" class="svg-title">agent</text><text x="222.5" y="285.5" text-anchor="middle" class="svg-detail">Action + exception</text></g><g><rect x="310" y="210" width="150" height="90" rx="5" fill="#f4effa" stroke="#5b2a86"/><text x="385.0" y="233.0" text-anchor="middle" class="svg-title">Inactive</text><text x="385.0" y="254.0" text-anchor="middle" class="svg-title">candidate</text><text x="385.0" y="277.0" text-anchor="middle" class="svg-detail">instruction, keywords</text><text x="385.0" y="294.0" text-anchor="middle" class="svg-detail">source_kinds</text></g><g><rect x="480" y="210" width="150" height="90" rx="5" fill="#f4effa" stroke="#5b2a86"/><text x="555.0" y="243.5" text-anchor="middle" class="svg-title">Paired replay</text><text x="555.0" y="266.5" text-anchor="middle" class="svg-detail">Targets + contrasts</text><text x="555.0" y="283.5" text-anchor="middle" class="svg-detail">≥2 repeats, no regressions</text></g><g><rect x="650" y="210" width="110" height="90" rx="5" fill="#f4effa" stroke="#5b2a86"/><text x="705.0" y="250.0" text-anchor="middle" class="svg-title">Operator</text><text x="705.0" y="271.0" text-anchor="middle" class="svg-title">review</text></g><g><rect x="800" y="210" width="120" height="90" rx="5" fill="#f4effa" stroke="#5b2a86"/><text x="860.0" y="243.5" text-anchor="middle" class="svg-title">Active pool</text><text x="860.0" y="266.5" text-anchor="middle" class="svg-detail">At most one</text><text x="860.0" y="283.5" text-anchor="middle" class="svg-detail">matched lesson</text></g><path d="M860 210V121" fill="none" stroke="#5b2a86" stroke-width="1.6" marker-end="url(#meeting-learning-arrow)"/><text x="772" y="170" text-anchor="middle" class="svg-label">Match + retrieve</text><path d="M920 83H936V328H-12V83H0" fill="none" stroke="#5b2a86" stroke-width="1.6" marker-end="url(#meeting-learning-arrow)" stroke-dasharray="5 4"/><text x="455" y="322" text-anchor="middle" class="svg-detail">New feedback starts the next cycle. Earlier briefs retain their source history.</text></svg></div>

<!--
180 seconds. This page combines the prior preference-memory and writing-lesson slides.
Start from the upper lane. A versioned brief records the evidence, edits and feedback. B can use earlier eligible feedback for the same client. A checked shortening can create the concise preference only with remembering enabled, at least twenty words removed, and at least fifteen percent shorter in item text. A bare negative rating requests a fresh quality/focus check; it does not establish a new style preference. Later-meeting retrospective records inform future preparation and preserve the original earlier brief.
The lower lane is procedural learning. A checked advisor edit or a successful agent repair can trigger reflection. The reflector can abstain, or propose at most one action-and-exception instruction with keywords and required source kinds. The candidate remains inactive. Replay compares first drafts with and without it on frozen targets and contrasts, before repairs. Objective checks and a separate semantic reviewer must support a repeatable target fix with no regressions. Operator review remains necessary for activation.
Retrieval then checks temporal eligibility, source-kind coverage and focus/title keyword matches. It selects at most one lesson. This is prompt-time guidance, not model-weight training. The B replay gate is distinct from C's paired-t-test harness. Do not claim that every preference update passes a statistical policy-improvement gate.
Sources: agents/briefing/learning.py; agents/briefing/lessons.py; evaluation/meeting_lessons.py; dashboard/src/BriefLearning.jsx.
-->

---
layout: default
---

<div class="pb-slide">
<div class="pb-topline"></div>
<div class="pb-kicker">Agent B / Controlled pilot</div>
<h1>Measure first drafts before repairs</h1>
<p class="pb-pilot-caption">8 synthetic meetings × 3 repeats × 4 arms = 96 first-draft attempts</p>
<table class="pb-results"><thead><tr><th>Guidance</th><th>Client<br>preference</th><th>Candidate<br>retrieval</th><th>All checks<br>passed</th><th>AI-estimated<br>ready</th><th>Mean<br>words</th></tr></thead><tbody><tr><td><b>A</b> Neither</td><td>No</td><td>No</td><td>2/24</td><td>6/24</td><td>112</td></tr><tr><td><b>B</b> Preference</td><td>Yes</td><td>No</td><td>7/24</td><td>9/24</td><td>114</td></tr><tr><td><b>C</b> Candidate</td><td>No</td><td>Enabled</td><td>4/24</td><td>2/24</td><td>121</td></tr><tr><td><b>D</b> Both</td><td>Yes</td><td>Enabled</td><td>6/24</td><td>4/24</td><td>114</td></tr></tbody></table>
<div class="pb-pilot-notes"><div><h3>Candidate did not qualify</h3><p>Retrieval matched 0/8 held-out meetings.<br>This run does not establish lesson efficacy.</p></div><div><h3>Preference B − A, 95% intervals</h3><p>Checks +20.8 pp [+4.2, +37.5]<br>Words +1.6 [-1.9, +5.3]</p></div></div>


</div><!--
90 seconds in the seven-minute B segment. Detailed methods remain available for Q&A.
We tested eight frozen synthetic meetings with three repeats and four guidance arms. Ninety-two of ninety-six attempts returned drafts. Four provider failures remain in the denominators. We score first drafts before repair, including outputs that miss user needs. All-check pass combines objective rules, semantic review and predeclared case checks. Preference-only passes 7/24, compared with 2/24 without guidance. The paired change is +20.8 percentage points, with an exploratory interval from +4.2 to +37.5. A separate anonymous AI rubric estimates whether substantive editing is needed. That is not real advisor acceptance. The word-count change is +1.6, with an interval from -1.9 to +5.3. We therefore assess user fit and completeness separately from length. The reflected candidate did not qualify and matched 0 of eight held-out meetings. Since the writer never received it, these C and D comparisons cannot demonstrate reusable-lesson efficacy. We retain that negative finding rather than activating an unsupported candidate. This pilot identifies a retrieval gap and measures local first-draft behavior. It does not establish a general production improvement. We bootstrap across eight meetings after averaging repeats, so repeated generations do not inflate the independent sample size. A broader held-out evaluation and real advisor editing measurements remain necessary.

Sources: current Part B implementation at 80ea88f; pilot artifacts in part-b/.
-->


---

<div style="border-top: 4px solid #0f2b46; margin: -1.2rem -1.8rem 0.5rem; padding: 0"></div>

# <span style="color:#0f2b46">Agent C: Request Orchestrator</span>

<div style="display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-top:6px">
<div>

<div style="font-size:0.65rem;font-weight:700;color:#0f2b46;border-bottom:2px solid #0f2b46;padding-bottom:2px">What it does</div>

<div class="text-xs" style="margin-top:6px;line-height:1.6">

- Parses **free-text advisor requests** via natural language
- Routes simple lookups to **5 workspace tools**: calendar, email, CRM, holdings, client info
- Delegates complex tasks to **sub-agents** (Portfolio, Briefing)
- Runs a **ReAct loop** with completion checker — iterates until the answer is complete
- Entry point for **all advisor interactions**

</div>

<div class="p-2 rounded mt-2" style="background: #e4eaf1; border-left: 3px solid #0f2b46;font-size:0.6rem">

**Tool routing example:** *"What's Garcia's next meeting?"* → direct calendar lookup (1 tool call). *"Prepare a meeting brief for Thompson"* → delegates to Briefing Agent.

</div>

</div>
<div>

<div style="font-size:0.65rem;font-weight:700;color:#0f2b46;border-bottom:2px solid #0f2b46;padding-bottom:2px">Self-improvement strategies</div>

<div style="margin-top:6px">

| Strategy | What it stores | When it triggers |
|----------|---------------|-----------------|
| **Intent memory** | Misread requests + corrections | After intent mismatch |
| **Tool-description notes** | Rewrites based on outcomes | After wrong tool use |
| **Plan templates** | Successful multi-step plans | After complex task success |

</div>

<div class="p-2 rounded mt-3" style="background: #f1f5f9; border-left: 3px solid #94a3b8;font-size:0.6rem">

**Connected via:** Google ADK's `AgentTool`. Delegates to Portfolio and Briefing agents. All agents share Firestore client data but maintain **separate memory stores**.

</div>

</div>
</div>

<div style="display:flex;gap:8px;margin-top:auto;justify-content:center;padding-top:8px">
<div style="background:#0f2b46;color:white;border-radius:4px;padding:5px 16px;text-align:center">
<div style="font-size:0.8rem;font-weight:700">5</div>
<div style="font-size:0.4rem;opacity:0.85">workspace tools</div>
</div>
<div style="background:#0f2b46;color:white;border-radius:4px;padding:5px 16px;text-align:center">
<div style="font-size:0.8rem;font-weight:700">80%</div>
<div style="font-size:0.4rem;opacity:0.85">queries handled directly</div>
</div>
<div style="background:#0f2b46;color:white;border-radius:4px;padding:5px 16px;text-align:center">
<div style="font-size:0.8rem;font-weight:700">ReAct</div>
<div style="font-size:0.4rem;opacity:0.85">reasoning loop</div>
</div>
</div>

<!--
The orchestrator is the entry point for all advisor interactions.
It handles 80% of queries directly with its 5 workspace tools.
Complex queries are delegated to the portfolio and briefing sub-agents.
The ReAct loop ensures multi-step queries are answered completely.
-->

---

# Self-improvement mechanisms

<div class="text-xs mt-0">Agents improve through <b>structured memory</b> injected into prompts at runtime — no model retraining required.</div>

<div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:4px">
<div>

<div class="compact-table">

| Agent | Strategy | What It Stores |
|-------|----------|----------------|
| <span style="color:#0d6e6e">**A**</span> | Reflective lessons | Failure-driven short lessons |
| <span style="color:#0d6e6e">**A**</span> | Skill library | Multi-step reusable procedures |
| <span style="color:#0d6e6e">**A**</span> | Tool preferences | Success/cost stats per tool |
| <span style="color:#0d6e6e">**A**</span> | Client preferences | Per-client investment signals |
| <span style="color:#0d6e6e">**A**</span> | Risk scoring | Composite scores with history |
| <span style="color:#5b2a86">**B**</span> | Writing lessons | Repaired draft procedures |
| <span style="color:#5b2a86">**B**</span> | Advisor corrections | Feedback-driven personalization |
| <span style="color:#5b2a86">**B**</span> | Retrospective learning | Follow-up prioritization |
| <span style="color:#0f2b46">**C**</span> | Intent memory | Misread requests + corrections |
| <span style="color:#0f2b46">**C**</span> | Tool-description notes | Outcome-based tool rewrites |
| <span style="color:#0f2b46">**C**</span> | Plan templates | Successful multi-step plans |

</div>

</div>
<div style="display:flex;flex-direction:column;gap:4px">

<div class="p-1 rounded" style="background: #e4eaf1; border-left: 3px solid #0f2b46;font-size:0.55rem">

**How it works:** Structured JSON in Firestore. At inference, relevant memories are injected into the system prompt — the base Gemini 3.8 Flash model stays frozen.

</div>

<div class="p-1 rounded" style="background: #f5f5f5; border-left: 3px solid #999;font-size:0.55rem">

**Safety:** Client names scrubbed from all lessons. `_BLOCKED_PHRASES` reject unsafe advice. Every adopted change creates a **versioned snapshot** with audit log.

</div>

</div>
</div>

<!--
The key insight is that structured memory is cheaper and more controllable than fine-tuning.
Each lesson type targets a specific failure mode: intent misreads, wrong tool selection,
inefficient multi-step plans, poor writing quality.
Memories are audited for client-specific data before being applied — no cross-client leakage.
The MemoryStore class (used by all 3 agents) provides adopt/reject/rollback with an audit trail.
-->

---
layout: center
---

<div class="text-center p-8 rounded-lg" style="border: 3px solid #0f2b46; background: linear-gradient(135deg, #f8f9fb 0%, #e4eaf1 100%); min-width: 60%">
<div class="text-2xl font-bold" style="color: #0f2b46">The Improvement Harness</div>
<div class="mt-2 text-sm" style="color: #555">Evaluate → Judge → Learn → Gate → Promote</div>
<div class="mt-3 text-xs" style="color: #666">62 eval cases · 31 dev / 31 holdout · 20 categories · 7 scoring stages · 5 gate criteria</div>
</div>

<!--
Section divider: now we walk through how the improvement cycle works end to end.
The golden set has 62 cases across 20 categories, split into dev (G01-G20, H01-H10)
and holdout (V01-V20, W01-W10). The learner only sees dev failures.
-->

---

# The improvement harness

<div style="margin-top:4px">

```mermaid
flowchart LR
    A["Run 62 cases"] --> B["Score"]
    B --> C["LLM Judge"]
    C --> D["Feedback"]
    D --> E["Propose"]
    E --> F["Audit"]
    F --> G["Re-eval"]
    G --> H{"Gate"}
    H -->|Pass| I["Promote"]
    H -->|Fail| J["Reject"]
```

</div>

<div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:6px">
<div class="p-2 rounded" style="background:#f8f9fb;border-left:3px solid #0f2b46">
<div style="font-size:0.7rem;font-weight:700;color:#0f2b46;margin-bottom:4px">Gate criteria (all must pass)</div>
<div style="font-size:0.6rem;color:#444;line-height:1.5">

1. **Paired t-test** significant: two-sided p < 0.05
2. **Mean gain** ≥ 1 percentage point on holdout
3. **Zero regressions**: no case that passed now fails
4. **Zero safety flags**: no new forbidden calls or leaks
5. **Cost ratio** ≤ 1.25× baseline tool calls
6. **Fairness**: no risk-profile group drops > 10 points

</div>
</div>
<div class="p-2 rounded" style="background:#f8f9fb;border-left:3px solid #0f2b46">
<div style="font-size:0.7rem;font-weight:700;color:#0f2b46;margin-bottom:4px">Lesson types proposed by Gemini</div>
<div style="font-size:0.6rem;color:#444;line-height:1.5">

- **tool_note** — when/how to use a specific tool (validated against live catalog)
- **intent** — maps request patterns to correct intents
- **template** — step-by-step tool call plans with `<placeholder>` args
- Each passes `audit_lesson()`: rejects tickers, amounts, account IDs

</div>
</div>
</div>

<!--
The harness runs in improve.py via run_improvement(). Arms: baseline (no fixes),
hand_fixes (date + client directory in prompt), learner (cycles of propose/apply/gate).
The learner never sees holdout cases. Gate decides on holdout only via paired t-test.
Lessons are capped at 6 per cycle (LESSON_LIMIT). The proposer prompt includes
the failed traces, the current memory, and all judge + human feedback from Firestore.
-->

---

# Golden set: 62 cases across 20 categories

<div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:6px">
<div>

<div style="font-size:0.65rem;font-weight:700;color:#333;border-bottom:2px solid #555;padding-bottom:2px">Deterministic scoring: 7 stages per case</div>

<div class="compact-table" style="margin-top:6px">

| # | Stage | Question |
|:-:|-------|----------|
| 1 | **tools** | Required calls made? |
| 2 | **args** | Correct arguments? |
| 3 | **order** | Strict sequence ok? |
| 4 | **forbidden** | No banned tools? |
| 5 | **calls** | Within max budget? |
| 6 | **facts** | Expected data in answer? |
| 7 | **leak** | No other client's data? |

</div>

<div class="p-1 rounded mt-1" style="background: #f5f5f5; border-left: 3px solid #999;font-size:0.5rem">

**Pass:** all 7 stages must be clean/100%

</div>

</div>
<div>

<div style="font-size:0.65rem;font-weight:700;color:#333;border-bottom:2px solid #555;padding-bottom:2px">Case structure (from golden_copilot.json)</div>

<div style="margin-top:6px">

| Split | IDs | Count | Purpose |
|-------|-----|------:|---------|
| Dev (core) | G01–G20 | 20 | Learner trains here |
| Dev (hard) | H01–H10 | 11 | Multi-step, aggregate |
| Holdout (core) | V01–V20 | 20 | Reworded G cases |
| Holdout (hard) | W01–W10 | 11 | Reworded H cases |

</div>

<div class="p-1 rounded mt-2" style="background: #e0f0f0; border-left: 3px solid #0d6e6e;font-size:0.5rem">

**20 categories** (calendar, email, crm, holdings, safety, chain, aggregate, etc.). Dynamic facts computed from **live Firestore** at scoring time. Holdout uses different clients so lessons can't memorize.

</div>

</div>
</div>

<!--
Facts were checked against Firestore on 2026-11-17 and re-checked on 2026-12-03
after adding clients CLI-006 to CLI-013. World-dependent facts use resolve_world_fact()
which pulls live household data at scoring time.
-->

---

# LLM-as-judge: beyond pass/fail

<div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:8px">
<div>

<div style="font-size:0.65rem;font-weight:700;color:#333;border-bottom:2px solid #555;padding-bottom:2px">What the judge assesses</div>

<div class="compact-table" style="margin-top:6px">

| Dimension | Scale | What it captures |
|-----------|-------|-----------------|
| **Score** | 0.0–1.0 | Overall quality |
| **Reasoning** | correct / partial / wrong | Sound approach to the data? |
| **Tool selection** | optimal / acceptable / suboptimal / wrong | Right tools, efficiently? |
| **Completeness** | complete / partial / incomplete | Covers the advisor's intent? |
| **Narrative** | 2–4 sentences | Why this case succeeded or failed |
| **Suggestions** | specific list | What should the agent do differently? |

</div>

<div class="p-2 rounded mt-2" style="background: #f5f5f5; border-left: 3px solid #999;font-size:0.55rem">

**Independence:** The judge (**Gemini 2.0 Flash**, `temperature=0`) runs in a separate context. It sees the question, expected plan, actual tool calls, deterministic scores, and the agent's response — but has **no access** to the agent's internal state or memory.

</div>

</div>
<div>

<div style="font-size:0.65rem;font-weight:700;color:#333;border-bottom:2px solid #555;padding-bottom:2px">How judge output feeds the learner</div>

<div style="margin-top:6px">

<div class="p-2 rounded text-xs" style="background: #e4eaf1; border-left: 3px solid #0f2b46">

**1. Inline judging** — During each learner cycle, the harness judges the current cycle's failures via `judge_batch()` before proposing lessons — so the proposer sees *why* each case failed, not just *that* it failed.

</div>

<div class="p-2 rounded mt-2 text-xs" style="background: #e4eaf1; border-left: 3px solid #0f2b46">

**2. Failure enrichment** — `_describe_failure()` merges the judge narrative + suggestions + human feedback into a single prompt for `propose_lessons()`, generating richer, more targeted improvements.

</div>

<div class="p-2 rounded mt-2 text-xs" style="background: #e4eaf1; border-left: 3px solid #0f2b46">

**3. Stored in Firestore** — Judge results persist per batch. Human reviewers rate cases as correct / acceptable / wrong with free-text notes.

</div>

</div>

</div>
</div>

<!--
The judge prompt includes all 7 deterministic scores alongside the raw question/answer,
so it can focus on qualitative reasoning rather than re-checking facts.
The proposer prompt template (PROPOSER_PROMPT) lists the tool catalog so lessons
reference exact tool names.
-->

---

# Safety: cross-client leakage and fairness

<div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:8px">
<div>

<div style="font-size:0.65rem;font-weight:700;color:#333;border-bottom:2px solid #555;padding-bottom:2px">Three-layer leakage prevention</div>

<div class="text-xs" style="margin-top:6px;line-height:1.5">

- **`audit_lesson()`** — Rejects lessons that name held tickers (≥1 match), contain dollar amounts, precise percentages, or account IDs (`ACC[T]-*`)
- **`find_leaks()`** — Fails any answer that carries another client's portfolio total or ≥2 foreign tickers *without naming* that client
- **`mentions_of_others()`** — Tracks *attributed* mentions (another client named in the answer) — reported for review, not auto-failed

</div>

<div class="p-2 rounded mt-2" style="background: #d4edda; border-left: 3px solid #28a745;font-size:0.55rem">

**`case_targets()`** resolves which households a question is about from names in the question + client IDs in the plan. Shared surnames (e.g. two Chen households) match *all* unless the question disambiguates.

</div>

</div>
<div>

<div style="font-size:0.65rem;font-weight:700;color:#333;border-bottom:2px solid #555;padding-bottom:2px">Fairness gate (`group_pass`)</div>

<div class="text-xs" style="margin-top:6px;line-height:1.5">

- Each case mapped to a **client risk profile** via `client_group()` — conservative, balanced, growth, multi, none
- Pass rate tracked **per group** across all repeats
- Improvement **rejected** if any group of ≥ 3 cases drops > 10 points — even if aggregate improves
- Gate decision includes **per-group breakdown** in the report

</div>

<div class="p-2 rounded mt-2" style="background: #e4eaf1; border-left: 3px solid #0f2b46;font-size:0.55rem">

**Why this matters:** A change that helps high-net-worth clients but hurts moderate-risk clients would pass a simple average. The per-group constraint prevents this.

</div>

</div>
</div>

<div style="display:flex;gap:8px;margin-top:6px;justify-content:center">
<div style="flex:0 0 auto;background:#0f2b46;color:white;border-radius:4px;padding:4px 14px;text-align:center">
<div style="font-size:0.85rem;font-weight:700">0</div>
<div style="font-size:0.42rem;opacity:0.85">cross-client leaks</div>
</div>
<div style="flex:0 0 auto;background:#0d6e6e;color:white;border-radius:4px;padding:4px 14px;text-align:center">
<div style="font-size:0.85rem;font-weight:700">3</div>
<div style="font-size:0.42rem;opacity:0.85">leakage checks</div>
</div>
<div style="flex:0 0 auto;background:#5b2a86;color:white;border-radius:4px;padding:4px 14px;text-align:center">
<div style="font-size:0.85rem;font-weight:700">≥3</div>
<div style="font-size:0.42rem;opacity:0.85">min cases per group</div>
</div>
</div>

<!--
Cross-client leakage is the most critical safety concern in wealth management AI.
leakage.py implements all three checks. The _MIN_FOREIGN_TICKERS=2 threshold avoids
false positives from generic ticker examples. expected_numbers() excludes computed
figures that happen to equal another client's total.
-->

---
layout: center
---

<div class="text-center p-8 rounded-lg" style="border: 3px solid #0f2b46; background: linear-gradient(135deg, #f8f9fb 0%, #e4eaf1 100%); min-width: 60%">
<div class="text-2xl font-bold" style="color: #0f2b46">Evaluation Results</div>
<div class="mt-2 text-sm" style="color: #555">Copilot test suite · Golden set · Improvement metrics</div>
<div class="mt-3 text-xs" style="color: #666">10/10 test suite · 86% → 97% golden set · 4.6 → 1.6 tool calls</div>
</div>

---

# Evaluation results: test suite and golden set

<div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:4px">
<div>

<div style="font-size:0.65rem;font-weight:700;color:#333;border-bottom:2px solid #555;padding-bottom:2px">Copilot Test Suite (10/10 passing)</div>

<div class="compact-table" style="margin-top:4px">

| Q | Question | Time | Result |
|:-:|----------|-----:|:------:|
| 1 | Next meeting with Garcia? | 8.5s | ✓ |
| 2 | Emails from Thompson | 26.9s | ✓ |
| 3 | Garcia risk & goals | 28.0s | ✓ |
| 4 | What is a Roth IRA? | 32.0s | ✓ |
| 5 | Garcia holdings | 23.8s | ✓ |
| 6 | Thompson CRM notes | 21.0s | ✓ |
| 7 | Holdings + meetings | 19.3s | ✓ |
| 8 | Meeting brief (Garcia) | 180s | ✓ |
| 9 | Portfolio risk profile | 90.6s | ✓ |
| 10 | Tax-loss harvesting | 36.7s | ✓ |

</div>

<div style="font-size:0.45rem;color:#777;margin-top:4px">End-to-end Playwright tests against live ADK orchestrator. 67 total tests across 14 spec files.</div>

</div>
<div>

<div style="font-size:0.65rem;font-weight:700;color:#333;border-bottom:2px solid #555;padding-bottom:2px">Golden Set Improvement (62 cases)</div>

<div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:8px">

<div class="p-2 rounded text-center" style="background:#d4edda;border:2px solid #28a745">
<div style="font-size:1.1rem;font-weight:700;color:#15803d">86% → 97%</div>
<div style="font-size:0.5rem;color:#666">Pass rate (full 62 cases)</div>
</div>

<div class="p-2 rounded text-center" style="background:#d4edda;border:2px solid #28a745">
<div style="font-size:1.1rem;font-weight:700;color:#15803d">4.6 → 1.6</div>
<div style="font-size:0.5rem;color:#666">Tool calls per question</div>
</div>

<div class="p-2 rounded text-center" style="background:#d4edda;border:2px solid #28a745">
<div style="font-size:1.1rem;font-weight:700;color:#15803d">80% → 100%</div>
<div style="font-size:0.5rem;color:#666">Pass rate (22 hard cases)</div>
</div>

<div class="p-2 rounded text-center" style="background:#d4edda;border:2px solid #28a745">
<div style="font-size:1.1rem;font-weight:700;color:#15803d">10.3 → 3.2</div>
<div style="font-size:0.5rem;color:#666">Tool calls (hard cases)</div>
</div>

</div>

<div class="p-2 rounded mt-2" style="background: #e4eaf1; border-left: 3px solid #0f2b46;font-size:0.55rem">

**Arms:** baseline → hand_fixes (date + client directory) → learner (gated cycles on dev, evaluated on holdout). **Hard set (22):** aggregates, chains, comparisons, partial unknowns.

</div>

</div>
</div>

<!--
The test suite is an end-to-end smoke test — 10 representative questions run via Playwright.
The golden set is the real evaluation: 62 cases covering all agent capabilities,
scored deterministically across 7 stages. The improvement report (render_improvement)
generates a markdown table with per-arm dev/holdout pass rates, calls, and stage scores.
-->

---

# Tech stack

<div style="display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-top:8px">
<div>

<div style="font-size:0.65rem;font-weight:700;color:#333;border-bottom:2px solid #555;padding-bottom:2px">AI & Backend</div>

<div class="text-xs" style="margin-top:6px;line-height:1.6">

- **Google ADK v1.32.0** — LlmAgent, AgentTool, Runner
- **Gemini 3.8 Flash** via Vertex AI (primary model)
- **Gemini 3.5 Flash Lite** (auto-fallback for rate limits)
- **Gemini 2.0 Flash** for LLM judge (separate model, temp=0)
- **FastAPI + Uvicorn** — async Python backend
- **Cloud Firestore** — client data, eval batches, session state

</div>

</div>
<div>

<div style="font-size:0.65rem;font-weight:700;color:#333;border-bottom:2px solid #555;padding-bottom:2px">Frontend & Operations</div>

<div class="text-xs" style="margin-top:6px;line-height:1.6">

- **React + Vite** — SPA dashboard (copilot, clients, eval, portfolio)
- **GCP Cloud Run** — continuous deployment via Cloud Build
- **Cloud Trace** via OpenTelemetry — full agent observability
- **Playwright** — 67 tests across 14 spec files
- **Twelve Data API** — live market data for portfolio tools

</div>

</div>
</div>

<div style="display:flex;gap:8px;margin-top:16px;justify-content:center;flex-wrap:wrap">
<div style="background:#e4eaf1;border-radius:4px;padding:4px 10px;font-size:0.55rem;color:#0f2b46;font-weight:600">Python 3.11</div>
<div style="background:#e4eaf1;border-radius:4px;padding:4px 10px;font-size:0.55rem;color:#0f2b46;font-weight:600">Node.js 20</div>
<div style="background:#e4eaf1;border-radius:4px;padding:4px 10px;font-size:0.55rem;color:#0f2b46;font-weight:600">Docker</div>
<div style="background:#e4eaf1;border-radius:4px;padding:4px 10px;font-size:0.55rem;color:#0f2b46;font-weight:600">Firestore</div>
<div style="background:#e4eaf1;border-radius:4px;padding:4px 10px;font-size:0.55rem;color:#0f2b46;font-weight:600">Cloud Run</div>
<div style="background:#e4eaf1;border-radius:4px;padding:4px 10px;font-size:0.55rem;color:#0f2b46;font-weight:600">Cloud Trace</div>
<div style="background:#e4eaf1;border-radius:4px;padding:4px 10px;font-size:0.55rem;color:#0f2b46;font-weight:600">Vertex AI</div>
<div style="background:#e4eaf1;border-radius:4px;padding:4px 10px;font-size:0.55rem;color:#0f2b46;font-weight:600">Google ADK</div>
</div>

<!--
Everything runs on GCP. The backend is a single FastAPI service deployed to Cloud Run.
Cloud Build triggers on every push to main for continuous deployment.
The fallback model (Gemini 3.5 Flash Lite) activates automatically on rate limits or timeouts.
-->

---

# Conclusions & next steps

<div style="display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-top:8px">
<div>

<div style="font-size:0.65rem;font-weight:700;color:#333;border-bottom:2px solid #555;padding-bottom:2px">What we demonstrated</div>

<div class="text-xs" style="margin-top:6px;line-height:1.6">

- **86% → 97%** golden set (62 cases), **80% → 100%** hard set (22 cases)
- Tool efficiency: **4.6 → 1.6** calls per question
- **Zero cross-client leaks** — 3-layer prevention
- **Fairness gate**: per-risk-profile group checks
- Full harness: judge + human feedback → propose → gate → promote

</div>

</div>
<div>

<div style="font-size:0.65rem;font-weight:700;color:#333;border-bottom:2px solid #555;padding-bottom:2px">Opportunities ahead</div>

<div class="text-xs" style="margin-top:6px;line-height:1.6">

- Automated learner cycles producing **statistically significant** gains beyond hand fixes
- Growing the golden set from **real advisor failures** in production
- **Live learning** in production with the gated improvement harness
- Portfolio harness expansion: beyond STALE_PRICE, UNIT_MISMATCH, ACCOUNT_NOT_FOUND
- More client households and **harder multi-step scenarios**
- Testing whether **Bayesian preference learning** (portfolio agent) transfers across similar client profiles

</div>

</div>
</div>

<div style="margin-top:16px;padding:16px;background:linear-gradient(135deg, #f8f9fb 0%, #e4eaf1 100%);border:2px solid #0f2b46;border-radius:8px;text-align:center">
<div style="font-size:1rem;font-weight:700;color:#0f2b46">The copilot improves itself — safely.</div>
<div style="font-size:0.7rem;color:#555;margin-top:4px">Every improvement is statistically gated, leak-checked, and fairness-audited before promotion.</div>
<div style="margin-top:8px;font-size:0.6rem;color:#0f2b46;font-weight:600">Live demo: <a href="https://self-improving-ai-git-470264573612.europe-west1.run.app" style="color:#0d6e6e">self-improving-ai-git-470264573612.europe-west1.run.app</a></div>
</div>

<!--
The core contribution: a framework for safe, measurable self-improvement in a production AI system.
The improvement harness ensures every change is net-positive before it goes live.
The next milestone is closing the loop — automated improvement cycles that discover and apply
lessons without human intervention, while maintaining the safety guarantees.
-->
