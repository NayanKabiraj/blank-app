"""Cinematic Storybook v2 drawing library (owner kit "panchatantra-animation-studio-v2", 7 Dec 2026): lush painterly layers, gradients, translucent light, jointed characters.

Everything is flat Blender geometry with an emission material (gradient + paint grain + optional opacity), so it renders cheaply on a CPU yet reads as a painted frame.
Shapes are built at unit size and scaled by their object, so one material serves every size. Coordinates: the picture is x -4.5..4.5, y -8..8 at zoom 1 (orthographic).
Use after `import bpy`; builds on draw.py (palette, empty, cr, ellipse, teardrop, scallop).
"""
import math
import random

import bmesh
import bpy

from draw import PAL, lin, cr, ellipse, scallop, teardrop, empty

_M2 = {}


def _norm(h):
    return h if h.startswith("#") else PAL[h]


def gmat(a, b=None, dx=0.0, dy=1.0, alpha=1.0, grain=0.10):
    """Emission gradient from colour a (low end) to b (high end) along direction (dx, dy) in the object's unit space, with paint grain and opacity. Cached. Returns (material, mix_node)."""
    a, b = _norm(a), _norm(b or a)
    k = (a, b, round(dx, 2), round(dy, 2), round(alpha, 3), grain)
    if k in _M2:
        return _M2[k]
    m = bpy.data.materials.new("m2")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    em = nt.nodes.new("ShaderNodeEmission")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    mx = nt.nodes.new("ShaderNodeMath"); mx.operation = "MULTIPLY"; mx.inputs[1].default_value = dx
    my = nt.nodes.new("ShaderNodeMath"); my.operation = "MULTIPLY"; my.inputs[1].default_value = dy
    ad = nt.nodes.new("ShaderNodeMath"); ad.operation = "ADD"
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs[1].default_value = -1.0; mr.inputs[2].default_value = 1.0
    mr.clamp = True
    cm = nt.nodes.new("ShaderNodeMix"); cm.data_type = "RGBA"
    cm.inputs[6].default_value = (*lin(a), 1)
    cm.inputs[7].default_value = (*lin(b), 1)
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 9.0; nz.inputs["Detail"].default_value = 6.0
    gm = nt.nodes.new("ShaderNodeMix"); gm.data_type = "RGBA"; gm.blend_type = "MULTIPLY"
    gm.inputs[7].default_value = (0.62, 0.58, 0.52, 1)
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    nt.links.new(sep.outputs["X"], mx.inputs[0]); nt.links.new(sep.outputs["Y"], my.inputs[0])
    nt.links.new(mx.outputs[0], ad.inputs[0]); nt.links.new(my.outputs[0], ad.inputs[1])
    nt.links.new(ad.outputs[0], mr.inputs[0]); nt.links.new(mr.outputs[0], cm.inputs[0])
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    nt.links.new(cm.outputs[2], gm.inputs[6])
    gs = nt.nodes.new("ShaderNodeMath"); gs.operation = "MULTIPLY"; gs.inputs[1].default_value = grain
    nt.links.new(nz.outputs["Fac"], gs.inputs[0])
    nt.links.new(gs.outputs[0], gm.inputs[0])
    nt.links.new(gm.outputs[2], em.inputs["Color"])
    mix.inputs[0].default_value = alpha
    nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0])
    _M2[k] = (m, mix)
    return _M2[k]


