"""The places and the things in them."""
import numpy as np, skia, pathlib
from shapes import *
from engine import norm

HERE = pathlib.Path(__file__).resolve().parent; FD = HERE / 'build/fonts'
TEAL, DEEP, CORAL, CREAM, MUST, PLUM, INK, BRASS = '#2a7f86', '#1d4d63', '#ee6a4c', '#f3e6cc', '#f0ae35', '#5b3a6e', '#120f1c', '#d9a441'
_tf = {}


def font(name, size, wght=None):
    k = (name, wght)
    if k not in _tf:
        t = skia.Typeface.MakeFromFile(str(FD / name))
        if wght: v = skia.FontArguments.VariationPosition; t = t.makeClone(skia.FontArguments().setVariationDesignPosition(v(skia.FontArguments.VariationPosition.Coordinates([skia.FontArguments.VariationPosition.Coordinate(0x77676874, wght)]))))
        _tf[k] = t
    f = skia.Font(_tf[k], size); f.setSubpixel(True); f.setEdging(skia.Font.Edging.kAntiAlias); return f


def ck(h, a=255): r = (col(h) * 255).astype(int); return skia.Color(int(r[0]), int(r[1]), int(r[2]), int(a))
def pen(h, a=255, w=0): p = skia.Paint(Color=ck(h, a), AntiAlias=True); (p.setStyle(skia.Paint.kStroke_Style), p.setStrokeWidth(w), p.setStrokeCap(skia.Paint.kRound_Cap)) if w else None; return p


def text(c, s, x, y, f, h, align=0., track=0.):
    w = [f.measureText(ch) + track for ch in s] if track else [f.measureText(s)]; X = x - (sum(w) - track) * align
    if not track: c.drawString(s, X, y, f, pen(h)); return w[0]
    for ch, q in zip(s, w): c.drawString(ch, X, y, f, pen(h)); X += q
    return sum(w)


def card(w, h, draw, bg=None):
    s = skia.Surface(w, h); c = s.getCanvas(); c.clear(ck(bg) if bg else 0); draw(c); return s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)


class Kit:
    """Collects parts of a set and gives each its own line id."""
    def __init__(s): s.m = []; s.i = 0
    def add(s, m, M=None, c=None):
        if isinstance(m, list): m = merge(m)
        m = dict(m) if M is None else move(m, M); u, inv = np.unique(np.round(m['I'], 2), return_inverse=True); m['I'] = (((s.i + inv.ravel()) % 150) * .1 + .1).astype('f4'); s.i += len(u)
        if c is not None: m = paint(m, c)
        s.m.append(m); return s
    def done(s): return merge(s.m)


def ring_wall(w, y0, y1, holes, d=.3, c=TEAL, n=72):
    """A wall in the xy plane with round holes [(x, y, r)], cut into one panel for each hole."""
    out = []; xs = np.linspace(-w / 2, w / 2, len(holes) + 1) if holes else []
    for (hx, hy, r), a, b in zip(holes, xs[:-1], xs[1:]):
        t = np.unique(np.r_[np.linspace(-np.pi, np.pi, n + 1), [np.arctan2(y - hy, x - hx) for x in (a, b) for y in (y0, y1)]]); ct, st = np.cos(t), np.sin(t)
        k = np.minimum(np.where(ct > 0, (b - hx) / np.maximum(ct, 1e-6), (a - hx) / np.minimum(ct, -1e-6)), np.where(st > 0, (y1 - hy) / np.maximum(st, 1e-6), (y0 - hy) / np.minimum(st, -1e-6))); I = np.stack([hx + ct * r, hy + st * r], 1); O = np.stack([hx + ct * k, hy + st * k], 1); m = len(t); i = np.arange(m - 1)
        P = np.r_[np.c_[I, np.full(m, d / 2)], np.c_[O, np.full(m, d / 2)], np.c_[I, np.full(m, d / 2)], np.c_[I, np.full(m, -d / 2)]]; N = np.r_[np.tile([0, 0, 1.], (2 * m, 1)), np.tile(np.c_[-ct, -st, 0 * t], (2, 1))]
        out.append(mesh(P, N, np.r_[np.stack([i, i + m, i + m + 1], 1), np.stack([i, i + m + 1, i + 1], 1), np.stack([i, i + 1, i + m + 1], 1) + 2 * m, np.stack([i, i + m + 1, i + m], 1) + 2 * m], c, 1.))
    return merge(out)


# ---------- pictures ----------
def moon_disc():
    n = 1024
    def d(c):
        c.drawCircle(n / 2, n / 2, n / 2 - 2, pen('#f6edd2')); c.save(); p = skia.Path(); p.addCircle(n / 2, n / 2, n / 2 - 2); c.clipPath(p, doAntiAlias=True); r = np.random.default_rng(8)
        for x, y, a, b, q in ((330, 330, 170, 130, -.3), (560, 300, 120, 100, .2), (420, 560, 190, 120, .4), (690, 470, 110, 150, .1), (250, 500, 90, 130, 0), (620, 680, 90, 60, .3)):
            c.save(); c.translate(x, y); c.rotate(np.degrees(q)); c.drawOval(skia.Rect(-a, -b, a, b), pen('#dccfae')); c.restore()
        for _ in range(70):
            a, q = r.uniform(0, 6.28), np.sqrt(r.uniform(0, 1)) * n * .47; s = r.uniform(5, 26) * r.uniform(.5, 1.4); x, y = n / 2 + np.cos(a) * q, n / 2 + np.sin(a) * q; c.drawCircle(x, y, s, pen('#c9b993')); c.drawCircle(x + s * .16, y + s * .16, s * .82, pen('#ece1c2'))
        for i in range(9): a = i * .7 + .3; c.drawLine(470 + np.cos(a) * 40, 800 + np.sin(a) * 40, 470 + np.cos(a) * (120 + 40 * (i % 3)), 800 + np.sin(a) * (120 + 40 * (i % 3)), pen('#fffaf0', 150, 5))
        c.drawCircle(470, 800, 32, pen('#fffaf0'));
        # the towns on the Moon
        for _ in range(46): a = r.normal(0, 1, 2); c.drawCircle(660 + a[0] * 62, 610 + a[1] * 30, r.uniform(1.6, 3.6), pen('#ff9a3c'))
        c.drawCircle(n * .5 + 250, n * .5 + 210, n * .74, pen('#ff0000', 0)); sh = skia.Path(); sh.addCircle(n / 2, n / 2, n / 2); s2 = skia.Path(); s2.addCircle(n / 2 - 120, n / 2 - 90, n * .53); sh = skia.Op(sh, s2, skia.PathOp.kDifference_PathOp); c.drawPath(sh, pen('#8f8fa8', 120)); c.restore()
    return card(n, n, d)


def earth_disc():
    n = 1024; r = np.random.default_rng(3)
    def d(c):
        p = skia.Path(); p.addCircle(n / 2, n / 2, n / 2 - 2); c.clipPath(p, doAntiAlias=True); c.clear(ck('#2f86c9'))
        for x, y, s, k in ((300, 330, 190, 7), (420, 620, 140, 8), (720, 380, 230, 9), (760, 700, 100, 6), (250, 820, 80, 5)):
            q = skia.Path(); m = 26; a = np.linspace(0, 2 * np.pi, m, endpoint=False); R = s * (1 + .30 * np.sin(a * 3 + k) + .16 * np.sin(a * 5 + 2 * k)); q.addPoly([skia.Point(float(x + np.cos(t) * g), float(y + np.sin(t) * g * .8)) for t, g in zip(a, R)], True); c.drawPath(q, pen('#5fae6b')); 
        for _ in range(22): x, y, w = r.uniform(80, 940), r.uniform(80, 940), r.uniform(80, 230); c.drawRoundRect(skia.Rect(x - w, y - 13, x + w, y + 13), 13, 13, pen('#ffffff', 235)); c.drawRoundRect(skia.Rect(x - w * .5, y - 32, x + w * .7, y - 8), 12, 12, pen('#ffffff', 235))
        sh = skia.Path(); sh.addCircle(n / 2, n / 2, n / 2); s2 = skia.Path(); s2.addCircle(n / 2 - 150, n / 2 - 110, n * .55); c.drawPath(skia.Op(sh, s2, skia.PathOp.kDifference_PathOp), pen('#14264d', 170))
    return card(n, n, d)


def terrazzo():
    n = 2048; r = np.random.default_rng(2)
    def d(c):
        c.clear(ck('#e7b7a0'))
        for i, (q, h) in enumerate(((930, '#efd6bd'), (700, '#d98f7c'), (470, '#f3e2ca'), (250, '#d98f7c'))): c.drawCircle(n / 2, n / 2, q, pen(h)); c.drawCircle(n / 2, n / 2, q, pen(BRASS, 255, 7))
        for i in range(12): a = i * np.pi / 6; c.drawLine(n / 2 + np.cos(a) * 470, n / 2 + np.sin(a) * 470, n / 2 + np.cos(a) * 1500, n / 2 + np.sin(a) * 1500, pen(BRASS, 255, 6))
        for _ in range(5200): x, y = r.uniform(0, n, 2); s = r.uniform(1.4, 4.6); c.save(); c.translate(x, y); c.rotate(r.uniform(0, 180)); c.drawRect(skia.Rect(-s, -s * .6, s, s * .6), pen(['#8a5a5a', '#fff6e4', '#b9705f', '#6f8f93'][r.integers(4)], 200)); c.restore()
    return card(n, n, d)


def skyline(w=2048, h=512, seed=5, c0='#16365a', lit='#ffd98a', dens=.22):
    r = np.random.default_rng(seed)
    def d(c):
        x = 0
        while x < w:
            q = int(r.uniform(36, 120)); g = h * r.uniform(.25, .92) * (.6 + .4 * np.sin(x / w * 7 + seed) ** 2); c.drawRect(skia.Rect(x, h - g, x + q, h), pen(c0)); k = r.integers(4)
            if k == 0: c.drawRect(skia.Rect(x + q / 2 - 2, h - g - 40, x + q / 2 + 2, h - g), pen(c0))
            if k == 1: c.drawOval(skia.Rect(x, h - g - q * .4, x + q, h - g + q * .4), pen(c0))
            for a in range(int(x) + 7, int(x + q) - 8, 13):
                for b in range(int(h - g) + 12, h, 17):
                    if r.random() < dens: c.drawRect(skia.Rect(a, b, a + 6, b + 9), pen(lit, 235))
            x += q + int(r.uniform(-8, 14))
    return card(w, h, d)


