"""Which picture is seen when, and how the camera moves, tied to the spoken words.

A beat is one view. P shows a painting or a photograph, S an egg on the marble shelf, Q egg pictures of a row one after the other, K the path
of Mars. cam = ((second, x, y, width), ...) is the centre of the window in the picture, from 0 to 1, and how much of its width it shows.
"""
from look import *
from notes import N
def val(v, u): return v(u) if callable(v) else v
def P(t, k, a=(.5, .5, 1.), b=None, d=8., **o):
    """A picture. a, b: the window at the start and after d seconds; without b it comes a little closer."""
    b = b or (a[0], a[1], a[2] * .90); return dict(dict(t=t, k=k, cam=((t, *a), (t + d, *b)), push=(.005, 0., .016), dis=.45, note=N.get(k), ink=False), **o)
def S(t, k, a=(.5, .5, 1.), b=None, d=9., **o): return P(t, k, a, b or (a[0], a[1], a[2] * .94), d, **{**dict(note=None, ink=True, push=(0., 0., 0.)), **o})
def Q(t, name, f, a=(.5, .5, 1.), b=None, d=9., **o): return S(t, None, a, b or a, d, **{**dict(seq=(name, f)), **o})
# the eyes in portraits: the middle between them as a part of the picture's width and height
FACES = dict(brun=(.36, .27), poggio=(.60, .31), federico=(.40, .34), aldus=(.56, .29), leonardo=(.50, .33), columbus=(.50, .20), african=(.44, .19), julius=(.53, .25), michelangelo=(.55, .36), luther=(.58, .24), erasmus=(.62, .27), copernicus=(.50, .29), vesalius=(.48, .25), aristotle=(.52, .27), tycho=(.50, .37), sofonisba=(.72, .27), michelet=(.52, .38))
def E(t, k, a=.96, b=None, d=5., sx=.5, sy=.34, **o):
    """A portrait: the eyes stay where they are on the screen, above the subtitles, while the camera comes closer. a, b: how much of the width it shows."""
    x, y = FACES[k]; r = shape(k); w = lambda z: (x + (.5 - sx) * z, y + (.5 - sy) * z * r * H / W, z); return P(t, k, w(a), w(b or a * .72), d, **o)
# the card at the beginning of a chapter: the number, a name in two languages, and when it was
CARDS = {2: ('From the Egg', '从蛋说起', '1417'), 3: ('The Yolk', '蛋黄', 'c. 1400'), 4: ('On a Chain', '挂在链子上', 'c. 1472'), 5: ('Missing', '缺席', '1434'), 6: ('The White', '蛋清', 'c. 1455'), 7: ('Two Shells', '两副蛋壳', 'c. 1498'), 8: ('The Same Egg', '同一个蛋', '1492'), 9: ('A Dome', '穹顶', 'c. 1510'), 10: ('Hatched', '孵化', '1517'), 11: ('Opened', '打开', '1564'), 12: ('An Orbit', '轨道', '1605'), 13: ('Left Over', '多出来的一个', '1618')}
DARK = {5, 6, 12, 13}                                                              # walls on which the letters are light
def card(i, d=5., t=0.): return S(t, f'e{i:02d}', (.5, .5, 1.), (.53, .5, .90), d + 1, card=i, dis=.6)

# ---------------------------------------------------------------- drawn on a picture
def lines(im, v, b, u, seen=1.):
    """Lines that run to one point, each drawn in its time."""
    (vx, vy), L, t0 = b['rays']; a, c = canvas(W, H); X, Y = on_screen(v, vx, vy)
    for i, (x, y) in enumerate(L):
        g = ss(0, 1.5, u - t0 - .12 * i)
        if g > 0: x0, y0 = on_screen(v, x, y); p = (lerp(x0, X, g), lerp(y0, Y, g)); c.drawLine(x0, y0, *p, pen('#1a0f0a', 13, .45)); c.drawLine(x0, y0, *p, pen('#ffc21f', 7, 1.))
    g = ss(1.5, 2.1, u - t0)
    if g > 0: c.drawCircle(X, Y, 15 * g, fill(RED)); c.drawCircle(X, Y, 15 + 42 * ((u - t0) * .6 % 1), pen(RED, 3, (1 - (u - t0) * .6 % 1) * g))
    return blend_on(im, (a * seen).astype('u1'))

