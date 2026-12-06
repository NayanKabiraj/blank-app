"""Scene reset, render settings (CPU-first, no GPU assumed), colour, easing and keyframe helpers."""
from __future__ import annotations

import math
import os
import time

import bpy
from mathutils import Vector


def hex_rgba(h: str, a: float = 1.0) -> tuple[float, float, float, float]:
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c]    # sRGB -> linear, so palettes look as designed
    return (lin[0], lin[1], lin[2], a)


def reset() -> bpy.types.Scene:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    return bpy.context.scene


def smooth(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def smoother(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return t * t * t * (t * (t * 6 - 15) + 10)


def out_back(t: float, s: float = 1.4) -> float:
    t = max(0.0, min(1.0, t)) - 1
    return t * t * ((s + 1) * t + s) + 1


def lerp(a, b, t):
    return a + (b - a) * t


def gpu_available() -> bool:
    """True when Cycles sees a real GPU device (never assumed: GitHub runners have none)."""
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.get_devices()
        return any(d.type != "CPU" for d in prefs.devices)
    except Exception:  # noqa: BLE001
        return False


def choose_engine(preferred: str | None = None) -> str:
    """CYCLES (CPU, low samples + denoiser) unless a GPU is present and Eevee is asked for. Eevee through Mesa software GL works but needs libEGL and is slower than low-sample Cycles on a CPU box
    (measured 28 s for a first 270x480 frame against 1 s for Cycles, 6 Dec 2026), so it is only the default with a real GPU. Override with CINEMATIC3D_ENGINE=CYCLES|BLENDER_EEVEE."""
    want = (preferred or os.environ.get("CINEMATIC3D_ENGINE", "")).upper()
    if want in ("CYCLES", "BLENDER_EEVEE", "EEVEE"):
        return "BLENDER_EEVEE" if want == "EEVEE" else want
    return "BLENDER_EEVEE" if gpu_available() else "CYCLES"


def setup_render(scene, width: int, height: int, fps: int, frames: int, engine: str = "CYCLES", samples: int = 24, motion_blur: bool = True, threads: int = 0, fast: bool = False) -> None:
    r = scene.render
    r.resolution_x, r.resolution_y, r.resolution_percentage = width, height, 100
    r.fps = fps
    scene.frame_start, scene.frame_end = 1, frames
    r.image_settings.file_format = "PNG"
    r.image_settings.color_mode = "RGB"
    r.image_settings.compression = 15
    r.film_transparent = False
    r.use_motion_blur = motion_blur
    try:
        r.motion_blur_shutter = 0.5
    except Exception:  # noqa: BLE001
        pass
    r.threads_mode = "AUTO" if threads == 0 else "FIXED"
    if threads:
        r.threads = threads
    r.engine = "CYCLES" if engine == "CYCLES" else "BLENDER_EEVEE"
    if engine == "CYCLES":
        c = scene.cycles
        c.device = "CPU"
        c.samples = samples
        c.use_adaptive_sampling = True
        c.adaptive_threshold = 0.05
        c.use_denoising = True
        try:
            c.denoiser = "OPENIMAGEDENOISE"
        except Exception:  # noqa: BLE001
            pass
        c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces, c.volume_bounces = (3 if fast else 4), (1 if fast else 2), 2, 2, 0
        if fast:
            try:
                c.transparent_max_bounces = 4        # god-ray cones and halos are transparent: 8 -> 4
                c.adaptive_threshold = 0.08
                c.adaptive_min_samples = 0
                c.samples = min(samples, 8)
            except Exception:  # noqa: BLE001
                pass
        c.caustics_reflective = c.caustics_refractive = False
        c.use_fast_gi = False
        try:
            c.tile_size = 256
        except Exception:  # noqa: BLE001
            pass
    else:
        try:
            scene.eevee.taa_render_samples = max(8, samples // 2)
        except Exception:  # noqa: BLE001
            pass
    vs = scene.view_settings
    for name in ("AgX", "Filmic", "Standard"):
        try:
            vs.view_transform = name
            break
        except Exception:  # noqa: BLE001
            continue
    try:
        vs.look = "AgX - Medium High Contrast"
    except Exception:  # noqa: BLE001
        pass


def set_world(scene, color_hex: str, strength: float = 1.0) -> None:
    w = bpy.data.worlds.new("World")
    scene.world = w
    try:
        w.use_nodes = True
    except Exception:  # noqa: BLE001
        pass
    bg = w.node_tree.nodes.get("Background")
    if bg:
        bg.inputs[0].default_value = hex_rgba(color_hex)
        bg.inputs[1].default_value = strength


def set_interpolation(obj, kind: str = "LINEAR") -> None:
    """Interpolation of every F-curve of an object (works with the layered actions of Blender 4.4+ and the old fcurves)."""
    ad = getattr(obj, "animation_data", None)
    act = ad.action if ad else None
    if not act:
        return
    curves = []
    try:
        curves = list(act.fcurves)
    except Exception:  # noqa: BLE001
        for layer in act.layers:
            for strip in layer.strips:
                for bag in getattr(strip, "channelbags", []):
                    curves += list(bag.fcurves)
    for fc in curves:
        for kp in fc.keyframe_points:
            kp.interpolation = kind


def key(obj, frame: int, **props) -> None:
    """Set properties and key them: key(o, 12, location=(0,0,1), scale=(1,1,1))."""
    for k, v in props.items():
        setattr(obj, k, v)
        obj.keyframe_insert(data_path=k, frame=frame)


def bake_path(obj, fn, f0: int, f1: int, step: int = 1) -> None:
    """Key `obj.location` and rotation every `step` frames from fn(t01) -> (position, target). Smooth because fn is smooth; the camera looks at the target."""
    for f in list(range(f0, f1 + 1, step)) + ([f1] if (f1 - f0) % step else []):
        t = (f - f0) / max(1, f1 - f0)
        pos, tgt = fn(t)
        obj.location = Vector(pos)
        d = Vector(tgt) - Vector(pos)
        obj.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        obj.keyframe_insert("location", frame=f)
        obj.keyframe_insert("rotation_euler", frame=f)


def seeded(seed: int):
    import random
    return random.Random(seed)


def time_it(label: str, t0: float) -> str:
    return f"{label}: {time.time() - t0:.1f}s"
