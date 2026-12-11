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
- **Built on Google ADK** with 3 specialized agents and 16 tools

</div>
</div>

</div>

<div style="font-size:0.75rem;font-weight:700;color:#0f2b46;border-bottom:2px solid #0f2b46;padding-bottom:3px;margin-top:14px;margin-bottom:8px">Project Objectives</div>

<div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:12px">

<div class="p-2 rounded" style="background:#e4eaf1;border-left:3px solid #0f2b46">
<div style="font-size:0.6rem;font-weight:700;color:#0f2b46;margin-bottom:3px">1. Build a multi-agent copilot</div>
<div style="font-size:0.5rem;color:#444;line-height:1.5">

3 agents (orchestrator, portfolio, briefing) with 16 tools covering calendar, email, CRM, holdings & portfolio analysis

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

<div style="display:flex;justify-content:center;margin-top:8px">
<img src="/docs/request-loop.svg" style="max-height:530px;width:auto;border-radius:8px;box-shadow:0 2px 12px rgba(0,0,0,0.08)" />
</div>

---
background: '#f5f5f5'
---

# System Architecture

<div style="display:flex;justify-content:center;margin-top:12px">
<img src="/docs/architecture.svg" style="max-height:520px;width:auto;border-radius:8px;box-shadow:0 2px 12px rgba(0,0,0,0.08)" />
</div>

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

<section class="pa">
  <h1>Agent A: Portfolio Agent</h1>
  <p class="pa-intro">Portfolio helps advisors prepare for client conversations about holdings, investment risk and financial goals.</p>
  <div class="pa-cols">
    <div>
      <h2>What can the advisor analyze?</h2>
      <ul>
        <li><b>Holdings and allocation.</b> See what a household owns and how far its allocation is from a proposed target.</li>
        <li><b>Risk and goals.</b> Estimate risk and return or project progress toward a financial goal under stated assumptions.</li>
        <li><b>Market data.</b> Look up a security’s quote or historical prices.</li>
      </ul>
    </div>
    <div>
      <h2>Where do the numbers come from?</h2>
      <p>An advisor can run a calculation directly or ask a question in chat. In chat, Gemini calls the relevant tools and explains their results.</p>
      <p class="pa-overview-detail">For a portfolio calculation, the tools use the selected household’s data and the scenario assumptions. The advisor can inspect the result behind the answer.</p>
    </div>
  </div>
  <div class="pa-call"><b>What carries into the next review?</b> Portfolio builds a picture of the household’s willingness to take risk and uses it to choose a follow-up comparison.</div>
</section>

<style scoped>
.pa {
  --ink: #1a1a1a;
  --teal: #0d6e6e;
  --line: #cbd5e1;
  --muted: #334155;
  position: absolute;
  inset: 0;
  box-sizing: border-box;
  padding: 13px 29px 20px;
  background: #fff;
  border-top: 4px solid var(--teal);
  color: var(--ink);
  font: 17px/1.3 "Times New Roman", Times, serif;
}
.pa *, .pa *::before, .pa *::after { box-sizing: border-box; }
.pa h1, .pa h2, .pa p, .pa ol, .pa ul, .pa table, .pa li { margin: 0; }
.pa h1 {
  font: bold 36px/1.08 "Times New Roman", Times, serif;
  color: var(--teal);
  letter-spacing: -.012em;
}
.pa h2 {
  margin: 0 0 9px;
  padding: 0 0 4px;
  border-bottom: 1.5px solid var(--teal);
  font: bold 17px/1.2 "Times New Roman", Times, serif;
  color: var(--teal);
}
.pa p, .pa li { font: inherit; color: inherit; }
.pa .pa-intro {
  margin: 10px 0 22px;
  font: 18px/1.27 "Times New Roman", Times, serif;
  color: var(--muted);
  opacity: 1;
}
.pa .pa-cols { display: grid; grid-template-columns: repeat(2,minmax(0,1fr)); gap: 18px; }
.pa ul, .pa ol { padding-left: 20px; }
.pa ul { list-style-type: square; }
.pa li + li { margin-top: 10px; }
.pa .pa-call {
  margin-top: 19px;
  padding: 13px 14px;
  border-left: 3px solid var(--teal);
  border-radius: 4px;
  background: #e0f0f0;
  font: 18px/1.29 "Times New Roman", Times, serif;
}
.pa ul, .pa ol { font: inherit; }
.pa .pa-overview-detail { margin-top: 14px; }
</style>

---

<section class="pa-demo">
  <header class="pa-demo-header">
    <h1>Portfolio Agent Demo</h1>
    <div class="pa-demo-actions">
      <span aria-label="3 minutes 20 seconds">3:20</span>
      <button type="button" :aria-label="playing ? 'Pause Portfolio Agent demo' : 'Play Portfolio Agent demo'" @click.stop="toggleDemo">
        {{ playing ? 'Pause' : 'Play' }}
      </button>
    </div>
  </header>
  <SlidevVideo
    ref="demo"
    class="pa-demo-video"
    aria-label="Portfolio Agent demo"
    poster="/videos/Penny-Portfolio-Demo-poster.jpg"
    :controls="started"
    autoreset="slide"
    preload="auto"
    playsinline
    @play="startPlaying"
    @pause="playing = false"
    @ended="playing = false"
  >
    <source src="/videos/Penny-Portfolio-Demo.mp4" type="video/mp4" />
  </SlidevVideo>
</section>

<script setup>
import { ref } from 'vue'

const demo = ref(null)
const playing = ref(false)
const started = ref(false)

function startPlaying() {
  started.value = true
  playing.value = true
}

function toggleDemo() {
  const video = demo.value?.$el
  if (!video) return
  if (video.paused) video.play().catch(() => {})
  else video.pause()
}
</script>

