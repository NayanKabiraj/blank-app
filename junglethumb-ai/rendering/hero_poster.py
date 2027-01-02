"""The owner's reference poster of 2 January 2027: golden light, one big sharp animal walking at the viewer on the left, its face as a ghost behind, a dark right side with a torn paper label, a huge
yellow word on a red brush stroke, a white and red line, a red stroke with place and year, the yellow English search phrase with an underline, and a flying bullet when the story has one.

    python -m rendering.hero_poster spec.json out.jpg

spec: {"picture": jpg, "ghost": jpg, "bullet": jpg or null, "flip": false, "crop": [x, y, width] 0-1, "ghost_at": [x, y, size] 0-1, "label": [[text, "k"|"r"], ...], "a": text, "b": [[text, "w"|"r"], ...], "tagline": text, "english": text}
Paths are relative to the spec. Only Pillow, OpenCV and NumPy; every stroke and tear is drawn here."""
import json
import random
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

from rendering.title_stack import runs, width
from rendering.typography import H, W

Y, R, WH, BK = (255, 217, 12), (226, 18, 22), (250, 248, 242), (22, 16, 12)
COL = {"y": Y, "r": R, "w": WH, "k": BK}
DEEP = {Y: (120, 20, 8), R: (88, 4, 6), WH: (60, 8, 8), BK: None}


def noise(w, h, sx, sy, seed) -> np.ndarray:
    n = np.random.default_rng(seed).normal(0, 1, (h, w)).astype(np.float32)
    n = cv2.GaussianBlur(n, (0, 0), sigmaX=sx, sigmaY=sy)
    return n / (n.std() + 1e-6)


