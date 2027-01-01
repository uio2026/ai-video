"""Runs inside Blender: a marble shelf in front of a plastered wall, in the sun, and the thirteen eggs of the film.
blender -b --factory-startup -P studio.blend.py -- jobs.json      (studio.py writes the jobs)"""
import bpy, bmesh, json, math, os, sys
from pathlib import Path
import numpy as np
from mathutils import Matrix, Vector
HERE = Path(__file__).resolve().parent; D = bpy.data
bpy.ops.wm.read_factory_settings(use_empty=True); SC = bpy.context.scene; COL = SC.collection

# ------------------------------------------------ paint
def sock(v): return isinstance(v, bpy.types.NodeSocket)
class M:
    """A small helper for shader nodes."""
    def __init__(s, name): s.m = D.materials.new(name); s.m.use_nodes = True; s.t = s.m.node_tree; s.t.nodes.clear(); s.out = s.t.nodes.new('ShaderNodeOutputMaterial')
    def n(s, kind, **k):
        x = s.t.nodes.new('ShaderNode' + kind)
        for a, v in k.items():
            if a[0] == '_': setattr(x, a[1:], v)
        for a, v in k.items():
            if a[0] != '_':
                i = x.inputs[int(a[1:])] if a[0] == 'i' and a[1:].isdigit() else x.inputs[a.replace('__', ' ')]
                if sock(v): s.t.links.new(v, i)
                else: i.default_value = v
        return x
    def math(s, op, a, b=0.): return s.n('Math', _operation=op, i0=a, i1=b).outputs[0]
    def mix(s, f, a, b): x = s.n('Mix', _data_type='RGBA', i0=f); [s.t.links.new(v, x.inputs[i]) if sock(v) else setattr(x.inputs[i], 'default_value', v) for i, v in ((6, a), (7, b))]; return x.outputs[2]
    def ramp(s, f, *stops):
        c = s.n('ValToRGB', Fac=f); e = c.color_ramp.elements
        while len(e) < len(stops): e.new(.5)
        for q, (p, col) in zip(e, stops): q.position = p; q.color = col if len(col) == 4 else (*col, 1.)
        return c.outputs[0]
    def done(s, sh): s.t.links.new(sh.outputs[0], s.out.inputs[0]); return s.m
def rgb(*c): return (*c, 1.)
def lin(h): h = h.lstrip('#'); return tuple(((int(h[i:i + 2], 16) / 255 + .055) / 1.055) ** 2.4 for i in (0, 2, 4))
def shell(name, h, speck=0., rough=.42):
    """Eggshell: a little light goes through it, and it has pores."""
    m = M(name); g = m.n('TexCoord').outputs[3]; c = rgb(*lin(h)); dark = rgb(*(v * .38 for v in lin(h))); a = m.n('TexNoise', Vector=g, Scale=38., Detail=3.).outputs[0]
    col = m.mix(m.ramp(a, (.35, (0, 0, 0)), (.75, (1, 1, 1))), rgb(*(v * .93 for v in lin(h))), c)
    if speck: col = m.mix(m.ramp(m.n('TexNoise', Vector=g, Scale=150., Detail=2.).outputs[0], (.68 - speck * .1, (0, 0, 0)), (.72 - speck * .1, (1, 1, 1))), col, dark)
    b = m.n('Bump', Strength=.22, Distance=.0004, Height=m.n('TexNoise', Vector=g, Scale=420., Detail=3.).outputs[0]).outputs[0]
    return m.done(m.n('BsdfPrincipled', Base__Color=col, Roughness=rough, Subsurface__Weight=.18, Subsurface__Radius=(.010, .006, .004), Subsurface__Scale=1., Normal=b))
def marble(name='marble', base='#e9e6e0', vein='#8d8f94'):
    m = M(name); g = m.n('TexCoord').outputs[3]; w = m.n('TexNoise', Vector=g, Scale=5., Detail=6., Distortion=1.6).outputs[0]; v = m.ramp(m.math('ABSOLUTE', m.math('SUBTRACT', w, .5)), (.0, (1, 1, 1)), (.035, (.16, .16, .16)), (.16, (0, 0, 0))); col = m.mix(m.math('MULTIPLY', v, .55), rgb(*lin(base)), rgb(*lin(vein)))
    return m.done(m.n('BsdfPrincipled', Base__Color=col, Roughness=.26, Subsurface__Weight=.10, Subsurface__Radius=(.01, .01, .01), Subsurface__Scale=1.))