def gradient(top, bot, stars=0, seed=1, w=1024, h=1024, mid=None):
    t = np.linspace(0, 1, h)[:, None]; a, b = col(top), col(bot); C = a * (1 - t) + b * t
    if mid is not None: m = col(mid); C = np.where(t < .5, a * (1 - t * 2) + m * t * 2, m * (2 - 2 * t) + b * (2 * t - 1))
    im = np.repeat(np.c_[C, np.ones(h)][:, None], w, 1); r = np.random.default_rng(seed)
    for _ in range(stars): y, x = r.integers(2, h - 2), r.integers(2, w - 2); s = r.uniform(.35, 1); im[y, x, :3] = im[y, x, :3] * (1 - s) + s; 
    return (im * 255).astype('u1')


def poster(kind):
    J, R = 'Jost.ttf', 'Righteous.ttf'
    def smile(c, x, y, r, h=INK, bg=MUST): c.drawCircle(x, y, r, pen(bg)); c.drawCircle(x, y, r, pen(h, 255, r * .06)); [c.drawOval(skia.Rect(x + s * r * .32 - r * .07, y - r * .36, x + s * r * .32 + r * .07, y - r * .06), pen(h)) for s in (-1, 1)]; c.drawArc(skia.Rect(x - r * .55, y - r * .5, x + r * .55, y + r * .58), 20, 140, False, pen(h, 255, r * .09))
    def a(c): c.clear(ck('#f6e3b8')); c.drawRect(skia.Rect(0, 0, 720, 150), pen(CORAL)); text(c, 'ELSEWHERE', 360, 105, font(R, 92), '#fff8ec', .5); smile(c, 360, 430, 200); text(c, 'NOBODY HAS', 360, 750, font(J, 78, 800), INK, .5); text(c, 'EVER COMPLAINED', 360, 835, font(J, 72, 800), INK, .5); text(c, '11 million happy passengers a day', 360, 915, font(J, 36, 500), '#7a3a30', .5)
    def b(c):
        c.clear(ck('#17324f')); c.drawCircle(360, 400, 230, pen('#f6edd2')); [c.drawCircle(x, y, r, pen('#d8caa6')) for x, y, r in ((280, 330, 60), (430, 440, 80), (400, 280, 36), (270, 480, 40))]; text(c, 'THE MOON', 360, 770, font(R, 100), '#ffd98a', .5); text(c, 'Be there already.', 360, 850, font(J, 52, 500), '#fff8ec', .5)
    def g(c): c.clear(ck('#37b4a4')); c.drawRect(skia.Rect(0, 520, 720, 960), pen('#f3d79a')); c.drawCircle(520, 210, 90, pen('#ffd84f')); [c.drawArc(skia.Rect(i * 120 - 60, 470, i * 120 + 60, 560), 0, 180, True, pen('#37b4a4')) for i in range(7)]; c.drawLine(230, 420, 260, 800, pen('#8a4a2e', 255, 12)); c.drawArc(skia.Rect(60, 290, 420, 600), 185, 170, True, pen('#ee4f6a')); text(c, 'THE SEASIDE', 360, 890, font(R, 88), '#17324f', .5)
    return card(720, 960, dict(complain=a, moon=b, sea=g)[kind])


DEST = ['THE MOON', 'LISBON', 'KYOTO', 'LAS VEGAS', 'CAIRO', 'YOUR MOTHER', 'THE SEASIDE', 'REYKJAVIK']
def board(seed=None, roll=0.):
    """The split-flap board. Everything on it has arrived."""
    r = np.random.default_rng(seed or 0); AZ = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ '
    def d(c):
        c.clear(ck('#171522')); text(c, 'DEPARTURES', 60, 84, font('Righteous.ttf', 64), '#ffd98a'); f = font('Jost.ttf', 52, 600)
        for i, w in enumerate(DEST):
            s = f'{i + 1:<3}{w:<13}{"ARRIVED":<8}'; y = 122 + i * 74
            for j, ch in enumerate(s):
                x = 50 + j * 45; c.drawRoundRect(skia.Rect(x, y, x + 41, y + 64), 5, 5, pen('#262335')); q = AZ[r.integers(27)] if r.random() < roll else ch; text(c, q, x + 20.5, y + 51, f, '#fff3d6' if j < 16 else '#7fe0c0', .5); c.drawLine(x, y + 32, x + 41, y + 32, pen('#171522', 255, 2))
    return card(1176, 740, d)


def sign(s, w, h, f=('Righteous.ttf', 100), fg='#fff8ec', bg=CORAL, y=None, r=0, track=0., rim=None):
    def d(c):
        c.drawRoundRect(skia.Rect(0, 0, w, h), r, r, pen(bg)); L = s.split('\n'); F = font(*f)
        if rim: c.drawRoundRect(skia.Rect(8, 8, w - 8, h - 8), r, r, pen(rim, 255, 6))
        for i, q in enumerate(L): text(c, q, w / 2, (y or h / 2 + f[1] * .35) + (i - (len(L) - 1) / 2) * f[1] * 1.15, F, fg, .5, track)
    return card(w, h, d)


def postcard(front=True, words='Wish you were here.', who='Maud', to=('The Staff', 'Elsewhere'), sea=True):
    def a(c):
        c.clear(ck('#fff8ec')); c.save(); c.clipRect(skia.Rect(24, 24, 936, 616)); c.clear(ck('#7fd0dc')); c.drawCircle(700, 190, 70, pen('#ffe08a')); c.drawRect(skia.Rect(0, 300, 960, 640), pen('#2f8fb0')); [c.drawLine(x, 330 + 26 * i, x + 90, 330 + 26 * i, pen('#bfeaf0', 220, 5)) for i in range(6) for x in np.arange(40 + (i % 2) * 90, 960, 190)]
        q = skia.Path(); q.moveTo(0, 560); q.cubicTo(300, 430, 600, 560, 960, 470); q.lineTo(960, 640); q.lineTo(0, 640); c.drawPath(q, pen('#f3d79a')); c.drawLine(250, 330, 285, 560, pen('#8a4a2e', 255, 9)); c.drawArc(skia.Rect(120, 250, 380, 470), 180, 172, True, pen('#ee4f6a')); c.restore()
    def m(c): c.clear(ck('#fff8ec')); c.save(); c.clipRect(skia.Rect(24, 24, 936, 616)); c.clear(ck('#141433')); c.drawCircle(480, 290, 170, pen('#2f86c9')); c.drawOval(skia.Rect(380, 190, 540, 280), pen('#5fae6b')); c.drawOval(skia.Rect(450, 300, 590, 390), pen('#5fae6b')); c.drawRect(skia.Rect(0, 500, 960, 640), pen('#e6dcc4')); [c.drawOval(skia.Rect(x - r, y - r * .35, x + r, y + r * .35), pen('#c9bb98')) for x, y, r in ((150, 560, 60), (420, 590, 40), (700, 550, 80), (860, 600, 40))]; c.restore()
    def b(c):
        c.clear(ck('#fff8ec')); c.drawLine(500, 60, 500, 580, pen('#9a8f86', 255, 3)); F = font('Kalam.ttf', 66); L = words.split('\n')
        for i, q in enumerate(L): text(c, q, 46, 230 + i * 84, F, '#2c3f7a')
        text(c, who, 270, 300 + len(L) * 84, F, '#2c3f7a'); [c.drawLine(550, y, 900, y, pen('#9a8f86', 255, 2)) for y in (360, 440, 520)]; [text(c, q, 560, 350 + i * 80, font('Kalam.ttf', 50), '#2c3f7a') for i, q in enumerate(to)]; c.drawRect(skia.Rect(760, 50, 900, 220), pen('#ee6a4c')); c.drawCircle(830, 135, 42, pen('#ffd98a')); [c.drawCircle(760, 200, r, pen('#3a3550', 190, 4)) for r in (60, 72)]
    return card(960, 640, (a if sea else m) if front else b)


def form(signed=False):
    def d(c):
        c.clear(ck('#fffaf0')); c.drawRect(skia.Rect(0, 0, 840, 120), pen(PLUM)); text(c, 'FORM 41-R', 44, 82, font('Righteous.ttf', 62), '#fff8ec'); text(c, 'RECEIPT: VOLUNTARY TIDYING', 44, 190, font('Jost.ttf', 42, 700), INK); r = np.random.default_rng(1)
        y = 240
        for i in range(24): c.drawLine(44, y, 44 + r.uniform(560, 750) * (.5 if i % 6 == 5 else 1), y, pen('#a59aa6', 255, 6)); y += 27 + (18 if i % 6 == 5 else 0)
        text(c, 'I, the receipt, agree not to have stayed.', 44, 1030, font('Jost.ttf', 40, 500), INK); c.drawLine(44, 1140, 560, 1140, pen(INK, 255, 5)); text(c, 'Sign here', 44, 1185, font('Jost.ttf', 34, 500), '#7a6f7a'); text(c, 'X', 52, 1130, font('Kalam.ttf', 60), CORAL)
    return card(840, 1220, d)


def crossword():
    r = np.random.default_rng(6)
    def d(c):
        c.clear(ck('#f4ecd8')); text(c, 'THE EVENING POST', 40, 70, font('SpecialElite.ttf', 48), INK)
        for i in range(11):
            for j in range(11): b = (i * 7 + j * 5 + i * j) % 9 in (0, 4); x, y = 40 + j * 42, 110 + i * 42; c.drawRect(skia.Rect(x, y, x + 42, y + 42), pen(INK if b else '#fffaf0')); c.drawRect(skia.Rect(x, y, x + 42, y + 42), pen(INK, 255, 2)); (not b and r.random() < .6) and text(c, 'ABCDEFGHILMNOPRSTUW'[r.integers(19)], x + 21, y + 34, font('Kalam.ttf', 34), '#2c3f7a', .5)
        [c.drawLine(540, y, 540 + r.uniform(180, 300), y, pen('#a59aa6', 255, 5)) for y in range(120, 560, 24)]
    return card(880, 600, d)


# ---------- things ----------
def bulb(on='#fff4d0', cap_c='#c9c2b4'): return merge(lathe([(0, 0), (.011, .002), (.0145, .008), (.0145, .032), (.012, .036)], 20, cap_c, 1., GLOSS), lathe([(.012, .036), (.016, .044), (.026, .062), (.030, .080), (.027, .098), (.016, .111), (0, .115)], 24, on, 1.3, GLOSS, crease=180))
def lampglass(c): return lathe([(.05, .0), (.075, .05), (.095, .12), (.085, .19), (.05, .24), (0, .255)], 28, c, 1.3, GLOSS, crease=180)


