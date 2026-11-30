"""Shot 1 (scenes 1-2, curiosity test arm): grammar = PAN ALONG A STRIP. The shot opens on a huge closed eye that snaps open in the first second (the visible change), the camera pulls back and
pans right along the night to a bat that sends click rings, which bounce off a moth and return. One continuous world, no cut."""
from __future__ import annotations

from generated_animations.scenes.bats_see_vox.art import MOTH, W_, at, bat, eye, moth, rings, backdrop_now
from generated_animations.shared.packkit import *


def animate(ctx):
    sh = Shot(ctx, 2)
    backdrop_now(ctx, "#070B1C", "#2B1F4D", stars=True, seed=31)
    C = sh.C
    t_pan, t_clicks = sh.t(0, 0.62), sh.t(1, 0.18)
    X0 = 9.0                                              # the echo scene sits to the right of the eye
    batp, mothp = v(X0 - 1.8, 1.6), v(X0 + 2.4, 2.0)

    def world(tm, a):
        op = ease((tm - 0.25) / 0.55)                     # the eye snaps open
        g = VGroup(eye(C + v(0, 2.2), 5.4, a * (1 - ease((tm - t_pan) / 0.6)), op, "#5A3A1E", (0, 0)))
        vis = a * ease((tm - (t_pan - 0.3)) / 0.5)            # the same objects every frame (opacity does the appearing)
        bob = 0.18 * math.sin(tm * 3)
        g.add(bat(C + batp + v(0, bob), 1.1, vis, tm))
        g.add(moth(C + mothp + v(0, 0.12 * math.sin(tm * 4)), 0.9, vis, tm))
        u = (tm - t_clicks) % 1.6 if tm > t_clicks else 0.0       # click goes out, echo comes back
        on = 1.0 if tm > t_clicks else 0.0
        out = min(1.0, u / 0.8)
        back = max(0.0, (u - 0.8) / 0.8)
        g.add(Circle(radius=0.3 + 4.2 * out, stroke_color=YEL, stroke_width=6, stroke_opacity=vis * (1 - out) * 0.9 * on, fill_opacity=0).move_to(C + batp + v(0.5, 0.6)))
        g.add(Circle(radius=0.2 + 2.2 * back, stroke_color=PINK, stroke_width=6, stroke_opacity=vis * (1 - back) * 0.9 * on * (1.0 if u > 0.8 else 0.0), fill_opacity=0).move_to(C + mothp))
        return g
    keys = [(0.0, 1.5, 0.0, 2.2), (0.8, 1.5, 0.0, 2.2), (t_pan, 0.95, 0.0, 2.0), (t_pan + 1.5, 1.0, X0 * 0.5, 1.9), (t_clicks + 0.5, 1.0, X0 + 0.5, 1.9), (ctx.duration, 1.05, X0 + 0.5, 1.9)]
    sh.world(world, keys, z=5, t_in=-0.3)
    b0, b1 = sh.beats
    b0.text(vox.L(ctx, "BLIND AS A BAT?", "अंधा चमगादड़?"), 52, v(0, -3.5), W_, 8.0, t=0.5)
    b0.put(Line(C + v(-3.6, -3.5), C + v(3.6, -3.5), color=RED, stroke_width=10), 1.3, z=8, pop=0)
    callout(ctx, vox.L(ctx, "click", "क्लिक"), at(ctx, C, keys, batp + v(0.5, 0.6)), v(-1.2, 1.9), t_clicks + 0.2, None, col=YEL, size=26)
    callout(ctx, vox.L(ctx, "echo", "गूँज"), at(ctx, C, keys, mothp), v(0.9, 2.0), t_clicks + 1.2, None, col=PINK, size=26)
