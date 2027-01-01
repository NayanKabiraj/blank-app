"""Turns a film folder (narration.json + make_clips.py) into the Markdown script JungleThumb reads: each line with the pictures shown over it.   thumb_script.py FILM_DIR OUT.md"""
import json, runpy, sys
from pathlib import Path
D = Path(sys.argv[1]); N = json.loads((D / "narration.json").read_text()); P = {}
for r in runpy.run_path(str(D / "make_clips.py"))["SHOTS"].strip().splitlines():
    if "|" in r: i, pic, *_ = [x.strip() for x in r.split("|")]; P[i] = pic.replace("@@", "").strip()
L = [f"# {N['title']}", ""]
for l in N["lines"]: L += [l["text"], *[f"Picture: {P[s]}" for s in l["shots"] if s in P], ""]
Path(sys.argv[2]).write_text("\n".join(L), encoding="utf-8"); print(len(N["lines"]), "lines")
