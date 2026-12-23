"""Tin toys: how a flat printed sheet becomes a car.

A real tin toy starts as a flat sheet that is printed first and stamped afterwards. The cars here are made the same way.
`car(spec)` draws the side, the top and both ends of the car as pictures (print.py), then bends a shell whose
surface looks them up by position. Everything is in toy units: one car is about 4 units long.
"""
import math
import bpy, bmesh
import numpy as np
from mathutils import Vector

TAU = math.tau


# ------------------------------------------------------------------ materials
def principled(name, **v):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    names = dict(color='Base Color', metal='Metallic', rough='Roughness', coat='Coat Weight', coat_rough='Coat Roughness', emit='Emission Color', glow='Emission Strength', alpha='Alpha', trans='Transmission Weight', spec='Specular IOR Level')
    for k, x in v.items(): b.inputs[names[k]].default_value = (*lin(x), 1) if k in ('color', 'emit') else x
    return m


def lin(c):
    """A colour written as '#rrggbb' or sRGB numbers, in linear light."""
    if isinstance(c, str): c = [int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c[:3])


def wear(m, amount=.5, scale=9., seed=0.):
    """Small scratches and rubbed spots where bare tin shows through the print."""
    t = m.node_tree; n, l = t.nodes, t.links; b = n['Principled BSDF']
    co = n.new('ShaderNodeTexCoord'); mp = n.new('ShaderNodeMapping'); mp.inputs['Location'].default_value = (seed, seed * 1.7, 0); l.new(co.outputs['Object'], mp.inputs['Vector'])
    a = n.new('ShaderNodeTexNoise'); a.inputs['Scale'].default_value = scale; a.inputs['Detail'].default_value = 9; a.inputs['Roughness'].default_value = .72; l.new(mp.outputs[0], a.inputs['Vector'])
    r = n.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .69 - .07 * amount; r.color_ramp.elements[1].position = .72 - .07 * amount; l.new(a.outputs['Fac'], r.inputs[0])
    mix = n.new('ShaderNodeMix'); mix.data_type = 'RGBA'; l.new(r.outputs[0], mix.inputs['Factor'])
    base = b.inputs['Base Color']
    if base.links: l.new(base.links[0].from_socket, mix.inputs[6])
    else: mix.inputs[6].default_value = base.default_value
    mix.inputs[7].default_value = (.55, .53, .50, 1); l.new(mix.outputs[2], base)
    me = n.new('ShaderNodeMath'); me.operation = 'MAXIMUM'; me.inputs[1].default_value = b.inputs['Metallic'].default_value; l.new(r.outputs[0], me.inputs[0]); l.new(me.outputs[0], b.inputs['Metallic'])
    # smudges: the lacquer is never equally smooth
    s = n.new('ShaderNodeTexNoise'); s.inputs['Scale'].default_value = 2.3; s.inputs['Detail'].default_value = 6; l.new(mp.outputs[0], s.inputs['Vector'])
    q = n.new('ShaderNodeMapRange'); q.inputs['To Min'].default_value = .05; q.inputs['To Max'].default_value = .30; l.new(s.outputs['Fac'], q.inputs['Value']); l.new(q.outputs[0], b.inputs['Coat Roughness'])
    bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .045; bp.inputs['Distance'].default_value = .05; l.new(s.outputs['Fac'], bp.inputs['Height']); l.new(bp.outputs[0], b.inputs['Normal']); l.new(bp.outputs[0], b.inputs['Coat Normal'])
    return m


def litho(name, image, metal=.35, rough=.38, worn=.5, seed=0.):
    """Ink and lacquer on tin, with the picture taken from the UV map."""
    m = bpy.data.materials.get(name)
    if m: return m
    m = principled(name, metal=metal, rough=rough, coat=1., coat_rough=.12); t = m.node_tree
    i = t.nodes.new('ShaderNodeTexImage'); i.image = image if not isinstance(image, str) else bpy.data.images.load(image, check_existing=True); i.interpolation = 'Cubic'
    t.links.new(i.outputs[0], t.nodes['Principled BSDF'].inputs['Base Color'])
    return wear(m, worn, seed=seed)


def paint(name, color, metal=.35, rough=.35, worn=.4, seed=0.):
    m = bpy.data.materials.get(name)
    return m or wear(principled(name, color=color, metal=metal, rough=rough, coat=1., coat_rough=.12), worn, seed=seed)


