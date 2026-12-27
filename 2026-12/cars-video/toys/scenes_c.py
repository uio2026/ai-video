"""Turntables, parades and the scenes that fill the gaps."""
from scene import *
from scenes_a import hills, house, SC as A
from scenes_b import spot, walk, board, robots, turtle_head, SC as B_
SC = {}
def scene(f): SC[f.__name__] = f; return f
def turntable(era, car, light=1., size=3.1, **kw):
    def f(S):
        S.set(era, 0, light=light); e = empty('turn', (0, 0, .02)); lathe('table', [(0, .10), (size, .10), (size + .1, .04), (size + .1, 0)], paint('turntable', '#f3ead6', metal=.3), parent=e, n=90); c = S.car(car, 0, 0, 0, ride=False, **kw); c['root'].parent = e; c['root'].location.z = .11; S.every(lambda t: setattr(e, 'rotation_euler', (0, 0, -1.0 + .26 * t)))
        if car == 'turtle': h = turtle_head(c['root']); S.every(lambda t: setattr(h, 'rotation_euler', (0, .08 * math.sin(3 * t), .35 * math.sin(1.4 * t))))
        k = max(1.55, c['height']); S.cam((.6, -9.2 - .6 * (c['length'] > 4.6), 2.3), (-.4, -8.4 - .6 * (c['length'] > 4.6), 2.0), look=(0, 0, k * .5), lens=46, stop=6)
    return f
for n, era, car, kw in (('traction', 'deco', 'traction', {}), ('seven', 'deco', 'seven', dict(size=2.4)), ('fiat500', 'jet', 'fiat500', dict(size=2.5)), ('sedan48', 'jet', 'sedan48', {}), ('turtle', 'jet', 'turtle', dict(size=2.9)), ('civic', 'mustard', 'civic', dict(size=2.5)), ('beetle', 'jet', 'beetle', dict(size=2.7))): SC['tt_' + n] = turntable(era, car, **kw)
def parade(era, cars, gap=4.9, speed=.75, workers=2, light=1., paints=None, act='turn', kind=None):
    def f(S):
        S.set(era, speed, light=light); P = paints or {}
        for i in range(8): n = cars[i % len(cars)]; p = P.get(i % len(cars)); S.car(n, 6.0 - i * gap, .05, **(dict(color=p[0], print_as=p[1]) if p else {}))
        for i in range(workers): S.worker(-3.8 + i * 3.8, 2.05, i=i, act=act, era=kind)
        S.cam((2.4, -8.8, 2.2), (-1.0, -8.2, 1.95), look=(.4, 0, 1.0), look2=(-.3, 0, 1.0), lens=44, stop=6.5)
    return f
for n, a, kw in (('fr', ('deco', ('sedan20',)), dict(paints={0: ('#d9a03a', 'sedan20c_3')})), ('seven', ('deco', ('seven',)), dict(gap=3.4)), ('lada', ('grey', ('lada',)), dict(light=1.35)), ('world', ('andon', ('pony', 'lada', 'nano', 'twocv', 'beetle', 'mini')), dict(gap=4.4)), ('truck', ('olive', ('truck',)), dict(gap=6.2, light=1.15, kind='japan')), ('china', ('white', ('city_ev', 'saloon_ev', 'robotaxi')), dict(kind='japan')), ('kin', ('grey', ('diesel', 'civic', 'beetle')), dict(light=1.35, gap=4.6)), ('rich', ('workshop', ('electric', 'model_t')), dict(paints={1: ('#a8322a', 'model_t_0')}, act='wave', gap=4.4))): SC['pa_' + n] = parade(*a, **kw)


@scene
def horsepower(S):
    S.set('workshop', 0); h = horse((-1.9, .1, 0)); q = trike((1.9, .1, 0), rider=None); S.every(lambda t: (setattr(h['head'], 'rotation_euler', (0, .06 * math.sin(1.6 * t), -.75 * ramp(t, 1.2, 1.9) * (1 - ramp(t, 3.6, 4.3)))), setattr(h['tail'], 'rotation_euler', (.35 * math.sin(2.6 * t), 0, 0)), setattr(q['fly'], 'rotation_euler', (0, 0, 6 * t)))); S.cam((.6, -8.2, 2.2), (-.4, -7.4, 1.9), look=(0, 0, 1.05), lens=45, stop=6)
