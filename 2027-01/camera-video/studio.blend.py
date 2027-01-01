"""Runs inside Blender: a photographer's studio with a pair of red rubber boots, and every camera that has to photograph them.
blender -b --factory-startup -P studio.blend.py -- jobs.json      (studio.py writes the jobs)"""
import bpy, bmesh, json, math, os, sys, time
from pathlib import Path
import numpy as np
from mathutils import Matrix, Vector
HERE = Path(__file__).resolve().parent; MOD = HERE / 'build/models'; D = bpy.data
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
    def done(s, sh): s.t.links.new(sh.outputs[0], s.out.inputs[0]); return s.m
def rgb(*c): return (*c, 1.)
def lin(h): h = h.lstrip('#'); return tuple(((int(h[i:i + 2], 16) / 255 + .055) / 1.055) ** 2.4 if int(h[i:i + 2], 16) > 10 else int(h[i:i + 2], 16) / 255 / 12.92 for i in (0, 2, 4))
def plain(name, c, rough=.5, metal=0., coat=0., bump=0., scale=200.):
    m = M(name); k = {}
    if bump: k['Normal'] = m.n('Bump', Strength=.4, Distance=bump, Height=m.n('TexNoise', Scale=scale, Detail=4.).outputs[0]).outputs[0]
    return m.done(m.n('BsdfPrincipled', Base__Color=rgb(*c), Roughness=rough, Metallic=metal, Coat__Weight=coat, Coat__Roughness=.12, **k))
def brushed(name, c, rough=.24): m = M(name); g = m.n('TexCoord').outputs[3]; a = m.n('TexNoise', Vector=g, Scale=60., Detail=6.).outputs[0]; b = m.n('TexNoise', Vector=g, Scale=7., Detail=5.).outputs[0]; return m.done(m.n('BsdfPrincipled', Base__Color=rgb(*c), Metallic=1., Roughness=m.math('ADD', rough - .07, m.math('ADD', m.math('MULTIPLY', a, .06), m.math('MULTIPLY', b, .10)))))
def tex(name, k, scale=3., tint=(1, 1, 1), rough=1., coat=.25, turn=0.):
    """A scanned surface, laid on from three sides so that no unwrapping is needed."""
    m = M(name); g = m.n('TexCoord').outputs[3]; v = m.n('Mapping', Vector=g, Scale=(scale,) * 3, Rotation=(0, 0, turn)).outputs[0]
    def im(w, raw): i = D.images.load(str(MOD / f'tex/{k}_{w}.jpg'), check_existing=True); i.colorspace_settings.name = 'Non-Color' if raw else 'sRGB'; n = m.n('TexImage', _image=i, _projection='BOX', _projection_blend=.15, Vector=v); return n.outputs[0]
    c = m.n('Mix', _data_type='RGBA', _blend_type='MULTIPLY', i0=1.); m.t.links.new(im('Diffuse', False), c.inputs[6]); c.inputs[7].default_value = rgb(*tint)
    return m.done(m.n('BsdfPrincipled', Base__Color=c.outputs[2], Roughness=m.math('MULTIPLY', im('Rough', True), rough), Coat__Weight=coat, Coat__Roughness=.15, Normal=m.n('NormalMap', Strength=.5, Color=im('nor_gl', True)).outputs[0]))
def glow(name, c, s): m = M(name); return m.done(m.n('Emission', Color=rgb(*c), Strength=s))
def glass(name, tint=(1, 1, 1), ior=1.5): m = M(name); return m.done(m.n('BsdfPrincipled', Base__Color=rgb(*tint), Roughness=.0, Transmission__Weight=1., IOR=ior))

# ------------------------------------------------ shapes
def mesh(name, V, F, mat, smooth=False):
    me = D.meshes.new(name); me.from_pydata([tuple(v) for v in V], [], F); me.update(); o = D.objects.new(name, me); COL.objects.link(o); me.materials.append(mat)
    if smooth: me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    return o
def block(name, a, b, mat, r=.002):
    a, b = Vector(a), Vector(b); V = [(x, y, z) for x in (a.x, b.x) for y in (a.y, b.y) for z in (a.z, b.z)]; o = mesh(name, V, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], mat)
    if r: q = o.modifiers.new('b', 'BEVEL'); q.width = r; q.segments = 3; q.limit_method = 'NONE'; o.data.polygons.foreach_set('use_smooth', [True] * 6); o.modifiers.new('w', 'WEIGHTED_NORMAL')
    return o
