"""Visual effects built from keyframed geometry: star layers with parallax, dust motes, sparkle bursts, drawn curves, revealed text, trails and object transformations. All cheap and deterministic."""
from __future__ import annotations

import math

import bpy
from mathutils import Vector

from . import materials as M
from .core import hex_rgba, lerp, out_back, seeded, set_interpolation, smooth


def _link(ob):
    bpy.context.scene.collection.objects.link(ob)
    return ob


def starfield(frames: int, radius: float = 70.0, layers: int = 3, per_layer: int = 130, seed: int = 1, color: str = "#ffffff", drift: float = 1.2, center: Vector = Vector((0, 0, 0))):
    """Stars in depth layers; nearer layers drift faster, which is the parallax. One shared mesh, many linked objects (cheap)."""
    rnd = seeded(seed)
    mesh = bpy.data.meshes.new("StarMesh")
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1.0)
    src = bpy.context.object
    mesh = src.data
    bpy.data.objects.remove(src, do_unlink=True)
    mat = M.emissive("Star", color, 8.0)
    stars = []
    for ly in range(layers):
        parent = bpy.data.objects.new(f"StarLayer{ly}", None)
        _link(parent)
        r = radius * (0.55 + 0.25 * ly)
        for _ in range(per_layer):
            th, ph = rnd.uniform(0, 6.283), math.acos(rnd.uniform(-1, 1))
            ob = bpy.data.objects.new("s", mesh)
            ob.location = center + Vector((r * math.sin(ph) * math.cos(th), r * math.sin(ph) * math.sin(th), r * math.cos(ph)))
            sz = rnd.uniform(0.05, 0.16) * (1 + ly * 0.6)
            ob.scale = (sz, sz, sz)
            ob.parent = parent
            ob.data.materials.clear() if False else None
            if not ob.data.materials:
                ob.data.materials.append(mat)
            _link(ob)
            stars.append(ob)
        parent.rotation_euler = (0, 0, 0)
        parent.keyframe_insert("rotation_euler", frame=1)
        parent.rotation_euler = (0.0, 0.0, drift * 0.01 * (ly + 1))
        parent.keyframe_insert("rotation_euler", frame=frames)
        set_interpolation(parent, "LINEAR")
    return stars


def dust(frames: int, center: Vector, box: float = 6.0, count: int = 50, seed: int = 2, color: str = "#ffffff", strength: float = 3.0):
    """Floating motes near the camera: sells depth and scale. They drift slowly and twinkle (scale pulse)."""
    rnd = seeded(seed)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1.0)
    proto = bpy.context.object
    mesh = proto.data
    bpy.data.objects.remove(proto, do_unlink=True)
    mat = M.emissive("Mote", color, strength)
    out = []
    for i in range(count):
        ob = bpy.data.objects.new(f"m{i}", mesh)
        if not mesh.materials:
            mesh.materials.append(mat)
        p0 = center + Vector((rnd.uniform(-box, box), rnd.uniform(-box, box * 0.4), rnd.uniform(-box * 0.6, box * 0.6)))
        v = Vector((rnd.uniform(-0.4, 0.4), rnd.uniform(-0.3, 0.3), rnd.uniform(0.05, 0.5)))
        s0 = rnd.uniform(0.02, 0.06)
        ob.location = p0
        ob.scale = (s0, s0, s0)
        _link(ob)
        ob.keyframe_insert("location", frame=1)
        ob.location = p0 + v * (frames / 24.0)
        ob.keyframe_insert("location", frame=frames)
        set_interpolation(ob, "LINEAR")
        out.append(ob)
    return out


def sparkle_burst(origin: Vector, frame: int, color: str = "#ffffff", n: int = 18, radius: float = 1.6, seed: int = 5, life: int = 14):
    """A radial burst of points that fly out and shrink to nothing (a hit, a reveal, a transformation beat)."""
    rnd = seeded(seed)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.5)
    proto = bpy.context.object
    mesh = proto.data
    bpy.data.objects.remove(proto, do_unlink=True)
    mat = M.emissive("Spark", color, 10.0)
    mesh.materials.append(mat)
    for i in range(n):
        ob = bpy.data.objects.new(f"sp{i}", mesh)
        a, b = rnd.uniform(0, 6.283), rnd.uniform(-1, 1)
        d = Vector((math.sqrt(1 - b * b) * math.cos(a), math.sqrt(1 - b * b) * math.sin(a), b))
        ob.location = origin
        ob.scale = (0, 0, 0)
        _link(ob)
        ob.keyframe_insert("scale", frame=frame - 1)
        ob.keyframe_insert("location", frame=frame - 1)
        ob.scale = (0.22, 0.22, 0.22)
        ob.keyframe_insert("scale", frame=frame + 2)
        ob.location = origin + d * radius * rnd.uniform(0.6, 1.0)
        ob.keyframe_insert("location", frame=frame + life)
        ob.scale = (0, 0, 0)
        ob.keyframe_insert("scale", frame=frame + life)