def booth_mesh(shell=CORAL, dark='#c94f3a', inner='#ffd9c4', number=True):
    """The shell with its open front. The door and the lamps are put on separately."""
    k = Kit(); o = np.radians(46); R, r = .86, .78; arc = 2 * np.pi - 2 * o
    k.add(lathe([(R, .12), (R, 2.36)], 72, shell, 1., GLOSS, arc=arc, start=o)); k.add(lathe([(r, 2.36), (r, .12)], 72, inner, 1., arc=arc, start=o))
    for s in (1, -1): a = s * o; k.add(move(box(.10, 2.24, .05, .012, dark, 1., GLOSS), tr(np.sin(a) * (R + r) / 2, .12, np.cos(a) * (R + r) / 2) @ rot('y', a + np.pi / 2)))
    k.add(cyl(.98, .12, '#8b7f8f', b=.02)); k.add(cyl(.76, .13, '#fff0dc', b=.004)); k.add(lathe([(0, 2.36), (R + .06, 2.36), (R + .08, 2.40), (R + .08, 2.60), (R + .02, 2.66), (.62, 2.84), (.34, 2.93), (0, 2.95)], 72, shell, 1., GLOSS)); k.add(lathe([(R + .082, 2.45), (R + .092, 2.46), (R + .092, 2.54), (R + .082, 2.55)], 72, BRASS, 1., GLOSS)); k.add(lathe([(0, 2.33), (.76, 2.33), (.77, 2.355)], 60, '#fff6e6', 1.))
    for x in (-.24, .24): k.add(move(merge(cyl(.095, .05, '#8b7f8f', b=.01), cyl(.062, .09, '#c9c2b4', 1.5, GLOSS)), tr(x, 2.89, 0)))
    for y in (.30, .55, .80): k.add(lathe([(R + .004, y), (R + .014, y + .008), (R + .014, y + .03), (R + .004, y + .038)], 72, dark, 1., arc=arc, start=o))
    return k.done()


def door_mesh():
    """A curved pane in a frame; it slides round inside the shell."""
    o = np.radians(46); R = .82; a = np.linspace(-o, o, 24); f = lambda y: tube([(np.sin(t) * R, y, np.cos(t) * R) for t in a], .016, 8, '#8b7f8f', 1., GLOSS); g = lambda t: tube([(np.sin(t) * R, .15, np.cos(t) * R), (np.sin(t) * R, 2.33, np.cos(t) * R)], .018, 8, '#8b7f8f', 1., GLOSS); return merge(f(.16), f(2.32), g(-o), g(0.), g(o))


def pane():
    o = np.radians(46); m = lathe([(.815, .16), (.815, 2.32)], 24, '#ffffff', 1., arc=2 * o, start=-o); a = (np.arctan2(m['P'][:, 0], m['P'][:, 2]) + o) / (2 * o); m['R'] = np.stack([a, (m['P'][:, 1] - .16) / 2.16, 0 * a], 1).astype('f4'); return m


def present(c='#e8437f', r='#fff8ec'):
    k = Kit(); k.add(box(.30, .22, .30, .008, c)); k.add(box(.314, .05, .314, .006, c), tr(0, .185, 0)); k.add(box(.05, .242, .318, .002, r)); k.add(box(.318, .242, .05, .002, r), tr(0, -.0005, 0))
    for s in (-1, 1):
        a = np.linspace(0, 2 * np.pi, 22); k.add(tube(np.stack([s * (.012 + (1 - np.cos(a)) * .055), .245 + np.sin(a) * .035 + (1 - np.cos(a)) * .022, np.sin(a * .5) * .012], 1), .0125, 8, r, 1.)); k.add(tube([(0, .245, 0), (s * .05, .243, .05), (s * .10, .245, .11)], .010, 8, r, 1.))
    k.add(ball(.024, r, n=14), tr(0, .252, 0)); return k.done()


def plant(seed=4):
    """A big-leaved office plant. Leaf by leaf, so that one can droop."""
    pot = merge(lathe([(0, 0), (.24, 0), (.30, .40), (.33, .41), (.33, .47), (.29, .47), (.28, .42), (0, .42)], 44, '#fff0dc', 1.), lathe([(.268, .16), (.274, .165), (.290, .27), (.284, .275)], 44, CORAL, 1.3), cyl(.275, .03, '#4a3040', 1.6)); pot['P'][pot['I'] == 1.6, 1] += .41
    r = np.random.default_rng(seed); L = []; leaf = []
    for s in np.linspace(0, 1, 15): leaf.append((np.sin(np.pi * s ** .72) * .17, s))
    lp = np.array([(x, y) for x, y in leaf] + [(-x, y) for x, y in leaf[::-1]]) * [1, .62]; F = plate(lp[:-1], .008, '#ffffff', 1.); u = F['P'][:, 1] / .62; F['P'][:, 2] += (-.20 * u ** 2 + np.abs(F['P'][:, 0]) * .30).astype('f4')
    rib = tube([(0, y, -.20 * (y / .62) ** 2 + .007) for y in np.linspace(.0, .58, 8)], .006, 6, '#bfe3a0', 1.5, caps=False); n = 13
    for i in range(n): a = i * 2.4; h = .75 + .75 * (i / n) + r.uniform(-.08, .08); out = .42 - .24 * (i / n) + r.uniform(-.03, .05); L.append(dict(a=a, h=h, out=out, tilt=1.0 - .75 * (i / n), c=['#2f9a63', '#3bb074', '#27835a', '#4fbf7f'][i % 4], s=r.uniform(.72, 1.0)))
    return dict(pot=pot, leaf=merge(F, rib), leaves=L, stem=tube([(0, 0, 0), (0, 1, 0)], .012, 8, '#3b7f52', 1.))


def put_plant(S, P, M, droop=None, sway=0., t=0.):
    S.put(P['pot'], M)
    for i, l in enumerate(P['leaves']):
        w = np.sin(t * 1.3 + i * 1.7) * .02 * sway; dr = droop[1] if droop and droop[0] == i else 0.; d = np.array([np.sin(l['a']), 0, np.cos(l['a'])]); o = d * l['out'] * (1 + dr * .1); top = np.array([0, l['h'] * (1 - .22 * dr), 0]) + o; g = S.group()
        S.put(P['stem'], M, bend=[(0, .43, 0, 1), (*(d * .02 + [0, l['h'] * .7, 0]), 1), (*(top - d * .10 + [0, .05, 0]), .9), (*top, .7)], group=g); y = norm(d * np.sin(l['tilt'] + dr * 1.3 + w) + UP3 * np.cos(l['tilt'] + dr * 1.3 + w)); X = frame(top, y, np.cross(UP3, d)); S.put(P['leaf'], M @ X @ sc(l['s']), tint=l['c'], group=g)


UP3 = np.array([0, 1., 0])


def ladder():
    k = Kit()
    for z, h in ((.0, 1.0), (.52, 1.0)):
        for x in (-.22, .22): k.add(tube([(x * 1.2, 0, z * 1.0 + (0 if z else 0)), (x, 1.55, .26)], .021, 8, '#f2c14e' if z == 0 else '#c9c2b4', 1.))
    for i in range(5): y = .27 + i * .30; z = .26 * y / 1.55; k.add(box(.52 - .05 * y, .028, .10, .004, '#fff0dc'), tr(0, y, z))
    k.add(box(.44, .035, .24, .006, '#fff0dc'), tr(0, 1.55, .26)); return k.done()


def cake_rows(n=9): return [('#f7a8bd' if i % 2 == 0 else '#fff3df') for i in range(n)]


def cake_tower(tiers=9, r0=.30, h=.17):
    """A birthday cake for one sixth of the weight."""
    k = Kit(); y = 0
    for i in range(tiers):
        r = r0 * (1 - .055 * i); c = '#f7a8bd' if i % 2 == 0 else '#fff3df'; k.add(cyl(r, h, c, b=.02, n=44), tr(0, y, 0)); k.add([move(ball(.030, '#fffaf4', n=12), tr(np.sin(a) * (r + .004), y + .006, np.cos(a) * (r + .004))) for a in np.linspace(0, 2 * np.pi, max(int(24 * r / r0), 8), endpoint=False)]); y += h
    for m in k.m: pass
    out = k.done(); return out, y, r0 * (1 - .055 * (tiers - 1))


def slice_mesh(H=.62, layers=7):
    """One slice of it, as a soft body: rest y runs to H; soften() moves the points."""
    out = []; A = np.radians(34); L = .26; ny = 6
    pr = [(0, 0)] + [(np.sin(a) * L, np.cos(a) * L) for a in np.linspace(-A / 2, A / 2, 9)]; pr = np.array(pr)
    for i in range(layers):
        y0, y1 = H * i / layers, H * (i + 1) / layers; c = '#f7a8bd' if i % 2 == 0 else '#fff3df'; n = len(pr); q = np.roll(pr, -1, 0); t = q - pr; nn = np.c_[t[:, 1], 0 * t[:, 0], -t[:, 0]]; nn /= np.linalg.norm(nn, axis=1, keepdims=True); ys = np.linspace(y0, y1, ny); P, N, F = [], [], []
        if np.sum(nn[:, [0, 2]] * ((pr + q) / 2 - pr.mean(0))) < 0: nn = -nn
        for j in range(n):
            for y in ys: P += [(pr[j, 0], y, pr[j, 1]), (q[j, 0], y, q[j, 1])]; N += [nn[j]] * 2
            b = j * 2 * ny
            for a in range(ny - 1): e = b + a * 2; F += [(e, e + 1, e + 3), (e, e + 3, e + 2)]
        b = len(P); P += [(x, y1, z) for x, z in pr]; N += [(0, 1, 0)] * n; F += [(b, b + j, b + j + 1) for j in range(1, n - 1)]; out.append(mesh(P, N, F, c, 1. + (i % 2) * .3))
    for z in (.10, .20): out.append(move(ball(.026, '#fffaf4', 2., n=12), tr(0, H + .008, z)))
    out.append(move(ball(.030, '#d9394f', 2.4, GLOSS, n=14), tr(0, H + .032, .20))); m = merge(out); m['P0'] = m['P'].copy(); m['H'] = H; return m


