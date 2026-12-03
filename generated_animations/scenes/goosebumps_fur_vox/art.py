"""Drawings for the goosebumps pack: skin bumps, a hair-and-muscle cross section, a furry animal, trigger icons."""
from __future__ import annotations

from generated_animations.shared.packkit import *
from generated_animations.shared.packkit import campath

W_ = "#FFFFFF"
SKIN = "#F2C9A0"
SKIN2 = "#E8A878"
MUSC = "#E0603A"
FUR = "#8A5A33"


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



def bumps(Cp, w, h, tm, a, amp=1.0, nx=7, ny=5):
    """A patch of skin seen from above; every bump swells and shrinks (goosebumps)."""
    g = VGroup(RoundedRectangle(corner_radius=0.5, width=w, height=h, stroke_color=INK, stroke_width=5, stroke_opacity=a, fill_color=SKIN, fill_opacity=a).move_to(Cp))
    for i in range(nx):
        for j in range(ny):
            x = (i - (nx - 1) / 2) * (w - 0.9) / (nx - 1)
            y = (j - (ny - 1) / 2) * (h - 0.9) / (ny - 1)
            r = 0.14 + 0.1 * amp * (0.5 + 0.5 * math.sin(3.2 * tm + 1.7 * i + 2.3 * j))
            g.add(Circle(radius=r, stroke_color=SKIN2, stroke_width=3, stroke_opacity=a, fill_color="#F7D9B8", fill_opacity=a).move_to(Cp + v(x, y)))
            g.add(Line(Cp + v(x, y + r * 0.6), Cp + v(x + 0.02, y + r * 0.6 + 0.12 * amp * (0.5 + 0.5 * math.sin(3.2 * tm + 1.7 * i + 2.3 * j))), color=INK, stroke_width=2, stroke_opacity=a))
    return g


def cross(Cp, tight, a):
    """Skin in cross section: skin surface at the top, one hair in its follicle and the tiny muscle (orange) that tilts it.
    tight 0 = relaxed (hair lies slanted, skin flat), 1 = muscle tight (hair upright, skin bump above the root)."""
    top = Cp[1] + 1.0
    g = VGroup(Rectangle(width=7.0, height=1.0, stroke_width=0, fill_color=SKIN, fill_opacity=a).move_to(v(Cp[0], top - 0.5)))
    g.add(Rectangle(width=7.0, height=2.4, stroke_width=0, fill_color=SKIN2, fill_opacity=a).move_to(v(Cp[0], top - 2.2)))
    g.add(Line(v(Cp[0] - 3.5, top), v(Cp[0] + 3.5, top), color=INK, stroke_width=5, stroke_opacity=a))
    root = v(Cp[0] + 0.4, top - 1.9)
    th = (1 - tight) * 1.15
    tip = root + v(2.6 * math.sin(th), 2.6 * math.cos(th))
    g.add(Line(root, tip, color="#3B2A1E", stroke_width=9, stroke_opacity=a))
    g.add(Ellipse(width=1.3, height=0.5 * tight + 0.01, stroke_width=0, fill_color=SKIN, fill_opacity=a * (tight > 0.02)).move_to(v(Cp[0] + 0.4, top + 0.12 * tight)))
    ax = Cp[0] - 2.4 + 0.9 * tight
    g.add(Line(v(ax, top - 0.35), root + v(0.0, 0.55), color=MUSC, stroke_width=22 - 6 * tight, stroke_opacity=a))
    g.add(Circle(radius=0.3, stroke_width=0, fill_color="#5B2A1A", fill_opacity=a).move_to(root))
    return g


