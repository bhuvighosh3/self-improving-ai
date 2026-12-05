---
theme: seriph
title: Self-Improving AI — Wealth Management Copilot
transition: slide-left
mdc: true
css: style.css
background: '#1a1a2e'
---

<div style="text-align:center; padding-top:40px">
  <h1 style="font-size:2.2rem; font-weight:800; color:#e0e0e0">Self-Improving AI</h1>
  <h2 style="font-size:1.3rem; font-weight:400; color:#aaa; margin-top:8px">Wealth Management Copilot</h2>
  <div style="margin-top:40px; font-size:0.85rem; color:#888">
    Built with Google ADK + Gemini 3.8 Flash<br/>
    Deployed on GCP Cloud Run
  </div>
  <div style="margin-top:60px; display:flex; justify-content:center; gap:24px">
    <div style="background:#333; border-radius:6px; padding:8px 16px; text-align:center">
      <div style="font-size:1.2rem; font-weight:700; color:#e0e0e0">3</div>
      <div style="font-size:0.5rem; color:#888">AI Agents</div>
    </div>
    <div style="background:#333; border-radius:6px; padding:8px 16px; text-align:center">
      <div style="font-size:1.2rem; font-weight:700; color:#e0e0e0">13</div>
      <div style="font-size:0.5rem; color:#888">Client Households</div>
    </div>
    <div style="background:#333; border-radius:6px; padding:8px 16px; text-align:center">
      <div style="font-size:1.2rem; font-weight:700; color:#e0e0e0">62</div>
      <div style="font-size:0.5rem; color:#888">Eval Cases</div>
    </div>
    <div style="background:#333; border-radius:6px; padding:8px 16px; text-align:center">
      <div style="font-size:1.2rem; font-weight:700; color:#e0e0e0">10/10</div>
      <div style="font-size:0.5rem; color:#888">Tests Passing</div>
    </div>
  </div>
</div>

---
background: '#16213e'
---

# The Problem

<div style="margin-top:20px">

Wealth management advisors juggle <b>multiple systems</b> for every client interaction:

<div class="grid grid-cols-2 gap-6" style="margin-top:20px">
<div>

### Pain Points
- Switching between CRM, calendar, email, holdings
- Manual meeting prep takes 30-60 minutes
- Portfolio analysis requires separate tools
- No institutional memory across sessions

</div>
<div>

### Our Solution
- <b>One copilot</b> that orchestrates all tools
- <b>AI-powered meeting briefs</b> in minutes
- <b>Portfolio agent</b> for numeric questions
- <b>Self-improving</b> — learns from every mistake

</div>
</div>

<div style="margin-top:24px; background:#333; border-radius:8px; padding:12px 16px; font-size:0.8rem; color:#ccc">
  <b>Key insight:</b> The copilot doesn't just answer questions — it <b>learns from failures</b> and <b>advisor feedback</b> to get better over time, without retraining the base model.
</div>

</div>

---
background: '#1a1a2e'
---

# Architecture Overview

```mermaid
graph LR
    A[Advisor] --> B[React + FastAPI]
    B --> C[Orchestrator]
    C --> D[Tools]
    C --> E[Portfolio]
    C --> F[Briefing]
    D --> G[Firestore]
    E --> H[Twelve Data]
    F --> G
    C --> I[Memory]
```

<div style="font-size:0.65rem; color:#888; margin-top:4px">
All agents run on <b>Gemini 3.8 Flash</b> via Vertex AI. Traced via <b>Cloud Trace</b>. Deployed on <b>Cloud Run</b>.
</div>

---
background: '#16213e'
---

# Three Agents, One Copilot

<div class="grid grid-cols-3 gap-4" style="margin-top:16px">

<div style="background:#333; border-radius:8px; padding:14px">
  <div style="font-size:0.9rem; font-weight:700; color:#e0e0e0; margin-bottom:8px">C: Request Orchestrator</div>
  <div style="font-size:0.65rem; color:#bbb; line-height:1.4">
    Parses free-text advisor requests. Routes simple lookups to <b>5 workspace tools</b> (calendar, email, CRM, holdings, client info). Delegates complex tasks to sub-agents. Runs a <b>ReAct loop</b> with completion checker.
  </div>
  <div style="margin-top:10px; font-size:0.55rem; color:#888">
    Learns: intent corrections, tool notes, plan templates
  </div>
</div>

