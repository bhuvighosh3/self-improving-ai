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

<div style="position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;background:linear-gradient(135deg, #0f2b46 0%, #1a3d5c 50%, #0d6e6e 100%);padding:2rem">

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

<div style="display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-top:10px">

<div>
<div style="font-size:0.75rem;font-weight:700;color:#0f2b46;border-bottom:2px solid #0f2b46;padding-bottom:3px;margin-bottom:8px">The Problem</div>
<div style="font-size:0.6rem;color:#333;line-height:1.6">

- Advisors juggle **multiple systems** — CRM, calendar, email, holdings, market data
- Manual meeting prep takes **30–60 minutes** per client
- Portfolio analysis requires **separate tools** and manual data gathering
- **No institutional memory** across client sessions

</div>
</div>

<div>
<div style="font-size:0.75rem;font-weight:700;color:#0f2b46;border-bottom:2px solid #0f2b46;padding-bottom:3px;margin-bottom:8px">Our Solution — Penny</div>
<div style="font-size:0.6rem;color:#333;line-height:1.6">

- **One copilot** that orchestrates all advisor tools via natural language
- **Self-improving** — learns from failures & advisor feedback without retraining
- **Safety-gated** — every improvement is leak-checked, fairness-audited & statistically validated
- **Built on Google ADK** with 3 specialized agents and 22 tools

</div>
</div>

</div>

<div style="font-size:0.75rem;font-weight:700;color:#0f2b46;border-bottom:2px solid #0f2b46;padding-bottom:3px;margin-top:14px;margin-bottom:8px">Project Objectives</div>

<div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:12px">

<div class="p-2 rounded" style="background:#e4eaf1;border-left:3px solid #0f2b46">
<div style="font-size:0.6rem;font-weight:700;color:#0f2b46;margin-bottom:3px">1. Build a multi-agent copilot</div>
<div style="font-size:0.5rem;color:#444;line-height:1.5">

3 agents (orchestrator, portfolio, briefing) with 22 tools covering calendar, email, CRM, holdings & portfolio analysis

</div>
</div>

<div class="p-2 rounded" style="background:#e0f0f0;border-left:3px solid #0d6e6e">
<div style="font-size:0.6rem;font-weight:700;color:#0d6e6e;margin-bottom:3px">2. Enable self-improvement</div>
<div style="font-size:0.5rem;color:#444;line-height:1.5">

11 learning strategies with structured memory injected at runtime — no model retraining required

</div>
</div>

<div class="p-2 rounded" style="background:#ece4f5;border-left:3px solid #5b2a86">
<div style="font-size:0.6rem;font-weight:700;color:#5b2a86;margin-bottom:3px">3. Validate with rigorous eval</div>
<div style="font-size:0.5rem;color:#444;line-height:1.5">

62-case golden set, 7-stage deterministic scoring, LLM-as-judge, and a 6-criteria safety gate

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

# How Penny works — from advisor to answer

<div style="display:grid;grid-template-columns:80px 1fr 80px;gap:0;margin-top:2px;align-items:start">

<!-- Left labels column -->
<div style="display:flex;flex-direction:column;gap:0">
<div style="height:52px;display:flex;align-items:center;justify-content:right;padding-right:6px"><span style="font-size:0.48rem;font-weight:700;color:#94a3b8;letter-spacing:0.08em">USER</span></div>
<div style="height:10px"></div>
<div style="height:62px;display:flex;align-items:center;justify-content:right;padding-right:6px"><span style="font-size:0.48rem;font-weight:700;color:#94a3b8;letter-spacing:0.08em">ROUTING</span></div>
<div style="height:10px"></div>
<div style="height:155px;display:flex;align-items:center;justify-content:right;padding-right:6px"><span style="font-size:0.48rem;font-weight:700;color:#94a3b8;letter-spacing:0.08em">AGENTS</span></div>
<div style="height:10px"></div>
<div style="height:44px;display:flex;align-items:center;justify-content:right;padding-right:6px"><span style="font-size:0.48rem;font-weight:700;color:#94a3b8;letter-spacing:0.08em">DATA</span></div>
<div style="height:10px"></div>
<div style="height:52px;display:flex;align-items:center;justify-content:right;padding-right:6px"><span style="font-size:0.48rem;font-weight:700;color:#94a3b8;letter-spacing:0.08em">RESPONSE</span></div>
</div>

<!-- Center content column -->
<div style="display:flex;flex-direction:column;gap:0">

<!-- User layer -->
<div style="height:52px;display:flex;align-items:center;background:#f1f5f9;border:2px solid #cbd5e1;border-radius:8px;padding:0 16px;gap:12px">
<div style="font-size:0.7rem;color:#0f2b46;font-weight:700">Financial Advisor</div>
<div style="font-size:0.9rem;color:#94a3b8">→</div>
<div style="font-size:0.55rem;color:#555;font-style:italic">"Brief for Thompson" · "Tax-loss harvest for Garcia" · "What's on my calendar?"</div>
</div>

