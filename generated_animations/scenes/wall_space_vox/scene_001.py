"""Shot 1 (scene 1, a one-scene punch): grammar = THE VIEW FROM ORBIT. Frame 0: the ISS glides across a star-field above Earth's curved horizon (the visible change), a dotted line draws itself over the land
below - the supposedly visible Great Wall - and a question mark pulses; the camera drifts forward."""
from __future__ import annotations

from generated_animations.scenes.wall_space_vox.art import W_, at, backdrop_now, earth, iss
from generated_animations.shared.packkit import *


def animate(ctx):
    sh = Shot(ctx, 1)
    backdrop_now(ctx, "#05081A", "#0F1B3F", stars=True, seed=121)
    C = sh.C

    def world(tm, a):
        g = VGroup(earth(C + v(0, -0.6), a, tm))
        x = -4.6 + 9.2 * ((tm * 0.18) % 1.0)
        g.add(iss(C + v(x, 3.4), a, 1.0))
        k = ease((tm - 0.4) / 1.8)
        pts = [C + v(-4.0 + 8.0 * i / 16, -2.4 + 0.5 * math.sin(i * 0.9)) for i in range(17)]
        n = int(16 * k)
        for p, q in zip(pts[:n], pts[1:n + 1]):
            g.add(Line(p, q, color="#FFE45C", stroke_width=5, stroke_opacity=a))
        return g
    keys = [(0.0, 1.0, 0.0, 0.8), (ctx.duration, 1.15, 0.0, 0.2)]
    sh.world(world, keys, z=5, t_in=-0.3)
    b = sh.beats[0]
    callout(ctx, vox.L(ctx, "the Great Wall?", "चीन की दीवार?"), at(ctx, C, keys, v(0.0, -2.2)), v(0.0, -1.6), 1.2, None, col="#FFE45C", size=30)
    callout(ctx, vox.L(ctx, "ISS, low orbit", "आईएसएस, निचली कक्षा"), at(ctx, C, keys, v(0.0, 3.4)), v(-1.5, 1.2), 0.5, None, col="#8CC8FF", size=24)
    b.tape(vox.L(ctx, "VISIBLE FROM SPACE?", "अंतरिक्ष से दिखती है?"), v(0, -3.4), RED, 6.0, 32, -2.0, t=0.7)
