"""Shot 4 (scenes 6-7): grammar = THOUGHT BUBBLE, then A VOTE. A head 'thinks' the Moon: next to the hills its image stretches in the bubble (a ruler shows 1x then ~1.7x in the head, 1x in the
sky) with a still-unsolved tape; then two Moons side by side with a pulsing ring: which looks bigger to you - and a coin to settle it."""
from __future__ import annotations

from generated_animations.scenes.moon_horizon_vox.art import GOLD, MOON, ORANGE_MOON, W_, at, bubble, coin, head, moon, backdrop_now
from generated_animations.shared.packkit import *


def animate(ctx):
    sh = Shot(ctx, 2)
    backdrop_now(ctx, "#101634", "#3A2E66", stars=True, seed=24)
    C = sh.C
    t_vote = sh.t(1, 0.0)
    transition(ctx, t_vote, "iris", col="#070B1C", dur=0.8)

    def world(tm, a):
        g = VGroup()
        vote = ease((tm - t_vote - 0.4) / 0.6)
        if vote < 1:
            s = a * (1 - vote)
            grow = 1.0 + 0.75 * ease((tm - 0.5) / 1.6)
            g.add(head(C + v(-2.3, -0.6), 1.5, s), bubble(C + v(0.4, 2.7), 4.6, 3.4, s))
            g.add(moon(C + v(0.4, 2.7), 0.85 * grow, s, ORANGE_MOON))
            g.add(moon(C + v(3.0, -1.6), 0.85, s, MOON))                 # the real Moon in the sky stays the same size
            g.add(Line(C + v(3.0, -2.7), C + v(3.0, -0.5), color=W_, stroke_width=4, stroke_opacity=s * 0.7))
        else:
            pulse = 1.0 + 0.06 * math.sin(tm * 6)
            g.add(moon(C + v(-2.0, 1.2), 1.05, a * vote, ORANGE_MOON), moon(C + v(2.0, 1.2), 1.05, a * vote, MOON))
            ring_x = -2.0 if int((tm - t_vote) * 1.6) % 2 == 0 else 2.0
            g.add(Circle(radius=1.35 * pulse, stroke_color=W_, stroke_width=6, stroke_opacity=a * vote, fill_opacity=0).move_to(C + v(ring_x, 1.2)))
            g.add(coin(C + v(0, -1.7), 0.55, a * vote))
        return g
    keys = [(0.0, 1.0, 0.0, 0.8), (t_vote, 1.15, 0.0, 0.8), (ctx.duration, 1.0, 0.0, 0.8)]
    sh.world(world, keys, z=5, t_in=-0.3)
    callout(ctx, vox.L(ctx, "brain stretches it", "दिमाग़ खींचता है"), at(ctx, C, keys, v(0.4, 4.2)), v(-1.4, 0.3), 1.2, t_vote - 0.2, col=PINK, size=26)
    sh.beats[0].tape(vox.L(ctx, "STILL UNSOLVED", "अब भी अनसुलझा"), v(0, -3.4), RED, 5.4, 34, -2.0, t=1.8)
    sh.beats[1].text(vox.L(ctx, "WHICH LOOKS BIGGER?", "कौन सा बड़ा?"), 50, v(0, 4.3), "#FFE45C", 8.0, t=t_vote + 0.9)
