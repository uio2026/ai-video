"""Toy scenes for chapters 8 to 14."""
from scene import *
from scenes_a import hills, house, ask, field, SC as A
SC = {}
def scene(f): SC[f.__name__] = f; return f
def spot(at, to, power, size=.6, color=(1, .95, .85)): L = bpy.data.lights.new('spot', 'SPOT'); L.energy = power; L.spot_size = size; L.color = color; o = bpy.data.objects.new('spot', L); bpy.context.collection.objects.link(o); o.location = at; o.rotation_euler = (Vector(to) - Vector(at)).to_track_quat('-Z', 'Y').to_euler(); return L
def walk(S, p, path, step=1.6):
    """Walk a figure along path(t) -> (x, y, heading), hopping as tin figures do."""
    def f(t): x, y, h = path(t); a, b, _ = path(t - .05); v = min(1, math.hypot(x - a, y - b) / .03); p['root'].location.x, p['root'].location.y = x, y; p['root'].rotation_euler[2] = h; p['root'].location.z = p['z'] + .07 * v * abs(math.sin(TAU * step * t)); p['body'].rotation_euler[1] = .06 * v * math.sin(TAU * step * t)
    p['z'] = p['root'].location.z; S.every(f)


# ------------------------------------------------------------------ 8 small cars
@scene
def green(S):
    S.set('olive', 0, line=False, light=1.1); a = S.car('beetle', -.4, .3, -.3, ride=False, z=-.7, color='#5b6640', print_as='beetle_army'); [S.worker(x, y, i=i, act='turn', face='joe', shirt='#7a7a52', trousers='#6b6b48', hat='officer' if i == 0 else 'cap', hat_color='#5b5c3c', rot=r) for i, (x, y, r) in enumerate(((2.6, .2, -.9), (-2.9, .6, .9)))]; bk = paint('bucket', '#8d9396', metal=.8); lathe('bucket', [(0, 0), (.16, 0), (.21, .34), (.19, .34), (.15, .03)], bk, (1.7, -1.0, -.7), n=28); [box('rubble', (S.rnd.uniform(.2, .6),) * 3, (S.rnd.uniform(-7, 7), S.rnd.uniform(3.2, 4.8), -.55), paint('rubble' + str(i % 2), ('#8a7a66', '#77706a')[i % 2], metal=.05), r=.03, rot=(S.rnd.random(), S.rnd.random(), S.rnd.random())) for i in range(26)]; S.cam((-2.6, -7.2, 1.7), (-.6, -6.6, 1.5), look=(-.2, .2, .35), lens=48, stop=4.5)
@scene
def nobody(S):
    S.set('olive', 0, line=False, light=1.05); S.car('beetle', 0, .4, -.3, ride=False, z=-.7); S.label('freegift', (1.9, -.75, -.22), 1.35, rot=(-.14, 0, -.2)); K = [('boss', '#3a3f46', 'bowler', '#1f1d1c', '#7a2f2a'), ('clerk', '#5a4a3c', 'fedora', '#4a3a2c', '#33506e'), ('tom', '#33424d', 'fedora', '#2a2f33', '#b8322a')]
    for i, (fc, sh, h, hc, ti) in enumerate(K):
        p = figure((0, 0, -.7), fc, sh, '#2b2f36', h, hc, tie=ti, size=1.02); x0 = -2.9 + i * 1.25; g = S.D * .52 + i * .45
        walk(S, p, lambda t, x0=x0, g=g, i=i: (x0 - max(0, t - g) * 1.5, -1.5 - .25 * (i % 2), math.pi - .25 + (-math.pi * .5 - .0) * ramp(t, g - .3, g + .15) + .25)); S.every(lambda t, p=p, i=i, g=g: (setattr(p['head'], 'rotation_euler', (.1, 0, .38 * math.sin(4.2 * (t - g + 1.6)) * (g - 1.8 < t < g - .2))), setattr(p['right'], 'rotation_euler', (-1.5 * (t < g) * ramp(t, .6 + i * .5, 1.2 + i * .5), 0, -.4))))
    S.cam((1.4, -8.0, 2.0), (-.4, -7.4, 1.8), look=(-.2, 0, .5), lens=46, stop=5.5)
@scene
def dime(S):
    S.set('olive', 0, line=False, light=1.0); box('table', (9, 4, .2), (0, .5, -.1), paint('table green', '#3f5a48', metal=.1), r=.03); S.car('beetle', -1.2, .5, -.4, ride=False, z=.0); e = empty('dime', (0, 0, 0)); lathe('coin', [(0, .04), (.34, .04), (.36, .03), (.36, -.03), (.34, -.04), (0, -.04)], bare(), axis='Y', parent=e, n=60); s = S.label('dime', (0, -.055, 0), .44, parent=e, thick=0); t0 = S.cue[2]
    def f(t): u = max(0, t - .8); k = min(1, u / 2.2); e.location = (1.3, -.5, .37); e.rotation_euler[2] = 17 * (1 - out(k)) ** 1 * 1.0 + .25; e.rotation_euler[0] = -1.45 * ramp(t, t0 + .5, t0 + 1.1); e.location.z = .37 - .33 * ramp(t, t0 + .5, t0 + 1.1)
    S.every(f); S.cam((-.6, -6.2, 2.1), (.5, -5.2, 1.8), look=(.0, 0, .55), look2=(.3, 0, .5), lens=46, stop=4)
@scene
def overtakes(S):
    S.set('jet', 0); a = S.car('model_t', 0, .55, 0, ride=False, z=.01); b = S.car('beetle', 0, -.62, 0, ride=False, z=.01); k = S.cue[1] + 2.4; S.roll(a, lambda t: (-1.2 + .55 * t - .5 * ramp(t, k, S.D), .55, 0)); S.roll(b, lambda t: (-5.4 + .55 * t + 5.6 * ramp(t, .4, k + 1.4), -.62, 0)); S.hang('counter_t', (-2.4, 1.6, 2.75), 2.5); S.hang('counter_b', (2.4, 1.6, 2.75), 2.5, drop=k); S.every(lambda t: (setattr(S.camera.location, 'x', -1.6 + .5 * t), setattr(S.look.location, 'x', -.9 + .52 * t))); S.cam((0, -9.4, 2.0), look=(0, 0, 1.35), lens=44, stop=7); S.fns.append(S.fns.pop(-2))
@scene
def think_small(S):
    S.set('white', 0, line=False, wall=False, light=1.25); S.world.inputs[1].default_value = 1.; pg = principled('page', color='#f7f6f1', rough=.75); box('page', (60, .1, 40), (0, 4, 8), pg, r=0); box('page', (60, 30, .1), (0, 0, -.05), pg, r=0); c = S.car('beetle', -2.9, 1.4, -.5, ride=False, color='#e9e4da', print_as='beetle_white'); c['root'].scale = (.52,) * 3; c['root'].location.z = 0; S.label('thinksmall', (1.9, 1.2, .42), 2.2, thick=0, metal=0, worn=0); S.cam((.2, -10.5, 1.9), (.0, -9.4, 1.9), look=(0, 0, 1.75), lens=46, stop=9)
@scene
def eggs(S):
    hills(S); f_ = paint('soil', '#7a5636', metal=.04, worn=.1); [lathe('furrow', [(.20, -34), (.20, 34)], f_, (0, 0, .02), 'X', 12) for _ in ()]; V, F, n, m = [], [], 330, 2
    for i in range(n + 1): x = -14 + 46 * i / n; z = .20 + .16 * math.sin(x * 4.2); V += [(x, -4.5, z), (x, 2.4, z)]
    F = [(i * 2, i * 2 + 2, i * 2 + 3, i * 2 + 1) for i in range(n)]; obj('field', V, F, f_); c = S.car('twocv', 0, -.6, 0, ride=False); E = principled('egg', color='#e9cfa8', rough=.35, coat=.4); bk = paint('basket', '#a8783f', metal=.1); q = empty('basket', (.0, 0, 0), c['root']); lathe('basket', [(0, 0), (.30, 0), (.38, .24), (.35, .24), (.28, .03)], bk, parent=q, n=30); eg = [ball('egg', .095, E, (.17 * math.cos(a) * (a > 0), .17 * math.sin(a), .20), q, (1, 1, 1.3), 18) for a in (0, 1, 2.1, 3.2, 4.2, 5.3)]
    def f(t):
        x = -4.4 + 1.05 * t; zz = lambda q_: .20 + .16 * math.sin(q_ * 4.2); a, b = zz(x - 1.2), zz(x + 1.3); c['root'].location = (x, -.6, (a + b) / 2 + .02); c['root'].rotation_euler[1] = -math.atan2(b - a, 2.5) * .55
        for w, dx in zip(c['wheels'], (-1.2, -1.2, 1.3, 1.3)): w.rotation_euler[1] = (x + 4.4) / c['r']; w.location.z = c['r'] + (zz(x + dx) - (a + b) / 2) * .8
        q.location = (-.30, 0, 1.70 + .02 * math.sin(3 * t)); q.rotation_euler = (0, -c['root'].rotation_euler[1], 0); S.camera.location.x = x + 1.2; S.look.location.x = x + .2
    S.cam((0, -7.0, 1.9), look=(0, 0, .85), lens=44, stop=5.5); S.every(f)