# ---------------------------------------------------------------- the path of Mars
def orbit(t, b):
    """Three guesses: the circle, the egg, the ellipse. How far they differ is drawn much larger than it is."""
    u = t - b['at']; s = b['mars']; a, c = canvas(W, H); R = np.random.default_rng(7); c.clear(skia.Color4f(.045, .070, .165, 1.)); g = fill('#2a4590', .5); g.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 190)); c.drawOval(skia.Rect.MakeXYWH(560, 60, 1000, 800), g)
    for i in range(260): x, y, q = R.random(3); c.drawCircle(x * W, y * H, .7 + 1.7 * q ** 4, fill('#e9ecff', .25 + .55 * R.random() * (.7 + .3 * math.sin(t * 1.3 + i))))
    cx, cy, A = 960, 440, 352; T = np.linspace(0, 2 * np.pi, 361); e = .36
    def curve(kind):
        x = A * np.cos(T); k = dict(circle=1., egg=.80, ellipse=.82)[kind]; y = A * np.sin(T) * k; y = y * (1 + .15 * np.cos(T)) if kind == 'egg' else y; return cx + x, cy + y
    def path(X, Y, n=361): p = skia.Path(); p.moveTo(float(X[0]), float(Y[0])); [p.lineTo(float(x), float(y)) for x, y in zip(X[1:n], Y[1:n])]; return p
    now = [k for k in ('circle', 'egg', 'ellipse') if s[k] <= u][-1]; before = dict(circle=None, egg='circle', ellipse='egg')[now]; m = ss(0, 1.6, u - s[now]); X, Y = curve(now)
    if before: X0, Y0 = curve(before); X, Y = lerp(X0, X, m), lerp(Y0, Y, m)
    true = curve('ellipse'); M = np.arange(6, 360, 20)
    for i in M: c.drawCircle(float(true[0][i]), float(true[1][i]), 5.5, fill('#ffd9a0', ss(0, .5, u - .05 * i / 20 - .3)))            # what was measured
    if now != 'circle': cX, cY = curve('circle'); q = pen('#dfe6ff', 2, .28); q.setPathEffect(skia.DashPathEffect.Make([10, 12], 0)); c.drawPath(path(cX, cY), q)
    c.drawPath(path(X, Y, 361 if before else int(1 + 360 * ss(0, 2.2, u))), pen('#9db4ff' if now == 'circle' else '#fff4dd' if now == 'egg' else GOLD, 5, 1.))
    sx = cx - A * e * (1 if now != 'circle' else .6); sun = fill('#ffcf52', .5); sun.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 30)); c.drawCircle(sx, cy, 50, sun); c.drawCircle(sx, cy, 24, fill('#ffe08a')); k = int((u * 26) % 360); c.drawCircle(float(X[k]), float(Y[k]), 15, fill('#e0562f'))
    name = dict(circle=('a circle', '圆'), egg=('an egg', '鸡蛋'), ellipse=('an ellipse', '椭圆'))[now]; f = ss(.2, .9, u - s[now]); write(c, name[0], cx + A * .30, cy - 2, 76, fill('#fff4dd', f), -560, .5); write(c, name[1], cx + A * .30, cy + 62, 44, fill('#fff4dd', f * .85), 500, .5)
    return np.ascontiguousarray(a[..., :3])

# ---------------------------------------------------------------- the beats
Z_ = lambda s: (lambda i, k=0: s.c(i, k) - .28)
def row(t0, t1, keys, **o):
    """Several pictures, each for the same time."""
    d = (t1 - t0) / len(keys); return [P(t0 + i * d, k, *v, d=d + 1., **{**dict(dis=.2), **o}) for i, (k, *v) in enumerate(keys)]
