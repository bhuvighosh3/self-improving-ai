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

<div style="display:flex;flex-direction:column;align-items:center;justify-content:center;height:100%;background:#e9ecef;margin:-1.2rem -1.8rem;padding:2rem">

<div style="background:rgba(255,255,255,0.75);border:1px solid rgba(0,0,0,0.1);border-radius:14px;padding:2.2rem 3.5rem;text-align:center;box-shadow:0 4px 20px rgba(0,0,0,0.06)">

<div style="font-size:2.5rem;font-weight:700;color:#222;line-height:1.1;letter-spacing:-0.02em">Self-Improving AI<br/>for Wealth Management</div>

<div style="margin-top:1rem;width:80px;height:3px;background:#0f2b46;border-radius:2px;margin-left:auto;margin-right:auto"></div>

<div style="margin-top:1rem;font-size:0.95rem;color:#555;line-height:1.6;font-style:italic">Can an AI copilot learn from its own failures<br/>to serve financial advisors better — without retraining?</div>

</div>

<div style="margin-top:2rem;font-size:0.85rem;font-weight:600;color:#0f2b46;letter-spacing:0.05em">LPL Financial</div>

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

<div class="p-2 rounded" style="background: #e4eaf1; border-left: 3px solid #0f2b46;margin-top:12px">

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

<div class="p-2 rounded mt-2 text-xs" style="background: #f5f5f5; border-left: 3px solid #999">

**Key result:** Hand fixes improved the golden set from **86% → 97%** pass rate while reducing tool calls from **4.6 → 1.6** per question. Zero cross-client leaks across 1,352 runs.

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

<div style="display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-top:4px;height:85%">
<div style="display:flex;flex-direction:column;gap:8px">

<div style="font-size:0.65rem;font-weight:700;color:#333;border-bottom:2px solid #555;padding-bottom:2px">Agent System Flow</div>

```mermaid
flowchart TD
    A["Advisor UI"] --> B["FastAPI"]
    B --> C["Orchestrator"]
    C --> D["Portfolio Agent"]
    C --> E["Briefing Agent"]
    C --> F["Calendar · Email · CRM · Holdings · Client Info"]
    F --> G["Firestore"]
    D --> G
    D --> H["Twelve Data"]
    E --> G
    C --> I["Memory"]
```

<div class="p-2 rounded" style="background:#fff;border-left:3px solid #0f2b46;font-size:0.55rem;margin-top:auto">
<b>Runtime:</b> All agents run <b>Gemini 3.8 Flash</b> via Vertex AI. The orchestrator delegates via ADK's <code>AgentTool</code>. Briefing agent output is capped to prevent context overflow.
</div>

</div>
<div style="display:flex;flex-direction:column;gap:8px">

<div style="font-size:0.65rem;font-weight:700;color:#333;border-bottom:2px solid #555;padding-bottom:2px">Data Layer: 13 Synthetic Client Households</div>

<div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:4px">

<div style="background:#fff;border-radius:6px;padding:10px;border-left:3px solid #0f2b46;box-shadow:0 1px 3px rgba(0,0,0,0.06)">
<div style="font-size:0.65rem;font-weight:700;color:#0f2b46">CRM & Clients</div>
<div style="font-size:0.55rem;color:#555;margin-top:3px">13 households · goals, risk profiles, notes, relationships</div>
</div>

<div style="background:#fff;border-radius:6px;padding:10px;border-left:3px solid #0f2b46;box-shadow:0 1px 3px rgba(0,0,0,0.06)">
<div style="font-size:0.65rem;font-weight:700;color:#0f2b46">Holdings & Portfolio</div>
<div style="font-size:0.55rem;color:#555;margin-top:3px">Positions, allocations, live prices via Twelve Data API</div>
</div>

