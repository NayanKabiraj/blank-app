"""The Monkey and the Crocodile: a Panchatantra-style fable as a hand-painted storybook, 7 shots + a closing lotus, cut at the narration scene starts (env STORYBOOK_TIMELINE).

  0 the bank: the monkey tosses jamun fruit from his tree to a hungry crocodile
  1 the monkey thinks (intro)
  2 daily fruit; the crocodile's wife glares from the water
  3 the monkey rides the crocodile across the river (the bank slides away)
  4 mid-river: the plan is whispered, the monkey claims he left his heart in the tree
  5 back at the bank: the monkey leaps from the crocodile's back to the branch and laughs
  6 golden hour: the monkey eats a jamun, the crocodile swims away
  7 closing lotus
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



# ------------------------------------------------------------------ the riverbank set
def bank(i, top, bottom, sun_pos, sunc=None, front=True):
    """Sky, sun, hills, a jamun tree on a grassy bank at the left, and a three-band river with an optional front band that hides the lower body of anything swimming. Returns a dict."""
    r = set_root(i)
    D.sky(r, top, bottom, z=-8.0)
    S = D.sun(r, *sun_pos, color=sunc)
    D.hills(r, 0.2, PAL["teal_dk"], 1.6, -6.0, seed=i + 1)
    D.hills(r, -1.6, PAL["green"], 1.2, -5.5, seed=i + 4)
    _, can = D.tree(r, 3.9, -3.0, 6.0, 0.4, 1.7, z=-4.2)
    far = D.river(r, -2.9, 2.2, -3.2, ("#6FAAAA", "#5E9EA0", "#4E8F8C"))
    bank_poly = shape("bank", D.cr([(-5.5, -2.6), (-3.0, -2.7), (-1.2, -3.4), (-0.4, -4.6), (-1.5, -5.6), (-5.5, -5.8)], True, 5), PAL["leaf"], (0, 0, 0), -3.0, 0.0, parent=r)
    tufts = []
    for k in range(7):
        x = -5.0 + k * 0.75 + rnd.random() * 0.3
        y = -2.9 - rnd.random() * 2.2
        tufts.append(shape("tuft", [(-0.16, 0), (0, 0.55 + rnd.random() * 0.3), (0.16, 0)], PAL["leaf_lt"] if k % 2 else PAL["green"], (x, y, 0), -2.95, parent=r))
    jroot, crown, fruits = D.jamun(r, -2.9, -3.0, 6.2, z=-1.0)
    branch = shape("branch", D.cr([(-0.2, 0.0), (1.8, 0.35), (3.0, 0.2), (3.0, 0.0), (1.8, 0.05), (-0.2, -0.3)], True, 4), "#6B4A33", (-2.9, 0.8, 0), -0.5, 0.05, parent=r)
    waves = D.river(r, -4.4, 3.6, -2.2, ("#4E8F8C", "#3C7C80", "#2F6A6C")) if front else []
    return {"r": r, "S": S, "can": can, "tufts": tufts, "far": far, "waves": waves, "crown": crown, "fruits": fruits, "jroot": jroot, "bank": bank_poly}


def mk_idle(P, t, f, ph=0.0, look=0.0):
    for k in ("eye_l", "eye_r"):
        P[k].scale = (1, blink_scale(t, ph, 2.9), 1); P[k].keyframe_insert("scale", frame=f)
    P["head"].rotation_euler = (0, 0, look + 0.03 * math.sin(t * 2.0 + ph)); P["head"].keyframe_insert("rotation_euler", frame=f)
    P["tail"].rotation_euler = (0, 0, 0.3 * math.sin(t * 2.4 + ph)); P["tail"].keyframe_insert("rotation_euler", frame=f)
    for k, s in (("ear_l", 1), ("ear_r", -1)):
        P[k].rotation_euler = (0, 0, s * 0.05 * math.sin(t * 3 + ph)); P[k].keyframe_insert("rotation_euler", frame=f)


def mk_mouth(P, f, o):
    P["mouth"].scale = (1 + 0.2 * o, 0.15 + 1.1 * o, 1); P["mouth"].keyframe_insert("scale", frame=f)


def cr_idle(P, t, f, ph=0.0, jaw=0.0):
    P["tail"].rotation_euler = (0, 0, 0.22 * math.sin(t * 2.2 + ph)); P["tail"].keyframe_insert("rotation_euler", frame=f)
    P["jaw"].rotation_euler = (0, 0, -jaw); P["jaw"].keyframe_insert("rotation_euler", frame=f)
    P["eye"].scale = (1, blink_scale(t, ph + 0.4, 3.3), 1); P["eye"].keyframe_insert("scale", frame=f)


def arm(P, key, f, ang):
    P[key].rotation_euler = (0, 0, ang); P[key].keyframe_insert("rotation_euler", frame=f)


def sway_bank(B, t, f):
    for i, tf in enumerate(B["tufts"]):
        tf.rotation_euler = (0, 0, 0.12 * math.sin(t * 2.1 + i)); tf.keyframe_insert("rotation_euler", frame=f)
    B["crown"].rotation_euler = (0, 0, 0.02 * math.sin(t * 1.3)); B["crown"].keyframe_insert("rotation_euler", frame=f)
    for j, o in enumerate(B["far"] + B["waves"]):
        o.location = (0.25 * math.sin(t * 0.9 + j * 1.3), o.location.y, o.location.z); o.keyframe_insert("location", frame=f)


def bubble(parent, x, y, w=1.5, h=1.1, z=2.0):
    b = empty("bub", (x, y, z), parent)
    shape("bub", ellipse(w, h), PAL["cream"], (0, 0, 0), 0, 0.09, parent=b)
    shape("tail", [(-0.5, -h * 0.7), (-0.1, -h * 0.75), (-0.9, -h * 1.5)], PAL["cream"], (0, 0, 0), 0, parent=b)
    return b


def pop(o, f, p, loc=None):
    s = max(0.001, p)
    o.scale = (s, s, 1); o.keyframe_insert("scale", frame=f)


# ------------------------------------------------------------------ the sets
# shot 0 and 2 and 5 and 6 share the bank layout; 1 and 4 are close-ups
B0 = bank(0, PAL["sky_top"], PAL["sky_dawn"], (2.4, 4.6), PAL["terracotta"])
M0 = D.monkey(B0["r"], 0.9, 0.5); M0["root"].location = (-2.5, 3.1, 0.5)
C0 = D.crocodile(B0["r"], 0.85, -2.7); C0["root"].scale = (-0.85, 0.85, 1); C0["root"].location = (2.3, -4.0, -2.7)
fr0 = D.shape("fruit0", D.ellipse(0.22, 0.28, 14), "#5B2D6B", (0, 0, 1.0), 0, 0.03, parent=B0["r"])
birds0 = [bird(B0["r"], 0.5 + k * 1.2, 5.2 + 0.4 * (k % 2)) for k in range(3)]

r1 = set_root(1)
D.sky(r1, PAL["sky_day_top"], PAL["sky_day"], z=-8.0)
S1 = D.sun(r1, 2.6, 4.6, color=PAL["terracotta"])
D.hills(r1, -0.2, PAL["teal"], 1.6, -6.0, seed=3)
D.hills(r1, -1.8, PAL["teal_dk"], 1.2, -5.5, seed=6)
shape("ground1", cr_ground(), PAL["leaf"], (0, 0, 0), -3.0, parent=r1)
shape("ground1b", [(-5, -8), (5, -8), (5, -5.2), (-5, -4.6)], PAL["green"], (0, 0, -2.9), 0, parent=r1)
M1 = D.monkey(r1, 1.7, 0.0)
bulb = bubble(r1, 1.9, 2.8)
shape("jam", ellipse(0.4, 0.5, 20), "#5B2D6B", (-0.3, 0.1, 0.1), 0, 0.05, parent=bulb)
shape("jleaf", ellipse(0.22, 0.1, 12), PAL["leaf"], (-0.1, 0.55, 0.11), 0, parent=bulb, rot=0.5)
shape("jc", D.teardrop(0.55, 0.3), PAL["green"], (0.45, -0.3, 0.1), 0, 0.04, parent=bulb, rot=-0.5)
dots1 = [shape("dot", ellipse(0.12 + 0.06 * k, 0.12 + 0.06 * k, 12), PAL["cream"], (1.1 - k * 0.35, 1.7 - k * 0.5, 2.0), 0, 0.03, parent=r1) for k in range(3)]

B2 = bank(2, PAL["sky_day_top"], PAL["sky_day"], (2.0, 5.0), PAL["terracotta"])
M2 = D.monkey(B2["r"], 0.9, 0.5); M2["root"].location = (-2.5, 3.1, 0.5)
C2 = D.crocodile(B2["r"], 0.85, -2.7); C2["root"].scale = (-0.85, 0.85, 1); C2["root"].location = (1.2, -4.0, -2.7)
W2 = D.crocodile(B2["r"], 0.6, -2.7); W2["root"].scale = (-0.6, 0.6, 1); W2["root"].location = (3.4, -3.9, -2.75)
fruits2 = [shape("fr", D.ellipse(0.22, 0.28, 14), "#5B2D6B", (0, 0, 1.0), 0, 0.03, parent=B2["r"]) for _ in range(5)]
brow_w = shape("wbrow", [(-0.3, -0.05), (0.3, -0.05), (0.3, 0.06), (-0.3, 0.06)], PAL["maroon"], (0, 0, 0.4), 0, parent=W2["eye"], rot=0.5)

r3 = set_root(3)
D.sky(r3, PAL["sky_day_top"], PAL["sky_day"], z=-8.0)
S3 = D.sun(r3, 0.0, 5.0, color=PAL["terracotta"])
D.hills(r3, 0.2, PAL["teal_dk"], 1.6, -6.0, seed=9)
rv3 = D.river(r3, -1.5, 5.5, -3.0, ("#6FAAAA", "#5E9EA0", "#4E8F8C"))
bk3 = shape("bank3", D.cr([(-5.5, -1.0), (-3.0, -1.2), (-2.2, -3.0), (-5.5, -3.4)], True, 5), PAL["leaf"], (0, 0, 0), -2.95, parent=r3)
tr3, cr3 = D.tree(r3, -3.6, -1.5, 6.0, 0.4, 1.7, z=-3.5)
C3 = D.crocodile(r3, 1.0, -2.7); C3["root"].location = (0.0, -3.6, -2.7)
M3 = D.monkey(r3, 0.7, -2.6); M3["root"].location = (-0.1, -0.6, -2.5)
fw3 = D.river(r3, -4.2, 4.0, -2.2, ("#4E8F8C", "#3C7C80", "#2F6A6C"))

r4 = set_root(4)
D.sky(r4, PAL["sky_day_top"], PAL["sky_day"], z=-8.0)
S4 = D.sun(r4, -2.4, 5.0, color=PAL["terracotta"])
D.hills(r4, 0.2, PAL["teal_dk"], 1.6, -6.0, seed=11)
rv4 = D.river(r4, -1.5, 5.5, -3.0, ("#6FAAAA", "#5E9EA0", "#4E8F8C"))
C4 = D.crocodile(r4, 1.3, -2.7); C4["root"].location = (-0.2, -3.9, -2.7)
M4 = D.monkey(r4, 0.95, -2.6); M4["root"].location = (-0.4, -0.2, -2.5)
fw4 = D.river(r4, -4.3, 4.0, -2.2, ("#4E8F8C", "#3C7C80", "#2F6A6C"))
bub4 = bubble(r4, 2.2, 3.4, 1.7, 1.25)
ht = D.heart_icon(bub4, 1.0, PAL["terracotta"], 0.1); ht.location = (0.0, 0.25, 0.1)
shape("btree", [(-0.06, -0.95), (0.06, -0.95), (0.06, -0.35), (-0.06, -0.35)], "#6B4A33", (0, 0, 0.1), 0, parent=bub4)
shape("bcrown", scallop(0.5, 8, 0.15, 40), PAL["green"], (0, -0.2, 0.09), 0, parent=bub4)

B5 = bank(5, PAL["sky_day_top"], PAL["sky_day"], (2.4, 5.0), PAL["terracotta"])
M5 = D.monkey(B5["r"], 0.9, 0.5)
C5 = D.crocodile(B5["r"], 0.9, -2.7); C5["root"].scale = (-0.9, 0.9, 1); C5["root"].location = (-0.9, -4.0, -2.7)
ha = [empty(f"ha{k}", (0, 0, 3.0), B5["r"]) for k in range(3)]
for k, hh in enumerate(ha):
    for j, ch in enumerate("HA"):
        shape("hb", ellipse(0.2, 0.14, 8), PAL["ink"], (j * 0.5, 0.0, 0.0), 0, parent=hh)
B6 = bank(6, PAL["sky_top"], PAL["sky_dawn"], (0.0, 4.2), PAL["terracotta"], front=True)
M6 = D.monkey(B6["r"], 0.95, 0.5); M6["root"].location = (-2.5, 3.2, 0.5)
C6 = D.crocodile(B6["r"], 0.6, -2.7); C6["root"].scale = (0.6, 0.6, 1)
birds6 = [bird(B6["r"], -3 + k * 1.3, 5.4 + 0.5 * (k % 2)) for k in range(4)]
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
pending = [B0, B2, B5, B6]

shots = [(T(i)[0], i) for i in range(N)]


def shot_of(t):
    k = 0
    for a, i in shots:
        if t >= a - 1e-6:
            k = i
    return k


def flap(b, f, t, ph, rate=9.0):
    _, w1, w2 = b
    a = 0.7 * math.sin(t * rate + ph)
    w1.rotation_euler = (0, 0, a); w2.rotation_euler = (0, 0, -a)
    w1.keyframe_insert("rotation_euler", frame=f); w2.keyframe_insert("rotation_euler", frame=f)


def arc(p0, p1, u, h):
    return (lerp(p0[0], p1[0], u), lerp(p0[1], p1[1], u) + h * 4 * u * (1 - u))


for f in range(1, NF + 1):
    t = (f - 1) / FPS
    k = shot_of(t)
    a, b = T(k)
    u = min(1.0, max(0.0, (t - a) / max(0.2, (b - a))))
    sx = SX[k]
    zoom = 1.0 - 0.04 * u * (1 if k in (0, 1, 2, 6) else 0.0)
    K(cam_root, f, loc=(sx, 0, 0))
    cam.data.ortho_scale = 16.0 * zoom
    cam.data.keyframe_insert("ortho_scale", frame=f)
    frame_root.scale = (zoom, zoom, 1); frame_root.keyframe_insert("scale", frame=f)
    for B in pending:
        sway_bank(B, t, f)
        B["S"].rotation_euler = (0, 0, t * 0.12); B["S"].keyframe_insert("rotation_euler", frame=f)
    for s_ in (S1, S3, S4):
        s_.rotation_euler = (0, 0, t * 0.12); s_.keyframe_insert("rotation_euler", frame=f)

    # ---- shot 0: the monkey tosses fruit to a hungry crocodile
    M = M0
    toss = (u * 3.0) % 1.0
    mk_idle(M, t, f, 0.0)
    arm(M, "arm_r", f, -1.9 * seg(toss, 0.0, 0.3) + 1.6 * seg(toss, 0.3, 0.5))
    arm(M, "arm_l", f, 0.2 + 0.1 * math.sin(t * 2))
    mk_mouth(M, f, 0.4 if toss > 0.3 else 0.0)
    fx, fy = arc((-1.4, 3.6), (1.35, -3.4), min(1.0, max(0.0, (toss - 0.3) / 0.45)), 2.2)
    K(fr0, f, loc=(fx, fy, 1.0), scale=(1, 1, 1) if 0.3 < toss < 0.75 else (1e-3, 1e-3, 1))
    chomp = seg(toss, 0.7, 0.8) - seg(toss, 0.8, 0.95)
    cr_idle(C0, t, f, 0.3, 0.55 * (seg(toss, 0.35, 0.65) * (1 - seg(toss, 0.7, 0.75)) + chomp * 0.0))
    C0["root"].location = (2.3, -4.0 + 0.06 * math.sin(t * 2.0), -2.7); C0["root"].keyframe_insert("location", frame=f)
    for i, bd in enumerate(birds0):
        K(bd[0], f, loc=(0.5 + i * 1.2 - 1.2 * u, 5.2 + 0.4 * (i % 2) + 0.1 * math.sin(t * 2 + i), -1.0)); flap(bd, f, t, i)
    # ---- shot 1: the monkey thinks
    mk_idle(M1, t, f, 0.4)
    K(M1["root"], f, loc=(0.0, -1.2 + 0.04 * math.sin(t * 3), 0))
    arm(M1, "arm_r", f, -2.3 * seg(u, 0.5, 0.65)); arm(M1, "arm_l", f, 0.1)
    mk_mouth(M1, f, 0.0)
    pp = seg(u, 0.55, 0.7)
    K(bulb, f, loc=(1.9, 2.8 + 0.08 * math.sin(t * 4), 2.0), scale=(max(0.001, pp), max(0.001, pp), 1))
    for j, d in enumerate(dots1):
        pj = seg(u, 0.35 + j * 0.06, 0.45 + j * 0.06)
        K(d, f, scale=(max(0.001, pj), max(0.001, pj), 1))
    # ---- shot 2: daily fruit; the wife glares
    mk_idle(M2, t, f, 0.2)
    toss = (u * 4.0) % 1.0
    arm(M2, "arm_r", f, -1.9 * seg(toss, 0.0, 0.3) + 1.6 * seg(toss, 0.3, 0.5)); arm(M2, "arm_l", f, 0.2)
    mk_mouth(M2, f, 0.0)
    for j, fo in enumerate(fruits2):
        tj = (u * 4.0 - j * 0.0) % 1.0 if j == 0 else (u * 4.0 + j * 0.2) % 1.0
        fx, fy = arc((-1.4, 3.6), (0.2, -3.4), min(1.0, max(0.0, (tj - 0.3) / 0.45)), 2.0)
        K(fo, f, loc=(fx, fy, 1.0), scale=(1, 1, 1) if (0.3 < tj < 0.75 and j < 2) else (1e-3, 1e-3, 1))
    cr_idle(C2, t, f, 0.1, 0.5 * seg(toss, 0.5, 0.7) * (1 - seg(toss, 0.75, 0.8)))
    C2["root"].location = (1.2, -4.0 + 0.06 * math.sin(t * 2.0), -2.7); C2["root"].keyframe_insert("location", frame=f)
    cr_idle(W2, t, f, 0.9, 0.0)
    W2["root"].location = (3.4, -3.9 + 0.5 * seg(u, 0.4, 0.6) + 0.05 * math.sin(t * 2.2 + 1), -2.75); W2["root"].keyframe_insert("location", frame=f)
    # ---- shot 3: the ride across the river
    run = seg(u, 0.0, 1.0)
    for o in rv3 + fw3:
        o.location = (-2.5 * run + 0.2 * math.sin(t + o.location.y), o.location.y, o.location.z); o.keyframe_insert("location", frame=f)
    bk3.location = (-6.0 * run, 0, bk3.location.z); bk3.keyframe_insert("location", frame=f)
    tr3.location = (-3.6 - 6.5 * run, -1.5, -3.5); tr3.keyframe_insert("location", frame=f)
    S3.location = (0.0 - 0.8 * run, 5.0, -3.0); S3.keyframe_insert("location", frame=f)
    cr_idle(C3, t, f, 0.0, 0.1 * (1 + math.sin(t * 3)))
    bob = 0.1 * math.sin(t * 2.6)
    C3["root"].location = (0.0 + 0.3 * math.sin(t * 1.2), -3.6 + bob, -2.7); C3["root"].keyframe_insert("location", frame=f)
    mk_idle(M3, t, f, 0.5)
    M3["root"].location = (0.0, -0.8 + bob, -2.5); M3["root"].keyframe_insert("location", frame=f)
    arm(M3, "arm_l", f, 0.3 * math.sin(t * 4)); arm(M3, "arm_r", f, -0.3 * math.sin(t * 4)); mk_mouth(M3, f, 0.35)
    # ---- shot 4: the whisper and the excuse
    for o in rv4 + fw4:
        o.location = (0.25 * math.sin(t * 0.9 + o.location.y), o.location.y, o.location.z); o.keyframe_insert("location", frame=f)
    bob4 = 0.08 * math.sin(t * 2.2)
    cr_idle(C4, t, f, 0.2, 0.12 * seg(u, 0.1, 0.25) * (1 + math.sin(t * 9)) * (1 - seg(u, 0.3, 0.35)))
    C4["root"].location = (-0.2, -3.9 + bob4, -2.7); C4["root"].keyframe_insert("location", frame=f)
    mk_idle(M4, t, f, 0.1, look=0.0)
    oh = seg(u, 0.35, 0.45)
    M4["root"].location = (-0.4, -0.2 + bob4 + 0.15 * oh * abs(math.sin(t * 8)), -2.5); M4["root"].keyframe_insert("location", frame=f)
    arm(M4, "arm_l", f, 2.3 * oh + 0.1); arm(M4, "arm_r", f, -2.3 * oh - 0.1)
    mk_mouth(M4, f, 0.9 * oh * (0.6 + 0.4 * abs(math.sin(t * 7))))
    bp = seg(u, 0.5, 0.62)
    K(bub4, f, loc=(2.2, 3.4 + 0.1 * math.sin(t * 3), 2.0), scale=(max(0.001, bp), max(0.001, bp), 1))
    ht.scale = (1 + 0.1 * math.sin(t * 6), 1 + 0.1 * math.sin(t * 6), 1); ht.keyframe_insert("scale", frame=f)
    # ---- shot 5: the leap
    leap = seg(u, 0.35, 0.6)
    start, end = (-0.9, -3.3), (-2.0, 1.35)
    if leap <= 0:
        mx, my = -0.9, -3.0 + 0.0
    else:
        mx, my = arc(start, end, leap, 2.0)
    onbranch = u >= 0.6
    mk_idle(M5, t, f, 0.3)
    M5["root"].location = (mx, my + (2.1 if onbranch else 0.0) + (0.25 * abs(math.sin(t * 9)) if onbranch else 0.0), 0.5 if onbranch else 0.5)
    if onbranch:
        M5["root"].location = (-2.5, 3.1 + 0.2 * abs(math.sin(t * 9)) * seg(u, 0.62, 0.7), 0.5)
    M5["root"].keyframe_insert("location", frame=f)
    arm(M5, "arm_r", f, -2.4 * seg(u, 0.3, 0.4) * (1 if not onbranch else 0.5)); arm(M5, "arm_l", f, 0.2 + 0.4 * math.sin(t * 10) * seg(u, 0.62, 0.7))
    mk_mouth(M5, f, 0.9 * seg(u, 0.62, 0.68) * (0.6 + 0.4 * abs(math.sin(t * 9))))
    cr_idle(C5, t, f, 0.0, 0.7 * seg(u, 0.55, 0.65))
    C5["root"].location = (-0.9, -4.0 + 0.06 * math.sin(t * 2.0) - 0.3 * seg(u, 0.7, 1.0), -2.7); C5["root"].keyframe_insert("location", frame=f)
    for kk, hh in enumerate(ha):
        pj = seg(u, 0.68 + kk * 0.06, 0.74 + kk * 0.06) * (1 - seg(u, 0.95, 1.0))
        K(hh, f, loc=(-1.6 + kk * 0.8, 5.0 + 0.6 * kk * 0.4 + 0.2 * math.sin(t * 8 + kk), 3.0), scale=(max(0.001, pj), max(0.001, pj), 1))
    # ---- shot 6: peace
    mk_idle(M6, t, f, 0.7)
    arm(M6, "arm_r", f, -1.4 + 0.1 * math.sin(t * 3)); arm(M6, "arm_l", f, 0.2)
    mk_mouth(M6, f, 0.25 * (1 + math.sin(t * 2.5)) * 0.5)
    C6["root"].location = (lerp(0.6, 5.5, seg(u, 0.0, 1.0)), -4.0 + 0.05 * math.sin(t * 2), -2.7); C6["root"].keyframe_insert("location", frame=f)
    cr_idle(C6, t, f, 0.5, 0.0)
    B6["S"].location = (0.0, lerp(4.2, 4.9, u), -3.0); B6["S"].keyframe_insert("location", frame=f)
    for i, bd in enumerate(birds6):
        K(bd[0], f, loc=(-3.0 + i * 1.3 + u, 5.4 + 0.5 * (i % 2) + 0.15 * math.sin(t * 2 + i), -1.0)); flap(bd, f, t, i, 8)
    # ---- shot 7
    for i, rr in enumerate(rings7):
        rr.rotation_euler = (0, 0, (t * 0.35) * (1 if i % 2 == 0 else -1)); rr.keyframe_insert("rotation_euler", frame=f)
    s7 = 0.9 + 0.05 * math.sin(t * 2.0)
    mand.scale = (s7 * seg(u, 0.0, 0.2) + 0.001, s7 * seg(u, 0.0, 0.2) + 0.001, 1); mand.keyframe_insert("scale", frame=f)
    for i, bd in enumerate(birds7):
        K(bd[0], f, loc=(-3.5 + i * 1.8 + 0.6 * math.sin(t + i), 5.8 - (i % 2) * 0.9 + 0.1 * math.sin(t * 2 + i), 0.5)); flap(bd, f, t, i, 7)

tail_src = None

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