@scene
def queue(S):
    S.set('grey', 0, line=False, light=1.3); S.car('trabant', 3.3, .3, math.pi + .3, ride=False, z=-.7); P_ = []
    for i in range(7): k = [('joe', '#6b5a45', '#4a4036', 'cap', '#4c4a40'), ('anna', '#7a4f5d', '#5b3a46', 'beret', '#4f8f74'), ('boss', '#5a6b5a', '#3a3f36', 'fedora', '#3a3632'), ('rosa', '#4f7f86', '#33506e', None, '#000000'), ('tom', '#8a7a5a', '#3f3a36', 'cap', '#5b5146'), ('clerk', '#5a6b7a', '#3a4654', None, '#000000'), ('mei', '#b8705a', '#5b3a36', 'beret', '#b8322a')][i]; p = figure((1.2 - i * .95, -.2, -.7), k[0], k[1], k[2], k[3], k[4], rot=math.pi / 2, skirt=i in (1, 3, 6), size=.98 - .30 * (i == 6)); P_.append(p); S.every(lambda t, p=p, i=i: (setattr(p['head'], 'rotation_euler', (.25 * (math.sin(.6 * t + i) > .5), 0, .35 * math.sin(.7 * t + i * 1.3))), setattr(p['root'].location, 'x', 1.2 - i * .95 + .0)))
    S.cam((-4.6, -7.6, 1.6), (.2, -7.2, 1.5), look=(-3.0, 0, .35), look2=(.4, 0, .35), lens=46, stop=5.5)
@scene
def mini_x(S):
    S.set('jet', 0); c = S.car('mini', 0, 0, 0, ride=False); body = [o for o in c['root'].children if o.name.startswith(('body', 'end', 'grille', 'bumper', 'lamp', 'key'))]; e = empty('engine', (.86, 0, .40), c['root']); o = box('block', (.62, .30, .26), (0, 0, .10), paint('block', '#3f7d5a', metal=.5), e, r=.02); g = box('gearbox', (.70, .34, .14), (0, 0, -.10), paint('gearbox', '#d9a03a', metal=.5), e, r=.02); [lathe('pot', [(0, .10), (.05, .10), (.05, 0)], bare(), (-.21 + .14 * i, 0, .23), parent=e, n=16) for i in range(4)]; P_ = [figure((-.72 + .52 * i, y, .24), k, sh, '#33506e', None, sit=True, base=False, size=.50, rot=math.pi / 2) for i, y, k, sh in ((0, .22, 'joe', '#8fa9bd'), (0, -.22, 'mei', '#c9643a'), (1, .22, 'tom', '#d9cdb4'), (1, -.22, 'anna', '#6d4a72'))]
    for p in P_: p['root'].parent = c['root']
    a = S.cue[0] + .2; b = S.cue[1]
    def f(t):
        u = ramp(t, a, a + 1.2) * (1 - ramp(t, S.D - 1.0, S.D - .2)); 
        for q in body: q.location.z = q.get('z0', 0) + 1.55 * u
        e.rotation_euler[2] = math.pi / 2 * ramp(t, a + 1.3, a + 2.2); g.location.x = .9 * (1 - ramp(t, a + 2.3, a + 3.1)); g.location.z = -.10
    for q in body: q['z0'] = q.location.z
    S.every(f); S.cam((2.4, -5.6, 2.2), (-.4, -5.4, 1.9), look=(.1, 0, .95), lens=42, stop=6)
@scene
def asksmall(S): ask(S, 'jet', ('mini', 'fiat500', 'beetle', 'twocv'), 2, gap=4.4)


# ------------------------------------------------------------------ 9 fins
@scene
def grow(S):
    """Every year the fins have to be a little higher."""
    S.set('jet', 0); n = 5; cues = [.2, S.cue[1], S.cue[2], S.cue[3], S.cue[4]]; import build_cars as B; C_ = []
    for i in range(n):
        spec = dict(B.CARS['fin59']); k = (0, .35, .75, 1.5, 3.4)[i]; a, b, z, y = spec['fins']; B.CARS['tmp'] = dict(spec, fins=(a, b, .92 + .50 * k, y)); c = S.car('tmp', 0, 0, .0, ride=False, color=('#4f9fae', '#e0b84a', '#7fb08a', '#c9643a', '#d9577f')[i], print_as=f'fin_{i}'); C_.append(c)
    def f(t):
        for i, c in enumerate(C_): u = ramp(t, cues[i] - .15, cues[i] + .75); v = ramp(t, cues[i + 1] - .15, cues[i + 1] + .75) if i < n - 1 else 0; c['root'].location.x = 11.5 * (1 - u) * -1 + 11.5 * v; c['root'].hide_render = False; [setattr(w.rotation_euler, 'y', c['root'].location.x / c['r']) for w in c['wheels']]
        g = ramp(t, cues[4], cues[4] + 2.0); S.camera.location = lerp((-2.2, -8.6, 1.9), (-3.4, -10.6, 2.6), g); S.look.location = lerp((-.6, 0, .9), (-1.0, 0, 1.65), g)
    S.cam((-2.2, -8.6, 1.9), look=(-.6, 0, .9), lens=46, stop=6); S.every(f); [S.worker(x, 2.4, i=i, act='point' if i else 'wave') for i, x in enumerate((-4.6, 4.4))]
@scene
def useless(S):
    S.set('jet', 0); e = empty('turn', (0, 0, .02)); lathe('table', [(0, .10), (3.1, .10), (3.2, .04), (3.2, 0)], paint('turntable', '#f7f1e2', metal=.3), parent=e, n=90); c = S.car('fin59', 0, 0, 0, ride=False); c['root'].parent = e; c['root'].location.z = .11; S.every(lambda t: setattr(e, 'rotation_euler', (0, 0, .9 + .30 * t))); [ball('bulb', .06, principled('bulb', color='#fff2c8', emit='#ffd98a', glow=4.), (3.05 * math.cos(a), 3.05 * math.sin(a), .10), e, n=10) for a in [i * TAU / 36 for i in range(36)]]; S.cam((0, -10.0, 2.6), (0, -9.0, 2.2), look=(0, 0, .85), lens=46, stop=7)
def turtle_head(root):
    """A shell, a head and a smile for the Utopian Turtletop."""
    sh = paint('shell', '#4f6b2f'); [ball('scute', .30, sh, (x, y, z), root, (1.15, 1, .22), 6) for x, y, z in ((0, 0, 1.76), (-.72, 0, 1.64), (.72, 0, 1.63), (-.36, .50, 1.56), (.36, .50, 1.56), (-.36, -.50, 1.56), (.36, -.50, 1.56), (-1.32, 0, 1.34), (1.30, 0, 1.32))]; h = empty('head', (1.84, 0, .74), root); sk = paint('turtle skin', '#8fae5a'); tube('neck', [(-.1, 0, 0), (.25, 0, .10), (.46, 0, .30)], .15, sk, h); ball('head', .24, sk, (.60, 0, .42), h, (1.25, .9, .85)); [ball('eye', .075, principled('white eye', color='#fbfbf8'), (.70, s * .19, .50), h, n=14) for s in (1, -1)]; [ball('pupil', .038, principled('eye', color='#0c0a09'), (.735, s * .235, .50), h, n=10) for s in (1, -1)]; tube('smile', [(.86, -.10, .34), (.90, 0, .32), (.86, .10, .34)], .014, principled('eye', color='#0c0a09'), h)
    return h
