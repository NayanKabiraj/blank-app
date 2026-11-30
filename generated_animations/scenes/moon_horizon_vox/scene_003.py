"""Shot 3 (scene 5, a one-scene punch): grammar = TOP-DOWN DIAGRAM with a ticking counter. Earth and Moon seen from above (not to scale): the overhead Moon is a little nearer than the
horizon Moon, and the counter ticks up to +1.5 %. The camera drifts from the whole diagram in to the observer."""
from __future__ import annotations

from generated_animations.scenes.moon_horizon_vox.art import GOLD, MOON, W_, at, moon, backdrop_now
from generated_animations.shared.packkit import *


def animate(ctx):
    sh = Shot(ctx, 1)
    backdrop_now(ctx, "#0B1030", "#1B2A5C", stars=True, seed=23)
    C = sh.C
    E, M, R = v(-2.5, 0.4), v(3.0, 0.4), 1.15
    over, hor = E + v(R, 0), E + v(0, R)            # the observer facing the Moon vs the observer for whom the Moon is on the horizon

    def world(tm, a):
        f = ease((tm - 0.4) / 0.9)
        g = VGroup(Circle(radius=R, stroke_color=INK, stroke_width=4, stroke_opacity=a, fill_color="#3F8FD8", fill_opacity=a).move_to(C + E),
                   Circle(radius=0.62, stroke_color=INK, stroke_width=4, stroke_opacity=a, fill_color=MOON, fill_opacity=a).move_to(C + M))
        g.add(Line(C + over, C + M + v(-0.62, 0), color=GREEN, stroke_width=7, stroke_opacity=a * f))
        g.add(Line(C + hor, C + M + v(-0.55, 0.28), color=RED, stroke_width=7, stroke_opacity=a * f))
        g.add(Circle(radius=0.13, stroke_width=0, fill_color=GREEN, fill_opacity=a).move_to(C + over))
        g.add(Circle(radius=0.13, stroke_width=0, fill_color=RED, fill_opacity=a).move_to(C + hor))
        return g
    keys = [(0.0, 0.85, 0.2, 0.4), (0.4, 0.85, 0.2, 0.4), (2.6, 1.0, 0.2, 0.5)]
    sh.world(world, keys, z=5, t_in=-0.3)
    callout(ctx, vox.L(ctx, "Moon overhead", "सिर के ऊपर चाँद"), at(ctx, C, keys, over), v(1.9, -1.7), 0.9, None, col=GREEN, size=26)
    callout(ctx, vox.L(ctx, "Moon on the horizon", "क्षितिज पर चाँद"), at(ctx, C, keys, hor), v(1.6, 1.9), 1.2, None, col=RED, size=26)
    counter(ctx, C + v(0, 4.3), 0.0, 1.5, 0.6, dur=1.8, fmt="+{:.1f}%", size=96, col="#FFE45C")
    sh.beats[0].text(vox.L(ctx, "FARTHER, not closer (not to scale)", "पास नहीं, दूर (पैमाना नहीं)"), 30, v(0, -3.5), W_, 8.0, t=1.2)
