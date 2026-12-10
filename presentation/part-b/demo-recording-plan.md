# Meeting Prep recording plan

Target: 90-second product video inside a seven-minute Part B presentation. Desktop, 16:9, 1920 x 1080. Use the current product, with a synthetic demo workspace. This plan does not require a product change.

## Seven-minute running order

| Presentation time | Material | Purpose |
|---|---|---|
| 0:00–1:00 | Slide 6 | Functionality and the calendar-to-brief workflow |
| 1:00–2:30 | 90-second video | Show preparation, evidence, editing, and remembered preference |
| 2:30–5:30 | Slide 7 | Explain the two learning paths in one complete framework |
| 5:30–7:00 | Slide 8 | Verified feedback transfer, client-scoped reuse, and quality safeguards |

## Prepare before recording

1. Use a personal or dedicated synthetic workspace, not the team's shared calendar for destructive resets. Do not show keys, cloud console, account email, logs, or real client information.
2. Pick one existing synthetic client with an upcoming Calendar meeting, a correct ready brief, and one relevant original source. Pick a second, later Calendar meeting for the same client. Confirm both event IDs and brief versions match. Avoid recording an old brief whose meeting was edited.
3. Use agent mode with the configured Gemini provider. Finish the first preparation before recording. Check six sections, citations, tentative language, and quality outcome. No request for a user-filled meeting type is needed.
4. Rehearse one useful shortening edit that removes repetition, not facts. Current automatic concise-memory trigger requires at least 20 fewer words AND at least a 15% reduction in item `text` fields, with `Remember reusable editing preferences for this client` selected and automatic checks passing. Titles, questions and rationale are not counted by this trigger. Pick a genuinely verbose eligible brief. Do not pad a brief just to force a trigger.
5. Save and verify that `Feedback & edit history` contains `Shorter summaries`. Only then prepare the later meeting so it can actually consume this memory. Confirm its saved header says `Personalized for this meeting` and lists the applied preference. Already-generated briefs do not retroactively change just because memory changed.
6. Record the edit segment first, then prepare the later meeting, then record the continuation. Editing these real segments together is acceptable. Label the transition `Later meeting, prepared after feedback`. Never imply this is an uninterrupted 90-second generation.
7. For the ready popup, use the existing `Demo settings` > `Replay ready notice` control after a real ready brief exists. Label the segment `Prepared earlier. Ready notice replayed for recording.` Alternatively, record the genuine completion notification when it occurs. If demonstrating the 24-hour trigger, enable automatic prep and use `Advance demo day` in the dedicated workspace before the recording. Do not click `Reset prep demo` on shared Firestore.
8. Hide sidebars or browser UI only if the normal application supports it. Keep zoom and window dimensions unchanged between shots. Close developer tools, disable notifications, use a visible but unobtrusive cursor, and avoid fast scrolling.

## Shot list and English voiceover

| Video time | Screen and action | Voiceover |
|---|---|---|
| 0:00–0:10 | Open Calendar in weekly view. Pause over the chosen client meeting. | “The advisor starts from the calendar. Each client meeting has its own preparation, linked to the same event.” |
| 0:10–0:20 | Show the real ready popup. Click `View meeting prep`. | “With automatic preparation enabled, the agent prepares upcoming meetings and brings the completed brief to the advisor.” |
| 0:20–0:34 | Show the brief header, a discussion priority and next question. Scroll slowly once. | “The brief organizes client context, recent changes and discussion priorities, with concrete questions for the meeting.” |
| 0:34–0:44 | Click one citation. Let the Evidence panel show the corresponding source. | “The advisor can inspect the underlying source before relying on a statement.” |
| 0:44–1:01 | Click `Edit prep`. Replace the rehearsed repetitive text with a shorter equivalent. Keep the remember checkbox selected. Click `Save changes`. | “If the first draft is too long, the advisor edits it directly. Saving runs the checks and records the correction.” |
| 1:01–1:12 | Cut across save/check waiting if necessary, labelled `Checks completed`. Expand `Feedback & edit history`; show `Shorter summaries` and the edit provenance. | “A checked, substantial shortening can become a presentation preference for this client. The original evidence remains attached.” |
| 1:12–1:24 | Label transition `Later meeting, prepared after feedback`. Select the same client's later meeting. Show `Personalized for this meeting` and the actual applied preference. | “When the next meeting is prepared, the writer receives that remembered preference. We can inspect which preference it used.” |
| 1:24–1:30 | Click `Helpful`. Hold on `Feedback saved`. | “Feedback stays next to the work. The advisor can respond with one click.” |

Read the voiceover at a comfortable pace and leave pauses for the cited source, the saved preference, and the next-meeting header. If a shot needs more time, cut a scroll rather than accelerating the cursor.

## What this video establishes

The video shows the actual calendar-to-brief workflow, source inspection, a checked advisor edit, client memory provenance, and application to a later meeting. It does not by itself establish a performance improvement. The separate controlled experiment supplies quantitative evidence, including negative results.

## Reusable procedure mechanism

Explain this mechanism on Slide 7. Candidate extraction does not mean automatic activation. Current qualification checks and operator review remain required. Only display `Writing lesson used for this draft` in the video if the saved brief genuinely contains an activated, matched lesson. This experiment's candidate is isolated and is not activated in the product. Do not stage a false “approved lesson” product badge.

## If the desired memory transition does not occur

Inspect the real edit-size threshold, remember flag, check outcome, same-client identity, temporal ordering, and generation time. Rehearse again only after identifying the reason. If an eligible shortening is unavailable, record the real edit and one-click feedback, and explain memory with Slide 7. Do not claim the video proves a preference was learned when the UI does not show it.

## Editing and fallback

Record separate clips for Calendar/notice, brief/source, edit/check, history, and later meeting/feedback. Export one MP4 at 1080p, H.264, 30 fps, with clear audio. Keep labels readable for at least two seconds. Store the video locally alongside the deck so presentation Wi-Fi is not required. Test playback, sound, and the slide/video transition before presenting. Keep a static screenshot of each clip as a backup.

Do not claim autonomous model-weight training, universal quality gains, measured advisor time savings, or instantaneous live generation. For this product, the mechanisms improve future instructions through bounded memory and evaluated procedural guidance.
