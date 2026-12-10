# VideoExpress storyboard pipeline: how EVERY video is made (owner decision, 8 Dec 2026: clay is removed, all videos go through VideoExpress)

Owner instruction, 8 Dec 2026: this is the standing set of instructions for making videos in the owner's VideoExpress account.
Claude writes the topic and the complete storyboard (prompts + narration); the workflow `videoexpress.yml` executes it. Nothing else is decided at run time.

> **From 11 Dec 2026 (CLAUDE.md rule 45) the default is the 2D stick-figure film assembled in Videosly: `STICK_VIDEOSLY.md` and `jobkit.py`. The rest of this file describes the pipeline that remains the fallback.**

## Educational explainers for CuriousLoop (kind "explainer", channel "main")
The day's 3 educational topics (`python3 -m shorts.edu plan --slots 3`, domains, formats, levels and the WISDOM slot as before, CLAUDE.md rule 38) are made in VideoExpress too. Same job file, plus:
- `"kind": "explainer"`, `"channel": "main"`, `"domain"`, `"topic"`, and for a review-gated domain (civics, religion and culture, mythology) `"privacy": "private"`.
- `research`: `lesson` (the one idea; for the WISDOM slot the lesson to carry into life) and `claims` [{text, status, sources}] with VERIFIED only for pages you opened (CLAUDE.md rule 4; two independent sources per fact; search-only = PARTIALLY VERIFIED). The validator requires both.
- The six scenes ARE the six teaching stages: 1 hook, 2 the question, 3 the concept, 4 the demonstration (something the characters DO that shows it), 5 the insight, 6 the takeaway. One guide character plus one learner character (or one character alone) per topic, new each time and chosen to suit the topic (an owl librarian for binary search, a farmer for monsoon...), kept consistent by the repeated identity tag.
- The picture is made by AI from the prompts: it cannot spell. Keep numbers, formulas and words OUT of the pictures and say them in the narration; show the idea with objects, motion and metaphor.
- Still the research and strategy steps of `shorts/DAILY_RUN.md` (channel check, learnings, SEO, viral digest, never repeat: read `data/videoexpress/history.json` and `python3 -m shorts.niches recent`); the title uses the best search phrase and stays within 65 characters.

