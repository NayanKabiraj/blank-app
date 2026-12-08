"""Shared clay prop library for authored claymation scenes (extracted from the goldfish sample, grows with every video; index in LIBRARY.md).

Import inside a scene script that already did `from claylib import *` (claylib = the vendored skill's helpers). Every builder returns the objects it made so the scene can pop, hide or animate them.
All sizes are metres of a tabletop miniature (a prop 3-6 cm, camera about 0.45 m away). Materials are created once per name (`cm`)."""
import math

import bpy  # noqa: F401  (provided by the bpy module)
from claylib import *  # noqa: F401,F403

_MATS = {}
FPS_ = FPS


def cm(name, col, **kw):
    """A plasticine material, created once per name."""
    if name not in _MATS:
        kw.setdefault("rough", 0.65); kw.setdefault("sss", 0.04); kw.setdefault("bump", 0.5); kw.setdefault("thumb", 0.3); kw.setdefault("scale", 0.25); kw.setdefault("bumpdist", 1.5)
        _MATS[name] = clay(name, col, **kw)
    return _MATS[name]


COLORS = {"orange": (0.95, 0.40, 0.07), "orange2": (0.98, 0.58, 0.15), "white": (0.92, 0.90, 0.84), "blue": (0.20, 0.50, 0.72), "sand": (0.82, 0.70, 0.50), "green": (0.22, 0.55, 0.28),
          "pink": (0.85, 0.45, 0.50), "red": (0.80, 0.15, 0.12), "yellow": (0.95, 0.76, 0.12), "grey": (0.45, 0.45, 0.48), "wood": (0.50, 0.32, 0.20), "purple": (0.55, 0.35, 0.70), "black": (0.04, 0.04, 0.05)}


def mat(name):
    return cm(name, COLORS[name], scale=0.2 if name == "white" else 0.25)


def fr(t):
    return int(round(t * FPS_)) + 1


# ------------------------------------------------------------------ sets
def station(name, sx, wall_rgb, table_rgb):
    """A tabletop with a backdrop wall and four out-of-focus fairy-light bokeh discs behind it."""
    rounded_box(f"tab_{name}", (0.7, 0.9, 0.02), (sx, -0.3, -0.01), 0.004, cm(f"tab_{name}", table_rgb, scale=0.5))
    rounded_box(f"wal_{name}", (0.7, 0.02, 0.5), (sx, 0.13, 0.2), 0.004, cm(f"wal_{name}", wall_rgb, scale=0.2, bump=0.2, thumb=0.0))
    glow = emissive(f"bok_{name}", (1.0, 0.8, 0.5), 12.0)
    for k, (x, z) in enumerate(((-0.17, 0.12), (-0.09, 0.2), (0.07, 0.15), (0.16, 0.1))):
        sphere(f"bk_{name}{k}", 0.004, (sx + x, 0.2, z), mat=glow, segs=12, rings=6)


def tank(tx):
    """An open-front clay aquarium (blue back panel, wooden frame, sand, a pink castle, green weed). Returns the weed list [(obj, x0, z0)] for the sway animation."""
    rounded_box("tank_back", (0.15, 0.012, 0.16), (tx, 0.03, 0.09), 0.003, mat("blue"))
    rounded_box("tank_base", (0.15, 0.07, 0.014), (tx, 0.0, 0.007), 0.003, mat("wood"))
    rounded_box("tank_l", (0.009, 0.07, 0.16), (tx - 0.0705, 0.0, 0.09), 0.003, mat("wood"))
    rounded_box("tank_r", (0.009, 0.07, 0.16), (tx + 0.0705, 0.0, 0.09), 0.003, mat("wood"))
    rounded_box("sand", (0.132, 0.058, 0.012), (tx, 0.0, 0.019), 0.004, mat("sand"), lumpy=0.0012)
    for k, (x, h) in enumerate(((-0.045, 0.024), (-0.034, 0.03), (-0.056, 0.02))):
        rounded_box(f"castle{k}", (0.011, 0.011, h), (tx + x, 0.018, 0.025 + h / 2), 0.002, mat("pink"), lumpy=0.0004)
    weeds = []
    for k, (x, h) in enumerate(((0.03, 0.05), (0.042, 0.065), (0.054, 0.045))):
        for j in range(2):
            w = sphere(f"weed{k}{j}", 0.0055, (tx + x + j * 0.004, 0.012, 0.027 + h / 2), (1, 1, h / 0.0055 / 2), mat("green"), lumpy=0.0003)
            weeds.append((w, tx + x + j * 0.004, 0.027 + h / 2))
    return weeds