@scene
def exhibits(S):
    """The repair kit of 1888, shown like the crown jewels."""
    S.set('workshop', 0, line=False, light=.95); v = paint('velvet', '#6b2430', metal=.02, worn=.05); w = paint('plinth', '#e9dfc6', metal=.1); G = brass(); xs = (-3.0, 0, 3.0); cu = (S.cue[0], S.cue[1], S.cue[2])
    for x in xs: box('plinth', (1.5, 1.2, 1.5), (x, .3, 0), w, r=.03); box('cushion', (1.15, .9, .20), (x, .3, .86), v, r=.09)
    e1 = empty('pin', (-3.0, .2, 1.24)); rod('pin', (-.45, 0, 0), (.40, 0, .10), .016, bare(), e1); ball('pearl', .085, principled('pearl', color='#f7f2ea', rough=.12, coat=1.), (-.47, 0, 0), e1); e2 = empty('garter', (0, .2, 1.26)); n = 26; tube('garter', [(.30 * math.cos(a), .30 * math.sin(a), .035 * math.sin(6 * a)) for a in [i * TAU / n for i in range(n)]], .055, paint('silk', '#5a8fc4', metal=.1), e2, closed=True); [ball('bow', .10, paint('silk', '#5a8fc4'), (.11 * s, -.33, .02), e2, (1.1, .5, .8)) for s in (1, -1)]; e3 = empty('brake', (3.0, .2, 1.28)); box('block', (.62, .30, .24), (0, 0, 0), paint('beech', '#c99a5a', metal=.03), e3, r=.03); box('leather', (.66, .34, .06), (0, 0, -.13), principled('leather', color='#5a2c1a', rough=.5), e3, r=.02); [ball('nail', .025, G, (dx, -.18, -.13), e3, n=10) for dx in (-.24, -.08, .08, .24)]; L = [spot((x, -3.6, 5.2), (x, .2, 1.1), 0, .42) for x in xs]
    S.every(lambda t: [(setattr(e, 'rotation_euler', (0, 0, .5 * t)), setattr(l, 'energy', 700 * ramp(t, c - .1, c + .3))) for e, l, c in zip((e1, e2, e3), L, cu)])
    def cam(t): u = ramp(t, cu[1] - .4, cu[1] + .5); v_ = ramp(t, cu[2] - .4, cu[2] + .5); x = -2.6 + 2.6 * u + 2.7 * v_; S.camera.location = (x + .3, -5.6 + .04 * t, 1.95); S.look.location = (x, .2, 1.0)
    S.cam((0, -5.6, 1.9), look=(0, .2, 1.1), lens=50, stop=4); S.every(cam)
