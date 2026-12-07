"""The Lion and the Clever Rabbit: a Panchatantra-style fable as a hand-painted storybook, 7 shots cut at the narration scene starts (env STORYBOOK_TIMELINE / CLAY-style timeline.json).

  0 forest at dawn: the lion strolls in under a mandala sun and roars; birds scatter
  1 the rabbit under a tree thinks (blinks, ear flick, paw up)
  2 the deal: pawprints appear along the path to the lion's cave
  3 dusk: the sun sinks while the rabbit strolls slowly; the lion paces and roars
  4 the excuse: the rabbit bows and gestures, a bubble shows "another lion"; the lion's mane puffs; both walk off
  5 the well: the lion sees a reflection, roars, leaps in; splash and ripples; the rabbit peeks over the rim
  6 golden hour: the forest is free; the rabbit waves, birds return
  7 closing lotus mandala
Run (bpy module): STORYBOOK_TIMELINE=timeline.json python scene.py -- --res 540 960 --samples 8 --out frames [--still F]
"""
import json
import math
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "..", ".claude", "skills", "blender-claymation", "scripts"))
import draw as D  # noqa: E402
from draw import PAL, shape, ellipse, scallop, teardrop, empty, own_material, mix_node  # noqa: E402
import random  # noqa: E402

FPS = 12


def lerp(a, b, t):
    return a + (b - a) * t