<div style="background:#fff;border-radius:6px;padding:10px;border-left:3px solid #0f2b46;box-shadow:0 1px 3px rgba(0,0,0,0.06)">
<div style="font-size:0.65rem;font-weight:700;color:#0f2b46">Calendar & Email</div>
<div style="font-size:0.55rem;color:#555;margin-top:3px">Meetings, inbox with compose/reply, week calendar</div>
</div>

<div style="background:#fff;border-radius:6px;padding:10px;border-left:3px solid #0f2b46;box-shadow:0 1px 3px rgba(0,0,0,0.06)">
<div style="font-size:0.65rem;font-weight:700;color:#0f2b46">Memory & Eval</div>
<div style="font-size:0.55rem;color:#555;margin-top:3px">Structured lessons, session history, 62-case eval suite</div>
</div>

</div>

<div style="display:flex;gap:8px;margin-top:auto">
<div style="flex:1;background:#444;color:white;border-radius:4px;padding:8px;text-align:center">
<div style="font-size:0.85rem;font-weight:700">3</div>
<div style="font-size:0.45rem;opacity:0.85">specialized agents</div>
</div>
<div style="flex:1;background:#444;color:white;border-radius:4px;padding:8px;text-align:center">
<div style="font-size:0.85rem;font-weight:700">5</div>
<div style="font-size:0.45rem;opacity:0.85">workspace tools</div>
</div>
<div style="flex:1;background:#444;color:white;border-radius:4px;padding:8px;text-align:center">
<div style="font-size:0.85rem;font-weight:700">13</div>
<div style="font-size:0.45rem;opacity:0.85">client households</div>
</div>
</div>

<div style="display:flex;gap:6px;margin-top:6px">
<div style="flex:1;background:#e8ecf1;border-radius:4px;padding:4px 8px;text-align:center;font-size:0.5rem;font-weight:600;color:#0f2b46">Cloud Run</div>
<div style="flex:1;background:#e8ecf1;border-radius:4px;padding:4px 8px;text-align:center;font-size:0.5rem;font-weight:600;color:#0f2b46">Cloud Trace</div>
<div style="flex:1;background:#e8ecf1;border-radius:4px;padding:4px 8px;text-align:center;font-size:0.5rem;font-weight:600;color:#0f2b46">Vertex AI</div>
<div style="flex:1;background:#e8ecf1;border-radius:4px;padding:4px 8px;text-align:center;font-size:0.5rem;font-weight:600;color:#0f2b46">Google ADK</div>
</div>

</div>
</div>

<!--
The system runs entirely on GCP. The orchestrator is the entry point — it handles 80% of queries
directly with its 5 workspace tools, and delegates complex tasks to the portfolio and briefing agents.
The briefing agent uses a CappedAgentTool wrapper to prevent context overflow.
All data lives in Firestore. Market data comes from Twelve Data API.
Cloud Trace gives full observability into every agent turn via OpenTelemetry.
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

<div class="compact-table" style="margin-top:6px">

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

<div class="compact-table" style="margin-top:6px">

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
| Orchestrator | Intent memory | Misread requests and corrections |
| Orchestrator | Tool-description notes | Rewrites based on outcomes |
| Orchestrator | Plan templates | Successful plans for reuse |
| Portfolio | Reflective lessons | Failure-driven short lessons |
| Portfolio | Skill library | Multi-step reusable procedures |
| Portfolio | Tool preferences | Success/cost stats per tool |
| Portfolio | Client preferences | Per-client investment signals |
| Portfolio | Risk scoring | Composite scores with history |
| Briefing | Writing lessons | Repaired draft procedures |
| Briefing | Advisor corrections | Feedback-driven personalization |
| Briefing | Retrospective learning | Follow-up prioritization |

</div>

</div>
<div style="display:flex;flex-direction:column;gap:6px">

<div class="p-1 rounded" style="background: #e4eaf1; border-left: 3px solid #0f2b46;font-size:0.6rem">

**How it works:** Each improvement is a structured JSON object in Firestore. At inference time, relevant memories are injected into the agent's system prompt — the base Gemini model stays frozen.

