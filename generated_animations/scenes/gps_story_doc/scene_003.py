"""Chapter 3 (scenes 12-17): two clock faces show 'sent' and 'arrived', the gap becomes a distance; one sphere around a satellite; three friends shouting distances; spheres narrowing to a circle and two points; 'why a fourth?'; cheap phone clock versus the satellite's atomic clock."""
from __future__ import annotations

from generated_animations.scenes.gps_story_doc.art import W_, clock, handset, satellite
from generated_animations.shared.packkit import *


def animate(ctx):
    n = 6
    B = [Beat(ctx, i, n) for i in range(n)]
    T = lambda: ctx.elapsed()

    def b0(b):
        b.t0 = 0.0
        b.card(seed=31)
        b.live(lambda a: clock(b.C + v(-3.8, 0.6), a, 0.0, 0.8), b.t0 + 0.1, z=5)
        b.live(lambda a: clock(b.C + v(-1.6, 0.6), a, min(T() - b.t0, 2.0) * 1.5, 0.8), b.t0 + 0.4, z=5)
        b.text(vox.L(ctx, "SENT", "भेजा"), 26, v(-3.8, -0.6), INK, 2.0, t=b.t0 + 0.3)
        b.text(vox.L(ctx, "ARRIVED", "पहुँचा"), 26, v(-1.6, -0.6), INK, 2.0, t=b.t0 + 0.6)
        b.live(lambda a: Line(b.C + v(0.6, 0.6), b.C + v(0.6 + 4.2 * ease((T() - b.t0 - 1.0) / 1.2), 0.6), color=ORANGE, stroke_width=12, stroke_opacity=a), b.t0 + 1.0, z=5)
        b.tape(vox.L(ctx, "GAP = DISTANCE", "फ़र्क़ = दूरी"), v(2.6, -1.4), BLUE, 3.8, 28, -2.0, t=b.t0 + 1.6)

    def b1(b):
        b.card(seed=33, rot=0.4)
        b.live(lambda a: satellite(b.C + v(0, 0.2), 0.6, a), b.t0 + 0.1, z=6)

        def sphere(a):
            r = 0.6 + 1.9 * ease((T() - b.t0 - 0.3) / 1.4)
            return VGroup(Circle(radius=r, stroke_color=BLUE, stroke_width=6, stroke_opacity=a, fill_color="#7FB8FF", fill_opacity=a * 0.15).move_to(b.C + v(0, 0.2)),
                          Ellipse(width=2 * r, height=0.5 * r, stroke_color=BLUE, stroke_width=3, stroke_opacity=a * 0.5).move_to(b.C + v(0, 0.2)))
        b.live(sphere, b.t0 + 0.2, z=4)
        b.tape(vox.L(ctx, "YOU ARE SOMEWHERE HERE", "आप यहीं कहीं हैं"), v(0, -2.1), ORANGE, 5.0, 26, -1.5, t=b.t0 + 1.4)

    def b2(b):
        b.card(seed=35)
        pts = (v(-3.6, 1.2), v(3.4, 1.4), v(0.2, -1.8))
        for k, p in enumerate(pts):
            b.live(lambda a, p=p: figure(0.6).set_opacity(a).move_to(b.C + p), b.t0 + 0.2 + 0.3 * k, z=6)
        def circles(a):
            g = VGroup()
            for k, (p, r) in enumerate(zip(pts, (3.3, 3.5, 2.7))):
                rr = r * ease((T() - b.t0 - 0.8 - 0.4 * k) / 1.0)
                g.add(Circle(radius=max(0.01, rr), stroke_color=(BLUE, ORANGE, GREEN)[k], stroke_width=4, stroke_opacity=a * 0.8).move_to(b.C + p))
            g.add(Circle(radius=0.2, stroke_width=0, fill_color=RED, fill_opacity=a * ease((T() - b.t0 - 2.4) / 0.5)).move_to(b.C + v(-0.1, 0.9)))
            return g
        b.live(circles, b.t0 + 0.8, z=5)

    def b3(b):
        b.card(seed=37, rot=-0.4)

        def narrow(a):
            tm = T() - b.t0
            f = ease((tm - 0.3) / 2.4)
            g = VGroup(Circle(radius=2.0, stroke_color=BLUE, stroke_width=5, stroke_opacity=a).move_to(b.C + v(-1.0, 0)),
                       Circle(radius=2.0, stroke_color=ORANGE, stroke_width=5, stroke_opacity=a * min(1, f * 3)).move_to(b.C + v(1.0, 0)))
            g.add(Ellipse(width=0.6, height=3.4, stroke_color=GREEN, stroke_width=8, stroke_opacity=a * min(1, max(0, f * 3 - 1))).move_to(b.C))
            for y in (1.2, -1.2):
                g.add(Circle(radius=0.2, stroke_width=0, fill_color=RED, fill_opacity=a * max(0, f * 3 - 2)).move_to(b.C + v(0, y)))
            return g
        b.live(narrow, b.t0 + 0.1, z=5)
        b.tape(vox.L(ctx, "2 POINTS LEFT", "बस 2 बिंदु"), v(3.6, -1.8), RED, 3.4, 28, 2.0, t=b.t0 + 2.2)

    def b4(b):
        b.card(seed=39)
        b.live(lambda a: VGroup(*[satellite(b.C + v(x, 1.2), 0.45, a) for x in (-4.2, -1.4, 1.4)]), b.t0 + 0.1, z=5)
        b.live(lambda a: satellite(b.C + v(4.2, 1.2 + 0.3 * math.sin(T() * 3)), 0.45, a), b.t0 + 0.6, z=5)
        b.text("4?", 80, v(4.2, -1.0), RED, 2.0, t=b.t0 + 0.9)

    def b5(b):
        b.card(seed=41, rot=0.4)
        b.live(lambda a: clock(b.C + v(-2.8, 0.3), a, T() * 2, 1.1, col="#FFE9A8"), b.t0 + 0.1, z=5)

        def wobbly(a):
            tm = T() - b.t0
            return clock(b.C + v(2.8, 0.3), a, tm * 2 + 0.6 * math.sin(tm * 7), 0.7)
        b.live(wobbly, b.t0 + 0.3, z=5)
        b.text(vox.L(ctx, "ATOMIC", "एटॉमिक"), 28, v(-2.8, -1.6), INK, 3.0, t=b.t0 + 0.4)
        b.text(vox.L(ctx, "YOUR PHONE", "आपका फ़ोन"), 28, v(2.8, -1.6), INK, 3.0, t=b.t0 + 0.6)
        b.tape(vox.L(ctx, "4TH SIGNAL FIXES IT", "चौथा सिग्नल ठीक करता है"), v(0, 1.9), GREEN, 5.0, 26, -1.5, t=b.t0 + 1.4)
    b0(B[0]); b1(B[1]); b2(B[2]); b3(B[3]); b4(B[4]); b5(B[5])
