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


def demo_pythagoras(spec: dict, pal: dict) -> Vector:
    """3-4-5 right triangle: unit tiles of the 3x3 and 4x4 squares fly onto the 5x5 square on the hypotenuse and exactly fill it (9 + 16 = 25). The picture is the proof."""
    fps = spec["fps"]
    rnd = seeded(spec["look"]["seed"])
    A, B, C = Vector((0, 0, 0)), Vector((-4, 0, 0)), Vector((0, 0, 3))
    # triangle slab
    me = bpy.data.meshes.new("Tri")
    y0, y1 = -0.18, 0.18
    vs = [(A.x, y0, A.z), (B.x, y0, B.z), (C.x, y0, C.z), (A.x, y1, A.z), (B.x, y1, B.z), (C.x, y1, C.z)]
    me.from_pydata(vs, [], [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)])
    me.update()
    tri = bpy.data.objects.new("Triangle", me)
    bpy.context.scene.collection.objects.link(tri)
    M.assign(tri, M.glossy("TriM", "#e9eef7", 0.3, 0.0, "#e9eef7", 0.25))
    tri.scale = (0.001, 0.001, 0.001)
    tri.keyframe_insert("scale", frame=1)
    tri.scale = (1, 1, 1)
    tri.keyframe_insert("scale", frame=_frame(0.8, fps))
    ang = math.radians(-36.87)
    u, n = Vector((0.8, 0, 0.6)), Vector((-0.6, 0, 0.8))
    mat_a = M.glossy("TileA", pal["accent"], 0.35, 0.0, pal["accent"], 0.5)      # the 3x3 square
    mat_b = M.glossy("TileB", pal["primary"], 0.35, 0.0, pal["primary"], 0.5)    # the 4x4 square
    starts = [(Vector((i + 0.5, 0, j + 0.5)), mat_a) for i in range(3) for j in range(3)] + [(Vector((-(i + 0.5), 0, -(j + 0.5))), mat_b) for i in range(4) for j in range(4)]
    block = [(i, j) for i in range(2, 5) for j in range(2, 5)]                       # far 3x3 corner of the big square takes the 9 tiles
    rest = [(i, j) for i in range(5) for j in range(5) if (i, j) not in block]       # the L-shaped rest takes the 16
    slots = block + rest
    t_fly0, t_fly1 = 3.4, 7.2
    for k, ((p0, mat), (si, sj)) in enumerate(zip(starts, slots)):
        target = B + u * (si + 0.5) + n * (sj + 0.5)
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=p0)
        t = bpy.context.object
        t.name = f"Tile{k}"
        M.assign(t, mat)
        base = (0.9, 0.36, 0.9)
        pop = 0.3 + rnd.uniform(0, 1.1)
        f_pop0, f_pop1 = _frame(pop, fps), _frame(pop + 0.45, fps)
        t.scale = (0.001, 0.001, 0.001)
        t.keyframe_insert("scale", frame=max(1, f_pop0 - 1))
        for i in range(1, 7):
            e = FX_out_back(i / 6)
            t.scale = (base[0] * e, base[1] * e, base[2] * e)
            t.keyframe_insert("scale", frame=f_pop0 + int((f_pop1 - f_pop0) * i / 6))
        fa = _frame(t_fly0 + (k / len(starts)) * (t_fly1 - t_fly0 - 1.4) + rnd.uniform(0, 0.25), fps)
        fb = fa + int(1.3 * fps)
        for f in range(fa, fb + 1, 2):
            s_ = smooth((f - fa) / max(1, fb - fa))
            pos = p0.lerp(target, s_) + Vector((0, -2.6 * math.sin(math.pi * s_), 0))
            t.location = pos
            t.rotation_euler = (0, ang * s_, 0)
            t.keyframe_insert("location", frame=f)
            t.keyframe_insert("rotation_euler", frame=f)
        t.location, t.rotation_euler = target, (0, ang, 0)
        t.keyframe_insert("location", frame=fb + 1)
        t.keyframe_insert("rotation_euler", frame=fb + 1)
    # outlines drawn in: the two leg squares first, the hypotenuse square when the tiles start to travel
    sq3 = [Vector(v) for v in ((0, 0, 0), (3, 0, 0), (3, 0, 3), (0, 0, 3), (0, 0, 0))]
    sq4 = [Vector(v) for v in ((0, 0, 0), (-4, 0, 0), (-4, 0, -4), (0, 0, -4), (0, 0, 0))]
    sq5 = [B, B + u * 5, B + u * 5 + n * 5, B + n * 5, B]
    FX.draw_curve(sq3, _frame(0.6, fps), _frame(1.4, fps), pal["accent"], 0.05, 3.0, "Sq3")
    FX.draw_curve(sq4, _frame(0.8, fps), _frame(1.6, fps), pal["primary"], 0.05, 3.0, "Sq4")
    FX.draw_curve(sq5, _frame(2.6, fps), _frame(3.5, fps), "#ffffff", 0.06, 4.0, "Sq5")
    spec["span"] = 19.0
    spec["_subject"] = (-1.5, 0.0, 1.5)
    spec["_light_scale"] = 3.2
    spec["_text_offset"] = (1.0, -1.2, 6.9)
    spec["_text_scale"] = 1.8
    return Vector((-1.5, 0.0, 1.5))


