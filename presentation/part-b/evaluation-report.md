# Part B self-improvement pilot

Status: **complete**. 96/96 first-draft attempts, 92 returned drafts, 8 distinct synthetic meetings, three repeats, four arms. Four exhausted provider failures returned no draft and remain in pass/readiness denominators.

A = neither guidance; B = client concise preference; C = reflected candidate via current retrieval; D = both.

## Results

| Arm | All automated checks | Case action checks | Mean words | Model-estimated ready | Factual coverage* |
|---|---:|---:|---:|---:|---:|
| A | 8.3% | 83.3% | 112.25 | 25.0% | 100.0% |
| B | 29.2% | 83.3% | 113.90 | 37.5% | 81.2% |
| C | 16.7% | 79.2% | 121.42 | 8.3% | 95.8% |
| D | 25.0% | 95.8% | 114.21 | 16.7% | 93.8% |

*Coverage and readiness come from an anonymous model rubric. They are not human acceptance measurements. All-check pass requires production objective checks, independent semantic review, and predeclared case assertions. A semantic review skipped after objective failure counts as not passing.

Word counts exclude missing drafts and average available repeats within each meeting first. A has 24 returned drafts, B 21, C 24, and D 23. Quality and estimated readiness use all 24 attempts per arm. The four provider failures are three in B and one in D. Do not interpret a missing draft as an extremely concise output.

## Scope and qualification

Candidate qualification eligible: **False**. No production activation. Candidate lesson matched 0/24 C drafts and 0/24 D drafts. A missed lesson is an observed retrieval result, not evidence that using the instruction has no effect.

The correction used for reflection was researcher-authored to simulate an advisor edit. The preference was a simulated preexisting client preference rendered by the production instruction function. This tests application and retrieval, not autonomous preference extraction accuracy. The final holdout was frozen before generation and is separate from qualification.

## Statistics

Compute paired treatment differences within each meeting, after averaging its three repeats. Bootstrap eight meetings with replacement 20,000 times to obtain descriptive 95% percentile intervals. The effective independent sample size is eight. These are exploratory intervals for this synthetic suite, not population-wide evidence or a claim of statistical significance.

For a metric y, preference main effect = ((B-A)+(D-C))/2; candidate main effect = ((C-A)+(D-B))/2. Interaction = (D-C)-(B-A). Interpret a lesson effect only if retrieval actually applies a qualified lesson. Full effects and intervals: summary.json.

## First-draft mismatch

All measurements use first drafts before repair. The blind reviewer checks known user focus and a concise preference, flags unmet ground-truth requirements and substantive edit reasons, and estimates readiness. It cannot infer an unexpressed user preference. A real advisor's acceptance and editing time require a subsequent user study. Do not present the model estimate as an observed reduction in advisor labor.

## Operational record

21 archived per-minute quota refusals occurred during the initial unpaced launch. Successful drafts were retained regardless of score. API-refused requests were resumed with a 5.5-second inter-request gate and bounded minute-quota backoff. Failed usable drafts were never replaced to improve results. Operational refusals are reported separately from conditional content quality. Source schema/check failures remain in the final content denominators.

The writer and reviewer use gemini-3.5-flash-lite with production writer temperature 0.2, max output 8,000, first-draft path, frozen evidence and no tools. Review sessions hide arm labels and randomize display order. Same-family model judgment can share biases with the writer. Reverse-order audit: 32 draft-rating pairs, readiness agreement 84.4%.

## Reproducibility

Inputs and hashes: preregistration.json, holdout-cases.json, qualification-cases.json, reflection-input.json. Generated candidate: candidate.json. Source and dependency versions: environment.json. Retained drafts and usage traces: holdout/. Individual blind ratings and identity maps: judges/. Check failures, first-draft mismatches and negative results remain available for audit. No shared database data, product code, active lessons, or deployed service were changed.

## Method references

Anonymous model review remains an auxiliary measure because LLM judges can show position, verbosity and self-enhancement biases. Order reversal is an audit, not proof of validity. See [Zheng et al., Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena](https://arxiv.org/abs/2306.05685).

The percentile-bootstrap construction follows resampling and quantiles of a statistic, preserving paired observations. See the [SciPy bootstrap method documentation](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.bootstrap.html). This script implements a small direct resampler over meeting-level differences rather than calling SciPy. The eight cases are authored synthetic scenarios, not a random sample of advisors or future meetings, so these intervals describe this suite's resampling sensitivity and do not establish population performance.

## Paired comparisons

| Contrast | All-check difference, pp [95% interval] | Word difference [95% interval] | AI usefulness win / tie / loss, meetings |
|---|---:|---:|---:|
| B minus A | +20.8 [+4.2, +37.5] | +1.6 [-1.9, +5.3] | 2 / 2 / 4 |
| C minus A | +8.3 [-12.5, +33.3] | +9.2 [+4.1, +14.5] | 3 / 1 / 4 |
| D minus A | +16.7 [-8.3, +41.7] | +2.0 [-1.6, +5.8] | 3 / 1 / 4 |

These model usefulness outcomes compare per-meeting mean ordinal scores, not direct human pairwise votes. Where candidate retrieval never matched, C versus A is a same-prompt stochastic control, not an estimate of applying a writing lesson. D versus A then tests preference guidance with another independent set of generations, not the joint efficacy of two active mechanisms.

## Check and judge audit

Objective finding occurrences: `{"JUDGMENT_BOUNDARY": 101, "MISSING_IS_NOT_UNCHANGED": 7}`. A finding count can exceed the number of failed drafts because one draft may have several findings. Raw findings and draft text remain in each result file.

The reflected keywords were `document`, `receipt`, and `verification`. The held-out tasks name specific forms and their titles without those exact words. Seven cases have the required email/task source kinds but miss the keyword gate. The eighth has no email and is an intended source-kind contrast. The instruction was not injected into any held-out draft. This is a retrieval diagnostic, not an efficacy test of an applied qualified instruction.

Audit correction: one original completed writer output had a quota-refused semantic review. A recovery attempt mistakenly regenerated that writer. The earliest complete output was restored, the replacement was excluded, and only the missing semantic review and its two affected blind-rating blocks were rerun. Both generations and the superseded ratings remain in `superseded-not-used/` and `quota-rejected/` for audit. The final analysis uses the original first draft. No lesson, case, rubric or product code was changed. See `audit-correction.json`.

Reverse-order readiness agreement: 84.4%. Cohen's kappa for that order-repeat comparison: 0.52. A constant judgment can make kappa undefined. Neither agreement measure establishes correctness or alignment with real advisors.
