"""Cut paper, puppets, the desk and the book. Everything here is drawn on the Stage in the global G."""
import functools, math
import numpy as np, skia
from stage import *
G = None                                    # the Stage, set by film.py
INK, CREAM, RED, GOLD, TEAL, NAVY, PINK, LEAF, SKY, PLUM = '#22283a', '#f7ecd6', '#e2513a', '#f3b43a', '#1f8a86', '#26375c', '#f3a493', '#7aac45', '#8fc3d6', '#7a4468'
SKIN = '#f0c39c'


# ---- drawing on paper: units are 1/100 of a world unit, y down
@functools.lru_cache(None)
def face(f):
    if f == 'zhb':
        t = skia.Typeface.MakeFromFile(str(HERE / 'build/fonts/NotoSansSC.ttf')); a = skia.FontArguments(); a.setVariationDesignPosition(skia.FontArguments.VariationPosition(skia.FontArguments.VariationPosition.Coordinates([skia.FontArguments.VariationPosition.Coordinate(int.from_bytes(b'wght', 'big'), 560)]))); return t.makeClone(a)
    if f == 'cap':
        t = skia.Typeface.MakeFromFile(str(HERE / 'build/fonts/Figtree.ttf')); a = skia.FontArguments(); a.setVariationDesignPosition(skia.FontArguments.VariationPosition(skia.FontArguments.VariationPosition.Coordinates([skia.FontArguments.VariationPosition.Coordinate(int.from_bytes(b'wght', 'big'), 600)]))); return t.makeClone(a)
    t = skia.Typeface.MakeFromFile(str(HERE / 'build/fonts' / {'big': 'BowlbyOne.ttf', 'slab': 'Zilla-SemiBold.ttf', 'ital': 'Zilla-Italic.ttf', 'zh': 'KuaiLe.ttf'}[f])); assert t, f; return t
@functools.lru_cache(None)
def font(f, z): q = skia.Font(face(f), z); q.setSubpixel(True); q.setEdging(skia.Font.Edging.kAntiAlias); return q
def tw(s, z, f='slab'): return font(f, z).measureText(s)
def col(h, a=1.): r, g, b = rgb(h); return skia.Color4f(r, g, b, a)
def fill(h, a=1.): return skia.Paint(AntiAlias=True, Color4f=col(h, a))
def pen(h, w, a=1.): return skia.Paint(AntiAlias=True, Color4f=col(h, a), Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join)
def text(c, s, x, y, z, h=INK, f='slab', al='c', maxw=None):
    if maxw: z = min(z, z * maxw / max(1, tw(s, z, f)))
    w = tw(s, z, f); c.drawString(s, x - {'l': 0, 'c': w / 2, 'r': w}[al], y, font(f, z), fill(h))
def rr(c, x, y, w, h, r, p): c.drawRoundRect(skia.Rect.MakeXYWH(x, y, w, h), r, r, p)
def oval(c, x, y, rx, ry, p): c.drawOval(skia.Rect.MakeLTRB(x - rx, y - ry, x + rx, y + ry), p)
def path(*pts, close=True, smooth=False):
    p = skia.Path()
    if smooth:
        n = len(pts); g = lambda i: pts[i % n] if close else pts[min(max(i, 0), n - 1)]; p.moveTo(*pts[0])
        for i in range(n if close else n - 1):
            a, b, c_, d = g(i - 1), g(i), g(i + 1), g(i + 2); p.cubicTo(b[0] + (c_[0] - a[0]) / 6, b[1] + (c_[1] - a[1]) / 6, c_[0] - (d[0] - b[0]) / 6, c_[1] - (d[1] - b[1]) / 6, *c_)
    else:
        p.moveTo(*pts[0]); [p.lineTo(*q) for q in pts[1:]]
    if close: p.close()
    return p
def greek(c, x, y, w, n, h=INK, a=.16, gap=26, z=9, seed=1):
    """Lines that only look like text."""
    r = np.random.default_rng(seed)
    for i in range(n):
        q = x; end = x + w * (r.uniform(.45, .8) if i % 6 == 5 or i == n - 1 else 1)
        while q < end - 20: l = min(r.uniform(18, 70), end - q); rr(c, q, y + i * gap, l, z, z / 2, fill(h, a)); q += l + 11


# ---- cards
def card(key, w, h, draw, M, **k):
    s = G.tex(key, w, h, draw); G.card(s, M, **k); return s
def stand(x, z, o=1., yaw=0., lean=0., y=0.): return T(x, PAGE + .03 + y, z) @ R('y', yaw) @ R('x', -(90 - (90 + lean) * o))
def plate(key, w, h, h1, M, r=18, edge=None, **k):
    def d(c):
        rr(c, 0, 0, w * 100, h * 100, r, fill(edge or h1))
        if edge: rr(c, 9, 9, w * 100 - 18, h * 100 - 18, r * .7, fill(h1))
    return card(('plate', key, w, h, h1, edge), w, h, d, M, **k)
