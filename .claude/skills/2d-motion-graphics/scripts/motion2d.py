#!/usr/bin/env python3
"""2D motion-graphics toolkit: pure frame functions + an FFmpeg pipe. `python3 motion2d.py --demo out.mp4` renders a 2 s demo (bar chart, counter, kinetic caption)."""
from __future__ import annotations

import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
BG, INK, ACC, ACC2 = (8, 12, 24), (216, 224, 240), (90, 169, 255), (255, 179, 71)


def ease_out_cubic(t: float) -> float:
    t = min(1.0, max(0.0, t))
    return 1 - (1 - t) ** 3


def ease_in_out(t: float) -> float:
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def out_back(t: float, s: float = 1.70158) -> float:
    t = min(1.0, max(0.0, t)) - 1
    return t * t * ((s + 1) * t + s) + 1


def counter(t: float, a: float, b: float) -> float:
    return a + (b - a) * ease_out_cubic(t)


def _font(size: int, path: str | None = None):
    for p in (path, "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
        if p:
            try:
                return ImageFont.truetype(p, size)
            except OSError:
                continue
    return ImageFont.load_default()


def new_frame(bg=BG) -> Image.Image:
    return Image.new("RGB", (W, H), bg)


def bar_chart_frame(values: list[float], labels: list[str], progress: float, size=(W, H), font: str | None = None) -> Image.Image:
    img, d = new_frame(), None
    d = ImageDraw.Draw(img)
    mx = max(values) or 1
    n = len(values)
    left, right, base, top = 120, W - 120, 1500, 520
    slot = (right - left) / n
    for i, (v, lab) in enumerate(zip(values, labels)):
        p = ease_out_cubic(progress * 1.4 - i * 0.12)
        h = (base - top) * (v / mx) * p
        x0 = left + i * slot + slot * 0.15
        d.rounded_rectangle((x0, base - h, x0 + slot * 0.7, base), 14, fill=ACC if i % 2 == 0 else ACC2)
        d.text((x0 + slot * 0.35, base + 30), lab, fill=INK, font=_font(48, font), anchor="mm")
        if p > 0.05:
            d.text((x0 + slot * 0.35, base - h - 44), f"{counter(p, 0, v):.0f}", fill=INK, font=_font(64, font), anchor="mm")
    return img


def line_chart_frame(ys: list[float], progress: float, font: str | None = None) -> Image.Image:
    img = new_frame()
    d = ImageDraw.Draw(img)
    n = len(ys)
    lo, hi = min(ys), max(ys)
    pts = [(120 + i / (n - 1) * (W - 240), 1500 - (y - lo) / max(hi - lo, 1e-9) * 900) for i, y in enumerate(ys)]
    upto = progress * (n - 1)
    drawn = [p for i, p in enumerate(pts) if i <= int(upto)]
    if int(upto) < n - 1:
        a, b, f = pts[int(upto)], pts[int(upto) + 1], upto - int(upto)
        drawn.append((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f))
    if len(drawn) > 1:
        d.line(drawn, fill=ACC, width=10, joint="curve")
        x, y = drawn[-1]
        d.ellipse((x - 18, y - 18, x + 18, y + 18), fill=ACC2)
    return img


def kinetic_caption_frame(words: list[str], t: float, key: int = -1, per_word: float = 0.28, font: str | None = None) -> Image.Image:
    img = new_frame()
    d = ImageDraw.Draw(img)
    f = _font(110, font)
    x, y = 120, 760
    for i, w in enumerate(words):
        tt = (t - i * per_word) / 0.3
        if tt <= 0:
            continue
        s = out_back(tt)
        size = max(8, int(110 * min(1.15, s)))
        ff = _font(size, font)
        wd = d.textlength(w + " ", font=ff)
        if x + wd > W - 120:
            x, y = 120, y + 150
        d.text((x, y), w, fill=ACC2 if i == key else INK, font=ff)
        x += wd
    return img


def lower_third_frame(title: str, sub: str, t: float, font: str | None = None) -> Image.Image:
    img = new_frame()
    d = ImageDraw.Draw(img)
    p = ease_out_cubic(t / 0.5)
    w = int(760 * p)
    d.rectangle((96, 1450, 96 + w, 1458), fill=ACC)
    if p > 0.6:
        d.text((96, 1380), title, fill=INK, font=_font(72, font))
        d.text((96, 1480), sub, fill=ACC2, font=_font(44, font))
    return img


def render_clip(frame_fn, seconds: float, fps: int, out: str, size=(W, H)) -> str:
    """Pipe frames from frame_fn(t) into FFmpeg."""
    n = int(round(seconds * fps))
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{size[0]}x{size[1]}", "-r", str(fps), "-i", "-",
                          "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", out], stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(frame_fn(i / fps).convert("RGB").resize(size).tobytes())
    p.stdin.close()
    if p.wait() != 0:
        raise RuntimeError("ffmpeg failed")
    return out


def _demo_frame(t: float) -> Image.Image:
    if t < 1.0:
        return bar_chart_frame([20, 55, 35, 80], ["A", "B", "C", "D"], t)
    return kinetic_caption_frame(["Tilt", "causes", "the", "seasons"], t - 1.0, key=0)


if __name__ == "__main__":
    out = sys.argv[sys.argv.index("--demo") + 1] if "--demo" in sys.argv else "/tmp/motion2d_demo.mp4"
    print(render_clip(_demo_frame, 2.0, 24, out, (540, 960)))