def draw_curve(points: list[Vector], f0: int, f1: int, color: str = "#ffffff", thickness: float = 0.05, strength: float = 4.0, name: str = "Line"):
    """An animated line that draws itself (bevel factor 0 -> 1): diagram arrows, orbits, connections."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    sp = cu.splines.new("POLY")
    sp.points.add(len(points) - 1)
    for p, v in zip(sp.points, points):
        p.co = (v.x, v.y, v.z, 1)
    cu.bevel_depth = thickness
    cu.bevel_resolution = 2
    cu.use_fill_caps = True
    cu.bevel_factor_start = 0.0
    cu.bevel_factor_end = 0.0
    cu.keyframe_insert("bevel_factor_end", frame=f0)
    cu.bevel_factor_end = 1.0
    cu.keyframe_insert("bevel_factor_end", frame=f1)
    ob = bpy.data.objects.new(name, cu)
    ob.data.materials.append(M.emissive(name + "M", color, strength))
    _link(ob)
    return ob


def ring_points(center: Vector, radius: float, n: int = 96, tilt: float = 0.0, a0: float = 0.0, a1: float = 6.2832):
    out = []
    for i in range(n + 1):
        a = lerp(a0, a1, i / n)
        p = Vector((math.cos(a) * radius, math.sin(a) * radius, 0))
        p = Vector((p.x, p.y * math.cos(tilt) - p.z * math.sin(tilt), p.y * math.sin(tilt) + p.z * math.cos(tilt)))
        out.append(center + p)
    return out


def reveal_text(text: str, location: Vector, f_in: int, f_out: int | None = None, size: float = 0.6, color: str = "#ffffff", extrude: float = 0.05, strength: float = 3.0, font: str | None = None, align: str = "CENTER", name: str = "Txt"):
    """Extruded 3D text that pops in (overshoot) and optionally fades out; faces -Y so the camera sees it. `font` is a .ttf path (needed for Devanagari)."""
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = text
    cu.size = size
    cu.extrude = extrude
    cu.align_x = align
    cu.align_y = "CENTER"
    if font:
        try:
            cu.font = bpy.data.fonts.load(font)
        except Exception:  # noqa: BLE001
            pass
    ob = bpy.data.objects.new(name, cu)
    ob.location = location
    ob.rotation_euler = (math.pi / 2, 0, 0)
    ob.data.materials.append(M.emissive(name + "M", color, strength))
    _link(ob)
    ob.scale = (0.001, 0.001, 0.001)
    ob.keyframe_insert("scale", frame=max(1, f_in - 1))
    n = 8
    for i in range(1, n + 1):
        s = max(0.001, out_back(i / n))
        ob.scale = (s, s, s)
        ob.keyframe_insert("scale", frame=f_in + i)
    if f_out:
        ob.keyframe_insert("scale", frame=f_out)
        ob.scale = (0.001, 0.001, 0.001)
        ob.keyframe_insert("scale", frame=f_out + 6)
    return ob


def trail(obj, f0: int, f1: int, step: int = 3, color: str = "#ffffff", size: float = 0.08, strength: float = 4.0):
    """Motion trail: small glowing dots left where the object has been, fading by scale."""
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=size)
    proto = bpy.context.object
    mesh = proto.data
    bpy.data.objects.remove(proto, do_unlink=True)
    mesh.materials.append(M.emissive("Trail", color, strength))
    scene = bpy.context.scene
    for f in range(f0, f1, step):
        scene.frame_set(f)
        pos = obj.matrix_world.translation.copy()
        d = bpy.data.objects.new("t", mesh)
        d.location = pos
        d.scale = (0, 0, 0)
        _link(d)
        d.keyframe_insert("scale", frame=max(1, f - 1))
        d.scale = (1, 1, 1)
        d.keyframe_insert("scale", frame=f)
        d.scale = (0, 0, 0)
        d.keyframe_insert("scale", frame=f + 24)
    scene.frame_set(1)


def transform_between(obj, f0: int, f1: int, to_scale=None, to_rot=None, to_loc=None):
    """Smooth object transformation over [f0, f1] (scale, rotation, location in one call)."""
    obj.keyframe_insert("location", frame=f0)
    obj.keyframe_insert("rotation_euler", frame=f0)
    obj.keyframe_insert("scale", frame=f0)
    if to_loc is not None:
        obj.location = Vector(to_loc)
    if to_rot is not None:
        obj.rotation_euler = to_rot
    if to_scale is not None:
        obj.scale = to_scale
    obj.keyframe_insert("location", frame=f1)
    obj.keyframe_insert("rotation_euler", frame=f1)
    obj.keyframe_insert("scale", frame=f1)