def furry(Cp, s, stand, a):
    """A furry four-legged animal in profile with fur lines that stand up (stand 0..1) and warm-air dots caught in the fur."""
    g = VGroup()
    rng = np.random.default_rng(2)
    for k in range(34):
        ang = k / 34 * 2 * math.pi
        ex, ey = 1.9 * s * math.cos(ang), 1.1 * s * math.sin(ang)
        L = (0.12 + 0.55 * stand) * s * (0.7 + 0.3 * rng.uniform())
        g.add(Line(Cp + v(ex, ey), Cp + v(ex * (1 + L / (1.9 * s)) , ey * (1 + L / (1.1 * s))), color=FUR, stroke_width=4, stroke_opacity=a))
    g.add(Ellipse(width=3.8 * s, height=2.2 * s, stroke_color=INK, stroke_width=5, stroke_opacity=a, fill_color=FUR, fill_opacity=a).move_to(Cp))
    g.add(Circle(radius=0.75 * s, stroke_color=INK, stroke_width=5, stroke_opacity=a, fill_color=FUR, fill_opacity=a).move_to(Cp + v(2.2 * s, 0.5 * s)))
    g.add(Circle(radius=0.1 * s, stroke_width=0, fill_color=W_, fill_opacity=a).move_to(Cp + v(2.45 * s, 0.7 * s)))
    for dx in (-1.1, 1.0):
        g.add(Rectangle(width=0.4 * s, height=0.9 * s, stroke_width=0, fill_color=FUR, fill_opacity=a).move_to(Cp + v(dx * s, -1.3 * s)))
    for k in range(10):
        ang = k / 10 * 2 * math.pi
        g.add(Circle(radius=0.08, stroke_width=0, fill_color="#FFB27A", fill_opacity=a * stand * 0.9).move_to(Cp + v(2.3 * s * math.cos(ang) * 0.85, 1.3 * s * math.sin(ang) * 0.85)))
    return g


def human_arm(Cp, a, hairs=7):
    g = VGroup(RoundedRectangle(corner_radius=0.7, width=5.2, height=2.2, stroke_color=INK, stroke_width=5, stroke_opacity=a, fill_color=SKIN, fill_opacity=a).move_to(Cp))
    for k in range(hairs):
        x = -2.0 + 4.0 * k / (hairs - 1)
        g.add(Line(Cp + v(x, 0.7 - 0.3 * (k % 2)), Cp + v(x + 0.2, 1.2 - 0.3 * (k % 2)), color="#3B2A1E", stroke_width=3, stroke_opacity=a))
    return g


def snowflake(Cp, r, a):
    g = VGroup()
    for k in range(3):
        ang = k * math.pi / 3
        g.add(Line(Cp + v(-r * math.cos(ang), -r * math.sin(ang)), Cp + v(r * math.cos(ang), r * math.sin(ang)), color="#BFE3FF", stroke_width=7, stroke_opacity=a))
    return g


def ghost(Cp, r, a):
    g = VGroup(Circle(radius=r, stroke_color=INK, stroke_width=4, stroke_opacity=a, fill_color="#F2F2FF", fill_opacity=a).move_to(Cp + v(0, 0.2 * r)))
    g.add(Rectangle(width=2 * r, height=r * 1.1, stroke_width=0, fill_color="#F2F2FF", fill_opacity=a).move_to(Cp + v(0, -0.35 * r)))
    for dx in (-0.35, 0.35):
        g.add(Circle(radius=0.12 * r, stroke_width=0, fill_color=INK, fill_opacity=a).move_to(Cp + v(dx * r, 0.3 * r)))
    return g


def note(Cp, r, a):
    return VGroup(Circle(radius=r * 0.45, stroke_width=0, fill_color="#FFE45C", fill_opacity=a).move_to(Cp + v(-0.2 * r, -0.6 * r)),
                  Line(Cp + v(0.2 * r, -0.6 * r), Cp + v(0.2 * r, 0.9 * r), color="#FFE45C", stroke_width=7, stroke_opacity=a),
                  Line(Cp + v(0.2 * r, 0.9 * r), Cp + v(0.8 * r, 0.5 * r), color="#FFE45C", stroke_width=7, stroke_opacity=a))
