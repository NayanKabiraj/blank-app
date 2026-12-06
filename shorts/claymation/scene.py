"""Blender side of the claymation format. Run with a Python that has `bpy`:

    CLAY_CFG=cfg.json python scene.py -- --res 540 960 --samples 16 --out frames [--range A B] [--still F]

cfg: {"width","height","fps":12,"total","lang","scenes":[{"start","end","kind","headline","caption","items","values","prop","answer","outro"}]}
One continuous tabletop set: every plan scene is its own small diorama at its own station along X; the locked-off camera (and its lights) CUT to the station when the scene starts, like a stop-motion edit.
Text is baked by Pillow (full Indic shaping through raqm) into a colour map and a height map on a clay tile, so Hindi and English look the same: pressed into plasticine.
"""
import json
import math
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".claude", "skills", "blender-claymation", "scripts"))
from claylib import *  # noqa: E402,F403
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

CFG = json.load(open(os.environ["CLAY_CFG"], encoding="utf-8"))
OPTS = cli("clay")
FPS_ = CFG.get("fps", 12)
LANG = CFG.get("lang", "en")
PORTRAIT = CFG["height"] >= CFG["width"]
SPACING = 0.8
TMP = tempfile.mkdtemp(prefix="claytext_")

FONTS = {"en": ["/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"],
         "hi": ["/usr/share/fonts/truetype/noto/NotoSansDevanagari-Bold.ttf", "/usr/share/fonts/truetype/freefont/FreeSansBold.ttf"]}


def font_path():
    for p in FONTS.get(LANG, FONTS["en"]) + FONTS["en"]:
        if os.path.exists(p):
            return p
    raise SystemExit("no usable font found (install fonts-noto-core)")


PALETTES = [  # wall, table, a, b, c  (clay colours, linear-ish sRGB triplets)
    ((0.90, 0.84, 0.72), (0.22, 0.42, 0.30), (0.80, 0.35, 0.22), (0.93, 0.70, 0.12), (0.25, 0.45, 0.75)),
    ((0.74, 0.84, 0.90), (0.60, 0.42, 0.28), (0.85, 0.45, 0.30), (0.95, 0.80, 0.30), (0.30, 0.55, 0.40)),
    ((0.93, 0.78, 0.74), (0.30, 0.34, 0.50), (0.35, 0.60, 0.55), (0.95, 0.75, 0.25), (0.80, 0.30, 0.30)),
    ((0.80, 0.88, 0.76), (0.55, 0.38, 0.30), (0.85, 0.40, 0.45), (0.30, 0.50, 0.80), (0.95, 0.80, 0.35)),
    ((0.95, 0.88, 0.66), (0.28, 0.32, 0.45), (0.80, 0.38, 0.28), (0.35, 0.65, 0.45), (0.40, 0.45, 0.80)),
]


def to_hex(c):
    return "#%02x%02x%02x" % tuple(int(max(0, min(1, v)) ** (1 / 2.2) * 255) for v in c)


def fr(t):
    return int(round(t * FPS_)) + 1