def turned(name, P, mat, n=96, axis='x', at=(0, 0, 0), sharp=35):
    """Something turned on a lathe: P are (along the axis, radius)."""
    V, F = [], []
    for i in range(n):
        c, s = math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)
        for a, r in P: p = (a, r * c, r * s); V.append(p if axis == 'x' else (p[1], p[0], p[2]) if axis == 'y' else (p[1], p[2], p[0]))
    k = len(P); F = [(i * k + j, ((i + 1) % n) * k + j, ((i + 1) % n) * k + j + 1, i * k + j + 1) for i in range(n) for j in range(k - 1)]; o = mesh(name, V, F, mat, True); o.location = at
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); o.data.set_sharp_from_angle(angle=math.radians(sharp)); return o
def group(name, *obs): e = D.objects.new(name, None); COL.objects.link(e); [setattr(o, 'parent', e) for o in obs if o.parent is None]; return e
def show(o, v): [setattr(x, 'hide_render', not v) for x in [o, *o.children_recursive]]
def load(k, names=None):
    with D.libraries.load(str(MOD / k / f'{k}.blend')) as (a, b): b.objects = [n for n in a.objects if names is None or n in names]; b.materials = list(a.materials)
    [COL.objects.link(o) for o in b.objects]; return b.objects

# ------------------------------------------------ the studio
PAPER = M('paper'); _p = PAPER.n('RGB'); _p.name = 'colour'; _n = PAPER.n('TexNoise', Scale=900., Detail=2.); PAPER = PAPER.done(PAPER.n('BsdfPrincipled', Base__Color=_p.outputs[0], Roughness=.92, Normal=PAPER.n('Bump', Strength=.10, Distance=.0006, Height=_n.outputs[0]).outputs[0]))
def sweep(back=1.5, r=.9, w=9.):
    P = [(-6., 0.), (back, 0.)] + [(back + r * math.sin(a), r - r * math.cos(a)) for a in np.linspace(0, math.pi / 2, 40)[1:]] + [(back + r, 7.)]; V = [(x, y, z) for y, z in P for x in (-w, w)]; return mesh('sweep', V, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(P) - 1)], PAPER, True)
