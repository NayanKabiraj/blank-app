"""Shot 2 (scene 4, a one-scene punch): grammar = EARTH-LIMB DIAGRAM. A side view of Earth and its thin blue air shell: the line of sight overhead crosses a little air, the line to a planet near the horizon crosses
a lot; the camera slides down the limb from the overhead line to the horizon line and the wiggle in the horizon ray grows (not to scale)."""
from __future__ import annotations

from generated_animations.scenes.stars_twinkle_vox.art import AIR, W_, at, backdrop_now, ray, wobble
from generated_animations.shared.packkit import *


def animate(ctx):
    sh = Shot(ctx, 1)
    backdrop_now(ctx, "#0B1030", "#3A4F8F", stars=True, seed=52)
    C = sh.C
    obs = v(0.0, -1.2)

    def world(tm, a):
        g = VGroup(Circle(radius=9.0, stroke_color=INK, stroke_width=5, stroke_opacity=a, fill_color="#3E8E4E", fill_opacity=a).move_to(C + v(0, -10.2)),
                   Circle(radius=9.0 + 1.6, stroke_width=0, fill_color=AIR, fill_opacity=a * 0.35).move_to(C + v(0, -10.2)))
        g.add(Circle(radius=0.16, stroke_width=0, fill_color=RED, fill_opacity=a).move_to(C + obs))
        up = ease((tm - 0.3) / 0.7)
        hz = ease((tm - 1.6) / 0.7)
        g.add(ray(C + v(0.0, 6.2), C + obs, tm, 2, a * up, 0.25, YEL, y_air=(-1.2, 0.5), C0=C))       # overhead: short path through the air, small wobble
        g.add(ray(C + v(-8.0, 0.9), C + obs, tm, 3, a * hz, 0.8, "#F0A36B", y_air=(-1.2, 0.9), C0=C))   # near the horizon: long path through the air, big wobble
        g.add(Circle(radius=0.4, stroke_color=INK, stroke_width=4, stroke_opacity=a * hz, fill_color="#F0A36B", fill_opacity=a * hz).move_to(C + v(-4.2, 0.55)))
        return g
    keys = [(0.0, 1.0, 0.0, 2.2), (1.4, 1.0, 0.0, 2.2), (2.6, 1.15, -1.0, 1.0)]
    sh.world(world, keys, z=5, t_in=-0.3)
    b = sh.beats[0]
    callout(ctx, vox.L(ctx, "overhead: a little air", "सिर के ऊपर: थोड़ी हवा"), at(ctx, C, keys, v(0.0, 1.2)), v(1.6, 1.8), 0.6, None, col=YEL, size=24)
    callout(ctx, vox.L(ctx, "near the horizon: lots of air", "क्षितिज के पास: बहुत हवा"), at(ctx, C, keys, v(-4.2, 0.55)), v(1.2, 2.3), 1.9, None, col=ORANGE, size=24)
    b.tape(vox.L(ctx, "MORE AIR, MORE FLICKER", "ज़्यादा हवा, ज़्यादा झिलमिल"), v(0, -3.0), RED, 6.0, 34, -2.0, t=2.2)
