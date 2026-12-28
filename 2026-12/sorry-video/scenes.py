"""What happens on the table, one function for each shot. Each returns the arguments of look.shoot for a moment of its shot."""
from look import *
from plate import height

def ease(a, b, t, x, y): u = ss(a, b, t); return mixv(x, y, u) if isinstance(x, tuple) else lerp(x, y, u)
def out(a, b, t): u = clamp((t - a) / (b - a)); return 1 - (1 - u) ** 3
def cam(eye, to, fov=30., **k): return dict(eye=eye, to=to, fov=fov, **k)
def drift(t, k=1.): return (.10 * k * math.sin(t * .5), .06 * k * math.sin(t * .37 + 1), .08 * k * math.sin(t * .61 + 2))
def add(a, b): return tuple(x + y for x, y in zip(a, b))
RIM = np.array([(12.95 * math.cos(a), 12.95 * math.sin(a), float(height(12.95))) for a in np.linspace(0, 2 * math.pi, 240, False)])
@lru_cache(8)
def _pts(i):
    from plate import N as n
    S = shape()[0][i]; k = (np.arange(n)[::9] + .5) / n * 2 * HALF - HALF; x, y = np.meshgrid(k, k); r = np.hypot(x, y); m = (S[::9, ::9] < 0) & (r < 13); z = height(r[m]); return np.concatenate([np.stack([x[m], y[m], z - .2], 1), np.stack([x[m], y[m], z + .2], 1)])
def settle(P, i):
    """The same turn, but with the lowest point of piece i on the table and its middle at the given place."""
    q = _pts(i) @ mat3(P[3:]).T; c = mat3(P[3:]) @ shape()[1][i]; return np.array([P[0] - c[0], P[1] - c[1], -q[:, 2].min() + .02, *P[3:]])
def rolling(x, y, head, lean, far):
    """The plate on its edge: where it touches the table, which way it goes, how it leans and how far it has rolled."""
    q = turn((0, 0, 1), -math.degrees(far / 13)); q = qmul(turn((1, 0, 0), 90 + lean), q); q = qmul(turn((0, 0, 1), head), q); r = RIM @ mat3(q).T; i = int(r[:, 2].argmin()); return np.array([x - r[i, 0], y - r[i, 1], -r[i, 2] + .1, *q])
REST = lambda dx=0., dy=0.: [p + np.array([dx, dy, 0, 0, 0, 0, 0]) for p in falling('spill', 9, 120)]
AWAY = [np.array([*(shape()[1][i][:2] / np.linalg.norm(shape()[1][i][:2] + 1e-6) * d), 0]) for i, d in enumerate((8.5, 6.5, 6., 8., 8., 9.5))]
AWAY[1] = np.array([-2., -12., 0.]); AWAY[5] = np.array([-8., -5.5, 0.])
AWAY[5] = np.array([-16.5, 21.5, 0.])
def lying(i, x, y):
    """Piece i as it comes to rest by itself, turned as it is in the plate, with its middle at (x, y)."""
    q = fall('spill')[-1][i][3:]; R = mat3(q); return settle(np.array([x, y, 0, *qmul(turn((0, 0, 1), -math.degrees(math.atan2(R[1, 0], R[0, 0]))), q)]), i)
APART = [lying(i, *(shape()[1][i][:2] + AWAY[i][:2])) for i in range(6)]
FIRST = lying(0, *(shape()[1][0][:2] + (.6, -.4)))                  # the first piece alone leans on the table until the others hold it
def placing(t, a, frm, d=1.25, lift=3.4, to=None):
    """A piece is picked up, turned and set down where it belongs; it arrives at a + d."""
    u = clamp((t - a) / d); e = u * u * u * (u * (6 * u - 15) + 10); p = blend(frm, to if to is not None else pose(), e); p[2] += lift * math.sin(math.pi * min(e * 1.02, 1)) ** 1.0 * (1 - .15 * e); return p
def state(n, t=0., a=None, d=1.25):
    """The first n pieces are in their places. With a the next one comes in at that moment."""
    P = [pose() if i < n else placing(t, a, APART[i], d) if a is not None and i == n else APART[i] for i in range(6)]
    if n == 1: P[0] = FIRST if a is None else blend(FIRST, pose(), ss(a + d * .55, a + d, t))
    return P
