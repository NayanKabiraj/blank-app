# Rupkothar Rannaghor documentaries (owner, 13 Dec 2026)

Two long Bengali food-history documentaries a week on Rupkothar Rannaghor (channel key `account2`), 8-10 minutes, 16:9.
Reference film: `jobs/rupkotha-doc/2026-12-13-biryani-aloo/` (Kolkata biryani: why the potato).

## Owner's rules for this format
- **Topic:** Bengali and Kolkata food history that fits the cooking channel (a dish, a sweet, a shop, a kitchen custom), never a repeat (`data/docfilm/history.json`).
- **Story first** (dopamine-storyteller): the hook is a broken fact about the food in the first line; the main question (two rival answers) is set out in the first 40 s; the real scene (a date, a place, people) starts before 1:00.
  - Background (old history, how an ingredient travelled) comes later and short.
  - A small question every 2-3 lines.
  - A seeded reversal at 55-80 %.
  - The honest verdict near the end, then a comment question.
- **Facts:** two sources per fact; VERIFIED only from pages opened; rival accounts told as accounts; no invented quotations; no real person's face shown up close (people from behind or far away).
- **Pictures:** VideoExpress image-to-video clips (moving, not stills), one per line, in the hand-painted vintage Bengali storybook style (`style` sentence of the reference job).
- **Edit:** done by `shorts/docfilm.py` in `docfilm.yml`, never by Videosly. Each clip is stretched to its line (no frozen frames), each shot gets a visible push-in, pull-out or pan, 0.6 s crossfades, Bengali labels in boxes, a title card, and a 20 s end screen (keeps the film over 8:00 for mid-roll ads).
- **Voice:** Videosly, Bengali male narrator `Ayan Mukhopadhyay`, no music, clip sound low.
- **Thumbnail:** split image (a person or place from behind on one side, the dish on the other), one short yellow Bengali headline with a white keyword, a red box with the promise, two small navy tags (`jobs/rupkotha-doc/2026-12-13-biryani-aloo/thumbnail.jpg` is the model). Text is drawn with libass in Noto Bengali fonts, never by the image model.

## Run (about 2.5 hours, mostly waiting)
1. **Research** with web pages opened; write the loop ledger (hook options, primary loop, reversal, payoff).
2. **Script:** 55-62 lines of 15-25 Bengali words (the narrator speaks about 2.2 words a second, so a line lasts 6-11 s; split anything longer). The narration is about 7.5-8.5 min before the end screen. Mark `chapter` (8-13) and `label` (12-20, short) on lines.
3. **Clips:** two `clips_only` jobs of 30 scenes (`kind` documentary, `channel` rupkotha, `ratio` 16:9, `seconds` 10, the shared `style` sentence in every prompt; build them like `jobs/2026-12-13-doc/doc_A.json`), validated, pushed to a branch and dispatched ONCE to `videoexpress.yml` with `job_files`, `publish` false. QA one frame per clip (frames straight from the raw links; never fetch the `videoexpress-out` branch: it holds GBs of MP4s).
4. **Narration:**
   - Upload every clip to Videosly with `videosly_upload_media` (the raw link), then make two Videosly videos (lines 1-30 and 31-end) with one segment per line and NO `passage`, voice `Ayan Mukhopadhyay`, captions `none`, music `none`, `soundEffects` false, 16:9. Each must be under 300 s.
   - `videosly_open_video` gives each scene's `durationSec`: these are the line durations.
   - Wait for both mp4 downloads; their `downloadUrl` values are the `narration` links.
5. **Film job:**
   - Write `jobs/rupkotha-doc/<date>-<slug>/film.json` (see `shorts/docfilm.py`) and `thumbnail.jpg` (1280x720, under 2 MB).
   - Run `seo-research.yml` (hl=bn, gl=IN, Banglish seeds) and pick 5-8 tags and 2 title hashtags from it (rule 12).
   - Run `python -m shorts.docfilm check`, push the folder to the run's branch `docs/<date>-<slug>` (never to `main`: rule 7), and dispatch `docfilm.yml` on `main` with `film` = its film.json and `film_ref` = that branch.
   - The workflow builds, checks for freezes, uploads (long video, chapters, thumbnail, AI label) and takes the next free release slot.
6. **Record:** read `video_id` and `release` from the log; report the link, the release time, the hook and the loops. Clean up scratch MP4s.

## Limits
- The YouTube Data API quota is about 6 uploads a day for the whole project. On a documentary day the daily run's Shorts come first; if `quotaExceeded`, the film waits for the next day (dispatch `docfilm.yml` again).
- A custom thumbnail needs a verified channel (phone verification in YouTube Studio). If the log says the thumbnail failed, tell the owner.