# ------------------------------------------------------------------ characters and props
def fish(name="fish", s=1.0, body_mat="orange", fin_mat="orange2"):
    """A clay goldfish: body, belly, tail on a pivot, dorsal fin, bead eye on the -Y (camera) side. Returns (root, tail_pivot). Face +X; to swim the other way mirror the root's X scale (keeps the eye on camera)."""
    root = empty(name)
    parts = [sphere(name + "_body", 0.022 * s, (0, 0, 0), (1, 0.55, 0.68), mat(body_mat), lumpy=0.0007 * s, seed=3),
             sphere(name + "_belly", 0.016 * s, (0.002 * s, -0.001 * s, -0.004 * s), (1, 0.55, 0.6), mat(fin_mat), lumpy=0.0004 * s, seed=4),
             sphere(name + "_dorsal", 0.009 * s, (-0.002 * s, 0, 0.014 * s), (1.1, 0.12, 0.8), mat(fin_mat), lumpy=0.0003 * s, seed=6),
             sphere(name + "_eyew", 0.0036 * s, (0.013 * s, -0.0075 * s, 0.004 * s), mat=mat("white"), segs=24, rings=12),
             sphere(name + "_eyep", 0.0021 * s, (0.0148 * s, -0.0098 * s, 0.0042 * s), mat=glossy_black(), segs=16, rings=8)]
    piv = empty(name + "_tailpivot", (-0.02 * s, 0, 0))
    tail = sphere(name + "_tail", 0.014 * s, (-0.012 * s, 0, 0), (0.8, 0.12, 1.0), mat(fin_mat), lumpy=0.0004 * s, seed=5)
    for o in parts + [piv]:
        parent(o, root)
    parent(tail, piv)
    return root, piv


def clock(name, loc, r=0.019):
    """A clock / stopwatch face with a red rim and one hand on a pivot. Returns (face, rim, hand_pivot, hand)."""
    d = cylinder(name + "_d", r, 0.008, loc, 40, mat("white"), rot=(math.pi / 2, 0, 0)); smooth(d)
    bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=0.0028, location=(loc[0], loc[1] - 0.004, loc[2]), rotation=(math.pi / 2, 0, 0), major_segments=40, minor_segments=12)
    rg = bpy.context.active_object; assign(rg, mat("red")); smooth(rg); rg.name = name + "_rim"
    hp = empty(name + "_hand", (loc[0], loc[1] - 0.0055, loc[2]))
    hand = rounded_box(name + "_h", (0.0025, 0.002, r * 0.75), (loc[0], loc[1] - 0.0055, loc[2] + r * 0.37), 0.0008, mat("grey"))
    parent(hand, hp)
    return d, rg, hp, hand


def speech_bubble(name, loc, dots=3):
    b = sphere(name, 0.016, loc, (1.3, 0.35, 1.0), mat("white"), lumpy=0.0004)
    t = sphere(name + "_tail", 0.005, (loc[0] + 0.01, loc[1], loc[2] - 0.024), (1, 0.4, 1.2), mat("white"))
    ds = [sphere(f"{name}_dot{k}", 0.0028, (loc[0] - 0.012 + k * 0.012, loc[1] - 0.007, loc[2]), mat=mat("grey")) for k in range(dots)]
    return [b, t] + ds


def magnifier(name, loc, found="orange"):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.014, minor_radius=0.0032, location=(loc[0], loc[1] - 0.004, loc[2]), rotation=(math.pi / 2, 0, 0), major_segments=40, minor_segments=12)
    ring = bpy.context.active_object; assign(ring, mat("yellow")); smooth(ring); ring.name = name + "_ring"
    handle = cylinder(name + "_handle", 0.0028, 0.026, (loc[0] + 0.0185, loc[1] - 0.004, loc[2] - 0.0185), 16, mat("wood"), rot=(0, math.radians(135), 0)); smooth(handle)
    dot = sphere(name + "_found", 0.0045, (loc[0], loc[1] - 0.006, loc[2]), mat=mat(found), lumpy=0.0002)
    return [ring, handle, dot]


