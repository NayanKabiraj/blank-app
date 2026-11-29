"""Curiosity test, shot 1 (scenes 1-2): frame 0 is a blue daytime sky with the Sun; within a second the blue drains out to black while the Sun keeps shining (the visible change is the hook). Then a light ray crosses black space unseen until it bounces off a ball into an eye."""
from __future__ import annotations

from manim import ManimColor, interpolate_color

from generated_animations.shared.cartoon import eye_icon
from generated_animations.shared.packkit import *

W_ = "#FFFFFF"


def sun(C, r, a, tm):
    g = VGroup()
    for k in range(12):
        ang = tm * 0.5 + k * math.pi / 6
        g.add(Line(C + v((r + 0.2) * math.cos(ang), (r + 0.2) * math.sin(ang)), C + v((r + 0.75) * math.cos(ang), (r + 0.75) * math.sin(ang)), color=W_, stroke_width=9, stroke_opacity=a))
    g.add(Circle(radius=r + 0.4, stroke_width=0, fill_color="#FFF6D8", fill_opacity=a * 0.25).move_to(C))
    g.add(Circle(radius=r, stroke_color=INK, stroke_width=4, stroke_opacity=a, fill_color="#FFF3C4", fill_opacity=a).move_to(C))
    return g


def animate(ctx):
    B = [Beat(ctx, i, 2) for i in range(2)]

    def beat0(b):
        b.t0 = 0.0                                          # art from frame 0
        def sky(a):
            tm = ctx.elapsed()
            f = ease((tm - 0.2) / 0.9)                     # blue daylight drains to black in the first ~1 s
            top = interpolate_color(ManimColor("#3E8EDB"), ManimColor("#05060F"), f)
            bot = interpolate_color(ManimColor("#9FD4FF"), ManimColor("#0B1024"), f)
            g = VGroup()
            for k in range(14):
                g.add(Rectangle(width=9.4, height=1.22, stroke_width=0, fill_color=interpolate_color(top, bot, k / 13), fill_opacity=a).move_to(v(0, 8.3 - 1.19 * (k + 0.5))))
            rng = np.random.default_rng(3)
            for _ in range(30):
                g.add(Circle(radius=0.05, stroke_width=0, fill_color=W_, fill_opacity=a * f * 0.9).move_to(v(rng.uniform(-4.3, 4.3), rng.uniform(-7, 7.5))))
            return g
        b.live(sky, 0.0, z=1)
        b.live(lambda a: sun(b.C + v(1.6, 3.0), 1.3, a, ctx.elapsed()), 0.0, z=5)
        b.text(vox.L(ctx, "SUN: ON", "सूरज: चालू"), 46, v(-2.0, 0.6), W_, 4.5, t=0.3)
        b.text(vox.L(ctx, "SKY: BLACK?", "आसमान: काला?"), 62, v(0, -1.4), "#FFE45C", 7.5, t=1.1)

    def beat1(b):
        b.backdrop("#05060F", "#101632", seed=5)
        sun_c, ball, eye = b.C + v(-3.2, 3.6), b.C + v(1.6, 0.6), b.C + v(-2.4, -2.6)
        b.live(lambda a: sun(sun_c, 0.8, a, ctx.elapsed()), b.t0 + 0.05, z=5)
        b.put(Circle(radius=0.55, stroke_color=INK, stroke_width=4, fill_color="#C9CED8", fill_opacity=1).move_to(ball), b.t0 + 0.2, z=5)
        b.live(lambda a: eye_icon(eye, 1.4, "#2F80ED", a), b.t0 + 0.2, z=6)

        def ray(a):
            tm = ctx.elapsed() - b.t0
            u = (tm % 2.6) / 2.6
            g = VGroup(Line(sun_c, ball, color=W_, stroke_width=2, stroke_opacity=a * 0.12))   # the unseen path
            if u < 0.5:
                p = sun_c + (ball - sun_c) * (u / 0.5)
                g.add(Circle(radius=0.12, stroke_width=0, fill_color="#FFF3C4", fill_opacity=a * 0.35).move_to(p))
            else:
                w = (u - 0.5) / 0.5
                p = ball + (eye - ball) * w
                g.add(Line(ball, p, color="#FFE45C", stroke_width=8, stroke_opacity=a), Circle(radius=0.18, stroke_width=0, fill_color="#FFE45C", fill_opacity=a).move_to(p))
            return g
        b.live(ray, b.t0 + 0.4, z=7)
        b.tape(vox.L(ctx, "SEEN ONLY AFTER A BOUNCE", "टकराने के बाद ही दिखती है"), v(0.4, -4.3), ORANGE, 7.0, 32, -1.5, t=b.t0 + 1.4)
    beat0(B[0])
    beat1(B[1])
