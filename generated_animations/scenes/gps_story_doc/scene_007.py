"""Chapter 7 (scenes 36-40): a plane's route bends off course and a dotted 'open to all' line spreads across a globe; a blurred dot sharpens from 45 m to 6 m in May 2000; GPS time ticking into a bank, a grid and a tower; the three-part recap; the closing question."""
from __future__ import annotations

from generated_animations.scenes.gps_story_doc.art import W_, clock, handset, satellite
from generated_animations.shared.packkit import *


def animate(ctx):
    n = 5
    B = [Beat(ctx, i, n) for i in range(n)]
    T = lambda: ctx.elapsed()

    def b0(b):
        b.t0 = 0.0
        b.card(seed=91)

        def globe(a):
            tm = T() - b.t0
            g = VGroup(Circle(radius=2.0, stroke_color=INK, stroke_width=5, stroke_opacity=a, fill_color="#3E8EDB", fill_opacity=a).move_to(b.C + v(-2.4, 0)))
            for k in range(8):
                ang = k * math.pi / 4 + tm * 0.3
                r = 2.0 * min(1, ease((tm - 1.0) / 1.8))
                g.add(Circle(radius=0.1, stroke_width=0, fill_color=YEL, fill_opacity=a).move_to(b.C + v(-2.4 + r * math.cos(ang), r * math.sin(ang))))
            return g
        b.live(globe, b.t0 + 0.1, z=5)
        b.tape("1983", v(2.6, 1.4), RED, 2.4, 34, -2.0, t=b.t0 + 0.5)
        b.tape(vox.L(ctx, "PROMISED TO EVERYONE", "सबके लिए वादा"), v(2.4, -0.8), GREEN, 4.4, 24, 2.0, t=b.t0 + 1.6)

    def b1(b):
        b.card(seed=93, rot=-0.4)

        def sharpen(a):
            f = ease((T() - b.t0 - 1.0) / 1.4)
            r = 2.2 - 1.9 * f
            return VGroup(Circle(radius=r, stroke_color=BLUE, stroke_width=4, stroke_opacity=a, fill_color="#7FB8FF", fill_opacity=a * 0.3).move_to(b.C + v(-1.6, 0)),
                          Circle(radius=0.14, stroke_width=0, fill_color="#2F80ED", fill_opacity=a).move_to(b.C + v(-1.6, 0)))
        b.live(sharpen, b.t0 + 0.1, z=5)
        b.text("45 m", 44, v(2.6, 1.0), RED, 2.6, t=b.t0 + 0.3)
        b.text("6 m", 54, v(2.6, -0.8), GREEN, 2.6, t=b.t0 + 2.2)
        b.tape(vox.L(ctx, "MAY 2000", "मई 2000"), v(0.6, -2.1), ORANGE, 2.8, 26, -2.0, t=b.t0 + 1.0)

    def b2(b):
        b.card(seed=95)
        b.live(lambda a: clock(b.C + v(-3.8, 0.3), a, T() * 3, 0.8, col="#FFE9A8"), b.t0 + 0.1, z=5)
        for k, (en, hi, col) in enumerate((("BANKS", "बैंक", BLUE), ("POWER GRIDS", "बिजली ग्रिड", ORANGE), ("PHONE NETWORKS", "मोबाइल नेटवर्क", GREEN))):
            b.tape(vox.L(ctx, en, hi), v(1.6, 1.4 - 1.3 * k), col, 4.0, 24, (-2, 2, -2)[k], t=b.t0 + 0.6 + 0.6 * k)

        def ticks(a):
            g = VGroup()
            for k in range(3):
                u = ((T() - b.t0) * 0.8 + k / 3) % 1.0
                g.add(Circle(radius=0.1, stroke_width=0, fill_color=YEL, fill_opacity=a).move_to(b.C + v(-2.8 + 2.4 * u, 0.3 + (1.1 - 1.3 * k) * u)))
            return g
        b.live(ticks, b.t0 + 0.8, z=6)

    def b3(b):
        b.card(seed=97, rot=0.4)
        b.live(lambda a: clock(b.C + v(-3.6, 0.3), a, T() * 2, 0.8, col="#FFE9A8"), b.t0 + 0.2, z=5)
        b.live(lambda a: VGroup(*[Circle(radius=0.5 + 0.35 * k, stroke_color=BLUE, stroke_width=4, stroke_opacity=a).move_to(b.C + v(0, 0.3)) for k in range(3)]), b.t0 + 0.8, z=5)
        b.text("E = mc²", 40, v(3.6, 0.3), INK, 2.6, t=b.t0 + 1.4)
        b.live(lambda a: handset(b.C + v(0, -1.9), a, 0.7, True, T()), b.t0 + 1.8, z=6)

    def b4(b):
        b.card(seed=99, rot=-0.4)
        for k, (en, hi, col) in enumerate((("CLOCKS", "घड़ियाँ", BLUE), ("SPHERES", "गोले", GREEN), ("EINSTEIN", "आइंस्टाइन", RED))):
            b.tape(vox.L(ctx, en, hi), v(-3.6 + 3.6 * k, 0.6), col, 3.0, 30, (-3, 3, -3)[k], t=b.t0 + 0.3 + 0.5 * k)
        b.tape(vox.L(ctx, "TELL ME BELOW", "नीचे बताइए"), v(0, -1.6), ORANGE, 4.0, 28, -1.5, t=b.t0 + 1.8)
    b0(B[0]); b1(B[1]); b2(B[2]); b3(B[3]); b4(B[4])
