"""The people. A Person is a set of solids and a pose: a body on a curve, limbs that bend, hands with a few shapes, and a drawn face."""
import numpy as np
from types import SimpleNamespace as NS
from shapes import *
from engine import norm

UP = np.array([0, 1., 0])
SKIN = dict(otis='#a9683f', mina='#b5744a', maud='#e9b99a', pale='#f2c9ae', olive='#cf9468', deep='#6e4429', rose='#e8a68c')


# ---------- hands: wrist at 0, fingers along +y, palm towards +z, thumb towards +x (a right hand seen from its palm) ----------
def hand_field(p):
    d = slab((0, .045, 0), (.034, .036, .014), .014); d = d.add(ell((0, .012, 0), (.025, .03, .02)), .02)
    fx = [-.025, -.0085, .0085, .025]; L = [.040, .050, .053, .046]
    def finger(i, bend, spread=0., l=1.):
        nonlocal d
        a = np.array([fx[i], .076, 0]); q = a; dirn = 0.
        for s in range(3):
            dirn += bend[s] if np.ndim(bend) else bend; v = np.array([np.sin(spread * (i - 1.5)), np.cos(dirn), np.sin(dirn)]); v /= np.linalg.norm(v); b = q + v * L[i] * l * .42; d = d.add(cap(q, b, .0102, .0096), .006); q = b
    def thumb(t1, t2):
        nonlocal d
        a = np.array([.026, .022, .004]); b = a + np.array(t1); c = b + np.array(t2); d = d.add(cap(a, b, .0135, .012), .014); d = d.add(cap(b, c, .012, .0105), .006)
    if p == 'relax': [finger(i, .32 + .05 * (3 - i)) for i in range(4)]; thumb((.016, .030, .014), (.004, .026, .012))
    if p == 'open': [finger(i, .05, .16) for i in range(4)]; thumb((.032, .024, .004), (.020, .024, .002))
    if p == 'flat': [finger(i, .08) for i in range(4)]; thumb((.018, .032, .006), (.004, .028, .002))
    if p == 'hold': [finger(i, (.55, .55, .5)) for i in range(4)]; thumb((.018, .026, .022), (.000, .022, .018))
    if p == 'fist': [finger(i, (1.45, 1.5, 1.2), 0, .9) for i in range(4)]; thumb((.004, .024, .024), (-.022, .012, .006))
    if p == 'point': [finger(i, (1.45, 1.5, 1.2), 0, .9) for i in range(3)]; finger(3, .03); thumb((.004, .024, .024), (-.018, .016, .006))
    if p == 'two': [finger(i, (1.45, 1.5, 1.2), 0, .9) for i in range(2)]; finger(2, .03, -.06); finger(3, .03, .10); thumb((.004, .024, .024), (-.018, .016, .006))
    if p == 'three': finger(0, (1.45, 1.5, 1.2), 0, .9); [finger(i, .03, .14) for i in (1, 2, 3)]; thumb((.002, .024, .024), (-.022, .010, .006))
    if p == 'pen': [finger(i, (1.0, 1.0, .9), 0, .95) for i in range(2)]; [finger(i, (.75, .7, .3)) for i in (2, 3)]; thumb((.008, .030, .024), (-.006, .024, .012))
    return d


def hands(c):
    return {p: solid(hand_field(p), (-.08, -.04, -.05), (.10, .19, .10), .0045, c, 1., name=f'hand-{p}') for p in ('relax', 'open', 'flat', 'hold', 'fist', 'point', 'two', 'three', 'pen')}


CLAW = lambda c: solid(ell((0, .10, 0), (.085, .125, .045)).cut(cap((.02, .13, 0), (.035, .30, 0), .016, .035), .01).add(ell((0, 0, 0), (.035, .05, .035)), .03), (-.11, -.06, -.06), (.11, .25, .06), .006, c, 1., name='claw')


