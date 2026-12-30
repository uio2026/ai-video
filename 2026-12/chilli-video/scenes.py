"""One function for each shot: what stands before the camera, how warm it is, and what the instrument reads. plan() holds the moments that the sounds need too."""
from look import *
TABLE = (-300, -70, 300, 330)
@lru_cache(None)
def plan(i):
    s = timeline()['by'][i]; c, e, w = s.c, s.e, s.w
    if i == 'cold': return dict(lift=e(2) + .7, take=e(2) + 2.2, bite=e(2) + 4.0, cut=c(3) - 1.1)
    if i == 'gate': return dict(draw=c(0, 2) - .2, warm=c(1, 1) + .2, open1=w(1, 'opens') - .1, hot1=c(2) - .2, shut1=e(3) - 1.2, mol=c(4) - .3, dock=w(4, 'fits') + .2, open2=w(4, 'opens') - .1, hot2=c(5, 1) - .5)
    if i == 'found': n = [w(1, 'nothing', k) for k in range(3)]; return dict(try_=n, lit=w(2, 'one') + .1, warm=c(2, 1) + .4, again=c(2, 1) + 2.2)
    if i == 'bird': return dict(peck=(1.9, 3.3), fall=c(2) + .6, mouse=c(2, 1) - .4, back=c(3) - .3)
    if i == 'mould': return dict(sting=c(1) + .4)
    if i == 'help': return dict(drink=[w(0, 'seven') + .15 * k for k in range(7)], all=c(1), milk=c(2) + .2, cherry=c(2, 1) + .3)
    if i == 'taste': return dict(take=e(0) + 1.0, bite=e(0) + 2.7, reads=[c(1), c(2), c(3)])
    if i == 'again':
        A = [c(0) + .2, w(0, 'knows') - .3, c(0, 2) + .1, c(1) + .8, c(1, 1) + .6]; P = [(-19, -5.5, 0), (-7.5, -8.5, 0), (4, -5, 0), (13, -9, 0), (21, -4.5, 0)]; return dict(grab=A, pods=P, rests=[(a - .9, (p[0] + 13 + 3 * (k % 2), p[1] - 4 + 3 * (k % 3), 0), (-12, 8, -5, 14, 3)[k]) for k, (a, p) in enumerate(zip(A, P))])
    if i == 'face': return dict(nose=c(1) - .3, sweat=c(2) - .2)
    if i == 'end': return dict(milk=e(3) + .3)
    return {}
_h_ = {}
def table_heat(i, t):
    if not _h_: z = np.load(HERE / 'build/heat/table.npz'); _h_.update({k: z[k] for k in z.files})
    a = _h_[i]; x = clamp(t / .1, 0, len(a) - 1.001); k = int(x); return [(a[k].astype('f4') * (1 - x + k) + a[k + 1] * (x - k), _h_[f'{i}.r'])]
def steam(p, t, n=26, T=.32, high=16., wide=2.6, seed=0, drift=.12):
    """Warm air going up."""
    k = np.arange(n); u = ((k + .5) / n + t * .13) % 1; R = np.random.default_rng(seed).uniform(0, 6.28, (n, 3)); g = np.sin(np.pi * u) ** .8; return np.stack([p[0] + wide * .8 * np.sin(R[:, 0] + u * 3 + t * .3) * (.3 + u) + drift * u * high, p[1] + wide * .7 * np.cos(R[:, 1] + u * 2) * (.3 + u), p[2] + u * high, wide * (.7 + 1.5 * u), T * g * (1 - .5 * u)], 1)
def pod(k, p, turn=0., roll=0., z=1.02, T=0., q=None):
    """A chilli and its stem. It has the warmth of the pantry, wherever it lies."""
    q = q if q is not None else qmul(quat((0, 0, 1), turn), quat((1, 0, 0), roll)); p = np.asarray(p, 'f8') + (0, 0, z); return [thing(f'chilli{k}', p, q, T=T, grain=.12, rim=.06), thing(f'stem{k}', p, q, T=T, grain=.12, rim=.06)]
def cup(p, tea, wall=None, turn=-25.):
    """A cup of tea: the wall is cooler than the tea, and coolest at the handle and the rim."""
    v = arr('cup')[0]; r = np.hypot(v[:, 0], v[:, 1]); w = wall if wall is not None else tea - 9.; f = np.clip((r - 4.6) / 2.4, 0, 1) * (v[:, 0] > 4.4); hi = np.clip((v[:, 2] - 6.0) / 1.1, 0, 1); T = ROOM - .7 + (w - ROOM + .7) * (1 - .62 * f) * (1 - .16 * hi); q = quat((0, 0, 1), turn); return [thing('cup', p, q, Tv=T.astype('f4')), thing('tea', p, q, T=tea - 70., grain=.9)]
def see(cam, p): x, y = cam.see(p); return dict(x=clamp(x, 60, W - 420), y=clamp(y, 90, 860))
class Pic:
    """What a shot hands over: the camera, the things, and what the instrument writes."""
    def __init__(s, cam, things, spots=(), words=(), **k): s.cam, s.things, s.spots, s.words, s.k = cam, things, list(spots), list(words), k

# ---------------------------------------------------------------- at the table
def cold(s, t):
    P = plan('cold')
    if t >= P['cut']: return mouth(s, t - P['cut'], s.dur - P['cut'], t)
    lift, take = P['lift'], P['take']; cx = keys(t, (0, (-3., -58., 17., -1.2, 5.0, 39.)), (s.c(2) - 1.5, (-1., -54., 15., -.6, 4.6, 38.)), (s.c(2) + 1.2, (2.0, -40., 13., 1.8, 1.6, 26.)), (take + .2, (2.0, -40., 13., 1.8, 2.0, 27.)), (take + 2.2, (4.0, -46., 16., 4.5, 3., 32.)))
    cam = Cam(cx[:3], (cx[3], -1., cx[4]), cx[5], focus=np.hypot(cx[1] + 4, cx[2]), aper=10.); a, b = ss(lift, take, t), ss(take + .25, take + 1.8, t); pc = np.array((1.6, -5.2, 1.1)); rest = np.array((21., 2., 3.88)); hold, q1 = holding(pc, 48., 6.); up = np.array((26., 10., 34.)) * b ** 1.3
    if t < lift: hd = hand(rest + (0, 0, .03 * math.sin(t * 1.3)), tilt(0))
    else: arc = np.array((0, 0, 9.)) * math.sin(math.pi * a) * (1 - a * .4); d = 48. * ss(0, .8, a); hd = hand(rest + (hold - rest) * a + arc + up, tilt(d - 25 * b, 6. * a), dict(flat=1 - ss(0, .45, a), reach=ss(0, .45, a) * (1 - ss(.7, 1., a)), pinch=ss(.7, 1., a)))
    ch = pod(0, np.array((-3.9, -6.4, 0)) + up, 9.); T = cup((-15.5, 3.5, 0), 70 - .04 * t) + [thing('spoon', (-1., 9.5, 0), quat((0, 0, 1), 14.), T=0, rim=.7), hd] + ch; sp = []
    def mark(p, T_, a0, a1, **k): sp.append(dict(**see(cam, p), T=T_, alpha=bump(t, a0, a1, .25), **k))
    mark((-15.5, 1.2, 6.), 70 - .04 * t, s.w(1, 'tea'), s.w(1, 'hand') - .2); mark((17., .5, 2.8), 33.1, s.w(1, 'hand'), s.c(1, 1) + 1.0, side=-1); mark((3., 12., 0), 22.6, s.w(1, 'table'), s.e(1) + .7); mark((1.8, -5.5, 2.0) + up, COLD, s.c(2) - .1, lift + 1.0)
    return Pic(cam, T, sp, table=TABLE, warm=table_heat('cold', t), plume=steam((-15.5, 3.5, 6.4), t), blobs=[(1.45, .98, .16, .30, 3.2), (.25, 1.0, .20, .2, -3.4)])
