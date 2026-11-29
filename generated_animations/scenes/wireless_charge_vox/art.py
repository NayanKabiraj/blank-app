"""Shared drawings for the wireless-charging pack: the pad, a flat copper coil, the phone, field loops that flip, a battery."""
from __future__ import annotations

from generated_animations.shared.packkit import *

COPPER = "#D9822B"


def coil(C, r, a, turns=5, col=COPPER, lit=0.0):
    g = VGroup()
    for k in range(turns):
        rr = r * (0.35 + 0.65 * k / max(1, turns - 1))
        g.add(Ellipse(width=2 * rr, height=0.7 * rr, stroke_color=col, stroke_width=7, stroke_opacity=a).move_to(C))
    if lit > 0:
        g.add(Ellipse(width=2.2 * r, height=0.8 * r, stroke_color="#FFE45C", stroke_width=12, stroke_opacity=a * lit).move_to(C))
    return g


def pad(C, a):
    return VGroup(Ellipse(width=5.6, height=1.5, stroke_color=INK, stroke_width=5, stroke_opacity=a, fill_color="#E9E2D3", fill_opacity=a).move_to(C),
                  Ellipse(width=5.6, height=1.5, stroke_color=INK, stroke_width=5, stroke_opacity=a, fill_color="#CFC6B3", fill_opacity=a).move_to(C + v(0, -0.25)).set_z_index(-1))


def field(C, a, phase, h=2.6):
    """Field loops above a coil; arrows point up or down with the sign of phase (the field flips)."""
    s = 1 if math.sin(phase) >= 0 else -1
    g = VGroup()
    for k, w in enumerate((1.2, 2.2, 3.2)):
        g.add(Ellipse(width=w, height=h * (0.6 + 0.2 * k), stroke_color="#7FB8FF", stroke_width=5, stroke_opacity=a * (0.5 + 0.5 * abs(math.sin(phase)))).move_to(C + v(0, h * 0.35)))
    tip = C + v(0, h * (0.95 if s > 0 else 0.15))
    g.add(Polygon(tip, tip + v(-0.3, -0.45 * s), tip + v(0.3, -0.45 * s), stroke_width=0, fill_color="#7FB8FF", fill_opacity=a))
    return g


def battery(C, a, level):
    g = VGroup(RoundedRectangle(corner_radius=0.15, width=1.4, height=2.6, stroke_color=INK, stroke_width=6, stroke_opacity=a, fill_color="#FFFFFF", fill_opacity=a).move_to(C),
               Rectangle(width=0.5, height=0.25, stroke_width=0, fill_color=INK, fill_opacity=a).move_to(C + v(0, 1.45)))
    h = 2.3 * max(0.02, level)
    g.add(Rectangle(width=1.1, height=h, stroke_width=0, fill_color=GREEN, fill_opacity=a).move_to(C + v(0, -1.15 + h / 2)))
    return g