def metal(name, c, rough=.24): m = M(name); a = m.n('TexNoise', Vector=m.n('TexCoord').outputs[3], Scale=90., Detail=5.); return m.done(m.n('BsdfPrincipled', Base__Color=rgb(*c), Metallic=1., Roughness=rough, Normal=m.n('Bump', Strength=.35, Distance=.0006, Height=a.outputs[0]).outputs[0]))
def plain(name, h, rough=.5, **k): m = M(name); return m.done(m.n('BsdfPrincipled', Base__Color=rgb(*lin(h)), Roughness=rough, **k))
def glass(name, h='#ffffff', ior=1.48): m = M(name); return m.done(m.n('BsdfPrincipled', Base__Color=rgb(*lin(h)), Roughness=0., Transmission__Weight=1., IOR=ior))

# ------------------------------------------------ shapes
LONG, WIDE = .0295, .0220                                         # half the length and half the width of a hen's egg, in metres
def prof(u):
    """The outline of an egg: u from 0 at the blunt end (below) to pi at the pointed end; (radius, height)."""
    z = -math.cos(u); return WIDE * math.sin(u) * (1 - .135 * z - .035 * z * z), LONG * z
def mesh(name, V, F, mat, smooth=False):
    me = D.meshes.new(name); me.from_pydata([tuple(v) for v in V], [], F); me.update(); o = D.objects.new(name, me); COL.objects.link(o); mat and me.materials.append(mat)
    if smooth: me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    return o
def normals(o, sharp=None):
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-7); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); sharp and o.data.set_sharp_from_angle(angle=math.radians(sharp)); return o
def block(name, a, b, mat, r=.002):
    a, b = Vector(a), Vector(b); V = [(x, y, z) for x in (a.x, b.x) for y in (a.y, b.y) for z in (a.z, b.z)]; o = mesh(name, V, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], mat)
    if r: q = o.modifiers.new('b', 'BEVEL'); q.width = r; q.segments = 3; q.limit_method = 'NONE'; o.data.polygons.foreach_set('use_smooth', [True] * 6); o.modifiers.new('w', 'WEIGHTED_NORMAL')
    return o
def turned(name, P, mat, n=96, sharp=35):
    """Something turned on a lathe round the upright axis: P are (radius, height)."""
    k = len(P); V = [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z) for i in range(n) for r, z in P]; F = [(i * k + j, ((i + 1) % n) * k + j, ((i + 1) % n) * k + j + 1, i * k + j + 1) for i in range(n) for j in range(k - 1)]; return normals(mesh(name, V, F, mat, True), sharp)
def group(name, *obs): e = D.objects.new(name, None); COL.objects.link(e); [setattr(o, 'parent', e) for o in obs if o.parent is None]; return e
def put(e, at=(0, 0, 0), turn=(0, 0, 0), s=1.): e.location = at; e.rotation_euler = tuple(math.radians(v) for v in turn); e.scale = (s,) * 3; return e
def jag(a, seed, big=.16):
    """A broken edge: how far it wanders at the angle a."""
    R = np.random.default_rng(seed); return sum(R.uniform(.4, 1.) / k * (abs(((a * k / math.pi / 2 + R.random()) % 1) * 2 - 1) - .5) for k in (3, 5, 8, 13, 21)) * big
def whole(mat, n=96, m=64): return turned('egg', [prof(math.pi * j / m) for j in range(m + 1)], mat, n, None)
def part(mat, u0, u1, seed=1, j0=.0, j1=.0, n=180, m=56, thick=.00042, inner=None):
    """A piece of shell between two heights, with broken edges and a thickness."""
    V, F = [], []
    for s in (0., thick):
        for i in range(n):
            a = 2 * math.pi * i / n; lo, hi = u0 + (jag(a, seed, j0) if j0 else 0), u1 + (jag(a, seed + 7, j1) if j1 else 0)
            for j in range(m + 1): r, z = prof(min(max(lo + (hi - lo) * j / m, 0.), math.pi)); k = 1 - s / WIDE; V.append((r * k * math.cos(a), r * k * math.sin(a), z * k))
    q, N = m + 1, n * (m + 1)
    for i in range(n):
        i2 = (i + 1) % n
        for j in range(m): a, b, c, d = i * q + j, i2 * q + j, i2 * q + j + 1, i * q + j + 1; F += [(a, b, c, d), (N + d, N + c, N + b, N + a)]
        F += [(i * q + m, i2 * q + m, N + i2 * q + m, N + i * q + m), (i2 * q, i * q, N + i * q, N + i2 * q)]
    o = mesh('shell', V, F, mat, True); o.data.materials.append(inner or INNER); [setattr(p, 'material_index', int(i % 2 and i < 0)) for i, p in enumerate(o.data.polygons)]; o.data.set_sharp_from_angle(angle=math.radians(50)); return o
