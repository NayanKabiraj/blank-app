"""VideoExpress two-character video pipeline (owner request, 8 Dec 2026): the workflow of the "VideoExpress Two-Character Video Agent" system prompt as a GitHub Actions job.

A job file (`job.json`, written by Claude following the prompt's sections 4-7) holds the two characters, the scenes and every image and video prompt. `plan.py` validates and lints it
(ratio, length, identity tags, word counts, banned prompt habits); `runner.py` drives the owner's signed-in VideoExpress account in a browser (Playwright) and exports the MP4.
STATUS: the browser steps were written from the prompt's UI wording and are UNTESTED against the live site; run the workflow with dry_run=false once and calibrate `selectors.json` from the screenshots it uploads.
"""
