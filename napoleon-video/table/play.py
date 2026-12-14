"""Play the scenes on the war table in Blender.

blender -b --factory-startup --python table/play.py -- SCENE [still SECONDS ...]

Every scene is a function of film time: it places the lead figures, the light and the camera for each frame. Positions
of the labels on screen are written to build/table/SCENE.json for the film to letter.
"""

import json
import math
import sys
import time
from pathlib import Path

import bpy
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Euler, Matrix, Vector

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "build/table"
TEX = ROOT / "build/textures"
FPS = 30
TIMES = json.loads((ROOT / "build/times.json").read_text(encoding="utf8"))["lines"]
GROUND = json.loads((OUT / "grounds.json").read_text())
rng = np.random.default_rng(1805)


def T(spot, shift=0.0):
    if spot.endswith(">"):
        a, d, _ = TIMES[spot[:-1]]
        return a + d + shift
    key, _, part = spot.partition("|")
    a, d, b = TIMES[key]
    return a + (b[int(part) - 1] if part else 0) + shift


def ease(x):
    x = np.clip(x, 0, 1)
    return x * x * x * (x * (6 * x - 15) + 10)


def mix(a, b, t):
    return a + (b - a) * t


def run(keys, t):
    """Value at time t of a list of (time, value...) keys, moving smoothly through all of them."""
    ts = [k[0] for k in keys]
    if t <= ts[0]:
        return np.array(keys[0][1:], "f8")
    if t >= ts[-1]:
        return np.array(keys[-1][1:], "f8")
    i = int(np.searchsorted(ts, t, "right")) - 1
    v = [np.array(k[1:], "f8") for k in keys]

    def slope(j):
        if j in (0, len(keys) - 1):
            return np.zeros_like(v[0])
        a, b = (v[j] - v[j - 1]) / (ts[j] - ts[j - 1]), (v[j + 1] - v[j]) / (ts[j + 1] - ts[j])
        return np.where(a * b > 0, 2 * a * b / (a + b + 1e-12 * np.sign(a + b)), 0.0)

    h = ts[i + 1] - ts[i]
    x = (t - ts[i]) / h
    return ((2 * x**3 - 3 * x**2 + 1) * v[i] + (x**3 - 2 * x**2 + x) * h * slope(i)
            + (-2 * x**3 + 3 * x**2) * v[i + 1] + (x**3 - x**2) * h * slope(i + 1))


# ---------------------------------------------------------------- the set

def nodes(m):
    t = m.node_tree
    return t, t.nodes["Principled BSDF"], t.links


def image(path, data=False):
    im = bpy.data.images.load(str(path), check_existing=True)
    if data:
        im.colorspace_settings.name = "Non-Color"
    return im


def picture(t, path, data=False, scale=None, smooth=True):
    n = t.nodes.new("ShaderNodeTexImage")
    n.image = image(path, data)
    n.interpolation = "Cubic" if smooth else "Closest"
    if scale:
        c, m = t.nodes.new("ShaderNodeTexCoord"), t.nodes.new("ShaderNodeMapping")
        m.inputs["Scale"].default_value = (scale, scale, scale)
        t.links.new(c.outputs["Object"], m.inputs["Vector"])
        t.links.new(m.outputs["Vector"], n.inputs["Vector"])
    return n