def chips(mat, n, r0, r1, seed, size=.0035):
    """Crumbs of shell lying about."""
    R = np.random.default_rng(seed); O = []
    for i in range(n):
        a, r, s = R.uniform(0, 6.28), R.uniform(r0, r1), size * R.uniform(.35, 1.); k = R.integers(4, 7); P = [(s * R.uniform(.6, 1.) * math.cos(6.28 * j / k), s * R.uniform(.6, 1.) * math.sin(6.28 * j / k)) for j in range(k)]; c = -.16 / size * s
        V = [(x, y, c * (x * x + y * y) / s * 1. + t) for t in (.0009, .0005) for x, y in P]; o = mesh('chip', V, [tuple(range(k)), tuple(range(2 * k - 1, k - 1, -1))] + [(j, (j + 1) % k, k + (j + 1) % k, k + j) for j in range(k)], mat); o.location = (r * math.cos(a), r * math.sin(a), 0); o.rotation_euler = (R.uniform(-.2, .2), R.uniform(-.2, .2), R.uniform(0, 6)); O.append(o)
    return O

WHITE, CREAM, BROWN, INNER = shell('white', '#f3eee4'), shell('cream', '#ead9bf'), shell('brown', '#b9794f', .35), plain('inner', '#f6f2ea', .6); MARBLE = marble(); GOLD = metal('gold', (.95, .66, .24), .22); BRASS = metal('brass', (.78, .54, .25), .30)

# ------------------------------------------------ the thirteen
def text(s, size, mat, depth=.0004):
    c = D.curves.new('t', 'FONT'); c.body = s; c.size = size; c.extrude = depth; c.align_x = 'CENTER'; c.align_y = 'CENTER'; f = HERE / 'build/fonts/EBGaramond-Static.ttf'; c.font = D.fonts.load(str(f)) if f.exists() else c.font; o = D.objects.new('t', c); COL.objects.link(o); c.materials.append(mat); return o
def standing(u0=.52):
    """Brunelleschi's: one end knocked flat."""
    e = part(WHITE, u0, math.pi, 3, .22); z = -prof(u0)[1]; e.location.z = z - .0006; return group('e1', e, *chips(WHITE, 16, .006, .030, 5))
def written():
    """Horace's: as old as a stone, with two words cut into it."""
    m = M('stone'); g = m.n('TexCoord').outputs[3]; a = m.n('TexNoise', Vector=g, Scale=60., Detail=8., Roughness=.7).outputs[0]; st = m.done(m.n('BsdfPrincipled', Base__Color=m.ramp(a, (.3, lin('#b9a888')), (.7, lin('#e2d6bf'))), Roughness=.8, Normal=m.n('Bump', Strength=.6, Distance=.0009, Height=a).outputs[0])); e = whole(st); ink = plain('ink', '#4a2f22', .8); O = [e]
    for s, z in (('AB', .0062), ('OVO', -.0062)):
        n_ = len(s)
        for i, ch in enumerate(s):
            a = (i - (n_ - 1) / 2) * .50 - math.pi / 2; u = math.acos(-z / LONG); r = prof(u)[0]; slope = math.atan2(prof(u + .01)[0] - prof(u - .01)[0], prof(u + .01)[1] - prof(u - .01)[1]); t = text(ch, .0125, ink, .00035); t.matrix_world = Matrix.Translation((r * math.cos(a), r * math.sin(a), z)) @ Matrix.Rotation(a + math.pi / 2, 4, 'Z') @ Matrix.Rotation(math.pi / 2 + slope, 4, 'X'); O.append(t)
    return group('e2', *O)
def yolk(r=.0150, mat=None):
    m = M('yolk'); y = m.done(m.n('BsdfPrincipled', Base__Color=rgb(*lin('#f59a12')), Roughness=.10, Subsurface__Weight=.55, Subsurface__Radius=(.02, .008, .001), Subsurface__Scale=.6, Coat__Weight=.6)); return turned('yolk', [(r * math.sin(math.pi * j / 40), -r * math.cos(math.pi * j / 40) * (.80 if j > 20 else .7)) for j in range(41)], mat or y, 96, None)