def head_T(nose=0., sweat=0., t=0., burn=0.):
    """The warmth of a face, as such cameras see it: the inner corners of the eyes are warmest, the nose and the ears coolest. nose and sweat go from 0 to 1."""
    v = arr('head')[0]; x, y, z = v.T; ax = np.abs(x); g = lambda cx, cy, cz, r: np.exp(-((ax - cx) ** 2 + (y - cy) ** 2 + (z - cz) ** 2) / (r * r)); wob = np.sin(x * 1.1 + 2) * np.sin(z * .9) * .35 + np.sin(x * 2.7 + z * 1.9) * .18; T = 33.9 + wob + 1.9 * g(1.7, -9.2, 4.4, 1.6) + .8 * g(3.2, -8.2, 4.6, 2.4) + .9 * g(0, -10.5, -2.9, 2.4) - .8 * g(5.6, -6.5, -1., 3.4) + 1.2 * np.clip((-8.5 - z) / 4, 0, 1)
    T += (-4.6 + 6.0 * nose) * g(0, -12., .8, 2.5) + (-1.3 + 2.0 * nose) * g(0, -10.8, 3.2, 1.8) + nose * .9 * g(4.6, -7.5, -.5, 3.2) - 3.0 * np.clip((ax - 7.6) / 1.2, 0, 1) * (np.abs(z - 2) < 5) * (y > -4)
    line = 10.2 - .30 * np.clip(-y, -4, 9) * 0 + 1.1 * np.cos(x * .35) - 1.6 * np.clip((y + 6.5) / 3, 0, 1) - 4.2 * np.clip((y + 3.) / 5, 0, 1); hair = np.clip((z - line) / .7, 0, 1) * (z > -4); T = T * (1 - hair) + hair * (27.4 + .5 * np.sin(np.arctan2(x, y + 1) * 40 + z * .6) + .6 * np.exp(-np.maximum(z - line, 0) / 1.2) * 3); cloth = np.clip((-14.0 - z - .20 * (y + 2)) / .5, 0, 1); T = T * (1 - cloth) + cloth * (26.4 + .5 * np.sin(z * 2.5 + x * .6))
    if sweat > 0:
        fore = np.clip((z - 6.6) / 1.4, 0, 1) * np.clip((line + .4 - z) / .8, 0, 1) * np.clip((-y - 4.5) / 3, 0, 1); upper = np.exp(-(((ax - .9) / 1.1) ** 2 + ((z + 1.5) / .35) ** 2)) * (y < -9); T -= (fore * 1.5 + upper * 1.3) * ss(0, .7, sweat); R = np.random.default_rng(4); pts = v[R.choice(np.nonzero(fore > .15)[0], 78)]; ph = R.uniform(0, 1, 78); low = T - 3.6
        for p, q in zip(pts, ph):
            a = ss(q * .8, q * .8 + .2, sweat)
            if a > 0: r = .16 + .20 * ((q * 7) % 1); T -= 3.4 * a * np.exp(-((x - p[0]) ** 2 + (y - p[1]) ** 2 + (z - p[2]) ** 2) / (r * r * 1.6))
        T = np.maximum(T, low)
    return T.astype('f4')
def face_things(**k): return [thing('head', Tv=head_T(**k), grain=.25, rim=.42), thing('eyes', grain=.1, rim=.3)]
def mouth(s, u, dur, t):
    """Close to somebody who has just bitten off the end of a chilli."""
    a = u / dur; cam = Cam((-26 + 5 * a, -33 + 2 * a, -4.0), (-1.2, -7.5, -3.4 + .5 * a), 30, focus=33, aper=10.); sh = .05 * math.sin(t * 31) * math.exp(-u * .8); pull = ease((u - .5) / 1.3); q = frame_to((.18, .96, .10), (0, 0, 1)); tip = np.array((-.2, -9.4, -3.0)) + np.array((-7., -13., -9.)) * pull; p = tip - qrot(q, (6.6, .1, 0)); c = pod(0, p, q=q, z=0.); hp, hq = holding(p + qrot(q, (1.2, 0, 0)), 0); hq = qmul(quat((0, 0, 1), 60), qmul(quat((1, 0, 0), 30), tilt(25))); hp = p + qrot(q, (1.2, .1, 0)) - qrot(hq, gl(W, H)['data']['pinch']); tr = s.c(3, 1) - plan('cold')['cut']
    walk = keys(u, (0, (-.3, -10.8, -2.9)), (tr - .5, (-.3, -10.8, -2.9)), (tr + .3, (-3.2, -8.9, -4.6)), (tr + 1.1, (-3.6, -8.4, 1.0)), (tr + 2., (-1.8, -9., 4.4))); Tw = keys(u, (0, 34.6), (tr - .5, 34.6), (tr + .3, 33.4), (tr + 1.1, 33.6), (tr + 2., 35.6)); return Pic(cam, [dict(x, I=x['I'] + np.array([sh] + [0] * 9, 'f4')) for x in face_things()] + c + [hand(hp, hq, dict(pinch=1.))], [dict(**see(cam, walk), T=Tw + .1 * math.sin(t * 9), alpha=ss(.5, .8, u))], blobs=[(.3, .3, .1, .6, -2.5), (1.6, .9, .2, .3, 2.5)])
def title(s, t): cam = Cam((2.5 + .6 * math.sin(t * .2), -46, 58 - 1.2 * t), (2.5, .8, 0), 60, focus=74, aper=4.); return Pic(cam, pod(3, (23.5, -11.5, 0), 28.) , [], table=TABLE, warm=table_heat('title', t), blobs=())

# ---------------------------------------------------------------- the drawing of the gate
_l = {}
def lipids():
    if not _l:
        R = np.random.default_rng(9); g = []
        for j in range(11):
            for i in range(-24, 25):
                x, y = i * 1.02 + (j % 2) * .51, j * .95
                if (x / 3.9) ** 2 + ((y - 1.6) / 3.2) ** 2 > 1: g.append((x, y))
        _l['g'] = np.array(g); _l['r'] = R.uniform(0, 6.28, (len(g), 2, 4)); tail = []
    return _l['g'], _l['r']
