"""Fog, powder smoke, snow and evening light for the table."""

import math

import bpy
import numpy as np
from play import rng

EAST, WEST, NORTH, SOUTH = -math.pi / 2, math.pi / 2, 0.0, math.pi


def fog(stage, z0, z1, wide, high):
    """A bank of mist lying in the valleys; returns a function that sets how thick it is and how high it stands."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, (z0 + z1) / 2))
    ob = bpy.context.object
    ob.scale = (wide, high, z1 - z0)
    m = bpy.data.materials.new("fog")
    m.use_nodes = True
    t = m.node_tree
    t.nodes.clear()
    out, vol = t.nodes.new("ShaderNodeOutputMaterial"), t.nodes.new("ShaderNodeVolumePrincipled")
    vol.inputs["Color"].default_value = (0.86, 0.89, 0.93, 1)
    vol.inputs["Anisotropy"].default_value = 0.45
    geo, sep = t.nodes.new("ShaderNodeNewGeometry"), t.nodes.new("ShaderNodeSeparateXYZ")
    t.links.new(geo.outputs["Position"], sep.inputs[0])
    noise = t.nodes.new("ShaderNodeTexNoise")
    noise.noise_dimensions = "4D"
    noise.inputs["Scale"].default_value, noise.inputs["Detail"].default_value = 0.42, 4
    t.links.new(geo.outputs["Position"], noise.inputs["Vector"])
    top = t.nodes.new("ShaderNodeMath")  # surface height, stirred by the noise
    top.operation, top.inputs[1].default_value, top.inputs[2].default_value = "MULTIPLY_ADD", 1.5, 0.2
    t.links.new(noise.outputs["Fac"], top.inputs[0])
    below = t.nodes.new("ShaderNodeMapRange")
    below.interpolation_type = "SMOOTHSTEP"
    gap = t.nodes.new("ShaderNodeMath")
    gap.operation = "SUBTRACT"
    t.links.new(top.outputs[0], gap.inputs[0])
    t.links.new(sep.outputs["Z"], gap.inputs[1])
    for k, v in zip(("From Min", "From Max", "To Min", "To Max"), (-0.15, 0.75, 0, 1)):
        below.inputs[k].default_value = v
    t.links.new(gap.outputs[0], below.inputs["Value"])
    amount = t.nodes.new("ShaderNodeMath")
    amount.operation = "MULTIPLY"
    t.links.new(below.outputs[0], amount.inputs[0])
    t.links.new(amount.outputs[0], vol.inputs["Density"])
    t.links.new(vol.outputs[0], out.inputs["Volume"])
    ob.data.materials.append(m)
    e = stage.s.eevee
    e.volumetric_start, e.volumetric_end, e.volumetric_tile_size, e.volumetric_samples = 0.5, 70, "4", 64

    def put(density, height, time):
        ob.hide_render = bool(density < 0.004)
        amount.inputs[1].default_value = float(density)
        top.inputs[2].default_value = float(height) - 0.75
        noise.inputs["W"].default_value = time * 0.05

    return put


def volley(t0, t1, at, n, spread, size=1.1, drift=(0.25, 0.1)):
    """Puffs of powder smoke along a line between two moments."""
    out = []
    for _ in range(n):
        x, y = at
        out.append((rng.uniform(t0, t1), x + rng.normal() * spread[0], y + rng.normal() * spread[1], size * rng.uniform(0.6, 1.2),
                    rng.uniform(3.0, 5.5), (drift[0] * rng.uniform(0.5, 1.5), drift[1] * rng.uniform(0.5, 1.5))))
    return out


def along(points):
    """Polyline over the table with its running length."""
    p = np.array(points, "f8")
    length = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]

    def at(s):
        if s < 0:  # before the start the road runs on straight
            return p[0] + (p[1] - p[0]) / length[1] * s
        return np.array([np.interp(s, length, p[:, 0]), np.interp(s, length, p[:, 1])])

    return at, length


def lit(stage, key=9000, cold=5000, candle=None, strength=0.30):
    """Evening in the map room: a warm lamp, a window, a candle."""
    warm = stage.lamp((-11, -9, 15), (0, 0, 0), key, 5, (1.0, 0.76, 0.50))
    blue = stage.lamp((17, 12, 14), (0, 0, 0), cold, 8, (0.50, 0.66, 1.0))
    if candle:
        stage.candle(*candle)
    stage.room(strength, 120)
    return warm, blue


def snowfall(stage):
    """Snow settling on the map and on whatever faces up; returns the setter for its depth."""
    gates = []
    for m in bpy.data.materials:
        if not m.node_tree or "Principled BSDF" not in m.node_tree.nodes or m.name in ("table", "wax", "flame", "brass2"):
            continue
        t = m.node_tree
        sock = t.nodes["Principled BSDF"].inputs["Base Color"]
        mixer, geo, sep, noise, up, edge, mul = (t.nodes.new(n) for n in (
            "ShaderNodeMix", "ShaderNodeNewGeometry", "ShaderNodeSeparateXYZ", "ShaderNodeTexNoise", "ShaderNodeMapRange", "ShaderNodeMapRange", "ShaderNodeMath"))
        mixer.data_type = "RGBA"
        if sock.links:
            t.links.new(sock.links[0].from_socket, mixer.inputs["A"])
        else:
            mixer.inputs["A"].default_value = sock.default_value
        mixer.inputs["B"].default_value = (0.72, 0.76, 0.82, 1)
        noise.inputs["Scale"].default_value, noise.inputs["Detail"].default_value = 0.55, 8
        t.links.new(geo.outputs["Position"], noise.inputs["Vector"])
        t.links.new(geo.outputs["Normal"], sep.inputs[0])
        for k, v in zip(("From Min", "From Max", "To Min", "To Max"), (0.25, 0.85, 0, 1)):
            up.inputs[k].default_value = v
        t.links.new(sep.outputs["Z"], up.inputs["Value"])
        t.links.new(noise.outputs["Fac"], edge.inputs["Value"])
        mul.operation = "MULTIPLY"
        t.links.new(up.outputs[0], mul.inputs[0])
        t.links.new(edge.outputs[0], mul.inputs[1])
        t.links.new(mul.outputs[0], mixer.inputs["Factor"])
        t.links.new(mixer.outputs["Result"], sock)
        gates.append(edge)

    def put(depth):
        for e in gates:
            e.inputs["From Min"].default_value = 0.78 - 0.62 * depth
            e.inputs["From Max"].default_value = 1.02 - 0.62 * depth
            e.inputs["To Max"].default_value = min(1.0, depth * 3) * 0.93

    return put
