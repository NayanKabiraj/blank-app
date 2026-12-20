# CuriousLoop Hindi history documentaries (owner, 20 Dec 2026)

One documentary every second day on CuriousLoop (channel key `main`), Hindi, 16:9, **8-10 minutes** (not the 14-16 min of rule 49). Series name: **इतिहास की परतें, इतिहास, कहानी की तरह।** (series name in titles and descriptions only; the channel stays CuriousLoop).
Spec: the owner's prompt, `strategy/curiousloop-history-prompt.md`. Pipeline: the StorySutra one, `shorts/STORYSUTRA_HISTORY_DOC.md` (`shorts/histdoc.py`, `shorts/docfilm.py`, `videoexpress.yml`, Videosly narrator `hin-advait-male`, `docfilm.yml`). Read it first; only the differences are listed here.

## Differences from the StorySutra doc
- **Channel:** `docfilm.yml` with `yt_channel` main. Release at the channel's next free long-form slot (`python3 -m shorts.schedule slots main long`; add `main` to `CHANNEL_PLANS` with 21:00 IST if missing). Never two uploads on one day.
- **Length:** 1,000-1,200 Hindi words, about 50-60 lines of 14-24 words, 8-10 min. Chapters follow the prompt's 0:00-9:00 structure. Use 2-3 Videosly narration videos (each under 300 s).
- **Topics:** world and Indian history (ancient civilisations, empires, wars, forgotten people, mysteries). Never repeat (`data/docfilm/history.json`, `jobs/curiousloop-doc/`). First film: **रोम साम्राज्य कैसे टूटा?** (Roman Empire).
- **Visuals:** cinematic 2D stickman (simple black stickman, fixed costume tag per character), detailed historical backgrounds, parallax; no AI text in pictures (labels are added in the cut), no gore.
- **Research:** at least 5 credible sources opened (rule 4 statuses), disputed points said as disputed, no invented quotes or conversations. Files: `research/sources.md`, `chronology.md`, `fact_check.md`, `historical_uncertainties.md` inside the doc folder.
- **Safety:** rules 36 and 38 still apply (religion-centred or post-1947 topics upload private).
- **Shorts extracts:** the prompt's 3 Shorts per film are written into `doc.json` as text only; they are NOT made or posted until the owner asks (Shorts quota, rule 16).
- **Folder:** `jobs/curiousloop-doc/<date>-<slug>/`; push to branch `docs/<date>-<slug>`, never main (rule 7). No MP4 in git (rule 41).
- **Not in this repo:** the prompt's `history-stickman-studio/` tree is NOT created; the existing structure is reused (rule 5).

## How a film is actually made (first film: Rome, 21 Dec 2026)
- **Script and clips:** about 49 lines of 12-34 Hindi words (about 7-9 min), one 10 s VideoExpress clip per line, `kind` documentary, `clips_only`, two jobs of 25 scenes (the second ends with an end-screen clip). Scenes have only `image_prompt`, `video_prompt`, `seconds`, `chapter` and `transition` (the validator refuses `narration`, `label` and `characters` on a documentary); the guide stickman is described in the shared `style` sentence. Every video prompt says the camera is locked off (owner, 20 Dec 2026: no zoom or pan); VideoExpress still drifts a little, so look at frames.
- **Narration:** Videosly voice `arjun` = id `hin-arjun-male` ("majestic", chosen 20 Dec 2026 as the most documentary-like Hindi voice), music track `turning-point` at volume 0.12 (owner pick), picture motion `still`, captions `whirl` at 80 are NOT used in the final cut (the cut burns its own labels), clip volume 0.1 in the Videosly videos; 3 Videosly videos of about 17 lines each (each under 300 s). The music restarts in each narration video; docfilm joins their audio.
- **Cut:** `film.json` with `"motion": "none"` (no zoom or pan added by `docfilm.py`), `lang` hi, `docfilm.yml` with `yt_channel` main. CuriousLoop long films release at 21:00 IST (`CHANNEL_PLANS["main"]`).
- **Rhythm:** a film every second day (odd days of the month; the run skips itself if a CuriousLoop film was released or is scheduled within 40 hours).
- **Sources:** Britannica and World History Encyclopedia could not be opened (hosts blocked); the Rome film rests on Wikipedia pages, so its claims are PARTIALLY VERIFIED. Get those hosts allowed in the environment before the next film.
