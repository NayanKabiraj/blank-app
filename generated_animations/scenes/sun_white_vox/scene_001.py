"""Curiosity test, shot 1 (scenes 1-2): in the FIRST second a yellow Sun drains to pure white (the visible change is the hook); then the same Sun seen from the ground turns yellow under a band of air, with a big question mark."""
from __future__ import annotations

from manim import ManimColor, interpolate_color

from generated_animations.shared.packkit import *

W_ = "#FFFFFF"
SUN_Y = "#FFC928"


def sun(C, r, col, a, tm, rays=12):
    g = VGroup()
    for k in range(rays):
        ang = tm * 0.6 + k * 2 * math.pi / rays
        p, q = C + v((r + 0.25) * math.cos(ang), (r + 0.25) * math.sin(ang)), C + v((r + 0.85) * math.cos(ang), (r + 0.85) * math.sin(ang))
        g.add(Line(p, q, color=col, stroke_width=10, stroke_opacity=a))
    g.add(Circle(radius=r + 0.12, stroke_width=0, fill_color=col, fill_opacity=a * 0.25).move_to(C))
    g.add(Circle(radius=r, stroke_color=INK, stroke_width=5, stroke_opacity=a, fill_color=col, fill_opacity=a).move_to(C))
    return g


def animate(ctx):
    B = [Beat(ctx, i, 2) for i in range(2)]

    def beat0(b):
        b.t0 = 0.0                                             # the art is on screen from frame 0 (the narration starts at the lead-in): no blank first frames
        b.backdrop("#0A0F24", "#1E2A55", seed=7)

        def drained(a):
            tm = ctx.elapsed() - b.t0
            f = ease((tm - 0.15) / 0.9)                        # yellow -> white within the first ~1 s
            col = interpolate_color(ManimColor(SUN_Y), ManimColor(W_), f)
            g = sun(b.C + v(0, 1.4), 1.9 + 0.08 * math.sin(tm * 4), col, a, tm)
            ring = 2.2 + 3.0 * ease((tm - 0.9) / 0.8)           # a white pulse the moment it turns
            g.add(Circle(radius=ring, stroke_color=W_, stroke_width=6, stroke_opacity=a * max(0.0, 1 - ease((tm - 0.9) / 0.8))).move_to(b.C + v(0, 1.4)))
            return g
        b.live(drained, b.t0 + 0.02, z=5)
        b.text(vox.L(ctx, "NOT YELLOW.", "पीला नहीं।"), 64, v(0, -2.2), "#9AA3BF", 7.5, t=b.t0 + 0.1)
        b.put(Line(b.C + v(-2.6, -2.2), b.C + v(2.6, -2.2), color=RED, stroke_width=10), b.t0 + 0.9, z=8, pop=0)
        b.text(vox.L(ctx, "WHITE.", "सफ़ेद।"), 96, v(0, -3.5), W_, 7.5, t=b.t0 + 1.1)

    def beat1(b):
        b.backdrop("#2E66B8", "#9FD0F5", stars=False, seed=9)
        air = Rectangle(width=9.4, height=2.2, stroke_width=0, fill_color="#BFE3FF", fill_opacity=0.35).move_to(b.C + v(0, 0.4))
        b.put(air, b.t0 + 0.1, z=3, pop=0)
        b.text(vox.L(ctx, "AIR", "हवा"), 34, v(-3.3, 0.4), INK, 2.0, t=b.t0 + 0.3)

        def below(a):
            tm = ctx.elapsed() - b.t0
            f = ease((tm - 0.4) / 1.0)
            col = interpolate_color(ManimColor(W_), ManimColor(SUN_Y), f)
            return sun(b.C + v(0, 3.4), 1.0, col, a, tm, 10)
        b.live(below, b.t0 + 0.05, z=5)
        b.put(Rectangle(width=9.4, height=3.0, stroke_width=0, fill_color="#3E8E4E", fill_opacity=1).move_to(b.C + v(0, -3.6)), b.t0 + 0.1, z=4, pop=0)
        b.live(lambda a: figure(0.9).set_opacity(a).move_to(b.C + v(-1.8, -2.2)), b.t0 + 0.3, z=6)
        b.live(lambda a: Line(b.C + v(-1.6, -1.6), b.C + v(-0.3, 2.4), color=W_, stroke_width=3, stroke_opacity=a * 0.6), b.t0 + 0.6, z=5)

        def qmark(a):
            tm = ctx.elapsed() - b.t0
            return ctx.text("?", 150, "#FFE45C", 2.0, "BOLD").move_to(b.C + v(2.4, -1.6 + 0.25 * abs(math.sin(tm * 3.2)))).set_opacity(a)
        b.live(qmark, b.t0 + 0.9, z=8)
    beat0(B[0])
    beat1(B[1])
