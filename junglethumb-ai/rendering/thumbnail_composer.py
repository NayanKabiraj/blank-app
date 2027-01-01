"""Crops, grades and letters one thumbnail. The headline goes where nothing important is."""
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

from analysis.composition_analysis import saliency
from rendering.color_grading import grade, investigate
from rendering import title_stack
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


def make_room(pic: np.ndarray, b, side: str) -> tuple[np.ndarray, int]:
    """Moves the picture away from the words until the animal is free; the strip that opens is its own soft edge and lies under the dark shade."""
    if b is None:
        return pic, 0
    dx = int(max(0, .50 - b[0]) * W) if side == "left" else -int(max(0, b[2] - .50) * W)
    room = int((1 - b[2]) * W + .22 * (b[2] - b[0]) * W) if side == "left" else int(b[0] * W + .22 * (b[2] - b[0]) * W)
    dx = int(np.clip(dx, -min(room, 340), min(room, 340)))
    if abs(dx) < 12:
        return pic, 0
    out = np.roll(pic, dx, axis=1)
    if dx > 0:
        out[:, :dx] = cv2.GaussianBlur(pic[:, :dx][:, ::-1], (0, 0), 14)
    else:
        out[:, dx:] = cv2.GaussianBlur(pic[:, dx:][:, ::-1], (0, 0), 14)
    return out, dx


def with_band(pic: np.ndarray, words: dict, b, folder: Path) -> tuple[np.ndarray, np.ndarray, dict]:
    """The same letters across the top, for pictures whose subjects fill the lower half."""
    layer = title_stack.band(words, folder)
    ramp = np.clip(1 - np.arange(H) / 420, 0, 1)[:, None, None] * .72
    im = Image.fromarray(cv2.cvtColor((pic * (1 - ramp)).astype(np.uint8), cv2.COLOR_BGR2RGB)).convert("RGBA")
    im.alpha_composite(layer, (26, 14))
    r = [26 / W, 14 / H, (26 + layer.width) / W, (14 + layer.height) / H]
    return cv2.cvtColor(np.array(im.convert("RGB")), cv2.COLOR_RGB2BGR), pic, {"text_box": r, "text_spot": "top", "text_covers_subject": round(over([b[0], b[1], b[2], b[1] + (b[3] - b[1]) * .5], r), 3) if b else 0, "box": b, "letter": round(layer.info["big"] / H, 3)}


def with_stack(pic: np.ndarray, words: dict, keep: list, b, folder: Path, concept: int, attempt: int) -> tuple[np.ndarray, np.ndarray, dict]:
    """The channel's title design on the free side of the picture."""
    mid = (b[0] + b[2]) / 2 if b else .5
    side = "left" if mid > .56 else "right" if mid < .44 else ("left", "right")[(concept + attempt) % 2]
    if words.get("layout") == "band":
        return with_band(pic, words, b, folder)
    pic, dx = make_room(pic, b, side)
    move = lambda q: [q[0] + dx / W, q[1], q[2] + dx / W, q[3]]
    b, keep = move(b) if b else None, [(move(q), k) for q, k in keep]
    layer = title_stack.stack(words, folder, int(W * .5), H - 44 if side == "left" else H - 110)
    x, y = (26 if side == "left" else W - layer.width - 30), 20
    im = title_stack.shade(Image.fromarray(cv2.cvtColor(pic, cv2.COLOR_BGR2RGB)), side).convert("RGBA")
    im.alpha_composite(layer, (x, y))
    r = (x / W, y / H, (x + layer.width) / W, (y + layer.height) / H)
    heads = sum(k * over(q, r) for q, k in keep[1:2]) / 2 if b else 0
    return cv2.cvtColor(np.array(im.convert("RGB")), cv2.COLOR_RGB2BGR), pic, {"text_box": list(r), "text_spot": side, "text_covers_subject": round(heads, 3), "box": [min(max(v, 0), 1) for v in b] if b else None, "letter": round(layer.info["big"] / H, 3)}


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
    herd = [to(p["box"]) for p in seen["boxes"] if p["kind"] == "animal"] or ([b] if b else [])
    light = [min(q[0] for q in herd), min(q[1] for q in herd), max(q[2] for q in herd), max(q[3] for q in herd)] if herd else None      # the beam covers every animal of the story
    pic = investigate(pic, light) if c.get("look") == "investigation" else grade(pic, c["concept"], b)
    if c.get("words"):
        return with_stack(pic, {**c["words"], "tagline": c["words"].get("tagline") or c["headline"]}, keep, b, folder, c["concept"], attempt)
    free = 1 - (b[2] - b[0]) if b else 1
    layer = block(c["headline"], lang, folder, c["colour"], int(W * (.6 if free > .35 else .5)), int(H * (.4 if attempt == 0 else .32)))
    x, y, spot, cover = place(pic, layer.size, keep, taken)
    im2 = Image.fromarray(cv2.cvtColor(pic, cv2.COLOR_BGR2RGB)).convert("RGBA")
    im2.alpha_composite(layer, (x, y))
    out = cv2.cvtColor(np.array(im2.convert("RGB")), cv2.COLOR_RGB2BGR)
    return out, pic, {"text_box": [x / W, y / H, (x + layer.width) / W, (y + layer.height) / H], "text_spot": spot, "text_covers_subject": round(cover, 3), "box": b}
