# Quality report: Support and Resistance Explained (SAMPLE, 16 Dec 2026)

Overall: **NOT READY TO PUBLISH.** This is a sample package. Gates 1, 3, 4, 6 and 8 are open. Nothing was uploaded. (Updated after the owner allowed the data hosts: one source page was read and scene 5 now has a real chart.)

## READY SAMPLE (assembled 16 Dec 2026, `assemble.py`)
A full-length cut of the film from the real pieces: **5:39 (339 s), 1280x720 H.264/AAC, -14.0 LUFS, about 37 MB** (not kept in git, rule 41; sent in the chat).
- **Voice:** Videosly `hin-advait-male`, Hindi, 46 lines in two videos (178.9 s + 160.4 s). The first render of part B is not relevant here; both mp4s rendered on the first try.
- **Presenter:** four silent VideoExpress clips of one AI presenter (intro, monitor wall, serious close-up, smiling CTA). He does NOT lip-sync to the voice (the clips are silent shots with gestures). The four clips show a similar man but not identical framing and lighting; clip 1's side screens show a few garbled pseudo-letters.
- **Picture:** presenter in scenes 2, 3 (opening line), 6 (first two lines), 7, 8; charts (simulated, plus the real Nifty chart in scene 5) elsewhere, each with a slow zoom; Hindi subtitles burned in from the real line durations; labels for SUPPORT/RESISTANCE, breakout/rejection, the four mistakes and the five recap points; the Hindi disclaimer on screen for the whole film; a quiet synthesized pad under the voice.
- **Checked:** duration, size, loudness, frames at nine points (labels, subtitles, charts and the presenter render correctly). **Not checked:** Hindi pronunciation of the English terms (no native listener), lip-sync (none), exact subtitle timing against speech by ear (timings come from Videosly's scene lengths).
- **Not the brief yet:** 5:39 instead of 10:00 (the script is 888 words); no pan/zoom animation on the candles themselves (the charts are stills with a slow zoom and a fade-in); the pad is a placeholder, not designed music.

## What exists (verified by running it)
- `make_real_chart.py`: scene 5, a REAL Nifty 50 daily chart (24 Mar to 30 Sep 2025, a completed period, 130 candles) from Yahoo Finance ^NSEI, with the zones found by a fixed rule (5 pivot highs in 25,079-25,246; 6 pivot lows in 24,338-24,588); it is a third-party copy of NSE data and was not cross-checked with the NSE file.
- `make_charts.py`: four SIMULATED chart images (`charts/`) and their CSVs (`chart_data/`), reproducible (seeded), every picture watermarked "SIMULATED DATA - for education only". The charts were looked at: the hook chart turns back at the resistance line three times; the support chart shows four reactions in the zone with one wick below it; the resistance chart shows a breakout (strong close, rising volume) beside a rejection (upper wick, close inside, fading volume); the mistakes chart contrasts 13 lines with two zones.
- `make_sample_video.py`: a **28 s silent 720p MP4** (scene 1 hook, 20 s, with the Hindi subtitles burned in, then the scene-2 label card, 8 s). Checked: 1280x720, 28.0 s, frames inspected (subtitles and Devanagari render correctly). Not kept in git (rule 41); sent in the chat.
- `script.md` (888 Hindi words), `storyboard.json`, `captions.srt` (46 captions, ESTIMATED timings), `visual_prompts.md`, `videoexpress_brief.md`, `youtube_metadata.md`, `thumbnail_prompt.md`, `thumbnail_sample.jpg`, `research.md`, `sources.json`.

## Gates
| Gate | Status | Why |
|---|---|---|
| 1 Research verification | **OPEN** | One source page read (Zerodha Varsity ch. 11): C1, C2 (weakly), C3 and the stop-loss part of C5 are PARTIALLY VERIFIED; C4 (close and volume confirm a breakout) and position sizing are UNVERIFIED; a second independent source is needed for every point. investopedia.com refused the fetch and nseindia.com returned no data. |
| 2 Financial concept accuracy | OPEN | Standard teaching points, written with hedges ("a common explanation", "not a rule", "a supporting signal"); needs a finance-literate reviewer after Gate 1. |
| 3 Hindi quality | OPEN (voice now exists: needs a native listener) | Written by the model; needs a native-Hindi review and a pronunciation check of the English terms. Known gap: the script is 888 Hindi words, about 6.7 min of speech at ~2.2 words/s, so the 10:00 target needs about 3.5 min of pauses and chart animation or roughly 400 more words. |
| 4 Chart accuracy | PARTIAL | Simulated charts are labelled and reproducible. Scene 5's real chart uses Yahoo Finance data (third-party): cross-check the candles against the official NSE file before publishing. |
| 5 Originality / copyright | PASS (sample) | Original script and charts; no third-party footage or text copied. Re-check once real sources are read (paraphrase only). |
| 6 Audio/video quality | PARTIAL | Ready sample exists: -14.0 LUFS, frames checked, subtitles legible. Open: no lip-sync, presenter consistency, placeholder music, 5:39 not 10:00. |
| 7 Regulatory / disclosure | PARTIAL | The Hindi disclaimer is in the script, metadata and sample frames; no recommendations, calls, broker links or affiliate content. The channel's SEBI position (education only, no advisory) still needs an owner/legal review. |
| 8 Human editorial approval | **OPEN** | Required before any upload. |

## Decisions for the owner
- Presenter gender and voice (script assumes a male presenter; voice `hin-advait-male` is a suggestion).
- Provide a second source and the official NSE data (investopedia.com and nseindia.com were not usable even after the host change).
- Add a TradeSmart India channel rule to CLAUDE.md through a pull request (rule 50 limits daily posting to the Rasoi ke Nuskhe and Rupkothar channels); until then nothing is scheduled or published.
- SEO data for the tags (seo-research.yml, hl=hi gl=IN) has not been run: tags in the metadata are drafts.
