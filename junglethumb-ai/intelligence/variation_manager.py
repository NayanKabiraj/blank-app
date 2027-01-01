"""Makes the five thumbnails. A weak one gets up to three more tries, the good ones are left alone, and every try is kept in the database."""
import traceback

import cv2
import numpy as np

from analysis.animal_detection import look
from analysis.composition_analysis import grid, layout_like
from analysis.scoring import score
from rendering.export import save
from rendering.thumbnail_composer import compose
from settings import at, log

FIX = {"no animal": "the whole animal clearly visible", "looks like": "exactly the right species, correct coat", "weak focal": "one clear subject against a plain dark background", "clutter": "simple uncluttered background",
       "people": "nobody in the picture", "anatomy": "correct natural anatomy, four legs, one head", "one side": "both the animal and the person fully visible", "cut off": "the whole head inside the frame"}


def fitting(c: dict, vec, clip, used: set) -> str:
    """The headline that says what this picture shows, among those the script supports and no other thumbnail has."""
    p = clip.choose(vec, [f"a painting of {s}" for _, s in c["headlines"]])
    order = [int(i) for i in p.argsort()[::-1]]
    free = [i for i in order if c["headlines"][i][0] not in used] or order
    plain = [i for i in free if c["headlines"][i][1].startswith(("a big cat", "a dangerous", f"a {c.get('animal', '')} in a", "a leopard", "a tiger"))]
    i = free[0] if p[free[0]] > .15 * p.max() or not plain else plain[0]      # when the right words are taken, neutral words are better than wrong ones ("on the roof" over a bridge)
    return c["headlines"][i][0]


def improve(c: dict, problems: list[str]) -> None:
    for p in problems:
        for k, words in FIX.items():
            if k in p and words not in c["prompt"]:
                c["prompt"] = f"{words}. {c['prompt']}"
                c["what"] = f"{c['what'].rstrip('. ')}, {words}" if words not in c["what"] else c["what"]


def run(pid: int, cons: list[dict], gen, tools, cfg: dict, folder, db, animal: str, earlier: list | None = None, tell=lambda f, s: None) -> tuple[list[dict], list[str]]:
    lg, done, errors, taken = log(), [], [], set()
    base = 1000 * pid + 7
    for n, c in enumerate(cons):
        best, tries = None, 0
        for k in range(cfg["max_retries"] + 1):
            tell((n + k / (cfg["max_retries"] + 1)) / len(cons), f"thumbnail {c['concept']} of {len(cons)}: {c['name']}" + (f", try {k + 1}" if k else ""))
            seed = base + 100 * c["concept"] + k
            row = {"project_id": pid, "concept": c["concept"], "name": c["name"], "attempt": k, "prompt": c["prompt"], "negative": c["negative"], "seed": seed, "backend": gen.name, "headline": c["headline"]}
            tries += 1
            try:
                im, source = gen.make(c, k, seed, [d["pick"] for d in done if d.get("pick")])
                seen = look(im, tools.det, tools.clip, animal)
                c["headline"] = row["headline"] = fitting(c, tools.clip.images([im])[0], tools.clip, {d["headline"] for d in done})
                final, pic, made = compose(im, c, seen, at(cfg["fonts_dir"]), cfg["language"], taken, k)
                s = score(final, pic, c, seen, made, tools.clip, cfg, im.shape[:2])
                g, vec = grid(pic), s.pop("vec")
                for d in done:
                    a, b = float(vec @ d["vec"]), layout_like(g, d["grid"])
                    if a > cfg["analysis"]["similarity_threshold"] or b > cfg["analysis"]["layout_threshold"] + .15:
                        s["problems"].append(f"too much like thumbnail {d['concept']} (content {a:.2f}, layout {b:.2f})")
                for r in earlier or []:
                    b = layout_like(g, r["grid"])
                    if b > cfg["analysis"]["layout_threshold"]:
                        s["problems"].append(f"too much like the earlier thumbnail '{r['name']}' (layout {b:.2f})")
                f = save(final, folder / f"concept_{c['concept']}_try{k}.jpg")
                bg = save(pic, folder / "backgrounds" / f"concept_{c['concept']}_try{k}.jpg")
            except Exception as e:                           # one idea that fails must not stop the other four
                lg.warning("thumbnail %s try %s failed: %s", c["concept"], k + 1, e)
                lg.debug(traceback.format_exc())
                db.put("thumbnails", {**row, "state": "error", "problems": [f"{type(e).__name__}: {e}"]})
                errors.append(f"{c['name']}, try {k + 1}: {e}")
                continue
            d = {**row, "source": source, "background": str(bg), "path": str(f), "metrics": {"measured": s["measured"], "judged": s["judged"]}, "scores": s["parts"], "total": s["total"], "problems": s["problems"]}
            db.put("thumbnails", {**d, "state": "tried"})
            d |= {"vec": vec, "grid": g, "pick": c.get("_pick"), "spot": made["text_spot"], "fact": c["fact"], "note": c["note"]}
            if best is None or (len(d["problems"]), -d["total"]) < (len(best["problems"]), -best["total"]):
                best = d
            if not s["problems"] and s["total"] >= cfg["scoring"]["pass_score"]:
                break
            improve(c, s["problems"])
        if best is None:
            errors.append(f"{c['name']}: no picture after {tries} tries")
            continue
        taken.add(best["spot"])
        done.append(best)
        db.change("thumbnails", {"project_id": pid, "concept": c["concept"], "attempt": best["attempt"]}, state="chosen" if not best["problems"] else "chosen with remarks")
    for r, d in enumerate(sorted(done, key=lambda d: (min(len(d["problems"]), 1), -d["total"])), 1):
        d["rank"] = r
        db.change("thumbnails", {"project_id": pid, "concept": d["concept"], "attempt": d["attempt"]}, rank=r)
    return sorted(done, key=lambda d: d["rank"]), errors


def record(path) -> list[dict]:
    """Earlier thumbnails of the channel (16x9 copies), so a new one never repeats an old layout."""
    import json
    f = at(path)
    if not f.exists():
        return []
    out = []
    for r in json.loads(f.read_text(encoding="utf-8")):
        g = np.array(r["small"], np.float32).reshape(9, 16, 3)
        out.append({"name": r["name"], "grid": g - g.mean(axis=1, keepdims=True)})
    return out
