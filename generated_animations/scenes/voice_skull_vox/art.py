"""Drawings for the voice pack: a side-view head with two sound paths, level bars, a phone."""
from __future__ import annotations

from generated_animations.shared.packkit import *
from generated_animations.shared.packkit import campath
from manim import Arc

W_ = "#FFFFFF"
SKIN = "#F2C9A0"
AIRC = "#4FA3FF"
BONE = "#FF9F43"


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



def head(H, s, a, glow=0.0):
    """A head in side view facing right: skin ellipse, nose, mouth, ear, and (glow > 0) an orange skull outline."""
    g = VGroup(Ellipse(width=3.2 * s, height=4.0 * s, stroke_color=INK, stroke_width=5, stroke_opacity=a, fill_color=SKIN, fill_opacity=a).move_to(H))
    g.add(Polygon(H + v(1.55 * s, 0.1 * s), H + v(2.05 * s, -0.55 * s), H + v(1.45 * s, -0.55 * s), stroke_color=INK, stroke_width=4, stroke_opacity=a, fill_color=SKIN, fill_opacity=a))
    g.add(Arc(radius=0.28 * s, start_angle=math.pi, angle=math.pi, stroke_color=INK, stroke_width=5, stroke_opacity=a).move_to(H + v(1.2 * s, -1.05 * s)))
    g.add(Circle(radius=0.07 * s, stroke_width=0, fill_color=INK, fill_opacity=a).move_to(H + v(0.9 * s, 0.55 * s)))
    g.add(Ellipse(width=0.55 * s, height=0.9 * s, stroke_color=INK, stroke_width=4, stroke_opacity=a, fill_color="#E8B085", fill_opacity=a).move_to(H + v(-0.45 * s, 0.0)))
    g.add(Ellipse(width=2.9 * s, height=3.0 * s, stroke_color=BONE, stroke_width=8 * s, stroke_opacity=a * glow, fill_opacity=0).move_to(H + v(-0.05 * s, 0.35 * s)))
    return g


def path_pts(pts):
    return [np.array([p[0], p[1], 0.0]) for p in pts]


def along(P, u):
    """Point at fraction u (0..1) along the polyline P."""
    n = len(P) - 1
    f = min(max(u, 0.0), 0.9999) * n
    i = int(f)
    return P[i] + (P[i + 1] - P[i]) * (f - i)


def dots(P, tm, speed, n, col, a, r=0.1, shake=0.0):
    g = VGroup()
    for k in range(n):
        u = (tm * speed + k / n) % 1.0
        p = along(P, u)
        g.add(Circle(radius=r, stroke_width=0, fill_color=col, fill_opacity=a * math.sin(math.pi * u) ** 0.5).move_to(p + v(shake * math.sin(31 * u + 9 * tm), shake * math.cos(27 * u + 7 * tm))))
    return g


def rings(Cp, tm, a, col, n=3, speed=0.9, rmax=2.2):
    g = VGroup()
    for k in range(n):
        u = (tm * speed + k / n) % 1.0
        g.add(Circle(radius=0.2 + rmax * u, stroke_color=col, stroke_width=5, stroke_opacity=a * (1 - u), fill_opacity=0).move_to(Cp))
    return g


def phone_shape(P, a, lines=0.0, tm=0.0):
    g = VGroup(RoundedRectangle(corner_radius=0.3, width=1.9, height=3.4, stroke_color=INK, stroke_width=5, stroke_opacity=a, fill_color="#20344A", fill_opacity=a).move_to(P))
    for k in range(9):
        h = 0.25 + 0.5 * abs(math.sin(1.7 * k + 4 * tm)) * (0.45 + 0.4 * lines)
        g.add(Line(P + v(-0.65 + 0.16 * k, -h / 2 + 0.1), P + v(-0.65 + 0.16 * k, h / 2 + 0.1), color="#8CD1FF", stroke_width=5, stroke_opacity=a))
    return g