SWEEP = sweep()
def area(name, at, to, size, power, c=(1, 1, 1), sy=None):
    l = D.lights.new(name, 'AREA'); l.energy = power; l.color = c; l.size = size
    if sy: l.shape = 'RECTANGLE'; l.size_y = sy
    o = D.objects.new(name, l); COL.objects.link(o); o.location = at; o.rotation_euler = (Vector(to) - Vector(at)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = False; return o
KEY = area('key', (-1.5, -1.9, 2.3), (.45, 0, .15), 1.5, 95., (1., .97, .93)); RIM = area('rim', (2.6, .9, 1.7), (.5, .1, .2), .5, 26., (.90, .95, 1.), 1.6)
W_ = SC.world = D.worlds.new('w'); W_.use_nodes = True; _t = W_.node_tree; _e = _t.nodes.new('ShaderNodeTexEnvironment'); _e.image = D.images.load(str(MOD / 'studio.hdr')); _b = _t.nodes['Background'] if 'Background' in _t.nodes else _t.nodes.new('ShaderNodeBackground'); _t.links.new(_e.outputs[0], _b.inputs[0]); _b.inputs[1].default_value = .30

# ------------------------------------------------ the boots
BOOTS = load('rubber_boots', ('rubber_boots_r_LOD0', 'rubber_boots_l_LOD0')); BM = D.materials['rubber_boots']
def red(m):
    """The scan is green. Turn its colour, and keep its shine, its seams and its scratches."""
    t = m.node_tree; p = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED'); i = next(n for n in t.nodes if n.type == 'TEX_IMAGE' and 'diff' in n.image.name); s = t.nodes.new('ShaderNodeSeparateColor'); s.mode = 'HSV'; t.links.new(i.outputs[0], s.inputs[0])
    ramp = t.nodes.new('ShaderNodeMapRange'); ramp.inputs[1].default_value = .25; ramp.inputs[2].default_value = .55; t.links.new(s.outputs[1], ramp.inputs[0]); lab = t.nodes.new('ShaderNodeMapRange'); lab.inputs[1].default_value = .34; lab.inputs[2].default_value = .46; t.links.new(s.outputs[2], lab.inputs[0]); big = t.nodes.new('ShaderNodeMath'); big.operation = 'MAXIMUM'; t.links.new(ramp.outputs[0], big.inputs[0]); t.links.new(lab.outputs[0], big.inputs[1]); c = t.nodes.new('ShaderNodeMath'); c.operation = 'MULTIPLY_ADD'; t.links.new(s.outputs[2], c.inputs[0]); c.inputs[1].default_value = .9; c.inputs[2].default_value = .48; c.use_clamp = True; h = t.nodes.new('ShaderNodeCombineColor'); h.mode = 'HSV'; h.inputs[0].default_value = .992; h.inputs[1].default_value = .955; t.links.new(c.outputs[0], h.inputs[2])
    x = t.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; t.links.new(big.outputs[0], x.inputs[0]); t.links.new(i.outputs[0], x.inputs[6]); t.links.new(h.outputs[0], x.inputs[7]); t.links.new(x.outputs[2], p.inputs['Base Color'])
red(BM)
[i.scale(2048, 2048) for i in D.images if 'boots' in i.name and i.size[0] > 2048 and 'diff' not in i.name]                  # the finest relief isn't needed, and memory is short
def unlabel():
    """Take the maker's name off the boots: its two places in the scan are filled with what is round them."""
    for i in [i for i in D.images if i.name.startswith('rubber_boots') and 'dirty' not in i.name and i.size[0]]:
        w, h = i.size; a = np.empty(w * h * 4, 'f4'); i.pixels.foreach_get(a); a = a.reshape(h, w, 4); k = w / 1024
        for x, y, u, v in ((446, 48, 57, 26), (647, 398, 57, 26)): x0, x1, y0, y1 = int((x - 5) * k), int((x + u + 5) * k), int(h - (y + v + 5) * k), int(h - (y - 5) * k); a[y0:y1, x0:x1] = a[y0:y1, x0 - 6:x0 - 2].mean((0, 1))
        i.pixels.foreach_set(a.ravel()); i.update(); i.pack()
unlabel()
for o in BOOTS: o.data.materials.clear(); o.data.materials.append(BM)
def boots(at=(0, 0), turn=0., gap=.13, step=.055, z=0.):
    for o, s in zip(BOOTS, (-1, 1)): c, q = math.cos(turn), math.sin(turn); x, y = s * gap / 2, s * step / 2; o.location = (at[0] + x * c - y * q, at[1] + x * q + y * c, z); o.rotation_euler = (0, 0, turn + s * -.05)

# ------------------------------------------------ the dark box
WOOD = tex('wood', 'rosewood_veneer1', 1.6, (1.35, 1.05, .85), .75); BLACK = plain('black', (.012, .012, .013), .85); BRASS = brushed('brass', (.86, .60, .27)); WHITE = plain('white', (.82, .82, .80), .8); SCREEN = plain('screen', (.045, .045, .047), .9)
X0, X1, Y0, Y1, Z0, Z1, TH = .75, 1.20, -.17, .23, .0, .42, .014; HOLE = (X0, .0, .195)
def plate(name, x, hole, mat, inner):
    """The front board with a round hole in it."""
    n = 96; V, F = [], []
    for xx in (x - TH, x):
        for i in range(n):
            a = 2 * math.pi * i / n; c, s = math.cos(a), math.sin(a); k = min((Y1 - HOLE[1]) / c if c > 1e-9 else (Y0 - HOLE[1]) / c if c < -1e-9 else 1e9, (Z1 - HOLE[2]) / s if s > 1e-9 else (Z0 - HOLE[2]) / s if s < -1e-9 else 1e9); V += [(xx, HOLE[1] + hole * c, HOLE[2] + hole * s), (xx, HOLE[1] + k * c, HOLE[2] + k * s)]
        V += [(xx, y, z) for y in (Y0, Y1) for z in (Z0, Z1)]
    m = 2 * n + 4; f1, f2 = [], []
    for i in range(n): j = (i + 1) % n; f1.append((2 * i, 2 * i + 1, 2 * j + 1, 2 * j)); f2.append((m + 2 * i, m + 2 * j, m + 2 * j + 1, m + 2 * i + 1)); F.append((2 * i, 2 * j, m + 2 * j, m + 2 * i))
    for s_, f in ((0, f1), (m, f2)):
        for q, (y, z) in enumerate([(y, z) for y in (Y0, Y1) for z in (Z0, Z1)]): a = math.atan2(z - HOLE[2], y - HOLE[1]) % (2 * math.pi); i = int(a / (2 * math.pi) * n); f.append((s_ + 2 * i + 1, s_ + 2 * n + q, s_ + 2 * ((i + 1) % n) + 1))
    o = mesh(name, V, f1 + f2 + F, mat); o.data.materials.append(inner)
    for i, p in enumerate(o.data.polygons): p.material_index = int(i >= len(f1))
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o
def box(hole):
    P = [plate('front', X0, hole, WOOD, BLACK)]
    for n, a, b in (('floor', (X0, Y0, Z0), (X1, Y1, Z0 + TH)), ('top', (X0 - TH, Y0, Z1 - TH), (X1 + TH, Y1, Z1)), ('back', (X0, Y1 - TH, Z0), (X1, Y1, Z1)), ('end', (X1, Y0, Z0), (X1 + TH, Y1, Z1))): P.append(block(n, a, b, WOOD))
    e = .0015; P += [block('in' + n, a, b, BLACK, 0) for n, a, b in (('f', (X0 + e, Y0 + .004, Z0 + TH), (X1 - e, Y1 - TH - e, Z0 + TH + .002)), ('t', (X0 + e, Y0 + .004, Z1 - TH - .002), (X1 - e, Y1 - TH - e, Z1 - TH)), ('b', (X0 + e, Y1 - TH - .002, Z0 + TH), (X1 - e, Y1 - TH, Z1 - TH)))]
    P.append(block('screen', (X1 - .004, Y0 + .012, Z0 + TH + .006), (X1 - .001, Y1 - TH - .006, Z1 - TH - .006), SCREEN, 0)); return group('box', *P)

# ------------------------------------------------ the parts of a camera
GLASS = glass('glass', (.97, .99, 1.)); STEEL = brushed('steel', (.56, .57, .58), .30); DARK = plain('dark', (.02, .02, .022), .35, .6); PLASTIC = plain('plastic', (.03, .03, .032), .4); GOLD = brushed('gold', (.95, .68, .25), .2)
def lens_glass(r, t, at=(0, 0, 0), k1=1., k2=1., n=24, mat=None, name='lens'):
    """Two curved faces: t is how thick it is in the middle, k1 and k2 how far each face bulges."""
    e = t * .12; f = lambda u, k: e + (t / 2 - e) * k * (1 - u * u); P = [(-f(i / n, k1), r * i / n) for i in range(n + 1)] + [(f(i / n, k2), r * i / n) for i in range(n, -1, -1)]; return turned(name, P, mat or GLASS, 96, at=at, sharp=60)
def barrel(hole=.036, long=.075, at=HOLE):
    """A brass tube for the front of the box, open at both ends, with turned rings."""
    r = hole; P = [(.0, r + .020), (-.006, r + .020), (-.008, r + .018), (-.009, r + .009), (-.030, r + .008), (-.031, r + .011), (-.036, r + .012), (-.041, r + .011), (-.042, r + .008), (-long + .012, r + .008), (-long + .010, r + .013), (-long + .002, r + .014), (-long, r + .012), (-long, r + .002), (-long + .003, r), (.012, r)]
    return turned('barrel', P, BRASS, 128, at=(at[0] - TH, at[1], at[2]), sharp=28)
def iris(theta, R=.034, n=9, at=(0, 0, 0), mat=None, ring=True):
    """Blades that turn round a pin each: theta 0 is wide open."""
    O = []; ri, ro = R, R * 1.42; rp = (ri + ro) / 2; A = np.linspace(0, math.radians(165), 40)
    for k in range(n):
        q = 2 * math.pi * k / n; V, F = [], []
        for x in (0., .00022):
            for a in A: V += [(x, ri * math.cos(a), ri * math.sin(a)), (x, ro * math.cos(a), ro * math.sin(a))]
        m = len(A); F += [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(m - 1)] + [(2 * m + 2 * i, 2 * m + 2 * i + 2, 2 * m + 2 * i + 3, 2 * m + 2 * i + 1) for i in range(m - 1)] + [(2 * i, 2 * i + 2, 2 * m + 2 * i + 2, 2 * m + 2 * i) for i in range(m - 1)] + [(2 * i + 1, 2 * m + 2 * i + 1, 2 * m + 2 * i + 3, 2 * i + 3) for i in range(m - 1)]
        o = mesh(f'blade{k}', V, F, mat or STEEL); tilt = .030; T = Matrix.Translation(Vector(at)) @ Matrix.Rotation(q, 4, 'X') @ Matrix.Translation((0, rp, 0)) @ Matrix.Rotation(tilt, 4, 'Z') @ Matrix.Rotation(theta, 4, 'X') @ Matrix.Translation((0, -rp, 0)); o.matrix_world = T; O.append(o)
    if ring: O.append(turned('irisring', [(-.003, R * 1.07), (-.006, R * 1.09), (-.009, ro * 1.0), (-.009, ro * 1.17), (.008, ro * 1.17), (.008, ro * .99)], DARK, 128, at=at, sharp=30))
    return O
def chip(size=(.030, .022), at=(0, 0, 0), flat=True):
    """An image sensor: ceramic, gold feet, and a window of silicon that shimmers."""
    w, h = size; x, y, z = at; O = [block('ceramic', (x - w * .72, y - h * .78, z), (x + w * .72, y + h * .78, z + .0035), plain('ceramic', (.055, .05, .06), .55), .0006), block('frame', (x - w * .54, y - h * .55, z + .0035), (x + w * .54, y + h * .55, z + .0040), GOLD, .0002)]
    m = M('silicon'); g = m.n('TexCoord').outputs[0]; f = m.n('LayerWeight', Blend=.35).outputs[1]; c = m.n('ValToRGB', Fac=m.math('ADD', f, m.math('MULTIPLY', m.n('SeparateXYZ', Vector=g).outputs[0], .25))); e = c.color_ramp.elements; e[0].color = (.10, .03, .20, 1); e[1].color = (.05, .32, .22, 1); q = e.new(.5); q.color = (.05, .10, .40, 1); O.append(block('silicon', (x - w * .5, y - h * .5, z + .0040), (x + w * .5, y + h * .5, z + .0044), m.done(m.n('BsdfPrincipled', Base__Color=c.outputs[0], Metallic=.85, Roughness=.16)), 0))
    for i in range(14):
        for s_ in (-1, 1): u = x - w * .6 + w * 1.2 * i / 13; O.append(block('foot', (u - .0006, y + s_ * h * .78 - .001, z + .0004), (u + .0006, y + s_ * h * .78 + .0032 * (s_ > 0) - .0032 * (s_ < 0) , z + .0012), GOLD, 0))
    return O
def film_roll(at=(0, 0, 0)):
    x, y, z = at; O = [turned('can', [(0, 0), (0, .0125), (.002, .0127), (.045, .0127), (.047, .0125), (.047, .006), (.055, .006), (.055, 0)], plain('can', (.62, .64, .67), .28, .9), 64, 'z', at, 30)]; V = []; L = .17; m = 60
    for i in range(m + 1): u = i / m; cx = x + .0125 + u * L; cz = .004 * math.sin(u * 3.1) ** 2; V += [(cx, y - .0127 + .011 * math.sin(u * 2.6) * u, z + .006), (cx, y - .0127 + .011 * math.sin(u * 2.6) * u, z + .041)]
    O.append(mesh('film', V, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(m)], plain('film', (.10, .045, .03), .22, 0., .6), True)); return O