def _wedge(name: str, i: int, n: int, r_in: float, r_out: float, depth: float, mat, gap: float = 0.012):
    """Voussoir i of n: a wedge of the half ring between angles pi (left) and 0 (right), in the XZ plane."""
    a0 = math.pi - (i / n) * math.pi - gap
    a1 = math.pi - ((i + 1) / n) * math.pi + gap
    P = lambda r, a, y: (r * math.cos(a), y, r * math.sin(a))
    vs = [P(r_in, a0, -depth / 2), P(r_out, a0, -depth / 2), P(r_out, a1, -depth / 2), P(r_in, a1, -depth / 2),
          P(r_in, a0, depth / 2), P(r_out, a0, depth / 2), P(r_out, a1, depth / 2), P(r_in, a1, depth / 2)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)])
    me.update()
    for pl in me.polygons:
        pl.use_smooth = False
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    M.assign(ob, mat)
    return ob


def _arrow(name: str, origin: Vector, phi: float, length: float, color: str, parent=None):
    """A flat arrow in the XZ plane pointing along local +X rotated by phi about Y (phi=0 right, pi left, pi/2 down, -pi/2 up). Returns the pivot empty (scale it to animate)."""
    piv = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(piv)
    piv.location = origin
    piv.rotation_euler = (0, phi, 0)
    mat = M.emissive(name + "M", color, 5.0)
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.13, depth=length * 0.72, location=(0, 0, 0))
    sh = bpy.context.object
    sh.rotation_euler = (0, math.pi / 2, 0)
    sh.location = (length * 0.36, 0, 0)
    M.assign(sh, mat)
    sh.parent = piv
    bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=0.38, depth=length * 0.3, location=(0, 0, 0))
    hd = bpy.context.object
    hd.rotation_euler = (0, math.pi / 2, 0)
    hd.location = (length * 0.85, 0, 0)
    M.assign(hd, mat)
    hd.parent = piv
    if parent is not None:
        piv.parent = parent
    piv.scale = (0.001, 0.001, 0.001)
    return piv


def _ks(ob, t0: float, t1: float, a, b, fps: int, prop: str = "scale", overshoot: bool = True, hold_before: bool = True) -> None:
    """Key `prop` from a to b between seconds t0 and t1 (smooth, optional overshoot)."""
    f0, f1 = _frame(t0, fps), _frame(t1, fps)
    if hold_before and f0 > 1:
        setattr(ob, prop, a)
        ob.keyframe_insert(prop, frame=f0 - 1)
    n = max(2, f1 - f0)
    for i in range(n + 1):
        e = FX_out_back(i / n) if overshoot else smooth(i / n)
        setattr(ob, prop, tuple(x + (y - x) * e for x, y in zip(a, b)))
        ob.keyframe_insert(prop, frame=f0 + i)


