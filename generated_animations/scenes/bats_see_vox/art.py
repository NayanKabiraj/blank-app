"""Drawings for the bats pack: a flapping bat, a big eye, a moth, click rings, fruit, a sound-and-sight pair."""
from __future__ import annotations

from generated_animations.shared.packkit import *
from generated_animations.shared.packkit import campath

W_ = "#FFFFFF"
BAT = "#241B45"
RIM = "#C4B2FF"
MOTH = "#E9D8A6"


def at(ctx, C, keys, local):
    """Screen position of a WORLD point (relative to C) while the shot's camera keys move (callouts live on the screen)."""
    def f():
        zf, x, y = campath(keys, ctx.elapsed())
        p = local() if callable(local) else local
        return C + (p - v(x, y)) * zf
    return f


def eye(C, w, a, open_=1.0, iris="#5A3A1E", look=(0.0, 0.0)):
    h = max(0.04, 0.55 * w * open_)
    g = VGroup(Ellipse(width=w, height=h, stroke_color=INK, stroke_width=5, stroke_opacity=a, fill_color=W_, fill_opacity=a).move_to(C))
    ia = a * max(0.0, min(1.0, (open_ - 0.3) / 0.4))              # same structure every frame: the iris just fades in as the eye opens
    r = 0.2 * w
    g.add(Circle(radius=r, stroke_width=0, fill_color=iris, fill_opacity=ia).move_to(C + v(look[0] * w * 0.12, look[1] * h * 0.12)),
          Circle(radius=r * 0.45, stroke_width=0, fill_color=INK, fill_opacity=ia).move_to(C + v(look[0] * w * 0.12, look[1] * h * 0.12)),
          Circle(radius=r * 0.2, stroke_width=0, fill_color=W_, fill_opacity=ia).move_to(C + v(look[0] * w * 0.12 - r * 0.25, look[1] * h * 0.12 + r * 0.3)))
    return g


def bat(C, s, a, tm, flap=True, col=BAT, facing=1, eye_open=1.0):
    fl = math.sin(tm * 9.0) if flap else 0.3
    g = VGroup()
    for sg in (-1, 1):
        pts = [C + v(sg * 0.35 * s, 0.35 * s), C + v(sg * 1.5 * s, (0.95 + 0.75 * fl) * s), C + v(sg * 2.1 * s, (0.25 + 0.55 * fl) * s),
               C + v(sg * 1.55 * s, (-0.2 + 0.35 * fl) * s), C + v(sg * 1.0 * s, (-0.15 + 0.2 * fl) * s), C + v(sg * 0.35 * s, -0.45 * s)]
        g.add(Polygon(*pts, stroke_color=RIM, stroke_width=3, stroke_opacity=a * 0.8, fill_color=col, fill_opacity=a))
    g.add(Ellipse(width=0.95 * s, height=1.35 * s, stroke_color=RIM, stroke_width=3, stroke_opacity=a * 0.8, fill_color=col, fill_opacity=a).move_to(C))
    head = C + v(0, 0.85 * s)
    g.add(Circle(radius=0.38 * s, stroke_color=RIM, stroke_width=3, stroke_opacity=a * 0.8, fill_color=col, fill_opacity=a).move_to(head))
    for sg in (-1, 1):
        g.add(Polygon(head + v(sg * 0.12 * s, 0.25 * s), head + v(sg * 0.42 * s, 0.75 * s), head + v(sg * 0.38 * s, 0.1 * s), stroke_width=0, fill_color=col, fill_opacity=a))
    g.add(eye(head + v(0, 0.04 * s), 0.34 * s, a, eye_open))
    return g


def moth(C, s, a, tm):
    fl = 0.5 + 0.5 * math.sin(tm * 14)
    g = VGroup()
    for sg in (-1, 1):
        g.add(Ellipse(width=0.55 * s, height=(0.35 + 0.2 * fl) * s, stroke_color=INK, stroke_width=2, stroke_opacity=a, fill_color=MOTH, fill_opacity=a).move_to(C + v(sg * 0.3 * s, 0.05 * s)))
    g.add(Ellipse(width=0.18 * s, height=0.5 * s, stroke_width=0, fill_color="#8D7B4E", fill_opacity=a).move_to(C))
    return g


def rings(C, tm, t0, a, rmax=3.6, period=1.1, n=3, col=YEL):
    g = VGroup()
    for k in range(n):
        f = ((tm - t0) / period + k / n) % 1.0
        g.add(Circle(radius=0.15 + rmax * f, stroke_color=col, stroke_width=5, stroke_opacity=a * (1 - f) * (1.0 if tm > t0 else 0.0), fill_opacity=0).move_to(C))
    return g


def fruit(C, r, a, col="#E8553D"):
    return VGroup(Circle(radius=r, stroke_color=INK, stroke_width=4, stroke_opacity=a, fill_color=col, fill_opacity=a).move_to(C),
                  Polygon(C + v(0, r), C + v(0.35 * r, r * 1.55), C + v(-0.15 * r, r * 1.35), stroke_width=0, fill_color="#3E8E4E", fill_opacity=a))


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
