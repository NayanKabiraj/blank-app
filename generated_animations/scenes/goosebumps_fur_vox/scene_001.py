"""Shot 1 (scenes 1-3, ONE take): grammar = ZOOM INTO THE SKIN. Frame 0: a patch of skin whose bumps swell and shrink (the visible change). The camera then drops down through the skin to a cross-section: a hair,
its follicle and the tiny orange muscle that tightens, pulls the hair upright and raises the bump above it."""
from __future__ import annotations

from generated_animations.scenes.goosebumps_fur_vox.art import MUSC, W_, at, backdrop_now, bumps, cross
from generated_animations.shared.packkit import *


def animate(ctx):
    sh = Shot(ctx, 3)
    backdrop_now(ctx, "#3B1F4A", "#7A3F5E", stars=False, seed=111)
    C = sh.C
    t2, t3 = sh.t(1, 0.0), sh.t(2, 0.0)
    XC = C + v(0, -7.0)                                    # the cross-section sits below the skin patch in the world

    def world(tm, a):
        tight = ease((tm - t3 - 0.4) / 0.9)
        g = VGroup(bumps(C + v(0, 2.2), 6.6, 4.6, tm, a, amp=1.0))
        g.add(cross(XC, tight * 0.95, a))
        return g
    keys = [(0.0, 1.0, 0.0, 1.6), (t2 + 0.4, 1.0, 0.0, 1.8), (t3 - 0.3, 1.0, 0.0, -1.0), (t3 + 0.6, 1.0, 0.0, -5.6), (ctx.duration, 1.1, 0.0, -5.8)]
    sh.world(world, keys, z=5, t_in=-0.3)
    b0, b1, b2 = sh.beats
    callout(ctx, vox.L(ctx, "goosebumps", "रोंगटे"), at(ctx, C, keys, v(1.8, 3.4)), v(0.0, 1.5), 0.4, t2, col="#FFD6A8", size=30)
    callout(ctx, vox.L(ctx, "tiny muscle", "छोटी मांसपेशी"), at(ctx, C, keys, XC + v(-1.8, 0.2) - C), v(-1.4, -1.2), t3 + 0.2, None, col=MUSC, size=26)
    callout(ctx, vox.L(ctx, "hair stands up", "बाल खड़ा"), at(ctx, C, keys, XC + v(1.6, 2.2) - C), v(1.3, 1.2), t3 + 1.2, None, col="#8CC8FF", size=26)
    for i, (en, hi, col) in enumerate((("1  TINY MUSCLES", "1  छोटी मांसपेशियाँ", BLUE), ("2  LOST FUR", "2  खोए रोएँ", ORANGE), ("3  THE TRIGGERS", "3  कारण", GREEN))):
        y = -2.6 - 1.2 * i
        b1.put(RoundedRectangle(corner_radius=0.22, width=5.2, height=0.95, stroke_color=INK, stroke_width=4, fill_color=col, fill_opacity=1).move_to(C + v(0, y)), t2 + 0.4 + 0.6 * i, z=7)
        b1.text(vox.L(ctx, en, hi), 24, v(0, y), W_, 4.8, t=t2 + 0.45 + 0.6 * i, z=8)
    b0.tape(vox.L(ctx, "WHY THE BUMPS?", "ये उभार क्यों?"), v(0, -3.4), RED, 5.2, 34, -2.0, t=0.5)
    b2.text(vox.L(ctx, "TIGHT MUSCLE = BUMP", "कसी मांसपेशी = उभार"), 36, v(0, -3.4), W_, 6.4, t=t3 + 1.6)
