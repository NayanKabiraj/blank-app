"""Claymation sample: "How an arch holds itself up" (6 s, 12 fps on twos, plasticine look). Built on the vendored skill `.claude/skills/blender-claymation` (claylib, MIT, angrypenguinpng).

Eleven lumpy clay voussoirs drop onto two clay piers, springers first, the keystone last (squash on landing); a clay weight then drops on top, the arch squeezes a hair and holds, the piers give a millimetre.

Run with the bpy module (no Blender install needed), after `pip install bpy==5.2.5`:
    python arch_clay.py -- --res 540 960 --samples 16 --out /tmp/clay/frames [--still 40] [--range 1 72]
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", ".claude", "skills", "blender-claymation", "scripts"))
from claylib import *  # noqa: E402,F403

FR = 72                      # 6 s at 12 fps
R_IN, R_OUT, DEPTH, N = 0.035, 0.052, 0.022, 11
CZ = 0.030                   # springing height (top of the piers)

OPTS = cli("arch_clay")
reset()
sc = setup_render(res=OPTS["res"], samples=OPTS["samples"], frames=FR)
sc.view_settings.exposure = -1.35
world((0.55, 0.50, 0.45), 0.25)

# ---- materials
table = clay("table", (0.22, 0.42, 0.30), rough=0.8, sss=0.03, bump=0.4, thumb=0.2, scale=0.5)
wall = clay("wall", (0.90, 0.84, 0.72), rough=0.85, sss=0.02, bump=0.2, thumb=0.0, scale=0.2)
pier_m = clay("pier", (0.46, 0.30, 0.20), rough=0.75, sss=0.04, bump=0.5, thumb=0.3, scale=0.3)
stone_a = clay("stoneA", (0.80, 0.52, 0.34), rough=0.7, sss=0.05, bump=0.5, thumb=0.3, scale=0.25, bumpdist=1.5)
stone_b = clay("stoneB", (0.72, 0.44, 0.28), rough=0.7, sss=0.05, bump=0.5, thumb=0.3, scale=0.25, bumpdist=1.5)
key_m = clay("keystone", (0.93, 0.70, 0.12), rough=0.6, sss=0.06, bump=0.5, thumb=0.3, scale=0.25, bumpdist=1.5)
load_m = clay("weight", (0.20, 0.40, 0.75), rough=0.6, sss=0.06, bump=0.5, thumb=0.35, scale=0.2, bumpdist=1.5)
glow_m = emissive("bokeh", (1.0, 0.78, 0.45), 14.0)

# ---- set: a tabletop with a backdrop close behind, fairy-light bokeh far behind
rounded_box("table", (0.7, 0.8, 0.02), (0, -0.3, -0.01), 0.004, table)
rounded_box("wall", (0.7, 0.02, 0.5), (0, 0.13, 0.2), 0.004, wall)
for i, (x, z) in enumerate(((-0.17, 0.12), (-0.09, 0.19), (0.0, 0.14), (0.09, 0.2), (0.17, 0.11), (0.05, 0.08))):
    sphere(f"bokeh{i}", 0.004, (x, 0.2, z), mat=glow_m, segs=16, rings=8)
piers = []
for sx in (-1, 1):
    p = rounded_box(f"pier{sx}", (0.022, DEPTH + 0.004, CZ), (sx * (R_IN + R_OUT) / 2, 0, CZ / 2), 0.003, pier_m, lumpy=0.0012)
    piers.append((p, sx))


def wedge(name, i, mat, gap=0.0016):
    a0 = math.pi - (i / N) * math.pi - gap / R_OUT
    a1 = math.pi - ((i + 1) / N) * math.pi + gap / R_OUT
    P = lambda r, a, y: (r * math.cos(a), y, r * math.sin(a))
    vs = [P(R_IN, a0, -DEPTH / 2), P(R_OUT, a0, -DEPTH / 2), P(R_OUT, a1, -DEPTH / 2), P(R_IN, a1, -DEPTH / 2),
          P(R_IN, a0, DEPTH / 2), P(R_OUT, a0, DEPTH / 2), P(R_OUT, a1, DEPTH / 2), P(R_IN, a1, DEPTH / 2)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)])
    me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    ob.location = (0, 0, CZ)
    b = ob.modifiers.new("bevel", "BEVEL")
    b.width, b.segments, b.limit_method = 0.0022, 3, "NONE"
    s = ob.modifiers.new("sub", "SUBSURF")
    s.levels = s.render_levels = 1
    smooth(ob)
    add_lumps(ob, 0.0009, seed=i, size=0.012)
    assign(ob, mat)
    return ob


order = [0, 10, 1, 9, 2, 8, 3, 7, 4, 6, 5]          # springers first, keystone last
stones = {i: wedge(f"v{i}", i, key_m if i == N // 2 else (stone_a if i % 2 else stone_b)) for i in range(N)}
land = {i: 10 + k * 3 for k, i in enumerate(order)}   # frame each stone lands
weight = sphere("weight", 0.011, (0, 0, 0.2), mat=load_m, lumpy=0.0006, seed=3)
TOP = CZ + R_OUT + 0.011
WF = land[N // 2] + 12                                 # the weight lands at this frame (about 58)

# ---- lights and camera
area_light("key", (-0.25, -0.35, 0.34), (0, 0, 0.05), 11, 0.35, (1.0, 0.95, 0.88))
area_light("fill", (0.35, -0.3, 0.15), (0, 0, 0.05), 2.2, 0.5, (0.75, 0.85, 1.0))
area_light("rim", (0.0, 0.3, 0.3), (0, 0, 0.05), 5, 0.3, (1.0, 0.92, 0.8))
camera((0.0, -0.44, 0.075), (0.0, 0.0, 0.058), lens=50, fstop=5.0, focus=0.44)
key_light = bpy.data.objects["key"]
boil = Boil(5)

# ---- animation: every frame is keyed, then held (constant interpolation)
for f in range(1, FR + 1):
    for i, st in stones.items():
        t = seg(f, land[i] - 6, land[i])
        h = (1 - ease_out_back(t, 1.2)) * 0.07 if f < land[i] else 0.0           # drops from 7 cm above
        sq = 1.0
        if i == N // 2 and land[i] <= f <= land[i] + 5:                           # keystone squash and settle
            u = (f - land[i]) / 5
            sq = 1 - 0.16 * math.sin(math.pi * min(1, u * 1.3)) * (1 - u)
        vis = 1.0 if f >= land[i] - 6 else 1e-4
        sink = 0.0
        if f >= WF:                                                                # the load squeezes the arch a hair
            sink = -0.0009 * ease(seg(f, WF, WF + 3)) * (1 - 0.3 * ease(seg(f, WF + 6, WF + 10)))
        b = boil.v() * 0.4 if land[i] - 6 <= f < land[i] else Vector((0, 0, 0))
        key(st, f, loc=(b.x, b.y, CZ + h + sink + (b.z if h else 0)), scale=(vis, vis, vis * sq))
    for p, sx in piers:
        nudge = sx * 0.0012 * ease(seg(f, WF + 3, WF + 8)) * (1 - 0.4 * ease(seg(f, WF + 10, WF + 14)))
        key(p, f, loc=(sx * (R_IN + R_OUT) / 2 + nudge, 0, CZ / 2))
    # the weight falls from above, squashes on landing, then settles with a little boil
    t = seg(f, WF - 8, WF)
    z = TOP + (1 - ease(t) ** 2) * 0.09 if f < WF else TOP - 0.0009 * ease(seg(f, WF, WF + 3))
    sqz = 1.0
    if f >= WF:
        u = seg(f, WF, WF + 6)
        sqz = 1 - 0.18 * math.sin(math.pi * min(1, u * 1.2)) * (1 - u)
    bw = boil.v() if f >= WF else Vector((0, 0, 0))
    wv = 1.0 if f >= WF - 8 else 1e-4
    key(weight, f, loc=(bw.x, bw.y, z + (0.011 * (1 - sqz) * -1)), scale=(wv * (1 + (1 - sqz) * 0.5), wv * (1 + (1 - sqz) * 0.5), wv * sqz))
    key_light.data.energy = 11 * (1 + boil.r.uniform(-0.012, 0.012))
    key_light.data.keyframe_insert("energy", frame=f)
constant_interp()
run(sc, OPTS)
