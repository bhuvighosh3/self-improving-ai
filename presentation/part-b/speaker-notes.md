# Part B timing

Original B with added workflow: 60 seconds. Product recording: 90 seconds. Our framework: 180 seconds. Our B pilot: 90 seconds. Total: seven minutes. All original B content remains.


180 seconds. This page combines the prior preference-memory and writing-lesson slides.
Start from the upper lane. A versioned brief records the evidence, edits and feedback. B can use earlier eligible feedback for the same client. A checked shortening can create the concise preference only with remembering enabled, at least twenty words removed, and at least fifteen percent shorter in item text. A bare negative rating requests a fresh quality/focus check; it does not establish a new style preference. Later-meeting retrospective records inform future preparation and preserve the original earlier brief.
The lower lane is procedural learning. A checked advisor edit or a successful agent repair can trigger reflection. The reflector can abstain, or propose at most one action-and-exception instruction with keywords and required source kinds. The candidate remains inactive. Replay compares first drafts with and without it on frozen targets and contrasts, before repairs. Objective checks and a separate semantic reviewer must support a repeatable target fix with no regressions. Operator review remains necessary for activation.
Retrieval then checks temporal eligibility, source-kind coverage and focus/title keyword matches. It selects at most one lesson. This is prompt-time guidance, not model-weight training. The B replay gate is distinct from C's statistical improvement harness. Do not claim that every preference update passes a statistical policy-improvement gate.
Sources: agents/briefing/learning.py; agents/briefing/lessons.py; evaluation/meeting_lessons.py; dashboard/src/BriefLearning.jsx.



90 seconds in the seven-minute B segment. Detailed methods remain available for Q&A.
We tested eight frozen synthetic meetings with three repeats and four guidance arms. Ninety-two of ninety-six attempts returned drafts. Four provider failures remain in the denominators. We score first drafts before repair, including outputs that miss user needs. All-check pass combines objective rules, semantic review and predeclared case checks. Preference-only passes 7/24, compared with 2/24 without guidance. The paired change is +20.8 percentage points, with an exploratory interval from +4.2 to +37.5. A separate anonymous AI rubric estimates whether substantive editing is needed. That is not real advisor acceptance. The word-count change is +1.6, with an interval from -1.9 to +5.3. We therefore assess user fit and completeness separately from length. The reflected candidate did not qualify and matched 0 of eight held-out meetings. Since the writer never received it, these C and D comparisons cannot demonstrate reusable-lesson efficacy. We retain that negative finding rather than activating an unsupported candidate. This pilot identifies a retrieval gap and measures local first-draft behavior. It does not establish a general production improvement. We bootstrap across eight meetings after averaging repeats, so repeated generations do not inflate the independent sample size. A broader held-out evaluation and real advisor editing measurements remain necessary.

Sources: current Part B implementation at 80ea88f; pilot artifacts in part-b/.
