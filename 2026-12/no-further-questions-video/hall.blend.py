"""Runs inside Blender: builds the hallway and renders the pictures that hall.py asks for.   blender -b --factory-startup -P hall.blend.py -- jobs.json"""
import bpy, bmesh, json, math, random, sys, time
from pathlib import Path
import numpy as np
from mathutils import Matrix, Vector, noise
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); from sun import sun, FACING
D = bpy.data; bpy.ops.wm.read_factory_settings(use_empty=True); SC = bpy.context.scene; COL = SC.collection
YD, HL, HR = 3.05, -.92, .66                                     # the door stands at y = 3.05; the walls of the hall are at these x

# ------------------------------------------------ paint
class M:
    """A small helper for shader nodes."""
    def __init__(s, name): s.m = D.materials.new(name); s.m.use_nodes = True; s.t = s.m.node_tree; s.t.nodes.clear(); s.out = s.t.nodes.new('ShaderNodeOutputMaterial')
    def n(s, kind, **k):
        x = s.t.nodes.new('ShaderNode' + kind)
        for a, v in k.items():
            if a.startswith('_'): setattr(x, a[1:], v)
        for a, v in k.items():
            if not a.startswith('_'):
                i = x.inputs[int(a[1:])] if a[0] == 'i' and a[1:].isdigit() else x.inputs[a.replace('__', ' ')]
                if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, i)
                else: i.default_value = v
        return x
    def math(s, op, a, b=0.): return s.n('Math', _operation=op, i0=a, i1=b).outputs[0]
    def mix(s, f, a, b): x = s.n('Mix', _data_type='RGBA', i0=f); [s.t.links.new(v, x.inputs[i]) if isinstance(v, bpy.types.NodeSocket) else setattr(x.inputs[i], 'default_value', v) for i, v in ((6, a), (7, b))]; return x.outputs[2]
    def ramp(s, f, *P):
        x = s.n('ValToRGB', Fac=f); e = x.color_ramp.elements
        while len(e) < len(P): e.new(.5)
        for q, (p, c) in zip(e, P): q.position = p; q.color = (*c, 1) if isinstance(c, tuple) else (c, c, c, 1)
        return x.outputs[0]
    def done(s, sh): s.t.links.new(sh.outputs[0], s.out.inputs[0]); return s.m
def rgb(*c): return (*c, 1.)
def paint(name, c, rough=.5, noise_=.12, scale=7., bump=.02, dirt=0.):
    m = M(name); p = m.n('NewGeometry').outputs[0]; a = m.n('TexNoise', Vector=p, Scale=scale, Detail=6.).outputs[0]; b = m.n('TexNoise', Vector=p, Scale=scale * 14, Detail=3.).outputs[0]
    col = m.mix(m.ramp(a, (.3, 0.), (.7, 1.)), rgb(*(x * (1 - noise_) for x in c)), rgb(*(x * (1 + noise_) for x in c)))
    if dirt: z = m.n('SeparateXYZ', Vector=p).outputs[2]; col = m.mix(m.math('MULTIPLY', m.ramp(z, (.0, 1.), (.22, 0.)), m.math('MULTIPLY', a, dirt)), col, rgb(.05, .04, .03))
    return m.done(m.n('BsdfPrincipled', Base__Color=col, Roughness=m.math('ADD', rough - .08, m.math('MULTIPLY', a, .16)), Normal=m.n('Bump', Strength=.35, Distance=bump, Height=m.math('ADD', a, m.math('MULTIPLY', b, .25))).outputs[0]))
def glow(name, c, s): m = M(name); return m.done(m.n('Emission', Color=rgb(*c), Strength=s))

# ------------------------------------------------ shapes
def mesh(name, V, F, mat, smooth=False):
    me = D.meshes.new(name); me.from_pydata([tuple(v) for v in V], [], F); me.update(); o = D.objects.new(name, me); COL.objects.link(o); me.materials.append(mat)
    if smooth: me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    return o
def block(name, a, b, mat, r=.004):
    a, b = Vector(a), Vector(b); V = [(x, y, z) for x in (a.x, b.x) for y in (a.y, b.y) for z in (a.z, b.z)]; o = mesh(name, V, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], mat)
    if r: q = o.modifiers.new('b', 'BEVEL'); q.width = r; q.segments = 3; q.limit_method = 'NONE'; o.data.polygons.foreach_set('use_smooth', [True] * 6); w = o.modifiers.new('w', 'WEIGHTED_NORMAL')
    return o
def sweep(name, rows, mat, close=True):
    """A skin over rings of points."""
    k = len(rows[0]); V = [p for r in rows for p in r]; F = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(len(rows) - 1) for j in range(k if close else k - 1)]; return mesh(name, V, F, mat, True)
def group(name, *obs): e = D.objects.new(name, None); COL.objects.link(e); [setattr(o, 'parent', e) for o in obs if o.parent is None]; return e

