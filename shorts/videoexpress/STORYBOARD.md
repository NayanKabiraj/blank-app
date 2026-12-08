# VideoExpress storyboard pipeline: one-time instructions

Owner instruction, 8 Dec 2026: this is the standing set of instructions for making videos in the owner's VideoExpress account.
Claude writes the topic and the complete storyboard (prompts + narration); the workflow `videoexpress.yml` executes it. Nothing else is decided at run time.

## What the pipeline does (per scene, in order)
1. Opens **Create with AI -> Create Video From Prompt** (the image-to-video route) in the signed-in account (secrets `USERVE`, `PASSVE`; the session is cached between runs).
2. Sets the form exactly as the owner's screenshot shows it: ratio **Vertical 9:16**, **Image Type: 3D**, Use Creative mode OFF, Automatically enhance my image prompt ON,
   Use Consistent Character OFF, Lipsync HD Video OFF, Narration Video OFF (it means "use my own audio file"; with it ON the site submitted nothing - the narrator is spoken from the video prompt instead), Share this in the public gallery ON, **Advanced Mode ON**, Automatically enhance my video prompt OFF,
   **Manual Video Length ON at the maximum (10 s)**. (If a clip is not accepted, the runner logs the reason and retries once.)
3. Pastes the scene's `image_prompt`, clicks **Create Image**, waits for the picture, pastes the `video_prompt` (+ the scene's narration line) and clicks **Create Video**.
4. Waits for all clips (the site announces each finished clip on its notification socket), downloads them (`GET /library/download/<id>`), joins them in scene order with ffmpeg into one MP4,
   and publishes it to the branch `videoexpress-out` (and the workflow artifact).

## Length
One scene = one 10 s clip (the longest the site makes). **1 minute = 6 scenes** (`"length": 60`); 10-60 s in steps of 10 are accepted.

## The storyboard (the job file Claude writes)
`shorts/videoexpress/examples/story_60s_job.json` is the reference. Fields: `title`, `ratio` (9:16 or 16:9), `length`, `characters` (exactly two: `name`, `tag`, `image`),
`scenes[]`: `image_prompt`, `video_prompt`, `narration`, `transition` (every scene but the last), optional `solo` (a character who is absent in that beat).
Check it with `python3 -m shorts.videoexpress validate job.json`; dispatch with `videoexpress.yml` (`job_file` or `job_json`, `dry_run` = false).

## Writing rules (the validator enforces them)
- **Consistent characters**: the character's `tag` (one fixed identity sentence: species, colours, clothes, marks) is repeated WORD FOR WORD in every image prompt and every video prompt that shows them; the setting, light direction and side of the river/room are repeated too ("shot from the same side as before"). Repeat whatever keeps the look the same; repetition is wanted, not a fault.
- Image prompt 100-240 words, starts "A 3D animated feature-film still, ", one still moment, faces and key props inside the central area of the frame. Video prompt 70-190 words: Initially / A moment later / Then, one camera move, an end state.
- **Narration**: one calm storyteller line per scene, 8-20 words (it is spoken over the 10 s clip; the runner appends it to the video prompt as `A calm storyteller narrates in English, "..."`). The story must make sense from the narration alone: hook in scene 1, a turn in the middle, an earned ending and a one-line lesson in the last scene.
- No quality boosters, no ratio/duration/resolution words, no timestamps, labelled fields or bullet lists, no negative lists, no other tool names. Invented stories are labelled as stories; no real people, brands or places.
- Topics, titles and the whole storyboard come from Claude (skill `dopamine-storyteller` for the hook, loop and payoff). A topic becomes a storyboard first, then a run.

## Honest limits
- The picture quality and exact timing are the site's; a clip can come out 4 s instead of 5 s or 10 s, and a character can drift despite the repeated tags. Check the contact frames of the result before publishing anywhere.
- Reference photos (`Use Consistent Character`) are not used: the site's picker lists only library files and has no upload. Characters are held by prompt text.
- "Share this in the public gallery" is ON because the owner's screenshot shows it ON: the clips become visible in VideoExpress's public gallery.
- The repository is public: the finished videos pushed to `videoexpress-out` are public too.