def shape2(name, pts, a, b=None, loc=(0, 0, 0), z=0.0, parent=None, rot=0.0, scale=(1, 1), dx=0.0, dy=1.0, alpha=1.0, grain=0.10, smooth=False, outline=0.0, ocol="#3A2A1E", oalpha=1.0):
    """A gradient-painted polygon. `pts` are in local units; the mesh is stored normalised and the object scaled, so materials are shared. outline > 0 draws a darker copy behind."""
    if smooth:
        pts = cr(pts)
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    s = max(max(xs) - min(xs), max(ys) - min(ys), 1e-3) / 2
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    vs = [bm.verts.new(((x - cx) / s, (y - cy) / s, 0)) for x, y in pts]
    for i in range(len(vs)):
        bm.edges.new((vs[i], vs[(i + 1) % len(vs)]))
    bmesh.ops.triangle_fill(bm, use_beauty=True, edges=bm.edges[:])
    bm.to_mesh(mesh)
    bm.free()

    def make(mat_pair, extra, zz):
        o = bpy.data.objects.new(name, mesh)
        bpy.context.scene.collection.objects.link(o)
        c, sn = math.cos(rot), math.sin(rot)
        ox, oy = cx * scale[0], cy * scale[1]
        o.location = (loc[0] + ox * c - oy * sn, loc[1] + ox * sn + oy * c, loc[2] + z + zz)
        o.rotation_euler = (0, 0, rot)
        o.scale = (s * scale[0] * extra, s * scale[1] * extra, 1)
        o.data = mesh
        if not o.data.materials:
            o.data.materials.append(mat_pair[0])
        else:
            o.data.materials[0] = mat_pair[0]
        if parent is not None:
            o.parent = parent
        return o
    if outline > 0:
        # the outline object shares the mesh but needs its own material slot: duplicate the mesh data
        ome = mesh.copy()
        ob = bpy.data.objects.new(name + "_ol", ome)
        bpy.context.scene.collection.objects.link(ob)
        c, sn = math.cos(rot), math.sin(rot)
        ox, oy = cx * scale[0], cy * scale[1]
        ob.location = (loc[0] + ox * c - oy * sn, loc[1] + ox * sn + oy * c, loc[2] + z - 0.003)
        ob.rotation_euler = (0, 0, rot)
        k = 1 + outline / s
        ob.scale = (s * scale[0] * k, s * scale[1] * k, 1)
        ome.materials.append(gmat(ocol, ocol, alpha=oalpha, grain=0.05)[0])
        if parent is not None:
            ob.parent = parent
    mp = gmat(a, b, dx, dy, alpha, grain)
    o = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(o)
    c, sn = math.cos(rot), math.sin(rot)
    ox, oy = cx * scale[0], cy * scale[1]
    o.location = (loc[0] + ox * c - oy * sn, loc[1] + ox * sn + oy * c, loc[2] + z)
    o.rotation_euler = (0, 0, rot)
    o.scale = (s * scale[0], s * scale[1], 1)
    mesh.materials.append(mp[0])
    if parent is not None:
        o.parent = parent
    return o


# ------------------------------------------------------------------ scenery
def leaf(parent, x, y, L, W, rot, a, b, z=0.0, alpha=1.0):
    return shape2("leaf", teardrop(L, W), a, b, (x, y, 0), z, parent, rot=rot, alpha=alpha, grain=0.12)


def foliage(parent, cx, cy, spread, n, seed, pal=("#2C6B4A", "#4C9A4F", "#9CCB5A"), z=0.0, L=(1.0, 1.7), droop=0.0):
    """A leafy mass: n overlapping leaves fanning out of (cx, cy); dark at the back, light tips in front."""
    rnd = random.Random(seed)
    out = []
    for k in range(n):
        ang = rnd.uniform(0, 2 * math.pi)
        r = rnd.random() ** 0.7 * spread
        x, y = cx + r * math.cos(ang), cy + r * math.sin(ang) * 0.75 - droop * r * 0.2
        ln = rnd.uniform(*L)
        t = rnd.random()
        a, b = (pal[0], pal[1]) if t < 0.5 else (pal[1], pal[2])
        out.append(leaf(parent, x, y, ln, ln * 0.38, ang - math.pi / 2 + rnd.uniform(-0.5, 0.5), a, b, z + k * 0.0008))
    return out


def big_leaf(parent, x, y, s, rot, z=0.0, a="#1F5E3F", b="#6FB04A"):
    """A broad tropical leaf with a lighter midrib (foreground framing)."""
    o = shape2("bl", teardrop(2.6 * s, 1.0 * s), a, b, (x, y, 0), z, parent, rot=rot, dy=1.0)
    shape2("rib", [(-0.04 * s, 0.1 * s), (0.04 * s, 0.1 * s), (0.02 * s, 2.3 * s), (-0.02 * s, 2.3 * s)], "#CFE69A", "#E8F4B8", (x, y, 0), z + 0.002, parent, rot=rot)
    return o


def rock(parent, x, y, w, h, seed, z=0.0):
    rnd = random.Random(seed)
    pts = [(w * 0.5 * math.cos(a) * (0.85 + 0.2 * rnd.random()), h * 0.5 * math.sin(a) * (0.9 + 0.15 * rnd.random())) for a in (2 * math.pi * k / 12 for k in range(12))]
    o = shape2("rock", pts, "#6B4A33", "#B88A5C", (x, y, 0), z, parent, smooth=True, outline=0.03, ocol="#4A3322", grain=0.2)
    shape2("rockhi", ellipse(w * 0.22, h * 0.12, 12), "#E2BE8A", "#F3D9A8", (x - w * 0.12, y + h * 0.22, 0), z + 0.003, parent, alpha=0.7)
    return o