def label(s, M, h=CREAM, ink=INK, z=60, f='slab', zh=None, pad=26, edge=None, **k):
    """A strip of card with a word on it, and the Chinese under it when given."""
    zz = z * .72; w = (max(tw(s, z, f), tw(zh, zz, 'zh') if zh else 0) + 2 * pad) / 100; hh = (z * 1.32 + (zz * 1.22 if zh else 0) + pad * .35) / 100
    def d(c):
        rr(c, 0, 0, w * 100, hh * 100, 12, fill(edge or h))
        if edge: rr(c, 6, 6, w * 100 - 12, hh * 100 - 12, 9, fill(h))
        text(c, s, w * 50, z * 1.0 + pad * .12, z, ink, f)
        if zh: text(c, zh, w * 50, z * 1.0 + zz * 1.18 + pad * .12, zz, ink, 'zh')
    return card(('label', s, zh, h, ink, z, f, edge), w, hh, d, M, **k)
def letter(ch, M, z=500, h=RED, f='big', side=None, **k):
    w = tw(ch, z, f) / 100 + .3; hh = z * (.86 if f == 'big' else 1.) / 100 + .3
    def d(c):
        x, y = 15, hh * 100 - 15 - (0 if f == 'big' else z * .12)
        c.drawString(ch, x, y, font(f, z), pen(side or CREAM, 26)); c.drawString(ch, x, y, font(f, z), fill(h))
    return card(('letter', ch, z, h, f, side), w, hh, d, M, **k)
def bubble(s, M, h='#fffaf0', ink=INK, z=80, f='big', tail=-1, zh=None, **k):
    w = max(1.7, tw(s, z, f) / 100 + .8); hh = z * 1.5 / 100 + (.5 if zh else .15)
    def d(c):
        rr(c, 4, 4, w * 100 - 8, hh * 100 - 8, 46, fill(h)); x = w * 50 + tail * w * 22; c.drawPath(path((x - 22, hh * 100 - 12), (x + 22, hh * 100 - 12), (x + tail * 34, hh * 100 + 42)), fill(h)); text(c, s, w * 50, z * 1.12, z, ink, f)
        if zh: text(c, zh, w * 50, z * 1.12 + 48, 42, ink, 'zh')
    return card(('bubble', s, zh, h, ink, z, tail), w, hh + .5, d, M, **k)
def stamp(s, zh, x, y, z, t, h=RED, tilt=-9., scale=1.):
    """A rubber stamp comes down on a card standing at x, z: t is seconds after it lands."""
    if t < -.35: return
    k = 1 + .9 * max(0, -t / .35) ** 1.5; w = tw(s, 92, 'big') / 100 + 1.0; f = max(0, -t / .35)
    def d(c):
        rr(c, 12, 12, w * 100 - 24, 186, 20, pen(h, 13)); rr(c, 32, 32, w * 100 - 64, 146, 12, pen(h, 4)); text(c, s, w * 50, 112, 92, h, 'big'); text(c, zh, w * 50, 162, 44, h, 'zh')
    def back(c): rr(c, 0, 0, w * 100 + 30, 240, 14, fill('#fff8e8'))
    M = T(x, PAGE + y, z) @ R('x', -14) @ R('z', tilt + 1.5 * math.exp(-9 * max(t, 0)) * math.sin(40 * t)) @ S(scale)
    card(('sback', s), w + .3, 2.4, back, M @ T(0, 0, -.06), ay=.5); card(('stamp', s, h), w, 2.1, d, M @ T(0, 2.2 * f, 3.2 * f) @ S(k), ay=.5, thick=.01)