## Background music
Every video gets an original background track (the repository's code-made music, `shorts/music.py`, no recordings) mixed under the narration and ducked while the narrator speaks (`ffmpeg` sidechain). Default mood: calm for stories, inspiring for explainers; the job's `music` field can be one of calm, upbeat, dramatic, inspiring, mysterious, or `false` for none.

## Recipe videos (kind "recipe", channel "main"; owner request 8 Dec 2026)
A cooking video is a job with `kind` recipe and a `recipe` block (`shorts/videoexpress/recipe.py`, example `examples/masala_omelette_recipe_job.json`): title, cuisine, servings, `prep_min`, `cook_min`, `ingredients` (name, exact `qty`, `unit`, optional `optional` / `substitute`), `steps` (text, `heat`, `minutes`, `ingredients` used) and for meat, poultry or seafood a `safety` block (`internal_temp_c` + a reliable `source`). `python3 -m shorts.videoexpress validate` checks quantities, units, that every step uses listed ingredients and every ingredient is used, that steps on heat have minutes, egg doneness, food safety and that nutrition is labelled an estimate; a recipe that cannot be validated is rejected, never published.
- Every scene has a `label`: the quantities, heat and time written ON the picture in a large high-contrast font (the AI pictures cannot spell, so the runner burns the labels and the subtitles in with ffmpeg). Every ingredient must appear in a label, a narration line or a picture prompt.
- The two "characters" of a recipe job are the fixed look of the place and the hero tool (for example the kitchen counter and the pan), repeated word for word in every prompt so the scene stays coherent; the same dish and stage of cooking must match across scenes. Six scenes: hook (finished dish), ingredients (top-down), preparation, mixing, cooking, plating; vary the shot types as for every job.
- `recipe.scale_recipe(recipe, servings)` rescales quantities; `recipe.missing_ingredients(recipe, have)` is Mode B ("cook with my ingredients"): available, missing essential, missing optional and the substitutions; essentials are never added silently.
- The recipe card (`<title>_recipe.md`) is saved next to the video (branch `videoexpress-out`) and appended to the upload description.
- Not built yet: the Recipe Studio UI, the recipe-trend scheduler, analytics feedback, cost tracking and approval-gated multi-platform publishing (only the YouTube channel path exists).

## Prompt enhancement
Both site options are ON: "Automatically enhance my image prompt" and "Automatically enhance my video prompt" (owner request, 8 Dec 2026). The site rewrites the prompts a little; the identity tags and the narration line must still be in the final video, so check the frames and listen to the narration before publishing.

## The closing line (CLAUDE.md rule 8)
The runner appends one more 10 s clip to every job: the last scene's picture again, the characters wave goodbye and the narrator says "Thanks for watching the video! Please like, share and subscribe to watch more interesting videos like this." Do not write it in your own narration; a 6-scene job therefore makes a 70 s video.

## Several videos in one run
`videoexpress.yml` takes `jobs_json` (ONE compact JSON array of job objects; or `job_files`, one repository path per line): the jobs run one after another in ONE run with one sign-in (about 10-20 minutes each), each is published to its own channel (`channel` in the job) and recorded in `data/videoexpress/history.json`. The workflow keeps one running and one pending run per group, so send all the day's jobs in ONE dispatch (`jobs_json`).

## The daily research -> StorySutra video (owner request, 8 Dec 2026)
StorySutra = the YouTube channel key `storybook` (own sign-in, `docs/oauth-mobile.md`). Each story is a NEW story with its OWN characters; nothing is reused from an earlier video.
1. **Research** the story: a public-domain fable or folk tale (Aesop, Panchatantra, Jataka, world folk tales) or an invented story, with one clear lesson. Check `python -m shorts.niches recent` and `data/videosly/history.json` / earlier job titles so no story repeats. Record the source and the lesson. Never a living person, a brand, a real crime or a religious claim; invented stories are labelled as stories.
2. **Characters** (1-3, different each story): each gets a fixed identity tag (species or role, colours, clothes, marks; at least 8 words). They are generated by the site's image creation from the prompts, so the tag IS the character: repeat it word for word in every prompt.
3. **Storyboard**: write the job JSON (6 scenes of 10 s for a minute) with `image_prompt`, `video_prompt`, `narration` per scene and the `upload` block (title <= 65 characters, description with the lesson, 5-8 tags). Hook in scene 1 (skill `dopamine-storyteller`), turn in the middle, one-line lesson at the end. Validate it.
4. **Run**: dispatch `videoexpress.yml` with `job_json`, `dry_run` false, `publish` true, `channel` storybook. The workflow makes the video, joins the clips and uploads it (YouTube synthetic-content label on, spaced release); the video also stays on the branch `videoexpress-out`.
5. **Look** at the contact frames of the result (character drift, a duplicated animal, garbled shapes). If a scene is bad, fix its prompt and run again; never publish a video that was not checked.

## What the pipeline does (per scene, in order)
1. Opens **Create with AI -> Create Video From Prompt** (the image-to-video route) in the signed-in account (secrets `USERVE`, `PASSVE`; the session is cached between runs).
2. Sets the form as the owner's screenshots of 8 Dec 2026 show it: ratio **Vertical 9:16**, Use Creative mode ON, Automatically enhance my image prompt ON, Use Consistent Character OFF, Lipsync HD Video OFF, Share this in the public gallery ON, Advanced Mode ON, Automatically enhance my video prompt ON, **Manual Video Length ON, set per clip to the length of its narration (3-10 s)**. Every box is set by its field name and verified (log line `FORM CHECKBOXES`).
   **Image Type:** while Creative mode is on the site greys the image type out, so the runner does NOT touch it. Only when a job sets `"image_type"` (human, 2d, 3d, photorealistic, other) does the runner turn Creative mode OFF and pick that type (owner, 8 Dec 2026).
   **Narration Video is OFF**: the site's own narration was slow, odd and shorter than the clip (owner feedback, 8 Dec 2026), and the box needs the account's own audio plus a voice API key. Instead the narrator is the repository's own voice (Chatterbox "calm", CLAUDE.md rule 9, `shorts/tts.py`): every scene's `narration` is spoken BEFORE the browser work, each clip is made exactly as long as its line (+ about a second), and the voice is mixed in afterwards, starting just after each clip starts, over the clips' own quiet ambient sound and the background music. Because the voice is added later, the video prompt asks the site for ambient sound only (`No one speaks; ...`), so every clip has narration and none is cut short.
3. Pastes the scene's `image_prompt`, clicks **Create Image**, waits for the picture, pastes the `video_prompt` (+ the scene's narration line) and clicks **Create Video**.
4. Waits for all clips (the site announces each finished clip on its notification socket), downloads them (`GET /library/download/<id>`), joins them in scene order with ffmpeg into one MP4,
   and uploads it (`publish.py`). **A published video is never kept** (owner instruction, 9 Dec 2026): the workflow deletes the file right after the upload (or after it is queued in `videos/unpublished/`, which `flush-queue.yml` empties once YouTube accepts it). For the quality check it keeps only a contact sheet of 7 frames and a one-line audio report per video (`<title>_sheet.jpg`, `<title>_report.txt`, `qa.py`) on the branch `videoexpress-out`; samples that are NOT published (`publish` false) stay there as MP4 until the next run replaces the branch.

