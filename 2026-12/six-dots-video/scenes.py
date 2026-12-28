"""One function for each shot. Nothing is drawn: it is pressed into the sheet, and the lamp finds it."""
from look import *
R = BASE / 2
def cam(x, y, wide, tilt=16., fov=28.):
    """Looking down on a part of the sheet that is so many millimetres wide, from the reader's side."""
    d = wide / 2 / math.tan(math.radians(fov) / 2 * 1.0) * .5625; a = math.radians(tilt); return dict(eye=(x, y - d * math.sin(a), d * math.cos(a)), to=(x, y, 0.), fov=fov)
def drift(t, a=.35): return a * math.sin(t * .31), a * .7 * math.sin(t * .23 + 1)
def view(x, y, wide, t, tilt=16., **o): dx, dy = drift(t, wide * .004); return cam(x + dx, y + dy, wide, tilt, **o)
def D(points, high=HIGH, k=1.): return [(p[0], p[1], high * k, R * k) for p in points]
def grow(points, t, times, k=1.): return [(p[0], p[1], HIGH * k * u, R * k) for p, t0 in zip(points, times) for u in (punch(t, t0),) if u > 0]
def roman(p, layer, letters, xs, y, size, **o): [p.text(layer, c, x, y, size, **o) for c, x in zip(letters, xs)]

X0 = -width(LAST) / 2
def cold(s, t):
    a = s.c(1) - .4; u = ss(a, a + 3.2, t); v = ss(s.c(1) + 2.0, s.dur, t); el = lerp(70, 10.5, ss(0, 1, u ** .7)); az = 158 + 10 * v
    return dict(rect=(0, 0, 170), **view(lerp(0, -14, v), lerp(-6, -2.5, v), lerp(150, 84, v), t, lerp(10, 34, v)), dots=D(line(LAST, X0, 3)), level=1 - ss(.12, .8, u), el=el, az=az, aper=lerp(2, 6, v))
