"""Shot 4 (scenes 5-7): grammar = TWO GAUGES AND A SLIDER. Scene 5: the same feather on your arm (gauge low) then on a friend's touch (gauge jumps). Scene 6: a delay slider moves from 0 to long
and the gauge climbs with it. Scene 7: a vote with two buttons. Transitions: blinds, then iris."""
from __future__ import annotations

from generated_animations.scenes.tickle_brain_vox.art import W_, at, feather, forearm, gauge, backdrop_now
from generated_animations.shared.packkit import *


def animate(ctx):
    sh = Shot(ctx, 3)
    backdrop_now(ctx, "#2D1B4E", "#7A4A9C", stars=False, seed=44)
    C = sh.C
    t1, t2 = sh.t(1, 0.0), sh.t(2, 0.0)
    transition(ctx, 0.0, "blinds", col="#1B1240", dur=0.6)
    transition(ctx, t2, "iris", col="#1B1240", dur=0.8)

    def world(tm, a):
        g = VGroup()
        if tm < t1 + 0.3:                                  # you vs someone else
            s = a * (1 - ease((tm - t1) / 0.3))
            you = 0.06
            other = 0.15 + 0.75 * ease((tm - 1.1) / 0.5)
            g.add(gauge(C + v(-2.2, 3.2), 0.8, s, you), gauge(C + v(2.2, 3.2), 0.8, s, other))
            g.add(forearm(C + v(-2.2, 0.8), s, 2.6, False), forearm(C + v(2.2, 0.8), s, 2.6, False))
            g.add(feather(C + v(-2.2 + 0.7 * math.sin(tm * 3), 1.45), s, 0.4, 0.7), feather(C + v(2.2 + 0.7 * math.sin(tm * 3 + 1.0), 1.45), s, 0.4, 0.7))
        elif tm < t2 + 0.3:                                # the delay slider
            s = a * ease((tm - t1 - 0.3) / 0.3) * (1 - ease((tm - t2) / 0.3))
            d = ease((tm - t1 - 0.9) / 2.2)
            g.add(Line(C + v(-3.2, 1.2), C + v(3.2, 1.2), color=INK, stroke_width=10, stroke_opacity=s))
            g.add(Circle(radius=0.32, stroke_color=INK, stroke_width=4, stroke_opacity=s, fill_color=ORANGE, fill_opacity=s).move_to(C + v(-3.2 + 6.4 * d, 1.2)))
            g.add(gauge(C + v(0, 3.4), 1.0, s, 0.1 + 0.8 * d))
        else:                                              # the vote
            s = a * ease((tm - t2 - 0.3) / 0.4)
            g.add(gauge(C + v(0, 3.6), 0.9, s, 0.1))
        return g
    keys = [(0.0, 1.0, 0.0, 1.8), (t1, 1.05, 0.0, 1.8), (t2, 1.1, 0.0, 2.0), (ctx.duration, 1.0, 0.0, 1.8)]
    sh.world(world, keys, z=5, t_in=-0.3)
    b0, b1, b2 = sh.beats
    callout(ctx, vox.L(ctx, "you: no surprise", "आप: कोई चौंक नहीं"), at(ctx, C, keys, v(-2.2, 3.2)), v(-0.2, 2.3), 0.6, t1, col=BLUE, size=24)
    callout(ctx, vox.L(ctx, "friend: surprise!", "दोस्त: चौंक!"), at(ctx, C, keys, v(2.2, 3.2)), v(0.2, 2.3), 1.3, t1, col=PINK, size=24)
    b1.text(vox.L(ctx, "DELAY", "देरी"), 40, v(0, -0.2), W_, 4.0, t=t1 + 0.6)
    b1.text(vox.L(ctx, "more tickle", "और गुदगुदी"), 44, v(0, -1.6), "#FFE45C", 6.0, t=t1 + 1.6)
    for x, col, en, hi in ((-2.1, "#D4F5D9", "Try your arm", "अपनी बाँह पर"), (2.1, "#FFD0D0", "Ask a friend", "दोस्त से करवाइए")):
        b2.put(RoundedRectangle(corner_radius=0.3, width=3.7, height=1.5, stroke_color=INK, stroke_width=4, fill_color=col, fill_opacity=0.95).move_to(C + v(x, -0.4)), t2 + 0.6, z=6)
        b2.text(vox.L(ctx, en, hi), 30, v(x, -0.4), INK, 3.3, t=t2 + 0.8)
    b2.tape(vox.L(ctx, "YOUR TURN", "आपकी बारी"), v(0, -3.1), BLUE, 4.4, 36, 2.0, t=t2 + 0.9)
