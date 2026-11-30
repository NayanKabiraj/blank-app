"""Shot 1 (scene 1, a one-scene punch): grammar = METER vs FEATHER. A feather strokes a forearm and the tickle gauge beside it stays flat at zero while a red NO stamps down on the brain;
the camera pushes in on the arm. (Opening: art and motion from frame 0.)"""
from __future__ import annotations

from generated_animations.scenes.tickle_brain_vox.art import W_, at, brain, feather, forearm, gauge, backdrop_now
from generated_animations.shared.packkit import *


def animate(ctx):
    sh = Shot(ctx, 1)
    backdrop_now(ctx, "#2D1B4E", "#6B3A8C", stars=False, seed=41)
    C = sh.C

    def world(tm, a):
        fx = -1.6 + 3.2 * (0.5 + 0.5 * math.sin(tm * 3.2))
        g = VGroup(forearm(C + v(-0.6, 1.0), a), feather(C + v(fx, 1.65), a, 0.35 + 0.3 * math.sin(tm * 3.2)))
        g.add(gauge(C + v(0, 4.4), 1.0, a, 0.02 + 0.02 * math.sin(tm * 9)))
        g.add(brain(C + v(-3.0, 5.2), 0.55, a * ease((tm - 0.8) / 0.4)))
        return g
    keys = [(0.0, 1.0, 0.0, 2.2), (ctx.duration, 1.2, -0.3, 2.0)]
    sh.world(world, keys, z=5, t_in=-0.3)
    b = sh.beats[0]
    callout(ctx, vox.L(ctx, "tickle meter: zero", "गुदगुदी मीटर: शून्य"), at(ctx, C, keys, v(0, 4.4)), v(1.8, 1.4), 0.5, None, col=PINK, size=26)
    b.tape(vox.L(ctx, "NO TICKLE", "गुदगुदी नहीं"), v(0, -3.3), RED, 5.0, 40, -2.0, t=1.4)
