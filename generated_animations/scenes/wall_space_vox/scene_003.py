"""Shot 3 (scene 4, a one-scene punch): grammar = THE ASTRONAUT'S LINE. A big helmet with a reflective visor; the Earth rolls by in the visor; a speech bubble types out the astronaut's line (a 2003 flight) and
a counter flips to 2003. The camera pushes in on the visor."""
from __future__ import annotations

from generated_animations.scenes.wall_space_vox.art import W_, at, backdrop_now, earth, helmet
from generated_animations.shared.packkit import *


def animate(ctx):
    sh = Shot(ctx, 1)
    backdrop_now(ctx, "#05081A", "#0F1B3F", stars=True, seed=123)
    C = sh.C
    transition(ctx, 0.0, "iris", col="#05081A", dur=0.7)

    def world(tm, a):
        g = VGroup(helmet(C + v(0, 1.0), 1.6, a))
        for k in range(3):                                          # land and sea rolling past in the visor
            x = ((tm * 0.7 + k / 3) % 1.0) * 3.0 - 1.5
            g.add(Ellipse(width=0.9, height=0.5, stroke_width=0, fill_color="#8FA86A" if k % 2 else "#B8956A", fill_opacity=a * 0.8).move_to(C + v(x * 0.9, 0.2 + 0.2 * k)))
        return g
    keys = [(0.0, 1.0, 0.0, 1.0), (ctx.duration, 1.22, 0.0, 1.0)]
    sh.world(world, keys, z=5, t_in=-0.3)
    b = sh.beats[0]
    counter(ctx, C + v(0, 4.8), 1990, 2003, 0.3, dur=1.1, fmt="{:.0f}", size=70, col="#FFE45C", t_out=None)
    b.put(RoundedRectangle(corner_radius=0.35, width=6.4, height=1.6, stroke_color=INK, stroke_width=5, fill_color="#FFFFFF", fill_opacity=0.97).move_to(C + v(0, -2.3)), 1.0, z=7)
    b.text(vox.L(ctx, "“I didn't see the Great Wall.”", "“मुझे महान दीवार नहीं दिखी।”"), 26, v(0, -2.3), INK, 6.0, t=1.1, z=8)
    callout(ctx, vox.L(ctx, "Yang Liwei, first Chinese astronaut", "यांग लिवेई, चीन के पहले यात्री"), at(ctx, C, keys, v(0.0, 2.7)), v(0.0, 1.9), 0.8, None, col="#8CC8FF", size=22)
