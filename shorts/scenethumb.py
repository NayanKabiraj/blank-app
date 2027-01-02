"""Scene thumbnails: one full-frame story picture per film, a different idea every time (owner, 1 Jan 2027: "each thumbnail must have some distinguishing factor, all look like one").

    python3 -m shorts.scenethumb thumb.json out.jpg          # make it
    python3 -m shorts.scenethumb check out.jpg [name]        # refuse a picture that looks like an earlier one; with a name it is added to the record

thumb.json: {"frame": still, "concept": one sentence, "flip": false, "crop": [x, y, width] in 0-1, "grade": {"bright", "contrast", "color", "tint": [r, g, b], "gamma"}, "dark": [[x0, y0, x1, y1, strength]],
 "glow": [[x, y, radius, [r, g, b], strength]], "text": [{"t", "xy", "size", "rgb", "font": dev|dev2|latin, "anchor": "lm", "plate": [r, g, b], "stroke"}]}. Positions are pixels of 1280x720.
The record (strategy/thumbnail-record.json) holds a tiny copy (16x9) of every thumbnail, so "looks the same" is measured, not guessed.
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter

from shorts.posterthumb import font

W, H = 1280, 720
ROOT = Path(__file__).resolve().parent.parent
REC = ROOT / "strategy" / "thumbnail-record.json"
FONT = {"dev": "Khand-Devanagari-Bold.ttf", "latin": "Anton-Latin.ttf", "osw": "Oswald-Latin-Bold.ttf"}
LIKE = .5                                                    # each of the 13 look-alikes of Dec 2026 has a partner at .53 to .87; the new scene pictures stay under .45


def picture(c: dict, base: Path) -> Image.Image:
    im = Image.open(base / c["frame"]).convert("RGB")
    if c.get("flip"):
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    x, y, w = c.get("crop", [0, 0, 1])
    bw = im.width * w
    bh = bw * 9 / 16
    im = im.crop((int(im.width * x), int(im.height * y), int(im.width * x + bw), int(im.height * y + bh))).resize((W, H), Image.LANCZOS)
    g = c.get("grade", {})
    if g.get("gamma"):
        im = im.point(lambda v: int(255 * (v / 255) ** g["gamma"]))
    for k, f in (("bright", ImageEnhance.Brightness), ("contrast", ImageEnhance.Contrast), ("color", ImageEnhance.Color)):
        if k in g:
            im = f(im).enhance(g[k])
    if "tint" in g:
        im = Image.merge("RGB", [ch.point(lambda v, t=t: min(255, int(v * t))) for ch, t in zip(im.split(), g["tint"])])
    im = im.filter(ImageFilter.UnsharpMask(3, 60, 2))
    for x0, y0, x1, y1, s in c.get("dark", []):
        m = Image.new("L", (W, H), 0)
        ImageDraw.Draw(m).rectangle([x0, y0, x1, y1], fill=int(255 * s))
        im = Image.composite(Image.new("RGB", (W, H)), im, m.filter(ImageFilter.GaussianBlur(70)))
    for gx, gy, r, rgb, s in c.get("glow", []):
        m = Image.new("RGB", (W, H))
        ImageDraw.Draw(m).ellipse([gx - r, gy - r, gx + r, gy + r], fill=tuple(int(v * s) for v in rgb))
        im = ImageChops.screen(im, m.filter(ImageFilter.GaussianBlur(r * .6)))
    return im


def render(spec: str, out: str) -> None:
    c = json.loads(Path(spec).read_text())
    im = picture(c, Path(spec).parent)
    for t in c["text"]:
        f = font(FONT[t.get("font", "dev")], t["size"])
        st, a = t.get("stroke", 8), t.get("anchor", "lm")
        sh = Image.new("RGBA", (W, H))
        d = ImageDraw.Draw(sh)
        box = d.textbbox(t["xy"], t["t"], font=f, anchor=a)
        assert box[0] > 12 and box[2] < W - 12 and box[1] > 0 and box[3] < H, f"{t['t']} leaves the picture: {box}"
        assert not (box[2] > W - 190 and box[3] > H - 75), f"{t['t']} is under the running time"
        if t.get("plate"):
            d.rectangle([box[0] - 22, box[1] - 12, box[2] + 22, box[3] + 14], fill=tuple(t["plate"]) + (255,))
        else:
            d.text((t["xy"][0] + 5, t["xy"][1] + 7), t["t"], font=f, anchor=a, fill=(0, 0, 0, 200), stroke_width=st, stroke_fill=(0, 0, 0, 200))
            sh = sh.filter(ImageFilter.GaussianBlur(5))
            d = ImageDraw.Draw(sh)
        d.text(t["xy"], t["t"], font=f, anchor=a, fill=tuple(t["rgb"]), stroke_width=0 if t.get("plate") else st, stroke_fill=(10, 6, 2, 255))
        im = Image.alpha_composite(im.convert("RGBA"), sh).convert("RGB")
    im.save(out, quality=93)
    print("wrote", out)


def small(path) -> list:
    return list(Image.open(path).convert("RGB").resize((16, 9), Image.BOX).tobytes())


def like(a: list, b: list, cols: int = 16) -> float:
    """1 = the same picture, 0 = nothing in common: where things stand on a 16x9 grid. Each row loses its own mean first, because every landscape is light above and dark below."""
    def flat(s: list) -> list:
        o = []
        for r in range(27):                                  # 9 rows x 3 colours, the first cols columns
            v = [s[k] for k in range(r // 3 * 48 + r % 3, r // 3 * 48 + cols * 3, 3)]
            m = sum(v) / cols
            o += [x - m for x in v]
        return o
    a, b = flat(a), flat(b)
    return sum(x * y for x, y in zip(a, b)) / ((sum(x * x for x in a) * sum(y * y for y in b)) ** .5 or 1)


def check(path: str, name: str = "", concept: str = "", kind: str = "") -> float:
    """kind "hero": made by junglethumb-ai/rendering/hero_poster.py. Its words and dark right side stand in the same place by the owner's wish, so two of them are compared by the picture half (9 columns)."""
    rec = json.loads(REC.read_text()) if REC.exists() else []
    s = small(path)
    near = sorted(((round(like(s, r["small"], 9 if kind == "hero" and r.get("kind") == "hero" else 16), 2), r["name"]) for r in rec if r["name"] != name), reverse=True)[:3]
    top = near[0][0] if near else 0
    print("closest:", near, "-> DIFFERENT" if top < LIKE else "-> TOO ALIKE, choose another picture idea")
    if name and top < LIKE:
        rec = [r for r in rec if r["name"] != name] + [{"name": name, "concept": concept, **({"kind": kind} if kind else {}), "small": s}]
        REC.write_text("[\n" + ",\n".join(json.dumps(r, ensure_ascii=False) for r in rec) + "\n]\n")
    return top


if __name__ == "__main__":
    if sys.argv[1] == "check":
        raise SystemExit(check(*sys.argv[2:]) >= LIKE)
    render(*sys.argv[1:3])
