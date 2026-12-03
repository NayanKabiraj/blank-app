"""Drawings for the sunset pack: a sun, photons crossing an air band, scattered blue, a horizon."""
from __future__ import annotations

from generated_animations.shared.packkit import *
from generated_animations.shared.packkit import campath

W_ = "#FFFFFF"
BLUE_P = "#4FA3FF"
RED_P = "#FF6B3D"
ORANGE_P = "#FFA63D"
SUNC = "#FFE45C"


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



def sun(Cp, r, a, glow=1.0):
    g = VGroup()
    for k, (m, al) in enumerate(((2.2, 0.12), (1.6, 0.2), (1.25, 0.35))):
        g.add(Circle(radius=r * m, stroke_width=0, fill_color=SUNC, fill_opacity=a * al * glow).move_to(Cp))
    g.add(Circle(radius=r, stroke_color=INK, stroke_width=4, stroke_opacity=a, fill_color=SUNC, fill_opacity=a).move_to(Cp))
    return g


def eye(Cp, w, a):
    g = VGroup(Ellipse(width=w, height=w * 0.55, stroke_color=INK, stroke_width=5, stroke_opacity=a, fill_color="#FFFFFF", fill_opacity=a).move_to(Cp))
    g.add(Circle(radius=w * 0.2, stroke_width=0, fill_color="#5B3A1E", fill_opacity=a).move_to(Cp))
    g.add(Circle(radius=w * 0.09, stroke_width=0, fill_color="#000000", fill_opacity=a).move_to(Cp))
    return g


def photons(Cp, xs, xe, y0, tm, L, a, n_blue=14, n_red=8, band_x0=None, spd=0.33):
    """Light photons travelling from xs to xe along y0. Blue ones scatter sideways inside the air band (the longer the band, L, the sooner they leave);
    red/orange ones sail through. Constant structure: n_blue + n_red dots every frame."""
    rng = np.random.default_rng(5)
    band_x0 = xs + 0.25 * (xe - xs) if band_x0 is None else band_x0
    g = VGroup()
    for k in range(n_blue):
        r = rng.uniform(0.05, 0.95)
        sgn = 1 if k % 2 == 0 else -1
        u = (tm * spd + k / n_blue) % 1.0
        x = xs + (xe - xs) * u
        s_x = band_x0 + (-math.log(1 - r)) * 2.4 / max(L, 0.2)
        d = max(0.0, x - s_x)
        gone = 1.0 if d > 0 else 0.0
        g.add(Circle(radius=0.11, stroke_width=0, fill_color=BLUE_P, fill_opacity=a * max(0.0, 1 - d / 2.2)).move_to(Cp + v(x, y0 + sgn * d * (0.8 + 0.5 * math.sin(k)))))
    for k in range(n_red):
        u = (tm * spd * 0.9 + k / n_red + 0.07) % 1.0
        x = xs + (xe - xs) * u
        col = RED_P if k % 2 == 0 else ORANGE_P
        g.add(Circle(radius=0.12, stroke_width=0, fill_color=col, fill_opacity=a).move_to(Cp + v(x, y0 + 0.05 * math.sin(5 * x + tm))))
    return g


def sky_dots(Cp, a, tm, blue=1.0, red=0.0, n=46, spread=(4.4, 3.2)):
    """Scattered light filling the sky: blue dots twinkle (they are what makes the sky blue); red dots fade in near the low sun at sunset."""
    rng = np.random.default_rng(9)
    g = VGroup()
    for k in range(n):
        x, y = rng.uniform(-spread[0], spread[0]), rng.uniform(-spread[1], spread[1])
        ph = rng.uniform(0, 6.28)
        tw = 0.55 + 0.45 * math.sin(2.4 * tm + ph)
        g.add(Circle(radius=0.09, stroke_width=0, fill_color=BLUE_P, fill_opacity=a * blue * tw * 0.85).move_to(Cp + v(x, y)))
    for k in range(n // 2):
        x, y = rng.uniform(-spread[0], spread[0]), rng.uniform(-spread[1] * 0.2, spread[1] * 0.6) - 1.0
        ph = rng.uniform(0, 6.28)
        tw = 0.55 + 0.45 * math.sin(2.0 * tm + ph)
        g.add(Circle(radius=0.1, stroke_width=0, fill_color=RED_P if k % 2 else ORANGE_P, fill_opacity=a * red * tw * 0.9).move_to(Cp + v(x, y)))
    return g
