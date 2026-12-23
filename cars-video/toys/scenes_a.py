"""Toy scenes for the opening and chapters 1 to 7. Each function builds one shot."""
from scene import *
SC = {}
def scene(f): SC[f.__name__] = f; return f


def sign_scene(num, era, cars, gap=5.2, light=1.):
    """The enamel sign comes down on its chains while the age's cars pass below."""
    def f(S):
        S.set(era, 1.0, light=light); S.hang('sign_' + num, (0, 1.1, 3.36), 6.1, drop=.12, swing=.035)
        for i, n in enumerate(cars): S.car(n, -9.5 + i * gap, .0)
        if num == '01': h = horse((-5.2, .1, 0)); S.every(lambda t: (setattr(h['root'].location, 'x', -5.2 + S.pos(t)), setattr(h['neck'], 'rotation_euler', (0, .08 * math.sin(3 * t), 0))))
        for i, x in enumerate((-5.4, 5.6)): S.worker(x, 2.3, i=i, act='wave' if i else 'hammer')
        S.cam((-.5, -10.6, 2.9), (.5, -9.9, 2.75), look=(0, 0, 2.35), lens=46, stop=7)
    return f
for n, era, cars in (('01', 'workshop', ('electric',)), ('02', 'workshop', ('electric', 'model_t')), ('03', 'crystal', ('model_t',) * 4), ('04', 'deco', ('sedan20', 'model_t', 'sedan20', 'seven')), ('05', 'dark', ('sedan30',) * 4), ('06', 'deco', ('seven', 'traction', 'seven')), ('07', 'olive', ('truck', 'truck')), ('08', 'olive', ('beetle', 'fiat500', 'twocv', 'mini')), ('09', 'jet', ('sedan55', 'fin59', 'sedan55')), ('10', 'mustard', ('corvair', 'sedan55', 'corvair')), ('11', 'andon', ('civic', 'corolla', 'civic', 'corolla')), ('12', 'andon', ('pony', 'lada', 'nano', 'suv')), ('13', 'grey', ('suv', 'corolla', 'suv')), ('14', 'white', ('city_ev', 'saloon_ev', 'robotaxi', 'electric'))): SC['sign_' + n] = sign_scene(n, era, cars, light=.9)


# ------------------------------------------------------------------ opening
@scene
def rope_hangs(S):
    S.set('grey', .55, light=.62); r = rope((.9, -.75, 4.75), 2.35); S.every(lambda t: setattr(r, 'rotation_euler', (0, .045 * math.sin(1.7 * t), .3)))
    for i in range(6): S.car(('corolla', 'sedan55', 'corolla')[i % 3], -13 + i * 4.9, .1)
    for i, x in enumerate((-4.2, 3.9)): S.worker(x, i=i, act='turn')
    S.cam((3.4, -5.4, 2.2), (2.2, -4.6, 2.25), look=(.6, -.6, 1.95), look2=(.9, -.75, 2.05), lens=50, stop=2.8)
@scene
def rope_ask(S):
    S.set('grey', .55, light=.66); r = rope((.55, -.2, 4.7), 2.15); S.every(lambda t: setattr(r, 'rotation_euler', (0, .02 * math.sin(1.7 * t), .3)))
    for i in range(5): S.car(('corolla', 'sedan55')[i % 2], -14 + i * 5.2, .1)
    p = S.worker(1.05, 1.75, i=0, act='still'); q = S.worker(-.75, 1.85, i=1, act='still')
    def f(t): p['head'].rotation_euler = (-.35 * ramp(t, .3, 1.2), 0, -.35 + .7 * ramp(t, S.cue[2] - .2, S.cue[2] + .4)); q['head'].rotation_euler = (.08 * math.sin(7 * t) * (S.cue[1] < t < S.cue[2]), 0, .6); p['right'].rotation_euler[0] = -2.2 * ramp(t, S.cue[4], S.cue[4] + 1.6) - .1
    S.every(f); S.cam((-.6, -5.2, 1.9), (.1, -4.3, 1.95), look=(.2, 1, 1.35), look2=(.4, 1, 1.45), lens=52, stop=3.2)
@scene
def cast(S):
    v = 7.9 / (S.cue[3] + 2.0 - S.cue[2] - 1.3); X0 = 3.1 - v * (S.cue[2] + 1.3); S.set('deco', v); [S.car(n, X0 + 3.4 + 4.5 * i, 0) for i, n in enumerate(('sedan20', 'beetle', 'civic', 'model_t'))]; W = [dict(face='tom', shirt='#8fa9bd', trousers='#33506e', hat='cap'), dict(face='rosa', shirt='#d9cdb4', trousers='#5a4634', hat='beret', hat_color='#b8322a', skirt=True), dict(face='boss', shirt='#2b2d33', trousers='#2b2d33', hat='top', hat_color='#191a1d', tie='#b8322a'), dict(face='clerk', shirt='#5a6b7a', trousers='#3a4654', hat=None, tie='#2b2622'), dict(face='anna', shirt='#6d4a72', trousers='#4a3350', hat='fedora', hat_color='#e9d9b4', skirt=True, bib=False), dict(face='joe', shirt='#7a7a52', trousers='#6b6b48', hat='officer', hat_color='#5b5c3c', tie='#4a4b32')]
    x = -4.6
    def ride(o, x0, a=0.): S.every(lambda t: (setattr(o['root'].location, 'x', x0 + S.pos(t)), setattr(o['root'].rotation_euler, 'x', .03 * math.sin(6 * t + x0))))
    for i, k in enumerate(W): p = figure((0, 0, 0), size=1., **k); p['root'].rotation_euler[2] = .1; ride(p, X0 - i * 1.55); S.every(lambda t, p=p, i=i: (setattr(p['head'], 'rotation_euler', (0, 0, .3 * math.sin(1.1 * t + i))), setattr(p['right'], 'rotation_euler', (-.3 - .5 * (i == 0), 0, 0))))
    for i in range(2): r = tin_robot((0, 0, .02), rot=.1, color=('#7f96a3', '#b8705a')[i]); ride(r, X0 - (6 + i) * 1.55); S.every(lambda t, r=r, i=i: (setattr(r['left'], 'rotation_euler', (.6 * math.sin(4 * t + i), 0, 0)), setattr(r['right'], 'rotation_euler', (-.6 * math.sin(4 * t + i), 0, 0))))
    h = horse((0, 0, 0), rot=0); ride(h, X0 - 8 * 1.55 - .8); S.every(lambda t: setattr(h['neck'], 'rotation_euler', (0, .08 * math.sin(2 * t), 0)))
    S.cam((-1.6, -6.6, 2.1), (-.6, -6.2, 2.0), look=(-1.2, 0, 1.05), look2=(-.2, 0, 1.05), lens=44, stop=5)
@scene
def waiting(S):
    S.set('workshop', .7, light=.9); c = S.electric(-.9, -2.5, -.5, blink=(S.cue[2] + .1, S.cue[2] + 1.0)); S.hang('waiting', (2.35, -.9, 1.68), 1.9, drop=S.cue[2] - .15)
    for i in range(6): S.car('model_t', -14 + i * 4.4, .1)
    S.cam((-2.8, -9.0, 1.5), (-1.2, -7.9, 1.35), look=(-.2, -1.6, .75), look2=(.35, -1.4, .85), lens=48, stop=4)
