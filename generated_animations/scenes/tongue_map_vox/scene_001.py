"""Shot 1 (scenes 1-2): grammar = THE CLASSROOM POSTER GETS STAMPED. The old tongue map is pinned on a board with its four coloured zones; the camera pushes in, a red X stamps over it in the first
two seconds (the visible change) and the poster slides aside while three plan cards appear."""
from __future__ import annotations

from generated_animations.scenes.tongue_map_vox.art import W_, ZONES, at, backdrop_now, tongue
from generated_animations.shared.packkit import *


def animate(ctx):
    sh = Shot(ctx, 2)
    backdrop_now(ctx, "#2E4A3A", "#1B2E28", stars=False, seed=61)
    C = sh.C
    t_plan = sh.t(1, 0.0)

    def world(tm, a):
        stamp = ease((tm - 1.2) / 0.25)
        slide = ease((tm - t_plan) / 0.7)
        g = VGroup()
        cx = -2.3 * slide
        g.add(RoundedRectangle(corner_radius=0.15, width=5.2, height=7.2, stroke_color="#6B4A2B", stroke_width=10, stroke_opacity=a, fill_color="#F4EAD0", fill_opacity=a).move_to(C + v(cx, 2.2)))
        g.add(tongue(C + v(cx, 2.2), 1.1 if slide < 0.5 else 0.9, a))
        g.add(Circle(radius=0.14, stroke_width=0, fill_color=RED, fill_opacity=a).move_to(C + v(cx, 5.65)))
        s = 0.85 + 0.15 * stamp
        g.add(Line(C + v(cx - 1.9 * s, 4.6 * s - 0.4), C + v(cx + 1.9 * s, -0.4 * s + 0.6), color=RED, stroke_width=22 * stamp, stroke_opacity=a * stamp))
        g.add(Line(C + v(cx + 1.9 * s, 4.6 * s - 0.4), C + v(cx - 1.9 * s, -0.4 * s + 0.6), color=RED, stroke_width=22 * stamp, stroke_opacity=a * stamp))
        return g
    keys = [(0.0, 1.0, 0.0, 2.2), (1.3, 1.25, 0.0, 2.4), (t_plan, 1.0, 0.0, 2.0), (ctx.duration, 1.0, 0.0, 2.0)]
    sh.world(world, keys, z=5, t_in=-0.3)
    b0, b1 = sh.beats
    for k, (name, col) in enumerate((("SWEET", ZONES["sweet"]), ("SALTY", ZONES["salty"]), ("SOUR", ZONES["sour"]), ("BITTER", ZONES["bitter"]))):
        pass
    callout(ctx, vox.L(ctx, "SWEET at the tip?", "मीठा नोक पर?"), at(ctx, C, keys, v(0.0, 3.95)), v(2.2, 1.3), 0.3, t_plan, col=ORANGE, size=26)
    callout(ctx, vox.L(ctx, "BITTER at the back?", "कड़वा पीछे?"), at(ctx, C, keys, v(0.0, 0.5)), v(2.4, -1.2), 0.6, t_plan, col="#7B5CE0", size=26)
    for i, (en, hi) in enumerate((("1  TEST IT", "1  जाँचिए"), ("2  FIND THE MISTAKE", "2  ग़लती ढूँढिए"), ("3  THE REAL MAP", "3  असली नक़्शा"))):
        node = RoundedRectangle(corner_radius=0.22, width=4.4, height=0.95, stroke_color=INK, stroke_width=4, fill_color=(BLUE, ORANGE, GREEN)[i], fill_opacity=1).move_to(C + v(2.1, 4.2 - 1.45 * i))
        b1.put(node, t_plan + 0.3 + 0.55 * i, z=7)
        b1.text(vox.L(ctx, en, hi), 22, v(2.1, 4.2 - 1.45 * i), W_, 4.0, t=t_plan + 0.35 + 0.55 * i, z=8)
    b0.tape(vox.L(ctx, "THE TONGUE MAP", "जीभ का नक़्शा"), v(0, -3.4), RED, 5.4, 34, -2.0, t=0.5)