# ---- puppets
LOOK = {
    'you': dict(skin='#f8c84c', shirt='#f8c84c', hair=None, ink=NAVY),
    'ruch': dict(skin='#efc6a4', shirt='#6d6a5e', hair=('side', '#77706a'), tie=RED, glasses=True),
    'zim': dict(skin='#e9b98e', shirt='#2b2b33', hair=('swept', '#2a2320'), beard='#2a2320', roll=True),
    'zimold': dict(skin='#e9b98e', shirt='#2b2b33', hair=('swept', '#3a3230'), beard='#4a403c', roll=True),
    'boy': dict(skin='#e9b98e', shirt='#c8553d', hair=('mop', '#2a2320')),
    'stan': dict(skin='#f0c8a6', shirt='#3f6e8c', hair=('mop', '#4b3527'), glasses=True),
    'gerrig': dict(skin='#f0c8a6', shirt='#547a5b', hair=('short', '#8a6f55'), tie=GOLD),
    'george': dict(skin='#ecb48a', shirt='#26375c', hair=('wig', '#e9e4d8'), cravat=True),
    'p1': dict(skin='#f0c39c', shirt=TEAL, hair=('bob', '#7a3b22')), 'p2': dict(skin='#c98f63', shirt='#c8553d', hair=('short', '#241c18')),
    'p3': dict(skin='#f3cfb2', shirt='#7a4468', hair=('side', '#c99a4a')), 'p4': dict(skin='#8d5b3c', shirt=GOLD, hair=('bun', '#1f1815')), 'p5': dict(skin='#efc6a4', shirt='#5b7b9a', hair=('bald', '#9a9488'), glasses=True),
    'm1': dict(skin='#e9b98e', shirt='#547a5b', hair=('short', '#3b2a20')), 'm2': dict(skin='#f3cfb2', shirt='#8a5a3c', hair=('side', '#b5792f')),
    'guard': dict(skin='#8b93a3', shirt='#5d6472', hair=('cap', '#3b414d'), blank=True, shades=True), 'prisoner': dict(skin='#aeb4bf', shirt='#cfd3d8', hair=None, blank=True, number=True),
}
def _head(c, who, eyes, brow, mouth):
    L = LOOK[who]; ink = L.get('ink', INK); hr = L.get('hair'); k, hc = hr or (None, None); X = 110
    if k == 'bob': rr(c, 18, 30, 184, 190, 80, fill(hc))
    if k == 'bun': oval(c, X, 24, 36, 30, fill(hc))
    if k == 'wig': rr(c, 14, 56, 192, 140, 46, fill(hc)); [oval(c, x, y, 26, 24, fill(mixc(hc, '#000000', .06 * (i % 2)))) for i, (x, y) in enumerate(((30, 120), (190, 120), (28, 160), (192, 160)))]
    oval(c, X, 122, 74, 84, fill(L['skin']))
    if who != 'you' and k != 'wig': oval(c, X - 74, 128, 13, 18, fill(mixc(L['skin'], '#a0522d', .18))); oval(c, X + 74, 128, 13, 18, fill(mixc(L['skin'], '#a0522d', .18)))
    if L.get('beard'): c.drawPath(path((64, 158), (156, 158), (142, 196), (110, 214), (78, 196), smooth=True), fill(L['beard'])); oval(c, X, 170, 28, 12, fill(L['skin']))
    if k == 'side': c.drawPath(path((36, 118), (40, 58), (90, 30), (160, 36), (186, 84), (184, 118), (166, 84), (120, 70), (66, 84), (48, 118)), fill(hc))
    if k == 'short': c.drawPath(path((36, 112), (42, 56), (110, 26), (178, 56), (184, 112), (168, 78), (110, 66), (52, 78)), fill(hc))
    if k == 'swept': c.drawPath(path((34, 126), (32, 66), (84, 22), (160, 26), (192, 74), (186, 126), (170, 86), (130, 56), (74, 74), (50, 98), smooth=True), fill(hc))
    if k == 'mop': c.drawPath(path((32, 112), (36, 52), (110, 20), (184, 52), (188, 112), (166, 96), (148, 104), (128, 90), (108, 104), (88, 90), (66, 106), (52, 96), smooth=True), fill(hc))
    if k in ('bob', 'bun'): c.drawPath(path((34, 116), (40, 56), (110, 30), (180, 56), (186, 116), (150, 72), (90, 74)), fill(hc))
    if k == 'wig': c.drawPath(path((36, 104), (46, 50), (110, 28), (174, 50), (184, 104), (150, 66), (110, 58), (70, 66)), fill(hc))
    if k == 'bald': c.drawPath(path((34, 122), (30, 96), (46, 86), (48, 122)), fill(hc)); c.drawPath(path((186, 122), (190, 96), (174, 86), (172, 122)), fill(hc))
    if k == 'cap': rr(c, 30, 34, 160, 56, 24, fill(hc)); rr(c, 24, 78, 172, 18, 8, fill('#2c313b'))
    if L.get('shades'): rr(c, 52, 104, 50, 28, 9, fill('#23272f')); rr(c, 118, 104, 50, 28, 9, fill('#23272f')); c.drawLine(98, 114, 122, 114, pen('#23272f', 7))
    if L.get('blank'): return
    dx = {'l': -9, 'r': 9}.get(eyes, 0); ys = 122
    for x in (82, 138):
        if eyes == 'shut': c.drawPath(path((x - 13, ys), (x, ys + 7), (x + 13, ys), close=False, smooth=True), pen(ink, 6))
        elif eyes == 'wide': oval(c, x, ys, 17, 19, fill('#fffaf0')); oval(c, x + dx, ys, 8, 9, fill(ink))
        else: oval(c, x + dx, ys, 8.5, 10.5, fill(ink))
        q = (5 if x < X else -5) * brow; c.drawLine(x - 16, ys - 28 - brow * 5 + q, x + 16, ys - 28 - brow * 5 - q, pen(ink if who == 'you' else mixc(hc or ink, '#000000', .25), 6))
    if L.get('glasses'): [oval(c, x, ys, 24, 23, pen('#3a3a42', 5)) for x in (82, 138)]; c.drawLine(106, ys, 114, ys, pen('#3a3a42', 5))
    m = {'smile': [(84, 162), (110, 178), (136, 162)], 'flat': [(90, 168), (110, 169), (130, 168)], 'frown': [(88, 176), (110, 164), (132, 176)], 'wry': [(88, 168), (112, 172), (138, 160)]}.get(mouth)
    if m: c.drawPath(path(*m, close=False, smooth=True), pen(ink if not L.get('beard') else '#5a2a22', 6.5))
    elif mouth == 'o': oval(c, X, 170, 11, 14, fill('#7c2f2a'))
    elif mouth == 'open': c.drawPath(path((86, 160), (110, 164), (134, 160), (124, 184), (96, 184), smooth=True), fill('#7c2f2a'))
    if who == 'you': oval(c, 64, 152, 11, 8, fill(RED, .35)); oval(c, 156, 152, 11, 8, fill(RED, .35))
