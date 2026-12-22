"""The nineteen shots. Each takes (shot, seconds since it began) and returns a picture (BGRA)."""
import math
import numpy as np, skia
import table as T
from table import N, W, H, HOME, SYM, z, ease, out, ramp, lerp, bump, clamp, rnd, shoot, room, project, place, DX, DZ
SCENES = {}
def scene(f): SCENES[f.__name__] = f; return f
IVORY, GOLD, RED = (246, 237, 218), (222, 178, 104), (232, 96, 74)
KNOWN = [z(k) for k in 'H Li Be B C N O F Na Mg Al Si P S Cl K Ca Ti V Cr Mn Fe Co Ni Cu Zn As Se Br Rb Sr Y Zr Nb Mo Ru Rh Pd Ag Cd In Sn Sb Te I Cs Ba La Ce Tb Er Ta W Os Ir Pt Au Hg Tl Pb Bi Th U'.split()]
NOBLE = [z(k) for k in ('He', 'Ne', 'Ar', 'Kr', 'Xe')]; QUEUE = [z(k) for k in 'H Li Be B C N O F Na Mg Al Si P S Cl K Ca'.split()]
MOSELEY = [i for i in range(92) if i + 1 not in (43, 61, 72, 75, 85, 87, 91)]


# ---------- drawing over the picture ----------
class Pen:
    def __init__(s, im): s.im = im; s.sf = skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(W, H, skia.kBGRA_8888_ColorType, skia.kPremul_AlphaType), im, W * 4); s.c = s.sf.getCanvas()
    def text(s, t, x, y, size, col=IVORY, a=1., f='head', align=.5, sp=0., glow=.75):
        if a <= .003: return
        if f == 'head' and t[0].isdigit(): f = 'body'                 # the 1 of the title face looks like a letter
        fo = T.font(f, size); w = T.tw(t, size, f, sp); x -= w * align; q = [(t, x)] if not sp else []
        if sp:
            for ch in t: q.append((ch, x)); x += fo.measureText(ch) + sp
        for ch, u in q:
            if glow: s.c.drawString(ch, u, y + 2, fo, skia.Paint(AntiAlias=True, Color=skia.Color(0, 0, 0, int(255 * a * glow)), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, max(4, size * .09))))
            s.c.drawString(ch, u, y, fo, skia.Paint(AntiAlias=True, Color=skia.Color(*col, int(255 * a))))
    def line(s, x0, y0, x1, y1, col=GOLD, a=1., w=3., k=1.):
        if a > .003 and k > 0: s.c.drawLine(x0, y0, lerp(x0, x1, k), lerp(y0, y1, k), skia.Paint(AntiAlias=True, Color=skia.Color(*col, int(255 * a)), StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap))
    def dot(s, x, y, r, col=GOLD, a=1., ring=0., blur=0.):
        if a <= .003: return
        p = skia.Paint(AntiAlias=True, Color=skia.Color(*col, int(255 * a)))
        if ring: p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(ring)
        if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
        s.c.drawCircle(x, y, r, p)
    def shade(s, x0, x1, y0, y1, a):
        """A soft darkening, so that writing can be read over the room."""
        if a > .003: s.c.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), skia.Paint(Color=skia.Color(3, 3, 6, int(255 * a)), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 70)))
    def spectrum(s, i, x, y, w, h, a=1.):
        """The visible lines of an element, from violet to red."""
        if a <= .003: return
        s.c.drawRect(skia.Rect.MakeXYWH(x, y, w, h), skia.Paint(Color=skia.Color(6, 6, 9, int(225 * a)))); L = T.lines(i)
        if not L: return
        e = [(l, v * max(T.cmf(l)[1], .0004) ** .6) for l, v in L]; top = max(v for _, v in e)
        for l, v in e:
            k = (v / top) ** .38
            if k < .05: continue
            c = np.array([[3.2406, -1.5372, -.4986], [-.9689, 1.8758, .0415], [.0557, -.2040, 1.0570]]) @ T.cmf(l); c = np.maximum(c, 0); c = (c / max(c.max(), 1e-9)) ** (1 / 2.2); u = x + (l - 380) / 400 * w
            for q, b in ((7, 5.), (2.4, 0)): s.c.drawRect(skia.Rect.MakeXYWH(u - q / 2, y, q, h), skia.Paint(AntiAlias=True, BlendMode=skia.BlendMode.kPlus, Color=skia.Color(*(int(255 * v_) for v_ in c), int(255 * a * k * (.5 if b else 1))), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, b) if b else None))
        p = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=1.5, Color=skia.Color(*GOLD, int(150 * a))); s.c.drawRect(skia.Rect.MakeXYWH(x, y, w, h), p)
def path(t, *K):
    """A camera that moves smoothly through (time, eye, target, field of view)."""
    if t <= K[0][0]: return K[0][1:]
    for a, b in zip(K, K[1:]):
        if t < b[0]: k = ease(t, a[0], b[0]); return tuple(np.array(a[1]) + (np.array(b[1]) - a[1]) * k), tuple(np.array(a[2]) + (np.array(b[2]) - a[2]) * k), lerp(a[3], b[3], k)
    return K[-1][1:]
def only(who, lit=1., **k):
    """The room with just these guests in it."""
    m = np.zeros(N); m[list(who)] = 1; P = room(table=m.copy(), chair=m.copy(), lit=m * lit, card=np.where(m > 0, np.arange(N), -1).astype(float)); P.update(k); return P
def head(i, dy=.30, P=None):
    """The place on the screen just above somebody's flame."""
    xz = P['xz'][i] if P else HOME[i]; y = P['y'][i] if P else 0; return project((xz[0], y + T.WICK + dy, xz[1] - .17))
WIDE = ((0, 13.2, 15.4), (0, .2, 1.85), 44)
def sway(c, t, k=1.): e, a, f = c; return (e[0] + .10 * k * math.sin(t * .31), e[1] + .06 * k * math.sin(t * .23 + 1), e[2]), a, f


