"""Shot 1 (scene 1, a one-scene punch): grammar = a PULL-BACK REVEAL. The camera starts pressed against a Moon that fills the frame behind the hills and pulls back
until a second, identical Moon appears high in the sky: the same size all along."""
from __future__ import annotations

from generated_animations.scenes.moon_horizon_vox.art import ORANGE_MOON, MOON, at, moon, skyline, backdrop_now
from generated_animations.shared.packkit import *
from manim import ManimColor, interpolate_color


def animate(ctx):
    sh = Shot(ctx, 1)
    backdrop_now(ctx, "#070B1C", "#5A2E2A", stars=True, seed=21)
    C = sh.C
    low, high, r = v(0, -1.2), v(2.0, 5.2), 1.25

    def world(tm, a):
        pull = ease((tm - 0.5) / 1.5)
        g = VGroup(moon(C + high, r, a * ease((tm - 0.9) / 0.6)),
                   moon(C + low, r, a, interpolate_color(ManimColor(ORANGE_MOON), ManimColor(MOON), 0.25 + 0.5 * pull)),
                   skyline(C, -2.4, a))
        return g
    keys = [(0.0, 2.6, 0.0, -1.0), (0.5, 2.6, 0.0, -1.0), (2.0, 0.95, 0.4, 1.9)]
    sh.world(world, keys, z=5, t_in=-0.3)
    b = sh.beats[0]
    callout(ctx, vox.L(ctx, "same Moon", "वही चाँद"), at(ctx, C, keys, high), v(-1.5, 1.2), 2.0, None, col=BLUE, size=26)
    b.tape(vox.L(ctx, "NOT BIGGER", "बड़ा नहीं"), v(-1.0, 2.0), RED, 5.0, 38, -2.0, t=1.6)
