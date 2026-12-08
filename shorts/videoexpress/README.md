# VideoExpress two-character videos (GitHub pipeline)

Implements the "VideoExpress Two-Character Video Agent" system prompt (owner request, 8 Dec 2026) as a job file + a GitHub Actions workflow. Videos made here are a separate product from the clay/storybook channel videos and are not uploaded to YouTube by this workflow.

## What is built
| piece | file | status |
|---|---|---|
| job schema, validation, prompt lint (sections 0, 4-7 of the prompt: ratio 9:16 or 16:9, 10 s or 30 s = 1 or 3 scenes, identity tags word for word, word counts, no labels/bullets/timestamps/negative lists/boosters, dialogue <= 20 words per clip, transition types) | `plan.py`, tests `tests/test_videoexpress.py` | tested |
| browser runner (Playwright): reuses the signed-in session, sets ratio and Consistent Character references, switches enhancement/creative/advanced/public-gallery off, makes each image then each video, assembles in My AI Videos, Auto Align, save, export, download | `runner.py`, `selectors.json` | **UNTESTED against the live site** |
| workflow | `.github/workflows/videoexpress.yml` | dry run (validate) works; the browser run is untested |
| example job (Monkey and the Crocodile, 30 s, 9:16, three scenes with match-on-action and camera-move-bridge joins) | `examples/two_character_job.json` | validates; not yet run |

## How to use
1. Write a job (Claude does this in chat, following the prompt): `title`, `ratio`, `length`, the two `characters` (name, fixed identity `tag`, `image` path in the repo or a public URL) and one `scenes` entry per 10 s with `image_prompt`, `video_prompt` and, between scenes, a `transition`.
2. Validate: `python -m shorts.videoexpress validate job.json` or run the workflow with `dry_run` = true (default).
3. Real run: add the repository secrets `USERVE` (the account e-mail) and `PASSVE` (its password); the runner signs in with them on every run, so nothing expires. If the account uses 2FA or a CAPTCHA appears, use `VIDEOEXPRESS_STORAGE_STATE` instead (a session export from `playwright codegen --save-storage=state.json https://app.videoexpress.ai/`). Then run the workflow with `dry_run` = false. The exported MP4 and a screenshot of every step are uploaded as the artifact `videoexpress-output`.

## Limits and rules kept
- It types the e-mail and password only from the secrets USERVE and PASSVE (never logged; the login screenshot masks inputs) and stops (exit 4, "BLOCKED") at 2FA, a CAPTCHA, a failed login, an upgrade or purchase prompt. It never buys, deletes, publishes to the gallery or shares.
- The session export is a credential: it lives only in the repository secret, is written to a temp file for the run and removed afterwards; never commit it.
- The prompt asked for a visible browser; GitHub runners are headless, so the workflow runs Chromium headless. If VideoExpress blocks headless sessions or its terms forbid automation, use the prompt in a session with a visible browser instead.
- Locators in `selectors.json` are placeholders from the prompt's wording. The first real run (use a 10 s, one-scene job) is a calibration run: fix the locators from the screenshots, then run a 30 s job.
- Nothing here claims a video was made: success means the workflow printed `EXPORTED:` and the MP4 exists in the artifact.