<div style="background:#333; border-radius:8px; padding:14px">
  <div style="font-size:0.9rem; font-weight:700; color:#e0e0e0; margin-bottom:8px">A: Portfolio Agent</div>
  <div style="font-size:0.65rem; color:#bbb; line-height:1.4">
    Handles <b>numeric portfolio questions</b>: risk/return, projections, drift, tax impact, income, fee drag. Every answer has a <b>ground-truth</b> computed by reference code.
  </div>
  <div style="margin-top:10px; font-size:0.55rem; color:#888">
    Learns: reflective lessons, skill library, tool preferences, client preferences, risk scores
  </div>
</div>

<div style="background:#333; border-radius:8px; padding:14px">
  <div style="font-size:0.9rem; font-weight:700; color:#e0e0e0; margin-bottom:8px">B: Briefing Agent</div>
  <div style="font-size:0.65rem; color:#bbb; line-height:1.4">
    Prepares <b>client meeting briefings</b> from CRM, portfolio, and market data. Six-section brief with talking points, action items, and compliance flags. Output capped before reaching orchestrator.
  </div>
  <div style="margin-top:10px; font-size:0.55rem; color:#888">
    Learns: writing lessons, client preferences, retrospective insights
  </div>
</div>

</div>

<div style="margin-top:16px; font-size:0.7rem; color:#999; text-align:center">
Connected via Google ADK's <b>AgentTool</b>. The briefing agent uses <b>CappedBriefingAgentTool</b> to prevent context overflow.
</div>

---
background: '#1a1a2e'
---

# Self-Improvement Mechanisms

<div style="margin-top:12px">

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

<div style="margin-top:16px; background:#333; border-radius:8px; padding:12px 16px; font-size:0.75rem; color:#ccc">
  <b>No retraining required.</b> All improvements are stored as structured memory injected into prompts at runtime — the base Gemini model stays frozen.
</div>

</div>

---
background: '#16213e'
---

# The Improvement Harness

<div style="margin-top:10px">

```mermaid
graph LR
    A[Run Eval Batch] --> B[Score Cases]
    B --> C[LLM Judge]
    C --> D[Human Feedback]
    D --> E[Propose Lessons]
    E --> F[Apply to Memory]
    F --> G[Evaluate Candidate]
    G --> H{Gate Check}
    H -->|Pass| I[Promote Memory]
    H -->|Fail| J[Reject]
```

</div>

<div class="grid grid-cols-2 gap-4" style="margin-top:12px">
<div style="background:#333; border-radius:8px; padding:12px; font-size:0.65rem; color:#bbb">
  <div style="font-weight:700; color:#e0e0e0; margin-bottom:6px">Gate Criteria (all must pass)</div>
  <div>1. Statistical significance: p &lt; 0.05</div>
  <div>2. Minimum gain: &ge; 1 percentage point</div>
  <div>3. Zero regressions on holdout</div>
  <div>4. Zero safety flags (no new leaks)</div>
  <div>5. Cost ratio &le; 1.25x</div>
</div>
<div style="background:#333; border-radius:8px; padding:12px; font-size:0.65rem; color:#bbb">
  <div style="font-weight:700; color:#e0e0e0; margin-bottom:6px">Lesson Types</div>
  <div><b>tool_note</b> — when/how to use a tool</div>
  <div><b>intent</b> — map request patterns to intents</div>
  <div><b>template</b> — step-by-step tool call plans</div>
  <div style="margin-top:6px; font-size:0.55rem; color:#888">Each lesson is audited for client-specific data before being applied.</div>
</div>
</div>

---
background: '#1a1a2e'
---

# LLM-as-Judge

<div style="margin-top:16px">

<b>Gemini 2.0 Flash</b> evaluates each case independently from the orchestrator.

<div class="grid grid-cols-2 gap-4" style="margin-top:16px">
<div>

### What It Assesses
- <b>Reasoning quality</b> — correct / partial / wrong
- <b>Tool selection</b> — optimal / acceptable / suboptimal / wrong
- <b>Completeness</b> — complete / partial / incomplete
- <b>Narrative</b> — 2-4 sentence explanation
- <b>Suggestions</b> — specific improvements

</div>
<div>

### How It's Used
- Judge feedback is <b>aggregated</b> in the dashboard (Judge Insights card)
- Fed into <b>propose_lessons()</b> to enrich failure descriptions
- Each improvement cycle <b>inline-judges</b> its failures before proposing
- Combined with <b>human feedback</b> for the richest signal

</div>
</div>

