"""Which picture is seen when, and how the camera moves, tied to the spoken words.

A beat is one view. P shows a photograph, S a studio picture with things added to it, Q pictures of a row one after the other, F film. cam = ((second,
x, y, width), ...) is the centre of the window in the picture, from 0 to 1, and how much of its width it shows. A value that is a function gets
the seconds since the beat began.
"""
from look import *
from notes import N
def val(v, u): return v(u) if callable(v) else v
STAGE = dict(ink=True, note=None, man=1.)                                            # the pale studio: dark letters
def P(t, k, a, b=None, d=8., push=(.005, 0., .016), **o):
    """A photograph. a, b: the window at the start and after d seconds; without b it comes a little closer."""
    b = b or (a[0], a[1], a[2] * .93); return dict(dict(t=t, kind='plate', k=k, cam=((t, *a), (t + d, *b)), push=push, dis=.45, note=N.get(k), ink=False, man=1.), **o)
def S(t, k, a=(.5, .5, 1.), b=None, d=9., **o):
    """A studio picture. Where the dark box fills the foot of the screen, the letters are white."""
    if k in ('boxin', 'bigin', 'lensin', 'brass'): o = {'ink': False, 'man': 1., **o}
    return dict(P(t, k, a, b, d), **dict(STAGE, push=(.004, 0., .010)), **o) if not set(o) & {'note', 'push', 'ink', 'man'} else dict(P(t, k, a, b, d), **{**dict(STAGE, push=(.004, 0., .010)), **o})
def Q(t, name, f, a=(.5, .5, 1.), b=None, d=9., **o): return S(t, None, a, b or a, d, **{**dict(seq=(name, f), push=(0., 0., 0.)), **o})
def F(t, name, a=(.5, .5, 1.), b=None, d=8., speed=1., start=0., **o): return P(t, None, a, b or a, d, push=(0., 0., 0.), **{**dict(film=(name, start, speed), note=N.get(name)), **o})

FACES = dict(niepce=(.555, .33), daguerre=(.56, .33), talbot=(.54, .31), alhazen=(.53, .26), barbaro=(.41, .245), petzval=(.50, .235), barnack=(.49, .445), land=(.40, .235), eastman=(.47, .235), maxwell=(.45, .265), lumiere=(.57, .27), sasson=(.49, .265), chopin=(.52, .215), wellington=(.49, .24), veteran=(.47, .435), jackson=(.50, .36), cornelius=(.59, .335), willy=(.36, .30))
def E(t, k, a=.96, b=None, d=5., sx=.5, sy=.34, **o):
    """A portrait: the eyes stay where they are on the screen, above the subtitles, while the camera comes closer. a, b: how much of the width it shows."""
    x, y = FACES[k]; r = shape(k); w = lambda z: (x + (.5 - sx) * z, y + (.5 - sy) * z * r * H / W, z); return P(t, k, w(a), w(b or a * .72), d, **o)

# ---------------------------------------------------------------- light in the studio
WARM, COOL = (1., .80, .48), (1., .42, .34)
TOP, TOE = (.065, .02, .372), (.065, -.135, .030)                                     # two places on the near boot
def through(p, h=HOLE, x=None): p, h = np.array(p), np.array(h); d = h - p; return h + d * ((x or SCREEN[0]) - h[0]) / d[0]
def cross(u, a=TOP, b=TOE, k=.55):
    """Two rays from the boot through the hole to the back wall, each drawn in its time."""
    o = []
    for p, c, t0 in ((a, WARM, 0.), (b, COOL, 1.3)):
        q = through(p); g = clamp((u - t0) / .9); o += [ray(p, HOLE, c, k, 0., clamp(g * 1.7))] if g > 0 else []; o += [ray(HOLE, q, c, k, 0., clamp(g * 1.7 - .7) / 1.)] if g > .42 else []
    return o
def bundle(u, pts=((TOP, WARM, 0.), (TOE, COOL, 1.6)), n=7, r=.032, k=.26):
    """All the rays that leave one point and go through the glass: they meet again in one point."""
    o = []
    for p, c, t0 in pts:
        q = through(p); g = clamp((u - t0) / 1.5)
        for i in range(n):
            h = (HOLE[0], HOLE[1], HOLE[2] + r * (2 * i / (n - 1) - 1)); o += [ray(p, h, c, k, 0., clamp(g * 2))] if g > 0 else []; o += [ray(h, q, c, k, 0., clamp(g * 2 - 1))] if g > .5 else []
    return o
