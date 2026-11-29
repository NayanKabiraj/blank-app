"""Chapter 4 (scenes 18-23): a light pulse runs 300 m in a microsecond; the blue dot jumps three pitches; why not an atomic clock in the phone; four unknowns; ground stations checking clocks; a hidden problem."""
from __future__ import annotations

from generated_animations.scenes.gps_story_doc.art import W_, clock, handset, satellite
from generated_animations.shared.packkit import *


def animate(ctx):
    n = 6
    B = [Beat(ctx, i, n) for i in range(n)]
    T = lambda: ctx.elapsed()

    def b0(b):
        b.t0 = 0.0
        b.card(seed=43)

        def pulse(a):
            f = ease((T() - b.t0 - 0.3) / 1.6)
            return VGroup(Line(b.C + v(-4.6, 0), b.C + v(4.6, 0), color=INK, stroke_width=3, stroke_opacity=a * 0.4),
                          Line(b.C + v(-4.6, 0), b.C + v(-4.6 + 9.2 * f, 0), color=YEL, stroke_width=12, stroke_opacity=a),
                          Circle(radius=0.2, stroke_width=0, fill_color=YEL, fill_opacity=a).move_to(b.C + v(-4.6 + 9.2 * f, 0)))
        b.live(pulse, b.t0 + 0.1, z=5)
        b.text(vox.L(ctx, "1 MICROSECOND", "1 माइक्रोसेकंड"), 30, v(-2.6, 1.4), INK, 5.0, t=b.t0 + 0.3)
        b.text("300 m", 54, v(2.6, -1.4), ORANGE, 3.0, t=b.t0 + 1.8)

    def b1(b):
        b.card(seed=45, rot=0.4)
        for k in range(3):
            b.put(Rectangle(width=3.0, height=1.8, stroke_color=W_, stroke_width=4, fill_color="#3E8E4E", fill_opacity=1).move_to(b.C + v(-3.2 + 3.2 * k, -0.4)), b.t0 + 0.1 + 0.2 * k, z=4, pop=0)

        def jump(a):
            f = ease((T() - b.t0 - 0.9) / 1.4)
            x = -4.4 + 8.8 * f
            return VGroup(Circle(radius=0.28, stroke_color=W_, stroke_width=4, stroke_opacity=a, fill_color="#2F80ED", fill_opacity=a).move_to(b.C + v(x, -0.4 + 1.2 * math.sin(math.pi * f))))
        b.live(jump, b.t0 + 0.4, z=6)
        b.tape(vox.L(ctx, "3 FOOTBALL PITCHES", "3 फ़ुटबॉल मैदान"), v(0, 1.8), RED, 4.4, 26, -1.5, t=b.t0 + 1.5)

    def b2(b):
        b.card(seed=47)
        b.put(RoundedRectangle(corner_radius=0.2, width=3.6, height=2.6, stroke_color=INK, stroke_width=5, fill_color="#D9DDE6", fill_opacity=1).move_to(b.C + v(-2.6, 0.1)), b.t0 + 0.2, z=4)
        b.text(vox.L(ctx, "ATOMIC CLOCK", "एटॉमिक घड़ी"), 26, v(-2.6, 0.1), INK, 3.2, t=b.t0 + 0.4)
        b.live(lambda a: handset(b.C + v(2.6, 0.1), a, 0.8, False), b.t0 + 0.4, z=5)
        b.text(vox.L(ctx, "TOO BIG", "बहुत बड़ी"), 34, v(0, -2.0), RED, 4.0, t=b.t0 + 1.2)

    def b3(b):
        b.card(seed=49, rot=-0.4)
        for k, (en, hi, col) in enumerate((("EAST-WEST", "पूर्व-पश्चिम", BLUE), ("NORTH-SOUTH", "उत्तर-दक्षिण", GREEN), ("HEIGHT", "ऊँचाई", ORANGE), ("TIME", "समय", RED))):
            b.tape(vox.L(ctx, en, hi), v(-3.9 + 2.6 * k, 0.6 * (-1) ** k), col, 2.4, 22, (-2, 2, -2, 2)[k], t=b.t0 + 0.4 + 0.6 * k)
        b.live(lambda a: clock(b.C + v(3.9, -1.7), a, T() * 3, 0.45), b.t0 + 2.0, z=6)

    def b4(b):
        b.card(seed=51)
        b.live(lambda a: satellite(b.C + v(-2.6, 1.3), 0.6, a), b.t0 + 0.1, z=5)
        b.put(VGroup(Polygon(v(-0.6, 0), v(0.6, 0), v(0, 1.0), stroke_color=INK, stroke_width=4, fill_color="#D9DDE6", fill_opacity=1), Line(v(0, 1.0), v(0, 1.6), color=INK, stroke_width=5)).move_to(b.C + v(2.6, -1.4)), b.t0 + 0.3, z=5)

        def check(a):
            u = ((T() - b.t0) * 0.7) % 1.0
            p0, p1 = b.C + v(2.6, -0.4), b.C + v(-2.6, 1.0)
            return VGroup(Line(p0, p1, color=GREEN, stroke_width=3, stroke_opacity=a * 0.4), Circle(radius=0.14, stroke_width=0, fill_color=GREEN, fill_opacity=a).move_to(p0 + (p1 - p0) * u))
        b.live(check, b.t0 + 0.6, z=6)
        b.tape(vox.L(ctx, "GROUND CHECKS", "ज़मीन से जाँच"), v(0.4, -2.1), GREEN, 3.8, 26, -1.5, t=b.t0 + 1.2)

    def b5(b):
        b.card(seed=53, rot=0.4)
        b.live(lambda a: clock(b.C + v(0, 0.3), a, T() * 2, 1.2, col="#FFE9A8"), b.t0 + 0.1, z=5)
        b.live(lambda a: ctx.text("?", 90, RED, 1.0, "BOLD").move_to(b.C + v(2.4, 1.0 + 0.2 * math.sin(T() * 3))).set_opacity(a), b.t0 + 0.8, z=6)
        b.tape(vox.L(ctx, "A HIDDEN PROBLEM", "छुपी समस्या"), v(0, -2.0), RED, 4.0, 28, -1.5, t=b.t0 + 1.2)
    b0(B[0]); b1(B[1]); b2(B[2]); b3(B[3]); b4(B[4]); b5(B[5])
