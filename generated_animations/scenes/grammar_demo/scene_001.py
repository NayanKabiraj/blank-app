"""Shot 1 (scene 1, a one-scene punch): the camera starts pressed against a yellow Sun and pulls back while it drains to white in the first second."""
from __future__ import annotations

from manim import ManimColor, interpolate_color

from generated_animations.scenes.grammar_demo.art import SUN_Y, W_, sun
from generated_animations.shared.packkit import *


def animate(ctx):
    sh = Shot(ctx, 1)
    sh.backdrop("#070B1C", "#1B2450", stars=True, seed=3)

    def world(tm, a):
        f = ease((tm - 0.1) / 0.8)
        g = sun(sh.C + v(0, 1.2), 1.9, interpolate_color(ManimColor(SUN_Y), ManimColor(W_), f), a, tm)
        r = 2.2 + 3.2 * ease((tm - 0.8) / 0.8)
        g.add(Circle(radius=r, stroke_color=W_, stroke_width=6, stroke_opacity=a * max(0.0, 1 - ease((tm - 0.8) / 0.8))).move_to(sh.C + v(0, 1.2)))
        return g
    sh.world(world, [(0.0, 3.2, 0.0, 1.2), (1.1, 1.0, 0.0, 0.2)], z=5)
    b = sh.beats[0]
    b.text(vox.L(ctx, "NOT YELLOW.", "पीला नहीं।"), 60, v(0, -2.6), "#9AA3BF", 7.5, t=1.0)
    b.put(Line(sh.C + v(-2.5, -2.6), sh.C + v(2.5, -2.6), color=RED, stroke_width=10), 1.4, z=8, pop=0)
    b.text(vox.L(ctx, "WHITE.", "सफ़ेद।"), 100, v(0, -3.9), W_, 7.5, t=1.6)
