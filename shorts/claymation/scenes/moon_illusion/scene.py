"""Claymation of "The giant moon is not bigger" (supermoon and the moon illusion), 8 Dec 2026, authored for the narration timeline (env CLAY_TIMELINE).

Shots (cut at the narration scene starts):
  0  a big clay Moon rises behind three clay hills                     1  three props pop: a Moon, a small Earth with a ring, a brain
  2  the Moon swings from far to near on its orbit ring and grows about 14 percent
  3  two identical moons, one low among trees and one high; a ruler slides across both: the same width
  4  a Moon behind a row of trees looks huge; a "?" pops               5  the Moon seems to swell next to the trees and shrinks back: the brain guesses
  6  a brain with sparkles under a small Moon                           7  comments question   8  outro
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "..", ".claude", "skills", "blender-claymation", "scripts"))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
from claylib import *  # noqa: E402,F403
import props as P  # noqa: E402
import shots as S  # noqa: E402
from props import mat, fr, pop_in, bounce  # noqa: E402

TL, T, END, NF, OPTS, sc = S.begin("moonillusion")
ORDER = ["hook", "intro", "near", "same", "trees", "idea", "lesson", "com", "out"]
WALLS = {"hook": ((0.45, 0.50, 0.70), (0.30, 0.40, 0.32)), "intro": ((0.93, 0.84, 0.70), (0.25, 0.42, 0.32)), "near": ((0.30, 0.34, 0.55), (0.25, 0.28, 0.45)),
         "same": ((0.40, 0.46, 0.68), (0.30, 0.40, 0.32)), "trees": ((0.45, 0.50, 0.72), (0.30, 0.40, 0.32)), "idea": ((0.50, 0.54, 0.74), (0.28, 0.38, 0.30)),
         "lesson": ((0.86, 0.90, 0.80), (0.25, 0.42, 0.32)), "com": ((0.80, 0.88, 0.76), (0.55, 0.38, 0.30)), "out": ((0.95, 0.84, 0.62), (0.25, 0.42, 0.32))}
ST = S.stations(ORDER, WALLS)


def group(name, parts, center):
    r = empty(name, center)
    bpy.context.view_layer.update()
    for o in parts:
        parent(o, r)
    return r


def hills(prefix, x, z0=0.0):
    return [sphere(f"{prefix}{k}", r, (x + dx, -0.02 - 0.004 * k, z0 + dz), (1.5, 1, 0.8), mat(c), lumpy=0.0012, seed=k + 3) for k, (dx, dz, r, c) in enumerate(((-0.08, 0.0, 0.05, "green"), (0.0, -0.005, 0.06, "green"), (0.085, 0.0, 0.05, "green")))]


# shot 0: moon rises behind hills
HX = ST["hook"]
moon0 = P.moon("m0", (HX, 0.03, 0.0), 0.05)
gm0 = group("gm0", moon0, (HX, 0.03, 0.0))
hills0 = hills("h0", HX)
# shot 1
IX = ST["intro"]
i_moon = P.moon("im", (IX - 0.055, 0.0, 0.045), 0.024)
i_pr, i_pl = P.planet("ip", (IX + 0.005, 0.0, 0.045), 0.02)
i_ring = P.ring_segments("ir", (IX + 0.005, 0.0, 0.045), 0.032, 14, 0.0025, "yellow")
i_br = P.brain("ib", (IX + 0.06, 0.0, 0.045), 1.0)
# shot 2: earth, orbit ring, moon far -> near
NX = ST["near"]
e2r, earth2 = P.planet("e2", (NX - 0.05, 0.0, 0.05), 0.025)
ring2 = P.ring_segments("r2", (NX - 0.05, 0.0, 0.05), 0.07, 24, 0.0022, "yellow")
moon2 = P.moon("m2", (NX + 0.055, 0.0, 0.05), 0.02)
gm2 = group("gm2", moon2, (NX + 0.055, 0.0, 0.05))
# shot 3: two identical moons and a ruler
SX = ST["same"]
trees3 = [o for k in range(3) for o in P.tree(f"t3{k}", (SX - 0.09 + k * 0.022, -0.01, 0.0), 0.045 + 0.01 * (k % 2))]
moonL = P.moon("ml", (SX - 0.045, 0.0, 0.055), 0.03)
moonH = P.moon("mh", (SX + 0.05, 0.0, 0.055), 0.03)
rul = P.ruler("ru", (SX, -0.03, 0.1), 0.065)
grul = group("grul", rul, (SX, -0.03, 0.1))
# shot 4: moon behind trees
RX = ST["trees"]
moon4 = P.moon("m4", (RX, 0.03, 0.06), 0.05)
gm4 = group("gm4", moon4, (RX, 0.03, 0.06))
trees4 = [o for k in range(7) for o in P.tree(f"t4{k}", (RX - 0.09 + k * 0.03, -0.015 - 0.003 * (k % 2), 0.0), 0.05 + 0.012 * ((k * 3) % 3))]
q4 = P.question_mark("q4", (RX + 0.07, 0.0, 0.12), 1.2)
# shot 5: swell and shrink
WX = ST["idea"]
moon5 = P.moon("m5", (WX, 0.03, 0.06), 0.04)
gm5 = group("gm5", moon5, (WX, 0.03, 0.06))
trees5 = [o for k in range(5) for o in P.tree(f"t5{k}", (WX - 0.07 + k * 0.035, -0.015, 0.0), 0.05 + 0.012 * (k % 2))]
br5 = P.brain("b5", (WX + 0.075, 0.0, 0.11), 0.8)
rul5 = P.ruler("r5", (WX, -0.03, 0.125), 0.09)
# shot 6
LX = ST["lesson"]
br6 = P.brain("b6", (LX, 0.0, 0.05), 1.6)
gbr6 = group("gbr6", br6, (LX, 0.0, 0.05))
moon6 = P.moon("m6", (LX + 0.06, 0.0, 0.1), 0.016)
spark = [sphere(f"sp{k}", 0.0035, (LX, 0.0, 0.05), mat=mat("yellow"), segs=12, rings=6) for k in range(6)]
S.comments(ST["com"], T(7)[0])
outro_tick = S.outro(ST["out"], T(8)[0])
moon_o = P.moon("mo", (ST["out"], 0.0, 0.03), 0.03)

key_l, cam = S.rig([(0.0, "hook", (0, -0.44, 0.07), 0.06), (T(1)[0], "intro", (0, -0.36, 0.055), 0.045), (T(2)[0], "near", (0, -0.42, 0.06), 0.05),
                    (T(3)[0], "same", (0, -0.42, 0.06), 0.06), (T(4)[0], "trees", (0, -0.44, 0.07), 0.07), (T(5)[0], "idea", (0, -0.44, 0.07), 0.07),
                    (T(6)[0], "lesson", (0, -0.40, 0.065), 0.06), (T(7)[0], "com", (0, -0.42, 0.06), 0.05), (T(8)[0], "out", (0, -0.42, 0.06), 0.05)], ST)
boil = Boil(3, amp=0.0002, rot=0.006)
s = [T(i) for i in range(9)]

for o in moon0 + hills0:
    pop_in(o, s[0][0] + 0.05, dur=0.3)
for k, grp in enumerate((i_moon, i_pl + i_ring, i_br)):
    for o in grp:
        pop_in(o, s[1][0] + 0.3 + k * (s[1][1] - s[1][0]) * 0.3, dur=0.45, rise=0.02)
for o in earth2 + ring2 + moon2:
    pop_in(o, s[2][0] + 0.1, dur=0.4, rise=0.02)
for o in trees3 + moonL + moonH + rul:
    pop_in(o, s[3][0] + 0.2, dur=0.4, rise=0.02)
for o in moon4 + trees4:
    pop_in(o, s[4][0] + 0.1, dur=0.4, rise=0.02)
for o in q4:
    pop_in(o, s[4][0] + (s[4][1] - s[4][0]) * 0.5, dur=0.5, rise=0.03)
for o in moon5 + trees5 + br5 + rul5:
    pop_in(o, s[5][0] + 0.2, dur=0.4, rise=0.02)
for o in br6 + moon6:
    pop_in(o, s[6][0] + 0.2, dur=0.45, rise=0.02)
for o in moon_o:
    pop_in(o, s[8][0] + 0.2, dur=0.5, rise=0.02)

for f in range(1, NF + 1):
    t = (f - 1) / FPS
    b = boil.v()
    # shot 0: the moon rises behind the hills
    if s[0][0] <= t < s[1][0]:
        u = (t - s[0][0]) / max(0.1, s[1][0] - s[0][0])
        key(gm0, f, loc=(HX, 0.03, 0.0 + 0.075 * seg(u, 0.1, 0.9)))
    # shot 2: the moon goes from far to near and grows 14 percent
    if s[2][0] <= t < s[3][0]:
        u = (t - s[2][0]) / max(0.1, s[3][0] - s[2][0])
        w = seg(u, 0.25, 0.75)
        d = lerp(0.098, 0.082, w)
        a = 0.7 * math.sin(t * 1.2) * (1 - w)
        key(gm2, f, loc=(NX - 0.05 + d * math.cos(a), 0.0, 0.05 + d * math.sin(a) * 0.4), scale=(1.0 * lerp(0.88, 1.0, w),) * 3)
    # shot 3: the ruler slides from one moon to the other
    if s[3][0] <= t < s[4][0]:
        u = (t - s[3][0]) / max(0.1, s[4][0] - s[3][0])
        k = seg(u, 0.3, 0.7)
        key(grul, f, loc=(lerp(SX - 0.045, SX + 0.05, k), -0.03, 0.1 + 0.004 * math.sin(t * 6)))
    # shot 4: the moon looks huge (small bob)
    if s[4][0] <= t < s[5][0]:
        key(gm4, f, loc=(RX, 0.03, 0.06 + 0.003 * math.sin(t * 2.0)))
    # shot 5: the moon swells next to the trees and shrinks back
    if s[5][0] <= t < s[6][0]:
        u = (t - s[5][0]) / max(0.1, s[6][0] - s[5][0])
        sw = 1.0 + 0.3 * math.sin(math.pi * min(1, seg(u, 0.2, 0.8)))
        key(gm5, f, loc=(WX, 0.03, 0.06), scale=(sw,) * 3)
    # shot 6: sparkles orbit the brain
    if s[6][0] <= t < s[7][0]:
        for k, o in enumerate(spark):
            a = t * 1.8 + k * 1.05
            key(o, f, loc=(LX + 0.045 * math.cos(a), -0.012, 0.05 + 0.035 * math.sin(a)), scale=(1, 1, 1))
        key(gbr6, f, loc=(LX, 0.0, 0.05 + 0.004 * math.sin(t * 3)))
    else:
        for o in spark:
            key(o, f, scale=(1e-4, 1e-4, 1e-4))
    outro_tick(f, t)
    key_l.data.energy = 11 * (1 + boil.r.uniform(-0.012, 0.012)); key_l.data.keyframe_insert("energy", frame=f)

constant_interp()
run(sc, OPTS)