@lru_cache(1)
def gate_shapes():
    """Four like parts stand round a hole, each a bundle of coils; only shapes, so that the drawing can put them where it likes."""
    from things import tube, smooth, join as J, normals as Nn
    X = []
    for k in range(6): a = k / 6 * 6.283; z = np.linspace(-3.4, 3.4, 90); r = .16; X.append(tube(np.stack([.86 * math.cos(a) + .30 * np.cos(z * 5.2 + k) + .10 * z * math.sin(a), .86 * math.sin(a) + .30 * np.sin(z * 5.2 + k), z * (1.12 if k % 2 else .95)], 1), .27, 10))
    v, f = J(*X); g = gl(*_g_size()); 
    return v.astype('f4'), f
def _g_size(): import look; return look._g.get('size', (W, H))
def ensure(name, X, T=36.):
    import look
    g = gl(*_g_size())
    if name not in look._keep: v, f = np.asarray(X[0], 'f4'), np.asarray(X[1], 'i4'); look._keep[name] = (v, f, normals(v, f), np.full(len(v), T, 'f4'))
def tails():
    from things import tube, smooth, join as J
    return J(*[tube(smooth([(x, 0, -.3), (x * 1.5, .05, -1.0), (x * 1.1, -.05, -1.7), (x * 1.6, 0, -2.45)], 14), .085, 7) for x in (-.2, .2)])
def capsaicin():
    """The molecule: a ring with its two oxygens, a link with nitrogen, and a long tail. Balls at the atoms, sticks between them (hydrogen left out)."""
    r = 1.39; ring = [(r * math.cos(a), r * math.sin(a), 0) for a in np.linspace(0, 2 * math.pi, 6, False)]; A = list(ring); B = [(i, (i + 1) % 6) for i in range(6)]
    def add(p, to): A.append(p); B.append((to, len(A) - 1)); return len(A) - 1
    k = add((2.8 * math.cos(math.pi), 2.8 * math.sin(math.pi), 0), 3) if False else None
    o1 = add((-1.38, -2.40, .1), 4); o2 = add((-2.8, 0, 0), 3); add((-2.75, -2.75, .2), o1); c = add((2.85, .1, 0), 0); n = add((3.6, 1.35, .15), c); c = add((5.05, 1.35, .2), n); add((5.7, 2.45, .3), c); z = 1
    for i in range(7): c = add((5.75 + 1.27 * (i + 0), .05 - .72 * (i % 2) + .0, .2 + .1 * math.sin(i)), c)
    add((A[c][0] + .7, A[c][1] + 1.35, .2), c); return np.array(A) * .30, B
def molecule(p, q, T, s=1.):
    from things import tube
    A, B = capsaicin(); ensure('stick', tube([(0, 0, 0), (0, 0, 1)], .10, 10)); P = np.array([qrot(q, a) for a in A - A.mean(0)]) * s + p; out = [thing('ball', P, s=np.where(np.isin(np.arange(len(P)), (6, 7, 10, 12)), .34, .27) * s, T=T, k=0., grain=0., rim=.3)]; I = []
    for a, b in B: d = P[b] - P[a]; l = np.linalg.norm(d); I.append((P[a], frame_to(np.cross(d, (.3, .5, .8)), d), l))
    for a, qk, l in I[:]: out.append(None)
    st = thing('stick', np.array([a for a, _, _ in I]), np.array([qk for _, qk, _ in I]), np.array([l for _, _, l in I]), T=T, k=0., grain=0., rim=.3); return [out[0], st]
def membrane(t, warm, opened, mol=None, dockT=COLD, pulse=None, ions=0., calm=1.):
    """The skin of a nerve ending, cut open in front of the gate. warm: its temperature. opened: 0 to 1."""
    ensure('tails', tails()); ensure('part', gate_shapes()); g, r = lipids(); jig = .05 + .010 * max(warm - 30, 0); X, S = [], []; out = []
    for side in (0, 1):
        w = r[:, side]; p = np.stack([g[:, 0] + jig * np.sin(t * 5.1 + w[:, 0]) + jig * np.sin(t * 8.3 + w[:, 1]), g[:, 1] + jig * np.sin(t * 6.7 + w[:, 2]), (1 if side == 0 else -1) * (2.72 + jig * np.sin(t * 7.3 + w[:, 3]))], 1); m = np.hypot(p[:, 0] / 3.4, (p[:, 1] - 1.6) / 2.8); push = np.clip(1.25 - m, 0, 1) * .5 * opened; p[:, 0] += np.sign(p[:, 0]) * push; q = ID if side == 0 else quat((1, 0, 0), 180); out += [thing('ball', p, s=.50, T=warm, k=0., grain=.5, rim=.5), thing('tails', p, q, T=warm - 1.7, k=0., grain=.3, rim=.6)]
    for k, (dx, dy) in enumerate(((-1, 0), (0, 1), (1, 0))): d = 1.42 + .82 * opened; out.append(thing('part', (dx * d, 1.4 + dy * d, .15), qmul(quat((dy, -dx, 0), 7. * opened), quat((0, 0, 1), 40 * k)), 1.0, T=warm + 2.2 + 3.5 * opened, k=0., grain=.5, rim=.6))
    if ions > 0:
        k = np.arange(34); u = (k / 34 + t * .30) % 1; R = np.random.default_rng(1).uniform(-1, 1, (34, 2)); z = 8.5 - 17 * u; sq = np.clip((np.abs(z) - 2.) / 5, 0, 1); p = np.stack([R[:, 0] * (.35 + 5.5 * sq), 1.4 + R[:, 1] * (.35 + 2.4 * sq), z], 1); keep_ = (p[:, 2] > 3.4) | (ions > (3.4 - p[:, 2]) / 12); out.append(thing('ball', p[keep_], s=.27, T=52., k=0., grain=0., rim=.35))
    if mol is not None: out += molecule(mol[0], mol[1], dockT, 1.15)
    return out
def nerve(t, pulses, warm=36.):
    """The fibre below, along which the report runs: warm where it is just passing."""
    from things import tube, smooth
    import look
    if 'nerve' not in look._keep: P = smooth([(-3.5, 1.4, -6.6), (6, 1.6, -7.5), (22, 3.5, -6.9), (44, 6, -8.)], 300); ensure('nerve', tube(P, .95 + .10 * np.sin(np.arange(300) * .21), 26))
    v = arr('nerve')[0]; T = np.full(len(v), warm - 2.2)
    for a in pulses:
        x = -4 + (t - a) * 13.
        if t > a: T += 33 * np.exp(-((v[:, 0] - x) / 1.9) ** 2) + 7 * np.clip(1 - np.abs(v[:, 0] - x + 5) / 7, 0, 1) * (v[:, 0] < x)
    return thing('nerve', Tv=T.astype('f4'), grain=.3, rim=.5)
