"""Recipe and hack post cards for Rupkothar Rannaghor (owner, 20 Dec 2026): pretty still images posted to the Facebook Page (and offered
for YouTube's Posts tab) next to each video: a cover, an ingredients card and a steps card for a recipe, a cover and a hacks card for a hack Short.

    python -m shorts.postcards spec.json outdir

spec.json: {"kind": "recipe"|"hacks", "brand": "রূপকথার রান্নাঘর", "title_bn", "title_en", "chips": [..],
            "cover": "frame.jpg",
            recipe: "ingredients": [[name, amount], ..], "ingredient_photos": [f1, f2], "steps": [text, ..], "step_photos": [f, ..], "footer": str
            hacks:  "hacks": [[title, why], ..], "hack_photos": [f, ..]}
Frames are stills taken from the finished clips (ffmpeg -ss 3 -frames:v 1); text is shaped by Pillow's raqm layout with Noto Bengali fonts.
No video or image is committed (rule 41): cards are made in /tmp and uploaded from there.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1350
CREAM, INK, TERRA, GOLD, LEAF, NAVY = "#FFF4DC", "#3B2314", "#B5481F", "#F2B233", "#3E7D3A", "#1B2A49"
SERIF_B = "/usr/share/fonts/truetype/noto/NotoSerifBengali-Bold.ttf"
SANS = "/usr/share/fonts/truetype/noto/NotoSansBengali-Regular.ttf"
SANS_B = "/usr/share/fonts/truetype/noto/NotoSansBengali-Bold.ttf"
LATIN_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"          # Noto Bengali has no Latin letters
BN_DIGITS = "০১২৩৪৫৬৭৮৯"


def font(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size, layout_engine=ImageFont.Layout.RAQM)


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


def wrap(draw: ImageDraw.ImageDraw, text: str, f: ImageFont.FreeTypeFont, width: int) -> list[str]:
    lines, cur = [], ""
    for word in text.split():
        t = (cur + " " + word).strip()
        if draw.textlength(t, font=f) <= width:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def shadow_text(d: ImageDraw.ImageDraw, xy, text, f, fill, shadow="#000000", off=3, anchor="la"):
    d.text((xy[0] + off, xy[1] + off), text, font=f, fill=shadow, anchor=anchor)
    d.text(xy, text, font=f, fill=fill, anchor=anchor)


def paper() -> Image.Image:
    im = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(im)
    for i in range(0, W, 60):                                   # faint woven-mat texture
        d.line((i, 0, i, H), fill="#F7E8C6", width=2)
    for j in range(0, H, 60):
        d.line((0, j, W, j), fill="#F7E8C6", width=2)
    d.rectangle((18, 18, W - 18, H - 18), outline=TERRA, width=6)
    d.rectangle((32, 32, W - 32, H - 32), outline=GOLD, width=2)
    return im


def header(im: Image.Image, text_bn: str, text_en: str, brand: str) -> int:
    d = ImageDraw.Draw(im)
    d.rectangle((18, 18, W - 18, 190), fill=TERRA)
    d.text((W // 2, 82), text_bn, font=font(SERIF_B, 62), fill="#FFFFFF", anchor="mm")
    d.text((W // 2, 150), text_en.upper(), font=font(LATIN_B, 26), fill=GOLD, anchor="mm")
    d.text((W // 2, H - 62), brand, font=font(SERIF_B, 34), fill=TERRA, anchor="mm")
    return 215


def cover(spec: dict, out: Path) -> Path:
    im = cover_crop(spec["cover"], W, H)
    grad = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grad)
    for y in range(H // 2, H):
        gd.line((0, y, W, y), fill=(20, 8, 0, int(235 * (y - H // 2) / (H // 2))))
    for y in range(0, 230):
        gd.line((0, y, W, y), fill=(20, 8, 0, int(150 * (1 - y / 230))))
    im = Image.alpha_composite(im.convert("RGBA"), grad).convert("RGB")
    d = ImageDraw.Draw(im)
    pill = "রেসিপি" if spec["kind"] == "recipe" else "৫টি কৌশল"
    pf = font(SERIF_B, 40)
    pw = int(d.textlength(pill, font=pf)) + 70
    d.rounded_rectangle((44, 44, 44 + pw, 118), 37, fill=TERRA)
    d.text((44 + pw // 2, 81), pill, font=pf, fill="#FFFFFF", anchor="mm")
    long = len(spec["title_bn"]) >= 16
    f1 = font(SERIF_B, 96 if long else 118)
    lh = 125 if long else 150
    lines = wrap(d, spec["title_bn"], f1, W - 110)
    y = H - 235 - 62 - len(lines) * lh                     # the title block sits above the chips, however long it is
    for line in lines:
        shadow_text(d, (56, y), line, f1, "#FFFFFF", off=5)
        y += lh
    shadow_text(d, (60, y + 5), spec["title_en"].upper(), font(LATIN_B, 44), GOLD, off=3)
    x, y = 56, H - 190
    cf = font(SANS_B, 32)
    for chip in spec.get("chips", []):
        cw = int(d.textlength(chip, font=cf)) + 44
        if x + cw > W - 40:
            x, y = 56, y + 70
        d.rounded_rectangle((x, y, x + cw, y + 56), 28, fill=(255, 244, 220))
        d.text((x + cw // 2, y + 28), chip, font=cf, fill=INK, anchor="mm")
        x += cw + 16
    d.text((W // 2, H - 52), spec["brand"], font=font(SERIF_B, 32), fill=GOLD, anchor="mm")
    p = out / "1_cover.jpg"
    im.save(p, quality=92)
    return p


def ingredients(spec: dict, out: Path) -> Path:
    im = paper()
    y0 = header(im, "উপকরণ", f"Ingredients · {spec['title_en']}", spec["brand"])
    d = ImageDraw.Draw(im)
    for i, ph in enumerate(spec.get("ingredient_photos", [])[:2]):
        x = 60 + i * 490
        img = rounded(cover_crop(ph, 470, 300), 28)
        im.paste(img, (x, y0), img)
        d.rounded_rectangle((x, y0, x + 470, y0 + 300), 28, outline=TERRA, width=4)
    y = y0 + (330 if spec.get("ingredient_photos") else 20)
    rows = spec["ingredients"]
    step = min(74, (H - 150 - y) // max(1, len(rows)))
    nf, af = font(SANS_B, 38), font(SANS, 36)
    for k, (name, amt) in enumerate(rows):
        if k % 2 == 0:
            d.rounded_rectangle((60, y - 6, W - 60, y + step - 12), 18, fill="#FBE6B8")
        cy = y + (step - 12) // 2 - 6
        d.ellipse((84, cy - 9, 102, cy + 9), fill=LEAF)
        d.text((125, cy), name, font=nf, fill=INK, anchor="lm")
        d.text((W - 90, cy), amt, font=af, fill=TERRA, anchor="rm")
        y += step
    p = out / "2_ingredients.jpg"
    im.save(p, quality=92)
    return p


def steps(spec: dict, out: Path) -> Path:
    im = paper()
    y0 = header(im, "ধাপে ধাপে", f"Steps · {spec['title_en']}", spec["brand"])
    d = ImageDraw.Draw(im)
    rows, photos = spec["steps"], spec.get("step_photos", [])
    step = (H - 150 - y0) // max(1, len(rows))
    tf = font(SANS, 31)
    for k, text in enumerate(rows):
        y = y0 + k * step
        d.rounded_rectangle((52, y, W - 52, y + step - 14), 26, fill="#FFFAEE", outline="#E5C58A", width=2)
        if k < len(photos):
            img = rounded(cover_crop(photos[k], 250, step - 38), 20)
            im.paste(img, (68, y + 12), img)
        cx = 68 + 250 + 46
        d.ellipse((cx - 30, y + 20, cx + 30, y + 80), fill=TERRA)
        d.text((cx, y + 50), "".join(BN_DIGITS[int(c)] for c in str(k + 1)), font=font(SERIF_B, 38), fill="#FFFFFF", anchor="mm")
        lines = wrap(d, text, tf, W - 52 - (cx + 52) - 20)[:3]
        ty = y + (step - 14) // 2 - (len(lines) * 42) // 2 + 4
        for line in lines:
            d.text((cx + 52, ty), line, font=tf, fill=INK)
            ty += 42
    p = out / "3_steps.jpg"
    im.save(p, quality=92)
    return p


def hacks(spec: dict, out: Path) -> Path:
    im = paper()
    y0 = header(im, "৫টি কৌশল", f"Why it works · {spec['title_en']}", spec["brand"])
    d = ImageDraw.Draw(im)
    rows, photos = spec["hacks"], spec.get("hack_photos", [])
    step = (H - 150 - y0) // max(1, len(rows))
    hf, wf = font(SANS_B, 35), font(SANS, 30)
    for k, (title, why) in enumerate(rows):
        y = y0 + k * step
        d.rounded_rectangle((52, y, W - 52, y + step - 14), 26, fill="#FFFAEE", outline="#E5C58A", width=2)
        if k < len(photos):
            img = rounded(cover_crop(photos[k], 230, step - 38), 20)
            im.paste(img, (68, y + 12), img)
        cx = 68 + 230 + 44
        d.ellipse((cx - 28, y + 18, cx + 28, y + 74), fill=LEAF)
        d.text((cx, y + 46), "".join(BN_DIGITS[int(c)] for c in str(k + 1)), font=font(SERIF_B, 36), fill="#FFFFFF", anchor="mm")
        ty = y + 16
        for line in wrap(d, title, hf, W - 52 - (cx + 46) - 20)[:2]:
            d.text((cx + 46, ty), line, font=hf, fill=TERRA)
            ty += 46
        for line in wrap(d, why, wf, W - 52 - (cx + 46) - 20)[:2]:
            d.text((cx + 46, ty + 2), line, font=wf, fill=INK)
            ty += 40
    p = out / "2_hacks.jpg"
    im.save(p, quality=92)
    return p


def render(spec: dict, out: str | Path) -> list[Path]:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    if spec["kind"] == "recipe":
        return [cover(spec, out), ingredients(spec, out), steps(spec, out)]
    return [cover(spec, out), hacks(spec, out)]


def main(argv: list[str]) -> int:
    if len(argv) != 3:
        print(__doc__)
        return 2
    for p in render(json.loads(Path(argv[1]).read_text(encoding="utf-8")), argv[2]):
        print(p)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