@scene
def letter(s, t):
    c = s.cue; i = z('Ga'); P = only([i]); P['xz'][i] = 0, 0; P['card'][i] = N + 1 if t < c('chemist', 1) else i; P['col'] = T.COL.copy(); P['col'][i] = (1., .62, .30); m = ease(t, c('melts') - .3, c('melts') + 2.6)
    b = [(.0, T.TOP + .024 + .030 * (1 - .72 * m), .02, lerp(.050, .112, m), lerp(.038, .0095, m))] + [(.07 * math.cos(a) * (.6 + .6 * m), T.TOP + .026 + .006 * (1 - m), .02 + .07 * math.sin(a) * (.6 + .6 * m), .010 + .018 * m, .010 - .003 * m) for a in (0.4, 2.7, 4.4)]
    P['card'][i] = -1; cam = path(t, (0, (.34, 1.36, 1.22), (.0, .93, .0), 30), (c('publishes'), (.62, 1.28, 1.20), (.26, .95, .0), 31), (s.dur, (.82, 1.36, 1.36), (.32, .96, -.04), 33)); im = shoot(P, cam, t, ap=11, balls=b, expo=1.15, fade=ease(t, 0, 1.2)); g = Pen(im)
    a = ramp(t, c('four') - .1, c('four') + .25); w = c('wrong'); u = 1 - ease(t, c('purifies') - .3, c('purifies') + .3); g.text('4.7', 1420, 420, 250, IVORY, a * lerp(1, .45, ease(t, w, w + .4)) * u, glow=.8); g.text('grams per cubic centimetre', 1420, 492, 40, GOLD, a * (1 - ease(t, c('russian') - .3, c('russian')+.2)), 'it')
    g.line(1225, 350, 1615, 330, RED, ease(t, w, w + .1) * u, 9, out(t, w, w + .35)); g.text('5.9', 1420, 690, 250, GOLD, ramp(t, c('five') - .1, c('five') + .25) * u); g.text('D. Mendeleev, Saint Petersburg', 1420, 770, 40, IVORY, bump(t, c('russian') + .2, c('purifies'), .4), 'it')
    k = c('five', 1); g.text('5.9', 1420, 560, 330, GOLD, ramp(t, k - .1, k + .2)); return im


@scene
def title(s, t):
    lit = np.zeros(N); order = sorted(KNOWN)
    for j, i in enumerate(order): lit[i] = out(t, .5 + j * .042, .9 + j * .042) * (1 + 1.5 * bump(t, .5 + j * .042, 1.1 + j * .042, .2))
    P = room(lit=lit, chair_z=np.full(N, .05)); cam = path(t, (0, (0, 6.5, 9.0), (0, .6, -1.0), 42), (s.dur, (0, 11.4, 12.6), (0, .2, .4), 43)); im = shoot(P, cam, t, amb=(.018, .020, .028)); g = Pen(im); a = ease(t, 1.5, 2.6) * (1 - ease(t, s.dur - .7, s.dur - .1)); g.shade(430, 1490, 60, 300, .55 * a)
    g.text('The Empty Chairs', W / 2, 205, 148, IVORY, a, sp=4 + 3 * ramp(t, 1, 6)); g.text('空着的座位', W / 2, 290, 54, GOLD, a, 'zh', sp=22); return im


def crowd(t, k=1.):
    """Everybody known in the 1860s, sitting anywhere. k = 0 is a tidy line of tables."""
    P = only(KNOWN); r = np.random.default_rng(11); cell = [(x, y) for y in range(7) for x in range(9)]; r.shuffle(cell)
    for j, i in enumerate(KNOWN): x, y = cell[j]; P['xz'][i] = (x - 4) * 1.75 + r.uniform(-.28, .28), (y - 3) * 1.85 + r.uniform(-.28, .28); P['rot'][i] = r.uniform(-1, 1) * 1.1 * k + .02 * math.sin(t * 1.3 + j); P['chair_z'][i] = r.uniform(-.25, .1)
    return P
@scene
def party(s, t):
    c = s.cue; a = c("it's"); X = z('Ga')
    if t < a - .2:
        P = only([X], lit=0.); P['card'][X] = N; e = only([X, z('Zn'), z('Al'), z('As'), z('In'), z('Si'), z('Cd'), z('Sn'), z('P')]); e['lit'][X] = 0; e['card'][X] = N + 1; e['chair_z'][X] = .28; x, zz = HOME[X]
        e['chair'][[z('In'), z('Cd'), z('Sn')]] = 0; im = shoot(e, path(t, (0, (x - 1.5, 2.1, zz + 2.6), (x, .9, zz - .1), 30), (a, (x + .7, 1.9, zz + 2.3), (x + .1, .9, zz - .15), 29)), t, amb=(.02, .022, .03)); return im
    P = crowd(t); na, f, ar, e = c('explodes'), c('fluorine'), c('arsenic'), c('each'); at = lambda i, d, h: ((P['xz'][i][0] + d[0], h, P['xz'][i][1] + d[1]), (P['xz'][i][0], .95, P['xz'][i][1]), 32); q = P['lit']; i = z('Na'); q[i] = 1 + 5 * bump(t, na, na + .9, .12) + 2.4 * math.exp(-max(0, t - na - .9)) * (t > na + .9)
    if t < c('sodium') - .15: im = shoot(P, path(t, (a - .2, (-3.5, 8.6, 11.6), (0, .3, .6), 42), (c('sodium') + 1, (1.5, 7.4, 10.4), (0, .3, .2), 42)), t); g = Pen(im); g.text('1860s', 190, 150, 92, GOLD, bump(t, a, c('sodium') - .1, .5)); return im
    if t < e - .15:
        i, w, u = (z('Na'), 'sodium', c('sodium')) if t < f - .15 else (z('F'), 'fluorine', f) if t < ar - .15 else (z('As'), 'arsenic', ar); r = P['rot'][i]; d = (1.05 * math.cos(r) - 1.35 * math.sin(r), 1.05 * math.sin(r) + 1.35 * math.cos(r)); k = t - u; near = np.linalg.norm(P['xz'] - P['xz'][i], axis=1); hide = (near < 2.4) & (near > .01); P['chair'][hide] = 0
        cam = at(i, (d[0] * (1 - .03 * k), d[1] * (1 - .03 * k)), 1.68); shake = .02 * bump(t, na, na + .9, .12); cam = ((cam[0][0] + shake * math.sin(t * 71), cam[0][1] + shake * math.sin(t * 83), cam[0][2]), (P['xz'][i][0], 1.0, P['xz'][i][1]), 34); front = [j for j in KNOWN if j != i and np.dot(P['xz'][j] - P['xz'][i], d) > 0 and near[j] < 2.6]; P['table'][front] = 0; P['card'][front] = -1; P['lit'][front] = 0
        im = shoot(P, cam, t, ap=11); return im
    im = shoot(P, path(t, (e - .15, (0, 6.0, 9.5), (0, .4, .6), 42), (s.dur, (0, 9.6, 11.0), (0, .2, .3), 42)), t); g = Pen(im); L = [('H', 'hydrogen'), ('Na', 'sodium'), ('Cu', 'copper'), ('Sr', 'strontium')]; a = bump(t, e, s.dur + .5, .6)
    g.shade(1330, 1920, 70, 640, .72 * a)
    for j, (k, n) in enumerate(L): b = ease(t, e + .25 * j, e + .25 * j + .5); y = 120 + j * 132; g.spectrum(z(k), 1390, y, 440, 62, b); g.text(n, 1390, y + 98, 34, IVORY, b, 'it', 0)
    return im


