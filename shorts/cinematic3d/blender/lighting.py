"""Lighting presets. Each returns the lights it made so scenes can animate them. All use cheap analytic lights: no volume rendering, no HDRI files."""
from __future__ import annotations

import math

import bpy
from mathutils import Vector

from .core import hex_rgba
from . import materials as M


def _light(kind: str, name: str, loc, color: str, energy: float, size: float = 2.0, target: Vector | None = None, spot_deg: float = 40):
    d = bpy.data.lights.new(name, kind)
    d.color = hex_rgba(color)[:3]
    d.energy = energy
    if kind in ("AREA",):
        d.size = size
    if kind == "SUN":
        d.angle = math.radians(2.0)
    if kind == "POINT":
        d.shadow_soft_size = size
    if kind == "SPOT":
        d.spot_size = math.radians(spot_deg)
        d.spot_blend = 0.4
        d.shadow_soft_size = size
    ob = bpy.data.objects.new(name, d)
    ob.location = Vector(loc)
    bpy.context.scene.collection.objects.link(ob)
    if target is not None and kind != "POINT":
        ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return ob


def preset(name: str, subject: Vector, palette: dict, scale: float = 1.0) -> dict:
    """sun_rim | studio_three_point | golden_hour_fog | neon_edge | split_stage | soft_daylight"""
    s = subject
    k = {}
    if name == "sun_rim":
        k["key"] = _light("SUN", "Key", (s.x - 6, s.y - 4, s.z + 5), "#fff1d6", 4.5, target=s)
        k["rim"] = _light("AREA", "Rim", (s.x + 5 * scale, s.y + 4 * scale, s.z + 1), palette["primary"], 900 * scale ** 2, 6 * scale, s)
        k["fill"] = _light("AREA", "Fill", (s.x + 3 * scale, s.y - 7 * scale, s.z - 2), "#3a4a7a", 120 * scale ** 2, 8 * scale, s)
    elif name == "studio_three_point":
        k["key"] = _light("AREA", "Key", (s.x - 4 * scale, s.y - 5 * scale, s.z + 4 * scale), "#ffffff", 700 * scale ** 2, 4 * scale, s)
        k["fill"] = _light("AREA", "Fill", (s.x + 5 * scale, s.y - 4 * scale, s.z + 1 * scale), palette["primary"], 260 * scale ** 2, 5 * scale, s)
        k["rim"] = _light("AREA", "Rim", (s.x + 1 * scale, s.y + 5 * scale, s.z + 3 * scale), palette["accent"], 600 * scale ** 2, 4 * scale, s)
    elif name == "golden_hour_fog":
        k["key"] = _light("SUN", "Sun", (s.x - 8, s.y - 3, s.z + 2.5), "#ffb36b", 6.5, target=s)
        k["fill"] = _light("AREA", "Sky", (s.x, s.y - 6 * scale, s.z + 6 * scale), "#7aa2ff", 220 * scale ** 2, 10 * scale, s)
    elif name == "neon_edge":
        k["key"] = _light("AREA", "Key", (s.x - 3 * scale, s.y - 5 * scale, s.z + 2 * scale), palette["primary"], 900 * scale ** 2, 3 * scale, s)
        k["rim"] = _light("AREA", "Rim", (s.x + 4 * scale, s.y + 3 * scale, s.z + 2 * scale), palette["accent"], 900 * scale ** 2, 3 * scale, s)
        k["fill"] = _light("POINT", "Glow", (s.x, s.y - 2 * scale, s.z + 3 * scale), "#ffffff", 120 * scale ** 2, 1.5)
    elif name == "split_stage":
        k["left"] = _light("SPOT", "Myth", (s.x - 4 * scale, s.y - 5 * scale, s.z + 5 * scale), palette["primary"], 1500 * scale ** 2, 1.0, s - Vector((2 * scale, 0, 0)), 38)
        k["right"] = _light("SPOT", "Truth", (s.x + 4 * scale, s.y - 5 * scale, s.z + 5 * scale), palette["accent"], 1500 * scale ** 2, 1.0, s + Vector((2 * scale, 0, 0)), 38)
        k["fill"] = _light("AREA", "Fill", (s.x, s.y - 8 * scale, s.z + 2 * scale), "#ffffff", 200 * scale ** 2, 10 * scale, s)
    else:  # soft_daylight
        k["key"] = _light("SUN", "Sun", (s.x - 5, s.y - 6, s.z + 8), "#fff4e0", 4.0, target=s)
        k["fill"] = _light("AREA", "Sky", (s.x, s.y - 4 * scale, s.z + 5 * scale), "#a8c8ff", 300 * scale ** 2, 12 * scale, s)
    return k


def god_rays(origin: Vector, target: Vector, color: str, length: float = 12.0, width: float = 3.0, strength: float = 0.6, count: int = 3):
    """Fake light shafts: a few long transparent emissive cones from the light towards the subject. Costs nothing compared with volume scattering."""
    rays = []
    d = (Vector(target) - Vector(origin))
    for i in range(count):
        bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=width * (0.5 + 0.35 * i), radius2=0.05, depth=length, location=Vector(origin) + d.normalized() * length * 0.5)
        ob = bpy.context.object
        ob.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
        M.assign(ob, M.glass_halo(f"Ray{i}", color, strength / (1 + i)))
        ob.visible_shadow = False
        rays.append(ob)
    return rays