# ------------------------------------------------ the hall
def tiles():
    m = M('tiles'); g = m.n('NewGeometry').outputs[0]; v = m.n('Mapping', Vector=g, Rotation=(0, 0, math.pi / 4), Scale=(1 / .152,) * 3).outputs[0]; s = m.n('SeparateXYZ', Vector=v); x, y = s.outputs[0], s.outputs[1]
    fx, fy = m.math('FLOOR', x), m.math('FLOOR', y); odd = m.math('FLOORED_MODULO', m.math('ADD', fx, fy), 2.); cell = m.n('CombineXYZ', X=fx, Y=fy).outputs[0]; rnd = m.n('TexWhiteNoise', _noise_dimensions='3D', Vector=cell).outputs[0]
    e = m.math('MINIMUM', m.math('MINIMUM', m.math('FRACT', x), m.math('SUBTRACT', 1., m.math('FRACT', x))), m.math('MINIMUM', m.math('FRACT', y), m.math('SUBTRACT', 1., m.math('FRACT', y)))); gr = m.ramp(e, (.008, 1.), (.020, 0.))
    n1 = m.n('TexNoise', Vector=g, Scale=5., Detail=8.).outputs[0]; n2 = m.n('TexNoise', Vector=g, Scale=60., Detail=4.).outputs[0]
    pale = m.mix(rnd, rgb(.50, .47, .41), rgb(.60, .57, .50)); dark = m.mix(rnd, rgb(.030, .034, .038), rgb(.052, .055, .058)); c = m.mix(odd, dark, pale); c = m.mix(m.ramp(n1, (.45, 0.), (.75, .45)), c, rgb(.16, .13, .10)); c = m.mix(gr, c, rgb(.10, .09, .08))
    r = m.math('ADD', m.math('ADD', .16, m.math('MULTIPLY', n1, .30)), m.math('ADD', m.math('MULTIPLY', n2, .08), m.math('MULTIPLY', gr, .4))); tilt = m.math('MULTIPLY', rnd, .0)
    h = m.math('ADD', m.math('MULTIPLY', gr, -1.), m.math('ADD', m.math('MULTIPLY', n1, .25), m.math('MULTIPLY', n2, .02))); return m.done(m.n('BsdfPrincipled', Base__Color=c, Roughness=r, Normal=m.n('Bump', Strength=.5, Distance=.0018, Height=h).outputs[0]))
WALL, DADO, WOOD, SKIRT = paint('wall', (.60, .57, .51), .75, .05, 3., .004), paint('dado', (.115, .165, .155), .42, .10, 5., .003, .5), paint('door', (.055, .115, .125), .33, .12, 6., .002, .4), paint('skirt', (.56, .54, .49), .4, .06, 6., .002, .9)
BRASS = M('brass'); BRASS = BRASS.done(BRASS.n('BsdfPrincipled', Base__Color=rgb(.62, .42, .17), Metallic=1., Roughness=.28))
mesh('floor', [(-3, -3, 0), (3, -3, 0), (3, YD + .02, 0), (-3, YD + .02, 0)], [(0, 1, 2, 3)], tiles())
for side, x in (('l', HL), ('r', HR)):
    s = 1 if side == 'l' else -1; block('wall' + side, (x - .1 * s, -2.2, 0), (x, YD + .1, 2.7), WALL, 0); block('dado' + side, (x, -2.2, 0), (x + .006 * s, YD, .93), DADO, 0); block('rail' + side, (x, -2.2, .93), (x + .028 * s, YD, .985), SKIRT, .009); block('skirt' + side, (x, -2.2, 0), (x + .020 * s, YD, .165), SKIRT, .007); block('bead' + side, (x, -2.2, .165), (x + .012 * s, YD, .185), SKIRT, .005)
block('ceiling', (-1.2, -2.2, 2.62), (1.0, YD + .1, 2.7), WALL, 0); block('back', (-1.2, -2.3, 0), (1.0, -2.2, 2.7), WALL, 0)
DL, DR, DH = -.70, .16, 2.03                                     # the opening for the door
block('wa', (HL, YD, 0), (DL - .075, YD + .12, 2.7), WALL, 0); block('wb', (DR + .075, YD, 0), (HR, YD + .12, 2.7), WALL, 0); block('wc', (DL - .075, YD, DH + .075), (DR + .075, YD + .12, 2.7), WALL, 0)
for a, b in (((HL, YD - .006, 0), (DL - .07, YD, .93)), ((DR + .07, YD - .006, 0), (HR, YD, .93))): block('d', a, b, DADO, 0)
for a, b in (((HL, YD - .028, .93), (DL - .07, YD, .985)), ((DR + .07, YD - .028, .93), (HR, YD, .985)), ((HL, YD - .02, 0), (DL - .07, YD, .165)), ((DR + .07, YD - .02, 0), (HR, YD, .165))): block('d', a, b, SKIRT, .006)
for a, b in (((DL - .08, YD - .025, 0), (DL, YD + .13, DH + .08)), ((DR, YD - .025, 0), (DR + .08, YD + .13, DH + .08)), ((DL - .08, YD - .025, DH), (DR + .08, YD + .13, DH + .08))): block('frame', a, b, SKIRT, .008)
block('sill', (DL - .02, YD + .0, -.02), (DR + .02, YD + .16, .022), paint('sill', (.20, .13, .08), .5), .006)
# the door: wood, two panes of ribbed glass, a brass letterbox; it turns on its left edge, inwards
def pane(name, x0, x1, z0, z1):
    m = M(name); lp = m.n('LightPath'); g = m.n('BsdfGlass', Color=rgb(.93, .97, .95), Roughness=.045, IOR=1.46); x = m.n('SeparateXYZ', Vector=m.n('TexCoord').outputs[3]).outputs[0]; rib = m.ramp(m.math('ADD', .5, m.math('MULTIPLY', m.math('SINE', m.math('MULTIPLY', x, 2 * math.pi / .0125)), .5)), (0., .40), (1., 1.)); tr = m.n('BsdfTransparent', Color=rib)
    m.done(m.n('MixShader', Fac=lp.outputs[1], i1=g.outputs[0], i2=tr.outputs[0])); n = int((x1 - x0) / .0125 * 10); V, F = [], []
    for i in range(n + 1): u = x0 + (x1 - x0) * i / n; d = .0024 * math.cos(2 * math.pi * u / .0125); V += [(u, -.002 - d, z0), (u, -.002 - d, z1), (u, .003, z0), (u, .003, z1)]
    for i in range(n): a = i * 4; F += [(a, a + 4, a + 5, a + 1), (a + 2, a + 3, a + 7, a + 6)]
    return mesh(name, V, F, m.m, True)