def glass_plate(at, w=.13, h=.10, lean=1.25): o = block('plate', (-w / 2, -.0012, 0), (w / 2, .0012, h), plain('silverplate', (.80, .81, .82), .07, 1.), .0006); o.location = at; o.rotation_euler = (-(math.pi / 2 - lean), 0, 0); return [o]
def crystals(seed=3, n=170, developed=False):
    """Flat crystals of silver salt in gelatine, a thousandth of a millimetre across, drawn a hundred thousand times larger."""
    R = np.random.default_rng(seed); O = []; salt = M('salt'); salt = salt.done(salt.n('BsdfPrincipled', Base__Color=rgb(.93, .84, .56), Roughness=.10, Transmission__Weight=.72, IOR=1.9, Coat__Weight=.3)); hit = set(range(0, n, 3)); wire = plain('wire', (.035, .035, .038), .42, .85); speck = glow('speck', (.95, .97, 1.), 14.)
    for i in range(n):
        x, y, z = R.uniform(-.62, .62), R.uniform(-.55, .75), R.uniform(.02, .20); r = R.uniform(.035, .085); k = 6 if R.random() < .7 else 3; rot = R.normal(0, .5, 3) + np.array([0, 0, R.uniform(0, 6)])
        if developed and i in hit:
            V, E = [], []
            for w in range(16):                                                 # a knot of silver threads
                p = np.zeros(3); d = R.normal(0, 1, 3); d /= np.linalg.norm(d); c_ = D.curves.new('t', 'CURVE'); c_.dimensions = '3D'; c_.bevel_depth = r * .075; c_.bevel_resolution = 2; q = c_.splines.new('NURBS'); m = 14; q.points.add(m - 1); q.order_u = 4; q.use_endpoint_u = True; q.resolution_u = 6
                for a in range(m): d = d + R.normal(0, .55, 3) - p * 5 / r * .1; d /= np.linalg.norm(d); p = p + d * r * .20; p *= min(1, r * .95 / max(np.linalg.norm(p), 1e-6)); q.points[a].co = (*p, 1.)
                o = D.objects.new('t', c_); COL.objects.link(o); c_.materials.append(wire); o.location = (x, y, z); O.append(o)
            continue
        t = r * .24; P = [(r * (1 if j % 2 == 0 or k == 6 else .62) * math.cos(2 * math.pi * j / 6), r * (1 if j % 2 == 0 or k == 6 else .62) * math.sin(2 * math.pi * j / 6)) for j in range(6)]; V = [(a, b, c_) for c_ in (-t / 2, t / 2) for a, b in P]; o = mesh('crystal', V, [tuple(range(5, -1, -1)), tuple(range(6, 12))] + [(j, (j + 1) % 6, 6 + (j + 1) % 6, 6 + j) for j in range(6)], salt); b = o.modifiers.new('b', 'BEVEL'); b.width = r * .05; b.segments = 2; o.location = (x, y, z); o.rotation_euler = rot; O.append(o)
        if i in hit:
            T = o.rotation_euler.to_matrix(); a0 = P[int(R.integers(6))]
            for d in ((0, 0), (.055, .01), (.02, .055), (-.03, .03)): v = T @ Vector((a0[0] * .72 + d[0] * r, a0[1] * .72 + d[1] * r, t * .62)); bpy.ops.mesh.primitive_uv_sphere_add(radius=r * .036, location=(x + v.x, y + v.y, z + v.z), segments=16, ring_count=8); u = bpy.context.object; u.data.materials.append(speck); O.append(u)
    return O
