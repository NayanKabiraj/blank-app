# Blender API notes (bpy 5.2)
- Reset: `bpy.ops.wm.read_factory_settings(use_empty=True)` then build.
- Render: set `scene.render.engine = "CYCLES"`; `scene.cycles.device = "CPU"`, `samples`, `use_denoising`, `denoiser = "OPENIMAGEDENOISE"`, `use_adaptive_sampling`.
- Animation of a whole range: `scene.frame_start/end`, `scene.frame_step` (previews), `bpy.ops.render.render(animation=True)`, `scene.render.filepath = "dir/f_"` gives `f_0001.png` (numbered by frame).
- Camera depth of field: `cam.data.dof.use_dof`, `focus_distance`, `aperture_fstop` (larger = less blur; use 9 when a presenter shares the frame).
- Text: `bpy.data.curves.new("T", "FONT")`; `.body`, `.size`, `.extrude`, `.font = bpy.data.fonts.load(ttf)` (needed for Devanagari; the built-in font has only Latin glyphs).
- Curves that draw themselves: `bevel_depth` plus keyframed `bevel_factor_end` 0 to 1.
- Look-at: `(target - pos).to_track_quat("-Z", "Y").to_euler()`.
- sRGB hex to linear: `core.hex_rgba`, otherwise palettes render washed out.
- Headless: nothing needs a display for Cycles; Eevee needs libEGL (Mesa) on Linux.