# ------------------------------------------------------------------ text tiles (Pillow -> colour + height map)
def wrap(text, font, maxw, draw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=font) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def label(name, text, w, h, bg, fg, loc, rot=(math.pi / 2, 0, 0), thick=0.004, max_lines=3):
    """A clay tile w x h metres (facing -Y) with `text` pressed in. Returns the object."""
    if not text.strip():
        text = " "
    PXM = 4200                                        # pixels per metre of tile
    W, H = max(64, int(w * PXM)), max(64, int(h * PXM))
    probe = ImageDraw.Draw(Image.new("L", (W, H)))
    size, lines = int(H * 0.8), [text]
    for size in range(int(H * 0.8), 12, -4):
        f = ImageFont.truetype(font_path(), size, layout_engine=ImageFont.Layout.RAQM)
        lines = wrap(text, f, W * 0.86, probe)
        if len(lines) <= max_lines and len(lines) * size * 1.22 <= H * 0.86 and max(probe.textlength(l, font=f) for l in lines) <= W * 0.9:
            break
    col = Image.new("RGB", (W, H), tuple(int(v * 255) for v in bg))
    mask = Image.new("L", (W, H), 0)
    dc, dm = ImageDraw.Draw(col), ImageDraw.Draw(mask)
    dc.rounded_rectangle((2, 2, W - 3, H - 3), radius=int(H * 0.22), outline=tuple(int(v * 200) for v in bg), width=max(2, int(H * 0.03)))
    y = (H - len(lines) * size * 1.22) / 2
    for ln in lines:
        x = (W - dc.textlength(ln, font=f)) / 2
        dc.text((x, y), ln, font=f, fill=tuple(int(v * 255) for v in fg))
        dm.text((x, y), ln, font=f, fill=255)
        y += size * 1.22
    cp, mp = os.path.join(TMP, name + "_c.png"), os.path.join(TMP, name + "_m.png")
    col.save(cp)
    mask.save(mp)
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot)
    ob = bpy.context.active_object
    ob.name = name
    ob.scale = (w, h, 1)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    sol = ob.modifiers.new("solid", "SOLIDIFY")
    sol.thickness = -thick
    sol.offset = 1
    bv = ob.modifiers.new("bevel", "BEVEL")
    bv.width, bv.segments, bv.limit_method = 0.0008, 2, "ANGLE"
    smooth(ob)
    m = bpy.data.materials.new(name + "_m")
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    p = N["Principled BSDF"]
    p.inputs["Roughness"].default_value = 0.68
    p.inputs["Specular IOR Level"].default_value = 0.3
    p.inputs["Subsurface Weight"].default_value = 0.03
    ti, tm = N.new("ShaderNodeTexImage"), N.new("ShaderNodeTexImage")
    ti.image = bpy.data.images.load(cp)
    tm.image = bpy.data.images.load(mp)
    tm.image.colorspace_settings.name = "Non-Color"
    bump = N.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.9
    bump.inputs["Distance"].default_value = 0.0012
    L.new(ti.outputs["Color"], p.inputs["Base Color"])
    L.new(tm.outputs["Color"], bump.inputs["Height"])
    L.new(bump.outputs["Normal"], p.inputs["Normal"])
    ob.data.materials.append(m)
    return ob


# ------------------------------------------------------------------ animation helpers (stop motion: constant interpolation is applied at the end)
def hide(ob):
    ob.scale = (1e-4, 1e-4, 1e-4)
    ob.keyframe_insert("scale", frame=1)


def pop(ob, t, final=(1, 1, 1), dur=0.45, rise=0.0):
    """Scale from nothing to `final` with overshoot and a little squash, on twos."""
    f0, n = fr(t), max(2, int(dur * FPS_))
    base = ob.location.copy()
    key(ob, max(1, f0 - 1), scale=(1e-4, 1e-4, 1e-4))
    for i in range(1, n + 1):
        e = ease_out_back(i / n, 1.7)
        sq = 1 + 0.12 * math.sin(math.pi * i / n) * (1 - i / n)
        key(ob, f0 + i, scale=(final[0] * e * sq, final[1] * e, final[2] * e / sq), loc=(base.x, base.y, base.z + rise * (1 - ease(i / n))))
    key(ob, f0 + n + 1, scale=final, loc=base)


def grow_z(ob, t, height, dur=0.7):
    """A bar grows from the table to `height` (its origin is at the base)."""
    f0, n = fr(t), max(2, int(dur * FPS_))
    key(ob, max(1, f0 - 1), scale=(1, 1, 1e-4))
    for i in range(1, n + 1):
        key(ob, f0 + i, scale=(1, 1, max(1e-4, ease_out_back(i / n, 1.2))))
    key(ob, f0 + n + 1, scale=(1, 1, 1))


