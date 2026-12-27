"""Model the painted lead figures: blender -b --factory-startup --python figures.py"""

import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "build/table/figures.blend"

PAINT = {  # colour, roughness, metal
    "skin": ((0.62, 0.33, 0.20), 0.42, 0), "black": ((0.012, 0.012, 0.014), 0.28, 0), "white": ((0.74, 0.71, 0.64), 0.38, 0),
    "blue": ((0.018, 0.045, 0.17), 0.36, 0), "red": ((0.48, 0.022, 0.018), 0.34, 0), "steel": ((0.55, 0.56, 0.58), 0.28, 1),
    "wood": ((0.15, 0.052, 0.018), 0.36, 0), "hide": ((0.24, 0.12, 0.05), 0.55, 0), "green": ((0.022, 0.075, 0.035), 0.36, 0),
    "base": ((0.055, 0.085, 0.030), 0.55, 0), "grey": ((0.23, 0.23, 0.22), 0.45, 0), "brass": ((0.72, 0.45, 0.13), 0.28, 1),
    "bay": ((0.12, 0.042, 0.016), 0.34, 0), "cream": ((0.70, 0.66, 0.57), 0.40, 0), "prussian": ((0.010, 0.016, 0.055), 0.36, 0),
    "scarlet": ((0.52, 0.030, 0.016), 0.34, 0), "greatcoat": ((0.20, 0.19, 0.17), 0.50, 0),
}


