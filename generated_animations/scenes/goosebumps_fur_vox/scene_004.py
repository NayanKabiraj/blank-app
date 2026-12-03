"""Shot 4 (scene 7, a one-scene close): grammar = CHALKBOARD VOTE. An arm with bumps that pop in sequence under three chalk bubbles (cold / fear / music) and an iris in."""
from __future__ import annotations

from generated_animations.scenes.goosebumps_fur_vox.art import W_, at, backdrop_now, bumps
from generated_animations.shared.packkit import *


def animate(ctx):
    sh = Shot(ctx, 1)
    backdrop_now(ctx, "#1F3A2E", "#2E5A45", stars=False, seed=114)
    C = sh.C
    transition(ctx, 0.0, "iris", col="#10201A", dur=0.8)

    def world(tm, a):
        return VGroup(bumps(C + v(0, 1.0), 5.6, 3.4, tm, a, amp=1.0, nx=6, ny=4))
    keys = [(0.0, 1.0, 0.0, 1.0), (ctx.duration, 1.12, 0.0, 1.0)]
    sh.world(world, keys, z=5, t_in=-0.3)
    b = sh.beats[0]
    for x, col, en, hi in ((-3.0, "#C9E4FF", "Cold?", "ठंड?"), (0.0, "#F2F2FF", "Fear?", "डर?"), (3.0, "#FFF0B0", "A song?", "कोई गाना?")):
        b.put(RoundedRectangle(corner_radius=0.3, width=2.7, height=1.3, stroke_color=INK, stroke_width=4, fill_color=col, fill_opacity=0.95).move_to(C + v(x, 4.0)), 0.5, z=6)
        b.text(vox.L(ctx, en, hi), 26, v(x, 4.0), INK, 2.5, t=0.7)
    b.tape(vox.L(ctx, "WHAT TRIGGERED IT?", "क्या वजह थी?"), v(0, -3.2), BLUE, 5.2, 36, 2.0, t=1.2)