def half():
    """The painters': half a shell with the yolk in it."""
    a = part(CREAM, 0., 1.62, 11, 0., .12); w = turned('gel', [(.0001, -.0035)] + [(.0206 * j / 20, -.0035) for j in range(1, 21)], plain('gel', '#f4e7c4', .05, Transmission__Weight=.6, IOR=1.36), 96, None); y = yolk(.0148); y.location.z = .0005; e = group('h1', a, w, y); return e
def chain(top=.5):
    """Piero's: on a chain."""
    e = whole(WHITE); O = [e, turned('cap', [(0, LONG + .0022), (.003, LONG + .002), (.0062, LONG - .0005), (.0070, LONG - .0022)], GOLD, 48)]; z = LONG + .0045
    for i in range(int((top - z) / .0062)):
        bpy.ops.mesh.primitive_torus_add(major_radius=.0030, minor_radius=.00062, major_segments=28, minor_segments=10); q = bpy.context.object; q.data.materials.append(GOLD); q.data.polygons.foreach_set('use_smooth', [True] * len(q.data.polygons)); q.scale = (1.35, .8, 1.); q.rotation_euler = (math.pi / 2, math.pi / 2 if False else 0, (math.pi / 2) * (i % 2)); q.rotation_euler = Matrix.Rotation(math.pi / 2 * (i % 2), 3, 'Z').to_4x4().to_euler(); q.matrix_world = Matrix.Translation((0, 0, z + i * .0062)) @ Matrix.Rotation(math.pi / 2 * (i % 2), 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'X') @ Matrix.Diagonal((.85, 1.35, 1., 1.)); O.append(q)
    return group('e4', *O)
def oil():
    """Van Eyck's: no egg, a small bottle of oil."""
    G = glass('bottle', '#f4fbf6'); P = [(0, .0008), (.0150, .0008), (.0172, .0030), (.0180, .010), (.0176, .024), (.0140, .034), (.0066, .041), (.0060, .050), (.0082, .0525), (.0080, .0540), (.0050, .0540), (.0048, .050), (.0054, .0408), (.0128, .0328), (.0162, .0235), (.0166, .010), (.0156, .0038), (0, .0030)]
    O = [turned('glass', P, G, 128, 50), turned('oil', [(0, .0032), (.0154, .0040), (.01645, .010), (.0160, .0234), (.0128, .0322), (.0108, .0345), (0, .0345)], glass('linseed', '#f0a52a', 1.47), 128, 50), turned('cork', [(0, .0475), (.0046, .0475), (.0052, .0555), (.0048, .0585), (0, .0588)], plain('cork', '#a87c50', .9), 48)]; e = group('e5', *O); return e
def gilded():
    """The binders': gold on half of it."""
    m = M('leaf'); g = m.n('TexCoord').outputs[3]; x = m.n('SeparateXYZ', Vector=g).outputs; edge = m.math('ADD', m.math('MULTIPLY', x[2], 30.), m.math('MULTIPLY', m.math('SUBTRACT', m.n('TexNoise', Vector=g, Scale=90., Detail=7.).outputs[0], .5), 1.3)); f = m.ramp(m.math('ADD', edge, .55), (.48, (0, 0, 0)), (.52, (1, 1, 1))); wr = m.n('TexNoise', Vector=g, Scale=130., Detail=7., Distortion=1.).outputs[0]
    return group('e6', whole(m.done(m.n('BsdfPrincipled', Base__Color=m.mix(f, rgb(*lin('#f0ebe0')), rgb(.96, .66, .22)), Metallic=f, Roughness=m.math('SUBTRACT', .42, m.math('MULTIPLY', f, .20)), Normal=m.n('Bump', Strength=.45, Distance=.0005, Height=wr).outputs[0]))))
def hatched():
    """Leda's: two that have been left."""
    a = part(WHITE, 0., 1.55, 21, 0., .34); a.rotation_euler = (math.radians(8), math.radians(-14), 0); a.location = (-.021, 0, .0268); b = part(WHITE, 0., 1.50, 31, 0., .30); b.rotation_euler = (math.radians(102), 0, math.radians(58)); b.location = (.030, .004, .0212); c = part(WHITE, 1.75, math.pi, 41, .30, 0.); c.rotation_euler = (math.radians(190), math.radians(16), 0); c.location = (.014, -.040, .0250); return group('e7', a, b, c, *chips(WHITE, 12, .03, .062, 8))
