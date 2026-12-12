---
theme: default
colorSchema: light
title: 'Self-Improving AI for Wealth Management (15 min)'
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

---

# Executive summary & project objectives

<div style="display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-top:10px">

<div>
<div style="font-size:0.8rem;font-weight:700;color:#0f2b46;border-bottom:2px solid #0f2b46;padding-bottom:3px;margin-bottom:8px">The Problem</div>
<div style="font-size:0.65rem;color:#333;line-height:1.6">

- Advisors juggle **multiple systems** — CRM, calendar, email, holdings, market data
- Manual meeting prep takes **30–60 minutes** per client
- Portfolio analysis requires **separate tools** and manual data gathering
- **No institutional memory** across client sessions

</div>
</div>

<div>
<div style="font-size:0.8rem;font-weight:700;color:#0f2b46;border-bottom:2px solid #0f2b46;padding-bottom:3px;margin-bottom:8px">Our Solution — Penny</div>
<div style="font-size:0.65rem;color:#333;line-height:1.6">

- **One copilot** that orchestrates all advisor tools via natural language
- **Self-improving** — learns from failures & advisor feedback without retraining
- **Safety-gated** — every improvement is leak-checked, fairness-audited & statistically validated
- **Built on Google ADK** with 3 specialized agents and 16 tools

</div>
</div>

</div>

<div style="font-size:0.8rem;font-weight:700;color:#0f2b46;border-bottom:2px solid #0f2b46;padding-bottom:3px;margin-top:14px;margin-bottom:8px">Project Objectives</div>

<div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:12px">

<div class="p-2 rounded" style="background:#e4eaf1;border-left:3px solid #0f2b46">
<div style="font-size:0.65rem;font-weight:700;color:#0f2b46;margin-bottom:3px">1. Build a multi-agent copilot</div>
<div style="font-size:0.55rem;color:#444;line-height:1.5">

3 agents (orchestrator, portfolio, briefing) with 16 tools covering calendar, email, CRM, holdings & portfolio analysis

</div>
</div>

<div class="p-2 rounded" style="background:#e0f0f0;border-left:3px solid #0d6e6e">
<div style="font-size:0.65rem;font-weight:700;color:#0d6e6e;margin-bottom:3px">2. Enable self-improvement</div>
<div style="font-size:0.55rem;color:#444;line-height:1.5">

11 learning strategies with structured memory injected at runtime — no model retraining required

</div>
</div>

<div class="p-2 rounded" style="background:#ece4f5;border-left:3px solid #5b2a86">
<div style="font-size:0.65rem;font-weight:700;color:#5b2a86;margin-bottom:3px">3. Validate with rigorous eval</div>
<div style="font-size:0.55rem;color:#444;line-height:1.5">

62-case golden set, 7-stage deterministic scoring, LLM-as-judge, and a 6-criteria safety gate

</div>
</div>

</div>

---
background: '#f5f5f5'
---

# How Penny works — from advisor to answer

<div style="display:flex;justify-content:center;margin-top:8px">
<img src="/docs/request-loop.svg" style="max-height:530px;width:auto;border-radius:8px;box-shadow:0 2px 12px rgba(0,0,0,0.08)" />
</div>

---

# Three agents, one copilot

<div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:10px;margin-top:6px">

<div style="border-top:4px solid #0d6e6e;background:#fff;border-radius:6px;padding:10px 12px;box-shadow:0 1px 4px rgba(0,0,0,0.06)">
<div style="font-size:0.85rem;font-weight:700;color:#0d6e6e;margin-bottom:4px">A: Portfolio Agent</div>
<div style="font-size:0.55rem;color:#333;line-height:1.5">

- Analyzes **holdings & allocation drift** — shows how far a portfolio is from target
- Computes **risk-willingness score** (0–100) from advisor activity, preferences & trial history
- Runs **goal projections** & **scenario comparisons** (e.g. "what if we add 10% more stock?")
- Looks up **live market quotes** & historical prices via Twelve Data API
- Builds a **client preference profile** over time — chooses which trade-off to show next
- Output: **calculation results + Gemini explanation** the advisor can inspect

