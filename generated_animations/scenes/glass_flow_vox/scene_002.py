"""Shot 2 (scenes 2-3): grammar = THE PLAN, THEN THE ATOMS. Scene 2: three plan cards on a dark board. Scene 3: a block of atoms that only shiver in place (jittery but locked); a green SOLID stamp slaps
down on it and a red cross flicks across the word FLOWS; the camera pushes in on the atoms."""
from __future__ import annotations

from generated_animations.scenes.glass_flow_vox.art import GLASS, THICK, W_, at, atoms, backdrop_now
from generated_animations.shared.packkit import *


def animate(ctx):
    sh = Shot(ctx, 2)
    backdrop_now(ctx, "#1C2433", "#2B3A52", stars=False, seed=92)
    C = sh.C
    t2 = sh.t(1, 0.0)
    transition(ctx, 0.0, "blinds", col="#1C2433", dur=0.6)

    def world(tm, a):
        s = ease((tm - t2 - 0.3) / 0.35)
        x = ease((tm - t2 - 1.2) / 0.3)
        g = VGroup(atoms(C + v(0, 1.0), a * ease((tm - t2 + 0.2) / 0.5), tm))
        g.add(RoundedRectangle(corner_radius=0.2, width=3.6, height=1.2, stroke_color=INK, stroke_width=5, stroke_opacity=a * s, fill_color=GREEN, fill_opacity=a * s * 0.95).move_to(C + v(0, 3.6)))
        g.add(Line(C + v(-2.2, 1.4), C + v(2.2, 2.4), color=RED, stroke_width=18 * x, stroke_opacity=a * x))
        g.add(Line(C + v(2.2, 1.4), C + v(-2.2, 2.4), color=RED, stroke_width=18 * x, stroke_opacity=a * x))
        return g
    keys = [(0.0, 1.0, 0.0, 1.0), (t2, 1.0, 0.0, 1.0), (ctx.duration, 1.25, 0.0, 1.2)]
    sh.world(world, keys, z=5, t_in=-0.3)
    b0, b1 = sh.beats
    for i, (en, hi, col) in enumerate((("1  THE MYTH", "1  मिथक", BLUE), ("2  REAL REASON", "2  असली वजह", ORANGE), ("3  THE PHYSICS", "3  भौतिकी", GREEN))):
        y = 4.3 - 1.4 * i
        b0.put(RoundedRectangle(corner_radius=0.22, width=5.4, height=1.0, stroke_color=INK, stroke_width=4, fill_color=col, fill_opacity=1).move_to(C + v(0, y)), 0.4 + 0.6 * i, z=7)
        b0.text(vox.L(ctx, en, hi), 26, v(0, y), W_, 5.0, t=0.45 + 0.6 * i, z=8)
    callout(ctx, vox.L(ctx, "atoms shiver, never travel", "परमाणु काँपते हैं, चलते नहीं"), at(ctx, C, keys, v(0.0, 1.0)), v(0.0, -2.2), t2 + 1.0, None, col=GLASS, size=24)
    b1.text(vox.L(ctx, "SOLID", "ठोस"), 54, v(0, 3.6), W_, 3.4, t=t2 + 0.4)
    b1.text(vox.L(ctx, "IT DOES NOT FLOW", "यह बहता नहीं"), 36, v(0, -3.4), GREEN, 6.0, t=t2 + 1.0)
