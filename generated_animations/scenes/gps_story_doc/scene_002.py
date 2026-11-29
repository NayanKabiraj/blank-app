"""Chapter 2 (scenes 5-11): satellites climbing to 20,000 km; the message (who/where/when) stamps out; six orbit rings turning; satellites always over the horizon; 'you are invisible'; time becomes distance; a signal racing at light speed."""
from __future__ import annotations

from generated_animations.scenes.gps_story_doc.art import W_, clock, earth_arc, handset, rings, satellite
from generated_animations.shared.packkit import *


def animate(ctx):
    n = 7
    B = [Beat(ctx, i, n) for i in range(n)]
    T = lambda: ctx.elapsed()

    def b0(b):
        b.t0 = 0.0
        b.card(seed=11)
        b.live(lambda a: earth_arc(b.C, a, -2.4, 5.0), b.t0 + 0.05, z=3)

        def climb(a):
            f = ease((T() - b.t0) / 2.0)
            return VGroup(satellite(b.C + v(0, -1.6 + 3.4 * f), 0.7, a), Line(b.C + v(-4.6, -2.2), b.C + v(-4.6, -2.2 + 4.2 * f), color=ORANGE, stroke_width=6, stroke_opacity=a))
        b.live(climb, b.t0 + 0.1, z=5)
        b.text("20,000 km", 40, v(-2.8, 2.0), INK, 4.0, t=b.t0 + 1.8)

    def b1(b):
        b.card(seed=13, rot=-0.4)
        b.live(lambda a: satellite(b.C + v(-3.6, 0.6), 0.8, a), b.t0 + 0.1, z=5)
        b.live(lambda a: clock(b.C + v(-3.6, -1.2), a, T() * 4), b.t0 + 0.3, z=5)
        for k, (en, hi) in enumerate((("WHO I AM", "मैं कौन हूँ"), ("WHERE I AM", "मैं कहाँ हूँ"), ("THE EXACT TIME", "ठीक समय"))):
            b.tape(vox.L(ctx, en, hi), v(1.6, 1.4 - 1.2 * k), (BLUE, ORANGE, GREEN)[k], 4.0, 26, (-2, 2, -2)[k], t=b.t0 + 0.6 + 0.9 * k)

    def b2(b):
        b.card(seed=15)

        def orbits(a):
            tm = T() - b.t0
            g = VGroup(Circle(radius=0.9, stroke_color=INK, stroke_width=4, stroke_opacity=a, fill_color="#3E8E4E", fill_opacity=a).move_to(b.C))
            for k in range(6):
                rot = k * math.pi / 6
                e = Ellipse(width=6.6, height=1.6, stroke_color="#7FB8FF", stroke_width=3, stroke_opacity=a * 0.7).move_to(b.C).rotate(rot)
                ang = tm * 0.9 + k
                p = b.C + v(3.3 * math.cos(ang) * math.cos(rot) - 0.8 * math.sin(ang) * math.sin(rot), 3.3 * math.cos(ang) * math.sin(rot) + 0.8 * math.sin(ang) * math.cos(rot))
                g.add(e, Circle(radius=0.12, stroke_width=0, fill_color=YEL, fill_opacity=a).move_to(p))
            return g
        b.live(orbits, b.t0 + 0.1, z=5)
        b.tape(vox.L(ctx, "6 RINGS, TWICE A DAY", "6 घेरे, दिन में दो बार"), v(0, -2.1), BLUE, 4.6, 26, -1.5, t=b.t0 + 1.0)

    def b3(b):
        b.card(seed=17, rot=0.4)
        b.live(lambda a: earth_arc(b.C, a, -1.6, 12.0), b.t0 + 0.05, z=3)
        b.live(lambda a: VGroup(*[satellite(b.C + v(x + 0.3 * math.sin(T() * 0.5 + x), 1.5 + 0.4 * math.cos(x)), 0.45, a) for x in (-4.0, -1.4, 1.4, 4.0)]), b.t0 + 0.2, z=5)
        b.live(lambda a: figure(0.7).set_opacity(a).move_to(b.C + v(0, -1.0)), b.t0 + 0.3, z=6)
        b.tape(vox.L(ctx, "ALWAYS SOME OVERHEAD", "हमेशा कुछ ऊपर"), v(0, -2.1), GREEN, 4.6, 26, 1.5, t=b.t0 + 1.2)

    def b4(b):
        b.card(seed=19)
        b.live(lambda a: satellite(b.C + v(-3.0, 1.0), 0.8, a), b.t0 + 0.1, z=5)
        b.live(lambda a: rings(b.C + v(-3.0, 1.0), a, T() - b.t0, 3, 3.0), b.t0 + 0.2, z=4)
        b.live(lambda a: handset(b.C + v(3.2, -0.8), a, 1.1, True, T()), b.t0 + 0.2, z=6)
        b.tape(vox.L(ctx, "IT ONLY LISTENS", "वो सिर्फ़ सुनता है"), v(2.6, 1.6), ORANGE, 4.0, 26, -2.0, t=b.t0 + 1.0)

    def b5(b):
        b.card(seed=21, rot=-0.4)
        b.live(lambda a: clock(b.C + v(-3.6, 0.3), a, T() * 3, 0.9), b.t0 + 0.1, z=5)
        b.text("=", 80, v(-1.6, 0.3), INK, 1.0, t=b.t0 + 0.8)

        def ruler(a):
            f = ease((T() - b.t0 - 0.9) / 1.4)
            g = VGroup(Line(b.C + v(-0.6, 0.3), b.C + v(-0.6 + 5.2 * f, 0.3), color=ORANGE, stroke_width=12, stroke_opacity=a))
            g.add(*[Line(b.C + v(-0.6 + x, 0.0), b.C + v(-0.6 + x, 0.6), color=INK, stroke_width=4, stroke_opacity=a) for x in np.arange(0, 5.2 * f + 0.01, 0.65)])
            return g
        b.live(ruler, b.t0 + 0.9, z=5)
        b.tape(vox.L(ctx, "TIME = DISTANCE", "समय = दूरी"), v(0, -1.8), BLUE, 4.0, 30, -1.5, t=b.t0 + 1.6)

    def b6(b):
        b.card(seed=23)

        def race(a):
            u = ((T() - b.t0) * 0.9) % 1.0
            g = VGroup(Line(b.C + v(-5.0, 0.4), b.C + v(5.0, 0.4), color=INK, stroke_width=3, stroke_opacity=a * 0.4))
            for k in range(6):
                x = -5.0 + 10.0 * ((u + k * 0.04) % 1.0)
                g.add(Circle(radius=0.08 + 0.03 * (6 - k), stroke_width=0, fill_color=YEL, fill_opacity=a * (1 - k / 7)).move_to(b.C + v(x, 0.4)))
            return g
        b.live(race, b.t0 + 0.1, z=5)
        b.text("300,000 km/s", 48, v(0, 1.8), INK, 6.0, t=b.t0 + 0.5)
        b.tape(vox.L(ctx, "THE SPEED OF LIGHT", "रोशनी की रफ़्तार"), v(0, -1.5), ORANGE, 4.4, 26, 2.0, t=b.t0 + 1.2)
    b0(B[0]); b1(B[1]); b2(B[2]); b3(B[3]); b4(B[4]); b5(B[5]); b6(B[6])
