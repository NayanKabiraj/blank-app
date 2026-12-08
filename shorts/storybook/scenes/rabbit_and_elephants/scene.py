"""The Rabbit and the Elephants: a Panchatantra-style fable as a hand-painted storybook, 7 shots + a closing lotus, cut at the narration scene starts (env STORYBOOK_TIMELINE).

  0 elephants stomp past the burrows by the lake, rabbits peeking out      1 the rabbit thinks (a bubble with the Moon)
  2 the elephants tramp to the lake, burrows squashed        3 night: the rabbit points up, the Moon "frowns", the elephant king looks up
  4 the king dips his trunk in the lake; the Moon's reflection shakes      5 the elephants flee, the rabbit hops with joy
  6 sunrise: the burrows are rebuilt, the rabbit waves with a heart       7 closing lotus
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


# ------------------------------------------------------------------ night lake set
def night(i, moon_pos=(0.0, 4.6), day=False):
    r = set_root(i)
    if day:
        D.sky(r, PAL["sky_top"], PAL["sky_dawn"], z=-8.0)
        S = D.sun(r, 1.8, 4.2, color=PAL["terracotta"])
    else:
        D.sky(r, "#1F2A5C", "#6A5C9A", z=-8.0, bands=12)
        S = None
        for k in range(18):
            shape("star", [(0, 0.12), (0.03, 0.03), (0.12, 0), (0.03, -0.03), (0, -0.12), (-0.03, -0.03), (-0.12, 0), (-0.03, 0.03)], PAL["turmeric"], (-4 + (k * 1.37) % 8, 1.6 + (k * 0.83) % 6, 0), -7.0, parent=r)
        shape("moonglow", ellipse(2.0, 2.0, 40), "#FFF3C4", (moon_pos[0], moon_pos[1], 0), -6.5, parent=r, grain=0.02)
        shape("moon", scallop(1.25, 16, 0.04), "#FFF8E0", (moon_pos[0], moon_pos[1], 0), -6.4, 0.07, parent=r)
        for (cx, cy, rr) in ((-0.35, 0.3, 0.22), (0.4, -0.2, 0.3), (0.05, 0.55, 0.14)):
            shape("crater", ellipse(rr, rr, 14), "#E8DDB0", (moon_pos[0] + cx, moon_pos[1] + cy, 0), -6.3, parent=r)
    D.hills(r, 0.0, PAL["indigo"] if not day else PAL["teal_dk"], 1.6, -6.0, seed=i + 2)
    D.hills(r, -1.6, PAL["teal_dk"] if not day else PAL["green"], 1.2, -5.5, seed=i + 7)
    lake = shape("lake", ellipse(4.4, 1.9, 48), "#2F5C86" if not day else PAL["teal"], (0, -4.6, 0), -3.0, 0.08, parent=r, grain=0.18)
    shape("bank", D.cr([(-5.5, -2.6), (-2.0, -3.0), (-1.0, -4.5), (-2.5, -6.2), (-5.5, -6.6)], True, 5), PAL["green"] if not day else PAL["leaf"], (0, 0, 0), -2.9, parent=r)
    shape("bank2", D.cr([(5.5, -2.6), (2.0, -3.0), (1.0, -4.5), (2.5, -6.2), (5.5, -6.6)], True, 5), PAL["green"] if not day else PAL["leaf"], (0, 0, 0), -2.9, parent=r)
    reeds = []
    for k in range(7):
        x = -4.3 + k * 1.45 + rnd.random() * 0.3
        y = -3.0 - rnd.random() * 0.5
        rr = shape("reed", [(-0.07, 0), (0.07, 0), (0.04, 1.4 + rnd.random() * 0.6), (-0.04, 1.5)], PAL["leaf_lt"], (x, y, 0), -2.7, parent=r)
        reeds.append(rr)
    return {"r": r, "S": S, "reeds": reeds, "lake": lake}


def burrow(parent, x, y):
    m = empty("burrow", (x, y, 0.3), parent)
    shape("mound", D.cr([(-0.8, 0), (-0.6, 0.55), (0, 0.8), (0.6, 0.55), (0.8, 0)], True, 4), "#8A5A3A", (0, 0, 0), 0, 0.06, parent=m)
    shape("hole", ellipse(0.32, 0.4, 16), "#2A1A14", (0, 0.1, 0.01), 0, parent=m)
    return m


def dust(parent, n=5):
    return [own_material(shape("dust", ellipse(0.4, 0.3, 14), "#E8D3A8", (0, 0, 1.0), 0.0, parent=parent, grain=0.05)) for _ in range(n)]


def el_idle(P, t, f, ph=0.0, look=0.0):
    for k in ("eye_l", "eye_r"):
        P[k].scale = (1, blink_scale(t, ph, 3.2), 1); P[k].keyframe_insert("scale", frame=f)
    P["ear_l"].rotation_euler = (0, 0, 0.18 * math.sin(t * 3.2 + ph)); P["ear_r"].rotation_euler = (0, 0, -0.18 * math.sin(t * 3.2 + ph))
    P["ear_l"].keyframe_insert("rotation_euler", frame=f); P["ear_r"].keyframe_insert("rotation_euler", frame=f)
    P["head"].rotation_euler = (0, 0, look + 0.02 * math.sin(t * 1.6 + ph)); P["head"].keyframe_insert("rotation_euler", frame=f)


def trunk(P, f, ang):
    P["trunk"].rotation_euler = (0, 0, ang); P["trunk"].keyframe_insert("rotation_euler", frame=f)


# set 0: the stomping herd
N0 = night(0, day=True)
el0 = D.elephant(N0["r"], 1.0, 0.0)
burrows0 = [burrow(N0["r"], -3.2 + k * 0.0, -3.7 - 0.6 * k) for k in range(2)]
rab0 = D.rabbit(N0["r"], 0.55, 0.9)
dust0 = dust(N0["r"])
# set 1: the rabbit thinks (a bubble with the Moon)
r1 = set_root(1)
D.sky(r1, PAL["sky_day_top"], PAL["sky_day"], z=-8.0)
S1 = D.sun(r1, 2.6, 4.6, color=PAL["terracotta"])
D.hills(r1, -0.2, PAL["teal"], 1.6, -6.0, seed=3); D.hills(r1, -1.8, PAL["teal_dk"], 1.2, -5.5, seed=6)
shape("ground1", cr_ground(), PAL["leaf"], (0, 0, 0), -3.0, parent=r1)
rab1 = D.rabbit(r1, 1.7, 0.0)
bub1 = empty("bub", (1.9, 3.0, 2.0), r1)
shape("bub", ellipse(1.3, 1.0), PAL["cream"], (0, 0, 0), 0, 0.09, parent=bub1)
shape("m", scallop(0.55, 14, 0.05), "#F2E3A0", (0, 0, 0.1), 0, 0.04, parent=bub1)
dots1 = [shape("dot", ellipse(0.12 + 0.06 * k, 0.12 + 0.06 * k, 12), PAL["cream"], (1.1 - k * 0.35, 1.7 - k * 0.5, 2.0), 0, 0.03, parent=r1) for k in range(3)]
# set 2: the herd tramps to the lake
N2 = night(2, day=True)
el2a = D.elephant(N2["r"], 0.8, 0.5)
el2b = D.elephant(N2["r"], 0.62, 0.4)
burrows2 = [burrow(N2["r"], -2.6 + 1.9 * k, -4.0 - 0.3 * (k % 2)) for k in range(3)]
dust2 = dust(N2["r"], 6)
# set 3: night, the rabbit points up
N3 = night(3, (0.0, 5.0))
el3 = D.elephant(N3["r"], 0.9, 0.5)
rab3 = D.rabbit(N3["r"], 0.9, 0.9)
mfrown = [empty("mf", (0, 5.0, -6.0), N3["r"])]
for sx in (-1, 1):
    shape("meye", ellipse(0.18, 0.12, 14), PAL["ink"], (sx * 0.4, 0.15, 0.2), 0, parent=mfrown[0])
    shape("mbrow", [(-0.3, -0.05), (0.3, -0.05), (0.3, 0.07), (-0.3, 0.07)], PAL["maroon"], (sx * 0.4, 0.45, 0.2), 0, parent=mfrown[0], rot=-sx * 0.5)
shape("mmouth", D.cr([(-0.4, -0.3), (0, -0.05), (0.4, -0.3)], False) + [(0.4, -0.35), (0, -0.12), (-0.4, -0.35)], PAL["maroon"], (0, -0.2, 0.2), 0, parent=mfrown[0])
# set 4: the trunk touches the lake
N4 = night(4, (0.0, 5.0))
el4 = D.elephant(N4["r"], 0.95, 0.6)
rab4 = D.rabbit(N4["r"], 0.7, 0.9)
refl = empty("refl", (0, -4.7, -2.9), N4["r"])
shape("rm", scallop(1.0, 16, 0.04), "#FFF8E0", (0, 0, 0), 0, parent=refl)
rips4 = [own_material(shape("rip", ellipse(1, 0.34, 40), PAL["cream"], (0, -4.7, -2.8), 0, parent=N4["r"], grain=0.05)) for _ in range(4)]
# set 5: the herd flees
N5 = night(5, (0.0, 5.0))
el5a = D.elephant(N5["r"], 0.8, 0.5)
el5b = D.elephant(N5["r"], 0.62, 0.4)
rab5 = D.rabbit(N5["r"], 0.9, 0.9)
dust5 = dust(N5["r"], 6)
# set 6: sunrise
N6 = night(6, day=True)
rab6 = D.rabbit(N6["r"], 1.4, 0.9)
burrows6 = [burrow(N6["r"], -3.2 + 1.8 * k, -4.4 - 0.2 * (k % 2)) for k in range(3)]
heart6 = [shape("hb", ellipse(0.3, 0.3, 14), PAL["terracotta"], (-0.18 + 0.36 * k, 0.1, 0), 3.0, 0.03, parent=N6["r"]) for k in range(2)] + [shape("ht", [(-0.5, 0.0), (0.5, 0.0), (0, -0.7)], PAL["terracotta"], (0, 0.0, 0), 3.0, parent=N6["r"])]
gh6 = empty("gh6", (2.2, 3.2, 3.0), N6["r"])
for o in heart6:
    o.parent = gh6; o.location = (o.location.x, o.location.y, 0)
# set 7: closing lotus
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
Ns = [N0, N2, N3, N4, N5, N6]

shots = [(T(i)[0], i) for i in range(N)]


def shot_of(t):
    k = 0
    for a, i in shots:
        if t >= a - 1e-6:
            k = i
    return k


def puff(objs, f, t0, t, x, y, dur=0.7):
    for i, d in enumerate(objs):
        p = (t - t0 - i * 0.07) / dur
        on = 0 < p < 1
        s_ = 0.3 + 1.1 * p if on else 0.001
        d.location = (x + (i - len(objs) / 2) * 0.35, y + 0.4 * p, 1.0); d.scale = (s_, s_ * 0.7, 1)
        d.keyframe_insert("location", frame=f); d.keyframe_insert("scale", frame=f)
        fade(d, f, 0.7 * (1 - p) if on else 0.0)


for f in range(1, NF + 1):
    t = (f - 1) / FPS
    k = shot_of(t)
    a, b = T(k)
    u = min(1.0, max(0.0, (t - a) / max(0.2, (b - a))))
    sx = SX[k]
    zoom = 1.0 - 0.04 * u * (1 if k in (0, 1, 2, 6) else 0.0)
    K(cam_root, f, loc=(sx, 0, 0))
    cam.data.ortho_scale = 16.0 * zoom; cam.data.keyframe_insert("ortho_scale", frame=f)
    frame_root.scale = (zoom, zoom, 1); frame_root.keyframe_insert("scale", frame=f)
    for N_ in Ns:
        for i, rd in enumerate(N_["reeds"]):
            rd.rotation_euler = (0, 0, 0.1 * math.sin(t * 1.8 + i)); rd.keyframe_insert("rotation_euler", frame=f)
        if N_["S"] is not None:
            N_["S"].rotation_euler = (0, 0, t * 0.12); N_["S"].keyframe_insert("rotation_euler", frame=f)
    S1.rotation_euler = (0, 0, t * 0.12); S1.keyframe_insert("rotation_euler", frame=f)
    # ---- shot 0: the elephant stomps, burrows squash, dust, rabbit peeks
    P_ = el0
    stomp = abs(math.sin(t * 3.0))
    K(P_["root"], f, loc=(1.2 + 0.0, -1.6 + 0.12 * stomp, 0.0))
    el_idle(P_, t, f, 0.0); trunk(P_, f, 0.3 * math.sin(t * 2))
    brows(P_, f, 0.25) if False else None
    for i, bw in enumerate(burrows0):
        sq = 1.0 - 0.7 * seg(u, 0.4 + 0.2 * i, 0.5 + 0.2 * i)
        K(bw, f, loc=(bw.location.x, bw.location.y, 0.3), scale=(1 + (1 - sq) * 0.6, sq, 1))
    puff(dust0, f, a + 0.4 + 0.5 * int(((t - a) % 1.8) / 0.5 * 0), t, 1.2, -4.6)
    K(rab0["root"], f, loc=(-3.0, -2.2 + 0.05 * math.sin(t * 3), 0.9))
    rabbit_idle(rab0, t, f, 0.3)
    # ---- shot 1: the rabbit thinks
    rabbit_idle(rab1, t, f, 0.3)
    K(rab1["root"], f, loc=(0.0, -1.2 + 0.04 * math.sin(t * 3), 0))
    rab1["arm"].rotation_euler = (0, 0, -2.3 * seg(u, 0.5, 0.65)); rab1["arm"].keyframe_insert("rotation_euler", frame=f)
    pp = seg(u, 0.55, 0.7)
    K(bub1, f, loc=(1.9, 3.0 + 0.08 * math.sin(t * 4), 2.0), scale=(max(0.001, pp), max(0.001, pp), 1))
    for j, d in enumerate(dots1):
        pj = seg(u, 0.35 + j * 0.06, 0.45 + j * 0.06)
        K(d, f, scale=(max(0.001, pj), max(0.001, pj), 1))
    # ---- shot 2: two elephants walk right to left along the shore, burrows get squashed
    for i, (E, x0) in enumerate(((el2a, 5.5), (el2b, 8.5))):
        ex = lerp(x0, x0 - 11, seg(u, 0.0, 1.0))
        K(E["root"], f, loc=(ex, -1.8 + 0.1 * abs(math.sin(t * 3.4 + i)), 0.5 - 0.1 * i))
        el_idle(E, t, f, i * 0.7); trunk(E, f, 0.3 * math.sin(t * 2 + i))
    for i, bw in enumerate(burrows2):
        sq = 1.0 - 0.7 * seg(u, 0.25 + 0.25 * (2 - i), 0.32 + 0.25 * (2 - i))
        K(bw, f, loc=(bw.location.x, bw.location.y, 0.3), scale=(1 + (1 - sq) * 0.6, sq, 1))
    puff(dust2, f, a + 0.3, t, lerp(5.5, -5.5, seg(u, 0.0, 1.0)), -4.4, 1.4)
    # ---- shot 3: the rabbit points up, the Moon frowns, the king looks up
    rabbit_idle(rab3, t, f, 0.6, lookx=0.1)
    K(rab3["root"], f, loc=(2.0, -2.3 + 0.03 * math.sin(t * 3), 0.9))
    rab3["arm"].rotation_euler = (0, 0, -2.6 * seg(u, 0.2, 0.35)); rab3["arm"].keyframe_insert("rotation_euler", frame=f)
    K(el3["root"], f, loc=(-1.7, -1.6, 0.5)); el_idle(el3, t, f, 0.3, look=-0.12 * seg(u, 0.2, 0.4)); trunk(el3, f, 0.1)
    mf = seg(u, 0.4, 0.5)
    K(mfrown[0], f, loc=(0.0, 5.0, -6.0), scale=(max(0.001, mf), max(0.001, mf), 1))
    # ---- shot 4: trunk into the lake, ripples, the Moon shakes
    dip = seg(u, 0.15, 0.4)
    K(el4["root"], f, loc=(-1.3, -1.5 + 0.0, 0.6)); el_idle(el4, t, f, 0.1); trunk(el4, f, -0.6 * dip)
    K(rab4["root"], f, loc=(2.8, -2.4, 0.9)); rabbit_idle(rab4, t, f, 0.5)
    shake = seg(u, 0.4, 0.5) * (1 - seg(u, 0.9, 1.0))
    K(refl, f, loc=(0.0, -4.7, -2.9), rot=0.25 * shake * math.sin(t * 14), scale=(1 + 0.15 * shake * math.sin(t * 17), 0.4 * (1 + 0.2 * shake * math.sin(t * 13)), 1))
    for i, o in enumerate(rips4):
        sp = max(0.0, (u - 0.38) * 3.0 - i * 0.2) if u > 0.38 else 0.0
        s_ = 0.5 + 2.2 * sp
        K(o, f, loc=(-0.2, -4.7, -2.8), scale=(s_, s_ * 0.34, 1)); fade(o, f, max(0.0, 0.5 * (1 - sp)) if sp > 0 else 0.0)
    # ---- shot 5: the herd flees
    for i, (E, x0) in enumerate(((el5a, 0.0), (el5b, 3.2))):
        run = seg(u, 0.1, 0.8)
        ex = lerp(x0 - 1.0, x0 - 11.0, run)
        K(E["root"], f, loc=(ex, -1.8 + 0.28 * abs(math.sin(t * 6.0 + i)), 0.5 - 0.1 * i))
        el_idle(E, t, f, i); trunk(E, f, 0.5 * math.sin(t * 7 + i))
    puff(dust5, f, a + 0.9, t, lerp(0.0, -6, seg(u, 0.1, 0.8)) + 2, -4.4, 1.2)
    K(rab5["root"], f, loc=(2.8, -2.3 + 0.6 * abs(math.sin(t * 5.0)) * seg(u, 0.3, 0.5), 0.9)); rabbit_idle(rab5, t, f, 0.2)
    rab5["arm"].rotation_euler = (0, 0, -2.5 + 0.4 * math.sin(t * 9)); rab5["arm"].keyframe_insert("rotation_euler", frame=f)
    # ---- shot 6: rebuilt burrows, the rabbit waves with a heart
    K(rab6["root"], f, loc=(0.0, -1.5 + 0.05 * abs(math.sin(t * 4)), 0.9)); rabbit_idle(rab6, t, f, 0.9)
    rab6["arm"].rotation_euler = (0, 0, -2.5 + 0.45 * math.sin(t * 7)); rab6["arm"].keyframe_insert("rotation_euler", frame=f)
    hp = seg(u, 0.35, 0.55)
    K(gh6, f, loc=(2.2, 3.2 + 0.08 * math.sin(t * 3), 3.0), scale=(max(0.001, hp), max(0.001, hp), 1))
    N6["S"].location = (1.8, lerp(3.4, 4.4, u), -3.0); N6["S"].keyframe_insert("location", frame=f)
    # ---- shot 7: lotus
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