def tailpath(x, t, up=1., y=50.):
    """The tail of a cat that walks behind the table, from left to right. It carries it like a question mark."""
    o = []
    for i in range(12): s = i / 11; h = -14 + up * 34 * s; o.append((x - 1.5 * math.sin(s * 3.) + 3.6 * s ** 3 * math.sin(t * 1.9 - 1.) * 1.0 + (5.2 * max(s - .72, 0) / .28) ** 1.0 * .9, y + .8 * math.sin(t * 2.3 + s * 3), h - 2.6 * max(s - .84, 0) / .16, 1.75 - .45 * s))
    return o

# ---------------------------------------------------------------- how it began, and five ways not to mend it
SPIN = [(0., -46., 8.), (1.5, -24., 2.), (2.9, -6., -7.), (4.0, 7., -5.), (4.9, 11.5, 2.), (5.7, 14.5, 6.), (6.6, 18.4, 7.)]; GONE = 6.65; CRASH = 7.62; EDGE = 20.
@lru_cache(1)
def _track():
    from scipy.interpolate import PchipInterpolator, CubicSpline
    K = np.array(SPIN); f = CubicSpline(K[:, 0], K[:, 1:]); u = np.linspace(0, SPIN[-1][0], 800); P = f(u); far = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); V = f(u, 1); return u, P, far, np.unwrap(np.arctan2(V[:, 1], V[:, 0]))
def going(t):
    u, P, far, hd = _track(); x, y = (np.interp(t, u, P[:, k]) for k in (0, 1)); v = float(np.interp(t + .05, u, far) - np.interp(t - .05, u, far)) / .1; k = ss(3.5, 6.2, t)
    p = rolling(x, y, math.degrees(np.interp(t, u, hd)), -4 * math.sin(t * 1.7) * (1 - k) + k * 9 * math.sin((t - 3.4) * 5.2), float(np.interp(t, u, far)))
    if t > SPIN[-1][0]: s = t - SPIN[-1][0]; f = max(s - .42, 0); p = after(pose(EDGE + .5 + 2.5 * s + 14 * f, y, 0), after(pose(0, 0, 0, ((0, 1, 0), 110 * s * s + 150 * f)), after(pose(-EDGE - .5, -y, 0), p))); p[2] -= 460 * f * f
    return p
FRONT = {**LIGHT['evening'], 'lamp': (-34., -16., 60.)}
def cold(s, t):
    b = s.c(1) - .75
    if t < b: u = t / b; return dict(**cam(add((lerp(3, 7, u), -45, lerp(13, 16, u)), drift(t)), (lerp(1, 5, u), 2, lerp(6.8, 4.5, ss(5, 9, t))), 33, focus=47), P=together(going(t)), whole=1, broken=0., light=FRONT, tedge=EDGE, mug=(-24., 26., 0.), on=(float(t < CRASH - .15),) * 6, need=('MUG',), fade=ss(.0, .9, t))
    w = t - b; x = lerp(-44, 40, clamp(w / 5.6)); up = 1.
    v = cam(add((lerp(-3, -1, w / 9), -52, 27), drift(t)), (0, 0, 5.6), 36) if t < s.c(2) - .3 else cam(add((lerp(13, 11, (t - s.c(2)) / 6), -36, 23), drift(t)), (2.5, -5, .5), 30)
    return dict(**v, P=REST(), light=LIGHT['evening'], need=('MUG', 'TAIL'), tail=tailpath(x, t, up), mug=(30., 20., 0.))
SORRY = (('Sorry,', 500, 520, 215, 0), ('对不起，', 512, 655, 92, 1)); BUT = (('Sorry,', 500, 430, 215, 0), ('but', 500, 610, 190, 0), ('对不起，但是', 512, 725, 78, 1))
def title(s, t):
    b = s.w(1, 'But') - .02; k = s.w(1, 'break') + .10; v = cam(add((lerp(0, .8, t / s.dur), -26, 41), drift(t, .6)), (0, -3.0, 0), ease(k, s.dur, t, 36., 42.)); 
    if t < k: return dict(**v, P=WHOLE, whole=1, broken=0., light=LIGHT['evening'], words=SORRY if t < b else BUT, aper=6, need=('MUG',), fade=1.)
    return dict(**v, P=falling('spring', (t - k) * .62, 240), light=LIGHT['evening'], words=BUT, aper=6, need=('MUG',), fade=1 - ss(s.dur - .25, s.dur, t))
