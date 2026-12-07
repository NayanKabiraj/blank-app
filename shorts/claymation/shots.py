"""Boilerplate every authored clay scene needs, so a scene file only holds its own shots (shared since 7 Dec 2026; the goldfish sample still carries its own copy).

begin(name) -> (TL, T, END, NF, OPTS, sc); stations(order, walls) -> {name: x}; rig(shots, st) keys the camera and lights per shot (cuts at narration scene starts);
comments(KX, a) and outro(OX, a) add the two closing shots and return a per-frame tick function.
"""
import json
import math
import os

from claylib import *  # noqa: F401,F403
import props as P
from props import mat, fr, pop_in, bounce


def begin(name, exposure=-1.35):
    tl = json.load(open(os.environ["CLAY_TIMELINE"]))["timeline"]
    opts = cli(name)
    end = tl[-1][1] + 0.3 if tl[-1][1] > tl[-2][1] else tl[-1][1]
    nf = int(math.ceil(end * FPS)) + 1
    reset()
    sc = setup_render(res=opts["res"], samples=opts["samples"], frames=nf)
    sc.view_settings.exposure = exposure
    world((0.55, 0.50, 0.45), 0.25)
    return tl, (lambda i: (tl[i][0], tl[i][1])), end, nf, opts, sc


def stations(order, walls, step=0.8):
    st = {}
    for i, nm in enumerate(order):
        st[nm] = i * step
        P.station(nm, st[nm], *walls[nm])
    return st


KEY, FILL, RIM = ((-0.25, -0.35, 0.34), 11, (1.0, 0.95, 0.88)), ((0.35, -0.3, 0.15), 2.2, (0.75, 0.85, 1.0)), ((0.0, 0.3, 0.3), 5, (1.0, 0.92, 0.8))


def rig(shots, st):
    """shots = [(start_s, station, cam_offset(x,y,z), target_z)]; the last shot runs to the end. Returns (key_light, camera)."""
    key_l = area_light("key", KEY[0], (0, 0, 0.05), KEY[1], 0.35, KEY[2])
    fill_l = area_light("fill", FILL[0], (0, 0, 0.05), FILL[1], 0.5, FILL[2])
    rim_l = area_light("rim", RIM[0], (0, 0, 0.05), RIM[1], 0.3, RIM[2])
    cam = camera((0, -0.5, 0.083), (0, 0, 0.078), lens=50, fstop=6.0, focus=0.5)
    for (a, name, off, tz) in shots:
        sx = st[name]
        f = fr(a) if a > 0 else 1
        for ob, o, tg in ((cam, off, (0, 0, tz)), (key_l, KEY[0], (0, 0, 0.05)), (fill_l, FILL[0], (0, 0, 0.05)), (rim_l, RIM[0], (0, 0, 0.05))):
            ob.location = (sx + o[0], o[1], o[2])
            look_at(ob, (sx + tg[0], tg[1], tg[2]))
            ob.keyframe_insert("location", frame=f)
            ob.keyframe_insert("rotation_euler", frame=f)
            if ob is cam:
                cam.data.dof.focus_distance = abs(o[1])
                cam.data.dof.keyframe_insert("focus_distance", frame=f)
    return key_l, cam


def comments(KX, a):
    cb = [P.speech_bubble("c1", (KX - 0.045, 0.0, 0.05)), P.speech_bubble("c2", (KX + 0.045, 0.0, 0.07), 2), P.speech_bubble("c3", (KX - 0.01, 0.0, 0.025), 3)]
    bigq = P.question_mark("bigq", (KX, 0.01, 0.1), 2.2, "purple")
    for k, grp in enumerate(cb):
        for o in grp:
            pop_in(o, a + 0.2 + k * 0.5, dur=0.4, rise=0.015)
    for o in bigq:
        pop_in(o, a + 1.6, dur=0.5, rise=0.03)


def outro(OX, a):
    """Heart, share bubble and bell pop and bounce around the central object. Returns tick(f, t) for the bell swing."""
    hrt = P.heart("hrt", (OX - 0.052, -0.01, 0.07), 1.2)
    shr = P.speech_bubble("shr", (OX + 0.0, -0.01, 0.1), 3)
    bl = P.bell("bell", (OX + 0.052, -0.01, 0.07))
    piv = empty("bellpiv", (OX + 0.052, -0.01, 0.085))
    for o in bl:
        parent(o, piv)
    for k, grp in enumerate((hrt, shr, bl)):
        for o in grp:
            pop_in(o, a + 0.4 + k * 0.5, dur=0.45, rise=0.02)

    def tick(f, t):
        piv.rotation_euler = (0, math.radians(22 * math.sin(t * 6)) if a + 1.4 <= t else 0.0, 0)
        piv.keyframe_insert("rotation_euler", frame=f)
    return tick
