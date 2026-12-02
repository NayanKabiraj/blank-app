"""Shot 2 (scenes 2-4, ONE take): grammar = A CUTAWAY HEAD WITH TWO PATHS. Side-view head: blue dots leave the mouth and loop round the chin to the ear (the air path), then orange dots rise through the
skull to the ear while the skull glows (the bone path); the camera pushes in on the ear, then slides right to two level bars: air only (recording) vs air + skull (your head)."""
from __future__ import annotations

from generated_animations.scenes.voice_skull_vox.art import AIRC, BONE, W_, at, backdrop_now, dots, head, path_pts
from generated_animations.shared.packkit import *


def animate(ctx):
    sh = Shot(ctx, 3)
    backdrop_now(ctx, "#1F1235", "#4A2E6B", stars=False, seed=82)
    C = sh.C
    t2, t3 = sh.t(1, 0.0), sh.t(2, 0.0)
    H = C + v(-1.2, 1.8)
    transition(ctx, 0.0, "wipe", col="#1F1235", dur=0.6)
    air = path_pts([(H[0] + 1.2, H[1] - 1.0), (H[0] + 1.5, H[1] - 2.0), (H[0] + 0.2, H[1] - 2.7), (H[0] - 1.4, H[1] - 2.2), (H[0] - 1.8, H[1] - 0.6), (H[0] - 0.45, H[1])])
    bone = path_pts([(H[0] + 0.2, H[1] - 1.2), (H[0] - 0.1, H[1] - 0.7), (H[0] - 0.5, H[1] - 0.3), (H[0] - 0.45, H[1])])
    BX0, BXA = C[0] + 3.0, C[0] + 4.4

    def world(tm, a):
        sk = ease((tm - t2) / 0.5)
        bars = ease((tm - t3 - 0.3) / 0.9)
        g = VGroup(head(H, 1.0, a, glow=sk * (0.5 + 0.4 * math.sin(7 * tm))))
        g.add(dots(air, tm, 0.45, 7, AIRC, a))
        g.add(dots(bone, tm, 0.8, 5, BONE, a * sk, 0.12, 0.05))
        base = C[1] - 0.6
        # level bars: column 1 = what you hear (air + skull), column 2 = recording (air only)
        g.add(Rectangle(width=0.8, height=0.9 * bars + 0.01, stroke_width=0, fill_color=AIRC, fill_opacity=a * (bars > 0.02)).move_to(v(BX0, base + 0.45 * bars)))
        g.add(Rectangle(width=0.8, height=1.7 * bars + 0.01, stroke_width=0, fill_color=BONE, fill_opacity=a * (bars > 0.02)).move_to(v(BX0, base + 0.9 * bars + 0.85 * bars)))
        g.add(Rectangle(width=0.8, height=0.9 * bars + 0.01, stroke_width=0, fill_color=AIRC, fill_opacity=a * (bars > 0.02)).move_to(v(BXA, base + 0.45 * bars)))
        g.add(Line(v(BX0 - 0.7, base), v(BXA + 0.7, base), color=W_, stroke_width=5, stroke_opacity=a * 0.7))
        return g
    keys = [(0.0, 1.0, 0.0, 0.6), (t2 - 0.3, 1.1, -0.6, 0.2), (t2 + 1.2, 1.5, -1.5, 1.2), (t3, 1.15, -0.6, 0.6), (t3 + 0.8, 1.0, 1.6, 0.0), (ctx.duration, 1.05, 1.6, 0.0)]
    sh.world(world, keys, z=5, t_in=-0.3)
    b0, b1, b2 = sh.beats
    callout(ctx, vox.L(ctx, "path 1: air", "रास्ता 1: हवा"), at(ctx, C, keys, v(H[0] - C[0] + 0.2, H[1] - C[1] - 2.7)), v(0.0, -1.2), 0.5, t2 - 0.2, col=AIRC, size=28)
    callout(ctx, vox.L(ctx, "path 2: skull buzz", "रास्ता 2: खोपड़ी का कंपन"), at(ctx, C, keys, v(H[0] - C[0] - 0.3, H[1] - C[1] - 0.4)), v(-2.0, 1.3), t2 + 0.2, t3, col=BONE, size=26)
    callout(ctx, vox.L(ctx, "in your head", "सिर के अंदर"), at(ctx, C, keys, v(BX0 - C[0], 1.6)), v(0.0, 1.4), t3 + 1.0, None, col=BONE, size=24)
    callout(ctx, vox.L(ctx, "on a recording", "रिकॉर्डिंग में"), at(ctx, C, keys, v(BXA - C[0], 0.8)), v(0.0, 1.4), t3 + 1.3, None, col=AIRC, size=24)
    b1.tape(vox.L(ctx, "THE SKULL ADDS BASS", "खोपड़ी बास बढ़ाती है"), v(0, -3.4), ORANGE, 6.0, 30, -2.0, t=t2 + 0.5)
    b2.text(vox.L(ctx, "DEEPER INSIDE", "अंदर ज़्यादा भारी"), 40, v(0, -4.2), W_, 6.5, t=t3 + 0.4)