def queue(t, gap=1.25, who=QUEUE):
    P = only(who)
    for j, i in enumerate(who): P['xz'][i] = (j - 1) * gap, 0
    return P
WEIGHT = dict(H='1', Li='7', Be='9', B='11', C='12', N='14', O='16', F='19', Na='23', Mg='24', Al='27', Si='28', P='31', S='32', Cl='35.5', K='39', Ca='40')
@scene
def line(s, t):
    c = s.cue; P = queue(t); li, na, k = c('lithium'), c('sodium'), c('potassium'); q = [ramp(t, .15 * j, .15 * j + .5) for j in range(len(QUEUE))]; P['lit'] = np.zeros(N); X = lambda i: P['xz'][i][0]
    for j, i in enumerate(QUEUE): P['lit'][i] = q[j]
    for i, u in ((z('Li'), c('fizzes')), (z('Na'), c('fizzes', 1)), (z('K'), c('back'))): P['lit'][i] += (2.2 if i != z('K') else 5.) * bump(t, u, u + 1.2, .15)
    a = c('odd'); eye = lambda x, d=3.6, h=2.0: ((x + .4, h, d), (x + .1, 1.0, 0), 36); cam = path(t, (0, *eye(1.6, 5.2, 2.3)), (a, *eye(3.4, 5.6, 2.4)), (li, *eye(X(z('Li')) + .4, 3.4)), (li + 2.2, *eye(X(z('Li')) + .5, 3.4)), (na, *eye(X(z('Na')), 3.4)), (c('seven', 1), *eye(X(z('Na')) + .2, 3.4)), (k, *eye(X(z('K')), 3.4)), (s.dur, *eye(X(z('K')) - .3, 4.6, 2.2)))
    im = shoot(P, cam, t); g = Pen(im)
    for j, i in enumerate(QUEUE):
        x, y, d = head(i, .24, P)
        if -100 < x < W + 100: g.text(WEIGHT[SYM[i]], x, y, clamp(260 / d, 30, 74), GOLD, ramp(t, c('weigh') + .1 * j, c('weigh') + .4 + .1 * j))
    for u, v, a0 in ((1, 8, c('seven')), (8, 15, c('seven', 1))):
        for j in range(u, v):
            x0, y0, d = head(QUEUE[j], .52, P); x1, y1, _ = head(QUEUE[j + 1], .52, P); b = ramp(t, a0 + (j - u) * .13, a0 + (j - u) * .13 + .12) * (1 - ease(t, a0 + 3.2, a0 + 3.8)); g.c.save(); pa = skia.Path(); pa.moveTo(x0, y0); pa.quadTo((x0 + x1) / 2, y0 - 330 / d, x1, y1); g.c.drawPath(pa, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=4, Color=skia.Color(*IVORY, int(220 * b)))); g.c.restore(); g.text(str(j - u + 1), (x0 + x1) / 2, (y0 + y1) / 2 - 190 / d, 40, IVORY, b, 'body')
    return im


@scene
def octaves(s, t):
    c = s.cue; who = QUEUE[1:16]; P = only(who); al = sorted(who, key=lambda i: SYM[i]); k0 = c('alphabetical') - .3; k1 = s.line(2)[0] - .5; k = ease(t, k0, k0 + 1.6) * (1 - ease(t, k1, k1 + 1.2)); n = c('notes') - .2
    for j, i in enumerate(who):
        a, b = j, al.index(i); P['xz'][i] = (lerp(a, b, k) - 7) * 1.08, .95 * math.sin(math.pi * k) * (1 if (a + b) % 2 else -1); P['rot'][i] = .5 * math.sin(math.pi * k) * (1 if a < b else -1); u = n + j * .15; P['lit'][i] = .6 + 2.6 * math.exp(-3.2 * max(0, t - u)) * (t > u) + .5 * ramp(t, u, u + .1)
        if k > .5: P['lit'][i] = .5 + 2. * math.exp(-4 * ((t * 1.0 + b * .53) % 2.1))
    im = shoot(P, path(t, (0, (-1.2, 3.6, 12.4), (0, .55, 0), 43), (s.dur, (.9, 3.9, 12.0), (0, .55, 0), 43)), t); g = Pen(im)
    for j, i in enumerate(who):
        x, y, d = head(i, .26, P); g.text(('do re mi fa sol la ti').split()[j % 7], x, y, 46, GOLD if j % 7 == 0 else IVORY, bump(t, n + j * .15, k0 - .1, .2), 'it')
    m = c('print'); g.text('1866', 700, 250, 130, IVORY, ease(t, m - .2, m + .3)); g.line(850, 210, 1070, 210, GOLD, 1, 4, ease(t, c('twentyone'), c('twentyone') + .9)); g.text('1887', 1220, 250, 130, GOLD, ease(t, c('later') - .1, c('later') + .5)); return im


