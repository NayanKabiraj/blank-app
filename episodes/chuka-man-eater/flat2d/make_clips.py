"""2D redesign of the Chuka film (owner, 31 Dec 2026): the same shots as film/make_clips.py, drawn flat with ink outlines. python3 make_clips.py JOB id [id ...]"""
import json, re, runpy, sys
from pathlib import Path
D = Path(__file__).parent
ST = ("Two-dimensional hand-drawn graphic novel illustration in motion for a serious historical thriller for adults: bold black ink outlines, flat areas of colour in few tones, "
      "hatched ink shadows, layered flat background like a printed page, muted earthy palette of ochre, olive green, slate blue and burnt orange, tense and grave mood. "
      "Setting: Himalayan foothills of Kumaon, India, 1930s, only tall sal trees, oaks and pines on steep hills.")
END = {"EN": "Realistic adult body proportions, normal head size, small natural eyes, grave lined faces drawn in ink. Not a children's cartoon, no big eyes, no 3D render, no photograph, no realistic skin or fur texture. No text, no speech bubbles, no border, no blood, no gore.",
       "KID": "Realistic child, natural proportions, thin serious face, warm wool clothes, drawn in ink. No big eyes, no 3D render, no photograph. No text, no border.",
       "WILD": "Realistic animal and landscape proportions, drawn in ink with flat colour. No 3D render, no photograph, no realistic fur texture. No text, no border."}
F = runpy.run_path(str(D.parent / "film/make_clips.py"))


def build():
    P, L = F["build"](); out = []
    for p in P:
        t = p["prompt"].replace(F["ST"], ST)
        for k in END: t = t.replace(F[k], END[k])
        assert ST in t and any(e in t for e in END.values()), p["name"]
        out.append({**p, "name": p["name"].replace("ChukaF_", "Chuka2_"), "prompt": t})
    return out, L


if __name__ == "__main__":
    P, _ = build(); ids = sys.argv[2:]
    ps = [{k: p[k] for k in ("name", "prompt", "seconds")} for p in P if not ids or p["name"][7:] in ids]
    (D / f"clips_{sys.argv[1]}.json").write_text(json.dumps({"title": "Chuka 2D", "kind": "t2v", "ratio": "16:9", "enhance": False, "prompts": ps}, ensure_ascii=False, indent=1)); print(len(ps))
