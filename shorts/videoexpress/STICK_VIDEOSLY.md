# 2D stick-figure explainers, clips from VideoExpress, voice + music + captions from Videosly (owner decision, 10 Dec 2026; in force from 11 Dec 2026)

> **From 15 Dec 2026 (owner, CLAUDE.md rule 50) no explainer is made or posted to CuriousLoop.** This playbook now applies to the StorySutra stories only (voice Clara, channel `storybook`); the explainer parts are kept for a future restart.

Every explainer (CuriousLoop) and story (StorySutra) is a **2D stick-figure film** in plain, easy words, **about 100 seconds** (10 scenes). The pictures always come from VideoExpress; Videosly adds the narrator, the music and the captions and posts the video.
The earlier pipeline (own narrator, `publish` true in `videoexpress.yml`) stays as the **fallback** whenever Videosly is not connected or refuses (skip nothing: finish the video the old way and say so).

## 1. Write the job (use `shorts/videoexpress/jobkit.py`)
- Two stick-figure characters per film (`jobkit.character(name, look)`: round white head, thick black limbs, one colour accent each; NEW characters per video, tags repeated word for word).
- 10 scenes (`jobkit.scene(...)`), each one idea, at least 4 different shot types, none more than 3 times. Calendars, cards, clocks and signs are described as **blank** (the picture model invents numbers otherwise); labels are not burned in on this route.
- `narration` per scene = the Videosly script line: simple words (about grade 5), short sentences, **22-28 words** (a 10 s clip holds about 29 at Videosly's speed), one new fact or step per scene, one everyday analogy (a bus, a bag of sand, a recipe) where it helps, an idea in the first line, a lesson in the last. Facts: rule 4 (statuses, sources); only Wikipedia-type pages that were opened count as opened.
- `jobkit.stick_job(...)` sets `ratio` 9:16, `image_type` 2d, `clips_only` true, `outro` false (the closing line is the last Videosly segment). Validate: `python3 -m shorts.videoexpress validate job.json`.

## 2. Make the clips
Dispatch `videoexpress.yml` ONCE with `jobs_json` (all of the day's jobs), `dry_run` false, **`publish` false** (clips-only jobs have nothing to publish). About 10-15 minutes per job. The run's log has the library ids (`CLIP 1: id 52474299` ... in scene order) and the branch `videoexpress-out` keeps `<title>_clipNN_final.mp4` for a quick look (contact sheet: one frame from each clip; check character drift, garbled shapes, digits or letters in the pictures; remake a bad clip as a one-scene job if needed).
The run ends with `BLOCKED ... probe`/no-video messages only for probe jobs; a clips-only job ends with `CLIPS ONLY: 10 clips saved`.

## 3. Assemble in Videosly (connector `Videously`; first `videosly_get_guide` once)
1. Make each clip findable: `videosly_find_media {source: "videoexpress", query: "<words>"}` (labels are the site's rewritten prompt, e.g. "A wide shot ... 2D stick-figure"; search by shot type words such as "high-angle", "close-up", "over-the-shoulder", "extreme close-up", "medium", "low-angle", "stick-figure", "stick"). A clip must have been returned by a search in this conversation before it can be used. Use the ids from the log as `ve:<id>`.
2. `videosly_generate_video` with one composition: `language` en, 10 segments (`passage` = scene number, `narration`, `images: [{media: "ve:<id>"}]`) in scene order, plus an 11th segment with the closing line (rule 8, `images: []`, so the last clip stays).
   `look`: voice **Lorelei** `eng-lorelei-female` for explainers, **Clara** `eng-clara-female` (cozy storytelling) for StorySutra stories; captions `whirl` position 80; music by mood at volume 0.12 (any clip or ambience sound under the narrator stays at most 0.1 / 0.15: run `python3 -m shorts.mixcheck comp.json` before generating): `curious-spark` (curious science), `new-horizons` (instrumental), `unstoppable` (inspiring/wisdom), `quiet-dawn` or `still-waters` (calm), `lazy-afternoon` (light), `bounce-town` (kids' story), `hollow-corridor` (dark/suspense). `videosly_find_options {kind: "music"}` lists all 102.
   Title <= 60 characters with the best search phrase, description 150-300 characters (the lesson; says the pictures and voice are AI-generated), 5-8 hashtags, `aspectRatio` 9:16, an `idempotencyKey` unique per video.
3. Poll `videosly_get_video` until `ready`, then `videosly_open_video` (scene order, runtime). The mp4 renders by itself (`mp4Status`); one render runs at a time.
4. Quality gate: download the mp4 (`downloadUrl`), look at frames across the film and the audio level, say honestly what is wrong (a wrong picture can be swapped with `videosly_edit_video` or the clip remade).

## 4. Post (Videosly posts to the connected YouTube channels: `videosly_list_channels`)

**YouTube-scheduled, not Videosly-held** (owner, 12 Dec 2026): post with `videosly_post_video` **now** (no `scheduledAt`) with `privacy` "private", so the video is on YouTube straight away.
Then, as soon as `videosly_list_posts` shows its `platformPostUrl`, set YouTube's own scheduled release at the chosen slot: dispatch `video-meta.yml` with the channel key (`main` for CuriousLoop, `storybook` for StorySutra), the video id and `meta_json` `{"publishAt": "<slot in RFC 3339 UTC>"}`.
The video then shows in YouTube Studio as "Scheduled" and goes public by itself. This needs the channel's "manage" permission (StorySutra has it since 11 Dec 2026; CuriousLoop needs one more sign-in, see `python -m shorts.ytauth banner`). Review-gated topics stay private and get no publishAt.
The older text below about `scheduledAt` describes the previous way.
`videosly_post_video` with the channel (CuriousLoop for explainers, StorySutra for stories), `title`, `description`, `tags`, `aiGenerated` true (the synthetic-content label, never off), `scheduledAt` at a free release slot (`python3 -m shorts.schedule slots`; spaced releases, rule 33), `privacy` public, **private for review-gated topics** (rules 36 and 38: health, food, finance, law, civics, religion and culture).
**Limit: 2 YouTube posts a day per channel through Videosly.** A third educational video the same day uses the fallback pipeline (own narrator, `publish` true), still in stick-figure style, or waits for tomorrow.
The Videosly posts are not in `data/upload_slots.json`: check `python3 -m shorts.schedule slots` and what Videosly already scheduled (`videosly_list_posts`) before choosing a slot.

## 5. Standing approvals and limits
- The owner pre-approved, for scheduled runs, the narration, the length (about 100 s), the 9:16 shape and the look settings above (the Videosly connector asks users to confirm these; for a scheduled run this standing instruction is the confirmation). Anything else (a new voice, a different channel, deleting posts) needs the owner.
- Each Videosly video uses one video of the plan (All-Access: unlimited, 5 in progress, 1 render at a time). Never make a video twice without a reason.
- If the connector refuses (sign-in expired), tell the owner prominently and finish with the fallback pipeline.