@scene
def fold(s, t):
    c = s.cue; P = only(QUEUE[1:] + [z('Br'), z('Rb')]); f = c('start') - .2; R = {}
    for i in (z('Br'), z('Rb')): v = ease(t, f + 1.5, f + 2.6); P['y'][i] = lerp(-1.5, 0, v); P['lit'][i] = ramp(v, .6, 1); P['table'][i] = P['chair'][i] = float(v > .01); P['card'][i] = i if v > .01 else -1
    for j, i in enumerate(QUEUE[1:]):
        x, zz = HOME[i]; x = x if x < -6 else x - 10 * DX + .4; k = ease(t, f + .10 * j, f + 1.2 + .10 * j); P['xz'][i] = lerp((j - 8) * 1.06, x + 5.4, k), lerp(0, zz + 1.6, k) + 1.2 * math.sin(math.pi * k)
    for i in (z('Br'), z('Rb')): x, zz = HOME[i]; P['xz'][i] = (x if x < -6 else x - 10 * DX + .4) + 5.4, zz + 1.6
    a, b = c('fizz'), c('bleach'); A, B = [z(q) for q in ('Li', 'Na', 'K', 'Rb')], [z(q) for q in ('F', 'Cl', 'Br')]; dim = 1 - .72 * ease(t, a - .4, a)
    for i in np.nonzero(P['table'])[0]: P['lit'][i] *= max(dim, 1.9 * bump(t, a - .3, b - .6, .3) if i in A else 0, 1.9 * ease(t, b - .5, b - .2) if i in B else 0)
    im = shoot(P, path(t, (0, (0, 3.6, 12.0), (0, .5, 0), 42), (f + 2.4, (0, 7.8, 8.6), (0, .2, .7), 40), (s.dur, (0, 7.4, 8.2), (0, .2, .7), 40)), t); g = Pen(im)
    for G, u, n, v in ((A, a, 'the ones that fizz', b - .6), (B, b, 'the curtain bleachers', s.dur + 1)):
        x, y, _ = head(G[0], .5, P); g.text(n, clamp(x, 330, W - 330), y - 34, 58, IVORY, bump(t, u - .2, v, .3), 'it')
    return im


@scene
def mendeleev(s, t):
    c = s.cue; a, d, e = c('cards'), c('dream'), c('evidence'); P = only(KNOWN); r = np.random.default_rng(5); F = np.zeros((N, 4)); lift = ease(t, a - .8, a + 1.2)
    for i in KNOWN:
        u = r.uniform(0, 6.28); k = lift; drop = max(0, t - e - r.uniform(0, .5)); y = (1.0 + r.uniform(0, 2.2)) * k + .10 * math.sin(t * 1.4 + u) * k; swirl = r.uniform(-1.6, 1.6) * k * (1 - ease(t, d - .3, d + 1.2)); y = y - 4.5 * drop ** 2 if drop else y; F[i] = swirl, max(y, 0), swirl * .6, k * r.uniform(-2.6, 2.6) * (1 - ease(t, d - .3, d + 1.2)) * (1 - ease(t, e, e + .7)); P['lit'][i] = .75
    P['fly'] = F; im = shoot(P, path(t, (0, (-6.5, 2.4, 6.8), (-3.5, .8, -.4), 36), (a, (-3.4, 3.4, 9.0), (-.8, 1.0, -.2), 40), (d, (0, 6.2, 10.8), (0, 1.0, 0), 42), (s.dur, (.6, 7.2, 11.4), (0, .6, 0), 42)), t); g = Pen(im); q = bump(t, .4, a - .6, .5); g.shade(60, 830, 90, 330, .6 * q)
    g.text('Saint Petersburg, 1869', 120, 190, 76, IVORY, q, align=0); g.text('Dmitri Mendeleev, looking for a next chapter', 122, 258, 42, GOLD, q * ramp(t, c('mendeleev'), c('mendeleev') + .4), 'it', 0); return im


ROOM4 = [z(k) for k in 'Al Si P S Cl Ga Ge As Se Br Zn Cu In Sn Sb Te I Cd Ag'.split()]
def corner(k=1., blank=1., who=ROOM4):
    """The corner of the plan round the two gaps. k slides arsenic and those after it into place, blank raises the empty tables."""
    P = only(who); G = [z('Ga'), z('Ge')]
    for i in (z('As'), z('Se'), z('Br')): P['xz'][i, 0] -= 2 * DX * (1 - k)
    for i in G: P['lit'][i] = 0; P['card'][i] = N if blank > .02 else -1; P['y'][i] = -1.6 * (1 - blank); P['table'][i] = P['chair'][i] = float(blank > .02)
    P['chair'][[z(q) for q in ('In', 'Sn', 'Sb', 'Te', 'I', 'Cd', 'Ag')]] = 0; return P
GX, GZ = HOME[z('Ge')]
@scene
def gap(s, t):
    c = s.cue; mv = c('moved') - .1; e = c('left') - .1; up = ease(t, e, e + 1.6); P = corner(ease(t, mv, mv + 1.7), up); front = [z(q) for q in ('In', 'Sn', 'Sb', 'Te', 'I', 'Cd', 'Ag')]
    for i in front: P['table'][i] = 0; P['card'][i] = -1; P['lit'][i] = 0
    for i, u, v in ((z('Zn'), c('zinc'), 1.2), (z('As'), c('arsenic'), 1.4), (z('Al'), c('aluminium'), 1.4), (z('P'), c('phosphorus'), 2.6)): P['lit'][i] += 1.7 * bump(t, u, u + v, .2)
    cam = path(t, (0, (GX - 2.0, 2.7, GZ + 3.6), (GX - 1.0, .85, GZ - .5), 38), (c('below'), (GX - .8, 2.9, GZ + 3.7), (GX - .5, .85, GZ - .6), 38), (mv + 1.7, (GX + .3, 3.0, GZ + 4.0), (GX + .2, .85, GZ - .6), 40), (e, (GX - .3, 2.4, GZ + 3.0), (GX - .4, .75, GZ - .3), 36), (s.dur, (GX - .6, 2.1, GZ + 2.6), (GX - .5, .8, GZ - .2), 34)); im = shoot(P, cam, t, amb=(.016, .018, .024)); g = Pen(im)
    x0, y0, _ = head(z('As'), .22, P); x1, y1, _ = head(z('P'), .22, P); g.line(x0, y0, x1, y1, IVORY, bump(t, c('phosphorus'), mv + 1.2, .3), 4, out(t, c('phosphorus'), c('phosphorus') + .6)); return im