@scene
def piglet(S):
    """A tin pig comes apart on the line. Then the same factory runs backwards, and out comes a car."""
    k = S.cue[3] if S.cue[3] < S.D else S.D * .7; S.set('crystal', pos=lambda t: .55 * min(t, k) - 1.0 * max(0, t - k)); pk = paint('pig', '#e8a0a0', metal=.2, worn=.4); dk = paint('trotter', '#8a4a4a', metal=.1); g = empty('pig', (0, 0, 0)); ey = principled('eye', color='#0c0a09', rough=.05, coat=1.); P_ = []
    def part(o, v): P_.append((o, tuple(o.location), v)); return o
    part(ball('middle', .46, pk, (0, 0, .92), g, (1.0, .92, .92)), (0, 0, 1.5)); part(ball('ham', .45, pk, (-.52, 0, .92), g, (.85, .95, .98)), (-1.5, .2, 1.0)); part(ball('shoulder', .43, pk, (.50, 0, .92), g, (.85, .93, .95)), (1.2, .2, 1.15)); h = part(empty('head', (.92, 0, 1.06), g), (2.1, 0, .85)); ball('skull', .31, pk, (0, 0, 0), h); lathe('snout', [(0, .20), (.125, .20), (.14, .16), (.13, 0)], paint('snout', '#d98585', metal=.1), (.22, 0, -.04), 'X', 24, h); [ball('nostril', .025, dk, (.43, s * .05, -.03), h, n=10) for s in (1, -1)]; [ball('eye', .035, ey, (.21, s * .17, .12), h, n=12) for s in (1, -1)]; [lathe('ear', [(.10, 0), (.06, .14), (0, .22)], pk, (-.02, s * .17, .23), parent=h, n=12) for s in (1, -1)]
    for i, (x, y) in enumerate(((-.50, .2), (-.50, -.2), (.50, .2), (.50, -.2))): l = part(empty('leg', (x, y, .55), g), (-1.0 + .7 * i, -.5 * (1 if y > 0 else -1), -.1 + .55 * i)); lathe('leg', [(.13, .15), (.11, -.3), (.12, -.42)], pk, parent=l, n=20); lathe('hoof', [(.125, 0), (.13, -.12), (0, -.12)], dk, (0, 0, -.42), parent=l, n=16)
    t_ = part(empty('tail', (-.90, 0, 1.05), g), (-2.2, 0, 1.4)); tube('tail', [(-.05 * i, .08 * math.sin(i * 1.5), .08 * math.cos(i * 1.5)) for i in range(7)], .028, pk, t_)
    c = make('model_t'); Q = [(o, tuple(o.location), (S.rnd.uniform(-2.6, 2.6), S.rnd.uniform(-1.2, .8), S.rnd.uniform(.7, 2.3))) for o in c['root'].children]; a, b = S.cue[1] - .2, S.cue[2] + .6
    def f(t):
        x = -2.1 + S.pos(min(t, k)); g.location.x = x; hide = t > k + .1
        for i, (o, p, v) in enumerate(P_): u = ramp(t, a + .32 * i, a + .32 * i + .8); o.location = (p[0] + v[0] * u, p[1] + v[1] * u, p[2] + v[2] * u + .04 * math.sin(2 * t + i) * u)
        for o in g.children_recursive: o.hide_render = hide
        c['root'].location = (.6 - 1.0 * max(0, t - k) * .7, 0, .02); w = 1 - ramp(t, k + .1, k + 1.7)
        for o, p, v in Q: o.location = (p[0] + v[0] * w, p[1] + v[1] * w, p[2] + v[2] * w)
        for o in c['root'].children_recursive: o.hide_render = not hide
    S.every(f); [S.worker(x, i=i, act='still') for i, x in enumerate((-3.4, 0, 3.4))]; S.cam((1.4, -8.4, 2.2), (-.8, -7.8, 2.0), look=(0, 0, 1.25), lens=44, stop=6)