def mat(s, t):
    a = .5; x = lerp(62, 0, out(a, a + 1.9, t)); R = REST(1.5, 1.5); on = [float(not abs((p[:3] + mat3(p[3:]) @ shape()[1][i])[0] - x) < 24.5) for i, p in enumerate(R)]; m = s.c(1) - .9; u = ss(m, m + .8, t); q = t - m - .8; tip = (.17 + .06 * math.exp(-max(q, 0) * 2.2) * math.cos(q * 11)) * ss(m + .62, m + .85, t)
    slip = 3.0 * ss(s.e(1) + .2, s.e(1) + 1.7, t); return dict(**cam(add((lerp(-7, -3, t / s.dur), -49, 27), drift(t)), (1, .5, 1.8), 31), P=R, on=on, matx=x, lump=1., light=LIGHT['evening'], need=('CLOTH', 'MUG'), mug=(6.2 + slip, -1.2 - slip * .5, lerp(26., 1.45 - .15 * slip, u)), mugtilt=(tip + .02 * slip, -.10 * u - .04 * slip, 0., 0.),
                gobo=arm(lerp(28, -14, out(a, a + 1.9, t)) + 26 * ss(a + 2.3, a + 3.5, t), 14, 32) if t < m - .3 else arm(lerp(20, 13, u) + 40 * ss(m + 1., m + 2.1, t), 12, 30, .7), goboz=24)
def tape(s, t):
    b = s.e(0) + .30; up = pose(0, 0, 15., ((1, 0, 0), 24)); a = .25
    v = cam(add((lerp(6, 2, t / s.dur), -52, 23), drift(t)), (0, 0, ease(a, b, t, 2.5, 9.) if t < b else ease(b + .2, b + 1.4, t, 9., 5.)), 32)
    g = arm(lerp(28, 19, ss(0, a + .6, t)), 21, 30, .9)
    if t < b: p = blend(pose(), up, ss(a + .5, b - .9, t)); p[0] += .22 * math.sin(t * 9) * ss(b - 1.5, b, t); return dict(**v, P=together(p), whole=1, light=LIGHT['evening'], tapes=1., need=('MUG',), mug=(-27., 21., 0.), gobo=g, focus=52)
    P = falling('tape', t - b, 240); sw = math.sin((t - b) * 4.) * math.exp(-(t - b) * .5); P[3] = after(pose(0, 0, 0), P[3]); P[3][:3] += np.array([.5 * sw, 0, .3 * sw]); return dict(**v, P=P, light=LIGHT['evening'], tapes=1., tape=1., need=('MUG', 'TAPE'), mug=(-27., 21., 0.), gobo=g, focus=52, time=t)
def new(s, t):
    k = out(.35, 1.7, t); x = lerp(-66, -16.5, k); return dict(**cam(add((lerp(-4, 1, t / s.dur), -50, 35), drift(t)), (ease(.6, 3, t, 8., 0.), 0, .5), 33 if t < s.c(1) else 33), P=REST(18.5, 0), light=LIGHT['evening'], need=('NEWP', 'MUG'), newp=(x, -.5, .02 + .0), mug=(-2., 27., 0.), gobo=arm(x + 1 - 34 * ss(1.9, 3., t), 8, 150, .2, side=-1), aper=12)
def glue(s, t):
    g = lerp(.10, 1.25, clamp(t / (s.dur - 3))); w = 2.5 * math.sin(t * 1.3); a = arm(16 + w, 4 + .8 * w, 40, .2); b = arm(-16 - w, 2 + .8 * w, 145, .2, side=-1); return dict(**cam(add((lerp(5, -2, t / s.dur), -48, 30), drift(t)), (-1, 0, .5), 32), P=REST(7, 2), light=LIGHT['evening'], need=('GLUE', 'BOTTLE', 'MUG'), glue=g, bottle=(-19., 9., 2.72), mug=(26., 22., 0.), gobo=(a[0], a[1] + b[1]) if t > s.c(0, 1) - .6 else None, gobok=.8 * ss(s.c(0, 1) - .6, s.c(0, 1) + .4, t))