def heart(name, loc, s=1.0, m="red"):
    a = sphere(name + "_a", 0.011 * s, (loc[0] - 0.0085 * s, loc[1], loc[2] + 0.006 * s), (1, 0.7, 1), mat(m), lumpy=0.0003)
    b = sphere(name + "_b", 0.011 * s, (loc[0] + 0.0085 * s, loc[1], loc[2] + 0.006 * s), (1, 0.7, 1), mat(m), lumpy=0.0003)
    c = bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.0195 * s, depth=0.026 * s, location=(loc[0], loc[1], loc[2] - 0.0035 * s), rotation=(math.pi, 0, 0))
    c = bpy.context.active_object; c.scale = (1, 0.7, 1); assign(c, mat(m)); smooth(c); c.name = name + "_c"
    return [a, b, c]


def bell(name, loc, m="yellow"):
    body = sphere(name + "_b", 0.014, (loc[0], loc[1], loc[2]), (1, 0.8, 1.1), mat(m), lumpy=0.0003)
    rim = cylinder(name + "_r", 0.0165, 0.004, (loc[0], loc[1], loc[2] - 0.013), 32, mat(m)); smooth(rim)
    clap = sphere(name + "_c", 0.0042, (loc[0], loc[1], loc[2] - 0.019), mat=mat("grey"))
    return [body, rim, clap]


def megaphone(name, loc, m="orange"):
    cone = bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=0.016, radius2=0.005, depth=0.032, location=loc, rotation=(0, math.radians(90), 0))
    cone = bpy.context.active_object; assign(cone, mat(m)); smooth(cone); cone.name = name
    grip = rounded_box(name + "_grip", (0.008, 0.008, 0.014), (loc[0] + 0.004, loc[1], loc[2] - 0.016), 0.002, mat("grey"))
    return [cone, grip]


def podium(name, loc, m="wood"):
    return [rounded_box(name, (0.04, 0.03, 0.03), (loc[0], loc[1], loc[2]), 0.003, mat(m), lumpy=0.0006)]


def car(name, loc):
    """A small clay toy car (body, cab, four wheels). Returns (root, parts); animate the root."""
    root = empty(name, loc)
    parts = [rounded_box(name + "_body", (0.05, 0.026, 0.014), (loc[0], loc[1], loc[2] + 0.009), 0.003, mat("blue"), lumpy=0.0004),
             rounded_box(name + "_cab", (0.024, 0.022, 0.012), (loc[0] - 0.004, loc[1], loc[2] + 0.021), 0.003, mat("blue"), lumpy=0.0004)]
    for k, (x, y) in enumerate(((-0.016, -0.014), (0.016, -0.014), (-0.016, 0.014), (0.016, 0.014))):
        parts.append(cylinder(f"{name}_w{k}", 0.007, 0.005, (loc[0] + x, loc[1] + y, loc[2] + 0.007), 24, mat("black"), rot=(math.pi / 2, 0, 0)))
    for o in parts:
        parent(o, root)
    return root, parts


def face_card(name, loc, happy=True, m="yellow"):
    """A round face card: two bead eyes and a smile (U) or a frown (n) made of small black clay beads."""
    d = cylinder(name + "_d", 0.017, 0.006, loc, 40, mat(m), rot=(math.pi / 2, 0, 0)); smooth(d)
    out = [d] + [sphere(f"{name}_e{k}", 0.0024, (loc[0] + x, loc[1] - 0.004, loc[2] + 0.005), mat=mat("black"), segs=12, rings=6) for k, x in enumerate((-0.006, 0.006))]
    for k in range(7):
        u = (k - 3) / 3
        dz = (0.0045 * u * u - 0.0095) if happy else (-0.0045 * u * u - 0.003)
        out.append(sphere(f"{name}_m{k}", 0.0016, (loc[0] + u * 0.0075, loc[1] - 0.0038, loc[2] + dz), mat=mat("black"), segs=10, rings=5))
    return out


def question_mark(name, loc, s=1.0, m="purple"):
    """A clay "?" built from a chain of beads: a hook (about 3/4 of a circle), a short stem and a dot."""
    out = []
    pts = [(0.0075 * s * math.cos(math.radians(a)), 0.012 * s + 0.0075 * s * math.sin(math.radians(a))) for a in range(200, -80, -30)]
    pts += [(0.0, 0.002 * s), (0.0, -0.003 * s)]
    for k, (x, z) in enumerate(pts):
        out.append(sphere(f"{name}_b{k}", 0.0031 * s, (loc[0] + x, loc[1], loc[2] + z), mat=mat(m), segs=14, rings=7))
    out.append(sphere(f"{name}_dot", 0.0038 * s, (loc[0], loc[1], loc[2] - 0.0115 * s), mat=mat(m), segs=16, rings=8))
    return out


