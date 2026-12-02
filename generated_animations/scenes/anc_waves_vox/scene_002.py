"""Shot 2 (scene 2, a one-scene intro): grammar = THREE CARDS ON A SCOPE. Three numbered cards slide up one by one over a dark scope screen (the plan); a small dB-style counter ticks down behind them."""
from __future__ import annotations

from generated_animations.scenes.anc_waves_vox.art import NOISE, W_, at, backdrop_now, mess, scope, wave
from generated_animations.shared.packkit import *


def animate(ctx):
    sh = Shot(ctx, 1)
    backdrop_now(ctx, "#0F1B2B", "#1C3550", stars=False, seed=72)
    C = sh.C
    transition(ctx, 0.0, "blinds", col="#0F1B2B", dur=0.6)

    def world(tm, a):
        g = VGroup(scope(C + v(0, 0.8), 8.4, 4.4, a))
        g.add(wave(C, -4.0, 4.0, 0.8, mess, tm, 0.7, a * 0.8, NOISE, 6))
        return g
    keys = [(0.0, 1.0, 0.0, 0.8), (ctx.duration, 1.1, 0.0, 0.8)]
    sh.world(world, keys, z=5, t_in=-0.3)
    b = sh.beats[0]
    labels = (("1", "THE TRICK", "तरकीब"), ("2", "THE MICS", "माइक्रोफ़ोन"), ("3", "WHY BASS FIRST", "बास पहले क्यों"))
    cols = (BLUE, ORANGE, GREEN)
    for i, (n, en, hi) in enumerate(labels):
        y = 3.9 - 1.5 * i
        node = RoundedRectangle(corner_radius=0.22, width=6.2, height=1.1, stroke_color=INK, stroke_width=4, fill_color=cols[i], fill_opacity=1).move_to(C + v(0, y))
        b.put(node, 0.5 + 0.7 * i, z=7)
        b.text(vox.L(ctx, f"{n}  {en}", f"{n}  {hi}"), 26, v(0, y), W_, 5.8, t=0.55 + 0.7 * i, z=8)
    counter(ctx, C + v(0, -2.1), 70, 20, 0.4, dur=ctx.duration - 0.8, fmt="{:.0f} dB", size=64, col="#FFE45C", t_out=None)