@scene
def poet(S):
    S.set('jet', 0); a, b, c_ = S.cue[0] + .7, S.cue[1] + 1.6, S.cue[2] + .6 if S.cue[2] < S.D else S.D * .62; w = S.car('whale', 0, 0, 0, ride=False); t_ = S.car('turtle', 0, 0, 0, ride=False); fl = paint('fluke', '#3f7199'); [obj('fluke', [(-2.45, 0, .74), (-2.95, s * .20, .98), (-3.35, s * .95, 1.12), (-2.95, s * .55, .84)], [(0, 1, 2, 3) if s > 0 else (3, 2, 1, 0)], fl, parent=w['root'], smooth=False).modifiers.new('t', 'SOLIDIFY').__setattr__('thickness', .06) for s in (1, -1)]; tube('smile', [(2.44, -.58, .74), (2.1, -.86, .60), (1.4, -.97, .60)], .025, principled('mouth', color='#e9f0f2'), w['root']); [ball('eye', .10, principled('white eye', color='#fbfbf8', rough=.1, coat=1.), (1.62, s * .93, 1.02), w['root'], (1, .5, 1.1), 18) for s in (1, -1)]; [ball('pupil', .052, principled('eye', color='#0c0a09', rough=.05), (1.67, s * .985, 1.02), w['root'], (1, .5, 1), 14) for s in (1, -1)]; W = [ball('drop', .05, principled('water', color='#bfe6f2', rough=.05, coat=1.), n=10) for _ in range(40)]
    h = turtle_head(t_['root'])
    S.hang('whale', (0, 1.5, 3.05), 3.3, drop=a); S.hang('mongoose', (-3.1, 1.6, 2.35), 2.5, drop=b); S.hang('turtle', (0, 1.4, 2.98), 3.3, drop=c_)
    def f(t):
        u, v = ramp(t, a - .3, a + .7), ramp(t, c_ - .5, c_ + .2); w['root'].location.x = -11 * (1 - u) + 12 * v; t_['root'].location.x = -11 * (1 - ramp(t, c_ - .2, c_ + .9)); h.rotation_euler = (0, .10 * math.sin(3 * t), .35 * math.sin(1.4 * t))
        for i, o in enumerate(W): q = (t * 1.1 + i / 40) % 1; an = i * 2.4; o.location = (w['root'].location.x + .55 + .5 * q * math.cos(an), .5 * q * math.sin(an), 1.72 + 2.2 * q - 2.0 * q * q); o.hide_render = u < .5 or v > .9
        [setattr(q.rotation_euler, 'y', w['root'].location.x / .36) for q in w['wheels']]; [setattr(q.rotation_euler, 'y', t_['root'].location.x / .36) for q in t_['wheels']]
    S.every(f)
    for q in bpy.data.objects:
        if q.name.startswith('hang') and abs(q.location.x) < .1 and q.location.y > 1.45: S.every(lambda t, q=q: setattr(q.location, 'z', q.location.z + 7 * ramp(t, c_ - .7, c_ - .1)))
    S.cam((-1.2, -9.8, 2.2), (.4, -9.2, 2.1), look=(0, 0, 1.45), lens=46, stop=7)
@scene
def edsel(S):
    S.set('jet', 0); S.hang('edselname', (0, 1.4, 2.72), 2.8); c = S.car('edsel', 0, 0, 0, ride=False); k = S.cue[2] + 2.2 if S.cue[2] < S.D else S.D * .6
    def f(t): c['root'].location.x = -9 * (1 - ramp(t, 0, 1.4)); [setattr(w.rotation_euler, 'y', c['root'].location.x / c['r']) for w in c['wheels']]; c['root'].location.z = -.13 * ramp(t, k, k + .3); c['root'].rotation_euler[1] = .03 * ramp(t, k, k + .3); [setattr(w.location, 'y', (.85 if i % 2 == 0 else -.85) + (.55 if i % 2 == 0 else -.55) * ramp(t, k, k + .5)) or setattr(w.rotation_euler, 'x', (-1.2 if i % 2 == 0 else 1.2) * ramp(t, k, k + .5)) for i, w in enumerate(c['wheels'])]
    S.every(f); S.cam((2.0, -8.8, 2.0), (.6, -8.2, 1.8), look=(.0, 0, 1.25), lens=46, stop=6.5)


# ------------------------------------------------------------------ 10 the second collision, 11 the cord
@scene
def detectives(S):
    S.set('mustard', 0, line=False); h = figure((0, 0, -.7), 'ken' if False else 'clerk', '#5a6b7a', '#3a4654', None, tie='#7a2f2a', size=1.02); box('book', (.30, .10, .36), (0, -.36, -.06), paint('book', '#d9c13a', metal=.1), h['lhand'], r=.015); D_ = [figure((0, 0, -.7), f, '#6b5a45', '#4a4036', 'fedora', '#3a2f26', tie='#1d1b1a', size=1.04) for f in ('boss', 'tom')]; V = 1.15; x0 = -4.8; tn = [S.cue[-14] if False else S.D * .42, S.D * .72]
    def hx(t): s = 0; return x0 + V * (t - .55 * sum(ramp(t, a, a + .4) * 2.0 for a in tn))
    walk(S, h, lambda t: (x0 + 3.0 + .78 * t, -.6, math.pi / 2)); S.every(lambda t: (setattr(h['head'], 'rotation_euler', (0, 0, sum(-2.6 * ramp(t, a, a + .25) * (1 - ramp(t, a + 1.1, a + 1.4)) for a in tn))), setattr(h['left'], 'rotation_euler', (-.8, 0, .2))))
    for i, p in enumerate(D_): walk(S, p, lambda t, i=i: (x0 + 1.4 - i * 1.0 + .78 * t, -.3 + .35 * i, math.pi / 2)); S.every(lambda t, p=p, i=i: (setattr(p['head'], 'rotation_euler', (0, 0, sum((1.9 if i else -1.7) * ramp(t, a, a + .2) * (1 - ramp(t, a + 1.1, a + 1.4)) for a in tn))), setattr(p['right'], 'rotation_euler', (-.2, 0, 0))))
    for x in (-5, -1, 3, 7): rod('post', (x, 1.9, -.7), (x, 1.9, 2.4), .06, principled('iron', color='#1d2124', metal=.6, rough=.4)); ball('globe', .19, principled('globe', color='#ffe7b0', emit='#ffd98a', glow=3.), (x, 1.9, 2.5))
    S.every(lambda t: (setattr(S.camera.location, 'x', x0 + 2.6 + .74 * t), setattr(S.look.location, 'x', x0 + 2.2 + .76 * t))); S.cam((0, -7.2, 1.1), look=(0, 0, .55), lens=44, stop=5); S.fns.append(S.fns.pop(-2))
@scene
def flown(S):
    hills(S); j = aeroplane((0, 0, 3.0), 0, '#e9ecee', '#b8322a', 1.7); c = make('sedan55', color='#c9ced1', print_as='sedan55_white', key_on=False); c['root'].parent = j; c['root'].scale = (.40,) * 3; c['root'].location = (-.1, 0, .24); tm = S.D * .55; tk = empty('turn', (0, 0, 0))
    def f(t): u = t / S.D; back = t > tm; k = (t / tm) if not back else 1 - (t - tm) / (S.D - tm); x = -9 + 18 * k; j.location = (x, .4, 2.35 + .8 * math.sin(math.pi * k) + .05 * math.sin(3 * t)); j.rotation_euler = (.10 * math.sin(1.3 * t), -.12 * math.cos(math.pi * k) * (1 if not back else -1), 0 if not back else math.pi)
    S.every(f); S.cam((0, -10.5, 1.6), (0, -10.0, 1.9), look=(0, 0, 1.9), lens=42, stop=9)
@scene
def heaps(S):
    """Mountains of parts, and finished cars waiting to be mended."""
    S.set('mustard', .8, light=.95); M = [bare(), brass(), rubber(), paint('part', '#7a4a26')]
    for g in range(4):
        x0 = -6.3 + g * 4.2
        for i in range(60): a = S.rnd.random() * TAU; r = 1.45 * S.rnd.random() ** .6; z = -.6 + max(0, 1.75 * (1 - r / 1.45)) * S.rnd.random() ** .4; o = lathe('part', [(.05, 0), (.22, 0), (.24, .05), (.22, .10), (.05, .10)] if i % 3 else [(.16, -.06), (.30, -.06), (.30, .06), (.16, .06), (.16, -.06)], M[i % 4], (x0 + r * math.cos(a), 3.35 + .6 * r * math.sin(a), z), n=18); o.rotation_euler = (S.rnd.random() * 3, S.rnd.random() * 3, 0)
    for i in range(6): c = S.car('sedan55', 9 - i * 5.8, .1, color=('#c9ced1' if i % 2 else None), print_as='sedan55_white' if i % 2 else None)
    [S.worker(x, 1.85, i=i, act='turn', rate=2.4) for i, x in enumerate((-3.6, .4, 4.4))]; S.cam((-2.8, -9.2, 3.0), (1.6, -8.4, 2.6), look=(-.8, .8, 1.0), look2=(.6, .8, 1.0), lens=44, stop=7)
@scene
def kanban(S):
    S.set('andon', 0); k = S.cue[2] if S.cue[2] < S.D else S.D * .5; C_ = []
    for i, x in enumerate((-3.4, 0, 3.4)):
        w = S.worker(x, 1.85, i=i, act='still', era='japan'); e = empty('tray', (x, -.1, 0)); box('tray', (1.3, .9, .08), (0, 0, .05), paint('tray', '#4f8f74'), e, r=.02); p = lathe('part', [(.08, 0), (.34, 0), (.36, .08), (.34, .16), (.08, .16)], (bare(), brass(), bare())[i], (0, 0, .10), parent=e, n=30); C_.append((w, e, p))
    K = [S.label('kanban', (0, 0, 0), .86, metal=0, worn=0, rot=(-.22, 0, 0)) for _ in range(2)]
    def f(t):
        T_ = 3.2; u = max(0, t - 1.0) / T_; n = math.floor(u); w = u - n
        for i, q in enumerate(K): a, b = (3.4 - 3.4 * i, 0 - 3.4 * i); s = ramp(w, .02 + .22 * i, .20 + .22 * i); q.location = (a + (b - a) * s, -.85, .55 + .6 * math.sin(math.pi * s))
        for i, (wk, e, p) in enumerate(C_):
            s = ramp(w, .50 + .18 * (1 - min(i, 1)), .70 + .18 * (1 - min(i, 1))) if i < 2 else 0; p.location = (3.4 * s, 0, .10 + .7 * math.sin(math.pi * s)); wk['right'].rotation_euler[0] = -.9 * (0 < s < 1) - .15; wk['left'].rotation_euler[0] = -.7 * (0 < s < 1) - .15; wk['head'].rotation_euler = (.3 * (0 < s < 1), 0, -.4 if i == 0 else .3)
    S.every(f); S.cam((2.4, -7.8, 2.1), (-1.0, -7.2, 1.9), look=(.4, 0, .85), look2=(-.3, 0, .85), lens=44, stop=6)