def hibiscus(parent, x, y, s, z=0.0, rot=0.0):
    out = []
    for k in range(5):
        a = rot + 2 * math.pi * k / 5
        out.append(shape2("pet", teardrop(1.0 * s, 0.55 * s), "#D9442F", "#FF8A6B", (x, y, 0), z + 0.001 * k, parent, rot=a - math.pi / 2 + math.pi, dy=1.0))
    shape2("hc", ellipse(0.18 * s, 0.18 * s, 12), "#FFD35A", "#FFE9A0", (x, y, 0), z + 0.01, parent)
    return out


def mountains(parent, y, top_col, bot_col, seed, width=26, z=0.0, alpha=1.0, amp=1.8):
    rnd = random.Random(seed)
    n = int(width / 1.4)
    top = [(-width / 2 + width * i / n, y + amp * (0.3 + rnd.random() * 0.9)) for i in range(n + 1)]
    pts = [(-width / 2, y - 6)] + cr(top, False, 6) + [(width / 2, y - 6)]
    return shape2("mt", pts, bot_col, top_col, (0, 0, 0), z, parent, alpha=alpha, grain=0.08, dy=1.0)


def haze(parent, y, h, width=30, alpha=0.35, col="#FFF1CF", z=0.0):
    return shape2("haze", [(-width / 2, y), (width / 2, y), (width / 2, y + h), (-width / 2, y + h)], col, col, (0, 0, 0), z, parent, alpha=alpha, grain=0.02)


def rays(parent, x, y, n=6, z=0.0, alpha=0.16):
    out = []
    for k in range(n):
        out.append(shape2("ray", [(-0.35, 0), (0.35, 0), (1.6 + k * 0.2, -16), (0.2, -16)], "#FFF3B0", "#FFE58A", (x - 0.6 * k, y, 0), z + 0.001 * k, parent, rot=-0.42 + k * 0.06, alpha=alpha, grain=0.0))
    return out


def water(parent, x0, x1, ytop, ybot, z=0.0):
    pts = [(x0, ybot), (x1, ybot), (x1, ytop), (x0, ytop)]
    return shape2("water", pts, "#1E9AA6", "#7FE0D8", (0, 0, 0), z, parent, grain=0.06)


def sparkles(parent, x0, x1, y0, y1, n, seed, z=0.0):
    rnd = random.Random(seed)
    return [shape2("sp", [(0, 0.18), (0.05, 0.05), (0.18, 0), (0.05, -0.05), (0, -0.18), (-0.05, -0.05), (-0.18, 0), (-0.05, 0.05)], "#FFFFFF", "#FFFFFF", (rnd.uniform(x0, x1), rnd.uniform(y0, y1), 0), z, parent, alpha=0.0, grain=0.0) for _ in range(n)]


def ring(parent, x, y, z=0.0):
    """A ripple ring: a pale ellipse outline (outer minus inner is faked with two layered shapes). Returns the (outer, inner) pair; scale them together, fade the outer."""
    o = shape2("ripo", ellipse(1.0, 0.32, 40), "#E8FFFB", "#E8FFFB", (x, y, 0), z, parent, alpha=0.0, grain=0.0)
    i = shape2("ripi", ellipse(0.9, 0.285, 40), "#3FB3B0", "#6FD6CF", (x, y, 0), z + 0.001, parent, alpha=0.0, grain=0.0)
    return o, i


def waterfall(parent, x, y, w, h, z=0.0):
    out = []
    for k in range(5):
        out.append(shape2("wf", [(-w / 10, 0), (w / 10, 0), (w / 12, -h), (-w / 12, -h)], "#F4FFFF", "#CFEFF2", (x - w * 0.4 + k * w * 0.2, y, 0), z + 0.001 * k, parent, alpha=0.8, grain=0.0))
    shape2("mist", ellipse(w * 0.9, h * 0.12, 24), "#FFFFFF", "#E8FFFB", (x, y - h, 0), z + 0.01, parent, alpha=0.45, grain=0.0)
    shape2("cliff", [(x - w, y - h * 1.1), (x - w * 0.8, y + 0.4), (x + w * 0.9, y + 0.3), (x + w * 1.1, y - h * 1.1)], "#6B5A48", "#B39A78", (0, 0, 0), z - 0.01, parent, grain=0.2)
    return out


