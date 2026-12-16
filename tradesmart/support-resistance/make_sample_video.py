"""TradeSmart India - Support and Resistance: a ~28 s SILENT 720p SAMPLE of scenes 1 and 2 (hook + label card).

Made locally with matplotlib + Pillow (raqm, Noto Devanagari) + ffmpeg, NOT with VideoExpress: it shows the chart look, the
Hindi burned-in subtitles and the label card. There is no voiceover, no presenter and no music in it (those come from
VideoExpress and Videosly in the real run). All prices are SIMULATED (see make_charts.py).

    python3 tradesmart/support-resistance/make_sample_video.py /tmp/ts_sample.mp4
"""
from __future__ import annotations

import io
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, features

sys.path.insert(0, str(Path(__file__).parent))
import make_charts as mc  # noqa: E402

W, H, FPS = 1280, 720, 12
DEVA = "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Bold.ttf"
LATIN = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
DISCLAIMER = "यह वीडियो केवल शैक्षणिक उद्देश्य के लिए है। यह किसी प्रकार की निवेश या ट्रेडिंग सलाह नहीं है।"
LINES = [
    (0.0, 9.0, "क्या आपने कभी देखा है कि कोई शेयर एक ही कीमत के आसपास बार-बार रुक जाता है?"),
    (9.0, 20.0, "आज समझेंगे Support और Resistance का असली मतलब।"),
]


def font(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size, layout_engine=ImageFont.Layout.RAQM)


def mixed_width(d: ImageDraw.ImageDraw, text: str, size: int) -> float:
    return sum(d.textlength(w + " ", font=font(DEVA if re.search(r"[\u0900-\u097f]", w) else LATIN, size)) for w in text.split())


def draw_mixed(d: ImageDraw.ImageDraw, x: float, y: float, text: str, size: int, fill, stroke: int = 0, stroke_fill="black") -> None:
    """Hindi words in Noto Sans Devanagari, English words in Noto Sans: one line, word by word."""
    for w in text.split():
        f = font(DEVA if re.search(r"[\u0900-\u097f]", w) else LATIN, size)
        d.text((x, y), w, font=f, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill)
        x += d.textlength(w + " ", font=f)


def centered(d: ImageDraw.ImageDraw, y: float, text: str, size: int, fill, stroke: int = 0) -> None:
    draw_mixed(d, (W - mixed_width(d, text, size)) / 2, y, text, size, fill, stroke)


def wrap(d: ImageDraw.ImageDraw, text: str, size: int, max_w: int) -> list[str]:
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if mixed_width(d, t, size) > max_w and cur:
            lines.append(cur)
            cur = w
        else:
            cur = t
    return lines + [cur]


def overlay(img: Image.Image, t: float, sub: str | None) -> Image.Image:
    d = ImageDraw.Draw(img)
    draw_mixed(d, 28, 14, "TradeSmart India", 26, "#f5c542")
    if sub:
        for k, line in enumerate(wrap(d, sub, 38, W - 140)):
            centered(d, 556 + k * 50, line, 38, "white", stroke=3)
    centered(d, 684, DISCLAIMER, 20, "#b8c2d9")
    return img


def chart_frame(k: int) -> Image.Image:
    fig, ax, d = mc.fig_hook(upto=k)
    buf = io.BytesIO()
    fig.savefig(buf, format="png", facecolor=mc.NAVY)
    mc.plt.close(fig)
    return Image.open(io.BytesIO(buf.getvalue())).convert("RGB").resize((W, H))


def label_card(t: float) -> Image.Image:
    img = Image.new("RGB", (W, H), mc.NAVY)
    d = ImageDraw.Draw(img)
    a = min(1.0, t / 0.8)
    for y, label, col in ((170, "SUPPORT = संभावित खरीदारी क्षेत्र", (34, 197, 94)), (330, "RESISTANCE = संभावित बिकवाली क्षेत्र", (239, 68, 68))):
        n = mixed_width(d, label, 46)
        x0 = (W - n) / 2 - 36
        d.rounded_rectangle((x0, y, x0 + n + 72, y + 100), 14, fill=tuple(int(c * 0.28 * a + 11 * (1 - a)) for c in col), outline=col, width=3)
        draw_mixed(d, x0 + 36, y + 22, label, 46, "white")
    centered(d, 500, "Zone = एक क्षेत्र, कोई एक सटीक कीमत नहीं", 34, "#f5c542")
    return img


def main(out: str) -> None:
    n_candles = 60
    frames: list[Image.Image] = []
    total1 = int(20 * FPS)
    for i in range(total1):
        t = i / FPS
        k = min(n_candles, 3 + int(t / 13.0 * (n_candles - 3)))
        sub = next((s for a, b, s in LINES if a <= t < b), None)
        frames.append(overlay(chart_frame(k), t, sub))
    total2 = int(8 * FPS)
    for i in range(total2):
        frames.append(overlay(label_card(i / FPS), 20 + i / FPS, None))
    with tempfile.TemporaryDirectory() as tmp:
        for i, f in enumerate(frames):
            f.save(f"{tmp}/f{i:04d}.png")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", f"{tmp}/f%04d.png", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                        "-crf", "20", "-s", f"{W}x{H}", out], check=True)
    print("wrote", out, len(frames) / FPS, "s")


if __name__ == "__main__":
    if not features.check("raqm"):
        sys.exit("Pillow has no raqm: Devanagari would not join")
    main(sys.argv[1] if len(sys.argv) > 1 else "/tmp/ts_sample.mp4")
