"""Shot 1 (scene 1, a one-scene punch, curiosity arm): grammar = TWO SKIES, ONE WIPE. Frame 0 already splits the screen: a blue noon sky with a high sun above, an orange-red sunset sky with a low sun below;
a bright scan line sweeps up and down the split so the two colours trade places, and the camera pushes in on the boundary."""
from __future__ import annotations

from generated_animations.scenes.sunset_light_vox.art import BLUE_P, ORANGE_P, RED_P, W_, at, backdrop_now, sun
from generated_animations.shared.packkit import *


def animate(ctx):
    sh = Shot(ctx, 1)
    backdrop_now(ctx, "#0E2A5A", "#1F5FA8", stars=False, seed=101)
    C = sh.C

    def world(tm, a):
        edge = 0.2 + 1.3 * math.sin(1.3 * tm)               # the split line slides up and down
        g = VGroup()
        low = Rectangle(width=11.0, height=9.0, stroke_width=0, fill_color="#C8431F", fill_opacity=a * 0.95).move_to(C + v(0, edge - 4.5))
        g.add(low)
        g.add(Rectangle(width=11.0, height=3.0, stroke_width=0, fill_color="#FF8A3D", fill_opacity=a * 0.8).move_to(C + v(0, edge - 1.4)))
        g.add(Line(C + v(-5.5, edge), C + v(5.5, edge), color=W_, stroke_width=7, stroke_opacity=a))
        g.add(sun(C + v(2.4, edge + 3.0), 0.55, a, 0.8))              # noon: small white sun high up
        g.add(sun(C + v(-2.2, edge - 2.0), 0.85, a, 1.0))             # sunset: big low sun
        g.add(Rectangle(width=11.0, height=0.9, stroke_width=0, fill_color="#3A1B14", fill_opacity=a).move_to(C + v(0, edge - 4.0 if edge - 4.0 < -3.4 else -3.4)))
        return g
    keys = [(0.0, 1.0, 0.0, 0.8), (ctx.duration, 1.18, 0.0, 0.9)]
    sh.world(world, keys, z=5, t_in=-0.3)
    b = sh.beats[0]
    callout(ctx, vox.L(ctx, "NOON: blue", "दोपहर: नीला"), at(ctx, C, keys, v(2.4, 3.8)), v(-1.2, 1.2), 0.3, None, col="#8CC8FF", size=30)
    callout(ctx, vox.L(ctx, "SUNSET: red", "शाम: लाल"), at(ctx, C, keys, v(-2.2, -3.0)), v(1.5, -1.0), 0.6, None, col="#FFB27A", size=30)
    b.tape(vox.L(ctx, "SAME SUN?", "वही सूरज?"), v(0, -3.5), RED, 5.0, 36, -2.0, t=0.6)
