"""Shot 3 (scene 4, a one-scene punch): grammar = ZOOM INTO THE BRAIN, THEN A KNOB. The camera dives from the whole brain to the cerebellum, which glows; a dial labelled FEELING is turned down
when the predicted touch matches the real one (no numbers)."""
from __future__ import annotations

from generated_animations.scenes.tickle_brain_vox.art import W_, at, brain, backdrop_now
from generated_animations.shared.packkit import *


def animate(ctx):
    sh = Shot(ctx, 1)
    backdrop_now(ctx, "#2A1448", "#6E3F9B", stars=False, seed=43)
    C = sh.C
    cb = v(1.15 * 1.3, -1.0 * 1.3 + 3.0)

    def world(tm, a):
        glow = 0.5 + 0.5 * math.sin(tm * 5) if tm > 1.0 else 0.0
        g = VGroup(brain(C + v(0, 3.0), 1.3, a, glow))
        return g
    keys = [(0.0, 1.0, 0.0, 2.0), (0.9, 1.0, 0.0, 2.0), (1.9, 1.7, 0.9, 1.6), (ctx.duration, 1.2, 0.4, 0.6)]
    sh.world(world, keys, z=5, t_in=-0.3)
    b = sh.beats[0]

    def dial(a):                                           # screen-fixed (not in the camera world), so the label and the tape stay lined up with it
        tm = ctx.elapsed()
        on = a * ease((tm - 1.8) / 0.4)
        turn = ease((tm - 2.2) / 1.0)
        knob = C + v(0, -0.9)
        ang = 2.2 - 2.9 * turn
        return VGroup(Circle(radius=0.95, stroke_color=INK, stroke_width=6, stroke_opacity=on, fill_color="#EEE6D5", fill_opacity=on).move_to(knob),
                      Line(knob, knob + v(0.85 * math.cos(ang), 0.85 * math.sin(ang)), color=RED, stroke_width=9, stroke_opacity=on))
    b.live(dial, 1.8, z=7)
    callout(ctx, vox.L(ctx, "cerebellum", "सेरेबेलम"), at(ctx, C, keys, cb), v(-2.6, 1.8), 1.2, None, col=PINK, size=28)
    b.text(vox.L(ctx, "FEELING", "एहसास"), 34, v(0, -2.45), W_, 4.0, t=2.0)
    b.tape(vox.L(ctx, "MATCH = TURN DOWN", "मेल = कम"), v(0, -3.2), RED, 5.4, 34, -2.0, t=2.8)
