"""Scene builders. `build_scene(spec)` makes the set for a topic family, the lighting, the camera move, the avatar, the callout text and the effects, all timed to the spec's beats.

spec (JSON, made by shorts.cinematic3d.director): family, look {palette,lighting,camera,layout,fx,seed}, duration, fps, beats [{t, kind, text}], narration {envelope [per frame]}, demo (optional), title, avatar (bool), font.
`demo` names a purpose-built demonstration (see DEMOS); without one, the family's generic set is used, so any topic renders something suitable."""
from __future__ import annotations

import math

import bpy
from mathutils import Vector

from . import avatar as AV
from . import camera as CM
from . import fx as FX
from . import lighting as LT
from . import materials as M
from .core import hex_rgba, lerp, set_interpolation, set_world, smooth, key, seeded


def _sphere(name: str, radius: float, loc, mat=None, seg: int = 48):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, radius=radius, location=loc)
    ob = bpy.context.object
    ob.name = name
    for p in ob.data.polygons:
        p.use_smooth = True
    if mat:
        M.assign(ob, mat)
    return ob


def _frame(t: float, fps: int) -> int:
    return int(round(t * fps)) + 1


# ------------------------------------------------------------------ demos (purpose-built explainer sets)
def demo_seasons(spec: dict, pal: dict) -> Vector:
    """Why do we have seasons: a glowing Sun, a tilted Earth moving along its orbit, the axis drawn as a line, light hitting the northern half more directly later in the shot."""
    fps, dur = spec["fps"], spec["duration"]
    f_end = _frame(dur, fps)
    sun = _sphere("Sun", 2.1, (-7.0, 0, 0), M.emissive("SunM", "#ffcf6b", 14.0), 48)
    halo = _sphere("SunHalo", 2.9, (-7.0, 0, 0), M.glass_halo("SunHaloM", "#ffb347", 1.4), 40)
    halo.visible_shadow = False
    earth = _sphere("Earth", 1.15, (0, 0, 0), M.planet("EarthM", "#0b3d91", "#2f7d32", seed=2.4, emit=0.15), 56)
    pivot = bpy.data.objects.new("EarthTilt", None)
    bpy.context.scene.collection.objects.link(pivot)
    earth.parent = pivot
    pivot.rotation_euler = (0, math.radians(23.4), 0)
    # spin about its own (tilted) axis
    earth.rotation_euler = (0, 0, 0)
    earth.keyframe_insert("rotation_euler", frame=1)
    earth.rotation_euler = (0, 0, math.radians(360 * 1.2))
    earth.keyframe_insert("rotation_euler", frame=f_end)
    set_interpolation(earth, "LINEAR")
    # orbit: Earth travels an arc around the Sun
    c = Vector((-7.0, 0, 0))
    R = 7.0
    for i in range(0, f_end, 2):
        t = i / max(1, f_end)
        a = lerp(-0.30, 0.22, smooth(t))
        pivot.location = c + Vector((math.cos(a) * R, math.sin(a) * R, 0))
        pivot.keyframe_insert("location", frame=i + 1)
    pivot.keyframe_insert("location", frame=f_end)
    # axis line + orbit ring drawn in
    FX.draw_curve(FX.ring_points(c, R, 160, a0=-0.9, a1=0.9), 2, _frame(1.6, fps), pal["primary"], 0.035, 2.5, "Orbit")
    ax = FX.draw_curve([Vector((0, -0.3, -1.9)), Vector((0, -0.3, 1.9))], _frame(2.6, fps), _frame(3.3, fps), pal["accent"], 0.03, 5.0, "Axis")
    ax.parent = pivot
    ax.location = (0, 0, 0)
    ax.rotation_euler = (0, 0, 0)
    # a small marker on the northern hemisphere that glows when it faces the Sun
    mk = _sphere("Marker", 0.11, (0.0, -0.25, 1.1), M.emissive("MarkerM", pal["accent"], 9.0), 16)
    mk.parent = pivot
    LT_SUBJECT = Vector((-1.0, 0, 0))
    spec["_subject"] = (-1.0, 0.0, 0.0)
    spec["_light_target"] = (0.0, 0.0, 0.0)
    spec["_sun"] = (-7.0, 0.0, 0.0)
    return Vector((0.0, 0.0, 0.0))