def _body(c, who):
    L = LOOK[who]; s = L['shirt']; c.drawPath(path((62, 14), (138, 14), (176, 40), (170, 250), (30, 250), (24, 40)), fill(s))
    if L.get('tie'): c.drawPath(path((76, 12), (124, 12), (100, 66)), fill('#fffaf0')); c.drawPath(path((92, 26), (108, 26), (116, 120), (100, 140), (84, 120)), fill(L['tie']))
    if L.get('roll'): rr(c, 70, 2, 60, 34, 10, fill(mixc(s, '#ffffff', .12)))
    if L.get('cravat'): c.drawPath(path((70, 12), (130, 12), (112, 120), (88, 120)), fill('#fffaf0')); [oval(c, 58, y, 6, 6, fill(GOLD)) for y in (80, 130, 180)]; [oval(c, 142, y, 6, 6, fill(GOLD)) for y in (80, 130, 180)]
    if L.get('number'): text(c, '––––', 100, 130, 60, '#6d7480', 'slab')
    if who == 'you': text(c, 'YOU', 100, 158, 62, NAVY, 'big')
    if who in ('ruch', 'gerrig', 'zim', 'zimold'): c.drawLine(100, 145 if L.get('tie') else 60, 100, 250, pen('#000000', 3, .18))
def _limb(c, h, hand): rr(c, 6, 6, 48, 132, 24, fill(h)); (oval(c, 30, 128, 25, 27, fill(hand)) if hand else None)
def _pin(c): oval(c, 12, 12, 10, 10, fill('#c79a3a')); oval(c, 9, 9, 3.5, 3.5, fill('#f6e3a8'))
def person(M, who, eyes='c', brow=0., mouth='smile', arms=((14, 8), (14, 8)), nod=0., legs=True, scale=1., tint=(1, 1, 1), hold=None):
    """A jointed paper doll, feet at the origin of M. arms: (shoulder, elbow) in degrees outwards, left then right as seen."""
    L = LOOK[who]; M = M @ S(scale); s = L['shirt']; hip = 1.25 if legs else .05
    if legs:
        for x in (-.42, .42): card(('leg', who), .62, 1.5, lambda c: (rr(c, 5, 0, 52, 140, 14, fill(L.get('ink', '#3a3f52') if who == 'you' else mixc(s, '#20222c', .55))), rr(c, 0, 118, 62, 30, 13, fill('#2a2622'))), M @ T(x, 0, -.09), tint=tint)
    card(('body', who), 2., 2.5, lambda c: _body(c, who), M @ T(0, hip, 0), tint=tint)
    br = round(brow * 2) / 2; card(('head', who, eyes, br, mouth), 2.2, 2.2, lambda c: _head(c, who, eyes, br, mouth), M @ T(0, hip + 2.28, .1) @ R('z', nod), ay=.06, tint=tint); hands = []
    for sd, (a, b) in zip((-1, 1), arms):
        A = M @ T(sd * .78, hip + 2.08, .16) @ R('z', sd * a); card(('arm', who), .6, 1.45, lambda c: _limb(c, mixc(s, '#000000', .09), None), A, ay=.88, tint=tint)
        B = A @ T(0, -1.02, .07) @ R('z', sd * b); card(('fore', who), .6, 1.6, lambda c: _limb(c, mixc(s, '#000000', .04), L['skin']), B, ay=.88, tint=tint)
        card('pin', .24, .24, _pin, A @ T(0, 0, .06), ay=.5); card('pin', .24, .24, _pin, B @ T(0, 0, .05), ay=.5); hands.append(B @ T(0, -1.02, .06))
    return hands


