"""Shot 3 (scenes 4-6): grammar = THE SKY CHANGES COLOUR AS THE SUN SINKS. Scene 4: a short path, the whole sky twinkles with scattered blue dots. Scene 5: dust specks drift in and the red glow near the horizon
grows. Scene 6: the sun sinks behind a hill while the sky shifts blue -> orange -> red; two chat bubbles ask the viewer to watch tonight and name the last colour."""
from __future__ import annotations

from generated_animations.scenes.sunset_light_vox.art import BLUE_P, ORANGE_P, RED_P, W_, at, backdrop_now, sky_dots, sun
from generated_animations.shared.packkit import *


def animate(ctx):
    from manim import ManimColor, interpolate_color
    sh = Shot(ctx, 3)
    backdrop_now(ctx, "#0E2A5A", "#1F5FA8", stars=False, seed=103)
    C = sh.C
    t2, t3 = sh.t(1, 0.0), sh.t(2, 0.0)
    transition(ctx, 0.0, "blinds", col="#0E2A5A", dur=0.6)

    def world(tm, a):
        warm = ease((tm - t2) / (t3 - t2 + 0.5))                    # sky warms during the dust scene ...
        sink = ease((tm - t3) / 2.4)                                # ... and the sun sinks in the last one
        sky = interpolate_color(ManimColor("#2A6FC0"), ManimColor("#E0602A"), min(1.0, 0.25 * warm + 0.75 * sink))
        g = VGroup(Rectangle(width=11.0, height=15.0, stroke_width=0, fill_color=sky, fill_opacity=a * 0.55).move_to(C + v(0, 1.0)))
        g.add(sky_dots(C + v(0, 1.2), a, tm, blue=1.0 - sink, red=min(1.0, 0.7 * warm + 0.5 * sink)))
        sx, sy = 1.8 - 2.6 * sink, 3.2 - 5.6 * sink
        g.add(sun(C + v(sx, sy), 0.8 + 0.2 * sink, a, 0.8 + 0.4 * sink))
        dustk = ease((tm - t2 - 0.5) / 0.8)
        rng = np.random.default_rng(4)
        for k in range(18):
            dx, dy = rng.uniform(-4, 4), rng.uniform(-2.4, 0.8)
            g.add(Circle(radius=0.07, stroke_width=0, fill_color="#8A6A4A", fill_opacity=a * 0.8 * dustk).move_to(C + v(dx + 0.25 * math.sin(2 * tm + k), dy + 0.15 * math.cos(1.7 * tm + k))))
        g.add(Polygon(C + v(-5.5, -2.6), C + v(-2.0, -1.4), C + v(1.0, -2.2), C + v(3.5, -1.2), C + v(5.5, -2.4), C + v(5.5, -6.0), C + v(-5.5, -6.0), stroke_width=0, fill_color="#1D1A2E", fill_opacity=a))
        return g
    keys = [(0.0, 1.0, 0.0, 1.0), (t3, 1.05, 0.0, 0.6), (ctx.duration, 1.12, 0.0, 0.2)]
    sh.world(world, keys, z=5, t_in=-0.3)
    b0, b1, b2 = sh.beats
    callout(ctx, vox.L(ctx, "short path: blue fills the sky", "छोटा रास्ता: आसमान नीला"), at(ctx, C, keys, v(0.0, 3.4)), v(0.0, 1.2), 0.4, t2, col=BLUE_P, size=26)
    callout(ctx, vox.L(ctx, "dust deepens the red", "धूल लाल को गहरा करती है"), at(ctx, C, keys, v(-1.0, -0.6)), v(-1.0, 1.7), t2 + 1.0, t3, col=ORANGE_P, size=24)
    b0.text(vox.L(ctx, "NOON", "दोपहर"), 46, v(0, -3.7), W_, 5.0, t=0.4)
    for x, col, en, hi in ((-2.1, "#FFD6A8", "Watch the sunset", "सूर्यास्त देखिए"), (2.1, "#C9E4FF", "Which colour last?", "आख़िर में कौन सा रंग?")):
        b2.put(RoundedRectangle(corner_radius=0.3, width=3.9, height=1.4, stroke_color=INK, stroke_width=4, fill_color=col, fill_opacity=0.95).move_to(C + v(x, 4.1)), t3 + 0.6, z=6)
        b2.text(vox.L(ctx, en, hi), 24, v(x, 4.1), INK, 3.5, t=t3 + 0.8)
    b1.tape(vox.L(ctx, "DUST MAKES IT DEEPER", "धूल से और गहरा"), v(0, -3.4), ORANGE, 5.8, 30, 2.0, t=t2 + 0.8)
