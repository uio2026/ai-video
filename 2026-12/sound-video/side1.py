"""Side one: the cold open, the title, air, soot, breath, wire, tape, two ears, and turning the film over. Each scene draws the moment t of its shot."""
from kit import *

def scratch(c, y, x0, x1, y0, amp, S, a=1., w=3.2):
    """A bristle in soot: a pale line with a little dust beside it."""
    wiggle(c, y, x0, x1, y0, amp, S['a'], w * 3.4, a * .10); wiggle(c, y, x0, x1, y0, amp, S['a'], w, a)
ROWS, ROWT = 6, 1.6
def sheet(c, S, name, t, a=1., y0=190, dy=112, x0=170, x1=1750, amp=150, rows=ROWS, rowt=ROWT):
    """A phonautogram: the sound written in rows, from left to right, up to the moment t."""
    x = sound(name)
    for r in range(rows):
        d = clamp(t - r * rowt, 0, rowt)
        if d <= 0: break
        n = max(int(1500 * d / rowt), 2); y = piece(x, r * rowt + d / 2, d, n); scratch(c, y, x0, x0 + (x1 - x0) * d / rowt, y0 + r * dy, amp, S, a)
        if d < rowt: disc(c, x0 + (x1 - x0) * d / rowt, y0 + r * dy - y[-1] * amp, 6, S['b'], a)
