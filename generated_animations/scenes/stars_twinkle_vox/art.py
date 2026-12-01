"""Drawings for the twinkle pack: wobbling light rays through an air layer, a point-like star, a disc-like planet, an eye, an Earth limb."""
from __future__ import annotations

from generated_animations.shared.packkit import *
from generated_animations.shared.packkit import campath

W_ = "#FFFFFF"
STAR = "#FFF6C8"
PLANET = "#F0A36B"
AIR = "#7FB8E8"


def at(ctx, C, keys, local):
    """Screen position of a WORLD point (relative to C) while the shot's camera keys move (callouts live on the screen)."""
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


def wobble(tm, k, amp, f=1.0):
    """A deterministic 'turbulence' offset for ray k at time tm."""
    return amp * (0.6 * math.sin(2 * math.pi * (1.3 * f * tm + 0.37 * k)) + 0.4 * math.sin(2 * math.pi * (2.9 * f * tm + 0.61 * k + 0.2)))


def ray(P0, P1, tm, k, a, amp, col=YEL, y_air=(-0.6, 3.6), n=18, width=4, C0=None):
    """A light ray from P0 (source) to P1 (the eye): straight outside the air layer, wiggling sideways inside it (the wiggle fades to zero at both ends)."""
    pts = []
    for i in range(n + 1):
        u = i / n
        p = P0 + (P1 - P0) * u
        ly = p[1] - (C0[1] if C0 is not None else 0.0)             # local y (relative to the stage centre) decides whether the ray is inside the air layer
        inside = 1.0 if y_air[0] <= ly <= y_air[1] else 0.0
        pts.append(p + v(inside * wobble(tm + u * 0.6, k, amp) * math.sin(math.pi * u) ** 0.5, 0))
    g = VGroup()
    for p, q in zip(pts, pts[1:]):
        g.add(Line(p, q, color=col, stroke_width=width, stroke_opacity=a))
    return g


def star(C, r, a, tm, steady=False):
    f = 1.0 if steady else 1.0 + 0.45 * math.sin(tm * 13) * math.sin(tm * 5.3 + 1) + 0.25 * math.sin(tm * 23 + 2)
    return VGroup(Circle(radius=r * 2.4 * f, stroke_width=0, fill_color=STAR, fill_opacity=a * 0.18 * f).move_to(C),
                  Circle(radius=r * 1.4 * f, stroke_width=0, fill_color=STAR, fill_opacity=a * 0.35).move_to(C),
                  Circle(radius=r, stroke_color=INK, stroke_width=3, stroke_opacity=a, fill_color=STAR, fill_opacity=a).move_to(C))


def planet(C, r, a):
    return VGroup(Circle(radius=r * 1.35, stroke_width=0, fill_color=PLANET, fill_opacity=a * 0.22).move_to(C),
                  Circle(radius=r, stroke_color=INK, stroke_width=4, stroke_opacity=a, fill_color=PLANET, fill_opacity=a).move_to(C),
                  Ellipse(width=r * 1.9, height=r * 0.35, stroke_width=0, fill_color="#C97A4A", fill_opacity=a * 0.8).move_to(C + v(0, r * 0.15)))


def eye(C, w, a):
    return VGroup(Ellipse(width=w, height=0.55 * w, stroke_color=INK, stroke_width=5, stroke_opacity=a, fill_color=W_, fill_opacity=a).move_to(C),
                  Circle(radius=0.2 * w, stroke_width=0, fill_color="#5A3A1E", fill_opacity=a).move_to(C + v(0, 0.04 * w)),
                  Circle(radius=0.09 * w, stroke_width=0, fill_color=INK, fill_opacity=a).move_to(C + v(0, 0.04 * w)))


def air_layer(C, y0, y1, a, tm, w=11.0):
    """A pale blue slab with wavy bands (moving air)."""
    g = VGroup(Rectangle(width=w, height=y1 - y0, stroke_width=0, fill_color=AIR, fill_opacity=a * 0.28).move_to(C + v(0, (y0 + y1) / 2)))
    for k in range(5):
        y = y0 + (k + 0.5) * (y1 - y0) / 5
        pts = [C + v(-w / 2 + w * i / 14, y + 0.18 * math.sin(2 * math.pi * (i / 5.0 + 0.4 * tm + 0.2 * k))) for i in range(15)]
        for p, q in zip(pts, pts[1:]):
            g.add(Line(p, q, color="#FFFFFF", stroke_width=3, stroke_opacity=a * 0.55))
    return g
