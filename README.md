# Faceless YouTube channels, produced with Claude and VideoExpress

Claude researches and writes; every video is made in VideoExpress and published by GitHub Actions.

- **How the work is done**: `CLAUDE.md` (standing rules), `shorts/DAILY_RUN.md` (the daily run), `shorts/videoexpress/STORYBOARD.md` (how every video is made: storyboard jobs, narration, music, labels, recipes).
- **Pipeline** (`shorts/videoexpress/`, workflow `videoexpress.yml`): a storyboard job (6 scenes: picture prompt, video prompt, narration, label) drives a signed-in VideoExpress session in headless Chromium: image, then image-to-video, clip by clip; the repository's own
  narrator (Chatterbox, `shorts/tts.py`) is spoken first so each clip is exactly as long as its line; ffmpeg joins the clips and mixes narration, ambient sound, original music (`shorts/music.py`), subtitles and on-screen labels; the upload carries YouTube's AI-content label and a spaced release slot.
- **Research** (`shorts/runbrief.py`, `shorts/edu/`, `shorts/viral.py`, `shorts/seo.py`, `shorts/channel_trends.py`, `shorts/patterns.py`, `strategy/`): channel check, educational mix, viral digest, SEO phrases, learnings, milestones (`reports/`).
- **Publishing** (`shorts/upload.py`, `shorts/pending.py`, `shorts/schedule.py`, `shorts/ytauth.py`, workflows `flush-queue.yml`, `oauth-callback.yml`, `ytauth.yml`; sign-in guide `docs/oauth-mobile.md`).
- **Narration libraries** (kept): `shorts/tts.py`, `shorts/voicelab_more.py`, `shorts/voicelab_parler.py`, `videos/voicelab_more/`, `shorts/music.py`, `assets/music/`.

Tests: `python -m pytest -q tests`. Secrets and variables are listed in `shorts/README.md`.
