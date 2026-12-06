---
name: cinematic-lighting
description: Light 3D explainer scenes cheaply and dramatically in the cinematic engine: sun_rim, studio_three_point, golden_hour_fog, neon_edge, split_stage and soft_daylight presets, colour palettes per topic, fake god-rays, and light budgets for CPU rendering. Use when a scene looks flat, over-exposed or muddy, when picking the mood of a topic, or when adding a lighting preset.
---

# Cinematic lighting (`shorts/cinematic3d/blender/lighting.py`)

Presets (analytic lights only: SUN, AREA, SPOT, POINT; no HDRIs, no volumetrics):
| preset | mood | families |
|---|---|---|
| sun_rim | one hard key, coloured rim, deep shadow | space, science |
| studio_three_point | clean product look | technology |
| golden_hour_fog | warm low sun, blue sky fill | history, nature |
| neon_edge | two coloured edges, dark centre | technology |
| split_stage | two spots, one per side (myth vs truth) | myth busting |
| soft_daylight | even, friendly | nature, science |

## Rules
1. **Key-to-fill ratio 4:1 or more** for drama; 2:1 for a friendly look. Rim light is the colour that separates the subject from the background: take it from the palette `primary` or `accent`.
2. Colour temperature: warm key (#fff1d6 to #ffb36b) with cool fill (#3a4a7a to #7aa2ff); the reverse for night or tech.
3. Area-light energy scales with the square of the distance: the presets multiply by `scale**2`, so a bigger scene keeps its exposure.
4. Keep to 3-5 lights; every extra light costs CPU time in Cycles. Soft shadows come from larger area sizes, not more samples.
5. Fake atmosphere: `lighting.god_rays` (transparent emissive cones, no volume scattering) plus FFmpeg glow. Never enable volume absorption on a CPU budget.
6. Avoid clipping: AgX view transform is on, but keep sun strength at 3-7 and check the frame histogram (`scripts/exposure_check.py`).
7. Animate light only where it tells the story (a sun sweeping across an Earth, a spot sliding to the "truth" side): key the energy or the rotation.

## Script
`scripts/exposure_check.py frame.png` prints mean luma, percent of crushed blacks and clipped whites, and says whether the frame is balanced. See `references/lighting.md` for palettes.