def but(s, t):
    k = s.w(1, 'But') + .06; T0 = [.2 + (s.e(0) - 1.3) * i / 4 for i in range(5)]; R = REST(); v = cam(add((lerp(5, 1, t / s.dur), -46, 31), drift(t)), (0, 0, .5), ease(k, k + 1.5, t, 29., 35.))
    if t < k: P = [placing(t, T0[i], R[i], 1.0) for i in range(5)]; a = s.e(0) + .05; w = pose(-3.4, -20.5, .6, ((0, 0, 1), 176)); h = after(w, pose()); g = placing(t, a, R[5], 1.0, to=h); j = ss(a + 1.0, k, t); g[1] += .9 * j + .16 * math.sin(t * 24) * j; P.append(g); return dict(**v, P=P, light=LIGHT['evening'], need=('MUG',), gobo=arm(16 + 3 * math.sin(t * 2), 2, 35, .5), gobok=.8)
    return dict(**v, P=falling('spring', (t - k) * .8, 240), light=LIGHT['evening'], need=('MUG',), fade=1 - ss(s.dur - .5, s.dur, t))

# ---------------------------------------------------------------- the night
def why(s, t):
    L = LIGHT['night']; R = REST(); n = ('MUG',); c = [s.c(i) - .3 for i in range(6)]
    if t < c[2]: u = t / c[2]; return dict(**cam(add((lerp(-9, -4, u), -56, lerp(24, 29, u)), drift(t)), (0, 1, 1), 31), P=R, light=L, need=n, expo=1.15, fade=ss(0, .9, t), gobo=head(12, lerp(10, 7, u), 1.2), goboz=6, gobok=.55)
    if t < c[3]: u = (t - c[2]) / (c[3] - c[2]); return dict(**cam((lerp(-13.5, -9.5, u), -19, 6.2), (lerp(-7.5, -4.5, u), -.5, .6), 24, focus=lerp(26, 18.8, ss(.15, .75, u)), aper=30), P=R, light=L, need=n, expo=1.25)
    if t < c[4]: u = (t - c[3]) / (c[4] - c[3]); return dict(**cam(add((2, -44, 38), drift(t)), (1, 0, 0), 31), P=R, light=L, need=n, expo=1.15, gobo=head(lerp(46, 3, ss(0, .7, u)), 9, 1.2), goboz=6, gobok=.9)
    if t < c[5]:
        u = (t - c[4]) / (c[5] - c[4]); q = ss(.1, .55, u) - .5 * ss(.68, 1, u); A = settle(pose(-6, 1), 2); z_ = turn((0, 0, 1), 128); B = blend(settle(np.array([15., -6., 0, *z_]), 0), settle(np.array([6.6, -4.6, 0, *z_]), 0), q); P = [B, pose(0, 0, -30), pose(-5, 1, 0), pose(0, 0, -30), pose(0, 0, -30), pose(0, 0, -30)]; return dict(**cam(add((3, -33, 20), drift(t)), (0, 0, .5), 26), P=P, on=(1, 0, 1, 0, 0, 0), light=L, need=n, expo=1.15)
    m = s.w(5, 'then') - .2; k = ss(m, m + 1.9, t); l = dict(L); l['lamp'] = mixv((-52., 15., 11.), (-12., 10., 62.), k); l['lampc'] = mixv((1.45, .95, .52), (1.75, 1.28, .82), k); l['amb'] = mixv(L['amb'], (.085, .085, .10), k)
    st = settle(pose(-13, 4, 0, ((1, 0, 0), 84), ((0, 0, 1), 68)), 4); st = settle(np.array([-13, 4, 0, *st[3:]]), 4); return dict(**cam(add((lerp(6, 3, (t - c[5]) / 9), -52, 27), drift(t)), (5, 3, 1), 33), P=[pose(0, 0, -30)] * 4 + [st, pose()], on=(0, 0, 0, 0, 1, 0), light=l, need=(), expo=1.2, fade=1 - ss(s.dur - .7, s.dur, t))

# ---------------------------------------------------------------- and properly
DAWN = LIGHT['dawn']; MUG = dict(need=('MUG',), mug=(-27., 24., 0.)); G = 1.12
def six(s, t):
    R = REST(); k = s.c(1) + .1; P = [placing(t, k + .28 * i, R[i], 1.1, to=APART[i]) for i in range(6)]; return dict(**cam(add((lerp(0, 1, t / s.dur), lerp(-34, -29, t / s.dur), lerp(52, 56, t / s.dur)), drift(t, .6)), (-3, -7.5, 0), 40), P=P, light=DAWN, expo=G, fade=ss(0, 1., t), **MUG)
