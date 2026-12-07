"""Claymation of "Ozone hole vs global warming: not the same" (7 Dec 2026), authored for the narration timeline (env CLAY_TIMELINE).

Shots (cut at the narration scene starts):
  0  a spinning clay Earth wearing two rings (high purple ozone ring, low orange greenhouse ring); two "?" blobs, then a red cross squashes the "same" idea
  1  three props pop as the intro names them: the two rings and a stamp
  2  sun rays (yellow beads) fly in and bounce off the high ring; heat beads rise from the ground and are caught by the low ring and sent back
  3  red chlorine beads nibble a gap in the high ring; grey carbon beads gather around the low ring
  4  a clay treaty stamp thumps down on a paper block, then year blocks grow
  5  the gap in the ring closes bead by bead (the recovery); a clay calendar tower rises
  6  the Earth with a smile and a heart under the whole ring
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

TL, T, END, NF, OPTS, sc = S.begin("ozone")
ORDER = ["hook", "intro", "rays", "causes", "treaty", "heal", "lesson", "com", "out"]
WALLS = {"hook": ((0.80, 0.88, 0.93), (0.55, 0.40, 0.28)), "intro": ((0.93, 0.84, 0.70), (0.25, 0.42, 0.32)), "rays": ((0.86, 0.80, 0.93), (0.30, 0.34, 0.50)),
         "causes": ((0.93, 0.80, 0.80), (0.28, 0.32, 0.45)), "treaty": ((0.95, 0.88, 0.66), (0.30, 0.34, 0.50)), "heal": ((0.80, 0.88, 0.76), (0.55, 0.38, 0.30)),
         "lesson": ((0.86, 0.90, 0.80), (0.25, 0.42, 0.32)), "com": ((0.80, 0.88, 0.76), (0.55, 0.38, 0.30)), "out": ((0.95, 0.84, 0.62), (0.25, 0.42, 0.32))}
ST = S.stations(ORDER, WALLS)
R_HI, R_LO, EZ = 0.052, 0.043, 0.06


def earth(name, x):
    root, parts = P.planet(name, (x, 0.0, EZ), 0.034)
    return root, parts


def smile(x, happy):
    return P.face_card("fc", (x, -0.036, EZ), happy, "yellow")


# shot 0
HX = ST["hook"]
e0, e0p = earth("e0", HX)
hi0 = P.ring_segments("h0hi", (HX, 0.0, EZ), R_HI, 20, 0.0042, "purple")
lo0 = P.ring_segments("h0lo", (HX, 0.0, EZ), R_LO, 20, 0.0038, "orange2")
cross0 = [cylinder("c0a", 0.0035, 0.07, (HX, -0.04, EZ), 16, mat("red"), rot=(0, math.radians(45), 0)), cylinder("c0b", 0.0035, 0.07, (HX, -0.04, EZ), 16, mat("red"), rot=(0, math.radians(-45), 0))]
# shot 1
IX = ST["intro"]
i_hi = P.ring_segments("i1", (IX - 0.05, 0.0, 0.045), 0.015, 12, 0.003, "purple")
i_lo = P.ring_segments("i2", (IX, 0.0, 0.045), 0.015, 12, 0.003, "orange2")
i_st = P.stamp("ist", (IX + 0.05, 0.0, 0.03))
# shot 2: rays and heat
RX = ST["rays"]
e2, e2p = earth("e2", RX)
hi2 = P.ring_segments("r2hi", (RX, 0.0, EZ), R_HI, 20, 0.0042, "purple")
lo2 = P.ring_segments("r2lo", (RX, 0.0, EZ), R_LO, 20, 0.0038, "orange2")
rays = [sphere(f"ray{k}", 0.0036, (RX, -0.02, EZ + 0.1), mat=mat("yellow"), segs=12, rings=6) for k in range(6)]
heat = [sphere(f"hot{k}", 0.0034, (RX, -0.02, EZ), mat=mat("red"), segs=12, rings=6) for k in range(6)]
# shot 3: chlorine nibbling and carbon
CXX = ST["causes"]
e3, e3p = earth("e3", CXX)
hi3 = P.ring_segments("c3hi", (CXX, 0.0, EZ), R_HI, 20, 0.0042, "purple")
lo3 = P.ring_segments("c3lo", (CXX, 0.0, EZ), R_LO, 20, 0.0038, "orange2")
cl = [sphere(f"cl{k}", 0.004, (CXX, -0.02, EZ + 0.09), mat=mat("red"), segs=12, rings=6) for k in range(4)]
carbon = [sphere(f"co2{k}", 0.0042, (CXX, -0.02, EZ - 0.06), mat=mat("grey"), segs=12, rings=6) for k in range(8)]
# shot 4: treaty stamp and blocks
TX = ST["treaty"]
paper = rounded_box("paper", (0.06, 0.04, 0.004), (TX - 0.02, 0.0, 0.002), 0.001, mat("white"))
st4 = P.stamp("st4", (TX - 0.02, 0.0, 0.1))
yrs = [rounded_box(f"yr{k}", (0.016, 0.016, 0.02 + k * 0.018), (TX + 0.038 + k * 0.021, 0.0, (0.02 + k * 0.018) / 2), 0.002, mat(c), lumpy=0.0003) for k, c in enumerate(("yellow", "orange2", "green"))]
# shot 5: healing ring
HLX = ST["heal"]
e5, e5p = earth("e5", HLX)
hi5 = P.ring_segments("h5", (HLX, 0.0, EZ), R_HI, 20, 0.0042, "purple")
lo5 = P.ring_segments("h5l", (HLX, 0.0, EZ), R_LO, 20, 0.0038, "orange2")
# shot 6
LX = ST["lesson"]
e6, e6p = earth("e6", LX)
hi6 = P.ring_segments("l6", (LX, 0.0, EZ), R_HI, 20, 0.0042, "purple")
face6 = smile(LX, True)
heart6 = P.heart("hr6", (LX + 0.065, -0.01, 0.1), 1.2)
S.comments(ST["com"], T(7)[0])
outro_tick = S.outro(ST["out"], T(8)[0])
e8, e8p = earth("e8", ST["out"])

key_l, cam = S.rig([(0.0, "hook", (0, -0.40, 0.07), 0.058), (T(1)[0], "intro", (0, -0.36, 0.055), 0.04), (T(2)[0], "rays", (0, -0.40, 0.07), 0.058),
                    (T(3)[0], "causes", (0, -0.40, 0.07), 0.058), (T(4)[0], "treaty", (0, -0.40, 0.065), 0.05), (T(5)[0], "heal", (0, -0.40, 0.07), 0.058),
                    (T(6)[0], "lesson", (0, -0.40, 0.07), 0.058), (T(7)[0], "com", (0, -0.42, 0.06), 0.05), (T(8)[0], "out", (0, -0.42, 0.06), 0.05)], ST)
boil = Boil(3, amp=0.0002, rot=0.006)
s = [T(i) for i in range(9)]
for r_ in (e0, e2, e3, e5, e6, e8):
    pass

# pop-ins (the Earth and its rings of each shot)
for grp, t0 in ((e0p + hi0 + lo0, s[0][0] + 0.1), (i_hi, s[1][0] + 0.3), (i_lo, s[1][0] + 0.3 + (s[1][1] - s[1][0]) * 0.33), (i_st, s[1][0] + 0.3 + (s[1][1] - s[1][0]) * 0.62),
                (e2p + hi2 + lo2, s[2][0] + 0.1), (e3p + hi3 + lo3, s[3][0] + 0.1), ([paper], s[4][0] + 0.1), (yrs, s[4][0] + 2.4), (e5p + hi5 + lo5, s[5][0] + 0.1),
                (e6p + hi6 + face6 + heart6, s[6][0] + 0.2), (e8p, s[8][0] + 0.2)):
    for k, o in enumerate(grp):
        pop_in(o, t0 + (0.02 * (k % 20)), dur=0.35, rise=0.01)
for o in st4:
    pop_in(o, s[4][0] + 0.2, dur=0.3)
for o in cross0:
    pop_in(o, s[0][1] - 1.0, dur=0.3)

for f in range(1, NF + 1):
    t = (f - 1) / FPS
    b = boil.v()
    # slow spin of every Earth (root turns about Z so the continents slide sideways)
    for rt in (e0, e2, e3, e5, e6, e8):
        rt.rotation_euler = (0, 0, t * 0.7); rt.keyframe_insert("rotation_euler", frame=f)
    # shot 2: sun beads come in from above and bounce at the high ring; heat beads rise and get sent back at the low ring
    if s[2][0] <= t < s[3][0]:
        u = (t - s[2][0]) / max(0.1, s[3][0] - s[2][0])
        for k, rb in enumerate(rays):
            ph = (u * 2.2 + k / 6.0) % 1.0
            ang = math.radians(60 + k * 12)
            top = EZ + R_HI
            dist = (1 - ph) if ph < 0.5 else (ph)
            x0 = RX - 0.07 + k * 0.026
            if ph < 0.5:
                key(rb, f, loc=(x0 + 0.03 * ph, -0.03, top + 0.04 - 0.08 * ph * 2 * 0.5 + 0.0), scale=(1, 1, 1))
            else:
                key(rb, f, loc=(x0 + 0.03 * 0.5 + 0.05 * (ph - 0.5) * 2, -0.03, top + 0.0 + 0.045 * (ph - 0.5) * 2), scale=(1, 1, 1))
        for k, hb in enumerate(heat):
            ph = (u * 2.0 + k / 6.0) % 1.0
            x0 = RX - 0.05 + k * 0.02
            if ph < 0.5:
                key(hb, f, loc=(x0, -0.03, EZ - 0.03 + (R_LO + 0.03 - 0.0) * ph * 2 * 0.9), scale=(1, 1, 1))
            else:
                key(hb, f, loc=(x0 + 0.01 * (ph - 0.5) * 2, -0.03, EZ - 0.03 + 0.9 * (R_LO + 0.03) - 0.03 * (ph - 0.5) * 2), scale=(1, 1, 1))
    else:
        for o in rays + heat:
            key(o, f, loc=(RX, -0.03, EZ), scale=(1e-4,) * 3)
    # shot 3: chlorine beads fly at the high ring; the bead each one hits is eaten (hidden) in turn; carbon gathers under the low ring
    if s[3][0] <= t < s[4][0]:
        u = (t - s[3][0]) / max(0.1, s[4][0] - s[3][0])
        for k, ob in enumerate(cl):
            a = math.radians(70 + k * 12)
            hit_u = 0.25 + k * 0.12
            w = min(1, max(0, (u - 0.1 - k * 0.08) / 0.2))
            tx, tz = CXX + R_HI * math.cos(a), EZ + R_HI * math.sin(a)
            key(ob, f, loc=(lerp(CXX - 0.06 + k * 0.03, tx, ease(w)), -0.03, lerp(EZ + 0.09, tz, ease(w)) + 0.0), scale=(1, 1, 1) if u < hit_u + 0.1 else (1e-4,) * 3)
        for k, bead in enumerate(hi3):
            ang = 2 * math.pi * k / 20
            eaten = (math.degrees(ang) > 55 and math.degrees(ang) < 130) and (u > 0.12 + (math.degrees(ang) - 55) / 75 * 0.4)
            key(bead, f, loc=bead.location, scale=(1e-4,) * 3 if eaten else (1, 1, 1))
        for k, cb in enumerate(carbon):
            w = min(1, max(0, (u - 0.3 - k * 0.04) / 0.2))
            a = math.radians(-20 - k * 18)
            key(cb, f, loc=(lerp(CXX - 0.07 + k * 0.02, CXX + (R_LO + 0.01) * math.cos(a), ease(w)), -0.03, lerp(EZ - 0.07, EZ + (R_LO + 0.01) * math.sin(a), ease(w))), scale=(1, 1, 1))
    else:
        for o in cl + carbon:
            key(o, f, loc=(CXX, -0.03, EZ), scale=(1e-4,) * 3)
    # shot 4: the stamp thumps twice
    if s[4][0] <= t < s[5][0]:
        u = (t - s[4][0]) / max(0.1, s[5][0] - s[4][0])
        thump = (abs(math.sin(math.pi * min(1, u / 0.35) * 2)) if u < 0.35 else 0.0)
        for o in st4:
            key(o, f, loc=(o.location.x, o.location.y, (0.1 if o is st4[0] else 0.112) - 0.092 * thump), scale=(1, 1, 1))
    # shot 5: the gap in the high ring closes bead by bead (starts open, ends whole)
    if s[5][0] <= t < s[6][0]:
        u = (t - s[5][0]) / max(0.1, s[6][0] - s[5][0])
        for k, bead in enumerate(hi5):
            deg = 360 * k / 20
            in_gap = 55 < deg < 130
            back = in_gap and (u > 0.1 + (deg - 55) / 75 * 0.65)
            key(bead, f, loc=bead.location, scale=(1e-4,) * 3 if (in_gap and not back) else (1, 1, 1))
    outro_tick(f, t)
    key_l.data.energy = 11 * (1 + boil.r.uniform(-0.012, 0.012)); key_l.data.keyframe_insert("energy", frame=f)

constant_interp()
run(sc, OPTS)
