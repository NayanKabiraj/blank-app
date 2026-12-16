# Quality report: Support and Resistance Explained (SAMPLE, 16 Dec 2026)

Overall: **NOT READY TO PUBLISH.** This is a sample package. Gates 1, 3, 4 (scene 5), 6 and 8 are open. Nothing was uploaded.

## What exists (verified by running it)
- `make_charts.py`: four SIMULATED chart images (`charts/`) and their CSVs (`chart_data/`), reproducible (seeded), every picture watermarked "SIMULATED DATA - for education only". The charts were looked at: the hook chart turns back at the resistance line three times; the support chart shows four reactions in the zone with one wick below it; the resistance chart shows a breakout (strong close, rising volume) beside a rejection (upper wick, close inside, fading volume); the mistakes chart contrasts 13 lines with two zones.
- `make_sample_video.py`: a **28 s silent 720p MP4** (scene 1 hook, 20 s, with the Hindi subtitles burned in, then the scene-2 label card, 8 s). Checked: 1280x720, 28.0 s, frames inspected (subtitles and Devanagari render correctly). Not kept in git (rule 41); sent in the chat.
- `script.md` (836 Hindi words), `storyboard.json`, `captions.srt` (37 captions, ESTIMATED timings), `visual_prompts.md`, `videoexpress_brief.md`, `youtube_metadata.md`, `thumbnail_prompt.md`, `thumbnail_sample.jpg`, `research.md`, `sources.json`.

## Gates
| Gate | Status | Why |
|---|---|---|
| 1 Research verification | **OPEN** | No source page was opened: zerodha.com, investopedia.com, nseindia.com and finance.yahoo.com were blocked in the session. Every claim is UNVERIFIED (sources.json). |
| 2 Financial concept accuracy | OPEN | Standard teaching points, written with hedges ("a common explanation", "not a rule", "a supporting signal"); needs a finance-literate reviewer after Gate 1. |
| 3 Hindi quality | OPEN | Written by the model; needs a native-Hindi review and a pronunciation check of the English terms. Known gap: the script is 836 words, about 6.3 min of speech at ~2.2 words/s, so the 10:00 target needs about 3.5 min of pauses and chart animation or roughly 400 more words. |
| 4 Chart accuracy | PARTIAL | Simulated charts are labelled and reproducible. Scene 5 needs a verified NSE/BSE chart: NOT AVAILABLE (blocked host); its script is a template with [placeholders]. |
| 5 Originality / copyright | PASS (sample) | Original script and charts; no third-party footage or text copied. Re-check once real sources are read (paraphrase only). |
| 6 Audio/video quality | OPEN | No voiceover, presenter or music exists; the sample is silent. Loudness, sync and subtitle timing cannot be checked yet. |
| 7 Regulatory / disclosure | PARTIAL | The Hindi disclaimer is in the script, metadata and sample frames; no recommendations, calls, broker links or affiliate content. The channel's SEBI position (education only, no advisory) still needs an owner/legal review. |
| 8 Human editorial approval | **OPEN** | Required before any upload. |

## Decisions for the owner
- Presenter gender and voice (script assumes a male presenter; voice `hin-advait-male` is a suggestion).
- Allow the data hosts (NSE or a data source) so scene 5 can use a real chart, and the source hosts so Gate 1 can be passed.
- Add a TradeSmart India channel rule to CLAUDE.md through a pull request (rule 50 limits daily posting to the Rasoi ke Nuskhe and Rupkothar channels); until then nothing is scheduled or published.
- SEO data for the tags (seo-research.yml, hl=hi gl=IN) has not been run: tags in the metadata are drafts.
