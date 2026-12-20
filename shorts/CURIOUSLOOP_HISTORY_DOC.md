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
