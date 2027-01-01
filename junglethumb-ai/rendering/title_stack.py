"""The channel's own lettering (its thumbnails of December 2026, shorts/posterthumb.py): a small white line, a very large yellow word, a red word, both slanted and worn, a red brush stroke with the
promise, the search phrase in gold English, and a small line with place and year. Every line is optional. Words come from research/text_research.py."""
import random
import re
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

from rendering.typography import H, W

YELLOW, RED, WHITE, GOLD = (255, 214, 10), (232, 30, 30), (248, 244, 236), (238, 196, 96)
F = {"dev": "Khand-Devanagari-Bold.ttf", "num": "Khand-Latin-Bold.ttf", "cap": "Anton-Latin.ttf", "osw": "Oswald-Latin-Bold.ttf"}


def runs(text: str, size: int, folder: Path, latin: str) -> list:
    """Devanagari and Latin letters need different fonts: [(piece, font)]"""
    get = lambda k: ImageFont.truetype(str(folder / F[k]), size)
    dev, lat = get("dev"), get(latin)
    return [(m[0], lat if m[0].strip()[:1].isascii() and m[0].strip() else dev) for m in re.finditer(r"[!-~]+(?: +[!-~]+)*|[^!-~]+", text)]


def width(text, size, folder, latin="num") -> int:
    d = ImageDraw.Draw(Image.new("L", (1, 1)))
    return int(sum(d.textlength(t, font=f) for t, f in runs(text, size, folder, latin)))