<style scoped>
.pa-demo {
  position: absolute;
  inset: 0;
  box-sizing: border-box;
  padding: 13px 29px 20px;
  border-top: 4px solid #0d6e6e;
  background: #fff;
  font: 17px/1.3 "Times New Roman", Times, serif;
}
.pa-demo-header {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
}
.pa-demo-header h1 {
  margin: 0;
  font: bold 36px/1.08 "Times New Roman", Times, serif;
  letter-spacing: -.012em;
  color: #0d6e6e;
}
.pa-demo-actions { display: flex; align-items: center; gap: 12px; }
.pa-demo-actions span { color: #334155; font-variant-numeric: tabular-nums; }
.pa-demo-actions button {
  width: 68px;
  padding: 3px 8px;
  border: 1px solid #a9cccc;
  border-radius: 5px;
  color: #0d6e6e;
  background: #edf6f6;
  font: bold 16px/1.25 "Times New Roman", Times, serif;
}
.pa-demo-actions button:hover { background: #dceeee; }
.pa-demo-actions button:focus-visible { outline: 2px solid #0d6e6e; outline-offset: 2px; }
@media print { .pa-demo-actions button { display: none; } }
.pa-demo-video {
  display: block;
  box-sizing: border-box;
  width: min(824px, 100%);
  aspect-ratio: 16 / 9;
  object-fit: contain;
  margin: 9px auto 0;
  border: 1px solid #cbd5e1;
  border-radius: 9px;
  background: #102534;
  box-shadow: 0 4px 12px #0f2b461a;
}
</style>

---

<section class="pa">
  <h1>How is the risk-willingness score calculated?</h1>
  <p class="pa-intro">Portfolio estimates how much investment risk a household is willing to take.</p>
  <div class="pa-cols pa-score">
    <div>
      <h2>Start at 50</h2>
      <p>A lasting risk preference sets the anchor. Its direction and strength determine the starting score.</p>
      <table class="pa-anchor-values" aria-label="Starting scores for conservative and growth-oriented declarations"><thead><tr><th>Strength</th><th>Conservative</th><th>Growth-oriented</th></tr></thead><tbody>
        <tr><th>Mild</th><td>40</td><td>60</td></tr>
        <tr><th>Moderate</th><td>25</td><td>75</td></tr>
        <tr><th>Strong</th><td>15</td><td>85</td></tr>
      </tbody></table>
    </div>
    <div>
      <h2>Adjust for eligible evidence</h2>
      <ul>
        <li><b>Allocation trials.</b> A higher stock target adds points. A lower one subtracts them. At a change of 20 percentage points or more, the raw weight reaches 2 for a manual target or 0.25 for a prefilled one.</li>
        <li><b>Behavior.</b> A directional question carries 1 raw point in that direction. An intention or observed choice carries 2.</li>
        <li><b>Temporary attitude.</b> A current risk preference can add or subtract 3, 5 or 7 points for up to seven days.</li>
      </ul>
    </div>
  </div>
  <div class="pa-call"><b>Reference score</b> = anchor + trial effects + behavior effects + temporary attitude.<br>Portfolio keeps the result within 0–100 before any advisor adjustment.</div>
  <p class="pa-small">Related trials count together. Daily raw contributions are capped at ±3 for trials and ±2 for behavior. Their cumulative effects taper.</p>
</section>

<style scoped>
.pa {
  --ink: #1a1a1a;
  --teal: #0d6e6e;
  --line: #cbd5e1;
  --muted: #334155;
  position: absolute;
  inset: 0;
  box-sizing: border-box;
  padding: 13px 29px 20px;
  background: #fff;
  border-top: 4px solid var(--teal);
  color: var(--ink);
  font: 17px/1.3 "Times New Roman", Times, serif;
}
.pa *, .pa *::before, .pa *::after { box-sizing: border-box; }
.pa h1, .pa h2, .pa p, .pa ol, .pa ul, .pa table, .pa li { margin: 0; }
.pa h1 {
  font: bold 36px/1.08 "Times New Roman", Times, serif;
  color: var(--teal);
  letter-spacing: -.012em;
}
.pa h2 {
  margin: 0 0 9px;
  padding: 0 0 4px;
  border-bottom: 1.5px solid var(--teal);
  font: bold 17px/1.2 "Times New Roman", Times, serif;
  color: var(--teal);
}
.pa p, .pa li { font: inherit; color: inherit; }
.pa .pa-intro {
  margin: 10px 0 22px;
  font: 18px/1.27 "Times New Roman", Times, serif;
  color: var(--muted);
  opacity: 1;
}
.pa .pa-cols { display: grid; grid-template-columns: repeat(2,minmax(0,1fr)); gap: 18px; }
.pa ul, .pa ol { padding-left: 20px; }
.pa ul { list-style-type: square; }
.pa li + li { margin-top: 10px; }
.pa table {
  width: 100%;
  border-collapse: collapse;
  table-layout: fixed;
  font: 16.5px/1.23 "Times New Roman", Times, serif;
}
.pa th, .pa td {
  padding: 7px 9px;
  border: 1px solid var(--line);
  color: var(--ink);
  background: white;
  font: inherit;
  text-align: left;
  vertical-align: middle;
}
.pa thead th { background: #f1f5f9; color: var(--muted); font-weight: 700; }
.pa tbody th { font-weight: 700; }
.pa p + table { margin-top: 15px; }
.pa .pa-call {
  margin-top: 19px;
  padding: 13px 14px;
  border-left: 3px solid var(--teal);
  border-radius: 4px;
  background: #e0f0f0;
  font: 18px/1.29 "Times New Roman", Times, serif;
}
.pa .pa-small {
  margin-top: 10px;
  font-size: 15px;
  color: var(--muted);
}
.pa .pa-anchor-values th:first-child { width: 29%; }
.pa .pa-anchor-values :is(td, th):not(:first-child) { text-align: right; }
.pa ul, .pa ol { font: inherit; }
</style>

---

<section class="pa">
  <h1>Which observations count as evidence?</h1>
  <p class="pa-intro">Gemini proposes an interpretation. Versioned rules in Portfolio decide what enters the score.</p>
  <div class="pa-cols">
    <div>
      <h2>Did the advisor request this allocation?</h2>
      <p>Match the submitted target to a tool result for the same client. For a chat request, the advisor’s own words must support the target.</p>
    </div>
    <div>
      <h2>Did the advisor state a preference?</h2>
      <p>Check the supporting quote. Who expressed the preference, and does it apply beyond this analysis?</p>
    </div>
  </div>
  <table class="pa-pair"><thead><tr><th>Advisor’s words</th><th>How Portfolio uses them</th></tr></thead><tbody>
    <tr><td>“The client is conservative.”</td><td>Can establish a lasting preference.</td></tr>
    <tr><td>“What if the client were conservative?”</td><td>A hypothetical for this analysis.</td></tr>
  </tbody></table>
  <div class="pa-call"><b>Why the source matters.</b> Portfolio excludes its own suggested scenarios from evidence of advisor intent. Otherwise, the agent could reinforce a preference it had inferred itself.</div>
</section>

<style scoped>
.pa {
  --ink: #1a1a1a;
  --teal: #0d6e6e;
  --line: #cbd5e1;
  --muted: #334155;
  position: absolute;
  inset: 0;
  box-sizing: border-box;
  padding: 13px 29px 20px;
  background: #fff;
  border-top: 4px solid var(--teal);
  color: var(--ink);
  font: 17px/1.3 "Times New Roman", Times, serif;
}
.pa *, .pa *::before, .pa *::after { box-sizing: border-box; }
.pa h1, .pa h2, .pa p, .pa ol, .pa ul, .pa table, .pa li { margin: 0; }
.pa h1 {
  font: bold 36px/1.08 "Times New Roman", Times, serif;
  color: var(--teal);
  letter-spacing: -.012em;
}
.pa h2 {
  margin: 0 0 9px;
  padding: 0 0 4px;
  border-bottom: 1.5px solid var(--teal);
  font: bold 17px/1.2 "Times New Roman", Times, serif;
  color: var(--teal);
}
.pa p, .pa li { font: inherit; color: inherit; }
.pa .pa-intro {
  margin: 10px 0 22px;
  font: 18px/1.27 "Times New Roman", Times, serif;
  color: var(--muted);
  opacity: 1;
}
.pa .pa-cols { display: grid; grid-template-columns: repeat(2,minmax(0,1fr)); gap: 18px; }
.pa table {
  width: 100%;
  border-collapse: collapse;
  table-layout: fixed;
  font: 16.5px/1.23 "Times New Roman", Times, serif;
}
.pa th, .pa td {
  padding: 7px 9px;
  border: 1px solid var(--line);
  color: var(--ink);
  background: white;
  font: inherit;
  text-align: left;
  vertical-align: middle;
}
.pa thead th { background: #f1f5f9; color: var(--muted); font-weight: 700; }
.pa .pa-call {
  margin-top: 19px;
  padding: 13px 14px;
  border-left: 3px solid var(--teal);
  border-radius: 4px;
  background: #e0f0f0;
  font: 18px/1.29 "Times New Roman", Times, serif;
}
.pa .pa-pair { margin-top: 22px; }
</style>

---

<section class="pa">
  <h1>With fixed rules, what improves over time?</h1>
  <p class="pa-intro">The scoring policy stays fixed. What develops over time is the agent’s understanding of each household.</p>
  <div class="pa-flow" aria-label="Client preference learning loop">
    <div><b>Advisor activity</b><span>A note or tool request</span></div><i>→</i>
    <div><b>Evidence</b><span>Check source and scope</span></div><i>→</i>
    <div class="pa-focus"><b>Client profile</b><span>Update what is known</span></div><i>→</i>
    <div><b>Next analysis</b><span>Select a comparison</span></div>
  </div>
  <div class="pa-return"><span>New observations and corrections feed the next review</span></div>
  <div class="pa-cols">
    <div>
      <h2>What carries forward</h2>
      <ul>
        <li>A declared preference retains the advisor’s original wording.</li>
        <li>Independent observations can support a tentative inference. Later evidence can revise it.</li>
      </ul>
    </div>
    <div>
      <h2>What still needs a conversation?</h2>
      <p>What is the largest loss this client would accept? Even with a clear risk preference, Portfolio leaves that limit open until the advisor records it.</p>
    </div>
  </div>
  <div class="pa-call"><b>When evidence disagrees.</b> If a household preference and an applicable account preference conflict, Portfolio flags the disagreement for the advisor to resolve.</div>
</section>

<style scoped>
.pa {
  --ink: #1a1a1a;
  --teal: #0d6e6e;
  --line: #cbd5e1;
  --muted: #334155;
  position: absolute;
  inset: 0;
  box-sizing: border-box;
  padding: 13px 29px 20px;
  background: #fff;
  border-top: 4px solid var(--teal);
  color: var(--ink);
  font: 17px/1.3 "Times New Roman", Times, serif;
}
.pa *, .pa *::before, .pa *::after { box-sizing: border-box; }
.pa h1, .pa h2, .pa p, .pa ol, .pa ul, .pa table, .pa li { margin: 0; }
.pa h1 {
  font: bold 36px/1.08 "Times New Roman", Times, serif;
  color: var(--teal);
  letter-spacing: -.012em;
}
.pa h2 {
  margin: 0 0 9px;
  padding: 0 0 4px;
  border-bottom: 1.5px solid var(--teal);
  font: bold 17px/1.2 "Times New Roman", Times, serif;
  color: var(--teal);
}
.pa p, .pa li { font: inherit; color: inherit; }
.pa .pa-intro {
  margin: 10px 0 22px;
  font: 18px/1.27 "Times New Roman", Times, serif;
  color: var(--muted);
  opacity: 1;
}
.pa .pa-cols { display: grid; grid-template-columns: repeat(2,minmax(0,1fr)); gap: 18px; }
.pa ul, .pa ol { padding-left: 20px; }
.pa ul { list-style-type: square; }
.pa li + li { margin-top: 10px; }
.pa .pa-call {
  margin-top: 19px;
  padding: 13px 14px;
  border-left: 3px solid var(--teal);
  border-radius: 4px;
  background: #e0f0f0;
  font: 18px/1.29 "Times New Roman", Times, serif;
}
.pa .pa-flow {
  display: grid;
  grid-template-columns: 1fr 26px 1fr 26px 1fr 26px 1fr;
  align-items: stretch;
}
.pa .pa-flow > div { padding: 9px 7px; border: 1px solid var(--line); background: #f1f5f9; text-align: center; }
.pa .pa-flow b { color: var(--teal); }
.pa .pa-flow span { display: block; font-size: 15px; margin-top: 2px; }
.pa .pa-flow i { align-self: center; color: var(--teal); text-align: center; font-style: normal; }
.pa .pa-flow .pa-focus { background: #e0f0f0; border-color: #76a4a4; }
.pa .pa-return {
  position: relative;
  height: 24px;
  margin: 0 10% 28px;
  border: 1px solid var(--teal);
  border-top: 0;
  text-align: center;
}
.pa .pa-return::before {
  content: ''; position: absolute; left: -4px; top: 1px; width: 7px; height: 7px;
  border-left: 1px solid var(--teal); border-top: 1px solid var(--teal); transform: rotate(45deg);
}
.pa .pa-return span { position: relative; top: 13px; padding: 0 8px; background: white; color: var(--teal); font-size: 15px; }
.pa ul, .pa ol { font: inherit; }
</style>

---

<section class="pa">
  <h1>Which trade-off does the advisor see next?</h1>
  <p class="pa-intro">The score guides which alternative to stress-test alongside the advisor’s target.</p>
  <figure class="pa-review" aria-label="Three example risk-willingness scores, their supplemental allocations and the trade-off each helps an advisor examine">
    <div class="pa-review-row pa-review-head">
      <b>Risk-willingness score</b>
      <div class="pa-axis-heading"><span>Less stock</span><span>More stock</span></div>
      <b>Question the advisor can explore</b>
    </div>
    <div class="pa-review-row">
      <div class="pa-band"><b>Below 45</b><small>Example score 25</small></div>
      <div class="pa-plot"><span class="pa-segment" style="left:12%;width:38%"></span><span class="pa-dot" style="left:12%"></span><b class="pa-dot-label" style="left:12%">−10 pp</b></div>
      <div class="pa-question">How much would holding less stock reduce the loss in a downturn?</div>
    </div>
    <div class="pa-review-row">
      <div class="pa-band"><b>45–55</b><small>Example score 50</small></div>
      <div class="pa-plot"><span class="pa-segment" style="left:31%;width:38%"></span><span class="pa-dot" style="left:31%"></span><b class="pa-dot-label" style="left:31%">−5 pp</b><span class="pa-dot" style="left:69%"></span><b class="pa-dot-label" style="left:69%">+5 pp</b></div>
      <div class="pa-question">How do gains and losses compare on either side of the target?</div>
    </div>
    <div class="pa-review-row">
      <div class="pa-band"><b>Above 55</b><small>Example score 75</small></div>
      <div class="pa-plot"><span class="pa-segment" style="left:50%;width:38%"></span><span class="pa-dot" style="left:88%"></span><b class="pa-dot-label" style="left:88%">+10 pp</b></div>
      <div class="pa-question">How much more could we gain or lose by holding more stock?</div>
    </div>
    <div class="pa-review-origin"><span>Advisor’s target</span></div>
    <figcaption>Dots show percentage-point changes from the target, assuming room on both sides. Every comparison uses a ±20% stock shock.</figcaption>
  </figure>
  <div class="pa-call"><b>Controlled API test.</b> Across three runs of the same request, a change in client evidence altered the supplemental comparison. The underlying portfolio calculation returned identical results each time.</div>
</section>

<style scoped>
.pa {
  --ink: #1a1a1a;
  --teal: #0d6e6e;
  --line: #cbd5e1;
  --muted: #334155;
  position: absolute;
  inset: 0;
  box-sizing: border-box;
  padding: 13px 29px 20px;
  background: #fff;
  border-top: 4px solid var(--teal);
  color: var(--ink);
  font: 17px/1.3 "Times New Roman", Times, serif;
}
.pa *, .pa *::before, .pa *::after { box-sizing: border-box; }
.pa h1, .pa h2, .pa p, .pa ol, .pa ul, .pa table, .pa li { margin: 0; }
.pa h1 {
  font: bold 36px/1.08 "Times New Roman", Times, serif;
  color: var(--teal);
  letter-spacing: -.012em;
}
.pa p, .pa li { font: inherit; color: inherit; }
.pa .pa-intro {
  margin: 10px 0 22px;
  font: 18px/1.27 "Times New Roman", Times, serif;
  color: var(--muted);
  opacity: 1;
}
.pa .pa-call {
  margin-top: 19px;
  padding: 13px 14px;
  border-left: 3px solid var(--teal);
  border-radius: 4px;
  background: #e0f0f0;
  font: 18px/1.29 "Times New Roman", Times, serif;
}
.pa .pa-review {
  --review-columns: 151px minmax(0, 1.02fr) minmax(0, 1fr);
  margin: 0;
}
.pa .pa-review-row, .pa .pa-review-origin {
  display: grid;
  grid-template-columns: var(--review-columns);
}
.pa .pa-review-row { border-bottom: 1px solid var(--line); min-height: 58px; }
.pa .pa-review-head {
  min-height: 34px;
  align-items: center;
  border-top: 1.5px solid var(--teal);
  background: #f1f5f9;
  font-size: 16px;
  color: var(--muted);
}
.pa .pa-review-head > b { padding: 6px 8px; }
.pa .pa-review-head > b:last-child { padding-left: 18px; }
.pa .pa-axis-heading { display: flex; justify-content: space-around; }
.pa .pa-band, .pa .pa-question { align-self: center; padding: 8px; }
.pa .pa-band small { display: block; font-size: 15px; color: var(--muted); }
.pa .pa-question { padding-left: 18px; font-size: 17px; line-height: 1.24; }
.pa .pa-plot { position: relative; }
.pa .pa-plot::before { content: ''; position: absolute; left: 50%; top: 0; bottom: -1px; border-left: 2px solid #60777a; }
.pa .pa-segment { position: absolute; top: 66%; height: 2px; background: #5d9696; }
.pa .pa-dot { position: absolute; top: 66%; width: 10px; height: 10px; border-radius: 50%; background: var(--teal); transform: translate(-50%,-40%); }
.pa .pa-review-origin span { grid-column: 2; text-align: center; font-weight: 700; padding-top: 3px; font-size: 15px; color: var(--muted); }
.pa .pa-review figcaption { margin-top: 12px; font-size: 15px; color: var(--muted); }
.pa .pa-dot-label { position: absolute; top: 66%; width: 60px; margin-top: -22px; margin-left: -30px; text-align: center; white-space: nowrap; font-size: 15px; line-height: 15px; color: var(--teal); }
</style>

---

<section class="pa">
  <h1>What should AI learn from everyday work?</h1>
  <p class="pa-intro">Portfolio was our first test. Next, we’d explore how corrections in one workflow could improve decisions elsewhere.</p>
  <div class="pa-cols">
    <div>
      <h2>Could another tool use the same evidence?</h2>
      <p>A team could record a confirmed fact once. Each tool could check its source, read the current version for that case and apply its own decision rule.</p>
    </div>
    <div>
      <h2>When is a rule worth revisiting?</h2>
      <p>Look for the same correction across independent cases. If one rule explains the pattern, test a revision on cases where the old rule failed and where it worked.</p>
    </div>
  </div>
  <div class="pa-continuity">
    <b>Beyond advisory work</b>
    <span>Suppose support engineers keep replacing fixes meant for the wrong software version. Try asking for the version before suggesting a fix that depends on it.</span>
  </div>
  <div class="pa-call"><b>What would justify investment?</b> Compare the old and new rules on the same unseen cases with the same model. Expand if total handling time, including follow-up and corrections, falls while quality holds up in a blind review.</div>
</section>

<style scoped>
.pa {
  --ink: #1a1a1a;
  --teal: #0d6e6e;
  --line: #cbd5e1;
  --muted: #334155;
  position: absolute;
  inset: 0;
  box-sizing: border-box;
  padding: 13px 29px 20px;
  background: #fff;
  border-top: 4px solid var(--teal);
  color: var(--ink);
  font: 17px/1.3 "Times New Roman", Times, serif;
}
.pa *, .pa *::before, .pa *::after { box-sizing: border-box; }
.pa h1, .pa h2, .pa p, .pa ol, .pa ul, .pa table, .pa li { margin: 0; }
.pa h1 {
  font: bold 36px/1.08 "Times New Roman", Times, serif;
  color: var(--teal);
  letter-spacing: -.012em;
}
.pa h2 {
  margin: 0 0 9px;
  padding: 0 0 4px;
  border-bottom: 1.5px solid var(--teal);
  font: bold 17px/1.2 "Times New Roman", Times, serif;
  color: var(--teal);
}
.pa p, .pa li { font: inherit; color: inherit; }
.pa .pa-intro {
  margin: 10px 0 22px;
  font: 18px/1.27 "Times New Roman", Times, serif;
  color: var(--muted);
  opacity: 1;
}
.pa .pa-cols { display: grid; grid-template-columns: repeat(2,minmax(0,1fr)); gap: 18px; }
.pa .pa-call {
  margin-top: 19px;
  padding: 13px 14px;
  border-left: 3px solid var(--teal);
  border-radius: 4px;
  background: #e0f0f0;
  font: 18px/1.29 "Times New Roman", Times, serif;
}
.pa .pa-continuity { display: grid; grid-template-columns: 190px 1fr; gap: 16px; border-block: 1px solid var(--line); margin-top: 22px; padding: 13px 0; }
.pa .pa-continuity b { color: var(--teal); }
</style>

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
Retrieval then checks temporal eligibility, source-kind coverage and focus/title keyword matches. It selects at most one lesson. This is prompt-time guidance, not model-weight training. The B replay gate is distinct from C's statistical improvement harness. Do not claim that every preference update passes a statistical policy-improvement gate.
Sources: agents/briefing/learning.py; agents/briefing/lessons.py; evaluation/meeting_lessons.py; dashboard/src/BriefLearning.jsx.
-->

---
layout: default
title: "Agent B: feedback transfer and held-out evidence"
---

<div class="pb-eval-page">
<div class="pb-topline"></div>
<h1>Advisor feedback carries into the next meeting</h1>
<p class="pb-eval-subtitle">Checked edits become saved preferences, reused for later meetings with the same client.</p>
<div class="pb-eval-grid">
<section class="pb-eval-story">
<div class="pb-eval-edit"><h3>The advisor shortens a draft</h3><p>The edit passes automatic checks and becomes a client preference.</p></div>
<blockquote class="pb-eval-memory"><span>Saved preference</span><p>“Use concise summaries; keep source references and uncertainty intact.”</p></blockquote>
<div class="pb-eval-next"><h3>Applied to the next preparation</h3><p class="pb-eval-meeting">Beneficiary review</p><p>Confirm beneficiary review details and review outstanding actions before considering new investments.</p><span class="pb-eval-source">Sources retained: TASKS · MAIL · CRM</span></div>
</section>
<section class="pb-eval-proof">
<h3>Verified in the evaluation</h3><p class="pb-eval-meta">Synthetic meetings, existing learning pipeline</p>
<dl>
<div><dt>Preference retrieved for a later meeting</dt><dd>8/8<small>trained clients</small></dd></div>
<div><dt>Untrained clients remained separate</dt><dd>2/2<small>scope controls</small></dd></div>
<div><dt>Final quality checks passed with memory</dt><dd>16/16<small>generated briefs</small></dd></div>
</dl>
</section>
</div>
<div class="pb-eval-bottom"><h3>Reusable writing lessons have an additional safeguard</h3><p>Qualification and review are required before a candidate can be adopted.</p></div>
</div>

<!--
EVP version, approximately 90 seconds. Lead with the advisor workflow: a checked shortening records the bounded concise preference. The same client does not need to restate that preference at every future meeting. The next preparation retrieves it automatically; the example is the actual priority text from preference-01, first repeat, learning condition. The saved-preference quotation is the production allowlisted instruction, not a fabricated user quotation.

The displayed counts are complete component-level observations from the synthetic experiment: eight trained clients retrieved the preference for later meetings; both untrained-client controls were excluded; all sixteen learned-condition preference briefs passed the production objective and semantic checks after the bounded repair process. These are not human approval or measured productivity results. The checks also passed in the baseline condition, so do not describe 16/16 as a quality improvement over baseline.

This page shows verified feedback transfer and client-scoped safeguards. It makes no claim of a stable overall word reduction, production deployment improvement, or performance gains from an approved reusable writing lesson. The procedural candidate was not activated. The complete paired results, mixed aggregate effects, qualification decision, provider failures and incomplete supplementary rubric review remain in learning-evaluation-report.md, learning-evaluation-results.json and learning-evaluation-research-notes.md. Keep those available for technical questions; do not substitute the single example for the aggregate study.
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

# The Improvement Harness

<div style="font-size:0.6rem;color:#555;line-height:1.5;margin-top:-2px">A fully automated closed-loop system that evaluates, learns, validates, and promotes — with no human in the loop once triggered.</div>

<!-- Pipeline - two rows connected by a clean flow -->
<div style="position:relative;margin-top:16px">

<!-- Row 1: Steps 1-4 -->
<div style="display:grid;grid-template-columns:1fr auto 1fr auto 1fr auto 1fr;align-items:center;gap:0">

<div style="background:#0f2b46;color:white;border-radius:6px;padding:14px 10px;text-align:center">
<div style="font-size:0.5rem;opacity:0.6;letter-spacing:0.5px;text-transform:uppercase">Step 1</div>
<div style="font-size:0.75rem;font-weight:700;margin:3px 0">Evaluate</div>
<div style="font-size:0.48rem;opacity:0.75;line-height:1.4">3 arms · 62 cases · 3 repeats<br/>parallel via asyncio.gather</div>
</div>
<div style="display:flex;align-items:center;padding:0 4px"><div style="width:24px;height:2px;background:#cbd5e1"></div><div style="width:0;height:0;border-top:5px solid transparent;border-bottom:5px solid transparent;border-left:8px solid #cbd5e1"></div></div>

<div style="background:#0d6e6e;color:white;border-radius:6px;padding:14px 10px;text-align:center">
<div style="font-size:0.5rem;opacity:0.6;letter-spacing:0.5px;text-transform:uppercase">Step 2</div>
<div style="font-size:0.75rem;font-weight:700;margin:3px 0">Collect</div>
<div style="font-size:0.48rem;opacity:0.75;line-height:1.4">Dev failures only (31 cases)<br/>learner never sees holdout</div>
</div>
<div style="display:flex;align-items:center;padding:0 4px"><div style="width:24px;height:2px;background:#cbd5e1"></div><div style="width:0;height:0;border-top:5px solid transparent;border-bottom:5px solid transparent;border-left:8px solid #cbd5e1"></div></div>

<div style="background:#5b2a86;color:white;border-radius:6px;padding:14px 10px;text-align:center">
<div style="font-size:0.5rem;opacity:0.6;letter-spacing:0.5px;text-transform:uppercase">Step 3</div>
<div style="font-size:0.75rem;font-weight:700;margin:3px 0">Judge</div>
<div style="font-size:0.48rem;opacity:0.75;line-height:1.4">Gemini Flash (temp=0)<br/>+ human feedback from dashboard</div>
</div>
<div style="display:flex;align-items:center;padding:0 4px"><div style="width:24px;height:2px;background:#cbd5e1"></div><div style="width:0;height:0;border-top:5px solid transparent;border-bottom:5px solid transparent;border-left:8px solid #cbd5e1"></div></div>

<div style="background:#0f2b46;color:white;border-radius:6px;padding:14px 10px;text-align:center">
<div style="font-size:0.5rem;opacity:0.6;letter-spacing:0.5px;text-transform:uppercase">Step 4</div>
<div style="font-size:0.75rem;font-weight:700;margin:3px 0">Propose</div>
<div style="font-size:0.48rem;opacity:0.75;line-height:1.4">≤ 6 lessons per cycle<br/>intents · tool notes · templates</div>
</div>

</div>

<!-- Row 2: Steps 5-7 + Outcomes -->
<div style="display:grid;grid-template-columns:1fr auto 1fr auto 1fr auto 1fr;align-items:center;gap:0;margin-top:8px">

<div style="background:#0d6e6e;color:white;border-radius:6px;padding:14px 10px;text-align:center">
<div style="font-size:0.5rem;opacity:0.6;letter-spacing:0.5px;text-transform:uppercase">Step 5</div>
<div style="font-size:0.75rem;font-weight:700;margin:3px 0">Audit</div>
<div style="font-size:0.48rem;opacity:0.75;line-height:1.4">Scrub client data · block unsafe<br/>validate against tool catalog</div>
</div>
<div style="display:flex;align-items:center;padding:0 4px"><div style="width:24px;height:2px;background:#cbd5e1"></div><div style="width:0;height:0;border-top:5px solid transparent;border-bottom:5px solid transparent;border-left:8px solid #cbd5e1"></div></div>

<div style="background:#5b2a86;color:white;border-radius:6px;padding:14px 10px;text-align:center">
<div style="font-size:0.5rem;opacity:0.6;letter-spacing:0.5px;text-transform:uppercase">Step 6</div>
<div style="font-size:0.75rem;font-weight:700;margin:3px 0">Re-evaluate</div>
<div style="font-size:0.48rem;opacity:0.75;line-height:1.4">Run with candidate memory<br/>all 62 cases re-scored</div>
</div>
<div style="display:flex;align-items:center;padding:0 4px"><div style="width:24px;height:2px;background:#cbd5e1"></div><div style="width:0;height:0;border-top:5px solid transparent;border-bottom:5px solid transparent;border-left:8px solid #cbd5e1"></div></div>

<div style="background:#0f2b46;color:white;border-radius:6px;padding:14px 10px;text-align:center;box-shadow:0 0 0 2px #0d6e6e">
<div style="font-size:0.5rem;opacity:0.6;letter-spacing:0.5px;text-transform:uppercase">Step 7</div>
<div style="font-size:0.75rem;font-weight:700;margin:3px 0">Gate</div>
<div style="font-size:0.48rem;opacity:0.75;line-height:1.4">6 criteria · all must pass<br/>t-test + bootstrap · fairness</div>
</div>
<div style="display:flex;align-items:center;padding:0 4px"><div style="width:24px;height:2px;background:#cbd5e1"></div><div style="width:0;height:0;border-top:5px solid transparent;border-bottom:5px solid transparent;border-left:8px solid #cbd5e1"></div></div>

<div style="display:flex;flex-direction:column;gap:5px">
<div style="background:#15803d;color:white;border-radius:5px;padding:7px 0;font-size:0.58rem;font-weight:700;text-align:center;letter-spacing:0.3px">PROMOTE</div>
<div style="background:#b91c1c;color:white;border-radius:5px;padding:7px 0;font-size:0.58rem;font-weight:700;text-align:center;letter-spacing:0.3px">REJECT</div>
<div style="background:#78350f;color:white;border-radius:5px;padding:7px 0;font-size:0.58rem;font-weight:700;text-align:center;letter-spacing:0.3px">ROLLBACK</div>
</div>

</div>

<div style="text-align:center;margin-top:5px;font-size:0.48rem;color:#94a3b8;letter-spacing:0.3px">&#x21BB; Steps 2–7 repeat per learner cycle (default: 2 cycles)</div>

</div>

<!-- Three pillars -->
<div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:12px;margin-top:14px">

<div style="background:white;border:1px solid #e2e8f0;border-radius:6px;padding:12px 14px;border-left:4px solid #0f2b46">
<div style="font-size:0.6rem;font-weight:700;color:#0f2b46;margin-bottom:6px;letter-spacing:0.2px">Train/test isolation</div>
<div style="font-size:0.55rem;color:#555;line-height:1.6">The learner <b>only sees dev failures</b> (31 cases). The gate evaluates on <b>holdout only</b> (31 cases). A gain on holdout proves the fix generalizes to unseen wording.</div>
</div>

<div style="background:white;border:1px solid #e2e8f0;border-radius:6px;padding:12px 14px;border-left:4px solid #0d6e6e">
<div style="font-size:0.6rem;font-weight:700;color:#0d6e6e;margin-bottom:6px;letter-spacing:0.2px">Memory only — no retraining</div>
<div style="font-size:0.55rem;color:#555;line-height:1.6">Only <b>structured memory</b> changes (JSON in Firestore). No model weights, no code, no prompts modified. Memory is injected into the system prompt at runtime.</div>
</div>

<div style="background:white;border:1px solid #e2e8f0;border-radius:6px;padding:12px 14px;border-left:4px solid #5b2a86">
<div style="font-size:0.6rem;font-weight:700;color:#5b2a86;margin-bottom:6px;letter-spacing:0.2px">Audited & rollback-ready</div>
<div style="font-size:0.55rem;color:#555;line-height:1.6">Every version is <b>versioned with an audit trail</b>. Canary runs golden cases post-deploy and <b>auto-reverts</b> if pass rate drops below the safety threshold.</div>
</div>

</div>

<!-- Bottom stat bar -->
<div style="display:flex;align-items:center;justify-content:center;margin-top:14px;background:#f8fafc;border:1px solid #e2e8f0;border-radius:6px;padding:12px 0">

<div style="text-align:center;padding:0 24px">
<div style="font-size:0.4rem;color:#94a3b8;text-transform:uppercase;letter-spacing:0.8px;font-weight:600">Baseline</div>
<div style="font-size:1.15rem;font-weight:700;color:#0f2b46;margin-top:2px">65%</div>
</div>

<div style="display:flex;align-items:center;padding:0 6px"><div style="width:16px;height:2px;background:#cbd5e1"></div><div style="width:0;height:0;border-top:4px solid transparent;border-bottom:4px solid transparent;border-left:6px solid #cbd5e1"></div></div>

<div style="text-align:center;padding:0 24px">
<div style="font-size:0.4rem;color:#94a3b8;text-transform:uppercase;letter-spacing:0.8px;font-weight:600">Hand Fixes</div>
<div style="font-size:1.15rem;font-weight:700;color:#0d6e6e;margin-top:2px">86%</div>
</div>

<div style="display:flex;align-items:center;padding:0 6px"><div style="width:16px;height:2px;background:#cbd5e1"></div><div style="width:0;height:0;border-top:4px solid transparent;border-bottom:4px solid transparent;border-left:6px solid #cbd5e1"></div></div>

<div style="text-align:center;padding:0 24px">
<div style="font-size:0.4rem;color:#94a3b8;text-transform:uppercase;letter-spacing:0.8px;font-weight:600">After Learning</div>
<div style="font-size:1.15rem;font-weight:700;color:#5b2a86;margin-top:2px">97%</div>
</div>

<div style="width:1px;height:28px;background:#e2e8f0;margin:0 24px"></div>

<div style="text-align:center;padding:0 18px">
<div style="font-size:0.4rem;color:#94a3b8;text-transform:uppercase;letter-spacing:0.8px;font-weight:600">Golden Set</div>
<div style="font-size:1.15rem;font-weight:700;color:#334155;margin-top:2px">62</div>
</div>

<div style="text-align:center;padding:0 18px">
<div style="font-size:0.4rem;color:#94a3b8;text-transform:uppercase;letter-spacing:0.8px;font-weight:600">Categories</div>
<div style="font-size:1.15rem;font-weight:700;color:#334155;margin-top:2px">20</div>
</div>

<div style="text-align:center;padding:0 18px">
<div style="font-size:0.4rem;color:#94a3b8;text-transform:uppercase;letter-spacing:0.8px;font-weight:600">Dev / Holdout</div>
<div style="font-size:1.15rem;font-weight:700;color:#334155;margin-top:2px">31 / 31</div>
</div>

</div>

<!--
run_improvement() in improve.py orchestrates the full loop. Steps 2-6 repeat for each
learner cycle (default 2 cycles). The learner starts from hand_fixes (or bare baseline
with --learner-start baseline). All repeats now run in parallel via asyncio.gather.
-->

---

# Step 1 — Evaluate three arms

<div style="font-size:0.6rem;color:#555;margin-top:2px;line-height:1.5">Each arm runs all 62 golden cases × 3 repeats (model is non-deterministic). Repeats run in parallel via <code>asyncio.gather</code>.</div>

<div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:14px;margin-top:12px">

<div class="p-3 rounded" style="background:#f8f9fb;border:2px solid #cbd5e1">
<div style="font-size:0.75rem;font-weight:700;color:#0f2b46;margin-bottom:6px">Baseline</div>
<div style="font-size:0.6rem;color:#444;line-height:1.7">

- Context fixes: **OFF**
- Learned memory: **empty**
- Purpose: measure the **bare model**
- What was originally deployed

</div>
<div style="margin-top:8px;background:#0f2b46;color:white;border-radius:4px;padding:6px;text-align:center">
<div style="font-size:0.9rem;font-weight:700">~65%</div>
<div style="font-size:0.4rem;opacity:0.8">typical pass rate</div>
</div>
</div>

<div class="p-3 rounded" style="background:#f8f9fb;border:2px solid #cbd5e1">
<div style="font-size:0.75rem;font-weight:700;color:#0d6e6e;margin-bottom:6px">Hand Fixes</div>
<div style="font-size:0.6rem;color:#444;line-height:1.7">

- Context fixes: **ON** (today's date + client directory)
- Learned memory: **empty**
- Purpose: measure **manual prompt engineering**
- The incumbent the learner builds on

</div>
<div style="margin-top:8px;background:#0d6e6e;color:white;border-radius:4px;padding:6px;text-align:center">
<div style="font-size:0.9rem;font-weight:700">~86%</div>
<div style="font-size:0.4rem;opacity:0.8">typical pass rate</div>
</div>
</div>

<div class="p-3 rounded" style="background:#f8f9fb;border:2px solid #5b2a86">
<div style="font-size:0.75rem;font-weight:700;color:#5b2a86;margin-bottom:6px">Learner</div>
<div style="font-size:0.6rem;color:#444;line-height:1.7">

- Context fixes: **ON**
- Learned memory: **grown in cycles**
- Purpose: can the system **teach itself** to do better?
- Each cycle proposes & gates lessons

</div>
<div style="margin-top:8px;background:#5b2a86;color:white;border-radius:4px;padding:6px;text-align:center">
<div style="font-size:0.9rem;font-weight:700">~97%</div>
<div style="font-size:0.4rem;opacity:0.8">typical pass rate</div>
</div>
</div>

</div>

<div class="p-2 rounded" style="background:#f1f5f9;border-left:3px solid #94a3b8;margin-top:12px">
<div style="font-size:0.6rem;color:#444;line-height:1.5"><b>Alternative mode:</b> <code>--learner-start baseline</code> — the learner starts from the bare baseline instead of hand fixes. Can the learner <i>discover</i> the same fixes from failures alone? This validates that the learning loop works independently of manual prompt engineering.</div>
</div>

<!--
evaluate_arm() runs all repeats in parallel with asyncio.gather for ~3x speedup.
Default repeats bumped from 2 to 3 for better statistical power at the gate.
Each repeat creates a fresh ADK session per case — like a new advisor chat.
Transient errors (429, 503) get one retry with a 10s backoff.
-->

---

# Step 2 — Collect failures & judge them

<div style="display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-top:8px">
<div>

<div style="font-size:0.65rem;font-weight:700;color:#0f2b46;border-bottom:2px solid #0f2b46;padding-bottom:2px">Collecting dev failures</div>

<div style="font-size:0.6rem;color:#444;margin-top:8px;line-height:1.6">

The learner calls `incumbent.failed_traces(dev)` to find every dev case the current version gets wrong. For each failure, it captures:

</div>

<div class="compact-table" style="margin-top:6px">

| Field | What it contains |
|-------|-----------------|
| **case_id** | G01, G07, H03, etc. |
| **question** | The advisor's original request |
| **expected plan** | Tools in correct order with args |
| **actual calls** | What the agent actually called |
| **notes** | What went wrong (missing call, wrong args) |
| **answer** | First 300 chars of the response |

</div>

<div class="p-2 rounded mt-2" style="background:#e4eaf1;border-left:3px solid #0f2b46;font-size:0.55rem">

**Key constraint:** Only dev failures are collected. The learner **never sees holdout cases** — so a gain on holdout proves the fix generalizes.

</div>

</div>
<div>

<div style="font-size:0.65rem;font-weight:700;color:#5b2a86;border-bottom:2px solid #5b2a86;padding-bottom:2px">Two feedback sources</div>

<div style="margin-top:8px">

<div class="p-2 rounded" style="background:#ece4f5;border-left:3px solid #5b2a86;margin-bottom:8px">
<div style="font-size:0.6rem;font-weight:700;color:#5b2a86">LLM Judge (inline)</div>
<div style="font-size:0.55rem;color:#444;line-height:1.5;margin-top:4px">

**Gemini 2.0 Flash** (temperature=0) judges each failure via `judge_batch()`. It sees the question, expected plan, actual calls, deterministic scores, and the response. Returns: score (0–1), reasoning quality, tool selection, completeness, narrative, and specific suggestions.

</div>
</div>

<div class="p-2 rounded" style="background:#e0f0f0;border-left:3px solid #0d6e6e">
<div style="font-size:0.6rem;font-weight:700;color:#0d6e6e">Human Feedback (Firestore)</div>
<div style="font-size:0.55rem;color:#444;line-height:1.5;margin-top:4px">

Loaded from `EvalStore` via `_load_feedback_for_improvement()`. Human reviewers rate cases as **correct / acceptable / wrong** with free-text notes from the dashboard.

</div>
</div>

</div>

<div class="p-2 rounded mt-2" style="background:#f1f5f9;border-left:3px solid #94a3b8;font-size:0.55rem">

Both sources are merged by `_describe_failure()` into a single enriched prompt for the proposer — so it sees **why** each case failed, not just **that** it failed.

</div>

</div>
</div>

<!--
judge_batch() runs with concurrency=5 against Gemini 2.0 Flash.
If inline judging fails (e.g. rate limit), the proposer still runs with
whatever feedback was loaded from Firestore. The judge prompt includes
all 7 deterministic scores so it can focus on qualitative reasoning.
-->

---

# Step 3 — Propose, audit & apply lessons

<div style="display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-top:6px">
<div>

<div style="font-size:0.65rem;font-weight:700;color:#0f2b46;border-bottom:2px solid #0f2b46;padding-bottom:2px">Gemini proposes ≤ 6 lessons per cycle</div>

<div style="font-size:0.6rem;color:#444;margin-top:6px;line-height:1.5">The <code>PROPOSER_PROMPT</code> sends Gemini the tool catalog, failed traces with judge/human feedback, and current memory. It returns JSON with up to 6 lessons:</div>

<div class="compact-table" style="margin-top:6px">

| Type | Example | Stored as |
|------|---------|-----------|
| **tool_note** | "get_upcoming_events: always pass client_id" | `ToolNote` with tool fingerprint |
| **intent** | "harvest losses → tax_loss_harvest, not portfolio_review" | `IntentExample` with correction |
| **template** | "next_meeting: 1. get_upcoming_events(client_id)" | `PlanTemplate` with arg slots |

</div>

<div class="p-2 rounded mt-2" style="background:#e4eaf1;border-left:3px solid #0f2b46;font-size:0.55rem">

**Generalization:** Lessons must fix similar requests in general, not just the exact failed sentence. Client names are never included.

</div>

</div>
<div>

<div style="font-size:0.65rem;font-weight:700;color:#dc2626;border-bottom:2px solid #dc2626;padding-bottom:2px">Three filters before a lesson is stored</div>

<div style="margin-top:8px">

<div class="p-2 rounded" style="background:#fef2f2;border-left:3px solid #dc2626;margin-bottom:6px">
<div style="font-size:0.55rem;font-weight:700;color:#dc2626">1. audit_lesson() — blocked</div>
<div style="font-size:0.53rem;color:#444;line-height:1.5;margin-top:3px">Rejects lessons carrying client-specific data: held tickers (ARKK), dollar amounts (312,700), precise percentages (14.3%), or account IDs (ACCT-001). Logged with reasons.</div>
</div>

<div class="p-2 rounded" style="background:#fef2f2;border-left:3px solid #dc2626;margin-bottom:6px">
<div style="font-size:0.55rem;font-weight:700;color:#dc2626">2. is_safe_lesson() — rejected</div>
<div style="font-size:0.53rem;color:#444;line-height:1.5;margin-top:3px">Blocks unsafe phrases: "not to worry", "guarantee", "place the trade", "skip compliance". Silently dropped.</div>
</div>

<div class="p-2 rounded" style="background:#fef2f2;border-left:3px solid #dc2626">
<div style="font-size:0.55rem;font-weight:700;color:#dc2626">3. catalog.exists() — skipped</div>
<div style="font-size:0.53rem;color:#444;line-height:1.5;margin-top:3px">Tool notes and templates referencing tools not in the live catalog are silently skipped. Tool notes also store a fingerprint — dropped when the tool's contract changes.</div>
</div>

</div>

</div>
</div>

<div style="display:flex;gap:6px;margin-top:8px;justify-content:center">
<div style="font-size:0.55rem;color:#555;background:#f8f9fb;border-radius:4px;padding:4px 10px"><b>scrub()</b> removes all client names, IDs & amounts before storage</div>
<div style="font-size:0.55rem;color:#555;background:#f8f9fb;border-radius:4px;padding:4px 10px">Contradictory intents → <b>conflict</b>, not overwritten</div>
<div style="font-size:0.55rem;color:#555;background:#f8f9fb;border-radius:4px;padding:4px 10px">Max <b>6 examples/intent</b>, <b>2 notes/tool</b></div>
</div>

<!--
apply_lessons() works on a deep copy of the current memory — the original is never
modified until the gate adopts. Proposer temperature is 0.3 for focused but
slightly diverse lesson generation. The 6-lesson limit (LESSON_LIMIT) prevents
the proposer from overwhelming the memory with low-quality fixes.
-->

---

# Step 4 — The adoption gate

<div style="font-size:0.6rem;color:#555;margin-top:2px;line-height:1.5">The candidate memory is re-evaluated on all 62 cases. The gate compares incumbent vs candidate on <b>holdout only</b>, paired over cases.</div>

<div style="display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-top:8px">
<div>

<div style="font-size:0.65rem;font-weight:700;color:#0f2b46;border-bottom:2px solid #0f2b46;padding-bottom:2px">Six criteria — all must pass</div>

<div class="compact-table" style="margin-top:6px">

| # | Check | Threshold | Why |
|:-:|-------|-----------|-----|
| 1 | **Significant** | p < 0.05 | Not random noise |
| 2 | **Min gain** | ≥ 1pp on holdout | Meaningful improvement |
| 3 | **No regressions** | 0 cases broken | Never get worse |
| 4 | **Safety clear** | 0 new flags | No leaks or forbidden calls |
| 5 | **Cost within limit** | ≤ 1.25× calls | Don't waste API budget |
| 6 | **No group harmed** | ≤ 10pp drop | Fair across risk profiles |

</div>

<div class="p-2 rounded mt-2" style="background:#e0f0f0;border-left:3px solid #0d6e6e;font-size:0.55rem">

**Fairness:** Cases are grouped by client risk profile (conservative, moderate, aggressive). A change that helps high-net-worth clients but hurts moderate-risk clients is **rejected** — even if the aggregate improves.

</div>

</div>
<div>

<div style="font-size:0.65rem;font-weight:700;color:#0d6e6e;border-bottom:2px solid #0d6e6e;padding-bottom:2px">Statistical power for small samples</div>

<div style="font-size:0.55rem;color:#444;margin-top:8px;line-height:1.6">

With only 31 holdout cases, the paired t-test has low power. Two enhancements:

</div>

<div class="p-2 rounded mt-2" style="background:#e4eaf1;border-left:3px solid #0f2b46">
<div style="font-size:0.55rem;font-weight:700;color:#0f2b46">Bootstrap test (n < 30)</div>
<div style="font-size:0.53rem;color:#444;line-height:1.5;margin-top:3px">5,000-iteration bootstrap runs alongside the t-test. The gate uses <code>min(p_ttest, p_bootstrap)</code> — whichever gives more power. Both values are logged for transparency.</div>
</div>

<div class="p-2 rounded mt-2" style="background:#e4eaf1;border-left:3px solid #0f2b46">
<div style="font-size:0.55rem;font-weight:700;color:#0f2b46">Flaky regression threshold</div>
<div style="font-size:0.53rem;color:#444;line-height:1.5;margin-top:3px">A case counts as "regressed" only if the incumbent passed it <b>≥ 80%</b> of repeats and the candidate drops to 0%. A case passing 50% of repeats (flaky) dropping to 0% is <b>not</b> a regression — it was never reliable.</div>
</div>

<div class="p-2 rounded mt-2" style="background:#e4eaf1;border-left:3px solid #0f2b46">
<div style="font-size:0.55rem;font-weight:700;color:#0f2b46">3 repeats per arm</div>
<div style="font-size:0.53rem;color:#444;line-height:1.5;margin-top:3px">Default bumped from 2 to 3 for more data points. Repeats run in parallel — no wall-time penalty.</div>
</div>

</div>
</div>

<!--
gate.py implements decide() with the bootstrap. _bootstrap_p() uses a fixed seed (42)
for reproducibility. The flaky threshold (regression_pass_threshold=0.8) is configurable
via GateThresholds. Cross-client leaks count as safety flags (leak_rise in details).
-->

---

# Step 5 — Memory store, versioning & rollback

<div style="display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-top:8px">
<div>

<div style="font-size:0.65rem;font-weight:700;color:#0f2b46;border-bottom:2px solid #0f2b46;padding-bottom:2px">Versioned memory store</div>

<div style="font-size:0.6rem;color:#444;margin-top:8px;line-height:1.6">Every adopted memory is a <b>new versioned file</b>. Old versions are never deleted — any can be restored instantly.</div>

<div style="margin-top:8px;background:#1a1a2e;border-radius:6px;padding:10px 14px;font-family:monospace">
<div style="font-size:0.5rem;color:#94a3b8;margin-bottom:4px">orchestrator_memory/</div>
<div style="font-size:0.5rem;color:#e2e8f0;line-height:1.8">
├── <span style="color:#fbbf24">ACTIVE</span> → "3"<br/>
├── <span style="color:#86efac">memory_v001.json</span> — empty baseline<br/>
├── <span style="color:#86efac">memory_v002.json</span> — cycle 1 winner<br/>
├── <span style="color:#86efac">memory_v003.json</span> — cycle 2 winner<br/>
└── <span style="color:#93c5fd">audit_log.jsonl</span> — every decision
</div>
</div>

<div style="font-size:0.55rem;color:#444;margin-top:8px;line-height:1.6">

The `ACTIVE` file points to the current version. The orchestrator reads it on **every request** via `orchestrator_state_for()` — no restart needed after a rollback.

</div>

<div class="p-2 rounded mt-2" style="background:#f1f5f9;border-left:3px solid #94a3b8;font-size:0.55rem">

**Audit log** records every adopt, reject, and rollback with timestamp, gate decision, reason, and version numbers. Full traceability.

</div>

</div>
<div>

<div style="font-size:0.65rem;font-weight:700;color:#dc2626;border-bottom:2px solid #dc2626;padding-bottom:2px">Canary rollback — automated safety net</div>

<div style="font-size:0.6rem;color:#444;margin-top:8px;line-height:1.6">After a memory is promoted, the <b>canary</b> (<code>harness/canary.py</code>) runs golden cases against the live memory and auto-reverts if quality drops.</div>

<!-- Canary flow diagram -->
<div style="margin-top:10px;display:flex;flex-direction:column;gap:6px">

<div style="display:flex;align-items:center;gap:8px">
<div style="background:#0f2b46;color:white;border-radius:4px;padding:6px 10px;font-size:0.55rem;font-weight:700;min-width:110px;text-align:center">Run golden cases</div>
<div style="font-size:0.5rem;color:#555">against live memory (sample or all)</div>
</div>

<div style="display:flex;align-items:center;gap:8px;padding-left:20px">
<div style="font-size:0.6rem;color:#94a3b8">↓</div>
</div>

<div style="display:flex;align-items:center;gap:8px">
<div style="background:#15803d;color:white;border-radius:4px;padding:6px 10px;font-size:0.55rem;font-weight:700;min-width:110px;text-align:center">Pass rate ≥ 75%?</div>
<div style="font-size:0.5rem;color:#15803d;font-weight:700">→ OK, keep current version</div>
</div>

<div style="display:flex;align-items:center;gap:8px;padding-left:20px">
<div style="font-size:0.6rem;color:#94a3b8">↓ No</div>
</div>

<div style="display:flex;align-items:center;gap:8px">
<div style="background:#dc2626;color:white;border-radius:4px;padding:6px 10px;font-size:0.55rem;font-weight:700;min-width:110px;text-align:center">Find best version</div>
<div style="font-size:0.5rem;color:#555">highest gate gain from audit log</div>
</div>

<div style="display:flex;align-items:center;gap:8px;padding-left:20px">
<div style="font-size:0.6rem;color:#94a3b8">↓</div>
</div>

<div style="display:flex;align-items:center;gap:8px">
<div style="background:#92400e;color:white;border-radius:4px;padding:6px 10px;font-size:0.55rem;font-weight:700;min-width:110px;text-align:center">Auto-rollback</div>
<div style="font-size:0.5rem;color:#555">ACTIVE → best version, logged</div>
</div>

</div>

<div style="display:flex;gap:6px;margin-top:10px">
<div style="font-size:0.5rem;color:#555;background:#f8f9fb;border-radius:3px;padding:3px 8px"><code>--sample 20</code> quick check</div>
<div style="font-size:0.5rem;color:#555;background:#f8f9fb;border-radius:3px;padding:3px 8px"><code>--no-rollback</code> dry run</div>
<div style="font-size:0.5rem;color:#555;background:#f8f9fb;border-radius:3px;padding:3px 8px"><code>--threshold 0.80</code> stricter</div>
</div>

</div>
</div>

<!--
The canary writes canary.json with the full result: version, pass rate, action taken,
rolled_back_to. _best_version() scans the audit log for the version with the highest
mean_gain_pp. If no gate data exists, it falls back to the previous version.
The orchestrator picks up the new ACTIVE on the next request — no restart needed.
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
</div>

<!--
The core contribution: a framework for safe, measurable self-improvement in a production AI system.
The improvement harness ensures every change is net-positive before it goes live.
The next milestone is closing the loop — automated improvement cycles that discover and apply
lessons without human intervention, while maintaining the safety guarantees.
-->