def blob(name, kind, loc, size, mat, lumpy=0.0006):
    if kind == "cube":
        return rounded_box(name, size, loc, 0.004, mat, lumpy=lumpy)
    if kind == "cyl":
        o = cylinder(name, size[0] / 2, size[2], loc, 40, mat)
        smooth(o)
        return o
    return sphere(name, size[0] / 2, loc, (1, size[1] / size[0], size[2] / size[0]), mat, lumpy=lumpy, seed=hash(name) % 50)


PROP_SHAPES = {"brain": ("sphere", (0.05, 0.04, 0.042)), "heart": ("sphere", (0.05, 0.04, 0.05)), "planet": ("sphere", (0.055, 0.055, 0.055)), "globe": ("sphere", (0.055, 0.055, 0.055)),
               "bulb": ("sphere", (0.045, 0.045, 0.05)), "coin": ("cyl", (0.05, 0.05, 0.008)), "clock": ("cyl", (0.055, 0.055, 0.012)), "gear": ("cyl", (0.05, 0.05, 0.014)),
               "book": ("cube", (0.05, 0.034, 0.012)), "phone": ("cube", (0.03, 0.012, 0.055)), "bank": ("cube", (0.06, 0.04, 0.04)), "chip": ("cube", (0.045, 0.045, 0.008)),
               "rocket": ("cyl", (0.025, 0.025, 0.07)), "atom": ("sphere", (0.03, 0.03, 0.03)), "magnet": ("cube", (0.05, 0.015, 0.03)), "cloud": ("sphere", (0.06, 0.035, 0.03)), "star": ("sphere", (0.05, 0.02, 0.05))}


