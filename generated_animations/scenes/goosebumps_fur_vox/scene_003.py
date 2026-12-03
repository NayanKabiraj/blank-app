"""Shot 3 (scenes 5-6): grammar = THEN, NOW, AND THE TRIGGERS. Scene 5: a thick-furred animal on the left slides away while a bare human arm with a few hairs takes its place (the fur is gone, the muscles stay).
Scene 6: three trigger icons, a snowflake (cold), a ghost (fear) and a music note (song), each send a pulse line to a glowing heart, then down to an arm whose bumps pop."""
from __future__ import annotations

from generated_animations.scenes.goosebumps_fur_vox.art import W_, at, backdrop_now, bumps, furry, ghost, human_arm, note, snowflake
from generated_animations.shared.packkit import *


def animate(ctx):
    sh = Shot(ctx, 2)
    backdrop_now(ctx, "#2B1B3F", "#6B3A6B", stars=False, seed=113)
    C = sh.C
    t2 = sh.t(1, 0.0)
    transition(ctx, 0.0, "blinds", col="#1F1235", dur=0.6)

    def world(tm, a):
        gone = ease((tm - 0.6) / 1.0)
        trig = ease((tm - t2) / 0.6)
        g = VGroup(furry(C + v(-0.8 - 3.0 * gone, 2.6), 0.8, 1.0 - 0.6 * gone, a * (1 - gone) * (1 - trig)))
        g.add(human_arm(C + v(0.6 + 0.5 * (1 - gone), 2.4), a * gone * (1 - trig)))
        g.add(snowflake(C + v(-3.0, 4.2), 0.55, a * trig), ghost(C + v(0.0, 4.2), 0.6, a * trig), note(C + v(3.0, 4.2), 0.6, a * trig))
        for x in (-3.0, 0.0, 3.0):
            pulse = (tm * 1.1 + x * 0.1) % 1.0
            g.add(Line(C + v(x, 3.4), C + v(0.0, 2.0), color="#FFD6A8", stroke_width=4, stroke_opacity=a * trig * 0.7))
            g.add(Circle(radius=0.1, stroke_width=0, fill_color="#FFE45C", fill_opacity=a * trig).move_to(C + v(x + (0.0 - x) * pulse, 3.4 + (2.0 - 3.4) * pulse)))
        g.add(Circle(radius=0.55 + 0.08 * math.sin(6 * tm), stroke_color=INK, stroke_width=5, stroke_opacity=a * trig, fill_color="#E94B5C", fill_opacity=a * trig).move_to(C + v(0, 1.7)))
        g.add(Line(C + v(0, 1.1), C + v(0, 0.2), color="#FFD6A8", stroke_width=5, stroke_opacity=a * trig * 0.8))
        g.add(bumps(C + v(0, -1.2), 4.4, 1.9, tm, a * trig, amp=1.0, nx=6, ny=3))
        return g
    keys = [(0.0, 1.0, 0.0, 1.4), (t2, 1.0, 0.0, 1.4), (ctx.duration, 1.1, 0.0, 1.0)]
    sh.world(world, keys, z=5, t_in=-0.3)
    b0, b1 = sh.beats
    callout(ctx, vox.L(ctx, "fur gone, muscles stay", "रोएँ गए, मांसपेशियाँ रहीं"), at(ctx, C, keys, v(0.6, 3.5)), v(0.0, 1.5), 1.2, t2, col="#FFD6A8", size=24)
    callout(ctx, vox.L(ctx, "cold", "ठंड"), at(ctx, C, keys, v(-3.0, 4.2)), v(0.0, 1.2), t2 + 0.5, None, col="#BFE3FF", size=26)
    callout(ctx, vox.L(ctx, "fear", "डर"), at(ctx, C, keys, v(0.0, 4.2)), v(0.0, 1.2), t2 + 0.7, None, col="#B79CFF", size=26)
    callout(ctx, vox.L(ctx, "a song", "गाना"), at(ctx, C, keys, v(3.0, 4.2)), v(0.0, 1.2), t2 + 0.9, None, col="#FFE45C", size=26)
    b0.text(vox.L(ctx, "THEN vs NOW", "तब बनाम अब"), 44, v(0, -3.6), W_, 5.5, t=0.4)
    b1.tape(vox.L(ctx, "FIGHT-OR-FLIGHT NERVES", "लड़ो-या-भागो नसें"), v(0, -3.4), RED, 6.0, 28, -2.0, t=t2 + 0.8)
