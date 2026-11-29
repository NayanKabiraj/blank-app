"""Chapter 1 (scenes 1-4): a satellite far above an Earth arc sends rings down to a phone with a blue dot; the phone never sends back; the journey promise; series part 2."""
from __future__ import annotations

from generated_animations.scenes.gps_story_doc.art import W_, earth_arc, handset, rings, satellite
from generated_animations.shared.packkit import *


def animate(ctx):
    n = 4
    B = [Beat(ctx, i, n) for i in range(n)]
    T = lambda: ctx.elapsed()

    def b0(b):
        b.t0 = 0.0
        b.card(seed=3)
        b.live(lambda a: earth_arc(b.C, a), b.t0 + 0.05, z=3)
        b.live(lambda a: satellite(b.C + v(-3.2 + 0.4 * math.sin(T() * 0.6), 1.9), 0.8, a), b.t0 + 0.1, z=5)

        def beam(a):
            u = ((T() - b.t0) * 0.6) % 1.0
            p0, p1 = b.C + v(-3.2, 1.5), b.C + v(2.6, -1.8)
            return VGroup(Line(p0, p1, color=YEL, stroke_width=3, stroke_opacity=a * 0.35), Circle(radius=0.16, stroke_width=0, fill_color=YEL, fill_opacity=a).move_to(p0 + (p1 - p0) * u))
        b.live(beam, b.t0 + 0.4, z=6)
        b.live(lambda a: handset(b.C + v(2.6, -1.6), a, 1.0, True, T()), b.t0 + 0.2, z=6)
        b.tape(vox.L(ctx, "20,000 KM ABOVE YOU", "आपसे 20,000 km ऊपर"), v(1.8, 2.0), ORANGE, 4.6, 26, -2.0, t=b.t0 + 1.0)

    def b1(b):
        b.card(seed=5, rot=-0.5)
        for k, (en, hi, col, p, r) in enumerate((("FROM ORBIT", "अंतरिक्ष से", BLUE, v(-3.4, 0.8), -2.0), ("INTO YOUR POCKET", "आपकी जेब तक", ORANGE, v(0, -0.4), 2.0), ("EINSTEIN'S FIX", "आइंस्टाइन का सुधार", RED, v(3.4, 0.8), -2.0))):
            b.tape(vox.L(ctx, en, hi), p, col, 3.6, 26, r, t=b.t0 + 0.4 + 0.8 * k)

    def b2(b):
        b.card(seed=7)
        b.live(lambda a: satellite(b.C + v(-3.0, 1.2), 0.7, a), b.t0 + 0.1, z=5)
        b.live(lambda a: rings(b.C + v(-3.0, 1.2), a, T() - b.t0), b.t0 + 0.2, z=4)
        b.live(lambda a: handset(b.C + v(3.0, -1.0), a, 1.1, True, T()), b.t0 + 0.2, z=6)

        def nope(a):
            g = VGroup(Line(b.C + v(2.4, -0.2), b.C + v(-1.6, 0.8), color=W_, stroke_width=4, stroke_opacity=a * 0.4))
            g.add(Line(b.C + v(0.2, 0.0), b.C + v(0.8, 0.6), color=RED, stroke_width=10, stroke_opacity=a), Line(b.C + v(0.2, 0.6), b.C + v(0.8, 0.0), color=RED, stroke_width=10, stroke_opacity=a))
            return g
        b.live(nope, b.t0 + 1.2, z=7)
        b.text(vox.L(ctx, "NEVER ANSWERS", "कभी जवाब नहीं"), 30, v(0, -2.1), INK, 5.0, t=b.t0 + 1.4)

    def b3(b):
        b.card(seed=9, rot=0.5)
        b.text("GPS", 90, v(-2.4, 0.4), BLUE, 3.6, t=b.t0 + 0.2)
        b.tape(vox.L(ctx, "PART 2", "भाग 2"), v(2.0, 0.9), ORANGE, 2.6, 34, -3.0, t=b.t0 + 0.6)
        b.tape(vox.L(ctx, "TWIST IN CHAPTER 5", "ट्विस्ट अध्याय 5 में"), v(1.6, -1.1), RED, 4.4, 26, 2.0, t=b.t0 + 1.2)
    b0(B[0]); b1(B[1]); b2(B[2]); b3(B[3])