@scene
def neighbours(s, t):
    c = s.cue; P = corner(); a, b = c('aluminium'), c('silicon'); P['card'][z('Ga')] = N + 2 if t > a else N; P['card'][z('Ge')] = N + 3 if t > b else N; F = np.zeros((N, 4))
    for i, u in ((z('Ga'), a), (z('Ge'), b)): F[i, 3] = math.tau * ease(t, u - .35, u + .35); F[i, 1] = .22 * bump(t, u - .4, u + .4, .3)
    lo = [z(v) for v in ('In', 'Sn', 'Sb', 'Te', 'I', 'Cd', 'Ag')]; q = c('neighbours') - .2; up = ease(t, q - .4, q + 1.); P['y'][lo] = -1.6 * (1 - up); P['table'][lo] = float(up > .01); P['lit'][lo] = up; P['card'][lo] = np.where(up > .01, lo, -1)
    P['fly'] = F; G = z('Ge'); L = [('Si', '28'), ('Zn', '65'), ('As', '75'), ('Sn', '118')]; h = [c('heavier'), c('lighter'), c('softer'), c('shinier')]
    for (k, _), u in zip(L, h): P['lit'][z(k)] += 1.6 * bump(t, u, u + 1.3, .2)
    im = shoot(P, path(t, (0, (GX - .5, 2.1, GZ + 2.7), (GX - .5, .85, GZ - .1), 32), (q - .5, (GX - .1, 2.1, GZ + 2.6), (GX - .1, .85, GZ), 32), (q + 1.6, (GX + .2, 5.5, GZ + 5.0), (GX, .8, GZ + .15), 37), (s.dur, (GX + .1, 5.3, GZ + 4.8), (GX, .8, GZ + .15), 37)), t, amb=(.018, .020, .026)); g = Pen(im); m = c('somewhere'); x, y, _ = head(G, .30, P)
    g.text('eka-aluminium', *head(z('Ga'), .12, P)[:2], 46, GOLD, bump(t, a + .2, q - .2, .3), 'it'); g.text('eka-silicon', *head(z('Ge'), .12, P)[:2], 46, GOLD, bump(t, b + .2, q - .2, .3), 'it')
    for (k, v), u in zip(L, h): x1, y1, _ = head(z(k), .30, P); w = ease(t, u - .1, u + .3); g.line(lerp(x1, x, .16), lerp(y1, y, .16) - 10, lerp(x1, x, .70), lerp(y1, y, .70) - 10, GOLD, .8 * w, 3, ease(t, m - .2, m + .5)); g.text(v, x1, y1, 78, IVORY, w)
    g.text('72', x, y + 16, 150, GOLD, ease(t, m + .5, m + 1.)); return im


@scene
def arrivals(s, t):
    c = s.cue; ga, sc, ge, e = c('gallium'), c('scandium'), c('germanium'), s.line(3)[0]; P = only(KNOWN + [z('Ga'), z('Ge'), z('Sc')]); P['lit'][:] *= .7
    for k, u, pg in (('Ga', ga, N + 2), ('Sc', sc, N + 4), ('Ge', ge, N + 3)): i = z(k); P['lit'][i] = (out(t, u, u + .3) + 2.6 * bump(t, u, u + 1.4, .2)) if t > u else 0; P['card'][i] = i if t > u else pg; P['chair_z'][i] = .3 * (1 - ease(t, u, u + .6))
    lo = [z(q) for q in 'In Sn Sb Cd Te Y Sr Zr Rb Nb'.split()]; P['chair'][lo] = 0 if t < e - .2 else 1; v = lambda k, dx=.5: ((HOME[z(k)][0] + dx, 1.95, HOME[z(k)][1] + 2.3), (HOME[z(k)][0] + dx * .4, .95, HOME[z(k)][1] - .1), 32)
    cut = 0 if t < sc - .5 else 1 if t < ge - 1.2 else 2 if t < e - .2 else 3; k = ('Ga', 'Sc', 'Ge')[min(cut, 2)]; u0 = (0, sc - .5, ge - 1.2)[min(cut, 2)]; cam = v(k, .7 - .06 * (t - u0)) if cut < 3 else path(t, (e - .2, (0, 9.5, 11.2), (0, .3, .3), 43), (s.dur, *WIDE)); i = z(k)
    if cut < 3: near = [j for j in np.nonzero(P['table'])[0] if HOME[j][1] > HOME[i][1] + .5]; P['table'][near] = P['lit'][near] = P['chair'][near] = 0; P['card'][near] = -1
    im = shoot(P, cam, t, ap=12); g = Pen(im)
    for q, (u, y, n) in enumerate(((ga, '1875', 'gallium'), (sc, '1879', 'scandium'), (ge, '1886', 'germanium'))):
        a = bump(t, u, (sc - .55, ge - 1.25, e - .25)[q], .25) if cut == q else 0; g.shade(110, 700, 90, 330, .5 * a); g.text(y, 150, 215, 140, IVORY, a, align=0); g.text(n, 156, 288, 56, GOLD, a, 'it', 0)
    if cut == 2: a, b = c('seventytwo'), c('seventytwo', 1); g.shade(1330, 1860, 90, 420, .5 * ramp(t, a, a + .3)); g.text('predicted', 1420, 160, 40, IVORY, ramp(t, a, a + .2), 'it', 0); g.text('72', 1420, 270, 110, IVORY, ramp(t, a, a + .2), align=0); g.text('weighed', 1640, 160, 40, GOLD, ramp(t, b, b + .2), 'it', 0); g.text('72.6', 1640, 270, 110, GOLD, ramp(t, b, b + .2), align=0)
    return im


@scene
def wrong(s, t):
    c = s.cue; w = only(KNOWN + [z('Ga'), z('Ge'), z('Sc')]); n = N + 2; P = {k: np.concatenate([v, np.zeros((2, *v.shape[1:]))]) for k, v in w.items()}; P['col'] = np.vstack([T.COL, [[1, 1, 1]] * 2]); x, zz = HOME[0]; l, no = c('laid'), c('never'); r = ease(t, l, l + 1.2) * (1 - ease(t, c('coming'), c('coming') + 1.6))
    for j in (0, 1): i = N + j; P['xz'][i] = x + 1.35 + 1.25 * j, zz; P['card'][i] = N + 5 + j if r > .01 else -1; P['table'][i] = P['chair'][i] = float(r > .01); P['y'][i] = -1.6 * (1 - r)
    im = shoot(P, path(t, (0, (0, 11.4, 12.8), (0, .2, .5), 43), (l - .6, (-1, 9.5, 10.8), (-.8, .2, .2), 42), (l + 1.4, (x + 2.6, 2.3, zz + 3.6), (x + 1.3, .85, zz), 38), (s.dur, (x + 2.2, 2.2, zz + 3.3), (x + 1.3, .85, zz), 38)), t, amb=(.02, .022, .03)); g = Pen(im); a = bump(t, c('eighteen') - .2, l - .5, .3); g.shade(560, 1360, 60, 230, .6 * a)
    for j in range(18): k = ramp(t, c('eighteen') + .05 * j, c('eighteen') + .05 * j + .2); u = 620 + j * 40; hit = j < 9 and t > c('nine') + .06 * j; g.dot(u, 150, 13, IVORY, .9 * a * k, 2.5); g.dot(u, 150, 12, GOLD, a * hit); g.dot(u, 150, 18, GOLD, .6 * a * hit, blur=10)
    return im