# ------------------------------------------------------------------ one diorama per scene kind
def station(i, sc, sx, pal):
    """Builds scene i at x=sx. Returns the list of (object) props that get hand 'boil' while the scene plays."""
    wall_c, table_c, ca, cb, cc = pal
    t0, t1 = sc["start"], sc["end"]
    dur = max(1.0, t1 - t0)
    kind = sc.get("kind", "keyword")
    head, cap = (sc.get("headline") or "").strip(), (sc.get("caption") or "").strip()
    items, values = list(sc.get("items") or []), list(sc.get("values") or [])
    wall = clay(f"wall{i}", wall_c, rough=0.85, sss=0.02, bump=0.2, thumb=0.0, scale=0.2)
    tab = clay(f"table{i}", table_c, rough=0.8, sss=0.03, bump=0.4, thumb=0.2, scale=0.5)
    ma = clay(f"ca{i}", ca, rough=0.65, sss=0.04, bump=0.5, thumb=0.3, scale=0.25, bumpdist=1.5)
    mb = clay(f"cb{i}", cb, rough=0.65, sss=0.04, bump=0.5, thumb=0.3, scale=0.25, bumpdist=1.5)
    mc = clay(f"cc{i}", cc, rough=0.65, sss=0.04, bump=0.5, thumb=0.3, scale=0.25, bumpdist=1.5)
    rounded_box(f"tab{i}", (0.7, 0.9, 0.02), (sx, -0.3, -0.01), 0.004, tab)
    rounded_box(f"wal{i}", (0.7, 0.02, 0.5), (sx, 0.13, 0.2), 0.004, wall)
    glow = emissive(f"bok{i}", (1.0, 0.8, 0.5), 12.0)
    for k, (x, z) in enumerate(((-0.17, 0.12), (-0.09, 0.2), (0.07, 0.15), (0.16, 0.1))):
        sphere(f"bk{i}_{k}", 0.004, (sx + x, 0.2, z), mat=glow, segs=12, rings=6)
    ink = (1, 0.97, 0.9)
    tile = tuple(min(1, c * 0.85 + 0.05) for c in ca)
    boil = []
    W = 0.15 if PORTRAIT else 0.28                        # usable width
    hy = 0.002

    def tile_for(txt, tw, th, loc, bg, fg=ink, nm="t", lines=3):
        return label(f"{nm}{i}_{abs(hash(txt + str(loc))) % 9999}", txt, tw, th, bg, fg, loc, max_lines=lines)

    def reveal(ob, t, final=(1, 1, 1), **kw):
        hide(ob)
        pop(ob, t, final, **kw)

    if kind in ("hook", "title", "keyword", "cta", "map"):
        top = tile_for(head or sc.get("keyword") or " ", W, 0.05 if PORTRAIT else 0.07, (sx, hy, 0.14), tile, nm="head", lines=2)
        reveal(top, t0 + 0.15)
        shape, size = PROP_SHAPES.get(sc.get("prop") or "", ("sphere", (0.05, 0.05, 0.05)))
        hero = blob(f"hero{i}", shape, (sx, 0.02, size[2] / 2 + 0.001), size, mb if kind != "cta" else mc)
        base = hero.location.copy()
        reveal(hero, t0 + 0.5, rise=0.03)
        boil.append(hero)
        if cap:
            c = tile_for(cap, W * 0.9, 0.036, (sx, -0.07, 0.022), tuple(min(1, v * 0.8) for v in cb), nm="cap", lines=2)
            reveal(c, t0 + 1.0)
    elif kind in ("steps", "flow", "build", "cycle"):
        top = tile_for(head, W, 0.04, (sx, hy, 0.165), tile, nm="head", lines=1)
        reveal(top, t0 + 0.1)
        n = max(1, min(4, len(items)))
        for k, it in enumerate(items[:n]):
            z = 0.115 - k * 0.043
            num = sphere(f"num{i}_{k}", 0.012, (sx - W / 2 + 0.012, -0.006, z), mat=(ma, mb, mc)[k % 3], lumpy=0.0004)
            row = tile_for(it, W - 0.034, 0.036, (sx + 0.015, -0.002, z), tuple(min(1, v * 0.9 + 0.05) for v in (ca, cb, cc)[k % 3]), nm="row", lines=2)
            row.location.x = sx + 0.017
            tt = t0 + 0.7 + k * (dur - 1.4) / max(1, n)
            reveal(num, tt)
            reveal(row, tt + 0.1)
        # clay ground figure that hops along the steps: a small blob
        boil = []
    elif kind in ("compare", "race", "bars"):
        top = tile_for(head, W, 0.04, (sx, hy, 0.17), tile, nm="head", lines=1)
        reveal(top, t0 + 0.1)
        n = max(2, min(4, len(items)))
        vals = [float(v) for v in values[:n]] or [1.0] * n
        mx = max(vals + [1e-6])
        bw = min(0.032, (W - 0.01) / n - 0.008)
        for k in range(n):
            x = sx + (k - (n - 1) / 2) * (bw + 0.012 + (0.008 if n < 4 else 0))
            hgt = max(0.012, 0.09 * (vals[k] / mx) if k < len(vals) else 0.03)
            bar = rounded_box(f"bar{i}_{k}", (bw, 0.026, hgt), (x, 0, 0), 0.004, (ma, mb, mc)[k % 3], lumpy=0.0007)
            bar.location.z = hgt / 2
            bar.data.transform(__import__("mathutils").Matrix.Translation((0, 0, hgt / 2 * 0)))   # origin stays in the middle; scaling about it is fixed below
            bar.location.z = hgt / 2
            lab = tile_for(items[k] if k < len(items) else "", bw + 0.012, 0.022, (x, -0.03, 0.011), tile, nm="bl", lines=2)
            tt = t0 + 0.8 + k * 0.5
            hide(bar)
            f0, nn = fr(tt), 6
            for j in range(1, nn + 1):
                e = max(1e-4, ease_out_back(j / nn, 1.1))
                key(bar, f0 + j, loc=(x, 0, hgt / 2 * e), scale=(1, 1, e))
            key(bar, f0 + nn + 1, loc=(x, 0, hgt / 2), scale=(1, 1, 1))
            reveal(lab, tt + 0.3)
    elif kind == "stat":
        big = tile_for(head, W, 0.075, (sx, hy, 0.115), (ca[0] * 0.9, ca[1] * 0.9, ca[2] * 0.9), nm="stat", lines=1)
        reveal(big, t0 + 0.2, rise=0.02)
        ring = bpy.data.objects.new(f"ring{i}", None)
        bpy.ops.mesh.primitive_torus_add(major_radius=0.026, minor_radius=0.007, location=(sx, 0.0, 0.062), rotation=(math.pi / 2, 0, 0), major_segments=48, minor_segments=16)
        rg = bpy.context.active_object
        assign(rg, mb)
        smooth(rg)
        reveal(rg, t0 + 0.5)
        boil.append(rg)
        if cap:
            c = tile_for(cap, W, 0.036, (sx, -0.04, 0.02), tile, nm="cap", lines=2)
            reveal(c, t0 + 1.0)
    elif kind == "myth":
        top = tile_for(head, W, 0.04, (sx, hy, 0.175), tile, nm="head", lines=1)
        reveal(top, t0 + 0.1)
        myth_t, truth_t = (items + ["", ""])[:2]
        a = tile_for(myth_t, W * 0.95, 0.05, (sx, 0, 0.115), (0.62, 0.22, 0.2), nm="myth", lines=2)
        b = tile_for(truth_t, W * 0.95, 0.05, (sx, 0, 0.055), (0.22, 0.5, 0.3), nm="truth", lines=2)
        reveal(a, t0 + 0.6)
        reveal(b, t0 + dur * 0.55)
        # the myth gets squashed flat when the truth arrives
        fs = fr(t0 + dur * 0.55)
        for j in range(0, 6):
            key(a, fs + j, scale=(1, 1, max(0.35, 1 - 0.65 * ease(j / 5))), loc=(sx, 0, 0.115 - 0.01 * ease(j / 5)))
    elif kind == "quiz":
        top = tile_for(head, W, 0.06, (sx, hy, 0.15), tile, nm="head", lines=3)
        reveal(top, t0 + 0.1)
        n = max(2, min(4, len(items)))
        ans = sc.get("answer")
        for k, it in enumerate(items[:n]):
            z = 0.095 - k * 0.04
            btn = tile_for(f"{'ABCD'[k]}  {it}", W * 0.95, 0.034, (sx, 0, z), tuple(min(1, v * 0.9 + 0.05) for v in (ca, cb, cc, ca)[k]), nm="opt", lines=1)
            reveal(btn, t0 + 0.6 + k * 0.25)
            if ans == k:
                fs = fr(t0 + dur * 0.62)
                for j in range(0, 6):
                    e = ease_out_back(j / 5, 1.8)
                    key(btn, fs + j, scale=(1 + 0.08 * e, 1 + 0.08 * e, 1 + 0.08 * e), loc=(sx, -0.004 * e, z))
    elif kind == "chat":
        top = tile_for(head, W, 0.04, (sx, hy, 0.17), tile, nm="head", lines=1)
        reveal(top, t0 + 0.1)
        for k, it in enumerate(items[:4]):
            side = -1 if k % 2 == 0 else 1
            b = tile_for(it, W * 0.78, 0.04, (sx + side * 0.016, -0.001 * k, 0.12 - k * 0.045), tuple(min(1, v * 0.9 + 0.05) for v in (ca, cb)[k % 2]), nm="msg", lines=2)
            reveal(b, t0 + 0.6 + k * (dur - 1.2) / max(1, len(items[:4])))
    elif kind == "timeline":
        top = tile_for(head, W, 0.04, (sx, hy, 0.17), tile, nm="head", lines=1)
        reveal(top, t0 + 0.1)
        n = max(2, min(5, len(items)))
        rod = rounded_box(f"rod{i}", (0.006, 0.006, 0.12), (sx - W / 2 + 0.008, 0, 0.07), 0.002, mb)
        for k, it in enumerate(items[:n]):
            when, _, what = it.partition("|")
            z = 0.125 - k * (0.1 / max(1, n - 1))
            bead = sphere(f"bead{i}_{k}", 0.008, (sx - W / 2 + 0.008, -0.006, z), mat=(ma, mc)[k % 2], lumpy=0.0003)
            row = tile_for(f"{when}: {what}" if what else when, W - 0.03, 0.028, (sx + 0.012, 0, z), tile, nm="ev", lines=2)
            tt = t0 + 0.6 + k * (dur - 1.2) / n
            reveal(bead, tt)
            reveal(row, tt + 0.1)
    else:  # unknown kind: a headline over a hero blob
        top = tile_for(head or "...", W, 0.05, (sx, hy, 0.14), tile, nm="head", lines=2)
        reveal(top, t0 + 0.15)
        hero = blob(f"hero{i}", "sphere", (sx, -0.01, 0.025), (0.05, 0.05, 0.05), mb)
        reveal(hero, t0 + 0.5, rise=0.03)
        boil.append(hero)
    return boil


