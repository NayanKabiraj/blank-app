"""Shot 3 (scenes 5-6): grammar = WHAT EVERYONE ELSE HEARS, THEN A RECORD BUTTON. Scene 5: three small listeners around a phone, rings flowing from the phone to each head (they all get only the air version).
Scene 6: a big red record button that pulses between two speech bubbles ('Say hello' / 'That's me?!') with an iris in."""
from __future__ import annotations

from generated_animations.scenes.voice_skull_vox.art import AIRC, BONE, W_, at, backdrop_now, head, phone_shape, rings
from generated_animations.shared.packkit import *


def animate(ctx):
    sh = Shot(ctx, 2)
    backdrop_now(ctx, "#18253F", "#2E4A6B", stars=False, seed=83)
    C = sh.C
    t2 = sh.t(1, 0.0)
    transition(ctx, 0.0, "iris", col="#10182B", dur=0.7)
    P = C + v(0, 1.2)
    L = (C + v(-3.1, 3.6), C + v(3.1, 3.6), C + v(0, -0.5))

    def world(tm, a):
        pulse = 1 + 0.12 * math.sin(7 * (tm - t2)) if tm > t2 else 1.0
        sc = ease((tm - t2) / 0.5)
        g = VGroup(phone_shape(P, a * (1 - 0.6 * sc), 0.0, tm))
        for k, Lp in enumerate(L):
            g.add(head(Lp, 0.42, a * (1 - sc), glow=0.0))
            g.add(rings(P + (Lp - P) * 0.45, tm + 0.3 * k, a * (1 - sc), AIRC, n=2, speed=0.8, rmax=0.8))
        g.add(Circle(radius=0.9 * pulse, stroke_color=INK, stroke_width=8, stroke_opacity=a * sc, fill_color=RED, fill_opacity=a * sc).move_to(C + v(0, 1.0)))
        g.add(Circle(radius=0.3, stroke_width=0, fill_color=W_, fill_opacity=a * sc).move_to(C + v(0, 1.0)))
        return g
    keys = [(0.0, 1.0, 0.0, 1.2), (t2, 1.1, 0.0, 1.2), (ctx.duration, 1.0, 0.0, 1.0)]
    sh.world(world, keys, z=5, t_in=-0.3)
    b0, b1 = sh.beats
    callout(ctx, vox.L(ctx, "air version only", "सिर्फ़ हवा वाली आवाज़"), at(ctx, C, keys, P + v(0, 1.9) - C), v(0.0, 1.6), 0.5, t2, col=AIRC, size=28)
    for x, col, en, hi in ((-2.1, "#FFD6A8", "Say hello", "हैलो बोलिए"), (2.1, "#C9E4FF", "That's me?!", "यह मैं हूँ?!")):
        b1.put(RoundedRectangle(corner_radius=0.3, width=3.6, height=1.4, stroke_color=INK, stroke_width=4, fill_color=col, fill_opacity=0.95).move_to(C + v(x, 3.7)), t2 + 0.5, z=6)
        b1.text(vox.L(ctx, en, hi), 26, v(x, 3.7), INK, 3.3, t=t2 + 0.7)
    b0.text(vox.L(ctx, "WHAT THEY HEAR", "वे क्या सुनते हैं"), 44, v(0, -3.5), W_, 6.5, t=0.4)