@scene
def noble(s, t):
    c = s.cue; i = z('Ar'); a0, lz, fam, col = c('argon'), c('whole') - .2, c('family') - .2, c('column') - .4; P = only(KNOWN + [z('Ga'), z('Ge'), z('Sc')] + NOBLE); P['lit'][:] *= .62; P['chair'][[z(q) for q in 'K Ca Kr Br Se As Sc'.split()]] = 0
    for j, k in enumerate(NOBLE):
        u = fam + .28 * j; v = 1. if k == i else ease(t, u, u + .9); P['y'][k] = -1.6 * (1 - v); P['table'][k] = P['chair'][k] = float(v > .01); P['card'][k] = k if v > .01 and (k != i or t > a0) else N if k == i else -1; P['lit'][k] = 1.7 * ramp(t, u + .5, u + 1.) if k != i else lerp(0, 1.5, ease(t, a0, a0 + .8)) + .0
    P['chair_z'][i] = .1; x, zz = HOME[i]; g0 = c('gas') - .3
    im = shoot(P, path(t, (0, (3.5, 3.6, 4.6), (4.6, .8, -1.2), 40), (g0, (4.6, 2.3, 2.0), (6.6, .9, -1.8), 38), (a0, (x - .3, 1.8, zz + 2.2), (x - .1, 1.0, zz - .1), 31), (fam - .8, (x - .7, 1.9, zz + 2.4), (x - .2, 1.0, zz - .1), 32), (fam + 1.6, (x - 2.2, 5.2, zz + 8.0), (x - 1.8, .5, zz + 1.4), 42), (s.dur, (x - 3.4, 6.0, zz + 9.2), (x - 2.6, .4, zz + 1.3), 44)), t, amb=(.016, .018, .026)); g = Pen(im); q = bump(t, a0, fam - .9, .4)
    g.shade(90, 760, 90, 320, .5 * q); g.text('argon', 130, 210, 130, IVORY, q, align=0); g.text('ἀργός: lazy', 136, 285, 52, GOLD, q * ramp(t, c('greek'), c('greek') + .4), 'it', 0); b = bump(t, c('one'), fam - .9, .3); g.text('0.93 % of the air', 136, 350, 46, IVORY, b, 'it', 0); return im


@scene
def moseley(s, t):
    c = s.cue; te, y13, st, ch, w, d = z('Te'), c('nineteenthirteen') if any(x[0] == 'nineteenthirteen' for x in s.words) else s.line(2)[0], c('steps'), c('chair') - .3, c('empty') - .4, s.line(5)[0]
    if t < y13 - .15:
        P = only([z(q) for q in 'Sb Te I As Se Br In Sn'.split()]); P['lit'][:] *= .5; P['lit'][[te, z('I')]] = 1.3; x, zz = HOME[te]; im = shoot(P, path(t, (0, (x - .3, 2.1, zz + 3.0), (x + .4, .95, zz - .1), 34), (y13, (x + 1.0, 2.0, zz + 2.7), (x + .5, .95, zz - .1), 33)), t); g = Pen(im)
        for i, v, u in ((te, '127.6', c('tellurium')), (z('I'), '126.9', c('iodine'))): X, Y, _ = head(i, .30, P); g.text(v, X, Y, 88, GOLD, ramp(t, u, u + .3))
        return im
    if t >= d - .5:
        i = z('Au'); P = only([i]); P['xz'][i] = 0, 0; P['card'][i] = -1; P['col'] = T.COL.copy(); P['col'][i] = (1, .66, .34); P['lit'][i] = 1 - ease(t, d + 2.0, d + 3.4); im = shoot(P, ((.5, 1.45, 2.3), (.0, 1.05, -.1), 30), t, fade=ease(t, d - .5, d + .3)); g = Pen(im); a = ease(t, d, d + .6); g.text('Henry Moseley', 330, 420, 76, IVORY, a, align=0); g.text('1887 – 1915', 332, 494, 52, GOLD, a, 'body', 0); return im
    P = only(MOSELEY + [42, 60, 71, 74]); E = [42, 60, 71, 74]; P['lit'][:] *= .7; P['card'][E] = N; P['lit'][E] = 0; im = shoot(P, sway(path(t, (y13 - .2, (0, 10.6, 13.0), (0, .3, 1.2), 43), (s.dur, (0, 11.8, 13.6), (0, .2, 1.3), 43)), t), t, amb=(.02, .022, .03), expo=lerp(.30, 1.25, ease(t, ch - .6, ch + .2))); g = Pen(im); a = 1 - ease(t, ch - .5, ch)
    g.text('1913', 150, 170, 110, IVORY, a * ramp(t, y13, y13 + .4), align=0); X0, Y0 = 470, 800
    for j, Z in enumerate(range(20, 31)):                 # Moseley's law: the square root of the frequency grows by the same step each time
        f = math.sqrt(.75 * 3.2898e15 * (Z - 1) ** 2); f0 = math.sqrt(.75 * 3.2898e15 * 18 ** 2); f1 = math.sqrt(.75 * 3.2898e15 * 29 ** 2); x = X0 + j * 100; y = Y0 - (f - f0) / (f1 - f0) * 560 - 20; u = lerp(c('measured'), st, j / 10); b = a * ramp(t, u, u + .15); g.line(x - 42, y, x + 42, y, tuple(int(255 * v ** .45) for v in T.COL[Z - 1]), b, 7); g.text(SYM[Z - 1], x, y - 22, 40, IVORY, b); q = c('one', 1) if False else c('two') + (j - 1) * .42; g.text(str(Z), x, y + 52, 34, GOLD, a * ramp(t, max(q, st), max(q, st) + .15), 'body')
    for j, i in enumerate(E): x, y, _ = head(i, .42); k = ramp(t, w + .3 * j, w + .3 * j + .3); g.dot(x, y + 14, 46, RED, .9 * k, 4); g.text(str(i + 1), x, y + 30, 46, IVORY, k, 'body')
    return im


