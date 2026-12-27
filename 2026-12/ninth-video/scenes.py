"""One function for each shot: it scratches one moment into the film. Fifteen pictures a second, and every one is scratched anew."""
from scratch import *
r_ = lambda *a: np.random.default_rng([abs(int(v)) % 99991 for v in a]); ell = lambda x, y, rx, ry, a=0., b=2 * math.pi, n=26: [(x + rx * math.cos(q), y + ry * math.sin(q)) for q in np.linspace(a, b, n)]
bez = lambda *P: [tuple(sum(math.comb(len(P) - 1, i) * (1 - u) ** (len(P) - 1 - i) * u ** i * np.array(q, float) for i, q in enumerate(P))) for u in np.linspace(0, 1, 18)]
_z = {}
def Z(k):
    if not _z: q = np.load(HERE / 'build/notes.npz'); _z.update({a: q[a] for a in q}); _z['talks'] = json.loads((HERE / 'build/talks.json').read_text())
    return _z[k]
def track(t):
    """What the edge of the film carries: the outline of the sound around this moment, a second of it from bottom to top."""
    q = Z('track'); i = int(t * 600); j = np.clip(np.arange(i - 300, i + 300), 0, len(q) - 1); return np.interp(np.linspace(0, 599, 1080), np.arange(600), q[j]) ** .8 / .8
lv = lambda T: float(Z('lv')[min(max(int(T * 30), 0), len(Z('lv')) - 1)]); hit = lambda T: float(Z('hit')[min(max(int(T * 30), 0), len(Z('hit')) - 1)]); K = lambda t: int(t * 15)
def sc(b, P, c='white', w=6, a=1., seed=0, t=0., j=2.6, smooth=True):
    """A scratched line: it is never twice in quite the same place."""
    R = r_(seed, K(t), len(P)); q = np.array(P, float) + R.normal(0, j, (len(P), 2)); b.line(q, c, w * R.uniform(.8, 1.2), a, smooth and len(P) > 2)
def dots_(b, P, r, c, t, seed=0, a=1.): R = r_(seed, K(t)); [b.oval(x + R.normal(0, 1.5), y + R.normal(0, 1.5), r, r, c, a) for x, y in P]
COLS = ['red', 'amber', 'gold', 'green', 'cyan', 'blue', 'violet', 'rose']; col = lambda m: COLS[min(max(int((m - 40) / 6), 0), 7)]
def river(b, T, x0=130, x1=1900, y0=900, y1=110, span=5., now=.78, lo=48, hi=84, k=1., mono=None, a=1.):
    """The notes themselves, as they were found in the recording: the present is at `now`, the past runs off to the left."""
    ev = Z('ev'); X = lambda q: x0 + (x1 - x0) * now + (q - T) / span * (x1 - x0)
    for t0, t1, m, e in ev[(ev[:, 1] > T - span) & (ev[:, 0] < T) & (ev[:, 2] >= lo) & (ev[:, 2] <= hi)]:
        y = y0 + (y1 - y0) * (m - lo) / (hi - lo); xa, xb = X(t0), X(min(t1, T)); xa = max(xa, x0); fresh = 1 - ss(0, 1.4, T - min(t1, T)) * .62
        if xb - xa < 4: xb = xa + 4
        n = max(int((xb - xa) / 46), 2); sc(b, [(lerp(xa, xb, i / (n - 1)), y) for i in range(n)], mono or col(m), (4 + 26 * min(e, 1) ** .55) * k, a * fresh * (.35 + .65 * min(e * 2.2, 1)), int(t0 * 30 + m), T, 1.7, False)
def burst(b, x, y, T, r0=60, n=40, c='amber', g=1., seed=0):
    v = min(lv(T) * g, 1.3); R = r_(seed, K(T)); [b.line([(x + math.cos(q) * r0, y + math.sin(q) * r0), (x + math.cos(q) * (r0 + z), y + math.sin(q) * (r0 + z))], c if R.random() < .7 else 'white', R.uniform(2, 9)) for q, z in zip(R.uniform(0, 6.28, n), R.exponential(1, n) * 330 * v)]
def on(b, x, y, k=1., rot=0.): b.c.save(); b.c.translate(x, y); b.c.rotate(math.degrees(rot)); b.c.scale(*(k if isinstance(k, tuple) else (k, k)))
def hide(b, P): b.c.drawPath(b.path(P, True, False), skia.Paint(AntiAlias=True, BlendMode=skia.BlendMode.kClear))
def hair(b, t, c='white', back=False, R0=92, n=34, seed=3):
    R = r_(seed); a0, a1 = (2.5, 6.92) if not back else (1.9, 7.5)
    for i, q in enumerate(np.linspace(a0, a1, n)): z = R.uniform(38, 74); w = .12 * math.sin(t * 6 + i); sc(b, bez((math.cos(q) * R0 * .82, -14 + math.sin(q) * R0 * .92), (math.cos(q + .16) * (R0 + z * .5), -14 + math.sin(q + .1) * (R0 + z * .5)), (math.cos(q + .30 + w) * (R0 + z), -10 + math.sin(q + .26 + w) * (R0 + z))), c, 6, .95, seed * 100 + i, t, 1.6)
