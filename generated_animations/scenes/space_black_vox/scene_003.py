"""Curiosity test, shot 3 (scenes 5-6): the astronaut's visor faces the Sun (a white-out flash), turns a little away and everything is black; then floats above a blue Earth with the closing question."""
from __future__ import annotations

from generated_animations.shared.cartoon import astro
from generated_animations.shared.packkit import *

W_ = "#FFFFFF"


def animate(ctx):
    B = [Beat(ctx, i, 2) for i in range(2)]

    def beat0(b):
        b.t0 = 0.0                                             # backdrop from the first frame of the shot: no blank paper flash between shots
        b.backdrop("#05060F", "#0E1330", seed=13)

        def look(a):
            tm = ctx.elapsed() - b.t0
            away = ease((tm - 1.6) / 0.6)                     # turns away from the Sun
            glare = (1 - away) * min(1.0, tm / 0.5)
            g = VGroup(Circle(radius=1.0, stroke_color=INK, stroke_width=4, stroke_opacity=a, fill_color="#FFF3C4", fill_opacity=a).move_to(b.C + v(3.0, 3.6)))
            g.add(Circle(radius=4.6, stroke_width=0, fill_color=W_, fill_opacity=a * 0.55 * glare).move_to(b.C + v(1.2, 1.8)))
            g.add(astro(b.C + v(-1.6, -0.8), 1.3, look=(0.7 - 1.4 * away, 0.5 - 0.6 * away), mouth=0.2, blink=0.15 if glare > 0.6 else 1.0, a=a))
            return g
        b.live(look, b.t0 + 0.05, z=5)
        b.text(vox.L(ctx, "BLINDING", "चौंधियाने वाला"), 52, v(0, 4.6), INK, 6.0, t=b.t0 + 0.2)
        b.tape(vox.L(ctx, "ONE INCH AWAY: BLACK", "ज़रा हटकर: काला"), v(0, -4.4), RED, 6.8, 34, -1.5, t=b.t0 + 1.9)

    def beat1(b):
        b.backdrop("#05060F", "#0E1330", seed=15)
        b.live(lambda a: VGroup(Circle(radius=4.2, stroke_color="#BFE3FF", stroke_width=6, stroke_opacity=a, fill_color="#2E66B8", fill_opacity=a).move_to(b.C + v(0, -6.6)),
                                Ellipse(width=8.6, height=0.9, stroke_width=0, fill_color="#9FD4FF", fill_opacity=a * 0.35).move_to(b.C + v(0, -2.5))), b.t0 + 0.05, z=3)
        b.live(lambda a: astro(b.C + v(0, 1.0 + 0.25 * math.sin(ctx.elapsed() * 1.3)), 1.4, look=(0.0, -0.5), mouth=0.4, a=a), b.t0 + 0.2, z=6)
        b.text(vox.L(ctx, "NOT DARK. EMPTY.", "अँधेरा नहीं। ख़ाली।"), 58, v(0, 4.4), W_, 7.5, t=b.t0 + 0.4)
        b.tape(vox.L(ctx, "WHAT WOULD YOU LOOK AT?", "आप क्या देखते?"), v(0, -1.8), ORANGE, 6.4, 32, -1.5, t=b.t0 + 1.5)
    beat0(B[0])
    beat1(B[1])
