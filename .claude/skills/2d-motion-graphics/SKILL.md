---
name: 2d-motion-graphics
description: Animated 2D diagrams, charts, kinetic captions, lower thirds and parallax cut-outs for explainers using Python (Pillow, numpy) and FFmpeg, plus the repository's Paper UI cards. Use when a scene needs an animated diagram, number counter, bar or line chart drawn in, kinetic text, a picture-in-picture overlay, or a 2D layer composited over or between 3D shots, without Blender.
---

# 2D motion graphics (Python + FFmpeg)

Prefer what exists: Paper UI cards (`shorts/paperui/scene.html`, kinds listed in `shorts/DAILY_RUN.md`) are the channel's 2D look. This skill adds a small frame-generator toolkit for cinematic scenes that need a 2D layer: `scripts/motion2d.py`.

## What motion2d provides
- Easing: `ease_out_cubic`, `ease_in_out`, `out_back`.
- `counter(t, a, b)` number roll-up; `bar_chart_frame`, `line_chart_frame` (draw-in progress 0..1); `kinetic_caption_frame` (words pop one by one with the key word highlighted); `lower_third_frame`.
- `render_clip(frame_fn, seconds, fps, out_mp4, size)` pipes RGBA frames into FFmpeg (`libx264`, yuv420p) with no temp files.
- Overlay onto a 3D shot: `ffmpeg -i shot.mp4 -i layer.mov -filter_complex overlay`; use PNG sequences with alpha, or draw on a solid key colour.

## Rules
1. Draw at the output size 1080x1920; keep text inside the safe area (96 px sides, 220 px bottom for YouTube UI).
2. Ease everything; nothing starts at full speed. 0.35-0.6 s for entrances, 0.2 s for exits.
3. One idea per card, 3-6 words per headline, numbers large (at least 140 px).
4. Hindi text needs a Devanagari font (Noto Sans Devanagari in `shorts/assets` or system) passed to Pillow; never rely on the default font.
5. Parallax cut-outs: 3-4 layers moving at 0.2x / 0.5x / 1x / 1.5x, with a slow scale push; add blur to the far layer.
6. Do not copy the Paper UI look into cinematic shots; here 2D is a dark, glowing, thin-line look that matches the 3D scene palette.

See `references/motion2d.md`. Quick test: `python3 scripts/motion2d.py --demo /tmp/m2d.mp4` renders a 2 s demo.
