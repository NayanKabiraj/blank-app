"""One-page recipe and hack cards for Rupkothar Rannaghor (owner, 20 Dec 2026): ONE clean still image per Short, posted to the Facebook Page (and
offered for YouTube's Posts tab) next to the video. Layout of the owner's Canva reference (20 Dec 2026): the title and a short line at the top left,
the facts (servings, time) at the top right, one big rounded picture of the FINISHED DISH, then a grey box on the left (ingredients) and numbered
directions on the right, split by a thin vertical line. No other pictures.

    python -m shorts.postcards spec.json out.jpg
    python -m shorts.postcards from-job job.json hero.jpg out.jpg      (the spec is built from the job's card, recipe and upload)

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
SERIF = "/usr/share/fonts/truetype/noto/NotoSerifBengali-Regular.ttf"      # the reference sets everything in a serif
SANS_B = "/usr/share/fonts/truetype/noto/NotoSansBengali-Bold.ttf"
LATIN_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
BN = "০১২৩৪৫৬৭৮৯"
HERO_H = 600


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
    for dx in (0, 6, 12):                                                   # fork
        d.line((x + dx, y, x + dx, y + 12), fill=INK, width=2)
    d.line((x + 6, y + 12, x + 6, y + 30), fill=INK, width=3)
    d.line((x + 24, y, x + 24, y + 30), fill=INK, width=3)                  # knife
    d.polygon([(x + 24, y), (x + 31, y + 4), (x + 31, y + 16), (x + 24, y + 16)], outline=INK)


def icon_clock(d: ImageDraw.ImageDraw, x: int, y: int) -> None:
    d.ellipse((x, y, x + 32, y + 32), outline=INK, width=3)
    d.line((x + 16, y + 16, x + 16, y + 7), fill=INK, width=3)
    d.line((x + 16, y + 16, x + 23, y + 20), fill=INK, width=3)


def numbered(d: ImageDraw.ImageDraw, x: int, y: int, width: int, items, f, gap: int = 10) -> int:
    """'১.' then the text, hanging indent, like the reference's directions list."""
    for k, text in enumerate(items):
        d.text((x, y), bn_num(k + 1) + ".", font=f, fill=INK)
        for line in wrap(d, text, f, width - 40):
            d.text((x + 40, y), line, font=f, fill=INK)
            y += 34
        y += gap
    return y


M = 80                                  # page margin, like the reference
LW = 380                                # left box width
DIV = M + LW + 36                       # the thin vertical line
RX = DIV + 34                           # right column start


