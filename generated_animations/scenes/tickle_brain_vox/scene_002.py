"""Shot 2 (scenes 2-3, ONE take): grammar = FOLLOW THE SIGNAL DOWN THE ARM. Intro: three nodes light up in turn (prediction, cancel, delay), then the camera rides blue command dots from the brain
down to the hand while ghost pink dots (the prediction) reach the hand first. Labels: callouts and a counter-less text; no tape."""
from __future__ import annotations

from generated_animations.scenes.tickle_brain_vox.art import W_, at, brain, dots, feather, forearm, backdrop_now
from generated_animations.shared.packkit import *


def animate(ctx):
    sh = Shot(ctx, 2)
    backdrop_now(ctx, "#1B1240", "#4A2D7A", stars=False, seed=42)
    C = sh.C
    t_b = sh.t(1, 0.0)
    brainp, handp = v(0.0, 5.8), v(0.0, -2.2)

    def world(tm, a):
        g = VGroup(brain(C + brainp, 0.8, a), RoundedRectangle(corner_radius=0.4, width=1.0, height=7.0, stroke_color=INK, stroke_width=5, stroke_opacity=a, fill_color="#E7B98F", fill_opacity=a).move_to(C + v(0, 1.8)),
                   Ellipse(width=1.5, height=1.3, stroke_color=INK, stroke_width=5, stroke_opacity=a, fill_color="#E7B98F", fill_opacity=a).move_to(C + handp))
        if tm > t_b - 0.2:
            u = ease((tm - (t_b - 0.2)) / 0.4)
            g.add(dots(C + brainp + v(0, -1.2), C + handp + v(0, 0.7), tm, 6, a * u, "#3D7BFF", 0.8))
            g.add(dots(C + brainp + v(0.3, -1.2), C + handp + v(0.3, 0.7), tm + 0.35, 4, a * u * 0.7, "#FF6FA5", 1.2, 0.14))
            g.add(feather(C + handp + v(0.0, -1.0 + 0.2 * math.sin(tm * 3)), a * u, 1.1, 0.8))
        return g
    keys = [(0.0, 1.0, 0.0, 3.2), (t_b - 0.3, 1.0, 0.0, 3.2), (t_b + 0.8, 1.15, 0.0, 2.0), (ctx.duration, 1.3, 0.0, -0.4)]
    sh.world(world, keys, z=5, t_in=-0.3)
    b0, b1 = sh.beats
    for i, (lab_en, lab_hi, x) in enumerate((("PREDICTION", "अनुमान", -2.2), ("CANCEL", "कटौती", 0.0), ("DELAY", "देरी", 2.2))):
        node = RoundedRectangle(corner_radius=0.25, width=2.6, height=0.9, stroke_color=INK, stroke_width=4, fill_color=(BLUE, ORANGE, GREEN)[i], fill_opacity=1).move_to(C + v(x, -3.2 + (0.8 if i == 1 else 0.0)))
        b0.put(node, 0.5 + 0.8 * i, z=7)
        b0.text(vox.L(ctx, lab_en, lab_hi), 24, v(x, -3.2 + (0.8 if i == 1 else 0.0)), W_, 2.4, t=0.55 + 0.8 * i, z=8)
    callout(ctx, vox.L(ctx, "command", "आदेश"), at(ctx, C, keys, v(0.4, 3.0)), v(2.0, 0.4), t_b + 0.5, None, col=BLUE, size=26)
    callout(ctx, vox.L(ctx, "predicted touch", "अनुमानित स्पर्श"), at(ctx, C, keys, v(0.3, 0.2)), v(-2.2, 0.3), t_b + 1.4, None, col=PINK, size=26)
