"""Hollywood wildlife-thriller poster thumbnails for the Echoes of Time films (owner, 23 Dec 2026).

    python3 -m shorts.posterthumb frame.png out.jpg '{"small":"THE","a":"THAK","b":"MAN-EATER","tagline":"CORBETT'S LAST HUNT","hindi":"ठाक की आदमख़ोर बाघिन","chip":"KUMAON  |  1938"}'

The frame is a close-up of the animal from the film's own clips (ffmpeg -ss 4 on a clip whose subject is the animal). The animal stays on the right and its face is never under
type; the left column holds the title stack: condensed uppercase (Anton / Bebas Neue / Oswald) in YELLOW, RED and WHITE, a slight rotation, a distressed (grunge) texture on the red
words, a tagline, the Hindi title in Khand Bold. Fonts live in assets/fonts (all SIL OFL; fontsource builds of Anton, Oswald, Khand, Teko; Bebas Neue from the Debian package).
cfg keys: small, a, b, tagline, hindi, chip (all text), flip (mirror the frame), shift (px the frame moves right, default 300), zoom (default 1.12).
Language swap (owner, 24 Dec 2026): `swap` true puts the title stack, tagline and chip in HINDI (Khand Devanagari, ASCII digits and punctuation from Khand Latin) and the second line (`hindi` key) in ENGLISH
(Oswald); `from_poster` true takes a finished poster thumbnail as the picture (keeps its clean right part from `keep_from`, default 730, and rebuilds the left column), so a published
thumbnail can be re-lettered without its source frame. The animal is ALONE in the frame: never a person beside a tiger or leopard (strict wildlife rules).
"""
import json
import random
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont

FONTS = Path(__file__).resolve().parent.parent / "assets" / "fonts"
W, H = 1280, 720
YELLOW, RED, WHITE, GOLD = (255, 214, 10), (226, 28, 28), (246, 242, 232), (235, 190, 90)


def font(name: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONTS / name), size, layout_engine=ImageFont.Layout.RAQM)


def grade(im: Image.Image) -> Image.Image:
    """Teal-green shadows, burnt-orange highlights, strong contrast."""
    im = ImageEnhance.Contrast(im).enhance(1.3)
    im = ImageEnhance.Color(im).enhance(1.15)
    r, g, b = im.split()
    r = r.point(lambda v: min(255, int(v * 1.10 + (12 if v > 150 else 0))))
    b = b.point(lambda v: int(v * 0.96))
    return Image.merge("RGB", (r, g, b))


