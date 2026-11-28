"""Curiosity test, shot 3 (scenes 5-6): a white swatch loses its blue chip and turns yellow; then the Sun sinks along an arc, its path through the air stretches and it turns orange."""
from __future__ import annotations

from manim import ManimColor, interpolate_color

from generated_animations.shared.packkit import *

W_ = "#FFFFFF"


def animate(ctx):
    B = [Beat(ctx, i, 2) for i in range(2)]

    def beat0(b):
        b.backdrop("#1B2F5E", "#4B3A7A", seed=17)

        def swatch(a):
            tm = ctx.elapsed() - b.t0
            f = ease((tm - 0.9) / 0.9)
            col = interpolate_color(ManimColor(W_), ManimColor("#FFD84A"), f)
            g = VGroup(RoundedRectangle(corner_radius=0.3, width=4.2, height=4.2, stroke_color=INK, stroke_width=6, stroke_opacity=a, fill_color=col, fill_opacity=a).move_to(b.C + v(0, 1.4)))
            chip_x = 1.2 + 3.4 * ease((tm - 0.3) / 0.8)          # the blue chip slides out of the white square
            g.add(RoundedRectangle(corner_radius=0.15, width=1.1, height=1.1, stroke_color=INK, stroke_width=4, stroke_opacity=a, fill_color="#2F80ED", fill_opacity=a).move_to(b.C + v(chip_x, 2.4)))
            return g
        b.live(swatch, b.t0 + 0.1, z=5)
        b.text(vox.L(ctx, "WHITE - BLUE", "सफ़ेद - नीला"), 52, v(0, -2.0), W_, 7.5, t=b.t0 + 0.2)
        b.tape(vox.L(ctx, "= YELLOW", "= पीला"), v(0, -3.4), ORANGE, 3.8, 44, -2.0, t=b.t0 + 1.4)

    def beat1(b):
        b.backdrop("#3A3C7A", "#F29A5A", stars=False, seed=19)
        b.put(Rectangle(width=9.4, height=2.6, stroke_width=0, fill_color="#2E5A3A", fill_opacity=1).move_to(b.C + v(0, -3.6)), b.t0 + 0.1, z=4, pop=0)
        eye = b.C + v(-3.0, -2.2)

        def sinking(a):
            tm = ctx.elapsed() - b.t0
            f = ease(tm / 3.2)
            ang = math.radians(80 - 72 * f)
            p = b.C + v(-3.0 + 6.8 * math.cos(ang), -2.2 + 6.2 * math.sin(ang))
            col = interpolate_color(ManimColor("#FFD84A"), ManimColor("#FF7A1A"), f)
            g = VGroup(Circle(radius=0.85, stroke_color=INK, stroke_width=4, stroke_opacity=a, fill_color=col, fill_opacity=a).move_to(p))
            g.add(Line(eye, p, color="#FFE7B0", stroke_width=6, stroke_opacity=a * 0.8))            # the light's path to the eye
            g.add(Circle(radius=0.22, stroke_width=0, fill_color=INK, fill_opacity=a).move_to(eye))
            return g
        b.live(sinking, b.t0 + 0.1, z=5)
        b.put(Circle(radius=4.6, stroke_color="#BFE3FF", stroke_width=6, stroke_opacity=0.5).move_to(b.C + v(-3.0, -6.8)), b.t0 + 0.2, z=3, pop=0)
        b.tape(vox.L(ctx, "MORE AIR = ORANGE", "ज़्यादा हवा = नारंगी"), v(0.6, 3.9), ORANGE, 6.0, 34, -1.5, t=b.t0 + 1.4)
    beat0(B[0])
    beat1(B[1])
