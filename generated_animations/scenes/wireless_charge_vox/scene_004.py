"""Shot 4 (scenes 7-8): the coil's current flows down a wire into the battery, which fills; then wavy heat lines rise off the phone, a thermometer climbs and the charge arrow slows."""
from __future__ import annotations

from generated_animations.scenes.wireless_charge_vox.art import battery, coil
from generated_animations.shared.packkit import *

W_ = "#FFFFFF"


def animate(ctx):
    B = [Beat(ctx, i, 2) for i in range(2)]

    def beat0(b):
        b.t0 = 0.0                                             # backdrop from the first frame of the shot: no blank paper flash between shots
        b.backdrop("#10224A", "#2B6F5E", seed=15)
        cC, bC = b.C + v(-1.8, 1.8), b.C + v(2.2, -1.4)
        b.live(lambda a: coil(cC, 1.6, a, 4, "#E8B25A", lit=0.8), b.t0 + 0.05, z=5)

        def flow(a):
            tm = ctx.elapsed() - b.t0
            g = VGroup(Line(cC + v(1.6, 0), cC + v(4.0, 0), color=INK, stroke_width=6, stroke_opacity=a), Line(cC + v(4.0, 0), bC + v(0, 1.6), color=INK, stroke_width=6, stroke_opacity=a))
            for k in range(5):
                u = (tm * 0.7 + k / 5) % 1.0
                p = cC + v(1.6 + 2.4 * min(1, u * 2), 0) if u < 0.5 else cC + v(4.0, 0) + ((bC + v(0, 1.6)) - (cC + v(4.0, 0))) * (u - 0.5) * 2
                g.add(Circle(radius=0.12, stroke_width=0, fill_color="#FFE45C", fill_opacity=a).move_to(p))
            g.add(battery(bC, a, min(1.0, 0.15 + tm / 4.0)))
            return g
        b.live(flow, b.t0 + 0.1, z=6)
        b.tape(vox.L(ctx, "NO CONTACT", "बिना छुए"), v(-1.6, -3.6), GREEN, 4.4, 38, -2.0, t=b.t0 + 1.2)

    def beat1(b):
        b.backdrop("#3A1B2E", "#7A3A2E", seed=17)
        b.live(lambda a: phone(2.2, "#3FB950").set_opacity(a).move_to(b.C + v(-1.4, -1.6)), b.t0 + 0.05, z=5)

        def heat(a):
            tm = ctx.elapsed() - b.t0
            g = VGroup()
            for k in range(3):
                x = -2.2 + 0.8 * k
                pts = [b.C + v(x + 0.25 * math.sin(tm * 4 + j * 0.9 + k), 0.6 + j * 0.45 + (tm * 0.8 % 0.45)) for j in range(6)]
                g.add(*[Line(p, q, color="#FF8A5B", stroke_width=6, stroke_opacity=a * 0.8) for p, q in zip(pts[:-1], pts[1:])])
            lvl = min(1.0, 0.2 + tm / 3.0)
            g.add(RoundedRectangle(corner_radius=0.25, width=0.6, height=3.6, stroke_color=INK, stroke_width=5, stroke_opacity=a, fill_color=W_, fill_opacity=a).move_to(b.C + v(2.6, 0.4)))
            g.add(Rectangle(width=0.36, height=3.2 * lvl, stroke_width=0, fill_color=RED, fill_opacity=a).move_to(b.C + v(2.6, -1.2 + 1.6 * lvl)))
            return g
        b.live(heat, b.t0 + 0.2, z=6)
        b.tape(vox.L(ctx, "LOST AS HEAT", "गर्मी में खो जाती है"), v(0, 4.4), RED, 5.4, 36, -1.5, t=b.t0 + 0.8)
        b.tape(vox.L(ctx, "CHARGING SLOWS", "चार्जिंग धीमी"), v(0.4, -4.4), ORANGE, 5.0, 32, 2.0, t=b.t0 + 2.0)
    beat0(B[0])
    beat1(B[1])
