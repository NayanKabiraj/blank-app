"""Shot 2 (scenes 2-3, ONE take, the answer): grammar = LIGHT CROSSING AN AIR SLAB. Sun on the left, an eye on the right, a translucent slab of air between them. First a white beam splits into a rainbow
fan at a prism (sunlight is every colour), then the prism fades and the slab STRETCHES: blue photons peel sideways out of the beam and fade, red and orange ones sail on, and the beam that reaches the eye is red."""
from __future__ import annotations

from generated_animations.scenes.sunset_light_vox.art import BLUE_P, ORANGE_P, RED_P, W_, at, backdrop_now, eye, photons, sun
from generated_animations.shared.packkit import *


def animate(ctx):
    sh = Shot(ctx, 2)
    backdrop_now(ctx, "#0B1F3F", "#16396B", stars=False, seed=102)
    C = sh.C
    t2 = sh.t(1, 0.0)
    transition(ctx, 0.0, "wipe", col="#0B1F3F", dur=0.6)
    Y = 1.4
    XS, XE = -3.9, 3.6

    def world(tm, a):
        pr = 1 - ease((tm - t2 + 0.2) / 0.5)                        # the prism and rainbow fade out as the answer starts
        grow = ease((tm - t2 - 0.4) / 2.4)
        xa = -1.6
        xb = xa + 1.1 + 4.6 * grow                                  # right end of the air slab
        g = VGroup(sun(C + v(XS, Y), 0.5, a, 0.9), eye(C + v(XE + 0.3, Y), 0.9, a))
        g.add(Line(C + v(XS + 0.6, Y), C + v(-0.6, Y), color=W_, stroke_width=7, stroke_opacity=a))
        for k, col in enumerate(("#FF4D4D", "#FFA63D", "#FFE45C", "#5BE08A", "#4FA3FF", "#A678FF")):
            g.add(Line(C + v(-0.6, Y), C + v(-0.6 + 2.6, Y + 1.5 - 0.6 * k), color=col, stroke_width=6, stroke_opacity=a * pr * ease((tm - 0.5) / 0.4)))
        g.add(Polygon(C + v(-0.9, Y - 0.6), C + v(-0.3, Y + 0.7), C + v(0.3, Y - 0.6), stroke_color=INK, stroke_width=4, stroke_opacity=a * pr, fill_color="#C9E4FF", fill_opacity=a * pr * 0.7))
        slab = Rectangle(width=xb - xa, height=3.6, stroke_color="#6FB1FF", stroke_width=3, stroke_opacity=a * (1 - pr) * 0.8, fill_color="#3C78C8", fill_opacity=a * (1 - pr) * 0.28).move_to(C + v((xa + xb) / 2, Y))
        g.add(slab)
        g.add(photons(C, XS + 0.6, XE, Y, tm, 1 + 4.0 * grow, a * (1 - pr), n_blue=16, n_red=9, band_x0=xa))
        return g
    keys = [(0.0, 1.0, 0.0, 0.6), (t2 + 0.3, 1.0, 0.0, 0.6), (ctx.duration, 1.1, 0.4, 0.4)]
    sh.world(world, keys, z=5, t_in=-0.3)
    b0, b1 = sh.beats
    callout(ctx, vox.L(ctx, "sunlight = every colour", "रोशनी = सभी रंग"), at(ctx, C, keys, v(1.0, Y + 1.0)), v(0.0, 1.8), 0.4, t2, col=W_ if False else "#FFE45C", size=26)
    callout(ctx, vox.L(ctx, "blue scatters away", "नीला बिखर जाता है"), at(ctx, C, keys, v(0.3, Y + 1.6)), v(-0.9, 1.7), t2 + 1.2, None, col=BLUE_P, size=26)
    callout(ctx, vox.L(ctx, "red sails through", "लाल निकल जाता है"), at(ctx, C, keys, v(3.0, Y)), v(0.0, -1.9), t2 + 1.8, None, col=ORANGE_P, size=26)
    b1.tape(vox.L(ctx, "LONGER PATH, LESS BLUE", "लंबा रास्ता, कम नीला"), v(0, -3.4), RED, 6.0, 30, -2.0, t=t2 + 1.0)
    b0.text(vox.L(ctx, "SUNLIGHT", "सूरज की रोशनी"), 44, v(0, -3.9), W_, 6.0, t=0.4)
