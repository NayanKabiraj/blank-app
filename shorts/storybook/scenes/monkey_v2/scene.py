"""The Monkey and the Crocodile, Cinematic Storybook v2 (owner kit v2, 7 Dec 2026): one lush painted world, a moving camera with parallax layers, jointed characters.

Shots (11 across the 8 narration scenes; cuts and camera moves follow the narration timeline, env STORYBOOK_TIMELINE):
  0 close-up of the crocodile's grin, then a wide of the monkey tossing fruit        1 close-up: the monkey thinks
  2 two-shot of the daily fruit, an insert of fruit into the croc's mouth, a pan to the wife   3 the monkey hops on and the camera tracks across the river
  4 two-shot whisper, then a push-in on the monkey's "Oh no!"                        5 tracking back, the leap to the branch, the laugh (wide)
  6 golden pull-back, the croc swims away (the moral card is drawn by the captions)  7 the monkey waves, tilt up to the birds
Run (bpy module): STORYBOOK_TIMELINE=timeline.json python scene.py -- --res 540 960 --samples 8 --out frames [--still F]
"""
import json
import math
import os
import random
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
import draw as D  # noqa: E402
import draw2 as G  # noqa: E402
from draw import empty  # noqa: E402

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
TL = json.load(open(os.environ["STORYBOOK_TIMELINE"]))["timeline"]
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
sc.cycles.transparent_max_bounces = 24
sc.cycles.filter_width = 1.5
sc.render.resolution_x, sc.render.resolution_y = OPTS["res"]
sc.render.resolution_percentage = 100
sc.render.fps = FPS
sc.render.image_settings.file_format = "PNG"
sc.view_settings.view_transform = "Standard"
sc.frame_start, sc.frame_end = 1, NF
sc.world = bpy.data.worlds.new("w")
sc.world.color = (0.5, 0.7, 0.7)

bpy.ops.object.camera_add(location=(0, 0, 40))
cam = bpy.context.object
cam.data.type = "ORTHO"
cam.data.ortho_scale = 16.0
cam.data.clip_end = 200
sc.camera = cam

# ------------------------------------------------------------------ the world, in parallax layers (p = how much a layer follows the camera)
LAYERS = []


def layer(name, p, z):
    r = empty(name, (0, 0, z))
    LAYERS.append((r, p))
    return r


sky = layer("sky", 0.04, -40)
mtn = layer("mountains", 0.14, -30)
mtn2 = layer("mountains2", 0.26, -26)
fall = layer("waterfall", 0.42, -22)
mid = layer("midforest", 0.62, -16)
act = layer("action", 1.0, 0)
near = layer("foreground", 1.45, 12)

# sky: warm gradient with soft clouds and sun glow
G.shape2("sky", [(-30, -12), (30, -12), (30, 14), (-30, 14)], "#FBE2A8", "#7FC4D6", (0, 0, 0), 0, sky, grain=0.03)
G.shape2("glow", D.ellipse(9, 7, 40), "#FFF6C8", "#FFF6C8", (8, 7, 0), 0.01, sky, alpha=0.55, grain=0.0)
G.shape2("sun", D.ellipse(1.6, 1.6, 30), "#FFFBE0", "#FFFFFF", (9, 7.5, 0), 0.02, sky, grain=0.0)
for k, (x, y, w) in enumerate(((-6, 6.5, 3.5), (2, 8, 3), (-1, 5.2, 2.2))):
    G.shape2("cloud", D.ellipse(w, w * 0.28, 24), "#FFFFFF", "#FFF4E0", (x, y, 0), 0.03 + 0.001 * k, sky, alpha=0.7, grain=0.0)
G.mountains(mtn, 1.0, "#8FB8C8", "#C9DCE0", 3, 34, 0, 1.0, 2.6)
G.mountains(mtn2, -0.5, "#4F8C6A", "#8DB88A", 5, 34, 0, 1.0, 2.0)
G.waterfall(fall, 4.0, 2.2, 2.2, 5.0)
G.foliage(fall, -3, -2.0, 7, 70, 11, ("#245C40", "#3F8F4F", "#86BF58"), 0.0, (1.2, 2.0))
G.foliage(fall, 11, -2.0, 7, 70, 12, ("#245C40", "#3F8F4F", "#86BF58"), 0.0, (1.2, 2.0))
# mid forest wall (behind the river) with trees
for i, x in enumerate((-9, -3, 3, 9, 15, 21)):
    tx = G.shape2("trunk", [(-0.3, 0), (0.3, 0), (0.2, 5), (-0.2, 5)], "#5A3A28", "#8A6244", (x, -3.0, 0), 0.0, mid, smooth=True)
    G.foliage(mid, x, 2.6, 2.6, 38, 20 + i, ("#1F5A3D", "#3F8F4F", "#9CCB5A"), 0.1, (1.0, 1.6))
