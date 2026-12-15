"""The scroll-stopping opening of a Rupkothar Short (owner, 15 Dec 2026: "make the initial text look like the attached screenshot so viewers are attracted to click").

One transparent 9:16 picture drawn on the FIRST frames of the video (so it is also the frame Shorts shows first):
  * a small brown pill label with a flame at the top ("সেরা স্বাদে"),
  * the dish name very big in glossy gold with a thick orange outline, a dark edge and a soft shadow, with marigolds and steam around it,
  * a red ribbon banner low in the picture with the same name in white (it sits above the captions, which are at 80 % of the height).

    python -m shorts.hookart "গরম ভোগের খিচুড়ি!" out.png [label] [banner]

Used by shorts/recipecard.py when the job has `hook` {text, label?, banner?, art?}. Needs Pillow with raqm (Bengali shaping), Noto Sans Bengali and Noto Color Emoji.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

BOLD = "/usr/share/fonts/truetype/noto/NotoSansBengali-Bold.ttf"
EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
W, H = 1080, 1920


LATIN = ("/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf")


def _is_latin(text: str) -> bool:
    return all(ord(c) < 0x0980 or ord(c) > 0x09FF for c in text)       # no Bengali letters: the Bengali font has no Latin glyphs (they would show as boxes)


def _font(size: int, text: str = "") -> ImageFont.FreeTypeFont:
    if text and _is_latin(text):
        for path in LATIN:
            if Path(path).exists():
                return ImageFont.truetype(path, size, layout_engine=ImageFont.Layout.RAQM)
    return ImageFont.truetype(BOLD, size, layout_engine=ImageFont.Layout.RAQM)


def _lines(text: str, max_w: int, size: int, draw: ImageDraw.ImageDraw) -> list[str]:
    """Wrap the title on spaces so every line fits max_w; two lines when it is long."""
    f = _font(size, text)
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if cur and draw.textlength(t, font=f) > max_w:
            lines.append(cur)
            cur = w
        else:
            cur = t
    lines.append(cur)
    return lines


def _flower(d: ImageDraw.ImageDraw, cx: int, cy: int, r: int) -> None:
    """A marigold: two rings of orange petals around a deep centre."""
    for ring, (rad, col) in enumerate(((r, (255, 150, 20, 255)), (int(r * 0.66), (255, 190, 40, 255)))):
        n = 14 - ring * 3
        for i in range(n):
            a = 2 * math.pi * i / n + ring * 0.2
            px, py = cx + math.cos(a) * rad * 0.62, cy + math.sin(a) * rad * 0.62
            pr = rad * 0.42
            d.ellipse([px - pr, py - pr, px + pr, py + pr], fill=col, outline=(200, 90, 0, 255), width=2)
    d.ellipse([cx - r * 0.22, cy - r * 0.22, cx + r * 0.22, cy + r * 0.22], fill=(190, 70, 0, 255))


def _steam(layer: Image.Image, x: int, y: int, scale: float = 1.0) -> None:
    d = ImageDraw.Draw(layer)
    for k in range(3):
        pts = [(x + k * 34 + math.sin(t / 5 + k) * 12 * scale, y - t * 3.2 * scale) for t in range(0, 36)]
        d.line(pts, fill=(255, 255, 255, 215), width=int(8 * scale), joint="curve")


def render(text: str, out: str | Path, label: str = "সেরা স্বাদে", banner: str | None = None) -> Path:
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    size = 250
    lines = _lines(text, 940, size, d)
    while (len(lines) > 2 or max(d.textlength(l, font=_font(size)) for l in lines) > 940) and size > 120:
        size -= 10
        lines = _lines(text, 940, size, d)
    f = _font(size, text)
    line_h = int(size * 1.22)
    top = 330 if label else 250
    block_h = line_h * len(lines)

    # --- the title: shadow, dark edge, orange outline, gold gradient fill
    mask = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(mask)
    ys = []
    for i, ln in enumerate(lines):
        tw = md.textlength(ln, font=f)
        x, y = (W - tw) / 2, top + i * line_h
        md.text((x, y), ln, font=f, fill=255)
        ys.append((ln, x, y))
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    for ln, x, y in ys:
        sd.text((x + 4, y + 8), ln, font=f, fill=(255, 255, 255, 255), stroke_width=40, stroke_fill=(255, 255, 255, 255))      # owner, 15 Dec 2026: the shadow of the title is white
    img.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(6)))
    d = ImageDraw.Draw(img)
    for ln, x, y in ys:
        d.text((x, y), ln, font=f, fill=(90, 30, 0, 255), stroke_width=30, stroke_fill=(90, 30, 0, 255))
        d.text((x, y), ln, font=f, fill=(238, 118, 14, 255), stroke_width=21, stroke_fill=(238, 118, 14, 255))
        d.text((x, y), ln, font=f, fill=(247, 196, 52, 255), stroke_width=8, stroke_fill=(247, 196, 52, 255))
    grad = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grad)
    y0, y1 = top, top + block_h
    for yy in range(max(0, y0 - 20), min(H, y1 + 40)):
        t = min(1.0, max(0.0, (yy - y0) / max(1, block_h)))
        gd.line([(0, yy), (W, yy)], fill=(250, int(200 - 62 * t), int(20 - 20 * t), 255))      # owner, 15 Dec 2026: a darker shade of yellow
    fill = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    fill.paste(grad, (0, 0), mask)
    img.alpha_composite(fill)
    # a soft highlight on the upper edge of the letters
    hi = Image.new("L", (W, H), 0)
    ImageDraw.Draw(hi).text((0, -6), "", font=f)
    d = ImageDraw.Draw(img)

    # --- the label pill with a flame
    if label:
        lf = _font(64, label)
        tw = d.textlength(label, font=lf)
        pw, ph = int(tw + 150), 112
        px, py = (W - pw) // 2 + 20, 190
        d.rounded_rectangle([px, py, px + pw, py + ph], radius=26, fill=(96, 40, 16, 255), outline=(226, 170, 80, 255), width=6)
        d.text((px + pw / 2 + 36, py + ph / 2 - 4), label, font=lf, fill=(255, 238, 205, 255), anchor="mm")
        try:
            ef = ImageFont.truetype(EMOJI, 109)
            fl = Image.new("RGBA", (136, 128), (0, 0, 0, 0))
            ImageDraw.Draw(fl).text((0, 0), "🔥", font=ef, embedded_color=True)
            fl = fl.resize((120, 113))
            img.alpha_composite(fl, (px - 34, py - 52))
        except OSError:
            pass

    # --- marigolds, steam
    d = ImageDraw.Draw(img)
    _flower(d, W - 130, top + block_h - 40, 58)
    _flower(d, W - 215, top + block_h + 40, 46)
    d.line([(W - 150, top + block_h - 110), (W - 110, top + block_h - 70)], fill=(70, 150, 70, 255), width=8)
    _steam(img, W - 230, top - 30, 0.9)

    # --- the red ribbon banner (above the captions at 80 %)
    bt = banner or text
    bf = _font(88, bt)
    tw = d.textlength(bt, font=bf)
    while tw > 760 and bf.size > 50:
        bf = _font(bf.size - 4, bt)
        tw = d.textlength(bt, font=bf)
    bw, bh = int(max(tw + 130, 520)), 124
    bx, by = (W - bw) // 2, 1610      # low in the frame (below the captions at 80 %) so the dish stays visible; owner, 15 Dec 2026
    d.polygon([(bx - 70, by + 30), (bx + 20, by + 30), (bx + 20, by + bh - 10), (bx - 70, by + bh - 10), (bx - 30, by + 70)], fill=(150, 20, 24, 255), outline=(226, 170, 80, 255))
    d.polygon([(bx + bw + 70, by + 30), (bx + bw - 20, by + 30), (bx + bw - 20, by + bh - 10), (bx + bw + 70, by + bh - 10), (bx + bw + 30, by + 70)], fill=(150, 20, 24, 255), outline=(226, 170, 80, 255))
    d.rounded_rectangle([bx, by, bx + bw, by + bh], radius=14, fill=(196, 30, 36, 255), outline=(240, 190, 90, 255), width=7)
    d.rounded_rectangle([bx + 12, by + 12, bx + bw - 12, by + bh - 12], radius=8, outline=(240, 190, 90, 120), width=2)
    d.text((W / 2, by + bh / 2 - 4), bt, font=bf, fill=(255, 255, 255, 255), anchor="mm", stroke_width=2, stroke_fill=(120, 10, 14, 255))
    _steam(img, W // 2 - 40, by - 10, 0.6)
    out = Path(out)
    img.save(out)
    return out


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print(__doc__)
        raise SystemExit(2)
    print(render(sys.argv[1], sys.argv[2], *(sys.argv[3:5] if len(sys.argv) > 3 else [])))