# ---- solid things
def _grid(P, n, m, cols, uv=None, flip=False):
    """Turn an n x m grid of points into a smooth mesh."""
    P = np.asarray(P, float); du = np.gradient(P, axis=0); dv = np.gradient(P, axis=1); N = np.cross(dv, du) * (-1 if flip else 1); N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9)
    i = np.arange(n - 1)[:, None] * m + np.arange(m - 1); idx = np.stack([i, i + 1, i + m, i + 1, i + m + 1, i + m], -1)
    return P.reshape(-1, 3), N.reshape(-1, 3), np.broadcast_to(cols, P.shape).reshape(-1, 3), (np.zeros((n * m, 2)) if uv is None else uv.reshape(-1, 2)), idx
def join(*parts):
    V, off, I = [[], [], [], []], 0, []
    for p in parts:
        for a, b in zip(V, p): a.append(b)
        I.append(np.asarray(p[4]).reshape(-1) + off); off += len(p[0])
    return Mesh(*(np.concatenate(a) for a in V), np.concatenate(I))
def lathe(prof, h, seg=48, colors=None, squash=1.):
    a = np.linspace(0, 2 * np.pi, seg); P = np.array([[(r * math.cos(x), y, r * math.sin(x) * squash) for x in a] for r, y in prof])
    c = np.array([lin(q) for q in (colors or [h] * len(prof))])[:, None, :]; return _grid(P, len(prof), seg, c)
def ball(x, y, z, a, b, d, h, tilt=0., n=18):
    t = np.linspace(-np.pi / 2, np.pi / 2, n); q = np.linspace(0, 2 * np.pi, 2 * n); P = np.array([[(a * math.cos(u) * math.cos(v), b * math.sin(u), d * math.cos(u) * math.sin(v)) for v in q] for u in t]) @ R('z', tilt)[:3, :3].T
    N = P / np.array([a * a, b * b, d * d]); N /= np.linalg.norm(N, axis=2, keepdims=True); g = list(_grid(P + (x, y, z), n, 2 * n, np.array(lin(h)))); g[1] = N.reshape(-1, 3); return tuple(g)
def tube(pts, r, h, seg=14):
    pts = np.asarray(pts, float); d = np.gradient(pts, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); up = np.cross(d, (0, 0, 1.)); up /= np.maximum(np.linalg.norm(up, axis=1, keepdims=True), 1e-6); w = np.cross(d, up); a = np.linspace(0, 2 * np.pi, seg)
    r = np.broadcast_to(r, len(pts)); P = pts[:, None] + r[:, None, None] * (np.cos(a)[None, :, None] * up[:, None] + np.sin(a)[None, :, None] * w[:, None]); g = list(_grid(P, len(pts), seg, np.array(lin(h)))); N = P - pts[:, None]; g[1] = (N / np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9)).reshape(-1, 3); return tuple(g)
def box(x0, x1, y0, y1, z0, z1, h='#ffffff'):
    V, N, U, I = [], [], [], []
    for ax in range(3):
        for s in (0, 1):
            o = [(x0, x1), (y0, y1), (z0, z1)]; b, c = [(1, 2), (0, 2), (0, 1)][ax]; k = len(V)
            for u, v in ((0, 0), (1, 0), (1, 1), (0, 1)):
                p = [0, 0, 0]; p[ax] = o[ax][s]; p[b] = o[b][u]; p[c] = o[c][v]; V.append(p); n = [0, 0, 0]; n[ax] = 2 * s - 1; N.append(n); U.append((u, v))
            I += [k, k + 1, k + 2, k, k + 2, k + 3]
    return np.array(V, float), np.array(N, float), np.tile(lin(h), (24, 1)), np.array(U, float), np.array(I)
def once(f): return functools.lru_cache(None)(f)
@once
def m_mug():
    p = [(0, .05), (1.32, .05), (1.42, .16), (1.45, 1.2), (1.45, 2.95), (1.41, 3.05), (1.33, 3.0), (1.31, 2.5), (1.30, 2.42), (0, 2.42)]; white, brown = '#ffffff', '#3a2013'
    a = np.linspace(-1.75, 1.75, 22); return join(lathe(p, white, colors=[white] * 8 + [brown] * 2), tube([(1.35 + .85 * math.cos(x), 1.6 + .85 * math.sin(x), 0) for x in a], .17, white))
