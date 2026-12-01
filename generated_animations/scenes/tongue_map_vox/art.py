"""Drawings for the tongue-map pack: a top-view tongue with coloured taste zones, sugar grains, a pinned classroom poster, timeline cards with bars."""
from __future__ import annotations

from generated_animations.shared.packkit import *
from generated_animations.shared.packkit import campath

W_ = "#FFFFFF"
TONGUE = "#E58A8A"
ZONES = {"sweet": "#FFD166", "salty": "#7FD3A0", "sour": "#B9E36A", "bitter": "#A78BFA"}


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


def tongue(C, s, a, zones=1.0, uniform=0.0, dots=0.0):
    """A top-view tongue (long oval with a centre groove). zones = opacity of the four map zones, uniform = opacity of one even tint, dots = opacity of taste-bud dots over the whole tongue."""
    g = VGroup(Ellipse(width=3.0 * s, height=4.6 * s, stroke_color=INK, stroke_width=5, stroke_opacity=a, fill_color=TONGUE, fill_opacity=a).move_to(C))
    # the old map: sweet tip, salty+sour edges, bitter back
    g.add(Circle(radius=0.75 * s, stroke_width=0, fill_color=ZONES["sweet"], fill_opacity=a * zones * 0.9).move_to(C + v(0, 1.75 * s)))
    g.add(Ellipse(width=0.8 * s, height=1.4 * s, stroke_width=0, fill_color=ZONES["salty"], fill_opacity=a * zones * 0.9).move_to(C + v(-1.05 * s, 0.7 * s)))
    g.add(Ellipse(width=0.8 * s, height=1.4 * s, stroke_width=0, fill_color=ZONES["salty"], fill_opacity=a * zones * 0.9).move_to(C + v(1.05 * s, 0.7 * s)))
    g.add(Ellipse(width=0.8 * s, height=1.2 * s, stroke_width=0, fill_color=ZONES["sour"], fill_opacity=a * zones * 0.9).move_to(C + v(-1.05 * s, -0.7 * s)))
    g.add(Ellipse(width=0.8 * s, height=1.2 * s, stroke_width=0, fill_color=ZONES["sour"], fill_opacity=a * zones * 0.9).move_to(C + v(1.05 * s, -0.7 * s)))
    g.add(Ellipse(width=1.9 * s, height=1.0 * s, stroke_width=0, fill_color=ZONES["bitter"], fill_opacity=a * zones * 0.9).move_to(C + v(0, -1.7 * s)))
    g.add(Ellipse(width=2.7 * s, height=4.3 * s, stroke_width=0, fill_color="#FFB27A", fill_opacity=a * uniform * 0.55).move_to(C))
    g.add(Line(C + v(0, 2.0 * s), C + v(0, -2.0 * s), color="#B86464", stroke_width=3, stroke_opacity=a * 0.7))
    rng = np.random.default_rng(7)
    for _ in range(26):
        x, y = rng.uniform(-1.1, 1.1) * s, rng.uniform(-1.9, 1.9) * s
        if (x / (1.4 * s)) ** 2 + (y / (2.2 * s)) ** 2 < 1:
            g.add(Circle(radius=0.07 * s, stroke_width=0, fill_color="#8C3F3F", fill_opacity=a * dots).move_to(C + v(x, y)))
    return g


def grains(C, tm, t0, a, n=7, spread=0.9, fall=2.2):
    """White sugar grains that drop onto C (constant structure; they fade after landing)."""
    g = VGroup()
    rng = np.random.default_rng(3)
    for k in range(n):
        dx, d = rng.uniform(-spread, spread), 0.15 * k
        f = ease((tm - t0 - d) / 0.45)
        y = fall * (1 - f)
        g.add(Circle(radius=0.07, stroke_color="#C9C9D9", stroke_width=2, stroke_opacity=a * (1 if tm > t0 + d else 0), fill_color=W_, fill_opacity=a * (1 if tm > t0 + d else 0)).move_to(C + v(dx, y + 0.1 * rng.uniform(-1, 1))))
    return g