WELLS = (8, 5); PITCH = .11
def wells():
    """Silicon as an egg box: a block with square buckets in it."""
    m = M('wafer'); m = m.done(m.n('BsdfPrincipled', Base__Color=rgb(.16, .17, .21), Metallic=.55, Roughness=.28, Coat__Weight=.4)); nx, ny = WELLS; w = PITCH; O = []; V, F = [], []
    bm = bmesh.new(); top = .0; dep = .085; g = .016
    for i in range(nx):
        for j in range(ny):
            x0, y0 = (i - nx / 2) * w, (j - ny / 2) * w; a = [bm.verts.new((x0 + u * w, y0 + v * w, top)) for u, v in ((0, 0), (1, 0), (1, 1), (0, 1))]; b = [bm.verts.new((x0 + g + u * (w - 2 * g), y0 + g + v * (w - 2 * g), top)) for u, v in ((0, 0), (1, 0), (1, 1), (0, 1))]; c_ = [bm.verts.new((x0 + g * 1.5 + u * (w - 3 * g), y0 + g * 1.5 + v * (w - 3 * g), top - dep)) for u, v in ((0, 0), (1, 0), (1, 1), (0, 1))]
            for q in range(4): r = (q + 1) % 4; bm.faces.new((a[q], a[r], b[r], b[q])); bm.faces.new((b[q], b[r], c_[r], c_[q]))
            bm.faces.new(c_)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = D.meshes.new('wells'); bm.to_mesh(me); bm.free(); o = D.objects.new('wells', me); COL.objects.link(o); me.materials.append(m); b = o.modifiers.new('b', 'BEVEL'); b.width = .0035; b.segments = 3; b.limit_method = 'ANGLE'; b.angle_limit = .5; O.append(o)
    O.append(block('wafer', (-nx / 2 * w, -ny / 2 * w, -.14), (nx / 2 * w, ny / 2 * w, -dep - .002), m, 0)); [setattr(q, 'location', (0, 0, WELLZ)) for q in O]; return O
