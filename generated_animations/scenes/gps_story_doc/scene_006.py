"""Chapter 6 (scenes 30-35): a progress bar crawling for 12.5 minutes; the dot appearing at once; data arriving over the internet; four constellations' satellites joining the sky; more satellites = steadier dot; Wi-Fi and towers when the sky is hidden."""
from __future__ import annotations

from generated_animations.scenes.gps_story_doc.art import W_, handset, rings, satellite
from generated_animations.shared.packkit import *


def animate(ctx):
    n = 6
    B = [Beat(ctx, i, n) for i in range(n)]
    T = lambda: ctx.elapsed()

    def b0(b):
        b.t0 = 0.0
        b.card(seed=71)
        b.put(RoundedRectangle(corner_radius=0.2, width=8.4, height=0.7, stroke_color=INK, stroke_width=5, fill_color=W_, fill_opacity=1).move_to(b.C + v(0, 0.2)), b.t0 + 0.1, z=4)
        b.live(lambda a: Rectangle(width=max(0.02, 8.0 * min(1, (T() - b.t0) / 30.0)), height=0.5, stroke_width=0, fill_color=ORANGE, fill_opacity=a).move_to(b.C + v(-4.0 + 4.0 * min(1, (T() - b.t0) / 30.0), 0.2)), b.t0 + 0.2, z=5)
        b.text("12.5 min", 54, v(0, 1.7), INK, 3.0, t=b.t0 + 0.6)

    def b1(b):
        b.card(seed=73, rot=0.4)
        b.live(lambda a: handset(b.C + v(0, 0.1), a, 1.6, (T() - b.t0) > 1.2, T()), b.t0 + 0.1, z=5)
        b.tape(vox.L(ctx, "NO WAITING", "इंतज़ार नहीं"), v(3.2, 1.4), GREEN, 3.4, 28, -2.0, t=b.t0 + 1.2)

    def b2(b):
        b.card(seed=75)
        b.put(VGroup(*[Circle(radius=r, stroke_color=BLUE, stroke_width=5).move_to(b.C + v(-3.6, -0.4 + r * 0.6)) for r in (0.3, 0.6, 0.9)]), b.t0 + 0.2, z=4)

        def data(a):
            g = VGroup(handset(b.C + v(3.4, -0.2), a, 1.2, (T() - b.t0) > 2.0, T()))
            for k in range(5):
                u = ((T() - b.t0) * 0.8 + k / 5) % 1.0
                g.add(Rectangle(width=0.35, height=0.25, stroke_width=0, fill_color=ORANGE, fill_opacity=a).move_to(b.C + v(-3.0 + 5.8 * u, 0.4 + 0.5 * math.sin(u * math.pi))))
            return g
        b.live(data, b.t0 + 0.3, z=5)
        b.tape(vox.L(ctx, "ORBITS BY INTERNET", "इंटरनेट से कक्षा डेटा"), v(0, 1.9), BLUE, 4.6, 26, -1.5, t=b.t0 + 0.9)

    def b3(b):
        b.card(seed=77, rot=-0.4)
        for k, (name, col) in enumerate((("GPS", BLUE), ("GALILEO", GREEN), ("GLONASS", RED), ("NavIC", ORANGE))):
            b.live(lambda a, k=k, col=col: VGroup(satellite(b.C + v(-3.9 + 2.6 * k, 1.0 + 0.2 * math.sin(T() * 1.5 + k)), 0.45, a),
                                                   Circle(radius=0.75, stroke_color=col, stroke_width=4, stroke_opacity=a).move_to(b.C + v(-3.9 + 2.6 * k, 1.0 + 0.2 * math.sin(T() * 1.5 + k)))), b.t0 + 0.3 + 0.6 * k, z=5)
            b.tape(name, v(-3.9 + 2.6 * k, -1.2), col, 2.3, 22, (-2, 2, -2, 2)[k], t=b.t0 + 0.5 + 0.6 * k)

    def b4(b):
        b.card(seed=79)

        def steady(a):
            tm = T() - b.t0
            jit = max(0.0, 1.0 - tm / 2.5)
            return VGroup(handset(b.C + v(0, 0), a, 1.8, False),
                          Circle(radius=0.2, stroke_color=W_, stroke_width=3, stroke_opacity=a, fill_color="#2F80ED", fill_opacity=a).move_to(b.C + v(0.25 * jit * math.sin(tm * 11), 0.25 * jit * math.cos(tm * 13))))
        b.live(steady, b.t0 + 0.1, z=5)
        b.tape(vox.L(ctx, "MORE SATELLITES = STEADIER", "ज़्यादा सैटेलाइट = स्थिर"), v(0, -2.1), GREEN, 5.6, 24, -1.5, t=b.t0 + 1.0)

    def b5(b):
        b.card(seed=81, rot=0.4)
        b.put(Rectangle(width=9.6, height=1.0, stroke_color=INK, stroke_width=4, fill_color="#8A7F6A", fill_opacity=1).move_to(b.C + v(0, 2.0)), b.t0 + 0.1, z=4)
        b.live(lambda a: rings(b.C + v(-3.0, -0.6), a, T() - b.t0, 3, 1.6, BLUE), b.t0 + 0.3, z=4)
        b.live(lambda a: rings(b.C + v(3.4, -0.4), a, T() - b.t0 + 0.4, 3, 1.6, GREEN), b.t0 + 0.5, z=4)
        b.live(lambda a: handset(b.C + v(0.2, -0.8), a, 1.0, True, T()), b.t0 + 0.2, z=6)
        b.tape(vox.L(ctx, "WI-FI + TOWERS", "वाई-फ़ाई + टावर"), v(0, 0.9), ORANGE, 3.8, 26, 2.0, t=b.t0 + 1.0)
    b0(B[0]); b1(B[1]); b2(B[2]); b3(B[3]); b4(B[4]); b5(B[5])
