"""Shot 3 (scenes 5-6): a paint bar does the subtraction (white minus blue = yellow), then the camera pans along a curved sky from noon to sunset
while a counter shows how much more air the evening light crosses; the sun reddens as the path grows."""
from __future__ import annotations

from manim import ManimColor, interpolate_color

from generated_animations.scenes.grammar_demo.art import SUN_Y, W_, sun
from generated_animations.shared.packkit import *


def animate(ctx):
    sh = Shot(ctx, 2)
    sh.backdrop("#F2E7CF", "#E9C9A0", stars=False, seed=6)
    C = sh.C
    t_pan = sh.t(1, 0.0)
    transition(ctx, 0.0, "wipe", col="#1B2450", dur=0.7)

    def world(tm, a):
        g = VGroup()
        k = ease((tm - 0.6) / 1.2)            # the blue slice slides out of the white bar
        pb = a * (1 - ease((tm - t_pan) / 0.6))   # the bar leaves when the pan to sunset starts
        g.add(Rectangle(width=4.2, height=1.0, stroke_color=INK, stroke_width=5, stroke_opacity=pb, fill_color=interpolate_color(ManimColor(W_), ManimColor(SUN_Y), k), fill_opacity=pb).move_to(C + v(-1.0, 4.2)))
        g.add(Rectangle(width=1.0, height=1.0, stroke_color=INK, stroke_width=4, stroke_opacity=pb, fill_color="#3D7BFF", fill_opacity=pb).move_to(C + v(1.6 + 1.8 * k, 4.2 + 0.6 * k)))
        # the curved sky: Earth's edge and the air shell, noon on the left, sunset on the right
        g.add(Circle(radius=9.0, stroke_width=0, fill_color="#3E8E4E", fill_opacity=a).move_to(C + v(4.0, -11.0)))
        g.add(Circle(radius=10.6, stroke_color="#7FB8E8", stroke_width=40, stroke_opacity=a * 0.45, fill_opacity=0).move_to(C + v(4.0, -11.0)))
        e = ease((tm - t_pan - 0.2) / 2.2)    # 0 = noon, 1 = sunset
        obs = C + v(0.6, -2.3)
        sp = C + v(0.6 + 7.5 * e, 4.0 - 5.6 * e)
        col = interpolate_color(ManimColor(SUN_Y), ManimColor("#FF6A2B"), e)
        g.add(Line(sp, obs, color=col, stroke_width=10, stroke_opacity=a))
        g.add(sun(sp, 0.7, col, a, tm, 8))
        g.add(figure(0.7).set_opacity(a).move_to(obs + v(0, 0.5)))
        return g
    sh.world(world, [(0.0, 1.0, -0.2, 2.6), (t_pan, 1.0, -0.2, 2.6), (t_pan + 2.4, 0.85, 3.2, -0.6)], z=4)
    b0, b1 = sh.beats
    b0.text(vox.L(ctx, "WHITE − BLUE = YELLOW", "सफ़ेद − नीला = पीला"), 40, v(0, 4.3), INK, 8.0, t=0.9)
    counter(ctx, C + v(-1.9, 3.0), 1, 4, t_pan + 0.3, dur=2.2, fmt=vox.L(ctx, "× {:.1f} air", "× {:.1f} हवा"), size=64, col="#B3401A", t_out=None)
    b1.tape(vox.L(ctx, "SUNSET = MORE AIR", "शाम = ज़्यादा हवा"), v(0, 4.3), ORANGE, 5.2, 32, 2.0, t=t_pan + 0.6)
