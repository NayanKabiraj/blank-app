"""Drawings for the horizon-Moon pack: the Moon, a hill-and-tree skyline, a coin ring, a top-down Earth-Moon diagram, a head with a thought bubble."""
from __future__ import annotations

from generated_animations.shared.packkit import *
from generated_animations.shared.packkit import campath

W_ = "#FFFFFF"
MOON = "#F4EFD8"
ORANGE_MOON = "#FFB65C"
GOLD = "#E2B33C"


def moon(C, r, a, col=MOON, craters=True):
    g = VGroup(Circle(radius=r * 1.28, stroke_width=0, fill_color=col, fill_opacity=a * 0.16).move_to(C),
               Circle(radius=r, stroke_color=INK, stroke_width=4, stroke_opacity=a, fill_color=col, fill_opacity=a).move_to(C))
    if craters:
        for dx, dy, rr in ((-0.35, 0.3, 0.2), (0.3, 0.1, 0.28), (-0.1, -0.4, 0.16), (0.45, -0.35, 0.12)):
            g.add(Circle(radius=rr * r, stroke_width=0, fill_color="#D6CFAE", fill_opacity=a * 0.9).move_to(C + v(dx * r, dy * r)))
    return g


def skyline(C, y, a, w=11.0, col="#0C1226", trees=True):
    """Dark hills with a few pine trees; y = the horizon line (world, relative to C)."""
    g = VGroup()
    pts = [C + v(-w / 2, y - 14.0), C + v(-w / 2, y + 0.2), C + v(-3.6, y + 0.55), C + v(-1.8, y + 0.25), C + v(0.0, y + 0.5), C + v(2.2, y + 0.2), C + v(4.0, y + 0.6), C + v(w / 2, y + 0.3), C + v(w / 2, y - 14.0)]
    g.add(Polygon(*pts, stroke_width=0, fill_color=col, fill_opacity=a))
    if trees:
        for x in (-4.2, -3.5, 2.8, 3.6, 4.3):
            top = C + v(x, y + 1.3 + 0.2 * math.sin(x))
            g.add(Polygon(top, top + v(-0.32, -1.0), top + v(0.32, -1.0), stroke_width=0, fill_color=col, fill_opacity=a))
    return g


def coin(C, r, a, col=GOLD):
    return VGroup(Circle(radius=r, stroke_color=col, stroke_width=9, stroke_opacity=a, fill_color=col, fill_opacity=a * 0.12).move_to(C),
                  Circle(radius=r * 0.82, stroke_color=col, stroke_width=3, stroke_opacity=a * 0.8, fill_opacity=0).move_to(C))


def head(C, s, a, col="#E7B98F"):
    """A side-on head silhouette (a circle and a neck) for the thought bubble."""
    return VGroup(Ellipse(width=1.5 * s, height=1.8 * s, stroke_color=INK, stroke_width=4, stroke_opacity=a, fill_color=col, fill_opacity=a).move_to(C),
                  Rectangle(width=0.5 * s, height=0.6 * s, stroke_width=0, fill_color=col, fill_opacity=a).move_to(C + v(0, -1.1 * s)),
                  Circle(radius=0.12 * s, stroke_width=0, fill_color=INK, fill_opacity=a).move_to(C + v(0.32 * s, 0.22 * s)),
                  Circle(radius=0.05 * s, stroke_width=0, fill_color=W_, fill_opacity=a).move_to(C + v(0.35 * s, 0.26 * s)),
                  Polygon(C + v(0.72 * s, 0.0), C + v(0.98 * s, -0.2 * s), C + v(0.7 * s, -0.25 * s), stroke_color=INK, stroke_width=3, stroke_opacity=a, fill_color=col, fill_opacity=a),
                  Line(C + v(0.2 * s, -0.5 * s), C + v(0.55 * s, -0.5 * s), color=INK, stroke_width=4, stroke_opacity=a))


def bubble(C, w, h, a):
    g = VGroup(Ellipse(width=w, height=h, stroke_color=INK, stroke_width=4, stroke_opacity=a, fill_color=W_, fill_opacity=a * 0.95).move_to(C))
    for k, (dx, dy, rr) in enumerate(((-0.9, -h / 2 - 0.35, 0.22), (-1.25, -h / 2 - 0.85, 0.14))):
        g.add(Circle(radius=rr, stroke_color=INK, stroke_width=3, stroke_opacity=a, fill_color=W_, fill_opacity=a).move_to(C + v(dx, dy)))
    return g


def at(ctx, C, keys, local):
    """Screen position of a WORLD point (local = a point or a function returning one, relative to C) while the shot's camera `keys` move: callouts live on the screen, not in the world."""
    def f():
        zf, x, y = campath(keys, ctx.elapsed())
        p = local() if callable(local) else local
        return C + (p - v(x, y)) * zf
    return f


def backdrop_now(ctx, top, bottom, stars=True, seed=1, strips=16):
    """A full-bleed gradient backdrop (plus twinkling stars) that is on screen from the FIRST frame of the shot: no fade-in, so there is no blank paper flash at a cut and the hook shot
    shows art from frame 0. It is removed with the shot's other objects."""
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