@lru_cache(None)
def plan(sid):
    s = timeline()['by'][sid]; c, e, w, Z = s.c, s.e, s.w, Z_(s); full = (.5, .5, 1.); n_ = lambda i: len(s.lines[i]['caps']); T = s.dur + .5
    if sid == 'egg': return [S(0, 'lie', full, (.45, .52, .74), 5.5), P(Z(0, 1) + .8, 'catena', full, (.55, .5, .62), 7), P(Z(1), 'imagined', full, (.45, .4, .70), 7), P(Z(1, 1), 'domein', full, (.5, .5, .72), 5), E(Z(2), 'brun', 1., .66, 6), P(Z(2, 1), 'isaac', (.5, .5, 1.), (.5, .5, .78), 6), S(Z(3), 'lie', (.42, .52, .66), (.42, .52, .60), 3.5), S(Z(3, 1), 'lie', full, (.5, .5, .90), 7, dis=.2),
        Q(Z(4), 'fall', lambda u: clamp((u - 1.0) * 24, 0, 27), full, full, 5), S(Z(4, 1), 'stand', full, (.45, .52, .76), 8, dis=.01, cut=True), P(Z(5), 'goodgov', (.30, .55, .46), (.38, .55, .38), 5), P(Z(5, 1), 'system', (.5, .45, .98), (.5, .40, .72), 6), P(Z(6), 'vite', (.5, .4, 1.), (.5, .36, .80), 6), P(Z(6, 1), 'dome', full, (.5, .48, .52), 6)]
    if sid == 'title': return [S(0, 'e01', (.44, .5, .88), (.45, .5, .83), 6, title=True, dis=.5)]
    if sid == 'box': return [S(0, 'e01', (.45, .5, .83), (.52, .5, .76), 7, dis=.3), S(Z(1), 'b00', full, (.5, .5, .92), 4), S(Z(1, 1), 'b01', (.5, .5, .97), (.30, .46, .62), 6, dis=.35)]
    if sid == 'florence': return [P(0, 'catena', (.5, .5, .86), (.42, .52, .46), 5), P(Z(0, 1), 'goodgov', (.72, .6, .50), (.62, .58, .36), 6), P(Z(0, 2), 'florin', full, (.5, .5, .72), 5), P(Z(1), 'innocenti', full, (.56, .5, .66), 5), P(Z(1, 1), 'gozzoli', (.5, .5, 1.), (.58, .46, .60), 5), P(Z(2), 'death', full, (.6, .6, .60), 7), P(Z(2, 1), 'goodgov', (.30, .62, .50), (.22, .60, .36), 7),
        P(Z(3), 'pantheon', full, (.5, .5, .74), 6), P(Z(3, 1), 'oculus', full, (.5, .45, .70), 7), P(Z(4), 'rustici', (.5, .46, 1.), (.5, .36, .74), 6), P(Z(4, 1), 'system', (.5, .42, 1.), (.5, .36, .62), 9), P(Z(5), 'domein', (.5, .5, .74), (.5, .5, .98), 5), P(Z(5, 1), 'domeup', full, (.48, .36, .70), 6), P(Z(6), 'night', full, (.5, .5, .62), 9)]
    if sid == 'ovo': return [card(2, Z(1)), P(Z(1), 'horace', full, (.45, .45, .70), 6), P(Z(1, 1), 'horaceb', (.5, .3, 1.), (.5, .26, .66), 3.5), S(Z(1, 2), 'e02', (.60, .5, .62), (.62, .48, .46), 5), P(Z(2), 'plato', full, (.5, .5, .76), 5), P(Z(2, 1), 'vincent', (.5, .35, 1.), (.5, .30, .60), 6), P(Z(3), 'maqamat', full, (.5, .42, .74), 6), P(Z(3, 1), 'arableaf', (.5, .4, 1.), (.5, .36, .72), 6),
        P(Z(4), 'scribe', full, (.45, .45, .76), 5), E(Z(4, 1), 'poggio', 1., .62, 6), P(Z(4, 2), 'writer', full, (.5, .5, .74), 5), P(Z(5), 'poggiobook', full, (.45, .5, .62), 5), P(Z(5, 1), 'death', (.25, .30, .40), (.35, .34, .30), 7), P(Z(6), 'poets', (.5, .42, 1.), (.5, .36, .76), 5), P(Z(6, 1), 'landino', (.5, .56, 1.), (.5, .53, .86), 6), P(Z(6, 2), 'poets', (.66, .17, .60), (.68, .15, .46), 6), P(Z(7), 'scribe', (.45, .45, .70), (.42, .42, .52), 5), P(Z(7, 1), 'plato', (.5, .45, .62), (.5, .42, .46), 8)]
    if sid == 'yolk': return [card(3, Z(0, 1)), P(Z(0, 1), 'monaco', full, (.45, .55, .62), 5), P(Z(0, 2), 'luke', (.5, .5, 1.), (.5, .5, .74), 5), P(Z(1), 'scribe', (.45, .45, .62), (.42, .45, .50), 4), P(Z(1, 1), 'venus', (.50, .175, .22), (.50, .165, .13), 6.5), P(Z(1, 2), 'giotto', (.17, .52, .36), (.17, .50, .24), 6), P(Z(2), 'cimabues', (.5, .30, 1.), (.5, .18, .46), 5), P(Z(2, 1), 'cimabues', (.5, .17, .30), (.5, .165, .15), 7, dis=.3),
        P(Z(3), 'luke', (.5, .42, .80), (.5, .36, .52), 4), P(Z(3, 1), 'arableaf', (.5, .3, .80), (.5, .28, .56), 6), P(Z(3, 2), 'monaco', (.30, .44, .54), (.29, .36, .36), 5), P(Z(4), 'lapis', full, (.5, .5, .66), 5), P(Z(4, 1), 'masaccio', (.5, .30, 1.), (.5, .23, .74), 6),
        P(Z(5), 'cimabue', (.5, .40, 1.), (.5, .34, .78), 5), P(Z(5, 1), 'giotto', (.5, .5, 1.), (.34, .62, .62), 4), P(Z(5, 2), 'expulsion', (.77, .40, .50), (.78, .37, .44), 4), P(Z(6), 'tribute', full, (.48, .55, .60), 6), P(Z(6, 1), 'expulsion', (.80, .36, .42), (.85, .315, .26), 7)]
    if sid == 'hang':
        R = ((.5056, .4044), ((.242, .555), (.415, .555), (.587, .555), (.760, .555)))            # measured on the red lines of the pavement: they meet in the door of the temple
        return [card(4, Z(0, 1)), P(Z(0, 1), 'piero', (.5, .20, 1.), (.5, .42, 1.), 6), P(Z(1), 'piero', (.5, .22, .96), (.5, .16, .62), 6), P(Z(1, 1), 'ideal', full, (.5, .5, .56), 6), P(Z(2), 'keys', (.5, .44, 1.), (.5, .44, .88), 11, rays=(*R, w(2, 'every') - Z(2)), push=(0., 0., 0.)),
            E(Z(3), 'brun', .84, .60, 6), P(Z(3, 1), 'trinity', (.5, .30, 1.), (.5, .40, .86), 7), P(Z(4), 'cimabue', (.5, .34, .80), (.5, .28, .56), 7), P(Z(4, 1), 'trinity', (.5, .36, .76), (.5, .30, .62), 6), P(Z(5), 'piero', (.74, .74, .52), (.74, .72, .40), 4), P(Z(5, 1), 'guidobaldo', (.5, .34, 1.), (.5, .24, .74), 6), E(Z(5, 2), 'federico', 1., .74, 6),
            P(Z(6), 'lorenzo', full, (.5, .42, .74), 6), P(Z(6, 1), 'gozzoli', (.40, .5, .70), (.55, .48, .48), 6), P(Z(7), 'piero', (.5, .17, .56), (.5, .14, .36), 5), E(Z(7, 1), 'federico', .74, .58, 4), S(Z(7, 2), 'e04', (.62, .42, .66), (.62, .40, .50), 8)]
    if sid == 'oil': return [card(5, Z(0, 1)), P(Z(0, 1), 'arnolfini', (.5, .30, 1.), (.5, .45, 1.), 5), P(Z(0, 2) if n_(0) > 2 else w(0, 'mixed') - .6, 'arnolfini', (.72, .26, .46), (.74, .24, .32), 4), P(Z(1), 'arnolfini', (.72, .46, .44), (.74, .50, .26), 5), P(Z(1, 1), 'arnolfini', (.28, .22, .44), (.28, .20, .32), 4), P(Z(2), 'arnolfini', (.50, .11, .46), (.50, .11, .34), 2.6), P(w(2, 'dog') - .7, 'arnolfini', (.47, .90, .40), (.47, .895, .28), 2.6), P(Z(2, 1), 'mirror', full, (.5, .5, .62), 7), P(Z(3), 'mirror6', (.5, .5, 1.), (.5, .48, .72), 7),
        P(Z(4), 'florin', (.5, .36, .80), (.5, .30, .56), 5), P(Z(4, 1), 'portinari', (.5, .5, 1.), (.5, .5, .74), 7), P(Z(5), 'portinari', (.5, .5, .56), (.55, .45, .36), 5), P(Z(5, 1), 'portinari', (.63, .36, .24), (.64, .34, .15), 7), P(Z(6), 'ghirlandaio', (.5, .55, 1.), (.84, .44, .32), 8), P(Z(7), 'venus', full, (.5, .36, .60), 5), P(Z(7, 1), 'gallus', (.5, .30, 1.), (.56, .22, .74), 5)]
    if sid == 'white': return [card(6, Z(0, 1)), P(Z(0, 1), 'goldleaf', (.45, .36, .90), (.40, .34, .50), 7), P(Z(1), 'march', (.5, .30, 1.), (.5, .62, .90), 5), P(Z(1, 1), 'gutyale', full, (.5, .5, .72), 5), P(Z(1, 1) + 4., 'gutenberg', (.5, .35, 1.), (.4, .30, .60), 6), P(Z(2), 'jikji', full, (.6, .5, .66), 5), P(Z(2, 1), 'press', (.5, .5, 1.), (.5, .48, .74), 6), P(Z(2, 2), 'gutleaf', (.30, .35, .46), (.30, .34, .28), 5), P(Z(3), 'press', (.5, .52, .74), (.45, .55, .46), 6), P(Z(3, 1) + .2, 'gutyale', (.45, .5, .60), (.5, .5, .40), 4),
        E(Z(4), 'aldus', 1., .74, 4), P(Z(4, 1), 'virgil', (.5, .30, 1.), (.5, .28, .72), 5), P(Z(5), 'writer', full, (.55, .46, .62), 5), E(Z(5, 1), 'erasmus', .96, .70, 6, note=N['erasmus']), P(Z(6), 'virgil', (.5, .34, .70), (.5, .32, .46), 4), P(Z(6, 1), 'punches', full, (.5, .5, .66), 8)]
    if sid == 'leda': return [card(7, Z(0, 1)), P(Z(0, 1), 'leda', (.30, .86, .62), (.28, .87, .46), 7), P(Z(1), 'ledahead', (.5, .4, 1.), (.5, .36, .72), 6), P(Z(1, 1), 'leda', (.60, .27, .76), (.58, .255, .50), 6), P(Z(2), 'water', (.5, .5, 1.), (.5, .62, .70), 3.6), P(w(2, 'child') - .7, 'foetus', (.5, .46, 1.), (.42, .50, .56), 5), P(Z(2, 1), 'vitruvius', (.5, .45, 1.), (.5, .36, .62), 6), P(Z(3), 'supperroom', full, (.5, .5, .74), 5), P(Z(3, 1), 'tribute', (.30, .5, .40), (.28, .5, .30), 6), E(Z(3, 2), 'leonardo', 1., .70, 5),
        P(Z(4), 'supper', (.24, .58, .36), (.30, .56, .30), 6), E(Z(4, 1), 'leonardo', .70, .56, 5), P(Z(5), 'supper', (.5, .48, .30), (.5, .48, .20), 5), P(Z(5, 1), 'supper', (.72, .78, .30), (.66, .76, .22), 6), P(Z(6), 'supper', (.5, .55, .98), (.5, .55, .90), 5), P(Z(6, 1), 'supper', (.5, .50, .40), (.5, .48, .28), 4.5), P(Z(6, 2), 'supper', (.36, .54, .34), (.13, .54, .34), 6, dis=.3)]
    if sid == 'columbus': return [card(8, Z(0, 1)), P(Z(0, 1), 'hogarth', full, (.5, .5, .80), 5), P(Z(1), 'hogarth', (.5, .56, .60), (.48, .62, .34), 3.2), S(Z(1, 1), 'stand', (.45, .5, .9), (.45, .52, .74), 5, dis=.15), E(Z(2), 'columbus', .96, .70, 5), P(Z(2, 1), 'vite', (.5, .36, .84), (.5, .34, .66), 5), E(Z(2, 2), 'columbus', .62, .50, 5), P(Z(3), 'westindies', full, (.45, .5, .66), 5), P(Z(3, 1), 'zemi', (.5, .42, 1.), (.5, .36, .78), 3.5), P(w(3, 'word') - .5, 'petroglyph', full, (.5, .5, .70), 5), P(Z(4), 'cassava', full, (.5, .5, .78), 5), P(Z(4, 1), 'duho', full, (.45, .5, .80), 6), P(Z(4, 2), 'debry', full, (.5, .5, .76), 8),
        P(Z(5), 'westindies', (.36, .68, .40), (.52, .70, .30), 8), E(Z(5, 1), 'african', .98, .66, 8), S(Z(6), 'e08', full, (.60, .5, .62), 5.5, dis=.9), S(Z(6, 1), 'b08', full, (.42, .55, .62), 7, dis=.7)]
    if sid == 'rome': return [card(9, Z(0, 1)), E(Z(0, 1), 'julius', .96, .66, 7), P(Z(1), 'athens', full, (.5, .55, .62), 6), P(Z(1, 1), 'athens', (.45, .67, .28), (.45, .67, .17), 6), P(Z(2), 'ceiling', full, (.5, .5, .50), 5), P(Z(2, 1), 'adam', full, (.42, .5, .60), 5), P(Z(2, 2) if n_(2) > 2 else Z(2, 1) + 4, 'ceiling', (.30, .5, .34), (.62, .5, .30), 8), E(Z(3), 'michelangelo', 1., .70, 6), P(Z(3, 1), 'night', (.66, .5, .70), (.68, .42, .40), 6), P(Z(4), 'peterdome', (.5, .62, 1.), (.5, .68, .74), 4.5), S(Z(4, 1), 'e09', (.62, .46, .66), (.62, .44, .56), 5), P(Z(5), 'peter1532', full, (.5, .5, .74), 5), P(Z(5, 1), 'peterfront', full, (.5, .45, .72), 6)]
    if sid == 'luther': return [P(0, 'tetzel', (.5, .5, 1.), (.5, .55, .80), 4, note=N['tetzel']), E(Z(0, 1), 'julius', .84, .62, 5), P(Z(1), 'theses2', (.5, .22, 1.), (.5, .20, .76), 5), E(Z(1, 1), 'luther', .98, .74, 9), P(Z(2), 'press', (.5, .5, .90), (.55, .5, .58), 4.5), P(Z(2, 1), 'luthers', (.27, .42, .52), (.27, .38, .40), 6), E(Z(3), 'erasmus', .98, .70, 5), P(Z(3, 1), 'erasmus2', (.5, .34, 1.), (.66, .26, .66), 4), P(Z(3, 2), 'erasmus', (.32, .74, .60), (.28, .76, .42), 5),
        S(Z(4), 'e10', full, (.56, .5, .80), 6, card=10), S(Z(4, 1), 'b10', (.5, .55, .74), (.52, .60, .50), 5), E(Z(5), 'erasmus', .62, .50, 5), S(Z(5, 1), 'e10', (.62, .36, .56), (.60, .28, .42), 7), P(Z(6), 'hell', (.5, .09, 1.), (.5, .17, 1.), 6), P(Z(6, 1), 'hell', (.5, .36, 1.), (.5, .40, .90), 4.5), P(Z(6, 2), 'hell', (.45, .405, .74), (.42, .415, .56), 5), P(Z(7), 'hell', (.50, .385, .62), (.53, .375, .36), 9)]
    if sid == 'open': return [card(11, Z(0, 1)), P(Z(0, 1), 'aristotle', (.5, .40, 1.), (.5, .34, .76), 5), E(Z(1), 'copernicus', .96, .74, 5), P(Z(1, 1), 'helio2', full, (.5, .5, .76), 5), P(Z(1, 2), 'vesfront', (.5, .45, 1.), (.5, .58, .66), 5), P(Z(1, 3), 'muscles', (.5, .25, 1.), (.5, .22, .80), 6), P(Z(2), 'gallus', (.5, .28, 1.), (.5, .28, .90), 5), S(Z(2, 1), 'e11', full, (.56, .5, .86), 4), P(Z(2, 1) + 3.6, 'coiter', (.5, .5, 1.), (.5, .45, .78), 4),
        S(Z(3), 'e11', (.60, .48, .60), (.60, .46, .42), 5), Q(Z(3, 1), 'beat', lambda u: int(u * 8 / .78) % 8, full, (.5, .5, .92), 6, dis=.35, ink=False), E(Z(4), 'aristotle', .90, .62, 7), P(Z(4, 1), 'vincent', (.5, .34, .70), (.5, .32, .46), 5), P(Z(5), 'scribe', full, (.45, .45, .74), 6), S(Z(5, 1), 'b11', full, (.56, .56, .60), 7)]
    if sid == 'kepler':
        o = Z(4); return [card(12, Z(0, 1)), P(Z(0, 1), 'retro', full, (.5, .5, .74), 5.5), P(Z(1), 'helio', (.5, .50, 1.), (.5, .46, .70), 7), P(Z(1, 1), 'helio2', (.5, .5, .76), (.5, .5, .50), 5), P(Z(2), 'kepler', full, (.25, .42, .46), 5), P(Z(2, 1), 'quadrant', (.5, .40, 1.), (.5, .45, .74), 4), E(Z(2, 2), 'tycho', .98, .70, 7), dict(P(Z(3), None, d=40), draw='mars', mars=dict(circle=0., egg=w(3, 'egg') - Z(3) - .2, ellipse=Z(4, n_(4) - 1) - Z(3)), note=None), P(Z(5), 'kepler', (.25, .42, .46), (.25, .41, .36), 4), S(Z(5, 1), 'b12', (.5, .42, .84), (.5, .42, .77), 7)]
    if sid == 'left': return [S(0, 'b13', (.60, .40, .78), (.65, .37, .71), 4.2), P(Z(1), 'harvest', full, (.5, .6, .62), 5), P(Z(1, 1), 'harvest', (.76, .72, .40), (.78, .70, .28), 5), P(Z(1, 2), 'wedding', full, (.42, .6, .60), 6), P(Z(2), 'wedding', (.62, .36, .40), (.63, .34, .26), 7), P(Z(2, 1), 'masaccio', (.5, .21, .64), (.5, .19, .46), 5), E(Z(3), 'sofonisba', .98, .74, 5), P(Z(3, 1), 'sofonisba', (.34, .30, .68), (.32, .28, .50), 6), P(Z(3, 2), 'chess', full, (.5, .45, .70), 5), P(Z(3, 3), 'chess', (.44, .40, .44), (.43, .37, .30), 6), P(Z(4), 'athens', (.5, .46, .62), (.5, .50, .40), 6), E(Z(4, 1), 'michelet', 1., .76, 7),
        S(Z(5), 'e13', full, (.56, .5, .86), 5, card=13), P(Z(5, 1), 'eggs', (.5, .5, 1.), (.5, .5, .90), 9, dis=.8, note=None), P(Z(6), 'eggs', (.36, .66, .44), (.34, .69, .30), 6), P(w(6, 'room') - .5, 'eggs', (.5, .5, .90), (.48, .5, .72), 4), P(w(6, 'weight') - .7, 'eggs', (.14, .50, .34), (.14, .51, .26), 2.5), P(w(6, 'shadow') - .5, 'eggs', (.60, .84, .32), (.585, .855, .20), 5),
        P(Z(7), 'masaccio', (.5, .26, .96), (.5, .20, .70), 7), P(Z(7, 1), 'eggs', (.55, .42, .80), (.62, .36, .56), 6, dis=.7, note=None), P(Z(8), 'eggs', (.66, .33, .50), (.66, .28, .32), 11, dis=.5), P(Z(9), 'eggs', (.5, .5, 1.), (.46, .55, .72), 8, dis=.9, note=None), P(Z(9, n_(9) - 1), 'eggs', (.50, .68, .44), (.52, .715, .20), 9, dis=.9, note=None)]
    if sid == 'end': return [Q(0, 'bal', lambda u, a=s.e(0) + .15: 0 if u < a else clamp((u - a) * 15, 0, 33), full, full, 9, first='lie', dis=.9)]