@scene
def title(S):
    S.set('crystal', 1.3); S.hang('title', (0, .9, 3.22), 7.4, drop=.05, swing=.03)
    for i, n in enumerate(('robotaxi', 'suv', 'civic', 'fin59', 'beetle', 'sedan20', 'model_t')): S.car(n, 4.5 - i * 5.0, 0)
    S.cam((0, -11.6, 2.6), (0, -10.6, 2.6), look=(0, 0, 2.3), lens=48, stop=8)


# ------------------------------------------------------------------ 1 the horse, 2 three ways to go
@scene
def horse_exhaust(S):
    S.set('workshop', 0, light=1.); h = horse((.2, .1, 0)); S.every(lambda t: (setattr(h['head'], 'rotation_euler', (0, .12 * math.sin(1.4 * t), 0)), setattr(h['tail'], 'rotation_euler', (.25 * math.sin(2.6 * t), 0, 0)))); m = principled('dung', color='#6b4a26', rough=.85); B = []
    for i in range(70):
        lay = 0 if i < 34 else 1 if i < 56 else 2; r = S.rnd.random() ** .5 * (1.05 - .36 * lay); a = S.rnd.random() * TAU; B.append((ball('apple', .13 * S.rnd.uniform(.8, 1.15), m, parent=None, scale=(1, 1, .85), n=12), -1.75 + r * math.cos(a) * 1.1, .1 + r * math.sin(a) * .8, .08 + .20 * lay, .4 + (S.D - 1.6) * (i / 70) ** .8))
    def f(t):
        for o, x, y, z, a in B: u = (t - a) / .45; o.hide_render = u < 0; k = min(1, max(0, u)); o.location = (-.82 + (x + .82) * k, .1 + (y - .1) * k, z + 1.05 * (1 - k * k))
    S.every(f); S.cam((-3.4, -5.8, 2.1), (-2.2, -5.4, 1.9), look=(-.4, 0, .9), look2=(-.6, 0, .8), lens=46, stop=5)
@scene
def trike_show(S):
    S.set('workshop', 0); q = trike((0, 0, 0), rot=-.35, rider=None); S.every(lambda t: setattr(q['fly'], 'rotation_euler', (0, 0, 5 * t))); S.label('forsale', (1.75, -.2, .42), 1.1, rot=(-.12, 0, -.2)); m = S.worker(-1.9, 1.95, i=0, act='still', face='clerk', shirt='#3a3f46', trousers='#2b2f36', hat='bowler', hat_color='#23211f', tie='#7a2f2a', rot=.3); S.every(lambda t: setattr(m['head'], 'rotation_euler', (.18 * ramp(t, 2, 3), 0, .9 * math.sin(.9 * t))))
    S.cam((2.6, -5.6, 1.9), (1.0, -5.2, 1.6), look=(.1, 0, .75), lens=46, stop=4.5)


def hills(S, era='workshop'):
    """A printed countryside: rolling tin hills, trees, a road."""
    w, k, kc, f, fc = MOOD['crystal']; S.world = world(strength=.75, turn=1.2, back='#bfe0e2'); S.lights = [area((-6, -8, 9), (0, 0, 0), (6, 4), 1200, (1, .93, .8)), area((8, 2, 7), (0, 0, 0), (5, 4), 500, (.8, .9, 1))]
    for i, (y, h, c) in enumerate(((3.0, .6, '#7fa05a'), (6.5, 1.5, '#6b9160'), (10.5, 2.7, '#5a8570'), (15, 4.2, '#6f9d98'))):
        V, F, n = [], [], 240
        for j in range(n + 1): x = -90 + 180 * j / n; z = h * (.62 + .38 * math.sin(x * (.42 - .05 * i) + i * 1.9) * math.cos(x * .13 + i)); V += [(x, y, -1.5), (x, y, z), (x, y + .5, z)]
        for j in range(n): a = j * 3; F += [(a, a + 3, a + 4, a + 1), (a + 1, a + 4, a + 5, a + 2)]
        obj('hill', V, F, paint('hill ' + c, c, metal=.12, worn=.35), smooth=False)
    box('meadow', (190, 24, .1), (0, -5, -.06), paint('meadow', '#8db063', metal=.1, worn=.3), r=0); box('road', (190, 2.6, .04), (0, 0, .01), paint('road', '#d9c79c', metal=.08, worn=.5), r=0)
    for i in range(64): x, y = S.rnd.uniform(-46, 58), S.rnd.choice((2.2, 2.5, 4.2, 5.6, 8.5)); e = empty('tree', (x, y, 0 if y < 3 else .55 if y < 6 else 1.1)); rod('trunk', (0, 0, -.6), (0, 0, .7), .07, paint('trunk', '#6b4a2a'), e); g = paint('leaf' + str(i % 3), ('#3f7a4a', '#4f8a3f', '#2f6a55')[i % 3], metal=.15); lathe('crown', [(0, 1.75), (.18, 1.3), (.42, .55), (.40, .45), (0, .45)] if i % 2 else [(0, 1.5), (.35, 1.35), (.5, 1.0), (.38, .62), (0, .5)], g, parent=e, n=20)
def house(at, w=1.6, h=1.3, wall_='#ecd9b0', roof='#a8483a', label=None, rot=0.):
    e = empty('house', at, rot=rot); m = paint('house ' + wall_, wall_, metal=.1); box('walls', (w, 1.2, h), (0, 0, h / 2), m, e, r=.02); V = [(-w / 2 - .1, -.72, h), (w / 2 + .1, -.72, h), (w / 2 + .1, .72, h), (-w / 2 - .1, .72, h), (-w / 2 - .1, 0, h + .75), (w / 2 + .1, 0, h + .75)]; obj('roof', V, [(0, 1, 5, 4), (3, 4, 5, 2), (0, 4, 3), (1, 2, 5), (0, 3, 2, 1)], paint('roof ' + roof, roof, metal=.15), parent=e, smooth=False); d = paint('door', '#5a3a26'); box('door', (.36, .03, .72), (0, -.61, .36), d, e, r=.01); g = principled('pane', color='#9fc1c8', rough=.12, coat=1.)
    for x in (-w * .33, w * .33): box('frame', (.38, .03, .46), (x, -.605, h * .58), paint('frame', '#f7f1e2'), e, r=.01); box('pane', (.30, .03, .38), (x, -.615, h * .58), g, e, r=0)
    return e