def atom(g, x, y, sh, r=1., a=1., t=0., name='', hole=False):
    """An atom as its layers of electrons. hole marks the empty place in the outer layer."""
    if a <= .003: return
    g.dot(x, y, 26 * r, GOLD, a); g.text(name, x, y + 13 * r, 34 * r, (20, 14, 10), a, glow=0)
    for k, n in enumerate(sh):
        R = (62 + 44 * k) * r; g.dot(x, y, R, IVORY, .35 * a, 2); m = n + (1 if hole and k == len(sh) - 1 else 0)
        for j in range(m):
            b = j / m * math.tau + t * (.5 - .1 * k) + k; u, v = x + R * math.cos(b), y + R * math.sin(b); o = k == len(sh) - 1
            if j >= n: g.dot(u, v, 11 * r, RED, a, 3); continue
            g.dot(u, v, 16 * r, GOLD if o else (150, 190, 230), .5 * a, blur=8); g.dot(u, v, 8.5 * r, (255, 226, 160) if o else (190, 214, 240), a)
@scene
def shells(s, t):
    c = s.cue; e, ln, q, sm = c('electrons') - .3, s.line(2)[0], s.line(3)[0], s.line(4)[0]; P = room(); P['lit'][:] = .5; tw, et, e2, e3 = c('two'), c('eight'), c('eight', 1), c('eighteen')
    for i in range(N): r = T.SEAT[i][1]; u = {1: tw, 2: et, 3: e2, 4: e3}.get(r); P['lit'][i] = .25 + (1.9 * bump(t, u, e, .25) if u else 0)
    if t < e: im = shoot(P, sway(WIDE, t), t); g = Pen(im); [g.text(v, *(lambda p: (p[0] - 62, p[1] + 16))(project((HOME[i][0] - .5, 1.0, HOME[i][1]))), 50, GOLD, ramp(t, u, u + .2)) for v, i, u in (('2', 0, tw), ('8', 2, et), ('8', 10, e2), ('18', 18, e3))]; return im
    P['lit'][:] = .3; im = shoot(P, sway(WIDE, t), t, expo=.30, ap=60); g = Pen(im); a = bump(t, e, ln - .1, .3); k = [ease(t, c('layers') + .35 * j, c('layers') + .35 * j + .4) for j in range(3)]
    if a: atom(g, W / 2, 440, (2, 8, 8)[:1 + (k[1] > 0) + (k[2] > 0)], 1.9, a, t, 'Ar'); b = a * ease(t, c('room') - .2, c('room') + .3); [g.text(v, W / 2 + (62 + 44 * j) * 1.9 + 34, 452, 50, GOLD, b, 'body') for j, v in enumerate(('2', '8', '8'))]
    f, m, n = c('one'), c('missing'), c('none'); y = 420
    if ln - .1 <= t < sm - .1:
        z0 = 1 - ease(t, sm - .4, sm - .1); atom(g, 420, y, (2, 8, 1), 1.35, ease(t, ln, ln + .4) * z0, t, 'Na'); atom(g, 960, y, (2, 8, 7), 1.35, ease(t, m - .5, m) * z0, t, 'Cl', True); atom(g, 1500, y, (2, 8, 8), 1.35, ease(t, n - .2, n + .2) * z0, t, 'Ar')
        for x, w, u in ((420, 'fizzes', c('fizz')), (960, 'bleaches curtains', c('bleach')), (1500, 'not here to eat', c("haven't"))): g.text(w, x, 760, 56, IVORY, ramp(t, u, u + .3) * z0, 'it')
    if t >= sm - .1:
        for j, (nme, sh) in enumerate((('Li', (2, 1)), ('Na', (2, 8, 1)), ('K', (2, 8, 8, 1)))): atom(g, 400 + j * 540, y, sh, 1.18, ease(t, sm + .3 * j, sm + .3 * j + .4), t * .0 + .6, nme)
    return im


@scene
def hydrogen(s, t):
    c = s.cue; P = room(); P['lit'][:] = .45; P['lit'][0] = 1.9; a, b, d = c('belongs') - .4, s.line(2)[0] + .6, c('never') - .2; x0, zz = HOME[0]; x1 = HOME[z('F')][0]; k = ease(t, a, a + 2.0); m = ease(t, d - .6, d + 1.2); x = lerp(lerp(x0, x1, k), 0, m); P['xz'][0] = x, zz; P['rot'][0] = .22 * math.sin(math.pi * k) + .5 * math.sin((t - d) * 2.2) * m * math.exp(-.5 * max(0, t - d - 1.4)); P['y'][0] = .06 * abs(math.sin(k * 14)) * (0 < k < 1)
    im = shoot(P, path(t, (0, (x0 + 1.6, 2.9, zz + 4.4), (x0 + .8, .8, zz + .5), 38), (a, (x0 + 2.4, 3.2, zz + 4.8), (x0 + 1.2, .8, zz + .5), 38), (a + 2.0, (x1 - 1.4, 3.1, zz + 4.8), (x1 - .4, .8, zz + .5), 38), (d - .6, (x1 - 1.8, 3.4, zz + 5.2), (x1 - .8, .8, zz + .5), 38), (d + 1.4, (.6, 2.6, zz + 4.6), (0, .9, zz), 36), (s.dur, (.3, 3.0, zz + 5.2), (0, .9, zz), 36)), t); return im


