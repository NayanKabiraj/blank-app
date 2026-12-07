"""Claymation of "Why do some chords sound happy or sad?" (7 Dec 2026), authored for the narration timeline (env CLAY_TIMELINE).

Shots (cut at the narration scene starts):
  0  one clay note bounces on a stair; a happy face card flips to a sad one as the note drops a step
  1  three props pop as the intro names them: note, a gap ruler, a heart-ear
  2  two clay towers (1 : 1.25 : 1.5 and 1 : 1.2 : 1.5): the middle block settles at its height, major slightly higher
  3  a piano: a clay ball hops four keys (major) then three keys (minor)
  4  a face card talks; a bead chain for the voice falls by one step and the face turns sad
  5  a stack of clay records grows while the ear-heart pulses ("learned")
  6  the two towers again: the middle block steps down and the face flips happy to sad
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

TL, T, END, NF, OPTS, sc = S.begin("chord")
ORDER = ["hook", "intro", "third", "keys", "voice", "learn", "step", "com", "out"]
WALLS = {"hook": ((0.86, 0.80, 0.93), (0.55, 0.40, 0.28)), "intro": ((0.93, 0.84, 0.70), (0.25, 0.42, 0.32)), "third": ((0.80, 0.88, 0.93), (0.60, 0.42, 0.28)),
         "keys": ((0.95, 0.88, 0.66), (0.30, 0.34, 0.50)), "voice": ((0.93, 0.80, 0.80), (0.28, 0.32, 0.45)), "learn": ((0.80, 0.88, 0.76), (0.55, 0.38, 0.30)),
         "step": ((0.86, 0.80, 0.93), (0.25, 0.42, 0.32)), "com": ((0.80, 0.88, 0.76), (0.55, 0.38, 0.30)), "out": ((0.95, 0.84, 0.62), (0.25, 0.42, 0.32))}
ST = S.stations(ORDER, WALLS)
rnd = Boil(7).r
UN = 0.06                                                            # metres per unit of tower height


def tower(name, x, ratios, cols):
    """Three clay blocks (bottom, middle, top) of heights proportional to the pitch ratios, sitting side by side as bars. Returns [(block, base_loc, height)]."""
    out = []
    for k, (r, c) in enumerate(zip(ratios, cols)):
        h = r * UN
        b = rounded_box(f"{name}{k}", (0.022, 0.022, h), (x + (k - 1) * 0.026, 0.0, h / 2), 0.003, mat(c), lumpy=0.0004)
        out.append((b, b.location.copy(), h))
    return out


# ---- shot 0: hook (note + faces)
HX = ST["hook"]
note0 = P.music_note("n0", (HX, 0.0, 0.052), 1.7)
happy0 = P.face_card("h0", (HX - 0.045, 0.02, 0.05), True, "yellow")
sad0 = P.face_card("s0", (HX - 0.045, 0.02, 0.05), False, "blue")
step_a = rounded_box("hs_a", (0.04, 0.03, 0.012), (HX - 0.01, 0.0, 0.006), 0.003, mat("orange2"))
step_b = rounded_box("hs_b", (0.04, 0.03, 0.026), (HX + 0.03, 0.0, 0.013), 0.003, mat("orange"))
# ---- shot 1: intro props
IX = ST["intro"]
i_note = P.music_note("in", (IX - 0.05, 0.0, 0.035), 1.4)
i_gap = [rounded_box("ig1", (0.012, 0.012, 0.03), (IX - 0.006, 0.0, 0.015), 0.002, mat("blue")), rounded_box("ig2", (0.012, 0.012, 0.043), (IX + 0.01, 0.0, 0.0215), 0.002, mat("pink"))]
i_ear = P.heart("ie", (IX + 0.052, 0.0, 0.042), 1.3)
# ---- shot 2: two towers
TX = ST["third"]
tw_major = tower("maj", TX - 0.05, (1.0, 1.25, 1.5), ("blue", "yellow", "red"))
tw_minor = tower("min", TX + 0.05, (1.0, 1.2, 1.5), ("blue", "pink", "red"))
# ---- shot 3: piano and hopping ball
KX = ST["keys"]
keys, kx = P.piano_keys("pk", (KX, 0.0, 0.0), 8, 0.0105)
ball = sphere("ball", 0.0075, (kx[0], 0.0, 0.02), mat=mat("orange"), lumpy=0.0003)
ball_face = [sphere("bfe", 0.0016, (kx[0] + 0.0025, -0.0068, 0.023), mat=mat("black"), segs=10, rings=5), sphere("bfe2", 0.0016, (kx[0] - 0.0025, -0.0068, 0.023), mat=mat("black"), segs=10, rings=5)]
for o in ball_face:
    parent(o, ball)
# ---- shot 4: talking face + voice beads
VX = ST["voice"]
vh = P.face_card("vh", (VX - 0.04, 0.0, 0.05), True, "yellow")
vs = P.face_card("vs", (VX - 0.04, 0.0, 0.05), False, "blue")
beads = [sphere(f"vb{k}", 0.0028, (VX - 0.012 + k * 0.0075, 0.0, 0.06), mat=mat("purple"), segs=12, rings=6) for k in range(11)]
# ---- shot 5: records + heart
LX = ST["learn"]
records = [cylinder(f"rec{k}", 0.019, 0.0035, (LX - 0.03 + (k % 2) * 0.003, 0.0, 0.002 + k * 0.0042), 40, mat("black" if k % 2 == 0 else "purple")) for k in range(9)]
for r_ in records:
    smooth(r_)
l_heart = P.heart("lh", (LX + 0.04, 0.0, 0.05), 1.5)
# ---- shot 6: towers again + face
SX = ST["step"]
tw2_major = tower("m2", SX - 0.05, (1.0, 1.25, 1.5), ("blue", "yellow", "red"))
tw2_minor = tower("n2", SX + 0.05, (1.0, 1.2, 1.5), ("blue", "pink", "red"))
sh = P.face_card("sh", (SX, 0.02, 0.095), True, "yellow")
ss = P.face_card("ss", (SX, 0.02, 0.095), False, "blue")
S.comments(ST["com"], T(7)[0])
outro_tick = S.outro(ST["out"], T(8)[0])
fish_out = P.music_note("on", (ST["out"], 0.0, 0.025), 2.0)

key_l, cam = S.rig([(0.0, "hook", (0, -0.42, 0.06), 0.045), (T(1)[0], "intro", (0, -0.40, 0.055), 0.04), (T(2)[0], "third", (0, -0.42, 0.065), 0.045),
                    (T(3)[0], "keys", (0, -0.24, 0.05), 0.012), (T(4)[0], "voice", (0, -0.40, 0.058), 0.05), (T(5)[0], "learn", (0, -0.42, 0.06), 0.035),
                    (T(6)[0], "step", (0, -0.44, 0.07), 0.055), (T(7)[0], "com", (0, -0.42, 0.06), 0.05), (T(8)[0], "out", (0, -0.42, 0.06), 0.05)], ST)

boil = Boil(3, amp=0.0002, rot=0.006)
s0a, s0b = T(0)
s3a, s3b = T(3)
s4a, s4b = T(4)
s5a, s5b = T(5)
s6a, s6b = T(6)

# ---- pop-ins
for objs, t0 in ((happy0, s0a + 0.1), (step_a, s0a + 0.1), (step_b, s0a + 0.4)):
    for o in (objs if isinstance(objs, list) else [objs]):
        pop_in(o, t0, dur=0.4, rise=0.02)
for objs, t0 in ((i_note, T(1)[0] + 0.3), (i_gap, T(1)[0] + 0.3 + (T(1)[1] - T(1)[0]) * 0.33), (i_ear, T(1)[0] + 0.3 + (T(1)[1] - T(1)[0]) * 0.62)):
    for o in objs:
        pop_in(o, t0, dur=0.5, rise=0.02)
for k, (b, base, h) in enumerate(tw_major + tw_minor):
    pop_in(b, T(2)[0] + 0.3 + k * 0.35, dur=0.4, rise=0.03)
for k, o in enumerate(keys):
    pop_in(o, s3a + 0.1 + k * 0.05, dur=0.3, rise=0.01)
for k, b in enumerate(beads):
    pop_in(b, s4a + 0.5 + k * 0.12, dur=0.25, rise=0.01)
for k, r_ in enumerate(records):
    pop_in(r_, s5a + 0.3 + k * (s5b - s5a - 1.2) / len(records), dur=0.3, rise=0.02)
pop_in(l_heart[0], s5a + 0.2, dur=0.4); pop_in(l_heart[1], s5a + 0.2, dur=0.4); pop_in(l_heart[2], s5a + 0.2, dur=0.4)
for (b, base, h) in tw2_major + tw2_minor:
    pop_in(b, s6a + 0.2, dur=0.4, rise=0.03)
for o in sh:
    pop_in(o, s6a + 0.3, dur=0.4, rise=0.02)
for o in fish_out:
    pop_in(o, T(8)[0] + 0.2, dur=0.5, rise=0.02)


def vis(obj, f, on):
    key(obj, f, scale=(1, 1, 1) if on else (1e-4, 1e-4, 1e-4))


def face_swap(happy, sad, f, show_sad, t0_ok):
    for o in happy:
        if t0_ok:
            vis(o, f, not show_sad)
    for o in sad:
        vis(o, f, show_sad and t0_ok)


for f in range(1, NF + 1):
    t = (f - 1) / FPS
    b = boil.v()
    # shot 0: the note hops up the stair then drops a step, the face flips to sad at the drop
    if s0a <= t < s0b:
        u = (t - s0a) / max(0.1, s0b - s0a)
        nx = HX - 0.01 + 0.04 * min(1, max(0, (u - 0.25) / 0.2)) - 0.04 * min(1, max(0, (u - 0.65) / 0.2))
        nz = 0.052 + 0.014 * min(1, max(0, (u - 0.25) / 0.2)) - 0.012 * min(1, max(0, (u - 0.65) / 0.2)) + 0.004 * abs(math.sin(t * 5))
        for o in note0:
            o.location = (o.location.x, o.location.y, o.location.z)
        key(note0[0], f, loc=(nx, 0.0, nz), scale=(1, 1, 1))
        key(note0[1], f, loc=(nx + 0.0156, 0.0, nz + 0.027), scale=(1, 1, 1))
        key(note0[2], f, loc=(nx + 0.0255, 0.0, nz + 0.049), scale=(1, 1, 1))
        sad_now = u > 0.7
        for o in happy0:
            vis(o, f, not sad_now and u > 0.02)
        for o in sad0:
            if u > 0.7 and u <= 0.72:
                pass
            vis(o, f, sad_now)
    # shot 2: middle blocks settle with a little wobble
    if T(2)[0] <= t < T(3)[0]:
        for (blk, base, h) in (tw_major[1], tw_minor[1]):
            blk.location = (base.x + b.x, base.y, base.z + 0.0007 * math.sin(t * 5)); blk.keyframe_insert("location", frame=f)
    # shot 3: ball hops four keys for major, then three keys for minor
    if s3a <= t < s3b:
        u = (t - s3a) / max(0.1, s3b - s3a)
        if u < 0.45:
            w = min(1, max(0, (u - 0.1) / 0.3)); n = 4
        else:
            w = min(1, max(0, (u - 0.55) / 0.3)); n = 3
        idx = w * n
        i0 = int(min(n - 1, math.floor(idx))) if w < 1 else n - 1
        fr_ = (idx - i0) if w < 1 else 1.0
        start_i = 0
        xa, xb = kx[start_i + i0], kx[start_i + i0 + 1]
        bx = lerp(xa, xb, ease(fr_)) if 0 < w else kx[0]
        bz = 0.022 + 0.018 * 4 * fr_ * (1 - fr_) if 0 < w < 1 else 0.022
        if u > 0.45 and w <= 0:
            bx = kx[0]
        key(ball, f, loc=(bx, 0.0, bz), scale=(1.0, 1.0, 1.0))
    else:
        key(ball, f, loc=(kx[0], 0.0, 0.022), scale=(1e-4, 1e-4, 1e-4))
    # shot 4: voice bead chain falls one step; the face turns sad
    if s4a <= t < s4b:
        u = (t - s4a) / max(0.1, s4b - s4a)
        drop = min(1, max(0, (u - 0.5) / 0.2))
        for k, bd in enumerate(beads):
            bd.location = (VX - 0.012 + k * 0.0075, 0.0, 0.06 - 0.016 * ease(drop) * (k / 10.0) + 0.001 * math.sin(t * 8 + k)); bd.keyframe_insert("location", frame=f)
        for o in vh:
            vis(o, f, u < 0.62 and u > 0.03)
        for o in vs:
            vis(o, f, u >= 0.62)
    else:
        for o in vs:
            vis(o, f, False)
    # shot 5: heart pulses as the stack grows
    if s5a <= t < s5b:
        pulse = 1 + 0.12 * abs(math.sin(t * 4))
        for o in l_heart:
            o.scale = (pulse, pulse, pulse); o.keyframe_insert("scale", frame=f)
    # shot 6: the minor tower's middle block steps down; the face flips to sad
    if s6a <= t < s6b:
        u = (t - s6a) / max(0.1, s6b - s6a)
        drop = ease(min(1, max(0, (u - 0.45) / 0.2)))
        blk, base, h = tw2_minor[1]
        blk.location = (base.x + b.x, base.y, base.z - 0.006 * drop); blk.keyframe_insert("location", frame=f)
        for o in sh:
            vis(o, f, u < 0.62)
        for o in ss:
            vis(o, f, u >= 0.62)
    else:
        for o in ss:
            vis(o, f, False)
    outro_tick(f, t)
    key_l.data.energy = 11 * (1 + boil.r.uniform(-0.012, 0.012)); key_l.data.keyframe_insert("energy", frame=f)

constant_interp()
run(sc, OPTS)
