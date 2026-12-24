"""What happens on the sand, shot by shot: python film.py ... shows it."""
import json
from shadows import *
T = timeline()['by']; WHITE_ = (255, 255, 255)
def z(s, l, tx, k=0):
    """When the narrator says these characters, in seconds from the start of the shot."""
    W_ = s.lines[l]['words']; q = ''.join(w[0] for w in W_); i = -1
    for _ in range(k + 1): i = q.index(tx, i + 1)
    n = 0
    for w in W_:
        if n >= i: return w[1] - s.start
        n += len(w[0])
def cam(x=0., z_=.1, h=9.2, back=10.1, fov=62.): return dict(eye=(x, h, z_ + back), to=(x, 0, z_), fov=fov)
def mv(a, b, k): k = ss(0, 1, k); return dict(eye=tuple(lerp(p, q, k) for p, q in zip(a['eye'], b['eye'])), to=tuple(lerp(p, q, k) for p, q in zip(a['to'], b['to'])), fov=lerp(a['fov'], b['fov'], k))
WIDE, MAP = cam(), cam(0, -.55, 14.4, 5.6)
DAY = dict(); DAWN = dict(az=140., el=7.5, sunc=(6.6, 3.2, 1.5), skyc=(.20, .25, .46)); NOON = dict(az=112., el=24., sunc=(4.6, 3.5, 2.3), skyc=(.24, .32, .48)); DUSK = dict(az=128., el=8., sunc=(6.4, 2.6, 1.0), skyc=(.22, .20, .42)); MOON = dict(az=124., el=15., sunc=(.72, .92, 1.45), skyc=(.045, .065, .13), sandc=(.60, .56, .52)); GREY = dict(az=118., el=17., sunc=(3.6, 3.1, 2.6), skyc=(.26, .30, .38))
def lt(a, b, k): D_ = dict(az=117., el=14., sunc=(6.4, 3.9, 1.9), skyc=(.20, .27, .44), sandc=(.74, .52, .32)); a, b = {**D_, **a}, {**D_, **b}; f = lambda p, q: tuple(lerp(x, y, k) for x, y in zip(p, q)) if isinstance(p, tuple) else lerp(p, q, k); return {n: f(a[n], b[n]) for n in a}
@functools.lru_cache(None)
def lines_():
    p = HERE / 'build/voices/lines.json'; return json.loads(p.read_text()) if p.exists() else {k: dict(f=list(1500 + 400 * np.sin(np.linspace(0, 7, 110))), e=[1.] * 110) for k in ('call', 'what', 'call2', 'come', 'cry-fr', 'cry-de')}
def length(k): return len(lines_()[k]['f']) / 100
def dunes(d, t, x0=-9.5, x1=9.5, z0=-7., z1=-4.1, secs=6., h=.95, name='voice', keep=1., pw=1.6, soft=3.2, still=None):
    """What is being said, standing up as sand: new on the right, older to the left. still = (from, to): one stretch of time, not moving."""
    S_ = spectrum(name); i0, i1, j0, j1 = int((x0 + 12.8) * K), int((x1 + 12.8) * K), int((z0 + 7.2) * K), int((z1 + 7.2) * K); w = i1 - i0; u = np.linspace(0, 1, w // 3); tm = t - (1 - u) * secs if still is None else lerp(still[0], still[1], u); k = tm * 100; a = np.stack([np.interp(k, np.arange(len(S_)), S_[:, i], 0, 0) for i in range(72)]).astype('f4') ** pw; a *= (np.exp(-(1 - u) * (1 - keep) * 2.) * np.clip(u / .06, 0, 1) * (1 if still else np.clip((1 - u) / .012, 0, 1)))[None]; a = blur(cv2.resize(a[::-1], (w, j1 - j0), interpolation=cv2.INTER_CUBIC), soft) * h; f = np.minimum(np.minimum(np.arange(j1 - j0), np.arange(j1 - j0)[::-1]) / 24, 1)[:, None]; d.H[j0:j1, i0:i1] += a * f; d.sm[j0:j1, i0:i1] = np.maximum(d.sm[j0:j1, i0:i1], np.clip(a * 7, 0, 1))
def far(d, t, a=1.): a > 0 and dunes(d, t, -11.5, 11.5, -7.1, -4.7, 8., .80 * a, keep=.5)
def crest(d, key, x0, x1, z0, dz, k, h=.30, w=.13, amp=1.):
    """A whistle or a cry: its pitch drawn as one thin crest."""
    if k <= 0 or amp <= 0: return
    q = lines_()[key]; f, e = np.array(q['f']), np.array(q['e']); f = (f - f.min()) / max(np.ptp(f), 1); n = len(f); X_ = np.linspace(x0, x1, n); m = max(int(n * min(k, 1)), 2); p = skia.Path(); on = False
    for i in range(0, m):
        if e[i] < .16: on = False; continue
        P_ = (X_[i], z0 - dz * f[i]); p.lineTo(*P_) if on else p.moveTo(*P_); on = True
    d.raise_(lambda c: c.drawPath(p, P(WHITE_, w=w)), h * amp, 3.6)
def circle(x, y, r): p = skia.Path(); p.addCircle(x, y, r); return p
def dots(d, pts, r, depth): 
    if len(pts): d.carve(lambda c: c.drawPoints(skia.Canvas.kPoints_PointMode, [skia.Point(float(a), float(b)) for a, b in pts], P(WHITE_, w=2 * r)), depth, 1.4, .3, .5)
def mounds(d, pts, r, h, soft=6.):
    if len(pts): d.raise_(lambda c: c.drawPoints(skia.Canvas.kPoints_PointMode, [skia.Point(float(a), float(b)) for a, b in pts], P(WHITE_, w=2 * r)), h, soft)
def sway(x, y): return 9 * math.sin(x * 1.1 + y)
# ------------------------------------------------------------------ a ravine
def noise(seed, *oct):
    """Soft hills of chance: (how many to the unit, how high) for each size."""
    R = np.random.default_rng(seed); return sum(a * cv2.resize(R.normal(0, 1, (int(14.4 * q) + 3, int(25.6 * q) + 3)).astype('f4'), (MW, MH), interpolation=cv2.INTER_CUBIC) for q, a in oct)
@functools.lru_cache(1)
def ravine():
    y, x = np.mgrid[0:MH, 0:MW].astype('f4'); x, y = (x - MW / 2) / K, (y - MH / 2) / K; c = .45 * np.sin(y * .7) + .2 * np.sin(y * 1.9 + 1); w = 1.75 + .28 * np.sin(y * 1.3 + 2); q = np.abs(x - c) - w + noise(3, (.55, .30), (1.4, .13), (3.5, .05)); k = np.clip((.30 - q) / 1.35, 0, 1); k = k * k * (3 - 2 * k); k2 = np.clip(k + noise(8, (.8, .035)) * np.minimum(k * 6, 1), 0, 1); s = np.floor(k2 * 5) / 5 + np.clip((k2 * 5 % 1) * 2.0 - .5, 0, 1) / 5; return (-2.7 * (.45 * s + .55 * k) + .16 * np.sin(x * .8 + 1) * np.cos(y * .6)).astype('f4')
def whistler(u, on): return person((-14, -10), (96 if on > .5 else 20, 214 if on > .5 else 8), skirt=True, hair=1, lean=-2 if on > .5 else sway(u, 0) * .1, turn=1)
def answerer(u, on, hat=True): return person((-96 if on > .5 else -18, -214 if on > .5 else -8), (14, 10), hat=hat, turn=-1, lean=sway(u, 2) * .1)
CALL = lambda s: s.e(0) + .35
REPLY = lambda s: s.e(2) + .30
def over_(d, key, sd, z0, k, amp):
    """A whistle that goes over the gap: a crest of sand on either side, and a bright thread in the air."""
    if amp <= 0: return
    q = lines_()[key]; f, e = np.array(q['f']), np.array(q['e']); f = (f - 1250) / 1550; n = len(f); X_ = np.linspace(-4.9, 5.6, n)[::sd]; m = max(int(n * min(k, 1)), 2); p = skia.Path(); on = False
    for i in range(m):
        if e[i] < .10: on = False; continue
        P_ = (X_[i], z0 - 2.5 * f[i]); p.lineTo(*P_) if on else p.moveTo(*P_); on = True
    gap = np.exp(-(np.clip(-ravine() - .25, 0, 9) / .12) ** 2); a, b = d.mask(lambda c: c.drawPath(p, P(WHITE_, w=.17)), 14)
    if b is None: return
    a = blur(a, 3.4) * gap[b]; d.H[b] += .46 * amp * a; d.sm[b] = np.maximum(d.sm[b], np.minimum(a * 1.5, 1)); m2 = np.zeros((MH, MW), 'f4'); a2, b2 = d.mask(lambda c: c.drawPath(p, P(WHITE_, w=.055)), 10); m2[b2] = blur(a2, 1.4) * amp; d.air = (np.clip(m2, 0, 1) * 255).astype('u1') if d.air is None else np.maximum(d.air, (np.clip(m2, 0, 1) * 255).astype('u1'))
def ravine_(d, t, c, light, A=(), B=(), extra=None):
    """A and B: (when, which whistle) for either side."""
    d.light(**light); d.begin(ravine()); on = lambda X: max([ss(a - .35, a - .1, t) * (1 - ss(a + length(k) + .1, a + length(k) + .5, t)) for a, k in X], default=0)
    for X, sd, z0 in ((A, 1, -.7), (B, -1, -.7)): [over_(d, k, sd, z0, (t - a) / length(k), 1 - ss(a + length(k) + .5, a + length(k) + 2.0, t)) for a, k in X if t > a]
    d.shadow(whistler(t, on(A)), -5.3, 2.3, 1.55); d.shadow(answerer(t, on(B)), 4.7, 1.9, 1.5); extra and extra(); return d.show(t, **c, wind=t, rip=.9)
def whistle(d, s, u, t):
    def huh(): d.write('啊？', 5.2, 3.2, 1.25, depth=.17, k=ss(z(s, 3, '啊') - .1, z(s, 3, '啊') + .5, u))
    c = mv(cam(-1.2, -.2, 7.6, 9.2), cam(-.4, 0, 8.6, 9.8), u / s.c(1)) if u < s.c(1) - .1 else mv(cam(-.4, 0, 8.6, 9.8), cam(1.6, .3, 7.4, 8.8), (u - s.c(1)) / (s.dur - s.c(1))); return ravine_(d, t, c, lt(DAWN, DAY, u / s.dur * .6), [(s.start + CALL(s), 'call')], [(s.start + REPLY(s), 'what')], huh)
def title(d, s, u, t):
    d.light(**lt(DAWN, DAY, .5 + .5 * u / s.dur)); d.begin(); k = ss(.4, 2.6, u); q = 1 - ss(s.dur - .8, s.dur - .1, u); sh = .05 * math.sin(u * 47) * (1 - k) * (u > .4)
    if k > 0: d.write('你说什么？', sh, .75, 2.9, depth=(.08 * ss(.4, 1.1, u) + .30 * k) * q, up=True, soft=8 - 5.2 * k)
    d.write('What did you say?', 0, 2.75, 1.05, 'AlegreyaSans', depth=.15 * q, k=ss(2.2, 4.0, u)); return d.show(t, **mv(cam(0, .3, 9.6, 5.4), cam(0, .3, 11.6, 6.6), u / s.dur), wind=t * 3)
# ------------------------------------------------------------------ an island; a brain seen from above
@functools.lru_cache(2)
def island():
    J = json.loads((HERE / 'build/geo/land10.geojson').read_text('utf8')); best = None
    for f in J['features']:
        g = f['geometry']
        for p in (g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]):
            a = np.array(p[0]); c = a.mean(0)
            if abs(c[0] + 17.23) < .12 and abs(c[1] - 28.11) < .12: best = a
    a = (best - (best.max(0) + best.min(0)) / 2) * (math.cos(math.radians(28.1)), -1); a = a / np.abs(a).max() * 4.3; m = np.zeros((MH, MW, 4), 'u1'); f = skia.Surface(m, colorType=skia.kRGBA_8888_ColorType); c = f.getCanvas(); c.translate(MW / 2, MH / 2 - 60); c.scale(K, K); c.drawPath(spl(a, True, .8), P(WHITE_)); f.flushAndSubmit(); m = m[..., 0] / 255.; e = cv2.distanceTransform((m > .5).astype('u1'), cv2.DIST_L2, 5) / K; y, x = np.mgrid[0:MH, 0:MW]; x, y = (x - MW / 2) / K, (y - MH / 2 + 60) / K; r, th = np.hypot(x, y), np.arctan2(y, x); v = np.abs(np.sin(th * 6.5 + noise(5, (.35, .55), (1.1, .22)) * np.minimum(r / 1.5, 1) + .4 * np.sin(th * 3))) ** .75; h = np.minimum(e / .16, 1) * .16 + (1.75 * (1 - np.exp(-e / 1.3))) * (.42 + .58 * v); return blur((np.where(m > .5, h, -.7)).astype('f4'), 2.2)