G.shape2("mist", D.ellipse(22, 1.0, 30), "#FFF6DC", "#FFFFFF", (6, -2.6, 0), 0.9, mid, alpha=0.35, grain=0.0)

# action layer: river, bank, the jamun tree, rocks
W = G.water(act, -12, 40, -2.4, -9, 0.0)
for k in range(10):
    G.shape2("streak", D.ellipse(1.8, 0.07, 14), "#D6FFF8", "#F4FFFF", (-8 + k * 4.4, -3.2 - (k % 3) * 0.8, 0), 0.02, act, alpha=0.5, grain=0.0)
sparks = G.sparkles(act, -6, 30, -8, -3.2, 26, 4, 0.7)
bank = G.shape2("bank", D.cr([(-12, -2.8), (-6, -2.6), (-2.5, -3.3), (-0.2, -4.4), (-1.6, -5.6), (-4, -6.6), (-12, -7)], True, 5), "#3F7A3A", "#8DBB4F", (0, 0, 0), 0.1, act, grain=0.12)
for i, (x, y, w, h) in enumerate(((-1.9, -3.6, 2.4, 1.5), (4.6, -3.1, 1.6, 0.9), (9.5, -3.0, 2.0, 1.2), (17, -3.1, 1.7, 1.0), (24, -3.2, 2.2, 1.3))):
    G.rock(act, x, y, w, h, i + 3, 0.15)
trunk = G.shape2("trunk", D.cr([(-6.8, -3.0), (-5.0, -3.0), (-5.1, 2.0), (-4.4, 4.6), (-5.4, 10), (-6.8, 10), (-7.0, 3)], True, 4), "#4A2E1E", "#9A6B44", (0, 0, 0), 0.2, act, outline=0.08, ocol="#2E1A10", grain=0.2)
branch = G.shape2("branch", D.cr([(-5.3, 1.0), (-3.2, 1.45), (-0.5, 1.9), (0.8, 2.35), (0.8, 2.05), (-0.5, 1.5), (-3.2, 0.9), (-5.3, 0.1)], True, 4), "#4A2E1E", "#A07448", (0, 0, 0), 0.25, act, outline=0.06, ocol="#2E1A10", grain=0.2)
canopy = empty("canopy", (-3.5, 6.0, 0.3), act)
G.foliage(canopy, 0, 0, 4.2, 110, 31, ("#1D5538", "#3B8A4C", "#A8D45E"), 0.0, (1.2, 2.2), 0.4)
canopy2 = empty("branchleaves", (0.2, 2.3, 0.4), act)
G.foliage(canopy2, 0, 0, 1.4, 26, 33, ("#245C40", "#4C9A4F", "#A8D45E"), 0.0, (0.8, 1.4))
jam = []
for k, (x, y) in enumerate(((-3.3, 4.3), (-4.6, 5.2), (-2.4, 5.6), (-5.0, 3.6))):
    jam.append(G.shape2("jam", D.ellipse(0.26, 0.34, 14), "#3A1850", "#8A4AA8", (x, y, 0.5), 0.0, act, outline=0.03, ocol="#220E30"))
vines = [G.vine(act, -2.6 + k * 1.0, 6.2 - 0.5 * k, 4.0, 0.6, k) for k in range(3)]

