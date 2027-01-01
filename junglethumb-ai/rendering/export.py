"""Writes the finished files."""
import zipfile
from pathlib import Path

import cv2
import numpy as np


def save(im: np.ndarray, f: Path, quality: int = 93) -> Path:
    f.parent.mkdir(parents=True, exist_ok=True)
    while True:                                              # YouTube refuses thumbnails above 2 MB
        ok, b = cv2.imencode(f.suffix, im, [cv2.IMWRITE_JPEG_QUALITY, quality])
        if not ok:
            raise OSError(f"could not write {f}")
        if len(b) < 2_000_000 or quality < 60 or f.suffix != ".jpg":
            f.write_bytes(b.tobytes())
            return f
        quality -= 6


def bundle(files: list[Path], out: Path) -> Path:
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for f in files:
            z.write(f, f.name)
    return out
