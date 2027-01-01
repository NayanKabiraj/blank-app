"""Crops, grades and letters one thumbnail. The headline goes where nothing important is."""
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

from analysis.composition_analysis import saliency
from rendering.color_grading import grade
from rendering.typography import CLOCK, H, W, block


def fit(im: np.ndarray, box, concept: int, side: str) -> tuple[np.ndarray, tuple, list | None]:
    """A 16:9 crop. A small subject is brought closer (never beyond what the pixels allow) and set off centre."""
    h, w = im.shape[:2]
    cw, ch = (w, w * 9 / 16) if w * 9 <= h * 16 else (h * 16 / 9, h)
    x0, y0 = (w - cw) / 2, (h - ch) / 2
    if box is not None and concept in (3, 4, 1):
        bh, bw = (box[3] - box[1]) * h, (box[2] - box[0]) * w
        z = min(max(bh / (1.1 if concept == 1 else .72), bw / (.9 if concept == 1 else .62) * 9 / 16, ch * (.45 if concept == 1 else .62)), ch)
        cw, ch = z * 16 / 9, z
        cx = (box[0] + box[2]) / 2 * w
        x0 = min(max(cx - cw * (.64 if side == "left" else .36 if side == "right" else .5), 0), w - cw)
        y0 = min(max((box[1] + box[3]) / 2 * h - ch * .54, 0), h - ch)
    out = cv2.resize(im[int(y0):int(y0 + ch), int(x0):int(x0 + cw)], (W, H), interpolation=cv2.INTER_AREA if cw > W else cv2.INTER_LANCZOS4)
    to = lambda b: [min(max((b[0] * w - x0) / cw, 0), 1), min(max((b[1] * h - y0) / ch, 0), 1), min(max((b[2] * w - x0) / cw, 0), 1), min(max((b[3] * h - y0) / ch, 0), 1)]
    return out, to, to(box) if box is not None else None


def over(a, b) -> float:
    """Share of rectangle a that b covers."""
    return max(0, min(a[2], b[2]) - max(a[0], b[0])) * max(0, min(a[3], b[3]) - max(a[1], b[1])) / max((a[2] - a[0]) * (a[3] - a[1]), 1e-9)


def place(im: np.ndarray, size, keep: list, avoid: set) -> tuple[int, int, str, float]:
    """The calmest spot for a text block of this size. keep = boxes (0-1) with a weight that must stay free."""
    s, (bw, bh), best = saliency(im), size, None
    for ny, y in (("top", 8), ("middle", (H - bh) // 2), ("bottom", H - bh - 10)):
        for nx, x in (("left", 14), ("centre", (W - bw) // 2), ("right", W - bw - 14)):
            r = (x / W, y / H, (x + bw) / W, (y + bh) / H)
            clock = tuple(v / d for v, d in zip(CLOCK, (W, H, W, H)))
            if over(clock, r) > 0 or nx == "centre" and ny == "middle":
                continue
            cover = sum(k * over(b, r) for b, k in keep)
            calm = float(s[int(r[1] * 36):max(int(r[3] * 36), int(r[1] * 36) + 1), int(r[0] * 64):max(int(r[2] * 64), int(r[0] * 64) + 1)].mean())
            cost = 3 * cover + 1.5 * calm + .25 * (ny == "middle") + .12 * (f"{ny}-{nx}" in avoid)
            if best is None or cost < best[0]:
                best = (cost, x, y, f"{ny}-{nx}", cover)
    return best[1:]


def compose(im: np.ndarray, c: dict, seen: dict, folder: Path, lang: str, taken: set, attempt: int = 0) -> tuple[np.ndarray, np.ndarray, dict]:
    """(finished thumbnail, graded picture without letters, what was done)"""
    box = seen["main"]["box"] if seen["main"] else None
    side = ("left", "right", "centre")[(c["concept"] + attempt) % 3]
    pic, to, b = fit(im, box, c["concept"], side)
    keep = []
    if b:                                                    # the head matters most: for a standing cat it is the upper part of the box
        keep = [(b, 1.0), ([b[0], b[1], b[2], b[1] + (b[3] - b[1]) * .5], 2.0)]
    for p in seen["boxes"]:
        if p["kind"] == "person":
            q = to(p["box"])
            if (q[2] - q[0]) * (q[3] - q[1]) > .004:
                keep.append(([q[0], q[1], q[2], q[1] + (q[3] - q[1]) * .45], 1.0))
    pic = grade(pic, c["concept"], b)
    free = 1 - (b[2] - b[0]) if b else 1
    layer = block(c["headline"], lang, folder, c["colour"], int(W * (.6 if free > .35 else .5)), int(H * (.4 if attempt == 0 else .32)))
    x, y, spot, cover = place(pic, layer.size, keep, taken)
    im2 = Image.fromarray(cv2.cvtColor(pic, cv2.COLOR_BGR2RGB)).convert("RGBA")
    im2.alpha_composite(layer, (x, y))
    out = cv2.cvtColor(np.array(im2.convert("RGB")), cv2.COLOR_RGB2BGR)
    return out, pic, {"text_box": [x / W, y / H, (x + layer.width) / W, (y + layer.height) / H], "text_spot": spot, "text_covers_subject": round(cover, 3), "box": b}