# ---------- helpers that follow the skin of a loft ----------
def strip(rows, path, w, out=.008, c='#ffffff', id=1., k=MATTE, power=2., n=24, side=0.):
    """A ribbon laid on a body along (t, angle) points; w is its width in metres, side shifts it."""
    p = np.array(path, 'f8'); u = np.linspace(0, len(p) - 1, n); T = np.interp(u, np.arange(len(p)), p[:, 0]); A = np.interp(u, np.arange(len(p)), p[:, 1]); H = 1.
    c0 = [on_body(rows, t, a, out, power) for t, a in zip(T, A)]; Q = np.array([q for q, _ in c0]); N = np.array([m for _, m in c0]); S = Q * [1, H, 1]
    d = np.gradient(S * [1, .9, 1], axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9; s = np.cross(d, N); s /= np.linalg.norm(s, axis=1, keepdims=True) + 1e-9
    w = np.broadcast_to(w, (n,)) if np.ndim(w) == 0 else np.interp(u, np.linspace(0, len(p) - 1, len(w)), w); s = s / [1, .9, 1]
    e = [Q + s * ((side - .5) * w)[:, None] - N * out, Q + s * ((side - .5) * w)[:, None], Q + s * ((side + .5) * w)[:, None], Q + s * ((side + .5) * w)[:, None] - N * out]
    P = np.concatenate(e); NN = np.concatenate([-s, N, N, s]); i = np.arange(4 * n).reshape(4, n); F = []
    for a in range(3): q = np.stack([i[a, :-1], i[a + 1, :-1], i[a + 1, 1:], i[a, 1:]], -1); F += [q[:, [0, 1, 2]], q[:, [0, 2, 3]]]
    return mesh(P, NN, np.concatenate(F), c, id, k)


def stud(rows, t, a, r, c, id=1., out=.004, k=GLOSS, H=.9, power=2.):
    """A button on the skin of a loft whose real height is H."""
    p, n = on_body(rows, t, a, out, power); m = move(ball(1, c, id, k, 14), frame((0, 0, 0), n) @ sc(r, r * .45, r)); m['P'] = (m['P'] / [1, H, 1] + p).astype('f4'); return m


def shoe(c, name='shoe', toe=1.):
    d = ell((0, .035, .035 * toe), (.05, .045, .115 * toe)).add(ell((0, .06, -.035), (.047, .06, .055)), .03).keep(slab((0, .1, .0), (.2, .1, .3), .001), .008)
    m = solid(d, (-.08, -.02, -.13), (.08, .14, .22), .007, c, 1., GLOSS, name=name); m['C'][m['P'][:, 1] < .016] = rgb('#2a2433'); return m


# ---------- faces ----------
FACES = dict(   # brow height, inner, outer, asymmetry | lid, lower lid | mouth half width, open, smile, round
    calm=(.046, .000, -.004, 0, .10, .0, .034, 0, .004, 0), happy=(.058, .004, .000, 0, .04, .42, .056, .012, .026, 0), beam=(.060, .006, .002, 0, .06, .55, .056, .034, .020, 0),
    puzzled=(.052, .002, -.004, .009, .12, .0, .026, 0, -.004, .1), shock=(.070, .010, .004, 0, -.10, .0, .020, .030, 0, .5), afraid=(.060, .018, -.010, 0, -.05, .0, .030, .004, -.010, 0),
    sad=(.048, .016, -.012, 0, .30, .12, .028, 0, -.008, 0), dry=(.040, -.002, -.002, 0, .46, .05, .030, 0, -.002, 0), dryup=(.050, .002, .002, .010, .40, .05, .030, 0, -.001, 0),
    soft=(.050, .010, -.006, 0, .24, .28, .036, 0, .009, 0), tender=(.052, .014, -.008, 0, .30, .30, .032, 0, .007, 0), stern=(.036, -.010, .004, 0, .20, .05, .030, 0, -.006, 0), chew=(.046, .002, -.002, 0, .30, .2, .030, .004, .006, .2),
    awe=(.066, .012, .000, 0, -.04, .0, .024, .014, .004, .3), sheep=(.054, .014, -.004, .004, .16, .25, .040, 0, .010, 0))


def mix(a, b, u):
    a = np.array(FACES[a] if isinstance(a, str) else a, 'f8'); b = np.array(FACES[b] if isinstance(b, str) else b, 'f8'); return a * (1 - u) + b * u


class Pose(NS):
    """All numbers are metres and radians, in the person's own space: x to their left as we face them, z forward."""
    def __init__(s, **k):
        super().__init__(x=0., z=0., y=0., yaw=0., hip=0., lean=0., side=0., sway=0., twist=0., squash=1., head=(0., 0., 0.), neck=(0., 0.), face='calm', look=(0., 0.), blink=0., mouth=None, skew=0.,
                         hr=None, hl=None, er=(-.6, -.6, -.5), el=(.6, -.6, -.5), pr='relax', pl='relax', dr=None, dl=None, nr=None, nl=None, fr=(-.10, 0., 0.), fl=(.10, 0., 0.), ar=0., al=0., sit=False, hem=(0., 0.), wear=(), cheek=0., hide=())
        s.__dict__.update(k)
    def set(s, **k): s.__dict__.update(k); return s


def ik(a, b, l1, l2, pole):
    v = b - a; d = np.linalg.norm(v); m = (l1 + l2) * .999
    if d > m: b = a + v / d * m; d = m
    d = max(d, abs(l1 - l2) + .02); u = norm(b - a); c = (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d); h = l1 * np.sqrt(max(1 - c * c, 0)); p = np.asarray(pole, 'f8'); p = p - u * (p @ u); p = norm(p) if np.linalg.norm(p) > 1e-4 else np.array([0, 0, -1.])
    return a + u * (c * l1) + p * h, b


def bend4(a, e, b, k=.78, ra=1., rb=1.): return [(*a, ra), (*(a + (e - a) * k), ra), (*(b + (e - b) * k), rb), (*b, rb)]


class Person:
    def __init__(s, **k):
        d = dict(skin=SKIN['otis'], hair='#2b2024', eye=(.064, .014, .038, .048), pupil=.0145, lid=None, white='#fff8ec', brow=.0085, mouthy=-.098, R=.19, age=0., lash=0., teeth=.012, gap=0, scale=1.,
                 hip=.80, hem=.42, neck=1.30, head=.215, sh=.170, shy=.100, up=.27, fo=.26, leg=.374, handscale=1.08, foot=.075, girth=1.)
        d.update(k); s.__dict__.update(d); s.parts = {}; s.shoe = s.__dict__.get('shoe') or shoe('#3a2c3a'); s.hands = s.__dict__.get('hands') or hands(s.skin)

    def F(s, p):
        f = mix(p.face, p.face, 0) if isinstance(p.face, str) else np.asarray(p.face, 'f8'); skin = rgb(s.skin); fold = skin * .62; lid = col(s.lid) if s.lid else skin * .86; b = col(s.hair if 'browc' not in s.__dict__ else s.browc)
        mw, mo, ms, mr = f[6], f[7], f[8], f[9]
        if p.mouth is not None: o, wd, r = p.mouth; mw = mw * (1 + .25 * wd); mo = max(mo, o * .046); mr = max(mr, r); ms = ms * (1 - .3 * r)
        e = s.eye
        return np.array([[e[0], e[1], e[2], e[3]], [p.look[0], p.look[1], s.pupil, p.blink], [f[0], f[1], f[2], s.brow], [f[3], *b], [s.mouthy, mw, mo, ms], [mr, min(s.teeth, mo * .5) if mo > .01 else 0, mo * .42, p.skew],
                         [*fold, s.age], [*lid, np.clip(f[4], -.1, 1)], [s.R, p.cheek, f[5], s.gap], [*rgb(s.white), s.lash]], 'f4')

    def joints(s, p):
        """Where everything is, in the person's space."""
        hip = np.array([p.sway, s.hip + p.hip, 0.]); L = (s.neck - s.hip) * p.squash; d = euler(0, p.lean, 0)[:3, :3] @ (euler(0, 0, -p.side)[:3, :3] @ UP); neck = hip + d * L; right = euler(p.twist, 0, 0)[:3, :3] @ np.array([-1., 0, 0]); right = norm(right - d * (right @ d) * .8)
        sh = neck - d * s.shy; return hip, neck, d, right, sh + right * s.sh, sh - right * s.sh

    def draw(s, S, p, M=None):
        """Puts the person on set. Returns the matrices of the head and the hands, so that things can be held and worn."""
        M = (tr(p.x, p.y, p.z) @ rot('y', p.yaw) if M is None else M) @ sc(s.scale); hip, neck, d, right, sr, sl = s.joints(p); g = S.group(); P = s.parts; out = {'M': M}; pt = lambda m, X=None, **k: S.put(m, M if X is None else M @ X, group=g, **k)
        gir = s.girth
        # legs and shoes
        for n, side, f, a in (('r', -1, p.fr, p.ar), ('l', 1, p.fl, p.al)):
            if 'leg' not in P or 'legs' in p.hide: continue
            ank = np.array([f[0], f[1] + s.foot, f[2]]); h = hip + np.array([side * .085 * gir, -.02, 0]); kn, b = ik(h, ank, s.leg, s.leg, (side * .12, 0, 1.)); u = np.clip((h[1] - (s.hem + p.hip + .05)) / max(h[1] - kn[1], 1e-3), 0, .6) if not p.sit else 0.; h0 = h + (kn - h) * u
            if s.__dict__.get('skirted') and not p.sit: w = np.clip((h[1] - (s.hem + p.hip + .10)) / max(h[1] - b[1], 1e-3), 0, .7); h0 = h + (b - h) * w; h0[2] *= .8; kn = (h0 + b) / 2 + [0, 0, .025]          # under a skirt only the shins show
            pt(P['leg'], bend=bend4(h0, kn, b, .72), kind=-1)
            X = tr(*(b - [0, s.foot, 0])) @ tr(0, s.foot, 0) @ rot('y', side * .22 + (f[3] if len(f) > 3 else 0)) @ rot('x', a) @ tr(0, -s.foot, 0); pt(P.get('shoe', s.shoe), X @ (sc(-1, 1, 1) if side > 0 else np.eye(4)), kind=-1); out['f' + n] = M @ X
        # body
        dn = norm(np.array([p.hem[0], -1., p.hem[1]])); hem = hip + dn * (s.hip - s.hem); B = [(*hem, 1), (*(hip + (hem - hip) * .28), 1), (*(neck - d * (s.neck - s.hip) * .42), 1), (*neck, 1)]; out['body'] = B; ref = -right
        w = 1 + (1 - p.squash) * .5; B = [(*b[:3], b[3] * w) for b in B]
        for n in ('coat', *[w for w in p.wear if w in P and w.startswith('over')]): pt(P[n], bend=B, ref=ref)
        # head
        c = neck + d * -.002 + np.array([0, s.head * .93, .018 + p.neck[1]]); c[0] += p.neck[0]; hy, hx, hz = p.head; H = tr(*c) @ rot('y', hy + p.twist * .4) @ tr(0, -s.head * .75, 0) @ euler(0, hx, hz) @ tr(0, s.head * .75, 0)
        if 'neck' in P: q = (H @ [0, -s.head * .55, -.015, 1])[:3]; a = neck - d * .05; pt(P['neck'], bend=[(*a, 1), (*(a + (q - a) * .33), 1), (*(a + (q - a) * .66), 1), (*q, 1)])
        pt(P['head'], H, face=s.F(p)); out['head'] = M @ H
        for n in ('hair', 'tash', 'specs', *[w for w in p.wear if w in P and not w.startswith('over')]):
            if n in P and n not in p.hide:
                mo = p.mouth[0] if p.mouth is not None else 0; pt(P[n], H @ (tr(0, .004 * mo, 0) @ sc(1 + .06 * mo, 1, 1) if n == 'tash' else np.eye(4)))
        # arms and hands
        for n, side, sh_, t, el, hp, dr, nr in (('r', -1, sr, p.hr, p.er, p.pr, p.dr, p.nr), ('l', 1, sl, p.hl, p.el, p.pl, p.dl, p.nl)):
            if 'arm' + n in p.hide: continue
            if t is None: t = sh_ + np.array([side * .06, -(s.up + s.fo) * .97, .05])
            e, b = ik(sh_, np.asarray(t, 'f8'), s.up, s.fo, el); C = bend4(sh_, e, b, .80)
            sl_ = P['armw'] if 'armw' in P and 'over' in p.wear else P['arm']; pt(sl_, bend=C, ref=(0, 0, 1))
            y = norm(np.asarray(dr, 'f8')) if dr is not None else norm(b - e); nz = np.asarray(nr, 'f8') if nr is not None else (-side * np.array([1., 0, 0]) * .8 + np.array([0, 0, -.35])); x = np.cross(y, norm(nz)) * -1
            X = frame(b - y * .012, y, np.cross(y, nz)); X = X @ sc(s.handscale * (1 if side < 0 else -1), s.handscale, s.handscale); hd = P.get('claw') or s.hands[hp]; pt(hd, X); out['h' + n] = M @ X; out['w' + n] = b
        return out


# ---------- Otis ----------
def curl(c, id=3., s=1.):
    a = np.linspace(0, 4.4, 26); r = np.linspace(.046, .014, 26) * s; p = np.stack([np.sin(a) * r, .17 * s ** .5 + .048 * s - np.cos(a) * r + a * .001, .055 + a * .004], 1); return tube(p, np.linspace(.0125, .007, 26) * s, 10, c, id)


def head_field(rx, ry, rz, jaw=.75, nose=(.036, .040, .046), nosey=-.022, ear=.036, chin=0., nosez=None):
    d = ell((0, .015, 0), (rx, ry, rz)).add(ell((0, -ry * .42, rz * .10), (rx * jaw, ry * .56, rz * .82)), .07); zf = rz * .98 if nosez is None else nosez
    if nose: d = d.add(ell((0, nosey, zf), nose), .016)
    if ear: d = d.add(ell((rx * .99, -.012, -.01), (.016, ear, ear * .72), (.35, 0, 0)), .012).add(ell((-rx * .99, -.012, -.01), (.016, ear, ear * .72), (-.35, 0, 0)), .012)
    if chin: d = d.add(ell((0, -ry * .86, rz * .45), (.045, .03, .04)), .03)
    return d


def lumps(d, n, amp, seed=1, size=.03):
    """Curly: small balls over the skin of a field."""
    rng = np.random.default_rng(seed); v = rng.normal(size=(4000, 3)); v /= np.linalg.norm(v, axis=1, keepdims=True); pick = [v[0]]
    for q in v[1:]:
        if min(np.linalg.norm(q - o) for o in pick) > 2.2 / np.sqrt(n): pick.append(q)
        if len(pick) >= n: break
    return pick


OT = dict(coat='#f0ae35', shirt='#fff3df', tie='#d9394f', trous='#35506e', shoe='#6b3b2e', cuff='#d9902a', plum='#5b3a6e', brass='#f2c14e', trim='#e9dcc3')
COAT = [(0, .305, .235, .0), (.12, .286, .222, .004), (.34, .258, .208, .016), (.52, .247, .204, .022), (.70, .232, .180, .012), (.84, .205, .148, .0), (.92, .160, .118, .0), (.97, .098, .088, .0), (1, .070, .07, .0)]


def seam(rows, path, w=.0048, power=2.): return strip(rows, path, w, .0022, INKC, 1., power=power)


INKC = '#120f1c'


def coat_mesh(c, rows=COAT, shirt=None, buttons=None, H=.88, vee=(.80, .60), line=(.0, .80), k=MATTE):
    """A coat with a V of shirt, lapels along the V, a front seam and buttons."""
    m = loft(rows, 144, 110, c, 1., k); out = [m]
    if shirt:
        t, a = m['P'][:, 1], np.arctan2(m['P'][:, 0], m['P'][:, 2]); v = (t > vee[0]) & (np.abs(a) < (t - vee[0]) / (.97 - vee[0]) * vee[1]); m['C'][v] = rgb(shirt); m['I'][v] = 1.6
        for s in (-1, 1): out.append(strip(rows, [(vee[0] - .030, .0), ((vee[0] + .97) / 2, s * vee[1] * .52), (.968, s * vee[1] * 1.08)], [.034, .080, .054], .010, c, 1.9, side=.24 * s))
    if line: out.append(seam(rows, [(line[0], 0.), (line[1], 0.)]))
    for t, a, q in buttons or []: out.append(stud(rows, t, a, .0135, q, 2.4, H=H))
    return merge(out)


def sleeve(c, r0=.070, r1=.050, cuff=None, n=1.):
    rows = [(-.02, .012, .012), (.02, r0 * .62, r0 * .62), (.07, r0 * .90, r0 * .90), (.14, r0, r0), (.5, (r0 + r1) / 2 + .003, (r0 + r1) / 2 + .003), (1, r1, r1)]; m = [loft(rows, 28, 32, c, n)]
    if cuff: m.append(loft([(.86, r1 * 1.16, r1 * 1.16), (1.015, r1 * 1.2, r1 * 1.2)], 28, 4, cuff, n + .4))
    return merge(m)


def bowtie(c, y, z, dots=None):
    f = lambda s: plate([(0, .014), (s * .062, .036), (s * .066, 0), (s * .062, -.036), (0, -.014)], .022, c, 5.)
    m = [f(1), f(-1), move(ball(.0175, c, 5.4), tr(0, 0, .010))]; return move(merge(m), tr(0, y, z))


def otis(paper=False):
    p = Person(skin=SKIN['otis'], hair='#2b2024', shoe=shoe(OT['shoe'])); f = head_field(.168, .190, .170); P = p.parts
    P['head'] = solid(f, (-.24, -.24, -.22), (.24, .24, .26), .006, p.skin, 1., FACE, name='otis-head')
    base = ell((0, .045, -.012), (.180, .182, .180)); cutter = ell((0, -.045, .11), (.165, .165, .155)); h = base.cut(cutter, .012)
    for v in lumps(base, 80, 0): 
        q = np.array([0, .045, -.012]) + v * [.176, .178, .176]
        if q[1] > .0 - .35 * min(q[2], 0) * 0 and not (q[2] > .03 and q[1] < .118) and q[1] > -.03: h = h.add(ell(q, .036), .010)
    P['hair'] = merge(solid(h, (-.24, -.16, -.25), (.24, .27, .22), .006, p.hair, 2., name='otis-hair'), curl(p.hair, 2.4))
    t = cap((0, -.066, .176), (.052, -.080, .160), .0150, .0105).add(cap((0, -.066, .176), (-.052, -.080, .160), .0150, .0105), .006).add(cap((.052, -.080, .160), (.074, -.072, .140), .0100, .0045), .006).add(cap((-.052, -.080, .160), (-.074, -.072, .140), .0100, .0045), .006)
    P['tash'] = solid(t, (-.10, -.12, .10), (.10, -.03, .21), .004, p.hair, 3., name='otis-tash'); P['neck'] = loft([(0, .055, .055), (1, .058, .058)], 24, 6, p.skin, 1.)
    P['coat'] = merge(coat_mesh(OT['coat'], shirt=OT['shirt'], buttons=[(t, .16, OT['shoe']) for t in (.72, .56, .40, .24)]), strip(COAT, [(.30, 1.15), (.30, .55)], .055, .008, OT['coat'], 1.8), strip(COAT, [(.30, -1.15), (.30, -.55)], .055, .008, OT['coat'], 1.8))
    P['arm'] = sleeve(OT['coat'], cuff=OT['cuff']); P['leg'] = loft([(0, .092, .092), (.5, .068, .068), (1, .062, .062)], 24, 20, OT['trous'], 6.)
    q, n = on_body(COAT, .955, 0, .02); P['over_tie'] = None; del P['over_tie']; tie = bowtie(OT['tie'], 0, 0); tie['P'] = (tie['P'] / [1, .88, 1] + [0, .935, .118]).astype('f4'); P['coat'] = merge(P['coat'], tie)
    # the uniform jacket, over the coat
    J = [(.30, .282, .230, .014), (.40, .270, .224, .018), (.52, .262, .218, .022), (.70, .247, .194, .012), (.84, .220, .162, .0), (.92, .174, .132, .0), (.96, .125, .112, .0)]
    j = loft(J, 144, 80, OT['plum'], 1., top=False); a = np.arctan2(j['P'][:, 0], j['P'][:, 2]); keep = ~((j['P'][:, 1] > .80) & (np.abs(a) < (j['P'][:, 1] - .80) / .2 * .8)); j['F'] = j['F'][keep[j['F']].all(1)]
    P['over'] = merge(j, seam(J, [(.30, 0.), (.79, 0.)]), [strip(J, [(.785, 0.), (.87, s * .34), (.955, s * .80)], [.026, .084, .058], .012, OT['trim'], 7.9, side=.24 * s) for s in (-1, 1)], [stud(J, t, s * .30, .0145, OT['brass'], 7.4, H=.88) for t in (.70, .56, .42) for s in (-1, 1)], stud(J, .78, -.55, .026, OT['brass'], 7.5, H=.88))
    P['armw'] = merge(loft([(-.03, .014, .014), (.02, .052, .052), (.07, .072, .072), (.14, .078, .078), (.5, .068, .068), (.78, .062, .062)], 28, 28, OT['plum'], 1.), loft([(.70, .064, .064), (.795, .066, .066)], 28, 4, OT['trim'], 7.3), sleeve(OT['coat'], cuff=OT['cuff']))
    P['paper'] = paper_hat(); return p


def paper_hat(c=('#39b6b0', '#ffd84f', '#f0587a')):
    n = 30; a = np.linspace(0, 2 * np.pi, n + 1); y = np.where(np.arange(n + 1) % 2 == 0, .062, .118); r = .182
    b = np.stack([np.sin(a) * r, np.full(n + 1, .0), np.cos(a) * r * 1.02], 1); t = np.stack([np.sin(a) * r * 1.06, y, np.cos(a) * r * 1.08], 1); P = np.concatenate([b, t]); N = np.concatenate([np.stack([np.sin(a), 0 * a, np.cos(a)], 1)] * 2); i = np.arange(n); F = np.r_[np.stack([i, i + 1, i + n + 2], 1), np.stack([i, i + n + 2, i + n + 1], 1)]
    m = mesh(P, N, F, c[0], 9.); return move(m, tr(0, .150, -.012) @ rot('z', .13) @ rot('x', -.12))


# ---------- shared wardrobe ----------
def hairdo(kind, c, r=(.17, .19, .17), name=None):
    rx, ry, rz = r; base = ell((0, .035, -.012), (rx * 1.07, ry * 1.0, rz * 1.07)); d = None
    if kind == 'short': d = base.cut(ell((0, -.07, .10), (rx * 1.05, ry * .98, rz * .95)), .012).cut(slab((0, -.30, 0), (.4, .22, .4), .01), .02)
    if kind == 'bob': d = base.add(ell((.115, -.05, -.02), (.075, .14, .10)), .05).add(ell((-.115, -.05, -.02), (.075, .14, .10)), .05).add(ell((0, -.05, -.09), (.13, .15, .10)), .05).cut(ell((0, -.055, .13), (rx * .82, ry * .84, rz * .95)), .012)
    if kind == 'long': d = base.add(cap((.12, .0, -.05), (.13, -.27, -.03), .068, .045), .05).add(cap((-.12, .0, -.05), (-.13, -.27, -.03), .068, .045), .05).add(ell((0, -.13, -.11), (.13, .22, .08)), .05).cut(ell((0, -.055, .13), (rx * .84, ry * .86, rz * .95)), .012)
    if kind == 'bun':
        d = base.cut(ell((0, -.065, .12), (rx * .98, ry * .92, rz * .93)), .012).cut(slab((0, -.30, .02), (.4, .20, .4), .01), .02)
        d = d.add(ell((0, .185, -.035), (.105, .085, .105)), .02).add(ell((0, .255, -.035), (.062, .045, .062)), .015)
    if kind == 'puffs':
        d = base.cut(ell((0, -.055, .11), (rx * 1.0, ry * .92, rz * .95)), .012).cut(slab((0, -.30, 0), (.4, .23, .4), .01), .02)
        for s in (-1, 1):
            for v in lumps(None, 26, 0, 3): d = d.add(ell(np.array([s * .185, .120, -.03]) + v * .058, .030), .010)
    if kind == 'fringe': d = base.cut(ell((0, -.095, .11), (rx * 1.02, ry * .98, rz * .95)), .012).cut(slab((0, -.30, 0), (.4, .22, .4), .01), .02).add(ell((.05, .155, .11), (.09, .035, .05), (0, 0, -.3)), .02)
    if kind == 'ring': d = base.cut(ell((0, .13, .03), (rx * 1.3, ry * .78, rz * 1.3)), .012).cut(ell((0, -.05, .13), (rx * 1.2, ry * .98, rz * .95)), .012).cut(slab((0, -.30, 0), (.4, .23, .4), .01), .02)
    return solid(d, (-.32, -.42, -.30), (.32, .40, .28), .007, c, 2., name=f'hair-{kind}-{int(rx * 1e3)}-{int(ry * 1e3)}')


def specs(r=.046, x=.064, y=.006, z=.178, half=True, c='#3a2f45'):
    a = np.linspace(-np.pi if half else 0, 0 if half else 2 * np.pi, 26); out = []
    for s in (-1, 1):
        p = np.stack([s * x + np.cos(a) * r, y + np.sin(a) * r * (.72 if half else 1), np.full(26, z) - np.abs(np.cos(a) * r + s * x) * .22 * 1.], 1); out.append(tube(np.r_[p, p[:1]] if half else p, .0032, 6, c, 4., GLOSS))
        out.append(tube([(s * (x + r), y, z - .025), (s * .165, y + .012, .06), (s * .172, y + .005, -.01)], .003, 6, c, 4., GLOSS, caps=False))
    out.append(tube([(-x + r, y, z), (0, y + .008, z + .008), (x - r, y, z)], .0032, 6, c, 4., GLOSS)); return merge(out)


def jacket(rows=None, H=.88, badge=True):
    """The uniform of the company, over whatever they were wearing."""
    J = rows or [(.30, .282, .230, .014), (.40, .270, .224, .018), (.52, .262, .218, .022), (.70, .247, .194, .012), (.84, .220, .162, .0), (.92, .174, .132, .0), (.96, .125, .112, .0)]
    j = loft(J, 144, 80, OT['plum'], 1., top=False); a = np.arctan2(j['P'][:, 0], j['P'][:, 2]); t1 = J[-1][0]; v0 = t1 - .16; keep = ~((j['P'][:, 1] > v0) & (np.abs(a) < (j['P'][:, 1] - v0) / .2 * .8)); j['F'] = j['F'][keep[j['F']].all(1)]
    t0 = J[0][0]; out = [j, seam(J, [(t0, 0.), (v0 - .01, 0.)])] + [strip(J, [(v0 - .015, 0.), (v0 + .07, s * .34), (t1 - .005, s * .80)], [.026, .084, .058], .012, OT['trim'], 7.9, side=.24 * s) for s in (-1, 1)]
    out += [stud(J, t, s * .30, .0145, OT['brass'], 7.4, H=H) for t in np.linspace(v0 - .08, t0 + .12, 3) for s in (-1, 1)]
    if badge: out.append(stud(J, v0, -.55, .026, OT['brass'], 7.5, H=H))
    return merge(out)


def jsleeve(k=1., short=.80): return loft([(-.03, .014 * k, .014 * k), (.02, .052 * k, .052 * k), (.07, .072 * k, .072 * k), (.14, .078 * k, .078 * k), (.5, .068 * k, .068 * k), (short, .062 * k, .062 * k)], 28, 28, OT['plum'], 1.)
def jcuff(k=1., short=.80): return loft([(short - .08, .064 * k, .064 * k), (short + .015, .066 * k, .066 * k)], 28, 4, OT['trim'], 7.3)


def pillbox(): return move(merge(lathe([(0, 0), (.088, 0), (.094, .012), (.086, .062), (.078, .070), (0, .074)], 40, OT['plum'], 8.), lathe([(.0935, .006), (.0955, .010), (.0935, .022), (.092, .018)], 40, OT['brass'], 8.4), move(ball(.014, OT['brass'], 8.6, GLOSS, 14), tr(0, .040, .090))), tr(.045, .165, .055) @ rot('x', .22) @ rot('z', -.26))


BODY = dict(
    slim=[(0, .245, .205, .0), (.15, .228, .19, .0), (.40, .190, .158, .0), (.60, .180, .150, .0), (.78, .192, .150, .0), (.88, .175, .130, .0), (.94, .130, .105, .0), (.975, .085, .08, .0), (1, .066, .066, .0)],
    stout=[(0, .30, .25, .02), (.2, .305, .262, .03), (.42, .295, .258, .035), (.62, .262, .215, .02), (.78, .235, .175, .005), (.88, .200, .145, .0), (.94, .145, .112, .0), (.975, .092, .085, .0), (1, .070, .07, .0)],
    gown=[(-.38, .52, .50, -.02), (-.30, .50, .48, -.02), (0, .37, .34, -.01), (.22, .245, .215, .0), (.42, .178, .150, .0), (.60, .180, .150, .0), (.76, .196, .155, .01), (.87, .172, .128, .0), (.94, .118, .10, .0), (.975, .080, .078, .0), (1, .064, .064, .0)],
    dress=[(-.02, .30, .27, .0), (.12, .265, .235, .0), (.38, .188, .158, .0), (.56, .178, .150, .0), (.76, .196, .155, .012), (.87, .172, .128, .0), (.94, .118, .10, .0), (.975, .080, .078, .0), (1, .064, .064, .0)])


def human(name, skin, hair, do, body='slim', coat='#888888', shirt=None, legs='#334', shoes='#3a2c3a', arm=None, head=(.165, .185, .165), nose=(.030, .034, .040), jaw=.75, line=(0., .8), bare=False, over=True, k=MATTE, girth=1., cuff=None, buttons=(), **kw):
    p = Person(skin=skin, hair=hair, shoe=shoe(shoes) if shoes else None, girth=girth, **kw); P = p.parts; rows = BODY[body] if isinstance(body, str) else body
    P['head'] = solid(head_field(*head, jaw=jaw, nose=nose), (-.24, -.26, -.22), (.24, .24, .28), .007, skin, 1., FACE, name=f'{name}-head')
    if do: P['hair'] = hairdo(do, hair, head)
    P['neck'] = loft([(0, .054, .054), (1, .056, .056)], 24, 6, skin, 1.); H = (p.neck - p.hem)
    P['coat'] = coat_mesh(coat, rows, shirt, [(t, .14, q) for t, q in buttons], H, line=line, k=k); P['arm'] = sleeve(arm or coat, cuff=cuff) if not bare else sleeve(skin, .048, .040); P['leg'] = loft([(0, .085 * girth, .085 * girth), (.5, .062, .062), (1, .052, .052)], 24, 20, legs, 6.)
    if over: q = np.array([(*r, 0)[:4] for r in rows]); f = [PchipInterpolator(q[:, 0], q[:, i]) for i in (1, 2, 3)]; P['over'] = jacket([(t, max(f[0](t) + .018, .10), f[1](t) + .018, f[2](t)) for t in np.linspace(.40, .95, 12)], H); P['armw'] = merge(jsleeve(.94), jcuff(.94), P['arm'])
    return p


# ---------- Maud ----------
def flipflop(skin):
    f = ell((0, .040, .015), (.040, .026, .100)).add(ell((0, .062, -.045), (.036, .055, .042)), .03)
    for i, (x, l) in enumerate(((.026, .135), (.008, .132), (-.008, .124), (-.022, .114), (-.034, .100))): f = f.add(cap((x * .9, .036, .07), (x, .032, l), .0135 if i == 0 else .0095), .006)
    f = f.keep(slab((0, .13, 0), (.2, .108, .3), .001), .004); foot = solid(f, (-.07, .0, -.11), (.07, .16, .18), .005, skin, 1., name='foot')
    a = np.linspace(0, 2 * np.pi, 40, endpoint=False); q = [(np.sin(t) * (.054 + .008 * np.cos(t)), np.cos(t) * .138 + .018) for t in a]; sole = move(plate(q, .020, '#ff8a3c', 6.), tr(0, .012, 0) @ rot('x', np.pi / 2) @ sc(1, 1, 1)); sole = move(plate([(x, -z) for x, z in q], .020, '#ff8a3c', 6.), tr(0, .012, 0) @ rot('x', -np.pi / 2))
    st = [tube([(s * .046, .026, -.015), (s * .040, .058, .035), (.016, .056, .085), (.016, .030, .100)], .0065, 8, '#ff5f7e', 6.4) for s in (-1, 1)]; fl = [move(ball(.011, '#fff2c8', 6.6, n=12), tr(.016 + np.cos(b) * .014, .066, .078 + np.sin(b) * .014)) for b in np.arange(5) * 1.2566] + [move(ball(.008, '#ffc93c', 6.8, n=10), tr(.016, .072, .078))]
    return merge(foot, sole, st, fl)


def hibiscus():
    """The print on the beach skirt."""
    import skia
    n = 512; s = skia.Surface(n, n); c = s.getCanvas(); c.clear(skia.Color(236, 92, 64)); rng = np.random.default_rng(4)
    for x, y, r, col_ in ((110, 120, 78, (255, 238, 214)), (372, 210, 86, (255, 196, 84)), (180, 390, 82, (255, 238, 214)), (420, 460, 60, (255, 238, 214)), (300, 60, 44, (255, 196, 84))):
        for dx in (-n, 0, n):
            for dy in (-n, 0, n):
                for i in range(5):
                    c.save(); c.translate(x + dx, y + dy); c.rotate(i * 72 + r); c.drawOval(skia.Rect(-r * .30, -r, r * .30, -r * .12), skia.Paint(Color=skia.Color(*col_), AntiAlias=True)); c.restore()
                c.drawCircle(x + dx, y + dy, r * .17, skia.Paint(Color=skia.Color(200, 40, 60), AntiAlias=True))
                for i in range(2): c.save(); c.translate(x + dx + r, y + dy + r * .7); c.rotate(35 + i * 70); c.drawOval(skia.Rect(-9, 0, 9, r * .62), skia.Paint(Color=skia.Color(28, 128, 118), AntiAlias=True)); c.restore()
    return s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)


