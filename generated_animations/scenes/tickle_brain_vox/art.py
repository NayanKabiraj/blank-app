"""Drawings for the tickle pack: brain with cerebellum, forearm and feather, a gauge, nerve pulses."""
from __future__ import annotations

from manim import Arc

from generated_animations.shared.packkit import *
from generated_animations.shared.packkit import campath

W_ = "#FFFFFF"
SKIN = "#E7B98F"
PINK_BRAIN = "#F4A6B7"
CEREB = "#9D6BC9"


def at(ctx, C, keys, local):
    """Screen position of a WORLD point (relative to C) while the shot's camera keys move (callouts live on the screen)."""
    def f():
        zf, x, y = campath(keys, ctx.elapsed())
        p = local() if callable(local) else local
        return C + (p - v(x, y)) * zf
    return f


def brain(C, s, a, glow=0.0):
    g = VGroup(Ellipse(width=3.4 * s, height=2.5 * s, stroke_color=INK, stroke_width=5, stroke_opacity=a, fill_color=PINK_BRAIN, fill_opacity=a).move_to(C))
    for dx, dy, w in ((-0.7, 0.4, 1.0), (0.2, 0.55, 1.1), (0.8, 0.1, 0.9), (-0.4, -0.1, 1.2)):
        g.add(Arc(radius=0.32 * s, start_angle=0.3, angle=2.6, stroke_color="#C9677F", stroke_width=4, stroke_opacity=a).move_to(C + v(dx * s, dy * s)))
    cb = C + v(1.15 * s, -1.0 * s)
    g.add(Ellipse(width=1.3 * s, height=0.8 * s, stroke_color=INK, stroke_width=4, stroke_opacity=a, fill_color=CEREB, fill_opacity=a).move_to(cb))
    for k in range(3):
        g.add(Line(cb + v(-0.5 * s, (0.2 - 0.2 * k) * s), cb + v(0.5 * s, (0.2 - 0.2 * k) * s), color="#6E3F9B", stroke_width=3, stroke_opacity=a))
    if glow > 0:
        g.add(Ellipse(width=1.9 * s, height=1.3 * s, stroke_color=YEL, stroke_width=7, stroke_opacity=a * glow, fill_opacity=0).move_to(cb))
    return g


def forearm(C, a, length=5.6, hand=True):
    g = VGroup(RoundedRectangle(corner_radius=0.45, width=length, height=1.0, stroke_color=INK, stroke_width=5, stroke_opacity=a, fill_color=SKIN, fill_opacity=a).move_to(C))
    if hand:
        g.add(Ellipse(width=1.3, height=1.2, stroke_color=INK, stroke_width=5, stroke_opacity=a, fill_color=SKIN, fill_opacity=a).move_to(C + v(length / 2 + 0.55, 0)))
    return g


def feather(C, a, ang=0.5, s=1.0):
    p = lambda x, y: C + v((x * math.cos(ang) - y * math.sin(ang)) * s, (x * math.sin(ang) + y * math.cos(ang)) * s)
    return VGroup(Polygon(p(-1.0, 0), p(-0.3, 0.32), p(0.7, 0.18), p(1.0, 0), p(0.7, -0.18), p(-0.3, -0.32), stroke_color=INK, stroke_width=3, stroke_opacity=a, fill_color="#F6E7A1", fill_opacity=a),
                  Line(p(-1.3, 0), p(0.9, 0), color=INK, stroke_width=3, stroke_opacity=a))


def gauge(C, s, a, level):
    """A half-circle tickle meter, needle at `level` (0 to 1), with no numbers."""
    g = VGroup(Arc(radius=1.3 * s, start_angle=0, angle=math.pi, stroke_color=INK, stroke_width=8, stroke_opacity=a).move_to(C + v(0, 0.55 * s)))
    for k in range(5):
        th = math.pi * k / 4
        g.add(Line(C + v(1.12 * s * math.cos(th), 1.12 * s * math.sin(th)), C + v(1.3 * s * math.cos(th), 1.3 * s * math.sin(th)), color=INK, stroke_width=4, stroke_opacity=a))
    th = math.pi * (1 - level)
    g.add(Line(C, C + v(1.05 * s * math.cos(th), 1.05 * s * math.sin(th)), color=RED, stroke_width=7, stroke_opacity=a), Circle(radius=0.1 * s, stroke_width=0, fill_color=RED, fill_opacity=a).move_to(C))
    return g


def dots(P0, P1, tm, n, a, col, speed=0.9, r=0.1):
    g = VGroup()
    for k in range(n):
        f = (tm * speed + k / n) % 1.0
        g.add(Circle(radius=r, stroke_width=0, fill_color=col, fill_opacity=a * (0.35 + 0.65 * math.sin(math.pi * f))).move_to(P0 + (P1 - P0) * f))
    return g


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
