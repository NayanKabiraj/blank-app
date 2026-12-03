"""Drawings for the Great Wall pack: Earth from orbit, the ISS, a helmet, a strip of land with a thin wall line and a lens."""
from __future__ import annotations

from generated_animations.shared.packkit import *
from generated_animations.shared.packkit import campath

W_ = "#FFFFFF"
LAND = "#B8956A"
WALLC = "#A5835A"
SEA = "#2D6FB8"


def at(ctx, C, keys, local):
    """Screen position of a WORLD point (relative to C) while the shot's camera keys move (callouts live on the screen)."""
    def f():
        zf, x, y = campath(keys, ctx.elapsed())
        p = local() if callable(local) else local
        return C + (p - v(x, y)) * zf
    return f


def backdrop_now(ctx, top, bottom, stars=True, seed=1, strips=16):
    """A full-bleed gradient backdrop (optional twinkling stars) that is on screen from the FIRST frame of the shot: no fade-in, no blank paper flash at a cut."""
    from manim import ManimColor, interpolate_color
    g = VGroup()
    h = 16.6 / strips
    for k in range(strips):
        g.add(Rectangle(width=9.4, height=h + 0.03, stroke_width=0, fill_color=interpolate_color(ManimColor(top), ManimColor(bottom), k / (strips - 1)), fill_opacity=1).move_to(v(0, 8.3 - h * (k + 0.5))))
    ctx.add(g, z=1)
    if stars:
        rng = np.random.default_rng(seed)
        pts = [(rng.uniform(-4.4, 4.4), rng.uniform(-7.5, 7.5), rng.uniform(0, 6.28), rng.uniform(0.03, 0.07)) for _ in range(34)]

        def mk():
            tm = ctx.elapsed()
            return VGroup(*[Circle(radius=r * (0.7 + 0.5 * math.sin(tm * 2 + ph)), stroke_width=0, fill_color="#FFFFFF", fill_opacity=0.85).move_to(v(x, y)) for x, y, ph, r in pts])
        m = always_redraw(mk)
        m._dynamic = True
        ctx.add(m, z=2)



def earth(Cp, a, tm=0.0):
    """Earth seen from orbit: a huge blue disc whose top edge is the horizon (centre far below), a land patch and a thin atmosphere ring."""
    R = 9.0
    O = Cp + v(0, -R + 0.5)
    g = VGroup(Circle(radius=R + 0.35, stroke_width=0, fill_color="#7FC4FF", fill_opacity=a * 0.35).move_to(O))
    g.add(Circle(radius=R, stroke_color=INK, stroke_width=5, stroke_opacity=a, fill_color=SEA, fill_opacity=a).move_to(O))
    g.add(Ellipse(width=11.0, height=3.4, stroke_width=0, fill_color=LAND, fill_opacity=a * 0.95).move_to(Cp + v(-0.5, -2.6)))
    g.add(Ellipse(width=5.0, height=1.8, stroke_width=0, fill_color="#8FA86A", fill_opacity=a * 0.9).move_to(Cp + v(2.6, -3.4)))
    return g


def iss(Cp, a, s=1.0):
    g = VGroup(Rectangle(width=1.4 * s, height=0.5 * s, stroke_color=INK, stroke_width=3, stroke_opacity=a, fill_color="#E6E6F0", fill_opacity=a).move_to(Cp))
    for sx in (-1, 1):
        g.add(Rectangle(width=1.5 * s, height=0.9 * s, stroke_color=INK, stroke_width=3, stroke_opacity=a, fill_color="#2F5FA8", fill_opacity=a).move_to(Cp + v(sx * 1.5 * s, 0)))
    return g


def helmet(Cp, s, a):
    g = VGroup(Circle(radius=1.6 * s, stroke_color=INK, stroke_width=6, stroke_opacity=a, fill_color="#F2F2F8", fill_opacity=a).move_to(Cp))
    g.add(Ellipse(width=2.4 * s, height=1.9 * s, stroke_color=INK, stroke_width=5, stroke_opacity=a, fill_color="#1D2B4A", fill_opacity=a).move_to(Cp + v(0.1 * s, 0.05 * s)))
    g.add(Ellipse(width=0.8 * s, height=0.4 * s, stroke_width=0, fill_color="#8CC8FF", fill_opacity=a * 0.7).move_to(Cp + v(-0.4 * s, 0.4 * s)))
    return g


def land_strip(Cp, w, h, a, wall=1.0, tm=0.0):
    """A strip of land seen from orbit with a thin wall line the SAME colour as the ground (camouflage) and a bright city on the right."""
    g = VGroup(RoundedRectangle(corner_radius=0.25, width=w, height=h, stroke_color=INK, stroke_width=5, stroke_opacity=a, fill_color=LAND, fill_opacity=a).move_to(Cp))
    pts = [Cp + v(-w / 2 + 0.3 + (w - 0.6) * i / 12, 0.4 * math.sin(i * 1.3) - 0.1) for i in range(13)]
    n = int(12 * wall)
    for p, q in zip(pts[:n], pts[1:n + 1]):
        g.add(Line(p, q, color=WALLC, stroke_width=3, stroke_opacity=a))
    rng = np.random.default_rng(6)
    for k in range(16):
        g.add(Circle(radius=0.07, stroke_width=0, fill_color="#FFE45C", fill_opacity=a * (0.6 + 0.4 * math.sin(4 * tm + k))).move_to(Cp + v(w / 2 - 1.2 + rng.uniform(-0.7, 0.7), -h / 2 + 1.0 + rng.uniform(-0.6, 0.6))))
    return g
