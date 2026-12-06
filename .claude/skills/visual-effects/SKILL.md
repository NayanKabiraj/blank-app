---
name: visual-effects
description: Particles, stars, dust, sparkle bursts, self-drawing curves, pop-in text, trails, object transformations, glow and motion blur for the cinematic engine (shorts/cinematic3d/blender/fx.py and FFmpeg post). Use when a scene needs ambient motion, emphasis on a word, an animated diagram line, a morph between two objects or a glow, always within a CPU budget.
---

# Visual effects (`shorts/cinematic3d/blender/fx.py`)

| effect | function | use |
|---|---|---|
| Parallax starfield | `starfield` | layers with different drift speeds; depth for space and tech |
| Floating dust | `dust` | motes catching the light; atmosphere for every family |
| Sparkle burst | `sparkle_burst` | emphasis on a keyword (fires on the narration beat) |
| Self-drawing curve | `draw_curve` | orbits, arrows, graph lines, axes (bevel factor 0 to 1) |
| Pop-in text | `reveal_text` | callouts with overshoot; pass a font path for Hindi |
| Trail | `trail` | a moving object leaves a fading path |
| Transformation | `transform_between` | one object morphs (scale, colour, shape swap) into another |
| Glow | FFmpeg `split, gblur, blend=screen` (`render.frames_to_clip(glow=...)`) | bloom without the compositor |
| Motion blur | Cycles `motion_blur` on finals only | fast camera and objects |

## Budget
Stars: one shared mesh, 150-400 points. Dust: at most 60 objects. Sparkles: 12-20 each, deleted from view by scaling to 0 after 0.5 s. No smoke or fluid sims: they are not CPU-safe. Previews skip motion blur.

## Timing
Put an effect on a narration beat (`audio.find_phrase_time`), never on a fixed second only; the effect should land 80-120 ms before the word's peak. At most one big effect per 2 s, or nothing reads.

## Script
`scripts/fx_contact_sheet.py` renders a 6-frame preview of the particle effects in Blender (needs bpy) so you can judge them in one image. See `references/fx.md`.
