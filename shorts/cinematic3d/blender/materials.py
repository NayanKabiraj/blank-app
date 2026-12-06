"""Procedural materials only (no image textures: nothing to download, tiny memory, identical on every machine)."""
from __future__ import annotations

import bpy

from .core import hex_rgba


def _mat(name: str):
    m = bpy.data.materials.new(name)
    try:
        m.use_nodes = True
    except Exception:  # noqa: BLE001
        pass
    return m, m.node_tree.nodes, m.node_tree.links


def _principled(nodes):
    return next(n for n in nodes if n.type == "BSDF_PRINCIPLED")


def _set(node, name: str, value) -> None:
    if name in node.inputs:
        node.inputs[name].default_value = value


def glossy(name: str, color: str, rough: float = 0.35, metal: float = 0.0, emit: str | None = None, emit_strength: float = 0.0):
    m, n, l = _mat(name)
    p = _principled(n)
    _set(p, "Base Color", hex_rgba(color))
    _set(p, "Roughness", rough)
    _set(p, "Metallic", metal)
    if emit:
        _set(p, "Emission Color", hex_rgba(emit))
        _set(p, "Emission Strength", emit_strength)
    return m


def cartoon(name: str, color: str, rough: float = 0.55):
    """Soft, slightly glossy cartoon plastic (the avatar and set dressing)."""
    return glossy(name, color, rough=rough, metal=0.0)


def emissive(name: str, color: str, strength: float = 6.0):
    m, n, l = _mat(name)
    for node in list(n):
        n.remove(node)
    out = n.new("ShaderNodeOutputMaterial")
    em = n.new("ShaderNodeEmission")
    em.inputs[0].default_value = hex_rgba(color)
    em.inputs[1].default_value = strength
    l.new(em.outputs[0], out.inputs[0])
    return m


def planet(name: str, ocean: str, land: str, seed: float = 3.0, scale: float = 2.6, ice: bool = True, emit: float = 0.0):
    """A planet from noise: ocean/land split by a colour ramp, optional ice caps by Z, a touch of emission so the night side stays readable."""
    m, n, l = _mat(name)
    p = _principled(n)
    tc = n.new("ShaderNodeTexCoord")
    mp = n.new("ShaderNodeMapping")
    mp.inputs["Location"].default_value = (seed, seed * 0.7, seed * 1.3)
    nz = n.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = 5.0
    nz.inputs["Roughness"].default_value = 0.55
    ramp = n.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.50
    ramp.color_ramp.elements[0].color = hex_rgba(ocean)
    ramp.color_ramp.elements[1].position = 0.54
    ramp.color_ramp.elements[1].color = hex_rgba(land)
    l.new(tc.outputs["Object"], mp.inputs["Vector"])
    l.new(mp.outputs["Vector"], nz.inputs["Vector"])
    l.new(nz.outputs["Fac"], ramp.inputs["Fac"])
    col = ramp.outputs["Color"]
    if ice:
        sep = n.new("ShaderNodeSeparateXYZ")
        l.new(tc.outputs["Object"], sep.inputs["Vector"])
        ab = n.new("ShaderNodeMath")
        ab.operation = "ABSOLUTE"
        l.new(sep.outputs["Z"], ab.inputs[0])
        ir = n.new("ShaderNodeMapRange")
        ir.inputs["From Min"].default_value = 0.82
        ir.inputs["From Max"].default_value = 0.92
        l.new(ab.outputs[0], ir.inputs["Value"])
        mix = n.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        l.new(ir.outputs["Result"], mix.inputs["Factor"])
        l.new(col, mix.inputs["A"])
        mix.inputs["B"].default_value = (0.93, 0.96, 1.0, 1.0)
        col = mix.outputs["Result"]
    l.new(col, p.inputs["Base Color"])
    if emit:
        l.new(col, p.inputs["Emission Color"])
        _set(p, "Emission Strength", emit)
    _set(p, "Roughness", 0.55)
    return m


def glass_halo(name: str, color: str, strength: float = 1.2):
    """A cheap atmosphere / glow shell: emissive fresnel-like falloff, no volume rendering."""
    m, n, l = _mat(name)
    for node in list(n):
        n.remove(node)
    out = n.new("ShaderNodeOutputMaterial")
    lw = n.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.35
    em = n.new("ShaderNodeEmission")
    em.inputs[0].default_value = hex_rgba(color)
    em.inputs[1].default_value = strength
    tr = n.new("ShaderNodeBsdfTransparent")
    mix = n.new("ShaderNodeMixShader")
    l.new(lw.outputs["Facing"], mix.inputs[0])
    l.new(em.outputs[0], mix.inputs[2])
    l.new(tr.outputs[0], mix.inputs[1])
    l.new(mix.outputs[0], out.inputs[0])
    return m


def grid_floor(name: str, color: str, line: str, scale: float = 8.0, glow: float = 2.0):
    m, n, l = _mat(name)
    p = _principled(n)
    tc = n.new("ShaderNodeTexCoord")
    br = n.new("ShaderNodeTexBrick")
    br.inputs["Scale"].default_value = scale
    br.inputs["Mortar Size"].default_value = 0.03
    br.inputs["Color1"].default_value = hex_rgba(color)
    br.inputs["Color2"].default_value = hex_rgba(color)
    br.inputs["Mortar"].default_value = hex_rgba(line)
    br.offset = 0.0
    l.new(tc.outputs["UV"], br.inputs["Vector"])
    l.new(br.outputs["Color"], p.inputs["Base Color"])
    l.new(br.outputs["Color"], p.inputs["Emission Color"])
    _set(p, "Emission Strength", glow * 0.2)
    _set(p, "Roughness", 0.35)
    return m


def assign(obj, mat) -> None:
    if obj.data.materials:
        obj.data.materials[0] = mat
    else:
        obj.data.materials.append(mat)
