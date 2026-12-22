# StorySutra Hindi history documentaries (owner, 14 Dec 2026)

Two long Hindi documentaries a week on StorySutra (channel key `storybook`), about 14-16 minutes, 16:9.
- **Spec:** the owner's master prompt, `strategy/history-doc-master-prompt.md` ("History Climax" style). The owner added: **focus on Indian history**.
- **Reference film:** `jobs/storysutra-doc/2026-12-14-hampi-vijayanagara/`.

## Topics: Indian history
- **What:** Indian kingdoms, empires, rulers, battles, regions, lost cities and turning points, told as one connected story with a climax, e.g. a region's history ("गोवा का इतिहास"), a dynasty, a decisive battle, or a forgotten city.
- **Never repeat** a topic (`data/docfilm/history.json`, `jobs/storysutra-doc/`). Prefer topics with good sources, strong visuals (forts, temples as architecture, rivers, ships, armies) and a real climax.
- **Safety** (rules 17, 36, 38):
  - Never judge or compare faiths, never frame a conflict as a war of religions when historians do not, never touch present-day politics, never show deity images. Mythology is told only as "in some tellings", following `strategy/mythology-policy.md`.
  - A topic where religion is central (a temple's destruction, a conversion story, a holy war framing) or a recent conflict (after 1947) uploads `privacy` "private" until the owner approves.
  - Deaths are shown through objects (a fallen parasol, smoke), never gore.
- **Facts:**
  - Every claim goes in the source register with its status: VERIFIED only with two independent pages actually opened; one source = PARTIALLY VERIFIED; DISPUTED and LEGEND claims are said as such in the line (`framing`).
  - Never invent a quotation, a conversation, a thought or a number. Where sources disagree, say so.

## How the master prompt maps onto this repository
- **Picture:**
  - **Image prompt** (master prompt section 7) = the image step of VideoExpress image-to-video. **Motion prompt** (section 8) = its `video_prompt`. Rule 43: every video is made in VideoExpress.
  - One clip per narration line, 10 s each.
- **Thumbnails:**
  - Three concepts, made as the last scenes of the last VideoExpress job. Version A is the clip's clean first frame with the title space kept empty.
  - Version B is the same frame with the exact Hindi title drawn by `shorts.histdoc thumbs` (Noto Serif Devanagari, never AI lettering): big region or kingdom name in golden yellow, a small line below ("का इतिहास"), and a red box with the promise.
- **Narrator:** Videosly `hin-advait-male`, no music, clip sound low.
- **Cut and upload:** `docfilm.yml` (`shorts/docfilm.py`) does both:
  - the cut: stretched clips (no frozen frames), pan/zoom on every shot, crossfades, Hindi labels, a title card, and a 20 s end screen;
  - the upload: chapters in the description, the custom thumbnail, the AI label, and the next free StorySutra slot (rule 33).
- **Deliverables:** `python -m shorts.histdoc render` writes the files the master prompt lists from `doc.json`:
  - `01_script.md` ... `10_asset_manifest.json`, `config/production_config.json`, `README.md`, `CLAUDE.md`, and the QA report `11_qa_report.md`;
  - asset folders are links in the manifest, not files (rule 41).

## Run (about 3.5 hours, mostly waiting)
1. **Topic and research.** Pick the topic (above) and open 4-8 pages (Wikipedia, UNESCO, ASI, museum or university pages; several research agents in parallel). Write the source register and the claims, and note every disagreement between sources. Run `seo-research.yml` (hl=hi, gl=IN) on 6 search phrases (Hinglish and English: "<topic> history in hindi", "<ruler> history", "<battle> in hindi" ...).
2. **doc.json.** Copy `jobs/storysutra-doc/2026-12-14-hampi-vijayanagara/doc.json` for structure only. Write a builder script in the scratchpad, as for the reference.
   - **Story:** 8 chapters on the master prompt's stages. The in-medias-res opening is the climax moment. Put the central question in the first 5 lines, curiosity at every chapter end, the reversal or strongest insight in the legacy chapter, and a comment question. The last line is the closing line in Hindi (rule 8).
   - **Lines:** 75-85 lines of 14-33 Hindi words in natural spoken Hindi (no heavy Sanskrit, few English words), about 14-16 min of narration. Add pronunciations.
   - **Visuals and packaging:** 2-4 characters with fixed visual tags (artistic reconstructions), 10-16 recurring places, 12-18 labels, five titles (65 characters at most before two hashtags) and the recommended one, 5-8 tags and the hashtags from the SEO data, the pinned comment, and 3 thumbnail concepts (exactly one `pick`).
   - **Check:** `python -m shorts.histdoc check` must pass, then `render`.
3. **Clips.**
   - Push the folder to the branch `docs/<date>-<slug>` (never to `main`: rule 7) and dispatch `videoexpress.yml` ONCE on that branch with `job_files` = the `ve_*.json` files and `publish` false.
   - QA one frame per clip straight from the raw links (never fetch the `videoexpress-out` branch). Remake only bad clips with `keep_clips`.
4. **Narration.**
   - Make 4 Videosly videos of about 20 lines each (each under 300 s): one segment per line with the clip as `{"media": "lib:<id>", "volume": 0.1}`, no `passage`, voice `hin-advait-male`, captions none, music none, `soundEffects` false, 16:9.
   - Upload each clip with `videosly_upload_media` from its raw link first.
   - `videosly_open_video` gives each scene's `durationSec`; save them in order as `durations.json`.
   - Wait for each mp4 (`downloadUrl`): these are the narration links.
5. **Film.**
   - `python -m shorts.histdoc film doc.json durations.json <links...>` writes `film.json`.
   - `python -m shorts.histdoc thumbs doc.json` draws the thumbnails; the picked version B becomes `thumbnail.jpg`. Look at all three.
   - Run `python -m shorts.docfilm check film.json` and push the folder to the same branch.
6. **Publish.**
   - Dispatch `docfilm.yml` on `main` with `film` = the film.json path, `film_ref` = the branch, and `yt_channel` storybook.
   - The workflow builds the film, runs the freeze gate, uploads it and records the upload on `main`.
   - Read `video_id` and `release` from the log. If the thumbnail is refused, verify the channel and run `docfilm.yml` with `thumbnail_for`.
   - If the upload hits `quotaExceeded`, dispatch `docfilm.yml` again the next day.
7. **Finish.** `python3 -m shorts.cleanup --outputs`, delete scratch MP4s, then `git reflog expire --expire=now --all && git prune --expire=now`. Summarize: topic, title, link, release (IST), hook and insight, sources with statuses, thumbnail, QA, anything skipped.


## Editor pass (owner, 22 Dec 2026)
Every script also goes through the Hindi documentary editor pass in `strategy/hindi-doc-editor-prompt.md` (plain Hindi, 20-second hook, labelled facts, no invented events) before the film is built.