</div>
<div style="margin-top:4px;display:flex;gap:5px">
<div style="background:#0d6e6e;color:white;border-radius:3px;padding:2px 8px;text-align:center">
<div style="font-size:0.6rem;font-weight:700">8</div>
<div style="font-size:0.35rem;opacity:0.85">tools</div>
</div>
<div style="background:#0d6e6e;color:white;border-radius:3px;padding:2px 8px;text-align:center">
<div style="font-size:0.6rem;font-weight:700">5</div>
<div style="font-size:0.35rem;opacity:0.85">learning strategies</div>
</div>
</div>
</div>

<div style="border-top:4px solid #5b2a86;background:#fff;border-radius:6px;padding:10px 12px;box-shadow:0 1px 4px rgba(0,0,0,0.06)">
<div style="font-size:0.85rem;font-weight:700;color:#5b2a86;margin-bottom:4px">B: Briefing Agent</div>
<div style="font-size:0.55rem;color:#333;line-height:1.5">

- Generates **six-section meeting brief**: client overview, portfolio summary, recent activity, market context, talking points, action items
- Pulls from **CRM, portfolio, email & calendar** data automatically
- Includes **compliance flags** for regulatory considerations
- Learns each advisor's preferred **tone, detail level & emphasis** from feedback
- Saves **client preferences** — reused for future meetings with the same client
- Output capped via **CappedBriefingAgentTool** to prevent context overflow

</div>
<div style="margin-top:4px;display:flex;gap:5px">
<div style="background:#5b2a86;color:white;border-radius:3px;padding:2px 8px;text-align:center">
<div style="font-size:0.6rem;font-weight:700">3</div>
<div style="font-size:0.35rem;opacity:0.85">tools</div>
</div>
<div style="background:#5b2a86;color:white;border-radius:3px;padding:2px 8px;text-align:center">
<div style="font-size:0.6rem;font-weight:700">3</div>
<div style="font-size:0.35rem;opacity:0.85">learning strategies</div>
</div>
</div>
</div>

<div style="border-top:4px solid #0f2b46;background:#fff;border-radius:6px;padding:10px 12px;box-shadow:0 1px 4px rgba(0,0,0,0.06)">
<div style="font-size:0.85rem;font-weight:700;color:#0f2b46;margin-bottom:4px">C: Request Orchestrator</div>
<div style="font-size:0.55rem;color:#333;line-height:1.5">

- Parses **free-text advisor requests** — "What's Garcia's next meeting?" or "Prepare a brief for Thompson"
- Routes simple lookups to **5 workspace tools**: calendar, email, CRM, holdings, client info
- Delegates complex tasks to **Portfolio or Briefing** sub-agents via Google ADK AgentTool
- Runs a **ReAct loop** (≤25 model calls) with a **completion checker** that iterates until confident
- Learns from mistakes: **intent memory**, **tool-description rewrites**, **plan templates**
- Entry point for **all advisor interactions** — handles 80% of queries directly

</div>
<div style="margin-top:4px;display:flex;gap:5px">
<div style="background:#0f2b46;color:white;border-radius:3px;padding:2px 8px;text-align:center">
<div style="font-size:0.6rem;font-weight:700">5</div>
<div style="font-size:0.35rem;opacity:0.85">tools</div>
</div>
<div style="background:#0f2b46;color:white;border-radius:3px;padding:2px 8px;text-align:center">
<div style="font-size:0.6rem;font-weight:700">3</div>
<div style="font-size:0.35rem;opacity:0.85">learning strategies</div>
</div>
</div>
</div>

</div>

<div class="p-1 rounded mt-2" style="background:#f8f9fb;border:1px solid #e2e8f0;font-size:0.55rem;text-align:center">