@functools.lru_cache(4)
def brain_(x0=0., z0=-1.2, k=1.):
    """Two halves with their folds, the forehead away from us."""
    y, x = np.mgrid[0:MH, 0:MW].astype('f4'); x, y = ((x - MW / 2) / K - x0) / k, ((y - MH / 2) / K - z0) / k; wd = 2.36 * (1 - .15 * np.clip(-y / 3.2, 0, 1) ** 2); r = np.sqrt((x / wd) ** 2 + (y / 3.2) ** 2); H_ = np.clip(1 - r ** 2.7, 0, 1) ** .5; gap = np.exp(-(x / .13) ** 2); w = noise(5, (1.5, 1.), (3., .32)); f = np.clip(1 - np.abs(np.sin(w * 2.3 + np.abs(x) * 1.1 + y * .6)) * 2.3, 0, 1); return ((H_ * 1.25 - .27 * f * np.minimum(H_ * 2, 1) - .95 * gap * H_) * k).astype('f4')
def BR(x, y, x0=0., z0=-1.2, k=1.): return x0 + x * k, z0 + y * k
def spot(d, x, y, r, h, u=0.): d.H += h * np.exp(-((d.X - x) ** 2 + (d.Z - y) ** 2) / (r * r)) * (1 + .22 * np.cos(np.hypot(d.X - x, d.Z - y) * 17 - u * 9))
def sides(d, k=1., z_=2.35, x=2.3): d.write('左', -x, z_, .8, depth=.13, k=k); d.write('右', x, z_, .8, depth=.13, k=k)
def rings(d, x, y, u, a=.10, far_=9., wl=.62):
    """Air that shakes, written in sand."""
    r = np.hypot(d.X - x, (d.Z - y) * 1.1); d.H += a * np.sin((r / wl - u * 1.6) * 2 * np.pi) * np.clip((u * wl * 1.6 - r) / .6, 0, 1) * np.exp(-r / far_) * np.clip((r - .5) / .5, 0, 1); d.sm = np.maximum(d.sm, np.clip((u * wl * 1.6 - r), 0, 1) * .8)
def gomera(d, s, u, t):
    b, c = s.c(1) - .3, s.c(2) - .3; b2 = s.c(1, 1) - .2
    if u < b:
        d.light(**DAY); d.begin(island()); q = s.c(0, 1); [crest(d, k, x0, x1, z0, .7, (u - a) / 1.4, .34, .10, 1 - ss(a + 2.0, a + 3.0, u)) for a, k, x0, x1, z0 in ((q + .2, 'call', -2.6, 1.6, -1.6), (q + 2.4, 'what', 1.8, -.8, .3))]; return d.show(t, **mv(cam(0, -.4, 13., 7.), cam(0, -.6, 7.4, 6.4), u / b), sea=0., wind=t)
    if u < b2:
        d.light(**DAY); d.begin(brain_()); x, y = BR(-1.85, -.75); a = ss(b + 1.4, b + 2.2, u); a2 = ss(z(s, 1, '说话') - .3, z(s, 1, '说话') + .5, u); crest(d, 'call', -7.6, -3.6, -1.2, 1., (u - b - .4) / 1.6, .3, .12); d.line(spl([(-7.4, 2.4), (-6, 2.0), (-4.6, 1.6), (-3.4, .8)], False), .5, .16, a2, 5); spot(d, x, y, .85, .34 * (.5 * a + .5 * a2) * (1 + .2 * math.sin(u * 9)), u); return d.show(t, **mv(cam(-.8, .2, 9.4, 8.4), cam(-1.4, -.2, 7.6, 6.8), (u - b) / (b2 - b)), wind=t)
    if u < c:
        d.light(**DAY); d.begin(); far(d, t); [d.shadow(child((-20, -10), (100, 216) if (u * 1.1 + i * .37) % 1.6 < 1.0 else (24, 10), i % 3, k=.62 + .03 * (i % 2), turn=1), -7.2 + 2.0 * i, 2.0 + .12 * (i % 2), 1.55) for i in range(7)]; [crest(d, 'call', -6.6 + 2. * i, -5.0 + 2. * i, -1.9 - .25 * (i % 2), .5, (u - b2 - .3 - .22 * i) / 1.1, .22, .08) for i in range(7)]; return d.show(t, **mv(cam(-.6, .2, 8.4, 9.), cam(.4, .2, 8.4, 9.), (u - b2) / (c - b2)), wind=t)
    e = s.c(2, 1); d.light(**DAY); d.begin(); far(d, t, .8); rings(d, -4.6, .3, max(u - e - .1, 0)); q = ss(z(s, 2, '一顿饭') - .9, z(s, 2, '一顿饭') + .2, u); d.shadow(person((-20, -14), (62, 118 + 12 * math.sin(u * 5)), True, 2, turn=1), -6.4, 2.3, 1.6); d.shadow(person((-16, -10), (16, 10), turn=-1), 3.5, 2.3, 1.6); q > 0 and d.shadow(bowl(u), 6.6, -.2, 1.35 * q, 235 * q); return d.show(t, **mv(cam(-.6, .2, 9., 9.6), cam(.8, .1, 8.4, 9.2), (u - c) / (s.dur - c)), wind=t)