@once
def m_pot(): return join(lathe([(0, 0), (1.05, 0), (1.32, 1.5), (1.5, 1.5), (1.55, 2.05), (1.38, 2.08), (1.32, 1.8), (0, 1.8)], '#c96a42', colors=['#c96a42'] * 6 + ['#3b2a20'] * 2))
@once
def m_cactus():
    def pad(x, y, a, b):
        g = list(ball(x, y, 0, a, b, a, '#4f8a55', n=26)); v = g[0]; th = np.arctan2(v[:, 2], v[:, 0] - x); k = 1 + .07 * np.cos(th * 12); v = v.copy(); v[:, 0] = x + (v[:, 0] - x) * k; v[:, 2] *= k; g[0] = v; g[2] = g[2] * (1 + .35 * np.cos(th * 12))[:, None]; return tuple(g)
    return join(pad(0, 4.0, 1.12, 2.5), pad(1.5, 4.4, .5, 1.15), tube([(.7, 3.5, 0), (1.2, 3.45, 0), (1.5, 3.8, 0)], .36, '#4f8a55'), pad(-1.4, 5.0, .46, 1.0), tube([(-.7, 4.2, 0), (-1.15, 4.15, 0), (-1.4, 4.5, 0)], .33, '#4f8a55'), ball(0, 6.5, 0, .5, .36, .5, '#f0718a'), ball(1.5, 5.55, 0, .26, .2, .26, '#f0718a'))
@once
def m_duck(): Y, O = '#f7c52b', '#ef7d22'; return join(ball(0, 1.05, 0, 1.6, 1.08, 1.15, Y), ball(-1.35, 1.55, 0, .62, .42, .5, Y, tilt=-35), ball(.85, 2.55, 0, .88, .86, .82, Y), ball(1.72, 2.42, 0, .5, .17, .42, O), ball(1.22, 2.85, .62, .14, .17, .12, '#17171c'), ball(1.22, 2.85, -.62, .14, .17, .12, '#17171c'), ball(-.15, 1.3, .98, .8, .5, .26, '#f2b81d', tilt=-12), ball(-.15, 1.3, -.98, .8, .5, .26, '#f2b81d', tilt=-12))
@once
def m_hat(): k, r = '#1d1d24', '#c9382c'; return join(lathe([(0, 0), (1.0, 0), (1.02, .07), (.62, .1), (.60, .12), (.62, .38), (.61, .4), (.66, 1.25), (.64, 1.3), (0, 1.3)], k, colors=[k] * 4 + [r] * 2 + [k] * 4))
@once
def m_pencil():
    def cyl(r0, r1, x0, x1, h, n=7): return tube([(x0, 0, 0), (x1, 0, 0)], np.array([r0, r1]), h, n)
    return join(cyl(.36, .36, -3.4, 2.5, '#f08a2c'), cyl(.36, .10, 2.5, 3.5, '#ecc795', 14), cyl(.10, .01, 3.5, 3.78, '#2a2a30', 14), cyl(.375, .375, -3.75, -3.35, '#b9bcc4', 14), cyl(.35, .33, -4.2, -3.75, '#e98a8f', 14), ball(-4.2, 0, 0, .05, .33, .33, '#e98a8f'))
@once
def m_carrot(): x = np.linspace(-3.0, 3.7, 26); r = .62 * np.clip((3.75 - x) / 6.7, 0, 1) ** .55 * np.clip((x + 3.12) / .35, .25, 1) ** .4; return join(tube(np.stack([x, 0 * x, 0 * x], 1), r, '#ef7a22', 20), ball(-3.0, 0, 0, .16, .42, .42, '#d9691a'))
@once
def m_greens(): return join(*[tube([(-3.0, 0, 0), (-3.7, .15 + .1 * i % 3, .22 * (i - 2.5)), (-4.5 - .15 * (i % 2), .3 + .12 * (i % 3), .36 * (i - 2.5))], np.array([.09, .10, .17]), '#4f9440', 8) for i in range(6)])
@once
def m_unit(): return join(box(0, 1, 0, 1, 0, 1))
@once
def m_wall(): return Mesh(np.array([(-160, -30, -46), (160, -30, -46), (160, 100, -46), (-160, 100, -46)], float), np.tile((0, 0, 1.), (4, 1)), np.ones((4, 3)), np.zeros((4, 2)), [0, 1, 2, 0, 2, 3])
@once
def m_desk(): return Mesh(np.array([(-150, 0, -46), (150, 0, -46), (150, 0, 60), (-150, 0, 60)], float), np.tile((0, 1., 0), (4, 1)), np.ones((4, 3)), np.zeros((4, 2)), [0, 1, 2, 0, 2, 3])
@once
def m_leaf(): return join(ball(0, .5, 0, .5, .5, .03, '#5fa04a'))
def _frond(c):
    c.drawPath(path((60, 520), (66, 300), (78, 60), (72, 300), (70, 520)), fill('#3f7d3a'))
    for i in range(15):
        y = 470 - i * 29; l = 58 * math.sin(math.pi * (i + 2.2) / 18) ** .7
        for s in (-1, 1): c.save(); c.translate(66 + i * .8, y); c.rotate(s * 62); oval(c, 0, -l * .62, 10, l * .62, fill(mixc('#4f9a46', '#7dbb4d', i / 15))); c.restore()