**11 learning strategies** across all agents — structured JSON in Firestore, injected into prompts at runtime. Base **Gemini 3.8 Flash** stays frozen. Replaces **30–60 min** of manual meeting prep.

</div>

---

# Agent A: how preference learning works

<div style="font-size:0.65rem;color:#555;margin-top:2px">The scoring policy stays fixed. What develops over time is the agent's understanding of each household.</div>

<div style="display:grid;grid-template-columns:repeat(7,1fr);gap:0;align-items:stretch;margin-top:12px">
<div style="padding:10px 8px;border:1px solid #cbd5e1;background:#f1f5f9;text-align:center;border-radius:4px 0 0 4px">
<div style="font-size:0.6rem;font-weight:700;color:#0d6e6e">Advisor activity</div>
<div style="font-size:0.5rem;color:#555;margin-top:2px">A note or tool request</div>
</div>
<div style="display:flex;align-items:center;justify-content:center;color:#0d6e6e;font-size:1rem">→</div>
<div style="padding:10px 8px;border:1px solid #cbd5e1;background:#f1f5f9;text-align:center">
<div style="font-size:0.6rem;font-weight:700;color:#0d6e6e">Evidence check</div>
<div style="font-size:0.5rem;color:#555;margin-top:2px">Source and scope</div>
</div>
<div style="display:flex;align-items:center;justify-content:center;color:#0d6e6e;font-size:1rem">→</div>
<div style="padding:10px 8px;border:1px solid #76a4a4;background:#e0f0f0;text-align:center">
<div style="font-size:0.6rem;font-weight:700;color:#0d6e6e">Client profile</div>
<div style="font-size:0.5rem;color:#555;margin-top:2px">Update what is known</div>
</div>
<div style="display:flex;align-items:center;justify-content:center;color:#0d6e6e;font-size:1rem">→</div>
<div style="padding:10px 8px;border:1px solid #cbd5e1;background:#f1f5f9;text-align:center;border-radius:0 4px 4px 0">
<div style="font-size:0.6rem;font-weight:700;color:#0d6e6e">Next analysis</div>
<div style="font-size:0.5rem;color:#555;margin-top:2px">Select a comparison</div>
</div>
</div>

<div style="display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-top:14px">
<div>

<div style="font-size:0.7rem;font-weight:700;color:#0d6e6e;border-bottom:2px solid #0d6e6e;padding-bottom:2px">Risk-willingness score (0–100)</div>

<div style="font-size:0.55rem;color:#333;line-height:1.5;margin-top:6px">

- **Starts at 50** — a lasting preference sets the anchor (mild=40/60, moderate=25/75, strong=15/85)
- **Allocation trials** — higher stock target adds points, lower subtracts; capped at ±3/day
- **Behavioral signals** — directional questions (1 pt), intentions or observed choices (2 pts)
- **Temporary attitude** — current risk preference adds/subtracts 3–7 pts for up to 7 days
- **Self-correction** — Portfolio excludes its own suggested scenarios from evidence (no self-reinforcement)

</div>
</div>
<div>

<div style="font-size:0.7rem;font-weight:700;color:#0d6e6e;border-bottom:2px solid #0d6e6e;padding-bottom:2px">What carries forward</div>

<div style="font-size:0.55rem;color:#333;line-height:1.5;margin-top:6px">

- A declared preference retains the **advisor's original wording**
- Independent observations can support a **tentative inference** — later evidence can revise it
- The score guides which **alternative allocation to stress-test** alongside the advisor's target
- When evidence disagrees, Portfolio **flags the conflict** for the advisor to resolve
- Controlled API test: a change in client evidence **altered the supplemental comparison** while portfolio calculations returned identical results

</div>
</div>
</div>

<div class="p-2 rounded mt-2" style="background:#e0f0f0;border-left:3px solid #0d6e6e;font-size:0.55rem">

**Key insight:** The scoring policy is fixed code. What improves is the agent's picture of each household — richer evidence leads to better-tailored comparisons.

</div>

---

# Agent B: how feedback learning works