def beats():
    """Every beat of the film with its time, in order."""
    o = []
    for s in timeline()['S']:
        B = sorted((b for b in plan(s.id) if b), key=lambda b: b['t'])
        for b in B: o.append(dict(b, at=s.start + max(b['t'], 0.), cam=tuple((s.start + q[0], *q[1:]) for q in b['cam']), sid=s.id, s0=s.start))
    return o
_b = None
def all_beats():
    global _b
    if _b is None: _b = beats()
    return _b
def cam_at(cam, t):
    (t0, *a), (t1, *b) = cam[0], cam[-1]; u = glide((t - t0) / (t1 - t0)); x = [lerp(p, q, u) for p, q in zip(a, b)]; x[2] = math.exp(lerp(math.log(a[2]), math.log(b[2]), u)); return x            # the size changes evenly to the eye
def view(slot, b, t):
    u = t - b['at']; k = b['k']; v = clamp(u / max(b['cam'][-1][0] - b['cam'][0][0], 1e-3), 0, 1.4) - .5
    if b.get('draw'): return draw_image(slot, orbit(t, b))
    if 'seq' in b: n, f = b['seq']; i = int(round(f(u))); k = f'{n}{i:02d}'
    return draw_plate(slot, k, cam_at(b['cam'], t), tuple(q * v * 2 for q in b['push']))
