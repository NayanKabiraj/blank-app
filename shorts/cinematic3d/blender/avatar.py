"""A cartoon avatar built from primitives (no rig add-ons, no external assets): capsule body, round head, big eyes with blinks, hair cap, two articulated arms, a mouth that follows the narration.
`speak()` keys the mouth and a small head bob from the narration envelope (audio.envelope), so the avatar is in sync with the voice that already exists."""
from __future__ import annotations

import math

import bpy
from mathutils import Vector

from . import materials as M
from .core import hex_rgba, seeded


def _prim(kind: str, name: str, parent, loc, scale, mat, **kw):
    if kind == "sphere":
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=1.0, location=loc)
    elif kind == "cyl":
        bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=1.0, depth=2.0, location=loc)
    ob = bpy.context.object
    ob.name = name
    ob.scale = scale
    M.assign(ob, mat)
    for p in ob.data.polygons:
        p.use_smooth = True
    ob.parent = parent
    return ob


def build(location=(0, 0, 0), scale: float = 1.0, skin: str = "#f2b48d", shirt: str = "#ff7a45", hair: str = "#2a1b14", name: str = "Avatar"):
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    root.location = Vector(location)
    root.scale = (scale, scale, scale)
    ms, mh, mc = M.cartoon("Skin", skin), M.cartoon("Hair", hair, 0.8), M.cartoon("Shirt", shirt)
    white, dark = M.cartoon("EyeW", "#ffffff", 0.3), M.glossy("Dark", "#111111", 0.4)
    body = _prim("sphere", "Body", root, (0, 0, 0.85), (0.62, 0.45, 0.8), mc)
    # all head parts hang off one pivot at the root origin (so local coordinates equal root coordinates) and the pivot is what bobs
    head = bpy.data.objects.new(name + "HeadPivot", None)
    head.parent = root
    bpy.context.scene.collection.objects.link(head)
    _prim("sphere", "Head", head, (0, 0, 2.05), (0.62, 0.58, 0.62), ms)
    _prim("sphere", "Hair", head, (0, 0.06, 2.35), (0.66, 0.6, 0.38), mh)
    eyes = []
    for sx in (-0.23, 0.23):
        ew = _prim("sphere", "EyeW", head, (sx, -0.5, 2.1), (0.15, 0.1, 0.18), white)
        _prim("sphere", "Pupil", head, (sx, -0.58, 2.1), (0.07, 0.05, 0.09), dark)
        eyes.append(ew)
    mouth = _prim("sphere", "Mouth", head, (0, -0.55, 1.83), (0.16, 0.05, 0.03), dark)
    arms = []
    for sx, nm in ((-1, "ArmL"), (1, "ArmR")):
        piv = bpy.data.objects.new(nm + "Pivot", None)
        piv.parent = root
        piv.location = (sx * 0.72, 0, 1.45)
        bpy.context.scene.collection.objects.link(piv)
        arm = _prim("cyl", nm, piv, (0, 0, -0.45), (0.16, 0.16, 0.45), mc)
        _prim("sphere", nm + "Hand", piv, (0, 0, -0.95), (0.2, 0.2, 0.2), ms)
        arms.append(piv)
    return {"root": root, "head": head, "mouth": mouth, "eyes": eyes, "armL": arms[0], "armR": arms[1], "body": body}


POSES = {  # (left arm rotation x, y, z) (right arm rotation x, y, z), radians
    "idle": ((0, 0, 0.12), (0, 0, -0.12)),
    "point": ((0, 0, 0.12), (math.radians(-80), math.radians(-12), math.radians(-35))),
    "wave": ((0, 0, 0.12), (math.radians(-10), 0, math.radians(-150))),
    "think": ((0, 0, 0.12), (math.radians(-110), math.radians(30), math.radians(-20))),
    "present": ((math.radians(-60), 0, math.radians(40)), (math.radians(-60), 0, math.radians(-40))),
}


def pose(av: dict, name: str, frame: int) -> None:
    l, r = POSES[name]
    av["armL"].rotation_euler = l
    av["armR"].rotation_euler = r
    av["armL"].keyframe_insert("rotation_euler", frame=frame)
    av["armR"].keyframe_insert("rotation_euler", frame=frame)


def speak(av: dict, envelope: list[float], f0: int, fps: int = 24, blink_seed: int = 7, bob: float = 0.03) -> None:
    """Key the mouth (open amount from the narration level), a little head bob and random blinks. envelope: one 0..1 value per frame starting at f0."""
    m, head = av["mouth"], av["head"]
    base = Vector(m.scale)
    for i, e in enumerate(envelope):
        f = f0 + i
        o = min(1.0, max(0.0, e))
        m.scale = (base.x * (1 + 0.25 * o), base.y, base.z * (1 + 9 * o))
        m.keyframe_insert("scale", frame=f)
        z0 = head.location.z
        head.location.z = z0 + bob * o
        head.keyframe_insert("location", index=2, frame=f)
        head.location.z = z0
    rnd = seeded(blink_seed)
    f = f0 + rnd.randint(18, 40)
    last = f0 + len(envelope)
    while f < last:
        for ew in av["eyes"]:
            s = Vector(ew.scale)
            ew.keyframe_insert("scale", frame=f - 1)
            ew.scale = (s.x, s.y, s.z * 0.12)
            ew.keyframe_insert("scale", frame=f + 1)
            ew.scale = s
            ew.keyframe_insert("scale", frame=f + 3)
        f += rnd.randint(55, 100)


def sway(av: dict, f0: int, f1: int, amount: float = 0.04) -> None:
    """Idle body sway so the avatar never freezes."""
    root = av["root"]
    z0 = root.rotation_euler.z
    for i, f in enumerate(range(f0, f1 + 1, 12)):
        root.rotation_euler.z = z0 + math.sin(i * 0.9) * amount
        root.keyframe_insert("rotation_euler", index=2, frame=f)