def background(frame: str, cfg: dict) -> Image.Image:
    im = Image.open(frame).convert("RGB").resize((W, H))
    if cfg.get("flip"):
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    zoom = float(cfg.get("zoom", 1.12))
    if zoom != 1:                                           # a tighter crop makes the animal the dominant subject
        w2, h2 = int(W / zoom), int(H / zoom)
        x0 = (W - w2) // 2 if cfg.get("flip") else (W - w2) // 2
        im = im.crop((x0, (H - h2) // 3, x0 + w2, (H - h2) // 3 + h2)).resize((W, H))
    if not cfg.get("gen"):
        im = grade(im)
    can = im.crop((0, 0, 40, H)).resize((W, H)).filter(ImageFilter.GaussianBlur(30))
    can.paste(im, (int(cfg.get("shift", 300)), 0))
    return can


def atmosphere(can: Image.Image, seed: int = 7, gen: bool = False) -> Image.Image:
    rnd = random.Random(seed)
    if gen:                                                  # an AI-generated plate already has its light, fog and grade: only particles, left shade, vignette
        return finish(can, rnd, 150)
    # warm light shaft from the top right
    shaft = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(shaft)
    d.polygon([(760, 0), (1180, 0), (980, H), (520, H)], fill=60)
    shaft = shaft.filter(ImageFilter.GaussianBlur(70))
    can = Image.composite(Image.new("RGB", (W, H), (255, 170, 80)), can, shaft)
    # fog: blurred noise, strongest at the bottom
    noise = Image.effect_noise((64, 36), 90).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(40))
    ramp = Image.linear_gradient("L").resize((W, H))        # black top, white bottom
    fog = ImageChops.multiply(noise, ramp).point(lambda v: min(110, v // 2))
    can = Image.composite(Image.new("RGB", (W, H), (200, 210, 200)), can, fog.filter(ImageFilter.GaussianBlur(20)))
    return finish(can, rnd, 235)


def finish(can: Image.Image, rnd, shade: int) -> Image.Image:
    # floating particles
    p = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    pd = ImageDraw.Draw(p)
    for _ in range(70):
        x, y, r = rnd.randint(0, W), rnd.randint(0, H), rnd.choice([1, 1, 2, 2, 3, 4])
        pd.ellipse([x - r, y - r, x + r, y + r], fill=(255, rnd.randint(170, 215), rnd.randint(90, 150), rnd.randint(90, 200)))
    can = Image.alpha_composite(can.convert("RGBA"), p.filter(ImageFilter.GaussianBlur(1.1))).convert("RGB")
    # left and bottom shade for the type, then a vignette
    sh = Image.new("L", (W, H), 0)
    sd = ImageDraw.Draw(sh)
    for x in range(W):
        sd.line([(x, 0), (x, H)], fill=int(shade * max(0, 1 - x / 720) ** 1.15))
    can = Image.composite(Image.new("RGB", (W, H), (0, 4, 2)), can, sh)
    bot = Image.linear_gradient("L").resize((W, H)).point(lambda v: max(0, v - 150) * 2)
    can = Image.composite(Image.new("RGB", (W, H), (0, 0, 0)), can, bot)
    vg = Image.new("L", (W, H), 0)
    ImageDraw.Draw(vg).ellipse([-260, -200, W + 260, H + 200], fill=255)
    return Image.composite(can, Image.new("RGB", (W, H), (0, 0, 0)), vg.filter(ImageFilter.GaussianBlur(110)))


def grunge_mask(size, seed=3, strength=0.18) -> Image.Image:
    """Mostly opaque with scratches and worn patches: multiplies the alpha of a title word."""
    rnd = random.Random(seed)
    m = Image.new("L", size, 255)
    d = ImageDraw.Draw(m)
    for _ in range(int(size[0] * size[1] * strength / 900)):
        x, y = rnd.randint(0, size[0]), rnd.randint(0, size[1])
        if rnd.random() < 0.5:
            d.line([(x, y), (x + rnd.randint(-70, 70), y + rnd.randint(-3, 3))], fill=rnd.randint(0, 120), width=rnd.randint(1, 2))
        else:
            r = rnd.randint(1, 4)
            d.ellipse([x - r, y - r, x + r, y + r], fill=rnd.randint(0, 100))
    return m.filter(ImageFilter.GaussianBlur(0.6))


def word(text: str, fnt, fill, angle=0.0, grunge=False, seed=3, stroke=7, shear=0.0) -> Image.Image:
    """A title word as an RGBA layer with a black stroke and shadow, optionally distressed and rotated."""
    tmp = ImageDraw.Draw(Image.new("L", (1, 1)))
    l, t, r, b = tmp.textbbox((0, 0), text, font=fnt, stroke_width=stroke)
    pad = 30
    lay = Image.new("RGBA", (r - l + 2 * pad, b - t + 2 * pad), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.text((pad - l + 7, pad - t + 9), text, font=fnt, fill=(0, 0, 0, 170), stroke_width=stroke, stroke_fill=(0, 0, 0, 170))   # drop shadow
    d.text((pad - l, pad - t), text, font=fnt, fill=fill + (255,), stroke_width=stroke, stroke_fill=(8, 4, 0, 255))
    if grunge:
        a = ImageChops.multiply(lay.split()[3], grunge_mask(lay.size, seed))
        lay.putalpha(a)
    if shear:                                                # italic / slanted movie-poster lettering
        w, h = lay.size
        lay = lay.transform((w + int(abs(shear) * h), h), Image.AFFINE, (1, shear, -shear * h if shear > 0 else 0, 0, 1, 0), resample=Image.BICUBIC)
    return lay.rotate(angle, resample=Image.BICUBIC, expand=True) if angle else lay


def brush_banner(text: str, fnt, x: int, y: int, fill=RED, color=WHITE, seed=9, latin=None) -> Image.Image:
    """A painted brush-stroke bar with ragged ends carrying the tagline (like the reference posters)."""
    rnd = random.Random(seed)
    d0 = ImageDraw.Draw(Image.new("L", (1, 1)))
    tw = (mixed_len(d0, text, fnt, latin) if latin else int(d0.textlength(text, font=fnt))) + 70
    th = fnt.size + 30
    lay = Image.new("RGBA", (tw + 40, th + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    top = [(20 + rnd.randint(0, 14) + k * (tw // 12), 10 + rnd.randint(-4, 6)) for k in range(13)]
    bot = [(20 + rnd.randint(0, 14) + k * (tw // 12), 10 + th + rnd.randint(-6, 4)) for k in range(13)][::-1]
    d.polygon(top + bot, fill=fill + (255,))
    if latin:
        mixed_text(d, (55, 10 + (th - fnt.size) // 2 - 6), text, fnt, latin, fill=color)
    else:
        d.text((55, 10 + (th - fnt.size) // 2 - 6), text, font=fnt, fill=color)
    a = ImageChops.multiply(lay.split()[3], grunge_mask(lay.size, seed, 0.10))
    lay.putalpha(a)
    return lay.rotate(-1.5, resample=Image.BICUBIC, expand=True)


def _runs(text: str):
    """Split into (chunk, latin) runs: ASCII letters, digits and punctuation use the Latin font, everything else the Devanagari font (Khand Devanagari has no ASCII glyphs)."""
    out, cur, kind = [], "", None
    for ch in text:
        k = ord(ch) < 128 and ch != " "
        if ch == " ":
            k = kind if kind is not None else False
        if kind is None or k == kind:
            cur += ch
        else:
            out.append((cur, kind))
            cur = ch
        kind = k
    if cur:
        out.append((cur, kind))
    return out


def mixed_len(d, text, fd, fl) -> int:
    return int(sum(d.textlength(c, font=(fl if lat else fd)) for c, lat in _runs(text)))


def mixed_text(d, xy, text, fd, fl, **kw) -> None:
    x, y = xy
    for c, lat in _runs(text):
        f = fl if lat else fd
        d.text((x, y), c, font=f, **kw)
        x += d.textlength(c, font=f)


def spaced(dr, xy, text, fnt, fill, gap=8):
    x, y = xy
    for ch in text:
        dr.text((x, y), ch, font=fnt, fill=fill)
        x += dr.textlength(ch, font=fnt) + gap
    return x


def rebuild(poster: str, cfg: dict) -> Image.Image:
    """Re-use a finished poster thumbnail as the picture: keep its clean right part (x >= keep_from, default 660: the animal, never under type), rebuild the left
    column from that part's edge with the same shade, so new text can replace the old (used to swap the two languages of every published thumbnail, 24 Dec 2026)."""
    x0 = int(cfg.get("keep_from", 730))
    prev = Image.open(poster).convert("RGB").resize((W, H))
    right = prev.crop((x0, 0, W, H))
    strip = right.crop((0, H - 74, right.size[0], H - 70)).resize((right.size[0], 74)).filter(ImageFilter.GaussianBlur(8)).point(lambda v: int(v * 0.5))
    right.paste(strip, (0, H - 70))
    col = right.crop((0, 0, 140, H)).resize((1, H), Image.BOX).resize((W, H), Image.BILINEAR).filter(ImageFilter.GaussianBlur(40))
    can = col
    can.paste(right, (x0, 0))
    shaded = finish(can, random.Random(7), 235)
    mask = Image.new("L", (W, H), 255)                       # keep the finished picture on the right, a soft seam over 70 px
    md = ImageDraw.Draw(mask)
    for x in range(x0 + 70):
        md.line([(x, 0), (x, H)], fill=0 if x < x0 - 1 else int(255 * (x - x0 + 1) / 71))
    return Image.composite(can, shaded, mask)


def render(frame: str, out: str, cfg: dict) -> None:
    """cfg `swap`: the title stack in HINDI (Devanagari, Khand Bold) and the second line in ENGLISH (Oswald), i.e. the two languages swapped; `from_poster`: frame is a finished poster (see rebuild)."""
    can = rebuild(frame, cfg) if cfg.get("from_poster") else atmosphere(background(frame, cfg), gen=bool(cfg.get("gen")))
    sw = bool(cfg.get("swap"))
    DEV = "Khand-Devanagari-Bold.ttf"
    # the title stack (left column, never over the animal's face)
    can = can.convert("RGBA")
    if cfg.get("small"):
        can.alpha_composite(word(cfg["small"], font(DEV if sw else "Oswald-Latin-Bold.ttf", 60 if sw else 54), WHITE, stroke=4), (34, 34))
    A = word(cfg["a"], font(DEV if sw else "Anton-Latin.ttf", int(cfg.get("a_size", 200 if sw else 215))), YELLOW, angle=0.0, grunge=True, seed=5, stroke=8, shear=0.18)
    can.alpha_composite(A, (22, 84))
    B = word(cfg["b"], font(DEV if sw else "Anton-Latin.ttf", int(cfg.get("b_size", 118 if sw else 128))), RED, angle=0.0, grunge=True, seed=11, stroke=7, shear=0.18)
    can.alpha_composite(B, (14, 84 + A.size[1] - 48))
    y = 84 + A.size[1] - 48 + B.size[1] - 30
    d = ImageDraw.Draw(can)
    tf = font(DEV, 40) if sw else font("Oswald-Latin-Bold.ttf", 34)
    can.alpha_composite(brush_banner(cfg["tagline"], tf, 40, y, latin=font("Khand-Latin-Bold.ttf", 40) if sw else None), (30, y - 8))
    y += 36
    hin = cfg.get("hindi")
    if hin:
        hf = font("Oswald-Latin-Bold.ttf", 58) if sw else font("Khand-Devanagari-Bold.ttf", 66)
        d.text((44, y + 66), hin, font=hf, fill=GOLD, stroke_width=4, stroke_fill=(0, 0, 0))
    if cfg.get("chip"):
        if sw:
            mixed_text(d, (44, H - 58), cfg["chip"], font(DEV, 32), font("Khand-Latin-Bold.ttf", 32), fill=(210, 210, 200))
        else:
            spaced(d, (44, H - 52), cfg["chip"], font("Oswald-Latin-Bold.ttf", 28), (210, 210, 200), 6)
    can.convert("RGB").save(out, quality=94)


def main() -> None:
    frame, out, cfg = sys.argv[1], sys.argv[2], json.loads(sys.argv[3])
    render(frame, out, cfg)
    print("wrote", out)


if __name__ == "__main__":
    main()
