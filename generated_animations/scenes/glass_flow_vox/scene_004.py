"""Shot 4 (scene 7, a one-scene close): grammar = CHALKBOARD VOTE. Two chalk bubbles and an iris in; a magnifier circles a window drawn in chalk on the board."""
from __future__ import annotations

from generated_animations.scenes.glass_flow_vox.art import GLASS, W_, at, backdrop_now, old_window
from generated_animations.shared.packkit import *


def animate(ctx):
    sh = Shot(ctx, 1)
    backdrop_now(ctx, "#1F3A2E", "#2E5A45", stars=False, seed=94)
    C = sh.C
    transition(ctx, 0.0, "iris", col="#10201A", dur=0.8)

    def world(tm, a):
        g = VGroup(old_window(C + v(0, 0.6), 2.4, 3.0, a * 0.9, strip=0.5, flip=math.pi))
        r = 0.9 + 0.08 * math.sin(4 * tm)
        g.add(Circle(radius=r, stroke_color="#FFE45C", stroke_width=8, stroke_opacity=a, fill_opacity=0).move_to(C + v(0.6 * math.sin(1.3 * tm), -0.4 + 0.5 * math.cos(1.1 * tm) + 0.6)))
        return g
    keys = [(0.0, 1.0, 0.0, 0.8), (ctx.duration, 1.12, 0.0, 1.0)]
    sh.world(world, keys, z=5, t_in=-0.3)
    b = sh.beats[0]
    for x, col, en, hi in ((-2.1, "#FFD0D0", "Which myth next?", "अगला कौन सा मिथक?"), (2.1, "#D4F5D9", "Tell us below!", "नीचे बताइए!")):
        b.put(RoundedRectangle(corner_radius=0.3, width=3.9, height=1.5, stroke_color=INK, stroke_width=4, fill_color=col, fill_opacity=0.95).move_to(C + v(x, 4.0)), 0.5, z=6)
        b.text(vox.L(ctx, en, hi), 26, v(x, 4.0), INK, 3.5, t=0.7)
    b.tape(vox.L(ctx, "BUST THE NEXT ONE", "अगला मिथक तोड़िए"), v(0, -3.2), BLUE, 5.2, 36, 2.0, t=1.2)