def gate(s, t):
    P = plan('gate')
    if t < P['draw'] + .25:
        a = ss(0, P['draw'] + .3, t); cam = Cam((1.2 - 1.0 * a, -17 + 11.6 * a, 7.4 - 5.2 * a), (0, -4. + .6 * a, .7 + .4 * a), 32, focus=np.hypot(13 - 9.8 * a, 6.), aper=12.); return Pic(cam, [thing('tongue', grain=.9, rim=.45)], [dict(**see(cam, (.55, -4.2, 1.45)), T=36., alpha=bump(t, 1.2, s.c(0, 1) + .6))], blobs=[(.9, .98, .9, .12, 12.)], sky_=0, amb=ROOM + 6)
    o1 = ss(P['open1'], P['open1'] + .45, t) * (1 - ss(P['shut1'], P['shut1'] + .7, t)); o2 = ss(P['open2'], P['open2'] + .45, t); warm = 36 + 8.2 * ss(P['warm'], P['open1'] + .3, t) * (1 - ss(P['shut1'] - 1.2, P['shut1'] + .8, t)); H_ = [P['hot1'] + .55 * k for k in range(4)] + [P['hot2'] - 2.1 + .55 * k for k in range(9)]; pulses = [a for a in H_ if t > a]; mol = None
    if t > P['mol']:
        a = ease((t - P['mol']) / (P['dock'] - P['mol'])); w = 1 - a; p = np.array((4.35 + .55 * o2 + 11 * w, -1.15 - 2.4 * w, -.35 + 5.5 * w * (1 - .4 * w))); mol = (p, qmul(quat((0, 0, 1), 90 * 0 + 180 + 140 * w), quat((1, 0, 0), 75 + 200 * w + 3 * math.sin(t * 2))))
    z = keys(t, (P['draw'], (0., -9., 1.6, 0., .6, 34.)), (P['draw'] + 2.2, (-3., -33., 4.5, 0., -1.2, 38.)), (P['hot1'] - .3, (-3., -33., 4.5, 0., -1.2, 38.)), (P['hot1'] + 1., (2.5, -36., 3.5, 2.6, -2.6, 38.)), (P['mol'] - .6, (2.5, -36., 3.5, 2.6, -2.6, 38.)), (P['mol'] + 1.4, (4.5, -25., 4.5, 3.6, .5, 34.)), (P['open2'] + .6, (4., -26., 4.0, 3., .2, 34.)), (P['hot2'] - 1.8, (2.5, -36., 3.5, 2.6, -2.6, 38.)), (s.dur, (1.0, -40., 5., 2.4, -2.4, 38.))); cam = Cam(z[:3], (z[3], 1.4, z[4]), z[5], focus=np.hypot(z[1] - .8, z[2]), aper=9.)
    sp = [dict(**see(cam, (-9.0, -.3, 2.8)), T=warm, alpha=ss(P['draw'] + 1.6, P['draw'] + 2.1, t), side=1)]
    if mol is not None: x, y = cam.see(mol[0] + (0, 0, 1.7)); wd = [dict(tx='capsaicin', x=x, y=y - 34, size=38, align=.5, alpha=bump(t, s.w(4, 'capsaicin'), P['hot2'] - 2.), wght=640), dict(tx='辣椒素', x=x, y=y - 78, size=32, name='NotoSansSC', align=.5, alpha=bump(t, s.w(4, 'capsaicin'), P['hot2'] - 2.))]
    else: wd = []
    for a, b in ((P['hot1'], P['shut1'] - .4), (P['hot2'] - .1, s.dur)):
        g = bump(t, a + .3, b, .3)
        if g > 0: x, y = cam.see((9.6, 1.8, -5.6)); wd += [dict(tx='HOT. LET GO.', x=x, y=y + 46, size=44, align=.5, alpha=g, wght=720), dict(tx='烫！快松开！', x=x, y=y - 4, size=34, name='NotoSansSC', align=.5, alpha=g)]
    return Pic(cam, membrane(t, warm, max(o1, o2), mol, ions=max(o1, o2)) + [nerve(t, pulses, warm)], sp, wd, amb=ROOM, blobs=[(.9, .75, 1.2, .22, 3.), (.9, .1, 1.2, .1, -1.5)], sky_=0.)
_w = {}
def wells():
    if not _w:
        R = np.random.default_rng(12); C, W_ = [], []
        for j in range(8):
            for i in range(12):
                c = ((i - 5.5) * 5.2, (j - 3.5) * 5.2, 0); W_.append(c); m = 0; Q = []
                while len(Q) < 15 and m < 4000:
                    m += 1; a, r = R.uniform(0, 6.28), 1.72 * math.sqrt(R.uniform()); p = (r * math.cos(a), r * math.sin(a)); s = R.uniform(.24, .36)
                    if all(math.hypot(p[0] - q[0], p[1] - q[1]) > .92 * (s + q[2]) for q in Q): Q.append((*p, s))
                C += [(c[0] + x, c[1] + y, .22, s, j * 12 + i) for x, y, s in Q]
        _w['w'], _w['c'] = np.array(W_), np.array(C)
    return _w['w'], _w['c']
HIT = 4 * 12 + 7; TRY = (2 * 12 + 2, 3 * 12 + 9, 5 * 12 + 3)
def found(s, t):
    from things import lathe
    ensure('dish', lathe([(0, .12), (1.9, .12), (2.0, .2), (2.12, 1.25), (2.24, 1.25), (2.3, 1.1), (2.3, 0), (0, 0)], 48)); P = plan('found'); Wc, C = wells(); k = C[:, 4].astype(int); warm = 3.2 * ss(P['warm'], P['warm'] + 1.4, t) * 5.4; T = np.full(len(C), 24.4 + warm * .92) + np.sin(np.arange(len(C)) * 2.3) * .5; lit = ss(P['lit'], P['lit'] + .35, t) * (1 - ss(P['warm'] - .7, P['warm'] - .1, t)) + ss(P['again'], P['again'] + .35, t); wave = .75 + .25 * np.sin(t * 6 + np.arange(len(C)) * 1.7); T = np.where(k == HIT, T + 33 * lit * wave, T); hx, hy, _ = Wc[HIT]; A = P['try_']; focus_ = [Wc[i] for i in TRY]
    z = keys(t, (0, (-8., -42., 46., -2., 0.)), (s.c(1) - .8, (0., -37., 43., 1., 0.)), (A[0] - .1, (focus_[0][0], focus_[0][1] - 14, 15., *focus_[0][:2])), (A[1] - .45, (focus_[0][0], focus_[0][1] - 14, 15., *focus_[0][:2])), (A[1] + .05, (focus_[1][0], focus_[1][1] - 14, 15., *focus_[1][:2])), (A[2] - .45, (focus_[1][0], focus_[1][1] - 14, 15., *focus_[1][:2])), (A[2] + .05, (focus_[2][0], focus_[2][1] - 14, 15., *focus_[2][:2])), (P['lit'] - 1.0, (focus_[2][0], focus_[2][1] - 14, 15., *focus_[2][:2])), (P['lit'] - .1, (hx, hy - 12, 14., hx, hy)), (P['warm'] - .4, (hx, hy - 15, 17., hx, hy)), (P['warm'] + 1.8, (hx - 2, hy - 24, 26., hx - 1, hy)), (s.dur, (hx - 4, hy - 34, 40., hx - 3, hy - 1)))
    cam = Cam(z[:3], (z[3], z[4], 0), 32, focus=math.hypot(z[1] - z[4], z[2]), aper=6.); drops = [thing('ball', (Wc[i][0], Wc[i][1], .5 + 9 * (1 - ((t - a + .55) / .5)) ** 1.), s=.42, T=COLD, k=0., grain=0.) for i, a in [*zip(TRY, A), (HIT, P['lit'] - .1)] if 0 < t - a + .55 < .5]; sp = [dict(**see(cam, (hx + 2.6, hy + 2.6, .6)), T=24.4 + warm, alpha=ss(P['warm'], P['warm'] + .4, t))]
    return Pic(cam, [thing('dish', Wc, T=ROOM - .6 + warm * .8, k=0., grain=.2, rim=.8), thing('ball', C[:, :3], s=C[:, 3], T=T, k=0., grain=.6, rim=.75)] + drops, sp, table=TABLE, amb=ROOM + warm * .25, shine=.6)

