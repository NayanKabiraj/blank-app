"""Shot 1 (scene 1, a one-scene punch): grammar = THE WINDOW SEEMS TO SAG. An old window; the orange strip along the bottom of the pane swells from nothing to thick in the first two seconds (the visible change),
a slow drip runs down the glass and two callouts name the belief and the suspect."""
from __future__ import annotations

from generated_animations.scenes.glass_flow_vox.art import GLASS, THICK, W_, at, backdrop_now, old_window
from generated_animations.shared.packkit import *


def animate(ctx):
    sh = Shot(ctx, 1)
    backdrop_now(ctx, "#2E3A2B", "#1B2A28", stars=False, seed=91)
    C = sh.C
    Wc = C + v(0, 1.6)

    def world(tm, a):
        g = VGroup(old_window(Wc, 4.4, 5.6, a, strip=0.12 + 0.9 * ease((tm - 0.3) / 1.6), flip=math.pi))
        d = (tm * 0.35) % 1.0
        g.add(Circle(radius=0.16, stroke_width=0, fill_color=W_, fill_opacity=a * 0.7).move_to(Wc + v(-0.9, 2.2 - 4.0 * d)))
        g.add(Circle(radius=0.12, stroke_width=0, fill_color=W_, fill_opacity=a * 0.7).move_to(Wc + v(0.8, 2.6 - 4.2 * ((d + 0.5) % 1.0))))
        return g
    keys = [(0.0, 1.0, 0.0, 1.0), (ctx.duration, 1.18, 0.0, 0.2)]
    sh.world(world, keys, z=5, t_in=-0.3)
    b = sh.beats[0]
    callout(ctx, vox.L(ctx, "thicker at the bottom", "नीचे से मोटा"), at(ctx, C, keys, Wc - C + v(0.8, -2.5)), v(1.4, 0.9), 1.0, None, col=THICK, size=28)
    callout(ctx, vox.L(ctx, "glass flows?", "काँच बहता है?"), at(ctx, C, keys, Wc - C + v(0, 1.5)), v(0.0, 1.6), 0.4, None, col=RED, size=30)
    b.tape(vox.L(ctx, "OLD WINDOWS SAG?", "पुरानी खिड़की झुकती है?"), v(0, -3.4), RED, 5.8, 32, -2.0, t=0.7)
