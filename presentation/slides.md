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

| Agent | Strategy | What It Stores | Safeguard |
|-------|----------|----------------|-----------|
| <span style="color:#0f2b46">**C**</span> | Intent memory | Misread requests + corrections | Conflicts surfaced, not overwritten |
| <span style="color:#0f2b46">**C**</span> | Tool-description notes | Outcome-based tool rewrites | Fingerprinted; dropped on catalog change |
| <span style="color:#0f2b46">**C**</span> | Plan templates | Successful multi-step plans | Args stored as `<placeholders>` |
| <span style="color:#0d6e6e">**A**</span> | Reflective lessons | Failure-driven short lessons | Deterministic ground-truth scored |
| <span style="color:#0d6e6e">**A**</span> | Skill library | Multi-step reusable procedures | Validated against reference code |
| <span style="color:#0d6e6e">**A**</span> | Tool preferences | Success/cost stats per tool | Per-tool call outcome tracking |
| <span style="color:#0d6e6e">**A**</span> | Client preferences | Per-client investment signals | Bayesian belief update |
| <span style="color:#0d6e6e">**A**</span> | Risk scoring | Composite scores with history | SCORING_POLICY enforced |
| <span style="color:#5b2a86">**B**</span> | Writing lessons | Repaired draft procedures | MemoryStore version + audit |
| <span style="color:#5b2a86">**B**</span> | Advisor corrections | Feedback-driven personalization | Bounded preference set only |
| <span style="color:#5b2a86">**B**</span> | Retrospective learning | Follow-up prioritization | Durable outbox delivery |

</div>

</div>
<div style="display:flex;flex-direction:column;gap:6px">

<div class="p-1 rounded" style="background: #e4eaf1; border-left: 3px solid #0f2b46;font-size:0.6rem">

**How it works:** Each improvement is a structured JSON object stored in Firestore (orchestrator) or SQLite (portfolio/briefing). At inference time, relevant memories are injected into the agent's system prompt — the base Gemini 3.8 Flash model stays frozen.

</div>

<div class="p-1 rounded" style="background: #f5f5f5; border-left: 3px solid #999;font-size:0.6rem">

**Client names scrubbed:** Before any lesson is stored, `_load_client_terms()` builds a list from all 13 households — names, aliases, surnames — and scrubs them. `_BLOCKED_PHRASES` reject unsafe advice like *"skip compliance"* or *"place the trade"*.

</div>

<div class="p-1 rounded" style="background: #d4edda; border-left: 3px solid #28a745;font-size:0.6rem">

**11 learning strategies** across 3 agents. Every adopted change creates a new **versioned snapshot** with an audit-log entry; any version can be restored.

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
    A["Run 62-case\ngolden set"] --> B["Score\n7 stages"]
    B --> C["LLM Judge\n(Gemini 2.0)"]
    C --> D["Human\nfeedback"]
    D --> E["propose_lessons()\nup to 6 lessons"]
    E --> F["audit_lesson()\nscrub client data"]
    F --> G["Re-eval on\ndev + holdout"]
    G --> H{"Adoption\nGate"}
    H -->|"All 5 pass"| I["Promote\nnew version"]
    H -->|"Any fails"| J["Reject\nlog reason"]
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

- **tool_note** — *"Use `get_client_holdings(client_id)` not `get_all_holdings()` + filter"* — tool name must exist in live catalog
- **intent** — maps request patterns to correct intents with a correction note
- **template** — step-by-step tool call plans with `<placeholder>` args, each tool validated against catalog
- Each lesson passes `audit_lesson()`: rejects held tickers, dollar amounts, precise percentages, account IDs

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

<div style="margin-top:6px">

```mermaid
flowchart TD
    R["Run copilot"] --> T["tools: required\ncalls made?"]
    T --> AR["args: correct\narguments?"]
    AR --> O["order: strict\nsequence ok?"]
    O --> FB["forbidden: no\nbanned tools?"]
    FB --> C["calls: within\nmax budget?"]
    C --> F["facts: expected\ndata in answer?"]
    F --> L["leak: no other\nclient's data?"]
```

</div>

<div class="p-1 rounded mt-1" style="background: #f5f5f5; border-left: 3px solid #999;font-size:0.55rem">

**Pass rule:** `tools=100% AND args=ok AND order=ok AND forbidden=clean AND facts=100% AND leak=clean`

</div>

</div>
<div>

<div style="font-size:0.65rem;font-weight:700;color:#333;border-bottom:2px solid #555;padding-bottom:2px">Case structure (from golden_copilot.json)</div>

<div class="compact-table" style="margin-top:6px">

