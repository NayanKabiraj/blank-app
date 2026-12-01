"""Shot 3 (scenes 5-6): grammar = RISE ABOVE THE AIR, THEN A VOTE. The camera climbs through the air layer: below it the star flickers, above it the same star turns steady (the air is what flickered). Then a
wipe to two dots, one flickering and one steady, and the question: which one is the planet?"""
from __future__ import annotations

from generated_animations.scenes.stars_twinkle_vox.art import W_, air_layer, at, backdrop_now, star
from generated_animations.shared.packkit import *


def animate(ctx):
    sh = Shot(ctx, 2)
    backdrop_now(ctx, "#02030C", "#1B2A5C", stars=True, seed=53)
    C = sh.C
    t_vote = sh.t(1, 0.0)
    transition(ctx, t_vote, "iris", col="#02030C", dur=0.8)

    def world(tm, a):
        g = VGroup()
        vote = ease((tm - t_vote - 0.4) / 0.6)
        if vote < 1:
            s = a * (1 - vote)
            g.add(air_layer(C, -1.6, 2.2, s, tm))
            rise = ease((tm - 0.4) / 1.6)                  # the star is above the air layer once the camera has climbed
            g.add(star(C + v(0, 2.6 + 3.2 * rise), 0.22, s, tm, steady=rise > 0.85))
        else:
            g.add(star(C + v(-2.0, 1.4), 0.3, a * vote, tm), star(C + v(2.0, 1.4), 0.3, a * vote, tm, steady=True))
        return g
    keys = [(0.0, 1.0, 0.0, 1.0), (1.8, 1.1, 0.0, 3.6), (t_vote, 1.1, 0.0, 3.6), (t_vote + 0.5, 1.0, 0.0, 1.0), (ctx.duration, 1.0, 0.0, 1.0)]
    sh.world(world, keys, z=5, t_in=-0.3)
    b0, b1 = sh.beats
    callout(ctx, vox.L(ctx, "air: flicker", "हवा: झिलमिल"), at(ctx, C, keys, v(0.0, 0.3)), v(-2.0, 0.6), 0.3, 1.6, col=BLUE, size=26)
    callout(ctx, vox.L(ctx, "above the air: steady", "हवा के ऊपर: स्थिर"), at(ctx, C, keys, v(0.0, 5.8)), v(-1.6, -1.4), 2.0, t_vote - 0.2, col=GREEN, size=26)
    b0.tape(vox.L(ctx, "NO AIR, NO TWINKLE", "हवा नहीं, झिलमिल नहीं"), v(0, -3.2), RED, 6.0, 34, -2.0, t=1.4)
    b1.text(vox.L(ctx, "WHICH IS THE PLANET?", "ग्रह कौन सा है?"), 46, v(0, 4.3), "#FFE45C", 8.0, t=t_vote + 0.9)
    b1.text("A", 60, v(-2.0, -0.6), W_, 2.0, t=t_vote + 1.0)
    b1.text("B", 60, v(2.0, -0.6), W_, 2.0, t=t_vote + 1.0)