w = DR - DL; st, T = .115, .022
leaf = [block('stile', (0, -T, .006), (st, T, DH - .004), WOOD, .003), block('stile', (w - st, -T, .006), (w, T, DH - .004), WOOD, .003)] + [block('rail', (st, -T, a), (w - st, T, b), WOOD, .003) for a, b in ((.006, .26), (.74, .90), (DH - .13, DH - .004))] + [pane('low', st, w - st, .26, .74), pane('high', st, w - st, .90, DH - .13)]
for z0, z1 in ((.26, .74), (.90, DH - .13)):
    for a, b in (((st, -T - .006, z0), (st + .014, T, z1)), ((w - st - .014, -T - .006, z0), (w - st, T, z1)), ((st, -T - .006, z0), (w - st, T, z0 + .014)), ((st, -T - .006, z1 - .014), (w - st, T, z1))): leaf.append(block('bead', a, b, WOOD, .005))
flap = block('flap', (w / 2 - .128, -T - .010, .795), (w / 2 + .128, -T - .004, .845), BRASS, .003); leaf += [flap, block('plate', (w / 2 - .150, -T - .005, .775), (w / 2 + .150, -T, .865), BRASS, .003), block('latch', (w - .092, -T - .030, 1.02), (w - .012, -T, 1.12), BRASS, .008)]
DOOR = group('door', *leaf); DOOR.location = (DL, YD + .045, 0)

# ------------------------------------------------ things
def gltf(path):
    before = set(D.objects); bpy.ops.import_scene.gltf(filepath=str(HERE / 'build/models' / path)); new = [o for o in D.objects if o not in before]; bpy.context.view_layer.update(); return new
def flat(obs, name):
    """The meshes of an imported model as one object, in metres, standing on the ground round the middle."""
    dg = bpy.context.evaluated_depsgraph_get(); bm = bmesh.new(); mats = []
    for o in obs:
        if o.type != 'MESH': continue
        me = D.meshes.new_from_object(o.evaluated_get(dg)); me.transform(o.matrix_world); off = len(mats); mats += list(me.materials); [setattr(p, 'material_index', p.material_index + off) for p in me.polygons]; bm.from_mesh(me)
    me = D.meshes.new(name); bm.to_mesh(me); [me.materials.append(m) for m in mats]; [D.objects.remove(o) for o in obs]; o = D.objects.new(name, me); COL.objects.link(o); return o
def centre(o):
    c = np.zeros(len(o.data.vertices) * 3, 'f4'); o.data.vertices.foreach_get('co', c); c = c.reshape(-1, 3); a, b = c.min(0), c.max(0); o.data.transform(Matrix.Translation((-(a[0] + b[0]) / 2, -(a[1] + b[1]) / 2, -a[2]))); return b - a