</div>

<div class="p-1 rounded" style="background: #f5f5f5; border-left: 3px solid #999;font-size:0.6rem">

**Example — tool note:** *"When asked about holdings, use `get_client_holdings(client_id)` NOT `get_all_holdings()` + filter."* This single lesson cut tool calls from **4.6 → 1.6** per question.

</div>

<div class="p-1 rounded" style="background: #d4edda; border-left: 3px solid #28a745;font-size:0.6rem">

**11 learning strategies** across 3 agents — each tailored to the agent's failure modes and task type.

</div>

</div>
</div>

<!--
The key insight is that structured memory is cheaper and more controllable than fine-tuning.
Each lesson type targets a specific failure mode: intent misreads, wrong tool selection,
inefficient multi-step plans, poor writing quality, etc.
Memories are audited for client-specific data before being applied — no cross-client leakage.
-->

---
layout: center
---

<div class="text-center p-8 rounded-lg" style="border: 3px solid #0f2b46; background: linear-gradient(135deg, #f8f9fb 0%, #e8ecf1 100%); min-width: 60%">
<div class="text-2xl font-bold" style="color: #1a2744">The Improvement Harness</div>
<div class="mt-2 text-sm" style="color: #555">Evaluate → Judge → Learn → Gate → Promote</div>
<div class="mt-3 text-xs" style="color: #666">62 eval cases · 7 scoring dimensions · 5 gate criteria</div>
</div>

<!--
Section divider: now we walk through how the improvement cycle works end to end.
-->

---

# The improvement harness

<div style="margin-top:4px">

```mermaid
flowchart LR
    A["Eval Batch"] --> B["Score"]
    B --> C["Judge"]
    C --> D["Feedback"]
    D --> E["Propose"]
    E --> F["Apply"]
    F --> G["Re-eval"]
    G --> H{"Gate"}
    H -->|Pass| I["Promote"]
    H -->|Fail| J["Reject"]
```

</div>

<div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:8px">
<div class="p-2 rounded" style="background:#f8f9fb;border-left:3px solid #0f2b46">
<div style="font-size:0.7rem;font-weight:700;color:#0f2b46;margin-bottom:4px">Gate criteria (all must pass)</div>
<div style="font-size:0.6rem;color:#444;line-height:1.5">

1. Statistical significance: p < 0.05
2. Minimum gain: ≥ 1 percentage point
3. Zero regressions on holdout set
4. Zero safety flags (no new leaks)
5. Cost ratio ≤ 1.25× baseline

</div>
</div>
<div class="p-2 rounded" style="background:#f8f9fb;border-left:3px solid #0f2b46">
<div style="font-size:0.7rem;font-weight:700;color:#0f2b46;margin-bottom:4px">Lesson types</div>
<div style="font-size:0.6rem;color:#444;line-height:1.5">

- **tool_note** — when and how to use a specific tool
- **intent** — map request patterns to correct intents
- **template** — step-by-step tool call plans for complex queries
- Each lesson is audited for client-specific data before promotion

</div>
</div>
</div>

<div class="p-2 rounded mt-2 text-xs" style="background: #e4eaf1; border-left: 3px solid #0f2b46">

**Key design choice:** Lessons are proposed from failure analysis (LLM judge + human feedback), applied to a candidate memory, re-evaluated on the full suite, and promoted only if all 5 gates pass. This prevents regressions and ensures every change is net-positive.

</div>

<!--
The harness runs the full 62-case eval suite before and after each proposed improvement.
Gate criteria are strict by design — we'd rather miss a marginal improvement than introduce a regression.
The cost gate ensures we don't trade accuracy for expensive multi-step chains.
-->

---

# LLM-as-judge: beyond pass/fail

<div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:8px">
<div>

<div style="font-size:0.65rem;font-weight:700;color:#333;border-bottom:2px solid #555;padding-bottom:2px">What the judge assesses</div>