def soften(m, k, lean=0., wob=0.):
    """k: 0 stands as on the Moon, 1 has met the Earth."""
    P = m['P0'].copy(); H = m['H']; y = np.clip(P[:, 1] / H, 0, 1.2); s = 1 - .66 * k; b = 1 + k * (.55 * np.sin(np.clip(y, 0, 1) * np.pi) + .42 * (1 - y)); c = np.array([0, .14]); 
    P[:, 0] = P[:, 0] * b + (lean * y ** 1.6 + wob * np.sin(y * 4.)) * H; P[:, 2] = (P[:, 2] - c[1]) * b + c[1] + k * .10 * y ** 2; P[:, 1] = P[:, 1] * s - k * .05 * y ** 2 * np.abs(P[:, 0]) * 4; m['P'] = P.astype('f4'); return m


def candle(): return merge(cyl(.012, .12, '#ffffff', 1., n=12), move(cyl(.0025, .02, INK, 1.3, n=6), tr(0, .12, 0)))
def flame(): return lathe([(0, 0), (.011, .010), (.014, .022), (.009, .040), (0, .062)], 14, '#ffd25a', 1., GLOW, crease=180)
def fork(): k = Kit(); k.add(tube([(0, 0, 0), (0, .10, .004), (0, .13, 0)], .0045, 8, '#cfd3da', k=GLOSS)); k.add(box(.030, .012, .005, .002, '#cfd3da', k=GLOSS), tr(0, .13, 0)); [k.add(tube([(x, .14, 0), (x, .185, .004)], .0026, 6, '#cfd3da', k=GLOSS)) for x in (-.012, -.004, .004, .012)]; return paint(k.done(), id=1.)
def dish(c='#fffaf4'): return lathe([(0, 0), (.075, 0), (.08, .006), (.135, .022), (.137, .027), (.08, .014), (0, .012)], 44, c, 1., GLOSS)
def balloon(c): return merge(lathe([(.012, -.02), (.0, 0), (.10, .10), (.155, .22), (.150, .32), (.09, .405), (0, .43)], 32, c, 1., GLOSS, crease=180), lathe([(0, .0), (.022, -.028), (0, -.028)], 12, c, 1.2))


def flowers():
    k = Kit(); r = np.random.default_rng(5); k.add(lathe([(.02, 0), (.10, .24), (.095, .24), (.015, .01)], 24, '#fff3df'))
    for i in range(9): a, q = i * 2.4, .028 * np.sqrt(i); x, z = np.cos(a) * q * 1.4, np.sin(a) * q * 1.4; h = .27 + .03 * (i % 3); k.add(ball(.034, ['#ffd84f', '#ff7a59', '#ffffff'][i % 3], n=12), tr(x, h, z)); k.add(ball(.014, '#8a4a2e', n=10), tr(x * 1.05, h + .03, z * 1.05))
    return k.done()


def suitcase(c='#3a8fa0'): k = Kit(); k.add(box(.52, .40, .20, .03, c)); [k.add(box(.03, .404, .206, .01, '#8a4a2e'), tr(x, -.002, 0)) for x in (-.15, .15)]; k.add(tube([(-.07, .40, 0), (-.06, .45, 0), (.06, .45, 0), (.07, .40, 0)], .012, 8, '#8a4a2e')); return k.done()
def mug(c='#fff8ec'): return merge(lathe([(0, 0), (.036, 0), (.038, .004), (.038, .085), (.034, .085), (.034, .07), (0, .07)], 28, c, 1.), tube([(.036, .068, 0), (.062, .062, 0), (.062, .028, 0), (.036, .022, 0)], .006, 8, c, 1.))


def bass():
    """A double bass, standing on its spike, strings towards +z."""
    def f(p):
        a = ell((0, .52, 0), (.33, .30, .30)); b = ell((0, 1.02, 0), (.25, .24, .30)); c = ell((0, .78, 0), (.19, .30, .30)); d = a.add(c, .05).add(b, .05).cut(cap((.36, .78, -.3), (.36, .78, .3), .13), .02).cut(cap((-.36, .78, -.3), (-.36, .78, .3), .13), .02); return np.maximum(d(p), np.abs(p[..., 2]) - .10)
    k = Kit(); k.add(solid(D(f), (-.36, .18, -.13), (.36, 1.30, .13), .012, '#b5652f', name='bass-body')); k.add(box(.055, .78, .045, .01, '#3a2433'), tr(0, 1.16, .075)); k.add(ball(.045, '#8a4a2e', n=16), tr(0, 1.98, .07)); k.add(box(.09, .30, .03, .01, '#3a2433'), tr(0, .34, .125)); k.add(box(.15, .09, .02, .005, '#e9c08a'), tr(0, .66, .12)); k.add(cyl(.012, .24, '#c9c2b4', n=10))
    for s in (-1, 1): k.add(tube([(s * .13, .64, .102), (s * .115, .72, .104), (s * .15, .82, .102), (s * .135, .90, .102)], .008, 8, '#2a1a1c')); k.add(cyl(.012, .10, '#d9a441', n=8), tr(s * .03, 1.86, .07) @ rot('z', -s * 1.57))
    for x in (-.018, -.006, .006, .018): k.add(tube([(x, .60, .150), (x * .8, 1.95, .105)], .0022, 5, '#f3e6cc', caps=False))
    return k.done()


def trumpet(): k = Kit(); k.add(tube([(0, 0, 0), (0, 0, .34)], .009, 10, '#f2c14e', k=GLOSS)); k.add(lathe([(.010, 0), (.013, .04), (.022, .085), (.062, .13), (.064, .134), (.02, .09)], 28, '#f2c14e', k=GLOSS), tr(0, 0, .34) @ rot('x', np.pi / 2)); k.add(tube([(0, 0, .10), (0, -.055, .08), (0, -.055, .30), (0, 0, .28)], .007, 8, '#f2c14e', k=GLOSS)); [k.add(cyl(.012, .075, '#e0a83a', n=12, k=GLOSS), tr(0, -.045, .15 + i * .03)) for i in range(3)]; return k.done()
def skis(): k = Kit(); [k.add(tube([(x, 0, 0), (x, 1.6, .02), (x, 1.80, .06), (x, 1.90, .15)], .02, 8, c)) for x, c in ((-.045, '#39b6b0'), (.045, '#39b6b0'))]; [k.add(box(.05, .12, .06, .01, '#e8437f'), tr(x, .85, .01)) for x in (-.045, .045)]; return move(k.done(), sc(1.6, 1, .8))


def rabbit():
    d = ell((0, .10, 0), (.075, .10, .09)).add(ell((0, .235, .03), (.062, .062, .065)), .03).add(cap((-.028, .28, .015), (-.045, .42, -.02), .020, .014), .01).add(cap((.028, .28, .015), (.050, .41, -.01), .020, .014), .01).add(ell((0, .06, -.09), (.028, .028, .028)), .01); m = solid(d, (-.12, -.02, -.14), (.12, .46, .14), .007, '#fffaf4', 1., name='rabbit')
    return merge(m, [move(ball(.010, INK, 1.4, GLOSS, 10), tr(s * .030, .25, .088)) for s in (-1, 1)], move(ball(.009, '#e8437f', 1.6, n=10), tr(0, .225, .096)))


# ---------- the hall ----------
def counter_edge(n=33):
    x = np.linspace(-1.65, 1.65, n); f = np.stack([x, -.46 + .34 * (x / 1.65) ** 2], 1); b = np.stack([x[::-1], .36 + .30 * (x[::-1] / 1.65) ** 2], 1); return f, b


def counter_mesh():
    k = Kit(); f, b = counter_edge(); P = np.r_[f, b]; flat = lambda s, h, c, y, kk=MATTE: k.add(plate(np.c_[P[:, 0] * s, -P[:, 1] * s], h, c, 1., kk), tr(0, y, 0) @ rot('x', -np.pi / 2))
    flat(1.0, .07, '#fff0dc', 1.06, GLOSS); flat(.985, .03, BRASS, 1.012); flat(.95, .10, '#1d4d63', .05); q = f * .94
    for i in range(len(q) - 1):
        a, c = q[i], q[i + 1]; m = (a + c) / 2; d = c - a; L = np.hypot(*d); k.add(box(L * .98, .90, .04, .012, TEAL if i % 2 else '#33929a', 1.), tr(m[0], .10, m[1]) @ rot('y', -np.arctan2(d[1], d[0])))
    for s in (-1, 1): e0, e1 = f[-1 if s > 0 else 0] * .94, b[0 if s > 0 else -1] * .94; k.add(box(.04, .90, abs(e1[1] - e0[1]), .01, TEAL), tr(e0[0], .10, (e0[1] + e1[1]) / 2))
    k.add(box(2.6, .03, .34, .005, '#8a4a2e'), tr(0, .72, .30)); return k.done()


def monitor_mesh():
    k = Kit(); k.add(solid(slab((0, 0, -.03), (.30, .235, .10), .07).add(slab((0, 0, -.16), (.20, .15, .10), .06), .06).cut(slab((0, .012, .09), (.235, .178, .05), .035), .01), (-.34, -.28, -.30), (.34, .28, .10), .009, '#fff0dc', name='crt')); k.add(cyl(.018, .012, CORAL, n=14, k=GLOSS), tr(.21, -.205, .062) @ rot('x', np.pi / 2)); k.add(cyl(.014, .012, BRASS, n=14, k=GLOSS), tr(.165, -.205, .062) @ rot('x', np.pi / 2)); return k.done()


def screen_mesh():
    """The glass of the monitor, a little domed. Rest x and y run from 0 to 1."""
    n = 14; u = np.linspace(-1, 1, n); X, Y = np.meshgrid(u, u); Z = -.005 * (X ** 2 + Y ** 2); P = np.stack([X * .232, Y * .175 + .012, Z + .056], -1).reshape(-1, 3); i = np.arange(n * n).reshape(n, n); q = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
    return mesh(P, np.tile([0, 0, 1.], (n * n, 1)), np.r_[q[:, [0, 1, 2]], q[:, [0, 2, 3]]], '#ffffff', 1., SCREEN, np.stack([(X + 1) / 2, (1 - Y) / 2, 0 * X], -1).reshape(-1, 3).astype('f4'))