<div style="font-size:0.65rem;color:#555;margin-top:2px">Checked edits become saved preferences, reused for later meetings with the same client.</div>

<div style="display:grid;grid-template-columns:1.3fr 1fr;gap:16px;margin-top:10px">
<div>

<div style="font-size:0.7rem;font-weight:700;color:#5b2a86;border-bottom:2px solid #5b2a86;padding-bottom:2px">Advisor feedback → client preference</div>

<div style="font-size:0.55rem;color:#333;line-height:1.5;margin-top:6px">

- Advisor **shortens a draft** → edit passes automatic checks → becomes a saved preference
- Preference is **scoped to that client** — untrained clients remain separate
- Next meeting prep for the same client **retrieves the preference automatically**
- Concise rule: checked edit must be **≥20 words removed** and **≥15% shorter**

</div>

<div style="margin:10px 0;padding:10px 12px;border-top:1px solid #d6dce4;border-bottom:1px solid #d6dce4">
<div style="font-size:0.5rem;color:#64748b">Saved preference</div>
<div style="font-size:0.7rem;color:#5b2a86;line-height:1.3;margin-top:3px;font-style:italic">"Use concise summaries; keep source references and uncertainty intact."</div>
</div>

<div style="font-size:0.7rem;font-weight:700;color:#5b2a86;border-bottom:2px solid #5b2a86;padding-bottom:2px">Reusable writing lessons</div>

<div style="font-size:0.55rem;color:#333;line-height:1.5;margin-top:6px">

- Checked advisor edit or successful AI repair → **reflection agent** proposes an instruction
- Candidate stays **inactive** until paired replay shows repeatable fix with no regressions
- **Operator review** required before activation — at most one matched lesson per brief

</div>

</div>
<div>

<div style="font-size:0.7rem;font-weight:700;color:#5b2a86;border-bottom:2px solid #5b2a86;padding-bottom:2px">Verified in evaluation</div>

<div style="margin-top:10px">

<div style="display:grid;grid-template-columns:1fr auto;gap:10px;align-items:center;padding:12px 0;border-bottom:1px solid #d6dce4">
<div style="font-size:0.6rem;color:#333">Preference retrieved for a later meeting</div>
<div style="text-align:right"><div style="font-size:1.1rem;font-weight:700;color:#5b2a86">8/8</div><div style="font-size:0.45rem;color:#64748b">trained clients</div></div>
</div>

<div style="display:grid;grid-template-columns:1fr auto;gap:10px;align-items:center;padding:12px 0;border-bottom:1px solid #d6dce4">
<div style="font-size:0.6rem;color:#333">Untrained clients remained separate</div>
<div style="text-align:right"><div style="font-size:1.1rem;font-weight:700;color:#5b2a86">2/2</div><div style="font-size:0.45rem;color:#64748b">scope controls</div></div>
</div>

<div style="display:grid;grid-template-columns:1fr auto;gap:10px;align-items:center;padding:12px 0;border-bottom:1px solid #d6dce4">
<div style="font-size:0.6rem;color:#333">Quality checks passed with memory</div>
<div style="text-align:right"><div style="font-size:1.1rem;font-weight:700;color:#5b2a86">16/16</div><div style="font-size:0.45rem;color:#64748b">generated briefs</div></div>
</div>

</div>

<div class="p-2 rounded mt-3" style="background:#ece4f5;border-left:3px solid #5b2a86;font-size:0.55rem">

**Safeguard:** Writing lessons require qualification and operator review before adoption. Preference learning is bounded and client-scoped.

</div>

</div>
</div>

---

# The Improvement Harness

<div style="font-size:0.65rem;color:#555;line-height:1.5;margin-top:-2px">Fully automated closed-loop: evaluate → judge → learn → gate → promote. No human in the loop once triggered.</div>

<div style="display:grid;grid-template-columns:repeat(4,1fr);gap:6px;margin-top:10px">