def regret(s, t): u = t / s.dur; a = s.c(0, 0) - .55; P = APART[:]; P[0] = placing(t, a, APART[0], 1.2, to=FIRST); return dict(**cam(add((lerp(21, 17, u), -35, 15), drift(t, .6)), (5.5, -5, .6), 27), P=P, light=DAWN, expo=G, **MUG)
def truth(s, t):
    a = s.c(1) - .35; w = s.w(1, 'caught') + .35; f = w + 1.15; b = s.e(2) + .25
    if t < a: P = state(1); u = t / a; P[1] = pose(*(APART[1][:3] + np.array([0, 0, 2.6 * ss(.3, a, t)])), ((0, 0, 1), -14 * ss(.3, a, t))); return dict(**cam(add((lerp(-4, -1, u), -45, 17), drift(t, .6)), (1.5, -18.5, .8), 24), P=P, light=DAWN, expo=G, **MUG)
    if t < f:
        x = lerp(46, -30, ss(a + 1.5, w + .9, t)); k = max(t - w, 0); q = 8.6 + 8.5 * out(w, w + .55, t); p = pose(q, 1); 
        if k > .30: z = k - .30; p = after(pose(EDGE - .2, 0, 0), after(pose(0, 0, 0, ((0, 1, 0), 60 * z + 210 * z * z)), after(pose(-EDGE + .2, 0, 0), p))); p[2] -= 175 * z * z; p[0] += 9 * z
        g = arm(lerp(33, 5.5, ss(a + 2.2, w, t)) - 10 * ss(w, w + 1.2, t), 9 - 3 * ss(w - .7, w, t), 62, 1., 20); return dict(**cam(add((lerp(-1, 3, (t - a) / (f - a)), -45, 21), drift(t, .7)), (9, 0, 1.5), 32, focus=48), P=together(p), whole=1, broken=0., light=LIGHT['evening'], tedge=EDGE, need=('MUG',), mug=(-15., 25., 0.), gobo=g, gobok=.95)
    if t < b:
        L = dict(LIGHT['evening']); L.update(lamp=(-70., 60., 150.), lampr=16.); q = t - f; slow = 1 / 14.; hit = 1.25; A = fall('floor'); i0 = 2; v = cam((lerp(-6, 3, ss(0, 6, q)), -56, lerp(11, 20, ss(0, 7, q))), (0, 3, ease(hit - .3, hit + 2.5, q, 9.5, 3.)), 33, focus=57, aper=20)
        if q < hit: p = A[i0][0].copy(); d = (hit - q) * slow; p[2] += 360 * d; p = after(pose(*p[:3]), np.array([0, 0, 0, *qmul(turn((0, 1, .3), -300 * d), p[3:])])); return dict(**v, P=together(p), whole=1, broken=0., light=L, need=('FLOOR',), expo=1.3, fade=ss(0, .25, q))
        r = q - hit; tm = r * slow + .035 * max(r - 3.6, 0) ** 2; return dict(**v, P=falling('floor', tm + i0 * .0008, 1250), light=L, need=('FLOOR',), expo=1.3)
    P = state(1, t, b - .15, 1.05); return dict(**cam(add((9, -36, 19), drift(t, .6)), (3, -4, .5), 28), P=P, light=DAWN, expo=G, **MUG)
def fault(s, t):
    a = s.c(0) - .1; u = t / s.dur; k = s.w(1, 'cat') - .75; o = dict(need=('MUG', 'TAIL'), mug=MUG['mug']); return dict(**cam(add((lerp(-20, -14, u), -40, lerp(12, 16, u)), drift(t, .6)), (0, 1, 2.4), 30, focus=43), P=state(2, t, a, 1.7), light=DAWN, expo=G, tail=tailpath(lerp(-6, 50, clamp((t - k) / 6)), t, ss(k - .2, k + .7, t) * .74 - .02) if t > k - .3 else None, **o)