def maud(E):
    p = human('maud', SKIN['maud'], '#c9c5cf', 'bun', [(0, .255, .215, .0), (.2, .250, .212, .0), (.42, .235, .195, .008), (.60, .222, .182, .018), (.76, .220, .176, .022), (.87, .190, .140, .0), (.94, .135, .108, .0), (.975, .088, .082, .0), (1, .064, .064, .0)], '#f4e7d2', None, SKIN['maud'], head=(.160, .188, .160), nose=(.026, .036, .048), jaw=.70, line=None, over=False,
              age=1., lash=1., browc='#a49fae', mouthy=-.104, scale=.90, brow=.0065, eye=(.062, .008, .035, .043), pupil=.0135, teeth=.010, lid='#d79aa0', girth=.9)
    P = p.parts; p.skirted = True; p.shoe = P['shoe'] = flipflop(SKIN['maud']); P['specs'] = specs(y=-.012, z=.190, r=.048); P['pencil'] = move(merge(cyl(.0075, .20, '#f2b632', 8., n=8), move(cyl(.0075, .022, '#e8d3a8', 8.3, n=8, r2=.0015), tr(0, .20, 0)), move(cyl(.0085, .02, '#e86a7a', 8.5, n=8), tr(0, -.018, 0))), tr(-.10, .175, -.06) @ rot('z', -1.05) @ rot('x', .2))
    P['hat'] = move(pillbox(), tr(-.02, -.012, .035)); rows = [(.36, .268, .226, .004), (.46, .252, .212, .010), (.60, .242, .202, .020), (.76, .238, .192, .024), (.87, .206, .154, .0), (.93, .160, .125, .0), (.96, .120, .108, .0)]
    P['coat'] = merge(coat_mesh('#f4e7d2', BODY['slim'], None, line=None), jacket(rows, .88)); P['arm'] = merge(jsleeve(.92, .93), jcuff(.92, .93), sleeve(SKIN['maud'], .045, .040))
    sk = loft([(-.06, .285, .245, .0), (.05, .275, .235, .0), (.22, .262, .222, .0), (.38, .240, .200, .006)], 64, 20, '#ffffff', 1.4); a = np.arctan2(sk['P'][:, 0], sk['P'][:, 2]); i = np.arange(len(a)).reshape(-1, 65); a = np.linspace(0, 1, 65)[np.newaxis].repeat(i.shape[0], 0).ravel(); sk['R'] = np.stack([a * 4, sk['P'][:, 1] * 2.4, 0 * a], 1).astype('f4'); P['skirt'] = sk; p.print = E.picture(hibiscus(), True) if E else None
    d0 = p.draw
    def draw(S, q, M=None):
        out = d0(S, q, M); 
        if 'skirt' not in q.hide: S.put(P['skirt'], out['M'], bend=out['body'], ref=-p.joints(q)[3], tex=p.print, group=S.n)
        return out
    p.draw = draw; return p


