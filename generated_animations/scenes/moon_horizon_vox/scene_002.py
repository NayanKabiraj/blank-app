"""Shot 2 (scenes 2-4, ONE take): grammar = FOLLOW-CAM. The camera climbs with the Moon from the hills to high in the sky. A coin ring is held up at the low Moon, then at the
high Moon, and fits both; then the camera pulls back and two photo cards show the same width. Labels: callouts and a width ruler (no tape)."""
from __future__ import annotations

from generated_animations.scenes.moon_horizon_vox.art import GOLD, MOON, ORANGE_MOON, at, coin, moon, skyline, W_, backdrop_now
from generated_animations.shared.packkit import *
from manim import ManimColor, interpolate_color


def animate(ctx):
    sh = Shot(ctx, 3)
    backdrop_now(ctx, "#070B1C", "#26305F", stars=True, seed=22)
    C = sh.C
    r = 1.0
    t_coin1, t_coin2, t_photo = sh.t(1, 0.12), sh.t(1, 0.62), sh.t(2, 0.0)
    t_end = ctx.duration

    def mloc(tm):
        f = ease((tm - 0.5) / max(0.5, (t_coin2 + 0.4) - 0.5))
        return v(-1.4 + 2.6 * f, -2.0 + 7.4 * f), f

    def mpos(tm):
        return C + mloc(tm)[0], mloc(tm)[1]

    def world(tm, a):
        p, f = mpos(tm)
        photos = ease((tm - t_photo) / 0.5)
        g = VGroup(skyline(C, -3.2, a * (1 - photos)))
        col = interpolate_color(ManimColor(ORANGE_MOON), ManimColor(MOON), min(1.0, f * 1.3))
        g.add(moon(p, r, a * (1 - photos), col))
        for t0, t1 in ((t_coin1, t_coin1 + 1.9), (t_coin2, t_coin2 + 2.0)):
            u = (tm - t0) / (t1 - t0)
            if 0 < u < 1:
                g.add(coin(p, r * 1.07, a * ease(u / 0.2) * (1 - ease((u - 0.8) / 0.2)) * (1 - photos)))
        if photos > 0:
            for k, (dx, label_col) in enumerate(((-2.35, ORANGE_MOON), (2.35, MOON))):
                card = RoundedRectangle(corner_radius=0.15, width=3.6, height=3.9, stroke_color=W_, stroke_width=8, stroke_opacity=a * photos, fill_color="#10163A", fill_opacity=a * photos).move_to(C + v(dx, 1.3))
                g.add(card, moon(C + v(dx, 1.5), r, a * photos, label_col, craters=False))
                g.add(Line(C + v(dx - r, 0.1), C + v(dx + r, 0.1), color=W_, stroke_width=6, stroke_opacity=a * photos))
                for xx in (dx - r, dx + r):
                    g.add(Line(C + v(xx, -0.05), C + v(xx, 0.25), color=W_, stroke_width=6, stroke_opacity=a * photos))
        return g
    # follow-cam: the camera tracks the Moon (sampled from the same path), then pulls back for the photos
    keys = []
    k = 0.0
    while k < t_photo - 0.25:
        ml = mloc(k)[0]
        keys.append((k, 1.35, ml[0] * 0.8, ml[1] - 0.6))
        k += 0.25
    keys += [(t_photo, 1.0, 0.0, 0.8), (t_photo + 0.6, 1.0, 0.0, 0.8), (t_end, 1.0, 0.0, 0.8)]
    sh.world(world, keys, z=5, t_in=-0.3)
    moon_at = at(ctx, C, keys, lambda: mloc(ctx.elapsed())[0])
    callout(ctx, vox.L(ctx, "coin at arm's length", "हाथ भर दूर सिक्का"), moon_at, v(0.0, -2.1), t_coin1 + 0.35, t_coin1 + 1.7, col=GOLD, size=26)
    callout(ctx, vox.L(ctx, "same coin fits", "वही सिक्का फ़िट"), moon_at, v(0.0, -2.1), t_coin2 + 0.35, t_coin2 + 1.8, col=GOLD, size=26)
    callout(ctx, vox.L(ctx, "same width", "बराबर चौड़ाई"), at(ctx, C, keys, v(0.0, 0.1)), v(0.0, -1.5), t_photo + 0.9, None, col=GREEN, size=26)
    sh.beats[0].text(vox.L(ctx, "TEST IT", "जाँचिए"), 56, v(0, -4.3), W_, 6.0, t=0.3)