<div style="text-align:center;font-size:0.7rem;color:#94a3b8;height:10px;line-height:10px">▼</div>

<!-- Orchestrator layer -->
<div style="height:62px;background:#0f2b46;border-radius:8px;padding:0 16px;display:flex;align-items:center;justify-content:space-between">
<div>
<div style="font-size:0.8rem;font-weight:700;color:white">Penny — Orchestrator Agent (C)</div>
<div style="font-size:0.5rem;color:rgba(255,255,255,0.65);margin-top:3px">Routes requests · injects learned memory · delegates to sub-agents</div>
</div>
<div style="display:flex;gap:6px">
<div style="background:rgba(255,255,255,0.15);border-radius:4px;padding:4px 10px;font-size:0.42rem;color:rgba(255,255,255,0.8)">Gemini 3.8 Flash</div>
<div style="background:rgba(255,255,255,0.15);border-radius:4px;padding:4px 10px;font-size:0.42rem;color:rgba(255,255,255,0.8)">Google ADK</div>
</div>
</div>

<div style="text-align:center;font-size:0.7rem;color:#94a3b8;height:10px;line-height:10px">▼</div>

<!-- Agent cards -->
<div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:8px;height:155px">

<div style="background:#e4eaf1;border-top:3px solid #0f2b46;border-radius:6px;padding:12px 14px;display:flex;flex-direction:column">
<div style="font-size:0.7rem;font-weight:700;color:#0f2b46">Direct Tools (5)</div>
<div style="font-size:0.48rem;color:#555;margin-top:6px;line-height:1.5">Calendar · Email · CRM · Client info · Holdings</div>
<div style="font-size:0.38rem;color:#0f2b46;margin-top:4px;background:rgba(15,43,70,0.08);border-radius:3px;padding:3px 6px">Callback: <b>guard_client</b> — enforces client scope</div>
<div style="margin-top:auto;font-size:0.42rem;color:#0f2b46;font-style:italic;border-top:1px solid #c5d2e0;padding-top:5px">"Garcia's next meeting?" → calendar lookup</div>
</div>

<div style="background:#e0f0f0;border-top:3px solid #0d6e6e;border-radius:6px;padding:12px 14px;display:flex;flex-direction:column">
<div style="font-size:0.7rem;font-weight:700;color:#0d6e6e">Portfolio Agent — A (8)</div>
<div style="font-size:0.48rem;color:#555;margin-top:6px;line-height:1.5">Risk · Drift · Scenarios · Market data · Projections · Holdings</div>
<div style="font-size:0.38rem;color:#0d6e6e;margin-top:4px;background:rgba(13,110,110,0.08);border-radius:3px;padding:3px 6px">Callback: <b>guard_client</b> per tool · live Twelve Data</div>
<div style="margin-top:auto;font-size:0.42rem;color:#0d6e6e;font-style:italic;border-top:1px solid #b0d8d8;padding-top:5px">"Tax-loss harvest for Garcia" → risk + drift</div>
</div>

<div style="background:#ece4f5;border-top:3px solid #5b2a86;border-radius:6px;padding:12px 14px;display:flex;flex-direction:column">
<div style="font-size:0.7rem;font-weight:700;color:#5b2a86">Briefing Agent — B (9)</div>
<div style="font-size:0.48rem;color:#555;margin-top:6px;line-height:1.5">Profile · CRM · Compliance · News · Meetings · Tasks · Sources</div>
<div style="font-size:0.38rem;color:#5b2a86;margin-top:4px;background:rgba(91,42,134,0.08);border-radius:3px;padding:3px 6px">Callback: <b>turn budget</b> · output capped via CappedAgentTool</div>
<div style="margin-top:auto;font-size:0.42rem;color:#5b2a86;font-style:italic;border-top:1px solid #cdb8e4;padding-top:5px">"Brief for Thompson" → 6-section meeting prep</div>
</div>

</div>

<div style="text-align:center;font-size:0.7rem;color:#94a3b8;height:10px;line-height:10px">▼</div>

<!-- Data layer -->
<div style="height:44px;background:#f8f9fb;border:1px solid #e2e8f0;border-radius:8px;padding:0 16px;display:flex;align-items:center;justify-content:space-between">
<div style="display:flex;gap:18px;font-size:0.5rem;color:#555">
<span><b style="color:#0f2b46">Firestore</b> — 13 households</span>
<span><b style="color:#0f2b46">Twelve Data</b> — live market</span>
<span><b style="color:#0f2b46">Cloud Run</b> — FastAPI</span>
<span><b style="color:#0f2b46">Cloud Trace</b> — observability</span>
</div>
</div>