@scene
def brigade(S):
    """Flint at night: a car with loudspeakers, and women in red berets."""
    S.set('dark', 0, line=False, light=1.0); c = S.car('sedan30', -2.3, 1.2, -.2, ride=False, z=-.7, turn=0); [lathe('horn', [(.03, -.30), (.05, -.05), (.20, .22), (.24, .24), (.17, .16)], paint('horn', '#8d9396', metal=.8), (.1 + dx, 0, 1.92), 'X', 28, c['root']) for dx in (-.1, .35)]; g = figure((-.55, .55, -.10), 'anna', '#5a4a5e', '#3a3040', 'beret', '#b8322a', skirt=True, bib=False, size=1.02); box('step', (.8, .7, .60), (-.55, .55, -.40), paint('crate', '#8a6a44', metal=.03), r=.02); W = []
    for i in range(15): x, y = 1.0 + (i % 8) * .82 - (i // 8) * .4 - 1.0 * (i // 8), -.1 + 1.35 * (i // 8); k = ('rosa', 'anna', 'mei')[i % 3]; sh = ('#4a5563', '#5b4a44', '#3f5148', '#574a63', '#6b5a45')[i % 5]; p = figure((9.5 + x, y, -.7), k, sh, shade2(sh), 'beret', '#b8322a', skirt=True, bib=False, size=1.0, rot=-math.pi / 2); W.append((p, x, y, S.cue[3] - .4 + .12 * i))
    def f(t):
        g['right'].rotation_euler[0] = -1.45 + .1 * math.sin(3 * t); g['head'].rotation_euler = (.06 * math.sin(5 * t), 0, .7); g['left'].rotation_euler[0] = -.3
        for i, (p, x, y, a) in enumerate(W): u = max(0, min(1, (t - a) / 2.6)); v = 9.5 * (1 - u); p['root'].location = (.4 + x + v, y, -.7 + .05 * abs(math.sin(7 * t + i)) * (0 < u < 1)); p['root'].rotation_euler[2] = -math.pi / 2 + (math.pi / 2) * ramp(t, a + 2.6, a + 3.1); p['right'].rotation_euler[0] = -.15
    S.every(f); spot((-.6, -5.5, 5.0), (-.6, .4, .8), 850, .40); S.cam((-2.6, -8.6, 1.7), (1.4, -8.8, 1.7), look=(-1.0, 0, .75), look2=(1.8, 0, .7), lens=44, stop=6)
def shade2(c): return '#' + ''.join(f'{int(int(c[i:i + 2], 16) * .7):02x}' for i in (1, 3, 5))
@scene
def ruse(S):
    """Everybody runs to one plant, and the strikers walk into the other."""
    S.set('dark', 0, line=False, wall=False, light=1.5); bpy.context.scene.world.node_tree.nodes['Background'].inputs[1].default_value = .35; box('snow', (40, 30, .1), (0, 0, -.75), paint('snow g', '#c9d2d9', metal=.03, worn=.1), r=0)
    for x, n in ((-4.0, '9'), (4.0, '4')):
        e = empty('plant', (x, 2.2, -.7)); m = paint('plant', '#8a5a44', metal=.1); box('hall', (4.6, 2.0, 1.8), (0, 0, .9), m, e, r=.02); [box('pane', (.5, .03, .7), (-1.8 + i * .72, -1.01, 1.0), principled('lit w', color='#ffe2a0', emit='#ffcf78', glow=1.2), e, r=0) for i in range(6)]
        for i in range(4): V = [(-2.3 + i * 1.15, -1, 1.8), (-1.15 + i * 1.15, -1, 1.8), (-2.3 + i * 1.15, -1, 2.35), (-2.3 + i * 1.15, 1, 1.8), (-1.15 + i * 1.15, 1, 1.8), (-2.3 + i * 1.15, 1, 2.35)]; obj('saw', V, [(0, 1, 2), (3, 5, 4), (0, 2, 5, 3), (1, 4, 5, 2)], m, parent=e, smooth=False)
        lathe('stack', [(.20, 1.8), (.15, 3.6), (.10, 3.6)], m, (1.9, .4, 0), parent=e, n=20); S.label('plant' + n, (0, -1.06, 2.05), 1.0, parent=e)
    G = [figure((0, 0, -.7), 'boss', '#33424d', '#26313a', 'officer', '#1f2a33', tie='#1d1b1a', size=.62) for _ in range(7)]; W = [figure((0, 0, -.7), **{k: v for k, v in WORK['dark'][i % 3].items()}, size=.62) for i in range(9)]; a, b = S.cue[2] - .5, S.cue[2] + 1.6
    for i, p in enumerate(G): walk(S, p, lambda t, i=i: (3.2 + .45 * (i % 4) - 7.0 * ramp(t, a + .1 * i, a + 2.6 + .1 * i), -.6 - .5 * (i // 4), -math.pi / 2 if a < t < a + 2.8 + .1 * i else math.pi), step=3.0)
    for i, p in enumerate(W): walk(S, p, lambda t, i=i: (.2 + .4 * (i % 5) + 3.2 * ramp(t, b + .15 * i, b + 3.2 + .15 * i), -2.1 - .45 * (i // 5) + 3.6 * ramp(t, b + 2.4 + .15 * i, b + 4.2 + .15 * i), math.pi / 2 if t < b + 2.6 + .15 * i else math.pi), step=1.4)
    S.cam((0, -12.4, 5.2), (.8, -11.4, 4.6), look=(0, .6, .7), lens=42, stop=11)
@scene
def toyshop(S):
    S.set('deco', 0, line=False); wd = paint('shop wood', '#8a5a34', metal=.05); names = ('sedan20', 'seven', 'traction', 'model_t'); [box('shelf', (8.4, 1.3, .10), (0, 1.9, -.05 + k * 1.15), wd, r=.02) for k in range(3)]; [box('side', (.12, 1.3, 3.6), (s * 4.2, 1.9, 1.05), wd, r=.02) for s in (1, -1)]; K = [('#d9a03a', 'sedan20c_3'), ('#2f6fa8', 'sedan20c_0'), ('#8c2f3a', 'sedan20c_1'), ('#3f7d5a', 'sedan20c_2'), ('#6d4a8a', 'sedan20c_4'), ('#c9643a', 'sedan20c_5')]
    for k in range(3):
        for i in range(5): c = S.car('sedan20', -3.3 + i * 1.65, 1.8, -.5, ride=False, z=k * 1.15 + .01, color=K[(i + 2 * k) % 6][0], print_as=K[(i + 2 * k) % 6][1]); c['root'].scale = (.38,) * 3
    a = figure((-.9, -.9, -.7), 'mei', '#c9643a', '#7a3f3a', 'beret', '#234f73', skirt=True, bib=False, size=.78, rot=math.pi - .4); b = figure((.7, -1.0, -.7), 'joe', '#d9cdb4', '#33506e', 'cap', '#5b5146', size=.72, rot=math.pi + .4); h = S.car('sedan20', 0, 0, 0, ride=False, color='#d9a03a', print_as='sedan20c_3'); h['root'].parent = b['hand']; h['root'].scale = (.17,) * 3; h['root'].location = (0, -.42, .02)
    S.every(lambda t: (setattr(a['head'], 'rotation_euler', (-.25, 0, .4 * math.sin(.9 * t))), setattr(b['right'], 'rotation_euler', (-1.5 + .25 * math.sin(2.4 * t), 0, 0)), setattr(a['right'], 'rotation_euler', (-1.7, 0, .1 * math.sin(2 * t))), setattr(b['head'], 'rotation_euler', (-.1, 0, -.5)))); S.cam((-1.8, -7.4, 1.9), (1.0, -6.4, 1.7), look=(0, .6, 1.0), lens=44, stop=5)
@scene
def nose(S):
    S.set('mustard', 0, line=False, light=1.05); box('desk', (5.4, 1.5, .12), (0, .1, .42), paint('desk', '#6b4a2a', metal=.05), r=.02); [box('leg', (.12, .12, 1.1), (x, y, -.15), paint('desk', '#6b4a2a'), r=.01) for x in (-2.5, 2.5) for y in (-.5, .7)]; p = figure((.2, 1.2, -.62), 'clerk', '#f3f1ea', '#5a6b7a', None, tie='#2f6f55', size=1.12); pi = empty('pineapple', (-1.6, .1, .48)); y_ = paint('pineapple', '#d9a03a', metal=.15); ball('fruit', .34, y_, (0, 0, .40), pi, (1, 1, 1.3), 24); [ball('eye', .055, paint('pine eye', '#a86a24'), (.33 * math.cos(a) * math.cos(b), .33 * math.sin(a) * math.cos(b), .40 + .42 * math.sin(b)), pi, n=8) for j, b in enumerate((-.7, -.35, 0, .35, .7)) for a in [i * TAU / 10 + .3 * j for i in range(10)]]; lf = paint('pine leaf', '#3f7a4a'); [tube('leaf', [(0, 0, .80), (.10 * math.cos(a), .10 * math.sin(a), 1.05), (.28 * math.cos(a) * r, .28 * math.sin(a) * r, 1.30 + .1 * (1 - r))], .035, lf, pi) for a, r in [(i * TAU / 9, 1) for i in range(9)] + [(i * TAU / 5, .4) for i in range(5)]]
    gl = principled('flask', color='#b9d3d8', rough=.04, coat=1., trans=.0); br = principled('brown', color='#6b3f1a', rough=.1, coat=1.); f1 = empty('flask', (1.2, -.05, .48)); lathe('flask', [(.10, .72), (.11, .74), (.085, .74), (.085, .45), (.30, .06), (.30, 0), (0, 0)], gl, parent=f1, n=36); lathe('drop', [(0, .19), (.235, .19), (.29, .07), (.28, .02), (0, .02)], br, parent=f1, n=36); S.label('smoglabel', (0, -.31, .16), .34, parent=f1, thick=0); f2 = f1
    sniff = S.cue[1] + 1.2
    def f(t): u = ramp(t, sniff - .9, sniff - .1) * (1 - ramp(t, sniff + 2.2, sniff + 2.8)); f2.location = lerp((1.2, -.05, .48), (.42, .42, 1.02), u); f2.rotation_euler[1] = -.35 * u; p['left'].rotation_euler = (0, 0, 0); p['right'].rotation_euler = (-1.2 * u - .4, 0, .2); p['head'].rotation_euler = (.30 * u + .05 * math.sin(16 * t) * (sniff < t < sniff + 1.0) - .5 * ramp(t, sniff + 1.4, sniff + 1.7) * u, 0, .5 * (1 - u) * math.sin(1.2 * t)); p['body'].rotation_euler[0] = .10 * u
    S.every(f); S.cam((-1.2, -6.6, 1.8), (.4, -5.4, 1.6), look=(0, .3, .85), lens=45, stop=4.5)
@scene
def pulls(S):
    """About a hundred times a day."""
    S.set('andon', .55); xs = (-4.2, -1.4, 1.4, 4.2); st = [(1, .7), (3, 1.9), (0, 3.1), (2, 4.1), (1, 5.2), (3, 6.1), (0, 7.0), (2, 7.9)]; board(S, 0, 3.25, 5.4, lambda t: 1 if any(a < t < a + .6 for _, a in st) else 0, y=2.8); [S.car('corolla', 8 - i * 5.0, .1) for i in range(6)]; W = [S.worker(x, 1.85, i=i, act='still') for i, x in enumerate(xs)]; R_ = [rope((x + .05, 1.25, 4.9), 2.42) for x in xs]
    def f(t):
        for i, (w, r) in enumerate(zip(W, R_)): u = max([ramp(t, a - .35, a) * (1 - ramp(t, a + .35, a + .7)) for j, a in st if j == i] or [0]); w['right'].rotation_euler[0] = -.15 - 2.6 * u; r.location.z = 4.9 - .16 * (u > .97); w['head'].rotation_euler[0] = -.3 * u
    S.every(f); S.cam((-1.8, -9.4, 2.3), (1.2, -8.6, 2.2), look=(-.2, .4, 1.4), look2=(.2, .4, 1.4), lens=44, stop=6.5)
@scene
def bycar(S):
    hills(S); C_ = [S.car(n, 0, 0, 0, ride=False) for n in ('civic', 'corolla', 'pony')]; [S.roll(c, lambda t, i=i: (-5.2 - i * 3.9 + 2.5 * t, 0, 0)) for i, c in enumerate(C_)]; S.cam((.4, -8.6, 1.9), (.8, -8.2, 1.8), look=(0, 0, .9), lens=44, stop=6)
@scene
def cells(S):
    """Batteries leave a video camera, a telephone and a laptop, and climb into a car."""
    S.set('white', 0, line=False); b = S.cue[3] + .8; bk = principled('gadget', color='#2b3036', rough=.3, coat=.6); sc = principled('screen', color='#2f6f8f', emit='#4fa8cf', glow=.8, rough=.1); box('table', (12, 2.6, .16), (0, .7, -.08), paint('lab table', '#dfe6ea', metal=.1), r=.03); g = empty('cam', (-3.6, .6, 0)); box('body', (1.1, .5, .6), (0, 0, .45), bk, g, r=.06); lathe('lens', [(.20, 0), (.22, .38), (.17, .38), (.16, .30), (0, .30)], bk, (.55, 0, .48), 'X', 30, g); box('finder', (.45, .24, .20), (-.35, 0, .84), bk, g, r=.03); q = empty('phone', (-1.6, .6, 0)); box('body', (.46, .16, 1.05), (0, 0, .55), bk, q, r=.05); box('screen', (.32, .02, .30), (0, -.085, .80), sc, q, r=.01); [box('key', (.07, .02, .05), (-.11 + .11 * (i % 3), -.085, .50 - .09 * (i // 3)), bare(), q, r=.005) for i in range(12)]; rod('aerial', (.16, 0, 1.05), (.16, 0, 1.42), .025, bk, q); l = empty('laptop', (.5, .6, 0)); box('base', (1.35, .95, .08), (0, 0, .05), bk, l, r=.02); s = empty('lid', (0, .46, .09), l); box('lid', (1.35, .06, .92), (0, 0, .46), bk, s, r=.02); box('screen', (1.18, .02, .74), (0, -.035, .48), sc, s, r=.01); s.rotation_euler[0] = -.25; c = S.car('saloon_ev', 0, .6, 0, ride=False, z=0); c['root'].scale = (.86,) * 3; m = [principled(f'cell{i}', color=x, rough=.3, coat=1., metal=.3) for i, x in enumerate(('#2f8fc4', '#3f9a5a', '#d9643a'))]; C_ = []
    for i in range(72): e = empty('cell', (0, 0, 30)); lathe('cell', [(0, .34), (.05, .34), (.05, .30), (.085, .30), (.085, 0), (0, 0)], m[i % 3], parent=e, n=16); C_.append((e, ((-3.6, .6, .5), (-1.6, .6, .6), (.5, .6, .2))[i % 3], .8 + .08 * i if i < 12 else b + .07 * i))
    def f(t):
        c['root'].location.x = 12 - 8.2 * ramp(t, S.cue[3] - .4, S.cue[3] + .9); [setattr(w.rotation_euler, 'y', c['root'].location.x / .38) for w in c['wheels']]
        for i, (e, p, a) in enumerate(C_):
            u = (t - a) / 1.0
            if i < 12: v = min(1, max(0, u)); e.location = (p[0] - .35 + .2 * (i // 3), -.35, .02 + 1.0 * math.sin(math.pi * v)) if u > 0 else (0, 0, 30); e.hide_render = t > b
            else: v = min(1, max(0, u)); e.hide_render = u < 0 or u > 1; e.location = lerp(p, (3.6, .6, .9), v); e.location.z += 1.7 * math.sin(math.pi * v); e.rotation_euler = (6 * v, 4 * v, 0)
    S.every(f); S.cam((-2.2, -8.2, 2.1), (1.2, -7.6, 1.9), look=(-1.6, .4, .7), look2=(1.4, .4, .7), lens=44, stop=6)
@scene
def choke(S):
    k = 1.6; S.set('white', pos=lambda t: 1.0 * min(t, k) + (1 - math.exp(-3 * max(0, t - k))) / 3); [S.car('saloon_ev', 6 - i * 4.7, 0) for i in range(6)]; robots(S, (-5.4, -3.9, -2.4, -.9, .6, 2.1, 3.6, 5.1), rate=.8); m = principled('warn', color='#ff5a3a', emit='#ff3a20', glow=0.); lathe('beacon', [(0, .26), (.12, .22), (.15, .05), (.15, 0)], m, (0, 2.5, 2.55), n=24); p = figure((9.5, -2.0, -.7), 'rosa', '#dfe6ea', '#33506e', 'hard', '#e8c23a', size=1.05); walk(S, p, lambda t: (9.5 - 8.2 * ramp(t, S.cue[1] - .8, S.cue[1] + 1.2), -2.0, -math.pi / 2 + .9 * ramp(t, S.cue[1] + 1.2, S.cue[1] + 1.6)))
    def f(t): m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 9. * (t > k and math.sin(9 * t) > 0); p['right'].rotation_euler[0] = -2.4 * ramp(t, S.cue[1] + 1.4, S.cue[1] + 1.8)
    S.every(f); S.cam((-2.6, -9.6, 2.5), (1.0, -8.6, 2.2), look=(-.6, .4, 1.1), look2=(.4, .2, 1.05), lens=44, stop=7)
@scene
def handshake(S):
    S.set('andon', .45); [S.car('lada', 7 - i * 5.0, .25, color='#8c2f3a', print_as='lada_red') for i in range(5)]; a = figure((-.62, -1.9, -.7), 'boss', '#3a3f46', '#2b2f36', None, tie='#234f73', rot=math.pi / 2, size=1.08); b = figure((.62, -1.9, -.7), 'ken', '#4a5a6b', '#33424d', None, tie='#b8322a', rot=-math.pi / 2, size=1.05)
    S.every(lambda t: [(setattr(p['right'], 'rotation_euler', (-1.05 + .10 * math.sin(7 * t) * (t < 4), 0, -.12)), setattr(p['head'], 'rotation_euler', (.10 * max(0, math.sin(2.2 * t + i)), 0, 0))) for i, p in enumerate((a, b))]); S.cam((-1.6, -7.8, 1.9), (.8, -7.0, 1.8), look=(0, -1.0, .75), lens=44, stop=5)
@scene
def bet(S):
    S.set('white', 0, line=False); p = figure((-2.6, .1, -.7), 'ken', '#dfe6ea', '#33506e', None, tie='#b8322a', size=1.06, rot=.35); e = empty('cell', (-1.0, 0, -.7)); m = principled('phone cell', color='#2f8fc4', rough=.3, coat=1., metal=.3); box('cell', (.95, .34, 1.25), (0, 0, .64), m, e, r=.06); [box('pole', (.16, .16, .08), (x, 0, 1.30), brass(), e, r=.01) for x in (-.22, .22)]; S.label('plus', (0, -.18, .75), .55, parent=e, thick=0); c = S.car('nano', 9, .2, 0, ride=False, z=-.7); K = [figure((3.6 + i * 1.0, 1.4 + .3 * (i % 2), -.7), f, '#3a3f46', '#2b2f36', None, tie=t_, size=1.0, rot=-.6) for i, (f, t_) in enumerate((('boss', '#2f5f4a'), ('clerk', '#7a2f2a'), ('tom', '#33506e')))]; k = S.cue[1] + 1.0
    def f(t): c['root'].location.x = 9 - 7.6 * ramp(t, S.cue[1] - .4, S.cue[1] + 1.0); [setattr(w.rotation_euler, 'y', c['root'].location.x / c['r']) for w in c['wheels']]; p['right'].rotation_euler[0] = -1.3; p['head'].rotation_euler[2] = .5 * math.sin(1.2 * t); [(setattr(q['head'], 'rotation_euler', (0, 0, .5 * math.sin(6.5 * t + i) * ramp(t, S.cue[2] - .4, S.cue[2]))), setattr(q['right'], 'rotation_euler', (-2.6 * ramp(t, S.cue[2], S.cue[2] + .5), .4, 0))) for i, q in enumerate(K)]
    S.every(f); S.cam((-1.8, -8.2, 1.7), (1.2, -7.8, 1.6), look=(-.8, 0, .5), look2=(.9, 0, .5), lens=44, stop=6)
@scene
def stop20(S):
    k = S.cue[1] - .3; S.set('white', pos=lambda t: 1.1 * (min(t, k) + (1 - math.exp(-3.5 * max(0, t - k))) / 3.5)); [S.car(('saloon_ev', 'suv', 'city_ev', 'diesel')[i % 4], 8 - i * 5.0, .05) for i in range(7)]; W = [S.worker(x, 2.05, i=i, act='turn', era='japan') for i, x in enumerate((-4.2, -1.0, 2.2, 5.0))]
    def f(t):
        d = 1 - .8 * ramp(t, k + .6, k + 2.6); [setattr(l.data, 'energy', e * d) for l, e in zip(S.lights, (470, 280, 165))]; S.world.inputs[1].default_value = .74 * (1 - .72 * ramp(t, k + .6, k + 2.6))
        for i, w in enumerate(W): u = max(0, t - k - .8 - .25 * i); w['act'] = 'turn' if t < k else 'still'; w['root'].location.x = (-4.2, -1.0, 2.2, 5.0)[i] + 1.7 * u; w['root'].rotation_euler[2] = 1.5 * ramp(t, k + .5 + .25 * i, k + .9 + .25 * i); w['root'].location.z = -.7 + .06 * abs(math.sin(8 * u))
    S.every(f); S.cam((-2.4, -9.0, 2.3), (.8, -8.0, 2.0), look=(-.4, 0, 1.0), look2=(.2, 0, .95), lens=44, stop=6)
@scene
def longcord(S): B_['longline'](S); r = rope((3.0, .2, 5.2), 2.6); r.rotation_euler[2] = .3; L = spot((2.0, -5.5, 5.5), (3.0, .2, 2.4), 0, .4); S.every(lambda t: (setattr(r.rotation_euler, 'y', .05 * math.sin(1.3 * t)), setattr(L, 'energy', 800 * ramp(t, S.cue[0] + 1.6, S.cue[0] + 2.8))))
