# Meeting Prep reflective learning

A checked correction can now change how the agent writes a later meeting's **first draft**, including a meeting for a different household. The unit of learning is a conditional writing procedure. Existing client-specific preferences continue to guide style and agenda priorities.

## From a corrected draft to a candidate

| Source | Eligibility | Input to reflection |
| --- | --- | --- |
| AI repair | The first draft needed revision and the final attempt passed both objective and independent semantic review | Initial sections, review findings, corrected sections and the meeting's evidence |
| Advisor edit | A change to an AI-generated brief was saved with remembering enabled and the revision passed its check | Server-recorded before/after changes and the original meeting evidence |

After the brief or edit is saved, an asynchronous Gemini call proposes at most one procedure per eligible example. It can abstain for a one-off fact or stylistic edit. Each proposal contains an English instruction, 2–8 retrieval keywords and 1–4 required source kinds actually present in the evidence. Source material goes to the configured model for this workspace. The reflection prompt asks for a general action and its exception and excludes client identifiers, facts and quoted text. An operator checks the generated text before sharing it across customers.

The saved draft and edit log are the recovery inputs. An interrupted background job can be replayed with the mining command. SQLite stores the source reference, extraction model and outcome. Each source revision has a stable key. Retrying an already saved candidate or abstention adds no new row. A transient provider failure leaves the input available for retry. Background failures do not discard completed briefs.

## Qualifying a lesson

A candidate stays out of the production prompt until an operator reviews it and runs a successful paired replay. Every replay case supplies a frozen writer input or a retained brief ID, its role (target or contrast), and independent section-level assertions. The writer sees the meeting task, evidence, calculations and personalization. The target/contrast label, expected expressions and scores remain in the evaluator.

1. Run the current writer with the existing active lesson pool.
2. Run the same writer and model on the same input with the candidate added to that pool. Use the production retrieval rule in both arms. Alternate the order on successive repeats. When both pools select identical guidance, reuse the first output for that pair.
3. Score the first draft before repairs. Record objective checks, independent semantic review, and each required or forbidden expression in the specified section.
4. To qualify, at least one target must change from failing to passing on **every repeat**, with at least two repeats. Every target must retrieve the candidate. At least one contrast must also retrieve it, and every such contrast must pass. Each matched candidate draft must pass both quality reviews. Any previously passing individual check that now fails blocks promotion.
5. Promotion and its audit entry share one transaction. If the active pool changed during replay, rerun against the current pool. Retirement removes a lesson from future retrieval and preserves its history.

This is a practical regression gate. The bundled three-case suite demonstrates the method on document follow-up. A claim about customer-facing performance requires independently annotated, previously unused meetings across households, with enough repetitions and cases to estimate uncertainty. The suite used for candidate selection should be kept separate from the final impact estimate.

## Retrieval in a new meeting

Retrieval runs after evidence discovery, before the first writing call. The source meeting must be earlier than the target meeting and all required source kinds must be present. Exact keyword hits in the meeting focus receive twice the weight of hits in evidence titles. The highest positive score selects one lesson, with a stable ID tie-break. If nothing matches, generation proceeds with the incumbent writer and client preferences. SQLite storage uses the workspace's configured database path. Deployments that need continuity across replicas or restarts need a shared durable store appropriate for that deployment.

The writer receives the selected procedure separately from the evidence. The existing checks and bounded repairs still run. Meeting Prep shows the procedure under **Writing lesson used for this draft**. The retained workflow stores its ID, text, writer task, preferences and snapshot metrics. Previous briefs can still be opened. Replay of an older brief uses retained fields where available and empty defaults for unavailable historical preference/metric context.

## Example and operator commands

Suppose an open CRM task asks for a signed form, and a later email reports that it has been uploaded. A possible candidate asks the writer to reconcile the two sources and confirm receipt. The example validation suite includes a reported upload, a promised future upload, and a partial upload with a missing signature page. These are synthetic examples. No pre-approved rule is installed by this change.

Use the application's Python environment, its existing Gemini configuration, and the same `SIA_DB_PATH` as the service. Run from the repository root.

```sh
python -m self_improving_ai.evaluation.meeting_lessons mine
python -m self_improving_ai.evaluation.meeting_lessons list
python -m self_improving_ai.evaluation.meeting_lessons replay LESSON_ID examples/meeting-lessons/document-follow-up.json
python -m self_improving_ai.evaluation.meeting_lessons replay LESSON_ID examples/meeting-lessons/document-follow-up.json --promote-reviewed
python -m self_improving_ai.evaluation.meeting_lessons retire LESSON_ID
```

Replace `LESSON_ID` with the candidate ID from `list` and select a suite that tests that lesson's conditions. Mining accepts repeated `--brief BRIEF_ID` arguments. A saved-brief case uses `brief_id` in place of `snapshot`. Each case needs a client distinct from the candidate's source client. Live replay incurs writer and reviewer model calls. The CLI prints the individual checks, repeated target fixes, regressions, model, pool IDs and suite/input digests. An unsuccessful evaluation leaves the candidate inactive.

## Verification

- 15 new offline regression tests passed. They cover checked revision mining, consent, abstention and retry, retrieval conditions, the regular AI generation entry point, hidden references, paired replay, matched contrasts, repeatability, pool races and retirement.
- Nine existing cloud-read isolation and harness-gate tests passed alongside them, for 24 targeted checks. The dashboard production build passed.
- Ten existing test modules were also compared on the base commit `5e30f1f` and the feature branch with external networking disabled. Both runs had 29 passes, 36 failures and three collection errors, with identical failing test IDs. Of those 39 outcomes, 37 encountered unavailable Google application credentials and two asserted a missing synthetic event. This run does not certify the deployed Firestore integration.
- The end-to-end regression uses controlled writer and reviewer responses with the production output contract, SQLite store, objective checker and replay logic. No live Gemini efficacy result or production promotion is claimed.

## Implementation

| Component | Location |
| --- | --- |
| Reflection, retrieval, storage and audit | [lessons.py](../../src/self_improving_ai/agents/briefing/lessons.py) |
| Production generation and first-draft writer | [runtime.py](../../src/self_improving_ai/agents/briefing/runtime.py) |
| Mining, paired replay, promotion and retirement CLI | [meeting_lessons.py](../../src/self_improving_ai/evaluation/meeting_lessons.py) |
| Synthetic replay suite | [document-follow-up.json](../../examples/meeting-lessons/document-follow-up.json) |
| Regression tests | [test_brief_reflections.py](../../tests/test_agents/test_brief_reflections.py) |

The design borrows experience distillation and selective retrieval from [ReasoningBank](https://arxiv.org/abs/2509.25140) and evaluation of proposed instruction changes from [GEPA](https://arxiv.org/abs/2507.19457). This implementation evolves retrieved writing guidance. Global prompt search, Pareto selection and model-weight training are outside its scope.
