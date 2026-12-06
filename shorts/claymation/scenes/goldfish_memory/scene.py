"""Claymation of "Do goldfish really forget in 3 seconds?" (plan data/plans/2026-12-06.json), SAMPLE of the first four narration scenes. Built on the vendored skill `.claude/skills/blender-claymation` (claylib).

Shots (cuts at the narration scene starts, from env CLAY_TIMELINE = timeline.json made by compose._voice_track):
  1  tank: a clay goldfish swims; cut to a clay stopwatch whose hand ticks three times, then a red clay cross squashes onto it ("That's a myth")
  2  table: a thought bubble, a magnifier and a clock pop up (where the myth stuck, what researchers found, how long they remember)
  3  a tower of clay "studies" is stacked by hand (thousands of studies)
  4  tank: a signal lamp lights up; over three "days" the fish learns to turn away before it
Run (bpy module):  CLAY_TIMELINE=timeline.json python scene.py -- --res 540 960 --samples 16 --out frames [--still F] [--range A B]
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", ".claude", "skills", "blender-claymation", "scripts"))
from claylib import *  # noqa: E402,F403
from mathutils import Matrix  # noqa: E402

TL = json.load(open(os.environ["CLAY_TIMELINE"]))["timeline"]
OPTS = cli("goldfish")
T = lambda i: (TL[i][0], TL[i][1])                    # (start, end) of narration scene i (0-based)
END = T(3)[1] + 0.4
NF = int(math.ceil(END * FPS)) + 1
fr = lambda t: int(round(t * FPS)) + 1

reset()
sc = setup_render(res=OPTS["res"], samples=OPTS["samples"], frames=NF)
sc.view_settings.exposure = -1.35
world((0.55, 0.50, 0.45), 0.25)

# ------------------------------------------------------------------ materials
def cm(name, col, **kw):
    kw.setdefault("rough", 0.65); kw.setdefault("sss", 0.04); kw.setdefault("bump", 0.5); kw.setdefault("thumb", 0.3); kw.setdefault("scale", 0.25); kw.setdefault("bumpdist", 1.5)
    return clay(name, col, **kw)

orange = cm("orange", (0.95, 0.40, 0.07)); orange2 = cm("orange2", (0.98, 0.58, 0.15)); white = cm("white", (0.92, 0.9, 0.84), scale=0.2)
blue = cm("blue", (0.20, 0.50, 0.72)); sand = cm("sand", (0.82, 0.70, 0.50)); green = cm("green", (0.22, 0.55, 0.28)); pink = cm("pink", (0.85, 0.45, 0.50))
red = cm("red", (0.80, 0.15, 0.12)); yellow = cm("yellow", (0.95, 0.76, 0.12)); grey = cm("grey", (0.45, 0.45, 0.48)); wood = cm("wood", (0.50, 0.32, 0.20))
eye_b = glossy_black()
slab_cols = [cm(f"slab{i}", c) for i, c in enumerate(((0.85, 0.35, 0.25), (0.25, 0.5, 0.78), (0.93, 0.72, 0.15), (0.35, 0.65, 0.4), (0.7, 0.4, 0.7)))]
lamp_glow = emissive("lamp", (1.0, 0.85, 0.35), 25.0)

STATIONS = {"tank": 0.0, "table": 0.8, "tower": 1.6}
WALLS = {"tank": ((0.80, 0.88, 0.84), (0.55, 0.40, 0.28)), "table": ((0.93, 0.84, 0.70), (0.25, 0.42, 0.32)), "tower": ((0.88, 0.80, 0.90), (0.30, 0.34, 0.50))}
for nm, sx in STATIONS.items():
    w, t = WALLS[nm]
    rounded_box(f"tab_{nm}", (0.7, 0.9, 0.02), (sx, -0.3, -0.01), 0.004, cm(f"tab_{nm}", t, scale=0.5))
    rounded_box(f"wal_{nm}", (0.7, 0.02, 0.5), (sx, 0.13, 0.2), 0.004, cm(f"wal_{nm}", w, scale=0.2, bump=0.2, thumb=0.0))
    glow = emissive(f"bok_{nm}", (1.0, 0.8, 0.5), 12.0)
    for k, (x, z) in enumerate(((-0.17, 0.12), (-0.09, 0.2), (0.07, 0.15), (0.16, 0.1))):
        sphere(f"bk_{nm}{k}", 0.004, (sx + x, 0.2, z), mat=glow, segs=12, rings=6)

# ------------------------------------------------------------------ the tank (open front) with sand, castle, weed
TX = STATIONS["tank"]
rounded_box("tank_back", (0.15, 0.012, 0.16), (TX, 0.03, 0.09), 0.003, blue)
rounded_box("tank_base", (0.15, 0.07, 0.014), (TX, 0.0, 0.007), 0.003, wood)
rounded_box("tank_l", (0.009, 0.07, 0.16), (TX - 0.0705, 0.0, 0.09), 0.003, wood)
rounded_box("tank_r", (0.009, 0.07, 0.16), (TX + 0.0705, 0.0, 0.09), 0.003, wood)
rounded_box("sand", (0.132, 0.058, 0.012), (TX, 0.0, 0.019), 0.004, sand, lumpy=0.0012)
for k, (x, h) in enumerate(((-0.045, 0.024), (-0.034, 0.03), (-0.056, 0.02))):
    rounded_box(f"castle{k}", (0.011, 0.011, h), (TX + x, 0.018, 0.025 + h / 2), 0.002, pink, lumpy=0.0004)
weeds = []
for k, (x, h) in enumerate(((0.03, 0.05), (0.042, 0.065), (0.054, 0.045))):
    for j in range(2):
        w = sphere(f"weed{k}{j}", 0.0055, (TX + x + j * 0.004, 0.012, 0.027 + h / 2), (1, 1, h / 0.0055 / 2), green, lumpy=0.0003)
        weeds.append((w, TX + x + j * 0.004, 0.027 + h / 2))

# ------------------------------------------------------------------ the goldfish: a root, a body, a tail on a pivot, fins and bead eyes
def make_fish():
    root = empty("fish")
    body = sphere("fbody", 0.022, (0, 0, 0), (1, 0.55, 0.68), orange, lumpy=0.0007, seed=3)
    belly = sphere("fbelly", 0.016, (0.002, -0.001, -0.004), (1, 0.55, 0.6), orange2, lumpy=0.0004, seed=4)
    pivot = empty("tailpivot", (-0.02, 0, 0))
    tail = sphere("ftail", 0.014, (-0.012, 0, 0), (0.8, 0.12, 1.0), orange2, lumpy=0.0004, seed=5)
    dorsal = sphere("fdorsal", 0.009, (-0.002, 0, 0.014), (1.1, 0.12, 0.8), orange2, lumpy=0.0003, seed=6)
    ew = sphere("feyew", 0.0036, (0.013, -0.0075, 0.004), mat=white, segs=24, rings=12)
    ep = sphere("feyep", 0.0021, (0.0148, -0.0098, 0.0042), mat=eye_b, segs=16, rings=8)
    for o in (body, belly, pivot, dorsal, ew, ep):
        parent(o, root)
    parent(tail, pivot)
    return root, pivot, body

fish, tailp, fbody = make_fish()

# ------------------------------------------------------------------ signal lamp (shot 4)
lamp_base = cylinder("lamp_base", 0.006, 0.01, (TX + 0.058, -0.012, 0.145), 24, grey)
lamp = sphere("lamp", 0.0085, (TX + 0.058, -0.012, 0.158), mat=cm("lampclay", (0.9, 0.85, 0.5)), lumpy=0.0004)
lamp_light = point_light("lamplight", (TX + 0.05, -0.04, 0.15), 0.0, radius=0.004, color=(1.0, 0.85, 0.4))

# ------------------------------------------------------------------ table props (shot 2): thought bubble, magnifier, clock
SX = STATIONS["table"]
def clock(name, loc, r=0.019):
    d = cylinder(name + "_d", r, 0.008, loc, 40, white, rot=(math.pi / 2, 0, 0)); smooth(d)
    ring = bpy.data.objects.new(name + "_ring", None)
    bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=0.0028, location=(loc[0], loc[1] - 0.004, loc[2]), rotation=(math.pi / 2, 0, 0), major_segments=40, minor_segments=12)
    rg = bpy.context.active_object; assign(rg, red); smooth(rg)
    hand_piv = empty(name + "_hand", (loc[0], loc[1] - 0.0055, loc[2]))
    hand = rounded_box(name + "_h", (0.0025, 0.002, r * 0.75), (loc[0], loc[1] - 0.0055, loc[2] + r * 0.37), 0.0008, grey)
    parent(hand, hand_piv)
    return d, rg, hand_piv, hand

bubble = sphere("bubble", 0.016, (SX - 0.055, 0.0, 0.05), (1.3, 0.35, 1.0), white, lumpy=0.0004)
btail = sphere("btail", 0.005, (SX - 0.045, 0.0, 0.026), (1, 0.4, 1.2), white)
dots = [sphere(f"dot{k}", 0.0028, (SX - 0.067 + k * 0.012, -0.007, 0.05), mat=grey) for k in range(3)]
mag_ring = bpy.data.objects.new("mag", None)
bpy.ops.mesh.primitive_torus_add(major_radius=0.014, minor_radius=0.0032, location=(SX, -0.004, 0.056), rotation=(math.pi / 2, 0, 0), major_segments=40, minor_segments=12)
magr = bpy.context.active_object; assign(magr, yellow); smooth(magr)
maghandle = cylinder("maghandle", 0.0028, 0.026, (SX + 0.0185, -0.004, 0.0375), 16, wood, rot=(0, math.radians(135), 0)); smooth(maghandle)
magfind = sphere("magfind", 0.0045, (SX, -0.006, 0.056), mat=orange, lumpy=0.0002)
cd, crg, chp, chd = clock("clock2", (SX + 0.058, 0.0, 0.05))
sw_d, sw_r, sw_hp, sw_h = clock("stopwatch", (SX, 0.0, 0.042), 0.03)         # shot 1b reuses this station's table
crown = cylinder("crown", 0.005, 0.008, (SX, 0.0, 0.076), 20, grey)
cross_a = cylinder("crossa", 0.005, 0.09, (SX, -0.012, 0.045), 20, red, rot=(0, math.radians(45), math.radians(0)))
cross_b = cylinder("crossb", 0.005, 0.09, (SX, -0.012, 0.045), 20, red, rot=(0, math.radians(-45), 0))
for o in (cross_a, cross_b):
    smooth(o)

# ------------------------------------------------------------------ the tower of studies (shot 3)
TWX = STATIONS["tower"]
rnd = Boil(11).r
slabs = []
for k in range(40):
    s = rounded_box(f"study{k}", (0.05, 0.036, 0.0028), (TWX + rnd.uniform(-0.003, 0.003), rnd.uniform(-0.002, 0.002), 0.0015 + k * 0.0031), 0.0008, slab_cols[k % 5], rot=(0, 0, rnd.uniform(-0.12, 0.12)))
    slabs.append(s)

# ------------------------------------------------------------------ lights and camera (cut with the shots)
key_l = area_light("key", (-0.25, -0.35, 0.34), (0, 0, 0.05), 11, 0.35, (1.0, 0.95, 0.88))
fill_l = area_light("fill", (0.35, -0.3, 0.15), (0, 0, 0.05), 2.2, 0.5, (0.75, 0.85, 1.0))
rim_l = area_light("rim", (0.0, 0.3, 0.3), (0, 0, 0.05), 5, 0.3, (1.0, 0.92, 0.8))
cam = camera((0, -0.5, 0.083), (0, 0, 0.078), lens=50, fstop=6.0, focus=0.5)
SHOTS = [  # (start s, end s, station, cam offset, cam target z)
    (0.0, T(0)[0] + (T(0)[1] - T(0)[0]) * 0.55, "tank", (0, -0.5, 0.083), 0.078),
    (T(0)[0] + (T(0)[1] - T(0)[0]) * 0.55, T(1)[0], "table", (0, -0.40, 0.055), 0.045),
    (T(1)[0], T(2)[0], "table", (0, -0.42, 0.065), 0.052),
    (T(2)[0], T(3)[0], "tower", (0, -0.5, 0.085), 0.075),
    (T(3)[0], END, "tank", (0, -0.5, 0.083), 0.078),
]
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

# ------------------------------------------------------------------ animation, every frame keyed then held (stop motion on twos)
boil = Boil(3, amp=0.0002, rot=0.006)
def fish_state(f):
    """(x, z, yaw, tail_deg) for the fish at frame f. Shot 1: a slow cruise. Shot 4: three 'days', the fish turns away from the lamp earlier each time."""
    t = (f - 1) / FPS
    s4a, s4b = T(3)
    if t < T(0)[0] + (T(0)[1] - T(0)[0]) * 0.58:                       # cruise left to right
        u = t / max(0.1, T(0)[0] + (T(0)[1] - T(0)[0]) * 0.55)
        return (lerp(-0.045, 0.04, min(1, u)), 0.095 + 0.006 * math.sin(t * 2.2), 0.0, 22 * math.sin(t * 9))
    if t < s4a:
        return (0.04, 0.095, 0.0, 0.0)
    cyc = (s4b - s4a) / 3
    k = min(2, int((t - s4a) / cyc))
    u = ((t - s4a) - k * cyc) / cyc
    reach = (0.052, 0.036, 0.004)[k]                                  # how far toward the lamp before turning
    start = -0.045
    z = 0.1 + 0.005 * math.sin(t * 2.0)
    if u < 0.45:
        e = ease(u / 0.45)
        return (lerp(start, reach, e), z, 0.0, 22 * math.sin(t * 9))
    if u < 0.55:                                                      # turn (and, on the first days, a startled bump)
        w = (u - 0.45) / 0.1
        bump = (0.006 * math.sin(math.pi * w)) if k == 0 else 0.0
        return (reach - bump, z, math.pi * ease(w), 10 * math.sin(t * 20))
    e = ease((u - 0.55) / 0.45)
    return (lerp(reach, start, e), z, math.pi, 22 * math.sin(t * 9))

def clamp_fish(x):
    return max(-0.058, min(0.058, x))

lamp_on = lambda t: T(3)[0] + 0.1 <= t
for f in range(1, NF + 1):
    t = (f - 1) / FPS
    x, z, yaw, tail = fish_state(f)
    b = boil.v()
    in_tank = (t < T(0)[0] + (T(0)[1] - T(0)[0]) * 0.58) or t >= T(3)[0]
    # turning: rotate the nose toward the camera/away to 90 degrees, then mirror (scale x = -1) so the eye stays on the camera side
    flip = yaw > math.pi / 2
    eff = (yaw - math.pi) if flip else yaw
    sc_x = -1.0 if flip else 1.0
    vis = 1.0 if in_tank else 1e-4
    key(fish, f, loc=(TX + clamp_fish(x) + b.x, b.y, (z if in_tank else 0.095)) if in_tank else (TX, 0, 0.095), rot=(0, 0, eff), scale=(sc_x * vis, vis, vis))
    tailp.rotation_euler = (0, 0, math.radians(tail)); tailp.keyframe_insert("rotation_euler", frame=f)
    for i, (w, x0, z0) in enumerate(weeds):                           # weed sways, stepped
        w.location = (x0 + 0.0025 * math.sin(t * 1.6 + i), w.location.y, z0); w.keyframe_insert("location", frame=f)
    # lamp: glows during the signal phase of each day (shot 4)
    glow_on = 0.0
    if T(3)[0] <= t < T(3)[1]:
        cyc = (T(3)[1] - T(3)[0]) / 3
        u = ((t - T(3)[0]) % cyc) / cyc
        glow_on = 1.0 if 0.12 < u < 0.62 else 0.0
    lamp_light.data.energy = 0.45 * glow_on; lamp_light.data.keyframe_insert("energy", frame=f)
    lamp.scale = (1 + 0.12 * glow_on, 1 + 0.12 * glow_on, 1 + 0.12 * glow_on); lamp.keyframe_insert("scale", frame=f)
    key_l.data.energy = 11 * (1 + boil.r.uniform(-0.012, 0.012)); key_l.data.keyframe_insert("energy", frame=f)

def pop_in(ob, t0, final=(1, 1, 1), dur=0.5, rise=0.0, keep_loc=None):
    f0, n = fr(t0), max(2, int(dur * FPS))
    base = ob.location.copy() if keep_loc is None else keep_loc
    key(ob, 1, scale=(1e-4, 1e-4, 1e-4))
    key(ob, max(1, f0 - 1), scale=(1e-4, 1e-4, 1e-4), loc=(base.x, base.y, base.z + rise))
    for i in range(1, n + 1):
        e = ease_out_back(i / n, 1.7)
        q = 1 + 0.12 * math.sin(math.pi * i / n) * (1 - i / n)
        key(ob, f0 + i, scale=(final[0] * e * q, final[1] * e, final[2] * e / q), loc=(base.x, base.y, base.z + rise * (1 - ease(i / n))))
    key(ob, f0 + n + 1, scale=final, loc=base)

# shot 1b: the stopwatch ticks three times, then the red cross squashes onto it ("That's a myth")
b1 = T(0)[0] + (T(0)[1] - T(0)[0]) * 0.55
for o in (sw_d, sw_r, crown):
    pop_in(o, b1 + 0.05, dur=0.4)
tick_t = [b1 + 0.7 + k * 0.5 for k in range(3)]
for f in range(1, NF + 1):
    t = (f - 1) / FPS
    ang = -sum(120 for tt in tick_t if t >= tt)
    key(sw_hp, f, rot=(0, math.radians(ang) * -1 + 0.0, 0), scale=(1, 1, 1) if t >= b1 else (1e-4, 1e-4, 1e-4))
cross_t = T(0)[1] - 0.9
for o in (cross_a, cross_b):
    f0 = fr(cross_t)
    key(o, 1, scale=(1e-4, 1e-4, 1e-4))
    key(o, f0 - 1, scale=(1e-4, 1e-4, 1e-4), loc=(SX, -0.012, 0.16))
    for i in range(0, 5):
        e = i / 4
        key(o, f0 + i, scale=(1, 1, 1), loc=(SX, -0.012, lerp(0.16, 0.045, ease(e) ** 1.4)))
    for i in range(0, 6):                                              # squash on landing
        s = 1 - 0.1 * math.sin(math.pi * i / 5)
        key(o, f0 + 5 + i, scale=(1 + (1 - s) * 1.5, 1 + (1 - s) * 1.5, s), loc=(SX, -0.012, 0.045))
    key(o, f0 + 11, scale=(1, 1, 1), loc=(SX, -0.012, 0.045))
# shot 2: three props pop as the narration names them
s2a, s2b = T(1)
for k, (objs, t0) in enumerate((([bubble, btail] + dots, s2a + 1.0), ([magr, maghandle, magfind], s2a + 1.0 + (s2b - s2a) * 0.3), ([cd, crg, chp, chd], s2a + 1.0 + (s2b - s2a) * 0.62))):
    for o in objs:
        pop_in(o, t0 + 0.0, dur=0.5, rise=0.02)
# stopwatch parts are hidden after shot 1b (they share the table), and shot-2 props are hidden before shot 2
for o in (sw_d, sw_r, crown, sw_hp, sw_h, cross_a, cross_b):
    key(o, fr(s2a), scale=(1e-4, 1e-4, 1e-4))

# shot 3: the tower is stacked slab by slab
s3a, s3b = T(2)
for k, s_ in enumerate(slabs):
    t0 = s3a + 0.4 + k * (s3b - s3a - 1.2) / len(slabs)
    base = s_.location.copy()
    f0 = fr(t0)
    key(s_, 1, scale=(1e-4, 1e-4, 1e-4))
    key(s_, max(1, f0 - 1), scale=(1e-4, 1e-4, 1e-4), loc=(base.x, base.y, base.z + 0.04))
    key(s_, f0, scale=(1, 1, 1), loc=(base.x, base.y, base.z + 0.02))
    key(s_, f0 + 1, scale=(1.04, 1.04, 0.7), loc=base)
    key(s_, f0 + 2, scale=(1, 1, 1), loc=base)
constant_interp()
run(sc, OPTS)