def dark():
    """The one that nobody makes a joke about."""
    m = M('dark'); g = m.n('TexCoord').outputs[3]; return group('e8', whole(m.done(m.n('BsdfPrincipled', Base__Color=rgb(.012, .011, .011), Roughness=.30, Normal=m.n('Bump', Strength=.25, Distance=.0004, Height=m.n('TexNoise', Vector=g, Scale=300., Detail=3.).outputs[0]).outputs[0]))))
def dome():
    """Saint Peter's: tiles, ribs and a lantern."""
    m = M('tiles'); g = m.n('TexCoord').outputs[3]; x = m.n('SeparateXYZ', Vector=g).outputs; z = m.math('FRACT', m.math('MULTIPLY', x[2], 620.)); c = m.mix(m.n('TexNoise', Vector=g, Scale=260., Detail=2.).outputs[0], rgb(*lin('#8f3b20')), rgb(*lin('#d9774a'))); e = whole(m.done(m.n('BsdfPrincipled', Base__Color=c, Roughness=.75, Normal=m.n('Bump', Strength=.7, Distance=.0005, Height=z).outputs[0])), 128, 96); O = [e]; st = marble('rib', '#efe9dc', '#cfc8ba')
    for i in range(8):
        a = 2 * math.pi * i / 8 + .2; V, F = [], []
        for j in range(41):
            u = math.pi * (.43 + .55 * j / 40); r, zz = prof(u); w = .0016 * (1 - .45 * j / 40)
            for s, d in ((-1, -.0003), (-1, .0011), (1, .0011), (1, -.0003)): q = r + d; V.append((q * math.cos(a) - s * w * math.sin(a), q * math.sin(a) + s * w * math.cos(a), zz + d * .5))
        for j in range(40): F += [(4 * j + k, 4 * j + (k + 1) % 4, 4 * j + 4 + (k + 1) % 4, 4 * j + 4 + k) for k in range(4)]
        O.append(normals(mesh('rib', V, F, st)))
    r, zz = prof(math.pi * .43); O.append(turned('drum', [(0, -LONG), (.0165, -LONG), (.0165, zz - .004), (r + .0005, zz - .003), (r + .0018, zz - .0018), (r + .0018, zz), (r, zz + .0008)], st, 128)); O.append(turned('lantern', [(.0052, LONG - .0012), (.0052, LONG + .0004), (.0032, LONG + .0008), (.0032, LONG + .0066), (.0042, LONG + .0070), (.0040, LONG + .0080), (.0004, LONG + .0126), (0, LONG + .0126)], st, 64)); bpy.ops.mesh.primitive_uv_sphere_add(radius=.0013, location=(0, 0, LONG + .0136)); b = bpy.context.object; b.data.materials.append(GOLD); O.append(b); return group('e9', *O)
def cracked(alone=False):
    """Erasmus's: something has looked out, and it isn't a hen."""
    a = part(CREAM, 0., 1.80, 51, 0., .46); b = part(CREAM, 1.95, math.pi, 61, .40, 0.); b.rotation_euler = (math.radians(158), math.radians(14), math.radians(20)); b.location = (.034, -.018, -LONG + .0252); O = [a, b]
    m = plain('feather', '#0d0f14', .38); V, F = [], []; n_ = 46
    for i in range(n_ + 1):
        u = i / n_; w = .0062 * math.sin(min(u * 1.15 + .02, 1.) * math.pi) ** .6 * (1 if u > .12 else .08); x, z = .004 + .020 * u * u, -.012 + .072 * u; V += [(x - w, .0015 * math.sin(u * 9), z + w * .9), (x, 0, z), (x + w, .0012, z + w * .6)]
    for i in range(n_): F += [(3 * i, 3 * i + 1, 3 * i + 4, 3 * i + 3), (3 * i + 1, 3 * i + 2, 3 * i + 5, 3 * i + 4)]
    O.append(mesh('feather', V, F, m, True)); ch = chips(CREAM, 9, .026, .05, 9); [setattr(c, 'location', c.location + Vector((0, 0, -LONG))) for c in ch]; [D.objects.remove(o, do_unlink=True) for o in ([b, *ch] if alone else [])]; return group('e10', *([O[0], O[2]] if alone else [*O, *ch]))