# ------------------------------------------------------------------ animation helpers
def hide(ob):
    key(ob, 1, scale=(1e-4, 1e-4, 1e-4))


def pop_in(ob, t0, final=(1, 1, 1), dur=0.5, rise=0.0):
    """Hidden until t0, then scale up with overshoot and a little squash (stop-motion pop), optionally rising into place."""
    f0, n = fr(t0), max(2, int(dur * FPS_))
    base = ob.location.copy()
    key(ob, 1, scale=(1e-4, 1e-4, 1e-4))
    key(ob, max(1, f0 - 1), scale=(1e-4, 1e-4, 1e-4), loc=(base.x, base.y, base.z + rise))
    for i in range(1, n + 1):
        e = ease_out_back(i / n, 1.7)
        q = 1 + 0.12 * math.sin(math.pi * i / n) * (1 - i / n)
        key(ob, f0 + i, scale=(final[0] * e * q, final[1] * e, final[2] * e / q), loc=(base.x, base.y, base.z + rise * (1 - ease(i / n))))
    key(ob, f0 + n + 1, scale=final, loc=base)


def bounce(ob, t0, height=0.01, n=3, period=0.5):
    """Hop in place n times (squash, stretch, land)."""
    base = ob.location.copy()
    f0, per = fr(t0), max(3, int(period * FPS_))
    for k in range(n):
        for i in range(per + 1):
            u = i / per
            z = base.z + height * 4 * u * (1 - u)
            sq = 1 + 0.12 * (1 - abs(2 * u - 1)) - 0.12 * (1 if i in (0, per) else 0)
            key(ob, f0 + k * per + i, loc=(base.x, base.y, z), scale=(1 / sq ** 0.5, 1 / sq ** 0.5, sq))
    key(ob, f0 + n * per + 1, loc=base, scale=(1, 1, 1))


# ------------------------------------------------------------------ added 7 Dec 2026 (chord_mood, slack_chip_shortage, ozone_vs_greenhouse)
def music_note(name, loc, s=1.0, m="purple"):
    """A clay eighth note: head (flat sphere), stem and flag. Returns the parts."""
    head = sphere(name + "_h", 0.008 * s, (loc[0], loc[1], loc[2]), (1.25, 0.8, 0.9), mat(m), lumpy=0.0003)
    stem = rounded_box(name + "_s", (0.0032 * s, 0.0032 * s, 0.03 * s), (loc[0] + 0.0092 * s, loc[1], loc[2] + 0.015 * s), 0.001, mat(m))
    flag = sphere(name + "_f", 0.006 * s, (loc[0] + 0.015 * s, loc[1], loc[2] + 0.027 * s), (1.0, 0.5, 1.4), mat(m), lumpy=0.0002)
    return [head, stem, flag]


def piano_keys(name, loc, n=8, key_w=0.011):
    """A row of white clay piano keys with black keys between (the black pattern of a real octave). Returns (keys, centres_x)."""
    out, xs = [], []
    x0 = loc[0] - key_w * n / 2
    for i in range(n):
        out.append(rounded_box(f"{name}_k{i}", (key_w * 0.92, 0.05, 0.008), (x0 + key_w * (i + 0.5), loc[1], loc[2] + 0.004), 0.0015, mat("white")))
        xs.append(x0 + key_w * (i + 0.5))
    for i in (0, 1, 3, 4, 5):
        if i + 1 < n:
            out.append(rounded_box(f"{name}_b{i}", (key_w * 0.55, 0.03, 0.007), (x0 + key_w * (i + 1), loc[1] + 0.01, loc[2] + 0.011), 0.001, mat("black")))
    return out, xs


def conveyor(name, loc, length=0.18):
    """A flat clay conveyor belt with two end rollers. Returns the parts; stripes are separate small boxes the scene slides."""
    belt = rounded_box(name + "_belt", (length, 0.04, 0.008), (loc[0], loc[1], loc[2] + 0.004), 0.002, mat("grey"))
    r1 = cylinder(name + "_r1", 0.006, 0.042, (loc[0] - length / 2, loc[1], loc[2] + 0.006), 24, mat("black"), rot=(math.pi / 2, 0, 0))
    r2 = cylinder(name + "_r2", 0.006, 0.042, (loc[0] + length / 2, loc[1], loc[2] + 0.006), 24, mat("black"), rot=(math.pi / 2, 0, 0))
    return [belt, r1, r2]