def _generic_set(spec: dict, pal: dict) -> Vector:
    """A family-appropriate hero set for topics without a purpose-built demo."""
    fam = spec["family"]
    rnd = seeded(spec["look"]["seed"])
    if fam == "space":
        planet = _sphere("Planet", 2.0, (0, 0, 0), M.planet("PlanetM", pal["primary"], pal["accent"], seed=rnd.uniform(1, 9)))
        FX.draw_curve(FX.ring_points(Vector((0, 0, 0)), 3.4, 120, tilt=0.5), 2, 24, pal["primary"], 0.03, 3.0, "Ring")
        return Vector((0, 0, 0))
    if fam == "technology":
        for i in range(7):
            bpy.ops.mesh.primitive_cube_add(size=1.0, location=(rnd.uniform(-2.6, 2.6), rnd.uniform(-1.5, 1.5), rnd.uniform(-1.4, 1.6)))
            ob = bpy.context.object
            ob.scale = (rnd.uniform(0.5, 1.1),) * 3
            ob.rotation_euler = (rnd.uniform(0, 3), rnd.uniform(0, 3), rnd.uniform(0, 3))
            M.assign(ob, M.glossy(f"Cube{i}", pal["primary"] if i % 2 else pal["accent"], 0.25, 0.8))
        bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, -2.2))
        M.assign(bpy.context.object, M.grid_floor("Grid", pal["bg"], pal["primary"], 14.0))
        return Vector((0, 0, 0))
    if fam == "myth":
        for sx, col in ((-1.9, pal["primary"]), (1.9, pal["accent"])):
            bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=1.25, depth=0.35, location=(sx, 0, -1.0))
            M.assign(bpy.context.object, M.glossy("Pedestal", "#222233", 0.3, 0.6))
            _sphere("Orb", 0.9, (sx, 0, 0.15), M.glossy("Orb", col, 0.2, 0.0, col, 1.5))
        return Vector((0, 0, 0))
    if fam == "history":
        for i in range(5):
            bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.32, depth=rnd.uniform(2.2, 3.6), location=(-3 + i * 1.5, rnd.uniform(-0.4, 0.4), -0.2))
            M.assign(bpy.context.object, M.cartoon("Stone", "#cdb890", 0.9))
        bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, -2.0))
        M.assign(bpy.context.object, M.cartoon("Ground", "#6b4a2f", 0.95))
        return Vector((0, 0, 0))
    if fam == "nature":
        bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, -1.6))
        M.assign(bpy.context.object, M.cartoon("Grass", "#3c7a3a", 0.9))
        for i in range(9):
            x, y = rnd.uniform(-5, 5), rnd.uniform(-2, 4)
            bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=0.7, depth=rnd.uniform(1.6, 2.6), location=(x, y, -0.5))
            M.assign(bpy.context.object, M.cartoon("Tree", "#1f5a2c", 0.8))
        return Vector((0, 0, 0))
    # science
    for i in range(6):
        _sphere(f"Atom{i}", rnd.uniform(0.35, 0.7), (rnd.uniform(-2, 2), rnd.uniform(-1, 1), rnd.uniform(-1.2, 1.2)), M.glossy(f"AtomM{i}", pal["primary"] if i % 2 else pal["accent"], 0.2, 0.0), 32)
    return Vector((0, 0, 0))


DEMOS = {"seasons": demo_seasons}