class Set:
    def __init__(self, name, ground, wide, rise, figure, samples=36):
        bpy.ops.wm.open_mainfile(filepath=str(OUT / "figures.blend"))
        self.name, self.s = name, bpy.context.scene
        self.kinds = {o.name: o for o in list(self.s.collection.objects)}
        for o in self.kinds.values():
            self.s.collection.objects.unlink(o)
        s = self.s
        s.render.engine = "BLENDER_EEVEE"
        s.eevee.taa_render_samples = samples
        s.eevee.use_raytracing = False
        s.eevee.shadow_ray_count, s.eevee.shadow_step_count = 2, 6
        s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 1920, 1080, 100
        s.render.image_settings.file_format, s.render.image_settings.quality = "JPEG", 96
        s.view_settings.view_transform, s.view_settings.look = "AgX", "AgX - Medium High Contrast"
        self.figure, self.wide = figure, wide
        self.units, self.tags, self.actions = [], [], []
        self.g = GROUND[ground]
        self.high = wide * self.g["h"] / self.g["w"]
        self.rise = rise
        hm = bpy.data.images.load(str(OUT / f"{ground}_height.png"))
        hm.colorspace_settings.name = "Non-Color"
        a = np.array(hm.pixels[:], "f4").reshape(hm.size[1], hm.size[0], -1)[::-1, :, 0]
        self.z = a * rise
        self.ground = ground
        self.camera()

    def camera(self):
        c = bpy.data.cameras.new("cam")
        self.cam = bpy.data.objects.new("cam", c)
        self.s.collection.objects.link(self.cam)
        self.s.camera = self.cam
        c.dof.use_dof, c.clip_start, c.clip_end = True, 0.05, 500
        c.dof.aperture_blades = 7

    def at(self, lon, lat):
        """Table position of a place on earth."""
        g = self.g
        r = np.radians(lat)
        x = (np.asarray(lon) + 180) / 360 * g["n"]
        y = (1 - np.arcsinh(np.tan(r)) / np.pi) / 2 * g["n"]
        u, v = (x - g["x0"]) / (g["x1"] - g["x0"]), (y - g["y0"]) / (g["y1"] - g["y0"])
        return np.stack([(u - 0.5) * self.wide, (0.5 - v) * self.high], -1)

    def floor(self, x, y):
        h, w = self.z.shape
        u = np.clip((np.asarray(x) / self.wide + 0.5) * (w - 1), 0, w - 1.001)
        v = np.clip((0.5 - np.asarray(y) / self.high) * (h - 1), 0, h - 1.001)
        i, j = u.astype(int), v.astype(int)
        a, b = u - i, v - j
        z = self.z
        return (z[j, i] * (1 - a) + z[j, i + 1] * a) * (1 - b) + (z[j + 1, i] * (1 - a) + z[j + 1, i + 1] * a) * b

    def table(self, scale=0.055):
        bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 0, -0.30))
        ob = bpy.context.object
        m = bpy.data.materials.new("table")
        m.use_nodes = True
        t, b, l = nodes(m)
        l.new(picture(t, TEX / "wood_diff.jpg", scale=scale).outputs["Color"], b.inputs["Base Color"])
        l.new(picture(t, TEX / "wood_rough.jpg", True, scale).outputs["Color"], b.inputs["Roughness"])
        nm = t.nodes.new("ShaderNodeNormalMap")
        l.new(picture(t, TEX / "wood_nor.jpg", True, scale).outputs["Color"], nm.inputs["Color"])
        l.new(nm.outputs["Normal"], b.inputs["Normal"])
        ob.data.materials.append(m)

    def sheet(self, cells=560, plate=None):
        """The map lying on the table, or the modelled ground, with its height."""
        n, k = cells, max(2, round(cells * self.high / self.wide))
        u, v = np.meshgrid(np.linspace(0, 1, n + 1), np.linspace(0, 1, k + 1))
        x, y = (u - 0.5) * self.wide, (v - 0.5) * self.high
        z = self.floor(x, y)
        verts = np.stack([x, y, z], -1).reshape(-1, 3)
        i = np.arange((n + 1) * (k + 1)).reshape(k + 1, n + 1)
        faces = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
        me = bpy.data.meshes.new("sheet")
        me.from_pydata(verts.tolist(), [], faces.tolist())
        uv = me.uv_layers.new(name="uv")
        uv.data.foreach_set("uv", np.stack([u, v], -1).reshape(-1, 2)[faces.reshape(-1)].astype("f4").ravel())
        me.polygons.foreach_set("use_smooth", np.ones(len(faces), bool))
        ob = bpy.data.objects.new("sheet", me)
        self.s.collection.objects.link(ob)
        m = bpy.data.materials.new("sheet")
        m.use_nodes = True
        t, b, l = nodes(m)
        color = picture(t, OUT / f"{plate or self.ground}.png")
        l.new(color.outputs["Color"], b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = 0.82
        b.inputs["Specular IOR Level"].default_value = 0.25
        me.materials.append(m)
        self.paper = (t, b, l, color)
        return ob

    def board(self, deep=0.9, rim=0.5):
        """A wooden frame around a modelled battlefield."""
        m = bpy.data.materials.new("frame")
        m.use_nodes = True
        t, b, l = nodes(m)
        l.new(picture(t, TEX / "wood_diff.jpg", scale=0.12).outputs["Color"], b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = 0.35
        w, h = self.wide / 2, self.high / 2
        for x, y, sx, sy in ((0, h + rim / 2, 2 * w + 2 * rim, rim), (0, -h - rim / 2, 2 * w + 2 * rim, rim),
                             (w + rim / 2, 0, rim, 2 * h), (-w - rim / 2, 0, rim, 2 * h)):
            bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, 0.22 - deep / 2))
            ob = bpy.context.object
            ob.scale = (sx, sy, deep)
            mod = ob.modifiers.new("b", "BEVEL")
            mod.width, mod.segments = 0.04, 3
            ob.data.materials.append(m)

    def room(self, strength=0.35, turn=0.0):
        w = bpy.data.worlds.new("room")
        self.s.world = w
        w.use_nodes = True
        t = w.node_tree
        bg = t.nodes["Background"]
        e = t.nodes.new("ShaderNodeTexEnvironment")
        e.image = image(TEX / "room.hdr")
        c, m = t.nodes.new("ShaderNodeTexCoord"), t.nodes.new("ShaderNodeMapping")
        m.inputs["Rotation"].default_value[2] = math.radians(turn)
        t.links.new(c.outputs["Generated"], m.inputs["Vector"])
        t.links.new(m.outputs["Vector"], e.inputs["Vector"])
        t.links.new(e.outputs["Color"], bg.inputs["Color"])
        bg.inputs["Strength"].default_value = strength
        dark, pick, path = (t.nodes.new(n) for n in ("ShaderNodeBackground", "ShaderNodeMixShader", "ShaderNodeLightPath"))
        dark.inputs["Color"].default_value = (0.010, 0.006, 0.004, 1)  # what the camera itself sees behind the table
        t.links.new(path.outputs["Is Camera Ray"], pick.inputs[0])
        t.links.new(bg.outputs[0], pick.inputs[1])
        t.links.new(dark.outputs[0], pick.inputs[2])
        t.links.new(pick.outputs[0], t.nodes["World Output"].inputs["Surface"])
        self.air = bg

    def lamp(self, at, to, energy, size, color, kind="AREA"):
        l = bpy.data.lights.new("lamp", kind)
        l.energy, l.color = energy, color
        if kind == "AREA":
            l.shape, l.size = "DISK", size
        elif kind == "SUN":
            l.angle = size
        else:
            l.shadow_soft_size = size
        o = bpy.data.objects.new("lamp", l)
        o.location = at
        o.rotation_euler = (Vector(to) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
        self.s.collection.objects.link(o)
        return o

    def candle(self, x, y, size=1.0, power=900):
        """A candle in a brass stick; its light trembles."""
        def mat(name, color, rough, metal=0, glow=0):
            m = bpy.data.materials.new(name)
            m.use_nodes = True
            b = m.node_tree.nodes["Principled BSDF"]
            b.inputs["Base Color"].default_value = (*color, 1)
            b.inputs["Roughness"].default_value, b.inputs["Metallic"].default_value = rough, metal
            if glow:
                b.inputs["Emission Color"].default_value = (*color, 1)
                b.inputs["Emission Strength"].default_value = glow
            return m

        brass, wax = mat("brass2", (0.72, 0.45, 0.13), 0.22, 1), mat("wax", (0.86, 0.78, 0.60), 0.45, 0, 0.12)
        z = -0.30
        for r, h, m in ((1.5, 0.12, brass), (0.55, 0.25, brass), (0.30, 1.1, brass), (0.55, 0.35, brass), (0.34, 3.2, wax)):
            bpy.ops.mesh.primitive_cylinder_add(radius=r * size, depth=h * size, location=(x, y, z + h * size / 2), vertices=48)
            o = bpy.context.object
            mod = o.modifiers.new("b", "BEVEL")
            mod.width, mod.segments = 0.05 * size, 3
            for p in o.data.polygons:
                p.use_smooth = True
            o.data.materials.append(m)
            z += h * size
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.13 * size, location=(x, y, z + 0.36 * size))
        flame = bpy.context.object
        flame.scale = (1, 1, 2.6)
        flame.data.materials.append(mat("flame", (1.0, 0.56, 0.18), 1, 0, 60))
        flame.visible_shadow = False
        light = self.lamp((x, y, z + 0.5 * size), (x, y, 0), power, 0.16 * size, (1.0, 0.58, 0.26), "POINT")

        def flicker(t):
            k = 1 + 0.07 * math.sin(t * 9.1 + 0.6 * math.sin(t * 5.3)) + 0.05 * math.sin(t * 23.7 + 1) + 0.05 * math.sin(t * 3.1)
            light.data.energy = power * k
            flame.scale = (1, 1, 2.6 * (0.85 + 0.2 * k))

        self.actions.append(flicker)
        return light

    def props(self):
        d = json.loads((OUT / f"{self.ground}_props.json").read_text())
        def mat(name, color, rough=0.8):
            m = bpy.data.materials.new(name)
            m.use_nodes = True
            b = m.node_tree.nodes["Principled BSDF"]
            info = m.node_tree.nodes.new("ShaderNodeObjectInfo")
            hue = m.node_tree.nodes.new("ShaderNodeHueSaturation")
            hue.inputs["Color"].default_value = (*color, 1)
            add = m.node_tree.nodes.new("ShaderNodeMath")
            add.inputs[1].default_value = 0.55
            m.node_tree.links.new(info.outputs["Random"], add.inputs[0])
            m.node_tree.links.new(add.outputs[0], hue.inputs["Value"])
            m.node_tree.links.new(hue.outputs["Color"], b.inputs["Base Color"])
            b.inputs["Roughness"].default_value = rough
            return m

        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1)
        tree = bpy.context.object
        for v in tree.data.vertices:
            n = math.sin(v.co.x * 7) * math.sin(v.co.y * 8 + 1) * math.sin(v.co.z * 6 + 2)
            v.co *= 1 + 0.30 * n
        tree.data.materials.append(mat("leaf", (0.070, 0.085, 0.035) if self.ground == "austerlitz" else (0.055, 0.095, 0.030)))
        for p in tree.data.polygons:
            p.use_smooth = True
        self.s.collection.objects.unlink(tree)
        k = self.figure * 0.82
        self.scenery = []
        for u, v, r in d["trees"]:
            x, y = (u - 0.5) * self.wide, (0.5 - v) * self.high
            o = tree.copy()
            o.location = (x, y, float(self.floor(x, y)) + 0.22 * k * r)
            o.scale = (0.26 * k * r, 0.26 * k * r, 0.36 * k * r)
            o.rotation_euler.z = r * 40
            self.s.collection.objects.link(o)
            self.scenery.append(o)
        wall, roof = mat("wall", (0.62, 0.55, 0.43)), mat("roof", (0.26, 0.11, 0.065))
        for u, v, a, church in d["houses"]:
            x, y = (u - 0.5) * self.wide, (0.5 - v) * self.high
            z = float(self.floor(x, y))
            w, h, deep = 0.34 * k, 0.22 * k, 0.24 * k
            p = [(-w, -deep, 0), (w, -deep, 0), (w, deep, 0), (-w, deep, 0), (-w, -deep, h), (w, -deep, h), (w, deep, h), (-w, deep, h),
                 (-w, 0, h * 1.85), (w, 0, h * 1.85)]
            e = 1.12
            r = [(-w * e, -deep * 1.2, h * 0.9), (w * e, -deep * 1.2, h * 0.9), (w * e, 0, h * 1.95), (-w * e, 0, h * 1.95),
                 (-w * e, deep * 1.2, h * 0.9), (w * e, deep * 1.2, h * 0.9)]
            for pts, faces, m in ((p, [(0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 9, 5), (3, 0, 4, 8, 7)], wall),
                                  (r, [(0, 1, 2, 3), (3, 2, 5, 4)], roof)):
                me = bpy.data.meshes.new("house")
                me.from_pydata(pts, [], faces)
                me.materials.append(m)
                o = bpy.data.objects.new("house", me)
                o.location, o.rotation_euler.z = (x, y, z - 0.01), a
                self.s.collection.objects.link(o)
                self.scenery.append(o)
            if church:
                for size, at, depth, verts, m in ((0.10, 0.42, 0.84, 4, wall), (0.15, 1.08, 0.50, 4, roof)):
                    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=size * k * 1.4, radius2=size * k * 1.4 if m is wall else 0, depth=depth * k,
                                                    location=(x + 0.36 * k * math.cos(a), y + 0.36 * k * math.sin(a), z + at * k))
                    bpy.context.object.rotation_euler.z = a + math.pi / 4
                    bpy.context.object.data.materials.append(m)
                    self.scenery.append(bpy.context.object)

    def clear(self, keys, near=2.6, wide=0.9):
        """Take away trees and houses that would stand between the camera and what it looks at."""
        for t in np.arange(keys[0][0], keys[-1][0], 0.2):
            self.look(t, keys)
            x, y, z = run(keys, t)[:3]
            eye, aim = np.array(self.cam.location), np.array([x, y, z])
            for o in list(self.scenery):
                p = np.array(o.location)
                d = aim - eye
                k = np.clip(np.dot(p - eye, d) / np.dot(d, d), 0, 1)
                line = eye + d * k
                if np.linalg.norm(p - eye) < near or (k < 0.92 and np.linalg.norm(p - line) < wide * min(1, 0.4 + k)):
                    bpy.data.objects.remove(o)
                    self.scenery.remove(o)

    # ------------------------------------------------------------ figures

    def add(self, kind, n, scale=1.0):
        made = []
        for _ in range(n):
            o = self.kinds[kind].copy()
            self.s.collection.objects.link(o)
            o.hide_render = True
            made.append(o)
        made = {"kind": kind, "obs": made, "scale": self.figure * scale, "jit": rng.uniform(-1, 1, (n, 4))}
        self.units.append(made)
        return made

    def pose(self, unit, i, x, y, heading, fall=0.0, show=True, lift=0.0, z=None):
        o = unit["obs"][i]
        o.hide_render = not bool(show)
        if not show:
            return
        j, k = unit["jit"][i], unit["scale"]
        base = float(self.floor(x, y)) if z is None else z
        fall = float(fall)
        way = 1 if j[2] > 0 else -1
        o.location = (x, y, base + lift + 0.17 * k * math.sin(abs(fall) * math.pi / 2) + 0.004)
        o.rotation_euler = (way * fall * math.radians(86) , j[1] * 0.5 * abs(fall), heading + j[0] * 0.06 + j[3] * 0.9 * abs(fall))
        o.scale = (k,) * 3

    def block(self, unit, t, path, cols, gap=(0.62, 0.62), face=None, falls=None, hop=0.05):
        """A body of men moving in ranks along path [(time, x, y)]; falls is (start, end, share lost)."""
        n = len(unit["obs"])
        if t > unit.get("until", 1e9):
            for o in unit["obs"]:
                o.hide_render = True
            return
        if "faces" not in unit:
            unit["faces"] = 0.0
        p = run(path, t)
        q = run(path, t + 0.05) - p
        moving = float(np.hypot(*q)) / 0.05
        if face is not None:
            a = face(t) if callable(face) else face
        else:  # face the way the path runs
            later = run(path, t + 0.6) - run(path, t - 0.6)
            a = math.atan2(-later[0], later[1]) if np.hypot(*later) > 0.004 else unit["faces"]
            unit["faces"] = a
        k = unit["scale"]
        rows = math.ceil(n / cols)
        c, s = math.cos(a), math.sin(a)
        for i in range(n):
            r, col = divmod(i, cols)
            wide = min(cols, n - r * cols)
            j = unit["jit"][i]
            dx = (col - (wide - 1) / 2) * gap[0] * k + j[0] * 0.05 * k
            dy = ((rows - 1) / 2 - r) * gap[1] * k + j[1] * 0.05 * k
            step = abs(math.sin(t * 7.5 + i * 1.7)) * hop * k * min(1, moving * 1.5)
            fall = 0.0
            if falls:
                order = (unit["jit"][i, 3] + 1) / 2
                if order < falls[2]:
                    when = falls[0] + (falls[1] - falls[0]) * order / falls[2]
                    fall = float(np.clip((t - when) / 0.45, 0, 1)) ** 2
                    if fall > 0 and "lie" not in unit:
                        unit["lie"] = {}
                    if fall > 0:  # he stays where he fell
                        if i not in unit["lie"]:
                            unit["lie"][i] = (p[0] + c * dx - s * dy, p[1] + s * dx + c * dy, a)
                        x, y, b = unit["lie"][i]
                        self.pose(unit, i, x, y, b, fall)
                        continue
            self.pose(unit, i, p[0] + c * dx - s * dy, p[1] + s * dx + c * dy, a, 0.0, lift=step)

    # ------------------------------------------------------------ smoke, camera, output

    def smoke(self, puffs):
        """puffs: (time, x, y, size, life, drift). White powder smoke that swells and thins."""
        m = bpy.data.materials.new("smoke")
        m.use_nodes = True
        t = m.node_tree
        t.nodes.clear()
        out = t.nodes.new("ShaderNodeOutputMaterial")
        add, clear, body, glow = (t.nodes.new(n) for n in ("ShaderNodeMixShader", "ShaderNodeBsdfTransparent", "ShaderNodeBsdfDiffuse", "ShaderNodeEmission"))
        c, info, noise, grad = (t.nodes.new(n) for n in ("ShaderNodeTexCoord", "ShaderNodeObjectInfo", "ShaderNodeTexNoise", "ShaderNodeMath"))
        body.inputs["Color"].default_value = (0.80, 0.78, 0.74, 1)
        glow.inputs["Color"].default_value = (0.75, 0.72, 0.68, 1)
        glow.inputs["Strength"].default_value = 0.10
        both = t.nodes.new("ShaderNodeAddShader")
        t.links.new(body.outputs[0], both.inputs[0])
        t.links.new(glow.outputs[0], both.inputs[1])
        noise.noise_dimensions = "4D"
        noise.inputs["Scale"].default_value, noise.inputs["Detail"].default_value = 1.5, 6
        t.links.new(c.outputs["Object"], noise.inputs["Vector"])
        w = t.nodes.new("ShaderNodeMath")
        w.operation, w.inputs[1].default_value = "MULTIPLY", 40
        t.links.new(info.outputs["Random"], w.inputs[0])
        t.links.new(w.outputs[0], noise.inputs["W"])
        dist = t.nodes.new("ShaderNodeVectorMath")
        dist.operation = "LENGTH"
        t.links.new(c.outputs["Object"], dist.inputs[0])
        ramp = t.nodes.new("ShaderNodeMapRange")
        ramp.interpolation_type = "SMOOTHSTEP"
        for k, v in zip(("From Min", "From Max", "To Min", "To Max"), (1.0, 0.1, 0, 1)):
            ramp.inputs[k].default_value = v
        t.links.new(dist.outputs["Value"], ramp.inputs["Value"])
        cut = t.nodes.new("ShaderNodeMapRange")
        for k, v in zip(("From Min", "From Max", "To Min", "To Max"), (0.36, 0.68, 0, 1)):
            cut.inputs[k].default_value = v
        t.links.new(noise.outputs["Fac"], cut.inputs["Value"])
        a, b = t.nodes.new("ShaderNodeMath"), t.nodes.new("ShaderNodeMath")
        a.operation = b.operation = "MULTIPLY"
        t.links.new(ramp.outputs[0], a.inputs[0])
        t.links.new(cut.outputs[0], a.inputs[1])
        t.links.new(a.outputs[0], b.inputs[0])
        t.links.new(info.outputs["Alpha"], b.inputs[1])
        t.links.new(b.outputs[0], add.inputs[0])
        t.links.new(clear.outputs[0], add.inputs[1])
        t.links.new(both.outputs[0], add.inputs[2])
        t.links.new(add.outputs[0], out.inputs["Surface"])
        m.surface_render_method = "BLENDED"
        bpy.ops.mesh.primitive_plane_add(size=2)
        card = bpy.context.object
        card.data.materials.append(m)
        card.visible_shadow = False
        self.s.collection.objects.unlink(card)
        obs = []
        for p in puffs:
            o = card.copy()
            self.s.collection.objects.link(o)
            obs.append((o, p))

        def play(now):
            for o, (t0, x, y, size, life, drift) in obs:
                q = (now - t0) / life
                o.hide_render = not bool(0 < q < 1)
                if o.hide_render:
                    continue
                r = size * (0.25 + 0.95 * (1 - (1 - q) ** 2.2))
                o.location = (x + drift[0] * q * life, y + drift[1] * q * life, float(self.floor(x, y)) + r * 0.45 + q * size * 0.5)
                o.rotation_euler = self.cam.rotation_euler
                o.scale = (r, r, r)
                o.color = (1, 1, 1, float(0.85 * min(1, q * 14) * (1 - q) ** 1.3))

        self.late = getattr(self, "late", []) + [play]

    def look(self, t, keys):
        """Camera keys: time, target x y z, distance, azimuth, elevation, lens, f-stop."""
        x, y, z, dist, az, el, lens, stop = run(keys, t)
        az, el = math.radians(az), math.radians(el)
        back = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
        sway = Vector((math.sin(t * 0.31), math.sin(t * 0.23 + 1), 0.5 * math.sin(t * 0.37))) * dist * 0.0022
        target = Vector((x, y, z))
        self.cam.location = target + back * dist + sway
        self.cam.rotation_euler = (-back).to_track_quat("-Z", "Y").to_euler()
        self.cam.data.lens = lens
        self.cam.data.dof.focus_distance = dist
        self.cam.data.dof.aperture_fstop = stop

    def tag(self, text, x, y, up, t0, t1, style="place", z=None):
        base = float(self.floor(x, y)) if z is None else z
        self.tags.append({"text": text, "at": (x, y, base + up), "t0": t0, "t1": t1, "style": style, "track": []})

    def play(self, spans, act, keys, stills=None):
        """Render the spans [(start, end)] of film time, or single stills."""
        s = self.s
        frames = [f for a, b in spans for f in range(round(a * FPS), round(b * FPS))]
        t1 = spans[-1][1]
        where = OUT / self.name
        where.mkdir(exist_ok=True)
        started = time.time()
        for n, f in enumerate(frames if stills is None else [round(v * FPS) for v in stills]):
            t = f / FPS
            act(t)
            for a in self.actions:
                a(t)
            self.look(t, keys)
            for a in getattr(self, "late", []):
                a(t)
            bpy.context.view_layer.update()
            if stills is None:
                for g in self.tags:
                    p = world_to_camera_view(s, self.cam, Vector(g["at"]))
                    g["track"].append([round(p.x, 5), round(1 - p.y, 5), round(p.z, 3)])
                path = where / f"{f:06}.jpg"
                if path.exists() and "fresh" not in sys.argv:
                    continue
            else:
                path = ROOT / f"build/look/{self.name}_{t:.1f}.jpg"
            s.render.filepath = str(path)
            bpy.ops.render.render(write_still=True)
            if n % 300 == 0:
                print(f"AT {self.name} {t:.1f} of {t1:.1f}, {(time.time() - started) / (n + 1):.2f} s a frame", flush=True)
        if stills is None:
            (OUT / f"{self.name}.json").write_text(json.dumps({"frames": frames, "tags": self.tags}), encoding="utf8")
            print("DONE", self.name, len(frames), flush=True)


def main():
    sys.path.insert(0, str(ROOT / "table"))
    import campaigns
    import scenes
    import waterloo

    args = sys.argv[sys.argv.index("--") + 1 :]
    stills = [float(v) if v[0].isdigit() else T(v.split("+")[0], float(v.split("+")[1]) if "+" in v else 0) for v in args[args.index("still") + 1 :]] if "still" in args else None
    for home in (scenes, campaigns, waterloo):
        if hasattr(home, args[0]):
            getattr(home, args[0])(stills)


if __name__ == "__main__":
    main()
