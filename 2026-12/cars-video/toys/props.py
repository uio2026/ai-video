"""The rest of the toy box: the line, the people, the horse, the robots, the rope, printed labels."""
import math, sys
from pathlib import Path
import bpy
sys.path.insert(0, str(Path(__file__).parent))
from tin import *
ROOT = Path(__file__).resolve().parents[1]


def empty(name, at=(0, 0, 0), parent=None, rot=0.):
    e = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(e); e.location = at; e.parent = parent; e.rotation_euler[2] = rot; return e
def ball(name, r, mat, at=(0, 0, 0), parent=None, scale=(1, 1, 1), n=28):
    o = lathe(name, [(r * math.sin(math.pi * i / (n // 2)), -r * math.cos(math.pi * i / (n // 2))) for i in range(n // 2 + 1)], mat, at, 'Z', n, parent, sharp=80); o.scale = scale; return o
def rod(name, a, b, r, mat, parent=None, n=14): return tube(name, [a, b], r, mat, parent, n)


def printed(name, key, size, at=(0, 0, 0), parent=None, rot=(0, 0, 0), thick=.04, metal=.25, worn=.35, glow=0.):
    """A flat printed plate that stands in the XZ plane and faces -Y. key: a picture in build/print."""
    w, h = size; e = empty(name, at, parent); e.rotation_euler = rot; m = litho('plate ' + key + str(glow), str(ROOT / f'build/print/{key}.png'), metal=metal, worn=worn)
    if glow: b = m.node_tree.nodes['Principled BSDF']; i = [n for n in m.node_tree.nodes if n.type == 'TEX_IMAGE'][0]; m.node_tree.links.new(i.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = glow
    obj(name, [(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], [(0, 1, 2, 3)], m, uv=[(0, 0), (1, 0), (1, 1), (0, 1)], parent=e, smooth=False)
    if thick: b = box(name + ' back', (w, thick, h), (0, thick / 2 + .002, 0), bare(), e, r=.008)
    return e


# ------------------------------------------------------------------ the line
def room(era, wall_y=5.4, long=96, worn=.25):
    m = litho('wall ' + era, str(ROOT / f'build/print/wall_{era}.png'), metal=.08, rough=.5, worn=worn); n = long / 24
    obj('wall', [(-long / 2, wall_y, -.7), (long / 2, wall_y, -.7), (long / 2, wall_y, 7.3), (-long / 2, wall_y, 7.3)], [(0, 1, 2, 3)], m, uv=[(0, 0), (n, 0), (n, 1), (0, 1)], smooth=False)
    f = litho('floor ' + era, str(ROOT / f'build/print/floor_{era}.png'), metal=.08, rough=.45, worn=worn)
    obj('floor', [(-long / 2, -16, -.7), (long / 2, -16, -.7), (long / 2, wall_y, -.7), (-long / 2, wall_y, -.7)], [(0, 1, 2, 3)], f, uv=[(0, 0), (long / 8, 0), (long / 8, (wall_y + 16) / 8), (0, (wall_y + 16) / 8)], smooth=False)


def conveyor(color='#b23a2a', trim='#e8c65a', long=64, wide=2.5, y=0.):
    """A slat belt on a tin box with gears along its front. Returns run(distance), which moves it."""
    e = empty('line', (0, y, 0)); pm = paint('line ' + color, color, worn=.6); tm = paint('line trim ' + trim, trim)
    box('bed', (long, wide, .42), (0, 0, -.27), pm, e, r=.04); box('rail', (long, .10, .12), (0, -wide / 2 - .02, .02), tm, e, r=.02); box('rail', (long, .10, .12), (0, wide / 2 + .02, .02), tm, e, r=.02)
    V, F, n, p = [], [], int(long / .5), .5
    for i in range(n):
        x = -long / 2 + i * p; k = len(V); V += [(x + a, b, c) for a in (.03, p - .03) for b in (-wide / 2 + .08, wide / 2 - .08) for c in (-.08, -.012)]; F += [(k, k + 1, k + 3, k + 2), (k + 4, k + 6, k + 7, k + 5), (k, k + 4, k + 5, k + 1), (k + 2, k + 3, k + 7, k + 6), (k + 1, k + 5, k + 7, k + 3)]
    slats = obj('slats', V, F, principled('slat', color=(.36, .35, .34), metal=.9, rough=.42), parent=e, smooth=False); legs = principled('leg', color='#26282a', rough=.5, metal=.5); gears = []
    for i in range(int(long / 4)):
        x = -long / 2 + 2 + i * 4; box('leg', (.22, wide * .8, .26), (x + 2, 0, -.58), legs, e); g = empty('gear', (x, -wide / 2 - .09, -.27), e); gears.append(g); T = 14; V, F = [(0, 0, 0)], []
        for q in range(T * 4): a = TAU * q / (T * 4); r = .165 if q % 4 in (0, 1) else .125; V.append((r * math.cos(a), 0, r * math.sin(a)))
        for q in range(T * 4): F.append((0, 1 + q, 1 + (q + 1) % (T * 4)))
        o = obj('gear', V, F, brass(), parent=g, smooth=False); s = o.modifiers.new('t', 'SOLIDIFY'); s.thickness = .05; ball('pin', .04, bare(), (0, -.05, 0), g, n=12)
    for i in range(int(long / 1.0)): ball('rivet', .022, tm, (-long / 2 + .5 + i, -wide / 2 - .003, -.10), e, n=8)
    def run(d):
        slats.location.x = d % p
        for g in gears: g.rotation_euler[1] = d / .165
    return run


# ------------------------------------------------------------------ people
HATS = dict(cap=[(0, .20), (.22, .19), (.30, .10), (.31, .03), (.29, 0)], bowler=[(0, .34), (.17, .32), (.25, .22), (.26, .06), (.40, .04), (.40, .01), (.26, 0)], top=[(0, .56), (.24, .56), (.25, .54), (.23, .08), (.40, .05), (.40, .02), (.24, 0)], fedora=[(0, .24), (.16, .27), (.23, .20), (.27, .06), (.44, .05), (.44, .02), (.27, 0)],
    beret=[(0, .17), (.20, .17), (.36, .10), (.36, .05), (.27, 0)], hard=[(0, .30), (.17, .27), (.27, .15), (.30, .04), (.36, .03), (.36, 0), (.30, 0)], officer=[(0, .24), (.30, .24), (.36, .16), (.29, .08), (.29, 0)])


def figure(at, face='tom', shirt='#8fa9bd', trousers='#33506e', hat='cap', hat_color='#4a4438', skirt=False, tie=None, rot=0., size=1., bib=True, arms=True, base=True, sit=False):
    """A turned and printed tin person, 1.95 units high, looking along -Y. Returns the parts that move."""
    root = empty('person', at, rot=rot); root.scale = (size,) * 3; b = empty('body', (0, 0, 0), root); S_, T_ = paint('cloth ' + shirt, shirt), paint('cloth ' + trousers, trousers); skin = dict(anna='#eab893', tom='#dfa781', sam='#8d5a3b', rosa='#c98d63', ken='#eac19a', boss='#efc7a6', clerk='#efc7a6', joe='#e3ad86', mei='#edc49c', robot='#dfe5e8')[face]; K = paint('skin ' + skin, skin, metal=.1, worn=.1)
    if base: lathe('stand', [(0, .06), (.30, .06), (.34, .03), (.34, 0), (0, 0)], paint('stand', '#3b5b45'), parent=root)
    z = -.42 if sit else 0
    if sit:
        for d in (-.13, .13): tube('leg', [(d, .05, .56), (d, -.36, .54), (d, -.40, .30), (d, -.40, .10)], .10, T_, b); box('shoe', (.17, .28, .10), (d, -.47, .08), principled('shoe', color='#241d18', rough=.3, coat=1.), b, r=.04)
    elif skirt: lathe('skirt', [(0, .10), (.34, .10), (.36, .14), (.24, .80), (.22, .90)], T_, parent=b)
    else:
        for d in (-.12, .12): lathe('leg', [(.10, .10), (.125, .14), (.115, .5), (.14, .92)], T_, (d, 0, 0), parent=b, n=24); box('shoe', (.17, .30, .11), (d, -.05, .10), principled('shoe', color='#241d18', rough=.3, coat=1.), b, r=.045)
    lathe('torso', [(.20, .82 + z), (.25, .90 + z), (.245, 1.12 + z), (.27, 1.30 + z), (.22, 1.42 + z), (.08, 1.47 + z), (.075, 1.56 + z)], S_, parent=b)
    if bib and not tie: lathe('bib', [(.255, .84 + z), (.262, .92 + z), (.257, 1.10 + z)], T_, parent=b); [tube('strap', [(d, -.235, 1.08 + z), (d * 1.05, -.20, 1.36 + z), (d, .02, 1.45 + z), (d, .24, 1.10 + z)], .022, T_, b, n=8) for d in (-.12, .12)]
    if tie: tm = paint('tie ' + tie, tie, metal=.1); box('tie', (.07, .03, .34), (0, -.262, 1.22 + z), tm, b, r=.012); box('collar', (.18, .05, .06), (0, -.13, 1.45 + z), paint('collar', '#f3efe4', metal=.05), b, r=.02)
    h = empty('head', (0, 0, 1.72 + z), b); hm = litho('face ' + face, str(ROOT / f'build/print/face_{face}.png'), metal=.08, rough=.4, worn=.15); n, m = 40, 22; V, F, U = [], [], []
    for j in range(m + 1):
        for i in range(n + 1): a, q = TAU * i / n, math.pi * j / m; V.append((-.255 * math.sin(a) * math.sin(q), .255 * math.cos(a) * math.sin(q), .285 * math.cos(q))); U.append((i / n, 1 - j / m))
    F = [(j * (n + 1) + i, (j + 1) * (n + 1) + i, (j + 1) * (n + 1) + i + 1, j * (n + 1) + i + 1) for j in range(m) for i in range(n)]
    o = obj('head', V, F, hm, uv=U, parent=h, sharp=80)
    for d in (-.25, .25): ball('ear', .055, K, (d, 0, 0), h, (.6, 1, 1.2), 14)
    if hat:
        hm2 = paint('hat ' + hat_color, hat_color, metal=.15); g = empty('hat', (0, 0, .13), h); lathe('hat', HATS[hat], hm2, parent=g)
        if hat in ('cap', 'officer'): o = box('peak', (.34, .22, .025), (0, -.30, .03), hm2 if hat == 'cap' else principled('peak', color='#15151a', rough=.15, coat=1.), g, r=.012); o.rotation_euler[0] = .22
        if hat in ('bowler', 'fedora', 'top'): lathe('band', [(.262, .055), (.268, .06), (.262, .11)], principled('band', color='#1b1714', rough=.4), parent=g)
        if hat == 'beret': g.rotation_euler = (0, .22, 0)
    A = []
    for d in (-1, 1):
        s = empty('shoulder', (d * .27, 0, 1.33 + z), b); A.append(s)
        if arms: ball('joint', .105, S_, parent=s, n=18); rod('arm', (0, 0, 0), (d * .05, -.03, -.33), .075, S_, s); f = empty('elbow', (d * .05, -.03, -.33), s); ball('joint', .078, S_, parent=f, n=16); rod('forearm', (0, 0, 0), (0, -.27, -.05), .062, S_, f); ball('hand', .085, K, (0, -.34, -.06), f, n=16); s['elbow'] = 1
    return dict(root=root, body=b, head=h, left=A[0], right=A[1], hand=[c for c in A[1].children if c.name.startswith('elbow')][0] if arms else None, lhand=[c for c in A[0].children if c.name.startswith('elbow')][0] if arms else None)


WORK = {      # who stands at the line in each age
 'workshop': [dict(face='tom', shirt='#d9cdb4', trousers='#5a4634', hat='cap', hat_color='#6b5a45'), dict(face='joe', shirt='#b9a98a', trousers='#3f3a36', hat='bowler', hat_color='#2b2623')],
 'crystal': [dict(face='tom', shirt='#dfe3dc', trousers='#33506e', hat='cap', hat_color='#5b5146'), dict(face='sam', shirt='#9fb1bf', trousers='#3a4654', hat='cap', hat_color='#37434d'), dict(face='joe', shirt='#d9cdb4', trousers='#2f4a63', hat='cap', hat_color='#6b5a45')],
 'dark': [dict(face='joe', shirt='#8e9aa3', trousers='#2f3b46', hat='cap', hat_color='#3a3a38'), dict(face='sam', shirt='#a7a08c', trousers='#33414d', hat='cap', hat_color='#4c4a40'), dict(face='tom', shirt='#6f7f8c', trousers='#28333c', hat='cap', hat_color='#2d2d2c')],
 'andon': [dict(face='sam', shirt='#e8ece8', trousers='#3e6f9a', hat='hard', hat_color='#e8c23a'), dict(face='rosa', shirt='#e8ece8', trousers='#3e6f9a', hat='hard', hat_color='#f2f2ee'), dict(face='tom', shirt='#dfe6ea', trousers='#33506e', hat='hard', hat_color='#e8c23a'), dict(face='anna', shirt='#dfe6ea', trousers='#33506e', hat='hard', hat_color='#f2f2ee')],
 'japan': [dict(face='ken', shirt='#e9ece6', trousers='#7d8f8a', hat='cap', hat_color='#e9ece6'), dict(face='mei', shirt='#e9ece6', trousers='#7d8f8a', hat='cap', hat_color='#4f8f74')]}
WORK['deco'] = WORK['crystal']; WORK['olive'] = WORK['dark']; WORK['jet'] = WORK['crystal']; WORK['mustard'] = WORK['andon']; WORK['grey'] = WORK['andon']; WORK['white'] = WORK['japan']; WORK['night'] = WORK['japan']


def horse(at, rot=0., size=1.):
    """A pull-along horse on a board with four wheels. Returns head and wheels."""
    r = empty('horse', at, rot=rot); r.scale = (size,) * 3; m = paint('horse', '#b98a55', metal=.2, worn=.5); d = paint('mane', '#3a271a', metal=.1); box('board', (2.3, .72, .09), (0, 0, .26), paint('board horse', '#b23a2a'), r, r=.03); W = [wheel(r, (x, y, .19), .19, .10, paint('horse wheel', '#e8c65a'), 'disc', brass()) for x in (-.8, .8) for y in (-.42, .42)]
    ball('barrel', .42, m, (0, 0, 1.28), r, (1.55, .80, .92)); ball('rump', .40, m, (-.50, 0, 1.34), r, (.95, .86, 1)); ball('chest', .36, m, (.52, 0, 1.32), r, (.95, .84, 1.05))
    for x in (-.60, .60):
        for y in (-.19, .19): tube('leg', [(x, y, 1.20), (x + (.05 if x > 0 else -.08), y, .82), (x, y, .56), (x + .02, y, .34)], .078, m, r); lathe('hoof', [(0, .12), (.075, .12), (.105, 0), (0, 0)], d, (x + .03, y, .30), parent=r, n=16)
    n = empty('neck', (.70, 0, 1.46), r); tube('neck', [(-.12, 0, -.14), (.14, 0, .28), (.30, 0, .62)], .19, m, n, n=20); h = empty('head', (.32, 0, .70), n); ball('skull', .19, m, (0, 0, 0), h, (1.1, .78, .95)); tube('muzzle', [(.02, 0, -.02), (.24, 0, -.18), (.38, 0, -.27)], .115, m, h, n=18); ball('nose', .10, d, (.42, 0, -.30), h, (.9, .9, .8))
    for y in (-.09, .09): lathe('ear', [(.055, 0), (.045, .10), (0, .18)], m, (-.06, y, .13), parent=h, n=12); ball('eye', .034, principled('eye', color='#0c0a09', rough=.05, coat=1.), (.10, y * 1.65, .05), h, n=12)
    for i in range(9): q = i / 8; ball('mane', .10, d, (-.16 + .30 * q, 0, .02 + .82 * q), n, (.62, .42, 1.1), 12)
    t = empty('tail', (-.90, 0, 1.46), r); tube('tail', [(0, 0, 0), (-.20, 0, -.12), (-.26, 0, -.50), (-.20, 0, -.80)], .075, d, t); tube('rein', [(1.30, -.14, 1.98), (.6, -.30, 1.72), (-.05, -.24, 1.70)], .018, principled('leather', color='#5a2c1a', rough=.4), r); ball('saddle', .27, paint('saddle', '#8c2f2a'), (-.02, 0, 1.60), r, (1.0, 1.15, .36))
    return dict(root=r, neck=n, head=h, tail=t, wheels=W)


def trike(at, rot=0., rider='anna', boys=False):
    """The three-wheeled patent car of 1886."""
    r = empty('trike', at, rot=rot); g = paint('trike', '#2c3a34', metal=.6); w = paint('trike wheel', '#8c6a3e', metal=.4); W = [wheel(r, (-.62, s * .58, .62), .62, .07, w, 'wire', brass(), spokes=20) for s in (1, -1)]; f = empty('fork', (.86, 0, 0), r); W.append(wheel(f, (0, 0, .42), .42, .06, w, 'wire', brass(), spokes=16))
    for s in (1, -1): tube('frame', [(-1.0, s * .36, .62), (-.3, s * .36, .60), (.35, s * .28, .56), (.72, s * .05, .92)], .032, g, r); tube('fork', [(0, s * .07, .42), (0, s * .07, .86), (0, 0, .98)], .02, g, f)
    tube('column', [(.86, 0, .98), (.80, 0, 1.24), (.52, 0, 1.36)], .02, brass(), r); box('seat', (.50, .92, .12), (-.22, 0, .96), paint('leather seat', '#7a3226', metal=.1), r, r=.05); box('back', (.12, .92, .34), (-.46, 0, 1.16), paint('leather seat', '#7a3226', metal=.1), r, r=.05); fly = empty('flywheel', (-.92, 0, .42), r); lathe('fly', [(.40, -.03), (.44, -.03), (.44, .03), (.40, .03), (.40, -.03)], bare(), parent=fly, n=48); [rod('spoke', (0, 0, 0), (.41 * math.cos(a), .41 * math.sin(a), 0), .02, bare(), fly) for a in (0, 2.09, 4.19)]
    tk = paint('tank', '#b0793a', metal=.7); o = lathe('cylinder', [(0, -.30), (.14, -.30), (.14, .30), (0, .30)], tk, (-.86, 0, .72), 'X', 24, r); lathe('tank', [(0, .22), (.13, .20), (.13, 0), (0, 0)], tk, (-.98, .26, .86), parent=r); P_ = []
    if rider: p = figure((-.18, -.22 if boys else 0, .60), rider, '#7a4f7d', '#5b3a5e', 'fedora', '#efe0c2', size=.74, base=False, sit=True, bib=False, rot=math.pi / 2); p['root'].parent = r; P_.append(p)
    if boys: p = figure((-.18, .24, .60), 'joe', '#c9b48a', '#4a4036', 'cap', '#5a4a3a', size=.62, base=False, sit=True, rot=math.pi / 2); p['root'].parent = r; P_.append(p)
    return dict(root=r, wheels=W, fly=fly, r=.62, people=P_, fork=f)


def tin_robot(at, rot=0., color='#7f96a3', size=1.):
    """A wind-up robot of the kind sold in the fifties. The real ones look different."""
    r = empty('robot', at, rot=rot); r.scale = (size,) * 3; b = empty('body', (0, 0, 0), r); m = paint('robot ' + color, color, metal=.75, worn=.6); d = principled('robot dark', color='#22282d', metal=.6, rough=.35); lm = principled('robot lamp', color='#ffb13b', emit='#ff9a20', glow=2.2, rough=.2)
    box('torso', (.72, .46, .74), (0, 0, 1.10), m, b, r=.06); box('chest', (.48, .03, .34), (0, -.235, 1.18), d, b, r=.02); [ball('light', .045, lm if i % 2 else principled('robot lamp2', color='#58c7f0', emit='#58c7f0', glow=2., rough=.2), (-.15 + .15 * i, -.255, 1.24), b, n=14) for i in range(3)]; box('grille', (.36, .02, .06), (0, -.256, 1.09), bare(), b, r=.01)
    h = empty('head', (0, 0, 1.50), b); lathe('neck', [(.12, 0), (.12, .10)], bare(), parent=h); box('head', (.46, .40, .38), (0, 0, .27), m, h, r=.08); box('visor', (.36, .03, .12), (0, -.20, .32), d, h, r=.02); [ball('eye', .048, principled('robot eye', color='#8ff3ff', emit='#66e0ff', glow=3.5), (x, -.215, .32), h, n=14) for x in (-.09, .09)]; rod('aerial', (0, 0, .45), (0, 0, .66), .014, bare(), h); ball('tip', .035, lm, (0, 0, .67), h, n=12)
    L = []
    for s in (-1, 1): g = empty('hip', (s * .19, 0, .74), b); L.append(g); box('leg', (.22, .26, .56), (0, 0, -.30), m, g, r=.04); box('foot', (.28, .44, .16), (0, -.05, -.64), d, g, r=.05)
    A = []
    for s in (-1, 1): a = empty('shoulder', (s * .45, 0, 1.36), b); A.append(a); ball('joint', .11, bare(), parent=a, n=16); rod('arm', (0, 0, 0), (s * .04, -.02, -.34), .068, m, a); e = empty('elbow', (s * .04, -.02, -.34), a); rod('fore', (0, 0, 0), (0, -.30, -.02), .06, m, e); [box('claw', (.035, .15, .05), (x, -.38, -.02), bare(), e, r=.01) for x in (-.05, .05)]
    return dict(root=r, body=b, head=h, legs=L, left=A[0], right=A[1], key=key(b, (.05, .23, 1.0), (0, 0, math.pi / 2), .9))


def robot_arm(at, rot=0., color='#e07b28', size=1.):
    r = empty('arm', at, rot=rot); r.scale = (size,) * 3; m = paint('arm ' + color, color, metal=.3, worn=.3); d = principled('arm dark', color='#25292d', rough=.35, metal=.6); lathe('foot', [(0, .30), (.36, .30), (.42, .20), (.42, 0), (0, 0)], d, parent=r); t = empty('turn', (0, 0, .30), r); box('hip', (.42, .52, .42), (0, 0, .20), m, t, r=.08)
    a = empty('a', (0, 0, .34), t); lathe('pin', [(0, -.32), (.17, -.32), (.17, .32), (0, .32)], d, axis='Y', parent=a, n=24); box('upper', (.24, .28, 1.35), (0, 0, .66), m, a, r=.08); b = empty('b', (0, 0, 1.32), a); lathe('pin', [(0, -.26), (.14, -.26), (.14, .26), (0, .26)], d, axis='Y', parent=b, n=24); box('fore', (1.15, .20, .20), (.55, 0, 0), m, b, r=.06); c = empty('c', (1.14, 0, 0), b); lathe('wrist', [(0, -.12), (.10, -.12), (.10, .12), (0, .12)], d, axis='Y', parent=c, n=20); rod('tool', (0, 0, 0), (.30, 0, 0), .035, bare(), c); L = bpy.data.lights.new('spark', 'POINT'); L.color = (.65, .85, 1); L.energy = 0; L.shadow_soft_size = .05; o = bpy.data.objects.new('spark', L); bpy.context.collection.objects.link(o); o.parent = c; o.location = (.36, 0, 0)
    s = ball('glow', .05, principled('spark', color='#ffffff', emit='#cfeeff', glow=30.), (.33, 0, 0), c, n=10); return dict(root=r, turn=t, a=a, b=b, c=c, light=L, glow=s)


def rope(at, long=3.2, color='#e23b2e'):
    """The cord. The object returned swings about its top."""
    e = empty('cord', at); m = principled('rope', color='#e9dfc6', rough=.8); n = 40; tube('rope', [(0, 0, 0), (0, 0, -long)], .035, m, e, 12)
    for i in range(int(long / .09)): a = i * 1.1; ball('twist', .030, m, (.018 * math.cos(a), .018 * math.sin(a), -i * .09), e, (1, 1, 1.9), 8)
    ball('knot', .075, m, (0, 0, -long + .02), e, n=14); lathe('handle', [(0, 0), (.09, -.02), (.10, -.08), (.075, -.30), (.10, -.52), (.09, -.58), (0, -.60)][::-1], paint('handle ' + color, color, metal=.15), (0, 0, -long), parent=e, n=28); return e


def aeroplane(at, rot=0., color='#e9ecee', stripe='#2f6fa8', size=1.):
    r = empty('jet', at, rot=rot); r.scale = (size,) * 3; m = paint('jet ' + color, color, metal=.4); s = paint('jet ' + stripe, stripe); lathe('hull', [(0, -1.7), (.08, -1.6), (.20, -1.1), (.24, -.2), (.24, .8), (.18, 1.25), (.08, 1.52), (0, 1.60)], m, axis='X', parent=r, n=36); lathe('stripe', [(.243, -.9), (.247, -.2), (.247, .75), (.225, 1.0)], s, axis='X', parent=r, n=36)
    def slab(name, pts, z=0., up=False): o = obj(name, [(x, 0, y) if up else (x, y, z) for x, y in pts], [tuple(range(len(pts)))], m, parent=r, smooth=False); q = o.modifiers.new('t', 'SOLIDIFY'); q.thickness = .05; q.offset = 0; return o
    for d in (1, -1): slab('wing', [(.30, d * .15), (-.75, d * 1.75), (-1.0, d * 1.75), (-.45, d * .15)], -.06); slab('tail', [(-1.35, d * .05), (-1.75, d * .62), (-1.9, d * .62), (-1.68, d * .05)], .52); lathe('engine', [(0, -.38), (.08, -.36), (.12, 0), (.12, .28), (.09, .36), (.07, .30)], s, (-1.02, d * .33, .14), 'X', 24, r)
    slab('fin', [(-1.15, .15), (-1.62, .60), (-1.86, .60), (-1.66, .10)], up=True); [ball('window', .032, principled('jet window', color='#20323c', rough=.1, coat=1.), (.72 - i * .2, -.225, .07), r, (1, .5, 1), 10) for i in range(8)]; box('glass', (.16, .22, .07), (1.24, 0, .13), principled('jet window', color='#20323c'), r, r=.02); return r
