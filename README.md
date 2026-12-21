# Self-Improving AI — Wealth Management Copilot

A self-improving AI copilot for wealth management advisors, built with [Google ADK](https://google.github.io/adk-docs/) and Gemini. The system learns from execution errors and advisor feedback to improve planning, tool use, and task performance over time. Deployed on GCP Cloud Run with tracing via Cloud Trace.

## Quick Start

### Prerequisites

- Python 3.11+
- Node.js 20 (matches the Docker build)
- GCP project with Vertex AI and Firestore enabled
- [Application Default Credentials](https://cloud.google.com/docs/authentication/provide-credentials-adc) configured (`gcloud auth application-default login`)

### Setup

```bash
git clone https://github.com/bhuvighosh3/self-improving-ai.git
cd self-improving-ai
pip install -e .
```

Create a `.env` file in the project root:

```
GOOGLE_GENAI_USE_VERTEXAI=TRUE
GOOGLE_CLOUD_PROJECT=self-improving-ai-513915
GOOGLE_CLOUD_LOCATION=global
SIA_GOOGLE_CLOUD_PROJECT=self-improving-ai-513915
SIA_WORKSPACE_STORE=firestore
SIA_OTEL_EXPORTER=gcp
SIA_PORTFOLIO_LEARNER_FACTORY=self_improving_ai.agents.portfolio.preference_learning.adapter:create_adapter
SIA_PORTFOLIO_DEMO_SEED=1
```

### Run the Dashboard (Local)

```bash
# Terminal 1 — Backend
uvicorn self_improving_ai.dashboard.app:app --env-file .env --port 8000

# Terminal 2 — Frontend
cd dashboard
npm ci
npx vite --port 5173
```

Open [http://localhost:5173](http://localhost:5173) in your browser.

The built-in Portfolio learner starts automatically. The example above and the Docker image
also enable synthetic rehearsal data. On a fresh store, Garcia Family has seven operations,
Thompson Trust has three and the other households start at 50. Set `SIA_PORTFOLIO_DEMO_SEED=0`
before starting with a fresh directory for an empty rehearsal. Existing histories and manual
adjustments are preserved. [Portfolio demo guide](docs/portfolio-demo-guide.md)

Before a team demo, with the same Firestore project and credentials as the dashboard,
run `python scripts/validate_portfolio_data.py`. Check for all 13 households and 18
symbols. A local emulator with only the five original households cannot verify the others.
Firestore access is required for household data. Live market requests also require
`TWELVE_DATA_API_KEY`. Prepared notes and calculations need no model key.

### Run Tests

```bash
cd dashboard
npx playwright install

# All 10 copilot questions (Q1-Q10)
npx playwright test tests/copilot-10q.spec.js

# Q8 meeting brief with 5 different phrasings
npx playwright test tests/copilot-q8-variants.spec.js

# All tests
npx playwright test
```

## Deployment

The app is deployed on **GCP Cloud Run** (service `self-improving-ai-git`, region `europe-west1`) in the GCP project `self-improving-ai-513000`, with Firestore selected separately by the service environment. Every push to `main` deploys it through GitHub Actions ([deploy.yml](.github/workflows/deploy.yml)), which builds from source with the multi-stage Dockerfile (Node frontend + Python backend) and signs in to GCP with Workload Identity Federation, so no keys are stored. The service sets `GOOGLE_CLOUD_PROJECT` and `SIA_GOOGLE_CLOUD_PROJECT`, which override the Dockerfile defaults, and reads the Twelve Data key from Secret Manager. To redeploy by hand:

```bash
gcloud run deploy self-improving-ai-git --source . --project self-improving-ai-513000 --region europe-west1
```

Portfolio uses the Cloud Run service identity for Gemini questions and preference
extraction. [Portfolio deployment and verification](docs/usage.md#team-deployment)

**Live URLs:**
- **Bhuvi:** [self-improving-ai-git-470264573612.europe-west1.run.app](https://self-improving-ai-git-470264573612.europe-west1.run.app) (project `self-improving-ai-513915`)
- **Rishika:** [self-improving-ai-git-89539631284.europe-west1.run.app](https://self-improving-ai-git-89539631284.europe-west1.run.app) (project `self-improving-ai-513000`)

**Observability:** All copilot requests are traced via **GCP Cloud Trace**. Each trace captures the full request lifecycle — query text, tool calls with arguments and results, completion checker verdicts, loop count, timing, and the final response. View traces at [Cloud Trace Explorer](https://console.cloud.google.com/traces/list?project=self-improving-ai-513915).

## Architecture

### Overall System Architecture

![Copilot architecture: the React app calls the FastAPI backend on Cloud Run; the Request Orchestrator loads its learned memory, answers simple lookups with five workspace tools (calendar, email and CRM from Firestore, holdings from Firestore) and delegates to the Portfolio and Briefing sub-agents, which use Twelve Data; the Briefing agent saves full briefs to DraftStore; a completion checker sends gaps back for up to two loops; requests are traced to Cloud Trace and all agents run on Gemini via Vertex AI](docs/architecture.svg)

### Agent Architecture

Three agents connected via Google ADK's `AgentTool`:

- **Request Orchestrator** (Component C) — parses advisor requests, uses direct workspace tools (calendar, email, CRM, client info, holdings) for simple lookups, delegates complex tasks to sub-agents, and runs a ReAct plan-execute-check loop with a lightweight completion checker
- **Portfolio Estimation Agent** (Component A) — handles numeric portfolio questions (risk/return, projections, drift, tax impact)
- **Meeting Briefing Agent** (Component B) — prepares client meeting briefings from CRM, portfolio, and market data; wrapped in `CappedBriefingAgentTool` to cap output before it reaches the orchestrator

![Plan, execute and check loop: the orchestrator routes a request to fast lookups, the Portfolio agent or the Briefing agent; a completion checker stops when the answer is complete with confidence of at least 0.5, otherwise feeds the gap back for up to two loops](docs/request-loop.svg)

The orchestrator uses `AgentTool` to call sub-agents and plain functions for direct data lookups. The briefing agent is wrapped in `CappedBriefingAgentTool`, an `AgentTool` subclass that intercepts the full structured output (6 sections, claims, findings, evidence), persists it to `DraftStore` (SQLite), and returns only a compact summary upstream — preventing the orchestrator's context from being overwhelmed by large briefings. A ReAct plan-execute-check loop (`run_copilot`) wraps each request: the orchestrator executes, then a lightweight completion checker (Gemini Flash Lite) verifies the response covers the full request. If incomplete, the gap is fed back for a retry, bounded by `max_loops=2` and `max_llm_calls=25` per run.

### Copilot Test Results (10 Questions)

| # | Question | Tools Used | Time | Result |
|---|----------|-----------|------|--------|
| Q1 | When is my next meeting with Garcia? | get_upcoming_events | 8.5s | PASS |
| Q2 | Recent emails from Thompson family | get_recent_emails | 26.9s | PASS |
| Q3 | Garcia's risk tolerance and goals? | get_client_info, get_crm_summary | 28.0s | PASS |
| Q4 | What is a Roth IRA? (domain knowledge) | none (answered directly) | 32.0s | PASS |
| Q5 | Garcia's current holdings | get_client_holdings | 23.8s | PASS |
| Q6 | Latest CRM notes for Thompson | get_crm_summary | 21.0s | PASS |
| Q7 | Holdings + upcoming meetings | get_client_holdings, get_upcoming_events | 19.3s | PASS |
| Q8 | Prepare meeting brief for Garcia | CappedBriefingAgentTool + 5 tools | ~180s | PASS |
| Q9 | Risk profile of Garcia's portfolio | portfolio_estimation_agent | 90.6s | PASS |
| Q10 | Explain tax-loss harvesting (domain) | none (answered directly) | 36.7s | PASS |

**10/10 passed.** Q8 routes to the briefing sub-agent via `CappedBriefingAgentTool`, which intercepts the full structured output, persists it to `DraftStore`, and returns only a compact summary to the orchestrator — preventing Gemini's output token limit from truncating the response. The copilot UI presents a meeting confirmation form before generating the brief.

## Self-Improvement Mechanisms

The agents use the following learning strategies. Meeting Prep evaluates shared writing lessons with paired first-draft replay.

| Agent | Strategy | Session State Variable |
|-------|----------|----------------------|
| Portfolio | Reflective lessons | `relevant_lessons` |
| Portfolio | Reusable skill library | `skill_procedures` |
| Portfolio | Tool success/cost stats | `tool_preferences` |
| Portfolio | Client preference learning | `preference_signals` |
| Portfolio | Risk scoring & score history | `risk_scores` |
| Briefing | Retrieved writing lesson from checked revisions | `meeting_writing_lesson` |
| Briefing | Advisor correction memory | `advisor_corrections` |
| Briefing | Retrospective agenda-gap preference | `advisor_corrections` |
| Orchestrator | Intent corrections | `intent_corrections` |
| Orchestrator | Tool description notes | `tool_notes` |
| Orchestrator | Saved plan templates | `plan_templates` |

## Tech Stack

- **Agent framework**: Google ADK v1.32.0 (`LlmAgent`, `AgentTool`, `Runner`)
- **LLM**: Gemini 3.8 Flash via Vertex AI (fallback: Gemini 3.5 Flash Lite)
- **Database**: Cloud Firestore (13 client households, CRM, calendar, email, holdings, eval batches, judgments, feedback — Portfolio scenarios use packaged synthetic JSON and the Portfolio learning journal uses SQLite)
- **Eval judge**: Gemini 3.8 Flash via Vertex AI (independent LLM-as-judge for qualitative assessment; set by `eval_judge_model`)
- **Backend**: FastAPI + Uvicorn
- **Frontend**: React + Vite
- **Deployment**: GCP Cloud Run (continuous deployment from `main` via GitHub Actions)
- **Observability**: OpenTelemetry → GCP Cloud Trace
- **Testing**: Playwright (10-question copilot suite + Q8 variant phrasings)

## Dashboard

The dashboard provides the following pages:

- **Copilot** — chat interface powered by the live ADK orchestrator (Gemini), suggestion chips, execution trace visualization
- **Inbox** — inbox/sent/archive views with compose, reply, star, search, and category labels
- **Calendar** — timed Monday–Sunday calendar with week navigation and create/edit/delete modal
- **Meeting Prep** — meeting inputs, a six-section brief, inspectable sources, ranked news, advisor edits and review, and PDF export
- **Portfolio Analysis** — deterministic calculations, Gemini-powered portfolio agent, risk scoring, scenario checks, and working-risk drill-down
- **Customer Learning** — per-client preference audit, preference evidence trail, and learned investment signals
- **Evaluation** — batch eval runner with live progress, KPI tiles (pass rate, plan pass, median time), per-case detail with LLM judge feedback and human feedback forms, batch comparison, scenario CRUD manager, and improvement loop trigger
- **Clients** — 13 synthetic households with detail views (all from Firestore)
- **Overview** — AUM, client count, intent breakdown

### Copilot Chat

The Copilot chat interface is connected to the live ADK orchestrator via a ReAct plan-execute-check loop. Simple lookups (calendar, email, client profile, CRM notes, holdings) are answered directly using workspace tools — no sub-agent overhead. Complex tasks (portfolio analysis, meeting briefings) are delegated to sub-agents. Generic domain questions (e.g. "What is a Roth IRA?") are answered directly from the model's training. After each execution, a lightweight completion checker (Gemini Flash Lite) verifies the response covers the full request. Stopping criteria: confidence ≥ 0.5, no identified gaps, or max 2 retry loops.

### Meeting Prep

The ADK briefing agent applies three business skills, records evidence and calculations, and the dashboard AI service performs independent quality review with bounded repairs. Client profiles, CRM notes, meeting context and CRM source records are stored in Firestore collections, seeded by `scripts/seed_crm.py`.

## Component A: Portfolio Estimation Agent

Answers an advisor's numeric questions about a synthetic client's portfolio and learns which tools, steps, and checks produce correct answers. Every task has a ground-truth answer computed by reference code, so it can be scored exactly.

**Task families:** Risk/return, goal projection, drift/rebalancing, tax impact, income, fee drag (held out).

**How it improves:**
1. **Reflective lessons** — after a failed run, the agent writes a short lesson retrieved into future runs
2. **Skill library** — successful multi-step plans saved as reusable procedures
3. **Tool-preference learning** — success/cost statistics per tool to avoid bad APIs
4. **Client preference learning** — learns per-client investment preferences from advisor signals (corrections, confirmations, explicit statements) with provider backoff and signal rules
5. **Risk scoring** — computes and tracks composite risk scores with score history for trend analysis

## Component B: Client Meeting Briefing Agent

Prepares a one-page briefing before an advisor meets a client. Pulls client profile, CRM notes, holdings, performance, and relevant market news, then writes the briefing with talking points, action items, and compliance flags.

**Data:** 13 client households in Firestore. Market news from live Twelve Data API.

**How it improves:**
1. **Reflective writing lessons** — repaired AI drafts and checked advisor edits produce candidate procedures. Paired first-draft replay compares the active pool against the pool plus the candidate on other clients. A reviewed, promoted lesson is retrieved when its topic and source kinds match the new meeting.
2. **Client preferences** — feedback and eligible edits personalize subsequent preparations for the same client.
3. **Retrospective learning** — a later preparation that revisits an earlier, overlooked action can prioritize open actions for that client.
4. **Meeting suggestions** — feedback and observed scheduling patterns inform follow-up proposals.

See [Meeting Prep reflective learning](docs/meeting-brief/reflective-learning.md) for the experiment, controls, CLI and verification results.

## Component C: Advisor Request Orchestrator

Turns an advisor's free-text request into a working plan: intent, tools/agents, and execution order. Front door that calls Components A and B.

**Data:** ~300 synthetic advisor requests across 20+ intents. Tool catalog of 30-50 mock tools.

**How it improves:**
1. **Intent memory** — misread requests and corrections stored for retrieval
2. **Tool-description learning** — rewrites tool notes based on outcomes
3. **Plan templates** — successful plans saved and adapted to new intents

### Running the Component C experiment

```bash
pip install -e ".[dev,eval]"

# Offline smoke run
python -m self_improving_ai.evaluation.orchestrator --planner keyword --seeds 2

# Gemini run
python -m self_improving_ai.evaluation.orchestrator --planner gemini --seeds 1 --cycles 2 --gate-seeds 3 --test-limit 40

# Full run with promotion
python -m self_improving_ai.evaluation.orchestrator --planner gemini --seeds 5 --promote
```

## Evaluation

Each agent is evaluated against three baselines: static (learning off), hand-tuned (manually improved prompts), and retrieval-only (similar past runs as examples). A gain counts only if the learning agent beats every baseline on held-out tasks across at least five random seeds.

Every run is scored stage by stage: intent accuracy, step decomposition, tool selection, argument correctness, ordering, efficiency, and outcome. The harness reports learning curves per stage for learner vs. baseline.

### Copilot golden set

The live copilot is also checked against a golden set of advisor questions (`src/self_improving_ai/data/orchestrator/golden_copilot.json`). Each question lists the expected plan (which tools or sub-agents, in what order), the facts the answer must contain (checked against the team's Firestore data), and how they were verified. The scorer grades each real `run_copilot` trace by stage: tools, arguments, order, forbidden calls, call budget and facts.

```bash
python -m self_improving_ai.evaluation.copilot --include-slow
```

Baseline results are in [docs/evaluation/copilot_golden_baseline_2026-11-17.md](docs/evaluation/copilot_golden_baseline_2026-11-17.md).

The set now has 70 cases. The core set has 20 dev questions and 20 reworded holdout variants. The hard set (H01 to H15 dev, W01 to W15 holdout) adds cross-client comparisons and totals, date windows, two-step lookups, partly unknown clients, an ambiguous client name (two Chen households) and conditional trade requests. Aggregate answers (total AUM, largest loss, risk-group leaders, clients with no meetings) and date-based answers are computed from live Firestore data when a run is scored, so the answer key follows the team's data. The improvement loop compares the baseline, hand fixes (today's date and a client directory in the prompt), and learner cycles, where Gemini proposes intent corrections, tool notes and plan templates from dev failures and `harness.gate` adopts them only if they help on holdout:

H12 to H15 and W12 to W15 cover portfolio concentration, gross unrealized losses, pooled cost basis and a 12% shock to underwater positions. Each holdout changes the risk group and wording. The scorer recomputes both dollar amounts from live holdings and checks them to the nearest dollar.

```bash
python -m self_improving_ai.evaluation.copilot.improve --set hard --repeats 2 --cycles 2  # --set core, hard or all

# Let the learner start from the bare baseline instead of the hand fixes
python -m self_improving_ai.evaluation.copilot.improve --learner-start baseline --repeats 3
```

Hand fixes cut tool calls per question from 4.6 to 1.6 (p = 0.001) and raised holdout pass from 86% to 97%. Both learner cycles were rejected by the gate as not significant. A rerun after fixing the completion checker (it read only the first 2,000 characters of an answer, so long answers looked cut off and were retried) removed all retries. On the hard set, hand fixes raised the pass rate from 80% to 100% (p = 0.03 over 20 questions; holdout alone 85% to 100%, p = 0.19) and cut calls per question from 10.3 to 3.2 (p < 0.001). The learner had no dev failures to learn from there, so a significant gain from the learner itself is still unproven. Starting the learner from the bare baseline (58 cases, 3 repeats), it wrote the right kind of lessons on its own (pass client_id; stop searching when a household is not in the directory), which cut calls on unseen unknown-client questions by about 20, but its overall gain was not significant and the gate rejected it, while the hand fixes raised the pass rate from 82% to 95% (p = 0.002). Details are in [docs/evaluation/copilot_golden_improvement_2026-11-18.md](docs/evaluation/copilot_golden_improvement_2026-11-18.md).

#### Cross-client leakage and fairness

Learning from one client must not leak into answers or advice for another. Lessons that carry a client's facts (held tickers, amounts, precise percentages, account IDs) are rejected before they are tried. The scorer has a `leak` stage: an answer about one client fails if it carries another client's portfolio total or holdings without naming that client (attributed mentions are recorded for review). The gate counts new leaks as safety flags and rejects a change that drops any client risk-profile group by more than 10 points. Across all 1,352 saved runs there were no leaks. See `evaluation/copilot/leakage.py`.

#### Growing the golden set from failures

`evaluation.copilot.mine` turns failed or badly rated runs into draft questions so the test set grows from real mistakes. It reads eval traces, the dashboard's Firestore batches (LLM judge and human ratings) or a JSONL file of real requests, and queues drafts in `golden_candidates.json`. Failed golden questions can be reworded with Gemini and keep their answer key; new requests get a plan drafted from the calls the copilot made. A run never writes its own answer key: a reviewer must confirm the facts and how they were checked, and approved questions join the dev split only, so the holdout set that judges the learner is never touched.

```bash
python -m self_improving_ai.evaluation.copilot.mine propose --traces results/copilot/<run>/*/traces.jsonl --reword
python -m self_improving_ai.evaluation.copilot.mine list
python -m self_improving_ai.evaluation.copilot.mine approve CAND-1a2b3c4d --text "moderate" --verification "Firestore clients CLI-001"
```

### Evaluation Dashboard

The dashboard's **Evaluation** page provides a full eval workflow from the browser:

- **Run batches** — click "Run New Batch" to run all 70 golden cases through the live orchestrator; a progress bar shows cases completed in real time; a Stop button cancels the run mid-flight
- **Review results** — KPI tiles (cases, pass rate, plan pass rate, median time, errors), per-stage scores, category breakdown, and expandable per-case detail with score breakdown and answer preview
- **LLM judge**: click "Run Judge" on a batch to have Gemini 3.8 Flash judge each case; a progress bar shows cases judged in real time and the run ends with "Judged N of M cases" (or the error if it fails); it assesses reasoning quality, tool selection, completeness, and gives improvement suggestions per case; judgments persist in Firestore and the button can be clicked again to re-judge
- **Judge Insights** — aggregated summary card showing average/min/max judge scores, reasoning/tool/completeness distributions, and top suggestions across all cases in a batch
- **Human feedback** — submit per-case ratings (correct/acceptable/wrong) with notes; feedback persists in Firestore across deployments
- **Bias and leakage checks**: a panel and a "Client Leaks" tile show cross-client leaks in the batch, answers that mention another client by name, and the pass rate per client risk profile, with how the lesson audit and fairness gate work
- **Compare batches** — side-by-side comparison of two runs with regressions and improvements highlighted
- **Scenario manager** — create, edit, and delete golden cases directly from the UI with dropdown options for all tools, categories, fact types, splits, and difficulties
- **Improvement harness** — "Run Improvement" button with live progress tracking; can reuse an existing eval batch as the baseline (skipping re-evaluation) or run fresh; iterates learner cycles: inline-judges each cycle's failures, proposes lessons from enriched failure descriptions, evaluates the candidate on the dev split, and gates on holdout with statistical significance testing; results persist to Firestore (`improvement_runs` collection) with a browsable history of past runs; shows arm pass rates, stage scores, applied lessons, cycle timeline, and gate decisions in the dashboard

  **Example run** (batch `20261221_002547`, 83% pass, 70 cases):

  | Arm | Holdout | Dev | Calls/Q | Gate |
  |-----|---------|-----|---------|------|
  | **baseline** (winner) | 91% | 85% | 5.6 | — |
  | learner\_cycle\_1 | 91% | 94% | 5.8 | REJECT: gain not significant |
  | learner\_cycle\_2 | 88% | 94% | 5.6 | REJECT: gain not significant |

  The learner improved on dev cases it learned from (85% → 94%) but could not generalize to unseen holdout cases, so the gate correctly rejected both cycles and kept the baseline. The full pipeline ran in ~14 minutes on Cloud Run: judge failures → propose lessons → evaluate learner → gate on holdout → repeat.

- **Auto-promote** — "Promote" button on improvement runs that passed the statistical gate; loads the learned memory (tool notes, intent corrections, plan templates) from Firestore and writes it as a new versioned memory to the `orchestrator_memory` collection, where the live copilot picks it up on the next request; also available via `POST /api/evaluation/improve/promote`

All evaluation data (batch summaries, per-case results, LLM judgments, human feedback, improvement runs, learned memory versions) is stored in Firestore and survives Cloud Run redeployments. A `DualEvalStore` writes to both project Firestores (`self-improving-ai-513000` and `self-improving-ai-513915`) to keep them in sync. The improvement harness closes the feedback loop end-to-end: batch run → judge assessment → human review → lesson generation → gated promotion.
