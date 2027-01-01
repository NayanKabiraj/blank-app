"""Real lettering, set by Pillow over the finished picture: a picture model can not spell. Devanagari is shaped by libraqm."""
import re
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont, features

W, H = 1280, 720
RGB = {"yellow": (255, 222, 30), "white": (255, 255, 255), "orange": (255, 150, 40), "red": (255, 66, 48)}
CLOCK = (W - 190, H - 80, W, H)                              # YouTube's running time sits here
FILES = {"en": "Anton-Latin.ttf", "hi": "Khand-Devanagari-Bold.ttf", "digits": "Khand-Latin-Bold.ttf"}


def font(folder: Path, lang: str, size: int):
    if lang == "hi" and not features.check("raqm"):
        raise RuntimeError("Hindi letters need Pillow with libraqm; the Windows and Linux wheels from PyPI have it")
    for n in (FILES[lang], "DejaVuSans-Bold.ttf", "arialbd.ttf"):
        for p in (folder / n, n):
            try:
                return ImageFont.truetype(str(p), size)
            except OSError:
                continue
    raise RuntimeError(f"no font found in {folder}: set fonts_dir in config.yaml")


def split(text: str) -> list[str]:
    """One line when it is short, otherwise two lines of about the same length: one long line of small letters can not be read on a phone."""
    w = text.split()
    if len(w) == 1 or len(text) <= (11 if text.isascii() else 13):
        return [text]
    k = min(range(1, len(w)), key=lambda i: abs(len(" ".join(w[:i])) - len(" ".join(w[i:]))))
    return [" ".join(w[:k]), " ".join(w[k:])]


def block(text: str, lang: str, folder: Path, colour: str, max_w: int, max_h: int) -> Image.Image:
    """The headline as large as the space allows, with outline and soft shadow, on a transparent layer."""
    if lang == "hi" and re.search(r"[0-9A-Za-z?,]", text):
        raise ValueError(f"the Hindi font has no Latin letters, digits, commas or question marks: '{text}'")
    lines, probe = split(text), ImageDraw.Draw(Image.new("L", (1, 1)))
    for size in range(240, 60, -6):
        f, st = font(folder, lang, size), max(6, size // 17)
        bx = [probe.textbbox((0, 0), t, font=f, stroke_width=st) for t in lines]
        gap = int(size * .1)
        w, h = max(b[2] - b[0] for b in bx), sum(b[3] - b[1] for b in bx) + gap * (len(lines) - 1)
        if w <= max_w and h <= max_h:
            break
    pad = 24
    im = Image.new("RGBA", (w + 2 * pad, h + 2 * pad))
    sh = im.copy()
    y = pad
    for k, (t, b) in enumerate(zip(lines, bx)):
        at = (pad - b[0], y - b[1])
        ImageDraw.Draw(sh).text((at[0] + 6, at[1] + 8), t, font=f, fill=(0, 0, 0, 215), stroke_width=st, stroke_fill=(0, 0, 0, 215))
        second = k == 1 and colour != "white"                # two lines: the second one in white, so the eye has an order
        ImageDraw.Draw(im).text(at, t, font=f, fill=RGB["white" if second else colour] + (255,), stroke_width=st, stroke_fill=(10, 7, 4, 255))
        y += b[3] - b[1] + gap
    return Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)), im)
