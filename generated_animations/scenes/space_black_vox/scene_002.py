"""Curiosity test, shot 2 (scenes 3-4): sunlight pours into a band of air dots that throw light everywhere until the sky glows; then the same beam crosses empty space past the astronaut and the black stays black."""
from __future__ import annotations

from generated_animations.shared.cartoon import astro
from generated_animations.shared.packkit import *

W_ = "#FFFFFF"


def animate(ctx):
    B = [Beat(ctx, i, 2) for i in range(2)]
    rng = np.random.default_rng(8)
    air = [(rng.uniform(-4.2, 4.2), rng.uniform(-3.4, 2.6)) for _ in range(46)]

    def beat0(b):
        b.t0 = 0.0                                             # backdrop from the first frame of the shot: no blank paper flash between shots
        b.backdrop("#05060F", "#101632", stars=False, seed=9)

        def glow(a):
            tm = ctx.elapsed() - b.t0
            f = ease((tm - 0.6) / 2.2)
            g = VGroup(Rectangle(width=9.4, height=7.0, stroke_width=0, fill_color="#5AA9F0", fill_opacity=a * 0.75 * f).move_to(b.C + v(0, -0.4)))
            g.add(Line(b.C + v(-4.6, 6.0), b.C + v(1.0, -3.6), color="#FFF3C4", stroke_width=16, stroke_opacity=a))
            for k, (x, y) in enumerate(air):
                g.add(Circle(radius=0.09, stroke_width=0, fill_color=W_, fill_opacity=a * 0.8).move_to(b.C + v(x, y)))
                u = ((tm * 0.9 + k * 0.137) % 1.0)
                ang = k * 2.4
                g.add(Circle(radius=0.07, stroke_width=0, fill_color="#9FD4FF", fill_opacity=a * (1 - u) * min(1, tm)).move_to(b.C + v(x + 0.9 * u * math.cos(ang), y + 0.9 * u * math.sin(ang))))
            return g
        b.live(glow, b.t0 + 0.05, z=3)
        b.tape(vox.L(ctx, "AIR SCATTERS IT", "हवा बिखेरती है"), v(0, 4.0), BLUE, 5.0, 36, -2.0, t=b.t0 + 0.8)

    def beat1(b):
        b.backdrop("#05060F", "#0E1330", seed=11)

        def beam(a):
            tm = ctx.elapsed() - b.t0
            u = (tm * 0.45) % 1.0
            p = b.C + v(-4.6, 5.0) + v(9.2, -9.6) * u
            return VGroup(Line(b.C + v(-4.6, 5.0), b.C + v(4.6, -4.6), color="#FFF3C4", stroke_width=3, stroke_opacity=a * 0.15),
                          Circle(radius=0.16, stroke_width=0, fill_color="#FFF3C4", fill_opacity=a).move_to(p))
        b.live(beam, b.t0 + 0.1, z=4)
        b.live(lambda a: astro(b.C + v(-1.8, -0.4 + 0.2 * math.sin(ctx.elapsed() * 1.5)), 1.2, look=(0.5, 0.3), mouth=0.1, a=a), b.t0 + 0.2, z=6)
        b.tape(vox.L(ctx, "NO AIR = NO GLOW", "हवा नहीं = चमक नहीं"), v(0.6, -4.2), ORANGE, 6.0, 34, -1.5, t=b.t0 + 1.0)
    beat0(B[0])
    beat1(B[1])
