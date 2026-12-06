#!/usr/bin/env python3
"""camera_path_preview.py <rig> [layout] [out.png]: plot a camera rig (top view and height over time). No Blender needed: the rig maths is reproduced from camera.rig_path by importing it lazily."""
import sys
import types
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT))
# camera.py imports bpy and mathutils at module level; stub them so the pure path maths can be used anywhere
for name in ("bpy", "mathutils"):
    sys.modules.setdefault(name, types.ModuleType(name))
import math  # noqa: E402

class V(tuple):
    def __new__(cls, *a):
        return super().__new__(cls, a[0] if len(a) == 1 else a)
    x = property(lambda s: s[0]); y = property(lambda s: s[1]); z = property(lambda s: s[2])
    def __add__(s, o): return V(*(a + b for a, b in zip(s, o)))
    def __sub__(s, o): return V(*(a - b for a, b in zip(s, o)))
    def __mul__(s, k): return V(*(a * k for a in s))
sys.modules["mathutils"].Vector = V
sys.modules["bpy"].types = types.SimpleNamespace()
sys.modules["bpy"].data = types.SimpleNamespace()
sys.modules["bpy"].context = types.SimpleNamespace()
core = types.ModuleType("shorts.cinematic3d.blender.core")
from shorts.cinematic3d.blender import core as _c  # noqa: E402,F401  (stubs above make this import work)
from shorts.cinematic3d.blender import camera  # noqa: E402

rig = sys.argv[1] if len(sys.argv) > 1 else "orbit_dolly"
layout = sys.argv[2] if len(sys.argv) > 2 and not sys.argv[2].endswith(".png") else "subject_center"
out = Path(sys.argv[-1]) if sys.argv[-1].endswith(".png") else Path("/tmp/camera_path.png")
fn = camera.rig_path(rig, V(0.0, 0.0, 0.0), layout, 8.0, 3)
pts = [fn(i / 60)[0] for i in range(61)]
img = Image.new("RGB", (640, 320), "#10131c")
d = ImageDraw.Draw(img)
xs, ys, zs = [p[0] for p in pts], [p[1] for p in pts], [p[2] for p in pts]
def sx(v, lo, hi, w, o): return o + (v - lo) / max(hi - lo, 1e-6) * (w - 20) + 10
lo_x, hi_x, lo_y, hi_y = min(xs), max(xs), min(ys), max(ys)
d.rectangle((0, 0, 320, 320), outline="#2a3142")
poly = [(sx(x, lo_x, hi_x, 320, 0), 310 - (y - lo_y) / max(hi_y - lo_y, 1e-6) * 290) for x, y in zip(xs, ys)]
d.line(poly, fill="#5aa9ff", width=3)
d.ellipse((poly[0][0] - 5, poly[0][1] - 5, poly[0][0] + 5, poly[0][1] + 5), fill="#4dff88")
d.ellipse((poly[-1][0] - 5, poly[-1][1] - 5, poly[-1][0] + 5, poly[-1][1] + 5), fill="#ff6b6b")
tz = [(330 + i / 60 * 300, 310 - (z - min(zs)) / max(max(zs) - min(zs), 1e-6) * 290) for i, z in enumerate(zs)]
d.line(tz, fill="#ffb347", width=3)
d.text((10, 6), f"{rig} / {layout}: top view (green start, red end)", fill="#d8e0f0")
d.text((330, 6), "height over time", fill="#d8e0f0")
img.save(out)
print(out, f"travel x {hi_x - lo_x:.2f} y {hi_y - lo_y:.2f} z {max(zs) - min(zs):.2f}")