ELEC = glow('electron', (.04, .30, 1.), 2.4)
def electrons(P, r=.0085):
    """All the electrons as one mesh of small balls."""
    bpy.ops.mesh.primitive_ico_sphere_add(radius=r, subdivisions=3); b = bpy.context.object; b.data.materials.append(ELEC); b.data.polygons.foreach_set('use_smooth', [True] * len(b.data.polygons)); O = [b]; b.location = P[0]
    for q in P[1:]: o = b.copy(); o.location = q; COL.objects.link(o); O.append(o)
    return O
WELLZ = .145                                                                    # how high above the paper the silicon lies
def phone_parts(gap=1.):
    """The camera of a phone, taken apart along its axis: window, hole, six lenses of plastic, a filter, the chip."""
    O = []; cl = glass('resin', (.96, .99, 1.), 1.54); x = -.235
    def put(o, dx): nonlocal x; x += dx * gap; (o if isinstance(o, list) else [o]) and [setattr(q, 'location', (q.location.x + x, q.location.y, q.location.z + .155)) for q in (o if isinstance(o, list) else [o])]; O.extend(o if isinstance(o, list) else [o])
    put(turned('window', [(-.002, 0), (-.002, .060), (.002, .060), (.002, 0)], cl, 128), 0); put(turned('stop', [(-.003, .024), (-.003, .066), (.003, .066), (.003, .026)], DARK, 128, sharp=30), .050)
    def asph(r, t, a, b, c_): n = 40; u = [i / n for i in range(n + 1)]; f = lambda v: -t / 2 - a * (1 - v * v) + b * math.sin(v * math.pi) ** 2; h = lambda v: t / 2 + c_ * (1 - v * v) + b * .8 * math.sin(v * math.pi) ** 2; return turned('el', [(f(v), r * v) for v in u] + [(h(v), r * v) for v in reversed(u)], cl, 128, sharp=50)
    for r, t, a, b, c_, d in ((.030, .007, .007, 0, .001, .052), (.032, .005, -.002, 0, -.003, .040), (.037, .008, .003, .002, .004, .042), (.043, .006, -.002, .004, .003, .042), (.050, .008, .003, .006, .005, .046), (.057, .007, .002, .011, -.004, .052)):
        put(asph(r, t, a, b, c_), d); q = turned('rimring', [(-t * .32, r), (-t * .32, r + .006), (t * .32, r + .006), (t * .32, r)], PLASTIC, 128, sharp=30); q.location = (x, 0, .155); O.append(q)
    put(block('filter', (-.0015, -.052, -.040), (.0015, .052, .040), glass('blueglass', (.70, .90, .97), 1.5), .001), .050)
    k = chip((.090, .068)); T = Matrix.Rotation(-math.pi / 2, 4, 'Y')
    for o in k: o.data.transform(Matrix.Rotation(math.pi / 2, 4, 'Z')); o.data.transform(Matrix.Rotation(-math.pi / 2, 4, 'Y')); o.data.update()
    put(k, .058); return O