# ---------- Mina ----------
def mina():
    rows = [(-.05, .215, .195, .0), (.08, .195, .175, .0), (.34, .138, .120, .0), (.55, .126, .110, .0), (.76, .134, .110, .0), (.88, .118, .092, .0), (.95, .080, .070, .0), (1, .050, .050, .0)]
    p = Person(skin=SKIN['mina'], hair='#2b2024', shoe=shoe('#e8437f'), eye=(.060, .000, .040, .050), pupil=.0185, mouthy=-.092, brow=.0065, hip=.44, hem=.30, neck=.76, head=.200, sh=.108, shy=.072, up=.165, fo=.155, leg=.190, handscale=.78, foot=.062, girth=.62, gap=1, teeth=.013)
    P = p.parts; r = (.160, .176, .160); P['head'] = solid(head_field(*r, jaw=.80, nose=(.023, .023, .026), ear=.031), (-.24, -.26, -.22), (.24, .24, .28), .006, p.skin, 1., FACE, name='mina-head'); P['hair'] = merge(hairdo('puffs', p.hair, r), move(curl(p.hair, 2.4), tr(0, -.012, -.005)))
    for s in (-1, 1): P['hair'] = merge(P['hair'], move(lathe([(.020, -.012), (.032, 0), (.020, .012)], 20, '#e8437f', 3.), tr(s * .140, .105, -.03) @ rot('z', s * 1.3)))
    P['neck'] = loft([(0, .038, .038), (1, .040, .040)], 20, 6, p.skin, 1.); P['coat'] = merge(coat_mesh('#ffd257', rows, None, line=None, H=.46), strip(rows, [(.36, a) for a in np.linspace(-np.pi, np.pi, 40)], .040, .006, '#ff7a59', 1.6, n=60), strip(rows, [(-.03, a) for a in np.linspace(-np.pi, np.pi, 40)], .030, .005, '#ff7a59', 1.7, n=60), [stud(rows, t, 0, .010, '#ff7a59', 2., H=.46) for t in (.50, .62, .74)])
    P['arm'] = merge(sleeve(p.skin, .036, .031), loft([(-.03, .012, .012), (.02, .040, .040), (.08, .055, .055), (.24, .062, .062), (.32, .040, .040)], 24, 20, '#ffd257', 1.)); P['leg'] = loft([(0, .044, .044), (.5, .038, .038), (1, .036, .036)], 20, 24, '#fff0e0', 6.); y = P['leg']['P'][:, 1]; st = (y > .45) & (np.floor(y * 14) % 2 == 0); P['leg']['C'][st] = rgb('#39b6b0'); P['leg']['C'][y < .42] = rgb(p.skin)
    p.skirted = True; P['shoe'] = move(shoe('#e8437f'), sc(.72)); P['paper'] = move(paper_hat(('#e8437f',)), tr(0, -.012, 0) @ sc(.97)); return p


