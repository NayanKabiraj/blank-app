"""Drawing library of the storybook look. Every function makes flat Blender meshes with an emission material (flat colour + gouache grain), so a frame looks like a printed painting.

Coordinates: the camera is orthographic, portrait, ortho_scale 16 -> the picture is x -4.5..4.5, y -8..8; z only orders layers (higher = nearer).
Import in a scene that already did `import bpy` (the bpy module) and put this folder on sys.path.
"""
import math
import random

import bmesh
import bpy
from mathutils import Vector

PAL = {"paper": "#F0DEB4", "paper_dk": "#DCC18A", "ink": "#3A2A1E", "ochre": "#D9A441", "gold": "#E3A83B", "turmeric": "#EBBB4A", "terracotta": "#B5523B", "rust": "#9C4A2B",
       "maroon": "#7A2E2E", "green": "#3F6B4F", "leaf": "#7F9F4F", "leaf_lt": "#A3B964", "indigo": "#2E3F6B", "teal": "#4E8F8C", "teal_dk": "#2F6A6C", "cream": "#FFF0CF", "pink": "#D98B7A",
       "stone": "#A58B6B", "stone_dk": "#6E5A45", "sky_dawn": "#F3C98B", "sky_top": "#E8A96B", "sky_day_top": "#8DC3C4", "sky_day": "#F6E3B0", "sky_dusk": "#E99A6B", "sky_dusk_top": "#7A5D8E", "white": "#FFF8E6"}


def lin(h):
    """#RRGGBB (sRGB, as painted) -> linear RGB for the shader."""
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)


_MATS = {}


def gouache(color, grain=0.12, key=None):
    """Flat emission colour darkened by a fine noise = hand-painted gouache. Returns (material, mix_node): mix_node.inputs[0] is the opacity (1 = opaque) so a shape can fade."""
    k = (color, grain, key)
    if k in _MATS:
        return _MATS[k]
    m = bpy.data.materials.new(f"g_{color}_{len(_MATS)}")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    em = nt.nodes.new("ShaderNodeEmission")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 38.0
    nz.inputs["Detail"].default_value = 6.0
    mul = nt.nodes.new("ShaderNodeMix")
    mul.data_type = "RGBA"
    mul.blend_type = "MULTIPLY"
    mul.inputs[0].default_value = grain
    r, g, b = lin(color)
    mul.inputs[6].default_value = (r, g, b, 1)
    mul.inputs[7].default_value = (0.55, 0.5, 0.45, 1)
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    nt.links.new(nz.outputs["Fac"], mul.inputs[0])
    nt.links.new(mul.outputs[2], em.inputs["Color"])
    em.inputs["Strength"].default_value = 1.0
    mix.inputs[0].default_value = 1.0
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0])
    mul.inputs[0].default_value = grain
    m.blend_method = "BLEND" if hasattr(m, "blend_method") else None
    _MATS[k] = (m, mix)
    return _MATS[k]


def cr(pts, closed=True, n=6):
    """Catmull-Rom smoothing of a control polygon (more points, soft curves)."""
    out = []
    N = len(pts)
    rng = range(N) if closed else range(N - 1)
    for i in rng:
        p0, p1, p2, p3 = pts[(i - 1) % N] if closed or i > 0 else pts[0], pts[i], pts[(i + 1) % N], pts[(i + 2) % N] if closed or i + 2 < N else pts[-1]
        for s in range(n):
            t = s / n
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t * t + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t ** 3) for j in (0, 1)))
    if not closed:
        out.append(tuple(pts[-1]))
    return out


def ellipse(rx, ry, n=40, rot=0.0):
    c, s = math.cos(rot), math.sin(rot)
    return [(rx * math.cos(2 * math.pi * k / n) * c - ry * math.sin(2 * math.pi * k / n) * s, rx * math.cos(2 * math.pi * k / n) * s + ry * math.sin(2 * math.pi * k / n) * c) for k in range(n)]


def scallop(R, lobes=12, depth=0.14, n=96):
    """A circle with rounded bumps (a curly mane, a flower)."""
    return [((R * (1 - depth + depth * abs(math.sin(lobes * a / 2)))) * math.cos(a), (R * (1 - depth + depth * abs(math.sin(lobes * a / 2)))) * math.sin(a)) for a in (2 * math.pi * k / n for k in range(n))]


def teardrop(L, W, n=24):
    """A paisley / leaf / flame: pointed tip up, round belly down."""
    pts = []
    for k in range(n):
        t = 2 * math.pi * k / n
        y = L * (math.sin(t / 2) ** 1.0) * (-math.cos(t / 2) + 0) if False else None
    for k in range(n):
        t = math.pi * k / (n - 1)
        pts.append((W * math.sin(t) * (1 - t / math.pi) ** 0.6 * 1.0, L * (math.cos(t) * -0.5 + 0.5) - L * 0.0))
    left = [(-x, y) for x, y in reversed(pts)]
    return pts + left[1:-1]