def desk_lamp(): k = Kit(); k.add(cyl(.085, .02, BRASS, n=28, k=GLOSS)); k.add(tube([(0, 0, 0), (0, .30, 0), (.03, .37, 0), (.10, .38, 0)], .010, 8, BRASS, k=GLOSS)); k.add(move(lathe([(.045, .07), (.062, .06), (.125, -.03), (.120, -.032), (.05, .05)], 32, '#2f9a63', 1., GLOSS), tr(.12, .33, 0))); return k.done()
def terms_book(): k = Kit(); k.add(box(.30, .02, .23, .004, PLUM)); k.add(box(.285, .15, .215, .002, '#fff3df'), tr(.004, .02, 0)); k.add(box(.30, .02, .23, .004, PLUM), tr(0, .17, 0)); k.add(box(.02, .19, .23, .006, '#4a2e5c'), tr(-.145, 0, 0)); [k.add(box(.284, .0022, .217, 0, '#cdbfae'), tr(.006, .035 + i * .022, 0)) for i in range(6)]; return k.done()
def bell(): return merge(cyl(.05, .012, '#3a3550', 1., n=24), move(lathe([(.045, 0), (.044, .015), (.030, .036), (.008, .045), (.008, .054), (0, .055)], 28, BRASS, 1.3, GLOSS, crease=180), tr(0, .012, 0)))
def stamp_mesh(): return merge(box(.07, .03, .045, .006, '#3a3550'), move(lathe([(.012, 0), (.010, .03), (.022, .055), (.016, .08), (0, .086)], 20, '#8a4a2e', 1.4, GLOSS, crease=180), tr(0, .03, 0)))
def swivel_chair(): k = Kit(); k.add(cyl(.24, .07, '#8a4a2e', b=.02), tr(0, .50, 0)); k.add(cyl(.028, .5, '#c9c2b4', n=14)); [k.add(tube([(0, .06, 0), (np.sin(a) * .26, .03, np.cos(a) * .26)], .018, 8, '#c9c2b4')) for a in np.arange(5) * 1.2566]; return k.done()


BOOTHS = [((i - 7) * 2.35, 0, -4.55) for i in range(1, 13)]
COUNTER = tr(4.0, 0, 1.15); STAFF = (8.6, 0, 7.8); PLANT = (-1.05, 0, .55); BENCH = (-2.35, 0, .45)


class Hall:
    def __init__(s, E):
        s.E = E; k = Kit(); W = 34.
        w = ring_wall(W, 3.3, 12.6, [(-10.6, 8.1, 3.1), (0, 8.1, 3.75), (10.6, 8.1, 3.1)], .5, '#24606d'); k.add(move(w, tr(0, 0, -6.1)))
        for x, r in ((-10.6, 3.1), (0, 3.75), (10.6, 3.1)):
            a = np.linspace(0, 2 * np.pi, 73); k.add(tube([(x + np.cos(t) * r, 8.1 + np.sin(t) * r, -5.86) for t in a], .11, 10, '#f3e6cc', caps=False)); 
            for q in (0, np.pi / 2): k.add(tube([(x + np.cos(q) * r * v, 8.1 + np.sin(q) * r * v, -6.1) for v in (-1, 1)], .055, 8, '#f3e6cc', caps=False))
            k.add(tube([(x + np.cos(t) * r * .55, 8.1 + np.sin(t) * r * .55, -6.1) for t in a], .05, 8, '#f3e6cc', caps=False))
        k.add(box(W, 3.3, .3, 0, '#1d4d63'), tr(0, 0, -6.1)); k.add(box(W, .16, .5, .04, '#f3e6cc'), tr(0, 3.22, -6.0)); k.add(box(W, .30, .36, .02, '#153a4c'), tr(0, 0, -6.0))
        for x in np.arange(-16.45, 17, 2.35): k.add(box(.10, 2.9, .06, .02, '#2a6b78'), tr(x, .30, -5.92))
        k.add(box(W, 12.6, .3, 0, '#2a7f86'), tr(0, 0, 8.15)); k.add(box(W, .30, .36, .02, '#153a4c'), tr(0, 0, 8.0)); k.add(box(W, .12, .2, .03, '#f3e6cc'), tr(0, 3.3, 7.95)); k.add(box(W, .5, 14.6, 0, '#173f52'), tr(0, 12.6, 1))
        for x in (-W / 2, W / 2): k.add(box(.3, 12.6, 14.6, 0, '#24606d'), tr(x, 0, 1))
        for x in (-5.3, 5.3, -15.9, 15.9): 
            a = np.linspace(0, np.pi, 30); k.add(tube([(x, 5.2 + np.sin(t) * 7.0, 1 - np.cos(t) * 7.0) for t in a], .16, 10, '#f3e6cc', caps=False)); k.add(box(.34, 5.3, .30, .05, '#f3e6cc'), tr(x, 0, -5.85)); k.add(box(.34, 5.3, .30, .05, '#f3e6cc'), tr(x, 0, 7.85))
        # signs' frames, the staff door's frame, the cork board
        k.add(box(6.3, 4.0, .16, .05, '#171522'), tr(1.2, 3.75, 7.92)); sx = STAFF[0]
        for x in (-.66, .66): k.add(box(.14, 2.40, .22, .02, '#f3e6cc'), tr(sx + x, 0, 7.92))
        k.add(box(1.46, .14, .22, .02, '#f3e6cc'), tr(sx, 2.36, 7.92)); k.add(box(1.2, .9, .05, .015, '#8a4a2e'), tr(sx - 1.75, 1.15, 7.96)); k.add(box(1.10, .80, .06, .005, '#d9a26a'), tr(sx - 1.75, 1.20, 7.95))
        for x in (-4.9, -7.0): k.add(box(1.32, 1.74, .06, .01, '#f3e6cc'), tr(x, 1.05, 7.95))
        # benches
        b = Kit(); b.add(box(1.7, .10, .52, .04, '#f0ae35'), tr(0, .42, 0)); b.add(box(1.7, .46, .09, .04, '#f0ae35'), tr(0, .56, -.24) @ rot('x', -.14)); [b.add(tube([(x, 0, .20), (x, .40, .16), (x, .42, -.16), (x, 0, -.24)], .022, 8, '#c9c2b4')) for x in (-.62, .62)]; bench = b.done()
        for x, z, a in ((*BENCH[::2], 0), (-7.2, .45, 0), (-7.2, 3.6, np.pi), (-2.35, 5.2, np.pi)): k.add(bench, tr(x, 0, z) @ rot('y', a))
        # rope posts
        for x in (1.4,):
            for z in (-1.2, .1): k.add([cyl(.15, .03, BRASS, n=28, k=GLOSS), move(cyl(.022, .90, BRASS, 1.2, n=14, k=GLOSS), tr(0, .02, 0)), move(ball(.045, BRASS, 1.4, GLOSS, 18), tr(0, .95, 0))], tr(x, 0, z))
            k.add(tube([(x, .86 - .22 * np.sin(np.pi * u), -1.2 + 1.3 * u) for u in np.linspace(0, 1, 14)], .020, 8, '#d9394f', caps=False))
        for x in (-9.2, -4.6, 4.6, 9.2): k.add([tube([(x, 12.6, 1.2), (x, 6.6, 1.2)], .015, 6, INK, caps=False)])
        s.static = k.done(); s.booth = booth_mesh(); s.door = door_mesh(); s.pane = pane(); s.globe = ball(.32, '#ffe2ae', n=28); s.lampg = {q: lampglass(q) for q in ('#fff6dc', '#ff9fb6', '#6a5b66')}
        f = quad(34, 16.35); s.floor = move(f, tr(0, 0, 1) @ rot('x', -np.pi / 2)); s.floor['R'] = np.array([[-.5, .02, 0], [1.5, .02, 0], [1.5, .98, 0], [-.5, .98, 0]], 'f4') * [1, 1, 1]; s.floor['K'][:] = FLOOR; s.t_floor = E.picture(terrazzo(), True)
        s.floor['R'] = (np.stack([s.floor['P'][:, 0] / 17 + .5, -(s.floor['P'][:, 2] + 1.0) / 17 + .5, 0 * s.floor['P'][:, 0]], 1)).astype('f4')
        s.t_moon = E.picture(moon_disc()); s.t_sky = E.picture(gradient('#0c1c3f', '#3f6f96', 260, mid='#1a3b66')); s.t_city = [E.picture(skyline(c0='#1b3f66', seed=5)), E.picture(skyline(c0='#122c4e', seed=9, dens=.3))]; s.q = quad(1, 1, k=SKY); s.card = quad(1, 1)
        s.t_num = [E.picture(sign(str(i), 200, 200, ('Righteous.ttf', 150), INK, '#fff0dc', r=100, rim=INK)) for i in range(1, 13)]; s.t_board = [E.picture(board()), *[E.picture(board(i, .8)) for i in (1, 2, 3)]]; s.t_staff = E.picture(sign('STAFF', 460, 150, ('Righteous.ttf', 104), '#fff8ec', PLUM, r=16, rim=BRASS)); s.t_post = {q: E.picture(poster(q)) for q in ('complain', 'moon', 'sea')}
        s.t_name = E.picture(sign('ELSEWHERE', 1500, 210, ('Righteous.ttf', 190), '#ffe9b8', '#1d4d63', track=18)); s.counter = counter_mesh(); s.crt = monitor_mesh(); s.screen = screen_mesh(); s.lamp = desk_lamp(); s.book = terms_book(); s.bell = bell(); s.stamp = stamp_mesh(); s.chair = swivel_chair(); s.plant = plant(); s.ladder = ladder(); s.staffdoor = merge(box(1.18, 2.34, .06, .01, PLUM), move(ball(.03, BRASS, 1.4, GLOSS, 14), tr(-.47, 1.05, -.05)), move(lathe([(.17, 0), (.21, .01), (.21, .03), (.17, .035)], 36, BRASS, 1.6, GLOSS), tr(0, 1.65, -.05) @ rot('x', np.pi / 2)), move(cyl(.17, .01, '#ffd98a', 1.8), tr(0, 1.65, -.03) @ rot('x', np.pi / 2)))
        s.t_pc = E.picture(postcard()); s.t_pcb = E.picture(postcard(False)); s.t_pc2 = E.picture(postcard(sea=False)); s.t_form = E.picture(form()); s.t_cross = E.picture(crossword()); s.bulb = bulb(); s.bulbx = bulb('#8d8291'); s.pencil = cyl(.006, .16, '#f2b632', n=8); s.cone = quad(1, 1); s.arm = tube([(0, 0, 0), (0, .20, 0), (0, .26, .02)], .022, 10, '#8b7f8f', k=GLOSS); s.t_clock = None

    def sky(s, S, moon=(-3.2, 30, -90), r=8.2, city=True):
        S.put(s.q, tr(0, 30, -120) @ sc(260, 170, 1), tex=s.t_sky, cast=False); S.put(s.q, tr(*moon) @ sc(r * 2, r * 2, 1), tex=s.t_moon, cast=False, tint=(.93, .93, .95))
        S.air(s.cone, tr(moon[0], moon[1], moon[2] + 1) @ sc(r * 5.2, r * 5.2, 1), (.55, .60, .62), .20, 0, (2.2,))
        if city: S.put(s.q, tr(0, 6.5, -70) @ sc(84, 21, 1), tex=s.t_city[0], cast=False); S.put(s.q, tr(6, 4.0, -46) @ sc(70, 16, 1), tex=s.t_city[1], cast=False)

    def put(s, S, door={}, lamps={}, flash={}, only=None, moon=None, board=0, staff=0., crt=None, crty=0., bench=True, chair=True, desk=True, plantk={}, pc=True, pc2=False, ladder=None, near=True, booths=True, city=True, name=True, mon=True, plants=True):
        """door: {number: 0 shut .. 1 open}; lamps: {number: (lamp one, lamp two)}, each 'on', 'off' or 'none'; flash: {number: strength}."""
        s.sky(S, *(moon or ()), city=city); S.put(s.static, group=0); S.put(s.floor, tex=s.t_floor, cast=False); S.mirror = True; S.wet = .55
        for x in (-9.2, -4.6, 4.6, 9.2): S.put(s.globe, tr(x, 6.35, 1.2), glow=.55, cast=False)
        S.put(s.card, tr(1.2, 5.75, 7.80) @ rot('y', np.pi) @ sc(5.9, 3.7, 1), tex=s.t_board[board], kind=SCREEN, glow=.12, cast=False); name and S.put(s.card, tr(0, 3.83, -5.80) @ sc(3.7, .52, 1), tex=s.t_name, cast=False, glow=.55, kind=SCREEN)
        S.put(s.staffdoor, tr(STAFF[0] + .59, 0, 7.9) @ rot('y', -staff) @ tr(-.59, 0, 0)); S.put(s.card, tr(STAFF[0], 2.72, 7.92) @ rot('y', np.pi) @ sc(.92, .30, 1), tex=s.t_staff, cast=False)
        for x, p in ((-4.9, 'complain'), (-7.0, 'moon')): S.put(s.card, tr(x, 1.92, 7.90) @ rot('y', np.pi) @ sc(1.2, 1.6, 1), tex=s.t_post[p], cast=False)
        cb = lambda x, y, a, t, w=.42: S.put(s.card, tr(STAFF[0] - 1.75 + x, 1.6 + y, 7.905) @ rot('y', np.pi) @ rot('z', a) @ sc(w, w / 1.5, 1), tex=t, cast=False)
        if pc: cb(.22, .10, .05, s.t_pc)
        if pc2: cb(-.26, -.10, -.07, s.t_pc2)
        if booths:
            for i in range(1, 13):
                if only and i not in only: continue
                M = tr(*BOOTHS[i - 1]); d = door.get(i, 0.); L = lamps.get(i, ('off', 'off')); fl = flash.get(i, 0.); S.put(s.booth, M); g = S.put(s.door, M @ rot('y', d * 1.62)); S.put(s.card, M @ tr(0, 2.50, .985) @ sc(.30, .30, 1), tex=s.t_num[i - 1], cast=False)
                S.air(s.pane, M @ rot('y', d * 1.62), (.55, .75, .85), .16 if fl < .1 else .9 * fl, 2 if fl < .1 else 5, (9., 1.)); S.lamp((M[0, 3], 1.9, M[2, 3] + .2), np.array([1., .74, .58]) * (.55 + 3 * fl), 2.0) if i in (door.keys() | flash.keys()) else None
                S.put(s.globe, M @ tr(0, 2.30, 0) @ sc(1.5, .22, 1.5), tint='#fff1d6', glow=.7 + fl * 4, cast=False)
                for j, x in enumerate((-.24, .24)):
                    q = L[j]
                    if q == 'none': continue
                    S.put(s.lampg['#6a5b66' if q == 'dead' else ('#fff6dc', '#ff9fb6')[j]], M @ tr(x, 2.975, 0), glow=2.6 if q == 'on' else 0., cast=False)
                    if q == 'on': S.air(s.cone, S.facing((M[0, 3] + x, 3.10, M[2, 3]), 2.2), ((1, .95, .8), (1, .55, .65))[j], .75, 0, (2.2,))
        if near:
            plants and put_plant(S, s.plant, tr(*PLANT), t=S.t, **plantk)
            C = COUNTER; S.put(s.counter, C); g = S.group(); mon and S.put(s.arm, C @ tr(-.95, 1.09, .02), group=g); X = C @ tr(-.95, 1.52, .05) @ rot('y', crty) @ rot('x', -.06); S.crtM = X; mon and S.put(s.crt, X)
            if not mon: pass
            elif crt is not None: S.put(s.screen, X, tex=crt, kind=SCREEN, glow=.35)
            else: S.put(s.screen, X, tint='#2a4a50')
            if desk:
                S.put(s.lamp, C @ tr(-1.46, 1.09, .30) @ rot('y', .4)); S.put(s.book, C @ tr(.72, 1.09, .10) @ rot('y', .2)); S.put(s.bell, C @ tr(-.20, 1.09, -.24)); S.put(s.stamp, C @ tr(.36, 1.09, .16)); S.put(s.card, C @ tr(.12, 1.10, .16) @ rot('y', .15) @ rot('x', -np.pi / 2) @ sc(.30, .205, 1), tex=s.t_cross, cast=False)
            if chair: S.put(s.chair, C @ tr(.10, 0, .92))
        if ladder is not None: S.put(s.ladder, ladder)

    def light(s, S, at=(0, 1, 0), size=22., moon=1., warm=1., key=(-.30, -.62, .74)):
        S.sun(key, np.array([.66, .80, .86]) * moon, at=at, size=size, depth=60.); c = (COUNTER @ [-1.3, 1.42, .3, 1])[:3]
        S.spot((4.3, 4.6, 1.6), (4.0, 1, 1.35), np.array([1.05, .74, .42]) * warm, 62, .15, 7.5); S.lamp(c, np.array([.9, .62, .32]) * warm, 1.8); S.sky = (.30, .42, .62); S.ground = (.30, .27, .46); S.fogc = (.10, .22, .36); S.fog = (9, 60)