DESK = {'mug': '#d8402c', 'mug2': '#2d6fc0', 'desk': '#4a8a6c', 'desk2': '#94557c'}
def desk(st, t=0.):
    """The desk. st: mug, plant, pencil, duck (0 as at the start, 1 changed) and wood (0 green to 1 plum)."""
    G.mesh(m_desk(), np.eye(4), lin(mixc(DESK['desk'], DESK['desk2'], st['wood'])), 2, .05, shadow=False)
    G.mesh(m_wall(), np.eye(4), lin('#5f86a0'), 6, shadow=False)
    G.mesh(m_mug(), T(-13.6, 0, -2.6) @ R('y', 205), lin((DESK['mug'], DESK['mug2'], '#efb52e')[int(st['mug'])]), 0, .55)
    P = T(13.9, 0, -4.4); G.mesh(m_pot(), P, mat=4, gloss=.03)
    if st['plant']: G.mesh(m_cactus(), P @ T(0, 0, 0), mat=4, gloss=.05)
    else:
        f = G.tex('frond', 1.4, 5.3, _frond)
        for i in range(17): a = i * 137.5; q = .35 + .65 * ((i * 7) % 17) / 17; G.card(f, P @ T(0, 1.75, 0) @ R('y', a) @ R('x', 12 + 50 * q + .8 * math.sin(t * .9 + i)) @ T(0, 0, .15) @ S(.72 + .22 * q), thick=.02, core=0.)
    D = T(12.9, 0, 3.2) @ R('y', 152); G.mesh(m_duck(), D, gloss=.35)
    if st['duck']: G.mesh(m_hat(), D @ T(.80, 3.22, 0) @ R('z', -7) @ S(.88), gloss=.12)
    Q = T(-12.7, .42, 4.2) @ R('y', 66)
    if st['pencil']: G.mesh(m_carrot(), Q @ T(0, .16, 0), mat=5, gloss=.06); G.mesh(m_greens(), Q @ T(0, .1, 0))
    else: G.mesh(m_pencil(), Q, gloss=.10)
def block(M, x, y, z, w, h, d, c, mat=0, gloss=0.): G.mesh(m_unit(), M @ T(x, y, z) @ S(w, h, d), lin(c), mat, gloss)


# ---- the book
BW, BD, TH = 10., 13., PAGE            # page width and depth, and the thickness of half the book
def _sheet(x, y, flip=False):
    """A sheet of paper given by its profile x, y from the spine outwards."""
    n = len(x); z = np.linspace(-BD / 2, BD / 2, 2); P = np.stack([np.repeat(x, 2), np.repeat(y, 2), np.tile(z, n)], 1).reshape(n, 2, 3); s = np.concatenate([[0], np.cumsum(np.hypot(np.diff(x), np.diff(y)))]) / BW
    uv = np.stack([np.repeat(s, 2), np.tile([0, 1.], n)], 1); d = np.stack([np.gradient(x), np.gradient(y)], 1); d /= np.linalg.norm(d, axis=1, keepdims=True); N = np.repeat(np.stack([-d[:, 1], d[:, 0], 0 * d[:, 0]], 1), 2, axis=0) * (-1 if flip else 1)
    i = np.arange(n - 1) * 2; idx = np.stack([i, i + 1, i + 2, i + 1, i + 3, i + 2], -1); return Mesh(P.reshape(-1, 3), N, np.ones((2 * n, 3)), uv, idx)
@once
def m_page(side):
    x = np.linspace(0, BW, 26); y = -.10 * np.exp(-(x / .5) ** 1.5); m = _sheet(x, y)
    if side < 0: m = _sheet(-x, y, flip=True); m.data[:, 9] = 1 - m.data[:, 9]
    return m
def page_tex(art, side):
    """Half of a double page of 20 x 13. art is (key, draw)."""
    key, draw = art
    def d(c): c.clipRect(skia.Rect.MakeWH(1000, 1300)); c.translate(0 if side < 0 else -1000, 0); draw(c)
    return G.tex(('page', key, side), BW, BD, d, ppu=88)
