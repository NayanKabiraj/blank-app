"""One-page recipe and hack cards for Rupkothar Rannaghor (owner, 20 Dec 2026): ONE clean still image per Short, posted to the Facebook Page (and
offered for YouTube's Posts tab) next to the video. Layout of the owner's Canva reference (20 Dec 2026): the title and a short line at the top left,
the facts (servings, time) at the top right, one big rounded picture of the FINISHED DISH, then a grey box on the left (ingredients) and numbered
directions on the right, split by a thin vertical line. No other pictures.

    python -m shorts.postcards spec.json out.jpg

spec.json: {"kind": "recipe"|"hacks", "brand", "title_bn", "title_en", "facts": [str, str], "cover": "frame.jpg", "cover_anchor": 0..1 (1 = keep the
            bottom of the frame, where the dish usually is),
            recipe: "ingredients": [[name, amount], ..], "steps": [text, ..]
            hacks:  "hacks": [[title, why], ..]   (left box: the hacks, right: why each works)}
The picture is a still from the finished clip (ffmpeg -ss 7 -frames:v 1); text is shaped by Pillow's raqm layout with Noto Bengali fonts
(Latin letters need DejaVu, the Bengali fonts have none). No image is committed (rule 41): cards are made in /tmp and uploaded from there.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W = 1080
CREAM, INK, TERRA, GOLD, LEAF = "#FFF4DC", "#3B2314", "#B5481F", "#F2B233", "#3E7D3A"
SERIF_B = "/usr/share/fonts/truetype/noto/NotoSerifBengali-Bold.ttf"
SANS = "/usr/share/fonts/truetype/noto/NotoSansBengali-Regular.ttf"
SANS_B = "/usr/share/fonts/truetype/noto/NotoSansBengali-Bold.ttf"
LATIN_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
BN = "০১২৩৪৫৬৭৮৯"
HERO_H = 620


def font(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size, layout_engine=ImageFont.Layout.RAQM)


def bn_num(n: int) -> str:
    return "".join(BN[int(c)] for c in str(n))


def cover_crop(path: str, w: int, h: int, anchor: float = 0.5) -> Image.Image:
    """Fill w x h from the picture; anchor 0 keeps the top, 1 the bottom (the dish usually sits low in the frame)."""
    im = Image.open(path).convert("RGB")
    s = max(w / im.width, h / im.height)
    im = im.resize((int(im.width * s) + 1, int(im.height * s) + 1), Image.LANCZOS)
    x, y = (im.width - w) // 2, int((im.height - h) * anchor)
    return im.crop((x, y, x + w, y + h))


def rounded(im: Image.Image, r: int) -> Image.Image:
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), r, fill=255)
    out = im.convert("RGBA")
    out.putalpha(m)
    return out


def wrap(d: ImageDraw.ImageDraw, text: str, f: ImageFont.FreeTypeFont, width: int) -> list[str]:
    lines, cur = [], ""
    for word in text.split():
        t = (cur + " " + word).strip()
        if d.textlength(t, font=f) <= width:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def shadow(d: ImageDraw.ImageDraw, xy, text, f, fill, off=4, anchor="la"):
    d.text((xy[0] + off, xy[1] + off), text, font=f, fill="#000000", anchor=anchor)
    d.text(xy, text, font=f, fill=fill, anchor=anchor)




def icon_serve(d: ImageDraw.ImageDraw, x: int, y: int) -> None:
    d.line((x + 6, y, x + 6, y + 30), fill=INK, width=3)                   # fork
    for dx in (0, 6, 12):
        d.line((x + dx, y, x + dx, y + 12), fill=INK, width=3)
    d.line((x + 24, y, x + 24, y + 30), fill=INK, width=3)                 # knife
    d.polygon([(x + 24, y), (x + 32, y + 4), (x + 32, y + 16), (x + 24, y + 16)], outline=INK)


def icon_clock(d: ImageDraw.ImageDraw, x: int, y: int) -> None:
    d.ellipse((x, y, x + 32, y + 32), outline=INK, width=3)
    d.line((x + 16, y + 16, x + 16, y + 7), fill=INK, width=3)
    d.line((x + 16, y + 16, x + 23, y + 20), fill=INK, width=3)


def numbered(d: ImageDraw.ImageDraw, x: int, y: int, width: int, items, f, gap: int = 14) -> int:
    for k, text in enumerate(items):
        n = bn_num(k + 1) + "."
        d.text((x, y), n, font=f, fill=INK)
        lines = wrap(d, text, f, width - 44)
        for line in lines:
            d.text((x + 44, y), line, font=f, fill=INK)
            y += 38
        y += gap
    return y


def onepage(spec: dict) -> Image.Image:
    recipe = spec["kind"] == "recipe"
    im = Image.new("RGB", (W, 3000), "#FFFEFB")
    d = ImageDraw.Draw(im)
    # title block (left) and facts (right)
    long = len(spec["title_bn"]) >= 16
    f1, lh = (font(SERIF_B, 62), 80) if long else (font(SERIF_B, 84), 104)
    y = 56
    for line in wrap(d, spec["title_bn"], f1, 640):
        d.text((60, y), line, font=f1, fill=INK)
        y += lh
    d.text((62, y + 4), spec["title_en"].upper(), font=font(LATIN_B, 22), fill=TERRA)
    top_end = y + 50
    fx, fy = 720, 70
    for k, fact in enumerate(spec.get("facts", [])[:2]):
        (icon_serve if k == 0 else icon_clock)(d, fx, fy + 4)
        lines = wrap(d, fact, font(SERIF_B, 26), W - 60 - (fx + 50))
        for line in lines[:2]:
            d.text((fx + 50, fy), line, font=font(SERIF_B, 26), fill=INK)
            fy += 36
        fy += 18
    # the finished dish
    y0 = max(top_end, fy) + 24
    pic = rounded(cover_crop(spec["cover"], W - 120, HERO_H, spec.get("cover_anchor", 1.0)), 36)
    im.paste(pic, (60, y0), pic)
    y = y0 + HERO_H + 44
    # two columns split by a thin vertical line
    lx, lw = 60, 340
    rx = 450
    box_top = y
    nf, af = font(SANS_B, 27), font(SANS, 24)
    left_h = 80
    rows = spec["ingredients"] if recipe else spec["hacks"]
    row_h = 64 if recipe else 0
    if recipe:
        left_h += len(rows) * row_h + 24
    else:
        tmp = ImageDraw.Draw(Image.new("RGB", (10, 10)))
        left_h += sum(max(1, len(wrap(tmp, t, nf, lw - 80))) * 36 + 16 for t, _ in rows) + 24
    d.rounded_rectangle((lx, box_top, lx + lw, box_top + left_h), 34, fill="#EFE9E1")
    d.text((lx + lw // 2, box_top + 44), "উপকরণ" if recipe else "৫টি কৌশল", font=font(SERIF_B, 38), fill=INK, anchor="mm")
    yy = box_top + 92
    if recipe:
        for name, amt in rows:
            d.text((lx + 34, yy), name, font=nf, fill=INK)
            d.text((lx + 34, yy + 30), amt, font=af, fill=TERRA)
            yy += row_h
        end_left = box_top + left_h
    else:
        for k, (title, _) in enumerate(rows):
            d.text((lx + 30, yy), bn_num(k + 1) + ".", font=nf, fill=TERRA)
            for line in wrap(d, title, nf, lw - 90):
                d.text((lx + 66, yy), line, font=nf, fill=INK)
                yy += 36
            yy += 16
        end_left = box_top + left_h
    d.text((rx + (W - 60 - rx) // 2, box_top + 44), "ধাপে ধাপে" if recipe else "কেন কাজ করে", font=font(SERIF_B, 38), fill=INK, anchor="mm")
    steps = spec["steps"] if recipe else [w for _, w in rows]
    end_right = numbered(d, rx, box_top + 92, W - 60 - rx, steps, font(SANS, 30), gap=30 if recipe else 28)
    d.line((425, box_top + 10, 425, max(end_left, end_right)), fill=INK, width=2)
    H = max(end_left, end_right) + 130
    d.line((60, H - 100, W - 60, H - 100), fill="#E5D9C5", width=2)
    d.text((W // 2, H - 62), spec["brand"], font=font(SERIF_B, 34), fill=TERRA, anchor="mm")
    d.text((W // 2, H - 26), "ভালো লাগলে ছবিটা সেভ করে রাখুন", font=font(SANS, 21), fill="#8A5A2B", anchor="mm")
    return im.crop((0, 0, W, H))


def render(spec: dict, out: str | Path) -> Path:
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    onepage(spec).save(out, quality=92)
    return out


def main(argv: list[str]) -> int:
    if len(argv) != 3:
        print(__doc__)
        return 2
    print(render(json.loads(Path(argv[1]).read_text(encoding="utf-8")), argv[2]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