# ------------------------------------------------------------------ scene
def build_scene(spec: dict) -> dict:
    scene = bpy.context.scene
    fps, dur = spec["fps"], spec["duration"]
    f_end = _frame(dur, fps)
    look = spec["look"]
    pal = look["palette"]
    set_world(scene, pal["bg"], 0.35)
    subject = DEMOS[spec["demo"]](spec, pal) if spec.get("demo") in DEMOS else _generic_set(spec, pal)
    sub = Vector(spec.get("_subject", tuple(subject)))
    # effects
    if "stars" in look["fx"] or spec["family"] == "space":
        FX.starfield(f_end, 60.0, 3, 120, look["seed"], "#ffffff", 1.6, Vector((0, 0, 0)))
    if "dust" in look["fx"]:
        FX.dust(f_end, sub + Vector((0, -3.5, 0.3)), 4.5, 36, look["seed"] + 3, "#ffe9c8", 2.4)
    # lights
    lights = LT.preset(look["lighting"], sub, pal, 1.0)
    if spec.get("demo") == "seasons":
        sun_pos = Vector(spec["_sun"])
        s = bpy.data.lights.new("SunPoint", "POINT")
        s.energy = 14000
        s.color = (1.0, 0.82, 0.55)
        s.shadow_soft_size = 1.6
        so = bpy.data.objects.new("SunPoint", s)
        so.location = sun_pos
        scene.collection.objects.link(so)
        for k, v in lights.items():
            if k == "key":
                v.hide_render = True            # the Sun object is the key in this shot
            if k == "rim":
                v.data.energy *= 0.12
        LT.god_rays(sun_pos + Vector((2.2, 0, 0)), Vector((0, 0, 0)), "#ffb347", 5.0, 0.7, 0.07, 2)
    # camera
    cam = CM.make_camera(lens=34 if spec["family"] != "technology" else 45)
    span = spec.get("span", 7.5)
    CM.apply_rig(cam, look["camera"], sub, 1, f_end, look["layout"], span, look["seed"], shake=0.01, rack_focus=spec.get("rack_focus", True))
    # callouts on the beats
    font = spec.get("font")
    for b in spec.get("beats", []):
        if b["kind"] == "text":
            f_in = _frame(b["t"], fps)
            f_out = _frame(b["t"] + b.get("hold", 2.0), fps)
            pos = Vector(b.get("pos", (sub.x + 0.2, sub.y - 0.2, sub.z + 2.4)))
            FX.reveal_text(b["text"], pos, f_in, f_out, b.get("size", min(0.85, 7.5 / max(len(l) for l in b["text"].split("\n")))), b.get("color", pal["primary"]), 0.04, 3.5, font)
            FX.sparkle_burst(pos + Vector((0, 0, -0.5)), f_in, pal["accent"], 14, 1.2, look["seed"] + f_in, 12)
    # avatar
    av = None
    if spec.get("avatar", True):
        # parent the avatar to the camera so it stays in the lower corner (picture-in-world presenter)
        av = AV.build((0, 0, 0), 1.0)
        av["root"].parent = cam
        side = 1.0 if look["layout"] != "subject_right" else -1.0
        av["root"].location = (0.36 * side, -0.98, -2.2)
        av["root"].rotation_euler = (-math.pi / 2, 0, math.radians(-16 * side))
        av["root"].scale = (0.26, 0.26, 0.26)
        env = spec.get("narration", {}).get("envelope") or []
        if env:
            AV.speak(av, env, 1, fps, look["seed"])
        AV.sway(av, 1, f_end)
        fl = bpy.data.lights.new("AvatarFill", "POINT")
        fl.energy, fl.shadow_soft_size, fl.color = 60, 1.5, (1.0, 0.95, 0.9)
        fo = bpy.data.objects.new("AvatarFill", fl)
        fo.parent = cam
        fo.location = (0.0, -0.4, -0.8)
        scene.collection.objects.link(fo)
        for b in spec.get("beats", []):
            if b["kind"] == "pose":
                AV.pose(av, b["pose"], max(1, _frame(b["t"], fps)))
        AV.pose(av, "idle", 1)
    return {"camera": cam, "avatar": av, "frames": f_end}
