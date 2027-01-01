"""Scores out of 100. Each part says whether it was measured in the picture or judged by a model. None of it predicts click-through rate."""
import cv2
import numpy as np

from analysis.clip_analysis import feelings
from analysis.color_analysis import colours
from analysis.composition_analysis import composition

MEASURED = ("subject_visibility", "contrast_colours", "composition", "mobile_readability", "text_readability")
JUDGED = ("emotional_impact", "story_relevance")
up = lambda v, lo, hi: float(np.clip((v - lo) / (hi - lo), 0, 1))


def light(im) -> np.ndarray:
    x = im.astype(np.float32) / 255
    x = np.where(x <= .03928, x / 12.92, ((x + .055) / 1.055) ** 2.4)
    return x @ np.array([.0722, .7152, .2126], np.float32)


def text_contrast(im, tb) -> float:
    """Contrast ratio (WCAG) between the letters and what is directly around them."""
    h, w = im.shape[:2]
    l = light(im[int(tb[1] * h):int(tb[3] * h), int(tb[0] * w):int(tb[2] * w)])
    return float((np.percentile(l, 90) + .05) / (np.percentile(l, 15) + .05))


def score(final, picture, c, seen, made, clip, cfg, source_size) -> dict:
    col, com = colours(final), composition(picture, made["box"])
    phone = cv2.resize(final, (168, 94), interpolation=cv2.INTER_AREA)
    pc, tb = colours(phone), made["text_box"]
    v = clip.images([picture])[0]
    feel = feelings(clip, v)
    want = clip.text([c["what"]])[0]
    sim = float(v @ want)
    tc, th = text_contrast(final, tb), made.get("letter") or (tb[3] - tb[1]) / (2 if len(c["headline"].split()) > 2 else 1)
    b, lo, hi = made["box"], *c["size"]
    size = (b[2] - b[0]) * (b[3] - b[1]) if b else 0
    if c["concept"] == 5:
        vis = .5 * up(com["focal_strength"], .3, .75) + .5 * (seen["animals"] == 0)
    else:
        fits = 1 - min(abs(np.log((size + 1e-3) / (lo + 1e-3))) if size < lo else abs(np.log((size + 1e-3) / (hi * 1.6))) if size > hi * 1.6 else 0, 1)
        face = seen["face_visible"] if c["concept"] in (1, 3) else max(seen["silhouette"], seen["face_visible"], .6)
        vis = (.5 * fits + .3 * face + .2 * seen["right_animal"]) if b else 0.0
    parts = {
        "subject_visibility": vis,
        "emotional_impact": .4 * feel["tension"] + .3 * feel["mystery"] + .3 * feel["cinematic"],
        "contrast_colours": .6 * up(col["contrast"], .35, .8) + .4 * up(col["saturation"], .15, .5),
        "composition": .4 * (1 - up(com["thirds_distance"], .05, .25)) + .3 * (1 - up(com["complexity"], .12, .3)) + .3 * up(com["negative_space"], .05, .4),
        "mobile_readability": .5 * up(pc["contrast"], .35, .75) + .5 * up(th, .09, .17),
        "story_relevance": up(sim, .16, .32),
        "text_readability": .6 * up(tc, 3, 9) + .4 * (1 - min(made["text_covers_subject"] * 2, 1)),
    }
    w = cfg["scoring"]
    pts = {k: round(float(x) * w[k], 1) for k, x in parts.items()}
    bad = []
    if com["focal_strength"] < .35:
        bad.append("weak focal point")
    if tc < 4.5:
        bad.append("poor text contrast")
    if c["concept"] != 5 and not b:
        bad.append("no animal was found in the picture")
    if c["concept"] != 5 and b and not seen["right_animal"]:
        bad.append(f"the animal looks like a {seen['main']['species']}, not the right one")
    if c["concept"] == 5 and seen["animals"]:
        bad.append("an animal is in a picture that should only show traces")
    if c["concept"] == 1 and b and seen["face_visible"] < .55:
        bad.append("the face is not visible in a close-up")
    if c["concept"] == 5 and float(clip.choose(v, ["a painting of an empty landscape with mountains", "a painting of a village", f"a painting of {c['what']}"])[2]) < .5:
        bad.append("the trace the story speaks of is not visible")
    if c["concept"] in (1, 2, 4) and seen["people"] > (0 if c["concept"] == 1 else 2):
        bad.append("people in a picture that should show only the animal")
    if c["concept"] == 3 and not c["note"] and not seen["people"] and seen["animals"] < 2:
        bad.append("only one side of the meeting is visible")
    if b and made["text_covers_subject"] > .55:
        bad.append("the headline covers the animal")
    if "top" in seen["touches"] and c["concept"] in (2, 3, 4):
        bad.append("the animal's head may be cut off")
    if (tb[2] - tb[0]) * (tb[3] - tb[1]) > (.5 if c.get("words") else .38) or len(c["headline"].split()) > 5:
        bad.append("too much text")
    if com["complexity"] > .3:
        bad.append("visual clutter")
    if min(source_size) < 400:
        bad.append("the source picture is small")
    if feel["intact"] < .12 and c["concept"] in (1, 3):
        bad.append("the anatomy looks wrong")
    return {"total": round(sum(pts.values()), 1), "parts": pts, "measured": {**col, **com, "subject_size": round(size, 3), "text_contrast": round(tc, 1), "phone_contrast": pc["contrast"], "animals": seen["animals"], "people": seen["people"],
            "face_visible": seen["face_visible"]}, "judged": {**feel, "story_similarity": round(sim, 3)}, "problems": bad, "vec": v}