def paint(name):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    t = m.node_tree
    b = t.nodes["Principled BSDF"]
    color, rough, metal = PAINT[name]
    info = t.nodes.new("ShaderNodeObjectInfo")
    noise = t.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 22
    coord = t.nodes.new("ShaderNodeTexCoord")
    t.links.new(coord.outputs["Object"], noise.inputs["Vector"])
    ao = t.nodes.new("ShaderNodeAmbientOcclusion")
    ao.inputs["Distance"].default_value = 0.06
    ao.samples = 8
    mul = t.nodes.new("ShaderNodeHueSaturation")
    mul.inputs["Color"].default_value = (*color, 1)
    val = t.nodes.new("ShaderNodeMath")
    val.operation = "MULTIPLY_ADD"
    t.links.new(info.outputs["Random"], val.inputs[0])
    val.inputs[1].default_value, val.inputs[2].default_value = 0.30, 0.58
    val2 = t.nodes.new("ShaderNodeMath")
    val2.operation = "MULTIPLY_ADD"
    t.links.new(noise.outputs["Fac"], val2.inputs[0])
    val2.inputs[1].default_value = 0.40
    t.links.new(val.outputs[0], val2.inputs[2])
    t.links.new(val2.outputs[0], mul.inputs["Value"])
    shade = t.nodes.new("ShaderNodeMix")
    shade.data_type = "RGBA"
    shade.blend_type = "MULTIPLY"
    shade.inputs["Factor"].default_value = 0.85
    t.links.new(mul.outputs["Color"], shade.inputs["A"])
    ramp = t.nodes.new("ShaderNodeMapRange")
    ramp.inputs["From Min"].default_value, ramp.inputs["From Max"].default_value = 0.25, 0.95
    ramp.inputs["To Min"].default_value, ramp.inputs["To Max"].default_value = 0.12, 1.0
    t.links.new(ao.outputs["AO"], ramp.inputs["Value"])
    t.links.new(ramp.outputs["Result"], shade.inputs["B"])
    t.links.new(shade.outputs["Result"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value, b.inputs["Metallic"].default_value = rough, metal
    b.inputs["Coat Weight"].default_value, b.inputs["Coat Roughness"].default_value = 0.0 if metal else 0.35, 0.18
    return m


class Cast:
    """Collects shapes by colour; every colour is fused and smoothed like a casting."""

    def __init__(self, fine=0.011):
        self.parts, self.fine = {}, fine

    def bm(self, color):
        return self.parts.setdefault(color, bmesh.new())

    def ball(self, color, at, r, scale=(1, 1, 1)):
        m = Matrix.Translation(at) @ Matrix.Diagonal((*scale, 1))
        bmesh.ops.create_icosphere(self.bm(color), subdivisions=3, radius=r, matrix=m)

    def rod(self, color, a, b, r, r2=None, flat=1.0, ends=True, side=None):
        a, b, r2 = Vector(a), Vector(b), r if r2 is None else r2
        d = b - a
        turn = d.to_track_quat("Z", "X").to_matrix().to_4x4()
        m = Matrix.Translation((a + b) / 2) @ turn @ Matrix.Diagonal((1, flat, 1, 1))
        bmesh.ops.create_cone(self.bm(color), cap_ends=True, segments=20, radius1=r, radius2=r2, depth=d.length, matrix=m)
        if ends:
            for p, q in ((a, r), (b, r2)):
                bmesh.ops.create_icosphere(self.bm(color), subdivisions=2, radius=q,
                                           matrix=Matrix.Translation(p) @ turn @ Matrix.Diagonal((1, flat, 1, 1)))

    def chain(self, color, points, radii, **k):
        for a, b, r, s in zip(points, points[1:], radii, radii[1:]):
            self.rod(color, a, b, r, s, **k)

    def box(self, color, at, size, turn=(0, 0, 0)):
        from mathutils import Euler

        m = Matrix.Translation(at) @ Euler(turn).to_matrix().to_4x4() @ Matrix.Diagonal((*size, 1))
        bmesh.ops.create_cube(self.bm(color), size=1, matrix=m)

    def belt(self, color, a, b, on, r=0.012, back=False, steps=14):
        """A strap laid over the colours named in `on`, from (x, z) to (x, z)."""
        trees = [BVHTree.FromBMesh(self.parts[k]) for k in on if k in self.parts]
        side, last = (-1 if back else 1), None
        for i in range(steps + 1):
            x, z = a[0] + (b[0] - a[0]) * i / steps, a[1] + (b[1] - a[1]) * i / steps
            hits = [t.ray_cast(Vector((x, side, z)), Vector((0, -side, 0)))[0] for t in trees]
            ys = [h.y * side for h in hits if h]
            if not ys:
                continue
            p = (x, side * (max(ys) + 0.002), z)
            if last:
                self.rod(color, last, p, r)
            last = p

    def finish(self, name, sharp=("steel", "brass", "wood", "base"), faces=9000):
        made = []
        for color, bm in self.parts.items():
            me = bpy.data.meshes.new(name + color)
            bm.to_mesh(me)
            bm.free()
            ob = bpy.data.objects.new(name + color, me)
            bpy.context.scene.collection.objects.link(ob)
            bpy.context.view_layer.objects.active = ob
            ob.select_set(True)
            if color not in sharp and not color.endswith("+"):
                mod = ob.modifiers.new("fuse", "REMESH")
                mod.mode, mod.voxel_size, mod.use_smooth_shade = "VOXEL", self.fine, True
                mod = ob.modifiers.new("soft", "SMOOTH")
                mod.factor, mod.iterations = 0.5, 3
            for mod in list(ob.modifiers):
                bpy.ops.object.modifier_apply(modifier=mod.name)
            ob.data.materials.append(paint(color.rstrip("+")))
            for p in ob.data.polygons:
                p.use_smooth = color != "base"
            ob.select_set(False)
            made.append(ob)
        for ob in made:
            ob.select_set(True)
        bpy.context.view_layer.objects.active = made[0]
        bpy.ops.object.join()
        ob = bpy.context.view_layer.objects.active
        ob.name = ob.data.name = name
        n = len(ob.data.polygons)
        if n > faces:
            mod = ob.modifiers.new("less", "DECIMATE")
            mod.ratio = faces / n
            bpy.ops.object.modifier_apply(modifier=mod.name)
        ob.select_set(False)
        print(name, n, "->", len(ob.data.polygons), flush=True)
        return ob


def foot_base(c, w=0.23, d=0.21):
    c.rod("base", (0, 0, 0), (0, 0, 0.028), w, w * 0.94, flat=d / w, ends=False)


def face(c, y, z):
    c.ball("skin", (0, y + 0.080, z + 0.797), 0.011, (0.8, 1, 1.2))
    for s in (-1, 1):
        c.ball("black+", (s * 0.020, y + 0.074, z + 0.812), 0.0065)
        c.rod("hide+", (s * 0.003, y + 0.079, z + 0.780), (s * 0.024, y + 0.070, z + 0.778), 0.0065, 0.004)
        c.rod("hide", (s * 0.050, y + 0.018, z + 0.830), (s * 0.052, y + 0.022, z + 0.795), 0.013, 0.008)
    c.rod("hide", (-0.035, y - 0.028, z + 0.825), (0.035, y - 0.028, z + 0.825), 0.030)


def soldier(name, coat="blue", legs="white", facing="white", trim="red", hat="shako", plume="red", gaiter="black",
            pack=True, faces=9000):
    c = Cast()
    foot_base(c)
    # marching, left foot forward
    c.chain(legs, [(-0.052, 0, 0.43), (-0.062, 0.075, 0.26)], [0.062, 0.046])
    c.chain(legs, [(0.052, 0, 0.43), (0.06, -0.02, 0.25)], [0.062, 0.046])
    c.chain(gaiter, [(-0.062, 0.075, 0.255), (-0.065, 0.12, 0.06)], [0.044, 0.028])
    c.chain(gaiter, [(0.06, -0.02, 0.245), (0.065, -0.115, 0.075)], [0.044, 0.028])
    c.rod(gaiter, (-0.065, 0.11, 0.045), (-0.07, 0.185, 0.042), 0.026, 0.022)
    c.rod(gaiter, (0.065, -0.12, 0.06), (0.068, -0.055, 0.036), 0.026, 0.022)
    c.chain(coat, [(0, 0, 0.43), (0, 0.0, 0.53), (0, 0.012, 0.645)], [0.088, 0.088, 0.104], flat=0.78)
    c.rod(coat, (-0.085, 0, 0.66), (0.085, 0, 0.66), 0.058)
    for s in (-1, 1):
        c.rod(coat, (s * 0.045, -0.055, 0.45), (s * 0.05, -0.10, 0.24), 0.048, 0.034, flat=0.5)
        c.rod(trim, (s * 0.13, 0.0, 0.715), (s * 0.165, 0, 0.695), 0.026, 0.030)
    c.ball(facing, (0, 0.062, 0.612), 0.092, (0.74, 0.66, 0.98))
    c.rod(trim, (0, 0.008, 0.70), (0, 0.014, 0.735), 0.048, 0.042)
    # arms: the left hand holds the butt of the musket
    c.chain(coat, [(-0.14, 0, 0.675), (-0.175, -0.035, 0.545), (-0.135, 0.085, 0.50)], [0.044, 0.038, 0.032])
    c.chain(coat, [(0.14, 0, 0.675), (0.178, -0.03, 0.55), (0.15, 0.04, 0.44)], [0.044, 0.038, 0.031])
    c.rod(trim, (-0.15, 0.04, 0.515), (-0.14, 0.072, 0.505), 0.038)
    c.rod(trim, (0.158, 0.018, 0.475), (0.152, 0.034, 0.45), 0.038)
    c.ball("skin", (-0.125, 0.105, 0.49), 0.029)
    c.ball("skin", (0.147, 0.052, 0.415), 0.029)
    c.chain("wood", [(-0.115, 0.115, 0.455), (-0.14, 0.085, 0.60), (-0.155, 0.045, 0.98)], [0.027, 0.018, 0.014])
    c.rod("steel", (-0.153, 0.055, 0.70), (-0.168, 0.018, 1.16), 0.010, ends=False)
    c.rod("steel", (-0.164, 0.026, 1.15), (-0.176, -0.002, 1.34), 0.007, 0.002, ends=False)
    # belts, pack, pouch
    strap = "white" if facing != "white" else "cream"
    for s in (-1, 1):
        c.belt(strap, (s * 0.085, 0.712), (-s * 0.072, 0.455), {coat, facing})
        for z in (0.55, 0.60, 0.65):
            c.ball("brass+", (s * 0.034, 0.118 if z > 0.56 else 0.108, z), 0.006)
    if pack:
        c.box("hide", (0, -0.135, 0.60), (0.20, 0.085, 0.155))
        c.rod("grey", (-0.10, -0.135, 0.70), (0.10, -0.135, 0.70), 0.034)
    c.box("black", (0.085, -0.105, 0.43), (0.11, 0.05, 0.075), (0.1, 0, 0.15))
    c.rod("skin", (0, 0.012, 0.735), (0, 0.016, 0.775), 0.030)
    c.ball("skin", (0, 0.022, 0.800), 0.056, (0.92, 1.02, 1.12))
    face(c, 0.0, 0.0)
    if hat == "shako":
        c.rod("black", (0, 0.015, 0.825), (0, 0.002, 0.975), 0.062, 0.076, ends=False)
        c.ball("black", (0, 0.072, 0.836), 0.048, (1, 0.80, 0.16))
        c.ball("brass", (0, 0.082, 0.895), 0.026, (1, 0.3, 1.1))
        c.belt("white", (-0.066, 0.955), (0.0, 0.915), {"black"}, 0.007, steps=6)
        c.belt("white", (0.066, 0.955), (0.0, 0.915), {"black"}, 0.007, steps=6)
        c.rod(plume, (0, 0.066, 0.965), (0, 0.060, 1.10), 0.017, 0.026)
    elif hat == "bearskin":
        c.chain("black", [(0, 0.015, 0.845), (0, 0.005, 0.93), (0, -0.005, 1.02)], [0.070, 0.088, 0.072])
        c.rod(plume, (-0.08, 0.02, 0.93), (-0.095, 0.015, 1.13), 0.016, 0.026)
        c.belt("white", (-0.07, 0.98), (0.07, 0.90), {"black"}, 0.009, steps=8)
    elif hat == "mitre":
        c.rod("brass", (0, 0.035, 0.83), (0, 0.01, 1.04), 0.066, 0.010, flat=0.5)
        c.ball(plume, (0, 0.01, 1.05), 0.022)
    elif hat == "helmet":
        c.ball("black", (0, 0.012, 0.850), 0.066, (1, 1.1, 1.0))
        c.chain(plume, [(0, 0.07, 0.925), (0, 0.0, 0.965), (0, -0.07, 0.90)], [0.020, 0.028, 0.02])
    elif hat == "cap":
        c.rod("black", (0, 0.015, 0.835), (0, 0.010, 0.90), 0.060, 0.074, ends=False)
        c.rod(trim, (0, 0.015, 0.845), (0, 0.014, 0.862), 0.064, 0.066, ends=False)
    return c.finish(name, faces=faces)


def rider(name, coat="blue", legs="white", trim="red", horse="bay", hat="helmet", plume="red", general=False, faces=14000):
    c = Cast(0.014)
    c.rod("base", (0, 0, 0), (0, 0, 0.03), 0.60, 0.57, flat=0.48, ends=False)
    if general:  # standing quietly
        feet = [(-0.095, 0.30, -1), (0.095, 0.27, -1), (-0.10, -0.34, 1), (0.10, -0.30, 1)]
        bend = [(-0.095, 0.31, 0.30), (0.095, 0.30, 0.30), (-0.10, -0.41, 0.34), (0.10, -0.38, 0.34)]
        lift = [0, 0, 0, 0]
    else:  # gallop
        feet = [(-0.095, 0.62, -1), (0.095, 0.50, -1), (-0.10, -0.62, 1), (0.10, -0.52, 1)]
        bend = [(-0.095, 0.50, 0.42), (0.095, 0.44, 0.34), (-0.10, -0.46, 0.40), (0.10, -0.42, 0.34)]
        lift = [0.16, 0.02, 0.05, 0.0]
    c.ball(horse, (0, 0.22, 0.72), 0.185, (0.86, 1.1, 1.05))
    c.ball(horse, (0, 0.0, 0.70), 0.185, (0.90, 1.3, 1.0))
    c.ball(horse, (0, -0.26, 0.75), 0.195, (0.92, 1.1, 1.0))
    ahead = 0.0 if general else 0.10
    c.chain(horse, [(0, 0.30, 0.80), (0, 0.42 + ahead * 0.5, 0.98), (0, 0.50 + ahead, 1.12)], [0.135, 0.10, 0.072])
    c.chain(horse, [(0, 0.49 + ahead, 1.13), (0, 0.62 + ahead, 1.02), (0, 0.71 + ahead, 0.93)], [0.075, 0.058, 0.044])
    for s in (-1, 1):
        c.rod(horse, (s * 0.035, 0.46 + ahead, 1.19), (s * 0.045, 0.47 + ahead, 1.26), 0.020, 0.007)
    for (x, y, z), f, up in zip(bend, feet, lift):
        top = (x * 0.9, 0.24 if f[2] < 0 else -0.28, 0.66)
        c.chain(horse, [top, (x, y, z)], [0.085, 0.045])
        c.chain(horse, [(x, y, z), (f[0], f[1], 0.09 + up)], [0.042, 0.028])
        c.rod("black", (f[0], f[1], 0.085 + up), (f[0], f[1] + 0.012, 0.045 + up), 0.030, 0.038)
    dark = "black" if horse != "cream" else "white"
    c.chain(dark, [(0, 0.44 + ahead, 1.20), (0, 0.33 + ahead * 0.6, 1.10), (0, 0.22, 0.95)], [0.030, 0.045, 0.040], flat=0.7)
    tail = [(0, -0.45, 0.85), (0, -0.56, 0.76), (0, -0.60, 0.46)] if general else [(0, -0.45, 0.86), (0, -0.66, 0.86), (0, -0.84, 0.70)]
    c.chain(dark, tail, [0.032, 0.048, 0.022])
    # saddle cloth and rider
    c.rod(trim, (0, -0.16, 0.80), (0, 0.10, 0.80), 0.172, 0.168, flat=0.80)
    for s in (-1, 1):
        c.chain(legs, [(s * 0.07, -0.03, 0.93), (s * 0.175, 0.11, 0.82)], [0.072, 0.056])
        c.chain("black", [(s * 0.178, 0.115, 0.815), (s * 0.185, 0.06, 0.62), (s * 0.188, 0.13, 0.60)], [0.052, 0.034, 0.026])
    c.chain(coat, [(0, -0.04, 0.95), (0, -0.02, 1.06), (0, 0.0, 1.17)], [0.092, 0.090, 0.104], flat=0.8)
    c.rod(coat, (-0.085, 0, 1.185), (0.085, 0, 1.185), 0.058)
    if general:
        c.chain(coat, [(0, -0.07, 1.0), (0, -0.16, 0.86), (0, -0.20, 0.74)], [0.12, 0.15, 0.13], flat=0.55)
    c.chain(coat, [(-0.14, 0, 1.20), (-0.18, 0.03, 1.06), (-0.10, 0.17, 1.02)], [0.044, 0.038, 0.032])
    c.ball("skin", (-0.085, 0.185, 1.02), 0.028)
    if general:
        c.chain(coat, [(0.14, 0, 1.20), (0.185, 0.02, 1.07), (0.09, 0.10, 1.03)], [0.044, 0.038, 0.032])
        c.ball("skin", (0.07, 0.11, 1.03), 0.028)
    else:
        c.chain(coat, [(0.14, 0, 1.20), (0.235, 0.05, 1.27), (0.22, 0.12, 1.40)], [0.044, 0.038, 0.032])
        c.ball("skin", (0.218, 0.13, 1.43), 0.029)
        c.chain("steel", [(0.218, 0.14, 1.45), (0.215, 0.26, 1.58), (0.21, 0.42, 1.66)], [0.011, 0.011, 0.004], flat=0.5)
    c.rod(trim if not general else coat, (0, 0.004, 1.235), (0, 0.010, 1.27), 0.046, 0.042)
    c.rod("skin", (0, 0.008, 1.265), (0, 0.012, 1.31), 0.030)
    c.ball("skin", (0, 0.020, 1.335), 0.056, (0.92, 1.02, 1.12))
    face(c, -0.002, 0.535)
    for s in (-1, 1):  # bridle and eye
        c.rod("hide+", (s * 0.050, 0.60 + ahead, 1.055), (s * 0.048, 0.70 + ahead, 0.945), 0.008)
        c.rod("hide+", (s * 0.052, 0.66 + ahead, 0.975), (s * 0.075, 0.18, 1.02), 0.007)
        c.ball("black+", (s * 0.052, 0.555 + ahead, 1.105), 0.012)
    c.rod("hide+", (-0.045, 0.665 + ahead, 1.015), (0.045, 0.665 + ahead, 1.015), 0.010)
    if general:  # the hat worn across
        c.chain("black", [(-0.165, 0.01, 1.385), (0, 0.0, 1.45), (0.165, 0.01, 1.385)], [0.020, 0.068, 0.020], flat=0.55)
        c.rod("black", (-0.06, 0.02, 1.385), (0.06, 0.02, 1.385), 0.055)
        c.ball("red", (0.085, 0.045, 1.43), 0.016)
    elif hat == "helmet":
        c.ball("brass", (0, 0.010, 1.385), 0.066, (1, 1.1, 1.0))
        c.chain("black", [(0, 0.06, 1.47), (0, -0.02, 1.50), (0, -0.10, 1.40), (0, -0.14, 1.26)], [0.018, 0.030, 0.026, 0.014])
        c.rod(plume, (-0.06, 0.03, 1.42), (-0.07, 0.02, 1.57), 0.013, 0.022)
    elif hat == "shako":
        c.rod("black", (0, 0.012, 1.36), (0, 0.0, 1.50), 0.062, 0.076, ends=False)
        c.rod(plume, (0, 0.066, 1.49), (0, 0.06, 1.63), 0.016, 0.026)
    elif hat == "bearskin":
        c.chain("grey", [(0, 0.012, 1.38), (0, 0.0, 1.48)], [0.072, 0.082])
        c.rod(plume, (-0.07, 0.02, 1.45), (-0.085, 0.015, 1.62), 0.014, 0.022)
    return c.finish(name, faces=faces)


def gun(name):
    c = Cast()
    c.box("base", (0, -0.10, 0.012), (0.56, 1.06, 0.024))
    c.chain("brass", [(0, -0.12, 0.345), (0, 0.10, 0.36), (0, 0.46, 0.385)], [0.062, 0.056, 0.042], ends=False)
    c.ball("brass", (0, -0.13, 0.345), 0.062, (1, 0.6, 1))
    c.ball("brass", (0, -0.185, 0.343), 0.020)
    c.rod("brass", (0, 0.44, 0.383), (0, 0.475, 0.386), 0.052, 0.052, ends=False)
    for s in (-1, 1):
        c.chain("green", [(s * 0.055, 0.12, 0.33), (s * 0.05, -0.16, 0.26), (s * 0.035, -0.56, 0.06)], [0.030, 0.034, 0.028])
        bm = c.bm("green")
        n = 36
        for i in range(n):  # rim
            a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
            p = lambda t: (s * 0.20, 0.06 + 0.245 * math.cos(t), 0.27 + 0.245 * math.sin(t))
            c.rod("green", p(a), p(b), 0.022, ends=False)
            q = lambda t: (s * 0.20, 0.06 + 0.268 * math.cos(t), 0.27 + 0.268 * math.sin(t))
            c.rod("steel", q(a), q(b), 0.011, ends=False)
        for i in range(12):
            a = 2 * math.pi * i / 12
            c.rod("green", (s * 0.20, 0.06, 0.27), (s * 0.20, 0.06 + 0.24 * math.cos(a), 0.27 + 0.24 * math.sin(a)), 0.013, ends=False)
        c.rod("steel", (s * 0.17, 0.06, 0.27), (s * 0.245, 0.06, 0.27), 0.034, 0.026)
    c.rod("steel", (-0.2, 0.06, 0.27), (0.2, 0.06, 0.27), 0.022, ends=False)
    return c.finish(name, faces=12000)


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    soldier("fr")
    soldier("garde", hat="bearskin", plume="red")
    soldier("autrichien", coat="cream", facing="cream", trim="red", hat="helmet", plume="brass")
    soldier("russe", coat="green", facing="green", trim="red", plume="black")
    soldier("anglais", coat="scarlet", facing="scarlet", trim="white", legs="grey", gaiter="grey", plume="white")
    soldier("prussien", coat="prussian", facing="prussian", trim="red", legs="grey", gaiter="black", hat="cap")
    soldier("allie", coat="blue", facing="blue", trim="brass", legs="grey", gaiter="grey", plume="white")
    soldier("capote", coat="greatcoat", facing="greatcoat", trim="grey", legs="greatcoat", plume="red")
    rider("cuirassier", coat="steel", trim="blue")
    rider("chasseur", coat="green", trim="red", hat="shako", plume="green", horse="bay")
    rider("dragon_anglais", coat="scarlet", trim="blue", hat="bearskin", plume="white", legs="grey", horse="grey")
    rider("cavalier_russe", coat="cream", trim="green", hat="helmet", plume="black", horse="black")
    rider("empereur", coat="greatcoat", trim="scarlet", horse="cream", general=True)
    gun("canon")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT))


