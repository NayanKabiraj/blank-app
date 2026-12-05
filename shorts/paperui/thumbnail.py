"""Thumbnail for a Paper UI video: a finished card (a frame of the video) under a terracotta headline band in big white type. No network."""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from ..stockreel import thumbnail as base


def for_script(script, frame: Path, out_jpg: Path, short: bool = True) -> Path:
    text = (getattr(script, "thumbnail_text", "") or getattr(script, "hook_text", "") or script.title).upper()
    size = (1080, 1920) if short else (1280, 720)
    img = Image.open(frame).convert("RGB").resize(size)
    d = ImageDraw.Draw(img)
    fs = 120 if short else 96
    font = ImageFont.truetype(str(base._font_for(text)), fs)
    lines = base._wrap(d, text, font, size[0] - 120)[:2]
    lh = int(fs * 1.15)
    band_h = lh * len(lines) + 60
    y0 = (size[1] - band_h - 150) if short else (size[1] - band_h - 20)
    band = Image.new("RGBA", size, (0, 0, 0, 0))
    ImageDraw.Draw(band).rounded_rectangle((40, y0, size[0] - 40, y0 + band_h), radius=36, fill=(217, 105, 74, 245))
    img = Image.alpha_composite(img.convert("RGBA"), band).convert("RGB")
    d = ImageDraw.Draw(img)
    y = y0 + 30
    for ln in lines:
        w = d.textlength(ln, font=font)
        d.text(((size[0] - w) / 2, y), ln, font=font, fill=(255, 255, 255), stroke_width=4, stroke_fill=(120, 50, 30))
        y += lh
    for q in (92, 85, 75, 60):
        img.save(out_jpg, quality=q, optimize=True)
        if out_jpg.stat().st_size < 1_900_000:
            break
    return out_jpg
