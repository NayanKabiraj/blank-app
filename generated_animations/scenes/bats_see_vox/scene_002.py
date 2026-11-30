"""Shot 2 (scene 3, the ANSWER, a one-scene punch): grammar = SPLIT BY A WIPE. The left half is dark with click rings, the right half is bright with an open eye; a wipe flips the shot and the
camera pushes in on the bat's open eye: it clicks because it is dark, not because it is blind."""
from __future__ import annotations

from generated_animations.scenes.bats_see_vox.art import W_, at, bat, eye, rings, backdrop_now
from generated_animations.shared.packkit import *


def animate(ctx):
    sh = Shot(ctx, 1)
    backdrop_now(ctx, "#0E0A1C", "#3A2F66", stars=False, seed=32)
    C = sh.C
    t_light = 1.6
    transition(ctx, 0.0, "blinds", col="#0E0A1C", dur=0.6)

    def world(tm, a):
        lit = ease((tm - t_light) / 0.5)
        g = VGroup(Rectangle(width=14, height=24, stroke_width=0, fill_color="#FFF6D6", fill_opacity=a * lit * 0.8).move_to(C))
        g.add(bat(C + v(0, 1.8), 1.1, a, tm, flap=False, eye_open=1.0))
        g.add(rings(C + v(0.2, 2.6), tm, 0.3, a * max(0.0, 1 - lit * 2), rmax=3.8, period=1.2))
        g.add(eye(C + v(0, 4.3), 1.9, a * lit, 1.0))
        return g
    keys = [(0.0, 1.0, 0.0, 1.8), (t_light, 1.0, 0.0, 1.8), (ctx.duration, 1.45, 0.0, 2.4)]
    sh.world(world, keys, z=5, t_in=-0.3)
    b = sh.beats[0]
    callout(ctx, vox.L(ctx, "dark: clicks", "अँधेरा: क्लिक"), at(ctx, C, keys, v(0.2, 2.6)), v(-1.7, 1.8), 0.7, t_light, col=YEL, size=26)
    callout(ctx, vox.L(ctx, "light: eyes work", "रोशनी: आँखें काम करती हैं"), at(ctx, C, keys, v(0, 4.3)), v(1.2, 1.5), t_light + 0.6, None, col=GREEN, size=26)
    b.tape(vox.L(ctx, "DARK ≠ BLIND", "अँधेरा ≠ अंधापन"), v(0, -3.4), RED, 5.2, 38, 2.0, t=2.1)