def line(text, size, folder, fill, latin="num", stroke=0, worn=False, slant=0.0, seed=5) -> Image.Image:
    w, pad = width(text, size, folder, latin), 20 + stroke
    im = Image.new("RGBA", (w + 2 * pad, int(size * 1.35) + 2 * pad))

    def put(layer, dx, dy, colour, edge):
        d, x = ImageDraw.Draw(layer), pad + dx
        for t, f in runs(text, size, folder, latin):
            d.text((x, pad + size + dy), t, font=f, fill=colour, anchor="ls", stroke_width=stroke, stroke_fill=edge)
            x += d.textlength(t, font=f)
    put(im, 6, 8, (0, 0, 0, 190), (0, 0, 0, 190))
    im = im.filter(ImageFilter.GaussianBlur(3))
    face = Image.new("RGBA", im.size)
    put(face, 0, 0, fill + (255,), (8, 4, 0, 255))
    if worn:                                                 # scratches and worn spots, only on the letters
        r, m = random.Random(seed), Image.new("L", im.size, 255)
        d = ImageDraw.Draw(m)
        for _ in range(im.width * im.height // 5200):
            x, y = r.randint(0, im.width), r.randint(0, im.height)
            if r.random() < .5:
                d.line([(x, y), (x + r.randint(-60, 60), y + r.randint(-3, 3))], fill=r.randint(60, 150), width=r.randint(1, 2))
            else:
                e = r.randint(1, 3)
                d.ellipse([x - e, y - e, x + e, y + e], fill=r.randint(60, 140))
        dark = Image.new("RGBA", im.size, (40, 14, 0, 255))
        dark.putalpha(ImageChops.multiply(face.split()[3], ImageChops.invert(m.filter(ImageFilter.GaussianBlur(.6)))))
        face = Image.alpha_composite(face, dark)
    im = Image.alpha_composite(im, face)
    if slant:
        im = im.transform((im.width + int(slant * im.height), im.height), Image.AFFINE, (1, slant, -slant * im.height, 0, 1, 0), resample=Image.BICUBIC)
    return im.crop(im.getbbox())


def brush(text, size, folder, seed=9) -> Image.Image:
    r, tw = random.Random(seed), width(text, size, folder) + 64
    th = int(size * 1.35)
    im = Image.new("RGBA", (tw + 30, th + 22))
    d = ImageDraw.Draw(im)
    top = [(14 + r.randint(0, 10) + k * tw // 12, 9 + r.randint(-4, 5)) for k in range(13)]
    low = [(14 + r.randint(0, 10) + k * tw // 12, 9 + th + r.randint(-5, 5)) for k in range(13)][::-1]
    d.polygon(top + low, fill=(206, 20, 24, 255))
    t = line(text, size, folder, WHITE)
    im.alpha_composite(t, (max((im.width - t.width) // 2, 0), max((im.height - t.height) // 2, 0)))
    return im.rotate(-1.2, resample=Image.BICUBIC, expand=True)


def largest(text, folder, max_w, top, latin, slant=.16) -> int:
    for s in range(top, 40, -4):
        if width(text, s, folder, latin) + slant * s * 1.3 <= max_w - 20:
            return s
    return 40


def stack(words: dict, folder: Path, max_w: int = 640, max_h: int = 640) -> Image.Image:
    """words: small, a, b, tagline, english, chip. Returns the whole block on a transparent layer, never wider than max_w. info["big"] = height of the largest word."""
    k = 1.0
    while True:
        parts = []
        if words.get("small"):
            parts.append((line(words["small"], int(min(largest(words["small"], folder, max_w, 66, "num", 0), 66) * k), folder, WHITE, stroke=5), 2))
        for key, colour, top, seed in (("a", YELLOW, 230, 5), ("b", RED, 180, 11)):
            if words.get(key):
                latin = "num" if re.search(r"[^\x00-\x7f]", words[key]) else "cap"
                parts.append((line(words[key], int(largest(words[key], folder, max_w, top, latin) * k), folder, colour, latin, 9, True, .16, seed), 4))
        if words.get("tagline"):
            parts.append((brush(words["tagline"], int(min(largest(words["tagline"], folder, max_w - 90, 58, "num", 0), 58) * k), folder), 10))
        if words.get("english"):
            parts.append((line(words["english"], int(min(largest(words["english"], folder, max_w, 50, "osw", 0), 50) * k), folder, GOLD, "osw", 4), 12))
        if words.get("chip"):
            parts.append((line(words["chip"], int(30 * k), folder, (222, 222, 210), stroke=3), 0))
        h = sum(p.height + g for p, g in parts)
        if h <= max_h or k < .5:
            break
        k -= .05
    im, y = Image.new("RGBA", (max(p.width for p, _ in parts) + 4, h + 4)), 0
    for p, g in parts:
        im.alpha_composite(p, (0, y))
        y += p.height + g
    im.info["big"] = max((p.height for p, _ in parts), default=0)
    return im


def shade(pic: Image.Image, side: str, strength: float = .78) -> Image.Image:
    """Darkens the side with the words, as on the older thumbnails."""
    m = Image.new("L", (W, 1))
    for x in range(W):
        u = x if side == "left" else W - x
        m.putpixel((x, 0), int(255 * strength * max(0, 1 - u / (W * .62)) ** 1.1))
    return Image.composite(Image.new("RGB", (W, H), (3, 6, 5)), pic.convert("RGB"), m.resize((W, H)))


def band(words: dict, folder: Path, max_w: int = W - 52, max_h: int = 320) -> Image.Image:
    """The same letters laid across the top, for pictures whose subjects fill the lower half: small line and English phrase, then the two big words and the brush stroke side by side."""
    k = 1.0
    while True:
        top = [line(words[i], int(z * k), folder, c, f, t) for i, z, c, f, t in (("small", 74, WHITE, "num", 5), ("english", 60, GOLD, "osw", 4)) if words.get(i)]
        big = [line(words[i], int(250 * k), folder, c, "num" if re.search(r"[^\x00-\x7f]", words[i]) else "cap", 9, True, .16, s) for i, c, s in (("a", YELLOW, 5), ("b", RED, 11)) if words.get(i)]
        tall = max((p.height for p in big), default=0)
        rows = [r for r in (top, big + ([brush(words["tagline"], int(60 * k), folder)] if words.get("tagline") else [])) if r]
        w, h = max(sum(p.width for p in r) + 34 * (len(r) - 1) for r in rows), sum(max(p.height for p in r) for r in rows) + 8 * (len(rows) - 1)
        if w <= max_w and h <= max_h or k < .5:
            break
        k -= .04
    im, y = Image.new("RGBA", (w + 4, h + 4)), 0
    for r in rows:
        x, rh = 0, max(p.height for p in r)
        for p in r:
            im.alpha_composite(p, (x, y + (rh - p.height) // 2))
            x += p.width + 34
        y += rh + 8
    im.info["big"] = tall
    return im