def vine(parent, x, y, L, z=0.0, seed=0):
    rnd = random.Random(seed)
    pts = [(math.sin(k * 0.9 + seed) * 0.15, -k * L / 8) for k in range(9)]
    left = [(px - 0.05, py) for px, py in pts]
    right = [(px + 0.05, py) for px, py in reversed(pts)]
    v = empty("vine", (x, y, z), parent)
    shape2("v", left + right, "#2D6A3E", "#5F9C45", (0, 0, 0), 0, v, grain=0.1)
    for k in range(5):
        leaf(v, pts[k + 2][0], pts[k + 2][1], 0.5, 0.2, rnd.uniform(-2.5, 2.5), "#2C6B4A", "#8CC152", 0.001 * k)
    return v


def bird(parent, x, y, z=0.0, col="#4A3A55", s=1.0):
    b = empty("bird", (x, y, z), parent)
    w1, w2 = empty("w1", (0, 0, 0), b), empty("w2", (0, 0, 0), b)
    shape2("wing", [(0, 0), (0.7 * s, 0.25 * s), (0.62 * s, 0.05 * s), (0.05 * s, -0.1 * s)], col, col, (0, 0, 0), 0, w1, grain=0.0)
    shape2("wing", [(0, 0), (-0.7 * s, 0.25 * s), (-0.62 * s, 0.05 * s), (-0.05 * s, -0.1 * s)], col, col, (0, 0, 0), 0, w2, grain=0.0)
    shape2("bb", ellipse(0.22 * s, 0.1 * s, 12), col, col, (0, -0.03, 0), 0.01, b, grain=0.0)
    return b, w1, w2


# ------------------------------------------------------------------ characters
FUR_A, FUR_B, FACE_A, FACE_B = "#8F4A1E", "#D98A3D", "#E9B78A", "#FFE0BE"