def bare(name='bare tin', color=(.80, .79, .77), rough=.28): return principled(name, color=color, metal=1., rough=rough)
def brass(): return principled('brass', color=(.86, .66, .32), metal=1., rough=.25)
def rubber(): return principled('rubber', color=(.055, .052, .05), metal=0., rough=.62)


# ------------------------------------------------------------------ geometry
def obj(name, verts, faces, mat=None, uv=None, smooth=True, parent=None, sharp=40):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], faces); me.update()
    if uv is not None:
        lay = me.uv_layers.new(name='print')
        for lp in me.loops: lay.data[lp.index].uv = uv[lp.vertex_index]
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    if mat: me.materials.append(mat)
    if smooth:
        me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
        me.set_sharp_from_angle(angle=math.radians(sharp))
    if parent: o.parent = parent
    return o


def bevel(o, w=.02, n=2):
    b = o.modifiers.new('bevel', 'BEVEL'); b.width = w; b.segments = n; b.limit_method = 'ANGLE'; b.angle_limit = math.radians(38); b.harden_normals = False
    return o


def box(name, size, at=(0, 0, 0), mat=None, parent=None, r=.02, rot=(0, 0, 0)):
    x, y, z = (s / 2 for s in size)
    v = [(i, j, k) for i in (-x, x) for j in (-y, y) for k in (-z, z)]
    o = obj(name, v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], mat, parent=parent)
    o.location = at; o.rotation_euler = rot
    return bevel(o, r) if r else o


def lathe(name, prof, mat=None, at=(0, 0, 0), axis='Z', n=40, parent=None, sharp=35):
    """Turn a profile of (radius, height) points round an axis."""
    v = [(r * math.cos(TAU * i / n), r * math.sin(TAU * i / n), z) for r, z in prof for i in range(n)]
    f = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(prof) - 1) for i in range(n)]
    if axis == 'Y': v = [(x, z, -y) for x, y, z in v]
    if axis == 'X': v = [(z, x, y) for x, y, z in v]
    o = obj(name, v, f, mat, parent=parent, sharp=sharp); o.location = at
    return o


