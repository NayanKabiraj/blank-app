"""Shot 1 (scenes 1-2): a phone drops onto a round pad and its battery icon starts climbing with nothing plugged in; then the episode promise: coil, field, heat as three tapes."""
from __future__ import annotations

from generated_animations.scenes.wireless_charge_vox.art import battery, pad
from generated_animations.shared.packkit import *

W_ = "#FFFFFF"


def animate(ctx):
    B = [Beat(ctx, i, 2) for i in range(2)]

    def beat0(b):
        b.t0 = 0.0
        b.backdrop("#1B2F5E", "#4B3A7A", seed=3)
        b.live(lambda a: pad(b.C + v(0, -2.6), a), 0.0, z=4)

        def drop(a):
            tm = ctx.elapsed()
            y = 4.0 - 5.9 * ease(tm / 0.9)                  # the phone lands on the pad in the first second
            return phone(1.8, "#3FB950").set_opacity(a).move_to(b.C + v(0, y))
        b.live(drop, 0.0, z=6)
        b.live(lambda a: battery(b.C + v(3.2, 2.6), a, min(1.0, max(0.0, (ctx.elapsed() - 1.0) / 3.5))), 0.9, z=6)
        b.text(vox.L(ctx, "NO WIRE?", "तार नहीं?"), 70, v(-1.6, 4.6), W_, 6.0, t=1.0)

    def beat1(b):
        b.backdrop("#1B2F5E", "#4B3A7A", seed=5)
        for k, (en, hi, col, p, r) in enumerate((("1  A HIDDEN COIL", "1  छुपी कॉइल", ORANGE, v(0, 2.8), -2.0), ("2  AN INVISIBLE FIELD", "2  न दिखने वाला फ़ील्ड", BLUE, v(0, 0.9), 2.0), ("3  WHY IT GETS WARM", "3  गरम क्यों होता है", RED, v(0, -1.0), -2.0))):
            b.tape(vox.L(ctx, en, hi), p, col, 6.6, 34, r, t=b.t0 + 0.4 + 0.9 * k)
    beat0(B[0])
    beat1(B[1])