def monkey2(parent, scale=1.0, z=0.0):
    """A jointed, shaded monkey: tail, body, belly, two-segment arms (shoulder + elbow pivots), legs, ears, head with a lighter face mask, brows, eyes, nose, a mouth that opens.
    Returns a dict: root, head, tail, eye_l, eye_r, brow_l, brow_r, mouth, ear_l, ear_r, arm_l, arm_r (shoulder pivots), fore_l, fore_r (elbow pivots), body."""
    R = empty("monkey", (0, 0, z), parent)
    R.scale = (scale, scale, 1)
    P = {"root": R}
    ol = "#4A2812"
    tp = empty("tailp", (0.7, -1.3, 0), R)
    shape2("tail", [(0, 0), (0.8, 0.15), (1.5, 0.7), (1.7, 1.7), (1.35, 2.5), (0.9, 2.45), (1.15, 1.9), (1.05, 1.1), (0.6, 0.5), (0, 0.35)], FUR_A, FUR_B, (0, 0, 0), -0.01, tp, outline=0.05, ocol=ol, smooth=True)
    P["tail"] = tp
    for sx in (-1, 1):
        shape2("leg", [(-0.5, 0.5), (0.5, 0.5), (0.55, -0.45), (-0.55, -0.45)], FUR_A, FUR_B, (sx * 0.62, -2.15, 0), 0.04, R, outline=0.05, ocol=ol, smooth=True)
        shape2("foot", ellipse(0.55, 0.26), FACE_A, FACE_B, (sx * 0.72, -2.7, 0), 0.06, R, outline=0.05, ocol=ol)
    body = shape2("body", ellipse(1.15, 1.35), FUR_A, FUR_B, (0, -1.15, 0), 0.1, R, outline=0.06, ocol=ol, dx=0.5, dy=0.8, smooth=True)
    shape2("belly", ellipse(0.65, 0.85), FACE_A, FACE_B, (0, -1.2, 0), 0.11, R)
    for i in range(7):
        shape2("fur", [(-0.1, 0), (0.1, 0), (0, 0.3)], FUR_A, FUR_B, (-0.9 + i * 0.3, -0.05 - 0.1 * abs(i - 3), 0), 0.12, R, rot=0.2 * (i - 3))
    P["body"] = body
    for key, sx in (("l", -1), ("r", 1)):
        sh = empty("arm_" + key, (sx * 0.95, -0.55, 0.3), R)
        shape2("uarm", [(-0.28, 0.0), (0.28, 0.0), (0.3, -0.95), (-0.3, -0.95)], FUR_A, FUR_B, (0, 0, 0), 0.0, sh, outline=0.05, ocol=ol, smooth=True)
        el = empty("fore_" + key, (0, -0.9, 0.01), sh)
        shape2("farm", [(-0.25, 0.0), (0.25, 0.0), (0.28, -0.85), (-0.28, -0.85)], FUR_A, FUR_B, (0, 0, 0), 0.0, el, outline=0.05, ocol=ol, smooth=True)
        shape2("hand", ellipse(0.34, 0.3), FACE_A, FACE_B, (0, -0.95, 0.01), 0.0, el, outline=0.04, ocol=ol)
        for f in range(3):
            shape2("fing", ellipse(0.07, 0.14, 8), FACE_A, FACE_B, (-0.16 + f * 0.16, -1.2, 0.0), 0.02, el)
        P["arm_" + key], P["fore_" + key] = sh, el
    head = empty("head", (0, 0.35, 0.2), R)
    P["head"] = head
    ears = []
    for sx in (-1, 1):
        e = empty("ear", (sx * 1.15, 0.05, -0.05), head)
        shape2("e", ellipse(0.48, 0.48), FUR_A, FUR_B, (0, 0, 0), 0, e, outline=0.05, ocol=ol)
        shape2("ei", ellipse(0.3, 0.3), "#F0A58F", "#FFC9B8", (0, 0, 0), 0.01, e)
        ears.append(e)
    P["ear_l"], P["ear_r"] = ears
    shape2("face", ellipse(1.15, 1.08), FUR_A, FUR_B, (0, 0, 0), 0.0, head, outline=0.06, ocol=ol, smooth=True, dx=0.4, dy=0.9)
    for i in range(5):
        a = math.pi * (0.25 + 0.5 * i / 4)
        shape2("tuft", [(-0.12, 0), (0.12, 0), (0, 0.32 + 0.06 * (i % 2))], FUR_A, FUR_B, (1.05 * math.cos(a) * 0.9, 1.0 * math.sin(a), 0), 0.01, head, rot=a - math.pi / 2)
    shape2("mask", cr([(-0.8, 0.35), (-0.3, 0.6), (0, 0.4), (0.3, 0.6), (0.8, 0.35), (0.85, -0.2), (0.4, -0.85), (-0.4, -0.85), (-0.85, -0.2)], True, 4), FACE_A, FACE_B, (0, 0, 0.02), 0.0, head)
    shape2("nose", ellipse(0.12, 0.08, 10), "#7A4630", "#9A6040", (0, -0.1, 0.05), 0.0, head)
    mouth = shape2("mouth", ellipse(0.36, 0.3), "#5A1F1F", "#8A2F2F", (0, -0.48, 0.04), 0.0, head)
    P["mouth"], P["mouth_sx"], P["mouth_sy"] = mouth, mouth.scale[0], mouth.scale[1]
    mouth.scale = (mouth.scale[0], mouth.scale[1] * 0.15, 1)
    shape2("tongue", ellipse(0.2, 0.1, 10), "#E0707A", "#F59AA0", (0, -0.58, 0.05), 0.0, head, alpha=0.9)
    eyes, brows = [], []
    for sx in (-1, 1):
        ep = empty("eyep", (sx * 0.42, 0.22, 0.05), head)
        shape2("eye", ellipse(0.27, 0.3, 20), "#FFF8EA", "#FFFFFF", (0, 0, 0), 0.0, ep, outline=0.04, ocol=ol)
        iris = empty("iris", (0, -0.02, 0.01), ep)
        shape2("i", ellipse(0.15, 0.16, 16), "#5A2F12", "#9A5A22", (0, 0, 0), 0.0, iris)
        shape2("p", ellipse(0.075, 0.085, 12), "#1A0E08", "#1A0E08", (0, 0, 0), 0.005, iris)
        shape2("g", ellipse(0.04, 0.04, 8), "#FFFFFF", "#FFFFFF", (0.05, 0.06, 0), 0.01, iris)
        eyes.append(ep); P["iris_" + ("l" if sx < 0 else "r")] = iris
        bp = empty("brow", (sx * 0.42, 0.62, 0.06), head)
        shape2("br", [(-0.34, -0.06), (0.34, -0.03), (0.34, 0.1), (-0.34, 0.07)], "#4A2812", "#6B3A18", (0, 0, 0), 0.0, bp, smooth=True)
        brows.append(bp)
    P["eye_l"], P["eye_r"] = eyes
    P["brow_l"], P["brow_r"] = brows
    return P


