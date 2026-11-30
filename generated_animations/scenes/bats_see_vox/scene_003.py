"""Shot 3 (scenes 4-6): grammar = THREE QUICK STATES ON ONE STAGE (a fruit bat reaches for fruit by SIGHT: sight lines run from its eye to the fruit; then sound arcs and an eye join with a plus
sign; then a vote with two speech bubbles). The camera drifts in on the bat the whole time."""
from __future__ import annotations

from generated_animations.scenes.bats_see_vox.art import W_, at, bat, eye, fruit, backdrop_now
from generated_animations.shared.packkit import *


def animate(ctx):
    sh = Shot(ctx, 3)
    backdrop_now(ctx, "#1A1440", "#4B3A7A", stars=True, seed=33)
    C = sh.C
    t1, t2 = sh.t(1, 0.0), sh.t(2, 0.0)
    transition(ctx, 0.0, "wipe", col="#0E0A1C", dur=0.6)
    transition(ctx, t2, "flash", dur=0.4)

    def world(tm, a):
        g = VGroup()
        if tm < t1 + 0.3:                                  # state 1: fruit bat, sight first
            s = a * (1 - ease((tm - t1) / 0.3))
            g.add(Line(C + v(-4.4, 5.0), C + v(4.4, 4.4), color="#6B4A2B", stroke_width=14, stroke_opacity=s))
            fx = [(-1.6, 3.7), (0.2, 3.9), (2.0, 3.6)]
            for x, y in fx:
                g.add(fruit(C + v(x, y), 0.45, s))
            p = C + v(0.2 + 0.6 * math.sin(tm * 1.5), 0.6)
            g.add(bat(p, 1.0, s, tm, eye_open=1.0))
            for x, y in fx:
                u = (tm * 0.8) % 1.0
                a0, a1 = p + v(0, 0.95), C + v(x, y - 0.3)
                for k in range(5):
                    q = (k / 5 + u) % 1.0
                    g.add(Circle(radius=0.07, stroke_width=0, fill_color=YEL, fill_opacity=s * 0.9).move_to(a0 + (a1 - a0) * q))
        elif tm < t2 + 0.3:                                # state 2: sound + sight
            s = a * ease((tm - t1 - 0.3) / 0.3) * (1 - ease((tm - t2) / 0.3))
            g.add(bat(C + v(0, 1.2), 1.1, s, tm, flap=False))
            for k in range(3):
                f = ((tm * 0.9) + k / 3) % 1.0
                g.add(Circle(radius=0.8 + 1.6 * f, stroke_color=YEL, stroke_width=5, stroke_opacity=s * (1 - f), fill_opacity=0).move_to(C + v(-3.0, 3.8)))
            g.add(eye(C + v(3.0, 3.8), 1.5, s, 1.0))
            g.add(ctx.text("+", 90, W_, 1.5).move_to(C + v(0, 3.8)).set_opacity(s))
        else:                                              # state 3: the vote
            s = a * ease((tm - t2 - 0.3) / 0.4)
            g.add(bat(C + v(0, 0.9), 1.0, s, tm))
        return g
    keys = [(0.0, 1.0, 0.0, 1.6), (ctx.duration, 1.3, 0.0, 2.2)]
    sh.world(world, keys, z=5, t_in=-0.3)
    b0, b1, b2 = sh.beats
    callout(ctx, vox.L(ctx, "sight first", "पहले नज़र"), at(ctx, C, keys, v(0.2, 1.55)), v(-2.0, 2.2), 0.8, t1, col=GREEN, size=26)
    callout(ctx, vox.L(ctx, "some never click", "कुछ क्लिक करते ही नहीं"), at(ctx, C, keys, v(2.0, 3.6)), v(0.0, -2.4), 1.5, t1, col=ORANGE, size=24)
    b1.text(vox.L(ctx, "SOUND + SIGHT", "आवाज़ + नज़र"), 54, v(0, -3.4), W_, 8.0, t=t1 + 0.6)
    for x, col in ((-2.1, "#FFD0D0"), (2.1, "#D4F5D9")):
        b2.put(RoundedRectangle(corner_radius=0.3, width=3.6, height=1.5, stroke_color=INK, stroke_width=4, fill_color=col, fill_opacity=0.95).move_to(C + v(x, 3.8)), t2 + 0.5, z=6)
    b2.text(vox.L(ctx, "Blind as a bat!", "अंधा चमगादड़!"), 30, v(-2.1, 3.8), INK, 3.2, t=t2 + 0.7)
    b2.text(vox.L(ctx, "They can see.", "वे देख सकते हैं।"), 30, v(2.1, 3.8), INK, 3.2, t=t2 + 1.4)
    b2.put(Line(C + v(-3.5, 3.8), C + v(-0.7, 3.8), color=RED, stroke_width=8), t2 + 1.0, z=9, pop=0)