# ---------- the man who was going to a fancy dress party ----------
RED = '#e2402f'
def lobster():
    rows = [(0, .24, .20, .0), (.10, .262, .22, .01), (.30, .280, .235, .02), (.50, .275, .232, .02), (.70, .255, .20, .01), (.84, .225, .160, .0), (.92, .175, .130, .0), (.97, .120, .105, .0), (1, .10, .10, .0)]
    p = human('lobster', SKIN['rose'], '#7d6f73', None, rows, RED, None, RED, '#8f1f1c', head=(.160, .186, .160), nose=(.036, .040, .046), over=True, line=None, age=1.6, browc='#8a7c80', eye=(.060, .014, .034, .040), pupil=.0135, girth=1.1, hem=.50, sh=.212); P = p.parts
    belly = [strip(rows, [(t, a) for a in np.linspace(-1.0, 1.0, 12)], .010, .004, '#8f1f1c', 1.4) for t in (.10, .22, .34)]; P['coat'] = merge(P['coat'], belly); P['claw'] = CLAW(RED); P['arm'] = sleeve(RED, .074, .046)
    h = ell((0, .035, -.020), (.198, .218, .190)).add(ell((0, .16, -.06), (.12, .12, .13)), .05).cut(ell((0, -.040, .175), (.142, .172, .150)), .014); hood = [solid(h, (-.26, -.28, -.28), (.26, .36, .24), .007, RED, 2., name='hood')]
    for s in (-1, 1):
        hood += [tube([(s * .075, .20, .06), (s * .090, .27, .085), (s * .095, .30, .09)], [.017, .015, .013], 10, RED, 2.3), move(ball(.033, '#fff8ec', 2.6, GLOSS, 20), tr(s * .097, .325, .092)), move(ball(.015, '#1a1420', 2.8, GLOSS, 14), tr(s * .100, .330, .118))]
        a = np.linspace(0, 1, 22); hood.append(tube(np.stack([s * (.05 + .30 * a ** 1.3), .22 + .42 * a - .36 * a ** 3, .05 - .22 * a ** 2], 1), np.linspace(.0105, .003, 22), 8, '#8f1f1c', 2.4))
    P['hood'] = merge(hood); t = loft([(0, .17, .12, .0), (.25, .155, .11), (.5, .13, .09), (.75, .10, .07), (.88, .085, .05), (.90, .16, .045), (1., .20, .03)], 32, 60, RED, 3.); y = t['P'][:, 1]; t['I'] = t['I'] + np.floor(y * 9).astype('f4') * .2; P['tail'] = t
    d0 = p.draw
    def draw(S, q, M=None):
        q.wear = tuple(q.wear) + ('hood',); out = d0(S, q, M); w = getattr(q, 'wag', 0.); M = out['M']
        if 'tail' not in q.hide: S.put(P['tail'], M, bend=[(0, .72, -.10, 1), (w * .1, .60, -.34, 1), (w * .3, .20, -.42, 1), (w * .5, .10, -.70, 1)], ref=(-1, 0, 0), group=S.n)
        return out
    p.draw = draw; return p