def croc2(parent, scale=1.0, z=0.0):
    """A shaded side-view crocodile facing +X (mirror the root to face left): body, scutes, legs, tail, head with an opening jaw, teeth, a big eye with a brow. Returns root, jaw, tail, eye, brow, head."""
    R = empty("croc", (0, 0, z), parent)
    R.scale = (scale, scale, 1)
    P = {"root": R}
    ol = "#1F3A22"
    G1, G2 = "#2F6B3A", "#8DBA4E"
    tp = empty("tailp", (-2.3, 0.05, 0), R)
    shape2("tail", cr([(0, 0.55), (-1.5, 0.4), (-3.0, 0.0), (-1.5, -0.1), (0, -0.6)], True, 5), G1, G2, (0, 0, 0), 0.0, tp, outline=0.06, ocol=ol)
    P["tail"] = tp
    shape2("body", ellipse(2.6, 0.95), G1, G2, (0, 0, 0), 0.1, R, outline=0.07, ocol=ol, smooth=True, dy=1.0)
    shape2("belly", ellipse(2.3, 0.4), "#C9D68A", "#EEF0B8", (0.1, -0.5, 0), 0.11, R)
    for k in range(9):
        shape2("scute", [(-0.22, 0), (0.22, 0), (0, 0.38)], "#1F4D2A", "#5E9A44", (-2.1 + k * 0.5, 0.78 - 0.03 * abs(k - 4), 0), 0.12, R, outline=0.02, ocol=ol)
    for sx in (-1.4, 1.15):
        shape2("leg", [(-0.3, 0.35), (0.3, 0.35), (0.38, -0.55), (-0.38, -0.55)], G1, G2, (sx, -0.7, 0), 0.05, R, outline=0.05, ocol=ol, smooth=True)
    head = empty("head", (2.1, 0.12, 0), R)
    P["head"] = head
    shape2("snout", cr([(-0.5, 0.65), (1.2, 0.55), (2.3, 0.4), (2.5, 0.12), (1.9, 0.0), (-0.5, 0.0)], True, 4), G1, G2, (0, 0, 0.3), 0.0, head, outline=0.07, ocol=ol)
    for k in range(7):
        shape2("tooth", [(-0.08, 0), (0.08, 0), (0, -0.24)], "#FFFFF0", "#FFFFFF", (0.55 + k * 0.28, 0.02, 0.32), 0.0, head)
    jaw = empty("jaw", (0.0, 0.0, 0.25), head)
    shape2("jaw", cr([(-0.35, 0.0), (2.1, 0.0), (2.2, -0.3), (1.1, -0.5), (-0.35, -0.5)], True, 4), "#7FA64E", "#D4DF98", (0, 0, 0), 0.0, jaw, outline=0.07, ocol=ol)
    shape2("mouthin", ellipse(1.0, 0.14), "#8A2F36", "#C95A62", (1.0, -0.08, 0.01), 0.0, jaw)
    for k in range(6):
        shape2("tooth", [(-0.08, 0), (0.08, 0), (0, 0.24)], "#FFFFF0", "#FFFFFF", (0.6 + k * 0.28, -0.02, 0.02), 0.0, jaw)
    P["jaw"] = jaw
    ep = empty("eyep", (0.25, 0.7, 0.35), head)
    shape2("bump", ellipse(0.46, 0.4), G1, G2, (0, 0, 0), 0.0, ep, outline=0.06, ocol=ol)
    eye = empty("eye", (0.04, 0.02, 0.02), ep)
    shape2("e", ellipse(0.26, 0.26, 16), "#FFF4D0", "#FFFFFF", (0, 0, 0), 0.0, eye, outline=0.03, ocol=ol)
    shape2("p", ellipse(0.1, 0.16, 12), "#241A10", "#241A10", (0.04, 0, 0.01), 0.0, eye)
    shape2("g", ellipse(0.04, 0.04, 8), "#FFFFFF", "#FFFFFF", (0.08, 0.07, 0.02), 0.0, eye)
    P["eye"] = eye
    bp = empty("brow", (0.25, 1.05, 0.4), head)
    shape2("br", [(-0.4, -0.06), (0.4, -0.02), (0.4, 0.12), (-0.4, 0.08)], "#1F4D2A", "#2F6B3A", (0, 0, 0), 0, bp, outline=0.03, ocol=ol)
    P["brow"] = bp
    shape2("nostril", ellipse(0.07, 0.05, 8), "#1A1A10", "#1A1A10", (2.2, 0.3, 0.33), 0.0, head)
    return P
