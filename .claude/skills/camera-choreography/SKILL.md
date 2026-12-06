---
name: camera-choreography
description: Design camera moves for the cinematic 3D engine: orbit-dolly, crane down, push-in with rack focus, parallax slide, handheld drift, whip pan, framing layouts and move timing. Use when planning or changing how the camera travels, when a shot feels flat or jerky, or when two shots must not use the same move. Includes a Blender-free path previewer.
---

# Camera choreography (`shorts/cinematic3d/blender/camera.py`)

Rigs (`camera.RIGS`): **orbit_dolly** (arc around the subject while closing in), **crane_down** (high to low, revealing), **push_in_rack** (slow push with a focus pull on the subject), **parallax_slide** (lateral slide, near and far layers separate). Each rig is a smooth function of t in 0..1: reproducible, never jerky. `apply_rig` bakes the path, adds optional handheld drift (`shake`) and a three-key focus pull.

## Choosing
- Explaining a relationship between two things: **parallax_slide** or **orbit_dolly**.
- Revealing scale or a place: **crane_down**.
- A key claim or a number: **push_in_rack**.
- Never the same rig on neighbouring scenes (the director enforces it); vary `layout` (subject_left/right/center, low_hero, high_wide) so the subject moves around the frame.

## Craft
- Move 15-35% of the framing distance over a scene; ease in and out (smoother-step), no linear starts.
- Keep the subject inside the middle third at the start and the end of the move.
- Focus: DoF aperture f/9 when a presenter shares the frame (so both stay readable), f/2.8 for a pure product shot.
- Hide a cut with `whip_pan` (4 frames) plus motion blur, or with a fade; do not whip twice in a row.
- Look for jerks with `quality.smoothness` (limit: nothing above 6x the median frame difference away from cuts).

## Script
`scripts/camera_path_preview.py <rig> [layout]` plots the path (top view and height over time) to a PNG with numpy and Pillow, no Blender needed. See `references/camera.md`.