def phone(at=(0, 0, 0), lean=12., turn=0., w=.158, h=.34, d=.017, screen=True):
    """A phone without a name, seen from the front."""
    def slab(n, w, h, d0, d1, r, mat, k=12): P = [(sx * (w / 2 - r) + r * math.cos(a + o), sz * (h / 2 - r) + r * math.sin(a + o)) for sx, sz, o in ((1, 1, 0), (-1, 1, math.pi / 2), (-1, -1, math.pi), (1, -1, 1.5 * math.pi)) for a in np.linspace(0, math.pi / 2, k)]; m = len(P); V = [(x, y, z) for y in (d0, d1) for x, z in P]; q = mesh(n, V, [tuple(range(m)), tuple(range(2 * m - 1, m - 1, -1))] + [(i, m + i, m + (i + 1) % m, (i + 1) % m) for i in range(m)], mat); b = q.modifiers.new('b', 'BEVEL'); b.width = .0025; b.segments = 4; b.limit_method = 'ANGLE'; q.data.polygons.foreach_set('use_smooth', [True] * len(q.data.polygons)); q.modifiers.new('w', 'WEIGHTED_NORMAL'); return q
    O = [slab('body', w, h, -d / 2, d / 2, .024, brushed('alu', (.30, .31, .34), .32)), slab('glassfront', w - .007, h - .007, -d / 2 - .0006, -d / 2 + .001, .021, plain('front', (.006, .006, .008), .05, 0., 1.))]; e = group('phone', *O); e.location = (at[0], at[1], at[2] + h / 2 * math.cos(math.radians(lean)) + d / 2 * math.sin(math.radians(lean))); e.rotation_euler = (-math.radians(lean), 0, math.radians(turn)); return O
def stroll(f, turn=math.radians(68)):
    """The boots get up and go. f counts seconds; each foot waits, swings and lands."""
    step, per = .30, .46; d = Vector((math.sin(turn), -math.cos(turn), 0)); side = Vector((math.cos(turn), math.sin(turn), 0))
    for k, (o, s_) in enumerate(zip(BOOTS, (-1, 1))):
        u = f / per + (0 if k else -.5); n_ = math.floor(u / 1.0 / 1.0) if u > 0 else 0; ph = (u - n_) if u > 0 else 0.; sw = min(ph / .55, 1.); e = sw * sw * (3 - 2 * sw); pos = (n_ + e) * step * (1 if u > 0 else 0) ; lift = .062 * math.sin(math.pi * sw) ** 1.2; pitch = math.radians(30) * math.sin(math.pi * min(sw * 1.5, 1)) * (1 if sw < .66 else 0) - math.radians(13) * math.sin(math.pi * max((sw - .55) / .45, 0)); base = side * (s_ * .062) + d * (s_ * .02); p = base + d * pos; o.rotation_mode = 'XYZ'; o.rotation_euler = (pitch, 0, turn); o.location = (p.x, p.y, lift + abs(math.sin(pitch)) * .05)
def backdrop(at, turn=90.): o = block('card', (-3, -.01, 0), (3, .01, 3.2), PAPER, 0); o.location = at; o.rotation_euler = (0, 0, math.radians(turn)); return [o]
def paper(at, w=.34, h=.44, turn=0., lean=6.): o = block('sheet', (-w / 2, -.0008, 0), (w / 2, .0008, h), plain('sheet', (.86, .86, .84), .85), 0); o.location = at; o.rotation_euler = (-math.radians(lean), 0, math.radians(turn)); return [o]

# ------------------------------------------------ the camera and the renderer
CAM = D.objects.new('cam', D.cameras.new('cam')); COL.objects.link(CAM); SC.camera = CAM; C = CAM.data; C.sensor_width = 36.; C.clip_start = .02; C.dof.use_dof = True
def camera(at, to, lens=70., focus=None, f=5.6, shift=(0, 0)):
    CAM.location = at; CAM.rotation_euler = (Vector(to) - Vector(at)).to_track_quat('-Z', 'Y').to_euler(); C.lens = lens; C.dof.focus_distance = focus or (Vector(to) - Vector(at)).length; C.dof.aperture_fstop = f; C.shift_x, C.shift_y = shift
