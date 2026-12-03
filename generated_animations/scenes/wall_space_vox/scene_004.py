"""Shot 4 (scenes 5-7, ONE take): grammar = A STRIP PAN IN THREE STATIONS. Station 1: a strip of land seen from orbit - the wall line is thin and the same colour as the ground, the city lights pop. Station 2: a camera
lens slides over the strip and magnifies, the wall suddenly appears (photos need a zoom lens). Station 3: a globe between two chalk bubbles: which myth next?"""
from __future__ import annotations

from generated_animations.scenes.wall_space_vox.art import LAND, W_, at, backdrop_now, land_strip
from generated_animations.shared.packkit import *


def animate(ctx):
    sh = Shot(ctx, 3)
    backdrop_now(ctx, "#05081A", "#14224A", stars=True, seed=124)
    C = sh.C
    t2, t3 = sh.t(1, 0.0), sh.t(2, 0.0)
    X1, X2, X3 = 0.0, 9.5, 19.0
    transition(ctx, 0.0, "wipe", col="#05081A", dur=0.6)

    def world(tm, a):
        g = VGroup(land_strip(C + v(X1, 2.0), 7.4, 3.6, a, wall=ease((tm - 0.3) / 1.2), tm=tm))
        g.add(land_strip(C + v(X2, 2.0), 7.4, 3.6, a, wall=1.0, tm=tm))
        lx = X2 - 2.6 + 4.0 * ease((tm - t2 - 0.4) / 1.4)
        g.add(Circle(radius=1.5, stroke_color=INK, stroke_width=10, stroke_opacity=a * ease((tm - t2) / 0.4), fill_color="#FFFFFF", fill_opacity=a * 0.12 * ease((tm - t2) / 0.4)).move_to(C + v(lx, 2.0)))
        mg = ease((tm - t2 - 0.6) / 0.8)
        g.add(Line(C + v(lx - 1.2, 2.0), C + v(lx + 1.2, 2.0 + 0.45), color="#6B4A2B", stroke_width=14 * mg + 0.01, stroke_opacity=a * mg))
        g.add(Circle(radius=1.5, stroke_width=0, fill_color="#2F5FA8", fill_opacity=a * 0.0).move_to(C + v(X3, 2.0)))
        g.add(Circle(radius=1.6, stroke_color=INK, stroke_width=6, stroke_opacity=a * ease((tm - t3) / 0.4), fill_color="#2D6FB8", fill_opacity=a * ease((tm - t3) / 0.4)).move_to(C + v(X3, 1.4)))
        g.add(Ellipse(width=1.8, height=1.1, stroke_width=0, fill_color="#8FA86A", fill_opacity=a * ease((tm - t3) / 0.4)).move_to(C + v(X3 - 0.3, 1.5)))
        return g
    keys = [(0.0, 1.0, X1, 1.2), (t2 - 0.4, 1.0, X1, 1.2), (t2 + 0.5, 1.0, X2, 1.2), (t3 - 0.4, 1.0, X2, 1.2), (t3 + 0.5, 1.0, X3, 1.4), (ctx.duration, 1.08, X3, 1.4)]
    sh.world(world, keys, z=5, t_in=-0.3)
    b0, b1, b2 = sh.beats
    callout(ctx, vox.L(ctx, "long but narrow", "लंबी पर पतली"), at(ctx, C, keys, v(X1 - 0.5, 2.0)), v(0.0, 1.9), 0.9, t2 - 0.3, col="#FFD6A8", size=26)
    callout(ctx, vox.L(ctx, "same colour as the land", "ज़मीन जैसा रंग"), at(ctx, C, keys, v(X1 + 1.2, 1.7)), v(0.0, -1.9), 1.5, t2 - 0.3, col="#9A7B52", size=24)
    callout(ctx, vox.L(ctx, "city lights pop", "शहर की रोशनी चमके"), at(ctx, C, keys, v(X1 + 2.8, 0.8)), v(0.2, -1.7), 2.1, t2 - 0.3, col="#FFE45C", size=24)
    callout(ctx, vox.L(ctx, "zoom lens: it appears", "ज़ूम लेंस: दिख गई"), at(ctx, C, keys, v(X2, 3.6)), v(0.0, 1.5), t2 + 1.2, t3, col="#FFB27A", size=26)
    b0.text(vox.L(ctx, "NAKED EYE", "नंगी आँख"), 44, v(0, -3.6), W_, 5.0, t=0.4)
    b1.tape(vox.L(ctx, "ONLY WITH A ZOOM LENS", "सिर्फ़ ज़ूम लेंस से"), v(0, -3.4), ORANGE, 6.0, 30, -2.0, t=t2 + 0.7)
    for x, col, en, hi in ((-2.1, "#FFD0D0", "Which myth next?", "अगला कौन सा मिथक?"), (2.1, "#D4F5D9", "Tell us below!", "नीचे बताइए!")):
        b2.put(RoundedRectangle(corner_radius=0.3, width=3.9, height=1.5, stroke_color=INK, stroke_width=4, fill_color=col, fill_opacity=0.95).move_to(C + v(x, 4.4)), t3 + 0.6, z=6)
        b2.text(vox.L(ctx, en, hi), 26, v(x, 4.4), INK, 3.5, t=t3 + 0.8)
