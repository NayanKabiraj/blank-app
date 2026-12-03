"""Shot 2 (scene 4, a one-scene punch): grammar = THE FUR COAT. A furry animal; the fur lines stand up, warm-air dots appear in the fur and the whole animal puffs bigger (warmer AND scarier). Camera pulls back."""
from __future__ import annotations

from generated_animations.scenes.goosebumps_fur_vox.art import W_, at, backdrop_now, furry
from generated_animations.shared.packkit import *


def animate(ctx):
    sh = Shot(ctx, 1)
    backdrop_now(ctx, "#1B2A44", "#3A5A7A", stars=False, seed=112)
    C = sh.C
    transition(ctx, 0.0, "iris", col="#10182B", dur=0.7)

    def world(tm, a):
        stand = ease((tm - 0.5) / 1.0)
        return VGroup(furry(C + v(-0.6, 1.6), 1.0 + 0.25 * stand, stand, a))
    keys = [(0.0, 1.25, 0.0, 1.4), (ctx.duration, 1.0, 0.0, 1.2)]
    sh.world(world, keys, z=5, t_in=-0.3)
    b = sh.beats[0]
    callout(ctx, vox.L(ctx, "fur stands up", "रोएँ खड़े"), at(ctx, C, keys, v(-0.6, 3.6)), v(-1.2, 1.2), 0.9, None, col="#FFD6A8", size=28)
    callout(ctx, vox.L(ctx, "traps warm air", "गरम हवा रुकती है"), at(ctx, C, keys, v(-1.0, 1.0)), v(-1.2, -1.8), 1.5, None, col="#FFB27A", size=26)
    callout(ctx, vox.L(ctx, "looks bigger", "बड़ा दिखता है"), at(ctx, C, keys, v(2.0, 2.6)), v(1.0, 1.3), 2.0, None, col="#8CC8FF", size=26)
    b.text(vox.L(ctx, "A FUR COAT THAT SHOUTS", "रोएँ का कोट"), 38, v(0, -3.4), "#FFD6A8", 6.4, t=0.7)