# ---------------------------------------------------------------- outdoors
_br = {}
def twig():
    from things import tube, smooth, join as J
    if not _br:
        ensure('twig', J(tube(smooth([(-46, 3, -5), (-20, 1, -.6), (0, 0, -.55), (16, .5, -.2), (44, 6, 6)], 120), np.linspace(.9, .5, 120), 14), tube(smooth([(-13, .5, -.6), (-17, -2, 4), (-20, -3, 11)], 50), np.linspace(.42, .2, 50), 10), tube(smooth([(13, .3, -.3), (18, -2, 6), (25, -3, 13)], 50), np.linspace(.42, .2, 50), 10)), 13.4); a = np.linspace(0, 1, 40); V, F = [], []
        for i in range(40):
            L, w_ = a[i] * 6.4, 1.55 * math.sin(math.pi * min(a[i] * .96 + .04, 1)) ** .8 * (1 - a[i] * .45)
            for j in range(9): u = j / 4 - 1; V.append((u * w_, L, -.35 * abs(u) + .8 * math.sin(a[i] * 2.2) - 2.2 * a[i] ** 2 + .10 * math.cos(u * 3) * math.sin(L * 5)))
        F = [(i * 9 + j, i * 9 + j + 1, i * 9 + j + 10) for i in range(39) for j in range(8)] + [(i * 9 + j, i * 9 + j + 10, i * 9 + j + 9) for i in range(39) for j in range(8)]; ensure('leaf', (np.array(V), np.array(F)), 14.2); _br[0] = 1
    R = np.random.default_rng(5); return [thing('twig', grain=.5), thing('leaf', [(-20, -3, 11), (-17.5, -2.2, 6), (25, -3, 13), (19, -2.2, 7), (-30, 2, -1.5), (30, 3, 2.5), (-9, .4, -.5), (36, 4.5, 4.)], np.array([qmul(quat((0, 0, 1), a), quat((1, 0, 0), b)) for a, b in ((120, 20), (200, 0), (-70, 10), (-20, -10), (30, 15), (-140, 20), (170, -20), (20, 25))]), np.array((1.5, 1.2, 1.5, 1.2, 1.6, 1.5, 1.1, 1.3)), T=R.uniform(-.8, .8, 8), grain=.6)]
def hung(k, p, turn=0., sway=0.): q = qmul(quat((0, 1, 0), 84 + sway), quat((1, 0, 0), turn)); return pod(k, p, q=q, z=0., T=-4.)
def bird(s, t):
    P = plan('bird')
    if P['mouse'] <= t < P['back']: return mouse(s, t - P['mouse'], P['back'] - P['mouse'], t)
    late = t >= P['back']; dip = max(bump(t, a - .16, a + .34, .15) for a in P['peck']) if not late else 0.; look_ = 0. if late else 6 * math.sin(math.floor(t * 1.4) * 2.1) * (1 - dip); lean = 4 + 34 * dip; base = np.array((0, 0, 0)); q = qmul(quat((0, 0, 1), look_), quat((0, 1, 0), -lean)); hop = .12 * abs(math.sin(t * 2.2)); eaten = 0 if t < P['peck'][0] else 1 if t < P['peck'][1] else 2; q0 = quat((0, 0, 1), 0)
    v = arr('bird')[0]; Tb = 27 + 1.2 * np.sin(v[:, 0] * 2.2 + 2.6 * np.sin(v[:, 2] * 1.3)) * .5 + 1.6 * np.exp(-((v[:, 0] + 5.6) ** 2 + (v[:, 2] - 14.6) ** 2) / 7) - 1.6 * np.clip((v[:, 0] - 6) / 6, 0, 1); X = [thing('bird', base, q, Tv=(Tb - 5.).astype('f4'), grain=1.1, rim=.6), thing('bill', base, q, T=-1.5), thing('birdeye', base, q, T=0., rim=.2)] + [thing('legs', base, q0, T=-1.)] + twig(); tip = qrot(q, (-10.6, 0, 13.2))
    X += hung(1, (-15.2, -1.5, 8.6), 40, 2 * math.sin(t * 1.3)) if eaten < 2 and not late else []; X += hung(2, (-19.5, -2.6, 12.2), 160, 2 * math.sin(t * 1.1 + 1)) if eaten < 1 and not late else []; X += hung(4, (24.4, -3, 13.), 100, 2 * math.sin(t * 1.2 + 2)); sp = []
    if late: q5 = qmul(quat((0, 0, 1), 8), quat((0, 1, 0), 28)); X += pod(5, tip + (.5, -.2, .1) - qrot(q5, (4.6, .4, 0)), q=q5, z=0., T=-4.)
    z = keys(t, (0, (-9., -62., 10., -1.5, 6.0, 42.)), (P['fall'], (-6., -58., 9., .5, 5.8, 42.))) if not late else keys(t, (P['back'], (-15., -38., 14., -6.2, 10.6, 38.)), (s.dur, (-17., -33., 14.6, -6.6, 11.6, 38.))); cam = Cam(z[:3], (z[3], 0, z[4]), z[5], focus=np.linalg.norm(np.array(z[:3]) - (z[3], 0, z[4])), aper=14.); pl = None
    if t > P['fall'] and not late: k = np.arange(9); a = t - P['fall'] - k * .13; m = a > 0; a = a[m]; X.append(thing('ball', np.stack([5.4 + .5 * np.sin(k[m] * 2.) + a * .5, .4 * np.cos(k[m] * 3), 5. - 60 * a * a], 1), s=.30, T=27, k=0., grain=0.)) if m.any() else None
    sp.append(dict(**see(cam, qrot(q, (-5.85, -1.7, 15.05))), T=38.6, alpha=bump(t, s.c(0) + .3, s.c(0) + 2.4) if not late else 0.)); return Pic(cam, X, sp, amb=8.5, blobs=[(.9, .0, 1.4, .16, 4.), (1.5, .75, .3, .1, 1.6), (.2, .9, .2, .1, -2.5)], sky_=-3.)
