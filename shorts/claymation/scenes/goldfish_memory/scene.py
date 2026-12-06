"""Claymation of "Do goldfish really forget in 3 seconds?" (plan data/plans/2026-12-06.json): the COMPLETE Short, authored for the narration timeline (env CLAY_TIMELINE = timeline.json from compose._voice_track).

Shots (cut at the narration scene starts):
  0  tank: a clay goldfish swims; cut to a stopwatch that ticks three times, then a red cross squashes onto it ("that's a myth")
  1  table: thought bubble, magnifier and clock pop up as the intro names them
  2  a tower of clay "studies" is stacked by hand
  3  tank: a signal lamp lights over three "days"; the fish learns to turn away earlier each time
  4  faces: the fish picks the happy face card, then rides a toy car that steers around a cone
  5  calendar: rows of day blocks fill up (days, weeks, months)
  6  PR: the fish on a podium with a megaphone and a "?" bubble
  7  comments: speech bubbles and a big "?" ("which myth next")
  8  outro: heart, share bubble and bell bounce around a waving fish
Run (bpy module): CLAY_TIMELINE=timeline.json python scene.py -- --res 540 960 --samples 10 --out frames [--still F] [--range A B]
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "..", ".claude", "skills", "blender-claymation", "scripts"))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
from claylib import *  # noqa: E402,F403
import props as P  # noqa: E402
from props import mat, fr, pop_in, hide, bounce  # noqa: E402

TL = json.load(open(os.environ["CLAY_TIMELINE"]))["timeline"]
OPTS = cli("goldfish")
N = len(TL)
T = lambda i: (TL[i][0], TL[i][1])
END = TL[-1][1] + 0.3 if TL[-1][1] > TL[-2][1] else TL[-1][1]
NF = int(math.ceil(END * FPS)) + 1
reset()
sc = setup_render(res=OPTS["res"], samples=OPTS["samples"], frames=NF)
sc.view_settings.exposure = -1.35
world((0.55, 0.50, 0.45), 0.25)

STATIONS = {"tank": 0.0, "table": 0.8, "tower": 1.6, "faces": 2.4, "cal": 3.2, "pr": 4.0, "com": 4.8, "out": 5.6}
WALLS = {"tank": ((0.80, 0.88, 0.84), (0.55, 0.40, 0.28)), "table": ((0.93, 0.84, 0.70), (0.25, 0.42, 0.32)), "tower": ((0.88, 0.80, 0.90), (0.30, 0.34, 0.50)),
         "faces": ((0.78, 0.86, 0.93), (0.60, 0.42, 0.28)), "cal": ((0.95, 0.88, 0.66), (0.28, 0.32, 0.45)), "pr": ((0.93, 0.78, 0.74), (0.30, 0.34, 0.50)),
         "com": ((0.80, 0.88, 0.76), (0.55, 0.38, 0.30)), "out": ((0.95, 0.84, 0.62), (0.25, 0.42, 0.32))}
for nm, sx in STATIONS.items():
    P.station(nm, sx, *WALLS[nm])
TX = STATIONS["tank"]
weeds = P.tank(TX)
fishr, tailp = P.fish("fish")
lamp_base = cylinder("lamp_base", 0.006, 0.01, (TX + 0.058, -0.012, 0.145), 24, mat("grey"))
lamp = sphere("lamp", 0.0085, (TX + 0.058, -0.012, 0.158), mat=P.cm("lampclay", (0.9, 0.85, 0.5)), lumpy=0.0004)
lamp_light = point_light("lamplight", (TX + 0.05, -0.04, 0.15), 0.0, radius=0.004, color=(1.0, 0.85, 0.4))

# shot 0b / 1: table props
SX = STATIONS["table"]
bubble = P.speech_bubble("bub", (SX - 0.055, 0.0, 0.05))
mag = P.magnifier("mag", (SX, 0.0, 0.056))
cd, crg, chp, chd = P.clock("clock2", (SX + 0.058, 0.0, 0.05))
sw_d, sw_r, sw_hp, sw_h = P.clock("stopwatch", (SX, 0.0, 0.042), 0.03)
crown = cylinder("crown", 0.005, 0.008, (SX, 0.0, 0.076), 20, mat("grey"))
cross = [cylinder("crossa", 0.005, 0.09, (SX, -0.012, 0.045), 20, mat("red"), rot=(0, math.radians(45), 0)), cylinder("crossb", 0.005, 0.09, (SX, -0.012, 0.045), 20, mat("red"), rot=(0, math.radians(-45), 0))]
for o in cross:
    smooth(o)
# shot 2: tower of studies
TWX = STATIONS["tower"]
rnd = Boil(11).r
slab_m = [P.cm(f"slab{i}", c) for i, c in enumerate(((0.85, 0.35, 0.25), (0.25, 0.5, 0.78), (0.93, 0.72, 0.15), (0.35, 0.65, 0.4), (0.7, 0.4, 0.7)))]
slabs = [rounded_box(f"study{k}", (0.05, 0.036, 0.0028), (TWX + rnd.uniform(-0.003, 0.003), rnd.uniform(-0.002, 0.002), 0.0015 + k * 0.0031), 0.0008, slab_m[k % 5], rot=(0, 0, rnd.uniform(-0.12, 0.12))) for k in range(40)]
lamp_glow = emissive("lampglow", (1.0, 0.85, 0.35), 25.0)
# shot 4: faces + car
FX_ = STATIONS["faces"]
happy = P.face_card("happy", (FX_ - 0.04, 0.02, 0.05), True, "yellow")
sad = P.face_card("sad", (FX_ + 0.04, 0.02, 0.05), False, "blue")
fishb, tailb = P.fish("fish_b")
cone = bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.012, depth=0.03, location=(FX_ + 0.0, -0.005, 0.015))
cone = bpy.context.active_object; assign(cone, mat("red")); smooth(cone)
carroot, carparts = P.car("car", (FX_, -0.02, 0.0))
fishc, tailc = P.fish("fish_c", 0.62)
fishc.location = (FX_ - 0.004, -0.02, 0.034)        # world position first, then parent (parent() keeps the world position)
parent(fishc, carroot)
# shot 5: calendar blocks
CX = STATIONS["cal"]
blocks = []
cols = [mat("orange2"), mat("blue"), mat("green"), mat("pink"), mat("yellow")]
for row in range(3):
    for col in range(10):
        blocks.append(rounded_box(f"day{row}_{col}", (0.0125, 0.012, 0.012), (CX - 0.0675 + col * 0.015, 0.0, 0.007 + row * 0.0145), 0.002, cols[(row + col) % 5], lumpy=0.0003))
fishd, taild = P.fish("fish_d", 0.9)
fishd.location = (CX, 0.04, 0.095)
# shot 6: PR
PX = STATIONS["pr"]
pod = P.podium("pod", (PX, 0.0, 0.015))
fishp, tailpp = P.fish("fish_p", 0.9)
fishp.location = (PX - 0.002, 0.0, 0.052)
mega = P.megaphone("mega", (PX + 0.036, -0.012, 0.045))
pbub = P.speech_bubble("pbub", (PX - 0.045, 0.01, 0.1), dots=0)
pq = P.question_mark("pq", (PX - 0.045, 0.0, 0.1), 0.9)
# shot 7: comments
KX = STATIONS["com"]
cb = [P.speech_bubble("c1", (KX - 0.045, 0.0, 0.05)), P.speech_bubble("c2", (KX + 0.045, 0.0, 0.07), 2), P.speech_bubble("c3", (KX - 0.01, 0.0, 0.025), 3)]
bigq = P.question_mark("bigq", (KX, 0.01, 0.1), 2.2, "purple")
# shot 8: outro
OX = STATIONS["out"]
fisho, tailo = P.fish("fish_o", 1.15)
fisho.location = (OX, 0.0, 0.035)
hrt = P.heart("hrt", (OX - 0.052, -0.01, 0.07), 1.2)
shr = P.speech_bubble("shr", (OX + 0.0, -0.01, 0.1), 3)
bl = P.bell("bell", (OX + 0.052, -0.01, 0.07))
belpiv = empty("bellpiv", (OX + 0.052, -0.01, 0.085))
for o in bl:
    parent(o, belpiv)

# ------------------------------------------------------------------ lights, camera, cuts
key_l = area_light("key", (-0.25, -0.35, 0.34), (0, 0, 0.05), 11, 0.35, (1.0, 0.95, 0.88))
fill_l = area_light("fill", (0.35, -0.3, 0.15), (0, 0, 0.05), 2.2, 0.5, (0.75, 0.85, 1.0))
rim_l = area_light("rim", (0.0, 0.3, 0.3), (0, 0, 0.05), 5, 0.3, (1.0, 0.92, 0.8))
cam = camera((0, -0.5, 0.083), (0, 0, 0.078), lens=50, fstop=6.0, focus=0.5)
b1 = T(0)[0] + (T(0)[1] - T(0)[0]) * 0.55
SHOTS = [(0.0, b1, "tank", (0, -0.5, 0.083), 0.078), (b1, T(1)[0], "table", (0, -0.40, 0.055), 0.045), (T(1)[0], T(2)[0], "table", (0, -0.42, 0.065), 0.052),
         (T(2)[0], T(3)[0], "tower", (0, -0.5, 0.085), 0.075), (T(3)[0], T(4)[0], "tank", (0, -0.5, 0.083), 0.078), (T(4)[0], T(5)[0], "faces", (0, -0.42, 0.055), 0.04),
         (T(5)[0], T(6)[0], "cal", (0, -0.46, 0.06), 0.045), (T(6)[0], T(7)[0], "pr", (0, -0.42, 0.06), 0.05), (T(7)[0], T(8)[0], "com", (0, -0.42, 0.06), 0.05), (T(8)[0], END, "out", (0, -0.42, 0.06), 0.05)]
for (a, b, st, off, tz) in SHOTS:
    sx = STATIONS[st]
    f = fr(a) if a > 0 else 1
    for ob, o, tg in ((cam, off, (0, 0, tz)), (key_l, (-0.25, -0.35, 0.34), (0, 0, 0.05)), (fill_l, (0.35, -0.3, 0.15), (0, 0, 0.05)), (rim_l, (0.0, 0.3, 0.3), (0, 0, 0.05))):
        ob.location = (sx + o[0], o[1], o[2])
        look_at(ob, (sx + tg[0], tg[1], tg[2]))
        ob.keyframe_insert("location", frame=f)
        ob.keyframe_insert("rotation_euler", frame=f)
        if ob is cam:
            cam.data.dof.focus_distance = abs(o[1])
            cam.data.dof.keyframe_insert("focus_distance", frame=f)

# ------------------------------------------------------------------ animation (every frame keyed, then held: stop motion on twos)
boil = Boil(3, amp=0.0002, rot=0.006)
S0END, S3A, S3B = b1 + (T(0)[1] - b1) * 0.05, T(3)[0], T(3)[1]


def fish_state(t):
    """Tank fish: cruise in shot 0; in shot 3 three 'days', turning away from the lamp earlier each time. Returns (x, z, yaw, tail_deg)."""
    if t < T(0)[1]:
        u = t / max(0.1, b1)
        return (lerp(-0.045, 0.04, min(1, u)), 0.095 + 0.006 * math.sin(t * 2.2), 0.0, 22 * math.sin(t * 9))
    if t < S3A:
        return (0.04, 0.095, 0.0, 0.0)
    cyc = (S3B - S3A) / 3
    k = min(2, int((t - S3A) / cyc))
    u = ((t - S3A) - k * cyc) / cyc
    reach, start, z = (0.052, 0.036, 0.004)[k], -0.045, 0.1 + 0.005 * math.sin(t * 2.0)
    if u < 0.45:
        return (lerp(start, reach, ease(u / 0.45)), z, 0.0, 22 * math.sin(t * 9))
    if u < 0.55:
        w = (u - 0.45) / 0.1
        return (reach - ((0.006 * math.sin(math.pi * w)) if k == 0 else 0.0), z, math.pi * ease(w), 10 * math.sin(t * 20))
    return (lerp(reach, start, ease((u - 0.55) / 0.45)), z, math.pi, 22 * math.sin(t * 9))


def keyfish(root, piv, f, x, y, z, yaw, tail, vis=1.0, s=1.0):
    flip = yaw > math.pi / 2
    key(root, f, loc=(x, y, z), rot=(0, 0, (yaw - math.pi) if flip else yaw), scale=((-1.0 if flip else 1.0) * vis * s, vis * s, vis * s))
    piv.rotation_euler = (0, 0, math.radians(tail)); piv.keyframe_insert("rotation_euler", frame=f)


for f in range(1, NF + 1):
    t = (f - 1) / FPS
    in_tank = t < b1 or S3A <= t < T(4)[0]
    x, z, yaw, tail = fish_state(t)
    b = boil.v()
    keyfish(fishr, tailp, f, TX + max(-0.058, min(0.058, x)) + b.x, b.y, z, yaw, tail, 1.0 if in_tank else 1e-4)
    for i, (w, x0, z0) in enumerate(weeds):
        w.location = (x0 + 0.0025 * math.sin(t * 1.6 + i), w.location.y, z0); w.keyframe_insert("location", frame=f)
    glow = 0.0
    if S3A <= t < S3B:
        cyc = (S3B - S3A) / 3
        glow = 1.0 if 0.12 < ((t - S3A) % cyc) / cyc < 0.62 else 0.0
    lamp_light.data.energy = 0.45 * glow; lamp_light.data.keyframe_insert("energy", frame=f)
    lamp.scale = (1 + 0.12 * glow,) * 3; lamp.keyframe_insert("scale", frame=f)
    key_l.data.energy = 11 * (1 + boil.r.uniform(-0.012, 0.012)); key_l.data.keyframe_insert("energy", frame=f)
    # shot 4 fish b (picks the happy face), car and its rider; shot 7/8 fish wiggle
    s4a, s4b = T(4)
    u4 = (t - s4a) / max(0.1, s4b - s4a)
    in4 = s4a <= t < s4b
    fb_vis = in4 and u4 < 0.5
    px = FX_ + lerp(0.0, -0.018, ease(min(1, max(0, (u4 - 0.12) / 0.2)))) if u4 < 0.5 else FX_
    keyfish(fishb, tailb, f, px, -0.012 + (0.004 * math.sin(t * 7) if fb_vis else 0), 0.03 + 0.004 * math.sin(t * 3), 0.0, 20 * math.sin(t * 9), 1.0 if fb_vis else 1e-4)
    # the car (with its rider) drives left to right, steering around the cone
    cu = min(1, max(0, (u4 - 0.55) / 0.42))
    cvis = 1.0 if in4 and u4 >= 0.52 else 1e-4
    cx = FX_ + lerp(-0.075, 0.075, cu)
    cy = -0.02 - 0.03 * math.sin(math.pi * min(1, max(0, (cu - 0.3) / 0.4)))
    key(carroot, f, loc=(cx, cy, 0.0), rot=(0, 0, 0.35 * math.cos(math.pi * min(1, max(0, (cu - 0.3) / 0.4))) * -1 if 0.3 < cu < 0.7 else 0), scale=(cvis,) * 3)
    tailc.rotation_euler = (0, 0, math.radians(15 * math.sin(t * 8))); tailc.keyframe_insert("rotation_euler", frame=f)
    keyfish(fishd, taild, f, CX, 0.04, 0.095, 0.0, 20 * math.sin(t * 8), 1.0 if T(5)[0] <= t < T(6)[0] else 1e-4, 0.9)
    keyfish(fishp, tailpp, f, PX - 0.002, 0.0, 0.052, 0.0, 12 * math.sin(t * 6), 1.0 if T(6)[0] <= t < T(7)[0] else 1e-4, 0.9)
    bh = 0.006 * abs(math.sin(t * 4.5)) if T(8)[0] <= t else 0.0
    keyfish(fisho, tailo, f, OX, 0.0, 0.035 + bh, 0.0, 25 * math.sin(t * 9), 1.0 if T(8)[0] <= t else 1e-4, 1.15)
    belpiv.rotation_euler = (0, math.radians(22 * math.sin(t * 6)) if T(8)[0] + 1.4 <= t else 0.0, 0); belpiv.keyframe_insert("rotation_euler", frame=f)

# tank props are hidden/shown with their shots via pop_in; stopwatch + cross (shot 0b)
for o in (sw_d, sw_r, crown):
    pop_in(o, b1 + 0.05, dur=0.4)
tick_t = [b1 + 0.7 + k * 0.5 for k in range(3)]
for f in range(1, NF + 1):
    t = (f - 1) / FPS
    key(sw_hp, f, rot=(0, math.radians(sum(120 for tt in tick_t if t >= tt)), 0), scale=(1, 1, 1) if b1 <= t < T(1)[0] else (1e-4, 1e-4, 1e-4))
cross_t = T(0)[1] - 0.9
for o in cross:
    f0 = fr(cross_t)
    key(o, 1, scale=(1e-4, 1e-4, 1e-4))
    key(o, f0 - 1, scale=(1e-4, 1e-4, 1e-4), loc=(SX, -0.012, 0.16))
    for i in range(0, 5):
        key(o, f0 + i, scale=(1, 1, 1), loc=(SX, -0.012, lerp(0.16, 0.045, ease(i / 4) ** 1.4)))
    for i in range(0, 6):
        s = 1 - 0.1 * math.sin(math.pi * i / 5)
        key(o, f0 + 5 + i, scale=(1 + (1 - s) * 1.5, 1 + (1 - s) * 1.5, s), loc=(SX, -0.012, 0.045))
    key(o, f0 + 11, scale=(1, 1, 1), loc=(SX, -0.012, 0.045))
for o in (sw_d, sw_r, crown, sw_hp, sw_h, *cross):                    # hidden again when the intro starts
    key(o, fr(T(1)[0]), scale=(1e-4, 1e-4, 1e-4))

# shot 1: three props pop as the intro names them
s2a, s2b = T(1)
for objs, t0 in (([*bubble], s2a + 0.3), ([*mag], s2a + 0.3 + (s2b - s2a) * 0.3), ([cd, crg, chp, chd], s2a + 0.3 + (s2b - s2a) * 0.62)):
    for o in objs:
        pop_in(o, t0, dur=0.5, rise=0.02)
# shot 2: stack the tower
s3a, s3b = T(2)
for k, s_ in enumerate(slabs):
    t0 = s3a + 0.4 + k * (s3b - s3a - 1.2) / len(slabs)
    base, f0 = s_.location.copy(), fr(t0)
    key(s_, 1, scale=(1e-4, 1e-4, 1e-4))
    key(s_, max(1, f0 - 1), scale=(1e-4, 1e-4, 1e-4), loc=(base.x, base.y, base.z + 0.04))
    key(s_, f0, scale=(1, 1, 1), loc=(base.x, base.y, base.z + 0.02))
    key(s_, f0 + 1, scale=(1.04, 1.04, 0.7), loc=base)
    key(s_, f0 + 2, scale=(1, 1, 1), loc=base)
# shot 4: face cards pop; the happy card hops when chosen; cone and toy car appear
s4a, s4b = T(4)
for o in happy + sad:
    pop_in(o, s4a + 0.3, dur=0.45, rise=0.02)
for o in (cone,):
    pop_in(o, s4a + (s4b - s4a) * 0.5, dur=0.4, rise=0.02)
# shot 5: day blocks fill row by row
s5a, s5b = T(5)
for k, o in enumerate(blocks):
    pop_in(o, s5a + 0.4 + k * (s5b - s5a - 1.2) / len(blocks), dur=0.3, rise=0.015)
# shot 6: podium, megaphone, bubble and "?"
s6a, s6b = T(6)
for o in pod:
    pop_in(o, s6a + 0.2, dur=0.4, rise=0.02)
for o in mega:
    pop_in(o, s6a + 1.0, dur=0.4, rise=0.015)
for o in [*pbub, *pq]:
    pop_in(o, s6a + 1.8, dur=0.5, rise=0.02)
# shot 7: comment bubbles then the big "?"
s7a, s7b = T(7)
for k, grp in enumerate(cb):
    for o in grp:
        pop_in(o, s7a + 0.2 + k * 0.5, dur=0.4, rise=0.015)
for o in bigq:
    pop_in(o, s7a + 1.6, dur=0.5, rise=0.03)
# shot 8: outro icons pop and bounce
s8a = T(8)[0]
for k, grp in enumerate((hrt, shr, bl)):
    for o in grp:
        pop_in(o, s8a + 0.4 + k * 0.5, dur=0.45, rise=0.02)
constant_interp()
run(sc, OPTS)
