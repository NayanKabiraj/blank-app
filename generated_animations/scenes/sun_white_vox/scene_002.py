"""Curiosity test, shot 2 (scenes 3-4): seven coloured beams slide together into one white beam; then the white beam falls through the air and blue dots bounce out of it sideways."""
from __future__ import annotations

from generated_animations.shared.packkit import *

W_ = "#FFFFFF"
RAINBOW = ("#E5383B", "#F77F00", "#FFC928", "#3FB950", "#2F80ED", "#4B3FC7", "#9B51E0")


def animate(ctx):
    B = [Beat(ctx, i, 2) for i in range(2)]

    def beat0(b):
        b.backdrop("#0A0F24", "#1E2A55", seed=11)

        def merge(a):
            tm = ctx.elapsed() - b.t0
            f = ease((tm - 0.5) / 1.6)
            g = VGroup()
            for k, col in enumerate(RAINBOW):
                y0 = 3.6 - k * 0.55
                y = y0 + (0.3 - y0) * f
                g.add(Line(b.C + v(-4.4, y0), b.C + v(-0.6, y), color=col, stroke_width=12, stroke_opacity=a))
            g.add(Line(b.C + v(-0.6, 0.3), b.C + v(4.4, 0.3), color=W_, stroke_width=10 + 14 * f, stroke_opacity=a * f))
            return g
        b.live(merge, b.t0 + 0.1, z=5)
        b.tape(vox.L(ctx, "EVERY COLOUR", "सारे रंग"), v(-2.0, -2.0), ORANGE, 4.2, 34, -2.0, t=b.t0 + 0.6)
        b.tape(vox.L(ctx, "= WHITE", "= सफ़ेद"), v(2.2, -3.2), BLUE, 3.4, 40, 2.0, t=b.t0 + 2.0)

    def beat1(b):
        b.backdrop("#2E66B8", "#9FD0F5", stars=False, seed=13)
        b.put(Rectangle(width=9.4, height=5.0, stroke_width=0, fill_color="#DDF0FF", fill_opacity=0.3).move_to(b.C + v(0, 0.2)), b.t0 + 0.1, z=3, pop=0)
        b.text(vox.L(ctx, "AIR", "हवा"), 34, v(-3.4, 2.4), INK, 2.0, t=b.t0 + 0.2)
        rng = np.random.default_rng(4)
        dots = [(rng.uniform(-0.25, 0.25), rng.uniform(0, 1), rng.choice([-1, 1]), rng.uniform(0.6, 1.4)) for _ in range(26)]

        def beam(a):
            tm = ctx.elapsed() - b.t0
            g = VGroup(Line(b.C + v(0, 5.2), b.C + v(0, -4.6), color=W_, stroke_width=22, stroke_opacity=a * 0.9))
            for k, (dx, ph, side, sp) in enumerate(dots):     # blue light scattering out sideways along the beam
                u = (tm * sp * 0.5 + ph) % 1.0
                y = 4.6 - 9.0 * ((ph * 7.3) % 1.0)
                g.add(Circle(radius=0.11, stroke_width=0, fill_color="#2F80ED", fill_opacity=a * (1 - u)).move_to(b.C + v(dx + side * 4.0 * u, y + 0.4 * u)))
            return g
        b.live(beam, b.t0 + 0.2, z=5)
        b.tape(vox.L(ctx, "BLUE SCATTERS OUT", "नीला बिखर जाता है"), v(0, -3.6), BLUE, 6.0, 34, -1.5, t=b.t0 + 1.2)
    beat0(B[0])
    beat1(B[1])