def chip(name, loc, s=1.0, m="green"):
    """An upright clay microchip facing the camera: a square body with small legs on the left and right edges. Returns the parts."""
    out = [rounded_box(name + "_b", (0.016 * s, 0.004 * s, 0.016 * s), loc, 0.001, mat("black"), lumpy=0.0001),
           rounded_box(name + "_d", (0.01 * s, 0.0045 * s, 0.01 * s), (loc[0], loc[1] - 0.0006 * s, loc[2]), 0.001, mat(m))]
    for k in range(4):
        for side in (-1, 1):
            out.append(rounded_box(f"{name}_l{k}{side}", (0.0036 * s, 0.0016 * s, 0.0016 * s), (loc[0] + side * 0.0098 * s, loc[1], loc[2] + (k - 1.5) * 0.0038 * s), 0.0004, mat("grey")))
    return out


def coin(name, loc, r=0.011, m="yellow"):
    return cylinder(name, r, 0.0035, loc, 32, mat(m), rot=(0, 0, 0))


def shield(name, loc, s=1.0, m="blue"):
    """A rounded clay shield (box plus a lower point) with a white bar, the 'insurance' icon."""
    a = rounded_box(name + "_a", (0.03 * s, 0.006 * s, 0.026 * s), (loc[0], loc[1], loc[2] + 0.006 * s), 0.004, mat(m), lumpy=0.0003)
    b = sphere(name + "_b", 0.015 * s, (loc[0], loc[1], loc[2] - 0.006 * s), (1, 0.2, 1.0), mat(m), lumpy=0.0003)
    bar = rounded_box(name + "_c", (0.004 * s, 0.002 * s, 0.02 * s), (loc[0], loc[1] - 0.0045 * s, loc[2] + 0.002 * s), 0.001, mat("white"))
    return [a, b, bar]


def planet(name, loc, r=0.035):
    """A clay Earth: blue ball with green continent lumps. Returns (root, parts); spin the root."""
    root = empty(name, loc)
    bpy.context.view_layer.update()              # a current parent matrix keeps the children where they were built
    parts = [sphere(name + "_o", r, loc, mat=mat("blue"), lumpy=0.0008, seed=2)]
    for k, (a, b, s) in enumerate(((0.5, 0.3, 0.38), (-0.9, -0.2, 0.3), (2.2, 0.4, 0.28), (3.6, -0.3, 0.34))):
        parts.append(sphere(f"{name}_c{k}", r * s, (loc[0] + r * 0.93 * math.cos(b) * math.sin(a), loc[1] - r * 0.93 * math.cos(b) * math.cos(a), loc[2] + r * 0.93 * math.sin(b)), (1, 1, 0.55), mat("green"), lumpy=0.0004))
    for o in parts:
        parent(o, root)
    return root, parts


def ring_segments(name, loc, radius, n=18, tube=0.0042, m="purple", plane="front"):
    """A ring made of n clay beads (so a gap can be opened and closed bead by bead). Returns the beads in order; ring faces the camera (XZ plane)."""
    beads = []
    for k in range(n):
        a = 2 * math.pi * k / n
        beads.append(sphere(f"{name}_{k}", tube, (loc[0] + radius * math.cos(a), loc[1], loc[2] + radius * math.sin(a)), (1.25, 1, 1), mat(m), segs=16, rings=8))
    return beads


def stamp(name, loc, m="red"):
    """A clay rubber stamp: a handle on a flat base. Returns the parts."""
    base = rounded_box(name + "_b", (0.022, 0.022, 0.006), (loc[0], loc[1], loc[2]), 0.002, mat(m))
    handle = sphere(name + "_h", 0.008, (loc[0], loc[1], loc[2] + 0.012), (1, 1, 1.2), mat(m), lumpy=0.0003)
    return [base, handle]


# ------------------------------------------------------------------ added 8 Dec 2026 (ship_of_theseus, spaced_practice, moon_illusion)
def plank(name, loc, w=0.05, h=0.012, m="wood", rot=0.0):
    """One clay plank (a long rounded box); `m` is a colour name from COLORS."""
    return rounded_box(name, (w, 0.02, h), loc, 0.002, mat(m), rot=(0, 0, rot), lumpy=0.0004)


