"""One-page recipe and hack cards for Rupkothar Rannaghor (owner, 20 Dec 2026): ONE pretty still image with everything on it, posted to the
Facebook Page (and offered for YouTube's Posts tab) next to each video. A recipe card has the hero picture and title, the facts, every ingredient
with its amount and every step with a photo; a hack card has the hero picture, the five hacks, each with its reason and a photo.

    python -m shorts.postcards spec.json out.jpg

spec.json: {"kind": "recipe"|"hacks", "brand", "title_bn", "title_en", "chips": [..], "cover": "frame.jpg",
            recipe: "ingredients": [[name, amount], ..], "steps": [text, ..], "step_photos": [frame, ..]
            hacks:  "hacks": [[title, why], ..], "hack_photos": [frame, ..]}
Frames are stills taken from the finished clips (ffmpeg -ss 3 -frames:v 1); text is shaped by Pillow's raqm layout with Noto Bengali fonts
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
HERO_H = 440


def font(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size, layout_engine=ImageFont.Layout.RAQM)


def bn_num(n: int) -> str:
    return "".join(BN[int(c)] for c in str(n))


def cover_crop(path: str, w: int, h: int) -> Image.Image:
    im = Image.open(path).convert("RGB")
    s = max(w / im.width, h / im.height)
    im = im.resize((int(im.width * s) + 1, int(im.height * s) + 1), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2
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


def hero(spec: dict) -> Image.Image:
    im = cover_crop(spec["cover"], W, HERO_H).convert("RGBA")
    g = Image.new("RGBA", im.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(g)
    for y in range(HERO_H // 3, HERO_H):
        gd.line((0, y, W, y), fill=(20, 8, 0, int(225 * (y - HERO_H // 3) / (HERO_H * 2 // 3))))
    im = Image.alpha_composite(im, g).convert("RGB")
    d = ImageDraw.Draw(im)
    pill = "রেসিপি" if spec["kind"] == "recipe" else "৫টি কৌশল"
    pf = font(SERIF_B, 36)
    pw = int(d.textlength(pill, font=pf)) + 60
    d.rounded_rectangle((40, 36, 40 + pw, 104), 34, fill=TERRA)
    d.text((40 + pw // 2, 70), pill, font=pf, fill="#FFFFFF", anchor="mm")
    long = len(spec["title_bn"]) >= 16
    f1, lh = (font(SERIF_B, 78), 100) if long else (font(SERIF_B, 100), 124)
    lines = wrap(d, spec["title_bn"], f1, W - 100)
    y = HERO_H - 70 - len(lines) * lh - 20
    for line in lines:
        shadow(d, (48, y), line, f1, "#FFFFFF")
        y += lh
    shadow(d, (52, y + 2), spec["title_en"].upper(), font(LATIN_B, 36), GOLD, off=3)
    return im


def band(d: ImageDraw.ImageDraw, y: int, text: str, en: str) -> int:
    d.rectangle((18, y, W - 18, y + 74), fill=TERRA)
    d.text((48, y + 37), text, font=font(SERIF_B, 42), fill="#FFFFFF", anchor="lm")
    d.text((W - 48, y + 37), en.upper(), font=font(LATIN_B, 22), fill=GOLD, anchor="rm")
    return y + 74


def chips_row(d: ImageDraw.ImageDraw, y: int, chips: list[str]) -> int:
    x, cf = 40, font(SANS_B, 28)
    for chip in chips:
        cw = int(d.textlength(chip, font=cf)) + 36
        if x + cw > W - 30:
            x, y = 40, y + 62
        d.rounded_rectangle((x, y, x + cw, y + 50), 25, fill="#FBE6B8", outline=TERRA, width=2)
        d.text((x + cw // 2, y + 25), chip, font=cf, fill=INK, anchor="mm")
        x += cw + 14
    return y + 50


def step_rows(im: Image.Image, d: ImageDraw.ImageDraw, y: int, rows, photos, row_h: int, tf, colour=INK) -> int:
    for k, text in enumerate(rows):
        yy = y + k * row_h
        d.rounded_rectangle((44, yy, W - 44, yy + row_h - 12), 22, fill="#FFFAEE", outline="#E5C58A", width=2)
        if k < len(photos):
            ph = rounded(cover_crop(photos[k], 190, row_h - 34), 16)
            im.paste(ph, (58, yy + 11), ph)
        cx = 58 + 190 + 38
        d.ellipse((cx - 26, yy + (row_h - 12) // 2 - 26, cx + 26, yy + (row_h - 12) // 2 + 26), fill=LEAF if colour == "hack" else TERRA)
        d.text((cx, yy + (row_h - 12) // 2), bn_num(k + 1), font=font(SERIF_B, 32), fill="#FFFFFF", anchor="mm")
        yield_text = text if isinstance(text, tuple) else (None, text)
        title, body = yield_text
        lines = []
        if title:
            lines += [(l, font(SANS_B, 32), TERRA) for l in wrap(d, title, font(SANS_B, 32), W - 44 - (cx + 44) - 16)[:2]]
        lines += [(l, tf, INK) for l in wrap(d, body, tf, W - 44 - (cx + 44) - 16)[: (2 if title else 3)]]
        h = sum(40 if f is tf else 42 for _, f, _ in lines)
        ty = yy + (row_h - 12 - h) // 2
        for line, f, c in lines:
            d.text((cx + 44, ty), line, font=f, fill=c)
            ty += 40 if f is tf else 42
    return y + len(rows) * row_h


def onepage(spec: dict) -> Image.Image:
    recipe = spec["kind"] == "recipe"
    ing = spec.get("ingredients", [])
    n_rows = (len(ing) + 1) // 2
    rows = spec["steps"] if recipe else [tuple(h) for h in spec["hacks"]]
    photos = spec.get("step_photos" if recipe else "hack_photos", [])
    row_h = 120 if recipe else 150
    chips_h = 80 + (62 if len(spec.get("chips", [])) > 3 else 0)
    H = HERO_H + chips_h + (74 + 28 + n_rows * 54 + 20 if recipe else 0) + 74 + 20 + len(rows) * row_h + 130
    im = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(im)
    for i in range(0, W, 60):
        d.line((i, 0, i, H), fill="#F7E8C6", width=2)
    for j in range(0, H, 60):
        d.line((0, j, W, j), fill="#F7E8C6", width=2)
    im.paste(hero(spec), (0, 0))
    d.rectangle((14, 14, W - 14, H - 14), outline=TERRA, width=6)
    y = chips_row(d, HERO_H + 16, spec.get("chips", [])) + 28
    if recipe:
        y = band(d, y, "উপকরণ", "Ingredients") + 20
        nf, af = font(SANS_B, 30), font(SANS, 28)
        for k, (name, amt) in enumerate(ing):
            col, r = divmod(k, n_rows)
            x0 = 44 + col * ((W - 88) // 2)
            cy = y + r * 54 + 22
            if r % 2 == 0:
                d.rounded_rectangle((x0, cy - 24, x0 + (W - 88) // 2 - 10, cy + 26), 16, fill="#FBE6B8")
            d.ellipse((x0 + 14, cy - 7, x0 + 28, cy + 7), fill=LEAF)
            d.text((x0 + 42, cy), name, font=nf, fill=INK, anchor="lm")
            af2 = af if d.textlength(name, font=nf) + d.textlength(amt, font=af) < 360 else font(SANS, 23)
            d.text((x0 + (W - 88) // 2 - 24, cy), amt, font=af2, fill=TERRA, anchor="rm")
        y += n_rows * 54 + 28
        y = band(d, y, "ধাপে ধাপে", "Step by step") + 20
        y = step_rows(im, d, y, rows, photos, row_h, font(SANS, 29))
    else:
        y = band(d, y, "৫টি কৌশল", "Why it works") + 20
        y = step_rows(im, d, y, rows, photos, row_h, font(SANS, 29), colour="hack")
    d.text((W // 2, H - 78), spec["brand"], font=font(SERIF_B, 36), fill=TERRA, anchor="mm")
    d.text((W // 2, H - 40), "ভালো লাগলে ছবিটা সেভ করে রাখুন", font=font(SANS, 22), fill="#8A5A2B", anchor="mm")
    return im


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