@lru_cache(2)
def soot_(w=W, h=H):
    """Lamp-black on paper: not quite even."""
    R = np.random.default_rng(3); m = np.zeros((h, w), 'f4')
    for k, g in ((160, 1.), (60, .6), (14, .35), (3, .25)): m += cv2.resize(R.normal(0, 1, (h // k + 2, w // k + 2)).astype('f4'), (w, h), interpolation=cv2.INTER_CUBIC) * g
    m = (m - m.min()) / (m.max() - m.min()); q = np.zeros((h, w, 4), 'u1'); q[..., 0], q[..., 1], q[..., 2] = 214, 188, 152; q[..., 3] = 255; q = (q.astype('f4') * (.02 + m ** 2.2 * .42)[..., None]).astype('u1'); return skia.Image.fromarray(np.ascontiguousarray(q), colorType=skia.kRGBA_8888_ColorType)
def cold(c, s, t, S):
    c.drawImage(soot_(), 0, 0); T = s.start + t; k0, k1 = s.k('clair'); a = 1 - ss(k0 - .5, k0 - .1, t)
    if a > 0: scratch(c, piece(sound('voice'), T, .05, 900), 170 + 780 * (1 - ss(.2, 1.6, t)), 1750 - 780 * (1 - ss(.2, 1.6, t)), 500, 620, S, a * ss(.2, .6, t), 4)
    if t > k0:
        q = ss(s.c(3), s.c(3) + 1.6, t); z = lerp(1, .74, q); f = ss(s.c(6), s.c(6) + 1.5, t); c.save(); c.translate(960, 480 - 30 * q); c.scale(z, z); c.rotate(-1.2 * q); c.translate(-960, -480)
        if q > 0: c.drawRect(skia.Rect.MakeLTRB(70, 60, 1850, 900), line(S['c'], 5, q)); text(c, 'Paris, le 9 avril 1860', 1770, 880, font('Playfair', 40, wght=500), S['b'], 1, 0, q); text(c, 'Au clair de la lune', 150, 880, font('Playfair', 40, wght=500), S['b'], 0, 0, q)
        sheet(c, S, 'clair', t - k0, 1 - .45 * f); c.restore(); e = s.w(6, 'silence')
        if t > e: u = ss(e, s.w(6, 'years') + .4, t); y = int(round(lerp(1860, 2008, u))); text(c, str(y), 960, 570, font('Playfair', 330, wght=800), S['a'], .5, 6, ss(e, e + .5, t) * (1 - ss(s.c(6, 1) + 2.3, s.c(6, 1) + 3, t)))
        n = s.w(4, 'no'); b = bump(t, n, s.e(5) + .3)
        if b: u = back((t - n) / .4); c.drawPath(poly([(1690, 380), (1690, 520), (1806, 450)], True), line(S['b'], 9, b)); c.drawLine(1656, 536, 1656 + 180 * u, 536 - 172 * u, line('d8452f', 13, b))

def arcs(c, S, u, x=1560, y=905, t=0.):
    """Quarter rings that swing into place, as on the concert posters of Zurich. They stop above the captions."""
    c.save(); c.clipRect(skia.Rect.MakeWH(W, 905))
    for i, (r, w, a0, a1, col) in enumerate(((130, 60, 180, 290, S['ink']), (215, 62, 200, 338, S['a']), (315, 88, 176, 262, S['b']), (425, 70, 215, 322, S['ink']), (540, 100, 190, 268, S['a']), (670, 110, 206, 300, S['c']))):
        k = out((u - i * .07) / .6);
        if k > 0: arc(c, x, y, r, a0 - (1 - k) * 160 + t * (1.5 + .4 * i) * (1 if i % 2 else -1), a1 - (1 - k) * 160 * .4 + t * (1.5 + .4 * i) * (1 if i % 2 else -1), col, w * (.4 + .6 * k))
    c.restore()
def title(c, s, t, S):
    n0 = s.c(0); m = ss(n0 - .7, n0 + .2, t); arcs(c, S, t / 1.5, 1690, 905, t)
    y = lerp(430, 260, m); z = lerp(1, .56, m); f = lambda q: JOST(q * z, 800)
    for i, w in enumerate(('Testing,', 'One,', 'Two')):
        a = ss(.35 + .42 * i, .5 + .42 * i, t); x = 96 + (0, 0, width('One, ', f(230)))[i]; text(c, w, x, y + (0, 218, 218)[i] * z + (1 - back((t - .35 - .42 * i) / .4)) * 50, f(230), S['ink'], 0, -4 * z, a)
    text(c, '试音，一、二', 104, y + 350 * z, HAN(96 * z, 800), S['ink'], 0, 12 * z, ss(1.7, 2.1, t)); text(c, 'a history of sound, on two sides', 106, y + 420 * z + 10 * m, SANS(38 * lerp(1, .8, m), 600), S['ink'], 0, .5, ss(2.1, 2.5, t) * (1 - m))
    if m > 0:
        a, b = s.w(0, 'side', 0), s.c(0, 1); fl = ss(s.w(0, 'two', 1) - .55, s.w(0, 'two', 1) - .1, t); sx = abs(math.cos(fl * math.pi)); r = 320; X, Y = lerp(2300, 1330, out(m)), 530; c.save(); c.translate(X, Y); c.scale(max(sx, .03), 1); side = fl < .5; record(c, 0, 0, r, t * 1.2, S['a'] if side else S['b'], S['ink'], S['bg'], 1, ('SIDE ONE', 'A面') if side else ('SIDE TWO', 'B面')); c.restore()
        u = bump(t, b - .1, s.e(0) + .4)
        if u and side: wiggle(c, np.sin(np.linspace(0, 6 * TAU, 700) - t * 5) * np.hanning(700), 100, 860, 720, 90, S['a'], 9, u)
        if u and not side:
            R = np.random.default_rng(int(t * 8))
            for i in range(4): text(c, ' '.join(f'{v:+06d}' for v in R.integers(-32768, 32767, 6)), 100, 640 + 48 * i, MONO(34, 600), S['b'], 0, 0, u)
        q = s.c(1); e = ss(q, q + .3, t)
        if e: badge(c, 640, 700, 'MONO', S['ink'], S['bg'], e, 2.2 * back((t - q) / .4)); dog(c, 1330, 420, 1.15 * ss(q, q + .1, t), (ss(q + .5, q + .8, t), 0), 6 * ss(q + .5, q + .9, t), (-.6, 0), t=t) if t > q else None

# ---------------------------------------------------------------- 1 air
def field(c, S, t, f, amp, x0=120, x1=1800, y0=190, y1=860, nx=58, ny=21, speed=560., red=True, start=-1e9, stop=1e9, pushes=(), a=1.):
    """Air, as dots that step forward and back when the wave comes by. f = how often, amp = how far; the front started at start."""
    X, Y = np.meshgrid(np.linspace(x0, x1, nx), np.linspace(y0, y1, ny)); R = np.random.default_rng(2); X = X + R.uniform(-7, 7, X.shape); Y = Y + R.uniform(-7, 7, X.shape); d = X - x0; tau = t - d / speed; u = np.where((tau > start) & (tau < stop), np.sin(TAU * f * tau) * amp, 0.) + sum(62 * np.exp(-((tau - q - .16) / .11) ** 2) for q in pushes); Z = X + u; pts = [skia.Point(float(p), float(q)) for p, q in zip(Z.ravel(), Y.ravel())]; c.drawPoints(skia.Canvas.kPoints_PointMode, pts, line(S['ink'], 11, a))
    if red: i, j = ny // 2, nx // 2 - 6; disc(c, Z[i, j], Y[i, j], 15, S['a'], a); return Z[i, j], Y[i, j], X[i, j]
def house(c, x, y, z, S, lit):
    c.save(); c.translate(x, y); c.scale(z, z); rect(c, -90, -120, 180, 150, S['b']); c.drawPath(poly([(-112, -118), (0, -214), (112, -118)], True), fill(S['ink'])); [rect(c, dx, -86, 46, 52, mix(S['ink'], 'ffd84a', lit), 3) for dx in (-66, 20)]; rect(c, -18, -34, 36, 64, S['ink']); c.restore()
def air(c, s, t, S):
    k = titled(c, S, t)
    if t < 3.2: arcs(c, S, t / 1.2 if t < 2.4 else 1, 1440, 905 + 800 * ss(2.4, 3.1, t), t)
    a = [s.c(i) for i in range(8)]; g = lambda i, r=.35: ss(a[i] - .3, a[i] - .3 + r, t)
    if 2.6 < t < a[3] + .1:
        o = ss(2.6, 3.1, t) * (1 - ss(a[3] - .4, a[3], t)); T = t - 3.4
        if t < a[1] - .2:      # one push, then another
            p = s.w(0, 'moves'); field(c, S, t, 1 / 1.0, 26, start=0, stop=0, red=False, a=o, pushes=(s.w(0, 'push'), p))
            for q in (s.w(0, 'push') + .1, p): 0 < t - q < 3.4 and [rect(c, 120 + 560 * (t - q) + 70 * j, 170, 16, 700, S['a'], 8, .22 - .06 * j) for j in range(3) if 120 + 560 * (t - q) + 70 * j < 1800]
            rect(c, 70 + 40 * sum(bump(t, q - .1, q + .35, .12) for q in (s.w(0, 'push') + .1, p)), 170, 34, 700, S['b'], 8)
        else:
            o2, sd, hd = s.w(2, 'often'), s.w(2, 'seldom') - .4, s.w(2, 'hard') - .2; lo, hi = .55, 1.5; f = hi if o2 - .1 < t < sd else lo; am = 24 if t < hd else 24 + 32 * ss(hd, hd + .4, t); am = 15 if f == hi else am
            r = field(c, S, t if f != hi else t, f, am, speed=560 if f != hi else 430, a=o, x1=1800 if t < hd else 1560); rect(c, 70 + math.sin(TAU * f * t) * am * .8, 170, 34, 700, S['b'], 8)
            if r and t < a[2] - .3: x, y, x_ = r; c.drawLine(x_, y - 60, x_, y + 60, line(S['a'], 4, .8)); arrow(c, x_ + 40, y - 84, x_ + 100, y - 84, S['a'], 7, 22); arrow(c, x_ - 40, y - 84, x_ - 100, y - 84, S['a'], 7, 22)
            q = s.c(1, 1)
            if q < t < a[2] - .1: x = 160 + (t - q) * 560; x < 1700 and (rect(c, x, 170, 14, 700, S['a'], 7, .7), arrow(c, x + 20, 250, x + 160, 250, S['a'], 9, 28)); u = bump(t, s.w(1, 'three') - .1, a[2] - .1); rect(c, 1150, 640, 560, 150, S['bg'], 12, u); text(c, '340 m/s', 1430, 752, JOST(120, 800), S['a'], .5, 0, u)
            if t > hd: house(c, 1700, 850, 1.25, S, ss(hd + .9, hd + 1.0, t))
            for q0, q1, tx in ((o2 - .1, sd, 'often = high'), (sd, hd, 'seldom = low'), (hd, a[3] - .2, 'hard = loud')):
                u = bump(t, q0, q1, .15)
                if u: f_ = JOST(70, 700); w = width(tx, f_); rect(c, 860 - w / 2 - 34, 470, w + 68, 110, S['bg'], 14, u); text(c, tx, 860, 548, f_, S['ink'], .5, 0, u)
    if a[3] - .2 < t < a[4]:      # ten million sheets of paper
        o = ss(a[3] - .1, a[3] + .3, t) * (1 - ss(a[4] - .35, a[4], t)); u = out((t - a[3]) / 2.2, 2); h = 660 * u; rect(c, 660, 880 - h, 190, h, S['ink'], a=o); [rect(c, 660, 880 - y, 190, 1.5, S['bg'], a=.35 * o) for y in range(0, int(h), 6)]; text(c, '10,000,000', 620, 300, JOST(84, 800), S['ink'], 1, 0, o * ss(1.2, 2, t - a[3])); label(c, 'sheets of paper: one kilometre high', 620, 346, S['ink'], None, 1, 26, o * ss(1.2, 2, t - a[3])); label(c, 'the pressure of the air', 620, 382, S['ink'], None, 1, 26, o * .7 * ss(1.2, 2, t - a[3]))
        q = s.w(3, 'two') - .3; v = back((t - q) / .5) if t > q else 0
        if v: c.drawLine(852, 219, 1010, 380, line(S['a'], 4, o)); ring(c, 1200, 470, 230 * v, S['a'], 9, o); disc(c, 1200, 470, 226 * v, 'fbf5e4', o); c.save(); c.clipPath(skia.Path().addCircle(1200, 470, 222 * v)); rect(c, 960, 560, 480, 200, S['ink'], a=o); [rect(c, 980 + 12 * i, lerp(300, 516 - 34 * i, out((t - q - .3 - .25 * i) / .5)), 440, 22, S['a'], 3, o) for i in range(2)]; c.restore(); text(c, '+ 2', 1500, 470, JOST(130, 800), S['a'], 0, 0, o); label(c, 'somebody talking to you', 1504, 520, S['ink'], None, 0, 26, o)
    if a[4] - .1 < t < a[5]:      # an atom, and an eardrum
        o = ss(a[4], a[4] + .3, t) * (1 - ss(a[5] - .35, a[5], t)); v = out((t - a[4]) / 1.); R = 300 * v; ring(c, 960, 500, R, S['b'], 7, o); [c.drawPath(smooth([(960 + R * math.cos(q + p) * (1 if i else .38), 500 + R * math.sin(q + p) * (.38 if i else 1)) for q in np.linspace(0, TAU, 14)[:-1]], True), line(S['b'], 3, o * .5)) for i, p in ((0, 0), (1, 0))]; disc(c, 960, 500, 15, S['b'], o); label(c, 'one atom', 960, 160, S['b'], None, .5, 34, o)
        q = s.w(4, 'eardrum'); u = ss(q, q + .5, t); x = 1090 + 5 * math.sin(t * 9); c.drawLine(x, 330, x, 670, line(S['a'], 9, o * u)); c.drawLine(x, 670, 1330, 740, line(S['a'], 4, o * u)); label(c, 'your eardrum', 1344, 750, S['a'], None, 0, 34, o * u); arrow(c, 1140, 500, 1112, 500, S['a'], 5, 14, o * u); arrow(c, 1052, 500, 1078, 500, S['a'], 5, 14, o * u)
    if t > a[5] - .1:      # who hears what
        o = ss(a[5], a[5] + .3, t); X = lambda f: 160 + 1600 * math.log(f / 20) / math.log(45000 / 20); k0, k1 = s.k('sweep'); p = clamp((t - k0) / 9.0); f = 120 * (45000 / 120) ** p; y = 800
        for lo, hi, col, yy, tx in ((20, 20000, S['b'], y, 'people'), (67, 45000, S['a'], y + 52, 'dogs')): u = ss(*((s.w(5, 'twenty') - .2, s.w(5, 'thousand') + .3) if tx == 'people' else (s.w(5, 'dog') - .1, s.w(5, 'forty-five'))), t); rect(c, X(lo), yy, max((X(hi) - X(lo)) * u, .1), 34, col, 17, o); text(c, tx, X(lo) + 22, yy + 25, SANS(23, 700), S['bg'], 0, 0, o * ss(.1, .3, u))
        for q in (20, 100, 1000, 10000, 20000, 45000): text(c, f'{q:,} Hz' if q > 40000 or q == 20 else f'{q:,}', X(q), y - 16, SANS(22, 600), S['ink'], 0 if q == 20 else 1 if q > 40000 else .5, 0, o * .8)
        hs = [(9000, 500), (12000, 640), (13500, 780), (15500, 920), (17500, 1060)]
        c.save(); c.clipRect(skia.Rect.MakeLTRB(0, 118, W, 744))
        for i, (q, x) in enumerate(hs): hand(c, x, 470, 1.02, (S['ink'], S['b'], 'c98a52', '7a4a2a', S['ink'])[i], clamp((t - k0 - 9 * math.log(q / 120) / math.log(45000 / 120)) / .45))
        c.restore()
        if t > k0 - .2: c.drawLine(X(f), 770, X(f), 900, line(S['ink'], 6)); f_ = f if t < k1 else 45000; text(c, f'{f_:,.0f} Hz', 160, 330, JOST(130, 800), S['ink'], 0); u = ss(k0 + 8.0, k0 + 8.3, t); label(c, 'above 20,000 there is nothing in this film either', 164, 384, S['ink'], None, 0, 26, u * .8)
        heard = ss(k0, k0 + .5, t); dog(c, 1530, 400, .86, (heard, heard) if t < a[7] - .2 else (1, .15 + .85 * (1 - ss(a[7], a[7] + .4, t))), 8 * math.sin((t - k0) * .9) * heard if t < a[7] else -14 * ss(a[7], a[7] + .5, t), (clamp((X(f) - 1500) / 500, -1, 1) if t < a[7] else -1, .6 if t < a[7] else .1), brow=ss(a[7], a[7] + .4, t), blink=float(abs((t % 4.1) - 2) < .07), t=t)

LAYERS = (('trio-bass', 'bass'), ('trio-piano', 'piano'), ('trio-kit', 'drums'), ('trio-clarinet', 'clarinet'))
def lined(c, s, t, S):
    """Four lines become one. The sounds were kept apart by score.py, so each line is what that player plays."""
    a = [s.c(i) for i in range(len(s.lines))]; b1, b2, b3 = (s.k(f'band{i}')[0] for i in (1, 2, 3)); on = (b1, b2, b3, b3); T0 = b1; u = ss(a[7] - .1, a[7] + 1.5, t); last = a[9] - .3
    if t < last + .3:
        o = 1 - ss(last - .1, last + .3, t); Y = [250, 420, 590, 760]; tot = 0
        for i, (k, tx) in enumerate(LAYERS): y = piece(sound(k), t - T0, .11, 1000); tot = tot + (y if t > on[i] else 0)
        q = ss(a[8] + 1.2, a[8] + 2.4, t)
        for i, (k, tx) in enumerate(LAYERS):
            g = ss(on[i] - .05, on[i] + .25, t)
            if u < 1 and g < 1: c.drawLine(330, Y[i], 1760, Y[i], line((S['a'], S['c'], S['ink'], S['b'])[i], 3, .38 * (1 - g) * ss(.2, .7, t)))
            if g and u < 1: y = piece(sound(k), t - T0, .11, 1000) * (3.2 if k == 'trio-kit' else 1); v = ss(0, 1, clamp(u * 1.35 - .09 * i)); wiggle(c, y * (1 - v) + tot * v, 330 - 170 * v, 1760, lerp(Y[i], 505, v), lerp(260, 330, v), mix((S['a'], S['c'], S['ink'], S['b'])[i], S['ink'], v), lerp(5, 7, v), g); text(c, tx, 300, Y[i] + 10, JOST(38, 600), (S['a'], S['c'], S['ink'], S['b'])[i], 1, 0, g * (1 - v))
        if u >= 1: wiggle(c, tot, lerp(160, 1050, q), 1760, 505, 330 * (1 - .35 * q), S['ink'], 7, o)
        w0, w1 = s.w(6, 'eardrum'), s.w(6, 'in')
        if w0 - .3 < t < a[7]: e = bump(t, w0 - .3, a[7], .25); m = piece(sound('mix'), s.start + t, .004, 1)[0] * 160; rect(c, 1590, 180, 250, 660, S['bg'], 20, .93 * e); c.drawPath(smooth([(1700, 230), (1700 + 26 + m, 505), (1700, 780)]), line(S['a'], 16, e)); ring(c, 1700, 505, 292, S['a'], 5, e * .5); text(c, 'eardrum', 1715, 836, JOST(32, 600), S['a'], .5, 0, e); d = ss(w1, w1 + .2, t) * e; arrow(c, 1690, 505, 1610, 505, S['ink'], 7, 22, d); arrow(c, 1745, 505, 1825, 505, S['ink'], 7, 22, d)
        if q > 0: record(c, 640, 510, 368 * back(q), t * 1.2, S['b'], '12305c', S['ink'], .8, ('EVERYBODY', '全体')); spiral(c, 640, 510, 360 * q, 148, 15, piece(sound('mix'), s.start + t, .5, 5000), 34, S['a'], 1.8, q * .9, 1, -t * 1.2)
    if t > last:
        o = ss(last, last + .4, t); snail(c, 960, 500, S, s.start + t, o, ss(a[9], a[9] + 2.4, t))
def snail(c, x, y, S, T, o, u, keys=88):
    """The keyboard in the inner ear, high notes at the door, low notes at the top; the keys light up with what is being heard."""
    w = sound('mix')[max(int((T - .06) * SR), 0):int((T + .06) * SR)]; F = np.abs(np.fft.rfft(w * np.hanning(len(w)), 16384)); hzs = np.fft.rfftfreq(16384, 1 / SR); A = 340.; b = .155
    for i in range(int(keys * u)):
        v = i / keys; f = 9000 * (60 / 9000) ** v; th = -.5 + v * 2.6 * TAU; r = A * math.exp(-b * v * 2.6 * TAU * .62); r1 = r * 1.0; r0 = r * .62; th1 = th + 2.6 * TAU / keys * .86; g = clamp(math.log10(1 + F[(hzs > f * .95) & (hzs < f * 1.05)].max(initial=0) * 2.2) * .75); P = [(x + q * math.cos(p) * 1.25, y + q * math.sin(p)) for q, p in ((r0, th), (r1, th), (r1, th1), (r0, th1))]; c.drawPath(poly(P, True), fill(mix(S['ink'], S['b'], g), o))
        if i % 7 in (1, 3, 6): P = [(x + q * math.cos(p) * 1.25, y + q * math.sin(p)) for q, p in ((r * .78, th - .02), (r1, th - .02), (r1, th + .06), (r * .78, th + .06))]; c.drawPath(poly(P, True), fill('0d2a52', o))
    text(c, 'high', x + 480, y - 160, JOST(38, 600), S['a'], 0, 0, o * ss(.0, .2, u)); text(c, 'low', x - 10, y + 12, JOST(30, 600), S['a'], .5, 0, o * ss(.9, 1, u))

# ---------------------------------------------------------------- 2 soot
def soot(c, s, t, S):
    c.drawImage(soot_(), 0, 0)
    if t < 3.2: wiggle(c, np.sin(np.linspace(0, 40, 1200) + t * 4) * np.sin(np.linspace(0, 9, 1200)) * np.linspace(.2, 1, 1200), 900, 1920, 420, 170 * (1 - ss(2.5, 3, t)), S['a'], 3, .9 * ss(.2, .8, t) * (1 - ss(2.5, 3, t)))
    titled(c, S, t); a = [s.c(i) for i in range(8)]
    if 2.7 < t < a[3]:
        o = ss(2.7, 3.2, t) * (1 - ss(a[3] - .4, a[3], t)); m = ss(a[1] - .5, a[1] + .3, t); place(c, photo('scott', 470, 596, S['bg'], S['ink'], cell=7, contrast=1.2), 360, 500, a=o * (1 - m)); label(c, 'Édouard-Léon Scott de Martinville', 126, 850, S['b'], None, 0, 26, o * (1 - m))
        w = s.w(0, 'ear') - .3; e = ss(w, w + .6, t) * (1 - m)
        if e: ear(c, 1200, 480, 1.5, S, e * o)
        b = s.c(0, 2); u = ss(b, b + .5, t)
        if u or m: im = photo('phonautograph', 1050, 848, S['ink'], S['bg'], cell=2.2, soft=.92, contrast=1.05); X = lerp(1200, 700, m); place(c, im, X, 490, 880, a=o * u * (1 - ss(a[2] - .3, a[2] + .2, t)))
        X0 = 700 - 440; Y0 = 490 - 355
        for w_, (x, y, r), tx, lx, ly in (('barrel', (.36, .24, .22), 'a barrel: the ear', .02, -.02), ('skin', (.655, .37, .06), 'a skin: the eardrum', .50, .10), ('bristle', (.80, .245, .10), 'a bristle', .78, .10), ('paper', (.80, .47, .13), 'soot on paper', .86, .70)):
            q = s.w(1, w_) - .1; u = ss(q, q + .3, t) * o * (1 - ss(a[2] - .3, a[2] + .1, t))
            if u: ring(c, X0 + 880 * x, Y0 + 710 * y, 880 * r * back((t - q) / .4), S['b'], 6, u); text(c, tx, 1230, 270 + 110 * ('barrel', 'skin', 'bristle', 'paper').index(w_), font('Playfair', 60, wght=600), S['b'], 0, 0, u)
        q = s.c(1, 1); u = ss(a[1] + .3, a[1] + .9, t)
        if t > a[2] - .3:
            d = t - a[2] + .3; L_ = ('clair',); v = o * ss(0, .4, d); [scratch(c, piece(sound('clair'), 1. + 1.1 * r + .5, 1.1, 700) * np.repeat(np.random.default_rng(r).choice([0, 1, 1, 1], 28), 25), 1010, 1780, 250 + 92 * r, 110, S, v * ss(.2 * r, .2 * r + .5, d), 2.6) for r in range(6)]; n = s.c(2, 1)
            dog(c, 420, 420, 1.0 * back(clamp(d / .5)), (.1, .1), 7 * math.sin(max(t - n, 0) * 1.4) * (t > n), (1, clamp(-1 + (t - a[2]) * .5, -1, .8)), brow=ss(n, n + .3, t), t=t)
            for x in (363, 477): ring(c, x, 397, 44, S['a'], 7, v)
            c.drawLine(407, 390, 433, 390, line(S['a'], 7, v))
    if a[3] - .1 < t < a[5] + .2:      # Edison: the groove, both ways
        o = ss(a[3], a[3] + .4, t) * (1 - ss(a[5] - .2, a[5] + .2, t)); k0, k1 = s.k('tinfoil'); pr, bk = s.w(3, 'press') - .2, s.w(3, 'put') - .1
        place(c, photo('edison', 520, 655, S['bg'], S['a'], cell=5), 380, 490, a=o); label(c, 'Edison, 1878, and the tinfoil phonograph', 120, 858, S['b'], None, 0, 24, o); c.save(); c.clipRect(skia.Rect.MakeLTRB(720, 130, 1840, 880))
        n = 900; D = .22; x = sound('tinfoil'); v = sound('mary-foil'); nx = 1130
        if t < bk: p = max(t - pr, 0) * .9; y = piece(v, .3 + p + (0) - D * .27, D, n) * (np.linspace(720, 1840, n) < nx if t > pr else 0); sh = 0
        elif t < k0: p = .3 + (1 - out((t - bk) / 1.2)) * .9; y = piece(v, p, D, n)
        else: p = t - k0; y = piece(v, p + D * .13, D, n)
        Y = 640 - y * 420; X = np.linspace(720, 1840, n); P = np.concatenate([np.stack([X, Y], 1), [[1840, 900], [720, 900]]]); c.drawPath(poly(P, True), fill(S['a'], .92 * o)); c.drawPath(poly(np.stack([X, Y], 1)), line('ffffff', 5, .8 * o)); [c.drawLine(720, 720 + 34 * i, 1840, 720 + 34 * i, line(S['bg'], 2, .25 * o)) for i in range(5)]
        ny = float(np.interp(nx, X, Y)); c.drawPath(poly([(nx - 20, ny - 170), (nx + 20, ny - 170), (nx, ny)], True), fill(S['ink'], o)); c.drawLine(nx, ny - 160, nx, ny - 250, line(S['ink'], 15, o)); c.drawPath(smooth([(nx - 230, 330), (nx, 330 + (ny - 640) * .5), (nx + 230, 330)]), line(S['b'], 13, o)); [c.drawLine(nx + d, 326, nx + d, 290, line(S['ink'], 16, o)) for d in (-236, 236)]; c.restore()
        up = t > k0
        if (pr < t < bk) or up:
            e = loud('mary-foil', t - k0 if up else .3 + (t - pr) * .9); [arc(c, nx, 330, 70 + 46 * i + ((t * 130) % 46 if up else 46 - (t * 130) % 46), 215, 325, S['ink'], 6, o * e * (1 - i / 5)) for i in range(4)]
        for q0, q1, tx in ((pr, bk, 'sound shakes the needle'), (k0, a[5], 'the needle shakes the air')): u = bump(t, q0, q1) * o; text(c, tx, 1500, 210, font('Playfair', 46, wght=600), S['b'], .5, 0, u)
        if up: e = loud('tinfoil', t - k0); dog(c, 1640, 420, .62, (.55 * ss(k0, k0 + .6, t) + .1 * e, 0), 9 * ss(k0 + .3, k0 + 1, t), (-1, .4), body=False)
    if a[5] - .1 < t < a[6]:
        o = ss(a[5], a[5] + .4, t) * (1 - ss(a[6] - .4, a[6], t)); text(c, '“I was never so taken aback in my life.”', 960, 330, font('Playfair', 78, wght=600), S['ink'], .5, 0, o * (1 - .6 * ss(s.c(5, 1), s.c(5, 1) + .4, t))); q = s.c(5, 1); u = (t - q) / max(s.e(5) - q, .1)
        if t > q: lamb(c, lerp(200, 1500, clamp(u)), 690 - 90 * abs(math.sin((t - q) * 5.2)), 1.25, S, o, t); c.drawLine(120, 800, 1800, 800, line(S['c'], 5, o))
    if a[6] - .1 < t < a[7]:      # the ventriloquist
        o = ss(a[6], a[6] + .4, t) * (1 - ss(a[7] - .4, a[7], t)); m, n = s.w(6, 'inspected') - .2, s.w(6, 'Then') - .1; v = ss(n, n + 1.6, t); rect(c, 150, 150, 1620, 700, S['c'], a=.16 * o); c.drawLine(1180, 150, 1180, 850, line(S['ink'], 10, o)); rect(c, 1172, 430, 18, 420, S['bg'], a=o); w = ss(n + .5, n + 1.1, t); rect(c, 1180, 430, 14 + 190 * w, 416, S['b'], a=.9 * o)
        rect(c, 250, 640, 330, 26, S['ink'], a=o); [rect(c, x, 660, 18, 190, S['ink'], a=o) for x in (275, 540)]; rect(c, 330, 590, 170, 36, S['a'], 6, o); rect(c, 300, 604, 230, 8, S['a'], a=o); person(c, 690, 850, 1.05, S['ink'], hat=None); x = lerp(980, 830, ss(m, m + .5, t)) if t < n else lerp(830, 1420, v); person(c, x, 850, 1.05, S['b'], -8 * bump(t, m + .3, n), 'top')
        e = bump(t, m + .3, n); ring(c, 752, 494, 50, S['a'], 9, e * o); c.drawLine(788, 530, 826, 566, line(S['a'], 12, e * o)); text(c, '?', 1420, 330, font('Playfair', 150, wght=800), S['b'], .5, 0, ss(n + 1.6, n + 1.9, t) * o); dog(c, 1650, 690, .42, (.3, 1 * ss(n + 1.2, n + 1.5, t)), 0, (-1, 0), t=t)
    if t > a[7] - .1:      # what is it for?
        o = ss(a[7], a[7] + .4, t); L_ = [('1', 'letters'), ('2', 'dictation'), ('3', 'books for the blind'), ('4', 'teaching'), ('5', 'music'), ('6', 'the last words of the dying'), ('7', 'musical boxes and toys'), ('8', 'clocks that speak')]; hot = {0: s.w(7, 'letters'), 1: s.w(7, 'Dictating'), 5: s.w(7, 'last'), 7: s.w(7, 'talking'), 4: s.w(7, 'Music')}; text(c, 'The Phonograph and its Future', 170, 190, font('Playfair', 54, wght=700), S['b'], 0, 0, o); label(c, 'after Edison, North American Review, 1878', 174, 232, S['c'], None, 0, 24, o)
        for i, (n, tx) in enumerate(L_): u = ss(a[7] + .3 + .13 * i, a[7] + .6 + .13 * i, t) * o; h = ss(hot[i] - .1, hot[i] + .2, t) if i in hot else 0; m = 1. if i == 4 else 0; text(c, n, 210, 320 + 76 * i, font('Playfair', 48, wght=700), S['b'], 1, 0, u); text(c, tx, 250, 320 + 76 * i, font('Playfair', 48 + 6 * h, wght=600), mix(S['c'], S['ink'], h), 0, 0, u); m and h and arrow(c, 620, 304 + 76 * i, 430, 304 + 76 * i, 'd8452f', 9, 28, h)
        dog(c, 1400, 380, 1.05, (.55, 0), 0, (-1, .2 * math.sin(t)), brow=ss(s.w(7, 'Music'), s.w(7, 'Music') + .3, t), t=t)
def ear(c, x, y, z, S, a):
    c.save(); c.translate(x, y); c.scale(z, z); p = line(S['ink'], 7, a); c.drawPath(smooth([(-60, 190), (-90, 90), (-120, -40), (-80, -170), (20, -210), (110, -150), (110, -40), (60, 30), (40, 110), (0, 190), (-60, 190)]), p); c.drawPath(smooth([(-70, -30), (-50, -120), (20, -150), (66, -100), (50, -30), (0, 10), (-10, 70)]), p); c.drawPath(smooth([(-40, 60), (-60, 20), (-30, -20), (-10, -60)]), p); [c.drawLine(120, d, 200, d + d * .2, line(S['ink'], 3, a * .6)) for d in (-40, -10, 20)]; c.restore()
def lamb(c, x, y, z, S, a, t=0.):
    c.save(); c.translate(x, y); c.scale(z, z); [c.drawLine(d, 30, d + 7 * math.sin(t * 9 + d), 84, line(S['bg'] if S['bg'] == 'ece3cd' else S['c'], 11, a)) for d in (-46, -22, 26, 50)]; [disc(c, 62 * math.cos(q) * 1.1, 40 * math.sin(q), 32, S['ink'], a) for q in np.linspace(0, TAU, 9)[:-1]]; disc(c, 0, 0, 52, S['ink'], a); c.drawOval(skia.Rect.MakeXYWH(66, -58, 54, 66), fill(S['c'], a)); c.drawOval(skia.Rect.MakeXYWH(52, -56, 30, 17), fill(S['c'], a)); disc(c, 100, -34, 5, S['ink'], a); disc(c, 86, -62, 20, S['ink'], a); c.restore()

# ---------------------------------------------------------------- 3 breath
def rays(c, S, x, y, t, col, a=.14, n=22): [c.drawPath(poly([(x, y), (x + 2400 * math.cos(q), y + 2400 * math.sin(q)), (x + 2400 * math.cos(q + TAU / n / 2), y + 2400 * math.sin(q + TAU / n / 2))], True), fill(col, a)) for q in np.arange(n) * TAU / n + t * .03]
def said(c, s, i, S, t, x, y, f, h, maxw, a=1.):
    """The words of a line, coming as they are spoken, wrapped to maxw."""
    X = 0; yy = 0; n = 0; tot = sum(len(q['en'].split()) for q in s.lines[i]['caps']); a0, a1 = s.c(i), s.e(i)
    for q in s.lines[i]['caps']:
        for w in q['en'].split():
            L_ = width(w + ' ', f)
            if X + L_ > maxw: X = 0; yy += h
            text(c, w, x + X, y + yy, f, S['ink'], 0, 0, a * ss(a0 + (a1 - a0) * n / tot - .1, a0 + (a1 - a0) * n / tot + .1, t)); X += L_; n += 1
def breath(c, s, t, S):
    a = [s.c(i) for i in range(len(s.lines))]
    if t < a[4] - .1: rays(c, S, 700, 420, t, S['a'], .12)
    titled(c, S, t)
    if 2.6 < t < a[4]:
        o = ss(2.6, 3.1, t) * (1 - ss(a[4] - .4, a[4], t)); (k0, k1), (m0, m1) = s.k('edison1'), s.k('edison2'); e = loud('edison1', t - k0) if t < k1 else loud('edison2', t - m0) if m0 < t < m1 else 0
        c.save(); c.translate(0, (1 - out((t - 2.6) / .6)) * 500); phonograph(c, 480, 610, 1.35, S, t, e); c.restore()
        if e > .05: [arc(c, 990, 250, 60 + 70 * i + (t * 160) % 70, -48, 32, S['a'], 7, e * .8 * (1 - i / 4)) for i in range(4)]
        if k0 - .2 < t < k1 + .3: said(c, s, 1, S, t, 1200, 330, font('Abril', 50), 70, 600, bump(t, k0 - .2, k1 + .3))
        if m0 - .1 < t < m1 + 1.2: said(c, s, 2, S, t, 1200, 330, font('Abril', 58), 82, 600, bump(t, m0 - .1, m1 + 1.2))
        label(c, 'Edison advertising record, 1906; the voice is Len Spencer', 1820, 886, S['a'], None, 1, 22, o * .9); u = ss(k0 + .2, k0 + .6, t); dog(c, 1010, 690, .50, (.6 * u, 0), 8 * u, (-1, -.3), brow=ss(a[3], a[3] + .3, t), t=t) if t > k0 else None
    if a[4] - .1 < t < a[5]:      # who stands where
        o = ss(a[4], a[4] + .4, t) * (1 - ss(a[5] - .4, a[5], t)); horn(c, 380, 500, 1.35, S['a'], mix(S['a'], 'ffffff', .3), t, .6 * abs(math.sin(t * 7)), 1, False) if o > 0 else None; q = s.w(4, 'stood') - .2; tb = s.w(4, 'tuba') - .1
        [arc(c, 640, 460, 200 + 230 * i, -34, 34, S['ink'], 3, .35 * o) for i in range(5)]; [text(c, tx, 640 + (200 + 230 * i), 860, SANS(24, 600), S['a'], .5, 0, o * ss(q, q + .5, t)) for i, tx in enumerate(('1 ft', '4 ft', '8 ft', '12 ft', '20 ft'))]
        for i, (tx, x, y, col, k) in enumerate((('singer', 850, 500, S['ink'], 1.), ('violin', 1080, 330, 'e9c27a', .75), ('banjo', 1100, 640, 'e9c27a', .75), ('clarinet', 1320, 470, 'cf9a55', .75), ('trombone', 1520, 330, 'b07a3c', .8), ('tuba', 1720, 560, '9a5b32', 1.15))):
            u = back((t - q - .12 * i) / .4) if t > q + .12 * i else 0; x = x if tx != 'tuba' else lerp(1300, 1720, ss(tb, tb + .7, t)); disc(c, x, y, 62 * k * u, col, o); u > .8 and text(c, tx, x, y + 9, SANS(25 * k ** .5, 700), S['c'], .5, 0, o * ss(.8, 1, u))
    if a[5] - .1 < t < a[6]:      # fifty times
        o = ss(a[5], a[5] + .4, t) * (1 - ss(a[6] - .4, a[6], t)); q = s.c(5, 1); n = int(clamp((t - q - .2) / (s.e(5) - q - .1)) * 50) if t > q else 1
        for i in range(max(n, 1)): x, y = 560 + (i % 10) * 118, 250 + (i // 10) * 122; k = back(clamp((t - q - .2) - i * (s.e(5) - q - .1) / 50, 0, .2) / .2) if i else 1; rect(c, x - 32 * k, y - 46 * k, 64 * k, 92 * k, 'c9a56b', 8, o); [c.drawLine(x - 30 * k, y - 30 + 15 * j, x + 30 * k, y - 30 + 15 * j, line('6b4a22', 2, o * .6)) for j in range(5)]; c.drawOval(skia.Rect.MakeXYWH(x - 32 * k, y - 54 * k, 64 * k, 18 * k), fill('8a6a3a', o))
        text(c, f'× {max(n, 1)}', 420, 560, font('Abril', 170), S['a'], 1, 0, o)
    if a[6] - .1 < t < a[8]:      # George W. Johnson
        o = ss(a[6], a[6] + .4, t) * (1 - ss(a[8] - .4, a[8], t)); k0, k1 = s.k('johnson'); e = loud('johnson', t - k0) if k0 < t < k1 else 0; place(c, photo('johnson', 500, 700, S['c'], S['ink'], crop=(.02, .01, .98, .99), cell=5.4, contrast=1.1), 420, 500 - 7 * e, a=o, frame=S['a'], fw=12); u = ss(s.c(6, 1) - .2, s.c(6, 1) + .4, t); place(c, photo('johnson-recording', 820, 660, S['c'], 'e9c27a', cell=5.4), 1260, 480, a=o * u * (1 - .65 * ss(k0 - .1, k0 + .3, t)), frame=S['a'], fw=12); label(c, 'George W. Johnson recording, The Phonoscope, 1898', 850, 868, S['a'], None, 0, 24, o * u); text(c, 'George W. Johnson', 850, 260, font('Abril', 84), S['ink'], 0, 0, o * (1 - u))
        if t > k0:
            R = np.random.default_rng(4); N = 24
            for i in range(N):
                q = i / N * (k1 - k0); g = loud('johnson', q + .1); x, y = 860 + (i % 6) * 145 + R.uniform(-14, 14), 270 + (i // 6) * 150 + R.uniform(-16, 16); v = back((t - k0 - q) / .25) if t > k0 + q else 0; v and text(c, 'ha', x, y, font('Abril', (54 + 74 * g) * v), S['a'] if i % 2 else S['ink'], .5, 0, o)
    if a[8] - .1 < t < a[9]:      # the waffle
        o = ss(a[8], a[8] + .4, t) * (1 - ss(a[9] - .4, a[9], t)); place(c, photo('berliner', 700, 700, S['c'], S['a'], crop=(.08, 0, .84, 1), cell=5.4), 450, 500, a=o, frame=S['ink'], fw=12); label(c, 'Emile Berliner', 100, 888, S['a'], None, 0, 24, o); q = s.w(8, 'stamped') - .2; ph = (t - q) * 1.6; d = max(0, math.sin(ph * TAU)) if t > q else 0; n = max(int(ph + .5), 0) if t > q else 0; x = 1360
        [c.drawOval(skia.Rect.MakeXYWH(x - 215, 790 - 13 * i, 430, 34), fill('17110f' if i % 2 else '2b2220', o)) for i in range(min(n, 26))]
        yb = 780 - 13 * min(n, 26) - 24; rect(c, x - 26, 130, 52, yb - 330 + 210 * d, S['ink'], a=o * .7); rect(c, x - 250, yb - 215 + 185 * d, 500, 40, S['ink'], 8, o); [rect(c, x - 230 + 46 * i, yb - 176 + 185 * d, 30, 14, S['ink'], 3, o) for i in range(11)]; w = s.w(8, 'thousand') - .2; text(c, '× 1,000', 1800, 330, font('Abril', 110), S['a'], 1, 0, o * ss(w, w + .3, t))
    if a[9] - .1 < t < a[11]:
        o = ss(a[9], a[9] + .4, t) * (1 - ss(a[11] - .4, a[11], t)); k0, k1 = s.k('caruso'); on = ss(k0, k0 + .4, t); place(c, photo('caruso', 540, 720, S['c'], S['ink'], cell=5.4), 440, 500, a=o, frame=S['a'], fw=12); label(c, 'Enrico Caruso, “E lucevan le stelle”, 1902', 160, 896, S['a'], None, 0, 24, o); record(c, 1300, 500, 350, t * 5, S['b'], S['c'], S['ink'], 1, ('CARUSO', '卡鲁索')); spiral(c, 1300, 500, 340, 135, 11, piece(sound('caruso'), t - k0 if t > k0 else -9, .6, 5000), 34, S['a'], 1.8, on * o, 1, -t * 5); text(c, 'Milan, 1902', 850, 200, font('Abril', 54), S['ink'], 0, 0, o * (1 - on)); dog(c, 1735, 720, .46, (.75 * on, 0), 9 * on, (-1, -.2), blink=on, t=t)
    if t > a[11] - .1:      # Nipper, and the machine that was painted out
        o = ss(a[11], a[11] + .4, t); q = s.w(12, 'machine') - .3; w = ss(q, q + 2.6, t); fr = (.0, 0, 1, 1); W_, H_ = 900, 668; X, Y = 720, 500; A = skia.Rect.MakeXYWH(X - W_ / 2 - 26, Y - H_ / 2 - 26, W_ + 52, H_ + 52); c.drawRect(A, fill(S['a'], o)); place(c, colour('nipper-phonograph', 900, 668), X, Y, a=o)
        if w > 0:
            c.save(); p = skia.Path(); R = np.random.default_rng(1); n = 26
            for i in range(int(n * w) + 1): u = clamp(n * w - i); yy = Y - H_ / 2 + H_ * (i + .5) / n; p.addRect(skia.Rect.MakeLTRB(X - W_ / 2, yy - H_ / n / 2 - 1, X - W_ / 2 + W_ * u, yy + H_ / n / 2 + 1)) if u else None
            c.clipPath(p, skia.ClipOp.kIntersect, True); place(c, colour('nipper-gramophone', 900, 668), X, Y, a=o); c.restore(); i = min(int(n * w), n - 1); u = n * w - i; bx, by = X - W_ / 2 + W_ * clamp(u), Y - H_ / 2 + H_ * (i + .5) / n
            if w < 1: c.drawLine(bx, by, bx + 90, by + 120, line('8a5a2c', 16)); c.drawPath(poly([(bx - 14, by + 8), (bx + 14, by - 12), (bx + 34, by + 26), (bx + 14, by + 40)], True), fill('2b2220'))
        label(c, 'Francis Barraud: Dog looking at and listening to a Phonograph, 1898' if w < .5 else 'His Master’s Voice, 1899', X - W_ / 2 - 24, 892, S['a'], None, 0, 23, o); q = s.c(11, 2); u = bump(t, q - .1, a[12] + .6); u and (bubble(c, 1560, 230, 560, 170, S['ink'], (120, 50), u), text(c, 'Dogs don’t listen', 1560, 218, font('Abril', 48), S['c'], .5, 0, u), text(c, 'to phonographs.', 1560, 276, font('Abril', 48), S['c'], .5, 0, u)); f = ss(q + .8, q + 1.2, t); dog(c, 1610, 540, .84, (.8 - .7 * f, .1), -6 * f, (-1 if t > a[12] or t < q else .2, -.2 if t < q or t > a[12] else -1), brow=f, blink=float(abs((t % 3.7) - 2) < .07), t=t)

# ---------------------------------------------------------------- 4 wire
def fan(c, S, x, y, r, u, a=1.):
    """A fan of the twenties."""
    for i in range(9): q = 180 + 180 * i / 9; k = out(u * 1.6 - i * .06); [arc(c, x, y, r * (1 - .16 * j) * k, q + 1.2, q + 18.8, (S['a'], S['b'], S['ink'])[j % 3], r * .035, a) for j in range(5) if k > 0]
def bars(c, x, y, w, h, name, t, lo, hi, S, a=1., n=30, col=None):
    """What is in the sound at this moment, from low to high."""
    s_ = sound(name); i = int(t * SR); d = s_[max(i - 2048, 0):i + 2048]; d = np.pad(d, (0, 4096 - len(d))) if len(d) < 4096 else d; F = np.abs(np.fft.rfft(d * np.hanning(4096))); e = np.geomspace(40, 10000, n + 1); f = np.fft.rfftfreq(4096, 1 / SR)
    for k in range(n):
        m = F[(f >= e[k]) & (f < max(e[k + 1], e[k] + 12))].max(initial=0); v = clamp((20 * math.log10(m / 60 + 1e-6) + 46) / 46) if i > 0 else 0; q = lo <= e[k] <= hi; rect(c, x + w * k / n, y - h, w / n - 5, h, S['ink'], 3, .08 * a); rect(c, x + w * k / n, y - h * v, w / n - 5, max(h * v, 3), col or (S['a'] if q else S['b']), 3, a)
def wire(c, s, t, S):
    a = [s.c(i) for i in range(len(s.lines))]
    if t < 3.2: fan(c, S, 1500, 960, 760, t / 1.2, 1 - ss(2.4, 3., t))
    titled(c, S, t); T = s.start + t
    if 2.7 < t < a[1] - .1:
        o = ss(2.7, 3.2, t) * (1 - ss(a[1] - .5, a[1] - .1, t)); q = s.w(0, 'stronger') - .3; g = ss(q, q + .6, t); mic(c, 330, 380, 1.15, S['a'], S['bg'], loud('voice', T) * 3); y = piece(sound('voice'), T, .05, 520); wiggle(c, y, 500, 960, 400, 300, S['b'], 6, o); valve(c, 1040, 390, 1.35, S['ink'], .4 + .6 * g * loud('voice', T), o); wiggle(c, y, 1130, 1800, 400, 300 + 1500 * g, S['c'], 6 + 5 * g, o)
        p = ss(a[0] + 1.2, a[0] + 1.8, t); place(c, photo('wilson', 1300, 218, S['bg'], S['a'], cell=3.4, soft=.6), 1170, 752, a=o * p); label(c, 'San Diego, September 1919: 50,000 people hear the president through loudspeakers', 520, 894, S['a'], None, 0, 23, o * p)
    if a[1] - .3 < t < a[5]:      # horn against microphone
        o = ss(a[1] - .2, a[1] + .2, t) * (1 - ss(a[5] - .4, a[5], t)); (k0, k1), (m0, m1) = s.k('acoustic'), s.k('electric'); mi = ss(a[3] - .2, a[3] + .2, t)
        for (b0, b1, nm, x, tx, lo, hi, h) in ((k0, k1, 'acoustic', 170, '1924', 260, 2300, 1 - mi), (m0, m1, 'electric', 1030, '1925', 70, 6200, mi)): v = o * (.28 + .72 * h); text(c, tx, x + (110 if nm == 'electric' else 0), 270, font('Limelight', 110), S['a'] if h > .5 else S['ink'], 0, 0, v); bars(c, x, 800, 720, 380, nm, t - b0 if b0 < t < b1 else -9, lo, hi, S, v); text(c, 'low', x, 846, SANS(24, 600), S['ink'], 0, 0, v * .8); text(c, 'high', x + 720, 846, SANS(24, 600), S['ink'], 1, 0, v * .8)
        horn(c, 690, 260, .62, S['a'], mix(S['a'], 'ffffff', .3), t, loud('acoustic', t - k0), 1, False); mic(c, 1620, 220, .5, S['a'], S['bg'], loud('electric', t - m0) * 3); label(c, 'the same band, through two simulated machines', 170, 896, S['a'], None, 0, 22, o * .8); dog(c, 960, 250, .52, (.45 + .55 * ss(m0, m0 + .5, t) if t > k0 else .1, 0), 7 * ss(m0, m0 + .5, t), (-1 if t < a[3] else 1, .4), body=False)
    if a[5] - .1 < t < a[6]:
        o = ss(a[5], a[5] + .4, t) * (1 - ss(a[6] - .4, a[6], t)); disc(c, 1420, 330, 190, 'f7e7b8', o); disc(c, 1500, 290, 170, S['bg'], o); mic(c, 700, 420, 1.2, S['a'], S['bg'], 3 * loud('voice', T)); w = s.w(5, 'cardinal') - .3
        R = np.random.default_rng(2); [disc(c, R.uniform(100, 1820), R.uniform(130, 500), R.uniform(1.5, 4), S['ink'], o * (.4 + .4 * math.sin(t * 2 + i))) for i in range(40)]
        for i in range(5): u = (t * .5 + i / 5) % 1; text(c, 'ooh', 840 + 330 * u, 390 - 130 * u + 24 * math.sin(u * 9 + i), font('Limelight', 46 + 26 * u), S['c'], 0, 0, o * math.sin(math.pi * u) * .9)
        if t > w: x = lerp(2050, 1560, out((t - w) / .6)); person(c, x, 880, 1.25, S['ink'], 0, 'red'); k = ss(w + .9, w + 1.2, t); [c.drawPath(smooth([(x + d * 62, 600), (x + d * 104, 540), (x + d * 48, 470)]), line(S['ink'], 24, k)) for d in (-1, 1)]
    if a[6] - .1 < t < a[9]:      # coil, magnet, cone
        o = ss(a[6], a[6] + .4, t) * (1 - ss(a[9] - .4, a[9], t)); w = [s.w(6, x) for x in ('coil', 'magnet', 'cone')]; sh = ss(s.c(6, 2) - .5, s.c(6, 2) + .2, t); pc = ss(s.c(6, 1) - .1, s.c(6, 1) + .4, t); push = float(piece(sound('mix'), T, .006, 1)[0]) * 230 + (0 if t < a[7] else 0)
        place(c, photo('rice-kellogg', 760, 490, S['bg'], S['a'], cell=4.4), lerp(960, 420, sh), lerp(480, 420, sh), lerp(1000, 560, sh), a=o * pc); label(c, 'Edward Kellogg and Chester Rice with their loudspeaker, 1925', lerp(460, 140, sh), lerp(850, 640, sh), S['a'], None, 0, 23, o * pc)
        if t < s.c(6, 1) + .3: wiggle(c, piece(sound('voice'), T, .05, 900), 120, 1800, 480, 900, S['c'], 7, o * (1 - pc))
        if sh > 0 and t < a[8] - .1:
            c.save(); c.translate(1120, 470); c.scale(sh, sh); cone(c, 0, 0, 1.25, push, S); c.restore(); d = o * ss(a[7], a[7] + .3, t)
            for q, tx, x, y, col, lx, ly in ((w[0], 'coil', 1090, 512, S['a'], 1010, 760), (w[1], 'magnet', 950, 340, S['c'], 830, 250), (w[2], 'paper cone', 1240, 330, S['ink'], 1480, 180)): u = ss(q - .1, q + .2, t) * o; text(c, tx, lx, ly, font('Limelight', 48), col, .5, 0, u)
            for i in range(7): x = 1330 + 74 * i + push * 1.2 * math.exp(-i * .2); c.drawPath(smooth([(x, 250), (x + 46, 470), (x, 690)]), line(S['ink'], 7, d * (1 - i / 8)))
        if t > a[8] - .2:
            v = ss(a[8] - .1, a[8] + .4, t) * o; X = [1000, 1290, 1530, 1700, 1810]; Z = [1., .62, .36, .2, .10]
            for i, (x, z) in enumerate(zip(X, Z)): q = back((t - a[8] - .2 * i) / .45) if t > a[8] + .2 * i else 0; q > 0 and cone(c, x, 470, z * q, push * (1 + i * .5), S); q > 0 and text(c, ('1925', 'radio', 'television', 'phone', 'ear')[i], x - 20 * z, 470 + 330 * z + 40, SANS(26, 600), S['a'], .5, 0, v)
    if a[9] - .1 < t < a[14]:      # the front meets the back
        o = ss(a[9], a[9] + .4, t) * (1 - ss(a[14] - .4, a[14], t)); bx = ss(a[11], a[11] + .5, t); (k0, k1), (m0, m1) = s.k('nobox'), s.k('box'); nm, q0 = ('nobox', k0) if t < a[11] else ('box', m0); on = k0 < t < k1 or m0 < t < m1; mv = math.sin(t * 7) * 15 if not on else float(piece(sound(nm), t - q0, .006, 1)[0]) * 130
        X, Y = 620, 480
        if bx: rect(c, X - 330, Y - 300 * bx, 420, 600 * bx, '7a4a28', 10, o); rect(c, X - 306, Y - 276 * bx, 390, 552 * bx, mix('7a4a28', '000000', .45), 6, o)
        c.save(); c.translate(X, Y); cone(c, 0, 0, .92, mv, S); c.restore(); sp = 120
        c.save(); c.clipRect(skia.Rect.MakeLTRB(0, 118, W, 905))
        for i in range(5): r = 150 + 62 * i + (t * sp) % 62; f = o * clamp(1 - (r - 150) / 330); arc(c, X + 90, Y, r, -58 - 50 * (1 - bx), 58 + 50 * (1 - bx), S['c'], 9, f); bx < 1 and arc(c, X - 40, Y, r + 60, 122 - 30, 238 + 30, S['b'], 9, f * (1 - bx) * .9)
        c.restore(); w = s.w(9, 'cancel') - .2; u = ss(w, w + .3, t) * (1 - bx) * o; [text(c, '+ −', X + 60, Y + d, SANS(54, 800), S['ink'], .5, 0, u) for d in (-300, 340)]
        text(c, 'push', X + 330, Y - 260, font('Limelight', 38), S['c'], .5, 0, o); text(c, 'pull', X - 330, Y - 260, font('Limelight', 38), S['b'], .5, 0, o * (1 - bx)); v = ss(k0 - .3, k0 + .1, t) * o * (1 - ss(a[13] - .2, a[13] + .2, t)); bars(c, 1130, 720, 660, 420, nm, t - q0 if on else -9, 40, 300, S, v); text(c, 'low', 1130, 768, SANS(26, 600), S['ink'], 0, 0, v); text(c, 'high', 1790, 768, SANS(26, 600), S['ink'], 1, 0, v)
        if t > a[13] - .2: dog(c, 1450, 370, .95 * back(clamp((t - a[13] + .1) / .5)), (.95, .05), 5, (-1, .1), t=t)
    if a[14] - .1 < t < a[15]:      # seventeen metres and seventeen millimetres
        o = ss(a[14], a[14] + .4, t) * (1 - ss(a[15] - .4, a[15], t)); w0, w1 = a[14] + .3, s.c(14, 1); wb, ws, wd = s.w(14, 'big') - .2, s.w(14, 'small') - .2, s.c(14, 3); n = ss(s.c(14, 2) - .5, s.c(14, 2) + .1, t); v = o * (1 - n)
        if v > 0:
            u = out((t - w0) / 1.6); x = np.linspace(0, 1, 500); wiggle(c, np.sin(x[:max(int(500 * u), 2)] * TAU), 160, 160 + 1600 * u, 400, 170, S['c'], 12, v); c.drawLine(160, 630, 160 + 1600 * u, 630, line(S['ink'], 4, v)); text(c, '17 m', 960, 734, font('Limelight', 90), S['c'], .5, 0, v * ss(.7, 1, u)); bus(c, 520, 610, 1., S, v * ss(.3, .6, u)); label(c, 'a 12-metre bus', 520, 660, S['ink'], None, .5, 24, v * ss(.3, .6, u)); u = ss(w1, w1 + .4, t) * v; rect(c, 1400, 750, 400, 130, S['bg'], 10, u); wiggle(c, np.sin(np.linspace(0, TAU, 60)), 1440, 1464, 815, 22, S['b'], 6, u); text(c, '17 mm', 1500, 838, font('Limelight', 66), S['b'], 0, 0, u)
        if n > 0:
            lo = float(np.abs(piece(sound('box'), (t * .9) % 5, .02, 1)[0])) * .5; front(c, 620, 500, 440, 700, dict(S, c='7a4a28'), .05 * math.sin(t * 6) * (t > wb), .10 * math.sin(t * 40) * (t > ws)) if o * n > .02 else None; u = ss(wb, wb + .3, t) * o; wiggle(c, np.sin(np.linspace(0, 2 * TAU, 400) - t * 6), 880, 1500, 626, 74, S['c'], 12, u); text(c, 'thunder', 1540, 642, font('Limelight', 52), S['c'], 0, 0, u); u = ss(ws, ws + .3, t) * o; wiggle(c, np.sin(np.linspace(0, 26 * TAU, 900) - t * 40), 880, 1500, 311, 26, S['b'], 5, u); text(c, 'cymbals', 1540, 326, font('Limelight', 52), S['b'], 0, 0, u); u = ss(wd, wd + .3, t) * o; rect(c, 1130, 425, 330, 86, S['a'], 12, u); text(c, 'crossover', 1295, 480, font('Limelight', 46), S['bg'], .5, 0, u); arrow(c, 1295, 418, 1295, 360, S['b'], 8, 24, u); arrow(c, 1295, 518, 1295, 566, S['c'], 8, 24, u)
    if t > a[15] - .1:
        o = ss(a[15], a[15] + .4, t); w = s.c(15, 1) + .6; u = ss(w, w + 1.4, t); v = ss(s.c(15, 2), s.c(15, 2) + .8, t); h = lerp(720, 300, u); W_ = lerp(560, 200, u); x = lerp(640, 760, v); y = lerp(870, 548, v); rect(c, x - W_ / 2, y - h, W_, h, '7a4a28', 10, o); u < .6 and (c.drawLine(x, y - h + 20, x, y - 20, line('4a2a14', 5, o * (1 - u * 1.6))), [disc(c, x + d, y - h / 2, 9, S['a'], o * (1 - u * 1.6)) for d in (-26, 26)]); u > .3 and front(c, x, y - h / 2, W_, h, dict(S, c='7a4a28'), .04 * math.sin(t * 6), 0)
        if v < 1: q = 1200; rect(c, q - 40, 260, 560, 420, S['ink'], 16, .10 * o * (1 - v)); n = 9; amp = 1 + .25 * math.sin(t * 5); [c.drawPath(smooth([(q + 60 + i * 34 * amp, 330 if i % 2 else 610) for i in range(n)]), line(S['a'], 10, o * (1 - v)))]; rect(c, q + 60 + (n - 1) * 34 * amp, 310, 26, 320, S['c'], 6, o * (1 - v)); text(c, 'air, sealed in', q + 240, 750, font('Limelight', 44), S['a'], .5, 0, o * ss(w, w + .3, t) * (1 - v))
        if v: rect(c, 300, 548, 1320, 26, S['a'], a=o * v); R = np.random.default_rng(3); x = 900; [(rect(c, x + 46 * i, 548 - hh, 40, hh, (S['c'], S['b'], S['ink'], '8a3b2a')[i % 4], 3, o * v)) for i, hh in enumerate(R.integers(190, 290, 14))]; [rect(c, 330 + 44 * i, 548 - hh, 38, hh, (S['b'], '8a3b2a', S['c'], S['ink'])[i % 4], 3, o * v) for i, hh in enumerate(R.integers(190, 290, 7))]; dog(c, 960, 720, .5, (1, .1), 0, (-.6, -1), body=False)
def bus(c, x, y, z, S, a):
    c.save(); c.translate(x, y); c.scale(z, z); rect(c, -400, -190, 800, 160, S['a'], 22, a); [rect(c, -370 + 108 * i, -170, 88, 62, S['bg'], 8, a) for i in range(7)]; [disc(c, d, -26, 36, S['ink'], a) for d in (-260, 250)]; [disc(c, d, -26, 15, S['bg'], a) for d in (-260, 250)]; c.restore()

# ---------------------------------------------------------------- 5 tape
@lru_cache(4)
def copied(n, w=520, h=600):
    """The dog's portrait, copied n times on a bad copier: a little softer, a little dirtier each time."""
    q = np.zeros((h, w, 4), 'u1'); s = skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(w, h, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType), q); c = s.getCanvas(); c.clear(hexc('fdf6e6')); dog(c, w / 2, 270, 1.35, (.7, 0), 5, body=False); g = cv2.cvtColor(q, cv2.COLOR_RGBA2GRAY).astype('f4') / 255; R = np.random.default_rng(1)
    for i in range(n): g = cv2.GaussianBlur(g, (0, 0), 1.25); g = g + R.normal(0, .062, g.shape).astype('f4'); g = np.clip((g - .5) * 1.045 + .5 - .001, 0, 1)
    o = rgb('0d1a22') * (1 - g[..., None]) + rgb('fdf6e6') * g[..., None]; return skia.Image.fromarray(np.dstack([o, np.full(g.shape, 255.)]).astype('u1'), colorType=skia.kRGBA_8888_ColorType)
def tape_(c, s, t, S):
    a = [s.c(i) for i in range(len(s.lines))]; T = s.start + t
    if t < 3.2: u = 1 - ss(2.4, 3., t); reel(c, 1500, 380, 420 * u, S['a'], S['b'], t * 1.6); reel(c, 1150, 980, 330 * u, S['a'], S['c'], t * 2)
    titled(c, S, t)
    if 2.7 < t < a[1]:
        o = ss(2.7, 3.2, t) * (1 - ss(a[1] - .4, a[1], t)); q = s.c(0, 1); g = ss(q + .9, q + 2.4, t); L = lerp(700, 1700, g); x = lerp(560, 130, g); y = 470; rect(c, x, y - 52, L, 104, mix('fdf6e6', '7a4a2e', ss(q + .4, q + 1.6, t)), 10, o); m = ss(s.w(0, 'strip'), s.w(0, 'metal') + .3, t) * (1 - g); rect(c, x + L - 210, y - 52, 60 * m, 104, 'e9b93f', a=o); rect(c, x, y - 52, 60, 104, S['b'], 10, o * (1 - g)); [c.drawPath(smooth([(x - 10 + 14 * math.sin(k * .8 + t * 2), y - 60 - 40 * k) for k in range(6)]), line(S['ink'], 9, .5 * o * (1 - g)))]
        R = np.random.default_rng(1)
        if t > q: [disc(c, 130 + 1700 * R.random(), y - 330 + 300 * ((R.random() + (t - q) * .7) % 1), R.uniform(3, 8), S['a'], o * (1 - ss(q + 2.4, q + 3, t))) for _ in range(110)]
        w = s.w(0, 'remember') - .5; u = ss(w, w + .4, t); u and wiggle(c, piece(sound('voice'), T, .16, 1200), 130, 1830, y, 420, S['ink'], 5, u * o); text(c, 'Fritz Pfleumer, Dresden, 1928', 130, 760, font('LeagueGothic', 76), S['ink'], 0, 1, o)
    if a[1] - .1 < t < a[3]:      # two in the morning
        o = ss(a[1], a[1] + .4, t) * (1 - ss(a[3] - .4, a[3], t)); rect(c, 0, 0, 1920, 1080, S['a'], a=.72 * o); disc(c, 1580, 260, 90, 'fdf6e6', o); disc(c, 1620, 236, 84, mix(S['bg'], S['a'], .72), o); r = ss(a[2] - .1, a[2] + .3, t); rect(c, 180, 420, 620, 400, '6b3d22', 34, o); rect(c, 220, 460, 330, 320, '3b2212', 20, o); [c.drawLine(236 + 26 * i, 470, 236 + 26 * i, 770, line('a8743f', 4, o * .6)) for i in range(12)]; disc(c, 672, 560, 80, 'f0c66a', o); c.drawLine(672, 560, 672 + 62 * math.cos(-1.1 + .25 * math.sin(t)), 560 + 62 * math.sin(-1.1 + .25 * math.sin(t)), line(S['b'], 6, o)); disc(c, 672, 720, 30, 'f0c66a', o); text(c, '02:00', 1180, 330, font('LeagueGothic', 200), S['ink'], .5, 4, o)
        [arc(c, 385, 620, 380 + 60 * i + (t * 90) % 60, -60, 10, S['ink'], 5, o * .5 * (1 - i / 5)) for i in range(5)]
        for i in range(9): x = 960 + 92 * i; y = 850 - 46 * (i % 3); person(c, x, y, .62, S['c'], 4 * math.sin(t * 3 + i)) if (1 - r) * o > .3 else None; c.drawLine(x + 10, y - 120, x + 60 + 22 * math.sin(t * 6 + i), y - 150, line(S['ink'], 5, (1 - r) * o))
        if r: reel(c, 1160, 620, 190 * r, S['ink'], '5a3a26', t * 2.2, .86); reel(c, 1600, 620, 190 * r, S['ink'], '5a3a26', t * 2.2, .60); c.drawPath(smooth([(1040, 760), (1240, 850), (1520, 850), (1700, 740)]), line('5a3a26', 12, o * r)); w = s.w(2, 'home') - .4; u = back((t - w) / .4) if t > w else 0; u and (rect(c, 1260, 660, 250 * u, 100 * u, S['b'], 6, o, -6), text(c, 'IN PIECES', 1262 + 125 * u, 726, font('LeagueGothic', 62 * u), S['ink'], .5, 1, o))
    if a[3] - .1 < t < a[4]:      # Bing Crosby
        o = ss(a[3], a[3] + .4, t) * (1 - ss(a[4] - .4, a[4], t)); place(c, photo('crosby', 860, 760, S['a'], S['c'], crop=(0, .02, 1, .75), cell=6.2, contrast=1.25), 560, 510, a=o); text(c, 'Bing Crosby', 1040, 260, font('LeagueGothic', 150), S['ink'], 0, 1, o); g = s.w(3, 'golf', 0); m = s.w(3, 'fifty') - .2; u = ss(m, m + .3, t); text(c, '$50,000', 1040, 420, font('LeagueGothic', 130), S['b'], 0, 1, o * u); text(c, 'AMPEX', 1520, 420, font('LeagueGothic', 130), S['ink'], 0, 1, o * ss(m + 1.4, m + 1.7, t)); z = s.w(3, 'air') - .3; v = ss(z, z + .2, t); rect(c, 1040, 500, 330, 120, S['b'] if v and (t * 2) % 1 < .8 else S['a'], 12, o * v); text(c, 'ON AIR', 1205, 590, font('LeagueGothic', 90), S['ink'], .5, 3, o * v)
        c.drawLine(1040, 850, 1820, 850, line(S['ink'], 6, o)); c.drawLine(1740, 850, 1740, 640, line(S['ink'], 7, o)); c.drawPath(poly([(1744, 640), (1840, 668), (1744, 700)], True), fill(S['b'], o)); w = s.w(3, 'golf', 1) - .4 if t > z else g - .2; p = clamp((t - w) / 1.1); disc(c, lerp(1080, 1738, p), 836 - 300 * math.sin(math.pi * p) * (1 if p < 1 else 0), 13, 'ffffff', o)
    if a[4] - .1 < t < a[7]:      # the razor blade
        o = ss(a[4], a[4] + .4, t) * (1 - ss(a[7] - .4, a[7], t)); k0, k1 = s.k('splice'); J = json.loads((HERE / 'build/clips/splice.json').read_text('utf8')); P = J['pieces']; t2 = J['second']; x = sound('splice'); sc = 1560 / P[-1][2]; cut = t2 - 1.0; u = t - k0; y0 = 470; rect(c, 120, y0 - 110, 1680, 220, S['a'], 6, .25 * o); X = {}; acc = 180; order = [2, 3, 4, 1, 0]
        for k in order: X[k] = acc; acc += (P[k][2] - P[k][1]) * sc
        mv = ss(cut + .35, t2 - .05, u); w_ = 0
        for k, (w, p, q) in enumerate(P):
            xa = lerp(180 + p * sc, X[k], mv); L_ = (q - p) * sc; lift = 70 * math.sin(math.pi * mv) * (1 if k in (0, 1) else -.6); lo, hi = peaks(x, p, q, max(int(L_ / 4), 2)); g = 6 * ss(cut, cut + .3, u); rect(c, xa + g / 2, y0 - 80 - lift, L_ - g, 160, '6b4329', 3, o); blocks(c, lo, hi, xa + g / 2 + 3, xa + L_ - g / 2 - 3, y0 - lift, 170, S['ink'], o); text(c, w.strip('.').lower(), xa + L_ / 2, y0 + 150 - lift, font('LeagueGothic', 76), S['ink'], .5, 1, o)
            if u > cut: v = bump(u, cut + .12 * k, cut + .12 * k + .3, .06); v and c.drawPath(poly([(xa - 26, y0 - 230 + 110 * v), (xa + 26, y0 - 230 + 110 * v), (xa + 26, y0 - 130 + 110 * v), (xa, y0 - 104 + 110 * v), (xa - 26, y0 - 130 + 110 * v)], True), fill('e4e8ea', o))
        ph = 180 + u * sc if 0 < u < P[-1][2] else None; ph = 180 + (u - t2) * sc if u > t2 and t < k1 else ph; ph and ph < 1790 and c.drawLine(ph, y0 - 130, ph, y0 + 100, line(S['b'], 7, o)); e = ss(t2, t2 + 1.2, u); lamb(c, 1500, 790, .8, dict(S, bg='x', c='0d1a22'), o * ss(t2 - .2, t2, u), t if u < 9 else 0); disc(c, 1395, 780, 26, S['b'], o * e); rect(c, 1378, 802, 34, 52, S['b'], 10, o * e); f = s.c(6); text(c, 'time', 180, 830, font('LeagueGothic', 170), S['b'], 0, 2, o * ss(f, f + .3, t)); ss(f, f + .3, t) and rect(c, 180, 772, 260 * ss(f + 1, f + 1.4, t), 10, S['ink'], a=o)
    if t > a[7] - .1:      # copies of copies
        o = ss(a[7], a[7] + .4, t); h = o * (1 - ss(s.c(7, 1) - .3, s.c(7, 1), t)); R = np.random.default_rng(int(t * 30))
        if h: g = ss(a[7], s.c(7, 1), t); rect(c, 130, 400, 1660, 170, '6b4329', a=h); wiggle(c, np.sin(np.linspace(0, 60, 1300) + t * 9) * .20 * np.sin(np.linspace(0, 9, 1300)) + R.normal(0, .015 + .10 * g, 1300), 130, 1790, 485, 300, S['ink'], 3.5, h); text(c, 'h' + 'i' + 's' * int(3 + 22 * g), 130, 760, font('LeagueGothic', 150), S['b'], 0, 2, h)
        q = [(s.c(7, 1), 1, 'gen1'), (a[9], 8, 'gen8'), (a[11], 20, 'gen20')]
        for i, (w, n, nm) in enumerate(q):
            u = back((t - w + .2) / .4) if t > w - .2 else 0; k0, k1 = s.k(nm); x = 400 + 560 * i
            if u > 0: place(c, copied(n), x, 440, 440 * u, a=o, frame=S['ink'], fw=16, rot=(-2, 1.4, -1)[i]); text(c, str(n), x - 200, 870, font('LeagueGothic', 120), S['b'], 0, 0, o); on = k0 < t < k1; wiggle(c, piece(sound(nm), t - k0, .2, 500) if on else np.zeros(9), x - 110, x + 230, 836, 330, S['ink'], 4, o)
        w = a[13]; t > w and rect(c, 90, 120, 1740, 770, S['bg'], a=.86 * ss(w, w + .4, t)); u = ss(w, w + .4, t); text(c, 'side two', 960, 600, font('LeagueGothic', 330), S['b'], .5, 2, u * ss(w + .8, w + 1.3, t))

# ---------------------------------------------------------------- 6 two ears
def opdots(c, S, t, a=1.):
    """Two sets of rings that disagree, as on the stereo records of 1960."""
    for x, col in ((520, S['a']), (1400, S['b'])): [ring(c, x, 520, 40 + 62 * i + (t * 40) % 62, col, 22, a * clamp(1.2 - i / 16)) for i in range(16)]
def topview(c, x, y, z, S, a=1., phones=False):
    """Your head, from above, looking up the picture."""
    c.save(); c.translate(x, y); c.scale(z, z); c.drawOval(skia.Rect.MakeXYWH(-92, -112, 184, 224), fill(S['ink'], a)); c.drawPath(poly([(-20, -106), (0, -146), (20, -106)], True), fill(S['ink'], a)); [c.drawOval(skia.Rect.MakeXYWH(d * 98 - 17, -30, 34, 62), fill(S['ink'], a)) for d in (-1, 1)]
    if phones: [rect(c, d * 112 - 24, -52, 48, 104, S['a'], 18, a) for d in (-1, 1)]; c.drawPath(smooth([(-112, 0), (0, -10), (112, 0)]), line(S['a'], 20, a))
    c.restore()
def ears_(c, s, t, S):
    a = [s.c(i) for i in range(len(s.lines))]; T = s.start + t; sw = s.c(1, 1); M, C_ = SL['mono'], SL['two']
    if t < 3.2: o = 1 - ss(2.4, 3., t); [ring(c, 1300, 540, 50 + 80 * i, M['a'], 34, o * .5) for i in range(12)]
    titled(c, S, t)
    if 2.7 < t < a[1]:      # the cinema
        o = ss(2.7, 3.2, t) * (1 - ss(a[1] - .4, a[1], t)); rect(c, 260, 170, 1400, 560, 'efece4', 6, o); w = s.w(0, 'walks') - .3; u = ss(w, s.c(0, 1) - .2, t); x = lerp(430, 1490, u); person(c, x, 730, 1.15, M['ink'], 3 * math.sin(t * 9) * (0 < u < 1), 'top'); v = bump(t, s.w(0, 'voice') - .3, a[1]); bubble(c, 960, 280, 330, 110, M['ink'], (0, 46), o * ss(3.6, 4., t)); text(c, 'Good evening.', 960, 293, SANS(38, 700), M['c'], .5, 0, o * ss(3.6, 4., t)); v and arrow(c, 1140, 340, x - 90, 380, M['a'], 7, 24, v * o); [person(c, 330 + 140 * i, 960, .62, '1d1c1b') for i in range(10)]; rect(c, 0, 905, 1920, 175, M['bg']); k = ss(s.c(0, 1), s.c(0, 1) + .4, t); label(c, 'Alan Blumlein, patent applied for on 14 December 1931', 262, 156, M['ink'], None, 0, 24, o * k);
    if a[1] - .1 < t < sw + .02: o = ss(a[1], a[1] + .4, t); badge(c, 1072, 190, 'MONO', M['ink'], M['bg'], o, 2.1); dog(c, 960, 520, .88, (1, 0), 6, (0, 0), t=t); [wiggle(c, piece(sound('mix'), T, .06, 500), x, x + 560, 520, 420, M['ink'], 6, o) for x in (130, 1230)]
    if sw <= t < a[3]:      # and this is two
        k0, k1 = s.k('open'); u = out((t - sw) / 1.0); o = 1 - ss(a[3] - .4, a[3], t); c.save(); c.clipRect(skia.Rect.MakeWH(W, 905)); opdots(c, C_, t, u * o); disc(c, 960, 520, 370 * u, C_['c'], o); c.restore(); e = back((t - sw - .1) / .5); dog(c, 960, 520, .88, (1, clamp(e, 0, 1.12)), 4 * math.sin(t * 4), (0, 0), mouth=ss(sw + .4, sw + .8, t), brow=1, wag=t * 12, t=t); badge(c, 1108, 190, 'STEREO', C_['ink'], C_['bg'], u * o, 2.1 * back((t - sw) / .5)); y = stereo('mix'); i = int(T * SR); n = 2880
        for k, x in ((0, 90), (1, 1330)): q = y[k][max(i - n // 2, 0):i + n // 2]; q = q[:len(q) // 6 * 6].reshape(-1, 6).mean(1); wiggle(c, q, x, x + 500, 790, 100 / max(np.abs(q).max(), .15), C_['ink'], 7, u * o)
    if a[3] - .1 < t < a[4]:
        o = ss(a[3], a[3] + .4, t) * (1 - ss(a[4] - .4, a[4], t)); topview(c, 860, 520, 1.5, C_, o); f = s.w(3, 'first'); sh = s.w(3, 'shadow') - .3; sx, sy = 1560, 400; disc(c, sx, sy, 34, C_['b'], o); r = ((t * .55) % 1.3) * 1050
        for j in range(3): q = r - 90 * j; 40 < q < 1000 and arc(c, sx, sy, q, 120, 230, C_['b'], 10, o * .7 * (1 - q / 1100))
        R_, L_ = (860 + 150, 520), (860 - 150, 520); c.drawLine(sx, sy, *R_, line(C_['a'], 8, o)); c.drawPath(smooth([(sx, sy), (980, 330), (800, 330), L_]), line(C_['a'], 8, o * ss(f, f + .3, t))); text(c, '0 ms', 1040, 640, C_['face'](60), C_['ink'], 0, 0, o * ss(f - .3, f, t)); text(c, '+ 0.7 ms', 640, 690, C_['face'](60), C_['ink'], 1, 0, o * ss(f + .8, f + 1.1, t)); u = ss(sh, sh + .5, t) * o; c.drawPath(poly([(730, 420), (300, 480), (260, 760), (760, 660)], True), fill(C_['ink'], .20 * u))
    if a[4] - .1 < t < a[6]:      # the dog goes round your chair
        o = ss(a[4], a[4] + .4, t) * (1 - ss(a[6] - .4, a[6], t)); k0, k1 = s.k('walk'); [ring(c, 960, 500, r, C_['c'], 40, .55 * o) for r in (150, 250, 350)]; topview(c, 960, 500, .85, C_, o, True); label(c, 'headphones on', 960, 170, C_['ink'], None, .5, 30, o * (1 - ss(k0 + 1, k0 + 2, t))); az, d = path_(); j = int(clamp((t - k0) * SR, 0, len(az) - 1)); A, D = az[j], d[j]; r = 90 + 215 * min(D, 3.0) ** .8; X, Y = 960 + r * 1.35 * math.sin(A), 500 - r * math.cos(A); at_ear = D < .5
        if t > k0 - .6: fl = 1 if math.cos(A) > 0 else -1; walker(c, X + (70 if at_ear else 0), Y - 10, .52, t, fl if not at_ear else -1, nose=.12 if at_ear else 0, ear=.35, speed=0 if at_ear else 1.)
        if at_ear and D < .4: text(c, 'sniff', X + 190, Y - 130, C_['face'](54), C_['ink'], .5, 0, o * (.4 + .6 * abs(math.sin(t * 17))))
    if a[6] - .1 < t < a[8]:      # a kitchen in Utah
        o = ss(a[6], a[6] + .4, t) * (1 - ss(a[8] - .4, a[8], t)); l = s.w(6, 'wrote') - .2; u = out((t - l) / .6); ph = a[7]
        rect(c, 90, 800, 1740, 26, C_['b'], a=o); rect(c, 190, 480, 420, 320, C_['ink'], 10, o); [disc(c, 260 + 95 * i, 530, 20, C_['c'], o) for i in range(4)]; rect(c, 240, 580, 320, 180, C_['b'], 10, o); c.drawPath(smooth([(270, 470), (270, 350), (530, 350), (530, 470)], False), fill(C_['a'], o)); rect(c, 250, 460, 300, 20, C_['a'], 8, o); dome(c, 400, 336, .62, C_, o); [c.drawPath(smooth([(340 + 60 * i + 14 * math.sin(k + t * 3 + i), 240 - 34 * k) for k in range(4)]), line(C_['ink'], 7, .35 * o)) for i in range(3)]
        if u > 0 and t < ph + .3: c.save(); c.translate(lerp(2300, 1230, u), 470); c.rotate(5); rect(c, -320, -270, 640, 270, 'a8cdf0', a=o); rect(c, -320, 0, 640, 270, 'f6b3cc', a=o); [text(c, tx, -270, -190 + 74 * i, font('Playfair', 48, wght=500), '5a1f8a', 0, 0, o * ss(l + .5 + .35 * i, l + .8 + .35 * i, t)) for i, tx in enumerate(('To the United States Navy.', 'Gentlemen, I have made', 'a better pair of ears', 'in my kitchen.', 'N. Baldwin, Utah, 1910'))]; c.restore()
        if t > ph - .1: v = ss(ph - .1, ph + .3, t); rect(c, 700, 150, 1130, 640, C_['bg'], 20, v * o); [dome(c, 780 + 104 * (i % 10), 240 + 58 * (i // 10), .20, dict(C_, ink=C_['ink'] if i < 10 * clamp(int((t - ph) * 1.2), 0, 1) else mix(C_['bg'], C_['ink'], .30)), v * o) for i in range(100)];
    if a[8] - .1 < t < a[9]:
        o = ss(a[8], a[8] + .4, t) * (1 - ss(a[9] - .4, a[9], t)); q = s.c(8, 1); u = ss(q - .1, q + .4, t); place(c, photo('operator', 560, 700, C_['ink'], C_['c'], cell=5.4), lerp(520, 400, u), 500, a=o); label(c, 'a radio operator in the trenches, 1914', lerp(240, 120, u), 884, C_['ink'], None, 0, 24, o); place(c, colour('theatrophone', 520, 700, crop=(.02, .01, .98, .94)), 1240, 500, a=o * (1 - u) * ss(a[8] + .5, a[8] + .9, t)); label(c, 'and in 1890s Paris, for the opera', 980, 884, C_['ink'], None, 0, 24, o * (1 - u))
        if u: rect(c, 860, 610, 720, 230, C_['b'], 18, o * u); record(c, 1160, 590, 210, t * 3.4, C_['a'], C_['ink'], C_['c']); rect(c, 1480, 560, 26, 110, C_['ink'], 8, o * u); c.drawLine(1492, 570, 1330, 610, line(C_['ink'], 12, o * u)); c.drawPath(smooth([(1580, 760), (1700, 800), (1740, 640), (1650, 470)]), line(C_['ink'], 8, o * u)); dome(c, 1640, 300, 1.05, C_, o * u); dog(c, 1640, 330, .56, (1, 1), 4 * math.sin(t * 7), phones=None, body=False, blink=1)
    if a[9] - .1 < t < a[10]:      # the Walkman
        o = ss(a[9], a[9] + .4, t) * (1 - ss(a[10] - .4, a[10], t)); q = s.w(9, 'two') - .2; g = s.c(9, 2); u = ss(g - .1, g + .3, t); v = o * (1 - u)
        if v > 0:
            c.save(); c.translate(960, 500); rect(c, -230, -300, 460, 600, '3e63b5', 26, v); rect(c, -230, -300, 460, 150, 'cfd6df', 26, v); rect(c, -190, -110, 380, 300, '1c2a4a', 16, v); [reel(c, d, 40, 62, 'cfd6df', '6b4329', t * 2, .5) for d in (-92, 92)]; text(c, 'TPS-L2', 0, 262, SANS(34, 700), 'cfd6df', .5, 2, v); rect(c, -60, -330, 120, 40, 'ff7a1a', 10, v); [disc(c, d, -224, 16, '1c2a4a', v) for d in (110, 170)]; c.restore(); e = ss(q, q + .5, t) * v
            for d, x in ((110, 1560), (170, 380)): c.drawPath(smooth([(960 + d, 276), (960 + (420 if d == 110 else -260), 150 if d == 110 else 130), (x, 300)]), line(C_['ink'], 7, e))
            person(c, 1560, 870, 1.3, C_['ink']) if e > .3 else None; e > .3 and dome(c, 1560, 432, .62, C_, v); e > .3 and dog(c, 380, 430, .8, (1, 1), -4, (1, 0), phones=C_['a'], t=t); w = s.w(9, 'alone') - .4; text(c, 'HOTLINE', 960, 140, SANS(30, 800, 110), 'c94a00', .5, 3, v * bump(t, a[9] + .3, w))
        if u: [(person(c, 130 + 185 * i, 880 - 26 * (i % 2), 1.0, (C_['ink'], C_['b'])[i % 2], 5 * math.sin(t * (4 + i * .37) + i)), dome(c, 130 + 185 * i + (330 * .087) * math.sin(t * (4 + i * .37) + i), 880 - 26 * (i % 2) - 336, .46, dict(C_, ink=C_['a']), o * u)) for i in range(10)]
    if a[10] - .1 < t < a[12]:      # push and pull
        o = ss(a[10], a[10] + .4, t) * (1 - ss(a[12] - .4, a[12], t)); q = s.c(10, 2); k0, k1 = s.k('anc'); u = ss(q - .3, q + .2, t); v = o * (1 - u); plane(c, lerp(500, 1250, clamp((t - a[10]) / 7)), 420, 1.5, C_, v, t); [c.drawPath(smooth([(x, 700 + 14 * math.sin(t + x)), (x + 90, 672), (x + 190, 704)]), line('ffffff', 26, .6 * v)) for x in range(120, 1800, 330)]
        if u:
            n = 700; ph = np.linspace(0, 5 * TAU, n); y = (np.sin(ph - t * 9) + .5 * np.sin(1.63 * ph - t * 12 + 1) + .22 * np.sin(3.1 * ph + t * 7)) * .5; m, z, ad = s.w(10, 'Measure') - .1, s.w(10, 'opposite') - .4, s.w(10, 'Add') - .1; g = ss(k0 + 3.0, k0 + 4.6, t) if t > k0 else 0; e = o * u; wiggle(c, y, 420, 1760, 270, 120, C_['b'], 12, e * ss(m, m + .3, t)); wiggle(c, -y, 420, 1760, 510, 120, C_['a'], 12, e * ss(z, z + .3, t)); wiggle(c, y * (1 - g), 420, 1760, 760, 120, C_['ink'], 14, e * ss(ad, ad + .3, t)); [text(c, tx, 370, yy, C_['face'](44), col, 1, 0, e * ss(w, w + .3, t)) for tx, yy, col, w in (('noise', 285, C_['b'], m), ('its opposite', 525, C_['a'], z), ('sum', 775, C_['ink'], ad))]
    if t > a[12] - .1: o = ss(a[12], a[12] + .4, t); dog(c, 960, 420, 1.1, (.9, .9), 3 * math.sin(t * 1.2), phones=C_['a'], blink=1, t=t); [ring(c, 960, 480, 420 + 90 * i, C_['c'], 30, .5 * o * (1 - i / 7)) for i in range(6)]
@lru_cache(1)
def path_(): from clips import walk_path; return walk_path()
def dome(c, x, y, z, S, a=1.):
    """A pair of headphones."""
    c.save(); c.translate(x, y); c.scale(z, z); c.drawPath(smooth([(-120, 40), (-118, -60), (-60, -130), (0, -142), (60, -130), (118, -60), (120, 40)]), line(S['ink'], 24, a)); [rect(c, d * 124 - 34, -10, 68, 124, S['ink'], 26, a) for d in (-1, 1)]; c.restore()
def plane(c, x, y, z, S, a, t):
    if a <= 0: return
    c.save(); c.translate(x, y + 8 * math.sin(t * 2)); c.scale(z, z); c.drawPath(smooth([(-300, -10), (-260, -40), (180, -44), (270, -18), (290, 6), (240, 34), (-240, 34)], True), fill('ffffff', a)); c.drawPath(poly([(-290, -20), (-340, -120), (-280, -120), (-220, -30)], True), fill(S['a'], a)); c.drawPath(poly([(-40, 10), (-140, 130), (-80, 130), (70, 14)], True), fill(S['b'], a)); [disc(c, -200 + 34 * i, -12, 8, S['ink'], a) for i in range(11)]; rect(c, -60, 66, 80, 34, S['ink'], 14, a); c.restore()

def turn(c, s, t, S):
    """The end of a side: the needle runs round and round, somebody has to get up, and the whole picture is turned over."""
    a = [s.c(0), s.c(0, 1), s.c(1)]; e0 = s.e(0); u = ss(e0 + 1.0, e0 + 3.0, t); th = u * math.pi; C2 = SL['numbers']; front_ = th < math.pi / 2; Q = S if front_ else C2; c.clear(hexc('0f0d10')); c.save(); m = skia.Matrix(); k = math.cos(th); D = 2600.; f = lambda x: (960 + x * k * D / (D + x * math.sin(th)), lambda y: 540 + (y - 540) * D / (D + x * math.sin(th)) * (1 - .12 * math.sin(th))); xl, yl = f(-960); xr, yr = f(960); m.setPolyToPoly([skia.Point(0, 0), skia.Point(W, 0), skia.Point(W, H), skia.Point(0, H)], [skia.Point(xl, yl(0)), skia.Point(xr, yr(0)), skia.Point(xr, yr(H)), skia.Point(xl, yl(H))]); c.concat(m)
    if not front_: c.translate(W, 0); c.scale(-1, 1)
    c.drawRect(skia.Rect.MakeWH(W, H), fill(Q['bg'])); r = 1.8 * TAU * t * 33.3 / 60 / 1.8; record(c, 960, 480, 740, r if front_ else -.2 + r * ss(a[2] - 1, a[2], t), Q['a'] if front_ else Q['b'], Q['ink'], 'fff3d6', .8, ('SIDE ONE', 'A面') if front_ else ('SIDE TWO', 'B面'), 14); [ring(c, 960, 480, 286 + 7 * math.sin(r), 'ffffff', 2, .3)]
    if front_: q = -.20 + .015 * math.sin(r); c.save(); c.translate(1800, 60); c.rotate(math.degrees(q) + 40); c.drawLine(0, 0, 0, 810, line('cfd3d8', 26)); rect(c, -34, 780, 68, 120, 'cfd3d8', 10); c.restore(); disc(c, 1800, 60, 80, '9ea4ab')
    c.restore()
    if t < e0 + 1.4: dog(c, 330, 640, .8, (1, 1), 0, (1, -.4), t=t) if t > a[0] else None
    if e0 + 1.4 <= t < e0 + 3.2: q = (t - e0 - 1.4) / 1.8; c.save(); c.translate(330 + 1270 * q, 640 - 80 * q - 420 * math.sin(math.pi * q)); c.rotate(360 * q); dog(c, 0, -120, .62, (1, 1), 0, (0, 0), brow=1, mouth=.8); c.restore()
    if t >= e0 + 3.2: dog(c, 1600, 560, .8, (.9, .9), 6 * math.exp(-(t - e0 - 3.2) * 2) * math.sin((t - e0) * 18), (-1, -.2), t=t)
    if t > a[2]: q = s.w(1, 'four') - .3; v = ss(q, q + .3, t); text(c, '78 rpm: 4 minutes', 120, 200, SANS(44, 800), C2['ink'], 0, 0, v); text(c, '33 1/3 rpm: 23 minutes', 120, 262, SANS(44, 800), C2['b'], 0, 0, v)
SCENES1 = dict(cold=cold, title=title, air=air, line=lined, soot=soot, horn=breath, wire=wire, tape=tape_, two=ears_, flip=turn)
