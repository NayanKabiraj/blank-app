"""Ink pass for the dark noir comic look: every clip gets the same few tones (ink black, blue-teal, pale moon cream), ink lines, and amber only where the clip has a light or an eye.

    python3 episodes/scripts/noir.py IN_DIR OUT_DIR name [name ...]      (names without .mp4; the clip's own sound is kept)
"""
import subprocess, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

W, H = 1280, 720
STOPS = np.array([0, .16, .34, .56, .78, 1.0])
COL = np.array([(5, 7, 11), (9, 22, 31), (20, 56, 70), (62, 104, 112), (176, 178, 152), (240, 230, 196)], np.float32)


def lut():
    """256 tones: flat steps with short soft edges, so the tone borders do not flicker."""
    x = np.arange(256) / 255; n = 5; y = x * n; f = y - np.floor(y)
    q = (np.floor(y) + np.clip((f - .5) / .34 + .5, 0, 1)) / n
    x = .72 * q + .28 * x
    return np.stack([np.interp(x, STOPS, COL[:, c]) for c in range(3)], 1).astype(np.float32)


LUT = lut()


def blur(a, r):
    return np.asarray(Image.fromarray(a).filter(ImageFilter.GaussianBlur(r)), np.float32)


def frame(rgb, lo, hi, g, red=False):
    f = rgb.astype(np.float32); L = f @ np.array([.3, .59, .11], np.float32)
    v = np.clip((L - lo) / (hi - lo), 0, 1) ** g; v8 = (v * 255).astype(np.uint8)
    out = LUT[blur(v8, 1.1).astype(np.uint8)]
    ink = np.clip((blur(v8, 2.4) - blur(v8, .8) - 5) / 12, 0, 1)[..., None]
    out = out * (1 - .92 * ink)
    r, gg, b = f[..., 0], f[..., 1], f[..., 2]; mx = np.maximum(f.max(2), 1)
    am = np.clip((r - b) / mx * 2.4 - 1.15, 0, 1) * np.clip((gg - .28 * r) / mx * 5, 0, 1) * np.clip((mx / hi) * 1.8 - .75, 0, 1)
    wide = blur((am * 255).astype(np.uint8), 26) / 255           # a tiger's coat is a big orange area, an eye or a lamp is a small spot in the dark
    am = am * np.clip(1.5 - wide * 9, 0, 1) * (mx / hi > .5)
    am = (blur((am * 255).astype(np.uint8), 1.0) / 255)[..., None]
    out = out * (1 - am) + np.array([236, 158, 38], np.float32) * (.45 + .55 * v[..., None]) * am
    if red:                                               # the one red thing of the shot stays red
        m = np.clip((r - np.maximum(gg, b)) / mx * 5 - 2.4, 0, 1) * np.clip(mx / 40 - .6, 0, 1); m = m * np.clip(blur((m * 255).astype(np.uint8), 9) / 255 * 6 - 1.6, 0, 1); m = (blur((m * 255).astype(np.uint8), 1.6) / 255)[..., None]
        out = out * (1 - m) + np.array([205, 24, 26], np.float32) * (.4 + .8 * np.sqrt(v[..., None])) * m
    return out.clip(0, 255).astype(np.uint8)


HUSH = {"ChukaN_d09": (.53, .67, .055, .11)}       # a stray small animal on the path: that spot is sunk into shadow (centre x, y, half width, half height)


RED = {"ChukaF_050", "ChukaF_045b"}                              # clips whose red object keeps its colour in the ink


LIFT = {"ChukaN_d04": (92, .82)}       # white level and gamma by hand: the hunter must be readable although the tiger below is much brighter


def clip(a):
    src, dst = a
    hush = None
    if src.stem in HUSH:
        cx, cy, rx, ry = HUSH[src.stem]; yy, xx = np.mgrid[0:H, 0:W]
        hush = np.clip(1.7 - np.sqrt(((xx / W - cx) / rx) ** 2 + ((yy / H - cy) / ry) ** 2), 0, 1).astype(np.float32)[..., None]
    rd = lambda *x: subprocess.run(["ffmpeg", "-v", "error", "-i", str(src), *x, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    s = np.frombuffer(rd("-vf", "fps=2,scale=320:180"), np.uint8).reshape(-1, 180, 320, 3).astype(np.float32) @ np.array([.3, .59, .11], np.float32)
    s = s[2:] if len(s) > 4 else s
    lo, hi = np.percentile(s, 4), max(np.percentile(s, 99.3), 40)        # one level per clip, so brightness never pumps
    m = np.clip((np.percentile(s, 80) - lo) / (hi - lo), .05, .9); g = float(np.clip(np.log(.42) / np.log(m), .55, 1.15))
    if src.stem in LIFT:
        hi, g = LIFT[src.stem]
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(src), "-vf", f"scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    q = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "24", "-i", "-", "-i", str(src), "-map", "0:v", "-map", "1:a?", "-vf", "scale=1920:1080:flags=lanczos",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "copy", str(dst)], stdin=subprocess.PIPE)
    while len(b := p.stdout.read(W * H * 3)) == W * H * 3:
        im = np.frombuffer(b, np.uint8).reshape(H, W, 3)
        if hush is not None:
            im = (im * (1 - hush) + np.array([1, 9, 12], np.float32) * hush).astype(np.uint8)
        q.stdin.write(frame(im, lo, hi, g, src.stem in RED).tobytes())
    q.stdin.close(); q.wait(); return dst.name


if __name__ == "__main__":
    a, b = Path(sys.argv[1]), Path(sys.argv[2]); b.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(4) as ex:
        print(*ex.map(clip, [(a / f"{n}.mp4", b / f"{n}.mp4") for n in sys.argv[3:]]))