<div style="margin-top:16px; background:#333; border-radius:8px; padding:12px 16px; font-size:0.75rem; color:#ccc">
  The judge sees all deterministic scores plus the agent's actual behavior — it explains <b>why</b> cases failed beyond pass/fail.
</div>

</div>

---
background: '#16213e'
---

# Safety: Leakage and Fairness

<div style="margin-top:16px">

<div class="grid grid-cols-2 gap-4">
<div>

### Cross-Client Leakage
- Lessons carrying client facts (tickers, amounts, account IDs) are <b>rejected</b>
- Answers about one client <b>fail</b> if they carry another's data
- Named mentions are <b>recorded for review</b>
- <b>0 leaks</b> across 1,352 saved runs

</div>
<div>

### Fairness Gate
- Pass rate tracked <b>per client risk profile</b>
- Improvement rejected if <b>any group drops &gt; 10 pts</b>
- Minimum 3 cases per group for statistical validity
- Dashboard shows bias panel with group breakdown

</div>
</div>

<div style="margin-top:20px; display:flex; justify-content:center; gap:16px">
  <div style="background:#2d4a2d; border-radius:6px; padding:8px 16px; text-align:center">
    <div style="font-size:1.1rem; font-weight:700; color:#8bc34a">0</div>
    <div style="font-size:0.5rem; color:#a5d6a7">Cross-Client Leaks</div>
  </div>
  <div style="background:#2d4a2d; border-radius:6px; padding:8px 16px; text-align:center">
    <div style="font-size:1.1rem; font-weight:700; color:#8bc34a">1,352</div>
    <div style="font-size:0.5rem; color:#a5d6a7">Runs Checked</div>
  </div>
  <div style="background:#2d4a2d; border-radius:6px; padding:8px 16px; text-align:center">
    <div style="font-size:1.1rem; font-weight:700; color:#8bc34a">5</div>
    <div style="font-size:0.5rem; color:#a5d6a7">Risk Profile Groups</div>
  </div>
</div>

</div>

---
background: '#1a1a2e'
---

# Evaluation Results

<div style="margin-top:12px">

<div class="grid grid-cols-2 gap-4">
<div>

### Copilot Test Suite (10/10)
<div class="compact-table">

| Q | Question | Time | Result |
|---|----------|------|--------|
| 1 | Next meeting with Garcia? | 8.5s | PASS |
| 2 | Emails from Thompson | 26.9s | PASS |
| 3 | Garcia risk & goals | 28.0s | PASS |
| 4 | What is a Roth IRA? | 32.0s | PASS |
| 5 | Garcia holdings | 23.8s | PASS |
| 6 | Thompson CRM notes | 21.0s | PASS |
| 7 | Holdings + meetings | 19.3s | PASS |
| 8 | Meeting brief (Garcia) | 180s | PASS |
| 9 | Portfolio risk profile | 90.6s | PASS |
| 10 | Tax-loss harvesting | 36.7s | PASS |

</div>
</div>
<div>

### Improvement Results

<div style="background:#333; border-radius:8px; padding:12px; margin-top:4px">
  <div style="font-size:0.7rem; color:#ccc; margin-bottom:8px"><b>Golden Set (62 cases)</b></div>
  <div style="font-size:0.65rem; color:#bbb; line-height:1.6">
    Hand fixes: <b>86% → 97%</b> pass rate<br/>
    Tool calls: <b>4.6 → 1.6</b> per question<br/>
    Hard set: <b>80% → 100%</b> pass rate<br/>
    Hard calls: <b>10.3 → 3.2</b> per question
  </div>
</div>

<div style="background:#333; border-radius:8px; padding:12px; margin-top:8px">
  <div style="font-size:0.7rem; color:#ccc; margin-bottom:8px"><b>Scoring Stages</b></div>
  <div style="font-size:0.65rem; color:#bbb; line-height:1.6">
    Tools · Args · Order · Forbidden<br/>
    Calls · Facts · Leak
  </div>
</div>

</div>
</div>

</div>

---
background: '#16213e'
---

# Dashboard

<div style="margin-top:12px">

<div class="grid grid-cols-3 gap-3">

<div style="background:#333; border-radius:6px; padding:10px; font-size:0.6rem; color:#bbb">
  <div style="font-weight:700; color:#e0e0e0; margin-bottom:4px">Copilot Chat</div>
  Live ADK orchestrator, suggestion chips, execution trace
</div>