# characters (action layer)
M = G.monkey2(act, 0.95, 0.8)
C = G.croc2(act, 0.95, 0.0)
Wf = G.croc2(act, 0.62, 0.0)
fruit = G.shape2("fruit", D.ellipse(0.28, 0.36, 14), "#3A1850", "#9A5AB8", (0, 0, 0), 0.0, act, outline=0.04, ocol="#220E30")
fruit.location = (0, 0, 1.0)
rip = [G.ring(act, 0, 0, 0.7 + 0.01 * k) for k in range(3)]
wripple = [G.ring(act, 0, 0, 0.72 + 0.01 * k) for k in range(2)]
splash = [G.shape2("drop", D.ellipse(0.12, 0.18, 8), "#E8FFFB", "#FFFFFF", (0, 0, 0), 0, act, alpha=0.0, grain=0.0) for _ in range(8)]
# the front water band hides the lower bodies of the swimmers
FW = G.shape2("fwater", [(-12, -9), (40, -9), (40, -4.55), (36, -4.45), (28, -4.7), (20, -4.45), (12, -4.7), (4, -4.45), (-4, -4.7), (-12, -4.55)], "#1E9AA6", "#6FD8D2", (0, 0, 0), 0.6, act, alpha=0.78, grain=0.04)
FW2 = G.shape2("fwater2", [(-12, -9), (40, -9), (40, -5.2), (30, -5.0), (20, -5.25), (10, -5.0), (0, -5.25), (-12, -5.0)], "#157E8E", "#3FB3B0", (0, 0, 0), 0.62, act, alpha=0.9, grain=0.04)
FW0, FW20 = tuple(FW.location), tuple(FW2.location)
birds = [G.bird(sky, -2 + k * 2.2, 5.0 + 0.7 * (k % 2), 0.2, "#403048", 1.0 + 0.2 * (k % 3)) for k in range(5)]
birds_m = [G.bird(mtn2, k * 2.2 - 3, 3.0 + 0.5 * (k % 2), 0.2, "#403048", 0.9) for k in range(3)]

# foreground framing leaves and flowers (they move faster than everything else)
rn = random.Random(5)
for k in range(6):
    G.big_leaf(near, -10 + k * 6.0, -9.2 + rn.uniform(-0.4, 0.4), rn.uniform(0.9, 1.3), rn.uniform(-0.5, 0.5) + math.pi * 0.5 * (1 if k % 2 else 0.35), 0.0, "#1B5A3E", "#6FB04A")
for k in range(4):
    G.hibiscus(near, -9 + k * 8.0, -8.0 + rn.uniform(-0.3, 0.3), 0.7, 0.5, rn.uniform(0, 6))
near_vines = [G.vine(near, -7 + k * 7.5, 9.8, 4.0, 0.6, k + 4) for k in range(4)]
G.shape2("vig", [(-30, -12), (30, -12), (30, 12), (-30, 12)], "#2A1A10", "#2A1A10", (0, 0, 0), 5.0, near, alpha=0.0, grain=0.0)
# golden-hour grade, faded in at the end (a camera-parented translucent overlay)
cam_root = empty("camroot")
cam.parent = cam_root
GOLD = G.shape2("gold", [(-6, -10), (6, -10), (6, 10), (-6, 10)], "#FF9A3C", "#FFC46B", (0, 0, 30), 0, cam_root, alpha=0.0, grain=0.0)
G.own_material = None
# foliage wipe: leaves parented to the camera sweep across a cut
wipe = empty("wipe", (40, 0, 35), cam_root)
for k in range(11):
    G.big_leaf(wipe, rn.uniform(-2.4, 2.4), -9 + k * 1.9, rn.uniform(1.8, 2.6), rn.uniform(-1.3, 1.3) + (math.pi / 2 if k % 2 else -math.pi / 2), 0.0 + 0.01 * k, "#1B5A3E", "#79B64C")

# ------------------------------------------------------------------ helpers
def K(o, f, loc=None, rot=None, scale=None):
    if loc is not None:
        o.location = loc; o.keyframe_insert("location", frame=f)
    if rot is not None:
        o.rotation_euler = (0, 0, rot); o.keyframe_insert("rotation_euler", frame=f)
    if scale is not None:
        o.scale = scale if isinstance(scale, tuple) else (scale, scale, 1); o.keyframe_insert("scale", frame=f)


def fade(o, f, a):
    n = o.data.materials[0].node_tree.nodes["Mix Shader"]
    n.inputs[0].default_value = a
    n.inputs[0].keyframe_insert("default_value", frame=f)


def blink(t, ph=0.0, period=2.9):
    return 0.1 if ((t + ph) % period) < 0.16 else 1.0


