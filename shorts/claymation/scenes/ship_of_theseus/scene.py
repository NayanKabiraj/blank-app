"""Claymation of "Is it still the same ship?" (the Ship of Theseus), 8 Dec 2026, authored for the narration timeline (env CLAY_TIMELINE).

Shots (cut at the narration scene starts):
  0  a clay ship bobs on a wave strip; a "?" swings above it           1  three props pop: a plank, a small ship, a "?"
  2  Plutarch: three hull planks are swapped one at a time (old ones fly out, new ones drop in)
  3  every plank replaced: the ship rocks while the old planks pile up beside it, a "?" pops
  4  Hobbes: a second ship is built from the old planks, plank by plank, next to the first; a "?" swings between them
  5  three views: three clay columns of height 3, 2, 1 rise                 6  the ship sails off carrying a heart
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

TL, T, END, NF, OPTS, sc = S.begin("theseus")
ORDER = ["hook", "intro", "swap", "replaced", "twist", "views", "lesson", "com", "out"]
WALLS = {"hook": ((0.80, 0.88, 0.93), (0.55, 0.40, 0.28)), "intro": ((0.93, 0.84, 0.70), (0.25, 0.42, 0.32)), "swap": ((0.86, 0.80, 0.93), (0.60, 0.42, 0.28)),
         "replaced": ((0.95, 0.88, 0.66), (0.30, 0.34, 0.50)), "twist": ((0.93, 0.80, 0.80), (0.28, 0.32, 0.45)), "views": ((0.80, 0.88, 0.76), (0.55, 0.38, 0.30)),
         "lesson": ((0.86, 0.90, 0.80), (0.25, 0.42, 0.32)), "com": ((0.80, 0.88, 0.76), (0.55, 0.38, 0.30)), "out": ((0.95, 0.84, 0.62), (0.25, 0.42, 0.32))}
ST = S.stations(ORDER, WALLS)


def sea(name, x, w=0.2):
    return rounded_box(name, (w, 0.07, 0.01), (x, 0.0, 0.003), 0.004, mat("blue"), lumpy=0.0008)


def group(name, parts, center):
    r = empty(name, center)
    bpy.context.view_layer.update()                 # the parent's matrix must be current, or the parent inverse is wrong
    for o in parts:
        parent(o, r)
    return r


# shot 0
HX = ST["hook"]
sea0 = sea("sea0", HX)
shipA0, restA0 = P.ship("sa0", (HX, 0.0, 0.01), 1.15)
q0 = P.question_mark("q0", (HX, 0.01, 0.15), 1.4)
g0 = group("g0", shipA0 + restA0, (HX, 0.0, 0.01))
gq0 = group("gq0", q0, (HX, 0.01, 0.15))
# shot 1
IX = ST["intro"]
i_pl = [P.plank("ip", (IX - 0.05, 0.0, 0.03), 0.08, 0.02, "wood", 0.2)]
i_sh_p, i_sh_r = P.ship("is", (IX, 0.0, 0.01), 0.9)
i_q = P.question_mark("iq", (IX + 0.055, 0.0, 0.04), 1.0)
# shot 2: swapping three planks
WX = ST["swap"]
sea2 = sea("sea2", WX, 0.22)
oldp, rest2 = P.ship("so", (WX - 0.02, 0.0, 0.01), 1.2)
newp = [P.plank(f"np{k}", (WX - 0.1, 0.0, 0.2), (0.07, 0.085, 0.10, 0.11, 0.12)[k] * 1.2, 0.012 * 1.2, "orange2") for k in range(5)]
# shot 3: all new, old pile
RX = ST["replaced"]
sea3 = sea("sea3", RX, 0.22)
shipN3, restN3 = P.ship("sn", (RX - 0.05, 0.0, 0.01), 1.1, "orange2")
pile = [P.plank(f"pile{k}", (RX + 0.07 + 0.006 * (k % 2), 0.0, 0.008 + k * 0.0125), 0.07, 0.012, "wood", 0.1 * (k - 2)) for k in range(5)]
q3 = P.question_mark("q3", (RX - 0.05, 0.01, 0.15), 1.3)
g3 = group("g3", shipN3 + restN3, (RX - 0.05, 0.0, 0.01))
# shot 4: two ships
TX = ST["twist"]
sea4 = sea("sea4", TX, 0.26)
shipA4, restA4 = P.ship("sa4", (TX - 0.085, 0.0, 0.01), 0.9, "orange2")
shipB4, restB4 = P.ship("sb4", (TX + 0.085, 0.0, 0.01), 0.9, "wood")
q4 = P.question_mark("q4", (TX, 0.01, 0.13), 1.2)
gA4 = group("gA4", shipA4 + restA4, (TX - 0.085, 0.0, 0.01))
gB4 = group("gB4", shipB4 + restB4, (TX + 0.085, 0.0, 0.01))
gq4 = group("gq4", q4, (TX, 0.01, 0.2))
# shot 5: three views
VX = ST["views"]
cols = [rounded_box(f"col{k}", (0.03, 0.03, 0.04 * h), (VX + (k - 1) * 0.05, 0.0, 0.02 * h), 0.003, mat(c), lumpy=0.0004) for k, (h, c) in enumerate(((3, "purple"), (2, "orange2"), (1, "blue")))]
heights = (3, 2, 1)
# shot 6
LX = ST["lesson"]
sea6 = sea("sea6", LX, 0.24)
shipN6, restN6 = P.ship("sl", (LX, 0.0, 0.01), 1.2, "orange2")
heart6 = P.heart("h6", (LX, 0.0, 0.16), 1.5)
g6 = group("g6", shipN6 + restN6 + heart6, (LX, 0.0, 0.01))
S.comments(ST["com"], T(7)[0])
outro_tick = S.outro(ST["out"], T(8)[0])
ship_o_p, ship_o_r = P.ship("so2", (ST["out"], 0.0, 0.01), 1.2)

key_l, cam = S.rig([(0.0, "hook", (0, -0.40, 0.07), 0.065), (T(1)[0], "intro", (0, -0.36, 0.055), 0.04), (T(2)[0], "swap", (0, -0.42, 0.065), 0.05),
                    (T(3)[0], "replaced", (0, -0.48, 0.07), 0.05), (T(4)[0], "twist", (0, -0.50, 0.07), 0.05), (T(5)[0], "views", (0, -0.40, 0.065), 0.045),
                    (T(6)[0], "lesson", (0, -0.42, 0.065), 0.06), (T(7)[0], "com", (0, -0.42, 0.06), 0.05), (T(8)[0], "out", (0, -0.42, 0.06), 0.05)], ST)
boil = Boil(3, amp=0.0002, rot=0.006)
s = [T(i) for i in range(9)]

for o in [sea0, *shipA0, *restA0, *q0]:
    pop_in(o, s[0][0] + 0.1, dur=0.4, rise=0.02)
for k, grp in enumerate((i_pl, i_sh_p + i_sh_r, i_q)):
    for o in grp:
        pop_in(o, s[1][0] + 0.3 + k * (s[1][1] - s[1][0]) * 0.3, dur=0.5, rise=0.02)
for o in [sea2, *oldp, *rest2]:
    pop_in(o, s[2][0] + 0.1, dur=0.4, rise=0.02)
for o in [sea3, *shipN3, *restN3]:
    pop_in(o, s[3][0] + 0.1, dur=0.4, rise=0.02)
for k, o in enumerate(pile):
    pop_in(o, s[3][0] + 0.8 + k * 0.5, dur=0.35, rise=0.04)
for o in q3:
    pop_in(o, s[3][0] + (s[3][1] - s[3][0]) * 0.7, dur=0.5, rise=0.03)
for o in [sea4, *shipA4, *restA4]:
    pop_in(o, s[4][0] + 0.1, dur=0.4, rise=0.02)
for k, o in enumerate(shipB4):
    pop_in(o, s[4][0] + 1.0 + k * 0.45, dur=0.35, rise=0.05)
for o in restB4:
    pop_in(o, s[4][0] + 3.4, dur=0.4, rise=0.03)
for o in q4:
    pop_in(o, s[4][0] + (s[4][1] - s[4][0]) * 0.55, dur=0.5, rise=0.03)
for o in [sea6, *shipN6, *restN6]:
    pop_in(o, s[6][0] + 0.1, dur=0.4, rise=0.02)
for o in heart6:
    pop_in(o, s[6][0] + 0.9, dur=0.5, rise=0.04)
for o in [*ship_o_p, *ship_o_r]:
    pop_in(o, s[8][0] + 0.2, dur=0.5, rise=0.02)
for o in newp:
    key(o, 1, scale=(1e-4, 1e-4, 1e-4))

basep = [o.location.copy() for o in oldp]
for f in range(1, NF + 1):
    t = (f - 1) / FPS
    b = boil.v()
    bob = 0.004 * math.sin(t * 2.2)
    # shot 0: the ship rocks, the ? swings
    if s[0][0] <= t < s[1][0]:
        g0.rotation_euler = (0, 0.05 * math.sin(t * 2.0), 0); g0.keyframe_insert("rotation_euler", frame=f)
        gq0.rotation_euler = (0, 0, 0.25 * math.sin(t * 3.0)); gq0.keyframe_insert("rotation_euler", frame=f)
    # shot 2: swap planks 0,1,2 at u = 0.2, 0.45, 0.7
    if s[2][0] <= t < s[3][0]:
        u = (t - s[2][0]) / max(0.1, s[3][0] - s[2][0])
        for k in range(3):
            u0 = 0.2 + 0.25 * k
            w = min(1.0, max(0.0, (u - u0) / 0.14))
            base = basep[k]
            out_x = base.x + 0.14 * w
            out_z = base.z + 0.10 * math.sin(math.pi * min(1, w)) + 0.02 * w
            key(oldp[k], f, loc=(out_x, base.y, out_z), scale=(1, 1, 1) if w < 0.98 else (1e-4, 1e-4, 1e-4))
            w2 = min(1.0, max(0.0, (u - u0 - 0.1) / 0.14))
            nx = lerp(base.x - 0.14, base.x, ease(w2))
            nz = lerp(base.z + 0.12, base.z, ease(w2))
            key(newp[k], f, loc=(nx, base.y, nz), scale=(1, 1, 1) if w2 > 0 else (1e-4, 1e-4, 1e-4))
    elif t >= s[3][0]:
        for k in range(3):
            key(oldp[k], f, scale=(1e-4, 1e-4, 1e-4)); key(newp[k], f, scale=(1e-4, 1e-4, 1e-4))
    # shot 3: ship rocks
    if s[3][0] <= t < s[4][0]:
        g3.rotation_euler = (0, 0.04 * math.sin(t * 2.4), 0); g3.keyframe_insert("rotation_euler", frame=f)
    # shot 4: the ships rock in opposite directions, the ? swings between them
    if s[4][0] <= t < s[5][0]:
        gA4.rotation_euler = (0, 0.05 * math.sin(t * 2.2), 0); gA4.keyframe_insert("rotation_euler", frame=f)
        gB4.rotation_euler = (0, -0.05 * math.sin(t * 2.2), 0); gB4.keyframe_insert("rotation_euler", frame=f)
        gq4.rotation_euler = (0, 0, 0.5 * math.sin(t * 2.6)); gq4.keyframe_insert("rotation_euler", frame=f)
    # shot 5: columns rise one after another
    if s[5][0] <= t < s[6][0]:
        u = (t - s[5][0]) / max(0.1, s[6][0] - s[5][0])
        for k, c in enumerate(cols):
            g = seg(u, 0.1 + 0.25 * k, 0.3 + 0.25 * k)
            hh = max(0.001, g)
            key(c, f, loc=(VX + (k - 1) * 0.05, 0.0, 0.02 * heights[k] * hh), scale=(1, 1, hh))
    elif t < s[5][0]:
        for c in cols:
            key(c, f, scale=(1e-4, 1e-4, 1e-4))
    # shot 6: the ship rocks, then sails off with the heart
    if s[6][0] <= t < s[7][0]:
        u = (t - s[6][0]) / max(0.1, s[7][0] - s[6][0])
        g6.location = (LX + 0.13 * seg(u, 0.55, 1.0), 0.0, 0.01); g6.keyframe_insert("location", frame=f)
        g6.rotation_euler = (0, 0.04 * math.sin(t * 2.4), 0); g6.keyframe_insert("rotation_euler", frame=f)
    outro_tick(f, t)
    key_l.data.energy = 11 * (1 + boil.r.uniform(-0.012, 0.012)); key_l.data.keyframe_insert("energy", frame=f)

constant_interp()
run(sc, OPTS)
