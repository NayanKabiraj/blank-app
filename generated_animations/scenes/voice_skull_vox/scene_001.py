"""Shot 1 (scene 1, a one-scene punch, curiosity arm): grammar = TWO VOICES FACE TO FACE. From frame 0 a head speaks (warm rings leave its mouth) and a phone on the right plays it back (thin cold rings);
the camera pushes in on the gap between them while two callouts name each voice."""
from __future__ import annotations

from generated_animations.scenes.voice_skull_vox.art import AIRC, BONE, W_, at, backdrop_now, head, phone_shape, rings
from generated_animations.shared.packkit import *


def animate(ctx):
    sh = Shot(ctx, 1)
    backdrop_now(ctx, "#2B1B3F", "#6B3A6B", stars=False, seed=81)
    C = sh.C
    H = C + v(-1.9, 1.7)
    Pp = C + v(2.8, 1.5)

    def world(tm, a):
        g = VGroup(head(H, 0.95, a, glow=0.35 + 0.35 * math.sin(6 * tm)))
        g.add(rings(H + v(1.15, -1.0), tm, a, BONE, n=3, speed=1.0, rmax=2.4))
        g.add(phone_shape(Pp, a, 0.0, tm))
        g.add(rings(Pp + v(-1.0, 0.0), tm + 0.3, a * 0.8, AIRC, n=2, speed=0.8, rmax=1.4))
        return g
    keys = [(0.0, 1.0, 0.0, 1.2), (ctx.duration, 1.1, 0.3, 1.3)]
    sh.world(world, keys, z=5, t_in=-0.3)
    b = sh.beats[0]
    callout(ctx, vox.L(ctx, "what you hear", "जो आप सुनते हैं"), at(ctx, C, keys, v(-1.9, 3.6)), v(0.3, 1.1), 0.3, None, col=BONE, size=28)
    callout(ctx, vox.L(ctx, "the recording", "रिकॉर्डिंग"), at(ctx, C, keys, v(2.8, 3.3)), v(0.0, 1.2), 0.7, None, col=AIRC, size=28)
    b.tape(vox.L(ctx, "SAME VOICE?", "वही आवाज़?"), v(0, -3.3), RED, 5.0, 36, -2.0, t=0.6)
