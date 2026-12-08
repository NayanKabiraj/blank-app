"""Claymation of "Why does daily practice beat cramming?" (spaced practice), 8 Dec 2026, authored for the narration timeline (env CLAY_TIMELINE).

Shots (cut at the narration scene starts):
  0  a tall tower of blocks wobbles beside a clock                           1  three props pop: a tower, a row of day blocks, a brain
  2  a row of day blocks rises (1880s, 2006, today); a block tower grows on the first one
  3  317 experiments: a pile of tiny cubes grows into a heap            4  a crammed tower erodes day by day while a small tower is topped up and stays
  5  a brain hops across three day blocks (today, tomorrow, in three days) 6  a small steady tower grows with a heart on top
  7  comments question   8  outro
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

TL, T, END, NF, OPTS, sc = S.begin("spaced")
ORDER = ["hook", "intro", "days", "heap", "erode", "hop", "steady", "com", "out"]
WALLS = {"hook": ((0.86, 0.80, 0.93), (0.55, 0.40, 0.28)), "intro": ((0.93, 0.84, 0.70), (0.25, 0.42, 0.32)), "days": ((0.80, 0.88, 0.93), (0.60, 0.42, 0.28)),
         "heap": ((0.95, 0.88, 0.66), (0.30, 0.34, 0.50)), "erode": ((0.93, 0.80, 0.80), (0.28, 0.32, 0.45)), "hop": ((0.80, 0.88, 0.76), (0.55, 0.38, 0.30)),
         "steady": ((0.86, 0.90, 0.80), (0.25, 0.42, 0.32)), "com": ((0.80, 0.88, 0.76), (0.55, 0.38, 0.30)), "out": ((0.95, 0.84, 0.62), (0.25, 0.42, 0.32))}
ST = S.stations(ORDER, WALLS)
COLS = ["orange2", "blue", "green", "pink", "yellow", "purple"]
rnd = Boil(9).r


def blocks(prefix, x, n, w=0.024, z0=0.0, jitter=0.002):
    return [rounded_box(f"{prefix}{k}", (w, w, 0.014), (x + rnd.uniform(-jitter, jitter), 0.0, z0 + 0.007 + k * 0.0145), 0.002, mat(COLS[k % 6]), lumpy=0.0004) for k in range(n)]


def group(name, parts, center):
    r = empty(name, center)
    bpy.context.view_layer.update()
    for o in parts:
        parent(o, r)
    return r


# shot 0
HX = ST["hook"]
tw0 = blocks("t0", HX - 0.03, 9, 0.03)
g0 = group("g0", tw0, (HX - 0.03, 0.0, 0.0))
cd0, crg0, chp0, chd0 = P.clock("clk0", (HX + 0.06, 0.0, 0.05), 0.026)
# shot 1
IX = ST["intro"]
i_tw = blocks("it", IX - 0.055, 4, 0.02)
i_days = [rounded_box(f"id{k}", (0.016, 0.016, 0.016), (IX - 0.012 + k * 0.02, 0.0, 0.008), 0.002, mat(COLS[k % 6])) for k in range(3)]
i_br = P.brain("ib", (IX + 0.06, 0.0, 0.04), 1.0)
# shot 2: day blocks of rising height
DX = ST["days"]
day_h = (1, 2, 3)
days = [rounded_box(f"dy{k}", (0.03, 0.03, 0.02 * h), (DX + (k - 1) * 0.045, 0.0, 0.01 * h), 0.003, mat(COLS[k]), lumpy=0.0004) for k, h in enumerate(day_h)]
tower2 = blocks("d2t", DX - 0.045, 5, 0.022, 0.02)
# shot 3: heap of tiny cubes
HP = ST["heap"]
cubes = [rounded_box(f"cu{k}", (0.008, 0.008, 0.008), (HP + 0.05 * math.sin(k * 2.3) * (1 - k / 90.0), 0.01 * math.cos(k * 1.7), 0.004 + 0.0055 * (k // 6)), 0.0015, mat(COLS[k % 6])) for k in range(60)]
# shot 4: cram vs spaced
EX = ST["erode"]
cram = blocks("cr", EX - 0.05, 9, 0.026)
spaced = blocks("sp", EX + 0.05, 2, 0.02)
topup = blocks("tp", EX + 0.05, 8, 0.02)
daysE = [rounded_box(f"de{k}", (0.012, 0.012, 0.006), (EX - 0.06 + k * 0.02, 0.025, 0.003), 0.001, mat("white")) for k in range(7)]
gone = []
# shot 5: the brain hops across three day blocks
BX = ST["hop"]
hop_days = [rounded_box(f"hd{k}", (0.03, 0.03, 0.02), (BX + (k - 1) * 0.055, 0.0, 0.01), 0.003, mat(COLS[k]), lumpy=0.0004) for k in range(3)]
brain5 = P.brain("b5", (BX - 0.055, 0.0, 0.05), 1.0)
gb5 = group("gb5", brain5, (BX - 0.055, 0.0, 0.05))
# shot 6
LX = ST["steady"]
tw6 = blocks("t6", LX, 7, 0.02)
heart6 = P.heart("h6", (LX, 0.0, 0.0225 + 0.0145 * 7 * 0 + 0.105), 1.3)
S.comments(ST["com"], T(7)[0])
outro_tick = S.outro(ST["out"], T(8)[0])
brain_o = P.brain("bo", (ST["out"], 0.0, 0.03), 1.5)

key_l, cam = S.rig([(0.0, "hook", (0, -0.42, 0.07), 0.065), (T(1)[0], "intro", (0, -0.38, 0.055), 0.04), (T(2)[0], "days", (0, -0.42, 0.06), 0.05),
                    (T(3)[0], "heap", (0, -0.42, 0.06), 0.04), (T(4)[0], "erode", (0, -0.46, 0.07), 0.07), (T(5)[0], "hop", (0, -0.46, 0.06), 0.045),
                    (T(6)[0], "steady", (0, -0.44, 0.075), 0.075), (T(7)[0], "com", (0, -0.42, 0.06), 0.05), (T(8)[0], "out", (0, -0.42, 0.06), 0.05)], ST)
boil = Boil(3, amp=0.0002, rot=0.006)
s = [T(i) for i in range(9)]

for k, o in enumerate(tw0):
    pop_in(o, s[0][0] + 0.1 + k * 0.1, dur=0.3, rise=0.03)
for o in (cd0, crg0, chp0, chd0):
    pop_in(o, s[0][0] + 0.2, dur=0.4, rise=0.02)
for k, grp in enumerate((i_tw, i_days, i_br)):
    for o in grp:
        pop_in(o, s[1][0] + 0.3 + k * (s[1][1] - s[1][0]) * 0.3, dur=0.45, rise=0.02)
for k, o in enumerate(days):
    pop_in(o, s[2][0] + 0.5 + k * 1.3, dur=0.4, rise=0.03)
for k, o in enumerate(tower2):
    pop_in(o, s[2][0] + 1.0 + k * 0.5, dur=0.3, rise=0.03)
for k, o in enumerate(cubes):
    pop_in(o, s[3][0] + 0.3 + k * (s[3][1] - s[3][0] - 1.5) / len(cubes), dur=0.25, rise=0.02)
for o in cram + spaced + daysE:
    pop_in(o, s[4][0] + 0.2, dur=0.35, rise=0.03)
for k, o in enumerate(hop_days):
    pop_in(o, s[5][0] + 0.2 + k * 0.3, dur=0.4, rise=0.03)
for k, o in enumerate(tw6):
    pop_in(o, s[6][0] + 0.2 + k * 0.25, dur=0.3, rise=0.03)
for o in heart6:
    pop_in(o, s[6][0] + 2.4, dur=0.5, rise=0.04)
for o in brain_o:
    pop_in(o, s[8][0] + 0.2, dur=0.5, rise=0.02)
for o in topup:
    key(o, 1, scale=(1e-4, 1e-4, 1e-4))

for f in range(1, NF + 1):
    t = (f - 1) / FPS
    b = boil.v()
    if s[0][0] <= t < s[1][0]:
        g0.rotation_euler = (0, 0.035 * math.sin(t * 3.2), 0); g0.keyframe_insert("rotation_euler", frame=f)
    # shot 4: the crammed tower loses its top block every ~1 s from u=0.25; the spaced tower is topped up by two blocks every ~1 s
    if s[4][0] <= t < s[5][0]:
        u = (t - s[4][0]) / max(0.1, s[5][0] - s[4][0])
        for k, o in enumerate(cram):
            fall = seg(u, 0.25 + 0.075 * (8 - k), 0.31 + 0.075 * (8 - k)) if k >= 3 else 0.0
            base = EX - 0.05
            key(o, f, loc=(base + 0.05 * fall, 0.0, max(0.007, 0.007 + k * 0.0145 - 0.12 * fall * fall)), rot=(0, 0.6 * fall, 0.3 * fall), scale=(1, 1, 1) if fall < 0.98 else (1e-4, 1e-4, 1e-4))
        for k, o in enumerate(topup):
            on = seg(u, 0.15 + 0.1 * k, 0.22 + 0.1 * k)
            key(o, f, loc=(EX + 0.05, 0.0, 0.007 + (k + 2) * 0.0145 + 0.03 * (1 - on)), scale=(1, 1, 1) if on > 0.01 else (1e-4, 1e-4, 1e-4))
    # shot 5: the brain hops day to day
    if s[5][0] <= t < s[6][0]:
        u = (t - s[5][0]) / max(0.1, s[6][0] - s[5][0])
        i = min(2, int(u * 3.2 / 1.0)) if u < 0.9 else 2
        ph = (u * 3.0) % 1.0
        a_, b_ = min(2, int(u * 3.0)), min(2, int(u * 3.0) + 1)
        x = lerp(BX + (a_ - 1) * 0.055, BX + (b_ - 1) * 0.055, ease(min(1, ph / 0.7)))
        z = 0.045 + 0.022 * math.sin(math.pi * min(1, ph / 0.7))
        key(gb5, f, loc=(x, 0.0, z), rot=(0, 0.2 * math.sin(t * 6), 0))
    outro_tick(f, t)
    key_l.data.energy = 11 * (1 + boil.r.uniform(-0.012, 0.012)); key_l.data.keyframe_insert("energy", frame=f)

constant_interp()
run(sc, OPTS)