def own(o):
    """Give an object its own material so its opacity can be keyed on its own."""
    o.data = o.data.copy()
    o.data.materials[0] = o.data.materials[0].copy()
    return o


for r_ in rip + wripple:
    for o in r_:
        own(o)
for o in splash + sparks:
    own(o)
GOLD.data = GOLD.data.copy(); GOLD.data.materials[0] = GOLD.data.materials[0].copy()


def mk_idle(P, t, f, ph=0.0, look=(0.0, 0.0)):
    for k in ("eye_l", "eye_r"):
        P[k].scale = (1, blink(t, ph), 1); P[k].keyframe_insert("scale", frame=f)
    for k in ("iris_l", "iris_r"):
        P[k].location = (0.1 * look[0], -0.02 + 0.1 * look[1], 0.01); P[k].keyframe_insert("location", frame=f)
    P["tail"].rotation_euler = (0, 0, 0.3 * math.sin(t * 2.4 + ph)); P["tail"].keyframe_insert("rotation_euler", frame=f)
    for k, s in (("ear_l", 1), ("ear_r", -1)):
        P[k].rotation_euler = (0, 0, s * 0.06 * math.sin(t * 3 + ph)); P[k].keyframe_insert("rotation_euler", frame=f)


def mk_face(P, f, slant=0.0, raise_=0.0, mouth=0.0, head=0.0, t=0.0):
    P["brow_l"].rotation_euler = (0, 0, -slant); P["brow_r"].rotation_euler = (0, 0, slant)
    P["brow_l"].location = (-0.42, 0.62 + raise_, 0.06); P["brow_r"].location = (0.42, 0.62 + raise_, 0.06)
    for k in ("brow_l", "brow_r"):
        P[k].keyframe_insert("rotation_euler", frame=f); P[k].keyframe_insert("location", frame=f)
    P["mouth"].scale = (P["mouth_sx"] * (1 + 0.2 * mouth), P["mouth_sy"] * (0.15 + 1.1 * mouth), 1); P["mouth"].keyframe_insert("scale", frame=f)
    P["head"].rotation_euler = (0, 0, head + 0.03 * math.sin(t * 1.9)); P["head"].keyframe_insert("rotation_euler", frame=f)


def mk_arm(P, side, f, sh, el):
    P["arm_" + side].rotation_euler = (0, 0, sh); P["arm_" + side].keyframe_insert("rotation_euler", frame=f)
    P["fore_" + side].rotation_euler = (0, 0, el); P["fore_" + side].keyframe_insert("rotation_euler", frame=f)


def cr_pose(P, f, t, ph=0.0, jaw=0.0, brow=0.0):
    P["tail"].rotation_euler = (0, 0, 0.22 * math.sin(t * 2.2 + ph)); P["tail"].keyframe_insert("rotation_euler", frame=f)
    P["jaw"].rotation_euler = (0, 0, -jaw); P["jaw"].keyframe_insert("rotation_euler", frame=f)
    P["eye"].scale = (1, blink(t, ph + 0.4, 3.3), 1); P["eye"].keyframe_insert("scale", frame=f)
    P["brow"].rotation_euler = (0, 0, brow); P["brow"].keyframe_insert("rotation_euler", frame=f)


def arc(p0, p1, u, h):
    return (lerp(p0[0], p1[0], u), lerp(p0[1], p1[1], u) + h * 4 * u * (1 - u))


# ------------------------------------------------------------------ camera plan per scene: list of (u0, u1, pose0, pose1) with poses (cx, cy, zoom); a callable pose follows a subject
BANK = (-1.6, 0.3, 1.0)
def croc_x(t_u):
    return 0.0