def orbit(to, az, el, dist): a, e = math.radians(az), math.radians(el); return tuple(np.array(to) + dist * np.array((-math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))))
SC.render.engine = 'CYCLES'; SC.view_settings.view_transform = 'Raw' if 'Raw' in [i.identifier for i in SC.view_settings.bl_rna.properties['view_transform'].enum_items] else 'Standard'
P_ = bpy.context.preferences.addons['cycles'].preferences; P_.compute_device_type = 'HIP'; P_.get_devices(); [setattr(d, 'use', d.type == 'HIP') for d in P_.devices]
c = SC.cycles; c.device = 'GPU'; c.use_adaptive_sampling = True; c.adaptive_threshold = .02; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_use_gpu = True; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; c.max_bounces = 8; c.diffuse_bounces = 4; c.glossy_bounces = 4; c.transmission_bounces = 8; c.transparent_max_bounces = 12; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 6.; c.blur_glossy = .5
SC.render.use_persistent_data = True; SC.render.image_settings.file_format = 'OPEN_EXR'; SC.render.image_settings.color_depth = '16'; SC.render.image_settings.color_mode = 'RGB'
SC.view_layers[0].use_pass_z = True; SC.render.image_settings.media_type = 'MULTI_LAYER_IMAGE'; SC.render.image_settings.file_format = 'OPEN_EXR_MULTILAYER'; SC.render.image_settings.color_depth = '32'
def colour(h): D.materials['paper'].node_tree.nodes['colour'].outputs[0].default_value = rgb(*lin(h))
FIXED = set(D.objects); BOX = []
def build(j):
    """Puts on the stage what the job names, and takes everything else away."""
    for o in set(D.objects) - FIXED: D.objects.remove(o, do_unlink=True)
    bpy.context.view_layer.update(); colour(j.get('paper', '#a9c6cf')); KEY.data.energy = j.get('key', 95.); RIM.data.energy = j.get('rim', 26.); _b.inputs[1].default_value = j.get('sky', .30); b = j.get('boots', {}); [setattr(o, 'hide_render', b is None) for o in BOOTS]
    if b is not None: boots(**{k: tuple(v) if isinstance(v, list) else v for k, v in b.items()})
    for o in BOOTS: o.rotation_euler.x = 0.
    if 'stroll' in j: stroll(j['stroll'])
    for name, k in j.get('things', []):
        k = {a: tuple(v) if isinstance(v, list) and a != 'P' else v for a, v in k.items()}
        if name == 'load':
            O = load(k['k'], k.get('names')); e = group('g', *O); e.location = k.get('at', (0, 0, 0)); bpy.context.view_layer.update(); low = min((o.matrix_basis @ Vector(c_)).z for o in O if o.type == 'MESH' for c_ in o.bound_box); k.get('sit') and setattr(e, 'location', (*e.location[:2], e.location[2] - low * k.get('scale', 1.))); e.rotation_euler = [math.radians(v) for v in k.get('turn', (0, 0, 0))]; e.scale = (k.get('scale', 1.),) * 3
        else: globals()[name](**{x: (globals()[y] if x == 'mat' else y) for x, y in k.items()})
    for n, v in j.get('hide', {}).items(): [setattr(o, 'hide_render', v) for o in D.objects if o.name.startswith(n)]
if __name__ == '__main__':
    J = json.loads(Path(sys.argv[sys.argv.index('--') + 1]).read_text('utf8')); t0 = time.time()
    for i, j in enumerate(J):
        build(j); q = j['cam']; to = tuple(q.get('to', (.58, .03, .185))); at = tuple(q['at']) if 'at' in q else orbit(to, q['az'], q['el'], q['d']); camera(at, to, q.get('lens', 72), q.get('focus'), q.get('f', 8.), q.get('shift', (0, 0))); f = Path(j['out']); f.parent.mkdir(parents=True, exist_ok=True)
        SC.render.resolution_x, SC.render.resolution_y = j.get('size', (1920, 1080)); c.samples = j.get('spp', 64); SC.render.filepath = str(f.with_suffix('.exr')); bpy.context.view_layer.update(); bpy.ops.render.render(write_still=True)
        M_ = CAM.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(), x=SC.render.resolution_x, y=SC.render.resolution_y) @ CAM.matrix_world.inverted(); f.with_suffix('.json').write_text(json.dumps([list(r) for r in M_])); print(f'PIC {i + 1}/{len(J)} {f.stem} {time.time() - t0:.0f} s', flush=True)