def onepage(spec: dict) -> Image.Image:
    """Layout of the owner's Canva reference (avocado toast): title and one line left, two facts right, a wide rounded picture of the dish,
    then a grey rounded box (ingredients) | thin line | numbered directions."""
    recipe = spec["kind"] == "recipe"
    im = Image.new("RGB", (W, 3000), "#FFFFFF")
    d = ImageDraw.Draw(im)
    long = len(spec["title_bn"]) >= 16
    f1, lh = (font(SERIF_B, 56), 72) if long else (font(SERIF_B, 76), 96)
    y = 64
    for line in wrap(d, spec["title_bn"], f1, 620):
        d.text((M, y), line, font=f1, fill=INK)
        y += lh
    tag = font(SERIF, 25)
    for line in wrap(d, spec.get("tagline", spec["title_en"]), tag, 640)[:2]:
        d.text((M + 2, y + 8), line, font=tag, fill=INK)
        y += 34
    top_end = y + 40
    fx, fy = 770, 78
    for k, fact in enumerate(spec.get("facts", [])[:2]):
        (icon_serve if k == 0 else icon_clock)(d, fx, fy)
        d.text((fx + 48, fy + 16), fact, font=font(SERIF, 25), fill=INK, anchor="lm")
        fy += 62
    y0 = max(top_end, fy) + 8
    pic = rounded(cover_crop(spec["cover"], W - 2 * M, HERO_H, spec.get("cover_anchor", 0.5)), 40)
    im.paste(pic, (M, y0), pic)
    y = y0 + HERO_H + 44
    top = y
    nf = font(SERIF, 24)
    rows = spec["ingredients"] if recipe else [t for t, _ in spec["hacks"]]
    texts = [f"{amt} {name}".strip() for name, amt in rows] if recipe else rows
    tmp = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    left_h = 92
    for k, t in enumerate(texts):
        left_h += len(wrap(tmp, t, nf, LW - 80 - (40 if not recipe else 0))) * 34 + 12
    left_h += 28
    d.rounded_rectangle((M, top, M + LW, top + left_h), 40, fill="#EEEAE6")
    d.text((M + LW // 2, top + 48), "উপকরণ" if recipe else "৫টি কৌশল", font=font(SERIF, 36), fill=INK, anchor="mm")
    yy = top + 96
    for k, t in enumerate(texts):
        x = M + 40
        if not recipe:
            d.text((x, yy), bn_num(k + 1) + ".", font=nf, fill=INK)
            x += 40
        for line in wrap(d, t, nf, LW - 80 - (40 if not recipe else 0)):
            d.text((x, yy), line, font=nf, fill=INK)
            yy += 34
        yy += 12
    end_left = top + left_h
    d.text((RX + (W - M - RX) // 2, top + 48), "পদ্ধতি" if recipe else "কেন কাজ করে", font=font(SERIF, 36), fill=INK, anchor="mm")
    steps = spec["steps"] if recipe else [w for _, w in spec["hacks"]]
    end_right = numbered(d, RX, top + 96, W - M - RX, steps, font(SERIF, 24), gap=14)
    bottom = max(end_left, end_right)
    d.line((DIV, top, DIV, bottom), fill=INK, width=2)
    H = bottom + 100
    d.text((W // 2, H - 44), spec["brand"], font=font(SERIF, 26), fill="#8C8680", anchor="mm")
    return im.crop((0, 0, W, H))


def spec_from_job(job: dict, cover: str, anchor: float = 0.85) -> dict:
    """Card spec from a Rupkothar fast job (its `card`, `recipe`, `upload`): nothing is typed twice."""
    card, up = job["card"], job.get("upload", {})
    title_bn = up.get("title", "").split("|")[0].strip() or card["title"]
    spec = {"kind": "hacks" if job.get("short") == "hacks" else "recipe", "brand": "রূপকথার রান্নাঘর", "title_bn": title_bn,
            "title_en": (up.get("title", "").split("|")[-1].strip() if "|" in up.get("title", "") else ""), "cover": cover, "cover_anchor": anchor,
            "tagline": job.get("tagline") or (up.get("description", "").splitlines() or [""])[0]}
    strip = lambda t: t.split(". ", 1)[1] if t[:1] in BN and ". " in t[:4] else t
    if spec["kind"] == "recipe":
        rc = job.get("recipe", {})
        mins = int(rc.get("prep_min", 0)) + int(rc.get("cook_min", 0))
        spec["facts"] = [f"{bn_num(int(rc.get('servings', 4)))} জনের জন্য", f"প্রায় {bn_num(mins)} মিনিট"]
        spec["ingredients"] = [[line, ""] for line in card["ingredients"]]
        spec["steps"] = [strip(t) for t in card["steps"]]
    else:
        spec["facts"] = ["৫টি কৌশল", "কারণ সহ"]
        spec["hacks"] = [[h, strip(w)] for h, w in zip(card["ingredients"], card["steps"])]
    return spec


def render(spec: dict, out: str | Path) -> Path:
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    onepage(spec).save(out, quality=92)
    return out


def main(argv: list[str]) -> int:
    if len(argv) == 5 and argv[1] == "from-job":              # python -m shorts.postcards from-job job.json hero.jpg out.jpg
        job = json.loads(Path(argv[2]).read_text(encoding="utf-8"))
        print(render(spec_from_job(job, argv[3]), argv[4]))
        return 0
    if len(argv) != 3:
        print(__doc__)
        return 2
    print(render(json.loads(Path(argv[1]).read_text(encoding="utf-8")), argv[2]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
