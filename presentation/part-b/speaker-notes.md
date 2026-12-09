# Part B: Meeting Preparation — Speaker Notes

Target duration: approximately seven minutes, including diagram pauses. Actual delivery depends on speaking speed.

| Slide | Topic | Time |
|---|---|---:|
| 1 | An advisor's next meeting, prepared. | 60 seconds |
| 2 | Learn the client's presentation preferences. | 75 seconds |
| 3 | Learn a reusable procedure, then test it. | 165 seconds |
| 4 | See the learning in the next brief. | 120 seconds |

## 1. An advisor's next meeting, prepared.

Start with an advisor who has a client meeting on the calendar. In Penny, that meeting is the entry point for preparation. When automatic preparation is enabled and the meeting enters the twenty-four-hour window, the system gathers available client records and prepares a brief. The advisor receives a ready notice, opens Meeting Prep and reviews the material with its sources. They can edit the preparation, give quick feedback and mark it as reviewed. Calendar changes invalidate the previous preparation, so an edited meeting should not continue to use an outdated brief. The current workspace is simulated; this is not a real Outlook integration. That is the user journey we want to improve: a scheduled meeting becomes a sourced draft, with the advisor still responsible for review.

### Technical detail for Q&A

- Calendar jobs are keyed by event ID, version and mode; preparation is idempotent for that combination.
- Meeting edits invalidate or supersede the old preparation. Manual early preparation remains available.
- A draft passes programmatic checks and independent semantic review before it is ready for advisor review; repairs are bounded.

### Sources

- https://github.com/bhuvighosh3/self-improving-ai/blob/80ea88fa96c15359e8955f6e9eadb92ec2f6f39b/src/self_improving_ai/dashboard/preparation.py
- https://github.com/bhuvighosh3/self-improving-ai/blob/80ea88fa96c15359e8955f6e9eadb92ec2f6f39b/dashboard/src/MeetingPrep.jsx
- https://github.com/bhuvighosh3/self-improving-ai/blob/80ea88fa96c15359e8955f6e9eadb92ec2f6f39b/src/self_improving_ai/agents/briefing/runtime.py

## 2. Learn the client's presentation preferences.

The first learning path is client-specific preference memory. Suppose the advisor finds a brief too wordy and shortens it in Edit Prep. Saving the change records the before-and-after edit and automatically checks the revised brief. If remembering is enabled, the check passes and the shortening is large enough, the code records a concise preference for that client. This is a bounded, rule-based update. We do not ask a model to invent an unrestricted instruction from every edit. In the current implementation, the whole brief must become at least fifteen percent shorter and lose at least twenty words. The saved preference is then turned into writer guidance for a later meeting for the same client. The source references and uncertainty must still be preserved. This path personalizes the presentation; it does not establish a statistically measured improvement or change the model's weights.

### Technical detail for Q&A

- Eligibility: words_after ≤ 0.85 × words_before AND words_before − words_after ≥ 20; remember=true; quality=pass.
- Preferences are client-scoped and use a fixed allowed vocabulary. Edited facts remain tied to their meeting.
- The concise instruction is: Use concise summaries; keep source references and uncertainty intact.
- The illustrative edit on this slide is an excerpt; eligibility is computed across the complete brief.

### Sources

- https://github.com/bhuvighosh3/self-improving-ai/blob/80ea88fa96c15359e8955f6e9eadb92ec2f6f39b/src/self_improving_ai/agents/briefing/learning.py
- https://github.com/bhuvighosh3/self-improving-ai/blob/80ea88fa96c15359e8955f6e9eadb92ec2f6f39b/dashboard/src/MeetingPrep.jsx
- https://github.com/bhuvighosh3/self-improving-ai/blob/80ea88fa96c15359e8955f6e9eadb92ec2f6f39b/dashboard/src/BriefLearning.jsx

## 3. Learn a reusable procedure, then test it.

