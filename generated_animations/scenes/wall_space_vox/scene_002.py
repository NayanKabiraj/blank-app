"""Shot 2 (scenes 2-3): grammar = THE VERDICT STAMP. Scene 2: three plan cards over the star-field. Scene 3: a big eye looks down at Earth; a red NO stamp slaps over the eye and a NASA card slides in
('generally not visible to the naked eye from low Earth orbit')."""
from __future__ import annotations

from generated_animations.scenes.wall_space_vox.art import W_, at, backdrop_now, earth
from generated_animations.shared.packkit import *


def animate(ctx):
    sh = Shot(ctx, 2)
    backdrop_now(ctx, "#05081A", "#14224A", stars=True, seed=122)
    C = sh.C
    t2 = sh.t(1, 0.0)
    transition(ctx, 0.0, "blinds", col="#05081A", dur=0.6)

    def world(tm, a):
        s = ease((tm - t2 - 0.9) / 0.3)
        g = VGroup(earth(C + v(0, -2.6), a * 0.8, tm))
        e = ease((tm - t2) / 0.5)
        g.add(Ellipse(width=2.8, height=1.5, stroke_color=INK, stroke_width=6, stroke_opacity=a * e, fill_color=W_, fill_opacity=a * e).move_to(C + v(0, 2.8)))
        g.add(Circle(radius=0.42, stroke_width=0, fill_color="#5B3A1E", fill_opacity=a * e).move_to(C + v(0, 2.8)))
        g.add(Circle(radius=0.18, stroke_width=0, fill_color="#000000", fill_opacity=a * e).move_to(C + v(0, 2.8)))
        g.add(Line(C + v(-1.6, 1.4), C + v(1.6, 4.2), color=RED, stroke_width=22 * s, stroke_opacity=a * s))
        g.add(Line(C + v(1.6, 1.4), C + v(-1.6, 4.2), color=RED, stroke_width=22 * s, stroke_opacity=a * s))
        return g
    keys = [(0.0, 1.0, 0.0, 1.0), (t2, 1.0, 0.0, 1.0), (ctx.duration, 1.1, 0.0, 1.4)]
    sh.world(world, keys, z=5, t_in=-0.3)
    b0, b1 = sh.beats
    for i, (en, hi, col) in enumerate((("1  THE CLAIM", "1  दावा", BLUE), ("2  THE ASTRONAUT", "2  अंतरिक्ष यात्री", ORANGE), ("3  WHAT YOU SEE", "3  असल में क्या दिखे", GREEN))):
        y = 4.2 - 1.4 * i
        b0.put(RoundedRectangle(corner_radius=0.22, width=5.4, height=1.0, stroke_color=INK, stroke_width=4, fill_color=col, fill_opacity=1).move_to(C + v(0, y)), 0.4 + 0.6 * i, z=7)
        b0.text(vox.L(ctx, en, hi), 26, v(0, y), W_, 5.0, t=0.45 + 0.6 * i, z=8)
    callout(ctx, vox.L(ctx, "NASA: not visible", "नासा: नहीं दिखती"), at(ctx, C, keys, v(0.0, 2.8)), v(2.0, -1.2), t2 + 1.1, None, col="#FFB4B4", size=28)
    b1.tape(vox.L(ctx, "NAKED EYE, LOW ORBIT", "नंगी आँख, निचली कक्षा"), v(0, -3.4), RED, 6.0, 30, 2.0, t=t2 + 1.2)