def mouse(s, u, dur, t):
    a = u / dur; run = ease(u / 1.1); x = 24 - 19 * run; R = np.random.default_rng(8); sd = np.stack([R.uniform(-9, 3, 12), R.uniform(-3.5, 3, 12), np.full(12, .28)], 1); left = sd[np.arange(12) >= np.floor((u - 1.2) * 4.5)] if u > 1.2 else sd; q = qmul(quat((0, 0, 1), -90 - 12 + 3 * math.sin(t * 9) * (run >= 1)), quat((1, 0, 0), 2 * math.sin(t * 21))); X = [thing('rat', (x, .8, 0), q, T=-1.5, grain=1.4, s=1.35)] + ([thing('ball', left, s=.30, T=17.5, k=0., grain=0.)] if len(left) else []); cam = Cam((-5 + 3 * a, -34, 7.5), (1. + 1.5 * a, 0, 1.6), 36, focus=31, aper=14.); return Pic(cam, X, [dict(**see(cam, (x - 4., -.6, 3.6)), T=30.5, alpha=0.)], table=TABLE, amb=9., shine=.5)
_m = {}
def spread():
    """When the mould reaches each point of the fruit: the shortest way over its skin from the sting, along edges that are quick and slow by chance."""
    if not _m:
        from scipy.sparse import coo_matrix
        from scipy.sparse.csgraph import dijkstra
        for k, x0 in ((0, 4.2), (4, 4.2)):
            v, f = arr(f'chilli{k}')[:2]; key = np.round(v * 400).astype('i8'); _, first_, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); e = np.sort(inv[e], 1); e = np.unique(e, axis=0); p = v[first_]; l = np.linalg.norm(p[e[:, 0]] - p[e[:, 1]], axis=1); R = np.random.default_rng(k); w = l * R.lognormal(0, .85, len(l)) + 1e-6; n = len(p); a = int(np.argmin(np.abs(p[:, 0] - x0) + np.abs(p[:, 2] - .3) - .8 * np.sign(p[:, 1]) * 0 + 9 * (p[:, 1] < p[:, 1].mean()) * 0)); d = dijkstra(coo_matrix((w, (e[:, 0], e[:, 1])), (n, n)).tocsr(), directed=False, indices=a); _m[k] = (d[inv], np.linalg.norm(v - p[a], axis=1), p[a])
    return _m
def mould(s, t):
    M_ = spread(); st = plan('mould')['sting']; g = max(t - st - 1.0, 0); X = []; sp = []; pos = {0: (-9.5, 0, 12.5), 4: (9.5, 0, 12.5)}; ang = {0: 84., 4: 84.}; ensure('beam', __import__('things').tube([(-60, 0, 15.6), (60, 0, 16.6)], .7, 16), 14.)
    for k in (0, 4):
        d, r, p0 = M_[k]; q = qmul(quat((0, 1, 0), ang[k] + 1.2 * math.sin(t * 1.1 + k)), quat((1, 0, 0), 90)); mild = k == 0; reach_ = g * 1.05 if mild else min(g * 1.05, .75); f = np.clip((reach_ - d) / .25, 0, 1); v = arr(f'chilli{k}')[0]; T = COLD - 4. + f * (9.5 + 1.6 * np.sin(v[:, 0] * 7 + 3 * np.sin(v[:, 1] * 5)) * np.sin(v[:, 2] * 8 + v[:, 0] * 3)); X += [thing(f'chilli{k}', pos[k], q, 1.35, Tv=T.astype('f4'), grain=.12, rim=.1), thing(f'stem{k}', pos[k], q, 1.35, T=-4., rim=.1)]; b = np.asarray(pos[k]) + qrot(q, p0) * 1.35; n = qrot(q, np.array(p0) * (0, 1, 1)); n = n / (np.linalg.norm(n) + 1e-9); n = np.array((0, -1., 0)); come = ease((t - st + 1.6) / 1.6); away = ease((t - st - 1.6) / 1.4); bp = b + np.array((0, -1.35, 0)) + np.array((14. if k else -14., -9, 9)) * (1 - come) + np.array((13. if k else -13., -8, 12)) * away; qb = qmul(frame_to((0, 0, -1), n) if False else quat((1, 0, 0), 90), quat((0, 0, 1), 60 if k else 120))
        if 0 < come and away < 1: X += [thing('bug', bp - np.array((0, -.3, 0)) - qrot(qb, (-1.6, 0, 0)) * .8, qb, .8, T=-3.)]
    X.append(thing('beam')); names = ss(s.w(0, 'hot') - .1, s.w(0, 'hot') + .3, t); nm = ss(s.w(0, 'mild') - .1, s.w(0, 'mild') + .3, t); cam = Cam((0 + 1.5 * math.sin(t * .15), -50 + 6 * ss(0, s.dur, t), 6), (0, 0, 6.6), 43, focus=47, aper=12.); wd = []
    for k, en, zh, a in ((4, 'hot', '辣', names), (0, 'mild', '不辣', nm)): x, y = cam.see((pos[k][0] + (-4.6 if k else 4.6), 0, 10.)); al = 1 if k else 0; wd += [dict(tx=en, x=x, y=y, size=44, alpha=a, align=al, wght=640), dict(tx=zh, x=x, y=y + 48, size=34, name='NotoSansSC', alpha=a, align=al)]
    return Pic(cam, X, sp, wd, amb=8.5, blobs=[(.9, .0, 1.4, .16, 4.), (.3, .85, .4, .1, 1.5)], sky_=-2.)