# ------------------------------------------------------------------ build and render
reset()
total = CFG["total"]
NF = int(math.ceil(total * FPS_)) + 1
sc_ = setup_render(res=OPTS["res"], samples=OPTS["samples"], frames=NF)
sc_.render.fps = FPS_
sc_.view_settings.exposure = -1.35
world((0.55, 0.50, 0.45), 0.25)
key_l = area_light("key", (-0.25, -0.35, 0.34), (0, 0, 0.05), 11, 0.35, (1.0, 0.95, 0.88))
fill_l = area_light("fill", (0.35, -0.3, 0.15), (0, 0, 0.05), 2.2, 0.5, (0.75, 0.85, 1.0))
rim_l = area_light("rim", (0.0, 0.3, 0.3), (0, 0, 0.05), 5, 0.3, (1.0, 0.92, 0.8))
cam = camera((0, -0.44, 0.075), (0, 0, 0.058), lens=50, fstop=5.0, focus=0.44)
BOIL = Boil(7)
boiled = []
starts = []
for i, scn in enumerate(CFG["scenes"]):
    sx = i * SPACING
    props = station(i, scn, sx, PALETTES[i % len(PALETTES)])
    starts.append((fr(scn["start"] if i else 0.0), fr(CFG["scenes"][i + 1]["start"]) if i + 1 < len(CFG["scenes"]) else NF + 1, sx, props))