def preview():
    bpy.ops.wm.open_mainfile(filepath=str(OUT))
    s = bpy.context.scene
    s.render.engine = "BLENDER_EEVEE"
    for i, ob in enumerate(sorted(s.collection.objects, key=lambda o: o.name)):
        ob.location = ((i % 7 - 3) * 1.0, (i // 7) * 1.9, 0)
        ob.rotation_euler.z = math.pi + 0.5
    bpy.ops.mesh.primitive_plane_add(size=60)
    bpy.context.object.data.materials.append(paint("wood"))
    w = bpy.data.worlds.new("w")
    s.world = w
    w.color = (0.02, 0.025, 0.035)
    for at, e, size, col in (((-4, -5, 6), 900, 2.5, (1, 0.8, 0.6)), ((6, 5, 4), 500, 3, (0.5, 0.65, 1))):
        l = bpy.data.lights.new("l", "AREA")
        l.energy, l.size, l.color = e, size, col
        o = bpy.data.objects.new("l", l)
        o.location = at
        o.rotation_euler = (Vector((0, 1, 0.5)) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
        s.collection.objects.link(o)
    cam = bpy.data.objects.new("c", bpy.data.cameras.new("c"))
    s.collection.objects.link(cam)
    s.camera = cam
    cam.data.lens = 40
    cam.location = (-1.2, -3.4, 1.5)
    cam.rotation_euler = (Vector((-1.2, 0.9, 0.5)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    s.render.resolution_x, s.render.resolution_y = 1920, 1080
    s.eevee.taa_render_samples = 48
    s.view_settings.view_transform = "AgX"
    s.render.image_settings.file_format = "JPEG"
    s.render.filepath = str(ROOT / "build/table/figures.jpg")
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    if "preview" not in sys.argv:
        build()
    preview()