def opened():
    """Coiter's: a window in the shell, and a red point that beats."""
    n, m_ = 900, 460; V, F = [], []; R0 = .74
    def inside(a, u): r, z = prof(u); q = Vector((r * math.cos(a), r * math.sin(a), z)); d = Vector((0, -1., .62)).normalized(); c = q.normalized().dot(d); t = math.acos(max(min(c, 1), -1)); side = q - d * q.dot(d); b = math.atan2(side.z, side.x); return t < R0 * .80 + jag(b, 77, .16)
    for s in (0., .0005):
        for i in range(n):
            for j in range(m_ + 1): a = 2 * math.pi * i / n; r, z = prof(math.pi * j / m_); k = 1 - s / WIDE; V.append((r * k * math.cos(a), r * k * math.sin(a), z * k))
    q, N = m_ + 1, n * (m_ + 1)
    for i in range(n):
        for j in range(m_):
            if not inside(2 * math.pi * (i + .5) / n, math.pi * (j + .5) / m_): i2 = (i + 1) % n; a, b, c, d = i * q + j, i2 * q + j, i2 * q + j + 1, i * q + j + 1; F += [(a, b, c, d), (N + d, N + c, N + b, N + a)]
    e = mesh('shell', V, F, BROWN, True); y = yolk(.0178); y.location = (0, -.0005, -.002); y.rotation_euler = (math.radians(58), 0, 0); red = plain('blood', '#b00510', .12, Coat__Weight=1.); dr = Vector((0, -1., .62)).normalized(); c = Vector((0, -.0005, -.002)) + dr * .0146
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.0017, location=c); p = bpy.context.object; p.name = 'point'; p.data.materials.append(red); p.data.polygons.foreach_set('use_smooth', [True] * len(p.data.polygons)); O = [e, y, p]; X = Vector((1, 0, 0)); Y = dr.cross(X); R = np.random.default_rng(4)
    for i in range(9):
        cu = D.curves.new('v', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .00016; s_ = cu.splines.new('POLY'); s_.points.add(14); a = 6.28 * i / 9 + R.uniform(-.2, .2)
        for k, pt in enumerate(s_.points): a += R.uniform(-.14, .14); d = .0078 * k / 14; h = math.sqrt(max(.0150 ** 2 - d * d, 0)) - .0150; pt.co = (*(c + (X * math.cos(a) + Y * math.sin(a)) * d + dr * (h * .95 + .0004)), 1.)
        o = D.objects.new('v', cu); COL.objects.link(o); cu.materials.append(red); O.append(o)
    return group('e11', *O)
def heaven():
    """Kepler's: the sky, and a golden path that isn't a circle."""
    m = M('sky'); g = m.n('TexCoord').outputs[3]; s = m.ramp(m.n('TexNoise', Vector=g, Scale=330., Detail=0.).outputs[0], (.755, (0, 0, 0)), (.79, (1, 1, 1))); c = m.mix(m.n('TexNoise', Vector=g, Scale=40., Detail=6.).outputs[0], rgb(*lin('#0c2a6b')), rgb(*lin('#2b5fc4'))); e = whole(m.done(m.n('BsdfPrincipled', Base__Color=m.mix(s, c, rgb(.95, .72, .30)), Metallic=s, Roughness=.34, Coat__Weight=.3)))
    V, F = [], []; n = 200; t = math.radians(24); A, B = .0300, .0268
    for i in range(n):
        a = 2 * math.pi * i / n; p = Vector((A * math.cos(a) + .002, B * math.sin(a), 0)); d = Vector((-A * math.sin(a), B * math.cos(a), 0)).normalized(); o_ = Vector((d.y, -d.x, 0))
        for k in range(8): b = 6.2832 * k / 8; V.append(p + o_ * .00045 * math.cos(b) + Vector((0, 0, .00045 * math.sin(b))))
    for i in range(n): F += [(i * 8 + k, ((i + 1) % n) * 8 + k, ((i + 1) % n) * 8 + (k + 1) % 8, i * 8 + (k + 1) % 8) for k in range(8)]
    r = mesh('path', V, F, GOLD, True); bpy.ops.mesh.primitive_uv_sphere_add(radius=.0019, location=(A * math.cos(-1.1) + .002, B * math.sin(-1.1), 0)); p = bpy.context.object; p.data.materials.append(plain('mars', '#d8492a', .35)); p.data.polygons.foreach_set('use_smooth', [True] * len(p.data.polygons)); w = group('path', r, p); w.rotation_euler = (t, math.radians(-10), 0); return group('e12', e, w)
def last(): return group('e13', whole(BROWN))
def lying(e, x=0., y=0., turn=0., s=1.):
    """On its side, as an egg lies: the blunt end a little lower."""
    return put(e, (x, y, .0213 * s), (90 - 4, 0, turn), s)
MAKE = {1: standing, 2: written, 3: half, 4: chain, 5: oil, 6: gilded, 7: hatched, 8: dark, 9: dome, 10: cracked, 11: opened, 12: heaven, 13: last}

# ------------------------------------------------ the shelf, the wall and the sun
WALL = M('wall'); _c = WALL.n('RGB'); _c.name = 'colour'; _g = WALL.n('TexCoord').outputs[3]; _a = WALL.n('TexNoise', Vector=_g, Scale=3.2, Detail=8., Roughness=.62).outputs[0]; _f = WALL.n('TexNoise', Vector=_g, Scale=55., Detail=6.).outputs[0]; _h = WALL.n('HueSaturation', Value=WALL.math('ADD', .80, WALL.math('MULTIPLY', _a, .38)), Color=_c.outputs[0]).outputs[0]
WALL = WALL.done(WALL.n('BsdfPrincipled', Base__Color=_h, Roughness=.9, Normal=WALL.n('Bump', Strength=.45, Distance=.0015, Height=WALL.math('ADD', _f, WALL.math('MULTIPLY', _a, 2.))).outputs[0]))
SHELF = block('shelf', (-.8, -.105, -.060), (.8, .30, 0.), MARBLE, .003); BACK = block('wall', (-1.5, .16, -.9), (1.5, .2, 1.3), WALL, 0); FRONT = block('below', (-1.5, -.060, -.9), (1.5, .16, -.060), WALL, 0)
_s = D.lights.new('sun', 'SUN'); _s.angle = math.radians(.9); SUN = D.objects.new('sun', _s); COL.objects.link(SUN)
W_ = SC.world = D.worlds.new('w'); W_.use_nodes = True; BG = W_.node_tree.nodes.get('Background') or W_.node_tree.nodes.new('ShaderNodeBackground')
BOARD = None
def tray():
    """A wooden tray with twelve hollows."""
    m = M('oak'); g = m.n('TexCoord').outputs[3]; v = m.n('Mapping', Vector=g, Scale=(2.2, 26., 26.)).outputs[0]; a = m.n('TexNoise', Vector=v, Scale=9., Detail=8., Distortion=.6).outputs[0]; oak = m.done(m.n('BsdfPrincipled', Base__Color=m.ramp(a, (.30, lin('#5d3b22')), (.50, lin('#8f6238')), (.72, lin('#b58550'))), Roughness=.48, Normal=m.n('Bump', Strength=.3, Distance=.0005, Height=a).outputs[0])); b = block('tray', (-.190, -.066, 0), (.190, .066, .024), oak, .004)
    for i in range(12):
        x, y = spot(i + 1); bpy.ops.mesh.primitive_cylinder_add(vertices=72, radius=.0186, depth=.04, location=(x, y, .020 + .0085)); c = bpy.context.object; c.hide_render = True; c.data.materials.append(oak); q = b.modifiers.new('h', 'BOOLEAN'); q.object = c; q.operation = 'DIFFERENCE'; q.solver = 'EXACT'
    return b
def spot(i): return (-.155 + .062 * ((i - 1) % 6), .031 if i <= 6 else -.031)
SEAT = {1: .0095, 5: .0092, 7: .0095}
def boxed(n, extra=False):
    tray()
    for i in range(1, n + 1):
        x, y = spot(i); e = chain(.05) if i == 4 else cracked(True) if i == 10 else MAKE[i](); s = 1.
        if i == 7: put(e, (x, y, .0125), (0, 0, 20), .58)
        elif i in (1, 5): put(e, (x, y, .0090), (0, 0, 30 * i), .92)
        else: put(e, (x, y, .0090 + LONG - .0035), (0, 0, {2: 0, 11: 0}.get(i, 25 * i)), .95)
    if extra: lying(last(), .262, -.030, 120)

# ------------------------------------------------ one picture
def topple(t, turn):
    """An egg that leans by t from the upright and rolls on its shell without sliding."""
    U = [math.pi * k / 400 for k in range(401)]; P = [prof(u) for u in U]; c, s = math.cos(t), math.sin(t); H = [(-r * s + z * c if False else z * c - r * s, r, z, k) for k, (r, z) in enumerate(P)]; h, r, z, k = min(H); arc = sum(math.dist(P[i], P[i + 1]) for i in range(k)); x = arc - (r * c + z * s); return x, -h
def camera(c, size):
    cd = D.cameras.new('c'); o = D.objects.new('c', cd); COL.objects.link(o); SC.camera = o; cd.lens = c.get('lens', 85); cd.sensor_width = 36; cd.clip_start = .01; cd.shift_x = c.get('shx', 0.); cd.shift_y = c.get('shy', 0.)
    to = Vector(c.get('to', (0, 0, .03))); a, e, d = math.radians(c.get('az', 0)), math.radians(c.get('el', 8)), c['d']; o.location = to + Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * d; o.rotation_euler = (to - o.location).to_track_quat('-Z', 'Y').to_euler(); cd.dof.use_dof = True; cd.dof.focus_distance = c.get('focus', d); cd.dof.aperture_fstop = c.get('f', 11.)
    SC.render.resolution_x, SC.render.resolution_y = size; bpy.context.view_layer.update(); p = o.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(), x=size[0], y=size[1]); m = p @ o.matrix_world.inverted(); return [list(r) for r in m]
