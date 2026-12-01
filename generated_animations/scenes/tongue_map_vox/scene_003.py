"""Shot 3 (scenes 4-6, ONE take): grammar = A TIMELINE STRIP. The camera pans right along 1901 (a card with TINY bars: the real differences), 1942 (the same bars redrawn huge) and TODAY (a tongue where
every taste dot is everywhere), with a counter that ticks the years 1901 -> 1942."""
from __future__ import annotations

from generated_animations.scenes.tongue_map_vox.art import W_, ZONES, at, backdrop_now, tongue
from generated_animations.shared.packkit import *


def animate(ctx):
    sh = Shot(ctx, 3)
    backdrop_now(ctx, "#18253F", "#2E4A6B", stars=False, seed=63)
    C = sh.C
    t2, t3 = sh.t(1, 0.0), sh.t(2, 0.0)
    X1, X2, X3 = 0.0, 9.5, 19.0                              # the three cards sit side by side along the strip
    transition(ctx, 0.0, "wipe", col="#18253F", dur=0.6)

    def card(x, a, title_col):
        return RoundedRectangle(corner_radius=0.2, width=7.2, height=6.8, stroke_color=INK, stroke_width=6, stroke_opacity=a, fill_color="#F4EAD0", fill_opacity=a).move_to(C + v(x, 2.0))

    def world(tm, a):
        grow = ease((tm - t2 - 0.5) / 1.0)
        g = VGroup(Line(C + v(-4.5, -1.7), C + v(23.5, -1.7), color=W_, stroke_width=6, stroke_opacity=a * 0.6))
        g.add(card(X1, a, 0), card(X2, a, 0), card(X3, a, 0))
        for i, h in enumerate((0.26, 0.2, 0.3, 0.22)):             # 1901: tiny bars (small real differences)
            g.add(Rectangle(width=0.9, height=h, stroke_width=0, fill_color=(ZONES["sweet"], ZONES["salty"], ZONES["sour"], ZONES["bitter"])[i], fill_opacity=a).move_to(C + v(X1 - 2.2 + 1.45 * i, 0.9 + h / 2)))
        for i, h in enumerate((0.26, 0.2, 0.3, 0.22)):             # 1942: the same bars redrawn huge
            hh = h * (1 + 11 * grow)
            g.add(Rectangle(width=0.9, height=hh, stroke_width=0, fill_color=(ZONES["sweet"], ZONES["salty"], ZONES["sour"], ZONES["bitter"])[i], fill_opacity=a).move_to(C + v(X2 - 2.2 + 1.45 * i, 0.9 + hh / 2)))
        g.add(tongue(C + v(X3, 2.2), 0.95, a, zones=0.0, uniform=1.0, dots=1.0))
        return g
    keys = [(0.0, 1.0, X1, 1.6), (t2 - 0.4, 1.0, X1, 1.6), (t2 + 0.5, 1.0, X2, 1.6), (t3 - 0.4, 1.0, X2, 1.6), (t3 + 0.5, 1.0, X3, 1.6), (ctx.duration, 1.05, X3, 1.8)]
    sh.world(world, keys, z=5, t_in=-0.3)
    b0, b1, b2 = sh.beats
    counter(ctx, C + v(0, 4.4), 1901, 1942, t2 - 0.1, dur=1.2, fmt="{:.0f}", size=70, col="#FFE45C", t_out=t3)
    callout(ctx, vox.L(ctx, "tiny differences", "छोटे-से फ़र्क़"), at(ctx, C, keys, v(X1 + 0.5, 1.1)), v(0.0, 1.9), 0.4, t2 - 0.3, col=BLUE, size=26)
    callout(ctx, vox.L(ctx, "redrawn: looks huge", "दोबारा बना: बहुत बड़ा"), at(ctx, C, keys, v(X2 + 0.5, 3.0)), v(0.0, 1.8), t2 + 1.2, t3, col=RED, size=26)
    callout(ctx, vox.L(ctx, "every taste, everywhere", "हर स्वाद, हर जगह"), at(ctx, C, keys, v(X3, 2.2)), v(2.2, 2.4), t3 + 0.9, None, col=GREEN, size=26)
    b0.text(vox.L(ctx, "1901", "1901"), 54, v(0, -3.5), W_, 4.0, t=0.4)
    b1.tape(vox.L(ctx, "A HARVARD REDRAW", "हार्वर्ड में दोबारा बनाया"), v(0, -3.4), RED, 5.6, 32, -2.0, t=t2 + 0.7)