shots = [
    [(0.0, 0.38, (2.0, -4.0, 2.6), (2.0, -4.0, 2.2)), (0.38, 1.0, (-1.4, 0.3, 1.0), (-1.6, 0.4, 1.06))],
    [(0.0, 1.0, (-2.7, 3.7, 2.0), (-2.7, 3.9, 2.35))],
    [(0.0, 0.42, (-0.6, -0.3, 1.25), (-0.9, -0.3, 1.3)), (0.42, 0.6, (1.9, -3.7, 2.8), (1.9, -3.6, 2.6)), (0.6, 1.0, (2.5, -2.4, 1.15), (6.0, -2.6, 1.2))],
    [(0.0, 0.34, (-0.3, -0.8, 1.45), (0.2, -1.2, 1.45)), (0.34, 1.0, "follow", "follow")],
    [(0.0, 0.5, (13.4, -2.1, 1.75), (13.2, -2.0, 1.95)), (0.5, 1.0, (13.0, -0.6, 2.1), (13.0, -0.5, 2.5))],
    [(0.0, 0.4, "follow", "follow"), (0.4, 0.68, (-1.0, 0.0, 1.2), (-2.0, 1.5, 1.25)), (0.68, 1.0, (-0.9, -0.2, 1.0), (-1.2, -0.1, 1.02))],
    [(0.0, 1.0, (-2.8, 2.3, 1.7), (0.4, 0.5, 0.95))],
    [(0.0, 1.0, (-2.4, 2.6, 1.55), (-2.2, 5.0, 1.3))],
]

# croc path: swims right during scene 3 (after the hop), waits mid-river, swims back in scene 5
CROC_HOME = (2.0, -4.7)
MID = (13.2, -4.7)
BANK_STOP = (0.1, -4.55)


def croc_state(k, u, t):
    """(x, y, face_left)"""
    bob = 0.08 * math.sin(t * 2.2)
    if k < 3 or (k == 3 and u < 0.34):
        return CROC_HOME[0], CROC_HOME[1] + bob, True
    if k == 3:
        s = seg(u, 0.34, 0.97)
        return lerp(CROC_HOME[0] - 0.6, MID[0], s), MID[1] + bob, False
    if k == 4:
        return MID[0], MID[1] + bob, False
    if k == 5:
        s = seg(u, 0.0, 0.42)
        x = lerp(MID[0], BANK_STOP[0], s)
        return x, MID[1] + bob, True
    if k == 6:
        s = seg(u, 0.1, 1.0)
        return lerp(BANK_STOP[0], 9.0, s), MID[1] + bob, False
    return 12.0, MID[1] + bob, False


def monkey_state(k, u, t, cx0):
    """(x, y, rot, slot) the monkey's root position; he sits on the branch, hops onto the croc (k=3), rides, and leaps back (k=5)."""
    branch_pos = (-2.5, 4.2)
    if k < 3:
        return branch_pos[0], branch_pos[1] + 0.03 * math.sin(t * 3), 0.0
    if k == 3:
        hop = seg(u, 0.05, 0.32)
        cxp, cyp, _ = croc_state(3, u, t)
        on = (cxp - 0.5, cyp + 3.35)
        if hop < 1:
            x, y = arc(branch_pos, (CROC_HOME[0] - 1.1, CROC_HOME[1] + 3.35), hop, 2.2)
            return x, y, 0.0
        return on[0], on[1] + 0.07 * abs(math.sin(t * 5)), 0.0
    if k == 4:
        cxp, cyp, _ = croc_state(4, u, t)
        return cxp - 0.5, cyp + 3.35, 0.0
    if k == 5:
        cxp, cyp, _ = croc_state(5, u, t)
        if u < 0.4:
            return cxp - 0.5, cyp + 3.35, 0.0
        if u < 0.62:
            x, y = arc((BANK_STOP[0] - 0.5, BANK_STOP[1] + 3.35), branch_pos, seg(u, 0.44, 0.62), 2.6)
            return x, y, 0.0
        return branch_pos[0], branch_pos[1] + 0.2 * abs(math.sin(t * 9)) * (1 - seg(u, 0.85, 1.0)), 0.0
    return branch_pos[0], branch_pos[1] + 0.03 * math.sin(t * 3), 0.0


def cam_pose(k, u, t):
    cx_cy = None
    for (u0, u1, p0, p1) in shots[k]:
        if u0 - 1e-6 <= u <= u1 + 1e-6:
            uu = ease((u - u0) / max(1e-6, u1 - u0))
            if p0 == "follow":
                x, y, _ = croc_state(k, u, t)
                if k == 3:
                    return (lerp(x + 0.9, x + 1.0, 0.5), -1.3, 1.35)
                return (x - 0.9, -1.5, 1.35)
            return (lerp(p0[0], p1[0], uu), lerp(p0[1], p1[1], uu), lerp(p0[2], p1[2], uu))
    p = shots[k][-1][3]
    return p if p != "follow" else (0.0, 0.0, 1.0)