def ship(name, loc, s=1.0, planks_m="wood", sail_m="white"):
    """A clay sailing ship seen from the side: a hull built of 5 separate stacked planks (so a plank can be swapped), a mast, a sail and a flag.
    Returns (planks, rest): `planks` are the hull planks bottom to top, `rest` the other parts."""
    planks = []
    for k, (w, dx) in enumerate(((0.07, 0.0), (0.085, 0.0), (0.10, 0.0), (0.11, 0.0), (0.12, 0.0))):
        planks.append(plank(f"{name}_pl{k}", (loc[0] + dx * s, loc[1], loc[2] + (0.006 + k * 0.0125) * s), w * s, 0.012 * s, planks_m))
    mast = cylinder(name + "_mast", 0.0025 * s, 0.10 * s, (loc[0], loc[1], loc[2] + 0.11 * s), 16, mat("wood"))
    sail = rounded_box(name + "_sail", (0.045 * s, 0.004 * s, 0.05 * s), (loc[0] + 0.004 * s, loc[1] - 0.006 * s, loc[2] + 0.115 * s), 0.002, mat(sail_m), lumpy=0.0004)
    flag = rounded_box(name + "_flag", (0.02 * s, 0.003 * s, 0.012 * s), (loc[0] + 0.012 * s, loc[1], loc[2] + 0.16 * s), 0.001, mat("red"))
    return planks, [mast, sail, flag]


def tree(name, loc, h=0.07, m="green"):
    """A clay tree: a trunk and a lumpy canopy. Returns the parts."""
    trunk = cylinder(name + "_t", 0.006, h, (loc[0], loc[1], loc[2] + h / 2), 20, mat("wood")); smooth(trunk)
    can = sphere(name + "_c", h * 0.5, (loc[0], loc[1], loc[2] + h * 1.05), (1, 0.9, 1), mat(m), lumpy=0.0012, seed=5)
    return [trunk, can]


def moon(name, loc, r=0.03):
    """A clay Moon: a pale grey lumpy ball with darker crater dimples."""
    parts = [sphere(name + "_b", r, loc, mat=cm("moon", (0.86, 0.84, 0.78), scale=0.2), lumpy=0.0009, seed=7)]
    for k, (a, b, s) in enumerate(((0.5, 0.3, 0.22), (-0.6, -0.2, 0.17), (0.1, -0.55, 0.14), (-0.3, 0.5, 0.12))):
        parts.append(sphere(f"{name}_cr{k}", r * s, (loc[0] + r * 0.95 * math.sin(a) * math.cos(b), loc[1] - r * 0.9, loc[2] + r * 0.9 * math.sin(b)), (1, 0.35, 1), cm("crater", (0.62, 0.60, 0.56)), segs=14, rings=7))
    return parts


def ruler(name, loc, w=0.16):
    """A flat clay ruler with tick marks. Returns the parts."""
    out = [rounded_box(name + "_b", (w, 0.004, 0.012), loc, 0.001, mat("yellow"))]
    for k in range(9):
        out.append(rounded_box(f"{name}_t{k}", (0.002, 0.003, 0.006 if k % 2 else 0.009), (loc[0] - w / 2 + (k + 0.5) * w / 9, loc[1] - 0.003, loc[2] - 0.0005), 0.0005, mat("black")))
    return out


def brain(name, loc, s=1.0):
    """A clay brain: pink lumpy lobes in two hemispheres with a groove and a small stem. Returns the parts."""
    parts = []
    for k, (dx, dz, r, c) in enumerate(((-0.011, 0.007, 0.013, "pink"), (0.011, 0.007, 0.013, "pink"), (-0.016, -0.004, 0.011, "orange2"), (0.016, -0.004, 0.011, "orange2"), (-0.006, -0.009, 0.01, "pink"), (0.006, -0.009, 0.01, "pink"))):
        parts.append(sphere(f"{name}_l{k}", r * s, (loc[0] + dx * s, loc[1], loc[2] + dz * s), (1, 0.8, 0.9), mat(c), lumpy=0.0015 * s, seed=2 + k))
    parts.append(rounded_box(name + "_g", (0.0015 * s, 0.026 * s, 0.022 * s), (loc[0], loc[1] - 0.004 * s, loc[2] + 0.004 * s), 0.0005, cm("groove", (0.55, 0.25, 0.3))))
    parts.append(sphere(name + "_st", 0.006 * s, (loc[0] + 0.012 * s, loc[1], loc[2] - 0.017 * s), (0.8, 0.8, 1.2), mat("pink"), lumpy=0.0006 * s))
    return parts
