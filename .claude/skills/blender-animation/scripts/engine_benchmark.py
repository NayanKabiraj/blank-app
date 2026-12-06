#!/usr/bin/env python3
"""engine_benchmark.py: time a 270x480 sphere render with Cycles (CPU, 16 samples + denoise) and Eevee on this machine. Run with a Python that has bpy."""
import sys
import time

import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
bpy.ops.mesh.primitive_uv_sphere_add(radius=1)
bpy.ops.object.light_add(type="SUN", location=(3, -3, 4))
bpy.ops.object.camera_add(location=(0, -5, 0), rotation=(1.5708, 0, 0))
sc.camera = bpy.context.object
sc.render.resolution_x, sc.render.resolution_y = 270, 480
for eng in ("CYCLES", "BLENDER_EEVEE"):
    try:
        sc.render.engine = eng
        if eng == "CYCLES":
            sc.cycles.device, sc.cycles.samples, sc.cycles.use_denoising = "CPU", 16, True
        sc.render.filepath = f"/tmp/bench_{eng}.png"
        t = time.time()
        bpy.ops.render.render(write_still=True)
        print(f"{eng}: {time.time() - t:.2f} s")
    except Exception as exc:  # noqa: BLE001
        print(f"{eng}: unavailable ({str(exc)[:80]})")