<div class="compact-table" style="margin-top:6px">

| Dimension | Scale | What it captures |
|-----------|-------|-----------------|
| **Reasoning** | correct / partial / wrong | Did the agent reason about the right data? |
| **Tool selection** | optimal / acceptable / suboptimal / wrong | Did it pick the right tools? |
| **Completeness** | complete / partial / incomplete | Did the answer cover all aspects? |
| **Narrative** | 2–4 sentences | Why did this case succeed or fail? |
| **Suggestions** | specific list | What should the agent do differently? |

</div>

<div class="p-2 rounded mt-2" style="background: #f5f5f5; border-left: 3px solid #999">

**Independence:** The judge (Gemini 2.0 Flash) runs in a separate context from the orchestrator — it sees the question, expected answer, actual answer, and all tool calls, but has no access to the agent's internal state.

</div>

</div>
<div>

<div style="font-size:0.65rem;font-weight:700;color:#333;border-bottom:2px solid #555;padding-bottom:2px">How judge output feeds the improvement cycle</div>

<div style="margin-top:6px">

<div class="p-2 rounded text-xs" style="background: #e4eaf1; border-left: 3px solid #0f2b46">

**1. Aggregation** — Judge results are summarized in the dashboard's Judge Insights card: reasoning correct/partial/wrong counts, tool selection distribution, completeness breakdown.

</div>

<div class="p-2 rounded mt-2 text-xs" style="background: #e4eaf1; border-left: 3px solid #0f2b46">

**2. Failure enrichment** — Judge narratives and suggestions are fed into `propose_lessons()` to generate richer, more targeted improvement proposals.

</div>

<div class="p-2 rounded mt-2 text-xs" style="background: #e4eaf1; border-left: 3px solid #0f2b46">

**3. Combined signal** — Judge feedback is merged with human advisor feedback for the richest signal — deterministic scores tell you *what* failed, the judge tells you *why*.

</div>

</div>

</div>
</div>

<!--
The judge explains WHY cases failed beyond pass/fail — this is critical for generating good improvement proposals.
Example: a case might pass on facts but the judge flags it as "suboptimal tool selection" because the agent
used 4 tool calls where 1 would suffice. That insight drives a tool_note lesson.
-->

---

# Safety: cross-client leakage and fairness

<div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:8px">
<div>

<div style="font-size:0.65rem;font-weight:700;color:#333;border-bottom:2px solid #555;padding-bottom:2px">Cross-Client Leakage Prevention</div>

<div class="text-xs" style="margin-top:6px;line-height:1.5">

- Lessons carrying client facts (tickers, amounts, account IDs) are **rejected** at the gate
- Answers about one client **fail** if they reference another client's data
- Named entity mentions are **recorded for review** in the eval dashboard
- **0 leaks** across 1,352 saved runs — every run is checked

</div>

<div class="p-2 rounded mt-2" style="background: #d4edda; border-left: 3px solid #28a745">
<div style="font-size:0.6rem"><b>Leak scoring:</b> Each eval case checks the agent's response against a list of forbidden client identifiers. Any match = automatic fail, regardless of other scores.</div>
</div>

</div>
<div>

<div style="font-size:0.65rem;font-weight:700;color:#333;border-bottom:2px solid #555;padding-bottom:2px">Fairness Gate</div>

<div class="text-xs" style="margin-top:6px;line-height:1.5">

- Pass rate tracked **per client risk profile** (5 groups)
- Improvement rejected if **any group drops > 10 points**
- Minimum 3 cases per group for statistical validity
- Dashboard shows bias panel with per-group breakdown

</div>

<div class="p-2 rounded mt-2" style="background: #e4eaf1; border-left: 3px solid #0f2b46">
<div style="font-size:0.6rem"><b>Why this matters:</b> Without the fairness gate, an improvement that helps high-net-worth clients but hurts moderate-risk clients would still pass the aggregate score. The per-group check prevents this.</div>
</div>