def demo_arch(spec: dict, pal: dict) -> Vector:
    """How an arch holds itself up, timed to the narration (spec['phases'] = seconds): voussoirs are set on a wooden centring and the keystone locks it, the load squeezes the stones along a thrust line, the arch pushes
    sideways, the supports resist, a flatter arch pushes harder, and in a row of arches the neighbours cancel each other's push so only the end supports are braced."""
    fps, dur = spec["fps"], spec["duration"]
    ph = spec["phases"]
    N, R_IN, R_OUT, DEPTH = 11, 3.0, 3.8, 1.3
    stone_a, stone_b = M.cartoon("StoneA", "#cdbb9d", 0.85), M.cartoon("StoneB", "#b8a587", 0.85)
    key_mat = M.glossy("Keystone", pal["accent"], 0.4, 0.0, pal["accent"], 0.6)
    ground_mat = M.cartoon("GroundM", "#4a4338", 0.95)
    pier_mat = M.cartoon("PierM", "#8f826c", 0.9)
    world = bpy.data.objects.new("World", None)
    bpy.context.scene.collection.objects.link(world)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, -2.6))
    gr = bpy.context.object
    gr.scale = (60, 5, 2.0)
    M.assign(gr, ground_mat)
    gr.parent = world

    def build_arch(x0: float, tag: str, t_build: float, t_span: float, flat: bool = False):
        grp = bpy.data.objects.new(f"Arch{tag}", None)
        bpy.context.scene.collection.objects.link(grp)
        grp.location = (x0, 0, 0)
        grp.parent = world
        sz = bpy.data.objects.new(f"Stones{tag}", None)
        bpy.context.scene.collection.objects.link(sz)
        sz.parent = grp
        sz.scale = (1, 1, 0.6 if flat else 1.0)
        order = [0, 10, 1, 9, 2, 8, 3, 7, 4, 6, 5]        # springers first, keystone last
        stones = {}
        for k, i in enumerate(order):
            st = _wedge(f"V{tag}{i}", i, N, R_IN, R_OUT, DEPTH, key_mat if i == N // 2 else (stone_a if i % 2 else stone_b))
            st.parent = sz
            t0 = t_build + (k / len(order)) * t_span
            st.scale = (0.001, 0.001, 0.001)
            st.keyframe_insert("scale", frame=max(1, _frame(t0, fps) - 1))
            st.location = (0, 0, 3.0)                       # drops in from above
            st.keyframe_insert("location", frame=max(1, _frame(t0, fps) - 1))
            dd = max(0.5, (t_span / len(order)) * 1.25)      # drops overlap, so something is always moving
            st.scale = (1, 1, 1)
            st.keyframe_insert("scale", frame=_frame(t0 + 0.3, fps))
            st.location = (0, 0, 0)
            st.keyframe_insert("location", frame=_frame(t0 + dd, fps))
            stones[i] = st
        piers = []
        for sx in (-1, 1):
            bpy.ops.mesh.primitive_cube_add(size=1.0, location=(sx * (R_IN + R_OUT) / 2, 0, -0.95))
            pr = bpy.context.object
            pr.scale = ((R_OUT - R_IN) + 0.5, DEPTH + 0.1, 1.9)
            M.assign(pr, pier_mat)
            pr.parent = grp
            piers.append(pr)
        return grp, sz, stones, piers

    t_b, t_sq, t_th, t_ask, t_fl, t_ar, t_key = ph["blocks"], ph["squeeze"], ph["thrust"], ph["ask"], ph["flat"], ph["arcade"], ph["key"]
    c_grp, c_sz, c_stones, c_piers = build_arch(0.0, "C", 0.3, max(2.0, t_sq - 0.3 - 1.8))
    # wooden centring: drawn in with the first stones, removed when the keystone has locked the arch
    cen = FX.draw_curve(FX.ring_points(Vector((0, 0, 0)), R_IN - 0.12, 60, tilt=math.pi / 2, a0=0.0, a1=math.pi), 2, _frame(1.6, fps), "#8b5a2b", 0.09, 1.2, "Centring")
    cen.parent = c_grp
    _ks(cen, t_sq - 0.8, t_sq - 0.2, (1, 1, 1), (0.001, 0.001, 0.001), fps, overshoot=False)
    # load arrows on the top, the thrust line through the stones
    loads = [_arrow(f"Load{k}", Vector((x, 0, R_OUT + 2.8)), math.pi / 2, 2.2, pal["primary"], c_grp) for k, x in enumerate((-1.4, 0.0, 1.4))]
    for k, a in enumerate(loads):
        _ks(a, t_sq + 0.2 + 0.15 * k, t_sq + 0.9 + 0.15 * k, (0.001,) * 3, (1, 1, 1), fps)
    line = FX.draw_curve(FX.ring_points(Vector((0, 0, 0)), (R_IN + R_OUT) / 2, 80, tilt=math.pi / 2, a0=0.0, a1=math.pi), _frame(t_sq + 1.2, fps), _frame(t_sq + 3.0, fps), "#ffffff", 0.07, 5.0, "ThrustLine")
    line.parent = c_sz
    for a in loads:
        _ks(a, t_th - 0.6, t_th - 0.1, (1, 1, 1), (0.001,) * 3, fps, overshoot=False)
    # thrust: sideways arrows at the springing, the piers give a little, then resist (green) while the arch stays up
    th = [_arrow(f"Thrust{k}", Vector((sx * (R_OUT + 0.15), 0, 0.5)), 0.0 if sx > 0 else math.pi, 2.4, "#ff9f43", c_grp) for k, sx in enumerate((1, -1))]
    res = [_arrow(f"Resist{k}", Vector((sx * (R_OUT + 3.0), 0, -0.4)), math.pi if sx > 0 else 0.0, 2.2, "#4dff88", c_grp) for k, sx in enumerate((1, -1))]
    for a in th:
        _ks(a, t_th + 0.2, t_th + 0.9, (0.001,) * 3, (1, 1, 1), fps)
    for sx, pr in zip((-1, 1), c_piers):
        x0 = pr.location.x
        _ks(pr, t_th + 0.9, t_th + 1.8, (x0, 0, -0.95), (x0 + sx * 0.35, 0, -0.95), fps, "location", False)
        _ks(pr, t_ask + 0.8, t_ask + 1.6, (x0 + sx * 0.35, 0, -0.95), (x0, 0, -0.95), fps, "location", False)
    for a in res:
        _ks(a, t_ask + 0.8, t_ask + 1.5, (0.001,) * 3, (1, 1, 1), fps)
    # flatter arch: the stones squash, the push grows
    _ks(c_sz, t_fl + 0.2, t_fl + 2.0, (1, 1, 1), (1, 1, 0.6), fps, overshoot=False)
    for a in th:
        _ks(a, t_fl + 0.4, t_fl + 2.0, (1, 1, 1), (1.7, 1.2, 1.2), fps, overshoot=False)
    for a in res:
        _ks(a, t_fl + 0.4, t_fl + 2.0, (1, 1, 1), (1.4, 1.2, 1.2), fps, overshoot=False)
    # a row of arches: the whole set shrinks to fit, two neighbours appear, the push between arches cancels, only the end supports stay braced
    L_gap = R_IN + R_OUT + 0.4
    _ks(world, t_ar - 0.2, t_ar + 1.6, (1, 1, 1), (0.42, 0.42, 0.42), fps, overshoot=False)
    nb = []
    for sx, tag in ((-1, "L"), (1, "R")):
        grp, sz, stones, piers = build_arch(sx * L_gap, tag, t_ar + 0.8, 2.0, flat=True)
        nb.append((sx, grp, piers))
    ends = []
    for sx, grp, piers in nb:
        outer = _arrow(f"EndThrust{sx}", Vector((sx * (R_OUT + 0.15), 0, 0.5)), 0.0 if sx > 0 else math.pi, 2.4, "#ff9f43", grp)
        _ks(outer, t_ar + 2.6, t_ar + 3.2, (0.001,) * 3, (1.5, 1.2, 1.2), fps)
        ends.append(outer)
        # inner push toward the centre arch: it meets the centre arch's own push and the two cancel
        inner = _arrow(f"InnerThrust{sx}", Vector((-sx * (R_OUT + 0.15), 0, 0.5)), math.pi if sx > 0 else 0.0, 2.4, "#ff9f43", grp)
        _ks(inner, t_ar + 2.6, t_ar + 3.2, (0.001,) * 3, (1.5, 1.2, 1.2), fps)
        _ks(inner, t_ar + 4.0, t_ar + 4.6, (1.5, 1.2, 1.2), (0.001,) * 3, fps, overshoot=False)
    for a, sx in zip(th, (1, -1)):
        _ks(a, t_ar + 4.0, t_ar + 4.6, (1.7, 1.2, 1.2), (0.001,) * 3, fps, overshoot=False)
    for a in res:
        _ks(a, t_ar + 4.0, t_ar + 4.6, (1.4, 1.2, 1.2), (0.001,) * 3, fps, overshoot=False)
    for sx, grp, piers in nb:
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(sx * (R_OUT + 1.8), 0, -0.6))
        bt = bpy.context.object
        bt.scale = (0.001, 0.001, 0.001)
        M.assign(bt, pier_mat)
        bt.parent = grp
        _ks(bt, t_ar + 4.3, t_ar + 5.0, (0.001,) * 3, (3.0, DEPTH + 0.4, 2.8), fps)
        r2 = _arrow(f"EndResist{sx}", Vector((sx * (R_OUT + 3.9), 0, -0.4)), math.pi if sx > 0 else 0.0, 2.2, "#4dff88", grp)
        _ks(r2, t_ar + 4.9, t_ar + 5.5, (0.001,) * 3, (1.2, 1.2, 1.2), fps)
    # a slow sway of the whole set (about 4 degrees) keeps the picture alive in every hold and shows the arch is 3D
    for f in range(1, _frame(dur, fps) + 1, 12):
        world.rotation_euler = (0, 0, 0.07 * math.sin(2 * math.pi * (f / fps) / 15.0))
        world.keyframe_insert("rotation_euler", frame=f)
    # the quiz: the keystone pulses
    ks = c_stones[N // 2]
    _ks(ks, t_key + 0.4, t_key + 0.9, (1, 1, 1), (1.18, 1.18, 1.18), fps)
    _ks(ks, t_key + 1.6, t_key + 2.0, (1.18, 1.18, 1.18), (1, 1, 1), fps, overshoot=False)
    spec["span"] = 16.0
    spec["_subject"] = (0.0, 0.0, 1.2)
    spec["_light_scale"] = 2.6
    spec["_text_offset"] = (0.0, -1.2, 7.4)
    spec["_text_scale"] = 1.7
    return Vector((0.0, 0.0, 1.2))


def FX_out_back(t: float) -> float:
    from .core import out_back
    return out_back(t)


DEMOS = {"seasons": demo_seasons, "pythagoras": demo_pythagoras, "arch": demo_arch}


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
    lights = LT.preset(look["lighting"], sub, pal, spec.get("_light_scale", 1.0))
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
            off = spec.get("_text_offset", (0.2, -0.2, 2.4))
            pos = Vector(b.get("pos", (sub.x + off[0], sub.y + off[1], sub.z + off[2])))
            FX.reveal_text(b["text"], pos, f_in, f_out, b.get("size", min(0.85, 7.5 / max(len(l) for l in b["text"].split("\n"))) * spec.get("_text_scale", 1.0)), b.get("color", pal["primary"]), 0.04, 3.5, font)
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