<div style="text-align:center;font-size:0.7rem;color:#94a3b8;height:10px;line-height:10px">▼</div>

<!-- Response layer -->
<div style="height:52px;display:flex;align-items:center;background:#dcfce7;border:2px solid #86efac;border-radius:8px;padding:0 16px;gap:12px">
<div style="font-size:0.7rem;color:#15803d;font-weight:700">Answer delivered to advisor</div>
<div style="font-size:0.5rem;color:#555">Consolidated response with tool results, analysis, or meeting brief</div>
</div>

</div>

<!-- Right side: feedback loop -->
<div style="display:flex;flex-direction:column;align-items:center;justify-content:center;padding-left:4px">
<div style="writing-mode:vertical-rl;text-orientation:mixed;font-size:0.42rem;color:#0d6e6e;font-weight:700;letter-spacing:0.05em;padding:4px;background:rgba(13,110,110,0.08);border-radius:4px;height:380px;display:flex;align-items:center;justify-content:center;border:1px dashed #0d6e6e">SELF-IMPROVEMENT LOOP — learns from failures</div>
</div>

</div>

<!--
The advisor sees a single chat interface. Penny routes simple lookups directly
and delegates complex tasks to sub-agents. The orchestrator injects learned memory before each turn
so the system improves without retraining. All 13 synthetic client households are in Firestore.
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

<div style="border-top: 4px solid #5b2a86; margin: -1.2rem -1.8rem 0.5rem; padding: 0"></div>

# <span style="color:#5b2a86">Agent B: Briefing Agent</span>

<div style="display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-top:6px">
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

<div style="display:flex;gap:8px;margin-top:auto;justify-content:center;padding-top:8px">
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
    A["Run 62"] --> B["Score"]
    B --> C["LLM Judge"]
    B --> D["Human FB"]
    C --> E["Propose"]
    D --> E
    E --> F["Audit"]
    F --> G["Re-eval"]
    G --> H{"Gate"}
    H --> I["Pass: Promote"]
    H --> J["Fail: Reject"]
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

<div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:12px;margin-top:8px">

<div class="p-2 rounded" style="background:#e4eaf1;border-top:3px solid #0f2b46">
<div style="font-size:0.7rem;font-weight:700;color:#0f2b46;margin-bottom:6px">AI Models</div>
<div style="font-size:0.55rem;color:#333;line-height:1.6">

- **Gemini 3.8 Flash** — primary agent model (Vertex AI)
- **Gemini 3.5 Flash Lite** — auto-fallback on rate limits
- **Gemini 2.0 Flash** — LLM judge (temp=0)

</div>
</div>

<div class="p-2 rounded" style="background:#e0f0f0;border-top:3px solid #0d6e6e">
<div style="font-size:0.7rem;font-weight:700;color:#0d6e6e;margin-bottom:6px">Agent Framework</div>
<div style="font-size:0.55rem;color:#333;line-height:1.6">

- **Google ADK v1.32.0** — Agent, AgentTool, Runner
- **FastAPI + Uvicorn** — async Python backend
- **Cloud Firestore** — data, eval batches, sessions

</div>
</div>

<div class="p-2 rounded" style="background:#ece4f5;border-top:3px solid #5b2a86">
<div style="font-size:0.7rem;font-weight:700;color:#5b2a86;margin-bottom:6px">Frontend & Ops</div>
<div style="font-size:0.55rem;color:#333;line-height:1.6">

- **React + Vite** — SPA dashboard
- **GCP Cloud Run** — CD via Cloud Build
- **Cloud Trace** — OpenTelemetry observability

</div>
</div>

</div>

<div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:10px">

<div class="p-2 rounded" style="background:#f8f9fb;border-left:3px solid #0f2b46">
<div style="font-size:0.65rem;font-weight:700;color:#0f2b46;margin-bottom:4px">Testing & Quality</div>
<div style="font-size:0.55rem;color:#333;line-height:1.6">

- **Playwright** — 67 tests across 14 spec files
- **62-case golden set** — deterministic + LLM-as-judge scoring
- **Twelve Data API** — live market data for portfolio tools

</div>
</div>

<div class="p-2 rounded" style="background:#f8f9fb;border-left:3px solid #0f2b46">
<div style="font-size:0.65rem;font-weight:700;color:#0f2b46;margin-bottom:4px">Infrastructure</div>
<div style="font-size:0.55rem;color:#333;line-height:1.6">

- **Python 3.11** + **Node.js 20** + **Docker**
- **Vertex AI** for model serving · **Firestore** for all data
- **7 FastAPI routers** · continuous deployment on push

</div>
</div>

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
