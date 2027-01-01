"""Measures every competitor thumbnail, groups the looks and says in plain numbers what the stronger ones share."""
import statistics as st

from analysis.clip_analysis import feelings, groups
from analysis.color_analysis import bars, colours, read
from analysis.composition_analysis import composition, grid, layout_like
from analysis.animal_detection import look
from settings import log


def analyse(videos: list[dict], tools, animal: str) -> dict:
    lg, rows = log(), []
    for v in videos:
        if not v.get("thumb_path"):
            continue
        try:
            im = bars(read(v["thumb_path"]))
        except ValueError as e:
            lg.warning("%s", e)
            continue
        s = look(im, tools.det, tools.clip, animal)
        v["features"] = {**colours(im), **composition(im, s["main"]["box"] if s["main"] else None), "animals": s["animals"], "people": s["people"], "subject_size": s["size"],
                         "face_visible": s["face_visible"], "text": tools.ocr.find(im) if tools.ocr else None}
        rows.append((v, im))
    if not rows:
        return {"measured": 0, "note": "no competitor thumbnail could be measured", "styles": [], "patterns": {}, "advice": []}
    vec = tools.clip.images([im for _, im in rows])
    for (v, _), g, f in zip(rows, groups(vec), vec):
        v["style"] = int(g)
        v["features"]["feelings"] = feelings(tools.clip, f)
    grids = [grid(im) for _, im in rows]
    twins = [[rows[i][0]["video_id"], rows[j][0]["video_id"]] for i in range(len(rows)) for j in range(i) if float(vec[i] @ vec[j]) > .93 or layout_like(grids[i], grids[j]) > .85]
    known = sorted([v for v, _ in rows if v.get("relative") is not None], key=lambda v: -v["relative"])
    top, rest = known[:max(3, len(known) // 3)], known[max(3, len(known) // 3):]
    get = {"brightness": lambda f: f["brightness"], "contrast": lambda f: f["contrast"], "warmth": lambda f: f["warmth"], "saturation": lambda f: f["saturation"], "subject size": lambda f: f["subject_size"],
           "people": lambda f: f["people"], "clutter": lambda f: f["complexity"], "text coverage": lambda f: (f["text"] or {}).get("coverage", 0), "face visible": lambda f: f["face_visible"]}
    pat = {k: {"stronger": round(st.median(g(v["features"]) for v in top), 3), "others": round(st.median(g(v["features"]) for v in rest), 3) if rest else None} for k, g in get.items()} if top else {}
    styles = []
    for g in sorted({v["style"] for v, _ in rows}):
        m = [v for v, _ in rows if v["style"] == g]
        styles.append({"style": g, "count": len(m), "median_relative": round(st.median([v["relative"] for v in m if v.get("relative") is not None] or [0]), 2), "examples": [v["video_id"] for v in m[:4]],
                       "brightness": round(st.mean(v["features"]["brightness"] for v in m), 2), "warmth": round(st.mean(v["features"]["warmth"] for v in m), 2), "text": round(st.mean((v["features"]["text"] or {}).get("coverage", 0) for v in m), 3)})
    adv = [f"{k}: the stronger third has {p['stronger']}, the others {p['others']}" for k, p in pat.items() if p["others"] is not None and abs(p["stronger"] - p["others"]) > .15 * max(abs(p["others"]), .05)]
    return {"measured": len(rows), "styles": styles, "patterns": pat, "near_duplicates": twins[:20], "advice": adv,
            "note": f"{len(rows)} thumbnails, a small sample: these are differences seen here, not causes, and views are not click-through rate"}
