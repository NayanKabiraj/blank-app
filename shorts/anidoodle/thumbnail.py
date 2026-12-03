"""Thumbnail for a chalkboard Short: the finished board (the frame at the end of the last content scene) with the headline in big outlined type BELOW the chalk art, so the
drawing stays readable. No network, no stock photo."""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from ..stockreel import thumbnail as base


def for_script(script, frame: Path, out_jpg: Path) -> Path:
    text = (getattr(script, "thumbnail_text", "") or getattr(script, "hook_text", "") or script.title).upper()
    img = Image.open(frame).convert("RGB").resize((1080, 1920))
    d = ImageDraw.Draw(img)
    font = ImageFont.truetype(str(base._font_for(text)), 130)
    lines = base._wrap(d, text, font, 960)[:2]
    y = 1450
    for ln in lines:
        w = d.textlength(ln, font=font)
        d.text(((1080 - w) / 2, y), ln, font=font, fill=(255, 214, 90), stroke_width=8, stroke_fill=(20, 18, 30))
        y += 150
    for q in (92, 85, 75, 60):
        img.save(out_jpg, quality=q, optimize=True)
        if out_jpg.stat().st_size < 1_900_000:
            break
    return out_jpg