# ---------- the staff room ----------
class StaffRoom:
    def __init__(s, E, hall):
        s.h = hall; k = Kit(); k.add(box(9, .1, 7, 0, '#a8785c'), tr(0, -.1, 0)); [k.add(box(.012, .102, 7, 0, '#7a4634'), tr(x, -.1, 0)) for x in np.arange(-4.2, 4.5, .6)]
        k.add(box(9, 3.4, .2, 0, '#f0cf9c'), tr(0, 0, -3.1)); k.add(box(9, 1.15, .1, .01, '#7c8a4e'), tr(0, 0, -3.02)); k.add(box(9, .07, .16, .02, '#f3e6cc'), tr(0, 1.15, -3.0)); k.add(box(.2, 3.4, 7, 0, '#e6bd88'), tr(-4.5, 0, 0)); k.add(box(.2, 3.4, 7, 0, '#e6bd88'), tr(4.5, 0, 0)); k.add(box(9, .2, 7, 0, '#d8ab78'), tr(0, 3.4, 0))
        for i in range(6):   # lockers
            x = -3.75 + i * .52; k.add(box(.50, 1.95, .45, .015, '#6f8f5c' if i % 2 else '#7c9c66'), tr(x, 0, -2.72)); [k.add(box(.26, .014, .02, 0, '#3f5636'), tr(x, 1.62 + j * .06, -2.49)) for j in range(3)]; k.add(ball(.02, BRASS, n=10, k=GLOSS), tr(x + .17, 1.05, -2.48))
        s.cab = (1.35, -2.70); cx, cz = s.cab; k.add(box(1.66, 1.92, .46, .02, '#8a4a2e'), tr(cx, 0, cz))      # the cabinet with thirty-one years in it
        for i in range(8):
            for j in range(9):
                if (i, j) != (5, 3): k.add(box(.185, .175, .03, .008, '#b5652f' if (i + j) % 2 else '#a95c2b'), tr(cx - .70 + i * .20, .10 + j * .197, cz + .235)); k.add(ball(.014, BRASS, n=8, k=GLOSS), tr(cx - .70 + i * .20, .165 + j * .197, cz + .258)); k.add(box(.09, .035, .004, 0, '#fff3df'), tr(cx - .70 + i * .20, .20 + j * .197, cz + .252))
        s.drawer_at = np.array([cx - .70 + 5 * .20, .10 + 3 * .197, cz + .235]); k.add(box(.19, .18, .02, 0, '#2a1a1c'), tr(s.drawer_at[0], s.drawer_at[1], cz + .222))
        k.add(cyl(.72, .05, '#f3e6cc', b=.015, n=48), tr(-.9, .74, .1)); k.add(cyl(.05, .74, '#c9c2b4', n=16), tr(-.9, 0, .1)); k.add(cyl(.32, .04, '#c9c2b4', b=.01), tr(-.9, 0, .1))
        k.add(box(.85, .9, .5, .02, '#f3e6cc'), tr(3.3, 0, -2.7)); k.add(box(.9, .05, .55, .015, '#8a4a2e'), tr(3.3, .9, -2.7)); k.add(lathe([(0, 0), (.10, 0), (.12, .06), (.10, .16), (.03, .20), (0, .20)], 28, '#d9394f', 1., GLOSS), tr(3.15, .95, -2.65)); k.add(tube([(3.15 + .11, 1.05, -2.65), (3.15 + .19, 1.14, -2.65)], .014, 8, '#d9394f')); k.add(tube([(3.06, 1.13, -2.65), (3.08, 1.24, -2.65), (3.22, 1.24, -2.65), (3.24, 1.13, -2.65)], .010, 8, '#2a2433'))
        for q in range(4): k.add(mug(['#fff8ec', '#39b6b0', '#f0ae35', '#e8437f'][q]), tr(3.42 + (q % 2) * .13, .95 , -2.78 + (q // 2) * .16))
        k.add(box(1.7, .38, .75, .08, '#b03a6a'), tr(3.35, .08, .2) @ rot('y', -np.pi / 2)); k.add(box(1.7, .55, .22, .08, '#b03a6a'), tr(3.68, .35, .2) @ rot('y', -np.pi / 2)); [k.add(box(.2, .60, .75, .07, '#9c305c'), tr(3.35, .05, .2 + z) @ rot('y', -np.pi / 2)) for z in (-.86, .86)]
        for i in range(17): x = -4.2 + i * .53; k.add(ball(.05, ['#ffd98a', '#ff9fb6', '#9fe0d0'][i % 3], n=12, k=GLOW), tr(x, 2.92 - .20 * np.sin(np.pi * ((x + 4.2) % 2.8) / 2.8), -2.90))
        for a in range(3): k.add(tube([(-4.2 + 2.8 * a + 2.8 * u, 2.97 - .20 * np.sin(np.pi * u), -2.92) for u in np.linspace(0, 1, 14)], .008, 6, INK, caps=False))
        s.static = k.done(); g = Kit(); g.add(lathe([(.04, .22), (.06, .20), (.30, .0), (.29, .0), (.05, .18)], 40, '#d9394f', 1., GLOSS)); g.add(tube([(0, .2, 0), (0, 1.2, 0)], .008, 6, INK)); s.pend = g.done(); s.glowb = ball(.085, '#ffe2a8', n=16); s.stool = merge(cyl(.19, .06, '#d9394f', b=.02), [move(cyl(.018, .46, '#c9c2b4', n=10), tr(np.sin(a) * .13, -.46, np.cos(a) * .13)) for a in (0, 2.1, 4.2)]); s.stool = move(s.stool, tr(0, .46, 0))
        d = Kit(); d.add(box(.185, .175, .03, .008, '#a95c2b'), tr(0, 0, 0)); d.add(ball(.014, BRASS, n=8, k=GLOSS), tr(0, .065, .023)); d.add(box(.17, .012, .40, 0, '#6b3b2e'), tr(0, .01, -.21)); [d.add(box(.010, .11, .40, 0, '#8a4a2e'), tr(x, .01, -.21)) for x in (-.085, .085)]; s.drawer = d.done(); s.bride = skis(); s.t_cal = E.picture(sign('31\nYEARS', 300, 330, ('Righteous.ttf', 74), '#fff8ec', CORAL, rim='#fff8ec')); s.card = quad(1, 1)
        s.mug = mug(); s.tag = quad(.045, .022, '#fff3df')

    def put(s, S, pull=0., bulbs=True, warm=0., swing=0., take=False, pend=True):
        S.put(s.static, group=0)
        for i, x in enumerate((-.9, 2.1)):
            if pend: X = tr(x, 3.4, .1) @ rot('z', swing * np.sin(S.t * 1.7 + i)) @ tr(0, -1.2, 0); S.put(s.pend, X, cast=False); S.put(s.glowb, X @ tr(0, .03, 0), glow=2.2, cast=False)
        S.put(s.card, tr(-.35, 2.05, -2.985) @ rot('z', .03) @ sc(.42, .46, 1), tex=s.t_cal, cast=False); D = tr(*s.drawer_at) @ tr(0, 0, pull * .38); S.put(s.drawer, D); r = np.random.default_rng(7)
        if bulbs:
            for i in range(16):
                if take and i == 15: continue
                x, z, a = ((i % 3) - 1) * .050 + (.018 if i % 2 else -.012), -.045 - (i // 3) * .062, r.uniform(-.7, .7); hot = i == 15; X = D @ tr(x * .62 if not hot else .012, .040 + (.042 if hot else .022 * (i % 2)), z if not hot else -.035) @ rot('y', a + (np.pi if i % 3 == 1 else 0) if not hot else .5) @ (tr(0, 0, .055) if i % 3 == 1 and not hot else tr()) @ rot('x', -np.pi / 2 + .10); S.put(s.h.bulb if hot else s.h.bulbx, X, glow=0.)
                if hot and warm: S.air(s.h.cone, S.facing((X @ [0, .07, .0, 1])[:3], .34), (1., .62, .30), .8 * warm, 0, (2.,))
        return D

    def light(s, S, k=1.):
        S.spot((-.9, 2.25, .1), (-.9, 0, .1), np.array([.95, .80, .58]) * k, 165, .12, 9.5); S.spot((2.1, 2.25, .1), (2.1, 0, .1), np.array([.90, .75, .54]) * k, 165, .12, 8.5); S.sky = (.60, .50, .50); S.ground = (.46, .35, .42); S.fogc = (.40, .24, .20); S.ink = (.09, .04, .08); S.near = 3.4


# ---------- the Moon ----------
class MoonRoom:
    """The party. A round white room, a black sky, the Earth in the window."""
    def __init__(s, E, hall):
        s.h = hall; k = Kit(); R = 4.6; k.add(cyl(R, .1, '#cdbfe0', n=72), tr(0, -.1, 0)); [k.add(lathe([(r, .001), (r + .05, .001), (r + .05, .004), (r, .004)], 72, '#f3ecff', 1.)) for r in (1.5, 2.9)]
        gap = .56; arc = 1.55
        for st in (np.pi + gap, np.pi - gap - arc): k.add(lathe([(R, 0), (R, .9)], 40, '#e8a6c0', 1., arc=arc, start=st)); k.add(lathe([(R, .9), (R, 2.4), (R * .93, 3.2), (R * .72, 3.9), (R * .4, 4.3), (0, 4.4)], 40, '#f6eefc', 1., arc=arc, start=st)); k.add(lathe([(R - .03, .88), (R - .06, .90), (R - .06, .96), (R - .03, .98)], 40, BRASS, 1., arc=arc, start=st))
        for i in range(1, 7): a = np.pi + (gap + arc * ((i - 1) % 3 + .5) / 3) * (1 if i < 4 else -1); k.add(tube([(np.sin(a) * R * .985, .98, np.cos(a) * R * .985), (np.sin(a) * R * .985, 2.4, np.cos(a) * R * .985), (np.sin(a) * R * .92, 3.2, np.cos(a) * R * .92), (np.sin(a) * R * .70, 3.9, np.cos(a) * R * .70)], .05, 8, '#e3d6f2'))
        zc = -R * .86; w = ring_wall(5.6, 0, 4.4, [(0, 2.05, 1.55)], .25, '#f6eefc'); k.add(w, tr(0, 0, zc)); a = np.linspace(0, 2 * np.pi, 73); k.add(tube([(np.cos(t) * 1.55, 2.05 + np.sin(t) * 1.55, zc + .13) for t in a], .085, 10, '#e8a6c0', caps=False)); k.add(tube([(-1.55, 2.05, zc), (1.55, 2.05, zc)], .03, 8, '#e8a6c0', caps=False)); k.add(tube([(0, .5, zc), (0, 3.6, zc)], .03, 8, '#e8a6c0', caps=False)); k.add(box(5.6, .9, .1, .01, '#e8a6c0'), tr(0, 0, zc + .12))
        k.add(cyl(.80, .05, '#fffaf4', b=.012, n=56), tr(0, .60, -.6)); k.add(lathe([(.84, .36), (.80, .42), (.805, .652)], 56, '#ff9db4', 1.), tr(0, 0, -.6)); k.add(cyl(.06, .6, '#c9c2b4', n=16), tr(0, 0, -.6))
        for i in range(3):   # bunting
            for j in range(9): u = (j + .5) / 9; x = -3.3 + 2.2 * i + 2.2 * u; y = 3.45 - .32 * np.sin(np.pi * u); z = -2.9 + .10 * abs(x) ** 1.5 * .4; k.add(plate([(-.09, 0), (.09, 0), (0, -.20)], .008, ['#e8437f', '#ffd257', '#39b6b0', '#ff7a59'][(i * 9 + j) % 4]), tr(x, y, z))
            k.add(tube([(-3.3 + 2.2 * i + 2.2 * u, 3.45 - .32 * np.sin(np.pi * u) + .005, -2.9 + .10 * abs(-3.3 + 2.2 * i + 2.2 * u) ** 1.5 * .4) for u in np.linspace(0, 1, 12)], .006, 6, INK, caps=False))
        s.static = k.done(); s.cake, s.top, s.rtop = cake_tower(); s.candle = candle(); s.flame = flame(); s.ball = {c: balloon(c) for c in ('#e8437f', '#ffd257', '#39b6b0')}; s.string = tube([(0, 0, 0), (0, 1, 0)], .004, 6, INK, caps=False); s.t_earth = E.picture(earth_disc()); s.t_sky = E.picture(gradient('#07060f', '#0d0b1d', 420, seed=3)); s.q = quad(1, 1, k=SKY); g = Kit(); r = np.random.default_rng(2); g.add(box(80, .1, 60, 0, '#cfc6bb'), tr(0, -.5, -36))
        for _ in range(26): x, z, q = r.uniform(-24, 24), r.uniform(-34, -9), r.uniform(.5, 2.2); g.add(lathe([(q * 1.15, 0), (q, .14 * q), (q * .85, .05), (0, .03)], 28, '#c2b8ac', 1.), tr(x, -.42, z))
        s.ground = g.done(); s.booth = booth_mesh('#a78bd0', '#7d62ab', '#fff0f6'); s.door = door_mesh(); s.chair = merge(cyl(.18, .05, '#39b6b0', b=.015), [move(cyl(.015, .34, '#c9c2b4', n=10), tr(np.sin(a) * .12, -.34, np.cos(a) * .12)) for a in (0.5, 2.6, 4.7)]); s.chair = move(s.chair, tr(0, .34, 0)); s.t_num = E.picture(sign('3', 200, 200, ('Righteous.ttf', 150), INK, '#fff0dc', r=100, rim=INK)); s.present = present(); s.hat = paper_hat_only(); s.flame2 = s.flame

    def put(s, S, cake=1., candles=8, lit=1., booth=False, door=0., flash=0., cakey=0., chairs=True, wob=0.):
        S.put(s.q, tr(0, 10, -120) @ sc(260, 170, 1), tex=s.t_sky, cast=False); S.put(s.q, tr(1.4, 9.2, -60) @ sc(15, 15, 1), tex=s.t_earth, cast=False); S.put(s.ground, group=0, cast=False); S.put(s.static, group=1); T = tr(0, .652 + cakey, -.6)
        if cake:
            S.put(s.cake, T @ rot('z', wob)); 
            for i in range(candles):
                a = i * 2 * np.pi / candles; X = T @ rot('z', wob) @ tr(np.sin(a) * s.rtop * .68, s.top, np.cos(a) * s.rtop * .68); S.put(s.candle, X, tint=['#e8437f', '#39b6b0', '#ffd257'][i % 3] if candles % 4 else ['#e8437f', '#39b6b0', '#ffd257', '#ff7a59'][i % 4])
                if lit > 0: f = 1 + .12 * np.sin(S.t * 11 + i * 2); S.put(s.flame, X @ tr(0, .138, 0) @ sc(1.3 * lit, 1.15 * f * lit, 1.3 * lit), glow=2.4, cast=False)
        for i, (x, z, c, y) in enumerate(((-2.5, -1.9, '#e8437f', 1.5), (-2.1, -2.3, '#ffd257', 1.8), (2.5, -1.9, '#39b6b0', 1.7), (2.9, -1.3, '#e8437f', 1.35), (2.2, -2.4, '#ffd257', 2.0))):
            u = np.sin(S.t * .5 + i * 1.9); X = tr(x + .05 * u, y + .05 * np.sin(S.t * .37 + i), z) @ rot('z', .08 * u); S.put(s.ball[c], X); S.put(s.string, bend=[(x, .02, z, 1), (x - .06 * u, y * .4, z, 1), (x + .08 * u, y * .7, z, 1), (x + .05 * u, y - .02, z, 1)])
        if chairs: [S.put(s.chair, tr(x, 0, z)) for x, z in ((-1.15, -.3), (1.15, -.35))]
        if booth:
            M = tr(-2.45, 0, -1.6) @ rot('y', .62); S.put(s.booth, M); S.put(s.door, M @ rot('y', door * 1.62)); S.put(s.h.card, M @ tr(0, 2.50, .985) @ sc(.30, .30, 1), tex=s.t_num, cast=False); [S.put(s.h.lampg[c], M @ tr(x, 2.975, 0), glow=1.2 * flash) for x, c in ((-.24, '#fff6dc'), (.24, '#ff9fb6'))]; S.put(s.h.globe, M @ tr(0, 2.30, 0) @ sc(1.5, .22, 1.5), tint='#fff1d6', glow=.7 + 4 * flash, cast=False)

    def light(s, S, k=1.):
        S.sun((.45, -1., -.62), np.array([.74, .66, .60]) * k, at=(0, 1, 0), size=11, depth=30); S.sky = (.62, .56, .74); S.ground = (.58, .42, .56); S.fogc = (.04, .03, .08); S.ink = (.10, .05, .14); S.near = 3.4


def paper_hat_only():
    from cast import paper_hat
    return paper_hat()


# ---------- the sea ----------
class Beach:
    def __init__(s, E, hall):
        s.h = hall; n, m = 90, 50; X, Z = np.meshgrid(np.linspace(-22, 22, n), np.linspace(-1.9, 9, m)); Y = .02 + .055 * np.maximum(Z + 1.6, 0) ** 1.12 + .035 * np.sin(X * 1.1 + Z * 1.7) * np.clip(Z, 0, 1) + .02 * np.sin(X * 2.7 - Z * 3.1) * np.clip(Z, 0, 1) - .03; P = np.stack([X, Y, Z], -1); N = np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1)); N /= np.linalg.norm(N, axis=-1, keepdims=True); i = np.arange(n * m).reshape(m, n); q = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4); s.sand = mesh(P.reshape(-1, 3), N.reshape(-1, 3), np.r_[q[:, [0, 1, 2]], q[:, [0, 2, 3]]], '#d9b98f', 1.); s.hf = lambda x, z: float(.02 + .055 * max(z + 1.6, 0) ** 1.12 + .035 * np.sin(x * 1.1 + z * 1.7) * np.clip(z, 0, 1) + .02 * np.sin(x * 2.7 - z * 3.1) * np.clip(z, 0, 1) - .03)
        s.t_sky = E.picture(gradient('#0d1238', '#5a5f9e', 520, seed=12, mid='#23306b')); s.q = quad(1, 1, k=SKY); s.bands = []; r = np.random.default_rng(3); s.waves = []
        s.sea = mesh([[-160, 0, 0], [160, 0, 0], [160, 0, -150], [-160, 0, -150]], [[0, 1, 0]] * 4, [[0, 1, 2], [0, 2, 3]], '#1f3d78', 1., SKY); s.rock = solid(ell((0, .1, 0), (.8, .45, .55)).add(ell((.6, .0, .2), (.45, .32, .4)), .1).add(ell((-.5, .02, .25), (.35, .25, .3)), .1), (-1.3, -.4, -.7), (1.2, .7, .8), .03, '#5b5478', name='rock'); s.line = tube([(0, 0, 0), (0, 0, 0)], .01); s.jacket = None; s.ff = None

    def wave(s, t, z, amp=.05, foam='#dfe9ff', seed=0, w=.10):
        x = np.linspace(-16, 16, 90); zz = z + .16 * np.sin(x * .9 + seed) + .08 * np.sin(x * 2.3 + t * .7 + seed * 2) + .05 * np.sin(x * 5.1 - t * 1.1 + seed); P = np.r_[np.stack([x, 0 * x + .020, zz], 1), np.stack([x, 0 * x + .020, zz - w * (1 + .6 * np.sin(x * 3.1 + seed * 3 + t * .5))], 1)]; i = np.arange(89); return mesh(P, np.tile([0, 1., 0], (180, 1)), np.r_[np.stack([i, i + 1, i + 91], 1), np.stack([i, i + 91, i + 90], 1)], foam, 1. + (seed % 5) * .1, SKY)

    def put(s, S, moon=(0, 24, -110), r=8., tide=0., star=None):
        t = S.t; S.put(s.q, tr(0, 45, -150) @ sc(330, 200, 1), tex=s.t_sky, cast=False); S.put(s.q, tr(*moon) @ sc(r * 2, r * 2, 1), tex=s.h.t_moon, cast=False, tint=(.98, .97, .97)); S.air(s.h.cone, tr(moon[0], moon[1], moon[2] + 1) @ sc(r * 6, r * 6, 1), (.55, .55, .70), .34, 0, (2.2,)); S.put(s.sea, tr(0, 0, -1.6 + 1.2 * tide), cast=False); S.put(s.sand, group=2); rg = np.random.default_rng(9); g = S.group()
        for i in range(120):   # the Moon's road on the water: short bright strokes that come and go
            d = 1.0 + 62 * (i / 120) ** 2.0; z = -1.6 - d; w = (.34 + d * .045) * rg.uniform(.5, 1.6); a = .5 + .5 * np.sin(t * rg.uniform(.8, 1.9) + i * 2.3); x = moon[0] * d / 110 + rg.normal(0, .22 + d * .022); 
            if a > .25: S.put(s.q, tr(x, .012 + .0004 * d, z) @ rot('x', -np.pi / 2) @ sc(w * a, (.026 + d * .0058), 1), tint=(.98, .93, .80), cast=False, group=g)
        for i in range(26): d = 2 + 50 * (i / 26) ** 2; x = rg.uniform(-1, 1) * (3 + d * .7); S.put(s.q, tr(x + .3 * np.sin(t * .4 + i), .010, -1.6 - d) @ rot('x', -np.pi / 2) @ sc(.7 + d * .06, .014 + d * .003, 1), tint=(.32, .45, .78), cast=False, group=g)
        m = [s.wave(t, -1.45 + 1.15 * tide + .0, seed=1, w=.09), s.wave(t, -2.25 + .8 * np.sin(t * .5) * .3, seed=2, w=.05), s.wave(t, -3.3 + .2 * np.sin(t * .43 + 2), seed=3, w=.05)]; S.tmp = m; [S.put(q, tr(0, .006, 0), cast=False) for q in m]
        S.put(s.rock, tr(5.2, -.05, -2.6) @ sc(1.5)); S.put(s.rock, tr(-7.2, -.05, -4.5) @ rot('y', 1.4) @ sc(1.8))

    def light(s, S): S.sun((.02, -.50, .86), (.62, .66, .86), at=(0, .8, .4), size=12, depth=40); S.sky = (.40, .44, .72); S.ground = (.34, .30, .52); S.fogc = (.26, .28, .52); S.near = 3.6


# ---------- the ferry ----------
class Ferry:
    def __init__(s, E, hall, moonroom):
        s.h = hall; s.mr = moonroom; k = Kit(); k.add(box(5, .1, 4, 0, '#7a5a46'), tr(0, -.1, 0)); w = ring_wall(5, 0, 3, [(0, 1.62, .92)], .30, '#cfe0d2'); k.add(w, tr(0, 0, -1.2)); a = np.linspace(0, 2 * np.pi, 61); k.add(tube([(np.cos(t) * .92, 1.62 + np.sin(t) * .92, -1.03) for t in a], .07, 10, BRASS, caps=False)); [k.add(ball(.026, '#8a4a2e', n=10, k=GLOSS), tr(np.cos(t) * .92, 1.62 + np.sin(t) * .92, -.955)) for t in a[::6]]
        k.add(box(5, .9, .08, .01, '#8fb09a'), tr(0, 0, -1.02)); k.add(box(5, .06, .14, .02, '#8a4a2e'), tr(0, .90, -.99)); k.add(box(1.5, .14, .60, .05, '#d9394f'), tr(0, .40, -.55)); k.add(box(1.4, .40, .45, .01, '#8a4a2e'), tr(0, 0, -.60)); k.add(box(5, .3, 4, 0, '#cfe0d2'), tr(0, 3, 0))
        for x in (-2.1, 2.1): k.add(tube([(x, 0, -1.0), (x, 2.2, -1.0), (x, 2.85, -.6), (x, 3.0, .3)], .06, 10, '#8fb09a'))
        k.add(box(.50, .32, .02, .01, '#fff3df'), tr(-1.72, 1.5, -1.03)); s.static = k.done(); s.t = E.picture(sign('THE FERRY\n3 DAYS', 500, 320, ('Righteous.ttf', 74), '#17324f', '#fff3df', rim='#17324f')); s.card = quad(1, 1); s.lampq = merge(cyl(.07, .02, BRASS, n=20, k=GLOSS), move(ball(.06, '#ffe2a8', 1.3, n=16), tr(0, .07, 0)))

    def put(s, S, earth=(-14, -2, -60), r=13., moon=None):
        S.put(s.mr.q, tr(0, 10, -120) @ sc(260, 170, 1), tex=s.mr.t_sky, cast=False); S.put(s.mr.q, tr(*earth) @ sc(r * 2, r * 2, 1), tex=s.mr.t_earth, cast=False); S.put(s.static, group=0); S.put(s.card, tr(-1.72, 1.66, -1.015) @ sc(.48, .305, 1), tex=s.t, cast=False)
        if moon: S.put(s.mr.q, tr(*moon[:3]) @ sc(moon[3] * 2, moon[3] * 2, 1), tex=s.h.t_moon, cast=False)

    def light(s, S): S.spot((1.6, 2.8, 1.8), (0, 1, -.6), (1.0, .78, .50), 80, .2, 9); S.sky = (.46, .50, .62); S.ground = (.40, .34, .42); S.fogc = (.05, .06, .12); S.near = 2.6