## Length
One scene = one 10 s clip (the longest the site makes). **1 minute = 6 scenes** (`"length": 60`); 10-60 s in steps of 10 are accepted. Each clip is as long as its narration (3-10 s), so a 6-scene job makes about 45-60 s plus the closing clip.

## The storyboard (the job file Claude writes)
`shorts/videoexpress/examples/story_60s_job.json` is the reference. Fields: `title`, `ratio` (9:16 or 16:9), `length`, `characters` (one to three: `name`, `tag`; `image` is optional and not used),  `upload` (`title`, `description`, `tags`),
`scenes[]`: `image_prompt`, `video_prompt`, `narration`, `transition` (every scene but the last), optional `solo` (a character who is absent in that beat).
Check it with `python3 -m shorts.videoexpress validate job.json`; dispatch with `videoexpress.yml` (`job_file` or `job_json`, `dry_run` = false).

## Writing rules (the validator enforces them)
- **Scenes must not look alike**: the characters stay the same, the pictures must not. Use at least 4 different shot types over a 6-scene job (wide, medium, close, extreme close-up, high-angle, low-angle, over-the-shoulder, aerial, silhouette ...), no type on more than a third of the scenes, and change the place, the light or the time of day between scenes. Say the shot type in the first words of the image prompt ("A 3D animated feature-film still, a low-angle medium shot looking up ..."). The validator rejects jobs whose scenes look alike.
- **Consistent characters**: the character's `tag` (one fixed identity sentence: species, colours, clothes, marks) is repeated WORD FOR WORD in every image prompt and every video prompt that shows them; the setting, light direction and side of the river/room are repeated too ("shot from the same side as before"). Repeat whatever keeps the look the same; repetition is wanted, not a fault.
- Image prompt 100-240 words, starts "A 3D animated feature-film still, ", one still moment, faces and key props inside the central area of the frame. Video prompt 70-190 words: Initially / A moment later / Then, one camera move, an end state.
- **Narration**: one calm line per scene, **12-19 words** (the voice speaks about 2 words a second, a clip is at most 10 s; the validator checks it). It is NOT written into the video prompt. The story must make sense from the narration alone: hook in scene 1, a turn in the middle, an earned ending and a one-line lesson in the last scene.
- No quality boosters, no ratio/duration/resolution words, no timestamps, labelled fields or bullet lists, no negative lists, no other tool names. Invented stories are labelled as stories; no real people, brands or places.
- Topics, titles and the whole storyboard come from Claude (skill `dopamine-storyteller` for the hook, loop and payoff). A topic becomes a storyboard first, then a run.

## Honest limits
- The picture quality and exact timing are the site's; a clip can come out 4 s instead of 5 s or 10 s, and a character can drift despite the repeated tags. Check the contact frames of the result before publishing anywhere.
- Reference photos (`Use Consistent Character`) are not used: the site's picker lists only library files and has no upload. Characters are generated from the prompts and held by the repeated identity tag.
- "Share this in the public gallery" is ON because the owner's screenshot shows it ON: the clips become visible in VideoExpress's public gallery.
- The repository is public: the finished videos pushed to `videoexpress-out` are public too.