def title(s, t):
    def m(p): p.text(0, 'Six Dots', 17, -2, 24, .62, .8, wght=700); p.text(0, '六个点', 17.5, -20, 12.5, .5, .6, name='NotoSansSC', wght=600)
    c = [(-57 + 10.5 * (i // 3), 14.5 - 10.5 * (i % 3)) for i in range(6)]; on = [.7 + .38 * i for i in range(6)]; u = t / s.dur
    return dict(rect=(0, 0, 150), **view(0, -4, 140, t, 14), art=art('title', (0, 0, 150), m), dots=grow(c, t, on, 4.6), el=lerp(9, 17, u), az=lerp(172, 118, u))

# ---- things from a workshop
def _awl(c, line, fill, x=0., y=0., ang=0., k=1.):
    c.save(); c.translate(x, -y); c.rotate(ang); c.scale(k, k); p = skia.Path(); p.moveTo(-1.5, 0); p.cubicTo(-1.4, 8, -1.0, 20, 0, 34); p.cubicTo(1.0, 20, 1.4, 8, 1.5, 0); p.close(); c.drawPath(p, fill); c.drawRoundRect(skia.Rect.MakeXYWH(-2.6, -4.6, 5.2, 4.4), .8, .8, fill)
    q = skia.Path(); q.moveTo(-2.6, -5.2); q.cubicTo(-4.2, -10, -7.6, -12, -7.2, -20); q.cubicTo(-7., -28, 7., -28, 7.2, -20); q.cubicTo(7.6, -12, 4.2, -10, 2.6, -5.2); q.close(); c.drawPath(q, fill); c.restore()
STRAP = [(-70, 23), (-40, 17), (-10, 19), (20, 13), (52, 15), (80, 9)]
def _strap(x): xs = [p[0] for p in STRAP]; return float(np.interp(x, xs, cv2.GaussianBlur(np.array([[p[1] for p in STRAP]], 'f4'), (3, 1), .8)[0]))
def workshop(p):
    def strap(c, line, fill): q = skia.Path(); q.moveTo(-90, -_strap(-90)); [q.lineTo(x, -_strap(x)) for x in range(-88, 92, 2)]; b = line(17); b.setStrokeCap(skia.Paint.kButt_Cap); c.drawPath(q, b)
    p.add(0, strap, .42, .7)
    def seams(c, line, fill):
        for o in (-6.4, 6.4):
            for x in np.arange(-80, 84, 3.4): c.drawLine(x, -_strap(x) - o, x + 1.9, -_strap(x + 1.9) - o, line(.75))
    p.add(1, seams, .62, .36)
    def buckle(c, line, fill): c.save(); c.translate(-46, 27); c.rotate(-14); c.drawRoundRect(skia.Rect.MakeXYWH(-12, -9, 24, 18), 4, 4, line(3.2)); c.drawLine(-12, 0, 9, 0, line(2.4)); c.drawCircle(-12, 0, 2.6, fill); c.restore()
    p.add(0, buckle, .6, .9)
    def thread(c, line, fill): [c.drawOval(skia.Rect.MakeXYWH(-9 - r, 24 - r * .62, 2 * r, 1.24 * r), line(.8)) for r in np.arange(4.2, 11.2, 1.25)]; q = skia.Path(); q.moveTo(1.6, 26); q.cubicTo(12, 32, 14, 16, 27, 24); c.drawPath(q, line(.8))
    p.add(0, thread, .42, .4)
    p.add(2, lambda c, line, fill: _awl(c, line, fill, 36, -6, 128, 1.15), .85, 1.3)
def slip(p):
    p.add(0, lambda c, line, fill: c.drawRoundRect(skia.Rect.MakeXYWH(-75, -10, 150, 60), 1, 1, fill), .34, .8)
    def scratch(c, line, fill): q = skia.Path(); q.moveTo(-6, -5.0); q.cubicTo(-1, -6.8, 4, -9, 11.4, -14.6); c.drawPath(q, line(1.1))
    p.add(1, scratch, -.42, .5); p.add(2, lambda c, line, fill: c.drawCircle(12.2, -15.3, 1.25, fill), -1.6, .8); p.add(3, lambda c, line, fill: [c.drawCircle(x, 2.6, .95, fill) for x in (-34, -27, -20, -13)], -.75, .5)
TAPS = [(-66 + 4.9 * i, -8.0 + 3.6 * math.sin(i * .38) + (1.1 if i % 2 else -1.1)) for i in range(28)]
def village(p):
    def house(c, line, x, y, w, h, r, win=1):
        q = skia.Path(); q.moveTo(x, -y); q.lineTo(x, -y - h); q.lineTo(x + w / 2, -y - h - r); q.lineTo(x + w, -y - h); q.lineTo(x + w, -y); q.close(); c.drawPath(q, line(.9)); c.drawLine(x - 1.4, -y - h + 1.0, x + w / 2, -y - h - r - .2, line(.9)); c.drawLine(x + w + 1.4, -y - h + 1.0, x + w / 2, -y - h - r - .2, line(.9)); c.drawRect(skia.Rect.MakeXYWH(x + w * .16, -y - 7.2, 4., 7.2), line(.7)); [c.drawRect(skia.Rect.MakeXYWH(x + w * .58, -y - h * .78 + 7 * j, 3.6, 4.2), line(.7)) for j in range(win)]
    def d(c, line, fill):
        house(c, line, -62, 5, 17, 13, 8); house(c, line, -40, 8, 13, 10, 7); house(c, line, 13, 8, 15, 12, 8); house(c, line, 34, 5, 20, 14, 9); q = skia.Path(); q.moveTo(-18, -8); q.lineTo(-18, -26); q.lineTo(-13.5, -40); q.lineTo(-9, -26); q.lineTo(-9, -8); q.close(); c.drawPath(q, line(.9)); c.drawLine(-13.5, -40, -13.5, -45, line(.8)); c.drawLine(-15.3, -43, -11.7, -43, line(.8)); c.drawPath((lambda k: (k.moveTo(-9, -8), k.lineTo(-9, -19), k.lineTo(5, -19), k.lineTo(5, -8), k)[-1])(skia.Path()), line(.9)); c.drawCircle(-13.5, -23, 1.9, line(.7))
        for x, y in ((62, 7), (-71, 9), (30.5, 9)): c.drawLine(x, -y, x, -y - 6, line(.9)); c.drawCircle(x, -y - 10, 4.6, line(.9))
    p.add(0, d, .46, .36); p.text(0, 'Coupvray', -52, 36, 6.4, .30, .3, name='Garamond', wght=600)
def awl(s, t):
    b = s.c(2) - .35; c_ = s.c(3) - .4
    if t < b: u = ss(0, b, t); return dict(rect=(0, 0, 160), **view(lerp(-22, 15, u), lerp(-13, -11, u), lerp(120, 98, u), t, 22), art=art('shop', (0, 0, 160), workshop), el=lerp(14, 11, u), az=lerp(152, 118, u), aper=4)
    if t < c_: g = s.w(2, 'slips') + .16; k = float(t > g); u = ss(g, g + .10, t); return dict(rect=(0, 8, 90), **view(4, 7, lerp(66, 58, ss(b, c_, t)), t, 28), art=art('slip', (0, 8, 90), slip), amp=(1, u, u, 1), el=11, az=150, aper=6, dim=1 - .34 * k * math.exp(-(t - g) * 1.1))
    a = s.c(3, 1) + .5; u = ss(c_, s.dur, t); return dict(rect=(0, 6, 160), **view(lerp(-14, 4, u), 3.5, lerp(126, 142, u), t, 18), art=art('village', (0, 6, 160), village), dots=grow(TAPS, t, [a + .165 * i for i in range(28)]), el=12, az=lerp(168, 130, u))

HAUY = 'l’histoire'
def _outline(ch, size, x, y):
    """The way of a finger round a letter."""
    f = font('Garamond', 100, wght=600); q = f.getPath(f.textToGlyphs(ch)[0]); m = skia.PathMeasure(q, False); L = m.getLength(); out = []
    for i in range(160): p, _ = m.getPosTan(L * i / 159); out.append((x + p.x() * size / 100, y - p.y() * size / 100))
    return out
@lru_cache(4)
def way(word, size, x, y):
    f = font('Garamond', 100, wght=600); W_ = f.getWidths(f.textToGlyphs(word)); x -= sum(W_) * size / 200; P = []
    for ch, w in zip(word, W_): P += _outline(ch, size, x, y); x += w * size / 100
    return P
def letters(s, t):
    def m(p): p.text(0, HAUY, 0, -5, 33, .85, 1.0, name='Garamond', wght=600)
    def empty(p): p.text(0, 'Cher Louis,', -14, 12, 15, .5, .6, name='Garamond', wght=600)
    b = s.c(3) - .4; f = s.c(1) + 1.8; g = s.c(2) - .2
    if t < b:
        u = ss(0, f, t); v = ss(f, f + 1.5, t) * (1 - ss(g, g + 1.6, t)); P = way(HAUY, 33, 0, -5); k = clamp((t - f) / (g - f)) * 470; i = int(min(k, 1590)); q = P[i]; q0 = P[max(0, i - 6)]; x = lerp(q[0], q0[0], .5); y = lerp(q[1], q0[1], .5)
        return dict(rect=(0, 0, 160), **view(lerp(lerp(-12, 0, u), x * .75 - 4, v), lerp(0, 2, v), lerp(142, 88, v), t, lerp(16, 22, v)), art=art('hauy', (0, 0, 160), m), el=lerp(12, 14, u), az=lerp(165, 135, u), pool=(x, y, 9, 10) if v > 0 else None, poolk=(.45, .30, v), aper=4)
    u = ss(b, s.dur, t); return dict(rect=(0, 0, 130), **view(lerp(-14, 4, u), lerp(12, -6, u), 104, t, 18), art=art('cher', (0, 0, 130), empty), el=11, az=lerp(150, 128, u))

def table(p):
    """Barbier's square of letters."""
    for r, row in enumerate(GRID): roman(p, 0, row, [-52 + 11 * i for i in range(5)], 21 - 11.5 * r, 9, high=.42, bevel=.42, name='Garamond', wght=600)
    p.add(1, lambda c, line, fill: c.drawRoundRect(skia.Rect.MakeXYWH(-57, 5.6, 54, 11), 2, 2, line(.8)), .4, .36); p.add(2, lambda c, line, fill: c.drawCircle(-41, 11.2, 5.9, line(1.)), .5, .4)
NOTE = 'maintenantnouspouvonsecrire'                                 # "now we can write", in Barbier's dots
def twelve(s, t):
    b = s.c(3) - .4; z = s.c(4) - .4; g = s.c(2, 1) - .1; K = 2.2
    if t < b:
        q = barbier_at('q', 26, 13, K); on = [g + .35 + .17 * i for i in range(4)] + [g + 1.3 + .17 * i for i in range(2)]; rw, pl = ss(g, g + .4, t), ss(g + 1.1, g + 1.5, t); u = ss(s.c(1), s.c(2), t); early = [(p[0], p[1]) for j, ch in enumerate('barbier') for p in barbier_at(ch, 5 + 8.4 * j, 14, 1.15)]; e = 1 - ss(s.c(2) - .6, s.c(2), t); first = [s.c(0, 1) + .4 + .045 * i for i in range(len(early))]
        dots = grow(q, t, on, K) if t > g else [(x, y, h * e, r) for x, y, h, r in grow(early, t, first, 1.15)]
        return dict(rect=(0, 0, 150), **view(2, -7.5, lerp(144, 138, u), t, 14), art=art('grid', (0, 0, 150), table), amp=(1, rw, pl, 0), dots=dots, el=13, az=lerp(160, 128, u))
    if t < z:
        P, on = [], []; w = (z - b - 1.4) / len(NOTE)
        for i, ch in enumerate(NOTE): c = barbier_at(ch, -62 + 9.2 * (i % 14), 24 - 20 * (i // 14)); P += c; on += [b + .2 + w * i + .035 * j for j in range(len(c))]
        i = clamp((t - b - .2) / w, 0, len(NOTE) - 1); return dict(rect=(0, 0, 150), **view(0, 4, 138, t, 20), dots=grow(P, t, on), el=11, az=150, pool=(-62 + 9.2 * (i % 14) + 1, 19 - 20 * (int(i) // 14), 46, 38), poolk=(.9, .55, 1))
    q = barbier_at('z', -1.2, 5.4); on = [s.c(4) + .5 + .12 * i for i in range(10)]; h = s.c(4, 1) - .1; v = ss(h, h + .9, t); y = .7 + 3.6 * math.sin((t - h) * 1.5) * v; return dict(rect=(0, 0, 60), **view(0, -.8, lerp(40, 34, v), t, 20), dots=grow(q, t, on), el=14, az=140, pool=(0, y, 4.3, 4.6), poolk=(.22, .22, v), aper=5)

BIG = 7.
def cell(cx, cy, k): return [(cx + (PITCH * k) * (i // 3 - .5), cy + PITCH * k * (1 - i % 3)) for i in range(6)]
def six(s, t):
    a = s.c(1, 1) - .15; u = ss(0, a, t); z = barbier_at('z', -1.2, 5.4)
    if t < a: n = ss(s.c(1), a, t); return dict(rect=(0, 0, 60), **view(0, -.8, lerp(34, 27, u), t, 20), dots=[(x, lerp(y, y, n), HIGH * (1 - n if y < -.9 or False else 1), R) for x, y in z], el=lerp(14, 10, u), az=lerp(140, 165, u), aper=5, pool=(0, .7, lerp(20, 4.3, n), lerp(20, 4.6, n)), poolk=(.3, .3, n))
    on = [a + .25 + .24 * i for i in range(6)]; v = ss(a, s.dur, t); return dict(rect=(0, 0, 100), **view(0, -9.5, lerp(98, 88, v), t, 22), dots=grow(cell(0, 0, BIG), t, on, BIG * .62), el=lerp(9, 16, v), az=lerp(178, 122, v), aper=6)

# ---- the alphabet
KX = [-56 + 12.4 * i for i in range(10)]; KY = (26., 5., -16.); KK = 1.55
def rows():
    A = [(c, KX[i] - PITCH * KK / 2, KY[r]) for r, row in enumerate(('abcdefghij', 'klmnopqrst', 'uvxyz')) for i, c in enumerate(row)]; return A
def key(p): roman(p, 0, 'abcdefghij', KX, KY[0] - 14.2, 6.6); roman(p, 1, 'klmnopqrst', KX, KY[1] - 14.2, 6.6); roman(p, 2, 'uvxyz', KX, KY[2] - 14.2, 6.6); p.text(3, 'w', KX[8], KY[2] - 14.2, 6.6)
def when(s):
    """The moment at which each letter comes up."""
    w = s.w; T = dict(a=w(0, 'a'), b=w(0, 'b'), c=w(0, 'c')); d0, d1 = w(1, 'd'), w(1, 'j') + .1; T.update({c: d0 + (d1 - d0) * i / 6 for i, c in enumerate('defghij')}); k0, l0, e = w(2, 'becomes'), w(2, 'becomes', 1), s.c(3) - .9; T.update(k=k0, l=l0); T.update({c: l0 + .9 + (e - l0 - 1.0) * i / 8 for i, c in enumerate('mnopqrst')}); u0, v0 = w(3, 'becomes'), w(3, 'becomes', 1); T.update(u=u0, v=v0, x=v0 + 1., y=v0 + 1.5, z=v0 + 2.); T['w'] = s.c(4, 1) - .1; return T
def learn(s, t):
    T_ = when(s); dots = []; rise = lambda x: ss(x, x + .5, t); trick = s.c(2) - .3; add = s.w(2, 'add')
    for c, x, y in rows():
        base = next((o for n, o in zip('klmnopqrstuvxyz', 'abcdefghijabcde') if n == c), None); t0 = T_[c] - .15; old = places(CODE[base] if base else CODE[c], x, y, KK); new = [p for p in places(CODE[c], x, y, KK) if p not in old]
        if base: st = (add - 1.1 if c in 'klmnopqrst' else s.c(3) - .7) + .05 * KX.index(x + PITCH * KK / 2); dots += grow(old, t, [st] * len(old), KK); dots += grow(new, t, [t0 + .12 * i for i in range(len(new))], KK)
        else: dots += grow(old, t, [t0 + .09 * i for i in range(len(old))], KK)
    dots += grow(places(CODE['w'], KX[8] - PITCH * KK / 2, KY[2], KK), t, [T_['w'] + .1 * i for i in range(4)], KK); amp = (rise(T_['a']), rise(T_['k']), rise(T_['u']), rise(T_['w']))
    f = [(0, KX[0] + 10, 18, 64), (T_['d'], KX[2], 18, 74), (T_['j'] + .6, 0, 14, 128), (trick, 0, 12, 134), (T_['k'] - .4, KX[1], 9, 78), (T_['l'] + .8, KX[2] + 6, 8, 88), (T_['t'], 0, 6, 134), (s.c(3), KX[2], -9, 104), (T_['z'] + .6, 0, 2, 140), (T_['w'] - .8, KX[7], -8, 100), (s.dur, KX[7], -8, 96)]
    f = [q for i, q in enumerate(f) if i == 0 or q[0] > f[i - 1][0]]; x, y, w = keys(t, *[(a, (b, c, d)) for a, b, c, d in f]); return dict(rect=(0, 0, 160), **view(x, y - .06 * w, w, t, 16), art=art('key', (0, 0, 160), key), amp=amp, dots=dots, el=13.5, az=lerp(158, 128, t / s.dur), aper=3)

def tried(p): roman(p, 0, 'j', [-22.6], -19, 9); roman(p, 1, 't', [-22.6], -19, 9); roman(p, 2, 'h', [1.8], -19, 9); roman(p, 3, 'e', [26.2], -19, 9)
def lit_(p): roman(p, 0, 'light', [-48.8 + 24.8 * i for i in range(5)], -23.5, 11)
def attempt(s, t):
    b = s.c(3) - .4; K = 4.; X = lambda i, n: (i - (n - 1) / 2) * CELL * K - PITCH * K / 2
    if t < b:
        j = places(CODE['j'], X(0, 3), 12, K); on = [.3 + .1 * i for i in range(3)]; more = s.w(0, 'more') - .1; d = grow(j, t, on, K * .8) + grow([places('3', X(0, 3), 12, K)[0]], t, [more], K * .8) + grow(places(CODE['h'], X(1, 3), 12, K), t, [s.w(1, 'h') - .1 + .1 * i for i in range(3)], K * .8) + grow(places(CODE['e'], X(2, 3), 12, K), t, [s.w(1, 'e') - .1 + .1 * i for i in range(2)], K * .8)
        q = ss(s.w(0, 't') - .1, s.w(0, 't') + .3, t); r = lambda a: ss(a, a + .4, t); return dict(rect=(0, 0, 120), **view(0, -7, lerp(108, 102, ss(0, b, t)), t, 20), art=art('tried', (0, 0, 120), tried), amp=(r(s.w(0, 'j')) * (1 - q), q, r(s.w(1, 'h')), r(s.w(1, 'e'))), dots=d, el=13, az=lerp(150, 132, t / b))
    P = [(p, i) for i, ch in enumerate('light') for p in places(CODE[ch], X(i, 5), 11, K)]; d = grow([p for p, _ in P], t, [s.c(3) + .4 + .16 * i for _, i in P], K * .8); say = s.c(4); h = s.e(3) + .9; i = clamp((t - h) / max(say - .9 - h, .1)) * 4; i = int(i) + ss(.72, 1., i - int(i)); v = ss(h - .5, h + .2, t) * (1 - ss(say - .7, say - .1, t))
    return dict(rect=(0, 0, 150), **view(0, -8.5, 144, t, 18), art=art('light', (0, 0, 150), lit_), amp=(ss(say + .05, say + .5, t), 0, 0, 0), dots=d, el=13, az=lerp(160, 126, ss(b, s.dur, t)), pool=((i - 2) * CELL * K, 2, 15, 22), poolk=(.5, .42, v))


PAGE = ['they take notes', 'they keep secrets', 'they write down music', 'and nobody else here', 'can read a word of it']
POEM = ['la cigale, ayant chanté', "tout l'été,", 'se trouva fort dépourvue', 'quand la bise fut venue.']
def page(L, x, y, gap=LINE): return [(a, b, n, i) for n, tx in enumerate(L) for a, b, i in line(tx, x, y - gap * n)]
def order(c_): f = font('Garamond', 100, wght=500); c_.save(); c_.translate(-49, -8); c_.rotate(-2.5); c_.scale(.125, .125); c_.drawString('Les points', 0, 0, f, skia.Paint(AntiAlias=True, Color=skia.ColorWHITE)); c_.drawString('sont interdits.', 0, 105, f, skia.Paint(AntiAlias=True, Color=skia.ColorWHITE)); p = skia.Paint(AntiAlias=True, Color=skia.ColorWHITE, Style=skia.Paint.kStroke_Style, StrokeWidth=5, StrokeCap=skia.Paint.kRound_Cap); q = skia.Path(); q.moveTo(330, 190); q.cubicTo(420, 130, 380, 270, 470, 190); q.cubicTo(540, 130, 520, 240, 640, 178); c_.drawPath(q, p); c_.restore()
def dates(p): p.text(0, '1809', -38, -4, 24, .7, .8, name='Garamond', wght=600); p.text(0, '1852', 38, -4, 24, .7, .8, name='Garamond', wght=600); p.add(0, lambda c, line, fill: c.drawLine(-7, -3.6, 7, -3.6, line(1.6)), .6, .7)
def no(s, t):
    a, b, c_, d, e = s.c(1) - .3, s.c(2) - .4, s.c(4) - .3, s.c(5) - .4, s.c(6) - .4
    if t < b:                                                      # the page of a pupil; and the same page for those who can see
        P = page(PAGE, -64, 28); on = [.2 + .013 * k for k in range(len(P))]; u = ss(0, a, t); h = ss(s.w(1, 'have') - .2, s.w(1, 'have') + 1.8, t); return dict(rect=(0, 0, 160), **view(lerp(-14, 2, u), 0, lerp(112, 142, ss(0, b, t)), t, 18), dots=grow(P, t, on), el=lerp(10, 60, h), az=lerp(164, 140, u), level=ss(.15, .9, h))
    if t < c_:                                                     # an order, in ink
        g = s.c(3) + .3; h = ss(g, g + 2.2, t); wr = ss(s.c(2) + 1.8, s.c(2) + 3.2, t); return dict(rect=(0, 0, 130), **view(0, -2, 114, t, 16), art=art('order', (0, 0, 130), lambda p: p.write(order)), ink=.92 * wr * (1 - .93 * h), el=lerp(60, 9, h), az=150, level=.92 * (1 - ss(.1, .8, h)))
    if t < d: P = page(['we go on'], -width('we go on') / 2, 6); return dict(rect=(0, 0, 130), **view(0, -2, lerp(96, 86, ss(c_, d, t)), t, 22), art=art('order', (0, 0, 130), lambda p: p.write(order)), ink=.10, hours=LAMP, dots=grow(P, t, [s.c(4) + .15 + .085 * i for i in range(len(P))]), el=9.5, az=150)
    if t < e:                                                      # one writes, the other one reads
        P = page(POEM, -72, 23, 12.); w0, r0 = s.w(5, 'took') - .2, s.w(5, 'read') - .3; on = np.linspace(w0, s.c(5, 2) - .2, len(P)); r1 = e - .6; u = clamp((t - r0) / (r1 - r0)); q = u * (len(POEM) - .02); n = int(q); x = -72 + (q - n) * width(POEM[n]); v = ss(r0 - .4, r0 + .2, t); return dict(rect=(0, 0, 170), **view(0, -4, 164, t, 18), dots=grow(P, t, on), hours=EVENING, el=11, az=lerp(155, 135, ss(d, e, t)), pool=(x, 20.6 - 12 * n, 17, 10), poolk=(.6, .45, v))
    g = s.c(6, 1) - .2; u = ss(e, s.dur, t); P = line('1854', -width('11854') / 2 + 1, -13.5, 1.6); v = ss(g, g + 1.4, t); return dict(rect=(0, 0, 150), **view(0, -5, lerp(146, 138, u), t, 16), art=art('dates', (0, 0, 150), dates), hours=EVENING, dots=grow([(p[0] - 4, p[1]) for p in P], t, [g + .7 + .10 * i for i in range(len(P))], 1.6), el=lerp(9, 14, v), az=lerp(172, 132, u), dim=lerp(.80, 1.04, v))

def pack(p):
    def box(c, line, fill): c.drawRoundRect(skia.Rect.MakeXYWH(-58, -26, 116, 46), 1.5, 1.5, fill)
    p.add(0, box, .42, 1.); p.add(1, lambda c, line, fill: c.drawRoundRect(skia.Rect.MakeXYWH(-52, -20.5, 9, 35), 1, 1, fill), .30, .5); p.text(1, 'ibuprofen', 2, 7.4, 14, .30, .4, wght=700)
def lift(p):
    for i, x in enumerate((-46, 0, 46)): p.add(0, lambda c, line, fill, x=x: c.drawCircle(x, -2, 17.5, fill), .55, 1.6); p.add(1, lambda c, line, fill, x=x: c.drawCircle(x, -2, 20.4, line(1.)), .4, .45); p.text(2, '123'[i], x - 6.3, -4.6, 19, .5, .6, wght=700)
def nihao(p): p.text(0, '你', -33, -2, 40, .7, .9, name='NotoSerifSC' if False else 'NotoSansSC', wght=500); p.text(0, '好', 33, -2, 40, .7, .9, name='NotoSansSC', wght=500); [p.text(1, a, x, -26.8, 5.2, .32, .35) for a, x in (('n', -39.1), ('i', -26.7), ('h', 26.9), ('ao', 39.3))]
def display(p): p.add(0, lambda c, line, fill: c.drawRoundRect(skia.Rect.MakeXYWH(-68, -13, 136, 21), 3, 3, line(1.4)), .6, .6); p.add(1, lambda c, line, fill: [c.drawCircle(-62.2 + CELL * i + PITCH * a, -(6 - PITCH * b) + 1.0, .98, fill) for i in range(20) for a in (0, 1) for b in (0, 1, 2)], -.10, .3)
SHELF = ['it was the best of ti', 'mes, it was the worst', ' of times, it was the', ' age of wisdom, it wa', 's the age of foolishn']                 # Charles Dickens, 1859, twenty letters at a time
def now(s, t):
    a, b, c_, d = s.c(0, 0) + (s.w(0, 'buttons') - .5 - s.c(0, 0)), s.c(1) - .5, s.c(2) - .4, s.c(3) - .4
    if t < a: u = ss(0, a, t); P = line('ibuprofen', -40, -4.6, 1.0); return dict(rect=(0, 0, 150), **view(0, 0, lerp(126, 110, u), t, 20), art=art('pack', (0, 0, 150), pack), dots=[(x, y, HIGH + .40, R) for x, y, _ in P], el=13, az=lerp(158, 138, u))
    if t < b: u = ss(a, b, t); P = [(p[0], p[1]) for i, x in enumerate((-46, 0, 46)) for p in line('123'[i], x + 1.2, 1.4, 1.25)]; return dict(rect=(0, 0, 150), **view(0, -2, lerp(136, 122, u), t, 18), art=art('lift', (0, 0, 150), lift), dots=[(x, y, .55 + HIGH * 1.25, R * 1.25) for x, y in P], el=14, az=lerp(142, 126, u))
    if t < c_: k = 2.; g = s.w(1, 'ni') - .2; Q = [(p, i) for i, (n, c) in enumerate(CHINESE) for p in places(c, (-41.4, -29, 0, 24.6, 37.0)[i], -8.0, k)]; u = ss(b, c_, t); y = ss(s.w(1, 'know'), s.w(1, 'know') + .8, t); return dict(rect=(0, 0, 150), **view(0, -4, lerp(140, 128, u), t, 16), art=art('nihao', (0, 0, 150), nihao), amp=(1, ss(s.c(1, 1) + .1, s.c(1, 1) + .7, t), 0, 0), dots=grow([p for p, _ in Q], t, [g + .16 * i for _, i in Q], k), el=13, az=lerp(152, 130, u), pool=(-33, -12, 22, 14), poolk=(.6, .5, y))
    if t < d:
        u = (t - c_) / (d - c_); q = u * len(SHELF); n = min(int(q), len(SHELF) - 1); f = min((q - n) * (d - c_) / len(SHELF) / .22, 1.); A = [(p[0], p[1]) for p in line(SHELF[n][:20], -62.2, 6)]; B = [(p[0], p[1]) for p in line(SHELF[n - 1][:20], -62.2, 6)] if n else []; A_, B_ = set(A), set(B); return dict(rect=(0, 0, 150), **view(lerp(-14, 14, u), -1, 92, t, 26), art=art('display', (0, 0, 150), display), dots=[(x, y, HIGH * (1 if (x, y) in A_ and (x, y) in B_ else f if (x, y) in A_ else 1 - f), R) for x, y in A_ | B_], el=13, az=150, pool=(-62 + 124 * clamp((q - n) * 1.1), 2.5, 15, 12), poolk=(.6, .5, 1.), aper=5)
    u = ss(d, s.dur, t); P = page(PAGE[1:5], -52, 16); return dict(hours=EVENING, rect=(0, 0, 150), **view(lerp(6, -4, u), -2, lerp(104, 88, u), t, 30), dots=D(P), el=9.5, az=lerp(140, 166, u), pool=(lerp(20, -22, u), 2, 44, 26), poolk=(.8, .45, 1.), aper=7)

# ---- the sheet from the beginning, whole
SHEET = (-88., 88., -46., 46.); LY = -17.; kx = [-55.8 + 12.4 * i for i in range(10)]
def sheet_key():
    P = []
    for r, row in enumerate(('abcdefghij', 'klmnopqrst', 'uvxyz')): P += [(a, b) for i, ch in enumerate(row) for a, b in places(CODE[ch], kx[i] - PITCH / 2, (34., 19., 4.)[r])]
    return P
def foot(p): [roman(p, 0, row, kx, y - 10., 4.2, high=.26, bevel=.28) for row, y in (('abcdefghij', 34.), ('klmnopqrst', 19.), ('uvxyz', 4.))]
def whole(u): return dict(rect=(0, 0, 200), sheet=SHEET, art=art('foot', (0, 0, 200), foot), dots=D(line(LAST, X0, LY)) + D(sheet_key()))
def fault(s, t):
    a = s.c(1) - .5
    if t < a: u = ss(0, a, t); x = lerp(-30, 26, u); return dict(rect=(0, 0, 130), **view(0, -2, 104, t, 18), dots=(), el=11, az=150, pool=(x, 4 + 3 * math.sin(t * .8), 21, 17), poolk=(.7, .40, 1.))
    u = ss(a, a + 5.5, t); return dict(whole(0), **view(0, lerp(LY + 4, -9.5, u), lerp(104, 212, u), t, lerp(20, 9, u)), el=lerp(10, 13, u), az=lerp(162, 142, u), aper=3)
OUT = 28.6                                                           # the lamp goes out so many seconds into the last shot
def last(s, t):
    r0, r1 = 3.5, 21.0; u = clamp((t - r0) / (r1 - r0)); x = lerp(X0 - 3, -X0 + 3, u); v = ss(1.4, 3.2, t) * (1 - ss(r1 + .4, r1 + 2.2, t)); near = ss(.4, 4., t) * (1 - ss(r1, r1 + 2.6, t)); gone = ss(OUT, OUT + .10, t); h = ss(0, 4., t); return dict(whole(0), hours=tuple(mixv(a, b, h) for a, b in zip(NOON, LAMP)), **view(0, lerp(-9.5, -4.0, near), lerp(212, 180, near), t, 9), el=lerp(13, 11, near), az=142, pool=(x, LY - 2, 15, 11), poolk=(.8, .60, v), dim=max(1 - gone, .0), aper=3)
SCENES = dict(cold=cold, title=title, awl=awl, letters=letters, twelve=twelve, six=six, learn=learn, no=no, now=now, fault=fault, last=last); SCENES['try'] = attempt
HOURS = dict(cold=NOON, title=NOON, awl=LAMP, letters=SCHOOL, twelve=SCHOOL, six=EVENING, learn=OFFICE, no=SCHOOL, now=MODERN, fault=NOON, last=LAMP); HOURS['try'] = OFFICE
def picture(t):
    s = at(t); k = SCENES[s.id](s, t - s.start); k.setdefault('hours', HOURS[s.id]); return caption(shoot(time=t, fade=ss(0, 1., t), **k), t)