def tube(name, pts, r, mat=None, parent=None, n=10, closed=False):
    """A wire bent along points."""
    c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = max(1, n // 4); s = c.splines.new('BEZIER'); s.bezier_points.add(len(pts) - 1); s.use_cyclic_u = closed
    for p, q in zip(s.bezier_points, pts): p.co = q; p.handle_left_type = p.handle_right_type = 'AUTO'
    o = bpy.data.objects.new(name, c); bpy.context.collection.objects.link(o)
    if mat: c.materials.append(mat)
    if parent: o.parent = parent
    return o


def curve(pts):
    """A smooth monotone curve through (x, y) points, as a function of an array."""
    p = np.array(pts, float); x, y = p[:, 0], p[:, 1]
    d = np.diff(y) / np.diff(x); m = np.concatenate([[d[0]], np.where(d[:-1] * d[1:] > 0, 2 * d[:-1] * d[1:] / (d[:-1] + d[1:] + 1e-12), 0), [d[-1]]])
    def f(q):
        q = np.clip(np.asarray(q, float), x[0], x[-1]); i = np.clip(np.searchsorted(x, q, 'right') - 1, 0, len(x) - 2); h = x[i + 1] - x[i]; t = (q - x[i]) / h
        return (2 * t ** 3 - 3 * t ** 2 + 1) * y[i] + (t ** 3 - 2 * t ** 2 + t) * h * m[i] + (-2 * t ** 3 + 3 * t ** 2) * y[i + 1] + (t ** 3 - t ** 2) * h * m[i + 1]
    return f


def shell(name, x0, x1, top, base, half, mat, parent=None, nx=90, nv=36, square=4.5, tuck=.0, atlas=None):
    """A stamped shell. top(x), base(x): heights; half(x): half width. `square` is how boxy a cross-section is.

    UV: the sheet is an atlas of the side view (lower half) and the top view (upper half); a face takes the one it faces.
    """
    xs = x0 + (x1 - x0) * (.5 - .5 * np.cos(np.linspace(0, math.pi, nx)))
    th = np.linspace(0, math.pi, nv); V = []
    for x in xs:
        t, b, h = float(top(x)), float(base(x)), float(half(x)); c, s = np.cos(th), np.sin(th)
        yy = h * np.sign(c) * np.abs(c) ** (2 / square); zz = b + (t - b) * np.abs(s) ** (2 / square)
        yy = yy * (1 - tuck * ((zz - b) / max(t - b, 1e-6)) ** 1.6)
        V += [(x, y, z) for y, z in zip(yy, zz)]
    F = [(i * nv + j, i * nv + j + 1, (i + 1) * nv + j + 1, (i + 1) * nv + j) for i in range(nx - 1) for j in range(nv - 1)]
    o = obj(name, V, F, mat, parent=parent, sharp=60); me = o.data
    lay = me.uv_layers.new(name='print'); X0, X1, Z1, Y1 = atlas or (x0, x1, max(float(top(x)) for x in xs), max(float(half(x)) for x in xs))
    for p in me.polygons:
        n = p.normal; up = abs(n.y) < .46
        for li in p.loop_indices:
            v = me.vertices[me.loops[li].vertex_index].co; u = (v.x - X0) / (X1 - X0)
            lay.data[li].uv = (u, .5 + .5 * (v.y / Y1 * .5 + .5)) if up else (u, .5 * v.z / Z1)
    return o


# ------------------------------------------------------------------ parts every car shares
def key(parent, at, rot=(0, 0, 0), size=1.):
    """The wind-up key. The object returned is the one that turns, about its own X axis."""
    e = bpy.data.objects.new('key', None); bpy.context.collection.objects.link(e); e.parent = parent; e.location = at; e.rotation_euler = rot; e.scale = (size,) * 3
    k = bpy.data.objects.new('key turn', None); bpy.context.collection.objects.link(k); k.parent = e
    lathe('key stem', [(0, 0), (.035, 0), (.035, .34), (0, .34)], brass(), axis='X', n=16, parent=k)
    for s in (1, -1): tube('key wing', [(.30, 0, 0), (.36, .13 * s, .035), (.44, .20 * s, 0), (.36, .13 * s, -.035)], .024, brass(), k, closed=True); box('key plate', (.035, .20, .10), (.38, .105 * s, 0), brass(), k, r=.015)
    return k


def wheel(parent, at, r, w, mat, style='disc', hub=None, spokes=12, tyre=None):
    """A wheel that turns about its own Y axis."""
    e = bpy.data.objects.new('wheel', None); bpy.context.collection.objects.link(e); e.parent = parent; e.location = at
    t = r * (.10 if style == 'wire' else .20 if style == 'spoke' else .30)
    lathe('tyre', [(r - t, -w / 2), (r - t * .3, -w / 2), (r, -w * .28), (r, w * .28), (r - t * .3, w / 2), (r - t, w / 2), (r - t, -w / 2)], tyre or rubber(), axis='Y', parent=e, n=48)
    if style in ('spoke', 'wire'):
        k = .022 if style == 'spoke' else .008
        for i in range(spokes): a = TAU * i / spokes; o = tube('spoke', [(0, 0, 0), ((r - t) * math.cos(a), 0, (r - t) * math.sin(a))], k * r / .4, mat, e)
        lathe('rim', [(r - t * 1.35, -w * .3), (r - t * .95, -w * .3), (r - t * .95, w * .3), (r - t * 1.35, w * .3), (r - t * 1.35, -w * .3)], mat, axis='Y', parent=e)
        for s in (1, -1): lathe('hub', [(0, s * w * .7), (r * .12, s * w * .6), (r * .15, 0)], hub or brass(), axis='Y', parent=e, n=20)
    else:
        for s in (1, -1):
            q = r - t
            lathe('disc', [(0, s * w * .52), (q * .22, s * w * .50), (q * .30, s * w * .34), (q * .62, s * w * .30), (q * .86, s * w * .46), (q * 1.01, s * w * .46)], mat, axis='Y', parent=e, n=48)
            lathe('cap', [(0, s * w * .72), (q * .16, s * w * .68), (q * .30, s * w * .50)], hub or bare(), axis='Y', parent=e, n=28)
    return e


def lamp(parent, at, r, glow=0., rim=None, name='lamp'):
    """A headlamp that looks along X."""
    m = principled(f'lens {glow}', color=(1, .95, .82), emit=(1, .86, .55), glow=glow, rough=.12, coat=1.)
    lathe('lamp rim', [(0, -r * .9), (r * .62, -r * .55), (r * 1.06, 0), (r * 1.10, r * .12), (r * .95, r * .16)], rim or bare(), at, 'X', 28, parent)
    return lathe(name, [(r * .95, r * .10), (r * .7, r * .30), (0, r * .42)], m, at, 'X', 28, parent)
