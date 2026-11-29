"""Shot 2 (scenes 3-4): the pad's lid lifts off to show a flat copper coil; then current dots race round the coil, reversing direction, while field loops above it flip up and down."""
from __future__ import annotations

from generated_animations.scenes.wireless_charge_vox.art import COPPER, coil, field, pad
from generated_animations.shared.packkit import *

W_ = "#FFFFFF"


def animate(ctx):
    B = [Beat(ctx, i, 2) for i in range(2)]

    def beat0(b):
        b.t0 = 0.0                                             # backdrop from the first frame of the shot: no blank paper flash between shots
        b.backdrop("#10224A", "#2B4C7E", seed=7)
        C = b.C + v(0, -1.4)
        b.live(lambda a: coil(C, 2.4, a), b.t0 + 0.1, z=4)

        def lid(a):
            tm = ctx.elapsed() - b.t0
            return pad(C + v(0, 4.2 * ease((tm - 0.3) / 0.9)), a * (1 - 0.6 * ease((tm - 0.3) / 0.9)))
        b.live(lid, b.t0 + 0.05, z=5)
        b.tape(vox.L(ctx, "COPPER COIL", "तांबे की कॉइल"), v(0, -4.2), ORANGE, 4.6, 36, -1.5, t=b.t0 + 1.2)

    def beat1(b):
        b.backdrop("#10224A", "#2B4C7E", seed=9)
        C = b.C + v(0, -2.6)

        def run(a):
            tm = ctx.elapsed() - b.t0
            ph = tm * 3.0
            d = 1 if math.sin(ph) >= 0 else -1
            g = VGroup(coil(C, 2.4, a), field(C, a, ph, 3.0))
            for k in range(8):
                ang = d * tm * 3.5 + k * math.pi / 4
                g.add(Circle(radius=0.12, stroke_width=0, fill_color="#FFE45C", fill_opacity=a).move_to(C + v(2.4 * math.cos(ang), 0.84 * math.sin(ang))))
            return g
        b.live(run, b.t0 + 0.1, z=5)
        b.tape(vox.L(ctx, "FLIPS, FLIPS, FLIPS", "पलटता, पलटता, पलटता"), v(0, 4.4), BLUE, 6.0, 34, -1.5, t=b.t0 + 0.9)
    beat0(B[0])
    beat1(B[1])
