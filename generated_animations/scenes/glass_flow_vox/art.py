"""Drawings for the glass pack: a window with a thick bottom strip, a spinning crown-glass disc, time bars, atoms."""
from __future__ import annotations

from generated_animations.shared.packkit import *
from generated_animations.shared.packkit import campath
from manim import Arc

W_ = "#FFFFFF"
GLASS = "#BFEFE8"
WOOD = "#6B4A2B"
THICK = "#FF9F43"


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



def old_window(C, w, h, a, strip=0.1, flip=0.0):
    """A window frame with a pane. The pane has a thick orange strip along one edge; flip (radians) rotates the pane about its centre (0 = thick edge on TOP, pi = thick edge at the BOTTOM)."""
    g = VGroup(RoundedRectangle(corner_radius=0.12, width=w + 0.5, height=h + 0.5, stroke_color=WOOD, stroke_width=12, stroke_opacity=a, fill_color="#8FB8C8", fill_opacity=a * 0.0).move_to(C))
    pane = VGroup(Rectangle(width=w, height=h, stroke_color=INK, stroke_width=3, stroke_opacity=a, fill_color=GLASS, fill_opacity=a * 0.85).move_to(C))
    pane.add(Rectangle(width=w, height=strip, stroke_width=0, fill_color=THICK, fill_opacity=a * 0.9).move_to(C + v(0, h / 2 - strip / 2)))
    pane.rotate(flip, about_point=C)
    g.add(pane)
    return g


def disc(Dc, r, tm, a, spin=1.0):
    """A crown-glass disc: thick bulls-eye in the middle (darker), thinner towards the rim, spokes that turn."""
    g = VGroup(Circle(radius=r, stroke_color=INK, stroke_width=5, stroke_opacity=a, fill_color=GLASS, fill_opacity=a * 0.35).move_to(Dc))
    g.add(Circle(radius=r * 0.62, stroke_width=0, fill_color=GLASS, fill_opacity=a * 0.35).move_to(Dc))
    g.add(Circle(radius=r * 0.24, stroke_width=0, fill_color=THICK, fill_opacity=a * 0.8).move_to(Dc))
    for k in range(8):
        ang = spin * tm * 2.4 + k * math.pi / 4
        g.add(Line(Dc + v(r * 0.3 * math.cos(ang), r * 0.3 * math.sin(ang)), Dc + v(r * 0.97 * math.cos(ang), r * 0.97 * math.sin(ang)), color="#5FA8A0", stroke_width=3, stroke_opacity=a * 0.7))
    return g


def atoms(Cc, a, tm, nx=6, ny=4, gap=0.62, frozen=1.0):
    """A block of atoms: jittered but locked in place (an amorphous solid) - the jitter is tiny and never travels."""
    rng = np.random.default_rng(11)
    g = VGroup()
    for i in range(nx):
        for j in range(ny):
            ox, oy = rng.uniform(-0.18, 0.18), rng.uniform(-0.18, 0.18)
            sh = 0.03 * math.sin(9 * tm + 2.1 * i + 3.3 * j)
            g.add(Circle(radius=0.17, stroke_color=INK, stroke_width=3, stroke_opacity=a, fill_color="#8CD1FF", fill_opacity=a).move_to(Cc + v((i - (nx - 1) / 2) * gap + ox + sh, (j - (ny - 1) / 2) * gap + oy)))
    return g
