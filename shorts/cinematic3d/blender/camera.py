"""Camera choreography: named rigs that bake a smooth, always-looking-at-the-subject path, plus focus pull, handheld drift and a whip pan for cuts.
Every rig is a function of t in 0..1, so the move is exactly reproducible and never jerks; `layout` shifts the subject in frame so shots are composed differently."""
from __future__ import annotations

import math

import bpy
from mathutils import Vector

from .core import bake_path, lerp, seeded, smooth, smoother

RIGS = ("orbit_dolly", "crane_down", "push_in_rack", "parallax_slide")
LAYOUT_OFFSET = {"subject_center": (0.0, 0.0), "subject_left": (-0.9, 0.0), "subject_right": (0.9, 0.0), "low_hero": (0.0, 0.45), "high_wide": (0.0, -0.5)}


def make_camera(lens: float = 40.0, aspect_vertical: bool = True, name: str = "Cam"):
    cam = bpy.data.cameras.new(name)
    cam.lens = lens
    cam.sensor_fit = "HORIZONTAL" if not aspect_vertical else "AUTO"
    cam.clip_start, cam.clip_end = 0.05, 400.0
    ob = bpy.data.objects.new(name, cam)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.scene.camera = ob
    return ob


def _dof(cam_obj, focus: Vector, fstop: float = 2.4):
    d = cam_obj.data.dof
    d.use_dof = True
    d.focus_distance = max(0.1, (Vector(cam_obj.location) - focus).length)
    d.aperture_fstop = fstop


def rig_path(name: str, subject: Vector, layout: str = "subject_center", span: float = 8.0, seed: int = 0):
    """Returns fn(t) -> (position, target) for the named rig. `span` is the framing distance (bigger subject = bigger span)."""
    ox, oy = LAYOUT_OFFSET.get(layout, (0.0, 0.0))
    rnd = seeded(seed)
    sgn = -1.0 if rnd.random() < 0.5 else 1.0
    az0 = rnd.uniform(-0.5, 0.5)
    tgt = subject + Vector((ox * span * 0.12, 0.0, -oy * span * 0.10))

    def orbit_dolly(t):
        a = az0 + sgn * lerp(0.0, 0.9, smoother(t))
        r = lerp(span * 1.45, span * 0.95, smoother(t))
        h = lerp(span * 0.28, span * 0.12, smooth(t))
        return (subject.x + math.sin(a) * r, subject.y - math.cos(a) * r, subject.z + h), tgt

    def crane_down(t):
        z = lerp(span * 0.85, span * 0.1, smoother(t))
        y = lerp(span * 1.6, span * 1.1, smooth(t))
        return (subject.x + sgn * lerp(-span * 0.15, span * 0.15, smooth(t)), subject.y - y, subject.z + z), tgt

    def push_in_rack(t):
        r = lerp(span * 1.8, span * 0.85, smoother(t))
        drift = math.sin(t * math.pi) * span * 0.04 * sgn
        return (subject.x + drift, subject.y - r, subject.z + span * 0.1), tgt

    def parallax_slide(t):
        x = lerp(-span * 0.55, span * 0.55, smoother(t)) * sgn
        return (subject.x + x, subject.y - span * 1.25, subject.z + span * 0.14), tgt + Vector((x * 0.25, 0, 0))

    return {"orbit_dolly": orbit_dolly, "crane_down": crane_down, "push_in_rack": push_in_rack, "parallax_slide": parallax_slide}[name]


def apply_rig(cam_obj, name: str, subject: Vector, f0: int, f1: int, layout: str = "subject_center", span: float = 8.0, seed: int = 0, shake: float = 0.0, rack_focus: bool = True):
    """Bake the move, add optional handheld drift and a depth-of-field focus pull on the subject."""
    fn = rig_path(name, subject, layout, span, seed)
    rnd = seeded(seed + 17)
    ph = [rnd.uniform(0, 6.28) for _ in range(4)]

    def wrapped(t):
        p, tg = fn(t)
        if shake:
            p = (p[0] + math.sin(t * 7 + ph[0]) * shake, p[1] + math.sin(t * 5 + ph[1]) * shake * 0.5, p[2] + math.sin(t * 6 + ph[2]) * shake)
        return p, tg

    bake_path(cam_obj, wrapped, f0, f1, 1)
    if rack_focus:
        cam_obj.data.dof.use_dof = True
        cam_obj.data.dof.aperture_fstop = 9.0
        for f in (f0, (f0 + f1) // 2, f1):
            t = (f - f0) / max(1, f1 - f0)
            p, _ = wrapped(t)
            cam_obj.data.dof.focus_distance = max(0.2, (Vector(p) - subject).length)
            cam_obj.data.dof.keyframe_insert("focus_distance", frame=f)


def whip_pan(cam_obj, f: int, frames: int = 4, angle: float = 0.9):
    """A fast yaw over a few frames, used to hide a cut (motion blur makes it read as a whip)."""
    r0 = cam_obj.rotation_euler.z
    for i, k in enumerate((0, frames // 2, frames)):
        cam_obj.rotation_euler.z = r0 + angle * (k / frames) ** 2
        cam_obj.keyframe_insert("rotation_euler", index=2, frame=f + k)