def book(art, turn=None, back=None, open_=1.):
    """The open book with art on its pages. turn 0..1 turns one leaf over from the art in back. open_ < 1 closes it."""
    X = T(mix(-BW / 2, 0, open_), 0, 0); cover = '#b8392b'; edge = '#efe3c6'
    if open_ <= .001: L = X @ T(0, TH, 0) @ R('z', -180) @ T(0, -TH, 0)
    else: L = X @ T(0, TH, 0) @ R('z', -180 * (1 - open_)) @ T(0, -TH, 0)
    for M, sd in ((X, 1), (L, -1)):
        x = 0 if sd > 0 else -BW; block(M, x, .14, -BD / 2, BW, TH - .24, BD, edge, 3); block(M, 0 if sd > 0 else -BW - .3, 0, -BD / 2 - .25, BW + .3, .14, BD + .5, cover, 0, .12)
    a, b = art, back or art; k = 0 if turn is None else turn
    G.mesh(m_page(1), X @ T(0, TH, 0), mat=1, tex=page_tex(a, 1)); G.mesh(m_page(-1), L @ T(0, TH, 0), mat=1, tex=page_tex(a if turn is None or k >= 1 else b, -1))
    if open_ < .999:
        s = G.tex('cover', BW + .1, BD + .3, cover_art); G.mesh(m_cover(), L, mat=1, tex=s, gloss=.10)
        block(X, -.32, 0, -BD / 2 - .25, .32, TH * 2 * (1 - open_) + .14, BD + .5, cover, 0, .12) if open_ < .02 else None
    if turn is not None and 0 < k < 1:
        n = 30; s = np.linspace(0, 1, n); th = math.pi * k; bend = 1.15 * math.sin(math.pi * k); a_ = th - bend * (s - .35) * (1 if k < .5 else .8) * 1.1; ds = BW / (n - 1); x = np.concatenate([[0], np.cumsum(np.cos(a_[1:]) * ds)]); y = np.concatenate([[0], np.cumsum(np.sin(a_[1:]) * ds)]); y = np.maximum(y, .015)
        G.mesh(_sheet(x, y), X @ T(0, TH + .01, 0), mat=1, tex=page_tex(b, 1), tex2=page_tex(a, -1))
    return X
@once
def m_cover():
    v = np.array([(-BW - .2, -.012, -BD / 2 - .15), (-.1, -.012, -BD / 2 - .15), (-.1, -.012, BD / 2 + .15), (-BW - .2, -.012, BD / 2 + .15)], float)
    return Mesh(v, np.tile((0, -1., 0), (4, 1)), np.ones((4, 3)), np.array([(1, 0), (0, 0), (0, 1), (1, 1)], float), [0, 1, 2, 0, 2, 3])


# the profile that stands for the reader: used on the cover, for the house and in the memory rooms
PROFILE = [(.30, 1.0), (.33, .86), (.20, .74), (.09, .56), (.08, .36), (.18, .16), (.38, .035), (.60, .02), (.78, .10), (.875, .24), (.885, .36), (.90, .44), (.985, .57), (.985, .605), (.915, .63), (.935, .675), (.905, .70), (.925, .735), (.89, .765), (.895, .83), (.84, .875), (.72, .87), (.69, .90), (.71, 1.0)]
def head_path(x, y, w, h):
    q = [(x + a * w, y + b * h) for a, b in PROFILE]; p = skia.Path(); p.moveTo(*q[0]); n = len(q)
    for i in range(n - 1):
        a, b, c_, d = q[max(i - 1, 0)], q[i], q[i + 1], q[min(i + 2, n - 1)]; k = .16; p.cubicTo(b[0] + (c_[0] - a[0]) * k, b[1] + (c_[1] - a[1]) * k, c_[0] - (d[0] - b[0]) * k, c_[1] - (d[1] - b[1]) * k, *c_)
    p.close(); return p
ROOMS = [GOLD, TEAL, PINK, SKY, LEAF, RED, '#f6d68a', PLUM, SKY, GOLD, RED, PINK, TEAL, '#93a0c4', LEAF, GOLD]
def windows(n=4): return [(.235 + .148 * (i % 4), .135 + .150 * (i // 4)) for i in range(16)]
def cover_art(c):
    c.drawRect(skia.Rect.MakeWH(1010, 1330), fill('#b8392b')); rr(c, 40, 40, 930, 1250, 14, pen('#f3d9a4', 7))
    text(c, 'PSYCHOLOGY', 505, 190, 118, CREAM, 'big'); text(c, 'AND', 505, 268, 62, GOLD, 'big'); text(c, 'LIFE', 505, 400, 150, CREAM, 'big')
    c.drawPath(head_path(210, 450, 590, 660), fill(CREAM))
    for (x, y), h in zip(windows(), ROOMS): rr(c, 210 + x * 590, 450 + y * 660, 66, 76, 8, fill(h))
    text(c, 'RUCH · ZIMBARDO · GERRIG', 505, 1190, 50, CREAM, 'slab'); text(c, '心理学与生活', 505, 1254, 50, GOLD, 'zh')