</div>
</div>

<div style="display:flex;gap:8px;margin-top:12px;justify-content:center">
<div style="flex:0 0 auto;background:#444;color:white;border-radius:4px;padding:5px 14px;text-align:center">
<div style="font-size:0.85rem;font-weight:700">0</div>
<div style="font-size:0.42rem;opacity:0.85">cross-client leaks</div>
</div>
<div style="flex:0 0 auto;background:#444;color:white;border-radius:4px;padding:5px 14px;text-align:center">
<div style="font-size:0.85rem;font-weight:700">1,352</div>
<div style="font-size:0.42rem;opacity:0.85">runs checked</div>
</div>
<div style="flex:0 0 auto;background:#444;color:white;border-radius:4px;padding:5px 14px;text-align:center">
<div style="font-size:0.85rem;font-weight:700">5</div>
<div style="font-size:0.42rem;opacity:0.85">risk profile groups</div>
</div>
<div style="flex:0 0 auto;background:#444;color:white;border-radius:4px;padding:5px 14px;text-align:center">
<div style="font-size:0.85rem;font-weight:700">7</div>
<div style="font-size:0.42rem;opacity:0.85">scoring dimensions</div>
</div>
</div>

<!--
Cross-client leakage is the most critical safety concern in wealth management AI.
If an advisor asks about Client A and the response contains Client B's portfolio data,
that's a compliance violation. Our eval suite checks every response against a forbidden-entity list.
The fairness gate ensures improvements don't disproportionately help one client segment.
-->

---
layout: center
---

<div class="text-center p-8 rounded-lg" style="border: 3px solid #0f2b46; background: linear-gradient(135deg, #f8f9fb 0%, #e8ecf1 100%); min-width: 60%">
<div class="text-2xl font-bold" style="color: #1a2744">Evaluation Results</div>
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

<div style="font-size:0.45rem;color:#777;margin-top:4px">End-to-end Playwright tests against the live ADK orchestrator. Times include Vertex AI latency.</div>

</div>
<div>

<div style="font-size:0.65rem;font-weight:700;color:#333;border-bottom:2px solid #555;padding-bottom:2px">Golden Set Improvement (62 cases)</div>

<div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:8px">

<div class="p-2 rounded text-center" style="background:#d4edda;border:2px solid #28a745">
<div style="font-size:1.1rem;font-weight:700;color:#15803d">86% → 97%</div>
<div style="font-size:0.5rem;color:#666">Pass rate (full set)</div>
</div>

<div class="p-2 rounded text-center" style="background:#d4edda;border:2px solid #28a745">
<div style="font-size:1.1rem;font-weight:700;color:#15803d">4.6 → 1.6</div>
<div style="font-size:0.5rem;color:#666">Tool calls per question</div>
</div>

<div class="p-2 rounded text-center" style="background:#d4edda;border:2px solid #28a745">
<div style="font-size:1.1rem;font-weight:700;color:#15803d">80% → 100%</div>
<div style="font-size:0.5rem;color:#666">Pass rate (hard set)</div>
</div>

<div class="p-2 rounded text-center" style="background:#d4edda;border:2px solid #28a745">
<div style="font-size:1.1rem;font-weight:700;color:#15803d">10.3 → 3.2</div>
<div style="font-size:0.5rem;color:#666">Tool calls (hard set)</div>
</div>

</div>

<div class="p-2 rounded mt-2" style="background: #e4eaf1; border-left: 3px solid #0f2b46">

**Scoring dimensions:** Each case is scored across 7 deterministic dimensions — correct tools, correct arguments, correct order, no forbidden tools, call count efficiency, factual accuracy, and cross-client leak check.

</div>

<div class="p-2 rounded mt-2" style="background: #f5f5f5; border-left: 3px solid #999">

**Hard set:** 22 cases requiring multi-step reasoning, sub-agent delegation, or complex portfolio calculations. These are the cases where self-improvement has the most impact.

