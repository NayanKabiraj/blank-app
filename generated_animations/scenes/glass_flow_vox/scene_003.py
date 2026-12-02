"""Shot 3 (scenes 4-6, ONE take): grammar = A WORKSHOP STRIP PAN. The camera slides right along a strip: (1) two time bars, a tiny orange 'medieval window' bar and a huge blue bar running off screen
('time needed to see flow'); (2) a spinning crown-glass disc with a thick bulls-eye middle and panes cut from it; (3) a pane that flips so its heavy edge ends up at the BOTTOM of the window."""
from __future__ import annotations

from generated_animations.scenes.glass_flow_vox.art import GLASS, THICK, W_, at, backdrop_now, disc, old_window
from generated_animations.shared.packkit import *


def animate(ctx):
    sh = Shot(ctx, 3)
    backdrop_now(ctx, "#1C2433", "#2B3A52", stars=False, seed=93)
    C = sh.C
    t2, t3 = sh.t(1, 0.0), sh.t(2, 0.0)
    X1, X2, X3 = 0.0, 10.0, 20.0
    transition(ctx, 0.0, "wipe", col="#1C2433", dur=0.6)

    def world(tm, a):
        g = VGroup(Line(C + v(-4.5, -1.6), C + v(25.0, -1.6), color=W_, stroke_width=5, stroke_opacity=a * 0.5))
        grow = ease((tm - 0.5) / 1.4)
        g.add(Rectangle(width=0.35, height=0.9, stroke_color=INK, stroke_width=3, stroke_opacity=a, fill_color=THICK, fill_opacity=a).move_to(C + v(X1 - 3.4, 3.4)))
        g.add(Rectangle(width=8.6 * grow + 0.01, height=0.9, stroke_color=INK, stroke_width=3, stroke_opacity=a, fill_color=BLUE, fill_opacity=a * (grow > 0.02)).move_to(C + v(X1 - 3.2 + 4.3 * grow, 1.7)))
        g.add(disc(C + v(X2, 2.2), 2.4, tm, a))
        cut = ease((tm - t2 - 1.5) / 0.5)
        g.add(Rectangle(width=1.6, height=1.6, stroke_color=RED, stroke_width=6 * cut, stroke_opacity=a * cut, fill_opacity=0).move_to(C + v(X2 - 1.0, 2.9)))
        g.add(Rectangle(width=1.6, height=1.6, stroke_color=RED, stroke_width=6 * cut, stroke_opacity=a * cut, fill_opacity=0).move_to(C + v(X2 + 1.0, 1.4)))
        flip = math.pi * ease((tm - t3 - 0.7) / 1.0)
        g.add(old_window(C + v(X3, 2.2), 3.4, 4.6, a, strip=0.9, flip=flip))
        return g
    keys = [(0.0, 1.0, X1, 1.2), (t2 - 0.4, 1.0, X1, 1.2), (t2 + 0.5, 1.0, X2, 1.2), (t3 - 0.4, 1.0, X2, 1.2), (t3 + 0.5, 1.0, X3, 1.2), (ctx.duration, 1.08, X3, 1.2)]
    sh.world(world, keys, z=5, t_in=-0.3)
    b0, b1, b2 = sh.beats
    callout(ctx, vox.L(ctx, "medieval window", "मध्ययुगीन खिड़की"), at(ctx, C, keys, v(X1 - 3.4, 3.9)), v(1.4, 1.2), 0.4, t2 - 0.3, col=THICK, size=24)
    callout(ctx, vox.L(ctx, "time needed to see flow", "बहाव दिखने का समय"), at(ctx, C, keys, v(X1 + 1.0, 1.7)), v(0.0, -1.4), 1.5, t2 - 0.3, col=BLUE, size=24)
    callout(ctx, vox.L(ctx, "thick bulls-eye middle", "बीच में मोटा उभार"), at(ctx, C, keys, v(X2, 2.2)), v(2.0, 2.4), t2 + 0.7, t3, col=THICK, size=24)
    callout(ctx, vox.L(ctx, "heavy edge down", "भारी किनारा नीचे"), at(ctx, C, keys, v(X3 + 0.5, 0.2)), v(1.6, -1.2), t3 + 1.7, None, col=THICK, size=26)
    b0.text(vox.L(ctx, "FAR TOO SLOW", "बहुत ज़्यादा धीमा"), 40, v(0, -3.6), W_, 6.0, t=0.5)
    b1.tape(vox.L(ctx, "SPUN INTO A DISC", "घुमाकर थाली बनी"), v(0, -3.4), ORANGE, 5.6, 30, -2.0, t=t2 + 0.7)