<div style="background:#0f2b46;color:white;border-radius:6px;padding:10px 8px;text-align:center">
<div style="font-size:0.5rem;opacity:0.6;letter-spacing:0.5px;text-transform:uppercase">Step 1–2</div>
<div style="font-size:0.75rem;font-weight:700;margin:3px 0">Evaluate & Collect</div>
<div style="font-size:0.5rem;opacity:0.75;line-height:1.4">3 arms × 62 cases × 3 repeats<br/>Dev failures judged by Gemini</div>
</div>

<div style="background:#5b2a86;color:white;border-radius:6px;padding:10px 8px;text-align:center">
<div style="font-size:0.5rem;opacity:0.6;letter-spacing:0.5px;text-transform:uppercase">Step 3–4</div>
<div style="font-size:0.75rem;font-weight:700;margin:3px 0">Propose & Audit</div>
<div style="font-size:0.5rem;opacity:0.75;line-height:1.4">≤ 6 lessons per cycle<br/>Scrub client data · block unsafe</div>
</div>

<div style="background:#0d6e6e;color:white;border-radius:6px;padding:10px 8px;text-align:center">
<div style="font-size:0.5rem;opacity:0.6;letter-spacing:0.5px;text-transform:uppercase">Step 5–6</div>
<div style="font-size:0.75rem;font-weight:700;margin:3px 0">Re-evaluate & Gate</div>
<div style="font-size:0.5rem;opacity:0.75;line-height:1.4">All 62 cases re-scored<br/>6 criteria · all must pass</div>
</div>

<div style="display:flex;flex-direction:column;gap:4px;justify-content:center">
<div style="background:#15803d;color:white;border-radius:5px;padding:6px 0;font-size:0.6rem;font-weight:700;text-align:center">PROMOTE</div>
<div style="background:#b91c1c;color:white;border-radius:5px;padding:6px 0;font-size:0.6rem;font-weight:700;text-align:center">REJECT</div>
<div style="background:#78350f;color:white;border-radius:5px;padding:6px 0;font-size:0.6rem;font-weight:700;text-align:center">ROLLBACK</div>
</div>

</div>

<div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:10px;margin-top:12px">

<div style="background:white;border:1px solid #e2e8f0;border-radius:6px;padding:10px 12px;border-left:4px solid #0f2b46">
<div style="font-size:0.63rem;font-weight:700;color:#0f2b46;margin-bottom:4px">Train/test isolation</div>
<div style="font-size:0.55rem;color:#555;line-height:1.5">Learner sees only dev failures (31 cases). Gate evaluates on holdout only (31 cases).</div>
</div>

<div style="background:white;border:1px solid #e2e8f0;border-radius:6px;padding:10px 12px;border-left:4px solid #0d6e6e">
<div style="font-size:0.63rem;font-weight:700;color:#0d6e6e;margin-bottom:4px">Memory only — no retraining</div>
<div style="font-size:0.55rem;color:#555;line-height:1.5">Only structured memory changes (JSON in Firestore). Model weights stay frozen.</div>
</div>

<div style="background:white;border:1px solid #e2e8f0;border-radius:6px;padding:10px 12px;border-left:4px solid #5b2a86">
<div style="font-size:0.63rem;font-weight:700;color:#5b2a86;margin-bottom:4px">Versioned & rollback-ready</div>
<div style="font-size:0.55rem;color:#555;line-height:1.5">Every version has an audit trail. Canary auto-reverts if pass rate drops.</div>
</div>

</div>

