"""Shot 4 (scene 7, a one-scene close): the iris opens on two crayons; the white one rises and the Sun above it turns white again - the answer the viewer votes on."""
from __future__ import annotations

from generated_animations.scenes.grammar_demo.art import SUN_Y, W_, sun
from generated_animations.shared.packkit import *


def crayon(C, col, a, label):
    return VGroup(Rectangle(width=0.9, height=3.4, stroke_color=INK, stroke_width=5, stroke_opacity=a, fill_color=col, fill_opacity=a).move_to(C),
                  Polygon(C + v(-0.45, 1.7), C + v(0.45, 1.7), C + v(0, 2.5), stroke_color=INK, stroke_width=5, stroke_opacity=a, fill_color=col, fill_opacity=a))


def animate(ctx):
    sh = Shot(ctx, 1)
    sh.backdrop("#101634", "#2A3A78", stars=True, seed=12)
    C = sh.C
    transition(ctx, 0.0, "iris", col="#070B1C", dur=0.9)

    def world(tm, a):
        up = ease((tm - 1.2) / 0.7)
        g = VGroup(crayon(C + v(-1.4, -2.2), SUN_Y, a, "Y"), crayon(C + v(1.4, -2.2 + 1.0 * up), W_, a, "W"))
        g.add(sun(C + v(0, 3.4), 1.1, SUN_Y if up < 0.5 else W_, a, tm, 10))
        return g
    sh.world(world, [(0.0, 1.35, 0.0, 0.0), (2.0, 1.0, 0.0, 0.4)], z=5)
    callout(ctx, vox.L(ctx, "from space", "अंतरिक्ष से"), C + v(0.9, 3.0), v(1.6, 1.6), 1.6, None, col=INK, size=26)
