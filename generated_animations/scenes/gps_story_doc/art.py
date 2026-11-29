"""Drawings for the GPS documentary (landscape, vox card look): satellite, Earth arc, phone with a blue dot, signal rings, clocks, spheres."""
from __future__ import annotations

from generated_animations.shared.packkit import *

SKY = "#1B2F5E"


def satellite(c, s=1.0, a=1.0):
    g = VGroup()
    for sx in (-1, 1):
        g.add(Rectangle(width=1.25, height=0.5, stroke_color=INK, stroke_width=4, stroke_opacity=a, fill_color="#3A66C4", fill_opacity=a).move_to(v(sx * 1.05, 0)))
        g.add(*[Line(v(sx * x, -0.25), v(sx * x, 0.25), color="#9DB7F0", stroke_width=3, stroke_opacity=a) for x in (0.75, 1.05, 1.35)])
    g.add(RoundedRectangle(corner_radius=0.12, width=0.8, height=0.6, stroke_color=INK, stroke_width=4, stroke_opacity=a, fill_color="#D9DDE6", fill_opacity=a))
    g.add(Circle(radius=0.17, stroke_color=INK, stroke_width=3, stroke_opacity=a, fill_color="#F2C14E", fill_opacity=a).move_to(v(0, -0.42)))
    return g.scale(s).move_to(np.asarray(c, float))


def earth_arc(C, a, y=-2.6, r=9.0):
    return VGroup(Circle(radius=r, stroke_color=INK, stroke_width=5, stroke_opacity=a, fill_color="#3E8E4E", fill_opacity=a).move_to(C + v(0, y - r)),
                  Circle(radius=r + 0.25, stroke_color="#9FD4FF", stroke_width=6, stroke_opacity=a * 0.6).move_to(C + v(0, y - r)))


def handset(c, a=1.0, s=1.0, dot=True, tm=0.0):
    g = VGroup(RoundedRectangle(corner_radius=0.15 * s, width=0.9 * s, height=1.7 * s, stroke_color=INK, stroke_width=4, stroke_opacity=a, fill_color="#2B2B35", fill_opacity=a),
               RoundedRectangle(corner_radius=0.08 * s, width=0.74 * s, height=1.4 * s, stroke_width=0, fill_color="#E8F1FF", fill_opacity=a))
    if dot:
        g.add(Circle(radius=0.12 * s * (1 + 0.25 * abs(math.sin(tm * 3))), stroke_color=W_, stroke_width=2, stroke_opacity=a, fill_color="#2F80ED", fill_opacity=a))
    return g.move_to(np.asarray(c, float))


W_ = "#FFFFFF"


def rings(c, a, tm, n=3, rmax=2.2, col=YEL, period=1.6):
    g = VGroup()
    for k in range(n):
        u = ((tm / period) + k / n) % 1.0
        g.add(Circle(radius=0.2 + rmax * u, stroke_color=col, stroke_width=5, stroke_opacity=a * (1 - u)).move_to(np.asarray(c, float)))
    return g


def clock(c, a, tm, r=0.55, speed=1.0, col=W_):
    ang = -tm * speed * 2.0 + math.pi / 2
    return VGroup(Circle(radius=r, stroke_color=INK, stroke_width=5, stroke_opacity=a, fill_color=col, fill_opacity=a).move_to(c),
                  Line(c, c + v(0.8 * r * math.cos(ang), 0.8 * r * math.sin(ang)), color=RED, stroke_width=5, stroke_opacity=a),
                  Line(c, c + v(0, 0.5 * r), color=INK, stroke_width=6, stroke_opacity=a))