def shape(name, pts, color, loc=(0, 0, 0), z=0.0, outline=0.0, outline_color=None, parent=None, rot=0.0, scale=(1, 1), smooth=False, grain=0.12):
    """A filled polygon at loc (z orders layers). `outline` > 0 adds an ink border of that width (a slightly larger copy behind). Returns the object (outline object is its child)."""
    if smooth:
        pts = cr(pts)
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    vs = [bm.verts.new((x, y, 0)) for x, y in pts]
    for i in range(len(vs)):
        bm.edges.new((vs[i], vs[(i + 1) % len(vs)]))
    bmesh.ops.triangle_fill(bm, use_beauty=True, edges=bm.edges[:])
    bm.to_mesh(mesh)
    bm.free()
    o = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(o)
    o.location = (loc[0], loc[1], loc[2] + z)
    o.rotation_euler = (0, 0, rot)
    o.scale = (scale[0], scale[1], 1)
    mat, mix = gouache(color, grain)
    o.data.materials.append(mat)
    o["mix"] = 0
    if parent is not None:
        o.parent = parent
    if outline > 0:
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
        w, h = max(xs) - min(xs), max(ys) - min(ys)
        big = [((x - cx) * (1 + 2 * outline / max(w, 0.01)) + cx, (y - cy) * (1 + 2 * outline / max(h, 0.01)) + cy) for x, y in pts]
        ol = shape(name + "_ol", big, outline_color or PAL["ink"], (0, 0, -0.004), 0.0, 0, None, o, grain=0.05)
    return o


def mix_node(obj):
    """The opacity node of an object's material (key inputs[0].default_value to fade it)."""
    return obj.data.materials[0].node_tree.nodes["Mix Shader"]


def own_material(obj):
    """Give an object its own copy of its material so it can fade on its own."""
    obj.data.materials[0] = obj.data.materials[0].copy()
    return obj


def paper(width=9.0, height=16.0, z=-5.0, parent=None):
    """The handmade paper: warm cream with mottled fibres."""
    m = bpy.data.materials.new("paper")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 3.0; n1.inputs["Detail"].default_value = 4.0
    n2 = nt.nodes.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 180.0; n2.inputs["Detail"].default_value = 8.0
    ramp = nt.nodes.new("ShaderNodeMix"); ramp.data_type = "RGBA"; ramp.blend_type = "MIX"
    ramp.inputs[6].default_value = (*lin(PAL["paper"]), 1)
    ramp.inputs[7].default_value = (*lin(PAL["paper_dk"]), 1)
    mul = nt.nodes.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"; mul.inputs[0].default_value = 0.10
    mul.inputs[7].default_value = (0.6, 0.55, 0.5, 1)
    nt.links.new(tc.outputs["Object"], n1.inputs["Vector"]); nt.links.new(tc.outputs["Object"], n2.inputs["Vector"])
    nt.links.new(n1.outputs["Fac"], ramp.inputs[0]); nt.links.new(ramp.outputs[2], mul.inputs[6]); nt.links.new(n2.outputs["Fac"], mul.inputs[0])
    nt.links.new(mul.outputs[2], em.inputs["Color"]); nt.links.new(em.outputs[0], out.inputs[0])
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, z))
    o = bpy.context.object
    o.scale = (width, height, 1)
    o.data.materials.append(m)
    if parent is not None:
        o.parent = parent
    return o