def words_on(im, b, t):
    u = t - b['at']
    if b.get('title'): s = timeline()['by']['title']; a = ss(.5, 1., u) * (1 - ss(s.dur - .5, s.dur, u)); big(im, [('The Renaissance', 110, 380, 142, 600, 1., 0.), ('in a Dozen Eggs', 116, 492, 94, -600, 1., 0.), ('一打鸡蛋里的文艺复兴', 118, 596, 60, 600, .96, 0.)], a, True)
    if b.get('card'):
        i = b['card']; en, zh, when = CARDS[i]; a = ss(.35, .8, u) * (1 - ss(4.6, 5.1, u)); big(im, [(str(i), 116, 320, 250, 500, 1., 0.), (en, 126, 430, 92, -560, 1., 0.), (zh, 128, 505, 50, 600, .95, 0.), (when, 128, 575, 40, 500, .85, 0.)], a, i in DARK)
    return im
def picture_at(t, words_=True):
    B = all_beats(); i = max(j for j, b in enumerate(B) if b['at'] <= t + 1e-6); b = B[i]; p_ = B[i - 1] if i else b; u = ss(0, 1, (t - b['at']) / b['dis']) if i and b['dis'] > .02 else 1.; nx = B[i + 1] if i + 1 < len(B) else None; v = view(0, b, t); u < 1 and view(1, p_, t); light = float(not b['ink']) * u + (float(not p_['ink']) * (1 - u) if u < 1 else 0.)
    s = at(t); talk = max([ss(l['start'] - .5, l['start'] - .05, t) * (1 - ss(l['end'] + .2, l['end'] + .7, t)) for l in s.lines] or [0.]); end = timeline()['duration']; fade = ss(0, .8, t) * (1 - ss(end - 1.0, end - .1, t))
    im = finish(u, fade, light * (.45 + .55 * talk), light * 1.5 if b['note'] else 0., t)
    if b.get('rays'): im = lines(im, v, b, t - b['at'], 1 - ss(nx['at'] - .4, nx['at'], t))
    if not words_: return im
    im = words_on(im, b, t)
    if b['note']:
        same = i and p_['note'] == b['note']; more = nx and nx['note'] == b['note']; note(im, *b['note'], (1. if same else ss(b['at'] + .25, b['at'] + .6, t)) * (1. if more or not nx else 1 - ss(nx['at'] - .25, nx['at'], t)) * fade, not b['ink'])
    return caption(im, t, light > .5)