</div>

</div>
</div>

<!--
The test suite is an end-to-end smoke test — 10 representative questions run via Playwright.
The golden set is the real evaluation: 62 cases covering all agent capabilities,
scored deterministically across 7 dimensions.
The hard set improvement is the most telling: multi-step queries went from 80% to 100%.
-->

---

# Tech stack

<div style="display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-top:8px">
<div>

<div style="font-size:0.65rem;font-weight:700;color:#333;border-bottom:2px solid #555;padding-bottom:2px">AI & Backend</div>

<div class="text-xs" style="margin-top:6px;line-height:1.6">

- **Google ADK v1.32.0** — LlmAgent, AgentTool, Runner
- **Gemini 3.8 Flash** via Vertex AI (primary model)
- **Gemini 3.5 Flash Lite** (fallback for rate limits)
- **Gemini 2.0 Flash** for LLM judge (separate model)
- **FastAPI + Uvicorn** — async Python backend
- **Cloud Firestore** — all client data, eval data, session persistence

</div>

</div>
<div>

<div style="font-size:0.65rem;font-weight:700;color:#333;border-bottom:2px solid #555;padding-bottom:2px">Frontend & Operations</div>

<div class="text-xs" style="margin-top:6px;line-height:1.6">

- **React + Vite** — SPA dashboard
- **GCP Cloud Run** — continuous deployment via Cloud Build
- **Cloud Trace** via OpenTelemetry — full agent observability
- **Playwright** — 10-question end-to-end copilot test suite
- **Twelve Data API** — live market data for portfolio tools

</div>

</div>
</div>

<div style="display:flex;gap:8px;margin-top:16px;justify-content:center;flex-wrap:wrap">
<div style="background:#e8ecf1;border-radius:4px;padding:4px 10px;font-size:0.55rem;color:#0f2b46;font-weight:600">Python 3.11</div>
<div style="background:#e8ecf1;border-radius:4px;padding:4px 10px;font-size:0.55rem;color:#0f2b46;font-weight:600">Node.js 20</div>
<div style="background:#e8ecf1;border-radius:4px;padding:4px 10px;font-size:0.55rem;color:#0f2b46;font-weight:600">Docker</div>
<div style="background:#e8ecf1;border-radius:4px;padding:4px 10px;font-size:0.55rem;color:#0f2b46;font-weight:600">Firestore</div>
<div style="background:#e8ecf1;border-radius:4px;padding:4px 10px;font-size:0.55rem;color:#0f2b46;font-weight:600">Cloud Run</div>
<div style="background:#e8ecf1;border-radius:4px;padding:4px 10px;font-size:0.55rem;color:#0f2b46;font-weight:600">Cloud Trace</div>
<div style="background:#e8ecf1;border-radius:4px;padding:4px 10px;font-size:0.55rem;color:#0f2b46;font-weight:600">Vertex AI</div>
<div style="background:#e8ecf1;border-radius:4px;padding:4px 10px;font-size:0.55rem;color:#0f2b46;font-weight:600">Google ADK</div>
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

- **10/10** copilot test suite passing end-to-end
- Hand fixes: **86% → 97%** golden set pass rate
- Tool efficiency: **4.6 → 1.6** calls per question
- **Zero cross-client leaks** in 1,352 checked runs
- Full eval dashboard with judge + human feedback loop
- Continuous deployment on Cloud Run with observability

</div>

</div>
<div>

<div style="font-size:0.65rem;font-weight:700;color:#333;border-bottom:2px solid #555;padding-bottom:2px">Opportunities ahead</div>

<div class="text-xs" style="margin-top:6px;line-height:1.6">

- Automated learner cycle producing **statistically significant** gains beyond hand fixes
- Growing the golden set from **real advisor failures** in production
- **Live learning** in production with the gated improvement harness
- More client households and **harder multi-step scenarios**
- Testing whether interaction features (NLP × financial state) improve portfolio agent reasoning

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
