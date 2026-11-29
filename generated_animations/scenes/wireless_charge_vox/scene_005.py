"""Shot 5 (scene 9): a cable on the left, a pad on the right, the phone swinging between them; the viewer picks one."""
from __future__ import annotations

from generated_animations.scenes.wireless_charge_vox.art import pad
from generated_animations.shared.packkit import *

W_ = "#FFFFFF"


def animate(ctx):
    B = [Beat(ctx, 0, 1)]

    def beat0(b):
        b.t0 = 0.0                                             # backdrop from the first frame of the shot: no blank paper flash between shots
        b.backdrop("#1B2F5E", "#4B3A7A", seed=19)
        b.put(VGroup(Line(b.C + v(-3.0, -4.0), b.C + v(-3.0, -1.0), color=INK, stroke_width=12), RoundedRectangle(corner_radius=0.1, width=0.5, height=0.7, stroke_color=INK, stroke_width=4, fill_color="#DDDDDD", fill_opacity=1).move_to(b.C + v(-3.0, -0.7))), b.t0 + 0.2, z=5)
        b.live(lambda a: pad(b.C + v(2.4, -3.4), a).scale(0.6), b.t0 + 0.2, z=4)
        b.live(lambda a: phone(1.6, "#3FB950").set_opacity(a).move_to(b.C + v(2.4 * math.sin(ctx.elapsed() * 1.4), 1.4)), b.t0 + 0.3, z=6)
        b.tape(vox.L(ctx, "CABLE", "केबल"), v(-2.6, 3.8), BLUE, 3.0, 40, -3.0, t=b.t0 + 0.6)
        b.tape(vox.L(ctx, "PAD", "पैड"), v(2.6, 3.8), ORANGE, 3.0, 40, 3.0, t=b.t0 + 1.0)
        b.tape(vox.L(ctx, "TELL ME BELOW", "नीचे बताइए"), v(0, -1.6), RED, 5.4, 34, -1.5, t=b.t0 + 1.6)
    beat0(B[0])
