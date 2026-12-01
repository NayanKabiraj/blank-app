"""Shot 2 (scene 3, a one-scene punch): grammar = THE SUGAR TEST. A big top-view tongue with the old zones; sugar grains drop on the BITTER (back) zone and a SWEET burst fires right there; a green tick
stamps next to it. The camera drops from the tip down to the back."""
from __future__ import annotations

from generated_animations.scenes.tongue_map_vox.art import W_, ZONES, at, backdrop_now, grains, tongue
from generated_animations.shared.packkit import *


def animate(ctx):
    sh = Shot(ctx, 1)
    backdrop_now(ctx, "#2B1B3F", "#6B3A6B", stars=False, seed=62)
    C = sh.C
    back = v(0.0, 0.5)                                    # the bitter (back) zone of the old map, in world coordinates relative to C
    t_drop = 0.9
    transition(ctx, 0.0, "blinds", col="#1B1030", dur=0.6)

    def world(tm, a):
        burst = ease((tm - (t_drop + 0.9)) / 0.5)
        g = VGroup(tongue(C + v(0, 2.2), 1.2, a))
        g.add(grains(C + back + v(0, 0.2), tm, t_drop, a))
        g.add(Circle(radius=0.3 + 0.9 * burst, stroke_color="#FFD166", stroke_width=9, stroke_opacity=a * (1 - burst) * (1 if tm > t_drop + 0.9 else 0), fill_opacity=0).move_to(C + back))
        tick = ease((tm - (t_drop + 1.5)) / 0.3)
        g.add(Line(C + v(1.8, 0.7), C + v(2.15, 0.35), color=GREEN, stroke_width=16 * tick, stroke_opacity=a * tick), Line(C + v(2.15, 0.35), C + v(2.9, 1.3), color=GREEN, stroke_width=16 * tick, stroke_opacity=a * tick))
        return g
    keys = [(0.0, 1.0, 0.0, 3.2), (t_drop, 1.25, 0.0, 1.0), (ctx.duration, 1.3, 0.0, 0.8)]
    sh.world(world, keys, z=5, t_in=-0.3)
    b = sh.beats[0]
    callout(ctx, vox.L(ctx, "sugar on the BITTER zone", "कड़वे हिस्से पर चीनी"), at(ctx, C, keys, back + v(0, 0.2)), v(-1.8, 1.7), 0.5, None, col="#7B5CE0", size=26)
    callout(ctx, vox.L(ctx, "still sweet!", "फिर भी मीठा!"), at(ctx, C, keys, v(2.0, 0.9)), v(0.2, 1.7), t_drop + 1.7, None, col=GREEN, size=30)
    b.text(vox.L(ctx, "SWEET EVERYWHERE?", "हर जगह मीठा?"), 46, v(0, -3.6), W_, 8.0, t=0.4)
