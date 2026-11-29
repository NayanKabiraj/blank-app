"""Drawings shared by the shots of the film-grammar reference pack."""
from __future__ import annotations

from generated_animations.shared.packkit import *

W_ = "#FFFFFF"
SUN_Y = "#FFC928"


def sun(C, r, col, a, tm, rays=12):
    g = VGroup()
    for k in range(rays):
        ang = tm * 0.6 + k * 2 * math.pi / rays
        g.add(Line(C + v((r + 0.25) * math.cos(ang), (r + 0.25) * math.sin(ang)), C + v((r + 0.85) * math.cos(ang), (r + 0.85) * math.sin(ang)),
                   color=col, stroke_width=10, stroke_opacity=a))
    g.add(Circle(radius=r + 0.14, stroke_width=0, fill_color=col, fill_opacity=a * 0.25).move_to(C))
    g.add(Circle(radius=r, stroke_color=INK, stroke_width=5, stroke_opacity=a, fill_color=col, fill_opacity=a).move_to(C))
    return g


def eye(C, s, a, iris="#5A3A1E"):
    return VGroup(Ellipse(width=1.6 * s, height=0.8 * s, stroke_color=INK, stroke_width=5, stroke_opacity=a, fill_color=W_, fill_opacity=a).move_to(C),
                  Circle(radius=0.3 * s, stroke_width=0, fill_color=iris, fill_opacity=a).move_to(C),
                  Circle(radius=0.13 * s, stroke_width=0, fill_color=INK, fill_opacity=a).move_to(C))