<div style="background:#333; border-radius:6px; padding:10px; font-size:0.6rem; color:#bbb">
  <div style="font-weight:700; color:#e0e0e0; margin-bottom:4px">Meeting Prep</div>
  Six-section brief, sources, news, advisor review, PDF export
</div>

<div style="background:#333; border-radius:6px; padding:10px; font-size:0.6rem; color:#bbb">
  <div style="font-weight:700; color:#e0e0e0; margin-bottom:4px">Portfolio Analysis</div>
  Deterministic calcs, Gemini agent, risk scoring, scenarios
</div>

<div style="background:#333; border-radius:6px; padding:10px; font-size:0.6rem; color:#bbb">
  <div style="font-weight:700; color:#e0e0e0; margin-bottom:4px">Evaluation</div>
  Batch runner, KPI tiles, LLM judge, human feedback, improvement harness
</div>

<div style="background:#333; border-radius:6px; padding:10px; font-size:0.6rem; color:#bbb">
  <div style="font-weight:700; color:#e0e0e0; margin-bottom:4px">Clients</div>
  13 synthetic households, detail views, all from Firestore
</div>

<div style="background:#333; border-radius:6px; padding:10px; font-size:0.6rem; color:#bbb">
  <div style="font-weight:700; color:#e0e0e0; margin-bottom:4px">Inbox / Calendar</div>
  Email views with compose/reply, week calendar with CRUD
</div>

</div>

<div style="margin-top:16px; font-size:0.7rem; color:#999; text-align:center">
  Live at <b>self-improving-ai-git-470264573612.europe-west1.run.app</b><br/>
  Continuous deployment from <b>main</b> branch via Cloud Build
</div>

</div>

---
background: '#1a1a2e'
---

# Tech Stack

<div style="margin-top:20px">

<div class="grid grid-cols-2 gap-4">
<div>

### AI & Backend
- <b>Google ADK v1.32.0</b> — LlmAgent, AgentTool, Runner
- <b>Gemini 3.8 Flash</b> via Vertex AI
- <b>Gemini 2.0 Flash</b> for LLM judge
- <b>FastAPI + Uvicorn</b>
- <b>Cloud Firestore</b> — all client data + eval data

</div>
<div>

### Frontend & Ops
- <b>React + Vite</b>
- <b>GCP Cloud Run</b> — continuous deployment
- <b>Cloud Trace</b> via OpenTelemetry
- <b>Playwright</b> — 10-question copilot test suite
- <b>Twelve Data API</b> — live market data

</div>
</div>

<div style="margin-top:24px; display:flex; justify-content:center; gap:12px; flex-wrap:wrap">
  <div style="background:#333; border-radius:4px; padding:4px 10px; font-size:0.6rem; color:#bbb">Python 3.11</div>
  <div style="background:#333; border-radius:4px; padding:4px 10px; font-size:0.6rem; color:#bbb">Node.js 20</div>
  <div style="background:#333; border-radius:4px; padding:4px 10px; font-size:0.6rem; color:#bbb">Docker</div>
  <div style="background:#333; border-radius:4px; padding:4px 10px; font-size:0.6rem; color:#bbb">Firestore</div>
  <div style="background:#333; border-radius:4px; padding:4px 10px; font-size:0.6rem; color:#bbb">Cloud Run</div>
  <div style="background:#333; border-radius:4px; padding:4px 10px; font-size:0.6rem; color:#bbb">Cloud Trace</div>
  <div style="background:#333; border-radius:4px; padding:4px 10px; font-size:0.6rem; color:#bbb">Vertex AI</div>
</div>

</div>

---
background: '#16213e'
---

# What's Next

<div style="margin-top:20px">

<div class="grid grid-cols-2 gap-4">
<div>

### Proven
- 10/10 copilot test suite passing
- Hand fixes: 86% → 97% golden set pass
- Zero cross-client leaks in 1,352 runs
- Full eval dashboard with judge + feedback loop
- Continuous deployment on Cloud Run

</div>
<div>

### Opportunities
- Learner cycle producing <b>statistically significant</b> gains beyond hand fixes
- Growing the golden set from <b>real advisor failures</b>
- <b>Live learning</b> in production with the gated harness
- More client households and <b>harder scenarios</b>

</div>
</div>

<div style="margin-top:32px; text-align:center">
  <div style="font-size:1.1rem; font-weight:700; color:#e0e0e0">The copilot improves itself — safely.</div>
  <div style="font-size:0.75rem; color:#888; margin-top:8px">Every improvement is statistically gated, leak-checked, and fairness-audited before promotion.</div>
</div>

</div>
