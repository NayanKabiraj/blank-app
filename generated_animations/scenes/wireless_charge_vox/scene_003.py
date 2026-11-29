"""Shot 3 (scenes 5-6): an x-ray phone shows a second coil inside it, hovering above the pad coil; the flipping field reaches it and current starts circling in the phone's coil too (induction)."""
from __future__ import annotations

from generated_animations.scenes.wireless_charge_vox.art import coil, field
from generated_animations.shared.packkit import *

W_ = "#FFFFFF"


def xphone(C, a):
    return RoundedRectangle(corner_radius=0.4, width=4.0, height=1.0, stroke_color=W_, stroke_width=5, stroke_opacity=a, fill_color="#2B2B35", fill_opacity=a * 0.35).move_to(C)


def animate(ctx):
    B = [Beat(ctx, i, 2) for i in range(2)]
    low, high = v(0, -3.4), v(0, 0.6)

    def beat0(b):
        b.t0 = 0.0                                             # backdrop from the first frame of the shot: no blank paper flash between shots
        b.backdrop("#0E1A3A", "#3B2A66", seed=11)
        b.live(lambda a: coil(b.C + low, 2.2, a), b.t0 + 0.05, z=4)

        def hover(a):
            tm = ctx.elapsed() - b.t0
            y = 0.25 * math.sin(tm * 2)
            return VGroup(xphone(b.C + high + v(0, y), a), coil(b.C + high + v(0, y), 1.6, a, 4, "#E8B25A"))
        b.live(hover, b.t0 + 0.2, z=6)
        b.text("?", 110, v(3.0, 3.6), "#FFE45C", 2.0, t=b.t0 + 1.2)
        b.tape(vox.L(ctx, "A SECOND COIL", "दूसरी कॉइल"), v(-0.6, 3.8), ORANGE, 4.8, 34, -2.0, t=b.t0 + 0.6)

    def beat1(b):
        b.backdrop("#0E1A3A", "#3B2A66", seed=13)

        def induce(a):
            tm = ctx.elapsed() - b.t0
            ph = tm * 3.0
            on = ease((tm - 0.8) / 0.6)
            d = 1 if math.sin(ph) >= 0 else -1
            g = VGroup(coil(b.C + low, 2.2, a), field(b.C + low, a, ph, 4.6), xphone(b.C + high, a), coil(b.C + high, 1.6, a, 4, "#E8B25A", lit=on * abs(math.sin(ph))))
            for k in range(6):
                ang = d * tm * 3.5 + k * math.pi / 3
                g.add(Circle(radius=0.11, stroke_width=0, fill_color="#FFE45C", fill_opacity=a * on).move_to(b.C + high + v(1.6 * math.cos(ang), 0.56 * math.sin(ang))))
            return g
        b.live(induce, b.t0 + 0.05, z=5)
        b.tape(vox.L(ctx, "INDUCTION", "इंडक्शन"), v(0, 4.3), GREEN, 4.2, 44, -2.0, t=b.t0 + 1.0)
    beat0(B[0])
    beat1(B[1])
