# JungleThumb AI, notes for Claude

- Run the tests after every change: `python -m pytest -q tests` (from this folder). They need no network and no model.
- No API key and no login may be added. The YouTube numbers use the repository's existing sign-in (`shorts/ytauth.py`) when its secrets are present.
- Never use a competitor's picture as material. Never add a claim to a headline that the script does not hold (`intelligence/prompt_generator.py` RULES: a rule needs its evidence pattern).
- `dry-run` pictures are test cards: never report them as generated pictures.
- For a film of this repository: `python3 episodes/scripts/thumb_script.py FILM_DIR script.md`, `python3 episodes/scripts/thumb_frames.py FILM_DIR RAW_DIR frames/`, then `main.py --script script.md --frames frames --language hi`. On GitHub: workflow `junglethumb.yml`.
- Look at the five results with your own eyes, choose two different ones for the two channels, and add them to `strategy/thumbnail-record.json` with `python3 -m shorts.scenethumb check`.
