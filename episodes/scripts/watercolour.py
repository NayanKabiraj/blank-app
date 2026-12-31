"""Watercolour finish: the same paper grain, pigment blotches and softened colour on every clip.

    python3 episodes/scripts/watercolour.py IN_DIR OUT_DIR name [name ...]
"""
import subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

STRONG = set()          # clip names that need broader washes; it blurs realistic clips, so redraw those instead


def paper(p, w=1920, h=1080):
    r = np.random.default_rng(7)
    def n(s, b): 
        a = np.asarray(Image.fromarray((r.random((h // s + 2, w // s + 2)) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC).filter(ImageFilter.GaussianBlur(b)), np.float32)
        return (a - a.mean()) / a.std()
    g = 247 + 3.2 * n(2, .8) + 2.2 * n(5, 1.5) + 4.0 * n(160, 40) + 2.6 * n(60, 14)
    Image.fromarray(np.stack([g + 3, g, g - 9], 2).clip(0, 255).astype(np.uint8)).save(p)


def one(a):
    s, d, pp = a; k = 5 if s.stem in STRONG else 2
    vf = (f"[0:v]scale=1280:720,median=radius={k},unsharp=7:7:{0.9 if k > 2 else 0.5}:7:7:0,scale=1920:1080:flags=lanczos,"
          "eq=saturation=0.86:contrast=0.98:brightness=0.035,curves=r='0/0.07 0.5/0.52 1/0.99':g='0/0.08 0.5/0.52 1/0.98':b='0/0.11 0.5/0.50 1/0.94',"
          "huesaturation=colors=r:saturation=-0.18:hue=8,format=gbrp[v];[1:v]format=gbrp[p];[v][p]blend=all_mode=multiply:shortest=1,format=yuv420p")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(s), "-loop", "1", "-r", "24", "-i", str(pp), "-filter_complex", vf, "-map", "0:a?", "-c:a", "copy",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-shortest", str(d)], check=True)
    return d.name


if __name__ == "__main__":
    a, b = Path(sys.argv[1]), Path(sys.argv[2]); b.mkdir(parents=True, exist_ok=True); pp = b / "paper.png"; paper(pp)
    with ThreadPoolExecutor(3) as ex:
        print(*ex.map(one, [(a / f"{n}.mp4", b / f"{n}.mp4", pp) for n in sys.argv[3:]]))
