# Claymation (draft, pending owner approval of the sample)

Real clay stop-motion made in headless Blender (the `bpy` module, CPU) with the vendored skill `.claude/skills/blender-claymation` (claylib, MIT). 12 fps "on twos", hand boil, clay material, locked-off camera cutting between shots, captions and mix added by FFmpeg.

## How a video is made (target pipeline)
1. Research and plan as today (rules 12-23, plan schema, `edu` block for education videos). Narration and the timeline come from `compose._voice_track`.
2. Claude AUTHORS the set for the video: `shorts/claymation/scenes/<id>/scene.py` (the goldfish sample is the reference): shots cut at narration scene starts, every beat is a clay object doing something, text is only a label. New props go to a shared library (`shorts/claymation/props.py`, to be extracted from the sample).
3. Render in shards (frame ranges, `scene.py -- --range A B`) on parallel runners, each encoding its slice losslessly; a join job concatenates, adds grain, vignette, ASS captions, voice and music, the closing line, thumbnail and uploads through the existing queue.
4. Quality gate: dimensions, duration, frozen frames, sync, repetition (stop motion is exempt from the smoothness check by design).

## Cost (measured on 4 vCPU, 540x960, 10-16 samples, denoised)
| format | frames | single runner | sharded |
|---|---|---|---|
| Short, 50 s | 600 | about 2 h | 4 shards: about 30 min |
| Documentary, 7 min at 960x540, 8 fps ("on threes") | about 3,400 | about 11 h | 6 shards: about 1.9 h each (over the 6 h limit unsharded) |
| Story Short for ScaryStories, 45 s | 540 | about 1.8 h | 4 shards: about 28 min |
English and Hindi can share one picture: build the scene on a merged timeline (each scene lasts as long as the longer language) and pad the shorter narration, halving the daily render cost.

## Documentary cadence and size (owner, 6 Dec 2026)
One documentary every two weeks (fortnightly Sunday), not Sunday + Wednesday. Frames are dropped to 8 fps (on threes; 6 fps "on fours" would be 2,500 frames but looks choppy) and rendered at 960x540, which also keeps the file small (the encode upscales to 1920x1080).

## Status
Sample: `scenes/goldfish_memory/` (first four scenes of the 6 Dec goldfish Short). `scene.py` and `build.py` at this folder's top level are the earlier generic text-card attempt, kept for reference and NOT the format.
