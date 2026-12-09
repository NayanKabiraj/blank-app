# shorts/ - research, narration, publishing and the VideoExpress pipeline

| Area | Files |
|---|---|
| VideoExpress pipeline | `videoexpress/` (`runner.py` browser flow, `plan.py` job lint, `recipe.py` recipes, `publish.py` upload, `STORYBOARD.md` the rules, `examples/` sample jobs) |
| Narration and music | `tts.py` (Chatterbox "calm", Piper, edge), `music.py` (original code-made tracks), `voicelab_more.py`, `voicelab_parler.py` |
| Research | `runbrief.py`, `edu/`, `niches.py`, `viral.py`, `seo.py`, `channel_trends.py`, `patterns.py`, `strategy.py`, `experiments.py`, `mythology.py`, `progress.py`, `storycheck.py` |
| Publishing | `upload.py`, `pending.py`, `schedule.py`, `ytauth.py`, `check_video.py`, `cleanup.py`, `config.py`, `videosly.py` |
| Task files | `DAILY_RUN.md`, `WEEKLY_RESEARCH.md`, `VIDEOSLY_HORROR_TASK.md` |

## Secrets and variables (GitHub: Settings > Secrets and variables > Actions)
- `USERVE`, `PASSVE`: the VideoExpress account e-mail and password (the signed-in session is cached between runs).
- `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN`: Google OAuth client and the CuriousLoop token; the ScaryStories and StorySutra tokens are stored encrypted in `data/yt_token_<channel>.enc` (`docs/oauth-mobile.md`).
- Optional variables: `YT_SCHEDULE` (`waking`, `even`, `off`), `TTS_ENGINE` (default `chatterbox`), `KEEP_DAYS`.

## Local setup
`pip install -r shorts/requirements.txt`, then `python -m pytest -q tests`. The browser flow needs Playwright (`pip install playwright && python -m playwright install chromium`) and runs in `videoexpress.yml`; the narrator needs torch + chatterbox-tts (installed by that workflow).