def ludwig(b, x, y, k, t, look=(0, 0), brow=0., mouth=0., arms=None, turn=False, smile=0.):
    """Beethoven, from the front; turn=True from behind. The origin is the middle of the head."""
    on(b, x, y, k); body = [(-60, 96), (-190, 150), (-226, 420), (226, 420), (190, 150), (60, 96)]
    for i, A in enumerate(arms or []): sc(b, A, 'amber', 26, .9, 70 + i, t, 3); sc(b, [(A[-1][0] + 14 * math.cos(v), A[-1][1] + 14 * math.sin(v)) for v in np.linspace(0, 6.3, 9)], 'skin', 9, 1, 80 + i, t)
    hide(b, body); sc(b, body[:3], 'amber', 8, 1, 1, t); sc(b, body[3:], 'amber', 8, 1, 2, t)
    if turn: hide(b, ell(0, 0, 100, 108)); hair(b, t, 'white', True, 88, 52); [sc(b, bez((q, -60), (q * 1.3, 10), (q * 1.2, 104)), 'white', 6, .8, 20 + i, t) for i, q in enumerate(np.linspace(-74, 74, 13))]; sc(b, [(0, 130), (0, 420)], 'amber', 5, .8, 3, t); b.c.restore(); return
    hide(b, ell(0, 6, 90, 104)); sc(b, ell(0, 6, 88, 104, -.5, 3.64), 'skin', 7, 1, 4, t); hair(b, t); sc(b, [(-56, 96), (-20, 140), (0, 112), (20, 140), (56, 96)], 'white', 8, 1, 5, t)      # the cravat
    for d in (-1, 1): sc(b, [(d * 62, -34 - 8 * brow), (d * 36, -40 + 4 * brow), (d * 14, -26 + 16 * brow)], 'white', 11, 1, 6 + d, t); b.oval(d * 34 + look[0] * 8, -8 + look[1] * 8, 8, 10, 'white')
    sc(b, [(look[0] * 6, -6), (look[0] * 10 + 13, 28), (look[0] * 6 - 6, 34)], 'skin', 6, 1, 9, t); m = 26
    b.oval(0, 62, 24, 6 + 20 * mouth, 'red') if mouth > .06 else sc(b, bez((-m, 64 - 6 * smile), (0, 58 + 18 * smile), (m, 64 - 6 * smile)), 'red', 7, 1, 10, t); b.c.restore()
def folk(b, x, y, k, t, i, clap=1., hats=False, c=None, sing=0.):
    """Somebody in the audience, seen from the front."""
    R = r_(i, 4); c = c or COLS[R.integers(8)]; on(b, x, y, k); u = math.sin(t * R.uniform(15, 21) + i) * clap; hide(b, ell(0, 0, 44, 52)); sc(b, ell(0, 0, 42, 50), 'skin', 6, .95, i * 9, t); [b.oval(d * 15, -6, 5, 6, 'white') for d in (-1, 1)]; sing > .03 and b.oval(0, 24, 12, 3 + 17 * sing, 'red') or sing <= .03 and sc(b, bez((-14, 18), (0, 30), (14, 18)), 'red', 5, 1, i * 9 + 1, t); sc(b, [(-50, 130), (-44, 66), (0, 54), (44, 66), (50, 130)], c, 7, .95, i * 9 + 2, t)
    if R.random() < .5: sc(b, ell(0, -14, 50, 48, 3.0, 6.4), c, 14, .9, i * 9 + 3, t)
    if clap > 0: g = 10 + 24 * abs(u); up = -20 if hats and i % 3 == 0 else 60; [sc(b, [(d * 46, 96), (d * (g + 34), up + 40), (d * g, up)], 'skin', 8, 1, i * 9 + 4 + d, t) for d in (-1, 1)]
    if hats and i % 3 == 0: h = 190 * abs(math.sin(t * 1.9 + i)); on(b, 30 * math.sin(i), -120 - h, 1., t * 3 + i); sc(b, [(-52, 0), (52, 0)], 'white', 9, 1, i * 9 + 6, t); sc(b, [(-30, 0), (-30, -52), (30, -52), (30, 0)], 'white', 8, 1, i * 9 + 7, t, 2, False); b.c.restore()
    if hats and i % 3 == 1: w = [(60 + 16 * v, -90 - 26 * abs(math.sin(t * 8 + i)) + 12 * math.sin(v * 1.6 + t * 16)) for v in range(7)]; sc(b, w, 'white', 20, .9, i * 9 + 8, t); sc(b, [(48, 90), (60, -60)], 'skin', 8, 1, i * 9 + 5, t)
    b.c.restore()
def house(b, t, y=250, rows=3, k=.95, clap=1., hats=False, seed=0, sing=0., gap=0, n=11):
    for r in range(rows): [folk(b, 190 + (1700 / (n - 1)) * i + (60 if r % 2 else 0), y + 215 * k * r + 8 * math.sin(t * 6 + i + r), k * (.85 + .16 * r), t, seed + 40 * r + i, clap, hats, sing=sing * (.5 + .5 * abs(math.sin(t * 5 + i * 2.1 + r)))) for i in range(n) if not (gap and abs(190 + (1700 / (n - 1)) * i + (60 if r % 2 else 0) - 1000) < gap)]
def stand(b, x, y, k, t, flip=0.):
    on(b, x, y, k); hide(b, [(-150, 0), (150, 0), (130, 90), (-130, 90)]); sc(b, [(-150, 0), (150, 0), (130, 90), (-130, 90), (-150, 0)], 'gold', 7, 1, 41, t, 2, False); sc(b, [(0, 90), (0, 330)], 'gold', 9, 1, 42, t); sc(b, [(0, 0), (0, 90)], 'gold', 5, 1, 43, t)
    if flip > 0: a = math.pi * flip; sc(b, bez((0, 4), (70 * math.cos(a), -90 * math.sin(a) - 20), (146 * math.cos(a), -110 * math.sin(a))), 'white', 9, 1, 44, t)
    b.c.restore()
def players(b, t, x0=260, x1=1700, y=700, n=9, c='cyan', bow=1., look=0.):
    for i, x in enumerate(np.linspace(x0, x1, n)): on(b, x, y + 30 * math.sin(i * 2.4), .9); w = math.sin(t * 5 + i * .3) * bow; sc(b, ell(0, 0, 36, 44), 'skin', 6, 1, 500 + i, t); [b.oval(d * 12 + look * 12, -4, 4, 6, 'white') for d in (-1, 1)]; sc(b, [(-50, 150), (-40, 60), (40, 60), (50, 150)], c, 7, 1, 520 + i, t); sc(b, ell(46, 70, 22, 34), 'amber', 7, 1, 540 + i, t); sc(b, [(-20 + 60 * w, 30), (100 + 60 * w, 96)], 'white', 5, 1, 560 + i, t); b.c.restore()