def again(s, t): u = t / s.dur; return dict(**cam(add((lerp(26, 23, u), -30, 23), drift(t, .6)), (4, 2, .5), 29), P=state(3, t, s.c(0) - .1, 1.3), light=DAWN, expo=G, **MUG)
def repair(s, t): u = t / s.dur; return dict(**cam(add((lerp(-27, -23, u), -34, 20), drift(t, .6)), (-3, 0, .5), 29), P=state(4, t, s.c(0, 1) - .3, 1.5), light=DAWN, expo=G, **MUG)
GAP = 5; SMALL = lying(5, 19.5, -6.5)
def forgive(s, t):
    a = s.c(1) - .3; b = s.c(1, 1) - .35; P = state(5)
    if t < a: u = t / a; return dict(**cam(add((lerp(-29, -26, u), -13, 13), drift(t, .6)), (-17.5, 9.5, .3), 27, focus=28, aper=22), P=P, light=DAWN, expo=G, **MUG)
    lift = ss(a + .5, a + 2.2, t) * (1 - ss(b - .1, b + 1.5, t)); p = blend(pose(), pose(0, 1, 11., ((1, 0, 0), 30)), lift); p[0] += .25 * math.sin(t * 11) * lift * ss(a + 2.4, a + 2.9, t) * (1 - ss(a + 3.6, a + 4.2, t)); q = [p] * 5 + [placing(t, b + 1.6, APART[5], 1.3, 1.2, to=SMALL)]
    return dict(**cam(add((lerp(4, 2, (t - a) / 10), -52, 25), drift(t, .6)), (0, -2, ease(a, a + 2.2, t, .5, 5.) if t < b else ease(b, b + 1.6, t, 5., .5)), 33, focus=52), P=q, light=DAWN, expo=G, gobo=arm(lerp(34, 16, ss(a, a + .8, t)) + 30 * ss(b + 1.5, b + 2.6, t), 13, 40, .8), gobok=.55, **MUG)
MENDED = [pose()] * 5 + [SMALL]
def cannot(s, t):
    a, b, c = s.c(1) - .4, s.c(2) - .4, s.c(2, 2) - .3
    if t < a: u = t / a; return dict(**cam((lerp(-9, 1, u), -15, 9.5), (lerp(-7, 3, u), lerp(3, -1, u), .4), 26, focus=20.5, aper=26), P=MENDED, light=DAWN, expo=G, **MUG)
    if t < b: u = (t - a) / (b - a); return dict(**cam(add((lerp(-12, -5, u), -55, lerp(34, 28, u)), drift(t)), (0, 0, 1), 32), P=MENDED, light=DAWN, expo=G, **MUG)
    if t < c: u = (t - b) / (c - b); return dict(**cam(add((lerp(27, 24, u), -36, 10), drift(t, .6)), (15.5, -7, .6), 25, focus=30, aper=26), P=MENDED, light=DAWN, expo=G, **MUG)
    u = (t - c) / (s.dur - c); return dict(**cam(add((lerp(-3, 2, u), -56, 30), drift(t)), (0, 0, 1), 32), P=MENDED, on=(0,) * 6, light=DAWN, expo=G, need=(), fade=1 - ss(s.dur - .8, s.dur, t))
def yours(s, t):
    u = t / s.dur; return dict(**cam(add((lerp(20, 24, u), lerp(-40, -35, u), lerp(17, 13, u)), drift(t, .5)), (15.5, -8, .5), 25, focus=lerp(36, 30, u), aper=22), P=MENDED, light=mixlight('dawn', 'morning', ss(0, s.dur, t) * .55), expo=G, fade=ss(0, .7, t), **MUG)
def end(s, t):
    k = s.c(1) - .9; u = t / s.dur; o = dict(need=('MUG', 'BREAKFAST', 'TAIL'), mug=(-25., 21., 0.)); z = s.c(3) - .5; v = cam(add((lerp(9, 3, ss(0, k, t)), lerp(-34, -53, ss(0, k, t)), lerp(17, 28, ss(0, k, t))), drift(t)), (lerp(1, 0, u), lerp(-3, 1, ss(0, k, t)), 1.4), lerp(27, 33, ss(0, k, t)))
    x = lerp(46, 4, ss(k, k + 2.6, t)) - 60 * ss(s.c(2, 1) + .2, s.c(2, 1) + 4.5, t); return dict(**v, P=MENDED, light=mixlight('dawn', 'morning', lerp(.55, 1, ss(0, 5, t))), expo=1.05, tail=tailpath(x, t, .72) if t > k - .2 else None, fade=ss(0, .5, t) * (1 - ss(s.dur - 1.8, s.dur - .2, t)), **o)
SC = dict(cold=cold, title=title, mat=mat, tape=tape, new=new, glue=glue, but=but, why=why, six=six, regret=regret, truth=truth, fault=fault, again=again, repair=repair, forgive=forgive, cannot=cannot, yours=yours, end=end)
def picture(t, spp=4): s = at(t); k = {'time': t, **SC[s.id](s, t - s.start)}; return caption(shoot(spp=spp, **k), t)
