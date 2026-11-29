"""Shot 2 (scenes 2-4, ONE take): the camera rides a packet of sunlight from the Sun down to your eye. Three colour strands braid into one white beam,
the beam enters the air, blue dots peel off sideways (scattering), and what reaches the eye is warmer. A pull back at the end shows the whole path."""
from __future__ import annotations

from manim import ManimColor, interpolate_color

from generated_animations.scenes.grammar_demo.art import SUN_Y, W_, eye, sun
from generated_animations.shared.packkit import *

SKY = "#9FD0F5"


def animate(ctx):
    sh = Shot(ctx, 3)
    sh.backdrop("#0A1230", "#4C8FD6", stars=False, seed=5)
    C = sh.C
    top, air0, air1, low = 10.0, 3.0, -2.0, -7.0
    rng = np.random.default_rng(4)
    mol = [(rng.uniform(-3.8, 3.8), rng.uniform(air1 + 0.3, air0 - 0.3)) for _ in range(40)]
    t_mix, t_air = sh.t(1, 0.0), sh.t(2, 0.0)

    def packet_y(tm):                          # the light packet the camera follows
        return top - 1.6 - (top - 1.6 - (low + 1.4)) * ease((tm - 0.4) / (sh.t(2, 0.85) - 0.4))

    def world(tm, a):
        g = VGroup(Rectangle(width=11, height=air0 - air1, stroke_width=0, fill_color=SKY, fill_opacity=a * 0.35).move_to(C + v(0, (air0 + air1) / 2)),
                   Rectangle(width=11, height=4, stroke_width=0, fill_color="#3E8E4E", fill_opacity=a).move_to(C + v(0, low - 2.6)))
        g.add(sun(C + v(0, top), 1.2, W_, a, tm, 10))
        y = packet_y(tm)
        mix = ease((tm - t_mix) / 1.6)          # red, green and blue strands braid into white
        for k, col in enumerate(("#FF4B4B", "#3CCB5A", "#3D7BFF")):
            x0 = (k - 1) * 1.2 * (1 - mix)
            g.add(Line(C + v(x0, top - 1.4), C + v(x0 * 0.3, max(y, air0)), color=col, stroke_width=8, stroke_opacity=a * (1 - 0.7 * mix)))
        g.add(Line(C + v(0, top - 1.4), C + v(0, max(y, air0)), color=W_, stroke_width=12, stroke_opacity=a * mix))
        inside = y < air0
        warm = ease((air0 - y) / (air0 - air1)) if inside else 0.0
        if inside:
            g.add(Line(C + v(0, air0), C + v(0, y), color=interpolate_color(ManimColor(W_), ManimColor(SUN_Y), warm), stroke_width=12, stroke_opacity=a))
        for j, (x, my) in enumerate(mol):
            g.add(Circle(radius=0.1, stroke_width=0, fill_color=W_, fill_opacity=a * 0.8).move_to(C + v(x, my)))
            if inside and my > y:              # blue bounces off every molecule the packet has passed
                u = ((tm * 0.8 + j * 0.173) % 1.0)
                ang = j * 2.39
                g.add(Circle(radius=0.08, stroke_width=0, fill_color="#3D7BFF", fill_opacity=a * (1 - u)).move_to(C + v(x + 1.1 * u * math.cos(ang), my + 1.1 * u * math.sin(ang))))
        g.add(Circle(radius=0.32, stroke_width=0, fill_color=interpolate_color(ManimColor(W_), ManimColor(SUN_Y), warm), fill_opacity=a).move_to(C + v(0, y)))
        g.add(eye(C + v(0, low + 0.4), 1.4, a))
        return g

    keys = [(0.0, 1.25, 0.0, top - 2.5), (t_mix + 0.3, 1.7, 0.0, top - 3.2), (t_air + 0.2, 1.5, 0.0, 1.0), (sh.t(2, 0.7), 1.2, 0.0, -2.0),
            (sh.t(2, 1.0), 0.62, 0.0, 1.0)]
    sh.world(world, keys, z=4)
    callout(ctx, vox.L(ctx, "every colour", "सारे रंग"), C + v(1.6, 0.0), v(1.2, 2.2), sh.t(1, 0.25), sh.t(1, 0.95), col=PINK, size=26)
    callout(ctx, vox.L(ctx, "air molecule", "हवा का कण"), C + v(-1.9, -1.6), v(-0.6, 2.6), sh.t(2, 0.15), sh.t(2, 0.7), col=BLUE, size=26)
    sh.beats[0].text("?", 150, v(2.4, -2.6), "#FFE45C", 2.0, t=0.6)
    sh.beats[2].tape(vox.L(ctx, "BLUE BOUNCES OFF", "नीला बिखर जाता है"), v(0, 4.3), BLUE, 5.6, 32, -2.0, t=sh.t(2, 0.3))
