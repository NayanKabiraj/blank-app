"""Drawings for the noise-cancelling pack: oscilloscope waves, a headphone, a microphone."""
from __future__ import annotations

from generated_animations.shared.packkit import *
from generated_animations.shared.packkit import campath
from manim import Arc

W_ = "#FFFFFF"
NOISE = "#4FA3FF"
ANTI = "#FF9F43"
SUM = "#5BE08A"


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



def hum(x, tm):
    return math.sin(2.4 * x - 5.0 * tm)


def mess(x, tm):
    """The outside noise: a low hum plus rougher wobble."""
    return 0.62 * math.sin(2.4 * x - 5.0 * tm) + 0.28 * math.sin(5.3 * x - 8.0 * tm + 1.0) + 0.1 * math.sin(9.0 * x - 11.0 * tm)


def bang(x, tm):
    """A sudden bang: a narrow spike that travels left to right."""
    c = ((tm * 3.0) % 7.0) - 3.5
    return 1.5 * math.exp(-((x - c) * 2.6) ** 2) * math.sin(14 * (x - c))


def wave(C, x0, x1, y0, fn, tm, amp, a, col, width=6, n=70):
    """A polyline y = y0 + amp * fn(x, tm) from x0 to x1 around C (constant structure: n segments every frame)."""
    pts = [C + v(x0 + (x1 - x0) * i / n, y0 + amp * fn(x0 + (x1 - x0) * i / n, tm)) for i in range(n + 1)]
    g = VGroup()
    for p, q in zip(pts, pts[1:]):
        g.add(Line(p, q, color=col, stroke_width=width, stroke_opacity=a))
    return g


def scope(C, w, h, a):
    """A dark oscilloscope screen with a faint grid."""
    g = VGroup(RoundedRectangle(corner_radius=0.25, width=w, height=h, stroke_color=INK, stroke_width=6, stroke_opacity=a, fill_color="#10202E", fill_opacity=a).move_to(C))
    for k in range(1, 4):
        g.add(Line(C + v(-w / 2 + 0.2, h / 2 - h * k / 4), C + v(w / 2 - 0.2, h / 2 - h * k / 4), color="#2C4A62", stroke_width=2, stroke_opacity=a * 0.7))
    return g


def headphone(C, s, a):
    """A headphone seen from the front: a band and two ear cups."""
    g = VGroup(Arc(radius=1.5 * s, start_angle=math.radians(10), angle=math.radians(160), stroke_color=INK, stroke_width=16 * s, stroke_opacity=a).move_to(C + v(0, 0.2 * s)))
    for sx in (-1, 1):
        g.add(RoundedRectangle(corner_radius=0.3 * s, width=0.95 * s, height=1.5 * s, stroke_color=INK, stroke_width=5, stroke_opacity=a, fill_color="#E94B5C", fill_opacity=a).move_to(C + v(sx * 1.5 * s, -0.55 * s)))
    return g


def mic(C, s, a):
    g = VGroup(RoundedRectangle(corner_radius=0.35 * s, width=0.7 * s, height=1.2 * s, stroke_color=INK, stroke_width=5, stroke_opacity=a, fill_color="#C9D3DD", fill_opacity=a).move_to(C))
    g.add(Arc(radius=0.55 * s, start_angle=math.pi, angle=math.pi, stroke_color=INK, stroke_width=5, stroke_opacity=a).move_to(C + v(0, -0.35 * s)), Line(C + v(0, -0.9 * s), C + v(0, -1.3 * s), color=INK, stroke_width=5, stroke_opacity=a))
    return g
