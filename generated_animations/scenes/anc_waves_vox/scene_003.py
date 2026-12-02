"""Shot 3 (scenes 3-5, ONE take): grammar = THE SCOPE WITH THREE TRACES. Row 1 is the blue noise a microphone hears, row 2 the orange mirror image the chip plays, row 3 the green sum that flattens to a dead
line while a dB counter drops. Then the noise changes from a steady hum to a sudden bang: row 3 stays flat for the hum but a spike leaks through for the bang. The camera drifts down the rows."""
from __future__ import annotations

from generated_animations.scenes.anc_waves_vox.art import ANTI, NOISE, SUM, W_, at, backdrop_now, bang, hum, mess, mic, scope, wave
from generated_animations.shared.packkit import *


def animate(ctx):
    sh = Shot(ctx, 3)
    backdrop_now(ctx, "#0F1B2B", "#1C3550", stars=False, seed=73)
    C = sh.C
    t2, t3, t4 = sh.t(1, 0.0), sh.t(2, 0.0), sh.t(2, 0.0)
    t_anti = sh.t(1, 0.0)
    t_swap = sh.t(2, 0.0) + 1.4
    Y1, Y2, Y3 = 3.0, 0.4, -2.2
    transition(ctx, 0.0, "wipe", col="#0F1B2B", dur=0.6)

    def src(x, tm):
        m = ease((tm - t_swap) / 0.4)
        return (1 - m) * mess(x, tm) + m * bang(x, tm) if tm > t_swap - 0.2 else mess(x, tm)

    def humsrc(x, tm):
        m = ease((tm - t_swap) / 0.4)
        return (1 - m) * mess(x, tm) + m * hum(x, tm)

    def world(tm, a):
        s_anti = ease((tm - t_anti) / 0.5)
        s_sum = ease((tm - t_anti - 0.5) / 0.5)
        flat = ease((tm - t_anti - 0.8) / 1.2)               # the sum collapses to a flat line
        m = ease((tm - t_swap) / 0.4)
        top = lambda x, t: (1 - m) * mess(x, t) + m * bang(x, t)
        anti = lambda x, t: -top(x, t)
        res = lambda x, t: (1 - flat) * (top(x, t) + anti(x, t) * 0.0) + flat * (0.05 * (1 - m) * hum(x, t) + m * 0.55 * bang(x, t + 0.12))
        g = VGroup(scope(C + v(0, 0.2), 8.4, 7.4, a))
        g.add(wave(C, -3.8, 3.8, Y1, top, tm, 0.75, a, NOISE, 6))
        g.add(wave(C, -3.8, 3.8, Y2, anti, tm, 0.75, a * s_anti, ANTI, 6))
        g.add(wave(C, -3.8, 3.8, Y3, res, tm, 0.75, a * s_sum, SUM, 7))
        g.add(mic(C + v(-4.9, Y1), 0.6, a))
        return g
    keys = [(0.0, 1.0, 0.0, 0.3), (t_anti, 1.1, 0.0, 1.2), (t_anti + 2.2, 1.1, 0.0, -0.8), (t_swap, 1.05, 0.0, 0.2), (ctx.duration, 1.2, 0.0, -0.4)]
    sh.world(world, keys, z=5, t_in=-0.3)
    b0, b1, b2 = sh.beats
    callout(ctx, vox.L(ctx, "mic hears the noise", "माइक शोर सुनता है"), at(ctx, C, keys, v(-3.3, Y1 + 0.3)), v(0.9, 1.1), 0.4, t_anti, col=NOISE, size=24)
    callout(ctx, vox.L(ctx, "the exact opposite", "ठीक उलटी तरंग"), at(ctx, C, keys, v(2.2, Y2 + 0.3)), v(0.0, 1.3), t_anti + 0.5, t3, col=ANTI, size=26)
    callout(ctx, vox.L(ctx, "noise + opposite = 0", "शोर + उलटा = 0"), at(ctx, C, keys, v(0.0, Y3)), v(0.0, -1.2), t_anti + 1.8, t3, col=SUM, size=26)
    counter(ctx, C + v(0, 4.6), 70, 15, t_anti + 0.6, dur=1.6, fmt="{:.0f} dB", size=54, col="#FFE45C", t_out=t3)
    callout(ctx, vox.L(ctx, "steady hum: cancelled", "घरघराहट: कट गई"), at(ctx, C, keys, v(-2.0, Y3)), v(0.0, -1.2), t3 + 0.2, t_swap, col=SUM, size=24)
    callout(ctx, vox.L(ctx, "sudden bang: leaks", "धमाका: निकल गया"), at(ctx, C, keys, v(1.0, Y3 + 0.5)), v(0.0, -1.4), t_swap + 0.9, None, col=RED, size=26)
    b0.text(vox.L(ctx, "LISTEN", "सुनिए"), 46, v(0, -4.3), W_, 6.0, t=0.5)
