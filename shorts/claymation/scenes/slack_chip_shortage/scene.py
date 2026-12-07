"""Claymation of "Why did one chip stop millions of cars?" (slack is not waste), 7 Dec 2026, authored for the narration timeline (env CLAY_TIMELINE).

Shots (cut at the narration scene starts):
  0  a clay car body rolls to a chip socket; a tiny chip floats above it
  1  three props pop as the intro names them: a conveyor, a crossed-out line, a shield
  2  just in time: parts (boxes) arrive on a belt exactly as each car passes under; one car after another
  3  a tall tower of clay coins grows beside a row of little cars (the forecast loss)
  4  the belt stops: boxes pile up behind an empty socket, cars queue
  5  lean vs buffer: two stacks, a clay ball swings in; the thin lean stack topples, the wide buffer stack only wobbles
  6  the shield pops over a car with a stack of spare boxes (slack is insurance)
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
from props import mat, fr, pop_in  # noqa: E402

TL, T, END, NF, OPTS, sc = S.begin("slack")
ORDER = ["hook", "intro", "belt", "coins", "stop", "shock", "lesson", "com", "out"]
WALLS = {"hook": ((0.80, 0.88, 0.93), (0.55, 0.40, 0.28)), "intro": ((0.93, 0.84, 0.70), (0.25, 0.42, 0.32)), "belt": ((0.88, 0.80, 0.90), (0.30, 0.34, 0.50)),
         "coins": ((0.95, 0.88, 0.66), (0.28, 0.32, 0.45)), "stop": ((0.93, 0.78, 0.74), (0.30, 0.34, 0.50)), "shock": ((0.80, 0.88, 0.76), (0.55, 0.38, 0.30)),
         "lesson": ((0.86, 0.90, 0.80), (0.25, 0.42, 0.32)), "com": ((0.80, 0.88, 0.76), (0.55, 0.38, 0.30)), "out": ((0.95, 0.84, 0.62), (0.25, 0.42, 0.32))}
ST = S.stations(ORDER, WALLS)
rnd = Boil(5).r


def clay_car(name, x, col="blue"):
    root, parts = P.car(name, (x, 0.0, 0.0))
    return root, parts


# shot 0
HX = ST["hook"]
h_car, h_parts = clay_car("hc", HX - 0.02)
h_chip = P.chip("hchip", (HX + 0.01, 0.0, 0.11), 2.0)
h_sock = rounded_box("hsock", (0.022, 0.016, 0.003), (HX - 0.02, 0.0, 0.0285), 0.001, mat("red"))
# shot 1
IX = ST["intro"]
i_belt = P.conveyor("ib", (IX - 0.045, 0.0, 0.0), 0.06)
i_cross = [cylinder("icx", 0.003, 0.05, (IX, 0.0, 0.04), 16, mat("red"), rot=(0, math.radians(45), 0)), cylinder("icy", 0.003, 0.05, (IX, 0.0, 0.04), 16, mat("red"), rot=(0, math.radians(-45), 0))]
i_chip = P.chip("ichip", (IX, 0.0, 0.04), 1.4)
i_shield = P.shield("ish", (IX + 0.05, 0.0, 0.04), 1.3)
# shot 2: belt with cars + parts boxes
BX = ST["belt"]
belt = P.conveyor("bb", (BX, 0.0, 0.0), 0.2)
cars = [clay_car(f"bc{k}", BX) for k in range(4)]
boxes = [rounded_box(f"bx{k}", (0.012, 0.012, 0.012), (BX, -0.03, 0.02), 0.002, mat("orange2"), lumpy=0.0003) for k in range(4)]
# shot 3: coin tower and cars
CX = ST["coins"]
coins_ = [P.coin(f"co{k}", (CX - 0.03 + 0.0 * k, 0.0, 0.002 + k * 0.0042), 0.016) for k in range(26)]
for c in coins_:
    smooth(c)
mini_cars = [clay_car(f"mc{k}", CX + 0.02 + (k % 3) * 0.022) for k in range(6)]
# shot 4: stopped belt, queue
QX = ST["stop"]
qbelt = P.conveyor("qb", (QX, 0.0, 0.0), 0.2)
q_sock = rounded_box("qsock", (0.022, 0.016, 0.003), (QX + 0.03, 0.0, 0.0285), 0.001, mat("red"))
q_car, q_parts = clay_car("qc", QX + 0.03)
q_boxes = [rounded_box(f"qbx{k}", (0.012, 0.012, 0.012), (QX - 0.06 + (k % 3) * 0.014, 0.0, 0.016 + (k // 3) * 0.013), 0.002, mat("orange2"), lumpy=0.0003) for k in range(9)]
q_cross = [cylinder("qcx", 0.0035, 0.06, (QX + 0.03, -0.012, 0.075), 16, mat("red"), rot=(0, math.radians(45), 0)), cylinder("qcy", 0.0035, 0.06, (QX + 0.03, -0.012, 0.075), 16, mat("red"), rot=(0, math.radians(-45), 0))]
# shot 5: lean vs buffer
KX = ST["shock"]
lean = [rounded_box(f"ln{k}", (0.012, 0.012, 0.012), (KX - 0.05, 0.0, 0.007 + k * 0.0125), 0.002, mat("pink"), lumpy=0.0003) for k in range(7)]
buf = [rounded_box(f"bf{k}", (0.026, 0.02, 0.012), (KX + 0.04 + (k % 2) * 0.0, 0.0, 0.007 + (k // 1) * 0.0125), 0.002, mat("green"), lumpy=0.0003) for k in range(4)]
ballr = sphere("swing", 0.011, (KX + 0.0, 0.0, 0.08), mat=mat("red"), lumpy=0.0004)
# shot 6: insurance
LX = ST["lesson"]
l_car, l_parts = clay_car("lc", LX - 0.015)
l_shield = P.shield("ls", (LX - 0.015, -0.002, 0.065), 1.0)
l_stock = [rounded_box(f"ls{k}", (0.012, 0.012, 0.012), (LX + 0.042 + (k % 2) * 0.014, 0.0, 0.007 + (k // 2) * 0.013), 0.002, mat("orange2"), lumpy=0.0003) for k in range(6)]
S.comments(ST["com"], T(7)[0])
outro_tick = S.outro(ST["out"], T(8)[0])
o_chip = P.chip("ochip", (ST["out"], 0.0, 0.04), 2.2)

key_l, cam = S.rig([(0.0, "hook", (0, -0.40, 0.07), 0.06), (T(1)[0], "intro", (0, -0.40, 0.055), 0.04), (T(2)[0], "belt", (0, -0.42, 0.06), 0.03),
                    (T(3)[0], "coins", (0, -0.45, 0.075), 0.055), (T(4)[0], "stop", (0, -0.42, 0.06), 0.03), (T(5)[0], "shock", (0, -0.40, 0.06), 0.05),
                    (T(6)[0], "lesson", (0, -0.40, 0.065), 0.05), (T(7)[0], "com", (0, -0.42, 0.06), 0.05), (T(8)[0], "out", (0, -0.42, 0.06), 0.05)], ST)
boil = Boil(3, amp=0.0002, rot=0.006)
s = [T(i) for i in range(9)]

# pop-ins
for o in [*h_parts, h_sock, *h_chip]:
    pop_in(o, s[0][0] + 0.1, dur=0.4, rise=0.02)
for objs, t0 in ((i_belt, s[1][0] + 0.3), (i_cross + i_chip, s[1][0] + 0.3 + (s[1][1] - s[1][0]) * 0.33), (i_shield, s[1][0] + 0.3 + (s[1][1] - s[1][0]) * 0.62)):
    for o in objs:
        pop_in(o, t0, dur=0.5, rise=0.02)
for o in belt:
    pop_in(o, s[2][0] + 0.1, dur=0.3)
for k, c in enumerate(coins_):
    pop_in(c, s[3][0] + 0.4 + k * (s[3][1] - s[3][0] - 1.4) / len(coins_), dur=0.25, rise=0.015)
for o in qbelt + [q_sock, *q_parts, *q_cross]:
    pop_in(o, s[4][0] + 0.1, dur=0.3)
for k, o in enumerate(q_boxes):
    pop_in(o, s[4][0] + 0.8 + k * 0.25, dur=0.25, rise=0.02)
for o in lean + buf:
    pop_in(o, s[5][0] + 0.2, dur=0.3, rise=0.03)
pop_in(ballr, s[5][0] + 0.2, dur=0.3)
for o in l_parts + l_stock:
    pop_in(o, s[6][0] + 0.2, dur=0.3, rise=0.02)
for o in l_shield:
    pop_in(o, s[6][0] + 1.2, dur=0.5, rise=0.03)
for o in o_chip:
    pop_in(o, s[8][0] + 0.2, dur=0.5, rise=0.02)


def visible(root, f, on):
    key(root, f, loc=root.location, scale=(1, 1, 1) if on else (1e-4, 1e-4, 1e-4))


topple = [0.0] * len(lean)
for f in range(1, NF + 1):
    t = (f - 1) / FPS
    b = boil.v()
    # shot 0: the car rolls in, the chip hovers and bobs
    u0 = (t - s[0][0]) / max(0.1, s[0][1] - s[0][0])
    key(h_car, f, loc=(lerp(-0.06, 0.0, ease(min(1, max(0, u0 / 0.4)))) + b.x, 0.0, 0.0), scale=(1, 1, 1) if t < s[1][0] else (1e-4,) * 3)
    # shot 2: three cars slide along the belt while a part drops in for each
    if s[2][0] <= t < s[3][0]:
        u = (t - s[2][0]) / max(0.1, s[3][0] - s[2][0])
        for k, (rt, _p) in enumerate(cars):
            cx = BX - 0.12 + ((u * 1.4 + k * 0.33) % 1.0) * 0.24
            key(rt, f, loc=(cx, 0.0, 0.008), scale=(1, 1, 1))
        for k, bx in enumerate(boxes):
            ph = (u * 1.4 + k * 0.33) % 1.0
            key(bx, f, loc=(BX - 0.12 + ph * 0.24 + 0.0, 0.0, 0.05 - 0.032 * ease(min(1, ph * 3)) if ph < 0.33 else 0.026), scale=(1, 1, 1) if ph < 0.4 else (1e-4,) * 3)
    else:
        for rt, _p in cars:
            key(rt, f, loc=(BX, 0.0, 0.008), scale=(1e-4,) * 3)
        for bx in boxes:
            key(bx, f, loc=(BX, 0.0, 0.02), scale=(1e-4,) * 3)
    # shot 3: little cars appear in a row
    for k, (rt, _p) in enumerate(mini_cars):
        on = s[3][0] + 0.6 + k * 0.5 <= t < s[4][0]
        key(rt, f, loc=(CX + 0.02 + (k % 3) * 0.022, 0.0 if k < 3 else 0.03, 0.0 + (0.002 if k < 3 else 0.0)), scale=((0.7,) * 3 if on else (1e-4,) * 3))
    # shot 4: the red cross pops late; the car shakes
    key(q_car, f, loc=(QX + 0.03 + 0.001 * math.sin(t * 15), 0.0, 0.007), scale=(1, 1, 1) if s[4][0] <= t < s[5][0] else (1e-4,) * 3)
    # shot 5: the swinging ball hits both stacks; lean topples, buffer wobbles
    if s[5][0] <= t < s[6][0]:
        u = (t - s[5][0]) / max(0.1, s[6][0] - s[5][0])
        hit = min(1, max(0, (u - 0.35) / 0.25))
        ang = lerp(-1.1, 0.5, ease(min(1, max(0, (u - 0.1) / 0.3)))) if u < 0.6 else lerp(0.5, 1.2, ease((u - 0.6) / 0.4))
        bx_ = KX - 0.0 + 0.1 * math.sin(ang) * 0.9 - 0.04 + 0.0
        key(ballr, f, loc=(KX + 0.09 * math.sin(ang), -0.012, 0.1 - 0.09 * math.cos(ang) + 0.01), scale=(1, 1, 1))
        for k, ob in enumerate(lean):
            fall = ease(min(1, max(0, (u - 0.38 - k * 0.012) / 0.35)))
            key(ob, f, loc=(KX - 0.05 - 0.07 * fall * (k / 6.0 + 0.2), 0.0, max(0.007, 0.007 + k * 0.0125 - 0.05 * fall * (k / 6.0))), rot=(0, math.radians(-80 * fall * (k / 6.0)), math.radians(15 * fall)), scale=(1, 1, 1))
        for k, ob in enumerate(buf):
            wob = 0.0016 * math.sin(t * 20) * hit * (1 - hit) * 3
            key(ob, f, loc=(KX + 0.04 + wob, 0.0, 0.007 + k * 0.0125), scale=(1, 1, 1))
    # shot 6: shield bobs
    if s[6][0] <= t < s[7][0]:
        for o in l_shield:
            o.location = (o.location.x, o.location.y, o.location.z + 0.0004 * math.sin(t * 6)); o.keyframe_insert("location", frame=f)
    outro_tick(f, t)
    key_l.data.energy = 11 * (1 + boil.r.uniform(-0.012, 0.012)); key_l.data.keyframe_insert("energy", frame=f)

constant_interp()
run(sc, OPTS)