def tag(b, en, zh, x, y, z, c='white', a=1., f='en'): en and b.text(en, x, y, z, c, f, a=a); zh and b.text(zh, x, y + z * 1.0, z * .95, c, 'zh', a=a)
def talk(b, t, times, first, second, fz, sz, asked='guest'):
    """The visitor writes on the left. What he shouts back leaves no trace on the page."""
    a, q1, q2 = times; on(b, 1010, 470); P = [(-760, -330), (0, -290), (760, -330), (760, 330), (0, 370), (-760, 330)]; sc(b, P + [P[0]], 'dim', 8, 1, 61, t, 2, False); sc(b, [(0, -290), (0, 370)], 'dim', 6, 1, 62, t, 2); b.text('imagined', -610, -232, 58, 'dim', 'hand'); b.text('虚构', -440, -234, 50, 'dim', 'zh')
    for T_, en, zh, y in ((a, first, fz, -110), (q2, second, sz, 170)):
        if t > T_: n = int((t - T_) / .085) + 1; b.text(en[:n], -700, y, min(122, 122 * 630 / skia.Font(tface(*FT['hand']), 122).measureText(en)), 'white', 'hand', 'l'); m = int((t - T_) / .085 * len(zh) / len(en)) + 1; b.text(zh[:m], -700, y + 92, 78, 'gold', 'zh', 'l')
    if q1 < t < q1 + 1.35:
        u = (t - q1) / 1.35; R = r_(K(t), 6); [sc(b, [(380 + math.cos(q) * 60, 20 + math.sin(q) * 60)] + [(380 + math.cos(q + R.normal(0, .05)) * z, 20 + math.sin(q + R.normal(0, .05)) * z * .8) for z in (130, 190, 180 + 130 * R.random())], 'red', 10, 1, i, t, 6, False) for i, q in enumerate(np.linspace(0, 6.28, 15)[:-1])]; b.text('!', 380, 70, 170, 'red', 'en')
    elif t > q1 + 1.35: b.line([(330, 20), (430, 20)], 'dim', 5, .7)
    b.c.restore()
def hook(s, t, b):
    c = s.c; de, nx = c(1, 1) - .15, c(2) - .25
    if t < de: b.dye = ('red', 'amber', .8); house(b, t, 190, 2, .95, 1., False, n=10); u = ss(c(1) - .3, c(1) + .3, t); ludwig(b, 1010, 600, 1.05, t, turn=True) if t < c(1) - .1 else (ludwig(b, 1010, 560, 1.15, t, look=(0, 1), brow=.5), stand(b, 1010, 800, 1.3, t, (t * .8) % 1)); return
    if t < nx: b.dye = ('blue', 'violet', .45); house(b, t, 190, 2, .95, 1., True, n=10); ludwig(b, 1010, 560, 1.15, t, look=(0, 1), brow=.5); stand(b, 1010, 800, 1.3, t, ((t - de) * .55) % 1); return
    u = t - nx; b.dye = ('blue', 'violet', .5); ludwig(b, 1010, 520, 1.5, t, look=(-.8 * math.sin(u * 1.1), .2), brow=.8); t > c(2, 1) - .1 and [b.text('?', x, y, 150, k) for x, y, k in ((430, 420, 'amber'), (1570, 480, 'cyan'), (520, 800, 'rose'))]
def title(s, t, b):
    T = s.start + t; b.dye = ('red', 'violet', .5 + .9 * lv(T)); b.shake = lv(T); river(b, T, y0=1000, y1=60, span=3.2, now=1., a=.55, mono='amber'); burst(b, 1010, 470, T, 420, 60, 'red', 1.); k = ss(.2, .9, t); hide(b, [(400, 290), (1620, 290), (1620, 760), (400, 760)]) if 0 else None; b.text('The Applause', 1010, 520, 170, 'white', a=k); t > 1.6 and b.text('掌声', 1010, 760, 230, 'gold', 'zh')