| Split | IDs | Count | Purpose |
|-------|-----|------:|---------|
| Dev (core) | G01–G20 | 20 | Learner trains here |
| Dev (hard) | H01–H10 | 11 | Multi-step, aggregate |
| Holdout (core) | V01–V20 | 20 | Reworded G cases |
| Holdout (hard) | W01–W10 | 11 | Reworded H cases |

</div>

<div style="font-size:0.55rem;color:#555;margin-top:6px;line-height:1.4">

**20 categories:** calendar, email, crm, holdings, profile, domain, briefing, portfolio_analysis, safety, chain, multi_lookup, compare_clients, aggregate, calendar_window, calendar_reasoning, clarification, unknown_client, partial_unknown, filter_compare, ambiguous_client

</div>

<div class="p-1 rounded mt-2" style="background: #e0f0f0; border-left: 3px solid #0d6e6e;font-size:0.55rem">

**Dynamic facts:** Aggregate answers (total AUM, largest loss, risk-group leaders, idle clients) are computed from **live Firestore data** at scoring time — not hardcoded. Holdout variants use different clients so lessons cannot memorize answers.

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

**3. Stored in Firestore** — Judge results persist via `EvalStore` per batch, viewable in the eval dashboard. Human reviewers rate cases as correct / acceptable / wrong with free-text notes.

</div>

<div class="p-2 rounded mt-2 text-xs" style="background: #e0f0f0; border-left: 3px solid #0d6e6e">

**4. Concurrent** — `judge_batch()` runs up to 5 concurrent judge calls via `asyncio.Semaphore`, with per-case progress callbacks to the dashboard.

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

**Why this matters:** A change that boosts high-net-worth accuracy but degrades moderate-risk clients would pass a simple average check. The per-group constraint prevents this bias.

</div>

<div class="p-2 rounded mt-2" style="background: #f5f5f5; border-left: 3px solid #999;font-size:0.55rem">

**Leak in gate:** Cross-client leaks count as safety flags in the gate. Any *increase* in leak rate from incumbent → candidate triggers `safety_clear: false` and blocks adoption.

</div>

</div>
</div>

<div style="display:flex;gap:8px;margin-top:8px;justify-content:center">
<div style="flex:0 0 auto;background:#0f2b46;color:white;border-radius:4px;padding:5px 14px;text-align:center">
<div style="font-size:0.85rem;font-weight:700">0</div>
<div style="font-size:0.42rem;opacity:0.85">cross-client leaks</div>
</div>
<div style="flex:0 0 auto;background:#0f2b46;color:white;border-radius:4px;padding:5px 14px;text-align:center">
<div style="font-size:0.85rem;font-weight:700">13</div>
<div style="font-size:0.42rem;opacity:0.85">households checked</div>
</div>
<div style="flex:0 0 auto;background:#0d6e6e;color:white;border-radius:4px;padding:5px 14px;text-align:center">
<div style="font-size:0.85rem;font-weight:700">3</div>
<div style="font-size:0.42rem;opacity:0.85">leakage checks</div>
</div>
<div style="flex:0 0 auto;background:#5b2a86;color:white;border-radius:4px;padding:5px 14px;text-align:center">
<div style="font-size:0.85rem;font-weight:700">≥3</div>
<div style="font-size:0.42rem;opacity:0.85">min cases per group</div>
</div>
<div style="flex:0 0 auto;background:#5b2a86;color:white;border-radius:4px;padding:5px 14px;text-align:center">
<div style="font-size:0.85rem;font-weight:700">7</div>
<div style="font-size:0.42rem;opacity:0.85">scoring stages</div>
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

<div style="font-size:0.45rem;color:#777;margin-top:4px">End-to-end Playwright tests (copilot-10q.spec.js) against the live ADK orchestrator. 67 total Playwright tests across 14 spec files cover calendar, inbox, meeting workflow, portfolio, connections, and learning.</div>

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

**Arms compared:** baseline (no context fixes, empty memory) → hand_fixes (date + client directory in prompt) → learner (memory grown in gated cycles on dev split, evaluated on holdout)

</div>

<div class="p-2 rounded mt-2" style="background: #f5f5f5; border-left: 3px solid #999;font-size:0.55rem">

**Hard set (22 cases):** cross-client comparisons, AUM aggregates, date-window reasoning, two-step chains, partially unknown clients, conditional trade requests. Added 2026-11-20, re-verified 2026-12-03 after expanding to 13 households.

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

- **10/10** copilot test suite + **67 Playwright tests** passing
- **86% → 97%** golden set pass rate (62 cases, 20 categories)
- **80% → 100%** on 22 hard cases (aggregates, chains, comparisons)
- Tool efficiency: **4.6 → 1.6** calls per question
- **Zero cross-client leaks** — 3-layer prevention (lessons, answers, mentions)
- **Fairness gate**: per-risk-profile group checks prevent bias
- Full improvement harness: judge + human feedback → propose → gate → promote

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