def brushed(mask: Image.Image, seed: int, wear: float = 1.0) -> Image.Image:
    """Letters as painted with a dry brush: streaks along the stroke, chipped edges."""
    if wear <= 0:                                            # small words stay clean: they must be read on a phone
        return mask
    m = np.asarray(mask, np.float32) / 255
    h, w = m.shape
    edge = 1 - cv2.GaussianBlur(m, (0, 0), 5)
    hole = (noise(w, h, 9, .8, seed) > 2.75 - wear * .2 - edge * 1.1) | (noise(w, h, 1.3, 1.3, seed + 1) > 2.9 - edge * 1.2)
    return Image.fromarray((m * np.where(hole, .12, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.5))


def letters(parts: list, size: int, folder: Path, latin="num", depth=7, outline=7, wear=1.0, slant=.13, seed=3) -> Image.Image:
    """One line of several colours: outline, depth to the lower right, worn face."""
    pad, gap = outline + depth + 14 + int(size * .12), int(size * .2)          # room for marks that reach past the letters: offset() wraps around
    w = sum(width(t, size, folder, latin) for t, _ in parts) + gap * (len(parts) - 1)
    box = (w + 2 * pad, int(size * 1.5) + 2 * pad)
    full, im, x = Image.new("L", box), Image.new("RGBA", box), pad
    faces = []
    for t, c in parts:
        m = Image.new("L", box)
        d = ImageDraw.Draw(m)
        for s, f in runs(t, size, folder, latin):
            d.text((x, pad + size * 1.08), s, font=f, fill=255, anchor="ls")
            x += d.textlength(s, font=f)
        x += gap
        faces.append((m, COL[c]))
        full = ImageChops.lighter(full, m)
    fat = full.filter(ImageFilter.MaxFilter(outline * 2 + 1))
    blk = Image.new("L", box)
    for k in range(depth + 1):
        blk = ImageChops.lighter(blk, ImageChops.offset(fat, k // 2, k))
    im.paste((4, 3, 3, 255), mask=ImageChops.offset(blk, 5, 8).filter(ImageFilter.GaussianBlur(6)))
    im.paste((6, 5, 4, 255), mask=blk)
    for m, c in faces:
        if DEEP[c]:
            for k in range(depth, 0, -1):
                im.paste(DEEP[c] + (255,), mask=ImageChops.offset(m, k // 2, k))
        shade = Image.new("RGB", box, c)
        g = np.linspace(1.06, .9, box[1])[:, None, None]
        shade = Image.fromarray(np.clip(np.asarray(shade) * g, 0, 255).astype(np.uint8))
        im.paste(shade, mask=brushed(m, seed, wear))
        seed += 2
    if slant:
        im = im.transform((im.width + int(slant * im.height), im.height), Image.AFFINE, (1, slant, -slant * im.height, 0, 1, 0), resample=Image.BICUBIC)
    return im.crop(im.getbbox())


def stroke(w: int, h: int, seed: int, colour=(205, 12, 16)) -> Image.Image:
    """A dry paint stroke: full in the middle, bristles running out at both ends."""
    n = noise(w, h, w / 14, .9, seed) * .5 + noise(w, h, w / 5, 2.2, seed + 1) * .5
    x, y = np.linspace(0, 1, w)[None], np.linspace(-1, 1, h)[:, None]
    wave = noise(w, 1, w / 12, 1, seed + 2)[0][None] * .05
    body = 1.25 - np.abs(y + wave) ** 5 * 1.3 - np.clip((.13 - x) / .13, 0, 1) ** 1.3 * 1.9 - np.clip((x - .87) / .13, 0, 1) ** 1.3 * 1.9 + n * .2
    a = np.clip((body - .1) * 4, 0, 1)
    tone = np.clip(1 + n * .1, .72, 1.2)[..., None]
    rgb = np.clip(np.array(colour, np.float32)[None, None] * tone, 0, 255)
    return Image.fromarray(np.dstack([rgb, a * 255]).astype(np.uint8), "RGBA")


def paper(parts: list, size: int, folder: Path, seed=4) -> Image.Image:
    """Torn old paper with black and red words."""
    gap = int(size * .22)
    tw = sum(width(t, size, folder) for t, _ in parts) + gap * (len(parts) - 1)
    w, h, r = tw + 76, int(size * 1.34) + 26, random.Random(seed)
    s, m = 2, Image.new("L", (w * 2, h * 2))
    jag = lambda a, b, k, fix, amp, hor: [((a + (b - a) * i / k, fix + r.uniform(-amp, amp)) if hor else (fix + r.uniform(-amp, amp), a + (b - a) * i / k)) for i in range(k + 1)]
    p = jag(10, w - 10, 46, 9, 2.6, True) + jag(9, h - 9, 9, w - 11, 6, False) + jag(w - 10, 10, 46, h - 9, 2.6, True) + jag(h - 9, 9, 9, 11, 6, False)
    ImageDraw.Draw(m).polygon([(a * s, b * s) for a, b in p], fill=255)
    m = m.resize((w, h), Image.LANCZOS)
    inner = cv2.GaussianBlur(np.asarray(m, np.float32) / 255, (0, 0), 9)[..., None]
    n = (noise(w, h, 14, 9, seed) * .035 + noise(w, h, .9, .9, seed + 1) * .018)[..., None]
    rgb = np.clip((np.array([244, 226, 184], np.float32) * np.clip(inner * 1.25 - .12, .45, 1) ** .8) * (1 + n), 0, 255)
    im = Image.fromarray(np.dstack([rgb, np.asarray(m)]).astype(np.uint8), "RGBA")
    d, x = ImageDraw.Draw(im), 38
    for t, c in parts:
        for piece, f in runs(t, size, folder, "num"):
            d.text((x, 13 + size * 1.03), piece, font=f, fill=COL[c] + (255,), anchor="ls")
            x += d.textlength(piece, font=f)
        x += gap
    out = Image.new("RGBA", (w + 30, h + 30))
    sh = Image.new("L", out.size)
    sh.paste(m, (12, 16))
    out.paste((0, 0, 0, 220), mask=sh.filter(ImageFilter.GaussianBlur(7)))
    out.alpha_composite(im, (6, 6))
    return out.rotate(1.0, resample=Image.BICUBIC, expand=True)


def golden(im: np.ndarray, colour: float = 1.22, bright: float = .40) -> np.ndarray:
    """Warm light, full colour, crisp fur. BGR in and out."""
    x = im.astype(np.float32) / 255
    a, b = np.percentile(x, .5), np.percentile(x, 99.6)
    x = np.clip((x - a) / max(b - a, .2), 0, 1)
    x = x ** np.clip(np.log(bright) / np.log(max(float(x.mean()), .02)), .7, 1.35)
    g = x.mean(axis=2, keepdims=True)
    x = np.clip(g + (x - g) * colour, 0, 1)
    x = x * (1 - g) * np.array([.97, 1, 1.0], np.float32) + x * g * np.array([.9, 1.0, 1.07], np.float32)
    x = np.clip(.5 + (np.clip(x, 0, 1) - .5) * 1.12 + .01, 0, 1)
    o = (x * 255).astype(np.uint8)
    return cv2.addWeighted(o, 1.45, cv2.GaussianBlur(o, (0, 0), 1.6), -.45, 0)


def apart(im: np.ndarray, box: list) -> np.ndarray:
    """How much each pixel belongs to the animal (0-1), found inside its box [x0, y0, x1, y1] 0-1 with GrabCut."""
    h, w = 360, 640
    sm = cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA)
    m = np.zeros((h, w), np.uint8)
    x0, y0, x1, y1 = (int(v * k) for v, k in zip(box, (w, h, w, h)))
    a, b = np.zeros((1, 65)), np.zeros((1, 65))
    cv2.grabCut(sm, m, (x0, y0, max(x1 - x0, 2), max(y1 - y0, 2)), a, b, 6, cv2.GC_INIT_WITH_RECT)
    f = np.isin(m, (1, 3)).astype(np.uint8)
    f = cv2.morphologyEx(cv2.morphologyEx(f, cv2.MORPH_CLOSE, np.ones((11, 11))), cv2.MORPH_OPEN, np.ones((5, 5)))
    return np.clip(cv2.GaussianBlur(cv2.resize(f.astype(np.float32), (im.shape[1], im.shape[0])), (0, 0), 5), 0, 1)


def deep(im: np.ndarray, fg: np.ndarray, light: list, dark: float, sunny: float = .8) -> np.ndarray:
    """A dark, crisp place around a bright animal: haze taken out, local contrast up, deep greens, the sun only near light [x, y, radius]."""
    lab = cv2.cvtColor(im, cv2.COLOR_BGR2LAB)
    lab[..., 0] = cv2.createCLAHE(1.8, (6, 4)).apply(lab[..., 0])
    b = cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)
    b = cv2.addWeighted(b, 1.7, cv2.GaussianBlur(b, (0, 0), 1.8), -.7, 0).astype(np.float32) / 255
    b = np.clip((b - .08) / .92, 0, 1) ** 1.3
    g = b.mean(axis=2, keepdims=True)
    b = np.clip(g + (b - g) * 1.02, 0, 1)
    h, w = b.shape[:2]
    xx, yy = np.meshgrid(np.linspace(0, 1, w), np.linspace(0, 1, h))
    sun = np.exp(-(((xx - light[0]) / light[2]) ** 2 + ((yy - light[1]) / (light[2] * 1.3)) ** 2))[..., None]
    cool = b * np.array([.84, .98, .88], np.float32) * dark
    warm = np.clip(b * np.array([.74, 1.0, 1.16], np.float32) * 1.05, 0, 1)
    b = cool * (1 - sun) + warm * sun
    ang = np.arctan2(yy - light[1] + .25, xx - light[0] + .12)             # sunbeams from above that corner, only on the place behind the animal
    beam = (.62 + .38 * np.sin(ang * 23) * np.sin(ang * 9 + 1))[..., None] * np.exp(-(((xx - light[0]) / (light[2] * 1.25)) ** 2 + ((yy - light[1]) / (light[2] * 1.7)) ** 2))[..., None]
    b = 1 - (1 - b) * (1 - np.clip(beam * np.array([.16, .52, .80], np.float32) * sunny, 0, 1))
    f = fg[..., None]
    a = im.astype(np.float32) / 255
    a = np.clip(.5 + (a - .5) * 1.1, 0, 1)
    return np.clip((a * f + b * (1 - f)) * 255, 0, 255).astype(np.uint8)


def largest(parts, folder, want, top, latin="num") -> int:
    for s in range(top, 30, -2):
        if sum(width(t, s, folder, latin) for t, _ in parts) + int(s * .2) * (len(parts) - 1) + .13 * s * 1.5 <= want:
            return s
    return 30


def render(c: dict, base: Path, folder: Path) -> Image.Image:
    read = lambda n: cv2.imread(str(base / n))
    p = read(c["picture"])
    p = p[:, ::-1] if c.get("flip") else p
    x, y, w = c.get("crop", [0, 0, 1])
    pw = int(p.shape[1] * w)
    more = int(p.shape[1] * x) + pw - p.shape[1]
    if more > 0:                                             # the crop may reach past the right edge: that side lies in the dark behind the words
        p = cv2.copyMakeBorder(p, 0, 0, 0, more, cv2.BORDER_REFLECT)
    ph = int(pw * H / W)
    x0, y0 = p.shape[1] - pw if more > 0 else int(p.shape[1] * x), min(int(p.shape[0] * y), max(p.shape[0] - ph, 0))
    p = golden(cv2.resize(p[y0:y0 + ph, x0:x0 + pw], (W, H), interpolation=cv2.INTER_LANCZOS4), c.get("colour", 1.22), c.get("bright", .40))
    if c.get("animal"):
        p = deep(p, apart(p, c["animal"]), c.get("light", [.1, .05, .3]), c.get("dark", .62), c.get("sunny", .8))
    p = p.astype(np.float32)
    xx, yy = np.meshgrid(np.linspace(0, 1, W), np.linspace(0, 1, H))
    e = c.get("dark_from", .5)
    dark = np.clip((xx - e) / .2, 0, 1)[..., None] ** 1.2 * .93
    p = p * (1 - dark) + np.array([20, 26, 16], np.float32) * (1 + noise(W, H, 60, 40, 8)[..., None] * .16) * dark
    if c.get("ghost"):
        gx, gy, gs = c.get("ghost_at", [.56, .2, .62])
        s = int(H * gs)
        f = cv2.cvtColor(cv2.resize(read(c["ghost"]), (s, s)), cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
        u, v = np.meshgrid(np.linspace(-1, 1, s), np.linspace(-1, 1, s))
        a = np.clip(1.25 - (u ** 2 + v ** 2) ** .5 * 1.3, 0, 1) * c.get("ghost_strength", .6)
        lay, alp = np.zeros((H, W), np.float32), np.zeros((H, W), np.float32)
        X, Yy = int(W * gx - s / 2), int(H * gy - s / 2)
        sl = (slice(max(Yy, 0), min(Yy + s, H)), slice(max(X, 0), min(X + s, W)))
        fr = (slice(sl[0].start - Yy, sl[0].stop - Yy), slice(sl[1].start - X, sl[1].stop - X))
        lay[sl], alp[sl] = f[fr], a[fr]
        if c.get("keep"):                                    # the live animal stands in front of its ghost: [cx, cy, rx, ry]
            for cx, cy, rx, ry in c["keep"]:
                alp *= np.clip((((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2) ** .5 * 3 - 2.6, 0, 1)
        p = p * (1 - alp[..., None]) + lay[..., None] ** 1.15 * np.array([172, 196, 178], np.float32) * alp[..., None]
    vig = np.clip(1.12 - ((xx - .45) ** 2 * 1.0 + (yy - .5) ** 2 * 1.2), .55, 1)[..., None]
    im = Image.fromarray(np.clip(p * vig, 0, 255).astype(np.uint8)[..., ::-1]).convert("RGBA")
    L, RR = c.get("text_from", 706), W - 22
    k, low = 1.0, c.get("text_to", 704)                      # the English line ends left of the lower right corner, where YouTube lays the running time
    sz = lambda parts, want, top, latin="num": int(largest(parts, folder, want, top, latin) * k)
    air = 46 if c.get("bullet") else 0
    while True:
        lab = paper(c["label"], sz(c["label"], RR - L - 150, 62), folder)
        a = letters([[c["a"], "y"]], sz([[c["a"], "y"]], RR - L - 20, 210), folder, depth=10, outline=7, seed=3)
        b = letters(c["b"], sz(c["b"], RR - L - 20, 150), folder, depth=8, outline=6, seed=12)
        t = letters([[c["tagline"], "w"]], sz([[c["tagline"], "w"]], RR - L - 150, 54), folder, depth=3, outline=3, wear=0, slant=.06, seed=20)
        n = letters([[c["english"], "y"]], sz([[c["english"], "y"]], W - 130 - L, 54, "osw"), folder, "osw", depth=3, outline=4, wear=0, slant=.16, seed=30)
        need = 8 + lab.height + air + a.height + b.height + t.height + 8 + n.height + 14
        if need - 4 * 27 <= low or k < .7:          # the soft shadows of two lines may overlap
            break
        k -= .02
    gap = max(min((low - need) // 4, 10), -27)
    yy0 = 8
    im.alpha_composite(lab, (RR - lab.width + 6, yy0))
    yy0 += lab.height + gap + air
    cx = lambda q: L + (RR - L - q.width) // 2
    im.alpha_composite(stroke(min(a.width + 130, W - L + 90), int(a.height * .36), 5), (max(cx(a) - 90, 0), yy0 + int(a.height * .6)))
    im.alpha_composite(a, (cx(a), yy0))
    if c.get("bullet"):
        q = read(c["bullet"])
        bx, by, bw = c.get("bullet_at", [W - 330, yy0 - 22, 230])
        bh = int(bw * q.shape[0] / q.shape[1])
        pad, trail = 60, 260                                  # drawn level with its hot trail, then tilted as one piece
        lay = np.zeros((bh + 2 * pad, bw + trail + 2 * pad, 3), np.float32)
        al = np.zeros(lay.shape[:2], np.float32)
        q = cv2.resize(q, (bw, bh), interpolation=cv2.INTER_AREA).astype(np.float32)
        m = np.clip((cv2.GaussianBlur(q.max(axis=2), (0, 0), 1) - 10) / 24, 0, 1)
        yy1, xx1 = np.mgrid[0:lay.shape[0], 0:lay.shape[1]].astype(np.float32)
        far = np.clip((xx1 - pad) / trail, 0, 1) * np.clip((pad + trail + bw * .2 - xx1) / (bw * .2), 0, 1)
        hot = np.exp(-((yy1 - pad - bh / 2) / (2 + far * bh * .3)) ** 2) * far ** 1.4
        lay += np.array([40, 150, 255], np.float32) * (.75 + .25 * noise(lay.shape[1], lay.shape[0], 30, .8, 6)[..., None])
        al = np.maximum(al, hot * .95)
        r = (slice(pad, pad + bh), slice(pad + trail, pad + trail + bw))
        lay[r] = lay[r] * (1 - m[..., None]) + np.clip(q * 1.3, 0, 255) * m[..., None]
        al[r] = np.maximum(al[r] * (1 - m), m)
        piece = Image.fromarray(np.dstack([np.clip(lay, 0, 255)[..., ::-1], al * 255]).astype(np.uint8), "RGBA").rotate(c.get("tilt", 5), resample=Image.BICUBIC, expand=True)
        at = (bx - trail - pad, by - (piece.height - bh) // 2)
        cut = piece.crop((max(-at[0], 0), max(-at[1], 0), min(piece.width, W - at[0]), min(piece.height, H - at[1])))
        im.alpha_composite(cut, (max(at[0], 0), max(at[1], 0)))
    yy0 += a.height + gap
    im.alpha_composite(b, (cx(b), yy0))
    yy0 += b.height + gap
    s = stroke(min(t.width + 150, W - L), t.height + 8, 9)
    im.alpha_composite(s, (cx(s), yy0))
    im.alpha_composite(t, (cx(t), yy0 + 3))
    yy0 += s.height + gap
    im.alpha_composite(n, (L, yy0))
    im.alpha_composite(stroke(int(n.width * .86), 12, 14, (255, 217, 12)), (L + int(n.width * .05), yy0 + n.height - 4))
    return im.convert("RGB")


if __name__ == "__main__":
    import settings
    f = Path(sys.argv[1])
    render(json.loads(f.read_text(encoding="utf-8")), f.parent, settings.at(settings.load()["fonts_dir"])).save(sys.argv[2], quality=94)
    print("wrote", sys.argv[2])