@scene
def trike_drive(S):
    hills(S); q = trike((0, 0, .03), rider='anna', boys=True); p = lambda t: -5.6 + 1.55 * t
    def f(t):
        x = p(t); q['root'].location = (x, 0, .03 + .025 * abs(math.sin(9 * t))); q['root'].rotation_euler[0] = .02 * math.sin(7 * t); q['fly'].rotation_euler[2] = 9 * t
        for i, w in enumerate(q['wheels']): w.rotation_euler[1] = (x + 5.6) / (.62 if i < 2 else .42)
        for i, u in enumerate(q['people']): u['head'].rotation_euler[2] = .25 * math.sin(1.3 * t + i)
        S.camera.location.x = x + 2.4 - .25 * t; S.look.location.x = x + .5
    house((6.5, 3.6, 0)); house((-3.2, 3.8, 0), 1.3, 1.1, '#dcc7a0', '#7a4a3a'); S.cam((0, -6.6, 1.75), look=(0, 0, .95), lens=46, stop=5); S.every(f)
@scene
def pharmacy(S):
    hills(S); h = house((1.9, 2.5, 0), 3.6, 2.75, '#f0dfb8', '#8a3b30'); S.label('pharmacy', (0, -.66, 2.42), 3.0, parent=h); q = trike((-1.3, 0, .03), rider=None); a = figure((1.0, .35, 0), 'anna', '#7a4f7d', '#5b3a5e', 'fedora', '#efe0c2', skirt=True, bib=False, rot=-.7, size=.92); b = figure((2.0, 1.15, 0), 'clerk', '#f3f1ea', '#4a4f56', None, tie='#2f6f55', rot=.7, size=.96); G = principled('bottle', color='#6db7c4', rough=.05, coat=1.); bt = lathe('bottle', [(0, .34), (.045, .34), (.045, .24), (.10, .18), (.10, 0), (0, 0)], G, n=20)
    for i, (x, y) in enumerate(((-2.2, .7), (-.4, .75))): c = figure((x, y, 0), 'joe', '#c9b48a', '#4a4036', 'cap', '#5a4a3a', size=.70, rot=.4 - i); S.every(lambda t, c=c, i=i: setattr(c['head'], 'rotation_euler', (0, 0, .5 * math.sin(t + i * 2))))
    def f(t): u = ramp(t, 1.0, 2.2); a['right'].rotation_euler[0] = -1.3 * u; b['left'].rotation_euler[0] = -1.45 * (1 - ramp(t, 2.4, 3.2)); bt.location = lerp((1.72, .72, 1.02), (1.22, -.05, .95), ramp(t, 1.4, 2.6)); b['head'].rotation_euler[2] = .3 * math.sin(2.2 * t)
    S.every(f); S.cam((-.6, -6.8, 2.0), (.8, -5.6, 1.8), look=(.6, .8, .95), lens=44, stop=5)
@scene
def push_hill(S):
    hills(S); g = empty('slope', (0, 0, 0)); a = .22; box('ramp', (40, 2.4, .3), (0, 0, -.15), paint('road', '#d9c79c', metal=.08, worn=.5), g, r=0); box('bank', (40, 6, 9), (0, .6, -4.7), paint('meadow', '#8db063', metal=.1), g, r=0); g.rotation_euler[1] = -a; g.location.z = 1.25; q = trike((0, 0, .02), rider='anna'); q['root'].parent = g; B = []
    for i, y in enumerate((-.42, .42)): c = figure((0, y, 0), 'joe', ('#c9b48a', '#8fa9bd')[i], '#4a4036', 'cap', '#5a4a3a', size=.74, rot=math.pi / 2, base=False); c['root'].parent = g; B.append(c)
    def f(t):
        x = -2.8 + .40 * t + .07 * math.sin(5 * t); q['root'].location.x = x
        for i, w in enumerate(q['wheels']): w.rotation_euler[1] = (x + 2.8) / (.62 if i < 2 else .42)
        for i, c in enumerate(B): c['root'].location.x = x - 1.62; c['root'].rotation_euler[1] = .0; c['body'].rotation_euler[0] = .32; c['right'].rotation_euler[0] = c['left'].rotation_euler[0] = -1.45; c['root'].location.z = .05 * abs(math.sin(6 * t + i * 1.6))
    S.every(f); S.cam((-1.6, -7.2, 2.3), (1.6, -6.8, 3.0), look=(-2.2, 0, 1.55), look2=(1.9, 0, 2.35), lens=44, stop=5)
@scene
def bench(S):
    S.set('workshop', 0, line=False); box('bench', (5.2, 1.5, .14), (0, .5, .72), paint('bench', '#8a5a34', metal=.1), r=.03); [box('leg', (.16, .16, 1.4), (x, y, 0), paint('bench', '#8a5a34'), r=.02) for x in (-2.4, 2.4) for y in (0, 1)]
    for i, x in enumerate((-1.4, 1.2)):
        p = S.worker(x, 1.75, i=i, act='turn', rate=1.1); V = [(0, 0)]; e = empty('part', (x + .62, .45, .92)); w = wheel(e, (0, 0, .36), .40, .09, paint('raw wheel', '#a87a46'), 'spoke', brass(), 12); S.every(lambda t, w=w, i=i: setattr(w, 'rotation_euler', (0, .5 * t + .12 * math.sin(7 * t + i), 0)))
    for i in range(9): lathe('cog', [(.05, 0), (.16, 0), (.16, .06), (.05, .06)], (brass(), bare())[i % 2], (S.rnd.uniform(-2.3, 2.3), S.rnd.uniform(0, .3), .80), n=22)
    S.cam((-1.8, -4.6, 2.3), (1.0, -4.2, 2.0), look=(-.4, .8, 1.15), look2=(.4, .8, 1.15), lens=46, stop=3.5)
@scene
def crank(S):
    S.set('workshop', 0, line=False); c = S.car('model_t', -.9, .2, 0, ride=False, z=-.7); k = empty('crank', (.86, .2, -.12)); tube('crank', [(0, 0, 0), (.20, 0, 0), (.20, 0, -.30), (.42, 0, -.30)], .032, bare(), k); p = figure((1.75, .2, -.7), 'tom', '#d9cdb4', '#5a4634', 'cap', '#6b5a45', rot=-math.pi / 2, size=1.0); kick = S.cue[1] + .9 if S.cue[1] < S.D else S.D * .6
    def f(t):
        a = 4.2 * t if t < kick else 4.2 * kick - 14 * out((t - kick) / .5); k.rotation_euler[0] = a; s = math.sin(a); u = out((t - kick) / .35) if t > kick else 0; p['body'].rotation_euler[0] = .30 * (1 - u) + .06 * s; p['right'].rotation_euler[0] = -1.05 + .32 * s - 1.4 * u; p['root'].location.x = 1.75 + 1.0 * u; p['root'].location.z = -.7 + .5 * math.sin(math.pi * min(1, max(0, (t - kick) / .6))) * (t > kick); p['root'].rotation_euler[0] = -.5 * u * math.exp(-1.2 * max(0, t - kick)); c['root'].rotation_euler[0] = .012 * math.sin(31 * t)
    S.every(f); S.cam((.6, -6.0, 1.2), (1.1, -5.4, 1.1), look=(.4, 0, .55), look2=(.7, 0, .6), lens=48, stop=4.5)