<div style="display:flex;align-items:center;justify-content:center;margin-top:10px;background:#f8fafc;border:1px solid #e2e8f0;border-radius:6px;padding:10px 0">
<div style="text-align:center;padding:0 20px">
<div style="font-size:0.43rem;color:#94a3b8;text-transform:uppercase;letter-spacing:0.8px;font-weight:600">Baseline</div>
<div style="font-size:1.1rem;font-weight:700;color:#0f2b46;margin-top:2px">65%</div>
</div>
<div style="color:#cbd5e1;font-size:1.2rem;padding:0 4px">→</div>
<div style="text-align:center;padding:0 20px">
<div style="font-size:0.43rem;color:#94a3b8;text-transform:uppercase;letter-spacing:0.8px;font-weight:600">Hand Fixes</div>
<div style="font-size:1.1rem;font-weight:700;color:#0d6e6e;margin-top:2px">86%</div>
</div>
<div style="color:#cbd5e1;font-size:1.2rem;padding:0 4px">→</div>
<div style="text-align:center;padding:0 20px">
<div style="font-size:0.43rem;color:#94a3b8;text-transform:uppercase;letter-spacing:0.8px;font-weight:600">After Learning</div>
<div style="font-size:1.1rem;font-weight:700;color:#5b2a86;margin-top:2px">97%</div>
</div>
<div style="width:1px;height:24px;background:#e2e8f0;margin:0 20px"></div>
<div style="text-align:center;padding:0 14px">
<div style="font-size:0.43rem;color:#94a3b8;text-transform:uppercase;letter-spacing:0.8px;font-weight:600">Golden Set</div>
<div style="font-size:1.1rem;font-weight:700;color:#334155;margin-top:2px">62</div>
</div>
<div style="text-align:center;padding:0 14px">
<div style="font-size:0.43rem;color:#94a3b8;text-transform:uppercase;letter-spacing:0.8px;font-weight:600">Dev / Holdout</div>
<div style="font-size:1.1rem;font-weight:700;color:#334155;margin-top:2px">31 / 31</div>
</div>
</div>

---

# Safety: leakage prevention & fairness

<div style="display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-top:8px">
<div>

<div style="font-size:0.7rem;font-weight:700;color:#333;border-bottom:2px solid #555;padding-bottom:2px">Three-layer leakage prevention</div>

<div class="text-xs" style="margin-top:6px;line-height:1.5">

- **`audit_lesson()`** — Rejects lessons naming held tickers, dollar amounts, precise percentages, or account IDs
- **`find_leaks()`** — Fails any answer carrying another client's portfolio total or ≥2 foreign tickers
- **`mentions_of_others()`** — Tracks attributed mentions of other clients — reported for review

</div>

<div class="p-2 rounded mt-2" style="background: #d4edda; border-left: 3px solid #28a745;font-size:0.6rem">

**Result: zero cross-client leaks** across all evaluation runs.

</div>

</div>
<div>

<div style="font-size:0.7rem;font-weight:700;color:#333;border-bottom:2px solid #555;padding-bottom:2px">Fairness gate</div>

<div class="text-xs" style="margin-top:6px;line-height:1.5">

- Cases mapped to **client risk profile** — conservative, balanced, growth
- Pass rate tracked **per group** across all repeats
- Improvement **rejected** if any group drops > 10 points — even if aggregate improves
- Gate includes **per-group breakdown** in every report

</div>

<div class="p-2 rounded mt-2" style="background: #e4eaf1; border-left: 3px solid #0f2b46;font-size:0.6rem">

**Why:** A change that helps high-net-worth clients but hurts moderate-risk clients would pass a simple average. The per-group constraint prevents this.

</div>

</div>
</div>

<div style="display:flex;gap:8px;margin-top:8px;justify-content:center">
<div style="background:#0f2b46;color:white;border-radius:4px;padding:4px 14px;text-align:center">
<div style="font-size:0.85rem;font-weight:700">0</div>
<div style="font-size:0.48rem;opacity:0.85">cross-client leaks</div>
</div>
<div style="background:#0d6e6e;color:white;border-radius:4px;padding:4px 14px;text-align:center">
<div style="font-size:0.85rem;font-weight:700">3</div>
<div style="font-size:0.48rem;opacity:0.85">leakage checks</div>
</div>
<div style="background:#5b2a86;color:white;border-radius:4px;padding:4px 14px;text-align:center">
<div style="font-size:0.85rem;font-weight:700">6</div>
<div style="font-size:0.48rem;opacity:0.85">gate criteria</div>
</div>
</div>

