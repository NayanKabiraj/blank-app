---
name: scene-storytelling
description: Turn an existing narration into a visual story for the cinematic engine: story roles per sentence (hook, setup, escalation, reversal, payoff), what the picture shows and does on each beat, camera and transition choices that serve the story, and timing against the voice. Use when planning shots from a script, deciding what to show on which word, or checking that picture and narration tell the same story.
---

# Scene storytelling (picture follows the narration)

The narration is fixed (written with `dopamine-storyteller`). This skill decides what the camera shows and when. It never rewrites the words.

## Method
1. **Split the narration into beats** (one sentence or clause each) and give each a role: `hook` (opens on the surprising fact), `setup` (names the thing), `escalation` (a micro-loop: question not yet answered), `reversal` (the belief is broken), `payoff` (the answer), `share` (the line that makes someone send it).
2. **One visual idea per beat**, shown as motion, not as a caption: a thing moves, transforms, is drawn, or the camera reveals something. A text callout only labels what already moves.
3. **Map roles to camera and transition** (the table below). Cuts land on sentence ends; a transition never covers the first word of a sentence.
4. **Put effects on the keyword**, 80-120 ms before it is heard (`audio.find_phrase_time`). Max one big effect per 2 s.
5. **The avatar presents**: it points at the thing that is being explained (pose `point`), shrugs or thinks at the open loop (`think`), presents at the payoff (`present`); it never covers the subject.
6. **Check**: could the video be understood with sound off? Does each beat's picture differ from the previous one (camera, layout, object)? Did the first 2 seconds change on screen?

| role | camera | transition into it | lighting |
|---|---|---|---|
| hook | push_in_rack or crane_down | none (first) | high contrast |
| setup | parallax_slide | xfade fade 0.3 s | key + fill |
| escalation | orbit_dolly | slideleft / wipe | rim stronger |
| reversal | whip pan or split_stage | smoothleft + glow flash | colour flips (myth red to truth green) |
| payoff | slow push_in_rack | fade 0.4 s | warm, clean |

## Script
`scripts/storyboard.py "<narration text>" ["<topic>"] ["<niche>"]` prints the beat list with roles, suggested camera, layout, transition and the keyword to emphasise per beat. See `references/story_roles.md`.
