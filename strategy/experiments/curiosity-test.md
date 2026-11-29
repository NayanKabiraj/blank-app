# Experiment: curiosity-first Shorts (25-40 s) - started 28 Nov 2026 (owner request)

## Why
Shorts average 38.6 % viewed (28 days to 28 Nov) and 4 Shorts are under 40 %. The owner's call: do NOT raise volume; first test one change, controlled.

## The change (test arm, plan field `"format_test": "curiosity"`)
| | Test arm | Control arm (unchanged) |
|---|---|---|
| Length | 25-40 s incl. the closing line (60-85 EN words, 50-78 HI) | 40-59 s (100-142 EN words) |
| Opening | scene 1 = the most interesting fact or question, 12 words max | hook, then an intro scene ("In this video ...") |
| Picture | a meaningful VISIBLE change in the first 2 s, art on screen from frame 0 (`b.t0 = 0.0` in the first beat) | normal |
| Story | straight to the answer, no introduction; 4-7 scenes; ends on a question | normal |
| Answer | the MAIN answer (plan field `answer_scene`) ends before second 22 (added 29 Nov 2026; estimated by the validator, measured on the real voice at render and stored as `answer_at` in `data/history.json`) | not required |
The validator (`python -m shorts.plan validate`) checks the test-arm rules when `format_test` is set; the renderer switches the length window (`config.apply_format_test`). Everything else (voices, look, Hindi, closing line, SEO, sources) is the same.

## Design
- One test Short a day (EN+HI) for 6 days; the other two Shorts stay control. Volume is unchanged (still 3 topics x 2 languages).
- To avoid comparing a strong family against weak ones, the test arm takes slot 1 on odd dates and slot 2 on even dates (`python3 -m shorts.runbrief` prints which).
- Topics: strong curiosity subjects only (a belief contradicted, an everyday paradox); never a repeat.

## Metrics (from YouTube Analytics via channel_trends; never estimated)
1. Average viewed % (primary). 2. Views per day at 48 h, relative to the family's lift. 3. "Stayed to watch" (swipe-away) where the API returns it, else n/a. 4. Subscribers gained per 1,000 views. 5. `answer_at` (second the main answer ends, from the render) against the audience-retention curve where available: does the drop come before or after the answer?

## Decision rule (after 6 test videos, each >= 48 h old)
- Adopt for all Shorts if the test median viewed % beats the control median by >= 10 points AND views/day is not lower.
- Revert if viewed % is not better or views/day is clearly lower (< 0.8x).
- Otherwise extend to 12 test videos. Record the verdict, with the numbers, in `strategy/learnings.md`.

## Log
| Date | Topic | Slot | Video ids | 48 h viewed % | views/day | verdict |
|---|---|---|---|---|---|---|
| 2026-11-28 | The Sun is not yellow, it's white (pack `sun_white_vox`) | extra (first test) | EN 2tCuuVP78Vw, HI SFpawVrYS90 (private) | read after 30 Nov | read after 30 Nov | n/a |