def books(s, t, b):
    c = s.c; bo, ex, rl = c(1) - .2, s.e(2) + .1, c(3) - .2; T = Z('talks')['books']
    if t < bo:      # the lines still arrive, but fewer and fewer of them
        b.dye = ('blue', 'cyan', .5); ludwig(b, 1330, 520, 1.55, t, look=(-.6, 0), brow=.4); q = 1 - ss(.5, bo - .4, t) * .9
        for i in range(11): v = 1 if r_(i, 8).random() < q else .12; X = np.linspace(170, 1080, 40); sc(b, [(x, 190 + 62 * i + 26 * math.sin(x * .02 + t * 9 + i) * (1 - (x - 170) / 1100 * (1 - q))) for x in X[:int(40 * (.25 + .75 * q))]], COLS[i % 8], 7, v, 30 + i, t, 1.6)
        return
    if t < ex:
        b.dye = ('amber', 'red', .4); ludwig(b, 1420, 500, 1.25, t, look=(-.9, .3), mouth=abs(math.sin(t * 8)) * (t > c(1, 1) - .1) * (t < s.e(1)), brow=.2); folk(b, 460, 420, 2.1, t, 7, 0., c='cyan'); on(b, 880, 800, 1.); sc(b, [(-230, -70), (0, -40), (230, -70), (230, 60), (0, 90), (-230, 60), (-230, -70)], 'white', 8, 1, 71, t, 2, False); sc(b, [(0, -40), (0, 90)], 'white', 5, 1, 72, t); n = int((t - bo) * 5); [sc(b, [(-200 + 24 * (i % 7), -36 + 26 * (i // 7)), (-184 + 24 * (i % 7), -44 + 26 * (i // 7) + 6 * (i % 2))], 'gold', 5, 1, 900 + i, t, .8) for i in range(min(n, 26))]; b.c.restore()
        t > c(2, 0) - .1 and (sc(b, ell(690, 806, 0 + 210, 110), 'green', 8, 1, 73, t), sc(b, [(960, 730), (1110, 880)], 'red', 14, 1, 74, t), sc(b, [(1110, 730), (960, 880)], 'red', 14, 1, 75, t)); return
    if t < rl: b.dye = ('blue', 'amber', .25); talk(b, t, T, 'How is the soup?', 'I only asked.', '汤怎么样？', '我就是问问。'); return
    b.dye = ('green', 'amber', .4); u = t - rl; on(b, 1010, 480); sc(b, [(-330, -370), (330, -370), (330, 380), (-330, 380), (-330, -370)], 'dim', 8, 1, 76, t, 2, False); L = [('candles', '蜡烛'), ('bread', '面包'), ('coffee', '咖啡'), ('blotting sand', '吸墨沙'), ('stockings', '长袜')]; [(b.text(e, -270, -260 + 135 * i, 78, 'white', 'hand', 'l'), b.text(z, 280, -262 + 135 * i, 62, 'gold', 'zh', 'r')) for i, (e, z) in enumerate(L) if u > .3 + .42 * i]; b.c.restore()
def poem(s, t, b):
    c = s.c; la = c(1) - .2; T = s.start + t; b.dye = ('rose', 'amber', .6); river(b, T, 130, 1900, 860, 560, span=6, now=.95, a=.5)
    if t < la: b.text('Freude', 1010, 330, 190, 'gold', 'en', a=ss(.3, 1.2, t)); b.text('欢乐', 1010, 560, 170, 'white', 'zh', a=ss(.8, 1.6, t)); t > c(0, 1) and b.text('Schiller, 1785', 1010, 760, 92, 'rose', 'hand'); return
    u = ss(la, la + 2.4, t); X = lerp(300, 1700, u); sc(b, [(x, 470) for x in np.linspace(300, X, max(int(20 * u), 2))], 'white', 8, 1, 77, t); b.text('1793', 300, 420, 80, 'gold'); u > .97 and b.text('1824', 1700, 420, 80, 'gold'); [sc(b, [(lerp(300, 1700, i / 31), 456), (lerp(300, 1700, i / 31), 486)], 'dim', 5, 1, 780 + i, t) for i in range(32) if i / 31 <= u]; ludwig(b, X, 640, .62, t, look=(1, 0), brow=.4)
def first(s, t, b):
    T = s.start + t; hitT = s.e(1) + 3.0; g = lv(T)
    if t < hitT: b.dye = ('blue', 'violet', .25 + .5 * ss(3, hitT, t)); river(b, T, span=6, lo=50, hi=80, now=.9, k=.75, mono='cyan'); [sc(b, [(x, y + 7 * math.sin(x * .09 + t * 40)) for x in np.linspace(130, 1900, 60)], 'white', 2.5 + 3 * r_(K(t), i).random(), .55, 11 + i, t, 2.4) for i, y in enumerate((548, 420))]; return
    b.dye = ('red', 'amber', .35 + 1.3 * g); b.shake = g; river(b, T, span=2.6, lo=44, hi=82, now=.72, k=1.5); burst(b, 1420, 500, T, 40, 46, 'red', 1.1)
def kettle(b, x, y, k, t, h_, cheeky=0.):
    on(b, x, y, k); q = h_ * 26; hide(b, [(-200, -20), (200, -20), (120, 190), (-120, 190)]); sc(b, ell(0, -20, 200, 46 + q * .3), 'white', 9, 1, 91, t); sc(b, bez((-200, -10), (-190, 210), (0, 240), (190, 210), (200, -10)), 'amber', 11, 1, 92, t); [sc(b, [(d * 80, 196), (d * 120, 290)], 'amber', 9, 1, 93 + d, t) for d in (-1, 1)]; [(b.oval(d * 44, 90, 15, 19, 'white'), b.oval(d * 44 + 5, 92, 7, 9, 'black')) for d in (-1, 1)]; sc(b, bez((-40, 140), (0, 150 + 26 * cheeky), (40, 140)), 'red', 8, 1, 96, t); [sc(b, [(d * 60, -40 - (90 if h_ < .3 else 0)), (d * 190, -170 - (60 if h_ < .3 else 0))], 'gold', 9, 1, 97 + d, t) for d in (-1, 1)]; b.c.restore()
def scherzo(s, t, b):
    c = s.c; T = s.start + t; ga = s.e(1) + .3; g = lv(T); up = lambda a: ss(a, a + .18, t); b.dye = ('green', 'cyan', .25 + .7 * g)
    if t < c(0) - .3: river(b, T, span=3.4, now=.9, k=1.2); burst(b, 1010, 480, T, 90, 40, 'green', 1.); t > 2.3 and kettle(b, 1010, 1130 - 480 * up(2.3) + 480 * up(4.6), 1.1, t, 1. if hit(T) > .04 else 0., 1); return
    say = [s.w(1, 'strings') - .3, s.w(1, 'strings', 1) - .3, c(1, 1) - .1]
    if t < ga:
        players(b, t, 300, 1720, 330, 9, 'cyan', 1. if any(a < t < a + 1. for a in say[:2]) else .1, look=(0 if t < say[2] else .0)); [sc(b, [(300 + 44 * i, 610 + 90 * j + (46 if i % 2 else 0)) for i in range(int(min((t - a) / .7, 1) * 33) + 2)], 'cyan', 10, 1, 101 + j, t, 3, False) for j, a in enumerate(say[:2]) if t > a]; a = s.w(0, 'drum') - .15
        a < t and kettle(b, 1540 if t < say[2] else 1010, 1130 - 440 * up(a), 1.15 if t < say[2] else 1.7, t, 1. if t > say[2] and (t * 3) % 1 < .4 else 0., 1); return
    u = t - ga
    if u < 3.8: x = u; kettle(b, 1010, 640, 1.7, t, 1. if 1.9 < u < 3.7 and hit(T) > .02 else 0., 1.) if 1.9 < u else players(b, t, 300, 1720, 420, 9, 'cyan', 1. if g > .2 else 0.); burst(b, 1010, 560, T, 330, 40, 'green', 1.); return
    river(b, T, span=2.4, now=.75, k=1.3); b.shake = g * .6; [kettle(b, x, 760 - 170 * abs(math.sin(t * 7 + i)), .62, t, 1. if math.sin(t * 7 + i) < .2 else 0., 1.) for i, x in enumerate((330, 780, 1230, 1680))]
def leaf(b, x, y, a, z, c, t, i): on(b, x, y, z, a); sc(b, bez((0, 0), (26, -26), (62, 0)), c, 7, 1, i, t, 1.2); sc(b, bez((0, 0), (26, 26), (62, 0)), c, 7, 1, i + 1, t, 1.2); sc(b, [(0, 0), (54, 0)], c, 4, .8, i + 2, t, .8); b.c.restore()
def slow(s, t, b):
    T = s.start + t; b.dye = ('green', 'violet', .6); river(b, T, span=9, now=1., lo=48, hi=86, k=.6, a=.28, mono='rose')
    for j, (y0, amp, c_, off) in enumerate(((610, 130, 'green', 0.), (380, 90, 'gold', 2.2))):
        f = lambda x: (x, y0 + amp * math.sin(x * .0042 + off + j) + 12 * math.sin(t * .9 + x * .004)); n = max(2, int(64 * min((t + 1) / (s.dur * .62), 1))); P = [f(130 + 28 * i) for i in range(n)]; sc(b, P, c_, 9, 1, 121 + j, t, 1.2)
        for i in range(2, n, 3 if j == 0 else 5): x, y = P[i]; age = (t + 1) / (s.dur * .62) * 64 - i; gen = 1 + (0 if j else int(ss(8, 15, t) * 2.99)); [leaf(b, x, y, (-1.1 if (i // 3 + v) % 2 else 1.0) + .5 * v * (-1) ** i + .12 * math.sin(t * 1.4 + i), min(age / 6, 1) * (.95 - .2 * v), (c_, 'cyan', 'rose')[v], t, 1300 + i * 9 + v * 3 + j * 700) for v in range(gen) if age > .3]
def crash(s, t, b):
    T = s.start + t; g = lv(T); b.dye = ('red', 'red', .5 + 1.6 * g); b.shake = min(g * 1.6, 1.2); R = r_(K(t), 2)
    for i in range(int(26 * min(g * 1.6, 1))): x, y = R.uniform(130, 1900), R.uniform(0, 1000); a = R.uniform(0, 6.28); z = R.exponential(300); b.line([(x, y), (x + z * .5 * math.cos(a) + 30, y + z * .5 * math.sin(a)), (x + z * math.cos(a + .3), y + z * math.sin(a + .3))], ['white', 'red', 'amber'][i % 3], R.uniform(4, 22))
    burst(b, 1010, 480, T, 30, 90, 'white', 1.6); river(b, T, span=1.6, now=.9, k=2., a=.7, mono='red'); [leaf(b, 1010 + (300 + 260 * t) * math.cos(i * 1.1), 480 + (200 + 150 * t) * math.sin(i * 1.1) + 40 * t * t, i + t * 5, 1.3, 'green', t, 2000 + 5 * i) for i in range(12) if t < 4]
def cello(b, x, y, k, t, talkv=0., no=False):
    on(b, x, y, k, .10 * math.sin(t * 7) * (talkv > .05)); B_ = bez((0, -190), (-120, -200), (-110, -60), (-40, -20), (-160, 60), (-150, 230), (0, 230)); sc(b, B_, 'amber', 11, 1, 141, t); sc(b, [(-p, q) for p, q in B_], 'amber', 11, 1, 142, t); [sc(b, [(d * 8, -180), (d * 6, -420)], 'amber', 8, 1, 143 + d, t) for d in (-1, 1)]; sc(b, ell(0, -440, 24, 26), 'amber', 8, 1, 146, t); [sc(b, [(d * 5, -400), (d * 6, 200)], 'white', 3, .6, 147 + d, t, 1) for d in (-1, 1)]
    [(b.oval(d * 34, -110, 15, 19, 'white'), b.oval(d * 34 + 6, -108, 7, 9, 'black'), sc(b, [(d * 56, -146), (d * 14, -138 + (14 if no else 0))], 'white', 8, 1, 149 + d, t)) for d in (-1, 1)]; b.oval(0, -44, 30, 6 + 34 * talkv, 'red'); b.c.restore()
def no(s, t, b):
    c = s.c; T = s.start + t; g = lv(T); nos = [(c(1), c(2)), (c(3), c(4)), (c(5), s.dur + 1)]; off = [s.e(0) + .1, s.e(2) - .1, s.e(4) - .1]; isno = any(a - .15 < t < z - .3 for a, z in nos); intro = t < off[0]
    b.dye = ('amber', 'red', .5) if isno or intro else ('blue', 'green', .5); cello(b, 440, 560, 1.15, t, min(g * 2.2, 1) if isno or intro else 0., isno); cello(b, 250, 640, .8, t + .4, min(g * 1.6, 1) * .8 if isno or intro else 0., isno); players(b, t, 1250, 1800, 700, 4, 'cyan', .2 if isno else 1.)
    for i, (a, (n0, n1_)) in enumerate(zip(off, nos)):
        if t < a or t > n1_ - .15: continue
        q = ss(a, a + .4, t); away = ss(n0 + .5, n0 + 1.1, t); x = lerp(2200, 1180, q) + 1100 * away; on(b, x, 330, 1., .04 * math.sin(t * 3)); hide(b, [(-390, -260), (390, -260), (390, 260), (-390, 260)]); sc(b, [(-390, -260), (390, -260), (390, 260), (-390, 260), (-390, -260)], 'gold', 12, 1, 160 + i, t, 3, False); b.text(('I', 'II', 'III')[i], -330, -150, 90, 'gold')
        if i == 0: [sc(b, [(v, y + 8 * math.sin(v * .1 + t * 40)) for v in np.linspace(-330, 330, 30)], 'cyan', 5, 1, 165 + j, t) for j, y in enumerate((-20, 70))]; [sc(b, [(-300 + 84 * j, 190), (-300 + 84 * j, 190 - 250 * r_(K(t), j).random() * min(g * 2, 1))], 'red', 9, 1, 170 + j, t) for j in range(8)]
        if i == 1: kettle(b, 0, 10, .8, t, 1. if (t * 4) % 1 < .4 else 0., 1.)
        if i == 2: P = [(v, 60 * math.sin(v * .012) + 6 * math.sin(t * 2 + v * .01)) for v in np.linspace(-320, 320, 24)]; sc(b, P, 'green', 9, 1, 175, t, 1.2); [leaf(b, *P[j], (-1.1 if j % 4 else 1.), .9, ('green', 'rose', 'gold')[j % 3], t, 1800 + j * 3) for j in range(1, 23, 2)]
        b.c.restore()
    if isno: a = max(q0 for q0, z in nos if t > q0 - .15); k = min((t - a + .15) / .15, 1); lovely = t > c(5) - .15; b.text('No.', 830 if not lovely else 860, 640 if not lovely else 760, 190 * k if not lovely else 120 * k, 'red'); b.text('不要。', 830 if not lovely else 860, 800 if not lovely else 880, 120 * k if not lovely else 90 * k, 'white', 'zh')
ODE5 = [(2, 'red', 'D'), (4, 'amber', 'E'), (6, 'gold', 'F#'), (7, 'green', 'G'), (9, 'cyan', 'A')]
def tune(s, t, b):
    c = s.c; T = s.start + t; q = s.e(0) + .3; ev = s.e(2) - .1; vn = s.w(2, 'violins') - .4; ch = Z('chroma')[min(int(T * 30), len(Z('chroma')) - 1)]
    if t < q: b.dye = ('blue', 'blue', .2); sc(b, [(1010 - 40, 500), (1010 + 40, 500)], 'white', 5, ss(.3, 1.5, t), 180, t); return
    lead = t < ev; b.dye = ('amber', 'violet', .25 + .25 * (t > c(2)) + .25 * (t > vn) + (0. if lead else .3 + .7 * lv(T)))
    if t < c(2) - .1 or lead:
        n = 1 + (t > c(2) - .1) + (t > vn); ref = max(ch[[2, 4, 6, 7, 9]].max(), 1e-6)
        for i, (p, cc, nm) in enumerate(ODE5): y = 760 - 128 * i; v = (ch[p] / ref) ** 2.2; sc(b, [(x, y) for x in np.linspace(150, 1900, 24)], cc, 3 + 13 * v, .25 + .75 * v, 181 + i, t, 1.3); t > c(1) - .1 and t < c(2) - .1 and b.text(nm, 190, y - 18, 56, cc, 'hand')
        ev_ = Z('ev'); tr = {2: 0, 4: 1, 6: 2, 7: 3, 9: 4}      # the steps, as they were found in the old recording
        for t0, t1, m, e in ev_[(ev_[:, 1] > T - 6) & (ev_[:, 0] < T) & (ev_[:, 2] >= 57) & (ev_[:, 2] < 70)]:
            if int(m) % 12 in tr and e > .02: i = tr[int(m) % 12]; X = lambda z: 1620 + (z - T) / 6 * 1450; xa, xb = X(t0), max(X(min(t1, T)), X(t0) + 14); xa > 150 and sc(b, [(xa, 760 - 128 * i - 26), (xb, 760 - 128 * i - 26)], ODE5[i][1], 34 * min(.55 + e * 2, 1.2), .95, int(t0 * 30), t, 1.5)
        n > 1 and [cello(b, 330, 860, .34, t, .4)]; n > 1 and players(b, t, 520, 1000, 880, 3, 'violet', 1.); n > 2 and players(b, t, 1160, 1800, 880, 4, 'cyan', 1.); return
    b.shake = .3 * lv(T); river(b, T, span=3.2, now=.92, k=1.25, y0=700, y1=60); players(b, t, 190, 1850, 640, 11, 'cyan', 1.); players(b, t + 1, 260, 1780, 800, 10, 'amber', 1.)
def singer(b, x, y, k, t, m, c='amber', dress=False, look=0.):
    on(b, x, y, k); sc(b, ell(0, 0, 74, 88), 'skin', 7, 1, 201, t); [b.oval(d * 26 + look * 14, -16, 8, 10, 'white') for d in (-1, 1)]; [sc(b, [(d * 44, -44), (d * 14, -48 - 8 * m)], 'white', 7, 1, 203 + d, t) for d in (-1, 1)]; b.oval(0, 42, 18 + 12 * m, 5 + 32 * m, 'red') if m > .04 else sc(b, bez((-24, 40), (0, 54), (24, 40)), 'red', 6, 1, 206, t)
    if dress: [sc(b, bez((d * 20, -86), (d * 104, -80), (d * 92, 30)), 'rose', 15, 1, 207 + d, t) for d in (-1, 1)]; sc(b, ell(0, -104, 34, 26), 'rose', 12, 1, 210, t); sc(b, [(-60, 96), (-110, 160), (-60, 260), (-190, 560), (190, 560), (60, 260), (110, 160), (60, 96)], c, 8, 1, 211, t)
    else: sc(b, ell(0, -20, 82, 74, 3.1, 6.3), 'dim', 16, 1, 212, t); sc(b, [(-56, 90), (-170, 140), (-190, 520), (190, 520), (170, 140), (56, 90)], c, 8, 1, 213, t, 2, False); sc(b, [(-20, 100), (0, 122), (20, 100)], 'white', 9, 1, 214, t)
    b.c.restore()
def voice(s, t, b):
    c = s.c; T = s.start + t; si = s.e(0) + .2; sd = si + 13.; ex = Z('talks')['voice'][0] - .3; g = lv(T)
    if t < sd:
        m = min(g * 1.5, 1) if t > si else 0.; b.dye = ('amber', 'rose', .25 + .9 * m); u = ss(.3, 1.2, t); players(b, t, 260, 820, 800, 4, 'cyan', .05, look=.9); players(b, t, 1240, 1800, 800, 4, 'cyan', .05, look=-.9); singer(b, 1010, lerp(700, 430, u), 1.2, t, m)
        if t > si: ev = Z('ev'); [sc(b, bez((1010 + d * 40, 470), (1010 + d * (300 + 260 * (T - t0)), 470 - (mm - 58) * 14), (1010 + d * (420 + 520 * (T - t0)), 420 - (mm - 60) * 22)), col(mm + 6), 5 + 22 * e, (1 - ss(.6, 1.6, T - t0)), int(t0 * 30 + mm), t) for t0, t1, mm, e in ev[(ev[:, 0] > T - 1.6) & (ev[:, 0] < T) & (ev[:, 2] > 52)] for d in (-1, 1)]; t > si + .4 and (b.text('O Freunde, nicht diese Töne!', 1010, 170, 84, 'gold', 'en', a=ss(si + .4, si + 1.2, t)))
        return
    if t < ex: u = t - sd; b.dye = ('red', 'amber', .5); ludwig(b, 1010, 480, 1.4, t, look=(0, 0), mouth=.75 * abs(math.sin(t * 7)) * (t < s.e(1)), brow=1.) if t < c(2) - .2 else [singer(b, x, 400 + 20 * i, .95, t + i, .25 + .75 * abs(math.sin(t * 3 + i)) if i % 2 == 0 else 0., cc, d, look=l) for i, (x, cc, d, l) in enumerate(((420, 'violet', True, 0), (820, 'green', True, -.8), (1220, 'blue', False, .8), (1620, 'amber', False, 0)))]; return
    b.dye = ('blue', 'amber', .25); talk(b, t, Z('talks')['voice'], 'Nobody can sing that high.', 'With respect: nobody.', '没人能唱那么高。', '恕我直言：没人。')
def chorus(s, t, b):
    T = s.start + t; g = lv(T); b.dye = (COLS[int(t / 2.6) % 8], COLS[(int(t / 2.6) + 3) % 8], .35 + .9 * g); b.shake = g * .5; ev = Z('ev'); cx, cy = 1010, 500; sp = 1.7
    for t0, t1, m, e in ev[(ev[:, 1] > T - sp) & (ev[:, 0] < T)]:      # the notes of the last two seconds, thrown outwards in eight directions
        r0, r1 = 100 + (T - min(t1, T)) / sp * 1000, 100 + (T - t0) / sp * 1000; a = (m - 40) / 48 * math.pi / 4
        for i in range(8): q = i * math.pi / 4 + (a if i % 2 else math.pi / 4 - a) + t * .10; b.line([(cx + r0 * math.cos(q), cy + r0 * math.sin(q)), (cx + r1 * math.cos(q), cy + r1 * math.sin(q))], col(m), (4 + 26 * e) * (.5 + r0 / 900), .9 - .5 * r0 / 1000)
    n = 7 + int(t / 3) * 2
    if t > 3: hide(b, [(110, 1080), (110, 740), (1920, 740), (1920, 1080)]) if 0 else None; [folk(b, x, 900 + 24 * math.sin(i * 1.7 + t * 4), .95, t, 60 + i, 0., sing=min(g * 1.4, 1) * (.55 + .45 * abs(math.sin(t * 6 + i)))) for i, x in enumerate(np.linspace(180, 1850, min(n, 17)))]
    b.oval(cx, cy, 40 + 70 * g, 40 + 70 * g, 'white')
def flail(b, x, y, k, t, v=1., turn=True): q = lambda d, p: bez((d * 150, 170), (d * (250 + 60 * math.sin(t * 7 * v + p)), 60 + 120 * math.sin(t * 8.3 * v + p)), (d * (300 + 90 * math.cos(t * 6.1 * v + p)), -40 + 230 * math.sin(t * 7.4 * v + p + 1))); ludwig(b, x, y, k, t, turn=turn, arms=[q(-1, 0.), q(1, 2.1)])
def evening(s, t, b):
    c = s.c; T = s.start + t; g = lv(T); he, stp = c(1) - .2, c(2) - .1
    if t < he: b.dye = ('amber', 'red', .4); players(b, t, 220, 1120, 420, 6, 'cyan', 1. if g > .05 else .3, look=.9 if t > c(0, 1) - .1 else 0.); players(b, t, 300, 1040, 680, 5, 'amber', 1. if g > .05 else .3, look=.9 if t > c(0, 1) - .1 else 0.); singer(b, 1340, 400, .85, t, 0., 'green'); sc(b, [(1240, 560), (1180 + 40 * math.sin(t * 6), 420 + 70 * math.cos(t * 6))], 'white', 10, 1, 231, t); ludwig(b, 1690, 520, .85, t, look=(-.9, .2), brow=1.); return
    b.dye = ('red', 'amber', .4 + .8 * g) if t < stp else ('blue', 'violet', .4); players(b, t if t < stp else stp, 200, 1820, 250, 11, 'cyan', 1. if t < stp else 0.); t < stp and river(b, T, span=2.5, now=1., y0=560, y1=80, a=.6); flail(b, 1010, 560, 1.15, t, 1. if t < stp + .8 else .8)
def turn(s, t, b):
    c = s.c; tr = c(0, 1) + 1.2; un = c(1, 1) - .2; en = c(2) - .2; b.dye = ('blue', 'violet', .45)
    if t < tr: u = ss(c(0, 1) - .3, c(0, 1) + 1.2, t); flail(b, 1010, 520, 1.15, t, .8 - .8 * u) if u < .8 else ludwig(b, 1010, 520, 1.15, t, turn=True); singer(b, lerp(1650, 1360, u), 440, 1.0, t, 0., 'rose', True, look=-.9); return
    if t < un: a = ss(tr, tr + 1.4, t); w = abs(math.cos(a * math.pi)); on(b, 1010, 0, (max(w, .15), 1.)); ludwig(b, 0, 520, 1.15, t, turn=a < .5, look=(0, 0), brow=.6 * (1 - a), smile=ss(tr + 2, tr + 3.2, t)); b.c.restore(); singer(b, 1380, 440, 1.0, t, 0., 'rose', True, look=-.9); return
    if t < en: u = ss(un, un + 1.4, t); b.dye = ('amber', 'rose', .3 + .6 * u); far = c(1, 2) + 2.6; house(b, t, 210, 4, .92, 1., True, n=11) if t < far else (house(b, t, 170, 2, .9, 1., True, n=10), ludwig(b, 1010, 600, 1.2, t, look=(.5 * math.sin(t * 1.3), -.3), smile=1.)); return
    b.dye = ('amber', 'green', .4); house(b, t, 330, 2, 1.15, 1., False, n=8); R = r_(4, 4)
    t > c(2, 1) and [(on(b, 260 + 300 * i, 160 + (t - c(2, 1)) ** 2 * 240 * R.uniform(.7, 1.2) - 120, 1., t * 2 + i), sc(b, [(-40, -54), (40, -54), (40, 54), (-40, 54), (-40, -54)], 'white', 7, 1, 240 + i, t, 2, False), b.c.restore()) for i in range(6)]
def since(s, t, b):
    c = s.c; T = s.start + t; g = lv(T); jp = c(2) - .2; A = [(c(0, 1) - .1, '1942', '', 'dim'), (s.w(0, 'Berlin') - .5, '1989', '', 'gold'), (c(1) - .1, '1974', '', 'dim'), (s.w(1, 'Europe') - 1.2, '1985', '', 'cyan')]
    if t < jp:
        now = [a for a in A if t > a[0]]; b.dye = ('red', 'red', .35) if now and now[-1][1] == '1942' else (('amber', 'cyan', .5) if not now or now[-1][1] != '1974' else ('green', 'green', .3)); hx, hy = 470, 560; P = bez((0, 90), (60, -60), (210, -120)); on(b, hx, hy, 1.35 + .10 * min(g * 2, 1)); sc(b, [(-150, 90), (150, 90), (150, 200), (-150, 200), (-150, 90)], 'amber', 10, 1, 251, t, 2, False); sc(b, bez((0, 90), (10, -40), (90, -60)), 'gold', 12, 1, 252, t); sc(b, [(80, -40), (250, -230)], 'gold', 10, 1, 253, t); sc(b, [(100, -80), (110, -300)], 'gold', 10, 1, 254, t); sc(b, ell(185, -270, 100, 56, 0, 6.3), 'gold', 10, 1, 255, t); b.c.restore()      # one horn, whoever winds it up
        river(b, T, 800, 1900, 800, 380, span=3.4, now=.05 + .95 * 1., k=.9, a=.75); now and b.text(now[-1][1], 1330, 290, 200, now[-1][3] if now[-1][3] != 'dim' else 'white'); return
    u = t - jp; b.dye = ('red', 'rose', .5); n = int(6 + 5 * u); k = max(1.15 - .13 * u, .34); w = 1780 / k / 120; R = r_(3, 9)
    nx = int(w); [folk(b, 150 + (i + .5 + (.5 if j % 2 else 0)) * 1780 / nx, 150 + j * 205 * k, k, t, 300 + (i * 7 + j * 31) % 200, 0., sing=.3 + .7 * abs(math.sin(t * 5 + i * .4))) for j in range(int(820 / (205 * k)) + 1) for i in range(nx) if j * nx + i < 150]
    t > c(2, 1) - .1 and (hide(b, ell(1010, 470, 360, 130)), b.text('10,000', 1010, 530, 170, 'gold'))
def inside(s, t, b):
    c = s.c; T = s.start + t; ex = Z('talks')['inside'][0] - .25; o = c(0, 1) - .2
    if t < ex:
        b.dye = ('blue', 'violet', .3) if t < o else ('amber', 'gold', .3 + .7 * ss(o, o + 2, t)); on(b, 1010, 500, 3.4)
        P = [(-60, 130), (-52, 86), (-88, 62), (-92, 34), (-112, 24), (-96, -14), (-92, -66), (-40, -112), (40, -112), (98, -60), (98, 20), (66, 74), (70, 130)]; sc(b, P, 'skin', 3.4, 1, 261, t, .8); [sc(b, bez((math.cos(q) * 98, -30 + math.sin(q) * 84), (math.cos(q + .1) * 122, -30 + math.sin(q + .1) * 104), (math.cos(q + .26) * 136, -26 + math.sin(q + .26) * 120)), 'white', 2.6, .95, 262 + i, t, .8) for i, q in enumerate(np.linspace(3.9, 7.2, 34))]; sc(b, [(-80, -26), (-62, -24)], 'white', 3, 1, 298, t, .5); b.c.restore()
        if t > o: river(b, T, 730, 1300, 640, 200, span=3.2, now=1., lo=48, hi=80, k=.62)
        return
    b.dye = ('amber', 'violet', .35); talk(b, t, Z('talks')['inside'], 'How did it sound?', "No. I'm asking you.", '听起来怎么样？', '不，我在问您。')
def credit(s, t, b):
    T = s.start + t; g = lv(T); end_ = s.dur; k = int(t * 13); b.dye = ('red', 'amber', .3 + .7 * g); b.shake = g * .4
    if t < 16.4:
        river(b, T, span=2.4, now=1., y0=1000, y1=120, a=.42, k=.9); L = [('This video was created', 260, 96), ('by Uio and Claude.', 410, 96), ('Thanks for watching!', 640, 110)]; n = k
        for tx, y, z in L: b.text(tx[:max(n, 0)], 1010, y, z, 'white' if y < 600 else 'gold'); n -= len(tx)
        t > 5.4 and b.text('感谢观看！', 1010, 830, 150, 'gold', 'zh'); return
    b.dye = ('amber', 'rose', .8); house(b, t, 170, 2, .9, 1., True, n=10); ludwig(b, 1010, 590 + 26 * abs(math.sin((t - 16.4) * 1.5)), 1.2, t, look=(0, .3), smile=1.)
SCENES = dict(hook=hook, title=title, books=books, poem=poem, first=first, scherzo=scherzo, slow=slow, crash=crash, no=no, tune=tune, voice=voice, chorus=chorus, evening=evening, turn=turn, since=since, inside=inside, credit=credit)