# ---------------------------------------------------------------- help
DRINKS = (('water', '水'), ('seltzer', '气泡水'), ('cola', '可乐'), ('no-alcohol beer', '无醇啤酒'), ('cherry drink', '樱桃饮料'), ('whole milk', '全脂牛奶'), ('skimmed milk', '脱脂牛奶'))
def help_(s, t):
    from things import lathe
    P = plan('help'); X, wd = [], []; m, c = ss(P['milk'], P['milk'] + 1.1, t), ss(P['cherry'], P['cherry'] + 1.1, t); z = keys(t, (0, (-4., -58., 17., .6, 5., 33.)), (P['drink'][0] - .9, (-3., -54., 16., .6, 5., 33.)), (P['drink'][0] + .9, (1.5, -92., 25., 1.8, 5.4, 41.)), (P['milk'] - .4, (1.5, -89., 24., 1.8, 5.4, 41.)), (P['milk'] + 1.6, (12., -72., 21., 14.5, 5.4, 39.)), (s.dur, (12., -69., 20., 14., 5.4, 39.))); cam = Cam(z[:3], (z[3], 0, z[4]), z[5], focus=abs(z[1]) - 6 * m, aper=8.)
    for i, (en, zh) in enumerate(DRINKS):
        a = ease((t - P['drink'][i] + .5) / .5) if t < s.e(0) + 9 else 1.; f = m if i > 4 else c if i == 4 else 0.; x = (i - 3) * 8.9; p = np.array((x, 3 - 7.5 * f + 26 * (1 - a), 0)); low = .30 * ss(P['all'] + .16 * i, P['all'] + .16 * i + .8, t); T0 = 9.5 + 1.2 * math.sin(i * 2.1); lv = 9.6 * (1 - low)
        if a <= 0: continue
        v = arr('glass')[0]; Tg = ROOM - .8 + (T0 + 1.5 - ROOM + .8) * np.clip((lv + .6 - v[:, 2]) / 1.2, 0, 1); ensure('level', lathe([(0, 0), (3.14, 0)], 90), 10.); X += [thing('glass', p, Tv=Tg.astype('f4'), grain=.5, rim=.75), thing('level', p + (0, 0, lv), T=T0 - 10., grain=.2)]; sx, sy = cam.see(p + (0, 0, 12.4)); al = a * (1 - .62 * max(m, c) * (i < 4) - .5 * m * (1 - c) * (i == 4)) * ss(P['drink'][6] + .2, P['drink'][6] + .8, t); wd += [dict(tx=en, x=sx, y=sy - 58 + (0 if i % 2 else 0), size=30, align=.5, alpha=al, wght=640), dict(tx=zh, x=sx, y=sy - 20, size=28, name='NotoSansSC', align=.5, alpha=al)]
    g = ease((t - P['drink'][0] + .7) / .8)
    if g < 1: q = np.array((6. - 60 * g, 1., 0)); v = arr('glass')[0]; X += [thing('glass', q, Tv=(ROOM - .8 + (COLD - ROOM) * np.clip((9.4 - v[:, 2]) / 1.2, 0, 1)).astype('f4'), grain=.4, rim=.7), thing('milk', q, T=0., grain=.2)] + pod(1, (-11. - 60 * g, -4., 0), 12.); x_, y_ = cam.see(q + (0, 0, 12.6)); al = ss(s.w(0, 'tomato') - .6, s.w(0, 'tomato') - .1, t) * (1 - g) ** 3; wd += [dict(tx='tomato juice with capsaicin', x=x_, y=y_ - 62, size=34, align=.5, alpha=al, wght=640), dict(tx='加了辣椒素的番茄汁', x=x_, y=y_ - 20, size=30, name='NotoSansSC', align=.5, alpha=al)]
    return Pic(cam, X, [dict(**see(cam, (-6., -4.4, 1.6)), T=COLD, alpha=bump(t, .3, P['drink'][0] - 1.))], wd, table=TABLE, blobs=[(.9, 1.0, .6, .1, 1.6)])
def mint(s, t):
    cam = Cam((-44 + 1.2 * math.sin(t * .3), -17, -2.5), (-1.5, -14.5, -2.6), 36, focus=44, aper=8.); br = s.c(1) - .5; n = 90; k = np.arange(n); R = np.random.default_rng(2); a = t - br - k * .028; m = a > 0; a = a % 3.4; a = a[m]; r = R.normal(0, 1, (n, 3))[m]; d = 15 * (1 - np.exp(-a * .95)); pl = np.stack([r[:, 0] * (.3 + .14 * d), -10.8 - d, -3.0 - .10 * d + r[:, 2] * (.25 + .12 * d) + .30 * a * a, .8 + .20 * d, 1.5 * np.exp(-a * .95) * np.minimum(a * 6, 1) * np.clip((3.1 - a) / 1.0, 0, 1) ** 1.5], 1); ensure('leaf', (np.zeros((3, 3)), np.array([[0, 1, 2]]))) if False else twig(); u = ease((t - .3) / 1.3); lp = np.array((-1.4, -14.8 - 7 * (1 - u), -3.9 - 9 * (1 - u))); away = ease((t - s.c(1) + 1.0) / .9); lp = lp + np.array((0, -9, -13)) * away
    X = face_things() + [thing('leaf', [lp, lp + (.2, .2, .2), lp + (.1, 0, -.1)], np.array([qmul(quat((1, 0, 0), a_), quat((0, 1, 0), 78)) for a_ in (28, -30, 88)]), np.array((.95, .85, .8)), T=2.6, grain=.4)]; return Pic(cam, X, [dict(**see(cam, (-.5, -20.0, -4.2)), T=34.0, alpha=ss(s.w(1, 'thirtyfour') - .2, s.w(1, 'thirtyfour') + .2, t) if any('thirty' in w[0] for w in s.lines[1]['words']) else 0., side=-1)], plume=pl, plumeT=34., amb=ROOM - 1.5, blobs=[(1.5, .8, .3, .3, 2.), (.2, .2, .3, .3, -1.5)])
def taste(s, t):
    P = plan('taste'); a, b = ease((t - P['take'] + 1.2) / 1.2), ease((t - P['take'] - .15) / 1.2); pc = np.array((1., -4.6, 2.2)); hold, q1 = holding(pc, 50., 8.); far = np.array((34., 6., 20.)); bitten = t > P['bite'] + .9; X = [thing('plate', (0, -3, 0), T=-.1 + 1.2, rim=.75, grain=.2)]; up = np.array((22., 8., 32.)) * b ** 1.3
    if not bitten: X += pod(2, np.array((-4.2, -5.6, .75)) + up, 10.); X += [hand(far + (hold - far) * a + up, tilt(20 + 30 * a - 20 * b, 8.), dict(reach=1 - ss(.6, 1, a), pinch=ss(.6, 1, a)))]
    else: X += [dict(x, front=-1e9) for x in half()]
    sh = 0.
    for k, r in enumerate(P['reads']): sh += ss(r - .5, r + .3, t) * (.35, .6, 1.)[k] * (1 if t > P['bite'] else 0)
    sh *= .55; jolt = (.0034 * sh * math.sin(t * 27) + .002 * sh * math.sin(t * 41 + 1), .0044 * sh * math.sin(t * 33 + 2)); z = keys(t, (0, (-4., -46., 20., 0., 3., 32.)), (P['take'], (-3., -42., 18., 0., 2.5, 32.)), (P['bite'], (-3., -40., 18., 0., 2., 32.)), (P['reads'][0] - .3, (-3., -31., 15., -.6, 1.6, 30.)), (P['reads'][2], (-2., -23., 12., -.8, 1.4, 30.)), (s.dur, (-1., -18., 10., -.8, 1.4, 30.))); cam = Cam(z[:3], (z[3], -4.5, z[4]), z[5], focus=math.hypot(z[1] + 4.5, z[2]) * (1 + .16 * sh * math.sin(t * 2.1)), aper=11. + 10 * sh, roll=1.6 * sh * math.sin(t * 1.7)); big = 1.
    for k, r in enumerate(P['reads']): big = lerp(big, (1.35, 1.9, 2.7)[k], ss(r, r + .25, t))
    p = (-1.6, -5.2, 2.6) if bitten else np.array((0., -5.2, 2.7)) + up; return Pic(cam, X, [dict(**see(cam, p), T=COLD, big=big, alpha=ss(.6, .9, t) * (1 - bump(t, P['take'] - .9, P['reads'][0] - .1, .3)))], table=TABLE, jolt=jolt, warp=sh * .7 * (1 if t > P['reads'][1] else .4), noise_=.16 + .35 * sh, blobs=[(.9, 1., .6, .12, 1.6)])