# ------------------------------------------------------------------ sand is speech
@functools.lru_cache(8)
def pitch(a, b):
    """How the narrator's voice rises and falls between two moments: 100 values a second, 0 where there is no tone."""
    import soundfile as sf
    x, sr = sf.read(HERE / 'build/voice.wav'); x = x[int(a * sr):int(b * sr)]; q = 4; x = x[:len(x) // q * q].reshape(-1, q).mean(1); sr //= q; o = []
    for i in range(0, max(len(x) - 1200, 1), sr // 100): w = x[i:i + 600]; c = np.array([(w * x[i + l:i + l + 600]).sum() / (np.sqrt((w ** 2).sum() * (x[i + l:i + l + 600] ** 2).sum()) + 1e-6) for l in range(sr // 420, sr // 110)]); j = int(np.argmax(c > .92 * c.max())); j = j + int(np.argmax(c[j:j + 12])); o.append(sr / (j + sr // 420) if c.max() > .55 and np.sqrt((w ** 2).mean()) > .012 else 0.)
    return np.array(o)
def tones(s):
    """Four words, four slopes: (start, end, times, pitch) of each."""
    W_ = s.lines[1]['words'][:4]; o = []
    for i, w in enumerate(W_):
        a, b = w[1] - .05, (W_[i + 1][1] - .05 if i < 3 else w[2] + .25); p = pitch(a, min(b, a + .85)); k = np.flatnonzero(p > 0); k = k if len(k) > 6 else np.arange(6); v = np.interp(np.arange(k[0], k[-1] + 1), k, np.where(p[k] > 0, p[k], 200.)); v = np.convolve(np.pad(v, 5, 'edge'), np.ones(11) / 11, 'valid'); o.append((a - s.start, v))
    return o
def sand(d, s, u, t):
    a, b, c = s.c(1) - .3, s.c(2) - .3, s.c(2, 2) - .2; d.light(**DAY); d.begin()
    if u < a: dunes(d, t, -9.5, 7.2, -6.6, 2.4, 5.2, 1.5 * ss(0, .8, u), soft=4.5); return d.show(t, **mv(cam(1.5, -.4, 6.6, 9.4), cam(0, -.6, 9.0, 9.8), u / a), wind=t)
    if u < b:
        X_ = tones(s); lo, hi = min(v.min() for _, v in X_), max(v.max() for _, v in X_); e = s.c(1, 1)
        for i, (t0, v) in enumerate(X_):
            k = clamp((u - t0) / (len(v) / 100)); x0 = -6.6 + 3.55 * i
            if u > t0: q = [(x0 + 2.3 * j / len(v), .5 - 3.7 * math.log(p / lo) / math.log(max(hi / lo, 1.2))) for j, p in enumerate(v)]; d.ridge(part(spl(q[::5] + q[-1:], False), k), .40, .62, 1., 9.)
            d.write('妈麻马骂'[i], x0 + 1.15, 2.7, 1.25, depth=.17, k=ss(t0 - .1, t0 + .35, u)); u > e and d.write(('mā', 'má', 'mǎ', 'mà')[i], x0 + 1.15, 3.75, .62, 'AlegreyaSans', depth=.10, k=ss(e + .12 * i, e + .4 + .12 * i, u))
        return d.show(t, **mv(cam(0, .35, 8.6, 9.6), cam(0, .3, 9.2, 10.), (u - a) / (b - a)), wind=t)
    if u < c:
        k4 = ss(z(s, 2, '四成') - .4, z(s, 2, '四成') + .3, u); far(d, t)
        for i in range(10):
            x = -6.75 + 1.5 * i; k = ss(b + .1 + .07 * i, b + .5 + .07 * i, u); p = poly([(x - .5, .7), (x + .5, .7)]); on = i < 4 and k4 > 0
            if on: j = i % 4; A = [[(-.5, 0), (.5, 0)], [(-.5, .5), (.5, -.7)], [(-.5, -.1), (-.05, .6), (.5, -.6)], [(-.5, -.7), (.5, .6)]][j]; p = spl([(x + q[0], .7 + q[1] * k4 * 1.2) for q in A], False)
            d.ridge(p, .34, (.30 + .34 * on * k4), k, 7)
        return d.show(t, **mv(cam(0, -.2, 8.8, 9.8), cam(-.6, -.2, 8.2, 9.2), (u - b) / (c - b)), wind=t)
    m = z(s, 2, '叫成了马'); h_ = ss(m + .1, m + .5, u); far(d, t); d.shadow(person((-22, -14), (62, 116 + 10 * math.sin(u * 5)), True, 1), .2, 2.4, 1.75, 240 * (1 - h_)); d.shadow(horse(u, .5), .9, 2.4, 1.5, 240 * h_); d.write('妈', -5.4, 1.9, 1.9, depth=.18 * (1 - h_)); d.write('马', -5.4, 1.9, 1.9, depth=.18 * h_); d.shadow(person((-20, -12), (40, 100), turn=1), -8.2, 3.0, 1.5); return d.show(t, **mv(cam(-.6, .1, 8.6, 9.4), cam(-.3, .1, 7.8, 8.8), (u - c) / (s.dur - c)), wind=t)
# ------------------------------------------------------------------ seven thousand
@functools.lru_cache(1)
def seven():
    R = np.random.default_rng(7); n = 7000; i = np.arange(n) + .5; q = np.stack([(i * .7548776662) % 1, (i * .5698402910) % 1], 1); q += R.normal(0, .0016, q.shape); q = (q - .5) * (19., 10.2) + (0, -1.); return q[np.argsort(np.hypot(q[:, 0], (q[:, 1] + 1) * 1.6))]
@functools.lru_cache(1)
def land():
    """Every coast, as one path in map units: 110 degrees east is in the middle."""
    J = json.loads((HERE / 'build/geo/land50.geojson').read_text('utf8')); p = skia.Path()
    for f in J['features']:
        g = f['geometry']
        for q in (g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]):
            a = np.array(q[0], 'f8')
            if a[:, 1].max() < -56: continue
            if a[:, 0].mean() < -32: a[:, 0] += 360
            p.addPoly([skia.Point(*XY(*v)) for v in a], True)
    return p
def XY(lon, lat): return (lon - 112) * .076, -lat * .083 - .35
@functools.lru_cache(1)
def mapbase():
    m = np.zeros((MH, MW, 4), 'u1'); f = skia.Surface(m, colorType=skia.kRGBA_8888_ColorType); c = f.getCanvas(); c.translate(MW / 2, MH / 2); c.scale(K, K); c.drawPath(land(), P(WHITE_)); f.flushAndSubmit(); m = m[..., 0].astype('f4') / 255; R = np.random.default_rng(4); n = blur(cv2.resize(R.normal(0, 1, (36, 64)).astype('f4'), (MW, MH), interpolation=cv2.INTER_CUBIC), 3); return blur(m, 2.) * (.20 + .035 * n) - .42 * (1 - blur(m, 6.))
def count(d, s, u, t):
    b, c, e, f = (s.c(i) - .3 for i in (1, 2, 3, 3)); e = s.c(3) - .3; g = s.c(3, 2) - .3; d.light(**lt(DAY, NOON, u / s.dur))
    if u < b:
        q = z(s, 0, '七千') - .3; d.begin(); k = ss(q - .6, q + 1.5, u); pts = seven()[:int(7000 * k)]; dots(d, pts, .032, .12); v = s.c(0, 1)
        if u > v:      # nobody can say where one ends
            for i, (x, y, r) in enumerate(((-2.2, -.9, 2.4), (1.1, -1.2, 2.6), (3.9, -.2, 2.0))): k2 = ss(v + .3 * i, v + 1.2 + .3 * i, u); w = [(x + r * (1 + .16 * math.sin(a * 3 + u * 1.7 + i) + .10 * math.sin(a * 5 - u * 2.3)) * math.cos(a), y + .72 * r * (1 + .16 * math.sin(a * 2 - u * 1.9 + i)) * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 26, endpoint=False)]; d.line(spl(w), .12, .17, k2)
        return d.show(t, **mv(cam(0, -.6, 6.4, 7.), cam(0, -.6, 9.6, 9.6), u / b * 1.3), wind=t)
    if u < e:
        if u > c:      # of the four who speak English, three learned it
            q = z(s, 2, '三个') - .1; d.begin(); far(d, t, .8); d.write('English', 0, -1.2, 1.5, 'AlegreyaSans', depth=.17, k=ss(c + .1, c + 1.0, u)); [d.shadow(person((-18, -10), (18 + (40 if i else 0), 10 + (100 if i else 0)), i % 2 == 1, i % 3), -5.4 + 3.4 * i, 2.0, 1.45, 240 * ss(c + .2 + .15 * i, c + .6 + .15 * i, u)) for i in range(4)]; [d.write('学', -5.3 + 3.4 * i, 3.5, .95, depth=.15, k=ss(q + .15 * i, q + .4 + .15 * i, u)) for i in (1, 2, 3)]; return d.show(t, **mv(cam(0, .1, 8.8, 9.6), cam(0, .1, 8.2, 9.2), (u - c) / (e - c)), wind=t)
        d.begin(); far(d, t, .8); g3 = lambda n, x0, nc: [(x0 + .72 * (i % nc), -3.4 + .72 * (i // nc)) for i in range(n)]; A = [(g3(12, -7.2, 3), z(s, 1, '十二个'), '普通话', '12'), (g3(6, -4.2, 2), z(s, 1, '六个'), '西班牙语', '6'), (g3(5, -2.0, 2), z(s, 1, '五个'), '英语', '5')]; Z_ = A[0][0] + A[1][0] + A[2][0] + g3(77, .4, 11); mounds(d, Z_[:int(100 * ss(b, b + 1.0, u))], .17, .16, 4)
        for X_, q, nm, nn in A:
            if u > q - .2: k = out(clamp((u - q + .2) / .5)); mounds(d, X_, .25, .52 * k, 6.); x = float(np.mean([p[0] for p in X_])); d.write(nn, x, 1.4, 1.15, 'AlegreyaSans', depth=.15, k=k); d.write(nm, x, 2.5, .50, depth=.10, k=k)
        return d.show(t, **mv(cam(0, -.1, 9.4, 9.8), cam(-1.2, 0, 8.4, 9.0), (u - b) / (c - b)), wind=t)
    if u < g:
        h2 = s.c(3, 1) - .1; d.begin(); far(d, t, .6); R = np.random.default_rng(3); B_ = [(-6.6 + 1.32 * (i % 5) + .4 * ((i // 5) % 2), -3.1 + 1.45 * (i // 5)) for i in range(20)]; mounds(d, B_[:int(20 * ss(e + .2, e + 1.4, u)) + 1], .46, .55, 12); d.line(poly([(0, -4.4), (.05, 3.2)]), .12, .2, ss(e, e + .5, u)); q = seven(); q = q[(q[:, 0] > .5) & (q[:, 0] < 8.2) & (q[:, 1] > -4.2) & (q[:, 1] < 2.3)]; dots(d, q[:int(len(q) * ss(h2, h2 + 1.6, u))], .034, .13); d.write('一半', -4.0, 3.55, .75, depth=.12, k=ss(e + .8, e + 1.3, u)); d.write('一半', 4.0, 3.55, .75, depth=.12, k=ss(h2 + .9, h2 + 1.4, u)); return d.show(t, **mv(cam(0, .1, 9.8, 10.), cam(.6, .1, 9.2, 9.6), (u - e) / (g - e)), wind=t)
    b_, pts = png(); d.begin(b_); q = z(s, 3, '八百') - 1.2; dots(d, pts[:int(840 * ss(q, q + 1.6, u))], .046, .20); return d.show(t, **mv(cam(0, -.3, 10.5, 6.6), cam(1.5, -.2, 7.6, 5.2), (u - g) / (s.dur - g)), sea=0., wind=t)
@functools.lru_cache(1)
def png():
    """New Guinea with its islands, and 840 places east of the border."""
    J = json.loads((HERE / 'build/geo/land50.geojson').read_text('utf8')); p = skia.Path(); f_ = lambda a: (a - (143.6, -6.4)) * (.66, -.66)
    for f in J['features']:
        g = f['geometry']
        for q in (g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]):
            a = np.array(q[0], 'f8'); c = a.mean(0)
            if 128 < c[0] < 158 and -13 < c[1] < 2: p.addPoly([skia.Point(*v) for v in f_(a)], True)
    m = np.zeros((MH, MW, 4), 'u1'); s = skia.Surface(m, colorType=skia.kRGBA_8888_ColorType); c = s.getCanvas(); c.translate(MW / 2, MH / 2); c.scale(K, K); c.drawPath(p, P(WHITE_)); s.flushAndSubmit(); m = m[..., 0].astype('f4') / 255; R = np.random.default_rng(1); n = blur(cv2.resize(np.abs(R.normal(0, 1, (60, 110))).astype('f4'), (MW, MH), interpolation=cv2.INTER_CUBIC), 3); e = np.minimum(cv2.distanceTransform((m > .5).astype('u1'), cv2.DIST_L2, 5) / 60, 1); o = []; x0 = f_(np.array((141., 0)))[0]
    while len(o) < 840:
        x, y = R.uniform(x0 + .08, 11), R.uniform(-5, 5); i, j = int((y + 7.2) * K), int((x + 12.8) * K)
        if e[i, j] > .12 and all((x - a) ** 2 + (y - b) ** 2 > .0065 for a, b in o[-260:]): o.append((x, y))
    return blur(m, 2.5) * .20 + e * n * .17 - .5 * (1 - blur(m, 9.)), np.array(sorted(o, key=lambda v: v[0]))
# ------------------------------------------------------------------ rivers
IE = [((46, 48), (36, 49), (26, 50), (15, 52), (6, 50.5), (-2, 52.5)), ((-2, 52.5), (-8, 57), (-14, 62), (-19, 65)), ((15, 52), (14, 46), (12, 42)), ((6, 50.5), (2, 46), (-5, 40)), ((26, 50), (24, 44), (22, 39)), ((36, 49), (40, 56), (60, 57), (85, 56)), ((46, 48), (55, 42), (56, 36), (53, 31)), ((55, 42), (66, 36), (74, 31), (80, 26), (90, 24))]
ST = [((112, 35), (106, 35.5), (100, 33), (93, 31), (86, 30)), ((100, 33), (98, 27), (96, 21), (95, 17)), ((112, 35), (114, 31), (113, 27), (112, 23)), ((112, 35), (117, 38), (121, 42))]
AN = [((121, 23.5), (122.5, 18), (122, 11), (120, 3), (114, -3), (108, -6)), ((108, -6), (92, -9), (72, -13), (56, -17), (47, -19)), ((122, 11), (132, 1), (146, -3), (158, -9), (170, -16), (180, -17)), ((180, -17), (190, -13), (198, 3), (204, 20)), ((190, -13), (212, -17), (232, -24), (250, -27))]
def river(d, B, k, w=.34, dep=.30):
    """Branches after the first grow from the place where they leave it."""
    for i, b in enumerate(B): q = ss(.0 if i == 0 else .22 + .06 * i, .55 if i == 0 else min(.55 + .08 * i, 1.), k); W2 = w * (1.25 if i == 0 else .85); q > 0 and d.line(spl([XY(*v) for v in b], False), W2, dep, q, 2.4, .22)
def wake(d, B, k):
    for i, b in enumerate(B):
        q = ss(.19 * i, .19 * i + .24, k)
        if q > 0: p = part(spl([XY(*v) for v in b], False), q); d.raise_(lambda c: c.drawPath(p, (lambda w: (w.setPathEffect(skia.DashPathEffect.Make([.22, .10], 0.)), w)[1])(P(WHITE_, w=.075))), .30, 1.6)
def along(B, k):
    """Where the boat is, and which way it looks."""
    i = min(int(k * len(B)), len(B) - 1); f = min(k * len(B) - i, 1); m = skia.PathMeasure(spl([XY(*v) for v in B[i]], False), False); p, tn = m.getPosTan(m.getLength() * f); return (p.x(), p.y()), tn.x()
def rivers(d, s, u, t):
    a, b, e, f, g = (s.c(i) - .3 for i in (1, 2, 3, 4, 5))
    if u < a: d.light(**NOON); d.begin(); far(d, t); d.shadow(person((-26, 50), (30, 96 + 6 * math.sin(u * 3)), hair=2, turn=1), -3.6, 2.7, 1.75); d.write('Sanskrit', 2.4, 1.2, 1.5, 'AlegreyaSans', depth=.15, k=ss(.6, 2.2, u)); d.write('1786', 2.4, 3.0, 1.1, 'AlegreyaSans', depth=.12, k=ss(.2, 1.0, u)); return d.show(t, **mv(cam(-.4, .1, 8.6, 9.4), cam(.2, .1, 8.0, 9.0), u / a), wind=t)
    if u < b:
        d.light(**NOON); d.begin(); q = s.c(1, 2); W_ = [('trayas', -4.7, z(s, 1, 'trayas')), ('tres', 0., z(s, 1, 'tres')), ('treis', 4.7, z(s, 1, 'treis'))]; [d.write(w, x, 2.6, 1.3, 'AlegreyaSans', depth=.17, k=ss(q_ - .1, q_ + .5, u)) for w, x, q_ in W_]; k = ss(q - .2, q + 2.4, u); src = (.4, -5.2)
        for _, x, _ in W_: p = spl([(x, 1.2), (x * .86, -.4), (x * .52 + .2, -2.2), (x * .16 + .3, -4.0), src], False); k > 0 and (d.line(p, .42, .34, k, 5, .5), d.water(part(p, k), .30 if k < 1 else .30))
        k2 = ss(q + 2.0, q + 3.2, u); k2 > 0 and (d.bump(*src, 1.0, -.40 * k2), d.line(circle(*src, 1.0), .16, -.10 * k2, 1., 6)); return d.show(t, **mv(cam(0, .3, 8.8, 9.4), cam(0, -.6, 9.4, 9.8), (u - a) / (b - a)), wind=t)
    d.light(**lt(NOON, DAY, .4)); d.begin(mapbase()); k1, k2, k3 = ss(b + .4, z(s, 2, '冰岛') + .8, u), ss(e + .1, e + 3.6, u), ss(z(s, 4, '台湾') - .2, z(s, 4, 'dimy') + .8, u); river(d, IE, k1); river(d, ST, k2, .31); wake(d, AN, k3)
    def lab(tx, lon, lat, q, size=.85, sea_=False): x, y = XY(lon, lat); d.write(tx, x, y, size, 'AlegreyaSans' if ord(tx[0]) < 0x3000 else 'MaShan', depth=.62 if sea_ else .13, up=sea_, k=ss(q - .15, q + .35, u), soft=1.5)
    if u > g:      # Basque: a pool, and no river goes to it
        d.light(**DAY); d.begin(); far(d, t, .7); w = [(1.5 * (1 + .10 * math.sin(3 * a + 1) + .06 * math.sin(5 * a)) * math.cos(a), -.2 + 1.05 * (1 + .10 * math.sin(3 * a + 1) + .06 * math.sin(5 * a)) * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 18, endpoint=False)]; k = ss(g + .3, g + 1.3, u); d.carve(lambda c: c.drawPath(spl(w), P(WHITE_)), .36 * k, 7, .5); k > .5 and d.water(spl([(a * .92, -.2 + (b_ + .2) * .92) for a, b_ in w])); q = z(s, 5, '巴斯克') - .1; d.write('euskara', 0, 2.9, 1.5, 'AlegreyaSans', depth=.17, k=ss(q, q + .8, u)); v = s.c(5, 1); [d.write('?', x, y, 1.1, 'AlegreyaSans', depth=.13, k=ss(v + .3 * i, v + .3 + .3 * i, u)) for i, (x, y) in enumerate(((-4.6, -.6), (4.4, -1.8), (5.6, 1.6)))]; return d.show(t, **mv(cam(0, 0, 7.2, 8.0), cam(0, .1, 9.4, 9.8), (u - g) / (s.dur - g)), wind=t)
    if u > e: lab('三', 113, 45, z(s, 3, '三'), 1.2); lab('sum', 80, 38, z(s, 3, 'sum'), .95)
    if u > f: lab('lima', 141, 28, z(s, 4, 'lima'), .95, True); lab('lima', 141, 10, z(s, 4, 'lima', 1), .95, True); lab('lima', 206, 27, z(s, 4, 'lima', 2), .95, True); lab('dimy', 62, -30, z(s, 4, 'dimy'), .95, True); q = k3 * .999; (x, y), tx = along(AN, q); d.shadow(boat(u), x, y, .62, 235, kx=1 if tx > 0 else -1)
    C1, C2, C3 = cam(-5.6, -3.0, 8.6, 5.4), cam(-.6, -2.4, 7.6, 5.2), cam(2.0, -.6, 14.0, 6.4); c = mv(MAP, C1, (u - b) / 2.5) if u < e else mv(C1, C2, (u - e) / 2.2) if u < f else mv(C2, C3, (u - f) / 2.4); return d.show(t, **c, sea=0., wind=t)
# ------------------------------------------------------------------ tea
LANDWAY = [((113, 34), (104, 36), (94, 40), (80, 41), (68, 39), (60, 37), (52, 35)), ((68, 39), (60, 46), (50, 52), (38, 56)), ((94, 40), (88, 31), (82, 27), (77, 28))]
SEAWAY = [((118, 24), (112, 14), (106, 3), (104, -5), (88, -9), (68, -16), (50, -28), (32, -36), (19, -36), (10, -22), (-6, -2), (-18, 14), (-17, 32), (-11, 45), (-3, 50), (4, 52.5))]
def tea(d, s, u, t):
    b, e = s.c(1) - .3, s.c(2) - .3; q = s.c(1, 1) - .2; d.light(**lt(NOON, DAY, .6))
    if u < b: d.begin(); far(d, t); d.write('茶', 0, 1.7, 3.6, depth=.26, k=ss(.7, 1.8, u), soft=2.4); d.shadow(bowl(u), 4.4, 2.0, 1.2); return d.show(t, **mv(cam(0, -.1, 7.2, 8.2), cam(.4, -.1, 8.0, 8.8), u / b), wind=t)
    if u < e:
        d.begin(mapbase()); k = ss(b + .5, z(s, 1, '喝茶') + .4, u); k2 = ss(q + .5, z(s, 1, 'tea') + .1, u); PT = []
        for i, B in enumerate(LANDWAY):
            m = skia.PathMeasure(spl([XY(*v) for v in B], False), False); L = m.getLength(); kk = ss(.0 if i == 0 else .35 + .1 * i, .62 if i == 0 else .9, k)
            for j in range(int(L * kk / .13)): p, tn = m.getPosTan(j * .13); sx = .035 * (1 if j % 2 else -1); PT.append((p.x() - tn.y() * sx, p.y() + tn.x() * sx))
        dots(d, PT, .038, .15); wake(d, SEAWAY, k2 * .24 / .24 if k2 < 1 else 1.)
        def lab(tx, lon, lat, q_, size=.9, sea_=False): x, y = XY(lon, lat); d.write(tx, x, y, size, 'AlegreyaSans' if ord(tx[0]) < 0x3000 else 'MaShan', depth=.62 if sea_ else .13, up=sea_, k=ss(q_ - .15, q_ + .35, u), soft=1.5)
        lab('茶', 106, 27, b + .1, 1.2); lab('cha', 97, 43, z(s, 1, 'cha')); lab('chāy', 50, 29, z(s, 1, '波斯人')); lab('chai', 44, 60, z(s, 1, '俄国人')); lab('chai', 78, 20, z(s, 1, '印度人')); lab('te', 127, 22, z(s, 1, 'te'), .9, True); lab('thee', -6, 62, z(s, 1, '荷兰人'), .8, True); lab('tea', -18, 50, z(s, 1, 'tea'), .9, True)
        if .0 < k < 1 and u < q + 1: m = skia.PathMeasure(spl([XY(*v) for v in LANDWAY[0]], False), False); p, _ = m.getPosTan(m.getLength() * ss(0, .62, k)); [d.shadow(camel(u + i, 1.), p.x() + .75 * i, p.y() - .02 * i, .42, 235, kx=-1) for i in range(3)]
        if k2 > 0: (x, y), tx = along(SEAWAY, min(k2, .999)); d.shadow(ship(u), x, y, .55, 235, kx=1 if tx > 0 else -1)
        return d.show(t, **mv(mv(MAP, cam(-2.6, -2.9, 9.4, 5.6), (u - b) / 2.5), cam(-4.0, -1.9, 13.6, 5.6), (u - q) / 2.6), sea=0., wind=t)
    a, c_ = z(s, 2, '骆驼') - .6, z(s, 2, '坐船') - .5; d.begin(); far(d, t); d.shadow(person((-20, -12), (66, 122), hat=True, turn=-1), 5.6, 1.9, 1.6); d.shadow(person((-60, -120), (18, 10), hair=2, turn=1), -5.6, 1.9, 1.6); [d.write(w, x, 2.7, 1.05, 'AlegreyaSans', depth=.15, k=ss(q_, q_ + .5, u)) for w, x, q_ in (('chai', -2.2, a + .2), ('tea', 2.2, c_ + .2))]; u > a and d.shadow(camel(u), -2.5 + .25 * (u - a), .5, .95, 235 * ss(a, a + .4, u)); u > c_ and d.shadow(ship(u), 2.1 + .2 * (u - c_), .5, .95, 235 * ss(c_, c_ + .4, u)); return d.show(t, **mv(cam(0, .1, 8.8, 9.4), cam(0, .1, 8.2, 9.0), (u - e) / (s.dur - e)), wind=t)
# ------------------------------------------------------------------ where it lives
def brain(d, s, u, t):
    a, b, e, f, g = (s.c(i) - .3 for i in (1, 2, 3, 4, 5)); d.light(**GREY)
    if a < u < b:
        d.begin(); far(d, t); d.shadow(person((-10, -20), (10, 20), turn=1), -3.6, 2.6, 1.7); q = z(s, 1, 'tan'); [d.write('?', 5.6 - .1 * i, 1.0 - 1.6 * i + 2.0, 1.2 - .1 * i, 'AlegreyaSans', depth=.14, k=ss(a + 1.2 + .5 * i, a + 1.5 + .5 * i, u)) for i in range(3)]; d.shadow(person((-50, -100), (14, 8), hat=True, turn=-1), 6.2, 2.6, 1.6); [d.write('tan', -.5 + .4 * i, 2.4 - 1.5 * i, 1.6 - .25 * i, 'AlegreyaSans', depth=.2, k=ss(q + .5 * i, q + .3 + .5 * i, u)) for i in range(3)]; return d.show(t, **mv(cam(0, .1, 8.6, 9.2), cam(.2, .1, 7.8, 8.6), (u - a) / (b - a)), wind=t)
    d.begin(brain_()); BX, BY = BR(-1.45, -1.35); sides(d, ss(b, b + .6, u) if u < e else 1.)
    if u < a: spot(d, *BR(math.cos(u * 1.4) * 1.6, math.sin(u * 1.9) * 1.8), .55, .22, u); return d.show(t, **mv(cam(0, .2, 10.4, 8.8), cam(0, .1, 8.6, 7.8), u / a), wind=t)
    if u < e: q, q2 = z(s, 2, '伤在') - .2, s.c(2, 1); k = ss(q, q + .7, u); d.bump(BX, BY, .60, -1.0 * k); d.line(circle(BX, BY, .92), .10, .20, k); d.write('前', 0, -4.75, .75, depth=.12, k=k); k2 = ss(q2 + 1.2, q2 + 2.2, u); spot(d, *BR(-1.7, .35), 1.2, .22 * k2, u); c = mv(cam(0, .1, 8.6, 7.8), cam(-1.4, -1.2, 5.6, 5.4), (u - b) / (q - b + .8)) if u < q2 else mv(cam(-1.4, -1.2, 5.6, 5.4), cam(0, .1, 8.8, 7.8), (u - q2) / 1.6)
    elif u < f:
        q = s.c(3, 1) - .1; k = ss(z(s, 3, '偏在左') - .2, z(s, 3, '偏在左') + .5, u); S4 = [((0, 0), (1, 0)), ((0, .4), (1, -.5)), ((0, 0), (.45, .5), (1, -.5)), ((0, -.5), (1, .5))]; two = ss(q + .4, q + 1.2, u)
        for i in range(4): y = -3.1 + 1.25 * i; hw = 1.95 * math.sqrt(1 - ((y + 1.2) / 3.2) ** 2); ln = hw - .42; [d.ridge(spl([((-hw if sd < 0 else .42) + ln * p, y + .42 * v) for p, v in S4[i]], False), .12, .30 * kk, 1., 3.5) for sd, kk in ((-1, k), (1, two)) if kk > 0]
        c = mv(cam(0, .1, 8.8, 7.8), cam(0, -.1, 8.0, 7.2), (u - e) / (f - e))
    elif u < g:
        q, q2 = z(s, 4, '伤了') - .2, s.c(4, 1) - .1; k = ss(q, q + .7, u); d.bump(BX, BY + .3, .66, -1.0 * k); d.line(circle(BX, BY + .3, .98), .10, .20, k); w = u * 2.4; F = [.5 + .5 * math.sin(w + i * 1.3) for i in range(5)]; al = 235 * (1 - ss(q + .5, q + 1.3, u)); d.shadow(hand(F, 1.1, -14 + 8 * math.sin(w), .95), 6.0, 1.9, 1.5, al); d.shadow(hand(F[::-1], 1.1, 12 + 8 * math.sin(w + 1), .95, -1), -6.0, 1.9, 1.5, al); u > q2 and d.shadow(person((-16, -10), (52, 188) if u > q2 + .6 else (24, 60), turn=1), 5.8, 2.4, 1.6, 235 * ss(q2, q2 + .5, u)); c = mv(cam(0, -.1, 8.0, 7.2), cam(.4, .1, 8.8, 8.4), (u - f) / 2.)
    else: spot(d, *BR(-1.8, -.5), 1.25, .34 * ss(z(s, 5, '是语言') - .3, z(s, 5, '是语言') + .6, u), u); c = mv(cam(.4, .1, 8.8, 8.4), cam(-.7, -.2, 7.4, 7.2), (u - g) / (s.dur - g))
    return d.show(t, **c, wind=t)
def gene(d, s, u, t):
    a, b = s.c(0, 1) - .2, s.c(1) - .3; d.light(**DAY); d.begin()
    if u < b:
        q = z(s, 0, '错了') - .1; k = ss(a - 1.2, a + 1.6, u); far(d, t, 1 - k)
        if u < a + .6: [d.shadow((person((-16, -9), (16, 9), i % 2 == 0, i % 3) if i < 5 else child(hair=i % 3)), -6.8 + 1.55 * i, 2.5 + .1 * (i % 2), 1.35, 235 * (1 - ss(a - .3, a + .5, u)) * (.45 if i % 2 and u > z(s, 0, '一半') else 1.)) for i in range(9)]
        if k > 0:
            n = 26
            for sg in (0, math.pi): d.ridge(spl([(-9.2 + 18.4 * i / 40, -.9 + 1.7 * math.sin(i * .55 + sg)) for i in range(41)], False), .20, .34, k, 5)
            for i in range(n):
                x = -8.8 + 17.6 * i / n; w = 1.7 * math.sin((x + 9.2) / 18.4 * 40 * .55); bad = i == 14
                if (x + 9.2) / 18.4 < k and abs(w) > .5: e = ss(q, q + .4, u) if bad else 0; d.ridge(poly([(x + .5 * e, -.9 - w * .86), (x - .3 * e, -.9 + w * .86)]), .10, .20 - .42 * e, 1., 2.6)
            x = -8.8 + 17.6 * 14 / n; u > q and (d.line(circle(x, -.9, 2.15), .13, .20, ss(q, q + .8, u)), d.write('G', x - .9, 2.8, 1.1, 'AlegreyaSans', depth=.17, k=ss(q + .3, q + .6, u)), d.write('A', x + .9, 2.8, 1.1, 'AlegreyaSans', depth=.17, k=ss(q + .9, q + 1.2, u)), d.line(poly([(x - .3, 2.45), (x + .35, 2.45)]), .10, .14, ss(q + .6, q + .9, u)))
        return d.show(t, **mv(cam(-.8, .2, 9., 9.4), cam(.7, .1, 8., 8.6), u / b), wind=t)
    c = s.c(1, 1) - .1; A = [(mouse, -5.6, 1.75, z(s, 1, '老鼠')), (lambda v: bird(v), -2.2, 1.6, z(s, 1, '鸟')), (croc, 2.6, 1.35, z(s, 1, '鳄鱼'))]; far(d, t); q = z(s, 1, '回电话')
    if u < c: d.write('语言基因', 0, 1.6, 2.1, depth=.22, k=ss(z(s, 1, '语言基因') - .2, z(s, 1, '语言基因') + .6, u)); d.line(poly([(-4.6, 2.2), (4.6, 2.1)]), .14, .18, ss(z(s, 1, '语言基因') + .7, z(s, 1, '语言基因') + 1.2, u))
    else: d.write('语言基因', 0, -1.6, 1.5, depth=.20); [d.shadow(f(u) if f is not mouse else mouse(u, .3), x, 2.0, k_, 235 * ss(q_ - .3, q_ + .1, u)) for f, x, k_, q_ in A]; u > q - .4 and d.shadow(phone(0.), 6.8, 2.2, 1.35, 240 * ss(q - .4, q, u))
    return d.show(t, **mv(cam(0, -.1, 8.4, 9.), cam(.5, .1, 8.0, 8.8), (u - b) / (s.dur - b)), wind=t)
CRY = lambda s: (z(s, 0, '往上扬') + .35, z(s, 0, '往下落') + .35)
def baby_(d, s, u, t):
    b, e, f, g = (s.c(i) - .3 for i in (1, 2, 3, 3)); g = s.c(3) - .3; d.light(**lt(DAWN, DAY, .7)); d.begin()
    if u < b:
        q1, q2 = CRY(s); far(d, t, .7); d.shadow(baby(ss(q1 - .2, q1 + .2, u) * (1 - ss(q1 + 1.2, q1 + 1.6, u))), -5.6, 2.1, 2.0); d.shadow(baby(ss(q2 - .2, q2 + .2, u) * (1 - ss(q2 + 1.2, q2 + 1.6, u))), 2.0, 2.1, 2.0, 235 * ss(q2 - 1.6, q2 - 1.0, u))
        for (key, x, q, nm) in (('cry-fr', -4.6, q1, 'France'), ('cry-de', 3.0, q2, 'Deutschland')): crest(d, key, x, x + 3.4, .7, 2.3, (u - q) / length(key), .50, .26); d.write(nm, x + .9, 3.15, .68, 'AlegreyaSans', depth=.11, k=ss(q - 1.1, q - .6, u))
        return d.show(t, **mv(cam(-2.0, .2, 7.8, 8.8), cam(.3, .2, 8.6, 9.4), u / b), wind=t)
    if u < e:
        q = s.c(1, 1); R = np.random.default_rng(5); PT = [(-7.4 + .78 * (i % 20) + .39 * ((i // 20) % 2), -3.5 + .74 * (i // 20)) for i in range(160)]; keep = R.random(160) < .24; k = ss(q + .3, q + 2.2, u); mounds(d, [p for p, h in zip(PT, keep) if h], .20, .46, 5); mounds(d, [p for p, h in zip(PT, keep) if not h], .20, .46 * (1 - .93 * k), 5); d.shadow(baby(.3 + .3 * math.sin(u * 3)), 0, 3.6, 1.7); return d.show(t, **mv(cam(0, .1, 8.8, 9.4), cam(0, .1, 8.2, 9.), (u - b) / (e - b)), wind=t)
    if u < g:
        q, v = z(s, 2, '七'), s.c(2, 2) - .2; tv = ss(v, v + .5, u); far(d, t, .8 * (1 - tv)); d.shadow(baby(.5 * abs(math.sin(u * 3.2)) * (1 - tv)), -3.8, 2.6, 2.0)
        if tv < 1: d.shadow(person((-74 - 12 * math.sin(u * 4), -128 - 16 * math.sin(u * 4)), (24, 12), True, 1, turn=-1), 2.4, 2.8, 1.6, 235 * (1 - tv)); [d.write(w, x, .1, 1.8, depth=.2 * (1 - tv), k=ss(q_ - .1, q_ + .3, u)) for w, x, q_ in (('七', -1.6, q), ('西', 5.6, z(s, 2, '西')))]
        if tv > 0:
            def screen(c, p): c.drawPath(poly([(-.95, -.35), (.95, -.35), (.95, -1.75), (-.95, -1.75)], True), st(p, .13)); c.drawPath(poly([(-.4, -.35), (-.7, 0)]), st(p, .08)); c.drawPath(poly([(.4, -.35), (.7, 0)]), st(p, .08)); c.save(); c.translate(0, -.45); c.scale(.7, .7); person((-74 - 12 * math.sin(u * 4), -128 - 16 * math.sin(u * 4)), (24, 12), True, 1, turn=-1)(c, p); c.restore()
            d.shadow(screen, 2.6, 2.6, 1.5, 235 * tv); x = z(s, 2, '一点儿') - .1; [d.line(poly(l_), .20, .20, ss(x + .15 * i, x + .4 + .15 * i, u)) for i, l_ in enumerate((((.4, -1.4), (5.8, 2.0)), ((5.8, -1.4), (.4, 2.0))))]
        return d.show(t, **mv(cam(-.4, .3, 8.4, 9.2), cam(.4, .3, 8.0, 8.8), (u - e) / (g - e)), wind=t)
    k = ss(g, g + 1.6, u); d.shadow(baby(.4 * k), -.6, 2.5, 2.1); d.shadow(person((-50 * k - 14, -100 * k - 10), (16, 10), True, 1, lean=-9 * k, turn=-1), lerp(5.0, 1.8, k), 2.6, 1.8); far(d, t); return d.show(t, **mv(cam(.4, .2, 8.2, 9.), cam(.3, .1, 7.2, 8.2), (u - g) / (s.dur - g)), wind=t)
# ------------------------------------------------------------------ hands: here the sand is silent until somebody writes in it
def trail(i, reg):
    """What a hand leaves behind: first every child in a way of its own, then the same figure, the same size, in rows."""
    R = np.random.default_rng(40 + i); f = [(0, 0), (.35, -.62), (.8, -.35), (.55, .25), (1.05, .35), (1.35, -.25)]; w = [(a * R.uniform(.5, 1.5) + R.normal(0, .22), b * R.uniform(.4, 1.7) + R.normal(0, .25)) for a, b in f]; return [(lerp(a[0], b[0], reg), lerp(a[1], b[1], reg)) for a, b in zip(w, f)]
def hands(d, s, u, t):
    a, b, e = (s.c(i) - .3 for i in (1, 2, 3)); d.light(**lt(GREY, DAY, ss(b, s.dur, u))); d.begin()
    if u < a: return d.show(t, **mv(cam(0, 0, 9., 9.6), cam(0, 0, 8.2, 9.), u / a), wind=t)
    if u < b:
        q = s.c(1, 1) - .2; k = ss(q, q + .8, u); A = [(-6.6, 1.9), (-2.4, -.6), (1.6, 2.3), (5.6, -.2)]
        for i, (x, y) in enumerate(A): x2, y2 = -5.2 + 1.9 * i, 2.2; d.shadow(child((-14, -8), (14, 8), i % 3, turn=0), lerp(x, x2, k), lerp(y, y2, k), 1.6); u < q + 1 and d.line(poly([(x - 1.2, y + .5), (x - 1.2, y - 2.0), (x, y - 3.0), (x + 1.4, y - 2.0), (x + 1.4, y + .5)], True), .10, .15 * (1 - k), ss(a + .2 + .2 * i, a + 1.0 + .2 * i, u))
        if k > 0: d.shadow(person((-60, -110), (16, 10), hair=2, turn=-1), 5.4, 2.4, 1.7, 235 * k); [d.line(spl([(3.0 + .7 * j, -1.2), (3.3 + .7 * j, -1.0), (3.6 + .7 * j, -1.2)], False), .11, .14 * (1 - ss(z(s, 1, '没教会'), z(s, 1, '没教会') + .8, u)), ss(q + 1.4 + .3 * j, q + 1.7 + .3 * j, u)) for j in range(3)]
        return d.show(t, **mv(cam(-.4, .1, 9.2, 9.8), cam(.3, .2, 8.4, 9.2), (u - a) / (b - a)), wind=t)
    g = s.c(2, 1); reg = ss(g + .4, g + 4.0, u); n = 30
    for i in range(n):
        x, y = -7.6 + 2.65 * (i % 6), -4.2 + 1.55 * (i // 6); t0 = b + .3 + .28 * i if i < 14 else g + .3 + .26 * (i - 14); R = np.random.default_rng(i); jx, jy = R.normal(0, .42) * (1 - reg), R.normal(0, .36) * (1 - reg); u > t0 and d.line(spl([(x + jx + p, y + jy + q) for p, q in trail(i, reg)], False), .13, .17, ss(t0, t0 + 1.1, u), 2.0)
    m = 2 if u < g else 4
    for i in range(m):
        w = u * (2.0 + .3 * i) + i * 2; F = [.55 + .45 * math.sin(w * 1.2 + j * 1.1) for j in range(5)]; x = (-4.6, 4.4, -1.4, 7.4)[i] + .5 * math.sin(w * .6); small = 1. if i < 2 else .74; al = 235 * (ss(g + .4 * (i - 2), g + .8 + .4 * (i - 2), u) if i > 1 else ss(b, b + .5, u)); d.shadow(hand(F, 1.15, 14 * math.sin(w * .8), small, 1 if i % 2 else -1), x, 3.4 + .3 * math.sin(w * .5), 1.9, al)
    k = ss(e, s.dur - 1, u); return d.show(t, **mv(cam(.2, .4, 8.6, 9.4), cam(0, -.2, 11.0, 10.2), (u - b) / (s.dur - b)), wind=t)
# ------------------------------------------------------------------ what one has to mind
def compass(d, k, x=0., y=-.6, r=3.2, turn=0.):
    d.line(circle(x, y, r), .10, .15, k); [d.line(poly([(x + r * .86 * math.cos(a), y + r * .86 * math.sin(a)), (x + r * 1.06 * math.cos(a), y + r * 1.06 * math.sin(a))]), .09, .15, k) for a in np.arange(16) * math.pi / 8 + turn]; [d.write(c, x + (r + .75) * math.cos(a + turn), y + (r + .62) * math.sin(a + turn) + .3, .85, depth=.15, k=ss(.4, 1, k)) for c, a in zip('东南西北', (0, math.pi / 2, math.pi, -math.pi / 2))]
def ways(d, s, u, t):
    b, e, f, g, h_ = (s.c(i) - .3 for i in (1, 2, 3, 4, 5)); d.light(**lt(DAY, DUSK, .3 * u / s.dur)); d.begin()
    if u < f:
        k = ss(b - .4, b + 1.2, u); q, v = s.c(1, 2) - .1, z(s, 1, '东北偏北') - .2; far(d, t, .7 * (1 - k)); lost = ss(e + .3, e + .9, u); tr = lost * .9 * math.sin((u - e) * 2.1); k > 0 and compass(d, k, 0, -.7, 3.0, tr); a = math.radians(-67.5); L_ = ss(v, v + .7, u) * (1 - lost); L_ > 0 and (d.line(poly([(0, -.7), (2.6 * math.cos(a), -.7 + 2.6 * math.sin(a))]), .22, .22, L_, 3), d.line(poly([(2.6 * math.cos(a + .28) * .78, -.7 + 2.6 * math.sin(a + .28) * .78), (2.6 * math.cos(a), -.7 + 2.6 * math.sin(a)), (2.6 * math.cos(a - .28) * .78, -.7 + 2.6 * math.sin(a - .28) * .78)]), .22, .22, ss(.8, 1, L_), 3))
        if u > q - .3: d.shadow(person((-18, -10), (70, 130 + 8 * math.sin(u * 4)), hair=2, turn=1), -6.0, 2.7, 1.6, 235 * ss(q - .3, q + .1, u)); d.shadow(person((-150, -165) if v < u < e else (-70 * lost - 14, -170 * lost - 8), (14 + 55 * lost, 10 + 160 * lost), hat=True, turn=-1 if lost < .3 else math.sin(u * 5)), 5.6, 2.7, 1.6, 235 * ss(q + .3, q + .8, u))
        if u < b: [d.shadow(person((-15 - 10 * i, -9), (15, 9 + 50 * i), i % 2 == 0, i % 3, turn=(-1) ** i), -4.8 + 3.2 * i, 2.4, 1.6) for i in range(4)]
        return d.show(t, **mv(cam(0, .1, 8.6, 9.6), cam(0, .1, 9.2, 9.8), u / 3) if u < e else mv(cam(0, .1, 9.2, 9.8), cam(.5, .1, 8.4, 9.2), (u - e) / 3), wind=t)
    if u < h_:
        far(d, t, .6); q = z(s, 3, '狗咬') - .2; r = clamp((u - q) / 1.2); d.shadow(person((-60 * ss(.4, .8, r) - 14, -120 * ss(.4, .8, r) - 8), (60 * ss(.4, .8, r) + 14, 110 * ss(.4, .8, r) + 8), walk=.5 * ss(.4, .8, r), turn=1), 1.2 + .9 * ss(.5, 1, r), .9, 1.5); d.shadow(dog(u * (2 if r < .7 else .5), 1.), lerp(-7., -.35, out(r)), .9, 1.45); K_ = [('看', '看见的'), ('听', '听见的'), ('猜', '猜的'), ('传', '别人说')]
        for i, (c, w) in enumerate(K_): q2 = z(s, 3, w) - .15; k = ss(q2, q2 + .4, u); d.write(c, -4.8 + 3.2 * i, 2.95, 1.05, depth=.18, k=k); k > 0 and d.line(circle(-4.8 + 3.2 * i, 2.52, .92), .09, .14, k)
        if u > g: k = ss(g + .7, g + 1.3, u); d.line(circle(4.8, 2.52, .92), .09, -.12 * k, 1.); d.shadow(person((-22, -12), (52, 196), hat=True, lean=3), 6.6, 1.9, 1.5, 235 * k)
        return d.show(t, **mv(cam(0, .3, 8.8, 9.6), cam(.4, .3, 8.4, 9.2), (u - f) / (h_ - f)), wind=t)
    q = s.c(5, 1) - .2; n = int(100 * ss(h_ + .5, h_ + 2.6, u)); mounds(d, [(-7.3 + .6 * (i % 14) , -3.6 + .72 * (i // 14)) for i in range(n)], .16, .40, 4); mounds(d, [(3.6 + 1.5 * (i % 3), -2.0 + 2.0 * (i // 3)) for i in range(int(6 * ss(q, q + 1., u) + .01))], .42, .62, 11); d.line(poly([(1.9, -4.4), (1.95, 2.9)]), .10, .14, ss(q - .3, q + .2, u)); d.write('100', -3.4, 3.0, 1.1, 'AlegreyaSans', depth=.15, k=ss(h_ + 1.2, h_ + 1.8, u)); d.write('6', 5.1, 3.0, 1.1, 'AlegreyaSans', depth=.15, k=ss(q + .5, q + .9, u)); far(d, t, .5); return d.show(t, **mv(cam(-1.0, .0, 8.8, 9.6), cam(.4, .0, 8.8, 9.6), (u - h_) / (s.dur - h_)), wind=t)
def speed(d, s, u, t):
    b = s.c(1) - .3; q = s.c(0, 1); d.light(**DAY); d.begin(); v = z(s, 0, '越南语') - .2; k1, k2 = ss(.6, 1.2, u), ss(v, v + .6, u); w = .55 if u > q else 1
    for j, (z0, step, r, h, k, spd) in enumerate(((-3.5, .62, .17, .30, k1, 3.1), (.5, 1.86, .52, .66, k2, 2.05))):
        if k > 0: X_ = [x for x in (((i * step + u * spd) % 22.) - 14. for i in range(int(22 / step) + 1)) if -9 < x < 4.6]; mounds(d, [(x, z0 + .12 * math.sin(i * 2.4)) for i, x in enumerate(X_)], r, h * k, 4 if j == 0 else 13)
    g = clamp((u - 1.0) / (z(s, 1, '三十九') - 1.0)) ** .8; [(d.bump(6.3, z0, .55 + .75 * g, .16 + 1.10 * g * k)) for z0, k in ((-3.5, k1), (.5, k2))]
    if k1 > 0: d.write('español', -4.6, -1.75, .95, 'AlegreyaSans', depth=.13, k=k1); d.write('tiếng Việt', -3.6, 2.75, .95, 'AlegreyaSans', depth=.10, k=k2)
    m = z(s, 1, '三十九') - .2; u > m and d.write('39', 6.3, 3.7, 1.35, 'AlegreyaSans', depth=.18, k=ss(m, m + .5, u)); return d.show(t, **mv(cam(-.4, .0, 9.0, 9.8), cam(.6, .0, 9.0, 9.8), u / s.dur), wind=t)
NHUH = 10
HUHS = lambda s: [s.e(1) + .45 + .50 * i for i in range(NHUH)]
def huh(d, s, u, t):
    a, b, e, f = (s.c(i) - .3 for i in (1, 2, 3, 4)); d.light(**DAY); d.begin()
    if u < a:
        q = z(s, 0, '掉在地上'); k = ss(q - .3, q + .8, u); g = s.c(0, 1); dunes(d, t, -9.5, 7.2, -6.0, .6, 5.2, 1.2 * (1 - .75 * ss(g, g + 1, u))); u < g + 1 and [d.bump(lerp(7.4, 7.4 - .8 * i, k), lerp(-1.5, 2.2 + .5 * (i % 3), k), .30 + .12 * i, .42 * k * (1 - ss(g, g + 1, u))) for i in range(5)]
        if u > g: v = z(s, 0, '一分半'); d.line(circle(0, 1.0, 2.0), .13, .18, ss(g, g + .8, u)); an = -math.pi / 2 + 2 * math.pi * 1.4 * ss(g + .6, s.e(0) + .2, u); d.line(poly([(0, 1.0), (1.55 * math.cos(an), 1.0 + 1.55 * math.sin(an))]), .16, .22, 1.); [d.line(poly([(1.7 * math.cos(x), 1. + 1.7 * math.sin(x)), (1.95 * math.cos(x), 1. + 1.95 * math.sin(x))]), .08, .15, 1.) for x in np.arange(12) * math.pi / 6]
        return d.show(t, **mv(cam(1.2, .2, 8.2, 9.2), cam(0, .4, 8.4, 9.2), u / a), wind=t)
    if u < b or u > f:
        H_ = HUHS(s); k0 = 1. if u < b else ss(f, f + .6, u)
        for i in range(NHUH):
            x, y = -7.0 + 3.05 * (i % 5) + .1, -5.4 + 3.6 * (i // 5); q = H_[i]
            if u > q and (HERE / f'build/voices/huh{i}.wav').exists(): n = len(spectrum(f'voices/huh{i}')) / 100 - 1; dunes(d, 0, x - .1, x + 2.3, y, y + 2.9, h=1.05 * out(clamp((u - q) / .35)) * k0, name=f'voices/huh{i}', still=(-.05, max(n, .3) * clamp((u - q) / .35)), pw=1.7, soft=5)
        if u > f: q = s.c(4, 1); d.write('啊？', 0, 3.4, 1.9, depth=.24, k=ss(q, q + .7, u))
        return d.show(t, **(mv(cam(0, -.6, 8.6, 8.8), cam(0, -.5, 9.8, 9.4), (u - a) / (b - a)) if u < b else mv(cam(0, -.2, 9.8, 9.6), cam(0, .1, 9.0, 9.2), (u - f) / 4)), wind=t)
    if u < e:
        W_ = [('狗', -4.6, z(s, 2, '狗'), 'MaShan'), ('dog', 0., z(s, 2, 'dog'), 'AlegreyaSans'), ('inu', 4.5, z(s, 2, 'inu'), 'AlegreyaSans')]; q = s.c(2, 1) - .2; k = 1 - ss(q, q + .5, u); [d.write(w, x, 2.7, 1.7, f_, depth=.2 * k, k=ss(q_ - .1, q_ + .35, u)) for w, x, q_, f_ in W_]
        for w, x, q_, _ in W_: k > 0 and u > q_ and dunes(d, 0, x - 1.4, x + 1.4, -3.0, .4, h=1.1 * k * out(clamp((u - q_) / .4)), still=(s.start + q_ - .03, s.start + q_ + .42), soft=4.5)
        u > q and [dunes(d, 0, x - 1.6, x + 1.6, -3.6, .6, h=1.15 * ss(q, q + .5, u), name=f'voices/huh{i}', still=(-.05, .55), pw=1.7, soft=5) for i, x in ((0, -4.6), (1, 0.), (2, 4.5)) if (HERE / f'build/voices/huh{i}.wav').exists()]; u > q + .5 and [d.write(w, x, 2.7, 1.5, f_, depth=.2, k=ss(q + .5 + .2 * i, q + .8 + .2 * i, u)) for i, (w, x, f_) in enumerate((('啊？', -4.6, 'MaShan'), ('huh?', 0., 'AlegreyaSans'), ('¿eh?', 4.5, 'AlegreyaSans')))]; d.shadow(dog(u, .3), -8.4, 3.6, 1.3, 235 * k); return d.show(t, **mv(cam(0, .2, 8.8, 9.2), cam(0, .1, 8.2, 8.8), (u - b) / (e - b)), wind=t)
    q = s.c(3, 1) - .1; far(d, t); d.shadow(person((-20, -12), (62, 116 + 14 * math.sin(u * 6)), True, 1, turn=1), -4.2, 2.6, 1.75); d.shadow(person((-18, -10), (18, 10) if u < q else (56, 205), hat=True, lean=4 * ss(q, q + .5, u), turn=-1), 2.6, 2.4, 1.7)
    if u > q: k = ss(q, q + .6, u); d.raise_(lambda c: c.drawPath(poly([(3.8, 3.0), (6.2, 3.0), (6.2, 1.7), (3.8, 1.7)], True), P(WHITE_)), .75 * k, 6); d.write('字典', 5.0, 2.75, .8, depth=.14, k=k)
    return d.show(t, **mv(cam(0, .1, 8.6, 9.4), cam(.3, .1, 8., 8.8), (u - e) / (f - e)), wind=t)
def last(d, s, u, t):
    b, e = s.c(1) - .3, s.c(2) - .3; k = ss(0, e, u); d.light(**lt(DUSK, MOON, k)); d.begin(); q = z(s, 0, '变少'); PT = seven(); R = np.random.default_rng(11); go = R.random(7000); m = ss(q - .4, q + 3.0, u) * .44; on = PT[go > m]; off = PT[(go <= m)]; f_ = 1 - ss(e - .6, e + 1.6, u)
    dots(d, on, .034, .13 * f_); g = ss(e, e + 1., u)
    if u > e: x, y = -1.2, 1.6; d.shadow(person((-15, -8), (15, 8) if u > s.e(2) - .4 else (40, 80 + 8 * math.sin(u * 3)), lean=sway(u, 0) * .08, turn=1), x, y, 1.9, 235 * g); dunes(d, t, -9.5, 8.5, -6.6, -2.9, 7., .70 * g * (1 - ss(s.e(2) + .3, s.e(2) + 3.2, u)))
    return d.show(t, **mv(mv(cam(0, -.6, 9.6, 9.8), cam(0, -.6, 11.2, 10.6), u / e), cam(-.8, .1, 7.6, 8.8), (u - e) / 3.) if u < e + 3 else mv(cam(-.8, .1, 7.6, 8.8), cam(-.8, -.3, 11.4, 11.0), (u - e - 3) / (s.dur - e - 3)), wind=t, glint=.5, expo=.60)
KIDS = lambda s: [s.e(1) + .35 + .95 * i for i in range(5)]
def back(d, s, u, t):
    b, e = s.c(1) - .3, s.c(2) - .3; g = s.c(0, 1); K_ = KIDS(s); d.light(**lt({**MOON, 'az': 128.}, DAY, ss(0, g + 2, u))); d.begin(); far(d, t, .7); n = 2 if u < g else 7; k = ss(g, g + 2, u)
    if u < e:
        for i in range(8): x = -7.0 + 1.95 * i; al = 235 * (ss(.5, 1.5, u) if i in (3, 4) else ss(g + .4 + .22 * i, g + 1.0 + .22 * i, u)); w = max([1 - abs(u - q - .25) / .4 for q in K_] + [0]); d.shadow(child((-20 - 110 * w * (i % 2), -10 - 150 * w * (i % 2)), (20 + 110 * w * (1 - i % 2), 10 + 150 * w * (1 - i % 2)), i % 3, .62 + .03 * (i * 7 % 3)), x, 2.7 + .15 * (i % 2), 1.55, al)
        for i, (w, q) in enumerate(zip(('ʻekahi', 'ʻelua', 'ʻekolu', 'ʻehā', 'ʻelima'), K_)): u > q - .1 and (mounds(d, [(-6.0 + 3.0 * i + .42 * (j - i / 2), -2.0) for j in range(i + 1)], .17, .5 * out(clamp((u - q + .1) / .3)), 4), d.write(w, -6.0 + 3.0 * i, -.4, .78, 'AlegreyaSans', depth=.14, k=ss(q - .05, q + .35, u)))
        return d.show(t, **mv(cam(0, .2, 7.8, 9.0), cam(0, .0, 9.0, 9.8), u / 6), wind=t, glint=.8)
    k = ss(e, e + 1.0, u); d.write('lima', 0, .3, 2.6, 'AlegreyaSans', depth=.26, k=ss(z(s, 2, 'lima') - .3, z(s, 2, 'lima') + .4, u)); q = s.c(2, 1); p = spl([(-9.5, 2.9), (-4, 2.3), (1, 2.8), (6, 2.2), (11, 2.7)], False); d.line(p, 1.5, .30, ss(q - 1.0, q + .6, u), 9, .3); d.water(part(p, ss(q - 1.0, q + .6, u)), 1.25); u > q - .5 and d.shadow(boat(u), -5.8 + 1.7 * (u - q + .5), 2.2, 1.2, 240 * ss(q - .5, q, u)); return d.show(t, **mv(cam(0, .1, 8.4, 9.2), cam(.4, .1, 8.0, 9.0), (u - e) / (s.dur - e)), wind=t)
LASTCALL = lambda s: ((s.start + .7, 'call'), (s.start + 2.7, 'what'), (s.start + 3.9, 'call2'), (s.start + s.e(0) + .5, 'come'))
def end(d, s, u, t):
    L_ = LASTCALL(s); q = s.start + s.e(0) + .5; return ravine_(d, t, mv(cam(0, 0, 8.2, 9.6), cam(0, -.2, 10.2, 10.8), u / s.dur), lt(DAY, DUSK, .4 + .6 * u / s.dur), [L_[0], L_[2]], [L_[1], L_[3]])
def credit(d, s, u, t): d.light(**lt(DUSK, MOON, .25 * u / s.dur)); d.begin(); d.write('Uio & Claude', 0, -.9, 1.9, 'AlegreyaSans', depth=.24, up=True, soft=2.6, k=ss(.3, 1.4, u)); d.write('谢谢观看', 0, 1.1, 1.35, depth=.18, k=ss(1.3, 2.3, u)); d.write('Thanks for watching', 0, 2.5, .9, 'AlegreyaSans', depth=.13, k=ss(1.9, 2.9, u)); d.write('啊？', 5.6, 3.9, .8, depth=.11, k=ss(4.0, 4.5, u)); return d.show(t, **mv(cam(0, .5, 10.4, 6.4), cam(0, .5, 11.4, 7.0), u / s.dur), wind=t)
SCENES = dict(whistle=whistle, title=title, gomera=gomera, sand=sand, count=count, rivers=rivers, tea=tea, brain=brain, gene=gene, baby=baby_, hands=hands, ways=ways, speed=speed, huh=huh, last=last, back=back, end=end, credit=credit); _s = {}
def picture(t, w=W, h=H):
    if (w, h) not in _s: _s[w, h] = Table(w, h)
    d = _s[w, h]; s = at(t); d.f = round(t * FPS); im = SCENES[s.id](d, s, t - s.start, t); D = timeline()['duration']; f = ss(0, 1.2, t) * (1 - ss(D - 1.5, D - .1, t)); return im if f >= 1 else (im * f).astype('u1')
