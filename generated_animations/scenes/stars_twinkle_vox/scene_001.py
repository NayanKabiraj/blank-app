"""Shot 1 (scenes 1-3, ONE take, the curiosity-test arm): grammar = RAYS THROUGH MOVING AIR. It opens on a flickering star next to a steady planet (the visible change from frame 0), the camera pulls back
to show a wavy air layer and the light rays from each crossing it down to an eye: the star sends ONE ray that wobbles all over; the planet sends many that wobble differently and average out."""
from __future__ import annotations

from generated_animations.scenes.stars_twinkle_vox.art import AIR, W_, air_layer, at, backdrop_now, eye, planet, ray, star
from generated_animations.shared.packkit import *


def animate(ctx):
    sh = Shot(ctx, 3)
    backdrop_now(ctx, "#050818", "#1B2A5C", stars=True, seed=51)
    C = sh.C
    t_pull, t_rays, t_ans = sh.t(0, 0.55), sh.t(1, 0.0), sh.t(2, 0.0)
    Sp, Pp, Ep = v(-2.1, 5.4), v(2.1, 5.4), v(0.0, -1.8)

    def world(tm, a):
        rr = ease((tm - t_rays) / 0.7)
        g = VGroup(air_layer(C, -0.4, 3.4, a, tm), star(C + Sp, 0.2, a, tm), planet(C + Pp, 0.5, a), eye(C + Ep, 1.5, a))
        # the star: ONE ray, big wobble; the planet: five rays, each wobbles differently (the average stays put)
        g.add(ray(C + Sp, C + Ep + v(-0.15, 0.2), tm, 0, a * rr, 0.9, "#FFF6C8", y_air=(-0.4, 3.4), C0=C))
        for k in range(5):
            x = Pp[0] + (k - 2) * 0.17
            g.add(ray(C + v(x, Pp[1] - 0.45), C + Ep + v(0.15 + 0.03 * k, 0.2), tm, k + 1, a * rr * 0.8, 0.9, "#F0A36B", y_air=(-0.4, 3.4), width=3, C0=C))
        return g
    keys = [(0.0, 1.7, 0.0, 4.6), (t_pull, 1.7, 0.0, 4.6), (t_rays, 1.0, 0.0, 1.9), (t_ans, 1.12, 0.0, 1.5), (ctx.duration, 1.2, 0.0, 1.2)]
    sh.world(world, keys, z=5, t_in=-0.3)
    b0, b1, b2 = sh.beats
    callout(ctx, vox.L(ctx, "twinkles", "टिमटिमाता है"), at(ctx, C, keys, Sp), v(-0.9, -1.6), 0.5, t_pull + 0.4, col=YEL, size=26)
    callout(ctx, vox.L(ctx, "steady", "स्थिर चमक"), at(ctx, C, keys, Pp), v(0.9, -1.6), 0.9, t_pull + 0.4, col=ORANGE, size=26)
    callout(ctx, vox.L(ctx, "moving air", "हिलती हवा"), at(ctx, C, keys, v(-3.2, 1.6)), v(0.6, 1.5), t_rays + 0.3, None, col=BLUE, size=26)
    callout(ctx, vox.L(ctx, "ONE ray: every wobble shows", "एक किरण: हर हिलना दिखता है"), at(ctx, C, keys, v(-1.1, 4.3)), v(-0.3, -1.5), t_ans + 0.3, None, col=YEL, size=24)
    callout(ctx, vox.L(ctx, "many rays: wobbles cancel", "कई किरणें: हिलना कट जाता है"), at(ctx, C, keys, v(1.0, 3.9)), v(1.0, -2.3), t_ans + 1.4, None, col=ORANGE, size=24)
    b0.text(vox.L(ctx, "STAR vs PLANET", "तारा बनाम ग्रह"), 52, v(0, -3.6), W_, 8.0, t=0.5)
