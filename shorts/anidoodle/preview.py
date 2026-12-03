"""Authoring preview for a chalkboard film: timing is ESTIMATED from the word counts (no TTS, no network), the film is staged into the pinned engine and stills are
rendered at the end of every narration scene (the finished state) and a second after each scene starts; a contact sheet PNG is written for inspection.

    python -m shorts.anidoodle.preview plan.json --lang en --out /tmp/pv
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw

from .. import outro
from ..plan import Plan
from . import engine


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("plan")
    ap.add_argument("--lang", default="en")
    ap.add_argument("--out", default="anidoodle_preview")
    a = ap.parse_args()
    plan = Plan.model_validate_json(Path(a.plan).read_text(encoding="utf-8"))
    script = plan.english if a.lang == "en" else plan.hindi
    script = outro.with_outro(script, a.lang)
    texts = [sc.text for sc in script.scenes]
    timeline, total = engine.estimate_timeline(texts, a.lang)
    timeline[-1] = (timeline[-1][0], max(timeline[-1][1], timeline[-1][0] + 5.0), timeline[-1][2])
    total = timeline[-1][1] + 0.5
    timing = engine.make_timing(timeline, total, a.lang)
    engine.stage(script.animation_pack, timing)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    shots = []
    for i, (s, e, _t) in enumerate(timeline):
        for tag, t in (("start", min(e - 0.1, s + 1.0)), ("end", e - 0.08)):
            f = int(t * engine.FPS)
            png = engine.still(script.animation_pack, f, out / f"s{i:02d}_{tag}.png")
            shots.append((f"scene {i + 1} {tag} ({t:.1f}s)", png))
    tw, th = 270, 480
    cols = 6
    rows = (len(shots) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tw, rows * (th + 18)), (20, 20, 20))
    d = ImageDraw.Draw(sheet)
    for n, (label, png) in enumerate(shots):
        im = Image.open(png).convert("RGB").resize((tw, th))
        x, y = (n % cols) * tw, (n // cols) * (th + 18)
        sheet.paste(im, (x, y + 18))
        d.text((x + 4, y + 3), label, fill=(255, 255, 255))
    sp = out / f"sheet_{a.lang}.png"
    sheet.save(sp)
    print(f"timing: {json.dumps([(round(s, 1), round(e, 1)) for s, e, _ in timeline])}\nsheet: {sp}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
