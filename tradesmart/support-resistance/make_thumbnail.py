"""Sample thumbnail (1280x720): two SIMULATED charts split by a gold line, Devanagari headline drawn with Pillow raqm. The presenter is not in it (no VideoExpress clip yet)."""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).parent
DEVA = "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Bold.ttf"
LATIN = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
F = lambda p, s: ImageFont.truetype(p, s, layout_engine=ImageFont.Layout.RAQM)


def fit(im, w, h):
    s = max(w / im.width, h / im.height)
    im = im.resize((int(im.width * s), int(im.height * s)))
    x, y = (im.width - w) // 2, (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))


c = Image.new("RGB", (1280, 720), "#0b1530")
c.paste(fit(Image.open(HERE / "charts/c1_hook.png").convert("RGB").crop((0, 100, 1280, 720)), 636, 720), (0, 0))
c.paste(fit(Image.open(HERE / "charts/c3_support.png").convert("RGB").crop((0, 100, 1280, 720)), 636, 720), (644, 0))
d = ImageDraw.Draw(c)
d.rectangle((636, 0, 644, 720), fill="#f5c542")


def outlined(x, y, t, font, fill):
    d.text((x, y), t, font=font, fill=fill, stroke_width=7, stroke_fill="black")


h = F(DEVA, 118)
a, b = "सपोर्ट और ", "रेज़िस्टेंस"
wa, wb = d.textlength(a, font=h), d.textlength(b, font=h)
x = (1280 - wa - wb) / 2
outlined(x, 300, a, h, "white")
outlined(x + wa, 300, b, h, "#f5c542")
t = "एक लाइन नहीं, एक ज़ोन"
tf = F(DEVA, 54)
tw = d.textlength(t, font=tf)
bx = (1280 - tw) / 2 - 30
d.rectangle((bx, 520, bx + tw + 60, 610), fill="#d71919")
d.text((bx + 30, 528), t, font=tf, fill="white")
for xy, label in (((24, 24), "TradeSmart India"), ((880, 650), "शैक्षणिक वीडियो")):
    f = F(DEVA if any("\u0900" <= ch <= "\u097f" for ch in label) else LATIN, 32)
    w = d.textlength(label, font=f)
    d.rectangle((xy[0], xy[1], xy[0] + w + 36, xy[1] + 56), fill="#1b2a60")
    d.text((xy[0] + 18, xy[1] + 4), label, font=f, fill="white")
c.save(HERE / "thumbnail_sample.jpg", quality=90)
print("thumbnail_sample.jpg")