def half():
    """What is left of the chilli after the bite."""
    import look
    if 'half' not in look._keep:
        from things import join as J
        v, f = arr('chilli2')[:2]; cut = 5.4; w = v.copy(); m = v[:, 0] > cut; w[m, 0] = cut + .18 * np.sin(v[m, 1] * 5) + .10 * np.sin(v[m, 2] * 9); ensure('half', (w, f), COLD)
    q = quat((0, 0, 1), 10.); p = np.array((-4.2, -5.6, .75 + 1.02)); return [thing('half', p, q, grain=.12, rim=.06), thing('stem2', p, q, grain=.12, rim=.06)]
def again(s, t):
    P = plan('again'); X = []
    for k, (a, p) in enumerate(zip(P['grab'], P['pods'])):
        turn = (14, -10, 20, 5, -16)[k]; up_ = ease((t - a - .15) / 1.1); up = np.array((10., 14., 36.)) * up_ ** 1.3; mid = np.array(p) + qrot(quat((0, 0, 1), turn), (4.6, .3, 0)) + (0, 0, 1.1)
        if up_ < 1: X += pod(k, np.array(p) + up, turn)
        c = ease((t - a + 1.9) / .9); g = ease((t - a + .5) / .5)
        if 0 < c and up_ < 1: r = np.array(P['rests'][k][1]) + (0, 0, 3.88); tr = P['rests'][k][2]; far = r + (30, 6, 22); hold, _ = holding(mid, 48., tr); pos = far + (r - far) * c; pos = pos + (hold - pos) * g + (0, 0, 7 * math.sin(math.pi * g)) + up; X.append(hand(pos, tilt(48 * g - 25 * up_, tr), dict(flat=1 - ss(0, .5, g), reach=ss(0, .5, g) * (1 - ss(.7, 1, g)), pinch=ss(.7, 1, g)), T=.4 * k))
    order = max(ease((t - s.w(0, 'orders') - .2) / 1.4), 0); X += [y for k, p in enumerate(((-9, 14, 0), (3, 17, 0), (14, 13, 0))) for y in pod((3, 1, 4)[k], np.array(p) + (0, 34 * (1 - order), 0), (30, -20, 15)[k])] if order > 0 else []
    cam = Cam((-4 + 6 * t / s.dur, -54, 34), (1.5, 0, 1.5), 47, focus=60, aper=7.); return Pic(cam, X, [dict(**see(cam, np.array(P['pods'][2]) + (4.6, 1.8, 1.4)), T=COLD, alpha=bump(t, .3, P['grab'][1] - 1.9))], table=TABLE, warm=table_heat('again', t))
def face(s, t):
    P = plan('face'); nose, sw = ss(P['nose'], P['nose'] + 3.2, t), ss(P['sweat'], P['sweat'] + 4.0, t); z = keys(t, (0, (52., -20., 2., 0., 1., 30.)), (s.c(1) - .6, (13., -50., 1., 0., 1., 30.)), (P['nose'] + 1.4, (7., -36., -.5, .3, .8, 30.)), (P['sweat'] - .3, (6., -35., -.5, .3, .8, 30.)), (P['sweat'] + 1.8, (-5., -31., 8., -.2, 6.4, 30.)), (s.c(3) - .6, (-6., -31., 8., -.2, 6.4, 30.)), (s.c(3) + 2.2, (-9., -47., 3., 0., .4, 31.)), (s.dur, (-9., -45., 3., 0., .4, 31.))); br = .12 * math.sin(t * 1.9); cam = Cam(z[:3], (z[3], -7., z[4]), z[5], focus=max(np.linalg.norm(np.array(z[:3]) - (z[3], -9., z[4])), 8), aper=9.); F_ = [dict(x, I=x['I'] + np.array([0, 0, br] + [0] * 7, 'f4')) for x in face_things(nose=nose, sweat=sw, t=t)]; tip = 29.3 + 6. * nose
    return Pic(cam, F_, [dict(**see(cam, (0, -12.4, 1.1)), T=tip, alpha=bump(t, P['nose'] - .3, P['sweat'] - .4)), dict(**see(cam, (-1.2, -10.3, 8.8)), T=33.9 - 2.6 * sw, alpha=bump(t, P['sweat'] + .8, s.c(3) + 1.))], amb=ROOM, blobs=[(.25, .85, .22, .3, 2.2), (1.6, .3, .2, .5, -2.)])
def end(s, t):
    m = ease((t - plan('end')['milk']) / 1.6); z = keys(t, (0, (-13., -38., 14., -12., 4.6, 32.)), (s.c(1) - .4, (-11., -40., 14., -10., 4.4, 32.)), (s.c(1, 1) + .6, (-1., -52., 16., 0., 4.6, 33.)), (plan('end')['milk'], (0., -54., 16., 1., 4.8, 33.)), (plan('end')['milk'] + 1.8, (4., -58., 17., 4.5, 5.2, 36.))); cam = Cam(z[:3], (z[3], -1., z[4]), z[5], focus=math.hypot(z[1] + 3, z[2]), aper=9.); X = cup((-15.5, 3.5, 0), ROOM + .5, ROOM + .05) + [thing('spoon', (-1., 9.5, 0), quat((0, 0, 1), 14.), T=0, rim=.7)] + pod(0, (-3.9, -6.4, 0), 9.); sp = [dict(**see(cam, (-15.5, 2., 6.2)), T=ROOM + .4, alpha=bump(t, s.c(0) + .4, s.c(1) + .6)), dict(**see(cam, (1.8, -5.5, 2.)), T=COLD, alpha=ss(s.c(1, 1), s.c(1, 1) + .3, t))]
    if m > 0:
        p = np.array((12.5 + 34 * (1 - m), 2., 0)); v = arr('glass')[0]; Tg = ROOM - .8 + (7 - ROOM + .8) * np.clip((9.9 - v[:, 2]) / 1.2, 0, 1); from_ = tilt(0, 0); q = qmul(quat((1, 0, 0), 90), FLAT); X += [thing('glass', p, Tv=Tg.astype('f4'), grain=.4, rim=.7), thing('milk', p, T=5. - 21., grain=.2), hand(p + (10.8, 3.8, 6.2), q, dict(grip=1.))]
    return Pic(cam, X, sp, table=TABLE, blobs=[(1.45, .98, .16, .30, .0)])
SCENES = dict(cold=cold, title=title, gate=gate, found=found, bird=bird, mould=mould, help=help_, mint=mint, taste=taste, again=again, face=face, end=end)
def picture(t, size=(W, H), caps=True):
    s = at(t); q = t - s.start; p = SCENES[s.id](s, q); fade = ss(0, .5, t) * (1 - ss(s.dur - .7, s.dur - .1, q) if s.id == 'end' else 1); k = dict(p.k); im = shoot(p.cam, p.things, seed=t, fade=fade, size=size, **k)
    if s.id == 'gate':                                            # the tongue turns into the drawing, once
        d = plan('gate')['draw']
        if d < q < d + .25: u = (q - d) / .25; b = gate(s, d + .26); im = (im * (1 - u) + shoot(b.cam, b.things, seed=t, **b.k) * u).astype('u1')
    return caption(instrument(im, [x for x in p.spots if x.get('alpha', 1) > .01], [x for x in p.words if x.get('alpha', 1) > .01], scale=fade), t) if caps else im