# ---------- everybody else ----------
def extras():
    c = {}
    b = c['bride'] = human('bride', SKIN['olive'], '#4a2e28', 'long', 'gown', '#fffaf4', legs=SKIN['olive'], line=None, lash=1., bare=False, lid='#c98a78'); 
    v = loft([(0, .235, .16, -.075), (.4, .225, .15, -.07), (.8, .205, .15, -.05), (.93, .16, .13, -.03), (1., .05, .05, -.02)], 40, 30, '#e9f0f4', 9., top=True, bottom=False); a = np.arctan2(v['P'][:, 0], v['P'][:, 2] + .04); keep = np.abs(a) > 1.15; v['F'] = v['F'][keep[v['F']].all(1)]; b.parts['veil'] = move(v, tr(0, -.62, -.03) @ sc(1, .86, 1)); fl = [move(ball(.030, q, 9.3 + i * .1, n=14), tr(np.sin(t) * .13, .165, np.cos(t) * .10 + .02)) for i, (t, q) in enumerate(zip(np.linspace(-1.2, 1.2, 6), ['#ffc2cf', '#fff3df', '#ff9db4'] * 2))]; b.parts['veil'] = merge(b.parts['veil'], fl)
    c['groom'] = human('groom', SKIN['deep'], '#1d181c', 'short', 'slim', '#2c2a3c', '#fffaf4', '#2c2a3c', '#16141d', buttons=[(.70, '#16141d'), (.58, '#16141d')]); t = bowtie('#f6f1e6', 0, 0); t['P'] = (t['P'] / [1, .88, 1] + [0, .93, .105]).astype('f4'); c['groom'].parts['coat'] = merge(c['groom'].parts['coat'], t, stud(BODY['slim'], .80, .55, .022, '#ff9db4', 5.8, H=.88))
    k = c['skier'] = human('skier', SKIN['pale'], '#d9964a', 'short', 'stout', '#f26b4e', None, '#2f7f8f', '#e9dcc3', line=(0., .93), girth=1.15, sh=.215); k.parts['cap'] = merge(lathe([(.186, -.005), (.192, .03), (.180, .032), (.172, .10), (.12, .18), (.03, .215), (0, .216)], 40, '#2f7f8f', 9.), lathe([(.187, -.008), (.196, .0), (.196, .045), (.184, .05)], 40, '#ffd257', 9.3), move(ball(.045, '#fff3df', 9.6, n=16), tr(0, .24, 0))); k.parts['cap'] = move(k.parts['cap'], tr(0, .055, -.01) @ rot('x', -.10)); g = tube([(x, .115 - x * x * .6, .165 - x * x * 2.2) for x in np.linspace(-.14, .14, 15)], .032, 14, '#ff8fb0', 9.8, GLOSS); k.parts['goggles'] = move(g, tr(0, .0, .035))
    d = c['diver'] = human('diver', SKIN['pale'], '#8a5a3a', 'fringe', 'slim', '#2a6fb5', None, SKIN['pale'], '#ffd257', bare=True, line=None, girth=.95); y = d.parts['coat']['P'][:, 1]; d.parts['coat']['C'][np.floor(y * 12) % 2 == 0] = rgb('#fff3df'); d.parts['shoe'] = d.shoe = merge(move(plate([(-.05, -.10), (.05, -.10), (.075, .10), (.105, .40), (.05, .385), (0, .41), (-.05, .385), (-.105, .40), (-.075, .10)], .018, '#ffd257', 6.), tr(0, .016, 0) @ rot('x', np.pi / 2) @ sc(1, 1, 1)), move(shoe('#ffd257'), sc(1.)))
    d.parts['mask'] = merge(move(merge(solid(slab((0, 0, 0), (.115, .055, .030), .028).cut(slab((0, 0, .04), (.095, .038, .03), .02), .004), (-.14, -.08, -.05), (.14, .08, .05), .006, '#22303c', 9., name='mask'), move(quad(.19, .078, '#a8e6e8', 9.4, GLOSS), tr(0, 0, .012))), tr(0, .125, .165) @ rot('x', -.45)), tube([(.150, -.05, .13), (.182, .03, .05), (.186, .22, .0), (.160, .29, -.01)], .013, 10, '#ff5f7e', 9.7))
    m = c['magician'] = human('magician', SKIN['pale'], '#1d181c', 'short', 'slim', '#23202f', '#fffaf4', '#23202f', '#16141d', mouthy=-.105); m.parts['tophat'] = move(merge(lathe([(0, 0), (.235, 0), (.240, .012), (.150, .014), (.146, .20), (.162, .285), (0, .288)], 44, '#23202f', 9.), lathe([(.151, .016), (.153, .055), (.149, .058)], 44, '#d9394f', 9.4)), tr(0, .120, -.01) @ rot('z', .10) @ rot('x', -.10)); t = cap((0, -.066, .172), (.060, -.074, .150), .008, .006).add(cap((0, -.066, .172), (-.060, -.074, .150), .008, .006), .004).add(cap((.060, -.074, .150), (.085, -.045, .130), .006, .002), .004).add(cap((-.060, -.074, .150), (-.085, -.045, .130), .006, .002), .004); m.parts['tash'] = solid(t, (-.12, -.12, .08), (.12, -.01, .21), .004, '#1d181c', 3., name='wax-tash'); t = bowtie('#d9394f', 0, 0); t['P'] = (t['P'] / [1, .88, 1] + [0, .93, .105]).astype('f4'); m.parts['coat'] = merge(m.parts['coat'], t)
    s = c['sauna'] = human('sauna', SKIN['rose'], '#d9b48a', 'ring', [(.36, .278, .245, .035), (.46, .275, .245, .04), (.62, .250, .205, .02), (.78, .235, .175, .005), (.88, .200, .145, .0), (.94, .140, .112, .0), (.975, .092, .085, .0), (1, .070, .07, .0)], SKIN['rose'], None, SKIN['rose'], None, bare=True, line=None, girth=1.15, sh=.215); s.shoe = s.parts['shoe'] = shoe(SKIN['rose'], 'barefoot', .92); s.parts['shoe']['C'][:] = rgb(SKIN['rose']); s.parts['shoe']['K'][:] = 0; s.parts['coat'] = merge(s.parts['coat'], loft([(.02, .285, .245, .02), (.2, .292, .255, .03), (.44, .296, .262, .038), (.46, .285, .252, .036)], 60, 24, '#fffaf4', 1.4), strip([(.02, .29, .25, .02), (.46, .30, .266, .038)], [(.10, a) for a in np.linspace(-np.pi, np.pi, 40)], .035, .004, '#39b6b0', 1.8, n=60)); s.parts['towel'] = move(merge(tube([(np.sin(a) * .165, .02 * np.sin(3 * a), np.cos(a) * .165) for a in np.linspace(0, 2 * np.pi, 30)], .042, 12, '#fffaf4', 9., caps=False), move(ball(.15, '#fffaf4', 9.3, n=24, ry=.10), tr(0, .02, 0))), tr(0, .135, -.02))
    c['lisbon'] = human('lisbon', SKIN['deep'], '#1d181c', 'bob', 'dress', '#37b4a4', None, SKIN['deep'], '#ffd257', bare=True, line=None, lash=1., lid='#8a5636'); c['lisbon'].parts['sunhat'] = move(lathe([(0, .0), (.33, -.035), (.335, -.025), (.165, .03), (.150, .12), (.10, .155), (0, .16)], 48, '#f6dfa4', 9.), tr(0, .085, -.02) @ rot('x', -.16)); c['lisbon'].parts['sunhat'] = merge(c['lisbon'].parts['sunhat'], move(lathe([(.166, .03), (.168, .06), (.160, .062)], 48, '#e8437f', 9.4), tr(0, .085, -.02) @ rot('x', -.16)))
    c['bass'] = human('bass', SKIN['olive'], '#8d8590', 'ring', 'slim', '#4f7f5a', '#fff3df', '#3a3550', '#2a2433', age=1.); c['trumpet'] = human('trumpet', SKIN['deep'], '#1d181c', 'bun', 'dress', '#b03a6a', None, SKIN['deep'], '#f2c14e', bare=False, line=None, lash=1.)
    return c


def flops(): m = flipflop(SKIN['maud']); k = m['I'][m['F'][:, 0]] > 1.5; return dict(m, F=m['F'][k])
def barefoot(): m = flipflop(SKIN['maud']); k = m['I'][m['F'][:, 0]] < 1.5; return dict(m, F=m['F'][k])
