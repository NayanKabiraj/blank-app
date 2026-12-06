---
name: blender-animation
description: Build and render 3D scenes with the Blender Python API (bpy) headlessly in this repository (shorts/cinematic3d/blender). Use when creating or changing Blender scenes, procedural materials, keyframed animation, the cartoon avatar, text objects, render settings, or when installing and running Blender on a CPU-only machine or GitHub Actions. Covers Eevee versus Cycles, Blender 5 API changes, previews versus finals and hardware limits.
---

# Blender animation (bpy, headless, CPU first)

Library: `shorts/cinematic3d/blender/` (core, camera, lighting, materials, fx, avatar, scenes, render_scene). Entry: `python -m shorts.cinematic3d.render spec.json --out dir [--preview]`.

## Install (no GPU, no display)
`pip install bpy==5.2.5` (Python 3.13, wheel about 400 MB) in the repo's Python or a venv (`bash .claude/skills/blender-animation/scripts/install_bpy.sh /tmp/bpyenv`). Point the pipeline at a venv with `CINEMATIC3D_PYTHON=/path/to/python`. Optional, only for Eevee: `apt-get install libegl1 libgl1-mesa-dri libglx-mesa0`.

## Engine choice (measured 6 Dec 2026, 4-core CPU, no GPU)
- **Cycles CPU, 16 samples, adaptive sampling, OpenImageDenoise**: about 1 s for a 270x480 frame, a few seconds at 540x960. Default.
- **Eevee through Mesa software GL**: works after libEGL is installed but needed 28 s for the first 270x480 frame: only worth it with a real GPU. `core.choose_engine()` picks Cycles unless a GPU device is found; override with `CINEMATIC3D_ENGINE`.
- Previews: half size, 8 samples, every 6th frame. Finals: 540x960 rendered, scaled to 1080x1920 by FFmpeg (Lanczos). Glow is added by FFmpeg (blurred copy, `screen` blend), not by the compositor.

## Rules for scenes that stay cheap
- Procedural materials only (no image textures); at most a few hundred small objects (stars share one mesh); no volume scattering (fake god-rays are transparent cones); max bounces 4; no caustics.
- Keyframe by function: `core.bake_path` keys a smooth path every frame; `core.key` sets-and-keys; `core.set_interpolation` works with the layered actions of Blender 4.4+.
- Everything is a pure function of the spec (seeded random), so a render can be repeated exactly.

## Blender 5 notes (references/blender_api_notes.md)
`Material.use_nodes` is deprecated but still works; `action.fcurves` is gone (layered actions): use `core.set_interpolation`; the only engine enum is `BLENDER_EEVEE` (Cycles is set by name); the compositor API changed, so do not rely on it; `bpy.ops.wm.read_factory_settings(use_empty=True)` resets cleanly between scenes.

## Scripts
`scripts/install_bpy.sh`, `scripts/render_scene.py` (render a spec or a tiny built-in demo), `scripts/engine_benchmark.py` (times Cycles and Eevee on this machine so you can see what is affordable).