SHOE = flat(gltf('shoe.glb'), 'shoeR'); size = centre(SHOE); print('shoe', size); k = .30 / max(size[:2]); SHOE.data.transform(Matrix.Scale(k, 4)); LONG = 'x' if size[0] > size[1] else 'y'
if LONG == 'x': SHOE.data.transform(Matrix.Rotation(math.pi / 2, 4, 'Z'))
left = SHOE.data.copy(); left.transform(Matrix.Scale(-1, 4, (1, 0, 0))); left.flip_normals(); LEFT = D.objects.new('shoeL', left); COL.objects.link(LEFT)
def shoe_paint(o):
    """The model's own cloth and rubber; mud can be put on from below, as high as asked."""
    for m in o.data.materials:
        t = m.node_tree; b = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED'); L = b.inputs['Base Color'].links; src = L[0].from_socket if L else None
        N = t.nodes.new; tc = N('ShaderNodeTexCoord'); sp = N('ShaderNodeSeparateXYZ'); t.links.new(tc.outputs['Object'], sp.inputs[0]); nz = N('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 38; nz.inputs['Detail'].default_value = 8; t.links.new(tc.outputs['Object'], nz.inputs[0])
        lv = N('ShaderNodeValue'); lv.name = 'mud'; lv.outputs[0].default_value = 0; a = N('ShaderNodeMath'); a.operation = 'MULTIPLY_ADD'; t.links.new(nz.outputs[0], a.inputs[0]); a.inputs[1].default_value = .11; t.links.new(lv.outputs[0], a.inputs[2]); d = N('ShaderNodeMath'); d.operation = 'SUBTRACT'; t.links.new(a.outputs[0], d.inputs[0]); t.links.new(sp.outputs[2], d.inputs[1])
        r = N('ShaderNodeMapRange'); r.inputs[1].default_value = .050; r.inputs[2].default_value = .062; t.links.new(d.outputs[0], r.inputs[0]); hs = N('ShaderNodeHueSaturation'); hs.name = 'hue'; hs.inputs['Hue'].default_value = .932; hs.inputs['Saturation'].default_value = 1.12; hs.inputs['Value'].default_value = 1.35; mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; t.links.new(r.outputs[0], mx.inputs[0])
        if src: t.links.new(src, hs.inputs['Color'])
        else: hs.inputs['Color'].default_value = b.inputs['Base Color'].default_value
        t.links.new(hs.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (.105, .070, .042, 1); t.links.new(mx.outputs[2], b.inputs['Base Color'])
shoe_paint(SHOE)
def cloth(name, c, scale=900.):
    m = M(name); u = m.n('TexCoord').outputs[3]; a = m.n('TexNoise', Vector=u, Scale=9., Detail=5.).outputs[0]; f = m.n('TexNoise', Vector=u, Scale=scale, Detail=2.).outputs[0]
    return m.done(m.n('BsdfPrincipled', Base__Color=m.mix(m.math('MULTIPLY', f, a), rgb(*(x * .6 for x in c)), rgb(*(x * 1.7 for x in c))), Roughness=.9, Sheen__Weight=.35, Sheen__Roughness=.4, Normal=m.n('Bump', Strength=.5, Distance=.0012, Height=f).outputs[0]))
def coat(mat, dark_):
    """A wool coat on its hook, seen from below: the back part, the front edge that falls open, and a sleeve with its cuff."""
    def panel(name, y0, y1, z0, z1, out, seed, mt, amp=.020, waves=3.2, curl=0.):
        V, F, n, k = [], [], 90, 70
        for i in range(k):
            v = i / (k - 1)
            for j in range(n):
                u = j / (n - 1); g = v ** .8; y = y0 + (y1 - y0) * u; q = math.sin(math.pi * u) ** .5; x = HR - .012 - (out * (.55 + .45 * g) * q + amp * g * math.sin(2 * math.pi * waves * u + seed + .7 * v) * q + curl * u ** 6 * g); V.append((x, (y - 2.22) * (.62 + .38 * min(1, v * 2.5) ** .5) + 2.22, z1 + (z0 - z1) * v - .012 * math.sin(math.pi * u) * v + .004 * math.sin(9 * u + seed)))
        for i in range(k - 1):
            for j in range(n - 1): a = i * n + j; F.append((a, a + 1, a + n + 1, a + n))
        o = mesh(name, V, F, mt, True); w_ = o.modifiers.new('s', 'SOLIDIFY'); w_.thickness = .007; w_.offset = 0; e = o.modifiers.new('b', 'BEVEL'); e.width = .0025; e.segments = 3; return o
    rows = []
    for i in range(70):
        v = i / 69; z = 1.52 - .70 * v; cx = HR - .150 - .018 * math.sin(2.6 * v); cy = 2.13 - .035 * v; rows.append([(cx + (.046 + .006 * math.sin(3 * a + 9 * v)) * math.cos(a) * (1 + .05 * math.sin(26 * v) * (1 - v)), cy + (.060 + .005 * math.sin(2 * a + 7 * v)) * math.sin(a), z + .010 * math.cos(a)) for a in np.linspace(0, 2 * math.pi, 72, False)])
    c1 = [(x + (HR - .168 - x) * .30, y + (2.095 - y) * .30, .824) for x, y, z in rows[-1]]; rows += [c1, [(x + (HR - .168 - x) * .1, y, z + .05) for x, y, z in c1]]
    buttons = [ball_(HR - .100, 2.035, z) for z in (.93, 1.08)]
    return group('coat', panel('back', 1.98, 2.46, .60, 1.62, .075, .4, mat), panel('front', 2.00, 2.30, .615, 1.62, .098, 2.1, mat, .012, 1.6, .02), panel('lining', 2.06, 2.42, .63, 1.6, .055, 1.1, dark_, .008), sweep('sleeve', rows, mat), *buttons)
def ball_(x, y, z): bpy.ops.mesh.primitive_uv_sphere_add(radius=.011, location=(x, y, z), segments=20, ring_count=10); o = bpy.context.object; o.scale = (.35, 1, 1); o.data.materials.append(paint('horn' + str(z), (.05, .03, .02), .3)); return o
COAT = coat(cloth('wool', (.100, .090, .085)), cloth('lining', (.03, .03, .035), 300.))
def umbrella(wet):
    """Rolled up, standing on its tip in the corner."""
    m = M('nylon'); nylon = m.done(m.n('BsdfPrincipled', Base__Color=rgb(.020, .026, .045), Roughness=.16 if wet else .5, Specular__IOR__Level=.6)); rows = []
    for i in range(70):
        v = i / 69; z = .09 + .56 * v; r = (.017 + .031 * math.sin(math.pi * min(v * 1.25, 1) ** .8) ** 1.) * (1 if v < .85 else 1 - (v - .85) * 2.6); rows.append([(r * (1 + .30 * abs(math.sin(4 * a + 5 * v))) * math.cos(a), r * (1 + .30 * abs(math.sin(4 * a + 5 * v))) * math.sin(a), z) for a in np.linspace(0, 2 * math.pi, 128, False)])
    rod = lambda n, P, r, mt: sweep(n, [[(p[0] + r * math.cos(a), p[1] + r * math.sin(a) * (1 if k < 9 else 1), p[2] + 0) for a in np.linspace(0, 2 * math.pi, 16, False)] for k, p in enumerate(P)], mt)
    wood = paint('handle', (.26, .12, .05), .3, .2, 30.); hook = [(0, 0, .64 + .02 * i) for i in range(9)]; V = []; path = [Vector(p) for p in hook] + [Vector((.034 - .034 * math.cos(a), 0, .80 + .036 * math.sin(a))) for a in np.linspace(0, math.pi * 1.08, 18)]
    for i, p in enumerate(path): t = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized(); s = Vector((0, 1, 0)); q = t.cross(s); V.append([tuple(p + .0115 * (q * math.cos(a) + s * math.sin(a))) for a in np.linspace(0, 2 * math.pi, 20, False)])
    o = group('umbrella', sweep('canopy', rows, nylon), rod('tip', [(0, 0, 0), (0, 0, .1)], .006, BRASS), sweep('hook', V, wood)); return o
UMB, UMBW = umbrella(False), umbrella(True)
for o, y, ax in ((UMB, 2.86, .13), (UMBW, 2.72, .17)): o.location = (.44, y, 0); o.rotation_euler = (-ax * .8, ax, .6)
def puddle(name, x, y, r, seed):
    m = M(name); mt = m.done(m.n('BsdfPrincipled', Base__Color=rgb(.9, .92, .92), Roughness=.02, Transmission__Weight=1., IOR=1.33)); n = 160; ring = lambda s, z: [(x + s * r * (1 + .55 * noise.noise(Vector((math.cos(a) * 1.3 + seed, math.sin(a) * 1.3, seed)))) * math.cos(a) * 1.3, y + s * r * (1 + .55 * noise.noise(Vector((math.cos(a) * 1.3 + seed, math.sin(a) * 1.3, seed)))) * math.sin(a), z) for a in np.linspace(0, 2 * math.pi, n, False)]; return sweep(name, [ring(1, .0002), ring(.985, .0014), ring(.94, .0020), ring(.6, .0022), ring(.02, .0022)], mt)
PUD = group('puddle', puddle('p1', .42, 2.62, .11, 1.), puddle('p2', .20, 2.45, .035, 4.), puddle('p3', .05, 2.30, .022, 7.), puddle('p4', .27, 2.12, .018, 9.), puddle('p5', .16, 1.98, .012, 12.))
def mat_():
    m = M('coir'); g = m.n('NewGeometry').outputs[0]; f = m.n('TexNoise', Vector=g, Scale=420., Detail=3.).outputs[0]; a = m.n('TexNoise', Vector=g, Scale=14., Detail=4.).outputs[0]; mt = m.done(m.n('BsdfPrincipled', Base__Color=m.mix(m.math('MULTIPLY', a, f), rgb(.075, .046, .024), rgb(.42, .28, .15)), Roughness=.95, Normal=m.n('Bump', Strength=1., Distance=.006, Height=f).outputs[0]))
    base = block('mat', (DL + .06, YD - .66, 0), (DR - .04, YD - .10, .016), mt, .005); R = random.Random(2); V, F = [], []
    for i in range(52000):
        x, y = R.uniform(DL + .06, DR - .04), R.uniform(YD - .66, YD - .10); a, l, tl = R.uniform(0, 6.3), R.uniform(.008, .015), R.uniform(0, .006); q = len(V); c, s = math.cos(a) * .0007, math.sin(a) * .0007; tx, ty = R.uniform(-1, 1) * tl, R.uniform(-1, 1) * tl; V += [(x - c, y - s, .014), (x + c, y + s, .014), (x + tx, y + ty, .014 + l)]; F.append((q, q + 1, q + 2))
    return group('matg', base, mesh('hairs', V, F, mt))
mat_()
PAPER = paint('paper', (.70, .68, .62), .7, .03, 30., .0006)
def letter(name, x, y, a, tilt=0.):
    o = block(name, (-.110, -.055, 0), (.110, .055, .0016), PAPER, .0004); fl = mesh('fl', [(-.108, .053, .0019), (.108, .053, .0019), (0, -.008, .0022)], [(0, 2, 1)], paint('paper2', (.60, .58, .52), .7, .03, 30., .0006)); fl.parent = o; o.location = (x, y, .030); o.rotation_euler = (tilt, 0, a); return o
L1, L2 = letter('letter1', -.20, 2.62, .35), letter('letter2', -.37, 2.50, -.5)
LEAF = None
# ------------------------------------------------ outside
road = paint('road', (.05, .05, .055), .55, .2, 3.); stone = paint('stone', (.22, .20, .18), .7, .2, 5.); dark = paint('brick', (.10, .075, .065), .9, .2, 2.); hedge = paint('hedge', (.02, .032, .016), .9, .5, 14., .08)
def bush(x0, x1):
    R = random.Random(int(x0 * 7)); V, F = [], []
    for i in range(26000):
        x = R.uniform(x0, x1); a = R.uniform(0, math.pi); r = 1 - .25 * R.random() ** 2; q = .17 * (1 + .5 * noise.noise(Vector((x * 2.2, a, 1.)))); y, z = 6.2 + q * r * math.cos(a) * 1.3, (.55 + .62 * (1 + .16 * noise.noise(Vector((x * 1.7, 3., 2.))))) * (math.sin(a) ** .5) * r; k = len(V); c = Vector((x, y, z)); u = Vector((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, 1))).normalized() * .026; v = u.orthogonal().normalized() * .012; V += [c - u, c + v, c + u, c - v]; F.append((k, k + 1, k + 2, k + 3))
    return mesh('bush', V, F, hedge)
def tree(x, y, h, seed):
    """A bare winter tree: each branch parts into two or three thinner ones."""
    R = random.Random(seed + 3); V, F = [], []
    def limb(p, d, l, r, n):
        q = p + d * l; s = d.orthogonal().normalized(); t = d.cross(s); k = len(V); e = r * .72; V.extend([p + (s * math.cos(a) + t * math.sin(a)) * r for a in (0, 1.57, 3.14, 4.71)] + [q + (s * math.cos(a) + t * math.sin(a)) * e for a in (0, 1.57, 3.14, 4.71)]); F.extend([(k + i, k + (i + 1) % 4, k + 4 + (i + 1) % 4, k + 4 + i) for i in range(4)])
        if n:
            for j in range(3 if n > 3 else 2): w_ = (d + Vector((R.gauss(0, 1), R.gauss(0, 1), R.gauss(.25, .6))) * .42).normalized(); limb(q, w_, l * R.uniform(.68, .88), e * R.uniform(.6, .85), n - 1)
    limb(Vector((x, y, 0)), Vector((.02, 0, 1)), h * .26, h * .022, 8); return mesh('tree', V, F, dark)
OUT = [mesh('ground', [(-30, YD + .16, -.03), (30, YD + .16, -.03), (30, 60, -.03), (-30, 60, -.03)], [(0, 1, 2, 3)], road), mesh('path', [(DL - .1, YD + .16, -.02), (DR + .1, YD + .16, -.02), (DR + .1, 6.4, -.02), (DL - .1, 6.4, -.02)], [(0, 1, 2, 3)], stone), block('gardenwall', (-9, 6.4, -.03), (DL - .25, 6.62, .85), stone, .02), block('gardenwall2', (DR + .25, 6.4, -.03), (9, 6.62, .85), stone, .02), *[bush(x0, x1) for x0, x1 in ((-9, DL - .32), (DR + .32, 9))]] + [tree(x, y, h, i) for i, (x, y, h) in enumerate(((-2.6, 17., 6.2), (1.9, 21., 7.5), (-6.5, 24., 8.), (6.8, 19., 6.8), (-.9, 34., 8.)))]
HOUSES = []; R = random.Random(4); x = -19.
while x < 19: hw = R.uniform(4.4, 5.4); hh = R.uniform(5.2, 5.8); y = 19.; HOUSES += [block('house', (x, y, 0), (x + hw, y + 7, hh), dark, 0), mesh('roof', [(x, y, hh), (x + hw, y, hh), (x + hw, y + 3.5, hh + 1.9), (x, y + 3.5, hh + 1.9)], [(0, 1, 2, 3)], dark), block('chimney', (x + hw - .5, y + 2.6, hh), (x + hw + .3, y + 3.4, hh + 2.9), dark, 0)]; x += hw
POST = block('post', (-1.92, 9.95, 0), (-1.82, 10.05, 3.9), dark, 0)

# ------------------------------------------------ the lights, one at a time
def ball(name, p, r, c, s): bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=p, segments=24, ring_count=12); o = bpy.context.object; o.name = name; o.data.materials.append(glow(name, c, s)); return o
LAMP = [ball('lamp', (-1.87, 10., 4.05), .20, (1, 1, 1), 5200.)]
def area(name, p, to, sx, sy, e): l = D.lights.new(name, 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y, l.energy = sx, sy, e; o = D.objects.new(name, l); COL.objects.link(o); o.location = p; o.rotation_euler = (Vector(to) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); return o
KIT = [area('kitchen', (HL + .12, -.75, 1.12), (.45, 1.75, .1), .62, 1.9, 11.)]; KIT[0].data.spread = math.radians(110)
CARS = [[ball(f'car{i}{j}', (x + j * 1.3, 10.6, .72), .13, (1, 1, 1), 2600.) for j in (0, 1)] for i, x in enumerate((-9.5, -6., -3.4, -1.4, .6, 2.6, 5.2, 8.7))]
SUN = D.objects.new('sun', D.lights.new('sun', 'SUN')); COL.objects.link(SUN); SUN.data.energy = 3.2; SUN.data.angle = math.radians(.9)
WORLD = D.worlds.new('w'); SC.world = WORLD; WORLD.use_nodes = True; wt = WORLD.node_tree; bg = wt.nodes['Background'] if 'Background' in wt.nodes else wt.nodes.new('ShaderNodeBackground')
SKY = dict(sky=((0., .55), (.5, 1.)), glow=((0., 1.), (.16, .42), (.45, .04)))
def sky(kind):
    """'sky' is the even light from above, 'glow' the band along the horizon where the Sun will come up."""
    for n in list(wt.nodes): wt.nodes.remove(n)
    N = wt.nodes.new; o = N('ShaderNodeOutputWorld'); b = N('ShaderNodeBackground'); wt.links.new(b.outputs[0], o.inputs[0]); b.inputs[1].default_value = 0. if kind is None else 1.
    if kind is None: b.inputs[0].default_value = (0, 0, 0, 1); return
    g = N('ShaderNodeTexCoord'); s = N('ShaderNodeSeparateXYZ'); wt.links.new(g.outputs['Generated'], s.inputs[0]); r = N('ShaderNodeValToRGB'); wt.links.new(s.outputs[2], r.inputs[0]); e = r.color_ramp.elements
    P = SKY[kind]; [e.new(.5) for _ in range(len(P) - 2)]
    for q, (p, v) in zip(e, P): q.position = p; q.color = (v, v, v, 1)
    wt.links.new(r.outputs[0], b.inputs[0])
def show(o, on): 
    for x in [o] + list(o.children_recursive): x.hide_render = not on
def light(kind, day=66, weights=None):
    [show(o, kind == 'lamp') for o in LAMP]; show(POST, kind != 'day' and kind != 'sun'); [show(o, kind == 'kitchen') for o in KIT]; [show(o, kind == f'car{i}') for i, c in enumerate(CARS) for o in c]; sky(kind if kind in ('sky', 'glow') else None); show(SUN, kind == 'sun'); [show(o, kind != 'sun') for o in HOUSES]
    if kind in ('sun', 'day'):
        h, az = sun(day); a, z = math.radians(az - FACING), math.radians(h); d = Vector((math.sin(a) * math.cos(z), math.cos(a) * math.cos(z), math.sin(z))); SUN.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); show(SUN, True)
    if kind == 'day':                                              # everything at once, with the strengths that look.py uses, for the pictures in which the camera moves
        for n in list(wt.nodes): wt.nodes.remove(n)
        N = wt.nodes.new; o = N('ShaderNodeOutputWorld'); g = N('ShaderNodeTexCoord'); s = N('ShaderNodeSeparateXYZ'); wt.links.new(g.outputs['Generated'], s.inputs[0]); sums = []
        for kd, P in SKY.items():
            r = N('ShaderNodeValToRGB'); wt.links.new(s.outputs[2], r.inputs[0]); e = r.color_ramp.elements; [e.new(.5) for _ in range(len(P) - 2)]
            for q, (p, v) in zip(e, P): q.position = p; q.color = (v, v, v, 1)
            c_ = np.array(weights[kd]); m_ = float(c_.max()); x = N('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; wt.links.new(r.outputs[0], x.inputs[6]); x.inputs[7].default_value = (*(c_ / m_).tolist(), 1); b = N('ShaderNodeBackground'); wt.links.new(x.outputs[2], b.inputs[0]); b.inputs[1].default_value = m_; sums.append(b)
        ad = N('ShaderNodeAddShader'); [wt.links.new(q.outputs[0], ad.inputs[i]) for i, q in enumerate(sums)]; wt.links.new(ad.outputs[0], o.inputs[0]); c_ = np.array(weights['sun']); SUN.data.color = tuple((c_ / c_.max()).tolist()); SUN.data.energy = 3.2 * float(c_.max()); [show(o, False) for o in HOUSES]
    else: SUN.data.color = (1, 1, 1); SUN.data.energy = 3.2

# ------------------------------------------------ the camera and the renderer
CAM = D.objects.new('cam', D.cameras.new('cam')); COL.objects.link(CAM); SC.camera = CAM; C = CAM.data; C.sensor_width = 36.; C.clip_start = .02; C.dof.use_dof = True
def camera(p=(.10, -.06, .275), to=None, lens=33., shift=(.0, .030), focus=1.5, f=7., yaw=0.):
    CAM.location = p; to = to or (p[0] + math.sin(math.radians(yaw)), p[1] + math.cos(math.radians(yaw)), p[2]); CAM.rotation_euler = (Vector(to) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); C.lens = lens; C.shift_x, C.shift_y = shift; C.dof.focus_distance = focus; C.dof.aperture_fstop = f
SC.render.engine = 'CYCLES'; SC.view_settings.view_transform = 'Raw' if 'Raw' in [i.identifier for i in SC.view_settings.bl_rna.properties['view_transform'].enum_items] else 'Standard'
P_ = bpy.context.preferences.addons['cycles'].preferences; P_.compute_device_type = 'HIP'; P_.get_devices(); [setattr(d, 'use', d.type == 'HIP') for d in P_.devices]
c = SC.cycles; c.device = 'GPU'; c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_use_gpu = True; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; c.max_bounces = 7; c.diffuse_bounces = 4; c.glossy_bounces = 3; c.transmission_bounces = 6; c.transparent_max_bounces = 12; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 6.; c.blur_glossy = .5
SC.render.use_persistent_data = True; SC.render.image_settings.file_format = 'OPEN_EXR'; SC.render.image_settings.color_depth = '16'; SC.render.image_settings.color_mode = 'RGB'
POSES = {0: ((.225, 1.47, -.62), (.395, 1.42, -.78)), 1: ((.20, 1.50, -.35), (.405, 1.40, -1.02)), 2: ((.24, 1.45, -.86), (.385, 1.46, -.60)), 3: ((.17, 1.44, -1.25), (.40, 1.45, -.42)), 4: ((.235, 1.465, -.70), (.385, 1.425, -.70)), 5: ((.21, 1.49, -.52), (.40, 1.40, -.66)), 'wide': ((-.06, 1.60, -.95), (.13, 1.50, -.55)), 'door': ((-.375, 2.08, .10), (-.165, 2.04, -.42))}   # the last two are for the covers
def state(shoes=0, mud=-1., coat=True, umb='dry', wet=False, letters=0, door=0., flap_=0., drop=None, **k):
    """What is in the hall. shoes is a number of POSES, or None when somebody is out."""
    for o, i in ((LEFT, 0), (SHOE, 1)):
        show(o, shoes is not None)
        if shoes is not None: x, y, a = POSES[shoes][i]; o.location = (x, y, 0.); o.rotation_euler = (0, 0, a + (0 if FRONT else math.pi))
    for m in SHOE.data.materials: m.node_tree.nodes['mud'].outputs[0].default_value = mud
    show(COAT, coat); show(UMB, umb == 'dry'); show(UMBW, umb == 'wet'); show(PUD, wet); show(L1, letters >= 1 or drop is not None); show(L2, letters >= 2); DOOR.rotation_euler = (0, 0, -math.radians(door)); flap.rotation_euler = (-math.radians(flap_), 0, 0); L1.location = (-.20, 2.62, .030); L1.rotation_euler = (0, 0, .35)
    if drop: L1.location = drop[:3]; L1.rotation_euler = drop[3:]
FRONT = True
if __name__ == '__main__':
    J = json.loads(Path(sys.argv[sys.argv.index('--') + 1]).read_text('utf8')); t0 = time.time()
    for i, j in enumerate(J):
        f = Path(j['out'])
        if f.exists() and not j.get('again'): continue
        SC.render.resolution_x, SC.render.resolution_y = j.get('size', (1920, 1080)); part = j.get('part'); SC.render.use_border = bool(part); SC.render.use_crop_to_border = False
        if part: SC.render.border_min_x, SC.render.border_min_y, SC.render.border_max_x, SC.render.border_max_y = part
        c.samples = j.get('spp', 64); state(**j.get('state', {})); light(j['light'], j.get('day', 66), j.get('weights')); camera(**j.get('cam', {})); tmp = f.with_suffix('.exr'); SC.render.filepath = str(tmp); bpy.ops.render.render(write_still=True)
        im = D.images.load(str(tmp)); a = np.empty(len(im.pixels), 'f4'); im.pixels.foreach_get(a); w_, h_ = im.size; a = a.reshape(h_, w_, -1)[::-1, :, :3]
        if part:                                                                      # only this part was drawn: put it into the finished picture, with a soft edge
            q = np.load(j['base']).astype('f4'); X, Y = np.meshgrid((np.arange(w_) + .5) / w_, 1 - (np.arange(h_) + .5) / h_); e = np.minimum(np.minimum(X - part[0], part[2] - X), (np.minimum(Y - part[1], part[3] - Y)) * h_ / w_); m_ = np.clip((e - .002) / .018, 0, 1)[..., None]; a = q * (1 - m_) + a * m_
        np.save(f, a.astype('f2')); D.images.remove(im); tmp.unlink(); print(f'PIC {i + 1}/{len(J)} {f.stem} {time.time() - t0:.0f} s', flush=True)