def apply_cam(cx, cy, zoom):
    for r_, p in LAYERS:
        z = zoom ** (0.55 + 0.45 * p)
        r_.location = (-cx * p * zoom, -cy * p * zoom, r_.location.z)
        r_.scale = (z, z, 1)


WIPES = [T(4)[0], T(6)[0]]          # cuts covered by a foliage wipe (0.9 s sweep centred on the cut)

TOSS_T = lambda t: (t * 0.42) % 1.0


def keyframe_layers(f):
    for r_, p in LAYERS:
        r_.keyframe_insert("location", frame=f); r_.keyframe_insert("scale", frame=f)


for f in range(1, NF + 1):
    t = (f - 1) / FPS
    k = 0
    for i in range(N):
        if t >= T(i)[0] - 1e-6:
            k = i
    a, b = T(k)
    u = min(1.0, max(0.0, (t - a) / max(0.2, (b - a))))
    cx, cy, zoom = cam_pose(k, u, t)
    apply_cam(cx, cy, zoom)
    keyframe_layers(f)
    # ambient motion: sparkles twinkle, vines and canopy sway, birds fly, water slides
    for i, s_ in enumerate(sparks):
        fade(s_, f, max(0.0, math.sin(t * 2.2 + i * 1.7)) ** 3 * 0.9)
    for i, v in enumerate(vines + near_vines):
        v.rotation_euler = (0, 0, 0.05 * math.sin(t * 1.3 + i)); v.keyframe_insert("rotation_euler", frame=f)
    canopy.rotation_euler = (0, 0, 0.012 * math.sin(t * 1.1)); canopy.keyframe_insert("rotation_euler", frame=f)
    for i, bd in enumerate(birds):
        bd[0].location = (-3 + i * 2.2 + 0.7 * t * 0.5 - 0.0, 5.0 + 0.7 * (i % 2) + 0.2 * math.sin(t * 1.6 + i), 0.2); bd[0].keyframe_insert("location", frame=f)
        _, w1, w2 = bd; ang = 0.7 * math.sin(t * 8 + i)
        w1.rotation_euler = (0, 0, ang); w2.rotation_euler = (0, 0, -ang); w1.keyframe_insert("rotation_euler", frame=f); w2.keyframe_insert("rotation_euler", frame=f)
    for i, bd in enumerate(birds_m):
        _, w1, w2 = bd; ang = 0.6 * math.sin(t * 6 + i)
        w1.rotation_euler = (0, 0, ang); w2.rotation_euler = (0, 0, -ang); w1.keyframe_insert("rotation_euler", frame=f); w2.keyframe_insert("rotation_euler", frame=f)
        bd[0].location = (k * 0 + i * 2.4 - 3 + 0.5 * t, 3.0 + 0.5 * (i % 2) + 0.15 * math.sin(t * 1.5 + i), 0.2); bd[0].keyframe_insert("location", frame=f)
    FW.location = (FW0[0] + 0.3 * math.sin(t * 0.9), FW0[1], FW0[2]); FW.keyframe_insert("location", frame=f)
    FW2.location = (FW20[0] - 0.4 * math.sin(t * 0.7 + 1), FW20[1], FW20[2]); FW2.keyframe_insert("location", frame=f)

    # ---------------- crocodile + monkey
    cxp, cyp, left = croc_state(k, u, t)
    C["root"].location = (cxp, cyp, 0.0); C["root"].scale = (-0.95 if left else 0.95, 0.95, 1)
    C["root"].keyframe_insert("location", frame=f); C["root"].keyframe_insert("scale", frame=f)
    jaw, brow = 0.0, 0.0
    toss = TOSS_T(t)
    if k == 0:
        jaw = 0.55 * (0.5 + 0.5 * math.sin(t * 4.0)) if u < 0.38 else 0.5 * seg(toss, 0.4, 0.6) * (1 - seg(toss, 0.65, 0.72)); brow = 0.12 if u < 0.38 else 0.0
    elif k == 2:
        jaw = 0.5 * seg(toss, 0.45, 0.62) * (1 - seg(toss, 0.68, 0.76)); brow = 0.0
    elif k == 4:
        jaw = 0.1 * (1 + math.sin(t * 10)) * (1 - seg(u, 0.4, 0.5)); brow = 0.28
    elif k == 5:
        jaw = 0.75 * seg(u, 0.62, 0.72); brow = -0.2 * seg(u, 0.62, 0.72)
    cr_pose(C, f, t, 0.3, jaw, brow)
    # the wife croc surfaces in scene 2 (last third)
    ws = seg(u, 0.55, 0.8) if k == 2 else (1.0 if k == 6 and u < 0.1 else 0.0)
    Wf["root"].location = (6.8, -5.0 + 1.0 * ws - 0.3 * (1 - ws), 0.0); Wf["root"].scale = (-0.62 * max(0.001, ws), 0.62 * max(0.001, ws), 1)
    Wf["root"].keyframe_insert("location", frame=f); Wf["root"].keyframe_insert("scale", frame=f)
    cr_pose(Wf, f, t, 0.9, 0.0, 0.32 * ws)

    mx, my, mr = monkey_state(k, u, t, cx)
    big = 0.95 if k in (0, 1, 2, 5, 6, 7) else 0.78
    sitting_on_croc = (k == 3 and u > 0.32) or k == 4 or (k == 5 and u < 0.42)
    M["root"].location = (mx, my, 0.8); M["root"].scale = (0.78 if sitting_on_croc else 0.95, 0.78 if sitting_on_croc else 0.95, 1)
    M["root"].keyframe_insert("location", frame=f); M["root"].keyframe_insert("scale", frame=f)
    look = (0.0, 0.0); slant = 0.0; raise_ = 0.0; mouth = 0.0; head = 0.0
    sh_r, el_r, sh_l, el_l = 0.15, -0.1, -0.15, 0.1
    if k == 0:
        tt = (u * 2.6) % 1.0
        sh_r = 1.9 * seg(tt, 0.0, 0.3) - 1.8 * seg(tt, 0.3, 0.5); look = (0.4, -0.6); mouth = 0.3 if tt > 0.3 else 0.0; slant = 0.1
    elif k == 1:
        look = (-0.7, 0.5) if u > 0.35 else (0.0, 0.0); sh_r = -0.5 - 0.6 * seg(u, 0.1, 0.3); el_r = -2.2 * seg(u, 0.1, 0.3); raise_ = 0.12 * seg(u, 0.5, 0.7); head = -0.12 * seg(u, 0.1, 0.4)
        mouth = 0.0; slant = -0.1
    elif k == 2:
        tt = (u * 4.6) % 1.0
        sh_r = 1.9 * seg(tt, 0.0, 0.3) - 1.8 * seg(tt, 0.3, 0.5); look = (0.4, -0.6); mouth = 0.4 if tt > 0.3 else 0.1
    elif k == 3:
        sh_r = 0.5 * math.sin(t * 5); sh_l = -0.5 * math.sin(t * 5); mouth = 0.35; look = (0.5, 0.0); raise_ = 0.1
    elif k == 4:
        oh = seg(u, 0.52, 0.64)
        sh_r = lerp(0.1, -2.4, oh); sh_l = lerp(-0.1, 2.4, oh); el_r = 2.2 * oh; el_l = -2.2 * oh
        raise_ = 0.35 * oh; slant = -0.35 * oh; mouth = (0.9 * oh) * (0.7 + 0.3 * abs(math.sin(t * 7))); head = 0.1 * math.sin(t * 8) * oh
        look = (0.0, 0.2) if oh < 0.5 else (0.5, 0.2)
    elif k == 5:
        lp = seg(u, 0.44, 0.62)
        sh_r = 2.2 * seg(u, 0.3, 0.42) * (1 - seg(u, 0.9, 1)); sh_l = -0.3 * abs(math.sin(t * 10)) * seg(u, 0.62, 0.7)
        mouth = 0.9 * seg(u, 0.64, 0.7) * (0.6 + 0.4 * abs(math.sin(t * 9))); look = (0.2, -0.4); slant = 0.2 * seg(u, 0.64, 0.7)
    elif k == 6:
        sh_r = -1.6 + 0.12 * math.sin(t * 3); el_r = -1.6; mouth = 0.2 * (1 + math.sin(t * 3)) * 0.5; look = (0.6, 0.0)
    elif k == 7:
        sh_r = 2.4 + 0.4 * math.sin(t * 7); el_r = 0.3 * math.sin(t * 7); mouth = 0.4; look = (0.0, 0.0); raise_ = 0.1
    mk_idle(M, t, f, 0.4, look)
    mk_face(M, f, slant, raise_, mouth, head, t)
    mk_arm(M, "r", f, sh_r, el_r); mk_arm(M, "l", f, sh_l, el_l)
    # fruit: tossed in scenes 0 and 2
    ft = None
    if k == 0 and u >= 0.38:
        tt = ((u - 0.38) / 0.62 * 2.0) % 1.0
        if 0.3 < tt < 0.78:
            ft = arc((-1.5, 5.2), (CROC_HOME[0] + 0.2, -3.5), (tt - 0.3) / 0.48, 3.0)
    if k == 2 and u < 0.6:
        tt = (u * 4.6) % 1.0
        if 0.3 < tt < 0.78:
            ft = arc((-1.5, 5.2), (CROC_HOME[0] + 0.2, -3.5), (tt - 0.3) / 0.48, 3.0)
    if k == 6 or k == 7:
        ft = (-1.2 + 0.15 * math.sin(t * 3), 4.9 + 0.1 * math.sin(t * 3)) if k == 6 else None
    fruit.location = (ft[0], ft[1], 1.0) if ft else (0, 0, 1.0)
    fruit.scale = (fruit.scale[0], fruit.scale[1], 1)
    fruit.hide_render = ft is None
    fruit.keyframe_insert("location", frame=f); fruit.keyframe_insert("hide_render", frame=f)
    # ripples around the swimmers
    for i, r_ in enumerate(rip):
        ph = (t * 0.7 + i / 3.0) % 1.0
        s_ = 0.4 + 1.9 * ph
        ox = cxp + (-2.4 if left else 2.4) * 0.95
        for j, o in enumerate(r_):
            o.location = (ox, cyp - 0.35, o.location.z); o.scale = (s_ * (1 - 0.1 * j), s_ * (1 - 0.1 * j), 1)
            o.keyframe_insert("location", frame=f); o.keyframe_insert("scale", frame=f)
        fade(r_[0], f, 0.7 * (1 - ph)); fade(r_[1], f, 0.9 * (1 - ph) if ph < 0.99 else 0.0)
    for i, r_ in enumerate(wripple):
        ph = (t * 0.6 + i / 2.0) % 1.0
        s_ = 0.5 + 1.3 * ph
        wv = 6.8
        for j, o in enumerate(r_):
            o.location = (wv, -4.85, o.location.z); o.scale = (s_ * (1 - 0.1 * j), s_ * (1 - 0.1 * j), 1)
            o.keyframe_insert("location", frame=f); o.keyframe_insert("scale", frame=f)
        a_ = 0.6 * (1 - ph) * (1.0 if (k == 2 and u > 0.55) else 0.0)
        fade(r_[0], f, a_); fade(r_[1], f, a_ * 1.2 if a_ else 0.0)
    # splash drops when the monkey lands in scene 3 (hop) and when the croc shuts its jaws
    sp = seg(u, 0.28, 0.4) if k == 3 else 0.0
    for i, d in enumerate(splash):
        ang = math.pi * (0.2 + 0.6 * i / 7)
        pp = (u - 0.3) / 0.12 if k == 3 else 2.0
        on = 0 < pp < 1
        d.location = (CROC_HOME[0] - 0.8 + 1.4 * math.cos(ang) * pp, CROC_HOME[1] + 0.2 + 1.6 * math.sin(ang) * math.sin(math.pi * pp) * 1.2, 0.9)
        d.keyframe_insert("location", frame=f); fade(d, f, 0.9 if on else 0.0)
    # foliage wipes: camera-parented leaves sweep across the cuts; the golden grade rises in scene 6
    wx = 40.0
    for tc in WIPES:
        if tc - 0.45 <= t <= tc + 0.45:
            wx = lerp(14.0, -14.0, (t - (tc - 0.45)) / 0.9)
    wipe.location = (wx, 0, 35); wipe.keyframe_insert("location", frame=f)
    gold = 0.0
    if k == 6:
        gold = 0.22 * seg(u, 0.1, 0.9)
    elif k == 7:
        gold = 0.22
    fade(GOLD, f, gold)
    K(cam_root, f, loc=(0, 0, 0))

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
