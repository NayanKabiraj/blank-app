"""Chapter 5 (scenes 24-29): two clocks, one on the ground and one in orbit, the orbit clock pulling ahead; +45 / -7 = +38 bars; the quiz; a map pin drifting 10 km; clocks tuned slow before launch; relativity in your pocket."""
from __future__ import annotations

from generated_animations.scenes.gps_story_doc.art import W_, clock, earth_arc, handset, satellite
from generated_animations.shared.packkit import *


def animate(ctx):
    n = 6
    B = [Beat(ctx, i, n) for i in range(n)]
    T = lambda: ctx.elapsed()

    def b0(b):
        b.t0 = 0.0
        b.card(seed=55)
        b.live(lambda a: earth_arc(b.C, a, -1.8, 9.0), b.t0 + 0.05, z=3)
        b.live(lambda a: clock(b.C + v(-2.6, -1.0), a, (T() - b.t0) * 2, 0.7), b.t0 + 0.2, z=5)
        b.live(lambda a: clock(b.C + v(2.6, 1.4), a, (T() - b.t0) * 2.6, 0.7, col="#FFE9A8"), b.t0 + 0.2, z=5)
        b.text(vox.L(ctx, "WEAKER GRAVITY = FASTER", "कम गुरुत्व = तेज़"), 28, v(1.0, -0.2), INK, 6.0, t=b.t0 + 1.0)

    def b1(b):
        b.card(seed=57, rot=-0.4)

        def bars(a):
            g = VGroup()
            for k, (val, col, en) in enumerate(((45, GREEN, "+45"), (7, RED, "-7"), (38, BLUE, "+38"))):
                w = 8.0 * val / 45 * ease((T() - b.t0 - 0.3 - 0.6 * k) / 0.8)
                g.add(Rectangle(width=max(0.02, w), height=0.6, stroke_width=0, fill_color=col, fill_opacity=a).move_to(b.C + v(-4.2 + w / 2, 1.2 - 1.1 * k)))
            return g
        b.live(bars, b.t0 + 0.2, z=5)
        b.text(vox.L(ctx, "MICROSECONDS A DAY", "रोज़ माइक्रोसेकंड"), 26, v(0, -2.1), INK, 6.0, t=b.t0 + 0.5)
        b.text("+38", 48, v(4.4, -1.0), BLUE, 2.0, t=b.t0 + 2.0)

    def b2(b):
        b.card(seed=59)
        for k, (en, hi) in enumerate((("NOTHING", "कुछ नहीं"), ("A FEW METRES", "कुछ मीटर"), ("10 KM A DAY", "रोज़ 10 km"))):
            b.tape(vox.L(ctx, en, hi), v(-3.4 + 3.4 * k, 0.2), (BLUE, ORANGE, RED)[k], 3.0, 26, (-2, 2, -2)[k], t=b.t0 + 0.4 + 0.5 * k)
        b.text("?", 90, v(0, 1.9), RED, 1.0, t=b.t0 + 1.8)

    def b3(b):
        b.card(seed=61, rot=0.4)
        for k in range(6):
            b.put(Line(b.C + v(-5.0, -2.0 + 0.8 * k), b.C + v(5.0, -2.0 + 0.8 * k), color="#C9C2B0", stroke_width=3), b.t0 + 0.05, z=3, pop=0)

        def drift(a):
            f = ease((T() - b.t0 - 0.5) / 2.6)
            p = b.C + v(-3.6 + 7.2 * f, -0.6 + 0.8 * math.sin(f * 3))
            return VGroup(Circle(radius=0.3, stroke_color=W_, stroke_width=4, stroke_opacity=a, fill_color="#2F80ED", fill_opacity=a).move_to(p),
                          Line(b.C + v(-3.6, -0.6), p, color=RED, stroke_width=4, stroke_opacity=a * 0.7))
        b.live(drift, b.t0 + 0.2, z=6)
        b.text("10 km", 60, v(0, 1.8), RED, 3.0, t=b.t0 + 1.8)

    def b4(b):
        b.card(seed=63)
        b.live(lambda a: clock(b.C + v(-3.2, -0.4), a, (T() - b.t0) * 1.6, 0.8, col="#FFE9A8"), b.t0 + 0.1, z=5)

        def launch(a):
            f = ease((T() - b.t0 - 1.0) / 1.6)
            return VGroup(satellite(b.C + v(1.0 + 2.4 * f, -1.2 + 2.6 * f), 0.6, a))
        b.live(launch, b.t0 + 0.3, z=5)
        b.tape(vox.L(ctx, "TUNED SLOW ON THE GROUND", "ज़मीन पर धीमा सेट"), v(-1.6, 1.8), ORANGE, 5.2, 24, -2.0, t=b.t0 + 0.5)
        b.tape(vox.L(ctx, "PERFECT IN ORBIT", "अंतरिक्ष में सही"), v(2.4, -2.0), GREEN, 4.0, 26, 2.0, t=b.t0 + 2.2)

    def b5(b):
        b.card(seed=65, rot=-0.4)
        b.live(lambda a: handset(b.C + v(0, 0.1), a, 1.6, True, T()), b.t0 + 0.1, z=5)
        b.text("E = mc²", 40, v(-3.4, 1.4), INK, 3.0, t=b.t0 + 0.6)
        b.tape(vox.L(ctx, "RELATIVITY IN YOUR POCKET", "जेब में रिलेटिविटी"), v(1.6, -2.0), BLUE, 5.6, 24, -1.5, t=b.t0 + 1.2)
    b0(B[0]); b1(B[1]); b2(B[2]); b3(B[3]); b4(B[4]); b5(B[5])
