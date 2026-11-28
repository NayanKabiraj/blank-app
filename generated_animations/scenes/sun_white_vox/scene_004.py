"""Curiosity test, shot 4 (scene 7): the astronaut floats beside a white Sun in black space; two crayons (yellow, white) and the question to the viewer."""
from __future__ import annotations

from generated_animations.shared.cartoon import astro
from generated_animations.shared.packkit import *

W_ = "#FFFFFF"


def crayon(C, col, a, rot):
    g = VGroup(Polygon(C + v(-0.35, -1.4), C + v(0.35, -1.4), C + v(0.35, 1.0), C + v(0, 1.55), C + v(-0.35, 1.0), stroke_color=INK, stroke_width=4, stroke_opacity=a, fill_color=col, fill_opacity=a))
    return g.rotate(rot, about_point=C)


def animate(ctx):
    B = [Beat(ctx, 0, 1)]

    def beat0(b):
        b.backdrop("#05060F", "#141A33", seed=23)

        def white_sun(a):
            tm = ctx.elapsed() - b.t0
            g = VGroup(Circle(radius=2.0 + 0.1 * math.sin(tm * 3), stroke_width=0, fill_color=W_, fill_opacity=a * 0.25).move_to(b.C + v(1.6, 3.2)))
            g.add(Circle(radius=1.5, stroke_color="#DDE3F0", stroke_width=5, stroke_opacity=a, fill_color=W_, fill_opacity=a).move_to(b.C + v(1.6, 3.2)))
            return g
        b.live(white_sun, b.t0 + 0.05, z=4)
        b.live(lambda a: astro(b.C + v(-2.2, 1.2 + 0.2 * math.sin(ctx.elapsed() * 1.6)), 1.0, look=(0.6, 0.4), mouth=0.3, a=a), b.t0 + 0.2, z=6)
        b.live(lambda a: crayon(b.C + v(-1.4, -2.6), "#FFC928", a, 0.25 + 0.08 * math.sin(ctx.elapsed() * 2)), b.t0 + 1.0, z=6)
        b.live(lambda a: crayon(b.C + v(1.4, -2.6), W_, a, -0.25 - 0.08 * math.sin(ctx.elapsed() * 2)), b.t0 + 1.2, z=6)
        b.text("?", 120, v(0, -2.4), "#FFE45C", 2.0, t=b.t0 + 1.6)
        b.tape(vox.L(ctx, "WHICH CRAYON?", "कौन सा रंग?"), v(0, -4.4), RED, 5.0, 36, -1.5, t=b.t0 + 1.8)
    beat0(B[0])
