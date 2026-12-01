"""Shot 4 (scene 7, a one-scene close): grammar = CHALKBOARD VOTE. Two chalk speech bubbles ('I learned the tongue map' / 'Bust the next one!') and an iris in; a spoon drops sugar again in the middle."""
from __future__ import annotations

from generated_animations.scenes.tongue_map_vox.art import W_, at, backdrop_now, grains
from generated_animations.shared.packkit import *


def animate(ctx):
    sh = Shot(ctx, 1)
    backdrop_now(ctx, "#1F3A2E", "#2E5A45", stars=False, seed=64)
    C = sh.C
    transition(ctx, 0.0, "iris", col="#10201A", dur=0.8)

    def world(tm, a):
        g = VGroup(Circle(radius=0.9, stroke_color=INK, stroke_width=6, stroke_opacity=a, fill_color="#EEE6D5", fill_opacity=a).move_to(C + v(0, 0.6)))
        g.add(Line(C + v(0.4, 0.6), C + v(3.0, 2.8), color="#6B4A2B", stroke_width=14, stroke_opacity=a))
        g.add(grains(C + v(0, 0.9), tm + 0.5 * math.sin(tm), 0.2, a * 0.9, n=6, spread=0.5, fall=1.4))
        return g
    keys = [(0.0, 1.0, 0.0, 1.0), (ctx.duration, 1.15, 0.0, 1.2)]
    sh.world(world, keys, z=5, t_in=-0.3)
    b = sh.beats[0]
    for x, col, en, hi in ((-2.1, "#FFD0D0", "I learned the map", "मैंने नक़्शा पढ़ा था"), (2.1, "#D4F5D9", "Bust the next one!", "अगला मिथक तोड़िए!")):
        b.put(RoundedRectangle(corner_radius=0.3, width=3.9, height=1.5, stroke_color=INK, stroke_width=4, fill_color=col, fill_opacity=0.95).move_to(C + v(x, 4.0)), 0.5, z=6)
        b.text(vox.L(ctx, en, hi), 26, v(x, 4.0), INK, 3.5, t=0.7)
    b.tape(vox.L(ctx, "WHICH MYTH NEXT?", "अगला कौन सा मिथक?"), v(0, -3.2), BLUE, 5.2, 36, 2.0, t=1.2)