def board(S, x, z, w, state, y=2.6):
    """The lights above the line. state(t) says whether something is wrong."""
    e = empty('board', (x, y, z)); box('board', (w, .14, .95), (0, .08, 0), principled('board', color='#15201c', rough=.4, coat=1.), e, r=.03); M = []
    for i in range(5): m = principled(f'light {len(bpy.data.materials)}', color='#0f1512', emit='#3fe08a', glow=2.2, rough=.2); box('light', (w / 5 * .72, .04, .56), (-w / 2 + w / 5 * (i + .5), -.01, 0), m, e, r=.03); M.append(m)
    def f(t):
        for i, m in enumerate(M): b = m.node_tree.nodes['Principled BSDF']; bad = state(t) and i == 2; b.inputs['Emission Color'].default_value = (*lin('#ffb020' if state(t) == 1 and i == 2 else '#ff3020' if bad else '#2fd07a'), 1); b.inputs['Emission Strength'].default_value = (4.5 * (math.sin(9 * t) > -.2)) if bad else .8
    S.every(f); return e
@scene
def andon(S):
    a = S.cue[1] - .1; b = S.cue[2] - .2; stop = S.cue[4] + 1.5 if S.cue[4] < S.D else S.D - 2; S.set('andon', pos=lambda t: .62 * min(t, stop) + .62 * (1 - math.exp(-5 * max(0, t - stop))) / 5); board(S, 0, 3.05, 5.2, lambda t: 0 if t < b else 1 if t < stop else 2); [S.car(('corolla', 'civic')[i % 2], 5.6 - i * 5.0, .1) for i in range(6)]; r = rope((1.35, 1.35, 4.9), 2.45); p = S.worker(1.35, 1.95, i=1, act='still', era='japan'); q = S.worker(-1.2, 1.95, i=0, act='turn', era='japan')
    def f(t): u = ramp(t, a, a + .5) * (1 - ramp(t, b + .6, b + 1.0)); p['right'].rotation_euler[0] = -2.75 * u - .1; r.location.z = 4.9 - .16 * ramp(t, b, b + .12) * (1 - ramp(t, b + .3, b + .6)); r.rotation_euler[0] = .03 * math.sin(2 * t); p['head'].rotation_euler[2] = -.3; h = ramp(t, b + 1.0, b + 2.4); q['root'].location.x = -1.2 + 1.75 * h
    S.every(f); S.cam((-1.4, -8.4, 2.3), (.6, -7.6, 2.2), look=(.4, .5, 1.45), look2=(.6, .5, 1.5), lens=44, stop=6)
@scene
def fewerstops(S):
    st = [(.9, 1.5), (3.1, 1.3), (5.2, 1.1), (7.4, .8), (10.2, .5)]
    def pos(t): return .95 * (t - sum(min(max(0, t - a), d) for a, d in st))
    S.set('andon', pos=pos); board(S, 0, 3.05, 5.2, lambda t: 2 if any(a - .1 < t < a + d for a, d in st) else 0); [S.car(('corolla', 'civic')[i % 2], 5 - i * 4.8, .1) for i in range(8)]; W = [S.worker(x, 1.95, i=i, act='turn', era='japan') for i, x in enumerate((-3.6, 0, 3.6))]; S.cam((2.6, -9.0, 2.3), (-1.4, -8.2, 2.2), look=(.6, .5, 1.35), look2=(-.2, .5, 1.4), lens=44, stop=6)
@scene
def lordstown(S):
    S.set('mustard', 3.1); [S.car('corvair', 14 - i * 4.9, .1, loop=39.2) for i in range(8)]; [S.worker(x, 1.9, i=i, act='hammer', rate=3.6) for i, x in enumerate((-4.6, -1.6, 1.4, 4.4))]; S.hang('s36', (0, 2.4, 2.75), 1.9, swing=.10); S.every(lambda t: (setattr(S.camera.location, 'z', S.camera.location.z + .02 * math.sin(47 * t)))); S.cam((-2.2, -8.8, 2.2), (.6, -8.0, 2.0), look=(-.2, 0, 1.05), lens=44, stop=6); S.fns.append(S.fns.pop(-2))