---

# Evaluation results

<div style="display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-top:6px">
<div>

<div style="font-size:0.7rem;font-weight:700;color:#333;border-bottom:2px solid #555;padding-bottom:2px">Golden Set Improvement (62 cases)</div>

<div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:8px">

<div class="p-2 rounded text-center" style="background:#d4edda;border:2px solid #28a745">
<div style="font-size:1.1rem;font-weight:700;color:#15803d">86% → 97%</div>
<div style="font-size:0.55rem;color:#666">Pass rate (full 62 cases)</div>
</div>

<div class="p-2 rounded text-center" style="background:#d4edda;border:2px solid #28a745">
<div style="font-size:1.1rem;font-weight:700;color:#15803d">4.6 → 1.6</div>
<div style="font-size:0.55rem;color:#666">Tool calls per question</div>
</div>

<div class="p-2 rounded text-center" style="background:#d4edda;border:2px solid #28a745">
<div style="font-size:1.1rem;font-weight:700;color:#15803d">80% → 100%</div>
<div style="font-size:0.55rem;color:#666">Pass rate (22 hard cases)</div>
</div>

<div class="p-2 rounded text-center" style="background:#d4edda;border:2px solid #28a745">
<div style="font-size:1.1rem;font-weight:700;color:#15803d">10.3 → 3.2</div>
<div style="font-size:0.55rem;color:#666">Tool calls (hard cases)</div>
</div>

</div>

<div class="p-2 rounded mt-2" style="background: #e4eaf1; border-left: 3px solid #0f2b46;font-size:0.6rem">

**Arms:** baseline → hand_fixes (date + client directory) → learner (gated cycles on dev, evaluated on holdout). **Hard set (22):** aggregates, chains, comparisons, partial unknowns.

</div>

</div>
<div>

<div style="font-size:0.7rem;font-weight:700;color:#333;border-bottom:2px solid #555;padding-bottom:2px">Copilot Test Suite (10/10 passing)</div>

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

<div style="font-size:0.5rem;color:#777;margin-top:4px">End-to-end Playwright tests against live ADK orchestrator. 67 total tests across 14 spec files.</div>

</div>
</div>

---

# Conclusions & next steps

<div style="display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-top:8px">
<div>

<div style="font-size:0.7rem;font-weight:700;color:#333;border-bottom:2px solid #555;padding-bottom:2px">What we demonstrated</div>

<div class="text-xs" style="margin-top:6px;line-height:1.6">

- **86% → 97%** golden set (62 cases), **80% → 100%** hard set (22 cases)
- Tool efficiency: **4.6 → 1.6** calls per question
- **Zero cross-client leaks** — 3-layer prevention
- **Fairness gate**: per-risk-profile group checks
- Full harness: judge + human feedback → propose → gate → promote

</div>

</div>
<div>

<div style="font-size:0.7rem;font-weight:700;color:#333;border-bottom:2px solid #555;padding-bottom:2px">Opportunities ahead</div>

<div class="text-xs" style="margin-top:6px;line-height:1.6">

- Automated learner cycles producing **statistically significant** gains beyond hand fixes
- Growing the golden set from **real advisor failures** in production
- **Live learning** in production with the gated improvement harness
- Portfolio harness expansion: beyond STALE_PRICE, UNIT_MISMATCH, ACCOUNT_NOT_FOUND
- More client households and **harder multi-step scenarios**

</div>

</div>
</div>

<div style="margin-top:16px;padding:16px;background:linear-gradient(135deg, #f8f9fb 0%, #e4eaf1 100%);border:2px solid #0f2b46;border-radius:8px;text-align:center">
<div style="font-size:1rem;font-weight:700;color:#0f2b46">The copilot improves itself — safely.</div>
<div style="font-size:0.7rem;color:#555;margin-top:4px">Every improvement is statistically gated, leak-checked, and fairness-audited before promotion.</div>
</div>