The second path learns a procedure that may help a different client or a later matching meeting. It starts from a checked advisor correction with remembering enabled, or an AI draft that failed review and was successfully repaired. An asynchronous Gemini reflection call compares the initial and corrected content with the evidence and review findings. It can propose at most one candidate, or abstain when the change is a one-off fact or style edit. A candidate has three parts: an instruction describing the action and its exception, keywords describing when it may be useful, and required source kinds. It is saved as inactive. The evaluation runner then performs paired replay on frozen inputs from other clients. The baseline uses the current active lesson pool; the candidate arm adds the new procedure. Both use the same writer, model and production retrieval rule. We score first drafts before repairs, using objective checks, an independent Gemini review and case assertions. At least one target must move from fail to pass on every repeat, with at least two repeats. Every target must retrieve the candidate. At least one matching contrast must also retrieve it and pass. Any previously passing individual check that starts failing blocks promotion. An operator reviews the text before activation, and a failed replay leaves it inactive. Later, retrieval filters for an earlier source meeting and the required evidence. It scores exact keyword hits in the meeting focus and evidence titles, then selects at most one positive-scoring active lesson. That instruction enters the writer's context separately from factual evidence. The normal quality checks still apply. So reflection proposes, a program runs the comparison, separate review evaluates the drafts, and an operator authorizes reuse. The model is not approving its own new rule automatically.

### Technical detail for Q&A

- Candidate schema: instruction (15–500 characters), keywords (2–8), source_kinds (1–4). The extractor can abstain.
- Score = 2 × exact keyword hits in focus + exact hits in evidence titles. Require an earlier source meeting and all required source kinds; select at most one active lesson.
- Replay alternates arm order and scores first drafts before any repairs. Evaluation labels and expected expressions stay out of the writer input.
- Promotion and audit are transactional. A changed active pool requires replay again. Retirement preserves history.
- This is a practical regression gate, not a statistical proof of customer-facing benefit. Candidate-selection cases must be separate from final held-out evaluation.

### Sources

- https://github.com/bhuvighosh3/self-improving-ai/blob/80ea88fa96c15359e8955f6e9eadb92ec2f6f39b/docs/meeting-brief/reflective-learning.md
- https://github.com/bhuvighosh3/self-improving-ai/blob/80ea88fa96c15359e8955f6e9eadb92ec2f6f39b/src/self_improving_ai/agents/briefing/lessons.py
- https://github.com/bhuvighosh3/self-improving-ai/blob/80ea88fa96c15359e8955f6e9eadb92ec2f6f39b/src/self_improving_ai/evaluation/meeting_lessons.py

## 4. See the learning in the next brief.

Now bring the two paths back to the product. This is the current Meeting Prep learning panel rendered with synthetic presentation data. The first message shows a client preference: shorter summaries were applied from an earlier meeting. The next line shows the writing lesson used for this draft. That makes the applied guidance visible instead of leaving the advisor to guess why the output changed. Here is the procedure example. An old task requests a signed form, while a later email reports an upload. A weak next action repeats the old reminder. The corrected action is to confirm receipt and completeness. The reusable method is to reconcile old tasks with later correspondence, without treating a reported upload as proof that all required pages have arrived. A promised future upload must remain pending, and a partial upload requires identifying the missing pages. Those are the contrasts used to test whether the procedure is too broad. In an actual learning run, only a successfully tested, operator-approved lesson would appear here. We have populated this screenshot to illustrate the UI, not to claim that a live replay and promotion occurred. The implementation has targeted offline regression checks, but the live learning benefit still needs measurement. With LPL, we would evaluate new meetings to see whether first drafts need fewer edits, preserve factual coverage and introduce no new errors.

### Technical detail for Q&A

- Screenshot: current MeetingPrep.jsx and BriefLearning.jsx at commit80ea88f, rendered locally with fictional data. No LLM or shared database was used for the capture.
- The illustrated writing lesson and preference are fixture values, not evidence of a completed promotion or measured output gain.
- Reported verification: 24 targeted offline checks (15 new +9 existing), including controlled writer/reviewer outputs; no live learning-efficacy result is claimed.
- Local SQLite learning storage requires a shared durable strategy before multi-replica deployment.

### Sources

- https://github.com/bhuvighosh3/self-improving-ai/blob/80ea88fa96c15359e8955f6e9eadb92ec2f6f39b/dashboard/src/MeetingPrep.jsx
- https://github.com/bhuvighosh3/self-improving-ai/blob/80ea88fa96c15359e8955f6e9eadb92ec2f6f39b/dashboard/src/BriefLearning.jsx
- https://github.com/bhuvighosh3/self-improving-ai/blob/80ea88fa96c15359e8955f6e9eadb92ec2f6f39b/examples/meeting-lessons/document-follow-up.json
- https://github.com/bhuvighosh3/self-improving-ai/blob/80ea88fa96c15359e8955f6e9eadb92ec2f6f39b/docs/meeting-brief/reflective-learning.md
