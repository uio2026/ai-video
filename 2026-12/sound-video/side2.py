"""Side two: numbers, pits, no mouth, less, the dark room, tools, and the man in Paris again. Each scene draws the moment t of its shot."""
from kit import *
from side1 import scratch, sheet, soot_, lamb, dome, arcs, field, topview

# ---------------------------------------------------------------- 1 numbers
CURVE = lambda x: .55 * np.sin(x * TAU * 1.3 + .4) + .30 * np.sin(x * TAU * 3.1 + 1.) + .15 * np.sin(x * TAU * 5.2 + 2.)
def numbers(c, s, t, S):
    a = [s.c(i) for i in range(len(s.lines))]
    if t < 3.2:
        o = 1 - ss(2.4, 3., t); X, Y = np.meshgrid(np.arange(38), np.arange(20)); h = 10 - 6 * np.sin(X * .42 + t * 2.2) * np.sin(X * .13 + 1); on = np.abs(Y - h) < 1.2; [disc(c, 640 + 34 * x, 170 + 36 * y, 13 if q else 4, S['ink'] if not q else S['b'], o * (1 if q else .35)) for x, y, q in zip(X.ravel(), Y.ravel(), on.ravel())]
    titled(c, S, t); f = font('SpaceMono', 46)
    if 2.7 < t < a[1]:      # the wave gets dirty
        o = ss(2.7, 3.2, t) * (1 - ss(a[1] - .4, a[1], t)); q = s.c(0, 1); w = s.c(0, 2); n = 4; x = np.linspace(0, 1, 260); R = np.random.default_rng(int(t * 12))
        for i in range(n):
            u = ss(q - .3 + .7 * i, q + .1 + .7 * i, t) if i else 1; X = 130 + 440 * i; rect(c, X, 250, 380, 380, S['a'], 8, o * u); wiggle(c, np.clip(CURVE(x + t * .12) * .75 + R.normal(0, .001 + .11 * i, 260), -1.05, 1.05), X + 12, X + 368, 440, 170, S['ink'], 6 - .6 * i, o * u); text(c, str(i + 1), X + 190, 700, f, S['ink'], .5, 0, o * u); i < n - 1 and arrow(c, X + 386, 440, X + 434, 440, S['b'], 9, 22, o * ss(q + .3 + .7 * i, q + .6 + .7 * i, t))
        u = ss(w, w + .4, t) * o; text(c, 'dirt? wave?', 1830, 800, font('SpaceMono', 60), S['b'], 1, 0, u)
    if a[1] - .1 < t < a[2]:      # measure it
        o = ss(a[1], a[1] + .4, t) * (1 - ss(a[2] - .4, a[2], t)); m = s.w(1, 'Measure') - .2; z = s.c(1, 1); n = 24; v = o * (1 - ss(z - .3, z + .1, t)); x = np.linspace(0, 1, 700); y0 = 440; wiggle(c, CURVE(x), 160, 1760, y0, 230, S['ink'], 8, v * (1 - .7 * ss(m + 1.4, m + 2.2, t)))
        for i in range(n):
            u = ss(m + .07 * i, m + .15 + .07 * i, t); X = 160 + 1600 * (i + .5) / n; val = float(CURVE((i + .5) / n)); u and (c.drawLine(X, y0, X, y0 - 230 * val, line(S['b'], 5, v * u)), disc(c, X, y0 - 230 * val, 13, S['b'], v * u), text(c, f'{val * 99:+.0f}', X, 800, font('SpaceMono', 28), S['ink'], .5, 0, v * u))
        if t > z - .3:
            v = o * ss(z - .2, z + .2, t)
            for i in range(5):
                X = 280 + 340 * i; u = ss(z + .28 * i - .2, z + .28 * i, t) * v; q = np.random.default_rng(i); text(c, '7', X, 640, font('SpaceMono', 330), S['ink'], .5, 0, u); [disc(c, X + q.normal(0, 90), 530 + q.normal(0, 90), q.uniform(3, 9 + 7 * i), S['ink'] if j % 2 else S['bg'], u * .85) for j in range(22 * i)]; text(c, '= 7', X, 800, font('SpaceMono', 66), S['b'], .5, 0, u * ss(z + 1.6, z + 1.9, t))
    if a[2] - .1 < t < a[3]:      # fifty-five tons
        o = ss(a[2], a[2] + .4, t) * (1 - ss(a[3] - .4, a[3], t)); w = s.w(2, 'fifty-five') - .3; v = s.c(2, 1); u = ss(v - .2, v + .3, t); [valve(c, 200 + 170 * (i % 10), 300 + 270 * (i // 10), .85, S['ink'], .5 + .5 * math.sin(t * 5 + i), o * (1 - u) * ss(a[2] + .06 * i, a[2] + .1 + .06 * i, t)) for i in range(20)] if u < 1 else None
        if u: place(c, photo('sigsaly', 900, 715, S['ink'], S['bg'], cell=5), 570, 500, a=o * u, frame=S['ink'], fw=8); label(c, 'SIGSALY, 1943', 122, 896, S['ink'], None, 0, 24, o * u); text(c, '55 t', 1440, 420, font('SpaceMono', 230), S['b'], .5, 0, o * ss(w, w + .2, t)); [elephant(c, 1130 + 158 * (i % 5), 560 + 150 * (i // 5), .30, S['ink'], o * back(clamp((t - w - .5 - .09 * i) / .3))) for i in range(10) if t > w + .5 + .09 * i]; label(c, 'about ten elephants, for one telephone call', 1064, 830, S['ink'], None, 0, 28, o * ss(w + 1.3, w + 1.6, t))
    if a[3] - .1 < t < a[4]:      # one line, and only one
        o = ss(a[3], a[3] + .4, t) * (1 - ss(a[4] - .4, a[4], t)); q = s.c(3, 1); z = s.c(3, 2); n = 27; x = np.linspace(0, 1, 1400); y0 = 470; st = bump(t, a[3] + .8, q + .4); i = np.minimum((x * n).astype(int), n - 1); wiggle(c, CURVE((i + .5) / n), 160, 1760, y0, 250, S['c'], 5, o * st); st and text(c, 'steps?', 1500, 230, font('SpaceMono', 60), S['c'], .5, 0, o * st)
        w = s.w(3, 'exactly') - .2; tr = bump(t, q + .3, w, .2); k = int(t * 5) % 6; extra = np.sin(math.pi * (x * n - .5)) * (.55 * math.sin(k * 2.1 + 1)); wiggle(c, CURVE(x) + extra, 160, 1760, y0, 250, mix(S['bg'], S['ink'], .45), 4, o * tr); tr and label(c, 'wiggles more than once every two dots: not allowed', 160, 830, S['ink'], None, 0, 26, o * tr * .8)
        g = ss(w, w + 1.4, t); m = max(int(1400 * g), 2); g and wiggle(c, CURVE(x[:m]), 160, 160 + 1600 * g, y0, 250, S['b'], 10, o); [disc(c, 160 + 1600 * (j + .5) / n, y0 - 250 * float(CURVE((j + .5) / n)), 14, S['ink'], o) for j in range(n)]; u = ss(z + .7, z + 1., t); text(c, 'exactly', 1500, 230, font('SpaceMono', 90), S['b'], .5, 0, o * u)
    if a[4] - .1 < t < a[7]:      # the dots begin to lie
        from clips import ALIAS
        o = ss(a[4], a[4] + .4, t) * (1 - ss(a[7] - .4, a[7], t)); k0, k1 = s.k('alias'); p = clamp((t - k0) / ALIAS[2]); fr = ALIAS[0] + (ALIAS[1] - ALIAS[0]) * p; X0, X1, Y0, Y1 = 230, 1080, 800, 200; X = lambda q: lerp(X0, X1, q); Y = lambda q: lerp(Y0, Y1, q / 8000); c.drawLine(X0, Y0, X1, Y0, line(S['ink'], 5, o)); c.drawLine(X0, Y0, X0, Y1, line(S['ink'], 5, o)); [text(c, f'{q // 1000},000' if q else '0', X0 - 16, Y(q) + 9, font('SpaceMono', 26), S['ink'], 1, 0, o) for q in (0, 2000, 4000, 6000, 8000)]; c.drawLine(X0, Y(4000), X1, Y(4000), line(S['ink'], 3, o * .4)); g = lambda q: ALIAS[0] + (ALIAS[1] - ALIAS[0]) * q; h = lambda q: g(q) if g(q) < 4000 else 8000 - g(q)
        if t > k0: P = np.linspace(0, p, max(int(200 * p), 2)); c.drawPath(poly([(X(q), Y(g(q))) for q in P]), line(S['c'], 7, o * .55)); c.drawPath(poly([(X(q), Y(h(q))) for q in P]), line(S['b'], 11, o)); disc(c, X(p), Y(g(p)), 15, S['c'], o); disc(c, X(p), Y(h(p)), 18, S['b'], o)
        text(c, 'the note', X(.62), Y(6900), font('SpaceMono', 38), S['c'], 1, 0, o * ss(k0, k0 + .4, t)); text(c, 'what the dots say', X(.5), Y(700), font('SpaceMono', 38), S['b'], .5, 0, o * ss(k0 + 3, k0 + 3.4, t)); w = a[6]; vis = ss(w - .1, w + .3, t); cyc = np.linspace(0, 1, 900); nf = fr / 1000 * 1.6; v = o * (1 - vis); wiggle(c, np.sin(cyc * nf * TAU), 1180, 1800, 460, 130, S['c'], 4, v * .6); ns = 8 * 1.6; xs = (np.arange(int(ns)) + .5) / ns; wiggle(c, np.sin(cyc * nf * TAU) if fr < 4000 else np.sin((cyc - xs[0]) * (nf - ns) * TAU + xs[0] * nf * TAU), 1180, 1800, 460, 130, S['b'], 7, v); [disc(c, 1180 + 620 * q, 460 - 130 * math.sin(q * nf * TAU), 11, S['ink'], v) for q in xs]
        if vis: wheel(c, 1490, 480, 250, S, t, o * vis); text(c, '24 pictures a second', 1490, 800, font('SpaceMono', 34), S['ink'], .5, 0, o * vis)
    if a[7] - .1 < t < a[14]:      # the ruler
        o = ss(a[7], a[7] + .4, t) * (1 - ss(a[14] - .4, a[14], t)); L_ = ((a[7], 16, 'bits16', '65,536'), (a[9], 4, 'bits4', '16'), (a[11], 1, 'bits1', '2')); q0, n, nm, tx = [L for L in L_ if t >= L[0] - .1][-1] if t >= a[7] - .1 else L_[0]; k0, k1 = s.k(nm); on = k0 < t < k1; x = sound(nm); T = t - k0 if on else .42; y = piece(x, T, .030, 1200 if n < 16 else 700); y = y / (np.abs(x).max() + 1e-6); amp = 270; y0 = 500
        lv = {16: 60, 4: 16, 1: 2}[n]; [c.drawLine(420, y0 - amp + 2 * amp * (i + .5) / lv, 1800, y0 - amp + 2 * amp * (i + .5) / lv, line(S['ink'], 2 if n > 1 else 4, o * (.12 if n == 16 else .28))) for i in range(lv)]; wiggle(c, y, 420, 1800, y0, amp, S['ink'], 7, o); u = back((t - q0) / .4); text(c, str(n), 240, 480, font('SpaceMono', 230 * max(u, .01)), S['b'], .5, 0, o); text(c, 'bits' if n > 1 else 'bit', 240, 560, font('SpaceMono', 60), S['ink'], .5, 0, o); text(c, f'{tx} steps', 240, 640, font('SpaceMono', 36), S['ink'], .5, 0, o); t > a[13] - .1 and dog(c, 240, 760, .50, (.9, .9), 0, (.5, -1), brow=1, body=False)
    if t > a[14] - .1:      # noise that helps
        o = ss(a[14], a[14] + .4, t); di = t > a[16] - .1; k0, k1 = s.k('dither' if di else 'fade'); on = k0 < t < k1; nm = 'dither' if di else 'fade'; T = t - k0 if on else (.05 if t < k0 else 4.9); amp = 1300; st = .11 * .62 * amp; y0 = 450; [c.drawLine(120, y0 + d * st, 1180, y0 + d * st, line(S['ink'], 3, o * .3)) for d in (-2, -1, 0, 1, 2)]; wiggle(c, piece(sound(nm), T, .012, 576), 120, 1180, y0, amp, S['ink'], 5 if not di else 3, o)
        if di: z = sound(nm); i = int(T * SR); m = cv2.GaussianBlur(z[max(i - 288, 0):i + 288].reshape(1, -1), (0, 0), 14).ravel(); wiggle(c, m, 120, 1180, y0, amp, S['b'], 9, o)
        label(c, 'one step', 1010, y0 - st - 12, S['ink'], None, 0, 24, o * .8); text(c, 'with noise' if di else 'without', 120, 860, font('SpaceMono', 56), S['b'] if di else S['ink'], 0, 0, o); p = clamp(T / 5.0); place(c, faded(di, int(p * 24) / 24), 1510, 480, 560, a=o, frame=S['ink'], fw=8); label(c, 'the same thing done to a picture', 1230, 852, S['ink'], None, 0, 24, o)
@lru_cache(60)
def faded(noise, p, w=420, h=480):
    """The dog fades into the white, and there are only four greys to do it with."""
    q = np.zeros((h, w, 4), 'u1'); f = skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(w, h, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType), q); c = f.getCanvas(); c.clear(hexc('ffffff')); dog(c, w / 2, 270, 1.05, (.9, .9), 0, body=False); g = cv2.cvtColor(q, cv2.COLOR_RGBA2GRAY).astype('f4') / 255; g = 1 - (1 - g) * (1 - .93 * p); R = np.random.default_rng(int(p * 24)); n = R.random(g.shape) - R.random(g.shape) if noise else 0; g = np.clip(np.round(g * 3 + n), 0, 3) / 3; o = rgb('141414') * (1 - g[..., None]) + rgb('ffffff') * g[..., None]; return skia.Image.fromarray(np.dstack([o, np.full(g.shape, 255.)]).astype('u1'), colorType=skia.kRGBA_8888_ColorType)
def elephant(c, x, y, z, col, a):
    if a <= 0: return
    c.save(); c.translate(x, y); c.scale(z, z); c.drawPath(smooth([(-190, 10), (-180, -110), (-90, -160), (40, -150), (110, -170), (180, -150), (215, -80), (210, 40), (232, 110), (205, 118), (176, 40), (150, 0), (120, 30), (118, 130), (60, 130), (54, 50), (-60, 50), (-66, 130), (-126, 130), (-134, 40)], True), fill(col, a)); c.drawPath(smooth([(70, -140), (30, -90), (50, -10), (110, -20), (126, -100)], True), fill(mix(col, 'f5c518', .28), a)); c.restore()
def wheel(c, x, y, r, S, t, a):
    """A wagon wheel, really drawn 24 times a second while it turns a little less than one spoke each time."""
    n = 10; k = int(t * 24); rot = k * (TAU / n) * .93; ring(c, x, y, r, S['ink'], 26, a); [c.drawLine(x, y, x + r * math.cos(rot + TAU * i / n), y + r * math.sin(rot + TAU * i / n), line(S['ink'] if i else S['b'], 15 if i else 18, a)) for i in range(n - 1, -1, -1)]; disc(c, x, y, 38, S['ink'], a); arc(c, x, y, r + 46, -60, 0, S['c'], 9, a); e = 0.; arrow(c, x + (r + 46) * math.cos(e - .05), y + (r + 46) * math.sin(e - .05), x + (r + 46) * math.cos(e + .06), y + (r + 46) * math.sin(e + .06), S['c'], 9, 30, a)

# ---------------------------------------------------------------- 2 pits
def discs(c, s, t, S):
    a = [s.c(i) for i in range(len(s.lines))]; F = lambda z: font('Unbounded', z, wght=700)
    if t < 3.2: cd(c, 1430, 560, 520 * (.6 + .4 * out(t / 1.2)), t * 40, 1 - ss(2.4, 3., t))
    titled(c, S, t)
    if 2.7 < t < a[1]: o = ss(2.7, 3.2, t) * (1 - ss(a[1] - .4, a[1], t)); u = ss(s.w(0, '44100') - .2, s.w(0, '44100') + .6, t); text(c, f'{int(44100 * u):,}', 960, 470, F(300), S['a'], .5, -6, o); label(c, 'numbers a second, for each ear', 960, 560, S['ink'], None, .5, 36, o); y = piece(sound('mix'), s.start + t, .0025, 100); z = 130 / max(np.abs(y).max(), .16); [(c.drawLine(168 + 16 * i, 740, 168 + 16 * i, 740 - z * float(v), line(S['c'], 3, .55 * o)), disc(c, 168 + 16 * i, 740 - z * float(v), 5.5, S['ink'], o)) for i, v in enumerate(y)]; label(c, 'a hundred of them, from this moment', 960, 890, S['ink'], None, .5, 24, .7 * o)
    if a[1] - .1 < t < a[4]:      # a picture made of sound
        o = ss(a[1], a[1] + .4, t) * (1 - ss(a[4] - .4, a[4], t)); d = ss(s.c(1, 1), s.c(1, 1) + .6, t); eu = t > a[3] - .2; W_, H_ = 700, 525; X, Y = 520, 530; tv(c, X, Y, W_, H_, '8b7f76', '101218'); R = np.random.default_rng(int(t * 4)); m = s.c(2); z = ss(m - .4, m + .5, t) * (1 - ss(m + 60, m + 61, t)); n = int(lerp(44, 9, z)); per = 3
        for j in range(n):      # lines of three numbers, each number a row of black and white
            y = Y - H_ / 2 + 14 + (H_ - 28) * j / n; h = (H_ - 28) / n
            for k in range(per):
                b = R.integers(0, 2, 14); x0 = X - W_ / 2 + 26 + (W_ - 52) * k / per
                for i, v in enumerate(b): v and rect(c, x0 + i * (W_ - 52) / per / 15.5, y + h * .12, (W_ - 52) / per / 15.5 + .6, h * .72, 'e9ebf2' if not (z > .5 and j == 4) else S['a'], a=d * o)
        cas = o * (1 - ss(m - .4, m - .1, t))
        if cas: rect(c, 1190, 330, 560, 340, '3a3f4b', 18, cas); rect(c, 1230, 370, 480, 190, '14151b', 10, cas); [reel(c, 1350 + 240 * k, 465, 78, 'c9ccd6', '5a3a26', t * 2.4, .62 + .3 * (k == 0)) for k in (0, 1)] if cas > .5 else None; label(c, 'a video recorder’s cassette', 1470, 632, S['ink'], None, .5, 28, cas); d < 1 and [rect(c, X - W_ / 2 + 20, Y - H_ / 2 + 20 + ((t * 170 + 175 * k) % (H_ - 60)), W_ - 40, 26, 'e9ebf2', a=.10 * o * (1 - d)) for k in range(3)]
        if o < 1: rect(c, 40, 100, 1100, 790, S['bg'], a=1 - o)
        P = [('3', 'numbers on a line', s.w(2, 'Three')), ('294' if eu else '245', 'lines', s.w(2, '245')), ('50' if eu else '60', 'times a second', s.w(2, 'Sixty'))]; Q = (s.w(3, 'three') - .1, s.w(3, '294') - .1, s.w(3, 'fifty') - .1); r = (Q[2] + .7) if eu else s.c(2, 1) + .35
        for i, (v, tx, w) in enumerate(P): w = Q[i] if eu else w - .1; e = ss(w, w + .2, t) * o; yy = 270 + 130 * i; text(c, v, 1460, yy, F(100), S['ink'], 1, -2, e); label(c, tx, 1490, yy - 4, S['ink'], None, 0, 32, e * .8); i and text(c, '×', 1160, yy, F(70), S['c'], .5, 0, e)
        e = ss(r, r + .15, t) * o; c.drawLine(1130, 585, 1790, 585, line(S['c'], 6, e)); text(c, '44,100', 1460, 730, F(130 * back((t - r) / .4)), S['a'] if not eu else S['b'], .5, -3, e); label(c, 'in Europe' if eu else 'in America and Japan', 1460, 800, S['ink'], None, .5, 30, e)
    if a[4] - .1 < t < a[5]: o = ss(a[4], a[4] + .4, t) * (1 - ss(a[5] - .4, a[5], t)); tv(c, 900, 500, 620, 465, '8b7f76', '101218'); wiggle(c, piece(sound('mix'), s.start + t, .05, 600), 600, 1200, 500, 420, S['a'], 8, o); o < 1 and rect(c, 0, 110, 1920, 800, S['bg'], a=1 - o); dog(c, 1500, 480, .8, (.8, .8), 5 * math.sin(t * 5), (-1, .1), t=t) if o > .5 else None
    if a[5] - .1 < t < a[6]:      # the spiral
        o = ss(a[5], a[5] + .4, t) * (1 - ss(a[6] - .4, a[6], t)); q = s.c(5, 1); u = ss(q - .3, q + .4, t); place(c, photo('pits', 1000, 720, S['bg'], S['a'], crop=(0, 0, 1, .92), cell=2.4, soft=.85), 560, 500, a=o * (1 - u)); label(c, 'pits on a pressed disc, under an electron microscope', 64, 888, S['a'], None, 0, 23, o * (1 - u)); v = o * (1 - u) * ss(a[5] + .8, a[5] + 1.2, t); c.save(); c.clipRect(skia.Rect.MakeLTRB(1000, 118, W, 900)); c.drawPath(smooth([(1190, 60), (1330, 360), (1500, 560), (1600, 1000)]), line('6b4a33', 210, v)); c.restore(); text(c, 'a hair', 1660, 420, F(44), S['ink'], 0, 0, v); wiggle(c, np.zeros(2), 1290, 1360, 640, 1, S['a'], 1.6, v)
        if u: cd(c, 800, 500, 370, t * 90, o * u); w = clamp((t - s.w(5, 'laser') + .1) / max(a[6] - s.w(5, 'laser') - .5, .5)); L_ = s.w(5, 'laser') - .1; r = lerp(130, 355, w); e = o * ss(L_, L_ + .3, t); c.drawPath(poly([(800 - 24, 915), (800 + 24, 915), (800 + 4, 500 + r), (800 - 4, 500 + r)], True), fill('ff3b30', .8 * e)); disc(c, 800, 500 + r, 11, 'ff3b30', e); text(c, '5.4 km', 1330, 500, F(120), S['a'], 0, -2, o * u); label(c, 'of spiral, from the inside out', 1336, 560, S['ink'], None, 0, 30, o * u)
    if a[6] - .1 < t < a[7]:
        o = ss(a[6], a[6] + .4, t) * (1 - ss(a[7] - .4, a[7], t)); q = s.c(6, 2); cd(c, 480, 500, 330, t * 30, o); u = ss(q - .1, q + .2, t) * o; text(c, '74 minutes', 940, 340, F(100), S['ink'], 0, -2, o * (1 - .6 * u)); e = ss(s.c(6, 1), s.c(6, 1) + .4, t) * o; c.drawLine(930, 306, 930 + 800 * out((t - s.c(6, 1) - .3) / .5) if t > s.c(6, 1) + .3 else 930, 306, line(S['b'], 10, e)); bubble(c, 1340, 600, 860, 190, S['ink'], (-300, 60), u); text(c, 'It was a good story, wasn’t it?', 1340, 616, SANS(50, 700), S['bg'], .5, 0, u); label(c, 'Toshitada Doi of Sony, as told by Kees Immink of Philips', 940, 780, S['a'], None, 0, 25, u)
    if a[7] - .1 < t < a[8]:      # a scratch
        o = ss(a[7], a[7] + .4, t) * (1 - ss(a[8] - .4, a[8], t)); k = s.w(7, 'Scratch'); q = s.c(7, 1); R = np.random.default_rng(3); f = MONO(33, 600); nx, ny = 12, 10; u = out((t - k) / .35) if t > k else 0
        for j in range(ny):
            for i in range(nx):
                x, y = 190 + 140 * i, 220 + 68 * j; hit = abs(x - lerp(420, 1500, j / 9)) < 95; v = f'{R.integers(-32768, 32767):+06d}'; gone = hit and u > j / 9; e = clamp((t - q - .5 - .05 * i - .07 * j) / .25) if t > q else 0
                text(c, v, x, y, f, S['a'] if gone else S['ink'], .5, 0, o * (.75 if not gone else e))
        c.drawLine(400, 150, 400 + 1130 * u, 150 + 740 * u, line('ffffff', 7, o * u * (1 - .7 * ss(q + .6, q + 1.6, t))))
    if t > a[8] - .1:      # nothing for the dog
        o = ss(a[8], a[8] + .4, t); q = s.c(8, 1); P = spectrogram('mporig', 0, 4.4, 24000, 1100, 480, -82); im = heated('disc', P, (S['bg'], '20304a', S['c'], S['b'], 'ffffff')); X0, X1, Y0 = 200, 1240, 820; h1 = 640 * 24000 / 45000; c.drawImageRect(im, skia.Rect.MakeLTRB(X0, Y0 - h1, X1, Y0), skia.SamplingOptions(skia.FilterMode.kLinear), skia.Paint(Alphaf=o)); [text(c, tx, X0 - 14, Y0 - 640 * v / 45000 + 9, SANS(26, 600), S['ink'], 1, 0, o * .85) for v, tx in ((0, '0'), (10000, '10,000'), (22050, '22,050'), (45000, '45,000'))]; yy = Y0 - 640 * 22050 / 45000; rect(c, X0, Y0 - 640, 1040, yy - Y0 + 640, S['ink'], a=.06 * o); c.drawLine(X0, yy, X1, yy, line(S['a'], 6, o)); text(c, 'for dogs', (X0 + X1) / 2, 330, F(70), S['ink'], .5, 0, o * .5); e = ss(q, q + .5, t); dog(c, 1530, 460, .95, (.9 - .9 * e, .9 - .8 * e), -10 * e, (-1 + e * 1.2, -.6 + .8 * e), brow=1 - e, t=t)

# ---------------------------------------------------------------- 3 no mouth
def sheep_tune(): return ((0, 1), (0, 1), (7, 1), (7, 1), (9, .5), (11, .5), (12, .5), (9, .5), (7, 2))
def sing(c, s, t, S):
    a = [s.c(i) for i in range(len(s.lines))]; T = s.start + t; F = lambda z: font('Righteous', z)
    if t < 3.2: o = 1 - ss(2.4, 3., t); [rect(c, 0, 150 + 62 * i, 1920, 26, (S['a'], S['b'], S['c'])[i % 3], a=o * .9 * ss(.05 * i, .2 + .05 * i, t) * (1 if not (440 < 150 + 62 * i < 830) else .16)) for i in range(12)]
    titled(c, S, t)
    if 2.7 < t < a[1]: o = ss(2.7, 3.2, t) * (1 - ss(a[1] - .4, a[1], t)); R = np.random.default_rng(int(t * 6)); [text(c, f'{v:+06d}', 130 + 190 * (i % 4), 270 + 70 * (i // 4), MONO(40, 600), S['c'], 0, 0, o * (.5 + .5 * math.sin(i * 1.7 + t * 6))) for i, v in enumerate(R.integers(-32768, 32767, 32))]; q = s.w(0, 'begin') - .3; u = ss(q, q + .5, t) * o; arrow(c, 930, 500, 1080, 500, S['b'], 12, 40, u); wiggle(c, piece(sound('voice'), T, .04, 600), 1120, 1800, 500, 500, S['a'], 8, u)
    if a[1] - .1 < t < a[4]:      # Manchester, 1951
        o = ss(a[1], a[1] + .4, t) * (1 - ss(a[4] - .4, a[4], t)); k0, k1 = s.k('mark1'); j = s.w(3, 'broke') - .2; st = t > j; [(rect(c, 110 + 190 * i, 200, 170, 560, mix(S['bg'], '000000', .35), 6, o), [disc(c, 140 + 190 * i + 28 * (n % 5), 240 + 34 * (n // 5), 8, S['b'] if (hash((i, n, int(t * 7) if not st else 0)) % 5) < 2 else mix(S['bg'], S['ink'], .15), o) for n in range(75)]) for i in range(4)]; label(c, 'the Ferranti Mark 1, Manchester', 110, 806, S['b'], None, 0, 26, o); y0 = 640; b = .25; x = 960; oo = o; o = o * (1 - ss(s.c(3, 1) - .3, s.c(3, 1), t))
        for i, (n, l) in enumerate(sheep_tune()): w = 185 * l * .5 * 1.0; on = k0 + b <= t < k0 + b + l * .44; played = t > k0 + b; rect(c, x, y0 - 22 * n, w - 8, 30, S['a'] if on else (S['ink'] if played else mix(S['bg'], S['ink'], .3)), 6, o); on and lamb(c, x + w / 2, y0 - 22 * n - 62, .55, dict(S, c='ff7d5c'), o, t); x += w; b += l * .44
        o = oo; label(c, 'Baa, Baa, Black Sheep: the tune is real, the machine is ours', 960, 706, S['ink'], None, 0, 25, o * (1 - ss(a[3] - .3, a[3], t))); u = ss(s.c(3, 1), s.c(3, 1) + .3, t) * o; bubble(c, 1350, 300, 760, 150, S['ink'], (-300, 60), u); text(c, '“The machine’s obviously', 1350, 290, F(44), S['bg'], .5, 0, u); text(c, 'not in the mood.”', 1350, 344, F(44), S['bg'], .5, 0, u)
        if st: [c.drawPath(smooth([(300 + 190 * i + 16 * math.sin(k + t * 3 + i), 190 - 26 * k) for k in range(4)]), line(S['ink'], 9, .4 * o)) for i in range(2)]
    if a[4] - .1 < t < a[7]:      # a throat made of arithmetic
        o = ss(a[4], a[4] + .4, t) * (1 - ss(a[7] - .4, a[7], t)); k0, k1 = s.k('daisy'); A = np.load(HERE / 'build/clips/daisy-tubes.npy'); i = int(clamp((t - k0) / (k1 - k0)) * (len(A) - 1)) if t > k0 else 0; r = np.sqrt(A[i]) if t > k0 else 1 + .3 * np.sin(np.arange(14) * .7); r = r / r.max(); g = ss(k1, k1 + .4, t); cl = a[6]; im = ss(a[4] + .2, a[4] + .6, t) * (1 - ss(s.w(4, 'throat') - .6, s.w(4, 'throat') - .2, t)); im and (place(c, photo('ibm', 960, 740, S['bg'], S['ink'], cell=5), 960, 500, a=im), label(c, 'an IBM 704, 1957', 482, 896, S['b'], None, 0, 24, im)); v = o * (1 - im) * (1 - .0 * g)
        if t > s.w(4, 'throat') - .6:
            for k in range(14): h = 40 + 250 * r[13 - k]; x = 300 + 84 * k; rect(c, x, 500 - h / 2, 84, h, mix(S['a'], S['b'], k / 13), 4, v); rect(c, x + 6, 500 - h / 2 + 12, 72, max(h - 24, 4), mix(S['bg'], '000000', .3), 3, v)
            rect(c, 190, 440, 90, 120, S['ink'], 10, v); text(c, 'buzz', 235, 512, F(30), S['bg'], .5, 0, v); e = loud('daisy', t - k0) if t > k0 else 0; [arc(c, 1480, 500, 40 + 60 * q + (t * 170) % 60, -40, 40, S['b'], 9, e * v * (1 - q / 5)) for q in range(5)]; label(c, 'the tubes are measured from my own voice, a hundred times a second', 300, 800, S['ink'], None, 0, 25, v * .85)
            W_ = [('Dai', 3), ('sy', 3), ('Dai', 3), ('sy', 3), ('give', 1), ('me', 1), ('your', 1), ('an', 2), ('swer', 1), ('do', 5)]; b = 0
            for q, (w, l) in enumerate(W_): on = k0 + b * .40 <= t < k0 + (b + l) * .40; on and text(c, w, 1640, 330, F(110), S['ink'], .5, 0, v); b += l
        if t > cl - .1: u = ss(cl, cl + .5, t); [rect(c, 0, 110, 1920, 800, S['bg'], a=u * o)]; p = fill('ff2a1a', u * o); p.setShader(skia.GradientShader.MakeRadial(skia.Point(960, 480), 230, [skia.Color(255, 240, 200, int(255 * u * o)), skia.Color(255, 60, 30, int(255 * u * o)), skia.Color(90, 6, 6, int(255 * u * o))], [0, .16, 1])); ring(c, 960, 480, 262, 'c9d2d6', 26, u * o); c.drawCircle(960, 480, 236 + 3 * math.sin(t * 3), p); disc(c, 890, 400, 26, 'ffffff', .28 * u * o)
    if a[7] - .1 < t < a[9]:      # the narrator owns up
        o = ss(a[7], a[7] + .4, t) * (1 - ss(a[9] - .4, a[9], t)); q = s.c(7, 1); k = a[8]; v = o * (1 - ss(k - .3, k + .1, t)); tx = 'Somebody typed these words,'; n = int(clamp((t - q) / 1.6) * len(tx)); rect(c, 160, 220, 1000, 480, mix(S['bg'], '000000', .45), 16, v); text(c, '> ' + (tx[:n] if t > q else '') , 210, 320, MONO(46, 600), S['b'], 0, 0, v); (t * 2.4) % 1 < .55 and rect(c, 210 + width('> ' + (tx[:n] if t > q else ''), MONO(46, 600)) + 6, 284, 24, 46, S['b'], a=v); w = s.w(7, 'computer') - .2; wiggle(c, piece(sound('voice'), T, .04, 700), 210, 1110, 530, 420, S['a'], 6, v * ss(w, w + .4, t)); dog(c, 1500, 460, .95, (.4, .4), 0, (-.2 + .2 * math.sin(t * .8), 0), blink=.55 if t > s.w(7, 'person', 0) else 0, t=t) if v > .3 else None
        if t > k - .3: u = o * ss(k - .1, k + .3, t); P = spectrogram('voice', round(s.start + a[7], 2), round(s.start + a[9] - .3, 2), 24000, 1100, 600, -84); h = 640; X0, X1, Y0 = 250, 1300, 850; w_ = clamp((T - (s.start + a[7])) / (a[9] - .3 - a[7])); c.save(); c.clipRect(skia.Rect.MakeLTRB(X0, 150, lerp(X0, X1, w_), Y0)); c.drawImageRect(heated('own', P, (S['bg'], '15606a', S['c'], S['b'], 'ffffff')), skia.Rect.MakeLTRB(X0, Y0 - h, X1, Y0), skia.SamplingOptions(skia.FilterMode.kLinear), skia.Paint(Alphaf=u)); c.restore(); yy = Y0 - h / 2; c.drawLine(X0, yy, X1, yy, line(S['a'], 6, u * ss(s.c(8, 1), s.c(8, 1) + .4, t))); [text(c, tx, X0 - 14, Y0 - h * f / 24000 + 9, SANS(26, 600), S['ink'], 1, 0, u) for f, tx in ((0, '0'), (12000, '12,000'), (24000, '24,000'))]; label(c, 'my voice', X0 + 20, Y0 - 24, S['ink'], None, 0, 28, u); dog(c, 1580, 480, .85, (.25, .25), 0, (-1, -.2), brow=0, blink=.35, t=t)
    if a[9] - .1 < t < a[13]:      # vibrato
        o = ss(a[9], a[9] + .4, t) * (1 - ss(a[13] - .4, a[13], t)); k0, k1 = s.k('fm'); d0, d1 = s.k('dx'); u = ss(d0 - .6, d0 - .1, t); v = o * (1 - u); p = clamp(t - k0, 0, 7) if t < k1 else 5.3 + (t * .3) % .05; rate = float(np.exp(np.interp(p, [0, 1.2, 5.0, 7.], np.log([4.5, 4.5, 220, 220]))));
        if v > 0: y = piece(sound('fm'), p, .5 / rate if rate > 40 else .045, 900) if t > k0 else np.sin(np.linspace(0, 10 * TAU, 900)) * .12; wiggle(c, y, 160, 1760, 430, 900, S['a'], 6, v); x = np.linspace(0, 1, 1200); wiggle(c, np.sin(x * TAU * min(rate, 90) * .9 - t * 5), 160, 1760, 720, 60, S['b'], 5, v); text(c, f'{rate:.0f} wobbles a second', 160, 860, F(50), S['ink'], 0, 0, v * ss(k0, k0 + .3, t)); label(c, 'the note', 160, 250, S['a'], None, 0, 28, v); label(c, 'what wobbles it', 160, 640, S['b'], None, 0, 28, v)
        if u: eighties(c, S, t, o * u)
    if t > a[13] - .1:      # from oil to pop
        o = ss(a[13], a[13] + .4, t); q = s.c(13, 1); k0, k1 = s.k('tune'); u = ss(q - .3, q + .3, t); v = o * (1 - u)
        if v > 0:
            [c.drawPath(smooth([(100 + 172 * i, 470 + 92 * j + 20 * math.sin(i * .9 + j)) for i in range(11)]), line((S['c'], S['b'], S['a'], S['ink'])[j], 34, v * .55)) for j in range(4)]; c.drawLine(100, 420, 1820, 420, line(S['ink'], 8, v)); rect(c, 420, 350, 120, 66, S['a'], 8, v); disc(c, 448, 418, 18, S['ink'], v); disc(c, 512, 418, 18, S['ink'], v); r = (t * 420) % 900; [arc(c, 480, 424, r - 60 * j, 30, 150, S['ink'], 7, v * clamp(1 - r / 900)) for j in range(3) if r - 60 * j > 20]; [person(c, 1000 + 180 * i, 418, .24, S['ink']) for i in range(3)] if v > .5 else None; label(c, 'listening for oil', 420, 320, S['b'], None, 0, 28, v)
        if u:
            J = json.loads((HERE / 'build/clips/tune.json').read_text('utf8')); X = lambda b: 170 + 1580 * b / 16.; Y = lambda n: 730 - 58 * n; f0 = pitchline(); [rect(c, 150, Y(n) - 27, 1620, 54, S['ink'], 4, o * u * (.13 if n in (0, 2, 4) else .05)) for n in range(-3, 9)]; T0 = clamp((t - k0) / J['beat'], 0, 16) if t > k0 else 0
            P = [(X(b), Y(n)) for b, n in f0]; seg = []; dots = [skia.Point(float(x), float(y)) for x, y in P if 232 < y < 900]; c.drawPoints(skia.Canvas.kPoints_PointMode, dots, line(S['c'], 11, o * u * .95)); m = s.w(13, 'put') - .1
            for n, b0, l in zip(J['notes'], J['start'], J['beats']): b = b0 / J['beat']; e = ss(m + b * .03, m + .2 + b * .03, t); on = b <= T0 < b + l and t > k0; rect(c, X(b) + 3, Y(n) - 24, X(b + l) - X(b) - 6, 48, S['a'] if on else S['b'], 8, o * u * e * (1 if on else .75))
            for w, b in zip(('Ma', 'ry', 'had', 'a', 'lit', 'tle', 'lamb,', 'its', 'fleece', 'was', 'white', 'as', 'snow'), [q / J['beat'] for q in J['start']]): text(c, w, X(b) + 10, 850, SANS(30, 700), S['ink'], 0, 0, o * u)
            t > k0 and c.drawLine(X(T0), 240, X(T0), 870, line(S['ink'], 5, o)); w = ss(a[15], a[15] + .3, t); w and dog(c, 960, 380, .85 * w, (1, 1), 7 * math.sin(t * 6), mouth=.8, body=False)
@lru_cache(1)
def pitchline():
    """The melody of the sentence as it was spoken, on the beats of the nursery rhyme: (beat, half tones above C)."""
    import parselmouth
    J = json.loads((HERE / 'build/clips/tune.json').read_text('utf8')); x = sound('mary-foil'); p = parselmouth.Sound(x.astype('f8'), SR).to_pitch(.01, 70, 220); f = p.selected_array['frequency']; tt_ = p.xs(); d = len(x) / SR; return [(16 * v / d, 12 * math.log2(q / 130.81) + 5) for v, q in zip(tt_, f) if q > 0]
def eighties(c, S, t, a):
    """A sun going down over a grid, as it always did in 1985."""
    c.save(); c.clipRect(skia.Rect.MakeLTRB(0, 118, 1920, 905)); rect(c, 0, 0, 1920, 1080, '2a0f3f', a=a); p = fill('ffffff'); p.setShader(skia.GradientShader.MakeLinear([skia.Point(0, 180), skia.Point(0, 640)], [skia.Color(255, 212, 80, int(255 * a)), skia.Color(255, 60, 130, int(255 * a))])); c.drawCircle(960, 420, 250, p); [rect(c, 680, 470 + 34 * i, 560, 5 + 3 * i, '2a0f3f', a=a) for i in range(6)]; rect(c, 0, 620, 1920, 300, '2a0f3f', a=a)
    for i in range(-14, 15): c.drawLine(960 + 60 * i, 620, 960 + 420 * i, 1080, line('39e6d0', 3, a * .8))
    for i in range(9): u = ((i + (t * 1.6) % 1) / 9) ** 2.2; c.drawLine(0, 620 + 460 * u, 1920, 620 + 460 * u, line('39e6d0', 3, a * .8))
    c.restore(); text(c, 'DX7', 960, 470, font('Monoton', 170), 'ffffff', .5, 6, a)

# ---------------------------------------------------------------- 4 less
MOODS = ('b9dc3a', 'ff5fa2', '35c0ea', 'ffb21c')
def mood(s, t):
    """The sleeve changes its colour as the subject changes, like a certain row of posters."""
    a = [s.c(i) for i in (1, 7, 13, 16)]; k = sum(t > q for q in a); return dict(SL['less'], bg=MOODS[k % 4])
def shade(): return dict(coat=dict(coat='101010', dark='101010', pale='101010', nose='101010', eye='101010', tongue='101010', flat=1))
def posterdog(c, x, y, z, t, S, dance=1.):
    """The dog in silhouette, with white earphones."""
    b = math.sin(t * 13) * dance; dog(c, x, y + 8 * b, z, (.95 + .08 * b, .95 - .08 * b), 9 * b, **shade(), wag=t * 13); c.save(); c.translate(x, y + 8 * b); c.rotate(9 * b); c.scale(z, z); [disc(c, d * 96, -66, 15, 'ffffff') for d in (-1, 1)]; [c.drawPath(smooth([(d * 96, -56), (d * 84, 60), (d * 22, 190), (0, 260 + 10 * b)]), line('ffffff', 7)) for d in (-1, 1)]; c.restore(); c.save(); c.translate(x, y + 8 * b); c.scale(z, z); c.drawLine(0, 258, 14, 330, line('ffffff', 7)); rect(c, -20, 322, 72, 104, 'ffffff', 12); rect(c, -8, 334, 48, 34, S['bg'], 4); disc(c, 16, 396, 17, S['bg']); c.restore()
def less(c, s, t, S):
    a = [s.c(i) for i in range(len(s.lines))]; F = lambda z: SANS(z, 800, 112); T = s.start + t
    if t < 3.2: posterdog(c, 1430, 400, 1.12, t, S) if t < 2.7 else None
    titled(c, S, t)
    if 2.7 < t < a[1]: o = ss(2.7, 3.2, t) * (1 - ss(a[1] - .4, a[1], t)); m = s.w(0, 'modem') - .3; u = clamp((t - m) / max(a[1] - m, .1)); rect(c, 160, 430, 1600, 120, S['ink'], 60, o); rect(c, 176, 446, max(1568 * u * .62, 88), 88, S['bg'], 44, o); text(c, 'one minute of music', 160, 380, F(64), S['ink'], 0, 0, o); text(c, f'{int(49 * u * .62)} of 49 minutes', 1760, 640, F(48), S['ink'], 1, 0, o * ss(m, m + .3, t)); label(c, '28,800 bits a second', 160, 636, S['ink'], None, 0, 28, o)
    if a[1] - .1 < t < a[7]:      # a loud neighbour
        o = ss(a[1], a[1] + .4, t) * (1 - ss(a[7] - .4, a[7], t)); q = ss(a[2] - .1, a[2] + .3, t); v = o * (1 - q); q < 1 and (dog(c, 960, 420 + 1000 * ss(a[2] - .5, a[2] + .3, t) ** 1.5, 1.1, (.3, 1), 9, (.6, -.6), **shade()), text(c, '?', 1350, 420, F(260), S['ink'], .5, 0, v)); v = o * q
        if q:
            Y0 = 800; X = lambda f: 200 + 1500 * math.log(f / 300) / math.log(6000 / 300); c.drawLine(180, Y0, 1740, Y0, line(S['ink'], 7, v)); label(c, 'low', 190, Y0 + 42, S['ink'], None, 0, 28, v); label(c, 'high', 1730, Y0 + 42, S['ink'], None, 1, 28, v); (k0, k1), (m0, m1) = s.k('mask1'), s.k('mask2'); w = ss(m0 - .1, m0 + .2, t); st = (0, 4, 7, 4, 9, 7, 4, 2, 0); tq = t - k0 if t < m0 - .3 else t - m0; i = int((tq - .1) / .40)
            if w: xs = np.geomspace(320, 5600, 140); sh = [(X(f), Y0 - 520 * math.exp(-(math.log2(f / 1170) / (.42 if f < 1170 else .85)) ** 2) * (1 + .03 * math.sin(t * 30 + f))) for f in xs]; c.drawPath(poly([(X(320), Y0)] + sh + [(X(5600), Y0)], True), fill(S['ink'], v * w)); text(c, 'noise', X(1290), Y0 - 260, F(76), S['bg'], .5, 0, v * w)
            for j, n in enumerate(st): f = 880 * 2 ** (n / 12); on = j == i and (k0 < t < k1 or m0 < t < m1); e = 1. if on else .35; (j <= i or t > k1) and rect(c, X(f) - 9, Y0 - (170 if on else 120), 18, (170 if on else 120), 'ffffff', 6, v * (e if not w else e * .9))
    if a[7] - .1 < t < a[13]:      # what was thrown away
        o = ss(a[7], a[7] + .4, t) * (1 - ss(a[13] - .4, a[13], t)); L_ = ((a[7], 'mporig', '1,411 kbit/s'), (a[9], 'mpsmall', '64 kbit/s'), (a[11], 'mpdiff', 'thrown away'))
        for i, (w, nm, tx) in enumerate(L_):
            u = ss(w - .1, w + .3, t); k0, k1 = s.k(nm); x = 130 + 570 * i; P = spectrogram(nm, 0, 4.5, 20000, 520, 520, -72); cols = ('101010', '2a2440', '7a3fd0', 'ff5fa2', 'ffe36b', 'ffffff'); on = k0 < t < k1; u and (rect(c, x - 8, 212, 536, 536, S['ink'], 6, o * u), c.drawImageRect(heated(nm, P, cols), skia.Rect.MakeXYWH(x, 220, 520, 520), skia.SamplingOptions(skia.FilterMode.kLinear), skia.Paint(Alphaf=o * u * (1 if on or t > k1 else .8))), text(c, tx, x, 812, F(46), S['ink'], 0, 0, o * u)); on and c.drawLine(x + 520 * (t - k0) / 4.6, 214, x + 520 * (t - k0) / 4.6, 746, line('ffffff', 5))
        label(c, 'time to the right, pitch upwards; a real MP3, 22 times smaller', 130, 870, S['ink'], None, 0, 25, o * .8)
    if a[13] - .1 < t < a[14]: o = ss(a[13], a[13] + .4, t) * (1 - ss(a[14] - .4, a[14], t)); q = s.c(13, 1); u = clamp((t - q) / .5); bin_(c, 620, 560, S, o); R = np.random.default_rng(5); [text(c, '♪', 620 + R.uniform(-420, 420) * (1 - ss(0, 1, (t - a[13]) * .35 + R.random() * .3)) , lerp(R.uniform(150, 420), 520, ss(0, 1, (t - a[13]) * .35 + R.random() * .3)), font('NotoSansSC', 80, wght=800), S['ink'], .5, 0, o * (1 - u)) for _ in range(10)]; dog(c, 1330, 430, 1.05, (1, 1) if t > q else (.3, .3), 8 * (t > q), (-1, .3), brow=1, **shade()); [disc(c, 1330 + d * 60, 405, 11, 'ffffff', o) for d in (-1, 1)]; [arc(c, 620, 500, 160 + 60 * i + (t * 70) % 60, -130, -50, S['ink'], 9, o * u * (1 - i / 4)) for i in range(4)]
    if a[14] - .1 < t < a[15]:      # Tom's Diner
        o = ss(a[14], a[14] + .4, t) * (1 - ss(a[15] - .4, a[15], t)); q = s.c(14, 1); z = s.c(14, 2); cup(c, 520, 560, 1.5, S, o, t); R = np.random.default_rng(int(t * 9)); y = np.sin(np.linspace(0, 30, 900) - t * 7) * np.sin(np.linspace(.2, 7, 900)) ** 2; e = bump(t, q, z); wiggle(c, y + (R.normal(0, .16, 900) if e else 0), 880, 1780, 330, 130, S['ink'], 7, o); label(c, 'one voice, nothing to hide behind', 884, 590, S['ink'], None, 0, 32, o); u = ss(z, z + .3, t) * o; text(c, 'the mother of the MP3', 884, 730, F(66), S['ink'], 0, 0, u)
    if a[15] - .1 < t < a[16]:      # folded neatly
        o = ss(a[15], a[15] + .4, t) * (1 - ss(a[16] - .4, a[16], t)); q = s.w(15, 'folds') - .5; u = ss(q, q + 1.1, t); x = np.linspace(0, 1, 900); y = CURVE(x * 1.6); w = lerp(1600, 640, u); n = 8; fold = 2 * np.abs(((x * n) % 2) - 1) - 1; X = 960 + (x - .5) * w * (1 - u) + u * fold * 300; Y = 470 - y * 190 * (1 - u) - u * (x - .5) * 330; c.drawPath(poly(np.stack([X, Y], 1)), line(S['ink'], lerp(8, 13, u), o)); text(c, 'FLAC', 960, 840, F(130), S['ink'], .5, 0, o * ss(s.w(15, 'FLAC') - .1, s.w(15, 'FLAC') + .2, t))
    if a[16] - .1 < t < a[17]:      # the pocket
        o = ss(a[16], a[16] + .4, t) * (1 - ss(a[17] - .4, a[17], t)); q = s.w(16, 'thousand') - .3; z = s.c(16, 1); u = ss(z, z + .6, t); [pocket(c, 960, 560, 1.5, S, o, u)]; R = np.random.default_rng(3); g = ss(q, q + 1.5, t)
        for i in range(60): x0, y0 = R.uniform(150, 1770), R.uniform(190, 340); v = ss(0, 1, clamp(g * 1.6 - R.random() * .6)); h = ss(0, 1, clamp((t - z) * .9 - R.random() * .6)); x = lerp(lerp(x0, 960 + R.uniform(-130, 130), v), R.uniform(80, 1840), h); y = lerp(lerp(y0, 440, v), R.uniform(190, 560), h); text(c, '♪♫'[i % 2], x, y + 12 * math.sin(t * 3 + i), font('NotoSansSC', 54, wght=800), S['ink'], .5, 0, o * (1 - .95 * v * (1 - h)))
    if t > a[17] - .1:
        o = ss(a[17], a[17] + .4, t)
        for i, col in enumerate(MOODS): u = ss(a[17] + .15 * i - .1, a[17] + .2 + .15 * i, t); rect(c, 480 * i, 112, 481, 794 * u, col); u > .9 and posterdog(c, 240 + 480 * i, 380, .82, t + i * .24, dict(S, bg=col))
def bin_(c, x, y, S, a): c.drawPath(poly([(x - 170, y - 60), (x + 170, y - 60), (x + 130, y + 290), (x - 130, y + 290)], True), fill(S['ink'], a)); rect(c, x - 200, y - 104, 400, 44, S['ink'], 10, a); [c.drawLine(x + d, y - 20, x + d * .8, y + 250, line(S['bg'], 10, a)) for d in (-90, -30, 30, 90)]
def cup(c, x, y, z, S, a, t): c.save(); c.translate(x, y); c.scale(z, z); c.drawPath(smooth([(-110, -60), (-100, 60), (-50, 110), (50, 110), (100, 60), (110, -60)]), fill(S['ink'], a)); c.drawPath(smooth([(108, -30), (170, -30), (160, 40), (90, 54)]), line(S['ink'], 20, a)); rect(c, -160, 122, 320, 20, S['ink'], 10, a); [c.drawPath(smooth([(-50 + 50 * i + 12 * math.sin(k + t * 2.4 + i), -90 - 34 * k) for k in range(4)]), line(S['ink'], 8, a * .5)) for i in range(3)]; c.restore()
def pocket(c, x, y, z, S, a, out_):
    c.save(); c.translate(x, y); c.scale(z, z)
    if out_: c.drawPath(smooth([(-110, -70), (-130, -70 - 150 * out_), (0, -70 - 190 * out_), (130, -70 - 150 * out_), (110, -70)], True), fill('ffffff', a * out_))
    c.drawPath(poly([(-150, -80), (150, -80), (150, 130), (0, 200), (-150, 130)], True), fill(S['ink'], a)); c.drawPath(poly([(-130, -46), (130, -46)]), line(S['bg'], 5, a, pe_())); c.drawPath(poly([(-132, -60), (-132, 120), (0, 180), (132, 120), (132, -60)]), line(S['bg'], 5, a, PathEffect=skia.DashPathEffect.Make([14, 10], 0))); c.restore()
def pe_(): return skia.Paint.kRound_Cap

# ---------------------------------------------------------------- 5 the dark room
def seats(c, S, t, n=13, y=930, shake=0.):
    for r in range(2):
        for i in range(n): x = 80 + 150 * i + 75 * (r % 2); rect(c, x - 52 + shake * math.sin(t * 60 + i), y - 40 + 60 * r + shake * math.cos(t * 53 + i * 2), 104, 160, mix('7a1420', '000000', .35 - .25 * r), 26)
def beam(c, x, y, x0, y0, x1, y1, a): p = fill('fff1c9'); p.setShader(skia.GradientShader.MakeLinear([skia.Point(x, y), skia.Point((x0 + x1) / 2, (y0 + y1) / 2)], [skia.Color(255, 241, 201, int(120 * a)), skia.Color(255, 241, 201, int(16 * a))])); c.drawPath(poly([(x, y), (x0, y0), (x1, y1)], True), p)
def talker(c, x, y, z, S, a, open_, tall=False): c.save(); c.translate(x, y); c.scale(z, z); c.drawOval(skia.Rect.MakeXYWH(-100, -130, 200, 250), fill(S['ink'], a)); [disc(c, d * 38, -30, 12, S['bg'], a) for d in (-1, 1)]; c.drawOval(skia.Rect.MakeXYWH(-32, 46 - 24 * open_, 64, 8 + 48 * open_), fill(S['bg'], a)); tall and (rect(c, -76, -230, 152, 120, S['ink'], 8, a), rect(c, -120, -126, 240, 20, S['ink'], 8, a)); c.restore()
def shoes(c, x, y, z, S, a, u):
    for d in (0, 1): c.save(); c.translate(x + (d * 2 - 1) * 74 * z, y - (18 * z * max(0, math.sin(u * TAU + d * math.pi)))); c.scale(z, z); c.drawPath(smooth([(-54, -150), (-20, -150), (-14, -40), (50, -8), (62, 14), (-52, 14), (-60, -40)], True), fill(S['ink'], a)); rect(c, -52, 14, 30, 12, S['b'], 2, a); rect(c, 18, 14, 46, 9, S['b'], 2, a); c.restore()
def dark(c, s, t, S):
    a = [s.c(i) for i in range(len(s.lines))]; F = lambda z: font('Limelight', z)
    if t < 3.4: o = 1 - ss(2.6, 3.2, t); beam(c, 1900, 60, 90, 300, 90, 900, o * (.8 + .2 * math.sin(t * 31)))
    titled(c, S, t)
    if 2.7 < t < a[1]:      # the picture and the record
        o = ss(2.7, 3.2, t) * (1 - ss(a[1] - .4, a[1], t)); q = s.c(0, 1); late = ss(q + 1.0, q + 1.4, t); rect(c, 180, 170, 860, 560, '2b2732', 6, o); m = abs(math.sin(t * 5.5)) ** 1.5 * (.5 + .5 * math.sin(t * 1.7) ** 2); talker(c, 440, 480, 1.1, S, o, m); talker(c, 790, 480, 1.1, dict(S, ink=S['b']), o, abs(math.sin(t * 5.5 + 2)) ** 1.5 * .4, True); record(c, 1440, 470, 300, t * 3.5, S['a'], '1b1a22', S['ink'], 1, ('VITAPHONE', '1927'), 20) if o > .4 else None; label(c, '16 inches, 33 1/3 turns a minute: one reel of film', 1140, 836, S['b'], None, 0, 25, o)
        n = 760; X = np.linspace(180, 1040, n); [rect(c, 180 + 43 * i - (t * 60) % 43, 780, 30, 40, '3a3644', 3, o) for i in range(1, 21)]; y = np.maximum(0, np.sin(np.linspace(0, 26, n) + t * 5.5)) ** 1.5; wiggle(c, np.roll(y, int(90 * late)), 180, 1040, 880, 34, S['a'] if late else S['b'], 6, o); u = ss(q, q + .3, t) * o; c.drawPath(poly([(610, 772), (596, 790), (624, 806), (604, 828)]), line(S['a'], 7, u)); late and text(c, 'late', 1080, 890, F(40), S['a'], 0, 0, o)
    if a[1] - .1 < t < a[5]:      # every step twice
        from clips import STEPS_, TAPLATE
        o = ss(a[1], a[1] + .4, t) * (1 - ss(a[5] - .4, a[5], t)); (k0, k1), (m0, m1) = s.k('taps2'), s.k('taps1'); mv = ss(s.c(3, 1), s.c(3, 1) + 1.4, t); q = ss(a[3] - .2, a[3] + .3, t); K = k0 if t < k1 + .3 else m0; on = k0 < t < k1 or m0 < t < m1; near = min((abs(t - K - .1 - x) for x in STEPS_), default=9) if on else 9; u = (t - K) * 2 if on else 0; rect(c, 120, 800, 760, 14, S['b'], a=o); shoes(c, 500, 776, 1.5, S, o, u);
        if t < m0 - .1: shoes(c, 640, 776, 1.5, dict(S, ink=S['c'], b=S['c']), o * .6 * (1 - mv), u - .12)
        x0 = 1000; W_ = 780; c.drawLine(x0, 700, x0 + W_, 700, line(S['ink'], 3, o * .4)) if q < 1 or t > m0 - .2 else None
        if t > k0 and (q < 1 or t > m0 - .2):
            for x in STEPS_: hh = t > K + .1 + x; hh and (rect(c, x0 + W_ * x / 3.3, 430, 7, 250, S['b'], 3, o * (1 - q if t < m0 - .3 else 1)), rect(c, x0 + W_ * (x + (TAPLATE * 1.3 if K == k0 else 0)) / 3.3 + 8, 520, 11, 160, S['a'], 3, o * (1 - q if t < m0 - .3 else 1)))
        if q and t < m0 - .1: v = o * q; X = lerp(1000, 1170, mv); rect(c, X, 240, 210, 120, S['b'], 8, v); c.drawPath(poly([(X + 210, 260), (X + 330, 220), (X + 330, 380), (X + 210, 340)], True), fill(S['b'], v)); rect(c, 900, 440, 300, 300, S['a'], 8, v); c.drawPath(poly([(1200, 460), (1500, 400), (1500, 780), (1200, 720)], True), fill(S['a'], v)); text(c, 'high', X + 105, 316, F(44), S['bg'], .5, 0, v); text(c, 'low', 1050, 610, F(70), S['bg'], .5, 0, v); [c.drawLine(x, 190, x, 800, line(S['ink'], 4, v * .5)) for x in (X + 330, 1500)]; mv < .9 and arrow(c, X + 340, 210, 1490, 210, S['ink'], 5, 20, v)
        label(c, 'the delay is made longer here, so that you can hear it', 1000, 850, S['c'], None, 0, 23, o * ss(k0, k0 + .3, t) * (1 - q))
    if a[5] - .1 < t < a[6]:      # Fantasound
        o = ss(a[5], a[5] + .4, t) * (1 - ss(a[6] - .4, a[6], t)); q = s.w(5, 'eight') - .2; p = ss(q - .2, q + .3, t); v = o * (1 - .75 * p); rect(c, 330, 160, 1260, 700, '1a1822', 60, v); rect(c, 560, 176, 800, 16, S['ink'], a=v); [disc(c, 520 + 80 * i, 380 + 70 * j, 15, mix('7a1420', '000000', .2), v) for i in range(12) for j in range(6)]; th = t * 1.5; bx, by = 960 + 560 * math.cos(th), 510 + 280 * math.sin(th)
        for i in range(18): e = TAU * i / 18; x, y = 960 + 600 * math.copysign(abs(math.cos(e)) ** .6, math.cos(e)), 510 + 320 * math.copysign(abs(math.sin(e)) ** .6, math.sin(e)); g = clamp(1 - math.hypot(x - bx, y - by) / 330); rect(c, x - 26, y - 26, 52, 52, mix('3a3644', S['b'], g), 10, v); g > .1 and ring(c, x, y, 30 + 46 * g, S['b'], 5, v * g)
        beeling(c, bx, by, 1.2, t, v); [scope(c, 480 + 320 * (i % 4), 360 + 270 * (i // 4), S, o * back(clamp((t - q - .1 * i) / .3)), t + i) for i in range(8) if t > q + .1 * i]; label(c, 'Hewlett-Packard 200B: eight, at $71.50 each', 340, 800, S['b'], None, 0, 32, o * ss(q + .9, q + 1.2, t))
    if a[6] - .1 < t < a[8]:      # the ceiling
        o = ss(a[6], a[6] + .4, t) * (1 - ss(a[8] - .4, a[8], t)); k0, k1 = s.k('quake'); g = loud('quake', t - k0) if k0 < t < k1 else 0; sx, sy = 13 * g * math.sin(t * 71), 11 * g * math.sin(t * 83 + 1); n = s.w(6, 'net') - .5; e = ss(n, n + .5, t); c.save(); c.translate(sx, sy); rect(c, 0, 112, 1920, 60, 'c9b48a', a=o); [disc(c, 100 + 215 * i, 172, 44, 'd9c69c', o) for i in range(9)]; rect(c, 480, 460, 960, 330, '2b2732', 6, o); text(c, 'EARTHQUAKE', 960, 660, F(120), S['a'], .5, 4, o); R = np.random.default_rng(4)
        sag = lambda x: 330 + 60 * math.sin(math.pi * clamp((x - 60) / 1800)) * (1 + .5 * ss(k0, k1, t))
        for i in range(26):
            x = R.uniform(120, 1800); t0 = k0 + .5 + R.uniform(0, 3.4); r = R.uniform(9, 26); yy = 180 + 900 * max(t - t0, 0) ** 2; t > t0 and rect(c, x - r, min(yy, sag(x) - r * 1.6), 2 * r, 1.5 * r, 'd9c69c', 4, o, R.uniform(-40, 40))
        if e: [c.drawPath(smooth([(x, sag(x) + d) for x in np.linspace(60, 60 + 1800 * e, 12)]), line(S['ink'], 3, o)) for d in (0, 26, 52)]; [c.drawLine(x, sag(x), x + 30, sag(x) + 52, line(S['ink'], 2, o)) for x in np.arange(60, 60 + 1770 * e, 34)]; [c.drawLine(x + 30, sag(x), x, sag(x) + 52, line(S['ink'], 2, o)) for x in np.arange(60, 60 + 1770 * e, 34)]
        c.restore(); seats(c, S, t, y=880, shake=7 * g) if o > .5 else None; rect(c, 0, 922, 1920, 160, S['bg'])
    if a[8] - .1 < t < a[9]:      # records again
        o = ss(a[8], a[8] + .4, t) * (1 - ss(a[9] - .4, a[9], t)); q = s.c(8, 1); u = ss(q - .1, q + .5, t); dino(c, lerp(560, 960, 0), 560, 1.25, S, o * (1 - u), t); cd(c, lerp(1400, 1440, u), 480, 250, t * 200, o); text(c, '1993', lerp(1400, 1440, u), 850, F(90), S['ink'], .5, 0, o)
        if u: record(c, 480, 480, 290, t * 3.5, S['a'], '1b1a22', S['ink'], 1, ('VITAPHONE', '1927')) if o * u > .5 else None; text(c, '1927', 480, 850, F(90), S['b'], .5, 0, o * u); text(c, '66 years', 980, 500, F(62), S['ink'], .5, 0, o * ss(q + .7, q + 1., t))
    if a[9] - .1 < t < a[10]:      # five point one
        o = ss(a[9], a[9] + .4, t) * (1 - ss(a[10] - .4, a[10], t)); q = s.w(9, 'five', 1) - .1; z = s.c(9, 1); rect(c, 420, 160, 1080, 720, '1a1822', 30, o); rect(c, 640, 180, 640, 14, S['ink'], a=o); topview(c, 960, 590, .62, dict(S), o)
        for i, (x, y) in enumerate(((960, 250), (610, 290), (1310, 290), (520, 720), (1400, 720))): u = back(clamp((t - q - .13 * i) / .3)); th = math.atan2(590 - y, 960 - x); u > 0 and (rect(c, x - 36 * u, y - 36 * u, 72 * u, 72 * u, S['b'], 12, o), [arc(c, x, y, 50 + 34 * j + (t * 60) % 34, math.degrees(th) - 24, math.degrees(th) + 24, S['b'], 5, o * (1 - j / 4) * .8) for j in range(3)])
        u = ss(z, z + .3, t) * o; rect(c, 1130, 200, 100, 100, S['a'], 12, u); text(c, '.1', 1180, 268, F(56), S['ink'], .5, 0, u); dino(c, 1690, 600, .60, S, u, t); text(c, '5', 160, 560, F(300), S['b'], .5, 0, o * ss(q, q + .2, t)); text(c, '.1', 318, 560, F(130), S['a'], .5, 0, u)
    if t > a[10] - .1:      # somewhere, a bee
        from clips import bee_path
        o = ss(a[10], a[10] + .4, t); k0, k1 = s.k('bee'); az, d = beepath(); i = int(clamp((t - k0) * SR, 0, len(az) - 1)); A, D = (az[i], d[i]) if t > k0 else (-.9, 1.5); bx, by = 960 + 330 * D * 1.35 * math.sin(A), 540 - 250 * D * math.cos(A); bx, by = clamp(bx, 150, 1770), clamp(by, 170, 860); caught = t > k0 + 5.44; rect(c, 160, 140, 1600, 750, '15131b', 40, o); w = s.w(10, 'loudspeakers', 0) - .3
        for i in range(22): e = TAU * (i + .5) / 22; x, y = 960 + 740 * math.copysign(abs(math.cos(e)) ** .55, math.cos(e)), 515 + 330 * math.copysign(abs(math.sin(e)) ** .55, math.sin(e)); g = clamp(1 - math.hypot(x - bx, y - by) / 420) * (not caught) * ss(a[10] + 1, a[10] + 1.6, t); rect(c, x - 22, y - 22, 44, 44, mix('3a3644', S['b'], g), 9, o); g > .12 and ring(c, x, y, 26 + 44 * g + 4 * math.sin(t * 40), S['b'], 5, o * g)
        sn = ss(k0 + 5.2, k0 + 5.44, t) - ss(k0 + 5.5, k0 + 5.8, t); dog(c, 960, 520, .62, (1, 1), clamp(math.degrees(A - TAU * round(A / TAU)) * .10, -16, 16) if t > k0 and not caught else 0, (clamp((bx - 960) / 300, -1, 1), clamp((by - 520) / 220, -1, 1)) if not caught else (0, 0), mouth=sn, blink=1. if caught and t < k0 + 6.3 else 0, t=t); not caught and beeling(c, bx, by, 1.1, t, o * ss(a[10] + .8, a[10] + 1.2, t))
@lru_cache(1)
def beepath(): from clips import bee_path; return bee_path()
def beeling(c, x, y, z, t, a):
    if a <= 0: return
    c.save(); c.translate(x + 5 * math.sin(t * 23), y + 6 * math.cos(t * 19)); c.scale(z, z); f = 14 * math.sin(t * 90); [c.drawOval(skia.Rect.MakeXYWH(d * 18 - 17, -48 - f * .3, 34, 40), fill('dfeaf2', a * .75)) for d in (-1, 1)]; c.drawOval(skia.Rect.MakeXYWH(-36, -18, 72, 42), fill('f3c22c', a)); [rect(c, d - 5, -17, 10, 40, '1a1412', 3, a) for d in (-14, 6)]; disc(c, 32, 0, 13, '1a1412', a); c.restore()
def scope(c, x, y, S, a, t):
    if a <= 0: return
    rect(c, x - 140, y - 105, 280, 210, '5e6a72', 12, a); disc(c, x - 40, y - 10, 66, 'dfe4e6', a); disc(c, x - 40, y - 10, 9, '1a1822', a); c.drawLine(x - 40, y - 10, x - 40 + 56 * math.cos(t * .9), y - 10 + 56 * math.sin(t * .9), line('1a1822', 6, a)); [disc(c, x + 80, y - 50 + 56 * i, 18, '1a1822', a) for i in range(3)]; text(c, 'hp', x - 104, y + 86, SANS(24, 800), 'dfe4e6', .5, 0, a)
def dino(c, x, y, z, S, a, t):
    """A tyrannosaur, roaring."""
    if a <= 0: return
    m = .5 + .5 * math.sin(t * 5); c.save(); c.translate(x, y); c.scale(z, z); col = S['c']; c.drawPath(smooth([(-330, 60), (-190, 10), (-90, -70), (30, -110), (90, -190), (110, -250), (190, -268), (300, -236), (306, -204), (210, -190), (170, -150), (140, -60), (100, 20), (40, 70), (-60, 70), (-180, 60)], True), fill(col, a)); c.save(); c.translate(176, -176); c.rotate(10 + 16 * m); c.drawPath(smooth([(-20, -10), (60, -4), (120, 2), (112, 22), (40, 30), (-16, 24)], True), fill(col, a)); c.restore(); disc(c, 168, -236, 9, S['b'], a); [c.drawPath(smooth([(d, 40), (d + 30, 110), (d - 6, 160), (d + 10, 220), (d + 56, 224)]), line(col, 40, a)) for d in (-60, 30)]; c.drawPath(smooth([(110, -70), (150, -50), (156, -20)]), line(col, 16, a)); [arc(c, 230, -180, 120 + 50 * i + (t * 90) % 50, -34, 26, S['ink'], 6, a * m * (1 - i / 4)) for i in range(3)]; c.restore()

# ---------------------------------------------------------------- 6 tools
def pane(c, x, y, w, h, title, S, a=1.): rect(c, x, y, w, h, '23272f', 10, a); rect(c, x, y, w, 40, '2e333d', 10, a); rect(c, x, y + 24, w, 16, '2e333d', a=a); [disc(c, x + 22 + 22 * i, y + 20, 6, q, a) for i, q in enumerate(('e8604c', 'f2b13d', '59c36a'))]; text(c, title, x + 100, y + 27, MONO(19, 500), 'aab3c0', 0, 0, a)
CHAIN = (('highpass=f=80,bandreject=f=120:width_type=h:w=30', 'cut the fridge'), ('afftdn=nr=30:nf=-25', 'subtract the room'), ('acompressor=threshold=-24dB:ratio=3.5', 'hold the loud words'), ('loudnorm=I=-16', 'set the loudness'))
def mended(s):
    """When each step of the repair is heard and seen, in seconds from the start of the shot."""
    return [s.w(2, 'cut') + .1, s.w(2, 'subtract') - .1, s.w(3, 'Hold') + .5, s.w(3, 'set') + .1]
def tools(c, s, t, S):
    a = [s.c(i) for i in range(len(s.lines))]; T = s.start + t; Mo = lambda z, w=600: MONO(z, w)
    if t < 3.2: R = np.random.default_rng(7); [rect(c, 700 + R.integers(0, 1000), 170 + 74 * i, R.integers(160, 700), 58, (S['a'], S['b'], S['c'], 'd96a8a')[i % 4], 8, .9 * ss(.06 * i, .3 + .06 * i, t) * (1 - ss(2.4, 3., t))) for i in range(9)]
    titled(c, S, t); cuts = mended(s)
    if 2.7 < t < a[4]:      # mending a voice
        o = ss(2.7, 3.2, t) * (1 - ss(a[4] - .4, a[4], t)); pane(c, 110, 130, 1700, 590, 'narrator.wav', S, o); A0 = 3.0; A1 = a[4]; nm = 'mix'; P = spectrogram('tools-voice', 0, None, 9000, 1500, 500, -74) if (HERE / 'build/clips/tools-voice.wav').exists() else np.zeros((500, 1500), 'f4'); u = clamp((t - A0) / (A1 - A0)); X0, X1, Y0, Y1 = 130, 1790, 700, 190; look_ = s.w(1, 'look') - .2; w = lerp(X0, X1, u)
        c.save(); c.clipRect(skia.Rect.MakeLTRB(X0, Y1, w, Y0)); v = ss(look_, look_ + .5, t); lo, hi = _tools_peaks(); blocks(c, lo, hi, X0, X1, 445, 240 / max(np.abs(lo).max(), hi.max()), S['a'], o * (1 - v)); v and c.drawImageRect(heated('tools', P, ('1b1f26', '27405a', S['c'], S['a'], S['b'], 'ffffff')), skia.Rect.MakeLTRB(X0, Y1, X1, Y0), skia.SamplingOptions(skia.FilterMode.kLinear), skia.Paint(Alphaf=o * v)); c.restore(); c.drawLine(w, Y1, w, Y0, line(S['ink'], 4, o)); y120 = Y0 - (Y0 - Y1) * 120 / 9000; q = s.w(1, 'straight') - .2; e = bump(t, q, cuts[0] + .2); arrow(c, 480, y120 - 130, 430, y120 - 14, S['b'], 7, 22, e * o); text(c, 'the fridge, 120 Hz', 496, y120 - 136, Mo(30), S['b'], 0, 0, e * o)
        for i, ((cmd, tx), k) in enumerate(zip(CHAIN, cuts)): e = ss(k - .1, k + .25, t) * o; x = 110 + 432 * i; rect(c, x, 742, 404, 128, '23272f', 10, o * .9); rect(c, x, 742, 8, 128, S['a'], a=e); text(c, tx, x + 28, 790, SANS(29, 700), S['ink'], 0, 0, .35 * o + .65 * e); text(c, cmd.split(',')[0].split(':')[0], x + 28, 838, Mo(20, 500), S['b'], 0, 0, .3 * o + .7 * e)
    if a[4] - .1 < t < a[5]:      # one line
        o = ss(a[4], a[4] + .4, t) * (1 - ss(a[5] - .4, a[5], t)); q = s.c(4, 1); u = ss(q - .3, q + .2, t); v = o * (1 - u); pane(c, 210, 150, 1500, 700, 'session', S, v); R = np.random.default_rng(4); cols = (S['a'], S['b'], S['c'], 'd96a8a', 'b58cf0')
        for j in range(7):
            x = 240 + R.integers(0, 120); [rect(c, 240, 214 + 88 * j, 1440, 76, '2a2f38', 4, v)]
            while x < 1600: w = min(int(R.integers(120, 420)), 1670 - x); rect(c, x, 218 + 88 * j, w, 68, cols[j % 5], 6, v * .85); lo, hi = peaks(sound('trio-clarinet'), R.uniform(0, 50), R.uniform(50, 60), max(w // 5, 4)); blocks(c, lo, hi, x + 4, x + w - 4, 252 + 88 * j, 60, S['bg'], v * .8); x += w + R.integers(10, 90)
        [text(c, tx, 330 + 470 * i, 890, SANS(36, 700), S['ink'], 0, 0, v * ss(s.w(4, w) - .1, s.w(4, w) + .2, t)) for i, (tx, w) in enumerate((('Pro Tools', 'Pro'), ('Logic', 'Logic'), ('Ableton Live', 'Ableton')))]
        if u:
            v = o * u; pane(c, 160, 240, 1600, 470, 'terminal', S, v); L_ = ['$ ffmpeg -i bad.wav -af "', *(f'    {c_}{"," if i < 3 else ""}' for i, (c_, _) in enumerate(CHAIN)), '  " good.wav']; n = int(clamp((t - q) / max(s.e(4) - q - .8, .5)) * sum(map(len, L_)))
            for i, l in enumerate(L_): text(c, l[:max(n, 0)], 210, 346 + 60 * i, Mo(35), S['a'] if i in (0, 5) else S['b'], 0, 0, v) if n > 0 else None; n -= len(l)
    if a[5] - .1 < t < a[6]:      # calls, and stars
        o = ss(a[5], a[5] + .4, t) * (1 - ss(a[6] - .4, a[6], t)); q = s.c(5, 1); u = ss(q - .3, q + .2, t); v = o * (1 - u)
        if v > 0: [pane(c, 180 + 800 * i, 190, 740, 480, ('you', 'the dog')[i], S, v) for i in (0, 1)]; person(c, 550, 670, 1.05, S['c']) if v > .5 else None; dog(c, 1350, 420, .72, (.9, .9), 5 * math.sin(t * 5), body=False, mouth=abs(math.sin(t * 7)) * .8) if v > .5 else None; W_ = ('echo', 'keyboard'); [((lambda k: (text(c, tx, 230 + 330 * i, 790, SANS(48, 700), S['ink'], 0, 0, v), c.drawLine(224 + 330 * i, 774, 224 + 330 * i + (width(tx, SANS(48, 700)) + 14) * ss(k, k + .3, t), 774, line('e8604c', 8, v)) if t > k else None))(s.w(5, tx) + .1)) for i, tx in enumerate(W_)]; k = s.w(5, 'Opus') - .1; e = ss(k, k + .3, t) * v; rect(c, 1230, 726, 300, 96, S['b'], 12, e); text(c, 'Opus', 1380, 792, SANS(54, 800), S['bg'], .5, 0, e)
        if u: stars(c, S, t - q, o * u, clamp((t - s.w(5, 'constellation') + 1.2) / .8))
    if a[6] - .1 < t < a[7]:      # the captions
        o = ss(a[6], a[6] + .4, t) * (1 - ss(a[7] - .4, a[7], t)); W_ = s.lines[6]['words']; t0, t1 = W_[0][1] - .1, W_[-1][2] + .1; X = lambda q: 150 + 1620 * (q - t0) / (t1 - t0); lo, hi = _words(s.lines[6]['start']); pane(c, 110, 180, 1700, 640, 'whisper', S, o); z = 165 / max(np.abs(lo).max(), hi.max()); blocks(c, lo, hi, X(t0), X(t1), 400, z, S['a'], o * .9)
        for i, (w, p, q) in enumerate(W_): e = ss(p - .03, p + .06, T); rect(c, X(p) + 2, 600, max(X(q) - X(p) - 4, 6), 10, S['b'], 4, o * e); text(c, w, X(p) + 2, 670 + 52 * (i % 2), SANS(34, 700), S['ink'], 0, 0, o * e); text(c, f'{p:.2f}', X(p) + 2, 582 - 26 * (i % 2), Mo(19, 500), 'aab3c0', 0, 0, o * e)
        c.drawLine(X(clamp(T, t0, t1)), 240, X(clamp(T, t0, t1)), 800, line(S['ink'], 4, o))
    if t > a[7] - .1: session(c, S, T, ss(a[7], a[7] + .4, t))
@lru_cache(1)
def _tools_peaks(): return peaks(sound('tools-voice'), 0, len(sound('tools-voice')) / SR, 830)
@lru_cache(1)
def _words(a): e = next(l for l in timeline()['by']['tools'].lines if abs(l['start'] - a) < .01); W_ = e['words']; return peaks(sound('voice'), W_[0][1] - .1, W_[-1][2] + .1, 540)
@lru_cache(1)
def _peaks_of_song():
    """The loudest dots in Caruso's record, as Shazam would look for them."""
    from scipy.ndimage import maximum_filter
    P = spectrogram('caruso', 0, 6.6, 3000, 600, 260, -62); M = (P == maximum_filter(P, (17, 21))) & (P > .46); y, x = np.nonzero(M); o = np.argsort(-P[y, x])[:80]; return x[o] / 600, 1 - y[o] / 260
def stars(c, S, t, a, u):
    x, y = _peaks_of_song(); X, Y = 180 + 1560 * x, 850 - 660 * y; g = 1 - ss(.8, 1.8, t); P = spectrogram('caruso', 0, 6.6, 3000, 600, 260, -62); g and c.drawImageRect(heated('sz', P, ('1a1d23', '27405a', S['c'], S['b'])), skia.Rect.MakeLTRB(180, 190, 1740, 850), skia.SamplingOptions(skia.FilterMode.kLinear), skia.Paint(Alphaf=a * g * .8)); [disc(c, X[i], Y[i], 5 + 5 * (i % 3) * .6 + 1.5 * math.sin(t * 4 + i), S['ink'], a * ss(.4 + .01 * i, .6 + .01 * i, t)) for i in range(len(X))]
    if u > 0:
        o = np.argsort(X); K = o[len(o) // 2 - 7:len(o) // 2 + 8]; [c.drawLine(X[p], Y[p], X[q], Y[q], line(S['b'], 5, a * clamp(u * 15 - j))) for j, (p, q) in enumerate(zip(K, K[1:])) if u * 15 > j]
@lru_cache(1)
def _film():
    """The whole film as peaks: the narrator, the demonstrations, the music, and everything together."""
    D = timeline()['duration']; return {k: peaks(sound(k), 0, D, 1500) for k in ('voice', 'mix')}
def session(c, S, T, a):
    """This film in an editor, with the line where we are now."""
    TL = timeline(); D = TL['duration']; X0, X1 = 330, 1780; X = lambda q: X0 + (X1 - X0) * q / D; pane(c, 90, 130, 1740, 760, 'testing-one-two', S, a); F_ = _film(); rows = (('sleeves', 215), ('narrator', 345), ('sounds', 475), ('dog', 580), ('mix', 740)); [text(c, n, 120, y + 8, SANS(26, 600), 'aab3c0', 0, 0, a) for n, y in rows]
    for s in TL['S']:
        q = SL[s.id]; rect(c, X(s.start) + 1, 182, X(s.end) - X(s.start) - 2, 66, q['bg'] if s.id not in ('cold', 'back') else '3a332a', 4, a)
        for l in s.lines:
            if l['clip']: rect(c, X(l['start']), 446, max(X(l['end']) - X(l['start']), 2), 58, S['b'], 2, a * .9)
        if s.id in ('title', 'air', 'soot', 'horn', 'wire', 'two', 'flip', 'disc', 'sing', 'less', 'dark', 'end'): rect(c, X(s.start), 560, X(s.start + s.dur * .4) - X(s.start), 40, DOG['coat'], 3, a)
    [blocks(c, *F_[k], X0, X1, y, q / max(F_[k][1].max(), .01), col, a) for k, y, q, col in (('voice', 345, 62, S['a']), ('mix', 740, 112, S['c']))]; c.drawLine(X(T), 176, X(T), 860, line('ffffff', 5, a)); c.drawPath(poly([(X(T) - 15, 166), (X(T) + 15, 166), (X(T), 188)], True), fill('ffffff', a)); w = f'{int(T // 60)}:{T % 60:05.2f}'; text(c, w, clamp(X(T), 420, 1700), 156, MONO(30, 700), 'ffffff', 1 if X(T) > 960 else 0, 0, 0); rect(c, X(T) + 14, 640, 232, 54, 'ffffff', 8, a) if X(T) < 1500 else rect(c, X(T) - 246, 640, 232, 54, 'ffffff', 8, a); text(c, w, X(T) + 130 if X(T) < 1500 else X(T) - 130, 679, MONO(34, 700), S['bg'], .5, 0, a)

# ---------------------------------------------------------------- 7 the man in Paris
def again(c, s, t, S):
    c.drawImage(soot_(), 0, 0); a = [s.c(i) for i in range(len(s.lines))]; T = s.start + t; (k0, k1), (m0, m1) = s.k('clair2008'), s.k('clair2009')
    if t < a[7] - .1:
        o = ss(.3, 1.2, t) * (1 - ss(a[7] - .5, a[7] - .1, t)); q = s.w(1, 'scanned') - .4; f = s.c(1, 1); p6 = ss(a[6] - .3, a[6] + .4, t); c.save(); c.translate(850 - 215 * p6, 470); c.scale(.78, .78); c.translate(-960, -480); c.drawRect(skia.Rect.MakeLTRB(70, 60, 1850, 900), line(S['c'], 5, o)); sheet(c, S, 'clair', 99, .42 * o)
        u = (t - q) / 1.8
        if 0 < u < 1: x = 70 + 1780 * u; rect(c, x - 5, 60, 10, 840, 'c8ffe0', a=.9 * o); rect(c, x - 160, 60, 160, 840, 'c8ffe0', a=.10 * o)
        on = None
        if k0 < t < k1: on = (t - k0) * (9.6 / 6.4)
        elif m0 < t < m1: on = min((t - m0), 9.58)
        elif f < t < k0: on = 0.
        if on is not None and on < 9.6: r = int(on // 1.6); x_ = 170 + 1580 * (on % 1.6) / 1.6; [scratch(c, piece(sound('clair'), i * 1.6 + min(on - i * 1.6, 1.6) / 2, min(on - i * 1.6, 1.6), max(int(1500 * min(on - i * 1.6, 1.6) / 1.6), 2)), 170, 170 + 1580 * min(on - i * 1.6, 1.6) / 1.6, 190 + 112 * i, 150, dict(S, a='ffffff'), o) for i in range(r + 1) if on - i * 1.6 > .003]; yy = 190 + 112 * r; c.drawLine(x_, yy - 62, x_, yy + 62, line(S['b'], 6, o)); disc(c, x_, yy, 9, S['b'], o)
        c.restore(); w = a[3]; g = bump(t, w, a[4] + .2); text(c, 'a girl?', 1730, 470, font('Playfair', 76, wght=700), S['b'], .5, 0, g); g = bump(t, s.w(4, 'twice') - .2, m0 + .5); text(c, '2 ×', 1735, 480, font('Playfair', 130, wght=800), 'd8452f', .5, 0, g); g = ss(m0, m0 + .4, t) * (1 - ss(a[6] - .5, a[6] - .1, t)); text(c, '1 ×', 1735, 480, font('Playfair', 130, wght=800), S['b'], .5, 0, g)
        if p6: place(c, photo('scott', 420, 533, S['bg'], S['ink'], cell=6, contrast=1.2), 1610, 450, a=o * p6, frame=S['b'], fw=8); label(c, 'Édouard-Léon Scott de Martinville, 1817 – 1879', 1610, 760, S['b'], None, .5, 24, o * p6)
    if a[7] - .5 < t < a[8] + .1:      # every sound program opens with his drawing
        o = ss(a[7] - .4, a[7] + .1, t) * (1 - ss(a[8] - .4, a[8] + .1, t)); q = s.c(7, 1); u = ss(q + .4, q + 1.8, t); D = SL['tools']; u and pane(c, 130, 150, 1660, 700, 'au-clair-de-la-lune.wav', D, o * u); n = 1500; lo, hi = peaks(sound('clair'), .4, 9.4, n); col = mix(S['a'], D['a'], u); blocks(c, lo, hi, 170, 1750, 500, 330, col, o); u and [c.drawLine(170 + 158 * i, 210, 170 + 158 * i, 840, line('ffffff', 1.5, .10 * o * u)) for i in range(11)]; text(c, 'soot, 1860', 170, 250, font('Playfair', 50, wght=600), S['b'], 0, 0, o * (1 - u)); p = 170 + 1580 * (((t - q) * .07) % 1); u and c.drawLine(p, 200, p, 840, line('ffffff', 3, o * u))
    if t > a[8] - .2:      # the other way round
        o = ss(a[8], a[8] + .5, t); q = s.c(8, 1); w = a[9]; m = s.c(9, 1); z = a[10]; f = 1 - ss(w - .3, w + .1, t); y = piece(sound('voice'), T, .05, 900)
        if f > 0: v = o * f; g = ss(q - .2, q + .4, t); text(c, 'a sound, never played', 300, 250, font('Playfair', 46, wght=600), S['b'], 0, 0, v); c.save(); c.clipRect(skia.Rect.MakeWH(1920, 520)); sheet_line(c, S, v); c.restore(); text(c, 'played, never a sound', 300, 580, font('Playfair', 46, wght=600), S['b'], 0, 0, v * g); wiggle(c, y, 300, 1620, 760, 250, 'ffffff', 5, v * g)
        if t > w - .3:
            v = o * ss(w - .1, w + .3, t); g = ss(m - .2, m + .4, t); h = 1 - ss(z - .4, z + .2, t); n = 9; i = int(T * SR); X = sound('voice'); [text(c, f'{int(X[int(clamp(i + 130 * k, 0, len(X) - 1))] * 32767 * 2):+06d}', 250 + 190 * (k % 8), 300 + 76 * (k // 8), MONO(40, 600), S['c'], .5, 0, v * (1 - g) * (.45 + .55 * ((k * 7) % 5) / 4)) for k in range(56)]
            if g and h > 0: psh = float(piece(sound('mix'), T, .006, 1)[0]) * 260; c.save(); c.translate(640, 480); cone(c, 0, 0, 1.15, psh, dict(S, c='8a3b2a', a=S['b'])); c.restore(); [c.drawPath(smooth([(860 + 84 * j + psh * 1.6 * math.exp(-j * .12) + 10, 240), (916 + 84 * j + psh * 1.6 * math.exp(-j * .12), 480), (860 + 84 * j + 10, 720)]), line(S['ink'], 7, v * g * h * (1 - j / 11))) for j in range(11)]
            if h < 1: v = 1 - h; field(c, dict(S, ink='7d7263', a='ffffff'), t, .7, 30 * math.exp(-max(t - z - 1.4, 0) * 1.0), y0=170, y1=860, a=.9 * v * (1 - ss(s.dur - .6, s.dur - .1, t)), start=z - .2)
def sheet_line(c, S, a): lo = piece(sound('clair'), 2.4, .9, 1500); scratch(c, lo, 300, 1620, 400, 260, S, a)

def end(c, s, t, S):
    a = [s.c(0), s.k('woof')[0], s.c(2)]; T = s.start + t; q = a[2]; m = ss(q - .3, q + .4, t); arcs(c, S, t / 1.4 if m == 0 else 1.05 * (1 - m), 1560, 905, t); w0, w1 = s.k('woof'); b = bump(t, w0 + .08, w0 + .42, .05); record(c, lerp(560, 480, m), 520, lerp(330, 270, m), t * 3.49, S['a'], S['ink'], S['bg'], 1, ('SIDE TWO', 'B面')) if t > .5 else None; r = lerp(330, 270, m) if t > .5 else 0; th = -.62 + .02 * math.sin(t * 3.49); X, Y = lerp(560, 480, m), 520; t > .5 and (c.save(), c.translate(X + r * 1.18, Y - r * .95), c.rotate(112 + 4 * math.sin(t * 1.7)), c.drawLine(0, 0, r * 1.05, 0, line('8d949b', 15)), rect(c, r * .98, -18, 62, 36, '8d949b', 7), c.restore(), disc(c, X + r * 1.18, Y - r * .95, 40, '6f767d'))
    wiggle(c, piece(sound('voice'), T, .05, 500), 230, 890, 886, 420, S['ink'], 7, bump(t, a[0] - .2, a[1]) if t < a[1] else 0); up = ss(w0 - .3, w0, t); dog(c, lerp(1290, 1560, m), 480 - 26 * b, lerp(1.05, .82, m), (1, 1), -5 * b, (0, 0) if t > a[1] - .3 else (-1, .2), mouth=b, brow=ss(w0 - .4, w0, t), wag=t * 11 if t > w0 + .5 else 0, blink=1 if s.dur - 2.2 < t < s.dur - 1.95 else 0, t=t)
    if b > .1: text(c, 'Woof.', 1660, 230, JOST(120 * (.8 + .2 * b), 800), S['a'], .5, 0, b)
    if m: text(c, 'Testing, One, Two', 850, 330, JOST(68, 800), S['ink'], 0, -1, m); text(c, '试音，一、二', 853, 396, HAN(42, 800), S['ink'], 0, 6, m); text(c, 'by Uio and Claude', 853, 492, JOST(46, 600), S['a'], 0, 0, m); [label(c, x, 853, 566 + 38 * i, S['ink'], None, 0, 23, m * .85) for i, x in enumerate(('Recorded voices from 1860, 1902, 1903 and 1906.', 'Sampled instruments. Every other sound was calculated,', 'the narrator included.', 'Music: “Au clair de la lune”, in the manner of each age.'))]
    f = ss(s.dur - 1.0, s.dur - .1, t); f and rect(c, 0, 0, W, H, '000000', a=f)
SCENES2 = dict(numbers=numbers, disc=discs, sing=sing, less=less, dark=dark, tools=tools, back=again, end=end)