@scene
def made(s, t):
    c = s.cue; i = z('Tc'); f, u, sh, og = c('nineteen') if any(x[0] == 'nineteen' for x in s.words) else s.line(1)[0], s.line(2)[0], s.line(3)[0], c('handful') - .3; P = room(); hv = np.arange(N) >= 92; x, zz = HOME[i]
    P['lit'][:] = .7; P['lit'][hv] = 0; P['lit'][i] = 0 if t < f else out(t, c('found'), c('found') + .3) + 2. * bump(t, c('found'), c('found') + 1.5, .2)
    if t < c('been'): P['card'][i] = N
    if t < u - .2:
        fr = [j for j in range(N) if HOME[j][1] > zz + .5]; P['table'][fr] = P['chair'][fr] = P['lit'][fr] = 0; P['card'][fr] = -1; P['lit'][i] += .7 * bump(t, c('been') - .1, c('gone') + .2, .25); P['chair_z'][i] = .25 * (1 - bump(t, c('been') - .3, c('gone') + .3, .3)) * (t < f + 1); im = shoot(P, path(t, (0, (x + .7, 1.95, zz + 2.5), (x + .1, .95, zz - .1), 32), (u, (x - .5, 1.85, zz + 2.2), (x, .95, zz - .1), 31)), t); g = Pen(im); q = bump(t, f, u - .3, .3); g.text('1937', 170, 215, 130, IVORY, q, align=0); g.text('technetium', 176, 290, 54, GOLD, q * ramp(t, c('found'), c('found') + .3), 'it', 0); return im
    for j in range(92, N): v = u + .9 + (j - 92) * .16; P['lit'][j] = 1.1 * out(t, v, v + .3)
    st = max(0, t - sh); 
    for j in range(100, N): life = max(.03, 1.6 * .78 ** (j - 100)); P['lit'][j] = P['lit'][j] * (1 - ease(t, sh, sh + .6)) + ease(t, sh, sh + .4) * 1.5 * float((t * .55 + j * .37) % 1.6 < life)
    o = N - 1
    if t > og: P['lit'][o] = 3. * float(any(0 <= t - og - q < .07 for q in (.3, 1.2, 2.0, 2.4, 3.4, 5.2, 6.4)))
    X, Zz = HOME[o]; im = shoot(P, path(t, (u - .2, (0, 5.2, 11.0), (0, .4, 3.0), 44), (sh, (1.5, 4.8, 10.4), (1.5, .5, 3.4), 42), (og, (X - 1.6, 2.2, Zz + 3.2), (X - .6, .9, Zz), 36), (s.dur, (X - 1.0, 2.0, Zz + 2.7), (X - .3, .95, Zz), 34)), t); g = Pen(im); q = bump(t, c('oganesson'), s.dur, .3); g.text('oganesson', 160, 200, 110, IVORY, q, align=0); return im


@scene
def full(s, t):
    c = s.cue; P = room(); n = c('next'); r = c('row') - .5; R = {k: np.concatenate([v, np.zeros((2, *v.shape[1:]))]) for k, v in P.items()}; R['col'] = np.vstack([T.COL, [[1, 1, 1]] * 2])
    for i in range(N): u = .15 + .012 * i; R['lit'][i] = out(t, u, u + .4)
    for j in (0, 1): v = ease(t, r + .2 * j, r + 1.4 + .2 * j); i = N + j; R['xz'][i] = place(86)[0] + DX * j, place(86)[1] + DZ; R['y'][i] = -1.6 * (1 - v); R['table'][i] = R['chair'][i] = float(v > .01); R['card'][i] = N if v > .01 else -1
    x, zz = R['xz'][N]; return shoot(R, path(t, (0, (0, 11.8, 14.2), (0, .2, 1.8), 44), (n - 1, (0, 13.0, 15.2), (0, .2, 1.85), 44), (r, (-3.4, 6.6, 10.6), (-4.6, .4, 3.4), 42), (s.dur, (-4.8, 4.2, 9.4), (-6.0, .6, 4.6), 40)), t, amb=(.016, .017, .022))


@scene
def end(s, t):
    c = s.cue; i = z('Md'); m = c('mendelevium'); P = room(); P['lit'][:] = .7; P['lit'][i] = (out(t, m, m + .5) * 1.4 + 1.8 * bump(t, m, m + 1.8, .3)) if t > m else 0; P['card'][i] = i if t > m else N; P['col'] = T.COL.copy(); P['col'][i] = (1., .62, .30); x, zz = HOME[i]; h = s.line(4)[0]; o = s.cue('dinner'); P['chair_z'][0] = -.0; P['xz'][0] = HOME[0]
    P['chair'][0] = 0; k = ease(t, m - .4, m + .3)
    if t >= h - .5: P['lit'][0] = 1.8; X, Z0 = HOME[0]; P['xz'][0] = X + 1.9 + .25 * math.sin(t * .9), Z0; P['rot'][0] = .22 * math.sin(t * 1.3); return shoot(P, path(t, (h - .5, (X + 3.2, 2.2, Z0 + 3.7), (X + 1.9, .95, Z0), 36), (s.dur, (X + 3.6, 3.0, Z0 + 5.0), (X + 2.2, .8, Z0), 38)), t)
    im = shoot(P, path(t, (0, (x - 2.2, 2.6, zz + 3.6), (x - .6, .85, zz), 36), (m, (x + .3, 1.7, zz + 1.9), (x + .02, 1.0, zz - .08), 30), (s.line(2)[0] + 1.5, (x + .2, 1.75, zz + 2.1), (x, 1.0, zz - .08), 31), (o + 1.6, (0, 12.8, 15.0), (0, .2, 1.85), 44), (h, *WIDE)), t); g = Pen(im); q = bump(t, .4, m - .4, .4); g.text('1955', 170, 215, 130, IVORY, q, align=0); return im


@scene
def credit(s, t):
    P = room(); r = np.random.default_rng(3).permutation(N)
    for j, i in enumerate(r): u = 2.6 + j * .052; P['lit'][i] = 1 - ease(t, u, u + .5) if i != 100 else 1.4 - .0 * t
    P['col'] = T.COL.copy(); P['col'][100] = (1., .62, .30); f = 1 - ease(t, s.dur - 1.4, s.dur - .1); im = shoot(P, ((0, 13.2 + .05 * t, 15.0 + .05 * t), (0, .2, .95), 45), t, fade=f); g = Pen(im); a = ease(t, .3, 1.1) * f; g.shade(560, 1360, 50, 230, .6 * a); g.text('The Empty Chairs', W / 2, 150, 92, IVORY, a, sp=3); g.text('Uio & Claude', W / 2, 212, 42, GOLD, a, 'it'); return im