def ease(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def seg(u, a, b):
    return ease((u - a) / max(1e-6, b - a))


def cli():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    o = {"still": None, "res": (540, 960), "samples": 8, "out": os.path.join(os.getcwd(), "frames")}
    i = 0
    while i < len(argv):
        a = argv[i].lstrip("-")
        if a == "still": o["still"] = int(argv[i + 1]); i += 2
        elif a == "res": o["res"] = (int(argv[i + 1]), int(argv[i + 2])); i += 3
        elif a == "samples": o["samples"] = int(argv[i + 1]); i += 2
        elif a == "out": o["out"] = os.path.abspath(argv[i + 1]); i += 2
        else: raise SystemExit(f"unknown option {argv[i]!r}")
    return o


OPTS = cli()
TL = json.load(open(os.environ.get("STORYBOOK_TIMELINE") or os.environ["CLAY_TIMELINE"]))["timeline"]
N = len(TL)
T = lambda i: (TL[i][0], TL[i][1])
END = TL[-1][1] + 0.3 if TL[-1][1] > TL[-2][1] else TL[-1][1]
NF = int(math.ceil(END * FPS)) + 1

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = OPTS["samples"]
sc.cycles.use_denoising = False
sc.cycles.max_bounces = 2
sc.cycles.transparent_max_bounces = 4
sc.cycles.filter_width = 1.6
sc.render.resolution_x, sc.render.resolution_y = OPTS["res"]
sc.render.resolution_percentage = 100
sc.render.fps = FPS
sc.render.image_settings.file_format = "PNG"
sc.view_settings.view_transform = "Standard"
sc.view_settings.look = "None"
sc.frame_start, sc.frame_end = 1, NF
sc.world = bpy.data.worlds.new("w")
sc.world.color = (0.9, 0.8, 0.6)

cam_root = empty("camroot")
bpy.ops.object.camera_add(location=(0, 0, 30))
cam = bpy.context.object
cam.data.type = "ORTHO"
cam.data.ortho_scale = 16.0
cam.data.clip_end = 100
cam.parent = cam_root
sc.camera = cam
frame_root = empty("frame", (0, 0, 0), cam_root)               # the ornamental border rides the camera
D.border(frame_root, z=15.0)

SPACE = 12.0
SX = [i * SPACE for i in range(N)]
rnd = random.Random(7)
KEYS = []                                                          # (obj, kind) already keyed this frame helpers


def K(o, f, loc=None, rot=None, scale=None):
    if loc is not None:
        o.location = loc; o.keyframe_insert("location", frame=f)
    if rot is not None:
        o.rotation_euler = (0, 0, rot) if not isinstance(rot, tuple) else rot; o.keyframe_insert("rotation_euler", frame=f)
    if scale is not None:
        o.scale = scale if isinstance(scale, tuple) else (scale, scale, 1); o.keyframe_insert("scale", frame=f)


def fade(o, f, a):
    n = mix_node(o)
    n.inputs[0].default_value = a
    n.inputs[0].keyframe_insert("default_value", frame=f)


def set_root(i):
    r = empty(f"set{i}", (SX[i], 0, 0))
    D.paper(10.0, 17.0, -9.0, r)
    return r


# ------------------------------------------------------------------ backdrops
def backdrop(i, top, bottom, sun_pos=None, hills_cols=(PAL["teal_dk"], PAL["green"]), trees=((-3.4, -2.2), (3.6, -2.0)), ground=PAL["leaf"], sunc=None):
    r = set_root(i)
    D.sky(r, top, bottom, z=-8.0)
    S = None
    if sun_pos:
        S = D.sun(r, *sun_pos, color=sunc)
    D.hills(r, -0.2, hills_cols[0], 1.6, -6.0, seed=i + 1)
    D.hills(r, -1.8, hills_cols[1], 1.2, -5.5, seed=i + 5)
    cans = []
    for (x, h) in trees:
        _, can = D.tree(r, x, -3.5, 7.0 + h, 0.5, 2.1, z=-4.0)
        cans.append(can)
    shape("ground", cr_ground(), ground, (0, 0, 0), -3.0, parent=r)
    shape("ground2", [(-5, -8), (5, -8), (5, -5.2), (-5, -4.6)], PAL["green"], (0, 0, 0), -2.9, parent=r)
    tufts = []
    for k in range(14):
        x = -4.3 + k * 0.66 + rnd.random() * 0.3
        y = -4.6 - rnd.random() * 0.8
        t = shape("tuft", [(-0.16, 0), (0, 0.55 + rnd.random() * 0.3), (0.16, 0)], PAL["leaf_lt"] if k % 2 else PAL["leaf"], (x, y, 0), -2.8, parent=r)
        tufts.append(t)
    flowers = []
    for k in range(6):
        x = -3.8 + k * 1.5 + rnd.random() * 0.5
        y = -5.2 - rnd.random() * 0.6
        fl = empty("flower", (x, y, -2.7), r)
        shape("stem", [(-0.03, 0), (0.03, 0), (0.03, 0.6), (-0.03, 0.6)], PAL["green"], (0, 0, 0), 0, parent=fl)
        shape("petal", scallop(0.2, 6, 0.3, 36), PAL["terracotta"] if k % 2 else PAL["turmeric"], (0, 0.7, 0), 0.01, 0.03, parent=fl)
        flowers.append(fl)
    return r, S, cans, tufts, flowers


def cr_ground():
    return D.cr([(-5.5, -3.2), (-2.5, -2.7), (0.5, -3.1), (3.0, -2.6), (5.5, -3.0), (5.5, -8), (-5.5, -8)], True, 5)


def bird(parent, x, y, z=-1.0, col=PAL["maroon"]):
    b = empty("bird", (x, y, z), parent)
    w1 = empty("w1", (0, 0, 0), b); w2 = empty("w2", (0, 0, 0), b)
    shape("wing", [(0, 0), (0.55, 0.2), (0.5, 0.05), (0.05, -0.08)], col, (0, 0, 0), 0, parent=w1)
    shape("wing", [(0, 0), (-0.55, 0.2), (-0.5, 0.05), (-0.05, -0.08)], col, (0, 0, 0), 0, parent=w2)
    shape("bbody", ellipse(0.16, 0.1, 12), col, (0, -0.03, 0), 0.01, parent=b)
    return b, w1, w2


def blink_scale(t, phase=0.0, period=2.6):
    x = (t + phase) % period
    return 0.08 if x < 0.17 else 1.0


# ------------------------------------------------------------------ set 0: forest dawn, lion enters
r0, sun0, cans0, tufts0, flowers0 = backdrop(0, PAL["sky_top"], PAL["sky_dawn"], (-1.6, 4.3), sunc=PAL["terracotta"])
lion0 = D.lion(r0, 1.1, 0.0)
birds0 = [bird(r0, -2 + k * 1.3, 3.0 + (k % 2) * 0.8) for k in range(4)]
rings0 = [shape("roar", ellipse(1, 1, 40), PAL["cream"], (0, -0.2, 0), -0.5, parent=r0, grain=0.05) for _ in range(3)]
rings0 = [own_material(o) for o in rings0]
# ------------------------------------------------------------------ set 1: rabbit thinks
r1, sun1, cans1, tufts1, flowers1 = backdrop(1, PAL["sky_day_top"], PAL["sky_day"], (2.6, 4.6), (PAL["teal"], PAL["teal_dk"]), ((-3.6, -1.0), (3.8, -2.3)), sunc=PAL["terracotta"])
rab1 = D.rabbit(r1, 1.7, 0.0)
bulb = empty("bulb", (1.7, 2.6, 2.0), r1)
shape("bubble", ellipse(0.95, 0.8), PAL["cream"], (0, 0, 0), 0, 0.08, parent=bulb)
shape("bulbg", ellipse(0.35, 0.4), PAL["turmeric"], (0, 0.08, 0.1), 0, 0.05, parent=bulb)
shape("bulbb", [(-0.15, -0.3), (0.15, -0.3), (0.12, -0.45), (-0.12, -0.45)], PAL["stone"], (0, 0, 0.1), 0, 0.03, parent=bulb)
for k in range(5):
    shape("glow", [(-0.04, 0.55), (0.04, 0.55), (0, 0.85)], PAL["turmeric"], (0, 0, 0.1), 0, parent=bulb, rot=-0.9 + k * 0.45)
dots1 = [shape("dot", ellipse(0.12 + 0.06 * k, 0.12 + 0.06 * k, 12), PAL["cream"], (0.9 - k * 0.35, 1.6 - k * 0.5, 2.0), 0, 0.03, parent=r1) for k in range(3)]
# ------------------------------------------------------------------ set 2: the deal, pawprints to the cave
r2, sun2, cans2, tufts2, flowers2 = backdrop(2, PAL["sky_day_top"], PAL["sky_day"], (-2.4, 5.0), (PAL["teal"], PAL["teal_dk"]), ((-3.8, -1.5), (-1.0, -3.0)), sunc=PAL["terracotta"])
cave = empty("cave", (2.6, -2.6, -1.0), r2)
shape("rocks", D.cr([(-2.6, -1.5), (-2.4, 1.4), (-1.0, 2.9), (1.0, 3.0), (2.4, 1.5), (2.7, -1.5)], True, 5), PAL["stone"], (0, 0, 0), 0, 0.1, parent=cave)
shape("rocks2", D.cr([(-2.2, -1.5), (-2.0, 1.2), (-0.8, 2.5), (0.8, 2.6), (2.0, 1.3), (2.3, -1.5)], True, 5), PAL["stone_dk"], (0, 0, 0.01), 0, parent=cave)
shape("mouth", D.cr([(-1.4, -1.5), (-1.3, 0.7), (0, 1.7), (1.3, 0.7), (1.4, -1.5)], True, 5), "#2A1A14", (0, 0, 0.02), 0, 0.09, parent=cave)
for k in range(2):
    shape("eyes", ellipse(0.12, 0.2, 10), PAL["turmeric"], (-0.35 + k * 0.7, 0.2, 0.03), 0, parent=cave)
rab2 = D.rabbit(r2, 1.1, 0.0)
rab2["root"].location = (-2.3, -1.4, 0.5)
paws = []
for k in range(7):
    p = empty("paw", (-1.0 + k * 0.55, -3.9 + 0.5 * math.sin(k * 0.8) + 0.18 * k, 0.3), r2)
    shape("pad", ellipse(0.17, 0.13, 12), PAL["maroon"], (0, 0, 0), 0, parent=p)
    for j in range(4):
        shape("toe", ellipse(0.06, 0.06, 8), PAL["maroon"], (-0.17 + j * 0.115, 0.17, 0), 0, parent=p)
    paws.append(p)
birds2 = [bird(r2, 0.5 + k * 1.1, 4.2 + k * 0.3) for k in range(3)]
# ------------------------------------------------------------------ set 3: dusk, late
r3, sun3, cans3, tufts3, flowers3 = backdrop(3, PAL["sky_dusk_top"], PAL["sky_dusk"], (0.0, 3.4), (PAL["indigo"], PAL["teal_dk"]), ((-3.9, -1.0), (3.9, -2.0)), PAL["green"], sunc=PAL["terracotta"])
lion3 = D.lion(r3, 0.95, 0.0)
rab3 = D.rabbit(r3, 0.8, 0.5)
rings3 = [own_material(shape("roar", ellipse(1, 1, 40), PAL["cream"], (0, 0, 0), -0.5, parent=r3, grain=0.05)) for _ in range(3)]
# ------------------------------------------------------------------ set 4: the excuse
r4, sun4, cans4, tufts4, flowers4 = backdrop(4, PAL["sky_dusk_top"], PAL["sky_dusk"], (2.0, 4.2), (PAL["indigo"], PAL["teal_dk"]), ((-3.9, -1.0), (3.9, -2.0)), PAL["green"], sunc=PAL["terracotta"])
lion4 = D.lion(r4, 1.1, 0.0)
rab4 = D.rabbit(r4, 0.95, 0.5)
bub4 = empty("bub", (0.5, 3.2, 2.0), r4)
shape("bub", ellipse(1.5, 1.1), PAL["cream"], (0, 0, 0), 0, 0.09, parent=bub4)
shape("tail", [(-0.5, -0.8), (-0.1, -0.8), (-0.9, -1.7)], PAL["cream"], (0, 0, 0), 0, parent=bub4)
shape("m", scallop(0.62, 12, 0.14), PAL["rust"], (0, 0, 0.1), 0, parent=bub4)
shape("f", ellipse(0.46, 0.44), PAL["gold"], (0, -0.02, 0.11), 0, parent=bub4)
for sx in (-1, 1):
    shape("e", ellipse(0.11, 0.08, 10), PAL["cream"], (sx * 0.2, 0.08, 0.12), 0, parent=bub4)
    shape("i", ellipse(0.045, 0.045, 8), PAL["ink"], (sx * 0.2, 0.08, 0.13), 0, parent=bub4)
shape("n", [(-0.08, 0), (0.08, 0), (0, -0.09)], PAL["maroon"], (0, -0.12, 0.12), 0, parent=bub4)
# ------------------------------------------------------------------ set 5: the well
r5, sun5, cans5, tufts5, flowers5 = backdrop(5, PAL["sky_day_top"], PAL["sky_day"], (-2.6, 5.2), (PAL["teal"], PAL["teal_dk"]), ((-3.8, -1.6), (3.9, -2.4)), sunc=PAL["terracotta"])
well = empty("well", (0.3, -2.0, 0.0), r5)
shape("wall", D.cr([(-2.4, 0.4), (-2.45, -1.7), (-1.4, -2.3), (1.4, -2.3), (2.45, -1.7), (2.4, 0.4)], True, 4), PAL["stone"], (0, 0, 0), 0, 0.1, parent=well)
for row in range(3):
    for k in range(6):
        shape("brick", [(-0.38, -0.14), (0.38, -0.14), (0.38, 0.14), (-0.38, 0.14)], PAL["stone_dk"] if (row + k) % 2 else "#B8A07E", (-2.0 + k * 0.8 + (row % 2) * 0.4, -0.2 - row * 0.6, 0.02), 0, parent=well, grain=0.2)
shape("rim", ellipse(2.5, 0.95, 48), PAL["stone_dk"], (0, 0.45, 0.1), 0, 0.1, parent=well)
shape("inner", ellipse(2.1, 0.74, 48), "#2B1E18", (0, 0.5, 0.11), 0, parent=well)
water = shape("water", ellipse(1.85, 0.6, 48), PAL["teal"], (0, 0.45, 0.12), 0, parent=well)
refl = empty("refl", (0, 0.45, 0.13), well)
refl.scale = (0.42, 0.3, 1)
rl = [shape("rm", scallop(2.0, 14, 0.13), PAL["rust"], (0, 0, 0), 0, parent=refl), shape("rf", ellipse(1.28, 1.15), PAL["gold"], (0, 0, 0.01), 0, parent=refl)]
rl += [shape("rme", ellipse(0.3, 0.2, 16), PAL["cream"], (sx * 0.5, 0.2, 0.02), 0, parent=refl) for sx in (-1, 1)]
rl += [shape("rmi", ellipse(0.11, 0.11, 10), PAL["ink"], (sx * 0.5, 0.2, 0.03), 0, parent=refl) for sx in (-1, 1)]
rl += [shape("rmb", [(-0.35, 0.0), (0.35, 0.0), (0.35, 0.12), (-0.35, 0.12)], PAL["maroon"], (sx * 0.5, 0.52, 0.03), 0, parent=refl, rot=-sx * 0.4) for sx in (-1, 1)]
ripples = [own_material(shape("ripple", ellipse(1, 1, 48), PAL["cream"], (0, 0.45, 0.14), 0, parent=well, grain=0.05)) for _ in range(4)]
lion5 = D.lion(r5, 1.0, 0.0)
rab5 = D.rabbit(r5, 0.7, 0.0)
drops = [shape("drop", ellipse(0.16, 0.22, 10), PAL["cream"], (0, 0, 0.5), 0, parent=r5) for _ in range(10)]
# ------------------------------------------------------------------ set 6: free forest, golden hour
r6, sun6, cans6, tufts6, flowers6 = backdrop(6, PAL["sky_top"], PAL["sky_dawn"], (0.0, 3.8), (PAL["teal"], PAL["leaf"]), ((-3.8, -1.2), (3.8, -2.0)), PAL["leaf"], sunc=PAL["terracotta"])
rab6 = D.rabbit(r6, 1.35, 0.0)
birds6 = [bird(r6, -3 + k * 1.2, 4.7 + (k % 2) * 0.7) for k in range(5)]
ribbon = empty("ribbon", (0, 4.7, 3.0), r6)
shape("rb", D.cr([(-3.4, 0.0), (-3.0, 0.45), (3.0, 0.45), (3.4, 0.0), (3.0, -0.45), (-3.0, -0.45)], True, 4), PAL["maroon"], (0, 0, 0), 0, 0.07, parent=ribbon)
shape("rb2", [(-2.8, -0.28), (2.8, -0.28), (2.8, 0.28), (-2.8, 0.28)], PAL["turmeric"], (0, 0, 0.01), 0, parent=ribbon)
for k in range(9):
    shape("pais", teardrop(0.32, 0.14), PAL["maroon"], (-2.4 + k * 0.6, -0.15, 0.02), 0, parent=ribbon)
# ------------------------------------------------------------------ set 7: closing lotus mandala
r7 = set_root(7)
D.sky(r7, PAL["sky_top"], PAL["sky_dawn"], z=-8.0, y0=-8.5, y1=8.5, bands=14)
mand = empty("mand", (0, 0.5, 0), r7)
rings7 = []
for ring, (n, L, W, col) in enumerate(((16, 3.4, 0.7, PAL["terracotta"]), (12, 2.6, 0.62, PAL["turmeric"]), (8, 1.8, 0.55, PAL["maroon"]))):
    rr = empty("ring", (0, 0, ring * 0.1), mand)
    for k in range(n):
        shape("petal", teardrop(L, W), col, (0, 0, 0), 0, 0.05, parent=rr, rot=2 * math.pi * k / n + math.pi)
    rings7.append(rr)
shape("core", scallop(0.9, 10, 0.12), PAL["turmeric"], (0, 0, 0.4), 0, 0.06, parent=mand)
birds7 = [bird(r7, -3.5 + k * 1.8, 5.8 - (k % 2) * 0.9, 0.5) for k in range(5)]

# ------------------------------------------------------------------ animation
CAMX = []
shots = [(T(i)[0], i) for i in range(N)]


def shot_of(t):
    k = 0
    for a, i in shots:
        if t >= a - 1e-6:
            k = i
    return k


def char_idle(P, t, f, base_y, ph=0.0, bob=0.04, lookx=0.0):
    root = P["root"]
    root.location = (root.location.x, base_y + bob * math.sin(t * 3.0 + ph), root.location.z)
    root.keyframe_insert("location", frame=f)
    if "mane" in P:
        P["mane"].scale = (1 + 0.015 * math.sin(t * 3 + ph), 1 + 0.015 * math.sin(t * 3 + ph), 1); P["mane"].keyframe_insert("scale", frame=f)
        P["tail"].rotation_euler = (0, 0, 0.28 * math.sin(t * 2.6 + ph)); P["tail"].keyframe_insert("rotation_euler", frame=f)
    for k in ("eye_l", "eye_r"):
        P[k].scale = (1, blink_scale(t, ph), 1); P[k].keyframe_insert("scale", frame=f)
    P["head"].rotation_euler = (0, 0, lookx + 0.025 * math.sin(t * 1.7 + ph)); P["head"].keyframe_insert("rotation_euler", frame=f)


def brows(P, f, angle):
    P["brow_l"].rotation_euler = (0, 0, -angle); P["brow_r"].rotation_euler = (0, 0, angle)
    P["brow_l"].keyframe_insert("rotation_euler", frame=f); P["brow_r"].keyframe_insert("rotation_euler", frame=f)


def mouth(P, f, o):
    P["mouth"].scale = (1 + 0.25 * o, 0.12 + 1.15 * o, 1); P["mouth"].keyframe_insert("scale", frame=f)


def rabbit_idle(P, t, f, ph=0.0, flick=True, lookx=0.0):
    for k in ("eye_l", "eye_r"):
        P[k].scale = (1, blink_scale(t, ph + 0.9, 3.1), 1); P[k].keyframe_insert("scale", frame=f)
    x = (t + ph) % 3.4
    fl = 0.35 * math.sin((x - 2.4) * 18) * (1 if 2.4 < x < 2.9 else 0) if flick else 0
    P["ear_r"].rotation_euler = (0, 0, -0.05 - fl); P["ear_r"].keyframe_insert("rotation_euler", frame=f)
    P["ear_l"].rotation_euler = (0, 0, 0.05 + 0.03 * math.sin(t * 2 + ph)); P["ear_l"].keyframe_insert("rotation_euler", frame=f)
    P["head"].rotation_euler = (0, 0, lookx + 0.03 * math.sin(t * 2.2 + ph)); P["head"].keyframe_insert("rotation_euler", frame=f)


def flap(b, f, t, ph, rate=9.0):
    _, w1, w2 = b
    a = 0.7 * math.sin(t * rate + ph)
    w1.rotation_euler = (0, 0, a); w2.rotation_euler = (0, 0, -a)
    w1.keyframe_insert("rotation_euler", frame=f); w2.keyframe_insert("rotation_euler", frame=f)


def sway(sets, t, f):
    for (cans, tufts, flowers) in sets:
        for i, c in enumerate(cans):
            c.rotation_euler = (0, 0, 0.025 * math.sin(t * 1.3 + i)); c.keyframe_insert("rotation_euler", frame=f)
        for i, tf in enumerate(tufts):
            tf.rotation_euler = (0, 0, 0.12 * math.sin(t * 2.1 + i)); tf.keyframe_insert("rotation_euler", frame=f)
        for i, fl in enumerate(flowers):
            fl.rotation_euler = (0, 0, 0.1 * math.sin(t * 1.8 + i * 1.3)); fl.keyframe_insert("rotation_euler", frame=f)


def roar_rings(rings, f, u, x, y, active):
    for k, o in enumerate(rings):
        p = ((u * 1.0 - k * 0.2) % 1.0) if active else 0.0
        s = 0.4 + 3.2 * p
        K(o, f, loc=(x, y, -0.5), scale=(s, s * 0.8, 1))
        fade(o, f, (0.45 * (1 - p)) if active and p > 0 else 0.0)


# a roar ring is drawn as a filled disc; the lion drawn in front hides its middle, so only a rim of it shows around the face


def leaf_fall(t, f):
    pass


for f in range(1, NF + 1):
    t = (f - 1) / FPS
    k = shot_of(t)
    a, b = T(k)
    u = min(1.0, max(0.0, (t - a) / max(0.2, (b - a))))
    sx = SX[k]
    zoom = 1.0 - 0.05 * u * (1 if k in (0, 1, 2, 6) else 0.0) + (0.04 * u if k == 5 else 0)
    K(cam_root, f, loc=(sx, 0, 0))
    cam.data.ortho_scale = 16.0 * zoom
    cam.data.keyframe_insert("ortho_scale", frame=f)
    frame_root.scale = (zoom, zoom, 1); frame_root.keyframe_insert("scale", frame=f)
    sway([(cans0, tufts0, flowers0), (cans1, tufts1, flowers1), (cans2, tufts2, flowers2), (cans3, tufts3, flowers3), (cans4, tufts4, flowers4), (cans5, tufts5, flowers5), (cans6, tufts6, flowers6)], t, f)
    for s_ in (sun0, sun1, sun2, sun3, sun4, sun5, sun6):
        s_.rotation_euler = (0, 0, t * 0.12); s_.keyframe_insert("rotation_euler", frame=f)

    # ---- shot 0: lion strolls in, roars, birds scatter
    L = lion0
    lx = lerp(-6.2, 0.3, seg(u, 0.0, 0.55))
    K(L["root"], f, loc=(lx, -1.2 + 0.1 * abs(math.sin(t * 6.0)) * (1 if u < 0.55 else 0), 0))
    char_idle(L, t, f, -1.2 + 0.1 * abs(math.sin(t * 6.0)) * (1 if u < 0.55 else 0), 0.0, 0.0)
    roar0 = seg(u, 0.62, 0.7) - seg(u, 0.9, 0.98)
    mouth(L, f, roar0); brows(L, f, 0.35 * roar0 + 0.08)
    roar_rings(rings0, f, (u - 0.62) * 2.2, lx, 0.5, 0.62 < u < 0.95)
    for i, bd in enumerate(birds0):
        fly = seg(u, 0.64, 1.0)
        K(bd[0], f, loc=(-2 + i * 1.3 + 1.6 * fly * (i - 1.5), 3.0 + (i % 2) * 0.8 + 4.5 * fly + 0.12 * math.sin(t * 2 + i), -1.0))
        flap(bd, f, t, i, 7 + 4 * fly)
    # ---- shot 1: rabbit thinking
    R = rab1
    K(R["root"], f, loc=(0.0, -1.2 + 0.04 * math.sin(t * 3), 0))
    rabbit_idle(R, t, f, 0.3)
    R["arm"].rotation_euler = (0, 0, -2.4 * seg(u, 0.5, 0.65) * (1 - 0.4 * seg(u, 0.85, 1))); R["arm"].keyframe_insert("rotation_euler", frame=f)
    pop = seg(u, 0.55, 0.7)
    K(bulb, f, loc=(1.7, 2.6 + 0.08 * math.sin(t * 4), 2.0), scale=(max(0.001, pop), max(0.001, pop), 1))
    for j, d in enumerate(dots1):
        pj = seg(u, 0.35 + j * 0.06, 0.45 + j * 0.06)
        K(d, f, scale=(max(0.001, pj), max(0.001, pj), 1))
    # ---- shot 2: pawprints appear; rabbit hops along; birds
    R = rab2
    hop = 0.35 * abs(math.sin(t * 5.0)) * (1 if 0.15 < u < 0.9 else 0)
    K(R["root"], f, loc=(lerp(-2.6, -1.2, seg(u, 0.1, 0.9)), -1.6 + hop, 0.5))
    rabbit_idle(R, t, f, 0.6)
    for i, p in enumerate(paws):
        pp = seg(u, 0.1 + i * 0.1, 0.18 + i * 0.1)
        K(p, f, scale=(max(0.001, pp), max(0.001, pp), 1))
    for i, bd in enumerate(birds2):
        K(bd[0], f, loc=(0.5 + i * 1.1 - 2.0 * u, 4.2 + i * 0.3 + 0.1 * math.sin(t * 2 + i), -1.0)); flap(bd, f, t, i)
    # ---- shot 3: dusk, sun sinks, rabbit strolls slowly, lion paces and roars
    sun3.location = (0.0, lerp(3.4, -0.2, seg(u, 0.0, 1.0)), -3.0); sun3.keyframe_insert("location", frame=f)
    lxp = lerp(-1.6, 1.6, 0.5 + 0.5 * math.sin(t * 1.1))
    K(lion3["root"], f, loc=(-2.1 + 0.5 * math.sin(t * 1.2), -1.2, 0.0))
    char_idle(lion3, t, f, -1.2, 0.5, 0.0)
    roar3 = seg(u, 0.62, 0.7) - seg(u, 0.86, 0.93)
    mouth(lion3, f, roar3); brows(lion3, f, 0.45)
    roar_rings(rings3, f, (u - 0.62) * 2.4, -2.1, 0.3, 0.62 < u < 0.9)
    K(rab3["root"], f, loc=(lerp(5.2, 2.4, seg(u, 0.0, 0.7)), -3.3 + 0.06 * abs(math.sin(t * 2.4)), 0.5))
    rabbit_idle(rab3, t, f, 0.1)
    # ---- shot 4: the excuse, bubble, mane puffs, then both walk off
    K(lion4["root"], f, loc=(-1.8 - 2.0 * seg(u, 0.78, 1.0) * -1 if False else -1.8 + 4.5 * seg(u, 0.8, 1.0), -1.1, 0.0))
    char_idle(lion4, t, f, -1.1, 0.2, 0.0)
    puff = 1 + 0.12 * seg(u, 0.55, 0.7)
    lion4["mane"].scale = (puff, puff, 1); lion4["mane"].keyframe_insert("scale", frame=f)
    brows(lion4, f, 0.15 + 0.4 * seg(u, 0.55, 0.7)); mouth(lion4, f, 0.0)
    bow = math.sin(math.pi * seg(u, 0.05, 0.3)) * 0.25
    K(rab4["root"], f, loc=(2.2 + 4.0 * seg(u, 0.8, 1.0) * 0.8, -2.6 + 0.2 * math.sin(math.pi * seg(u, 0.05, 0.3)) * -1 + 0.06 * abs(math.sin(t * 4)) * (1 if u > 0.8 else 0), 0.5), rot=-bow)
    rabbit_idle(rab4, t, f, 0.8, lookx=-0.05)
    rab4["arm"].rotation_euler = (0, 0, -2.2 * seg(u, 0.3, 0.42) + 0.3 * math.sin(t * 9) * seg(u, 0.4, 0.5)); rab4["arm"].keyframe_insert("rotation_euler", frame=f)
    bp = seg(u, 0.35, 0.5) * (1 - seg(u, 0.92, 1.0))
    K(bub4, f, loc=(0.5, 3.2 + 0.1 * math.sin(t * 3), 2.0), scale=(max(0.001, bp), max(0.001, bp), 1))
    # ---- shot 5: the well
    ph5 = [0.0, 0.3, 0.5, 0.62, 0.82]
    arrive = seg(u, 0.0, 0.2)
    leap = seg(u, 0.62, 0.8)
    lxw = lerp(-5.0, -2.9, arrive)
    if leap > 0:
        lx5, ly5 = lerp(-2.9, 0.3, leap), -1.3 + 3.6 * math.sin(math.pi * leap) - 1.0 * leap * leap
        ls = 1.0 * (1 - 0.7 * seg(u, 0.74, 0.82))
    else:
        lx5, ly5, ls = lxw, -1.3 + 0.06 * abs(math.sin(t * 5)) * (1 if u < 0.2 else 0), 1.0
    gone = u > 0.8
    K(lion5["root"], f, loc=(lx5, ly5, 0.8), scale=(1e-3, 1e-3, 1) if gone else (ls, ls, 1))
    char_idle(lion5, t, f, ly5, 0.0, 0.0, lookx=-0.18 * seg(u, 0.2, 0.3) * (1 - seg(u, 0.6, 0.65)))
    K(lion5["root"], f, loc=(lx5, ly5, 0.8), scale=(1e-3, 1e-3, 1) if gone else (ls, ls, 1))
    roar5 = seg(u, 0.5, 0.56) - seg(u, 0.64, 0.7)
    mouth(lion5, f, roar5); brows(lion5, f, 0.1 + 0.4 * seg(u, 0.3, 0.45))
    rv = seg(u, 0.28, 0.38) * (1 - seg(u, 0.8, 0.84))
    refl.scale = (0.42 * max(0.001, rv), 0.3 * max(0.001, rv), 1); refl.keyframe_insert("scale", frame=f)
    for i, o in enumerate(ripples):
        sp = ((u - 0.8) * 2.4 - i * 0.18) if u > 0.8 else (((t * 0.8 - i * 0.3) % 1.0) * 0.5 * (1 if 0.28 < u < 0.8 else 0))
        sp = max(0.0, sp)
        s = 0.3 + 1.6 * sp
        K(o, f, loc=(0, 0.45, 0.14), scale=(s, s * 0.33, 1))
        fade(o, f, max(0.0, 0.5 * (1 - sp)) if sp > 0 else 0.0)
    K(rab5["root"], f, loc=(3.0, -3.4 + 0.05 * math.sin(t * 3) + 0.5 * seg(u, 0.85, 0.95), 0.9))
    rabbit_idle(rab5, t, f, 0.2, lookx=0.1)
    for i, d in enumerate(drops):
        p = seg(u, 0.78 + 0.005 * i, 0.98)
        ang = 2 * math.pi * i / len(drops)
        K(d, f, loc=(0.3 + 1.2 * math.cos(ang) * p, -1.4 + 3.0 * math.sin(math.pi * p) * (0.6 + 0.4 * (i % 3) / 2) , 0.5), scale=(max(0.001, 1.0 if 0.78 < u < 0.98 else 0.001), 1.0 if 0.78 < u < 0.98 else 0.001, 1))
    # ---- shot 6: free forest
    R = rab6
    K(R["root"], f, loc=(0.0, -1.3 + 0.05 * abs(math.sin(t * 4)), 0.0))
    rabbit_idle(R, t, f, 0.9)
    R["arm"].rotation_euler = (0, 0, -2.5 + 0.45 * math.sin(t * 7)); R["arm"].keyframe_insert("rotation_euler", frame=f)
    sun6.location = (0.0, lerp(2.8, 4.2, seg(u, 0.0, 1.0)), -3.0); sun6.keyframe_insert("location", frame=f)
    for i, bd in enumerate(birds6):
        K(bd[0], f, loc=(-4.5 + i * 2.3 + 1.0 * seg(u, 0, 1) , 4.5 + 0.4 * math.sin(t * 2.0 + i), -1.0)); flap(bd, f, t, i * 1.3, 8)
    rp = seg(u, 0.35, 0.55)
    K(ribbon, f, loc=(0, 4.7 + 0.05 * math.sin(t * 2), 3.0), scale=(max(0.001, rp), max(0.001, rp), 1))
    # ---- shot 7: lotus mandala turns
    for i, rr in enumerate(rings7):
        rr.rotation_euler = (0, 0, (t * 0.35) * (1 if i % 2 == 0 else -1)); rr.keyframe_insert("rotation_euler", frame=f)
    s7 = 0.9 + 0.05 * math.sin(t * 2.0)
    mand.scale = (s7 * seg(u, 0.0, 0.2) + 0.001, s7 * seg(u, 0.0, 0.2) + 0.001, 1); mand.keyframe_insert("scale", frame=f)
    for i, bd in enumerate(birds7):
        K(bd[0], f, loc=(-3.5 + i * 1.8 + 0.6 * math.sin(t + i), 5.8 - (i % 2) * 0.9 + 0.1 * math.sin(t * 2 + i), 0.5)); flap(bd, f, t, i, 7)

if OPTS["still"] is not None:
    sc.frame_set(OPTS["still"])
    os.makedirs(OPTS["out"], exist_ok=True)
    sc.render.filepath = os.path.join(OPTS["out"], "still_%04d.png" % OPTS["still"])
    bpy.ops.render.render(write_still=True)
    print("STILL", sc.render.filepath, flush=True)
else:
    os.makedirs(OPTS["out"], exist_ok=True)
    sc.render.filepath = OPTS["out"] + os.sep
    bpy.ops.render.render(animation=True)
    print("DONE", OPTS["out"], flush=True)