def empty(name, loc=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(e)
    e.location = loc
    if parent is not None:
        e.parent = parent
    return e


def border(parent, z=9.0):
    """The ornamental frame: a maroon band, a gold line and a row of paisley and lotus shapes on all four sides (paint it in front of everything)."""
    W, H, t = 9.0, 16.0, 0.55
    ink = PAL["ink"]
    for (cx, cy, w, h) in ((0, H / 2 - t / 2, W, t), (0, -H / 2 + t / 2, W, t), (-W / 2 + t / 2, 0, t, H), (W / 2 - t / 2, 0, t, H)):
        shape("bd", [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], PAL["maroon"], (cx, cy, 0), z, parent=parent, grain=0.18)
    for (cx, cy, w, h) in ((0, H / 2 - t - 0.06, W - 2 * t, 0.09), (0, -H / 2 + t + 0.06, W - 2 * t, 0.09), (-W / 2 + t + 0.06, 0, 0.09, H - 2 * t), (W / 2 - t - 0.06, 0, 0.09, H - 2 * t)):
        shape("bg", [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], PAL["turmeric"], (cx, cy, 0), z + 0.01, parent=parent)
    # motifs along top and bottom (paisley pointing inward) and the two sides (diamonds)
    for k in range(9):
        x = -4.0 + k
        for sgn, y in ((1, H / 2 - t / 2), (-1, -H / 2 + t / 2)):
            shape("pais", teardrop(0.38, 0.17), PAL["turmeric"], (x, y - sgn * 0.19, 0), z + 0.02, parent=parent, rot=0 if sgn < 0 else math.pi)
            shape("dot", ellipse(0.06, 0.06, 12), PAL["cream"], (x + 0.5, y, 0), z + 0.02, parent=parent)
    for k in range(15):
        y = -7.0 + k
        for sgn, x in ((1, W / 2 - t / 2), (-1, -W / 2 + t / 2)):
            shape("dia", [(0, 0.16), (0.12, 0), (0, -0.16), (-0.12, 0)], PAL["turmeric"], (x, y, 0), z + 0.02, parent=parent)
    for (x, y) in ((-4.0, 7.5), (4.0, 7.5), (-4.0, -7.5), (4.0, -7.5)):
        shape("lotus", scallop(0.42, 8, 0.3, 64), PAL["terracotta"], (x, y, 0), z + 0.03, parent=parent, outline=0.04)
        shape("lotusc", ellipse(0.16, 0.16, 20), PAL["turmeric"], (x, y, 0), z + 0.04, parent=parent)


def lion(parent, scale=1.0, z=0.0):
    """A cut-out lion facing the camera. Returns a dict of the parts the scene animates: root, mane, head, mouth, brow_l, brow_r, eye_l, eye_r, tail, ear_l, ear_r."""
    root = empty("lion", (0, 0, z), parent)
    root.scale = (scale, scale, 1)
    P = {}
    ink = PAL["ink"]
    tailp = empty("tailp", (1.35, -1.0, 0), root)
    shape("tail", cr([(0, 0), (0.55, 0.2), (0.95, 0.75), (1.05, 1.3), (0.95, 1.1), (0.7, 0.5), (0.3, 0.0)], True), PAL["ochre"], (0, 0, 0), 0.1, 0.07, parent=tailp)
    shape("tuft", scallop(0.3, 6, 0.3, 36), PAL["maroon"], (1.0, 1.35, 0), 0.11, 0.05, parent=tailp)
    P["tail"] = tailp
    shape("body", ellipse(1.45, 1.25), PAL["ochre"], (0, -1.45, 0), 0.2, 0.09, parent=root, smooth=True)
    shape("belly", ellipse(0.85, 0.7), PAL["turmeric"], (0, -1.55, 0), 0.21, parent=root)
    for sx in (-0.75, 0.75):
        shape("leg", [(-0.3, 0.6), (0.3, 0.6), (0.34, -0.5), (-0.34, -0.5)], PAL["ochre"], (sx, -2.65, 0), 0.22, 0.07, parent=root, smooth=True)
        shape("paw", ellipse(0.42, 0.22), PAL["cream"], (sx, -3.2, 0), 0.23, 0.06, parent=root)
    mane = shape("mane", scallop(2.0, 14, 0.13), PAL["rust"], (0, 0.45, 0), 0.3, 0.1, parent=root)
    shape("mane2", scallop(1.65, 14, 0.12), "#B5652F", (0, 0.45, 0), 0.31, parent=root)
    P["mane"] = mane
    head = empty("head", (0, 0.45, 0), root)
    P["head"] = head
    ears = []
    for sx in (-1, 1):
        e = empty("earp", (sx * 1.0, 0.95, 0.4), head)
        shape("ear", ellipse(0.34, 0.34), PAL["ochre"], (0, 0, 0), 0.0, 0.07, parent=e)
        shape("earin", ellipse(0.18, 0.18), PAL["pink"], (0, 0, 0), 0.01, parent=e)
        ears.append(e)
    P["ear_l"], P["ear_r"] = ears
    shape("face", ellipse(1.28, 1.15), PAL["gold"], (0, 0, 0.5), 0.0, 0.09, parent=head, smooth=True)
    shape("muzzle", ellipse(0.68, 0.5), PAL["cream"], (0, -0.4, 0.52), 0.0, 0.06, parent=head)
    shape("nose", [(-0.2, 0.1), (0.2, 0.1), (0, -0.12)], PAL["maroon"], (0, -0.12, 0.54), 0.0, 0.03, parent=head, smooth=True)
    mouth = shape("mouth", ellipse(0.36, 0.3), "#5A1F1F", (0, -0.62, 0.53), 0.0, 0.03, parent=head)
    mouth.scale = (1, 0.12, 1)
    P["mouth"] = mouth
    shape("smile", cr([(-0.42, -0.5), (-0.2, -0.66), (0, -0.55), (0.2, -0.66), (0.42, -0.5)], False), PAL["ink"], (0, 0, 0.55), 0.0, parent=head) if False else None
    for sx in (-1, 1):
        for k in range(3):
            shape("whisk", ellipse(0.035, 0.035, 8), PAL["ink"], (sx * (0.3 + k * 0.11), -0.35 + (k - 1) * 0.07, 0.55), 0.0, parent=head)
    eyes, brows = [], []
    for sx in (-1, 1):
        ep = empty("eyep", (sx * 0.52, 0.28, 0.55), head)
        shape("eye", ellipse(0.3, 0.2, 24), PAL["cream"], (0, 0, 0), 0.0, 0.05, parent=ep)
        shape("iris", ellipse(0.11, 0.11, 16), PAL["ink"], (sx * 0.02, 0, 0.01), 0.0, parent=ep)
        shape("glint", ellipse(0.035, 0.035, 8), PAL["cream"], (sx * 0.02 + 0.04, 0.04, 0.02), 0.0, parent=ep)
        eyes.append(ep)
        bp = empty("browp", (sx * 0.55, 0.55, 0.56), head)
        shape("brow", [(-0.34, -0.06), (0.34, -0.06), (0.34, 0.08), (-0.34, 0.08)], PAL["maroon"], (0, 0, 0), 0.0, parent=bp, smooth=True)
        brows.append(bp)
    P["eye_l"], P["eye_r"] = eyes
    P["brow_l"], P["brow_r"] = brows
    P["root"] = root
    return P


def rabbit(parent, scale=1.0, z=0.0):
    """A cut-out rabbit with a teal scarf. Returns root, head, ear_l, ear_r, eye_l, eye_r, arm (a paw that can be raised), body."""
    root = empty("rabbit", (0, 0, z), parent)
    root.scale = (scale, scale, 1)
    P = {"root": root}
    shape("tail", ellipse(0.28, 0.28), PAL["white"], (0.7, -1.9, 0), 0.1, 0.06, parent=root)
    body = shape("body", ellipse(0.95, 1.25), PAL["cream"], (0, -1.35, 0), 0.2, 0.08, parent=root, smooth=True)
    shape("belly", ellipse(0.55, 0.8), PAL["white"], (0, -1.4, 0), 0.21, parent=root)
    for sx in (-0.45, 0.45):
        shape("foot", ellipse(0.4, 0.2), PAL["cream"], (sx, -2.55, 0), 0.22, 0.06, parent=root)
    arm = empty("armp", (0.65, -0.75, 0.3), root)
    shape("arm", [(-0.16, 0.0), (0.16, 0.0), (0.2, -0.75), (-0.2, -0.75)], PAL["cream"], (0, 0, 0), 0.0, 0.06, parent=arm, smooth=True)
    P["arm"] = arm
    shape("armL", [(-0.16, 0.0), (0.16, 0.0), (0.2, -0.75), (-0.2, -0.75)], PAL["cream"], (-0.65, -0.75, 0.3), 0.0, 0.06, parent=root, smooth=True)
    head = empty("head", (0, 0.1, 0), root)
    P["head"] = head
    ears = []
    for sx in (-1, 1):
        ep = empty("earp", (sx * 0.38, 0.85, 0.4), head)
        shape("ear", ellipse(0.2, 0.95), PAL["cream"], (0, 0.85, 0), 0.0, 0.07, parent=ep)
        shape("earin", ellipse(0.1, 0.7), PAL["pink"], (0, 0.82, 0.01), 0.0, parent=ep)
        ears.append(ep)
    P["ear_l"], P["ear_r"] = ears
    shape("face", ellipse(0.85, 0.78), PAL["cream"], (0, 0, 0.5), 0.0, 0.08, parent=head, smooth=True)
    for sx in (-1, 1):
        shape("cheek", ellipse(0.2, 0.13), PAL["pink"], (sx * 0.52, -0.2, 0.52), 0.0, parent=head)
    shape("nose", [(-0.12, 0.05), (0.12, 0.05), (0, -0.09)], PAL["terracotta"], (0, -0.12, 0.54), 0.0, 0.02, parent=head)
    shape("mouth", cr([(-0.14, -0.22), (0, -0.3), (0.14, -0.22)], False) + [(0.14, -0.25), (0, -0.33), (-0.14, -0.25)], PAL["ink"], (0, 0, 0.54), 0.0, parent=head)
    eyes = []
    for sx in (-1, 1):
        ep = empty("eyep", (sx * 0.3, 0.2, 0.55), head)
        shape("eye", ellipse(0.17, 0.2, 20), PAL["white"], (0, 0, 0), 0.0, 0.04, parent=ep)
        shape("iris", ellipse(0.09, 0.11, 14), PAL["ink"], (0, -0.01, 0.01), 0.0, parent=ep)
        shape("glint", ellipse(0.03, 0.03, 8), PAL["cream"], (0.03, 0.04, 0.02), 0.0, parent=ep)
        eyes.append(ep)
    P["eye_l"], P["eye_r"] = eyes
    shape("scarf", cr([(-0.8, -0.65), (0, -0.85), (0.8, -0.65), (0.75, -0.95), (0, -1.1), (-0.75, -0.95)], True), PAL["teal"], (0, 0, 0.6), 0.0, 0.05, parent=head)
    shape("scarft", [(0.45, -0.9), (0.85, -1.3), (0.95, -1.05), (0.65, -0.8)], PAL["teal_dk"], (0, 0, 0.61), 0.0, 0.04, parent=head)
    P["body"] = body
    return P


def tree(parent, x, y, h=6.0, w=0.45, canopy=2.0, z=0.0, color=None, trunk="#6B4A33"):
    """A storybook tree: a trunk and a cluster of leafy discs with ink-free soft edges. Returns the canopy object so it can sway."""
    root = empty("tree", (x, y, z), parent)
    shape("trunk", [(-w, 0), (w, 0), (w * 0.6, h), (-w * 0.6, h)], trunk, (0, 0, 0), 0.0, 0.05, parent=root, smooth=True)
    can = empty("canopy", (0, h, 0), root)
    cols = color or (PAL["green"], PAL["leaf"], PAL["leaf_lt"])
    for k, (dx, dy, r, c) in enumerate(((0, 0, canopy, cols[0]), (-canopy * 0.7, -canopy * 0.2, canopy * 0.75, cols[0]), (canopy * 0.7, -canopy * 0.25, canopy * 0.75, cols[0]),
                                        (-canopy * 0.2, canopy * 0.35, canopy * 0.65, cols[1]), (canopy * 0.35, canopy * 0.1, canopy * 0.5, cols[2]))):
        shape("leaf", scallop(r, 10, 0.1), c, (dx, dy, 0), 0.01 * k, 0.0, parent=can)
    return root, can


def hills(parent, y, color, amp=1.0, z=0.0, seed=1, width=11.0, depth=6.0, n=9):
    rnd = random.Random(seed)
    top = [(-width / 2 + width * i / (n - 1), y + amp * (0.5 + rnd.random() * 0.8)) for i in range(n)]
    pts = cr(top, False, 8)
    poly = [(-width / 2, y - depth)] + pts + [(width / 2, y - depth)]
    return shape("hill", poly, color, (0, 0, 0), z, 0.0, parent=parent)


def sky(parent, top, bottom, z=-4.0, bands=10, y0=-3.0, y1=8.0):
    """A banded sky (gouache washes): `bands` strips from `bottom` colour at y0 to `top` colour at y1."""
    def mixc(a, b, t):
        A, B = lin(a), lin(b)
        c = [A[i] * (1 - t) + B[i] * t for i in range(3)]
        return "#%02X%02X%02X" % tuple(int(255 * (x * 12.92 if x <= 0.0031308 else 1.055 * x ** (1 / 2.4) - 0.055)) for x in c)
    objs = []
    h = (y1 - y0) / bands
    for k in range(bands):
        y = y0 + k * h
        objs.append(shape("band", [(-5, y), (5, y), (5, y + h + 0.05), (-5, y + h + 0.05)], mixc(bottom, top, k / max(1, bands - 1)), (0, 0, 0), z + k * 0.001, parent=parent, grain=0.1))
    return objs


def sun(parent, x, y, r=1.1, z=-3.0, rays=16, color=None):
    """A mandala sun: a scalloped disc with a ring of pointed rays. Returns the root (spin it)."""
    root = empty("sun", (x, y, z), parent)
    for k in range(rays):
        a = 2 * math.pi * k / rays
        shape("ray", [(-0.16, r * 1.1), (0.16, r * 1.1), (0, r * 1.85)], PAL["turmeric"], (0, 0, 0), 0.0, parent=root, rot=a)
    shape("disc", scallop(r, 14, 0.07), color or PAL["terracotta"], (0, 0, 0), 0.02, 0.07, parent=root)
    shape("disc2", ellipse(r * 0.62, r * 0.62, 32), color and PAL["turmeric"] or PAL["turmeric"], (0, 0, 0), 0.03, parent=root)
    return root


# ------------------------------------------------------------------ added 7 Dec 2026 for the Monkey and the Crocodile
def monkey(parent, scale=1.0, z=0.0):
    """A cut-out monkey facing the camera, with a gold-edged maroon vest. Returns root, head, eye_l, eye_r, mouth (scale y opens it), arm_l, arm_r (pivots at the shoulder), tail (pivot), ear_l, ear_r."""
    root = empty("monkey", (0, 0, z), parent)
    root.scale = (scale, scale, 1)
    P = {"root": root}
    brown, dk, face = "#8A5A33", "#6B4426", "#EBC7A0"
    tailp = empty("tailp", (0.9, -1.2, 0), root)
    shape("tail", D_curl(), brown, (0, 0, 0), 0.1, 0.07, parent=tailp)
    P["tail"] = tailp
    shape("body", ellipse(0.95, 1.2), brown, (0, -1.3, 0), 0.2, 0.08, parent=root, smooth=True)
    shape("belly", ellipse(0.55, 0.75), face, (0, -1.35, 0), 0.21, parent=root)
    shape("vest", cr([(-0.9, -0.55), (-0.3, -0.35), (0, -0.7), (0.3, -0.35), (0.9, -0.55), (0.8, -1.5), (0, -1.75), (-0.8, -1.5)], True, 4), PAL["maroon"], (0, 0, 0), 0.22, 0.05, parent=root)
    shape("vtrim", [(-0.04, -0.7), (0.04, -0.7), (0.04, -1.7), (-0.04, -1.7)], PAL["turmeric"], (0, 0, 0.23), 0.0, parent=root)
    for sx in (-0.45, 0.45):
        shape("leg", [(-0.28, 0.5), (0.28, 0.5), (0.3, -0.3), (-0.3, -0.3)], brown, (sx, -2.45, 0), 0.19, 0.07, parent=root, smooth=True)
        shape("foot", ellipse(0.42, 0.2), face, (sx, -2.85, 0), 0.23, 0.06, parent=root)
    for key, sx in (("arm_l", -1), ("arm_r", 1)):
        ap = empty(key, (sx * 0.85, -0.7, 0.3), root)
        shape("arm", [(-0.2, 0.0), (0.2, 0.0), (0.24, -1.0), (-0.24, -1.0)], brown, (0, 0, 0), 0.0, 0.06, parent=ap, smooth=True)
        shape("hand", ellipse(0.26, 0.24), face, (0, -1.05, 0.01), 0.0, 0.05, parent=ap)
        P[key] = ap
    head = empty("head", (0, 0.15, 0), root)
    P["head"] = head
    ears = []
    for sx in (-1, 1):
        e = empty("earp", (sx * 1.0, 0.1, 0.4), head)
        shape("ear", ellipse(0.38, 0.38), brown, (0, 0, 0), 0.0, 0.06, parent=e)
        shape("earin", ellipse(0.24, 0.24), PAL["pink"], (0, 0, 0.01), 0.0, parent=e)
        ears.append(e)
    P["ear_l"], P["ear_r"] = ears
    shape("face", ellipse(0.95, 0.9), brown, (0, 0, 0.5), 0.0, 0.08, parent=head, smooth=True)
    shape("mask", cr([(-0.7, 0.35), (-0.25, 0.55), (0, 0.4), (0.25, 0.55), (0.7, 0.35), (0.75, -0.2), (0.35, -0.7), (-0.35, -0.7), (-0.75, -0.2)], True, 4), face, (0, 0, 0.52), 0.0, 0.0, parent=head)
    shape("nose", ellipse(0.1, 0.07, 10), dk, (0, -0.12, 0.54), 0.0, parent=head)
    for sx in (-1, 1):
        shape("nostril", ellipse(0.025, 0.025, 6), PAL["ink"], (sx * 0.05, -0.12, 0.55), 0.0, parent=head)
    mouth = shape("mouth", ellipse(0.3, 0.26), "#5A1F1F", (0, -0.42, 0.53), 0.0, 0.03, parent=head)
    mouth.scale = (1, 0.15, 1)
    P["mouth"] = mouth
    eyes = []
    for sx in (-1, 1):
        ep = empty("eyep", (sx * 0.34, 0.2, 0.55), head)
        shape("eye", ellipse(0.2, 0.22, 20), PAL["white"], (0, 0, 0), 0.0, 0.04, parent=ep)
        shape("iris", ellipse(0.1, 0.12, 14), PAL["ink"], (0, -0.01, 0.01), 0.0, parent=ep)
        shape("glint", ellipse(0.03, 0.03, 8), PAL["cream"], (0.03, 0.04, 0.02), 0.0, parent=ep)
        eyes.append(ep)
    P["eye_l"], P["eye_r"] = eyes
    return P


def D_curl():
    """A curly monkey tail as a thick polygon."""
    pts = []
    for k in range(14):
        t = k / 13
        pts.append((0.1 + 1.1 * t + 0.35 * math.sin(t * 5), 0.15 * t + 1.7 * t ** 1.3 * (1 - 0.3 * t)))
    back = [(x - 0.22, y - 0.05) for x, y in reversed(pts)]
    return pts + back


def crocodile(parent, scale=1.0, z=0.0):
    """A side-view crocodile facing +X (mirror the root for the other way). Returns root, jaw (pivot: rotate z negative to open), tail (pivot), eye."""
    root = empty("croc", (0, 0, z), parent)
    root.scale = (scale, scale, 1)
    P = {"root": root}
    g, gd, bel = "#4F7F4A", "#3A5E3A", "#BFCB7B"
    tailp = empty("tailp", (-2.2, 0.05, 0), root)
    shape("tail", cr([(0, 0.5), (-1.4, 0.35), (-2.6, 0.0), (-1.4, -0.05), (0, -0.55)], True, 5), g, (0, 0, 0), 0.1, 0.07, parent=tailp)
    P["tail"] = tailp
    shape("body", ellipse(2.5, 0.85), g, (0, 0, 0), 0.2, 0.08, parent=root, smooth=True)
    shape("belly", ellipse(2.2, 0.35), bel, (0.1, -0.45, 0), 0.21, parent=root)
    for k in range(8):
        shape("scute", [(-0.18, 0), (0.18, 0), (0, 0.3)], gd, (-1.9 + k * 0.55, 0.74 - 0.04 * abs(k - 3.5) * 0.5, 0), 0.22, parent=root)
    for sx in (-1.3, 1.1):
        shape("leg", [(-0.25, 0.3), (0.25, 0.3), (0.3, -0.5), (-0.3, -0.5)], gd, (sx, -0.7, 0), 0.19, 0.06, parent=root, smooth=True)
    head = empty("head", (2.0, 0.1, 0), root)
    shape("snout", cr([(-0.4, 0.55), (1.2, 0.45), (2.1, 0.35), (2.25, 0.1), (1.8, 0.0), (-0.4, 0.0)], True, 4), g, (0, 0, 0.3), 0.0, 0.07, parent=head)
    for k in range(6):
        shape("tooth", [(-0.07, 0), (0.07, 0), (0, -0.2)], PAL["white"], (0.5 + k * 0.28, 0.02, 0.32), 0.0, parent=head)
    jaw = empty("jaw", (0.0, 0.0, 0.25), head)
    shape("jaw", cr([(-0.3, 0.0), (1.9, 0.0), (2.0, -0.28), (1.0, -0.42), (-0.3, -0.45)], True, 4), "#6F9A5F", (0, 0, 0), 0.0, 0.07, parent=jaw)
    shape("jawin", ellipse(0.9, 0.12), "#7A2E2E", (0.9, -0.06, 0.01), 0.0, parent=jaw)
    for k in range(5):
        shape("tooth", [(-0.07, 0), (0.07, 0), (0, 0.2)], PAL["white"], (0.6 + k * 0.28, -0.02, 0.02), 0.0, parent=jaw)
    P["jaw"] = jaw
    ep = empty("eyep", (0.2, 0.62, 0.35), head)
    shape("bump", ellipse(0.38, 0.34), g, (0, 0, 0), 0.0, 0.07, parent=ep)
    eye = empty("eye", (0.05, 0.03, 0.02), ep)
    shape("e", ellipse(0.2, 0.2, 16), PAL["turmeric"], (0, 0, 0), 0.0, 0.03, parent=eye)
    shape("p", ellipse(0.06, 0.15, 10), PAL["ink"], (0, 0, 0.01), 0.0, parent=eye)
    P["eye"] = eye
    shape("nostril", ellipse(0.06, 0.04, 8), PAL["ink"], (2.0, 0.28, 0.33), 0.0, parent=head)
    P["head"] = head
    return P


def river(parent, y=-3.6, depth=3.0, z=0.0, cols=("#5E9EA0", "#4E8F8C", "#3C7C80"), width=11.0):
    """Layered wavy water bands; returns the list of band objects (slide them sideways for a flowing river)."""
    objs = []
    for i, c in enumerate(cols):
        yy = y - i * depth / len(cols)
        pts = [(-width / 2, yy - depth)]
        n = 20
        for k in range(n + 1):
            x = -width / 2 + width * k / n
            pts.append((x, yy + 0.18 * math.sin(k * 1.7 + i)))
        pts.append((width / 2, yy - depth))
        objs.append(shape("water", pts, c, (0, 0, 0), z + 0.01 * i, parent=parent, grain=0.18))
    return objs


def jamun(parent, x, y, h=6.0, z=0.0):
    """A jamun tree: dark leafy crown with purple fruit; returns (root, crown, fruits)."""
    root, crown = tree(parent, x, y, h, 0.5, 2.2, z, color=("#335C45", "#497F52", "#6F9A5F"))
    fruits = []
    for k, (dx, dy) in enumerate(((-1.4, -0.9), (0.2, -1.5), (1.3, -0.6), (-0.4, 0.1), (0.8, 0.5), (-1.9, 0.1))):
        fruits.append(shape("jam", ellipse(0.2, 0.26, 14), "#5B2D6B", (dx, dy, 0.2), 0.0, 0.03, parent=crown))
    return root, crown, fruits


def heart_icon(parent, scale=1.0, color=None, z=0.0):
    """A flat painted heart (an icon for speech bubbles)."""
    pts = []
    for k in range(40):
        t = 2 * math.pi * k / 40
        pts.append((scale * 0.16 * 16 * math.sin(t) ** 3 / 16 * 1.0, scale * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 16 * 0.6))
    return shape("heart", pts, color or PAL["terracotta"], (0, 0, z), 0.0, 0.04 * scale, parent=parent)


def elephant(parent, scale=1.0, z=0.0):
    """A cut-out elephant facing the camera: big ears that flap, a swinging trunk, tusks, thick legs. Returns root, head, trunk (pivot), ear_l, ear_r (pivots), eye_l, eye_r, brow_l, brow_r (pivots), body."""
    root = empty("elephant", (0, 0, z), parent)
    root.scale = (scale, scale, 1)
    P = {"root": root}
    G1, G2, PK = "#8F98B0", "#A9B1C6", "#D98B9A"
    for sx in (-0.95, 0.95):
        shape("leg", [(-0.5, 0.7), (0.5, 0.7), (0.55, -0.8), (-0.55, -0.8)], G1, (sx, -2.6, 0), 0.2, 0.08, parent=root, smooth=True)
        for k in (-0.25, 0.25):
            shape("nail", ellipse(0.16, 0.12), PAL["cream"], (sx + k, -3.35, 0), 0.23, 0.03, parent=root)
    body = shape("body", ellipse(2.0, 1.6), G1, (0, -1.1, 0), 0.25, 0.1, parent=root, smooth=True)
    shape("belly", ellipse(1.2, 0.9), G2, (0, -1.4, 0), 0.26, parent=root)
    P["body"] = body
    head = empty("head", (0, 0.35, 0), root)
    P["head"] = head
    ears = []
    for sx in (-1, 1):
        e = empty("earp", (sx * 1.05, 0.5, 0.3), head)
        shape("ear", ellipse(1.1, 1.25), "#7B849D", (sx * 0.9, 0, 0), 0.0, 0.09, parent=e, smooth=True)
        shape("earin", ellipse(0.75, 0.9), PK, (sx * 0.95, 0, 0.01), 0.0, parent=e)
        ears.append(e)
    P["ear_l"], P["ear_r"] = ears
    shape("face", ellipse(1.25, 1.35), G1, (0, 0, 0.5), 0.0, 0.1, parent=head, smooth=True)
    for sx in (-1, 1):
        shape("tusk", [(-0.12, 0), (0.12, 0), (0.05, -0.9), (-0.02, -1.0)], PAL["cream"], (sx * 0.52, -0.55, 0.55), 0.0, 0.04, parent=head, rot=sx * 0.2)
    tp = empty("trunkp", (0, -0.2, 0.6), head)
    shape("trunk", cr([(-0.34, 0.2), (0.34, 0.2), (0.4, -1.0), (0.3, -1.9), (0.05, -2.5), (-0.2, -2.1), (-0.1, -1.4), (-0.3, -0.9)], True, 5), G1, (0, 0, 0), 0.0, 0.08, parent=tp, smooth=False)
    for k in range(4):
        shape("wr", [(-0.3, 0), (0.3, 0), (0.3, 0.05), (-0.3, 0.05)], G2, (0.05, -0.4 - k * 0.45, 0.01), 0.0, parent=tp)
    P["trunk"] = tp
    eyes, brows = [], []
    for sx in (-1, 1):
        ep = empty("eyep", (sx * 0.5, 0.4, 0.6), head)
        shape("eye", ellipse(0.2, 0.17, 18), PAL["cream"], (0, 0, 0), 0.0, 0.04, parent=ep)
        shape("iris", ellipse(0.09, 0.09, 12), PAL["ink"], (0, 0, 0.01), 0.0, parent=ep)
        eyes.append(ep)
        bp = empty("browp", (sx * 0.52, 0.72, 0.62), head)
        shape("brow", [(-0.3, -0.05), (0.3, -0.05), (0.3, 0.07), (-0.3, 0.07)], "#5C657C", (0, 0, 0), 0.0, parent=bp, smooth=True)
        brows.append(bp)
    P["eye_l"], P["eye_r"] = eyes
    P["brow_l"], P["brow_r"] = brows
    return P
