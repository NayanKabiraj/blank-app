"""Shot 1 (scene 1, a one-scene punch): grammar = THE WAVE GOES IN, THE LINE COMES OUT. A big headphone in the middle; a messy blue noise wave runs in from the left and a dead-flat green line leaves on the right
(the visible change from frame 0); the camera pushes in on the ear cup while the noise ripples keep moving."""
from __future__ import annotations

from generated_animations.scenes.anc_waves_vox.art import NOISE, SUM, W_, at, backdrop_now, headphone, mess, wave
from generated_animations.shared.packkit import *


def animate(ctx):
    sh = Shot(ctx, 1)
    backdrop_now(ctx, "#18253F", "#2E4A6B", stars=False, seed=71)
    C = sh.C

    def world(tm, a):
        g = VGroup(headphone(C + v(0, 1.4), 1.3, a))
        g.add(wave(C, -4.6, -1.5, 1.2, mess, tm, 0.9, a, NOISE, 7))
        g.add(Line(C + v(1.5, 1.2), C + v(4.6, 1.2), color=SUM, stroke_width=7, stroke_opacity=a))
        return g
    keys = [(0.0, 1.0, 0.0, 0.8), (ctx.duration, 1.22, 0.4, 1.0)]
    sh.world(world, keys, z=5, t_in=-0.3)
    b = sh.beats[0]
    callout(ctx, vox.L(ctx, "NOISE IN", "शोर अंदर"), at(ctx, C, keys, v(-3.0, 2.4)), v(0.0, 1.4), 0.4, None, col=NOISE, size=30)
    callout(ctx, vox.L(ctx, "SILENCE OUT", "सन्नाटा बाहर"), at(ctx, C, keys, v(3.0, 1.2)), v(0.2, -1.5), 0.9, None, col=SUM, size=30)
    b.tape(vox.L(ctx, "SILENCE BY ADDING SOUND?", "आवाज़ जोड़कर सन्नाटा?"), v(0, -3.3), RED, 6.0, 30, -2.0, t=0.6)
