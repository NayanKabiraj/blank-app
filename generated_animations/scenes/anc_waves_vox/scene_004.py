"""Shot 4 (scenes 6-7): grammar = WHAT LEAKS, THEN THE VOTE. Scene 6: a headphone with a flat green hum line ending in a tick and a wavy voice line that slips past the ear cup. Scene 7: two chat bubbles, the hum and
the voices, and a spinning-sound ring; the camera pulls back."""
from __future__ import annotations

from generated_animations.scenes.anc_waves_vox.art import NOISE, SUM, W_, at, backdrop_now, headphone, mess, wave
from generated_animations.shared.packkit import *


def animate(ctx):
    sh = Shot(ctx, 2)
    backdrop_now(ctx, "#2B1B3F", "#4A2E6B", stars=False, seed=74)
    C = sh.C
    t2 = sh.t(1, 0.0)
    transition(ctx, 0.0, "wipe", col="#1B1030", dur=0.6)

    def voice(x, tm):
        return 0.8 * math.sin(7 * x - 9 * tm) * math.sin(1.7 * x + 0.8)

    def world(tm, a):
        lk = ease((tm - 0.8) / 0.6)
        g = VGroup(headphone(C + v(0, 1.6), 1.2, a))
        g.add(wave(C, -4.6, -1.6, 2.6, hum, tm, 0.4, a, SUM, 6))
        g.add(Line(C + v(-1.4, 2.6), C + v(4.6, 2.6), color=SUM, stroke_width=6, stroke_opacity=a * 0.0))
        g.add(wave(C, -4.6, 4.6, -0.2, voice, tm, 0.9, a * (0.4 + 0.6 * lk), RED, 6))
        tick = ease((tm - 0.4) / 0.3)
        g.add(Line(C + v(-0.4, 3.8), C + v(-0.1, 3.5), color=GREEN, stroke_width=12 * tick, stroke_opacity=a * tick), Line(C + v(-0.1, 3.5), C + v(0.5, 4.2), color=GREEN, stroke_width=12 * tick, stroke_opacity=a * tick))
        return g
    from generated_animations.scenes.anc_waves_vox.art import hum
    keys = [(0.0, 1.0, 0.0, 0.8), (t2, 1.0, 0.0, 0.8), (ctx.duration, 0.95, 0.0, 0.4)]
    sh.world(world, keys, z=5, t_in=-0.3)
    b0, b1 = sh.beats
    callout(ctx, vox.L(ctx, "steady hum: gone", "घरघराहट: ग़ायब"), at(ctx, C, keys, v(-2.2, 2.6)), v(0.6, 1.2), 0.5, t2, col=SUM, size=24)
    callout(ctx, vox.L(ctx, "voices leak through", "बातचीत निकल आती है"), at(ctx, C, keys, v(2.0, -0.2)), v(0.0, -1.5), 1.1, t2, col=RED, size=26)
    for x, col, en, hi in ((-2.1, "#C9E4FF", "The hum fades first", "घरघराहट पहले"), (2.1, "#FFD6A8", "The voices fade first", "बातचीत पहले")):
        b1.put(RoundedRectangle(corner_radius=0.3, width=3.9, height=1.5, stroke_color=INK, stroke_width=4, fill_color=col, fill_opacity=0.95).move_to(C + v(x, 4.0)), t2 + 0.4, z=6)
        b1.text(vox.L(ctx, en, hi), 24, v(x, 4.0), INK, 3.5, t=t2 + 0.6)
    b1.tape(vox.L(ctx, "WHICH FADES FIRST?", "पहले क्या ग़ायब?"), v(0, -3.2), BLUE, 5.2, 34, 2.0, t=t2 + 0.9)