def scatter(u, n=46, seed=8):
    """Light falls on the boots and flies off in every direction."""
    R = np.random.default_rng(seed); o = []; src = np.array((-1.3, -1.6, 2.1))
    for p in ((.065, -.02, .30), (.065, -.03, .16), (-.06, -.14, .05)):
        g = clamp(u / .7); o.append(ray(src + (np.array(p) - src) * .55, p, (1., .96, .88), .55 * (1 - ss(5, 7, u) * .5), 0., g))
        for i in range(n // 3): a, b = R.uniform(0, 6.28), R.uniform(-.15, 1.2); d = np.array((math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b))); o.append(ray(p, np.array(p) + d * R.uniform(.5, .95), COOL, .30, clamp((u - 1.1 - R.random() * .8) * .5) * .6, clamp((u - .6 - R.random() * .8) * 1.3)))
    for i in range(12): y, z = R.random(2); q = np.array((.526, .277, 0)) + np.array((.188, -.353, 0)) * y + np.array((.039, .021, .418)) * (.1 + .8 * z); o.append(ray((.065, -.02, .10 + .22 * R.random()), q, COOL, .38, 0., clamp((u - 1.6 - .1 * i) * 1.5)))
    return o
@lru_cache(8)
def many(n):
    """What the paper gets when light comes from n holes at once: n pictures, each in another place."""
    c = cv2.resize(seen(1), (360, 270), interpolation=cv2.INTER_AREA); R = np.random.default_rng(12); o = np.zeros_like(c)
    for i in range(n): x, y = (0, 0) if n == 1 else R.uniform(-1, 1, 2) * (190, 130) * min(1, n / 12 + .25); o += cv2.warpAffine(c, np.float32([[1, 0, x], [0, 1, y]]), (360, 270), borderMode=cv2.BORDER_REFLECT)
    return o[::-1, ::-1] / n
SHEET = dict(o=(.526, .277, .0), u=(.188, -.353, 0), v=(.0388, .0206, .4177))
def on_paper(u):
    N_ = (1, 2, 4, 9, 25, 160); i = min(int(max(u, 0) / .62), len(N_) - 1); n = N_[i]; return [sheet(SHEET['o'], SHEET['u'], SHEET['v'], f'many {n}', ss(0, .4, u) * .9, 1., 1.25, .004, lambda: rgb4(many(n)))]
def nothing(u): return {}

# ---------------------------------------------------------------- the silver plate
def _plate():
    w, h, lean = .36, .27, math.pi / 2 - 1.33; z = np.array((0, math.sin(lean), math.cos(lean))); y = np.array((0, math.cos(lean), -math.sin(lean))); o = np.array((-w / 2, 0, 0)) - y * .0014; return dict(o=tuple(o), u=(w, 0, 0), v=tuple(z * h))
@lru_cache(40)
def coming(k, step, n=30):
    """A daguerreotype that comes out of the metal: the lights first, in patches."""
    im = cv2.resize(image(k), (1200, 900), interpolation=cv2.INTER_AREA).astype('f4') / 255; g = im.mean(2) ** 2.2; R = np.random.default_rng(3); f = sum(cv2.resize(R.random((int(900 / s) + 2, int(1200 / s) + 2)).astype('f4'), (1200, 900), interpolation=cv2.INTER_CUBIC) * a for s, a in ((260, .5), (90, .3), (30, .2))); u = step / n; w = np.clip((u * 2.3 - (1 - g) * .8 - (f - f.min()) / np.ptp(f) * .5) / .55, 0, 1); w = w * w * (3 - 2 * w); x_, y_ = np.linspace(0, 1, 1200)[None, :, None], np.linspace(0, 1, 900)[:, None, None]; base = np.array((.99, 1., 1.03)) * (.085 + .46 * np.clip(1 - (x_ * .8 + y_ * .9), 0, 1) ** 1.4 + .10 * np.clip(x_ + y_ - 1.35, 0, 1)); tone_ = g[..., None] * np.array((.78, .76, .74)) + .010; return (base * (1 - w[..., None]) + tone_ * w[..., None]).astype('f2')
def on_plate(k, f):
    def d(u): s_ = int(round(clamp(f(u)) * 30)); q = _plate(); return [sheet(q['o'], q['u'], q['v'], f'coming {k} {s_}', .93, 1., 1., .003, lambda: rgb4(coming(k, s_)))]
    return d

# ---------------------------------------------------------------- the phone
def _phone():
    from studio import PHONE as Q_
    w, h, d = .151, .333, .017; l, t = math.radians(Q_['lean']), math.radians(Q_['turn']); Rz = np.array([[math.cos(t), -math.sin(t), 0], [math.sin(t), math.cos(t), 0], [0, 0, 1]]); Rx = np.array([[1, 0, 0], [0, math.cos(l), math.sin(l)], [0, -math.sin(l), math.cos(l)]]); M_ = Rz @ Rx; c = np.array((*Q_['at'][:2], .34 / 2 * math.cos(l) + d / 2 * math.sin(l))); f = lambda x, z: c + M_ @ np.array((x, -d / 2 - .0008, z)); return dict(o=tuple(f(-w / 2, -h / 2)), u=tuple(M_ @ np.array((w, 0, 0))), v=tuple(M_ @ np.array((0, 0, h))))
@lru_cache(64)
def display(words, n, tick, shot=False):
    """What the phone shows: a noisy picture of the boots that gets better with every exposure, and two words."""
    w, h = 604, 1332; c = still('eye')[0].astype('f4'); c = cv2.resize(c[:, 560:1160], (w, int(w * 1080 / 600)), interpolation=cv2.INTER_AREA); c = c * np.array((.22, .25, .40)) * 1.9; R = np.random.default_rng(tick); s = R.normal(0, 1, (c.shape[0] // 2, w // 2, 3)).astype('f4'); s = cv2.resize(s, (w, c.shape[0]), interpolation=cv2.INTER_NEAREST); c = np.clip(c + s * .17 * np.sqrt(c + .01) / math.sqrt(n), 0, 2); o = np.zeros((h, w, 3), 'f4') + .002; y = (h - c.shape[0]) // 2 - 20; o[y:y + c.shape[0]] = c; a, k = canvas(w, h)
    k.drawCircle(w / 2, h - 92, 40, skia.Paint(AntiAlias=True, Color4f=skia.Color4f(1, 1, 1, .95))); k.drawCircle(w / 2, h - 92, 50, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=5, Color4f=skia.Color4f(1, 1, 1, .95)))
    if words: write(k, 'Hold still', w / 2, 250 + y * 0 + 130, 86, fill('#ffffff'), 600, .5); write(k, '别动', w / 2, 480, 62, fill('#ffffff'), 500, .5)
    m = a[..., 3:].astype('f4') / 255; o = o * (1 - m) + (a[..., :3].astype('f4') / 255 * m) ** 2.2 * 1.1; r = 58; Y, X = np.mgrid[0:h, 0:w]; dx, dy = np.maximum(np.abs(X - w / 2 + .5) - w / 2 + r, 0), np.maximum(np.abs(Y - h / 2 + .5) - h / 2 + r, 0); o *= np.clip(r - np.hypot(dx, dy) + .5, 0, 1)[..., None]; return o.astype('f2')
def on_phone(f):
    def d(u): words, n = f(u); q = _phone(); tick = int(u * 15) % 24 if n < 15 else 0; return [sheet(q['o'], q['u'], q['v'], f'phone {words} {n} {tick}', 1., 0., 1.25, .0005, lambda: rgb4(display(words, n, tick)))]
    return d

# ---------------------------------------------------------------- the beats
Z_ = lambda s: (lambda i, k=0: s.c(i, k) - .30)
SEP = lambda u, each=1.2: tuple(ss(i * each, i * each + .5, u) for i in range(3))
def quick(t0, t1, keys, **o):
    """Several pictures in a row, each for the same time."""
    d = (t1 - t0) / len(keys); return [P(t0 + i * d, k, *v, d=d + 1., dis=.12, **o) for i, (k, *v) in enumerate(keys)]
@lru_cache(None)
def plan(sid):
    s = timeline()['by'][sid]; c, e, w, Z = s.c, s.e, s.w, Z_(s); full = (.5, .5, 1.); L = s.lines
    if sid == 'street': return [P(0, 'street', (.5, .56, .98), (.42, .60, .74), 9, note=None), P(Z(1), 'street', (.30, .58, .46), (.36, .52, .40), 6, note=None), P(Z(1, 1), 'noon', (.45, .5, .95), (.42, .52, .82), 5), P(Z(2), 'duomo', (.5, .62, .98), (.5, .76, .62), 6), P(Z(2, 2) - .2, 'street', (.16, .58, .32), (.34, .50, .30), 6), P(Z(3), 'street', (.40, .62, .60), (.215, .785, .15), 4.2, dis=.3), P(Z(3, 1), 'man', (.42, .665, .58), (.42, .672, .48), 7), P(Z(4), 'man', (.385, .655, .42), (.380, .640, .34), 7, dis=.3), P(Z(5), 'man', (.465, .675, .38), (.475, .675, .31), 8, dis=.3), P(Z(6), 'place', full, (.5, .5, .80), 4.5), P(Z(6, 1), 'place', (.42, .60, .52), (.50, .60, .46), 5, dis=.3)]
    if sid == 'title': return [S(0, 'boots', (.56, .5, .88), (.56, .5, .80), 7, blade=True, title=True, dis=.01)]
    if sid == 'plan': return [S(0, 'empty', (.5, .5, 1.), (.5, .5, .95), 6, dis=.3), S(c(0, 0) + 1.2, 'kit', (.38, .42, .74), (.60, .42, .60), 9, dis=.6), S(w(1, 'shutter') - .55, 'kit', (.56, .47, .50), (.56, .47, .44), 9, blade=True, dis=.01)]
    if sid == 'boots': return [S(0, 'boots', (.5, .5, .98), (.5, .58, .80), 8, blade=True, dis=.01), S(Z(1), 'paper', full, (.5, .5, .92), 9, room=lambda u: dict(rays=scatter(u - .4))), S(Z(1, 1), 'paper', (.5, .5, .92), (.68, .48, .58), 8, dis=.3), S(Z(2), 'paper', (.68, .48, .58), (.70, .48, .50), 12, dis=.3, room=lambda u: dict(decals=on_paper(u - .5)))]
    if sid == 'hole': return [S(0, 'box', full, (.55, .5, .90), 4, blade=True, dis=.01), S(w(0, 'one') - .5, 'front', (.48, .5, .95), (.42, .53, .50), 4.5), S(Z(1), 'box', full, (.52, .5, .94), 9, room=lambda u, a=w(1, 'top') - Z(1), b=w(1, 'toe') - Z(1): dict(rays=cross(u - a), decals=[inside(ss(a + 1.0, a + 2.2, u) * .9, .0022, .75)])), S(Z(1, 2), 'boxin', full, (.60, .47, .62), 8, room=lambda u: dict(decals=[inside(.95, .0022, .8)])), S(Z(2), 'front', (.45, .5, .80), (.5, .5, 1.), 7)]
    if sid == 'old': return [P(0, 'encyclo', (.5, .30, .96), (.5, .26, .70), 5), P(w(0, 'China') - .5, 'mozi', (.5, .40, .95), (.5, .32, .70), 7), E(Z(1), 'alhazen', d=6), P(Z(1, 2) - 1.6, 'alhazen_eye', (.5, .46, .98), (.5, .46, .76), 6), P(Z(2), 'kircher', (.5, .5, 1.), (.55, .5, .66), 8), P(Z(3), 'descartes', (.5, .5, 1.), (.5, .5, .88), 8), P(Z(4), 'thai', (.62, .60, .62), (.56, .56, .72), 5), P(Z(4, 1) - .2, 'thai', (.5, .5, 1.), (.42, .40, .66), 7, dis=.5), P(Z(5), 'gemma', full, (.44, .5, .78), 4), P(Z(5, 1), 'leaves', full, (.5, .52, .78), 5), P(Z(6), 'prague', full, (.5, .5, .74), 8), S(Z(6, 1), 'boxin', (.60, .47, .66), (.60, .47, .54), 8, room=lambda u, a=w(6, 'Cover') - Z(6, 1): dict(decals=[inside(.95 * (1 - ss(a, a + .5, u)), .0022, .9)]))]
    if sid == 'bright': return [S(0, 'boxin', (.62, .47, .60), (.62, .47, .56), 6, room=lambda u: dict(decals=[inside(.95, .0022, .13)]), blade=True, dis=.01), S(Z(0, 1), 'bigin', (.62, .47, .56), (.58, .48, .74), 7, room=lambda u: dict(decals=[inside(.95, lerp(.0022, .036, ss(.4, 2.4, u)), lerp(.13, 1.05, ss(.4, 2.4, u)))])), S(Z(1), 'boxin', (.62, .47, .58), (.62, .47, .54), 4, room=lambda u: dict(decals=[inside(.95, .0022, .16)]), dis=.15), S(w(1, 'Big') - .25, 'bigin', (.62, .47, .58), (.62, .47, .54), 4, room=lambda u: dict(decals=[inside(.95, .036, 1.05)]), dis=.15), S(Z(1, 1), 'big', full, (.5, .5, .94), 5, room=lambda u: dict(decals=[inside(.9, .036, .9)]))]
    if sid == 'lens': return [E(0, 'barbaro', d=7), S(w(0, 'spectacles') - .3, 'brass', full, (.45, .5, .80), 5), S(Z(1), 'side', full, (.54, .5, .92), 12, room=lambda u: dict(rays=bundle(u - .8), decals=[inside(.9 * ss(4., 5.5, u), .0011, 1.)])), S(Z(2), 'lensin', (.5, .5, .98), (.60, .47, .62), 9, room=lambda u: dict(decals=[inside(.95, .0011, 1.05)])), Q(Z(3), 'pull', lambda u, a=w(3, 'nearer') - Z(3): 35 * ss(.2, e(3) - Z(3), u)), Q(Z(4), 'iris', lambda u: 29 * (.10 + .80 * ss(.5, 3.2, u)), (.5, .5, 1.), (.5, .5, .90), 6, ink=False), S(Z(4, 2), 'small', full, (.5, .5, .94), 6), P(Z(5), 'box18', (.5, .5, .98), (.5, .52, .74), 5), P(w(5, 'traced') - 1.2, 'encyclo', (.5, .76, .96), (.5, .74, .70), 5), P(Z(5, 1), 'museum', full, (.5, .5, .82), 7)]
    if sid == 'window': return [E(0, 'niepce', 1., .84, d=5), P(w(0, 'coats') - .3, 'niepcecam', full, (.5, .5, .76), 5), P(Z(0, 1) + .4, 'saone', full, (.5, .45, .72), 6), P(Z(1), 'heliograph', (.5, .5, 1.), (.5, .5, .94), 4, dis=.6), P(Z(1, 1), 'heliograph', (.5, .5, .94), (.5, .48, .66), 6, dis=.3), P(Z(2), 'legras', full, (.46, .44, .80), 8, dis=1.1), P(Z(3), 'legras', (.5, .5, 1.), (.5, .5, .94), 5), P(Z(3, 1), 'legras', (.20, .46, .44), (.80, .46, .44), 6.5, push=(0., 0., 0.)), S(Z(4), 'boots', (.5, .52, .94), (.5, .58, .80), 10, silver=lambda u: ss(1.6, 4.6, u))]
    G = dict(silver=1.)
    if sid == 'silver':
        pl = lambda a, b, d, f, **o: S(a, 'plate', *b, d, room=lambda u: dict(decals=on_plate('street', f)(u)), **{**G, **o}); out = w(1, 'out') - Z(1); mer = w(1, 'mercury') - Z(1, 1)
        return [E(0, 'daguerre', d=6), P(w(0, 'theatre') - .5, 'atelier', full, (.5, .5, .82), 5), pl(Z(0, 1), (full, (.5, .5, .90)), 6, lambda u: 0.), pl(Z(1), ((.5, .5, .90), (.5, .55, .74)), 7, lambda u: 0.), pl(Z(1, 1), ((.5, .55, .74), (.5, .57, .62)), 9, lambda u: ss(mer - .6, mer + 4.2, u), dis=.2), pl(Z(2), ((.5, .57, .62), (.5, .56, .68)), 9, lambda u: lerp(1., .0, ss(.3, 1.8, u)) if u < 2.6 else .0, word=('latent image', '潜影', w(2, 'latent') - .2)), S(Z(3), 'salt', (.5, .5, 1.), (.52, .52, .74), 11, ink=False, man=1., **G), S(Z(4), 'salt', (.52, .52, .74), (.50, .5, .92), 9, k2='saltdev', mix=lambda u: ss(1.4, 4.4, u), dis=.3, ink=False, man=1., **G), P(Z(5), 'mania', (.5, .5, 1.), (.42, .58, .55), 6), P(Z(5, 1), 'notredame', full, (.5, .5, .8), 6), P(Z(6), 'daguerreplate', full, (.5, .5, .86), 5), E(w(6, 'Henry') - .6, 'talbot', d=5), P(Z(6, 2), 'boulevards', full, (.5, .5, .82), 7, neg=1.), P(Z(7), 'lattice', (.5, .5, 1.), (.5, .5, .90), 7)] + [P(Z(7, 1), 'boulevards', full, (.5, .5, .90), 3, neg=lambda u: 1 - ss(.2, 1.0, u), dis=.3)] + quick(Z(7, 1) + 2.1, e(7) + .9, [('nelson', (.5, .5, 1.)), ('door', (.5, .5, 1.))])
    if sid == 'portrait': return [E(0, 'cornelius', 1., .84, 9), E(Z(0, 2), 'cornelius', .62, .46, 6, dis=.3), E(Z(1), 'cornelius', .84, .66, 7, dis=.3, sx=.58), P(Z(1, 1) + .9, 'selfie', (.5, .42, 1.), (.5, .42, .88), 4, dis=.12), P(Z(2), 'headrest', (.5, .40, .98), (.5, .28, .66), 3.5), P(Z(2, 1), 'brady', (.335, .17, .235), (.335, .52, .235), 5)] + [E(Z(3) + i * (e(3) + .6 - Z(3)) / 4, k, z, d=3.4, dis=.12) for i, (k, z) in enumerate((('chopin', .78), ('wellington', .80), ('veteran', 1.), ('jackson', .78)))] + [E(Z(4), 'willy', d=7)]
    if sid == 'race': return [S(0, 'watch', full, (.48, .5, .82), 6, **G, blade=True, dis=.01), E(Z(1), 'petzval', d=5), S(Z(1, 1) - 1.2, 'brass', (.44, .5, .80), (.44, .5, .62), 5, **G), P(Z(2), 'collodion', full, (.5, .5, .78), 6), P(Z(2, 1), 'archer', (.5, .40, .98), (.5, .36, .78), 5), P(Z(2, 2), 'van', (.5, .5, 1.), (.52, .5, .70), 4.5), P(w(2, 'Crimean') - .6, 'valley', full, (.5, .55, .80), 5), P(Z(3), 'plates', (.5, .5, 1.), (.5, .5, .70), 5), P(Z(3, 1) - 1.0, 'sydneyneg', full, (.5, .5, .90), 2.2), P(Z(3, 1) + .7, 'sydney', full, (.5, .5, .80), 4)]
    if sid == 'shutter': return [S(0, 'brass', (.46, .5, .92), (.46, .5, .74), 6, **G, blade=True, dis=.01), P(Z(1), 'shutter1875', (.52, .60, .72), (.5, .5, 1.), 4, dis=.3), P(Z(1, 1) - 1.0, 'shutter1875', (.46, .13, .62), (.46, .11, .48), 5, dis=.3), F(Z(2), 'prontor', start=.5), P(Z(2, 1), 'focalplane', full, (.5, .5, .84), 3.5), F(w(2, 'across') - .6, 'pentax', start=2.)]
    if sid == 'horse':
        f = e(2) + 1.2
        return [P(0, 'muybridge', (.5, .62, .62), (.5, .61, .44), 3.5), P(w(0, 'gallops') - .5, 'apparatus', full, (.5, .5, .80), 5), P(Z(0, 1) - .1, 'sallie', (.5, .5, 1.), (.5, .5, .94), 3.5), P(Z(1), 'sallie', (.615, .168, .30), (.615, .166, .215), 4), P(Z(1, 1), 'gericault', full, (.48, .55, .66), 6), Q(Z(2), 'run', lambda u: u * lerp(4., 13., ss(.3, 2.6, u)) % 11, (.5, .5, 1.), ink=False, man=1., note=N.get('sallie')), F(Z(2, 1), 'self', dis=.3)]
    if sid == 'bill': return [dict(S(0, 'watch', full, full, 9, blade=True, dis=.01, ink=False), panels=(('irisp', (.5, .5, 1.), w(0, 'hole') - .25), ('watch', (.45, .52, 1.), w(0, 'time') - .25), ('salt', (.30, .62, 1.), w(0, 'sensitive') - .25))), S(Z(1), 'boots', (.5, .5, .95), (.5, .48, .82), 10, **G, rain=lambda u: ss(0, .6, u), rainlen=lambda u, a=w(1, 'thousandth') - Z(1) - .5: .34 if u < a else .010, word2=(('1/15', w(1, 'fifteenth') - .2, w(1, 'thousandth') - .55), ('1/1000', w(1, 'thousandth') - .45, e(1) + .7)))]
    if sid == 'button': return [P(0, 'rochester', full, (.5, .55, .8), 4.5), E(w(0, 'Eastman') - .6, 'eastman', d=5), P(Z(0, 2), 'kodak1', full, (.5, .5, .80), 5), P(Z(1), 'kodakad2', (.5, .25, 1.), (.5, .23, .80), 5, foot=1.5), P(Z(1, 1), 'rochester', (.45, .55, .62), (.60, .55, .50), 6), P(Z(2), 'snap5', (.5, .5, .98), (.5, .5, .86), 4, dis=.12), P(Z(2, 1), 'snap1', (.5, .5, .98), (.5, .5, .90), 2, dis=.12), P(w(2, 'small') - .25, 'snap3', (.5, .5, .98), (.5, .5, .86), 3, dis=.12), P(w(2, 'Each') - .25, 'snap4', (.5, .5, .98), (.5, .5, .86), 3, dis=.12)] + [E(Z(3), 'barnack', 1., .90, d=5), P(Z(3, 1), 'urleica', full, (.5, .5, .78), 4), P(w(3, 'cinema') - .4, 'wetzlar', full, (.5, .55, .76), 4), S(w(3, 'Leica') - .7, 'leica', full, (.48, .5, .84), 5, ink=False, **G), P(Z(4), 'cutaway', full, (.56, .42, .56), 7), P(Z(4, 1), 'cutaway', (.60, .44, .42), (.60, .46, .36), 3, dis=.3), F(w(4, 'mirror', 1) - .5, 'pentax', start=2.), E(Z(5), 'land', 1., .90, d=6), P(Z(5, 1), 'model95', full, (.5, .5, .80), 5)]
    if sid == 'grey': return [S(0, 'boots', (.5, .5, .98), (.5, .48, .80), 6, **G, blade=True, dis=.01), E(Z(1), 'maxwell', d=6), P(Z(1, 2), 'ribbon', full, (.5, .5, .92), 5, sep=lambda u: ((1., 0, 0) if u < 1.0 else (0, 1., 0) if u < 1.9 else (0, 0, 1.)), mono=True), P(Z(2), 'ribbon', full, full, 9, dis=.2, trio=w(2, 'Shine')), P(w(2, 'lay') - .2, 'ribbon', full, (.5, .5, .92), 8, dis=.3, sep=(1., 1., 1.), off=lambda u: np.array([[.34 * (1 - ss(0, 1.5, u)), 0, 0], [0, 0, 0], [-.34 * (1 - ss(0, 1.5, u)), 0, 0]])), P(Z(3), 'ribbon', (.5, .5, .80), (.45, .5, .50), 11, dis=.3), P(Z(4), 'pgself', full, (.5, .45, .74), 5), P(Z(4, 1), 'emir', (.5, .5, 1.), (.5, .5, .96), 4.5, sep=lambda u: ((1., 0, 0) if u < 1.1 else (0, 1., 0) if u < 2.2 else (0, 0, 1.)), mono=True), P(Z(4, 2), 'emir', (.5, .5, 1.), (.5, .36, .60), 9, off=lambda u: np.array([[.05 * (1 - ss(.0, 1.3, u)), .01 * (1 - ss(0, 1.3, u)), 0], [0, 0, 0], [-.05 * (1 - ss(.3, 1.7, u)), -.012 * (1 - ss(.3, 1.7, u)), 0]]), sep=(1., 1., 1.))] + quick(Z(5), c(5, 1) - .25, [('kirgiz', (.5, .66, .86)), ('tea', (.5, .56, .92))]) + [P(Z(5, 1), 'pgself', (.32, .50, .44), (.36, .50, .42), 2.4), P(w(5, 'water') - .5, 'pgself', (.53, .615, .36), (.51, .610, .25), 5, dis=.5, note=N['river'])]
    if sid == 'potato': return [E(0, 'lumiere', d=5), P(w(0, 'With') - .3, 'potatoes', full, (.5, .55, .74), 4, dis=.15), P(Z(0, 1) + .8, 'starch', full, (.5, .5, .50), 8), P(Z(1), 'starch', (.5, .5, .42), (.5, .5, .30), 4, dis=.3), P(w(1, 'back') - 1.6, 'eiffel', (.44, .55, .10), (.5, .27, 1.), 3.4, dis=.5), S(Z(2), 'sunboots', (.335, .40, .035), (.5, .5, .96), 2.6, cells=lambda u: 300., dis=.2, man=1., ink=False, foot=1.25), S(w(2, 'told') - .3, 'sunboots', (.5, .5, .96), (.5, .48, .80), 6, dis=.6)]
    if sid == 'number': return [S(0, 'rollchip', (.5, .5, 1.), (.5, .5, .86), 4, blade=True, dis=.01), S(Z(0, 1), 'rollchip', (.40, .5, .62), (.64, .48, .44), 4, dis=.3), P(Z(1), 'seac', full, (.5, .5, .80), 5), P(Z(1, 1), 'walden', full, (.5, .44, .84), 8), P(Z(2), 'ccd', full, (.5, .5, .74), 6), S(Z(2, 1), 'fill0', (.5, .55, .94), (.5, .56, .88), 8, fills=True), Q(Z(3), 'hop', lambda u: 1 + min(u * 9.5, 59), (.5, .56, .90), (.5, .56, .86), 7), S(Z(3, 1), 'fill3', (.5, .55, .90), (.5, .55, .80), 7, count=w(3, 'number') - .3), E(Z(4), 'sasson', 1., .88, d=5), P(w(4, 'builds') - .2, 'sassoncam', full, (.5, .5, .88), 8, ink=True), E(Z(5), 'sasson', 1., .86, 6), P(Z(5, 1) - .4, 'rochester', full, (.5, .5, .78), 6, note=N['rochester2']), S(Z(6), 'eye', (.5, .64, 1.), (.5, .64, 1.), 8, push=(0., 0., 0.), dots=(133., 100.), mosaic=-1., silver=1.), S(Z(7), 'eye', (.5, .64, 1.), (.62, .60, .16), 3., ink=False, push=(0., 0., 0.), dots=(400., 300.), mosaic=-1., silver=1., dis=.3), P(Z(7, 1), 'bayer', (.50, .66, .50), (.50, .64, .30), 5), S(Z(7, 2), 'eye', (.63, .60, .13), (.63, .60, .15), 5, ink=False, push=(0., 0., 0.), dots=(400., 300.), mosaic=1.), S(Z(8), 'eye', (.63, .60, .15), (.52, .64, .96), 9, ink=False, push=(0., 0., 0.), dots=(400., 300.), mosaic=1., guess=lambda u: ss(1.6, 5.2, u), dis=.2)]
    if sid == 'phone': return [P(0, 'jpl', full, (.5, .5, .76), 5), P(Z(0, 1), 'cmos', full, (.5, .5, .66), 6), S(Z(0, 2), 'inphone', (.5, .5, 1.), (.5, .5, .94), 4), S(Z(1), 'inphone', (.30, .5, .60), (.26, .5, .50), 5, dis=.3), S(Z(1, 1), 'inphone', (.36, .5, .58), (.62, .5, .50), 7, dis=.3), S(Z(1, 2), 'inphone', (.70, .5, .56), (.5, .5, .98), 7, dis=.3), S(Z(2), 'night', (.56, .5, .86), (.64, .5, .72), 6, ink=False, man=1., room=lambda u: dict(decals=on_phone(lambda v: (False, 1))(u))), S(Z(2, 1), 'night', (.70, .5, .58), (.76, .5, .48), 7, ink=False, man=1., dis=.3, room=lambda u: dict(decals=on_phone(lambda v: (False, min(1 + int(v * 3.4), 15)))(u))), P(Z(3), 'street', (.40, .62, .60), (.28, .74, .30), 4), S(Z(3, 1), 'night', (.66, .5, .68), (.74, .5, .52), 8, ink=False, man=1., room=lambda u: dict(decals=on_phone(lambda v: (False, 15))(u))), S(Z(4), 'night', (.79, .41, .44), (.79, .41, .40), 4, ink=False, man=1., dis=.15, room=lambda u: dict(decals=on_phone(lambda v: (True, 15))(u)))]
    if sid == 'far': return [P(0, 'earthrise', (.5, .5, 1.), (.5, .5, .80), 4.5), P(w(0, 'Mars') - .8, 'curiosity', full, (.5, .45, .74), 6), P(Z(1), 'eht', full, (.5, .5, .84), 8), P(Z(1, 1), 'm87days', full, (.5, .5, .94), 5, push=(0, 0, 0), ink=True), P(Z(1, 2) if len(L[1]['caps']) > 2 else w(1, 'Its') - .4, 'm87', (.5, .52, 1.), (.5, .53, .82), 6, push=(0, 0, 0)), P(Z(2), 'sgr', (.5, .56, 1.), (.5, .56, .96), 9, push=(0, 0, 0))]
    if sid == 'plate': return [S(0, 'kit', (.56, .47, .50), (.56, .47, .44), 6, blade=True, dis=.01), dict(P(Z(1), None, full, full, 9), flood=w(1, 'close') - .05, note=None, man=1.), dict(P(w(1, 'close') + .65, None, full, full, 99), sum=True, note=None, man=0., dis=.01), dict(P(Z(6, 1) - .6, 'man', (.4258, .664, .5156 * .905), (.4258, .664, .5156 * .80), 9, push=(0, 0, 0)), dis=2.2, man=0.)]
    if sid == 'end': return [Q(0, 'walk', lambda u, a=c(1) - .1: clamp((u - a) * 30, 0, 95), full, full, 9, blade=True, dis=.01)]
def beats():
    """Every beat of the film with its time, in order."""
    o = []
    for s in timeline()['S']:
        for b in sorted(plan(s.id), key=lambda b: b['t']): o.append(dict(b, at=s.start + max(b['t'], 0.), cam=tuple((s.start + q[0], *q[1:]) for q in b['cam']), sid=s.id, s0=s.start))
    return o
_b = None
def all_beats():
    global _b
    if _b is None: _b = beats()
    return _b
def cam_at(cam, t):
    (t0, *a), (t1, *b) = cam[0], cam[-1]; u = glide((t - t0) / (t1 - t0)); x = [lerp(p, q, u) for p, q in zip(a, b)]; x[2] = math.exp(lerp(math.log(a[2]), math.log(b[2]), u)); return x            # the size changes evenly to the eye
PROC = ('silver', 'dev', 'gain', 'cells', 'mosaic', 'guess', 'noise', 'frames', 'jit', 'neg', 'hold', 'dots', 'sep', 'off')
@lru_cache(64)
def film_frames(name): return sorted((HERE / f'build/film/{name}').glob('*.jpg'))
def view(slot, b, t):
    u = t - b['at']; k = b['k']; v = clamp(u / max(b['cam'][-1][0] - b['cam'][0][0], 1e-3), 0, 1.4) - .5; push = tuple(q * v * 2 for q in b['push']); o = {n: val(b[n], u) for n in PROC if n in b}; cam = cam_at(b['cam'], t); src = None
    if b.get('flood'): return flood(slot, b, t)
    if b.get('sum'): return total(slot, b, t)
    if b.get('panels'): return panels(slot, b, t)
    if b.get('trio'): return trio(slot, b, t)
    if 'seq' in b: n, f = b['seq']; i = int(round(f(u))); k = f'{n}{i:02d}' if n not in ('hop', 'run') else f'hop{max(i, 1):02d}' if n == 'hop' else f'run{i % 11:02d}'
    if 'film' in b:
        n, a, sp_ = b['film']
        if n == 'self': return itself(slot, b, t)
        F_ = film_frames(n); i = int((a + u * sp_) * 30) % len(F_); k = F_[i]; P_ = tex(f'film {n} {i}', lambda: cv2.cvtColor(imread(k), cv2.COLOR_BGR2RGB)); return draw_plate(slot, None, cam, t=t, source=P_, sh=P_.width / P_.height, **o)
    if b.get('fills'): i = clamp(u * .95 - .3, 0, 5); j = min(int(i), 4); src = room(f'fill{j}', f'fill{j + 1}', ss(0, 1, i - j), rays=photons(u)); k = 'fill0'
    elif 'room' in b or 'k2' in b: r = val(b.get('room', nothing), u); src = room(k, b.get('k2'), val(b.get('mix', 0.), u), **r)
    if b.get('mono') is not None and val(b['mono'], u): o['grey'] = 1.
    draw_plate(slot, k, cam, push, t=t, source=src, **o)
def photons(u):
    """Light falls on the silicon."""
    R = np.random.default_rng(6); o = []
    for i in range(64):
        t0 = R.uniform(.2, 7.5); g = (u - t0) / .42
        if 0 < g < 1.5: x, y = R.normal(0, .17), R.normal(0, .12); q = np.array((x, y, .125)); p = q + np.array((-.35, -.15, .9)); o.append(ray(p, q, (1., .88, .55), .8, clamp(g - .5), clamp(g)))
    return o
def panels(slot, b, t):
    """Three pictures side by side, one for each way to pay."""
    import moderngl
    g = gl(); u = t - b['at']; B_ = b['panels']; fb = g['fb'][slot]; draw_plain(slot, '#15181a'); gap = 14; w_ = (W - 2 * gap) / 3
    for i, (k, c_, t0) in enumerate(B_):
        t1 = t0 - b['t'] if b['t'] else t0
        x = int(round(i * (w_ + gap))); q = int(round(w_)); fb.viewport = (x, 0, q, H); fb.scissor = (x, 0, q, H); kk = f'iris{int(29 * (.12 + .7 * (.5 - .5 * math.cos(max(u - t1, 0) * 1.1)))):02d}' if k == 'irisp' else k; z = .86 if k != 'salt' else .66; draw_plate(slot, kk, c_, t=t, silver=1., gain=(.20 * ss(0, .5, u) + .80 * ss(0, .35, u - t1)) * (1.9 if k == 'salt' else 1.), box=(q, H, x, (q / H / shape(kk) / 2 * z, z / 2))); fb.viewport = (0, 0, W, H); fb.scissor = None
def trio(slot, b, t):
    """Maxwell's three grey pictures, and then each in the light of its own filter."""
    g = gl(); u = t - b['at']; a = b['trio'] - b['t']; fb = g['fb'][slot]; draw_plain(slot, '#101214'); gap = 14; w_ = (W - 2 * gap) / 3; r = shape(b['k'])
    for i in range(3):
        x, q = int(round(i * (w_ + gap))), int(round(w_)); fb.viewport = (x, 0, q, H); fb.scissor = (x, 0, q, H); z = .96; draw_plate(slot, b['k'], (.5, .5, 1.), t=t, sep=tuple(float(j == i) for j in range(3)), grey=1 - ss(a + .35 * i, a + .35 * i + .5, u), gain=1.25, box=(q, H, x, (q / H / r / 2 * z, z / 2))); fb.viewport = (0, 0, W, H); fb.scissor = None
def itself(slot, b, t):
    """The film looks at itself: what was on the screen a moment ago, smaller and smaller."""
    g = gl(); im = tex('self', lambda: mirror_(), 24); draw_plate(slot, None, (.5, .5, lerp(.34, 1., ss(0, 3.5, t - b['at']))), t=t, source=im, sh=W / H)
@lru_cache(1)
def mirror_():
    """One frame of this film in itself, again and again."""
    s = timeline()['by']['horse']; base = picture_at(s.start + s.c(1) + 2.2, self_=False); o = base.copy()
    for _ in range(7):
        q = cv2.resize(o, (int(W * .34), int(H * .34)), interpolation=cv2.INTER_AREA); o = base.copy(); y, x = (H - q.shape[0]) // 2, (W - q.shape[1]) // 2; cv2.rectangle(o, (x - 5, y - 5), (x + q.shape[1] + 4, y + q.shape[0] + 4), (250, 248, 242), -1); o[y:y + q.shape[0], x:x + q.shape[1]] = q
    return o
SUM = HERE / 'build/sum.npy'                                                          # the average of all frames up to the moment when the shutter closes (sum.py)
def small(k, w=960, h=540):
    """One picture as the screen shows it, in the middle brightness of all of them: so many pictures in a row must not flicker."""
    a = still(k)[0].astype('f4') if is_still(k) else (image(k).astype('f4') / 255) ** 2.2; r = a.shape[1] / a.shape[0]; z = min(a.shape[1], a.shape[0] * w / h); x, y = (a.shape[1] - z) / 2, (a.shape[0] - z * h / w) * (.5 if r > 1.2 else .3); a = cv2.resize(a[int(y):int(y + z * h / w), int(x):int(x + z)], (w, h), interpolation=cv2.INTER_AREA); a = a * (1 + a * .10) / (1 + a * .30) * 1.19 if is_still(k) else a
    for _ in range(3): a = np.clip(a, 0, 1); a *= .17 / max(float(a.mean()), .01)
    return (np.clip(a, 0, 1) ** (1 / 2.2)).astype('f4')
@lru_cache(1)
def piled():
    """After every picture, what has gathered on the plate so far."""
    o, s_ = [], 0.
    for n, k in enumerate(shown_pictures(), 1): s_ = s_ + small(k, 480, 270); o.append((s_ / n * 255).astype('u1'))
    return o
@lru_cache(12)
def falling(k): return (small(k) * 255).astype('u1')
def flood(slot, b, t):
    """All the pictures so far fall on one plate, and every one of them stays there: the pile turns to fog."""
    u = t - b['at']; z = b['flood'] - b['t']; K = shown_pictures(); v = clamp(u / z); i = min(int(len(K) * (.18 * v + .82 * v ** 2.1)), len(K) - 1); w = lerp(1., .10, ss(.02, .80, v)); a = falling(K[i]).astype('f4'); c = cv2.resize(piled()[i], (960, 540), interpolation=cv2.INTER_LINEAR).astype('f4'); im = tex(f'pile {i} {round(w, 2)}', lambda: np.clip(a * w + c * (1 - w), 0, 255).astype('u1'), 24); draw_plate(slot, None, (.5, .5, .97), t=t, source=im, sh=W / H)
@lru_cache(1)
def shown_pictures():
    o = []
    for s in timeline()['S']:
        if s.id in ('plate', 'end'): break
        for b in sorted(plan(s.id), key=lambda b: b['t']): b['k'] and b['k'] not in o and not b['k'].startswith('fill') and o.append(b['k'])
    return o
@lru_cache(1)
def summed():
    a = np.load(SUM).astype('f4') if SUM.exists() else sum(np.zeros((540, 960, 3), 'f4') + 110 for _ in range(1)) + man()[..., None] * 9 + np.random.default_rng(1).normal(0, 1, (540, 960, 1)).astype('f4'); return a
@lru_cache(48)
def developed(step, n=60):
    """The sum itself, and then the sum developed: the same numbers with the even fog taken away and the differences made larger. Nothing is drawn in."""
    u = step / n; a = summed(); g = a.mean(2); col = a - g[..., None]; fog = cv2.GaussianBlur(g, (0, 0), 62, borderType=cv2.BORDER_REPLICATE); d = g - fog * ss(.0, .55, u); d = d - d.mean(); k = lerp(1., 128 / max(np.percentile(np.abs(d[:420]), 97.5), 1), ss(.15, 1., u) ** 1.5) if u else 1.; mid = lerp(g.mean(), 128., ss(0, .8, u)); x = mid + d * k; return np.clip(x[..., None] + col * (1 - ss(.1, .6, u)), 0, 255).astype('f4')
def total(slot, b, t):
    s = timeline()['by']['plate']; t0 = s.start + s.w(2, 'develop') + .5; u = ss(t0, t0 + 5.2, t); i = int(round(u * 60)); k = f'total {i}'; im = tex(k, lambda: np.clip(developed(i), 0, 255).astype('u1'), 24); z = s.start + s.c(4); draw_plate(slot, None, (.5, .5, lerp(1., .88, ss(z - 1, z + 14, t))), t=t, source=im, sh=W / H)
# ---------------------------------------------------------------- one frame
def title(im, t, s):
    u = t - s.start; a = ss(.45, .9, u) * (1 - ss(s.dur - .55, s.dur - .1, u)); big(im, [('Hold Still', 1830, 470, 190, 600, 1., 1.), ('How the Camera Works', 1830, 560, 54, 500, 1., 1.), ('and Where It Came From', 1830, 624, 54, 500, 1., 1.), ('别动！相机的原理与历史', 1830, 712, 52, 500, .95, 1.)], a, False); return im
def words_on(im, b, t):
    u = t - b['s0']
    if b.get('word'): en, zh, t0 = b['word']; a = ss(t0, t0 + .4, u); big(im, [(en, W / 2, 196, 92, 600, 1., .5), (zh, W / 2, 268, 56, 500, .95, .5)], a * (1 - ss(t0 + 4.4, t0 + 5., u)), False)
    for tx, t0, t1 in b.get('word2', ()): big(im, [(tx, 1800, 300, 170, 600, 1., 1.), ('s', 1842, 300, 84, 500, 1., 1.)], ss(t0, t0 + .12, u) * (1 - ss(t1 - .1, t1, u)), False)
    if b.get('count') and u > b['count'] - 1.2:
        from studio import charge, WELL
        M_ = still('fill3')[2]; fl = np.array([[4 + 18 * math.exp(-((i - 4.2) ** 2 / 5 + (j - 2.2) ** 2 / 2.4)) for j in range(5)] for i in range(8)]); c_ = cam_at(b['cam'], t); v = window_('fill3', c_); L_ = []
        for i in range(8):
            for j in range(5): x, y, _ = project(M_, ((i - 3.5) * .11, (j - 2) * .11, .157)); X, Y = ((x - v[0]) / v[2] + 1) / 2 * W, ((1 - y - v[1]) / v[3] + 1) / 2 * H; L_.append((str(int(fl[i, j] * 11)), round(X, 1), round(Y + 14, 1), 38, 600, 1., .5))
        big(im, L_, ss(b['count'] - 1.2, b['count'] - .7, u), True)
    return im
@lru_cache(1)
def on_plate_from_to(): B = all_beats(); i = next(i for i, b in enumerate(B) if b.get('sum')); return B[i]['at'], B[i + 1]['at'], timeline()['by']['plate'].start + timeline()['by']['plate'].e(2)
def picture_at(t, words_=True, self_=True):
    B = all_beats(); i = max(j for j, b in enumerate(B) if b['at'] <= t + 1e-6); b = B[i]; p_ = B[i - 1] if i else b; u = ss(0, 1, (t - b['at']) / b['dis']) if i and b['dis'] > .02 else 1.; nx = B[i + 1] if i + 1 < len(B) else None; view(0, b, t); u < 1 and view(1, p_, t); light = float(not b['ink']) * u + (float(not p_['ink']) * (1 - u) if u < 1 else 0.); blade = 1.
    if nx and nx.get('blade'): blade = 1 - ss(nx['at'] - .17, nx['at'] - .01, t)
    if b.get('blade'): blade = min(blade, ss(b['at'] + .02, b['at'] + .26, t))
    if b.get('sum') or p_.get('sum') and not b.get('blade'): blade = 1. if not (nx and nx.get('blade')) else blade
    if b.get('flood'): z = b['s0'] + b['flood']; blade = 1 - ss(z, z + .22, t)
    s = at(t); talk = max([ss(l['start'] - .5, l['start'] - .05, t) * (1 - ss(l['end'] + .2, l['end'] + .7, t)) for l in s.lines] or [0.]); end = timeline()['duration']; fade = ss(0, .8, t) * (1 - ss(end - 1.2, end - .1, t)); raw = bool(b.get('sum')); q = t - b['at']
    im = finish(u, fade, 0. if raw else min(light * (.45 + .55 * talk) * b.get('foot', 1.), 1.06), 0. if raw or not b['note'] else light * 1.5, t, blade, val(b.get('rain', 0.), q), val(b.get('rainlen', 0.), q), lerp(p_['man'], b['man'], u) if u < 1 else b['man'], float(raw))
    if not words_: return im
    if b.get('title'): im = title(im, t, s)
    im = words_on(im, b, t)
    if b['note']:
        same = i and p_['note'] == b['note']; more = nx and nx['note'] == b['note']; note(im, *b['note'], (1. if same else ss(b['at'] + .25, b['at'] + .6, t)) * (1. if more or not nx else 1 - ss(nx['at'] - .25, nx['at'], t)) * fade, not b['ink'])
    return caption(im, t, light > .5, on_plate_from_to())
