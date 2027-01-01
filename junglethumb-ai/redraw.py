"""Draws single ideas again, several tries each, and letters them: for choosing by eye.

    python redraw.py --script script.md --brief brief.json --animal leopard --location "Rudraprayag, India" --language hi --ideas 2,3 --tries 3 --out output/redraw [--seed 50]
"""
import argparse
import json
from pathlib import Path

import cv2

import settings
from analysis.animal_detection import look
from analysis.scoring import score
from analysis.tools import load
from generation.image_generator import backend
from intelligence import creative_director, story_extractor
from rendering.export import save
from rendering.thumbnail_composer import compose
from research.text_research import choose


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for k, d in (("script", None), ("brief", None), ("animal", ""), ("location", ""), ("language", "en"), ("ideas", "1,2,3,4,5"), ("out", "output/redraw"), ("title", "x"), ("backend", "auto")):
        p.add_argument(f"--{k}", default=d, required=d is None)
    p.add_argument("--tries", type=int, default=3)
    p.add_argument("--seed", type=int, default=50)
    a = p.parse_args()
    cfg = settings.load(**{"language": a.language, "generation.backend": a.backend})
    cfg["analysis"]["ocr"] = False
    b = json.loads(Path(a.brief).read_text(encoding="utf-8"))
    num = lambda k: {int(i): v for i, v in b.get(k, {}).items()}
    story = story_extractor.extract(a.title, Path(a.script).read_text(encoding="utf-8"), a.animal, a.location)
    cons = creative_director.concepts(story, cfg, num("promises"), num("pictures"))
    w, tools, gen = choose(story, {}, cfg["language"], b.get("words")), load(cfg), backend(cfg)
    for c in [c for c in cons if str(c["concept"]) in a.ideas.split(",")]:
        c["words"] = {**w, **num("words_for").get(c["concept"], {})}
        c["look"] = b.get("look", "poster")
        for k in range(a.tries):
            im, src = gen.make(c, 0, a.seed + k, [])
            save(im, Path(a.out) / "plain" / f"{c['concept']}_{a.seed + k}.jpg", 95)
            seen = look(im, tools.det, tools.clip, story["animal"])
            out, pic, made = compose(im, c, seen, settings.at(cfg["fonts_dir"]), cfg["language"], set())
            s = score(out, pic, c, seen, made, tools.clip, cfg, im.shape[:2])
            f = save(out, Path(a.out) / f"{c['concept']}_{a.seed + k}.jpg")
            print(f.name, s["total"], "; ".join(s["problems"]), flush=True)


if __name__ == "__main__":
    main()