@scene
def electric_go(S):
    S.set('workshop', 0, line=False); c = S.electric(0, 0, 0, on=lambda t: 1.); S.roll(c, lambda t: (-6.2 + 2.1 * t, .2, 0)); S.every(lambda t: (setattr(S.camera.location, 'x', -4.6 + 2.0 * t), setattr(S.look.location, 'x', -5.6 + 2.05 * t))); S.cam((0, -6.4, .9), look=(0, .2, .5), lens=48, stop=4.5); S.fns.append(S.fns.pop(-2))
@scene
def census(S):
    S.set('workshop', 0, line=False); P = [('steam', -3.6, 17, '#3f6fa3'), ('electric', 0, 16, '#2f6a58'), ('petrol', 3.6, 9, '#b23a2a')]
    for j, (k, x, n, c) in enumerate(P):
        S.label(k, (x, -1.0, -.30), 2.1, rot=(-.18, 0, 0)); t0 = S.cue[j + 1] - .1; box('stand', (2.3, 1.7, .14), (x, .4, -.63), paint('stand2', '#7a4a26'), r=.03); m = paint('count ' + c, c); M = principled('count dark', color='#1c1a18', rough=.5); L = paint('count light', '#dfe9ea')
        for i in range(n):
            e = empty('mini', (x + (-.55, .55)[i % 2], .4, 0)); box('body', (.86, .52, .22), (0, 0, .20), m, e, r=.05); box('cab', (.40, .48, .24), (-.04, 0, .42), L if k != 'steam' else m, e, r=.05); [lathe('w', [(0, -.05), (.12, -.05), (.12, .05), (0, .05)], M, (a, b, .11), 'Y', 18, e) for a in (-.27, .27) for b in (-.27, .27)]; z = -.55 + (i // 2) * .47
            S.every(lambda t, e=e, z=z, a=t0 + i * .055: setattr(e.location, 'z', z + 5.5 * (1 - out((t - a) / .5)) if t > a else 30))
    S.cam((-1.4, -10.4, 2.3), (.6, -10.0, 2.1), look=(0, 0, .92), lens=40, stop=8)
def ask(S, era, cars, reply=1, light=1., speed=.8, shake=False, gap=5., plate_x=2.5):
    """The electric car asks; the sign answers. reply: the caption on which NOT YET comes down."""
    S.set(era, speed, light=light); S.electric(-1.0, -2.5, -.5, blink=(.15, 1.05)); [S.car(cars[i % len(cars)], 9 - i * gap, .1) for i in range(8)]
    if reply is not None: S.hang('notyet', (plate_x, -.9, 1.72), 2.0, drop=S.cue[reply] - .1)
    S.cam((-2.9, -8.8, 1.5), (-1.3, -7.8, 1.4), look=(-.2, -1.6, .75), look2=(.3, -1.4, .85), lens=48, stop=4)
    if shake: S.every(lambda t: (setattr(S.look.location, 'z', S.look.location.z + .022 * math.sin(53 * t)), setattr(S.camera.location, 'z', S.camera.location.z + .012 * math.sin(41 * t))))
@scene
def firstask(S): ask(S, 'workshop', ('model_t',), 2)
@scene
def bridge(S):
    S.set('dark', 0, line=False, wall=False, light=1.4); S.world.inputs[1].default_value = .30; bpy.context.scene.world.node_tree.nodes['Background'].inputs[1].default_value = .30; st = paint('stone', '#7d8488', metal=.1); sn = principled('snow', color='#eef3f7', rough=.7); box('deck', (40, 4.4, .4), (0, 0, -.9), st, r=.02); box('snow', (40, 4.2, .06), (0, 0, -.68), sn, r=.02)
    for y in (-2.1, 2.1): [box('post', (.22, .22, 1.0), (x, y, -.2), st, r=.03) for x in range(-18, 19, 3)]; box('rail', (40, .18, .14), (0, y, .34), st, r=.03); box('snow', (40, .18, .05), (0, y, .44), sn, r=.02)
    for x in (-6, 3): rod('lamp post', (x, 2.0, -.6), (x, 2.0, 2.7), .05, principled('iron', color='#1d2124', metal=.6, rough=.4)); ball('globe', .20, principled('globe', color='#ffe7b0', emit='#ffd98a', glow=6.), (x, 2.0, 2.85)); L = bpy.data.lights.new('l', 'POINT'); L.energy = 130; L.color = (1, .82, .5); o = bpy.data.objects.new('l', L); bpy.context.collection.objects.link(o); o.location = (x, 1.7, 2.7)
    c = S.car('model_t', -1.0, .3, 0, ride=False, z=-.65, turn=0); a = figure((-2.2, -1.1, -.65), 'anna', '#8c2f3a', '#6b2430', 'fedora', '#3a2a2a', skirt=True, bib=False, rot=.8); b = figure((2.9, -.2, -.65), 'tom', '#3a3f46', '#2b2f36', 'bowler', '#1f1d1c', tie='#7a2f2a', rot=-math.pi / 2); F = [(S.rnd.uniform(-9, 9), S.rnd.uniform(-4, 5), S.rnd.uniform(0, 7), S.rnd.uniform(.5, .9)) for _ in range(260)]; fl = [ball('flake', .022, sn, n=6) for _ in F]
    def f(t):
        for o, (x, y, z, v) in zip(fl, F): o.location = (x + .3 * math.sin(t + x), y, (z - v * t) % 7 - .6)
        b['root'].location.x = 3.6 - 1.7 * ramp(t, S.cue[2] - .3, S.cue[2] + 1.6); u = ramp(t, S.cue[2] + 1.6, S.cue[2] + 2.2); b['body'].rotation_euler[0] = .35 * u; b['right'].rotation_euler[0] = -1.0 * u + .3 * u * math.sin(5 * t); a['head'].rotation_euler[2] = -.8 + .2 * math.sin(t)
    S.every(f); S.cam((-1.4, -8.6, 1.5), (.2, -7.6, 1.2), look=(0, 0, .75), lens=46, stop=5)
@scene
def irony(S):
    S.set('workshop', 0, light=.85); m = empty('motor', (0, -.2, .62)); st = paint('motor', '#b0793a', metal=.8); lathe('case', [(0, -.62), (.30, -.62), (.42, -.50), (.42, .50), (.30, .62), (0, .62)], paint('motor case', '#2f3a40', metal=.6), axis='X', parent=m, n=40); [box('fin', (.90, .05, .05), (0, .43 * math.cos(a), .43 * math.sin(a)), st, m, r=.01) for a in [i * TAU / 16 for i in range(16)]]; s = empty('shaft', (0, 0, 0), m); rod('shaft', (.6, 0, 0), (1.1, 0, 0), .06, bare(), s); q = lathe('gear', [(.05, -.08), (.20, -.08), (.20, .08), (.05, .08)], brass(), (1.0, 0, 0), 'X', 12, s); box('foot', (.8, .7, .12), (0, 0, -.46), principled('foot', color='#222'[:1] + '222222', rough=.5), m, r=.03); S.every(lambda t: setattr(s, 'rotation_euler', (9 * ramp(t, .5, 2) * t, 0, 0)))
    S.electric(-2.7, -.3, .15, on=lambda t: .9 * (1 - ramp(t, S.cue[2], S.cue[2] + 1.4)), z=0); c = S.car('sedan20', 3.3, .1, math.pi, ride=False); S.cam((-.6, -6.6, 1.7), (.5, -5.8, 1.5), look=(.1, 0, .8), lens=44, stop=4.5)


# ------------------------------------------------------------------ 3 ninety-three minutes
@scene
def selden(S):
    S.set('crystal', .5); [S.car('model_t', 7 - i * 4.6, .1) for i in range(5)]; p = S.worker(1.4, -1.9, i=0, act='point', face='clerk', shirt='#2b2d33', trousers='#2b2d33', hat='top', hat_color='#191a1d', tie='#7a2f2a', rot=-.35); S.label('patent', (-.35, -2.0, .55), 1.35, rot=(-.05, 0, .12)); S.cam((-.8, -7.2, 1.5), (.4, -6.0, 1.35), look=(.2, -1.2, .75), look2=(.35, -1.4, .75), lens=46, stop=4)
@scene
def backwards(S):
    """A factory that takes things apart, run backwards: the parts fly back on to the car."""
    S.set('crystal', 0); D = S.D; turn = S.cue[-13] if False else D * .5; S.fns.clear(); run = conveyor(*LINE['crystal'], y=0) if False else None
    c = make('model_t'); P_ = [o for o in c['root'].children]; R0 = [tuple(o.location) for o in P_]; V = [(S.rnd.uniform(-2.6, 2.6), S.rnd.uniform(-1.4, 1.0), S.rnd.uniform(.5, 2.4)) for _ in P_]
    def f(t):
        u = ramp(t, .5, turn - .2) if t < turn else 1 - ramp(t, turn + .2, D - .7); c['root'].location = (-1.6 + .5 * t if t < turn else -1.6 + .5 * (2 * turn - t), .0, .02)
        for o, a, v in zip(P_, R0, V): o.location = lerp(a, (a[0] + v[0] * u, a[1] + v[1] * u, a[2] + v[2] * u), 1.); o.rotation_euler[0 if o.type != 'EMPTY' else 2] = 1.5 * u * v[0] * (abs(v[1]) > .3)
    S.every(f); [S.worker(x, i=i, act='turn') for i, x in enumerate((-2.6, 1.9))]; S.cam((1.2, -7.0, 2.2), (-.8, -6.6, 2.0), look=(-.6, 0, 1.0), look2=(-.4, 0, 1.0), lens=44, stop=6)
@scene
def clock(S):
    """Twelve and a half hours shrink to ninety-three minutes on a printed clock."""
    P0, P1 = S.cue[2] + 1.6, S.cue[3]; S.set('crystal', pos=lambda t: 1.2 * (t - min(max(0, t - P0), max(0, P1 - P0)))); e = empty('clock', (0, 1.0, 2.55)); lathe('rim', [(1.55, -.10), (1.72, -.10), (1.72, .10), (1.55, .10), (1.55, -.10)], brass(), axis='Y', parent=e, n=72); lathe('face', [(0, 0), (1.56, 0)], paint('clock face', '#f6ecd2', metal=.1, worn=.2), axis='Y', parent=e, n=72); dk = principled('clock ink', color='#1d1a17', rough=.5)
    for i in range(60): a = TAU * i / 60; L_ = .20 if i % 5 == 0 else .09; o = box('tick', (.045 if i % 5 == 0 else .02, .02, L_), (1.40 * math.sin(a), -.03, 1.40 * math.cos(a)), dk, e, r=0); o.rotation_euler[1] = a
    H = empty('hour', (0, -.06, 0), e); M = empty('min', (0, -.09, 0), e); box('hand', (.10, .02, .92), (0, 0, .36), dk, H, r=.01); box('hand', (.06, .02, 1.36), (0, 0, .56), paint('red hand', '#b8322a'), M, r=.01); lathe('pin', [(0, -.05), (.10, -.03), (.10, .03)], brass(), (0, -.10, 0), 'Y', 20, e)
    V, F, n = [], [], 90
    for i in range(n + 1): V.append((0, 0, 0))
    a1, a2 = S.cue[0] + .8, S.cue[1] - .2
    def f(t):
        h = 12.47 * ramp(t, a1, a2) if t < S.cue[1] else lerp(12.47, 1.55, ramp(t, S.cue[1] + .2, S.cue[1] + 2.2)); H.rotation_euler[1] = TAU * h / 12; M.rotation_euler[1] = TAU * h
    S.every(f); [S.car('model_t', 9 - i * 4.3, -.1) for i in range(6)]; [S.worker(x, i=i) for i, x in enumerate((-4.2, 4.3))]; S.cam((-1.4, -9.6, 2.3), (.3, -8.2, 2.2), look=(0, 0, 1.7), look2=(0, 0, 1.8), lens=46, stop=7)
@scene
def nut(S):
    """Three men, one bolt."""
    S.set('crystal', 0, light=.95); st = bare(); st2 = principled('bolt steel', color=(.55, .54, .52), metal=1., rough=.3); D = S.D; step = D / 7
    def hexa(r, h, hole=0.): return [(0, 0), (r, 0), (r, h), (0, h)]
    P_ = []
    for i in range(9):
        e = empty('plate', (0, -.35, .0)); box('bracket', (1.1, .9, .10), (0, 0, .10), paint('bracket', '#2f3a40', metal=.5), e, r=.02); b = empty('bolt', (0, 0, 0), e); lathe('shank', [(0, .0), (.075, .0), (.075, .62), (0, .62)], st2, (0, 0, .14), parent=b, n=24); o = lathe('bolt head', hexa(.16, .10), st2, (0, 0, .15), parent=b, n=6, sharp=20); n = empty('nut', (0, 0, 0), e); lathe('nut', hexa(.17, .12), brass(), (0, 0, .42), parent=n, n=6, sharp=20); P_.append((e, b, n))
    [S.worker(x, 1.75, i=i, act='turn', rate=1.0) for i, x in enumerate((-2.3, 0, 2.3))]
    def f(t):
        for i, (e, b, n) in enumerate(P_):
            q = t / step - i + 2.6; k = math.floor(q); w = q - k; x = -4.6 + 2.3 * (k + ease(min(1, w * 2.2)) - 0); e.location.x = x; u = ease((w - .5) * 2.4) if w > .5 else 0; b.location.z = 2.9 * (1 - u) if k == 0 else 0 if k > 0 else 9; n.location.z = 2.7 * (1 - u) if k == 1 else 0 if k > 1 else 9; n.rotation_euler[2] = 9 * u if k == 2 else 9 if k > 2 else 0
            if k == 2: n.location.z = -.12 * u
            if k > 2: n.location.z = -.12
    S.every(f); S.cam((-1.8, -5.2, 2.3), (1.4, -4.8, 2.0), look=(-.8, .3, .75), look2=(.6, .3, .75), lens=42, stop=4.5)
@scene
def inspect(S):
    S.set('crystal', 0, line=False, wall=False); wp = paint('wallpaper', '#d9b7a0', metal=.08); box('back', (14, .1, 5), (3, 2.2, 1.6), wp, r=0); box('side', (.1, 5, 5), (-3.6, 0, 1.6), wp, r=0); box('boards', (14, 6, .1), (3, 0, -.75), paint('boards', '#8a5a34', metal=.1), r=0); [box('stripe', (.10, .02, 5), (x * .62 - 3.4, 2.14, 1.6), paint('stripe', '#c9998a', metal=.08), r=0) for x in range(20)]
    bd = paint('bedstead', '#e8c65a', metal=.8); box('mattress', (1.9, 1.3, .30), (-2.1, 1.1, -.15), paint('sheet', '#f3efe6', metal=.05, worn=.1), r=.08); box('blanket', (1.2, 1.36, .33), (-1.75, 1.1, -.13), paint('blanket', '#3f6f8c', metal=.05), r=.08); box('pillow', (.40, .85, .18), (-2.78, 1.1, .08), paint('sheet', '#f3efe6'), r=.08); [rod('rail', (-3.08, .45 + i * .26, -.6), (-3.08, .45 + i * .26, .75), .025, bd) for i in range(6)]
    box('table', (1.3, .8, .08), (1.9, 1.2, .15), paint('table', '#7a4a26'), r=.02); [rod('leg', (1.9 + x, 1.2 + y, -.7), (1.9 + x, 1.2 + y, .12), .04, paint('table', '#7a4a26')) for x in (-.55, .55) for y in (-.3, .3)]; G = principled('beer', color='#5a3a1c', rough=.08, coat=1.); bt = [lathe('bottle', [(0, .46), (.045, .46), (.05, .30), (.11, .22), (.11, 0), (0, 0)], G, (1.65 + i * .28, 1.15, .19), n=20) for i in range(3)]
    i_ = figure((.3, -.3, -.7), 'boss', '#3a3f46', '#2b2f36', 'bowler', '#1f1d1c', tie='#2f5f4a', rot=.5); h = figure((2.72, .4, -.7), 'joe', '#dfe3dc', '#33506e', 'cap', '#5b5146', rot=-.9); w = figure((3.08, -.45, -.7), 'rosa', '#d9cdb4', '#7a3f3a', None, skirt=True, bib=False, rot=-1.0); note = S.label('saved', (0, 0, 0), .52, rot=(-1.2, 0, 0), parent=i_['lhand']); note.location = (0, -.36, .06)
    def f(t): i_['left'].rotation_euler[0] = -.95; i_['right'].rotation_euler = (-1.05, 0, .35 + .06 * math.sin(16 * t)); k = S.cue[2] if S.cue[2] < S.D else 2; i_['root'].rotation_euler[2] = .5 + 1.6 * ramp(t, k, k + .6) - 2.6 * ramp(t, k + 1.5, k + 2.1); i_['head'].rotation_euler = (.35, 0, .1 * math.sin(3 * t)); h['head'].rotation_euler[2] = .3 * math.sin(2 * t); [setattr(b.location, 'z', .19 - .9 * ramp(t, k + .2, k + .6)) for b in bt]
    S.every(f); S.cam((1.0, -6.6, 1.7), (.5, -6.0, 1.5), look=(.35, .5, .65), lens=38, stop=6)
@scene
def black(S):
    cs = ['#a8322a', '#3f6f4a', '#33578a', '#7d8488']; S.set('crystal', 1.05); k = S.cue[2] if S.cue[2] < S.D else S.D * .55
    for i in range(4): S.car('model_t', 2.0 - i * 3.9, .05, color=cs[i], print_as=f'model_t_{i}')
    for i in range(6): S.car('model_t', 2.0 - (4 + i) * 3.9, .05)
    S.pos = lambda t: 1.05 * t + 9.0 * ramp(t, k - .6, k + 1.6); S.fns[0] = (lambda g: lambda t: g(t))(S.fns[0]); [S.worker(x, i=i, act='turn') for i, x in enumerate((-3.4, 0, 3.4))]; S.cam((2.4, -8.2, 2.3), (-.6, -7.6, 2.0), look=(.4, 0, .9), look2=(-.2, 0, .9), lens=44, stop=6)
@scene
def loud(S): ask(S, 'crystal', ('model_t',), None, speed=3.0, shake=True, gap=3.7)


# ------------------------------------------------------------------ 4 any colour
@scene
def ladder(S):
    S.set('deco', 0, line=False); N = ('p_chev', 'p_pont', 'p_olds', 'p_buick', 'p_cad'); C = ('#8a9098', '#6b8f5a', '#33578a', '#7a2f4a', '#1d2430'); 
    for i in range(5):
        x, z = -4.4 + i * 2.25, -.7 + i * .62; box('step', (2.22, 2.4, z + .75), (x, .6, (z - .7) / 2 - .02), paint('step', ('#d9b45a', '#c9a24b')[i % 2]), r=.03); S.label(N[i], (x, -.66, z - .24 if i else z - .02), 1.7, thick=.03); c = S.car('sedan20', x, .7, -.35, ride=False, z=z + .02, color=C[i], print_as=f'sedan20_{i}'); c['root'].scale = (.52 + .035 * i,) * 3; t0 = S.cue[1] + .28 * i; S.every(lambda t, c=c, z=z, a=t0: setattr(c['root'].location, 'z', z + .02 + 5 * (1 - spring(t - a, 1.6, 5)) if t > a else 20))
    p = figure((-6.2, .2, -.7), 'joe', '#d9cdb4', '#33506e', 'cap', '#5b5146', rot=1.3, size=.72); k = S.cue[3] if S.cue[3] < S.D else S.D * .7
    def f(t): u = max(0, (t - k) / max(.1, S.D - k)) * 3.2; n = math.floor(u); w = u - n; q = -6.0 + 2.25 * (n + ease(w)); p['root'].location = (q, -.25, (-.7 + max(0, (n - 1 + ease(w)) * .62 + .02 if n else ease(w) * .02)) + .5 * math.sin(math.pi * w)); p['right'].rotation_euler[0] = -1.4 * math.sin(math.pi * w); p['left'].rotation_euler[0] = -1.4 * math.sin(math.pi * w)
    S.every(f); S.cam((-1.0, -10.4, 2.4), (.6, -10.0, 2.9), look=(-.3, 0, .9), look2=(.2, 0, 1.25), lens=42, stop=8)
@scene
def colour(S):
    cs = ['#2f6fa8', '#8c2f3a', '#3f7d5a', '#d9a03a', '#6d4a8a', '#c9643a']; S.set('deco', 1.0); [S.car('sedan20', 8.5 - i * 5.0, 0, color=cs[(i + 4) % 6], print_as=f'sedan20c_{(i + 4) % 6}') for i in range(6)]; [S.worker(x, i=i, act='turn') for i, x in enumerate((-3.6, 3.4))]; S.cam((3.0, -8.4, 2.2), (-1.4, -7.6, 1.9), look=(.6, 0, .9), look2=(-.4, 0, .95), lens=44, stop=6)
@scene
def credit(S):
    S.set('deco', 0, light=.95); S.car('sedan20', -1.3, .1, -.25, ride=False); a = S.worker(1.5, -.2, i=0, act='still', face='boss', shirt='#2b2d33', trousers='#2b2d33', hat='fedora', hat_color='#3a3632', tie='#b8322a', rot=-.6, z=0, size=.95); b = S.worker(2.9, -.35, i=1, act='still', face='joe', shirt='#d9cdb4', trousers='#5a4634', hat='cap', rot=.7, z=0, size=.95); g = brass(); P_ = [lathe('coin', [(0, .035), (.13, .035), (.14, .02), (.14, 0), (0, 0)], g, n=28) for _ in range(12)]; t0 = S.cue[2] if S.cue[2] < S.D else S.D * .5
    cal = S.label('instal', (.35, 1.9, 1.75), 1.5)
    def f(t):
        a['left'].rotation_euler[0] = -1.3; b['right'].rotation_euler[0] = -1.35
        for i, o in enumerate(P_): u = (t - t0 - i * .32) / .7; k = min(1, max(0, u)); o.location = lerp((2.52, -.72, 1.35), (1.92, -.55, .05 + i * .04), k); o.location.z += .75 * math.sin(math.pi * k); o.rotation_euler = (6 * k * (k < 1), 0, 0); o.hide_render = u < 0
        a['body'].rotation_euler[2] = .06 * math.sin(2 * t); b['head'].rotation_euler = (.25, 0, .2 * math.sin(1.7 * t))
    S.every(f); S.cam((1.6, -6.6, 1.9), (1.0, -5.7, 1.7), look=(.7, 0, 1.0), lens=43, stop=5)
@scene
def lastyear(S):
    S.set('deco', 0); a = S.car('sedan20', -1.9, .1, -.4, ride=False, color='#8c2f3a', print_as='sedan20c_1'); b = S.car('sedan20', 2.1, .1, -.4, ride=False, color='#2f6fa8', print_as='sedan20c_0'); S.hang('new', (2.1, .7, 2.85), 1.9, drop=S.cue[1] - .1); S.hang('last', (-1.9, .7, 2.85), 1.9, drop=S.cue[2] + 1.6); st = lathe('star', [(0, .02), (.07, .02), (.07, 0), (0, 0)], bare(), (0, 0, 0), n=5); o = ball('ornament', .13, bare(), (1.55, 0, 1.34), b['root'], (1.7, .5, .9)); L = bpy.data.lights.new('spot', 'SPOT'); L.energy = 900; L.spot_size = .7; L.color = (1, .95, .85); q = bpy.data.objects.new('spot', L); bpy.context.collection.objects.link(q); q.location = (2.1, -3.5, 5.5); q.rotation_euler = (Vector((2.1, 0, .6)) - q.location).to_track_quat('-Z', 'Y').to_euler(); k = S.cue[2] + 1.7
    S.every(lambda t: (setattr(L, 'energy', 900 * ramp(t, S.cue[1], S.cue[1] + .5)), setattr(a['root'].location, 'z', -.03 * ramp(t, k, k + .5)), setattr(a['root'].rotation_euler, 'x', .05 * ramp(t, k, k + .5)))); S.cam((-.6, -8.6, 2.4), (.5, -7.8, 2.2), look=(0, 0, 1.45), lens=43, stop=6)
@scene
def stopped(S):
    """The line runs down and stands. One black car is left on it."""
    k = 1.0; S.set('crystal', pos=lambda t: 1.4 * (min(t, k) + (1 - math.exp(-2.6 * max(0, t - k))) / 2.6), light=1.); c = S.car('model_t', -1.6, .05); W = [S.worker(x, i=i, act='still') for i, x in enumerate((-4.2, -1.9, 1.6, 4.0))]
    def f(t):
        d = 1 - .72 * ramp(t, 1.4, 5.5)
        for l, e in zip(S.lights, (560, 220, 196)): l.data.energy = e * d
        for i, w in enumerate(W): u = max(0, t - 2.6 - i * .5); w['root'].location.x = (-4.2, -1.9, 1.6, 4.0)[i] + 1.15 * u; w['root'].rotation_euler[2] = 1.45 * ramp(t, 2.0 + i * .5, 2.6 + i * .5); w['root'].location.z = -.7 + .05 * abs(math.sin(5 * u)); w['left'].rotation_euler[0] = .4 * math.sin(5 * u); w['right'].rotation_euler[0] = -.4 * math.sin(5 * u)
    S.every(f); S.cam((2.6, -8.4, 2.6), (-.2, -7.4, 1.7), look=(.2, 0, .9), look2=(0, 0, .75), lens=44, stop=5)


# ------------------------------------------------------------------ 5 sit down, 6 Europe
@scene
def slump(S):
    S.set('dark', 0, line=False, light=1.25); a, b = S.cue[1], S.cue[2]; S.label('v1929', (-2.6, -1.3, -.28), 2.0, rot=(-.18, 0, 0)); S.label('v1932', (2.6, -1.3, -.28), 2.0, rot=(-.18, 0, 0)); M = principled('count dark', color='#141414', rough=.5); m = paint('slump', '#7d8a96'); m2 = paint('slump2', '#a8483a')
    for j, (x0, n, t0, mm) in enumerate(((-2.6, 26, .3, m), (2.6, 7, a, m2))):
        for i in range(n):
            e = empty('mini', (x0 + (-1.05, 0, 1.05)[i % 3], .4, 0)); box('body', (.86, .52, .22), (0, 0, .20), mm, e, r=.05); box('cab', (.44, .46, .22), (-.06, 0, .41), mm, e, r=.07); [lathe('w', [(0, -.05), (.12, -.05), (.12, .05), (0, .05)], M, (p, q, .11), 'Y', 18, e) for p in (-.27, .27) for q in (-.27, .27)]; z = -.68 + (i // 3) * .46
            S.every(lambda t, e=e, z=z, a=t0 + i * .05: setattr(e.location, 'z', z + 6 * (1 - out((t - a) / .5)) if t > a else 30))
    S.cam((-1.2, -10, 2.3), (.8, -9.2, 2.1), look=(0, 0, .92), lens=41, stop=8)
def sitters(S, xs, y=.0, rot=0.):
    P_ = []
    for i, x in enumerate(xs): se = paint('car seat', '#5a4a3c', metal=.08); box('seat', (.95, .85, .28), (x, y + .06, .14), se, r=.08); box('back', (.95, .24, .80), (x, y + .48, .56), se, r=.09); k = WORK['dark'][i % 3]; p = figure((x, y, -.0), sit=True, base=False, size=.98, rot=rot, **k); p['root'].location.z = -.20; P_.append(p); S.every(lambda t, p=p, i=i: (setattr(p['head'], 'rotation_euler', (.06, 0, .45 * math.sin(.55 * t + i * 1.7))), setattr(p['left'], 'rotation_euler', (-.55, 0, .35)), setattr(p['right'], 'rotation_euler', (-.55, 0, -.35))))
    return P_
@scene
def seated(S):
    S.set('dark', 0, light=1.35); sitters(S, (-4.4, -2.9, -1.4, .1, 1.6, 3.1, 4.6)); S.cam((-3.4, -7.4, 1.8), (1.0, -6.8, 1.6), look=(-1.4, 0, .75), look2=(.4, 0, .75), lens=44, stop=5)
@scene
def notebooks(S):
    S.set('crystal', 1.1); [S.car('model_t', 9 - i * 4.3, .15) for i in range(6)]; K = [('boss', '#2b2d33', 'top', '#191a1d', '#b8322a'), ('clerk', '#5a6b7a', 'bowler', '#2b2623', '#2f5f4a'), ('joe', '#6b5a45', 'fedora', '#4a3a2c', '#33506e'), ('tom', '#3f4f3a', 'bowler', '#23211f', '#7a2f2a')]
    for i, (fc, sh, h, hc, ti) in enumerate(K): p = figure((-3.0 + i * 1.9, -2.2, -.7), fc, sh, shade_(sh), h, hc, tie=ti, rot=math.pi + .15 * (i - 1.5), size=1.05); n = box('note', (.34, .05, .26), (0, -.40, .02), paint('paper', '#f6f2e6', metal=.02, worn=.1), p['lhand'], r=.01); n.rotation_euler[0] = -.9; S.every(lambda t, p=p, i=i: (setattr(p['left'], 'rotation_euler', (-1.0, 0, 0)), setattr(p['right'], 'rotation_euler', (-1.05, 0, .30 + .07 * math.sin(13 * t + i))), setattr(p['head'], 'rotation_euler', (.30 * (math.sin(1.1 * t + i) > 0), 0, .35 * math.sin(.8 * t + i * 2)))))
    S.cam((-3.4, -7.0, 2.3), (-.6, -6.4, 2.1), look=(-.6, 0, .9), look2=(.2, 0, .9), lens=42, stop=5)
def shade_(c): return '#' + ''.join(f'{int(int(c[i:i + 2], 16) * .8):02x}' for i in (1, 3, 5))
@scene
def lingotto(S):
    """The factory in Turin, cut open like a doll's house: cars climb as they are built and come out on the roof."""
    S.set('deco', 0, line=False, wall=False); S.world.inputs[1].default_value *= 1.2; fl = paint('storey', '#d9c79c', metal=.1); wl = paint('storey wall', '#c98f5a', metal=.1); sk = paint('sky', '#9fc6cf', metal=.05); box('sky', (60, .1, 40), (0, 9, 8), sk, r=0); box('ground', (60, 30, .1), (0, 0, -.76), paint('ground', '#8d8a6a', metal=.05), r=0); H = 1.35; L = 11.
    for k in range(6): box('slab', (L, 2.6, .12), (0, 0, -.7 + k * H), fl, r=.02)
    for k in range(5):
        box('wall', (L, .08, H), (0, 1.3, -.7 + (k + .5) * H), wl, r=0); [box('pane', (.9, .04, .72), (-4.9 + i * 1.4, 1.24, -.62 + (k + .5) * H), principled('window', color='#f3e2b0', emit='#ffe2a0', glow=.45, rough=.3), r=.01) for i in range(8)]; [box('pillar', (.16, .16, H), (-L / 2 + .1 + i * (L - .2) / 4, -1.2, -.7 + (k + .5) * H), paint('pillar', '#a8703f'), r=.02) for i in range(5)]
    for s in (1, -1): V, F, n = [], [], 24; [V.extend([(s * (L / 2 + .02 - .9 * 0), 0, 0)]) for _ in ()]
    tr = paint('track', '#55504a', metal=.1); box('track', (L, 2.5, .05), (0, 0, -.7 + 5 * H + .08), tr, r=.02); [box('bank', (.25, 2.5, .45), (s * L / 2, 0, -.7 + 5 * H + .25), tr, r=.05) for s in (1, -1)]; [box('line', (.6, .06, .01), (-5 + i * 1.4, 0, -.7 + 5 * H + .115), paint('line white', '#f3efe4'), r=0) for i in range(8)]; T = 9.0; B = []
    for i in range(12): c = make('seven', key_on=False); c['root'].scale = (.62,) * 3; B.append(c)
    def f(t):
        for i, c in enumerate(B):
            u = (t / T * 1.35 + i / 12 * 6.0) % 6.0; k = min(5, int(u)); w = u - k; d = 1 if k % 2 == 0 else -1; x = d * (-L / 2 + .7 + (L - 1.4) * w)
            if k == 5: x = -(L / 2 - .6) + (L - 1.2) * ((w * 3) % 1); d = 1
            c['root'].location = (x, -.45 if k < 5 else -.3 + .6 * (i % 2), -.63 + k * H + (.06 if k == 5 else 0)); c['root'].rotation_euler[2] = 0 if d > 0 else math.pi
            for w_ in c['wheels']: w_.rotation_euler[1] = 9 * t; w_.hide_render = False
    S.every(f); S.cam((-2.5, -15.5, 1.2), (1.4, -13.0, 5.4), look=(0, 0, 1.4), look2=(0, 0, 4.2), lens=46, lens2=46, stop=12, soft=.8)
def field(S, era, plates, n0, n1, car_cols, light=1., t_gone=None):
    """253 makers become 44: a table full of small cars, most of which drop out of sight."""
    S.set(era, 0, line=False, light=light); M = principled('count dark', color='#141414', rough=.5); mats = [paint('maker ' + c, c) for c in car_cols]; box('table', (15, 7.2, .3), (0, .6, -.45), paint('maker table', '#33424d'), r=.05); a = t_gone if t_gone else S.cue[2] - .2; idx = list(range(n0)); S.rnd.shuffle(idx); keep = set(idx[:n1]); cols = 23; B = []
    for i in range(n0):
        x, y = -6.9 + (i % cols) * .628, -2.3 + (i // cols) * .56; e = empty('maker', (x, y, -.28)); m = mats[i % len(mats)]; box('b', (.46, .28, .12), (0, 0, .11), m, e, r=.03); box('c', (.24, .25, .12), (-.03, 0, .22), m, e, r=.03); [lathe('w', [(0, -.03), (.065, -.03), (.065, .03), (0, .03)], M, (p, q, .06), 'Y', 12, e) for p in (-.14, .14) for q in (-.14, .14)]; B.append((e, i in keep, a + 2.4 * S.rnd.random()))
    def f(t):
        for e, k, g in B:
            if not k: u = max(0, t - g); e.location.z = -.28 - 6 * u * u; e.hide_render = u > .7
    S.every(f)
    for j, p in enumerate(plates): S.hang(p, ((-1, 1)[j] * 2.6, 3.0, 2.15), 2.2, drop=(S.cue[1] if S.cue[1] < a else .2, a + .6)[j])
    S.cam((-1.5, -9.4, 5.4), (1.2, -8.4, 4.6), look=(0, .8, .3), look2=(0, .9, .5), lens=42, stop=9)
@scene
def fewer(S): field(S, 'deco', ('n253', 'n44'), 253, 44, ('#b8322a', '#2f6fa8', '#d9a03a', '#3f7d5a', '#e9e0c8', '#6d4a8a'))