# camera + lights cut to the station when its scene starts; every frame is keyed, then held
look = Vector((0, 0, 0.058))
for (a, b, sx, props) in starts:
    for ob, off, tgt in ((cam, (0, -0.44, 0.075), (0, 0, 0.058)), (key_l, (-0.25, -0.35, 0.34), (0, 0, 0.05)), (fill_l, (0.35, -0.3, 0.15), (0, 0, 0.05)), (rim_l, (0.0, 0.3, 0.3), (0, 0, 0.05))):
        ob.location = (sx + off[0], off[1], off[2])
        look_at(ob, (sx + tgt[0], tgt[1], tgt[2]))
        for f in range(a, min(NF, b) + 1, 1000):
            ob.keyframe_insert("location", frame=f)
            ob.keyframe_insert("rotation_euler", frame=f)
for f in range(1, NF + 1):
    key_l.data.energy = 11 * (1 + BOIL.r.uniform(-0.012, 0.012))
    key_l.data.keyframe_insert("energy", frame=f)
for (a, b, sx, props) in starts:                                  # hand boil on the hero props while their scene plays
    for ob in props:
        base = ob.location.copy()
        for f in range(a + 6, min(NF, b)):
            v = BOIL.v()
            ob.location = (base.x + v.x, base.y + v.y, base.z + v.z)
            ob.keyframe_insert("location", frame=f)
constant_interp()
run(sc_, OPTS)
