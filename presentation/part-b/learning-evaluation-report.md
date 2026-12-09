# Part B learning evaluation — December 9, 2026

Synthetic component evaluation using unchanged production learning, writer, repair and checking code. All model evidence is synthetic; draft and memory writes are isolated. No shared database, production memories, model prompts or product source files were changed. The production memory module may read the shared client-name directory on import for its redaction list; see import-side-effect-note.json.

## Protocol and interpretation

Two separate studies use frozen new meetings, two repeats and paired baseline/learning conditions. Preference learning is triggered through actual checked edit storage and scoped profile retrieval. One procedural candidate is extracted through the production reflection path and assessed by the production replay gate before holdout. Raw drafts, repairs and errors remain retained. Identical-prompt scope controls reuse baseline output and are not independent generations.

**A failed qualification does not authorize production activation.** If qualification fails, subsequent instruction-injection results are a counterfactual candidate diagnostic only, not evidence that the deployed system uses an approved experience.

Training: {'preference_learned_clients': 8, 'scope_controls': 2, 'lesson_candidate_created': True}. Candidate qualification eligible: **False**. Isolated promotion: **False**.

Retained output rows: 76/76; unique held-out generations: 70; anonymous ratings: 6/76; request attempts including training/development and quota retries: 275.

**Primary generation and memory measurements are complete. Supplementary anonymous review is incomplete** because of daily quota exhaustion and alternative-model service errors. No complete blind-review or aggregate advisor-acceptance result is claimed. Old successful and failed reviews are retained separately rather than mixed across models.

## Results

| Study / group | Arm | Initial quality pass | Final quality pass | Final mean words | Mean repairs |
|---|---|---:|---:|---:|---:|
| preference / scope_control | baseline | 0/4 | 4/4 | 121.8 | 1.0 |
| preference / scope_control | learning | 0/4 | 4/4 | 121.8 | 1.0 |
| preference / target | baseline | 1/16 | 16/16 | 132.0 | 0.9 |
| preference / target | learning | 1/16 | 16/16 | 131.5 | 0.9 |
| lesson / contrast | baseline | 1/8 | 8/8 | 136.0 | 0.9 |
| lesson / contrast | learning | 1/8 | 7/8 | 135.6 | 0.9 |
| lesson / scope_control | baseline | 0/2 | 2/2 | 115.5 | 1.0 |
| lesson / scope_control | learning | 0/2 | 2/2 | 115.5 | 1.0 |
| lesson / target | baseline | 1/8 | 8/8 | 137.5 | 0.9 |
| lesson / target | learning | 0/8 | 8/8 | 131.4 | 1.0 |

## Paired case-level effects

Intervals resample whole cases after averaging both repeats (10,000 bootstrap samples). They describe sensitivity within these authored scenarios, not random-sample population confidence or confirmatory significance.

| Study / group | Final quality difference, pp [95% interval] | Initial quality difference, pp [95% interval] | Final word difference [95% interval] |
|---|---:|---:|---:|
| preference / scope_control | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] |
| preference / target | +0.0 [+0.0, +0.0] | +0.0 [-18.8, +18.8] | -0.5 [-8.2, +6.0] |
| lesson / contrast | -12.5 [-37.5, +0.0] | +0.0 [+0.0, +0.0] | -0.4 [-13.2, +12.5] |
| lesson / scope_control | +0.0 [not estimated] | +0.0 [not estimated] | +0.0 [not estimated] |
| lesson / target | +0.0 [+0.0, +0.0] | -12.5 [-37.5, +0.0] | -6.1 [-11.0, -1.2] |

## Diagnostics and limitations

- Learning examples are researcher-authored simulated advisor edits, independently reviewed by Gemini. They are not observed advisor behavior.
- The writer and production semantic checker use gemini-3.5-flash-lite. An attempted uniform anonymous re-review uses gemini-3.8-flash after the original quota failure; it is incomplete and not used as an aggregate performance claim. All reviewer versions and service failures are retained.
- Auxiliary case/composite figures in summary.json treat missing ratings conservatively as not passing the entire evaluation pipeline. These are not estimates of content accuracy and are omitted from the presentation.
- Final domain criteria and usefulness are AI judgments. Programmatic quality checks are reported separately. Neither is a real advisor acceptance or time-saving measure.
- Initial quality pass is the strict contract/check outcome, not factual accuracy alone. Missing anonymous ratings count as failure for the guarded composite and remain unknown for unsupported-claim rate.
- Calls and token usage come from retained usage events. Experimental concurrency and pacing make elapsed seconds unsuitable for a production latency claim.
- The generation loop uses the actual production writer and bounded repair helpers, but bypasses calendar retrieval, tool discovery and the deployed service. These are not end-to-end production reliability results.
- Up to three writing/check attempts are retained. Initial quality failure remains counted even if repairs eventually pass. Provider failures stay in denominators; missing drafts are not counted as short outputs.
- Candidate and task/rubric inputs were not tuned using held-out results. A pre-holdout amendment corrected inconsistent synthetic creation timestamps; the earlier training and partial qualification are retained in superseded-preholdout-timestamps.
- An optional offline audit exposed an import-time Firestore directory read in the production MemoryStore. This is disclosed as an isolation deviation. Shared client records are never placed in experiment writer/reflection/reviewer payloads, and no shared data is written. The offline guidance audit uses an empty import-time redaction directory.
- Source-file hashes verify that production briefing code is unchanged. A candidate may be active only in this disposable isolated store, and only if replay eligibility and a genericity review pass.

Order reversal: {'paired_ratings': 0, 'criterion_pass_agreement': None}. Source briefing files unchanged: True.

See `summary.json`, `metrics.csv`, `preregistration.json`, `qualification-report.json`, `holdout-retrieval.json`, `outputs/` and `judges/` for the audit trail.