@scene
def imports(S):
    S.set('mustard', 0, line=False); wt = paint('water', '#2f6f8f', metal=.5, worn=.1); box('sea', (40, 9, .1), (0, -.5, -.66), wt, r=0); sh = empty('ship', (0, 0, 0)); hu = paint('hull', '#33424d'); V = [(-4.6, -1.1, -.7), (3.9, -1.1, -.7), (5.2, 0, -.7), (3.9, 1.1, -.7), (-4.6, 1.1, -.7), (-4.8, -1.3, .25), (4.3, -1.3, .25), (5.9, 0, .25), (4.3, 1.3, .25), (-4.8, 1.3, .25)]; obj('hull', V, [(0, 5, 6, 1), (1, 6, 7, 2), (2, 7, 8, 3), (3, 8, 9, 4), (4, 9, 5, 0), (5, 9, 8, 7, 6)], hu, parent=sh, smooth=False); box('stripe', (9.0, 2.64, .08), (-.25, 0, .16), paint('stripe r', '#b8322a'), sh, r=.01); box('bridge', (1.0, 1.9, 1.2), (-4.1, 0, .85), paint('white bridge', '#f3efe4'), sh, r=.04); C_ = []
    for i in range(10): c = make(('civic', 'corolla')[i % 2], color=None, key_on=False); c['root'].parent = sh; c['root'].scale = (.40,) * 3; c['root'].location = (3.6 - (i // 2) * 1.55, -.52 + 1.04 * (i % 2), .26); C_.append(c)
    S.hang('imp70', (-2.6, 2.6, 2.75), 2.2, drop=.2); S.hang('imp80', (2.6, 2.6, 2.75), 2.2, drop=S.cue[1] - .1); S.every(lambda t: (setattr(sh, 'location', (-5.4 + .62 * t, 0, .04 * math.sin(1.5 * t))), setattr(sh, 'rotation_euler', (.02 * math.sin(1.2 * t), .012 * math.sin(1.5 * t), 0)))); S.cam((-1.4, -10.4, 2.4), (.8, -9.6, 2.2), look=(-.4, 0, 1.0), look2=(.4, 0, 1.05), lens=44, stop=7)
@scene
def nummi(S):
    S.set('andon', .6); board(S, -2.6, 3.0, 4.2, lambda t: 0); [S.car('corolla', 8 - i * 5.0, .1) for i in range(6)]; [S.worker(x, 1.95, i=i, act='turn') for i, x in enumerate((-4.6, -2.0, .8))]; r = rope((2.6, -.4, 5.4 + 3), 2.5); S.every(lambda t: (setattr(r.location, 'z', 5.0 + 3.5 * (1 - spring(t - (S.cue[5] - .2 if S.cue[5] < S.D else 1), 1.1, 3.2)) if t > (S.cue[5] - .2 if S.cue[5] < S.D else 1) else 9), setattr(r, 'rotation_euler', (0, .05 * math.sin(1.8 * t), .2)))); S.cam((-2.0, -8.8, 2.2), (1.4, -7.6, 2.1), look=(-.6, .4, 1.3), look2=(1.4, .2, 1.4), lens=44, stop=5)
@scene
def okay(S):
    """The hand goes up, the cord comes down, the line stands still, and nothing terrible happens."""
    a = max(1.2, S.cue[1] - 1.0); S.set('andon', pos=lambda t: .7 * min(t, a + .4) + .7 * (1 - math.exp(-6 * max(0, t - a - .4))) / 6); board(S, -2.4, 3.05, 4.0, lambda t: 2 if t > a + .4 else 0); [S.car('corolla', 7.4 - i * 5.2, .15) for i in range(5)]; r = rope((1.15, 1.10, 4.95), 2.42); p = S.worker(1.15, 1.75, i=0, act='still'); W = [S.worker(x, 2.0, i=i + 1, act='turn') for i, x in enumerate((-1.6, 3.8))]
    def f(t):
        u = ramp(t, a - .9, a); p['right'].rotation_euler[0] = -.1 - 2.66 * u * (1 - ramp(t, a + 1.4, a + 1.9)); r.location.z = 4.95 - .18 * ramp(t, a + .1, a + .3) * (1 - ramp(t, a + 1.0, a + 1.4)); r.rotation_euler[1] = .03 * math.sin(2 * t); p['head'].rotation_euler = (-.32 * u * (1 - ramp(t, a + 1.2, a + 1.6)), 0, .5 * math.sin(2.4 * max(0, t - a - 1.8)) * math.exp(-.8 * max(0, t - a - 1.8)))
        for i, w in enumerate(W): w['act'] = 'turn' if t < a + .5 else 'still'; w['head'].rotation_euler[2] = (.9 if i == 0 else -.9) * ramp(t, a + .7, a + 1.0) if t > a + .5 else w['head'].rotation_euler[2]
    S.every(f); S.cam((-.8, -6.8, 2.0), (.5, -5.6, 1.9), look=(.7, .8, 1.35), look2=(.9, 1, 1.45), lens=46, stop=4)


# ------------------------------------------------------------------ 12 everywhere, 13 the bank
@scene
def pony(S):
    S.set('andon', .55); [S.car('pony', 4.2 - i * 5.2, .1) for i in range(6)]
    for i, k in enumerate(('italy', 'england', 'japan_e')): S.hang(k, (-3.0 + i * 3.0, 1.6, 2.65), 2.2, drop=S.cue[i] - .1)
    [S.worker(x, 2.1, i=i, act='turn', era='japan') for i, x in enumerate((-4.4, 4.4))]; S.cam((1.8, -9.2, 2.2), (-.8, -8.6, 2.1), look=(.2, 0, 1.35), look2=(-.1, 0, 1.4), lens=44, stop=6.5)
@scene
def longline(S):
    """A line that goes round the world."""
    S.set('night', 0, line=False, wall=False, light=3.); bpy.context.scene.world.node_tree.nodes['Background'].inputs[1].default_value = .28; R_ = 3.0; g = empty('globe', (0, 2.2, -1.9)); ball('sea', R_, paint('globe sea', '#2f6f8f', metal=.45, worn=.3), parent=g, n=96); V, F, U, n, m_ = [], [], [], 120, 60
    for j in range(m_ + 1):
        for i in range(n + 1): a, q = TAU * i / n, math.pi * j / m_; V.append((R_ * 1.002 * math.cos(a) * math.sin(q), R_ * 1.002 * math.sin(a) * math.sin(q), R_ * 1.002 * math.cos(q))); U.append((i / n, 1 - j / m_))
    obj('world', V, [(j * (n + 1) + i, (j + 1) * (n + 1) + i, (j + 1) * (n + 1) + i + 1, j * (n + 1) + i + 1) for j in range(m_) for i in range(n)], litho('world map', str(ROOT / 'build/print/world.png'), metal=.35, worn=.35), uv=U, parent=g, sharp=80)
    belt = empty('belt', (0, 2.2, -1.9)); n = 90; sl = principled('slat', color=(.36, .35, .34), metal=.9, rough=.42); B = []
    for i in range(n): a = TAU * i / n; q = empty('s', (0, 0, 0), belt); q.rotation_euler = (0, a, 0); box('slat', (.19, .74, .05), (0, 0, R_ + .10), sl, q, r=.008)
    for i in range(12): a = TAU * i / 12; q = empty('c', (0, 0, 0), belt); q.rotation_euler = (0, a, 0); c = make(('corolla', 'pony', 'civic', 'nano')[i % 4], key_on=False); c['root'].parent = q; c['root'].scale = (.34,) * 3; c['root'].location = (0, 0, R_ + .13)
    S.every(lambda t: (setattr(belt, 'rotation_euler', (.42, .20 * t, 0)), setattr(g, 'rotation_euler', (0, .0, .05 * t)))); S.cam((-1.6, -8.4, 3.4), (1.2, -7.6, 3.0), look=(0, 1.0, .45), lens=40, stop=9)
@scene
def merger(S):
    S.set('grey', 0, light=1.3); a = S.car('traction', -7, 0, 0, ride=False, z=.01); b = S.car('fin59', 7, 0, math.pi, ride=False, z=.01); S.hang('equals', (0, 1.4, 2.85), 3.0, drop=S.cue[1] - .2 if S.cue[1] < S.D else 1); k = S.cue[1] + .8 if S.cue[1] < S.D else 3
    def f(t):
        u = ramp(t, .2, k); d = .06 * math.exp(-4 * max(0, t - k)) * math.sin(30 * (t - k)) if t > k else 0; s = -1.0 * max(0, t - k - .8) * .55; a['root'].location.x = -7 + 4.72 * u + d - s * 0 + (-s); b['root'].location.x = 7 - 4.1 * u - d + (-s)
        for c, sg in ((a, 1), (b, -1)): [setattr(w.rotation_euler, 'y', sg * c['root'].location.x / c['r']) for w in c['wheels']]
        b['root'].rotation_euler[1] = -.05 * ramp(t, k + .6, k + 1.2); b['root'].location.z = .01 + .05 * ramp(t, k + .6, k + 1.2)
    S.every(f); S.cam((-.8, -10.0, 2.2), (.8, -9.4, 2.1), look=(0, 0, 1.25), look2=(.6, 0, 1.25), lens=44, stop=7)
@scene
def taller(S):
    S.set('grey', 0, light=1.35); c = S.car('corolla', 0, 0, 0, ride=False, z=.01); d = S.car('suv', 0, 0, 0, ride=False, z=.01, turn=1.6); k = S.cue[2] if S.cue[2] < S.D else S.D * .5; S.hang('truck', (2.9, 1.0, 2.75), 1.7, drop=k + .9); J = [lathe('jack', [(0, 0), (.16, 0), (.16, .02), (.05, .04), (.05, 1.), (0, 1.)], bare(), (x, y, 0), n=16) for x in (-1.2, 1.2) for y in (-.5, .5)]
    def f(t):
        u = ramp(t, k - .2, k + .7); c['root'].scale = (1 + .12 * u, 1 + .18 * u, 1 + .55 * u); c['root'].hide_render = u >= 1
        for o in (c, d):
            hide = (o is c) == (u >= .98); [setattr(q, 'hide_render', hide) for q in o['root'].children_recursive]
        d['root'].location.z = .01 + .10 * math.exp(-4 * max(0, t - k - .7)) * abs(math.sin(9 * (t - k - .7))) * (t > k + .7); [setattr(j, 'hide_render', True) for j in J]
    S.every(f); [S.worker(x, 2.2, i=i, act='point') for i, x in enumerate((-3.8, 4.4))]; S.cam((2.4, -8.8, 1.7), (.8, -8.0, 1.6), look=(.2, 0, 1.15), lens=44, stop=6)
@scene
def asksuv(S): ask(S, 'grey', ('suv',), None, light=1.35, gap=5.4); S.camera.location.z += 0
@scene
def nano(S):
    S.set('andon', .5); [S.car('nano', 5.2 - i * 3.8, .1) for i in range(8)]; S.hang('lakh', (0, 1.6, 2.35), 2.3, drop=S.cue[1] + .8 if S.cue[1] < S.D else 2); [S.worker(x, 2.1, i=i, act='turn', era='japan') for i, x in enumerate((-3.6, 3.6))]; S.cam((2.0, -8.0, 2.0), (-.6, -7.4, 1.8), look=(.2, 0, 1.05), lens=44, stop=6)
@scene
def credit_stops(S):
    k = S.cue[1]; S.set('grey', pos=lambda t: 1.1 * (min(t, k) + (1 - math.exp(-3.5 * max(0, t - k))) / 3.5), light=1.3); [S.car(('suv', 'corolla')[i % 2], 8 - i * 5.3, .1) for i in range(7)]; W = [S.worker(x, 2.05, i=i, act='turn') for i, x in enumerate((-4.2, -1.0, 2.2))]
    def f(t):
        d = 1 - .6 * ramp(t, k + .2, k + 2.4); [setattr(l.data, 'energy', e * d) for l, e in zip(S.lights, (430, 195, 150))]
        for w in W: w['act'] = 'turn' if t < k else 'still'
    S.every(f); S.cam((-2.4, -8.8, 2.3), (.6, -7.8, 2.0), look=(-.4, 0, 1.0), look2=(.1, 0, .95), lens=44, stop=6)
@scene
def jets(S):
    hills(S); J = [aeroplane((0, 0, 0), 0, '#f1f1ec', c, 1.25) for c in ('#2f6fa8', '#33506e', '#b8322a')]; cap = empty('capitol', (4.6, 3.4, 0)); w = paint('marble', '#efe9da', metal=.08); box('wing', (4.6, 1.2, 1.1), (0, 0, .55), w, cap, r=.02); [lathe('col', [(.07, 0), (.07, .95)], w, (-2.0 + i * .5, -.72, .1), parent=cap, n=14) for i in range(9)]; lathe('drum', [(.75, 1.1), (.75, 1.7), (.80, 1.72), (.78, 1.8)], w, parent=cap, n=40); lathe('dome', [(.72 * math.cos(a), 1.8 + .85 * math.sin(a)) for a in [i * math.pi / 2 / 12 for i in range(13)]], w, parent=cap, n=40); lathe('top', [(.12, 2.6), (.12, 2.9), (.02, 3.1)], w, parent=cap, n=16); k = S.cue[3] if S.cue[3] < S.D else S.D * .5
    def f(t):
        for i, j in enumerate(J): u = t - (S.cue[1] if S.cue[1] < S.D else 1) - .8 * i; x = -10.5 + 2.7 * max(0, u); g = ramp(x, -2.5, 2.2); j.location = (min(x, -10.5 + 2.7 * max(0, u) ) - 0, -.4 - .75 * i, 3.4 - 2.75 * g + .05 * math.sin(3 * t + i)); j.rotation_euler = (.05 * math.sin(2 * t + i), .14 * (0 < g < 1), 0)
    S.every(f); S.cam((-.6, -11, 1.7), (.6, -10.4, 1.7), look=(.2, 0, 1.65), look2=(.8, 0, 1.4), lens=42, stop=9)
    def pull(t): u = ease(min(1, t / (S.cue[1] + 1.9 if S.cue[1] < S.D else 5))); v = t / S.D; S.camera.location = lerp((3.9, -5.6, 1.35), (.0 + .6 * v, -10.9 + .4 * v, 1.7), u); S.look.location = lerp((4.4, 3.2, 1.75), (.3 + .5 * v, 0, 1.65 - .25 * v), u)
    S.every(pull)                                                                     # from the Capitol back to the sky the jets come out of
@scene
def rope_still(S):
    S.set('grey', 0, light=.95); S.car('corolla', -1.6, .15, 0, ride=False); r = rope((1.5, -.3, 4.9), 2.35); r.rotation_euler[2] = .2; [S.worker(x, 2.05, i=i, act='still', rot=.0) for i, x in enumerate(())]
    k = S.cue[1] if S.cue[1] < S.D else 3; x0 = -1.6
    c = [o for o in bpy.data.objects if o.name.startswith('corolla')][0]
    def f(t): c.location.x = x0 + .55 * t * 1.6; d = 1 - .55 * ramp(t, k, k + 3); [setattr(l.data, 'energy', e * d) for l, e in zip(S.lights, (330, 150, 115))]
    S.every(f); S.cam((-.8, -7.8, 2.0), (1.2, -6.2, 2.2), look=(.4, 0, 1.25), look2=(1.5, -.2, 1.75), lens=46, stop=3.5)
@scene
def headlamp(S):
    S.set('night', 0, light=2.6); k = S.cue[1] + .1; S.electric(-.7, -2.0, -.55, on=lambda t: (1. if t > k + .55 else .8 if k < t < k + .12 or k + .25 < t < k + .4 else 0.)); S.cam((-1.8, -8.6, 1.4), (-.2, -6.8, 1.2), look=(0, -1.5, .7), look2=(.1, -1.7, .55), lens=46, stop=4)
@scene
def twofaced(S):
    """On the rollers a halo; on the road, smoke."""
    S.set('grey', 0, light=1.35); c = S.car('diesel', 0, 0, 0, ride=False, z=.16); [lathe('roller', [(0, -1.0), (.13, -1.0), (.13, 1.0), (0, 1.0)], bare(), (x, 0, .06), 'Y', 24) for x in (-1.36, -1.04, 1.10, 1.42)]; h = empty('halo', (0, 0, 1.95)); tube('halo', [(.55 * math.cos(a), .34 * math.sin(a), 0) for a in [i * TAU / 16 for i in range(16)]], .035, principled('halo', color='#ffe38a', emit='#ffd75a', glow=3.), h, closed=True); h.rotation_euler = (.62, 0, 0); k = S.cue[5] - .1 if S.cue[5] < S.D else S.D * .5; T1 = S.hang('test', (-2.7, 1.2, 2.5), 1.6, drop=.1); T2 = S.hang('road', (2.7, 1.2, 2.5), 1.6, drop=k); P_ = [ball('puff', .20, principled(f'smoke{i % 3}', color=('#2b2a29', '#3a3836', '#4a4744')[i % 3], rough=.95), n=14) for i in range(46)]
    def f(t):
        r = ramp(t, k, k + .3); h.location.z = 1.95 + .04 * math.sin(3 * t) + 4 * ramp(t, k - .1, k + .3); c['root'].location.z = .16 - .15 * r; [setattr(w.rotation_euler, 'y', 8 * t) for w in c['wheels']]; c['root'].location.x = .02 * math.sin(20 * t)
        for i, o in enumerate(P_): q = (t * .55 + i / 46) % 1; b = t - q / .55; o.hide_render = b < k; an = i * 2.4; o.location = (-2.0 - 2.6 * q, .3 + .5 * q * math.sin(an), .35 + 1.5 * q ** 1.3 + .3 * q * math.cos(an)); o.scale = (.5 + 2.2 * q,) * 3
    S.every(f); S.cam((1.6, -8.6, 1.9), (-.8, -8.0, 1.8), look=(0, 0, 1.15), look2=(-.4, 0, 1.15), lens=44, stop=6.5)


# ------------------------------------------------------------------ 14 is it time?
@scene
def ev1(S):
    S.set('white', 0); e = empty('turn', (0, 0, .02)); lathe('table', [(0, .10), (2.7, .10), (2.8, .04), (2.8, 0)], paint('turntable w', '#dfe6ea', metal=.3), parent=e, n=90); c = S.car('ev1', 0, 0, 0, ride=False); c['root'].parent = e; c['root'].location.z = .11; S.every(lambda t: setattr(e, 'rotation_euler', (0, 0, -.7 + .28 * t))); S.cam((0, -9.0, 2.2), (0, -8.0, 1.9), look=(0, 0, .75), lens=46, stop=6)
@scene
def noask(S):
    S.set('night', 0, light=2.2); S.electric(-.6, -2.2, -.5); spot((-1.5, -5, 5.5), (-.6, -2.2, 0), 420, .5, (.75, .85, 1)); S.cam((-2.0, -7.8, 1.7), (-1.4, -8.6, 2.1), look=(-.3, -1.9, .4), lens=48, stop=4)
@scene
def goround(S):
    S.set('white', 0, line=False); rd = paint('road grey', '#6b757c', metal=.05, worn=.2); wh = paint('road white', '#f7f7f3', metal=.05); box('road', (40, 2.2, .04), (0, .4, -.67), rd, r=0); [box('dash', (.7, .10, .05), (-19 + i * 1.6, .4, -.665), wh, r=0) for i in range(25)]; L_ = [S.car(n, -1.0 + i * 3.7, .4, 0, ride=False, z=-.65) for i, n in enumerate(('diesel', 'sedan30', 'traction'))]; box('bypass', (26, 1.5, .03), (9.6, -2.0, -.672), rd, r=0); obj('slip', [(-6.4, .9, -.654), (-6.4, -.6, -.654), (-3.4, -2.75, -.654), (-3.0, -1.25, -.654)], [(0, 1, 2, 3)], rd, smooth=False); c = S.car('city_ev', 0, 0, 0, ride=False, z=-.65); S.hang('overtake', (-2.4, 2.2, 2.0), 2.1, drop=.2); S.hang('goround', (2.4, 2.2, 2.0), 2.1, drop=S.cue[1] + 1.6); k = S.cue[1] + 1.3
    def path(t): u = ramp(t, k, k + 1.6); x = -5.4 + .12 * t + 6.8 * max(0, t - k) * (.35 + .65 * u) * .42; y = .4 - 2.4 * u; return x, y, -.75 * math.sin(math.pi * u) * (0 < u < 1)
    S.roll(c, path); S.every(lambda t: [setattr(w.rotation_euler, 'y', .8 * t) for q in L_ for w in q['wheels']]); S.cam((-2.0, -9.6, 2.7), (1.6, -8.8, 2.4), look=(-1.2, 0, .55), look2=(1.0, 0, .55), lens=42, stop=7)
@scene
def hundreds(S): field(S, 'white', ('n253', 'n44'), 253, 40, ('#e9e4da', '#3c8c88', '#b02a2f', '#4f7f86', '#d9a03a', '#43484d'), t_gone=S.cue[1] + .3); [o.__setattr__('hide_render', True) for r in bpy.data.objects if r.name.startswith('hang') for o in r.children_recursive]
@scene
def chips(S):
    S.set('white', 0, line=False, wall=False, light=1.1); S.world.inputs[1].default_value = .9; sk = paint('sky w', '#c9dbe2', metal=.03); box('sky', (80, .1, 40), (0, 22, 8), sk, r=0); box('field', (80, 60, .1), (0, 0, -.05), paint('field grass', '#8aa66a', metal=.05), r=0); cs = ('suv', 'city_ev', 'diesel', 'saloon_ev'); T = [make(n, key_on=False) for n in cs]
    for i in range(9):
        for j in range(7):
            s = T[(i * 3 + j) % 4]['root']; x, y = -15 + i * 3.7, 2.4 + j * 2.9
            if i + j * 9 < 4: s.location = (x, y, 0); s.rotation_euler[2] = -1.2; continue
            m = {}
            def cp(o, par): n = o.copy(); bpy.context.collection.objects.link(n); n.parent = par; m[o] = n; [cp(q, n) for q in o.children]; return n
            r = cp(s, None); r.location = (x, y, 0); r.rotation_euler[2] = -1.2
    t0 = S.cue[2] + .2 if S.cue[2] < S.D else S.D * .6; f_ = empty('finger', (1.0, -4.4, 0)); sk2 = paint('finger', '#e9b48f', metal=.05, worn=.05); tube('finger', [(0, .5, -.6), (0, .15, .55), (0, -.02, 1.35)], .28, sk2, f_, n=20); ball('tip', .28, sk2, (0, -.03, 1.36), f_, (1, 1, 1.05)); ch = empty('chip', (0, 0, 1.80), f_); box('die', (.34, .34, .05), (0, 0, 0), principled('die', color='#11151a', rough=.2, coat=1.), ch, r=.01); [box('pin', (.03, .06, .015), (-.14 + q * .056, s * .19, -.01), brass(), ch, r=0) for q in range(6) for s in (1, -1)]; ch.rotation_euler[0] = .75
    def f(t): u = ramp(t, t0, t0 + .8); f_.location.z = -2.6 * (1 - u) - .35; ch.rotation_euler[2] = .5 * math.sin(.8 * t)
    S.every(f); S.cam((-3.6, -9.5, 5.2), (.4, -8.4, 2.3), look=(-1, 3, .6), look2=(.7, 0, 1.0), lens=40, stop=9)
@scene
def justincase(S):
    S.set('andon', 0, line=False); [box('shelf', (7.4, .9, .08), (0, 2.4, -.1 + k * .95), paint('shelf', '#8d9396', metal=.6), r=.01) for k in range(4)]; [box('post', (.08, .9, 3.9), (x, 2.4, 1.2), paint('shelf', '#8d9396', metal=.6), r=.01) for x in (-3.7, 0, 3.7)]; cb = paint('carton', '#c99a5a', metal=.03, worn=.05); B_ = []
    for k in range(4):
        for i in range(9): o = box('carton', (.66, .66, .58), (-3.3 + i * .825, 2.4, .24 + k * .95), cb, r=.02); B_.append((o, .4 + .07 * (k * 9 + i)))
    p = figure((-1.2, -.2, -.7), 'ken', '#e9ece6', '#4a5a5a', None, tie='#2f6f55', size=1.04, rot=.4); q = S.label('case', (0, 0, 0), 1.7, parent=empty('q', (1.7, -.2, .15)), rot=(-.08, 0, -.12)); q.parent.location.z = 40; k_ = S.cue[2] + 1.6 if S.cue[2] < S.D else S.D * .6
    def f(t): [setattr(o.location, 'z', (.24 + (i // 9) * .95) + 5 * (1 - out((t - a) / .4)) if t > a else 30) for i, (o, a) in enumerate(B_)]; q.parent.location.z = -.42 + 5 * (1 - out((t - k_) / .45)) if t > k_ else 40; p['head'].rotation_euler = (0, 0, .5 * math.sin(1.1 * t)); p['right'].rotation_euler[0] = -.9 * ramp(t, k_, k_ + .5); 
    S.every(f); S.cam((-1.8, -8.2, 2.0), (.8, -7.8, 1.8), look=(-.2, 1, .78), lens=39, stop=7)
@scene
def shares(S):
    S.set('white', 0, line=False); P_ = [('c_world', -3.7, 29, '#2f6a58'), ('c_china', 0, 60, '#b8322a'), ('c_1900', 3.7, 38, '#d9a03a')]; M = principled('count dark', color='#1c1a18', rough=.5); T0 = (S.cue[2] - .1, S.cue[3] - .1, S.cue[4] + 1.0)
    for (k, x, n, c), t0 in zip(P_, T0):
        l = S.label(k, (x, -1.4, -.22), 1.9, rot=(-.16, 0, 0)); m = paint('share ' + c, c); g = paint('share grey', '#c9d2d6', metal=.1)
        S.every(lambda t, l=l, t0=t0: setattr(l.location, 'z', -.22 - 3 * (1 - ramp(t, t0 - .3, t0 + .2))))
        for i in range(100):
            e = empty('mini', (x - 1.35 + (i % 10) * .30, .3, 0)); box('b', (.24, .30, .13), (0, 0, .10), m if i < n else g, e, r=.03); box('c', (.14, .27, .11), (-.01, 0, .21), m if i < n else g, e, r=.03); z = -.68 + (i // 10) * .33
            S.every(lambda t, e=e, z=z, a=t0 + i * .012: setattr(e.location, 'z', z + 6 * (1 - out((t - a) / .4)) if t > a else 40))
    q = S.cue[2] if S.cue[2] < S.D else 5.; car = S.electric(-.2, -1.6, -.35, blink=(.15, 1.05))                  # it asks once more, and makes room for the answer
    S.roll(car, lambda t: (-.2 + 11 * ease(ramp(t, q - 2.0, q + .7)) ** 1.4, -1.6, -.35 * (1 - ramp(t, q - 2.3, q - 1.5))))
    S.cam((-.8, -11.4, 2.3), (.5, -10.6, 2.2), look=(0, 0, 1.0), lens=44, stop=9)
@scene
def nearly(S):
    S.set('white', 0); a = S.electric(0, 0, 0, on=lambda t: .6, z=.01); b = S.car('city_ev', 0, 0, 0, ride=False, z=.01); c = S.car('robotaxi', 0, 0, 0, ride=False, z=.01); S.roll(a, lambda t: (2.7 + .9 * t, 0, 0)); S.roll(b, lambda t: (-3.6 + .9 * t + 2.75 * ramp(t, .3, S.D - 1.0), 0, 0)); S.roll(c, lambda t: (-8.6 + .9 * t + 2.6 * ramp(t, .3, S.D - .5), 0, 0)); S.every(lambda t: (setattr(S.camera.location, 'x', -.6 + .9 * t), setattr(S.look.location, 'x', .6 + .9 * t))); S.cam((0, -9.4, 1.9), look=(0, 0, 1.0), lens=44, stop=6.5); S.fns.append(S.fns.pop(-2))
def robots(S, xs, y=2.35, rate=.55, spark=True):
    for i, x in enumerate(xs):
        r = robot_arm((x, y, -.7), rot=-math.pi / 2, size=1.42, color='#e07b28' if S.era != 'night' else '#33424d'); ph = i * 1.7
        def f(t, r=r, ph=ph): w = TAU * rate * t + ph; r['turn'].rotation_euler[2] = .45 * math.sin(w); r['a'].rotation_euler[1] = .35 + .18 * math.sin(w * 1.3); r['b'].rotation_euler[1] = .30 + .28 * math.sin(w * .9 + 1); r['c'].rotation_euler[1] = .5 + .4 * math.sin(w * 1.7); on = spark and math.sin(w * 1.3) > .55 and math.sin(61 * t + ph) > -.3; r['light'].energy = 130 if on else 0; r['glow'].hide_render = not on
        S.every(f)
@scene
def dark(S):
    k = S.cue[2] if S.cue[2] < S.D else S.D * .6; S.set('white', 1.0); [S.car(('city_ev', 'saloon_ev')[i % 2], 8 - i * 4.7, 0) for i in range(8)]; robots(S, (-4.6, -1.6, 1.6, 4.6)); bg = [n for n in bpy.context.scene.world.node_tree.nodes if n.type == 'BACKGROUND'][0]
    def f(t): d = 1 - .90 * ramp(t, k, k + .5); [setattr(l.data, 'energy', e * d) for l, e in zip(S.lights, (470, 280, 165))]; S.world.inputs[1].default_value = .74 * (1 - .86 * ramp(t, k, k + .5))
    S.every(f); S.cam((-3.0, -9.4, 2.4), (1.4, -8.6, 2.2), look=(-.8, .4, 1.05), look2=(.4, .4, 1.05), lens=44, stop=7)
@scene
def humanoids(S):
    S.set('white', .5); [S.car('ev1', 6 - i * 5.6, .1) for i in range(5)]; R_ = [tin_robot((x, 1.95, -.55), 0, c, 1.34) for x, c in ((-1.7, '#7f96a3'), (1.9, '#b8705a'))]; k = S.D * .55; nut_ = lathe('nut', [(.05, 0), (.12, 0), (.12, .06), (.05, .06)], brass(), n=6)
    def f(t):
        for i, r in enumerate(R_): w = 5 * t + i * 2; r['right'].rotation_euler[0] = -.9 + .25 * math.sin(w); r['left'].rotation_euler[0] = -.9 - .25 * math.sin(w); r['head'].rotation_euler[2] = .4 * math.sin(.9 * t + i * 2); r['key'].rotation_euler[0] = 3 * t
        u = max(0, t - k); nut_.location = (-1.5 + .5 * min(u, .9), 1.35 - .5 * min(u, .9), max(.05, .55 + 1.5 * u - 4.0 * u * u)); nut_.rotation_euler = (9 * min(u, .9), 5 * min(u, .9), 0); nut_.hide_render = t < k; R_[0]['head'].rotation_euler[0] = .45 * ramp(t, k + .4, k + .8); R_[1]['head'].rotation_euler[2] += 1.1 * ramp(t, k + .7, k + 1.0) * (1 - .4 * ramp(t, k + .7, k + 1.0))
    S.every(f); S.cam((2.0, -7.8, 2.1), (-.6, -6.8, 1.9), look=(.2, .8, 1.0), look2=(-.2, .8, 1.05), lens=44, stop=5)
@scene
def fired(S):
    S.set('crystal', 1.1); [S.car('model_t', 9 - i * 4.3, .15) for i in range(7)]; R_ = [tin_robot((0, 0, -.7), 0, c, 1.0) for c in ('#7f96a3', '#b8705a')]; b = figure((-3.0, -2.0, -.7), 'boss', '#3a3f46', '#2b2f36', 'bowler', '#1f1d1c', tie='#7a2f2a', rot=math.pi / 2 + .3, size=1.05); S.every(lambda t: (setattr(b['right'], 'rotation_euler', (-1.45, 0, -.1)), setattr(b['head'], 'rotation_euler', (.05 * math.sin(6 * t), 0, 0))))
    def f(t):
        for i, r in enumerate(R_): x = -1.4 + i * 1.15 + .75 * t; r['root'].location = (x, -1.95, -.7 + .05 * abs(math.sin(6 * t + i))); r['root'].rotation_euler[2] = math.pi / 2; r['head'].rotation_euler = (.35, 0, 0); r['legs'][0].rotation_euler[0] = .5 * math.sin(6 * t + i); r['legs'][1].rotation_euler[0] = -.5 * math.sin(6 * t + i); r['left'].rotation_euler[0] = .15; r['right'].rotation_euler[0] = .15
    S.every(f); S.cam((-.6, -8.8, 1.6), (.8, -8.4, 1.6), look=(-.4, -1.4, .55), look2=(.5, -1.4, .55), lens=44, stop=5)
@scene
def driverless(S):
    S.set('white', 0, line=False, wall=False, light=.8); S.world.inputs[1].default_value = .35; box('sky', (80, .1, 40), (0, 14, 8), paint('dusk', '#3a4a6b', metal=.03), r=0); box('street', (80, 6, .1), (0, 0, -.05), paint('asphalt', '#4a5056', metal=.05, worn=.2), r=0); box('kerb', (80, 4, .16), (0, 4.8, -.0), paint('kerb', '#a3a8a8', metal=.05), r=.01); [box('dash', (1.0, .12, .02), (-19 + i * 2.4, -1.2, .01), paint('road white', '#f7f7f3'), r=0) for i in range(18)]
    for i in range(12): h = S.rnd.uniform(3, 7); e = empty('block', (-18 + i * 3.3, 6.6, 0)); box('block', (2.9, 1.6, h), (0, 0, h / 2), paint(f'block{i % 4}', ('#7a5a5a', '#5a6b7a', '#8a7a5a', '#4f6b62')[i % 4], metal=.08), e, r=.02); [box('win', (.34, .03, .42), (-1.0 + a * .66, -.82, .8 + b * .75), principled('lit', color='#ffe2a0', emit='#ffcf78', glow=1.5) if S.rnd.random() < .55 else principled('unlit', color='#1f2a33', rough=.2), e, r=0) for a in range(4) for b in range(int(h / .8) - 1)]
    c = S.car('robotaxi', 0, .2, 0, ride=False, z=.0); S.roll(c, lambda t: (-7.0 + 1.25 * t, .2, 0)); L = spot((0, 0, 0), (1, 0, 0), 300, .8); o = [q for q in bpy.data.objects if q.data == L][0]; o.parent = c['root']; o.location = (1.95, 0, .8); o.rotation_euler = (math.pi / 2 - .15, 0, -math.pi / 2); S.every(lambda t: (setattr(S.camera.location, 'x', -5.2 + 1.2 * t), setattr(S.look.location, 'x', -6.4 + 1.24 * t))); S.cam((0, -7.4, 1.6), look=(0, .4, .95), lens=42, stop=5); S.fns.append(S.fns.pop(-2))
@scene
def question(S):
    """A dark hall, robots, and the cord, which nobody pulls."""
    S.set('night', .8, light=2.4); [S.car(('robotaxi', 'city_ev')[i % 2], 9 - i * 4.7, 0) for i in range(9)]; robots(S, (-5.6, -2.8, 3.4, 6.2)); r = rope((.4, -.6, 5.0), 2.4); r.rotation_euler[2] = .2; L = spot((.4, -3.4, 5.6), (.4, -.6, 2.1), 620, .34, (1, .93, .82)); S.every(lambda t: (setattr(L, 'energy', 620 * ramp(t, S.cue[3] - .6 if S.cue[3] < S.D else 5, (S.cue[3] if S.cue[3] < S.D else 5) + .8)), setattr(r.rotation_euler, 'y', .02 * math.sin(1.4 * t)))); S.cam((-3.8, -10.0, 2.5), (.1, -5.6, 2.3), look=(-1.4, .4, 1.1), look2=(.4, -.5, 1.9), lens=44, stop=4, soft=.7)
@scene
def aboard(S):
    """At last it is lifted on to the line."""
    k = S.cue[1] + .2 if S.cue[1] < S.D else 2.; S.set('white', pos=lambda t: .9 * max(0, t - k - 2.6) ** 1.0 * ramp(t, k + 2.6, k + 4.0)); a = S.electric(0, 0, 0, on=lambda t: ramp(t, k, k + .4) * (1. if t > k + .3 else .6)); a['root'].rotation_euler[2] = -.5; [S.car(('city_ev', 'saloon_ev')[i % 2], (-9.5, -14.2, 5.2, 9.9)[i], 0) for i in range(4)]; H = empty('hook', (0, 0, 0)); [rod('chain', (dx, dy, 2.3), (0, 0, 4.0), .025, bare(), H) for dx in (-.4, .4) for dy in (-.35, .35)]; rod('cable', (0, 0, 4.0), (0, 0, 11), .04, bare(), H); W = [S.worker(x, 2.05, i=i, act='still', era='japan') for i, x in enumerate((-3.2, 0, 3.0))]
    def f(t):
        u, v, w = ramp(t, k, k + 1.0), ramp(t, k + .9, k + 1.9), ramp(t, k + 1.8, k + 2.6); x, y, z = lerp((-1.0, -2.5, -.7), (-1.0, .1, .01), v); z = -.7 + 1.1 * u - (1.1 - .71) * w; a['root'].location = (x + S.pos(t), y, z); a['root'].rotation_euler[2] = -.5 * (1 - v); H.location = (x, y, z + 6 * ramp(t, k + 2.7, k + 3.6)); H.rotation_euler[2] = a['root'].rotation_euler[2]
        for q in W: q['act'] = 'wave' if t > k + 2.6 else 'still'
    S.every(f); S.cam((-2.8, -9.4, 1.8), (.6, -9.0, 2.0), look=(-.4, -1.0, .85), look2=(1.2, 0, 1.0), lens=44, stop=6)
@scene
def horse_end(S):
    S.set('workshop', 0, line=False); h = horse((0, .2, -.7), rot=0); m = principled('straw', color='#d9b45a', rough=.8); st = tube('straw', [(.40, 0, -.32), (.62, -.05, -.36), (.86, -.12, -.30)], .014, m, h['head']); k = S.cue[1] if S.cue[1] < S.D else 2.5; S.hang('later', (2.75, 1.0, 1.35), 1.8, drop=k)
    def f(t): h['head'].rotation_euler = (.0, .10 * math.sin(1.2 * t), -1.05 * ramp(t, .5, 1.3)); st.rotation_euler[1] = .12 * math.sin(5 * t); h['tail'].rotation_euler[0] = .35 * math.sin(2.4 * t); h['neck'].rotation_euler[1] = .05 * math.sin(.9 * t)
    S.every(f); S.cam((2.2, -7.2, 1.5), (1.4, -6.2, 1.5), look=(.6, 0, .75), look2=(.8, 0, .9), lens=44, stop=4.5)
@scene
def goodbye(S):
    S.set('crystal', 1.1); S.hang('thanks', (0, 1.1, 3.0), 5.6, drop=.05, swing=.03)
    for i, n in enumerate(('electric', 'model_t', 'traction', 'beetle', 'fin59', 'civic', 'nano', 'robotaxi')): S.car(n, 3.0 - i * 4.8, 0)
    S.cam((0, -11.2, 2.5), (0, -10.6, 2.5), look=(0, 0, 2.0), lens=48, stop=8)