def device():
    SC.render.engine = 'CYCLES'; p = bpy.context.preferences.addons['cycles'].preferences
    for kind in ('OPTIX', 'CUDA', 'HIP', 'ONEAPI', 'METAL'):
        try: p.compute_device_type = kind
        except TypeError: continue
        p.get_devices(); use = [d for d in p.devices if d.type == kind]
        if use: [setattr(d, 'use', d.type == kind) for d in p.devices]; SC.cycles.device = 'GPU'; return print('on', kind, [d.name for d in use])
    SC.cycles.device = 'CPU'
KEEP = None
def clear():
    for o in list(D.objects):
        if o.name not in KEEP: D.objects.remove(o, do_unlink=True)
    for c in (D.meshes, D.curves, D.cameras): [c.remove(x) for x in list(c) if not x.users]
def shoot(j):
    clear(); WALL.node_tree.nodes['colour'].outputs[0].default_value = rgb(*lin(j['wall'])); az, el, power, warm = j['sun']; a, e = math.radians(az), math.radians(el); d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))); SUN.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); SUN.data.energy = power; SUN.data.color = (1., 1. - .16 * warm - .04, 1. - .42 * warm - .10); BG.inputs[0].default_value = (.62, .74, 1., 1.); BG.inputs[1].default_value = j.get('sky', .55)
    BACK.location.y = j.get('back', 0.)
    if 'egg' in j:
        i = j['egg']; e = MAKE[i](); up = i not in (1, 5, 7)
        if i == 4: put(e, (0, .02, .074), (0, 0, 20))
        elif i == 13: lying(e, 0, 0, j.get('turn', 62))
        elif i == 3: put(e, (0, 0, LONG - .0028), (10, -7, 0))
        else: put(e, (0, 0, LONG - .0004 if up else 0), (0, 0, j.get('turn', 0)))
        if i == 3: c = part(CREAM, 1.66, math.pi, 12, .12, 0.); put(c, (.062, .012, .0212), (76, 0, -40))
        if i == 11 and j.get('beat'): D.objects['point'].scale = (j['beat'],) * 3
    if 'tray' in j: boxed(j['tray'], j.get('extra', False))
    if 'lean' in j:
        t = j['lean']; x, h = topple(abs(t), 0); e = group('e', whole(WHITE)); q = math.radians(j.get('way', 0)); s = 1 if t >= 0 else -1; e.location = (s * x * math.cos(q), s * x * math.sin(q), h); e.rotation_euler = (Matrix.Rotation(q, 3, 'Z') @ Matrix.Rotation(t, 3, 'Y') @ Matrix.Rotation(-q + math.radians(25), 3, 'Z')).to_euler()
    if 'lie' in j: lying(group('e', whole(WHITE)), *j['lie'])
    size = j.get('size', (1920, 1080)); m = camera(j['cam'], size); R = SC.render; R.resolution_percentage = 100; c = SC.cycles; c.samples = j.get('spp', 96); c.use_adaptive_sampling = True; c.adaptive_threshold = .012; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.max_bounces = 10; c.transmission_bounces = 10; c.caustics_refractive = True; c.sample_clamp_indirect = 6.
    SC.view_settings.view_transform = 'Standard'; V = bpy.context.view_layer; V.use_pass_z = True; R.image_settings.media_type = 'MULTI_LAYER_IMAGE'; R.image_settings.file_format = 'OPEN_EXR_MULTILAYER'; R.image_settings.color_depth = '32'; R.filepath = j['out'] + '.exr'; R.use_persistent_data = False
    Path(j['out'] + '.json').write_text(json.dumps(m)); bpy.ops.render.render(write_still=True); print('PIC', 'ok', Path(j['out']).name, flush=True)
device(); KEEP = {o.name for o in D.objects}
for j in json.loads(Path(sys.argv[sys.argv.index('--') + 1]).read_text('utf8')): shoot(j)
