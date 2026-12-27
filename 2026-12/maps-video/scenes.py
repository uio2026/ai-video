"""The compass rose, the sea monster, everybody else who lives on the paper, and one function for each shot.

New Zealand is missing from every map in this film until the narrator says sorry."""
from engraver import *
CX, CY = 1080, 480
def paper(b, x, y, w, h, c='white', tone=0, line=2.6): b.fill([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], c, tone, line=line, smooth=False)
def frame_(b, x0=60, y0=50, x1=1860, y1=914):
    """The border of an old chart, with its black and white degrees."""
    b.line([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], 2.2, smooth=False, close=True); b.line([(x0 + 14, y0 + 14), (x1 - 14, y0 + 14), (x1 - 14, y1 - 14), (x0 + 14, y1 - 14)], 1.6, smooth=False, close=True); b.line([(x0 - 9, y0 - 9), (x1 + 9, y0 - 9), (x1 + 9, y1 + 9), (x0 - 9, y1 + 9)], 5, smooth=False, close=True)
    n = 36
    for i in range(0, n, 2): u, v = x0 + 14 + (x1 - x0 - 28) * i / n, x0 + 14 + (x1 - x0 - 28) * (i + 1) / n; [b.line([(u, y), (v, y)], 9, smooth=False) for y in (y0 + 7, y1 - 7)]
    for i in range(0, 18, 2): u, v = y0 + 14 + (y1 - y0 - 28) * i / 18, y0 + 14 + (y1 - y0 - 28) * (i + 1) / 18; [b.line([(x, u), (x, v)], 9, smooth=False) for x in (x0 + 7, x1 - 7)]
def rose(b, x, y, R, t, talk=0., look=(0., 0.), rot=0., mood='ok', blink=None, tear=0.):
    """The narrator: sixteen points, a moustache like a needle, and opinions."""
    P = lambda a, r: (r * sin(a), -r * cos(a)); k = R / 100; sway = .03 * sin(t * .9) + (.05 * sin(t * 13) * talk)
    with b.at(x, y, k):
        b.ell(0, 0, 98, c='paper', line=2.2); b.ring(0, 0, 90, w=1.4); b.ring(0, 0, 72, w=1.2); [b.line([P(i * pi / 36, 90), P(i * pi / 36, 98 if i % 2 else 94)], 1.2) for i in range(72)]
        with b.at(rot=rot + sway):
            for n, off, r1, r0 in ((8, .5, 74, 34), (4, .5, 92, 36), (4, 0., 118, 38)):
                for i in range(n):
                    a = (i + off) * 2 * pi / n; d = pi / n if n == 8 else pi / 4 * (.86 if off else .72); d = min(d, .5); tip = P(a, r1); c0 = (0, 0); b.fill([c0, P(a - d * .6, r0), tip], 'white', 0., line=1.8, smooth=False); b.fill([c0, P(a + d * .6, r0), tip], 'red' if n == 4 and not off else 'blue' if off and n == 4 else 'yellow', .55, .15 + a / pi, 1.8, smooth=False)
            b.fill([(0, -152), (8, -138), (18, -140), (12, -124), (4, -120), (4, -112), (-4, -112), (-4, -120), (-12, -124), (-18, -140), (-8, -138)], 'red', .3, .3, 1.8)
        b.ell(0, 0, 35, c='white', line=2.4); b.ring(0, 0, 31, w=1.)
        bl = (t % 3.7) < .13 if blink is None else blink; lx, ly = look
        for e in (-11, 11):
            if bl: b.line([(e - 6, -7), (e, -5), (e + 6, -7)], 2.)
            else: b.ell(e, -7, 6.4, 5.4, 'white', line=1.6); b.dot(e + lx * 2.6, -7 + ly * 2., 2.8)
            q = {'ok': 0, 'up': -3, 'sad': 0, 'cross': 3}[mood]; b.line([(e - 7, -16 + q + (0 if e < 0 else (-4 if mood == 'up' else 0)) + (4 if mood == 'sad' and e < 0 else -2 if mood == 'cross' and e < 0 else 0)), (e, -18 + q), (e + 7, -16 + q + (4 if mood == 'sad' and e > 0 else -2 if mood == 'cross' and e > 0 else 0) + (3 if mood == 'cross' and e < 0 else 0))], 2.4)
        b.line([(0, -6), (3, 3), (-2, 4)], 1.6); m = talk * 7; b.ell(0, 16, 6, 1.2 + m, 'red', .5, line=1.6) if talk > .05 else b.line([(-6, 16), (0, 17 + (2 if mood != 'sad' else -3)), (6, 16)], 2.)
        w = 1 + .10 * talk * sin(t * 17); b.fill([(0, 8), (-8, 6 * w), (-20, 10), (-30, 4 * w), (-20, 14), (-8, 12)], 'ink', line=1.4); b.fill([(0, 8), (8, 6 * w), (20, 10), (30, 4 * w), (20, 14), (8, 12)], 'ink', line=1.4)
        if tear > 0: q = tear % 1; b.fill([(14, 0 + 26 * q), (17, 6 + 26 * q), (14, 9 + 26 * q), (11, 6 + 26 * q)], 'blue', line=1.4, a=min(1, 3 * (1 - q)))
def scales(b, P, n, c='green'):
    pass
def monster(b, x, y, k, t, mood='ok', sign=None, zh=None, d=1, look=0., part='all', spout=1., talk=0., c='green'):
    """He lives on old charts: a snout, two tusks, two spouts and three humps. part 'head' or 'tail' for when the map is cut."""
    with b.at(x, y, k * d, k):
        bob = lambda i: 5 * sin(t * 2.2 - i * .9)
        if part in ('all', 'tail'):
            for i, (hx, w, h) in enumerate(((-150, 62, 62), (-262, 50, 46), (-352, 36, 32))):
                q = bob(i + 1); b.fill([(hx - w, 14), (hx - w * .9, -h * .5 + q), (hx - w * .3, -h + q), (hx + w * .3, -h + q), (hx + w * .9, -h * .5 + q), (hx + w, 14)], c, .30, .30, 2.4); [b.line([(hx - w * .55 + j * w * .28, -h * (.55 + .3 * sin(pi * (j + .5) / 5)) + q + 16 + 10 * (j % 2)), (hx - w * .42 + j * w * .28, -h * (.55 + .3 * sin(pi * (j + .5) / 5)) + q + 24 + 10 * (j % 2)), (hx - w * .28 + j * w * .28, -h * (.55 + .3 * sin(pi * (j + .5) / 5)) + q + 16 + 10 * (j % 2))], 1.5) for j in range(5)]
                [b.fill([(hx - w * .5 + j * w * .33, -h * (.82 + .16 * sin(pi * (j + .6) / 4)) + q + 3), (hx - w * .42 + j * w * .33, -h * (1.05 + .22 * sin(pi * (j + .6) / 4)) + q), (hx - w * .22 + j * w * .33, -h * (.84 + .16 * sin(pi * (j + .9) / 4)) + q + 3)], 'red', .2, line=1.8, smooth=False) for j in range(4)]
            q = bob(4); b.line([(-392, 12), (-412, -20 + q), (-430, -46 + q)], 11); b.line([(-392, 12), (-412, -20 + q), (-430, -46 + q)], 7, c); b.fill([(-428, -40 + q), (-470, -70 + q), (-440, -72 + q), (-430, -98 + q), (-414, -70 + q), (-386, -76 + q)], 'red', .3, .1, 2.2)
        if part in ('all', 'head'):
            q = bob(0); T = 6 * talk
            if spout: [b.line([(26 + e * 14, -128 + q), (22 + e * 24, -168 + q - 8 * sin(t * 5)), (22 + e * (44 + 10 * v), -178 + q - 10 * v), (22 + e * (58 + 14 * v), -150 + q + 4 * v)], 2.2, 'blue', .95) for e in (-1, 1) for v in (0, 1, 2)]
            b.fill([(-60, 14), (-58, -50 + q), (-40, -104 + q), (0, -128 + q), (46, -124 + q), (76, -98 + q), (112, -84 + q), (146, -78 + q), (150, -50 + q), (112, -34 + q), (70, -26 + q), (50, 14)], c, .28, .32, 2.8); b.fill([(74, -28 + q), (110, -34 + q), (142, -44 + q), (128, -18 + q + T * 2), (84, -8 + q + T * 2)], 'red', .4, .2, 2.2) if talk or mood in ('cross', 'shock') else b.line([(58, -30 + q), (104, -34 + q), (146, -50 + q)], 2.6)
            b.fill([(92, -34 + q), (98, -62 + q), (106, -34 + q)], 'white', line=1.8); b.fill([(120, -38 + q), (128, -66 + q), (134, -44 + q)], 'white', line=1.8); [b.ell(136 + v * 7, -70 + q, 2.6, 2., 'ink', line=1) for v in (0, 1)]; b.fill([(-44, -96 + q), (-84, -122 + q), (-74, -78 + q)], 'red', .3, .4, 2.2); b.fill([(-20, -122 + q), (-40, -156 + q), (0, -134 + q)], 'red', .3, .1, 2.2)
            for e in (30, 62): b.ell(e, -96 + q, 13, 13 if mood != 'shock' else 17, 'white', line=2.2); b.dot(e + look * 5 + (2 if mood != 'shock' else 0), -95 + q, 5 if mood != 'shock' else 4)
            z = {'ok': 0, 'cross': 7, 'shock': -9, 'sad': 0}[mood]; b.line([(16, -116 + q + (6 if mood == 'sad' else 0)), (42, -114 + q + z)], 3.4); b.line([(52, -114 + q + z), (78, -114 + q + (6 if mood == 'sad' else 0))], 3.4); [b.line([(-34 + 14 * v, -30 + q + 12 * (v % 2)), (-27 + 14 * v, -22 + q + 12 * (v % 2)), (-20 + 14 * v, -30 + q + 12 * (v % 2))], 1.5) for v in range(6)]
        [b.line([(-400 + v * 62 if part != 'head' else -70 + v * 60, 14), (-385 + v * 62 if part != 'head' else -55 + v * 60, 8 + 3 * sin(t * 3 + v)), (-365 + v * 62 if part != 'head' else -35 + v * 60, 15)], 2.) for v in range(8 if part == 'all' else 6 if part == 'tail' else 3)]
        if sign:
            with b.at(0, bob(0)): b.line([(-26, -30), (-50, -210)], 6); b.line([(-26, -30), (-50, -210)], 3.4, 'ochre'); 
    if sign:
        q = 5 * sin(t * 2.2) * k; X, Y = x - 50 * k * d, y - 250 * k + q; ft = skia.Font(tface(*FT['it']), 40 * k); w = max(ft.measureText(sign), 60 * k) + 44 * k; h = (62 if not zh else 104) * k; b.fill([(X - w / 2, Y - h / 2), (X + w / 2, Y - h / 2 - 4 * k), (X + w / 2 + 3, Y + h / 2), (X - w / 2 - 2, Y + h / 2 + 3 * k)], 'white', line=2.8, smooth=False); b.text(sign, X, Y + (14 if not zh else -6) * k, 40 * k, 'red' if mood in ('cross', 'shock') else 'ink', 'it'); zh and b.text(zh, X, Y + 38 * k, 32 * k, 'ink', 'zh')
def ship(b, x, y, k, t, d=1):
    with b.at(x, y + 3 * sin(t * 2 + x * .01) * k, k * d, k, rot=.03 * sin(t * 1.6)):
        b.fill([(-50, -8), (-42, 18), (34, 18), (56, -16), (30, -8)], 'brown', .5, .05, 2.2, smooth=False); b.line([(-6, -8), (-6, -92)], 3); b.line([(24, -10), (24, -66)], 2.6); b.line([(-34, -8), (-34, -58)], 2.6); f = 4 * sin(t * 3)
        b.fill([(-28, -84), (18, -84), (24 + f, -58), (18, -34), (-26, -34), (-20 + f, -58)], 'white', .18, .5, 2.2); b.fill([(12, -62), (40, -62), (45 + f, -44), (40, -26), (12, -26), (18 + f, -44)], 'white', .18, .5, 2.); b.fill([(-48, -54), (-24, -54), (-20 + f, -40), (-24, -24), (-48, -24), (-43 + f, -40)], 'white', .18, .5, 2.); b.fill([(-6, -92), (18 + f, -98), (-6, -106)], 'red', line=1.8, smooth=False); [b.line([(-64 + v * 26, 22), (-54 + v * 26, 17), (-44 + v * 26, 22)], 1.8) for v in range(5)]
def man(b, x, y, k, t, coat='blue', hat=None, beard=None, d=1, talk=0., mood='ok', arm=None, legs=True, hair='brown', apron=False):
    """An engraved person. y is the floor; arm is where the front hand is, seen from the shoulder."""
    with b.at(x, y, k * d, k):
        if legs: b.fill([(-16, -56), (-18, -4), (-4, -4), (-1, -50)], 'grey', .4, .5, 2.); b.fill([(1, -50), (4, -4), (18, -4), (16, -56)], 'grey', .4, .5, 2.); b.fill([(-22, 0), (-20, -7), (-4, -7), (-3, 0)], 'ink', line=1.6); b.fill([(3, 0), (4, -7), (20, -7), (24, 0)], 'ink', line=1.6)
        b.fill([(-24, -50), (-25, -100), (-14, -120), (14, -120), (25, -100), (24, -50)], coat, .32, .55, 2.4); b.fill([(-15, -52), (-13, -100), (13, -100), (15, -52)], 'white', .05, line=2.) if apron else (b.line([(0, -118), (1, -54)], 1.6), [b.dot(5, -108 + v * 16, 1.8) for v in range(4)])
        b.fill([(-22, -112), (-35, -88), (-30, -62), (-22, -64), (-22, -88)], coat, .45, .6, 2.2)
        b.ell(0, -140, 19, 22, 'skin', line=2.4); b.fill([(-19, -142), (-20, -158), (-6, -166), (8, -164), (20, -152), (14, -154), (-2, -156), (-13, -150)], hair, .5, .2, 2.) if not hat else 0
        for e in (-4, 9): b.dot(e, -143, 2.3); b.line([(e - 4, -151 + (2 if mood == 'cross' and e < 0 else 0)), (e + 4, -151 + (-2 if mood == 'cross' and e < 0 else 2 if mood == 'cross' else 0))], 1.9)
        b.line([(4, -142), (9, -134), (4, -133)], 1.7); b.ell(3, -126, 4.5, 1. + 4 * talk, 'red', .4, line=1.5) if talk > .05 else b.line([(-3, -127 + (2 if mood == 'cross' else 0)), (3, -126), (9, -127 + (2 if mood == 'cross' else -1))], 1.8)
        if beard: L = 46 if beard == 'long' else 22; b.fill([(-18, -138), (-16, -124), (-9, -112 + L * .4), (2, -122 + L), (12, -112 + L * .4), (18, -126), (19, -138), (10, -130), (3, -133), (-6, -130)], 'white' if beard == 'long' else hair, .16, .5, 2.); b.line([(-6, -124), (2, -120 + L * .6)], 1.3); b.line([(8, -124), (4, -122 + L * .6)], 1.3)
        if hat == 'beret': b.fill([(-24, -152), (-22, -166), (0, -174), (24, -166), (23, -152), (0, -156)], 'ink', .3, line=2.2)
        if hat == 'top': b.fill([(-15, -156), (-16, -192), (16, -192), (15, -156)], 'grey', .7, .5, 2.2, smooth=False); b.fill([(-27, -156), (27, -156), (24, -151), (-24, -151)], 'grey', .7, .1, 2.)
        if hat == 'straw': b.fill([(-34, -154), (0, -160), (34, -154), (0, -149)], 'yellow', .2, .1, 2.); b.fill([(-15, -156), (-12, -172), (12, -172), (15, -156)], 'yellow', .2, .4, 2.)
        if hat == 'trilby': b.fill([(-28, -155), (0, -160), (28, -152), (0, -149)], 'brown', .4, .1, 2.); b.fill([(-16, -156), (-14, -174), (0, -170), (14, -174), (16, -156)], 'brown', .4, .4, 2.)
        ax, ay = arm or (14, 48); b.limb([(17, -108), (22 + ax * .45, -108 + ay * .6 + 8), (20 + ax, -110 + ay)], 10, coat, .30); b.ell(20 + ax, -110 + ay, 6.5, c='skin', line=2.)
def label(b, x, y, en, zh=None, z=46, c='ink', a=1., rot=0., halo=0.): b.text(en, x, y, z, c, 'it', a, rot=rot, halo=halo); zh and b.text(zh, x, y + z * .95, z * .72, c, 'zh', a, halo=halo)
def ribbon(b, x, y, w, en, zh=None, z=62):
    h = z * 1.35 if not zh else z * 2.1; b.fill([(x - w / 2 - 54, y - h / 2 + 20), (x - w / 2 + 30, y - h / 2 + 20), (x - w / 2 + 30, y + h / 2 + 20), (x - w / 2 - 54, y + h / 2 + 20), (x - w / 2 - 24, y + 20)], 'pink', .5, .5, 2.4, smooth=False); b.fill([(x + w / 2 + 54, y - h / 2 + 20), (x + w / 2 - 30, y - h / 2 + 20), (x + w / 2 - 30, y + h / 2 + 20), (x + w / 2 + 54, y + h / 2 + 20), (x + w / 2 + 24, y + 20)], 'pink', .5, .5, 2.4, smooth=False)
    b.fill([(x - w / 2, y - h / 2), (x + w / 2, y - h / 2), (x + w / 2, y + h / 2), (x - w / 2, y + h / 2)], 'white', line=2.8, smooth=False); b.text(en, x, y + (z * .32 if not zh else -z * .08), z, 'ink', 'sc'); zh and b.text(zh, x, y + z * .78, z * .72, 'red', 'zh')
def tissot(b, m, a=1., r=7., lons=range(-150, 180, 30), lats=(-45, -30, 0, 30, 45, 60, 71), c='red', lim=None):
    """Circles that are all the same size on the ball: what happens to them is what the map does."""
    q = np.linspace(0, 2 * pi, 33)[:-1]
    for la in lats:
        for lo in lons:
            p0, l0 = rad(la), rad(lo); d = rad(r); p = np.arcsin(np.clip(sin(p0) * cos(d) + cos(p0) * sin(d) * np.cos(q), -1, 1)); l = l0 + np.arctan2(np.sin(q) * sin(d) * cos(p0), cos(d) - sin(p0) * np.sin(p)); x, y, z = m.xy(np.clip(l, -pi, pi), p, np.full_like(l, l0), np.full_like(l, p0)); P = np.stack([x, y], 1); b.ink.drawPath(b.path(P, True, False), skia.Paint(AntiAlias=True, Color=skia.Color(*RGB[c], int(80 * a)))); b.line(P, 2.6, c, a, False, True)
def track(m, a, b_, n=80, great=False):
    """The way from a to b: with one compass bearing, or the shortest one over the ball."""
    if great: v = lambda q: np.array([cos(rad(q[1])) * cos(rad(q[0])), cos(rad(q[1])) * sin(rad(q[0])), sin(rad(q[1]))]); A, B = v(a), v(b_); w = math.acos(A @ B); u = np.linspace(0, 1, n)[:, None]; V = (np.sin((1 - u) * w) * A + np.sin(u * w) * B) / sin(w); lo, la = np.arctan2(V[:, 1], V[:, 0]), np.arcsin(V[:, 2])
    else: f = lambda p: np.log(np.tan(pi / 4 + np.radians(p) / 2)); u = np.linspace(0, 1, n); la = 2 * np.arctan(np.exp(lerp(f(a[1]), f(b_[1]), u))) - pi / 2; lo = np.radians(lerp(a[0], b_[0], u))
    x, y, z = m.xy(lo, la); return np.stack([x, y], 1)
def dashes(b, P, u=1., w=5., c='red', on=5, off=3): n = int(len(P) * u); [b.line(P[i:min(i + on, n)], w, c, 1., False) for i in range(0, n - 1, on + off) if min(i + on, n) - i > 1]
def dress(b, s, t, x=205, y=690, R=112, **k): rose(b, x, y, R, t, s.talk(t), **k)
# ---------------------------------------------------------------- the shots
SCENES = {}
def shot(f): SCENES[f.__name__] = f; return f
@shot
def hook(s, t, b):
    frame_(b); c = [s.c(i) for i in range(3)]; u1, u2 = ss(c[1] - .1, c[1] + .8, t), ss(s.w(1, 'and') - .1, s.w(1, 'and') + .9, t); f = mix(mix(merc, peters, u1), robin, u2); k = lerp(lerp(225, 292, u1), 268, u2); b.maps = [Place(f, CX, CY, k)]; mood = 'up' if t < c[1] else 'ok'; dress(b, s, t, look=(.8, -.4) if t < c[2] else (0, 0), mood=mood)
    u = ss(c[2] + .2, c[2] + 1.2, t); monster(b, 1470, lerp(1010, 800, u), .72, t, 'ok' if t < s.c(2, 1) else 'shock', sign='?' if t > c[2] + .9 else None, d=-1, look=-.3) if u > 0 else 0
@shot
def title(s, t, b):
    frame_(b); u = ss(0, 4.4, t); b.maps = [Place(globe(-70 + 26 * u, 14, 1.4), 430, 480, 236), Place(globe(100 + 26 * u, 14, 1.4), 1490, 480, 236)]; b.ring(430, 480, 346, w=2.4); b.ring(1490, 480, 346, w=2.4); a = ss(.2, .8, t)
    b.fill([(560, 330), (700, 268), (960, 288), (1220, 268), (1360, 330), (1382, 500), (1340, 650), (1200, 704), (960, 684), (720, 704), (580, 650), (538, 500)], 'white', line=4); b.fill([(590, 350), (720, 300), (960, 318), (1200, 300), (1330, 350), (1350, 500), (1312, 632), (1190, 674), (960, 656), (730, 674), (608, 632), (570, 500)], 'paper', .0, line=1.8)
    b.text('Every Map', 960, 430, 116, 'ink', 'sc', a); b.text('Is Lying', 960, 535, 116, 'red', 'sc', ss(.7, 1.2, t)); b.text('每张地图都在撒谎', 960, 628, 62, 'ink', 'zh', ss(1.2, 1.7, t)); rose(b, 960, 205, 78, t, look=(sin(t), .4)); monster(b, 1120, 850, .62, t, look=.4); ship(b, lerp(500, 760, u), 830, .95, t)
def fruit(b, x, y, r, t, mood='ok'):
    for e in (-1, 1): b.ell(x + e * r * .3, y - r * .1, r * .085, r * .10, 'white', line=2.4); b.dot(x + e * r * .3, y - r * .08, r * .035); b.line([(x + e * r * .42, y - r * (.26 if mood == 'cross' else .30)), (x + e * r * .18, y - r * (.20 if mood == 'cross' else .32))], 3.4)
    b.line([(x - r * .16, y + r * .26), (x, y + r * (.20 if mood == 'cross' else .32)), (x + r * .16, y + r * .26)], 3.4)
def peel(b, x, y, r):
    d = .36 * r; k = pi / 4; b.ell(x, y, r, c='orange', line=3.6); b.shade([(x + r * cos(q), y + r * sin(q)) for q in np.linspace(k - 1.75, k + 1.75, 30)] + [(x - d * .707 + r * cos(q), y - d * .707 + r * sin(q)) for q in np.linspace(k + 1.39, k - 1.39, 30)], .42, .2, False); pores(b, x, y, r)
def pores(b, x, y, r): g = r_(4); [b.dot(x + r * q * cos(v), y + r * q * sin(v), 1.8, 'brown', .7) for q, v in zip(np.sqrt(g.random(160)) * .97, g.random(160) * 2 * pi)]
@shot
def orange(s, t, b):
    frame_(b); c = [s.c(i) for i in range(4)]; pe = s.c(0, 1)
    if t < c[1] - .1:
        dress(b, s, t, look=(.9, -.3)); u = ss(pe + 0., pe + 1.9, t); draw_ = s.w(0, 'draw'); spin = lerp(-20, 0, ss(0, pe, t))
        if t < draw_: r = 1.4 * 250; peel(b, CX, CY, r); b.fill([(CX, CY - r), (CX + 30, CY - r - 44), (CX + 86, CY - r - 52), (CX + 60, CY - r - 14)], 'green', .3, .2)
        else: b.sea = 1.5; b.seac = (1., .66, .28); b.maps = [Place(mix(globe(spin, 8, 1.4), gores, u, 3.), lerp(CX, 1072, u), CY, lerp(250, 236, u))]; b.fill([(CX, CY - 350), (CX + 30, CY - 394), (CX + 86, CY - 402), (CX + 60, CY - 364)], 'green', .3, .2) if u < .02 else 0
        return
    if t < c[2] - .1:
        b.sea = 1.5; b.seac = (1., .66, .28); k = s.w(1, 'stretch') - .1; u = ss(k, k + 1.7, t) * (1 + .02 * sin(t * 40) * (1 - ss(k + 1.7, k + 2.2, t)) * (t > k)); dl = s.c(1, 1); b.maps = [Place(mix(gores, plate, min(u, 1)), 1072, CY, 236)]; dress(b, s, t, look=(.9, 0))
        if t > dl: r = 118 + 160 * ss(dl, dl + .7, t); peel(b, CX, CY, r); fruit(b, CX, CY, r, t, 'cross' if t > s.w(1, 'dislikes') else 'ok'); b.fill([(CX, CY - r), (CX + 24, CY - r - 40), (CX + 74, CY - r - 46), (CX + 52, CY - r - 12)], 'green', .3, .2)
        return
    if t < s.c(2, 1) - .1: man(b, 560, 900, 3.7, t, 'ink', 'beret', None, hair='white', arm=(58, 6)); b.maps = [Place(globe(t * 14, 10, 1.), 1000, 480, 200)]; b.line([(1000, 700), (1000, 868)], 8); b.line([(890, 868), (1110, 868)], 8); label(b, 1480, 420, 'Carl Friedrich Gauss', '高斯', 66); b.text('1827', 1480, 590, 88, 'red', 'rm'); rose(b, 1480, 760, 74, t, s.talk(t), (-.8, -.4)); return
    a, z, no = s.c(2, 1), s.w(2, 'sizes') - .5, s.w(2, 'both') - .7
    if t < c[3] - .1:
        L, R_ = Place(merc, 480, 440, 122), Place(peters, 1440, 440, 168); b.maps = [L] + ([R_] if t > z - .3 else []); tissot(b, L, ss(a, a + .4, t), 6, lats=(-45, -30, 0, 30, 45, 60)); t > z - .3 and tissot(b, R_, ss(z, z + .4, t), 6); label(b, 480, 780, 'the shapes', '形状', 56); t > z - .3 and label(b, 1440, 780, 'the sizes', '大小', 56); rose(b, 960, 800, 84, t, s.talk(t), mood='ok', look=(-.8 if t < z else .8 if t < no else 0, -.5), rot=(.18 * sin(t * 11) if t > no else 0)); t > no and label(b, 960, 330, 'or', '二选一', 66, 'red'); return
    u = ss(c[3], c[3] + 2., t); b.maps = [Place(mix(robin, goode, .5 + .5 * sin(t * 1.4)), CX, CY, 236)]; dress(b, s, t, mood='up')
@shot
def mercator(s, t, b):
    frame_(b); c = [s.c(i) for i in range(4)]; e = s.c(0, 1)
    if t < c[1] - .1:
        m = Place(merc, 1230, 470, 176); b.maps = [m]; n = int(ss(.3, 3.4, t) * 18.99); x0, x1, y0, y1 = 1230 - 176 * pi, 1230 + 176 * pi, 160, 806
        for i in range(18):
            if i >= n: X, Y = x0 + (x1 - x0) * (i % 6) / 6, y0 + (y1 - y0) * (i // 6) / 3; paper(b, X - 1, Y - 34, (x1 - x0) / 6 + 2, (y1 - y0) / 3 + 38, 'paper', line=0)
        man(b, 370, 900, 3.5, t, 'violet', 'beret', 'long', arm=(48 + 6 * sin(t * 4), 14 + 5 * cos(t * 5))); label(b, 400, 140, 'Gerard Mercator', '墨卡托，1569', 58)
        if t > e: [ship(b, 900 + i * 230 + (t - e) * 26, 520 + 70 * (i % 2), .72, t + i) for i in range(4)]
        return
    if t < c[2] - .1:
        k = 470; m = Place(merc, 1010 + k * .52, 470 - .375 * k, k); b.maps = [m]; A, B = (-9.3, 38.6), (-43., -22.9); P = track(m, A, B); l, q, o = s.w(1, 'line'), s.w(1, 'angle'), s.w(1, 'compass'); u = ss(l - .3, l + 1.1, t); v = P[:max(int(80 * u), 2)]; b.line(v, 5, 'red', 1., False); b.dot(*P[0], 11, 'red'); label(b, P[0][0] + 100, P[0][1] - 26, 'Lisbon', '里斯本', 46, halo=.7); b.dot(*P[-1], 11, 'red'); label(b, P[-1][0] - 90, P[-1][1] + 18, 'Rio', '里约', 46, halo=.7)
        if t > q - .2: a = ss(q - .2, q + .5, t); x, y = P[0]; an = math.atan2(P[-1][1] - y, P[-1][0] - x); b.line([(x, y), (x, y + 210)], 3, 'ink'); b.line([(x + 130 * cos(w), y + 130 * sin(w)) for w in np.linspace(pi / 2, lerp(pi / 2, an, a), 14)], 4, 'red'); b.text(f'{round(math.degrees(an) - 90)}°', x + 74, y + 150, 58, 'red', 'rm', a, halo=.7)
        go = ss(o, s.e(1) + .1, t); i = int(go * 79); t > o - .3 and ship(b, P[i][0], P[i][1] - 6, .95, t, -1); rose(b, 330, 700, 128, t, s.talk(t), (.7, -.5), 0. if t < o else .06 * sin(t * 9)); return
    if t < c[3] - .1: b.maps = [Place(merc, 1010 + 470 * .52, 470 - .375 * 470, 470)]; b.sea = 1.; rose(b, 960, 470, 250, t, s.talk(t), (0, -.6), mood='sad', tear=max(t - s.e(2) + .3, 0) * .8); return
    u = ss(c[3] + .3, s.e(3) - .2, t); m = Place(mix(plate, merc, u), CX, CY + 20 * (1 - u), 232); b.maps = [m]; tissot(b, m, 1., 6.5); dress(b, s, t, look=(.6, -1)); [b.line([(1822, 700), (1822, 700 - 460 * u)], 6, 'red'), b.line([(1804, 726 - 460 * u), (1822, 696 - 460 * u), (1840, 726 - 460 * u)], 6, 'red', smooth=False)] if u > .1 else 0
GL = None
def greenland_():
    global GL
    if GL is None: GL = outline('Greenland')[0]; GL = GL[::3]
    return GL
@shot
def greenland(s, t, b):
    frame_(b); c = [s.c(i) for i in range(3)]; m = Place(merc, CX, CY, 225)
    if t < c[2] - .2:
        b.maps = [m]; g = s.c(0, 1) + .3; u = ss(g, s.lines[1]['caps'][0]['start'] - s.start - .1, t); lo = lerp(0, 62, ss(.1, .9, u)); la = lerp(0, -66, u); L, P = carry(greenland_(), lo, la, (-42, 72)); x, y, z = m.xy(np.radians(L), np.radians(P)); Q = np.stack([x, y - 26 * abs(sin(t * 7)) * (0 < u < 1)], 1); hi = ss(.8, 1.2, t)
        if u > 0: x, y, z = m.xy(np.radians(greenland_()[:, 0]), np.radians(greenland_()[:, 1])); b.fill(np.stack([x, y], 1), (196, 216, 208), .0, line=2.2, smooth=False, lc='grey')
        if u > 0 or hi > 0: b.fill(Q, 'orange', .22, .3, 4, a=.96 if u > 0 else .5 * hi, smooth=False, lc='red')
        if u > 0: X, Y = Q[:, 0].mean(), Q[:, 1].max(); h = 16 + 12 * (1 - u); f = sin(t * 14) * 9; [b.line([(X + e * 10, Y - 4), (X + e * 10 + f * e, Y + h), (X + e * 10 + f * e + 8, Y + h)], 4) for e in (-1, 1)]
        dress(b, s, t, look=(lerp(.5, .9, u), lerp(-1, 0, u)), mood='up' if t > c[1] - .3 else 'ok'); w = ss(g + .2, g + 1.2, t); monster(b, 640, 700, .42, t, 'ok' if w < .3 else 'shock', look=.8, sign='!' if w > .8 else None); return
    T = ss(c[2] + 1.6, c[2] + 3.4, t); n = int(np.clip((t - c[2] - .3) / .17, 0, 14)); tilt = lerp(-.16, 0., n / 14); x0, y0 = 1060, 250
    b.line([(x0, 150), (x0, 850)], 16); b.line([(x0, 150), (x0, 850)], 10, 'ochre'); b.fill([(x0 - 150, 880), (x0 - 120, 846), (x0 + 120, 846), (x0 + 150, 880)], 'ochre', .4, .1, 3); e = lambda d: (x0 + d * 480 * cos(tilt), y0 + d * 480 * sin(tilt)); b.line([e(-1), e(1)], 18); b.line([e(-1), e(1)], 11, 'ochre'); b.ell(x0, y0, 24, c='yellow', tone=.3)
    for d in (-1, 1): X, Y = e(d); [b.line([(X, Y), (X + q * 210, Y + 390)], 2.4) for q in (-1, 0, 1)]; b.fill([(X - 225, Y + 390), (X + 225, Y + 390), (X + 150, Y + 440), (X - 150, Y + 440)], 'yellow', .35, .1, 3)
    X, Y = e(-1); K = 330; R = outline_africa(); [b.fill(np.stack([X + K * 1.0 * (np.radians(r[:, 0]) - .33) * .7071, Y + 122 - K * 1.4142 * np.sin(np.radians(r[:, 1]))], 1) * [1, 1], 'yellow', .12, .3, 2.6, smooth=False) for r in R]
    X, Y = e(1); q = greenland_(); A = np.stack([K * np.radians(q[:, 0] + 42) * .7071 * .0 + 0, 0 * q[:, 1]], 1); L, P = carry(q, 0, -70, (-42, 72)); A = np.stack([K * np.radians(L + 42) * .7071, -K * 1.4142 * np.sin(np.radians(P))], 1); A -= [A[:, 0].mean(), A[:, 1].max()]
    slots = [(-150, 0), (-50, 0), (50, 0), (150, 0), (-100, -78), (0, -78), (100, -78), (-150, -156), (-50, -156), (50, -156), (150, -156), (-55, -234), (45, -234), (-5, -312)]
    for i in range(n): dx, dy = slots[i]; dr = 40 * (1 - ss(0, .15, t - c[2] - .3 - .17 * (i + 1))); b.fill(A + [X + dx, Y + 388 + dy - dr], 'orange', .2, .3, 2.2, smooth=False)
    label(b, e(-1)[0], e(-1)[1] + 500, 'Africa', '非洲', 48); label(b, e(1)[0], e(1)[1] + 500, f'{n} × Greenland', f'{n} 个格陵兰', 48); rose(b, 215, 560, 104, t, s.talk(t), (.9, 0), mood='up' if t > s.c(2, 1) else 'ok')
_af = None
def outline_africa():
    """Africa's countries joined into one shape, by drawing them and walking round the edge."""
    global _af
    if _af is None:
        k = 20; im = np.zeros((80 * k, 80 * k), 'u1')
        for n, c, R in shapes():
            if c == 'Africa': [cv2.fillPoly(im, [np.round(np.stack([(r[:, 0] + 22) * k, (42 - r[:, 1]) * k], 1)).astype(np.int32)], 255) for r in R]
        im = cv2.morphologyEx(im, cv2.MORPH_CLOSE, np.ones((5, 5), 'u1')); cs, _ = cv2.findContours(im, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE); cs = sorted(cs, key=cv2.contourArea)[::-1][:2]; _af = [np.stack([q[:, 0, 0] / k - 22, 42 - q[:, 0, 1] / k], 1).astype(float) for q in (cv2.approxPolyDP(q, 2., True) for q in cs)]
    return _af
@shot
def equal(s, t, b):
    frame_(b); c = [s.c(i) for i in range(4)]; w0 = c[1]; k = 300
    if t < c[2] - .1:
        u = ss(.2, 2.0, t); wash = ss(w0 + .6, w0 + 1.6, t); bend = (lambda X, Y: (X + .05 * wash * np.sin(t * 2.4 + X * 1.6) * np.maximum(1.2967 - Y, 0) * 1.0, Y + .018 * wash * np.sin(t * 3 + X * 3.) * np.maximum(1.2967 - Y, 0))) if wash > 0 else None; m = Place(mix(merc, peters, u), CX, CY + 6 + 40 * wash, lerp(lerp(225, k, u), 256, wash), bend=bend); b.maps = [m]; b.grat = 1 - wash * .8; b.sea = 1 - .8 * wash
        if u >= 1 and t < w0 + .5: tissot(b, m, ss(2.0, 2.6, t) * (1 - ss(w0, w0 + .5, t)), 6)
        if wash > .02:
            y = m.y - m.k * 1.4142 * sin(rad(66.5)); x0, x1 = CX - 720 * wash, CX + 720 * wash; b.line([(x0, y - 8), (CX, y + 4), (x1, y - 8)], 4.4); lab = ss(w0 + 2, w0 + 2.5, t)
            for x in (560, 640, 780, 860, 1010, 1130, 1220, 1340, 1430, 1540, 1640): b.fill([(x - 7, y - 24), (x + 7, y - 24), (x + 6, y + 24), (x, y + 6), (x - 6, y + 24)], 'ochre', .2, .5, 2., a=wash) if abs(x - CX) < 720 * wash else 0
            for i in range(9): q = (t * .9 + i * .37) % 1; x = 700 + i * 90; yy = 620 + 90 * sin(i * 2.) + 230 * q * q; b.fill([(x, yy - 14), (x + 6, yy), (x, yy + 7), (x - 6, yy)], 'blue', line=1.8, a=wash)
        dress(b, s, t, look=(.8, -.5), mood='up' if t > w0 else 'ok'); return
    a1, a2, a3 = c[2] + .2, s.w(2, 'fold') - .1, s.c(2, 1); u1, u2, u3 = ss(c[2] - .1, c[2] + 1., t), ss(a2, a2 + 1.3, t), ss(a3, a3 + 1.4, t); f = mix(mix(mix(peters, robin, u1), heart, u2), goode, u3); m = Place(f, CX - 5 * u3, CY + 46 * (1 - u1) + 26 * u2 * (1 - u3), lerp(lerp(lerp(256, 262, u1), 206, u2), 236, u3)); b.maps = [m]; dress(b, s, t, look=(.8, 0), mood='ok' if t < c[3] else 'up')
    if u2 > .9 and u3 < .05: pass
    if u3 > .6:         # the cut goes through somebody's home
        v = ss(.6, 1, u3); y = 730; gx = CX + 236 * rad(-20) ; pull = 60 * v
        with b.at(gx - 110 - 26 * v, y, .62): monster(b, 170, 0, 1., t, part='tail')
        monster(b, gx + 118 + 30 * v, y, .62, t, 'cross' if t > c[3] - .4 else 'shock', part='head', look=-1., sign='!!' if t > s.e(3) - .2 else None)
def plane(b, x, y, k, an, t):
    with b.at(x, y, k, rot=an): b.fill([(-46, -6), (30, -9), (48, 0), (30, 9), (-46, 6)], 'white', .2, .0, 2.4); b.fill([(4, -6), (-16, -52), (-28, -52), (-12, -5)], 'red', .3, .3, 2.4, smooth=False); b.fill([(4, 6), (-16, 52), (-28, 52), (-12, 5)], 'red', .3, .3, 2.4, smooth=False); b.fill([(-36, -4), (-52, -20), (-58, -20), (-50, 0), (-58, 20), (-52, 20), (-36, 4)], 'red', .3, .3, 2., smooth=False)
@shot
def flight(s, t, b):
    frame_(b); c = [s.c(i) for i in range(2)]; A, B = (-.45, 51.47), (-118.4, 33.94); mid = (-60, 62); u = ss(c[1] - .1, c[1] + 2.2, t); k0 = 380
    m = Place(mix(merc, globe(-61, 61.5, 1.35), u), lerp(1080 + 380 * 1.02, 1080, u), lerp(480 + 380 * .30, 480, u), lerp(k0, 296, u)); b.maps = [m]; P = track(m, A, B, 90, True); R = track(m, A, B, 90); g = ss(1., c[1] + 1., t); t < c[1] and dashes(b, R, 1, 3, 'ink', 2, 3); dashes(b, P, 1., 6)
    for q, n, z, dx, dy in ((A, 'London', '伦敦', 70, -20), (B, 'Los Angeles', '洛杉矶', -20, 62)): x, y, _ = m.deg(*q); b.dot(x, y, 12, 'red'); label(b, x + dx, y + dy, n, z, 46, halo=.75)
    i = int(np.clip(g, 0, .985) * 89); p, q = P[i], P[min(i + 1, 89)]; plane(b, *p, 1.05, math.atan2(q[1] - p[1], q[0] - p[0]), t); over = s.c(0, 1); x, y, _ = m.deg(-42, 66); t > over and u < .1 and b.ring(x, y, 96, 130, 5, 'red'); dress(b, s, t, look=(.8, -.6), mood='up' if t < c[1] else 'ok')
@shot
def up(s, t, b):
    frame_(b); c = [s.c(i) for i in range(3)]; e = s.w(0, 'east') - .4; u1, u2 = ss(e, e + 1.5, t), ss(c[1] + .2, c[1] + 1.8, t); rot = -(-pi / 2 * u1 - pi / 2 * u2); k = lerp(268, 176, hop(ss(e, c[1] + 1.8, t) * .5) if t < c[1] else 1) if False else lerp(lerp(268, 152, u1), 268, u2); b.maps = [Place(robin, CX, CY, k, rot=rot)]
    tx = [('N', '北'), ('E', '东'), ('S', '南')][0 if u1 < .5 else 1 if u2 < .5 else 2]; b.fill([(1660, 90), (1800, 90), (1800, 250), (1660, 250)], 'white', line=2.6, smooth=False); b.text(tx[0], 1700, 208, 96, 'red', 'sc'); b.text(tx[1], 1762, 204, 56, 'ink', 'zh'); b.line([(1730, 86), (1730, 74)], 3)
    rose(b, 215, 640, 124, t, s.talk(t), (.7, -.4), rot=-rot, mood='cross' if t > s.c(2, 1) else 'ok'); v = ss(c[1] + .4, c[1] + 1.8, t)
    if t > c[1]: q = pi * v; X, Y = 1400, 770; monster(b, X, lerp(770, 236, 0), .56, t, 'shock' if v < 1 else 'cross', look=-.4) if v <= 0 else None
    if t > c[1] + 1.6: 
        with b.at(1530, 420, 1, rot=pi): monster(b, 0, 0, .56, t, 'cross', look=.4)
def village(b, x, y, k, on=1.):
    for i, (dx, dy, c) in enumerate(((-54, 0, 'white'), (0, 10, 'pink'), (52, 2, 'white'))): b.fill([(x + (dx - 22) * k, y + dy * k), (x + (dx - 22) * k, y + (dy - 30) * k), (x + (dx + 22) * k, y + (dy - 30) * k), (x + (dx + 22) * k, y + dy * k)], c, .1, .5, 2.4, a=on, smooth=False); b.fill([(x + (dx - 27) * k, y + (dy - 29) * k), (x + dx * k, y + (dy - 54) * k), (x + (dx + 27) * k, y + (dy - 29) * k)], 'red', .35, .2, 2.4, a=on, smooth=False)
def country(b, x, y, w, h, name=1., rival=False, z=1.):
    """A road map of some hills, with one village too many."""
    paper(b, x, y, w, h, 'white' if not rival else 'paper', line=3.4); g = r_(12); X = lambda u: x + w * u; Y = lambda v: y + h * v
    for i in range(26):
        u, v = g.uniform(.06, .94), g.uniform(.10, .92)
        if abs(v - (.62 - .25 * (u - .5))) > .10 and abs(u - .54) > .09 and not (.40 < u < .75 and .25 < v < .60): q = 26 * z; b.line([(X(u) - q, Y(v) + q * .5), (X(u) - q * .3, Y(v) - q * .5), (X(u) + q * .2, Y(v) - q * .4), (X(u) + q, Y(v) + q * .5)], 2.2); b.shade([(X(u) + q * .1, Y(v) - q * .45), (X(u) + q, Y(v) + q * .5), (X(u) + q * .3, Y(v) + q * .5)], .5, .3)
    river = [(X(.02), Y(.22)), (X(.20), Y(.30)), (X(.34), Y(.72)), (X(.52), Y(.84)), (X(.80), Y(.78)), (X(.98), Y(.94))]; b.line(river, 12 * z, 'blue'); R1 = [(X(.02), Y(.72)), (X(.30), Y(.62)), (X(.54), Y(.56)), (X(.78), Y(.40)), (X(.98), Y(.36))]; R2 = [(X(.50), Y(.03)), (X(.55), Y(.30)), (X(.54), Y(.56)), (X(.60), Y(.80)), (X(.58), Y(.97))]
    for R in (R1, R2): b.line(R, 11 * z); b.line(R, 6 * z, 'white')
    b.dot(X(.59), Y(.80), 10 * z); b.text('Roscoe', X(.62), Y(.80) + 14 * z, 42 * z, an='l', f='it'); b.ell(X(.543), Y(.545), 11 * z, c='red', line=2.6) if name > 0 else 0; name > 0 and b.text('Agloe'[:max(1, round(5 * name))], X(.575), Y(.50), 54 * z, 'red', 'it', an='l')
@shot
def agloe(s, t, b):
    frame_(b); c = [s.c(i) for i in range(5)]
    if t < c[1] - .1:
        n = s.w(0, 'invented') if True else 0; country(b, 520, 130, 1000, 700, ss(n, n + 1.6, t) if t > n else 0.); p = (520 + 1000 * lerp(.575, .72, ss(n, n + 1.6, t)), 130 + 350); man(b, 330, 900, 3.0, t, 'brown', 'trilby', None, arm=(60, -6) if t > n else (30, 30)); man(b, 1690, 900, 3.0, t, 'green', 'trilby', 'short', d=-1, arm=(50, 10) if t > n - 1 else (20, 40)); return
    if t < c[2] - .1:
        b.clip(); z = ss(c[1], c[1] + 1., t); country(b, lerp(520, 200, z), lerp(130, 20, z), lerp(1000, 1500, z), lerp(700, 1000, z), 1., z=lerp(1, 1.4, z)); x, y = 200 + 1500 * .543, 20 + 1000 * .545; sn = s.c(1, 1); T = ss(c[1] + .8, c[1] + 1.2, t)
        if T > 0:       # a mousetrap on a map
            b.ring(x, y, 170 * T, 104 * T, 20); b.ring(x, y, 170 * T, 104 * T, 13, 'grey'); [b.fill([(x + 170 * T * cos(q - .09), y + 104 * T * sin(q - .09)), (x + 158 * T * cos(q), y + 104 * T * sin(q) - 46 * T), (x + 170 * T * cos(q + .09), y + 104 * T * sin(q + .09))], 'grey', .3, .5, 2.2, smooth=False) for q in np.linspace(0, 2 * pi, 19)[:-1]]; [b.ring(x + 196 + i * 34, y + 60 + i * 13, 19, 12, 5) for i in range(7)]
        rose(b, 215, 700, 104, t, s.talk(t), (.8, -.2), mood='cross' if t > sn else 'up'); return
    if t < c[3] - .1:
        b.clip(); u = ss(c[2] - .1, c[2] + .4, t); g = s.w(2, 'got') - .15; country(b, 200, 20, 1500, 1000, 1., True, 1.4); b.fill([(210, 700), (640, 700), (640, 850), (210, 850)], 'white', line=3, smooth=False); label(b, 425, 770, 'a rival’s map', '对手的地图', 50); x, y = 200 + 1500 * .61, 20 + 1000 * .505; q = lerp(700, 0, ss(c[2] + .1, c[2] + 1.0, t)); b.line([(x + 150 + q, y + 150), (x + 300 + q, y + 300)], 30); b.line([(x + 150 + q, y + 150), (x + 300 + q, y + 300)], 20, 'brown'); b.ring(x + q, y - 10, 205, w=20); b.ring(x + q, y - 10, 205, w=11, c='yellow')
        if t > g: b.fill([(x - 610 + 60 * cos(v * 2 * pi / 24) * 0 + (205 if v % 2 else 150) * cos(v * pi / 12) * 1.25, 330 + (150 if v % 2 else 108) * sin(v * pi / 12)) for v in range(24)], 'yellow', line=3.4, smooth=False); label(b, x - 610, 336, 'Got you!', '抓到了！', 58, 'red')
        return
    sh = s.c(3, 1)
    if t < sh - .1: country(b, 610, 150, 700, 520, 1., True, .8); man(b, 420, 900, 3.2, t, 'violet', 'top', 'short', arm=(56, -20 + 8 * sin(t * 5)), talk=s.talk(t), mood='cross'); man(b, 1540, 900, 3.2, t, 'brown', 'trilby', None, d=-1, arm=(26, 26), mood='cross'); return
    y = 800; b.ground([(75, 560), (400, 430), (760, 540), (1200, 420), (1560, 520), (1845, 440)], 899, 'green', .30, .3, 2.); b.ground([(75, y), (500, y - 30), (1000, y - 6), (1500, y - 36), (1845, y - 10)], 899, 'green', .10, .1, 2.6); b.fill([(700, 897), (1190, y + 8), (1290, y + 8), (1240, 897)], 'paper', .1, .1, 2.4, smooth=False);
    X = 1240; b.fill([(X - 330, y + 10), (X - 330, y - 290), (X + 330, y - 290), (X + 330, y + 10)], 'white', .06, .0, 3.4, smooth=False); b.fill([(X - 370, y - 286), (X - 250, y - 420), (X + 250, y - 420), (X + 370, y - 286)], 'red', .4, .5, 3.4, smooth=False); b.fill([(X - 310, y - 276), (X + 310, y - 276), (X + 310, y - 196), (X - 310, y - 196)], 'yellow', line=3, smooth=False); a = ss(sh + .8, sh + 1.4, t); b.text('Agloe General Store', X, y - 220, 62, 'ink', 'sc'); b.fill([(X - 60, y + 10), (X - 60, y - 160), (X + 60, y - 160), (X + 60, y + 10)], 'brown', .35, .5, 3, smooth=False)
    for d in (-1, 1): paper(b, X + d * 190 - 80, y - 160, 160, 110, 'blue', .15); b.line([(X + d * 190, y - 160), (X + d * 190, y - 50)], 3); b.line([(X + d * 190 - 80, y - 105), (X + d * 190 + 80, y - 105)], 3)
    b.text('阿格罗杂货店', X, y - 330, 50, 'white', 'zh'); b.line([(560, y + 40), (560, y - 250)], 11); b.line([(560, y + 40), (560, y - 250)], 6, 'ochre'); b.fill([(450, y - 260), (690, y - 260), (730, y - 220), (690, y - 180), (450, y - 180)], 'white', line=3, smooth=False); b.text('Agloe', 575, y - 200, 58, 'red', 'it')
    if t < c[4] - .2: man(b, lerp(120, 800, ss(sh - .2, sh + 2.2, t)), 880, 1.7, t, 'violet', 'top', 'short', arm=(30, -30 if t > sh + 2.4 else 30), mood='ok')
    else: o = c[4]; man(b, 800, 880, 1.7, t, 'violet', 'top', 'short', arm=(20, 20)); man(b, 1080, 880, 1.7, t, 'white', None, None, d=-1, arm=(44, 6), apron=True, talk=s.talk(t)); country(b, 890, 640, 150, 110, 0., z=.16); b.dot(972, 700, 5, 'red'); rose(b, 215, 230, 96, t, s.talk(t), (.8, .6), mood='up' if t > s.e(4) else 'ok')
@shot
def mile(s, t, b):
    frame_(b); c = [s.c(i) for i in range(3)]; y = 790
    def land(dark=0.):
        b.ground([(75, 600), (420, 470), (800, 580), (1250, 460), (1600, 560), (1845, 480)], 899, 'green', .22 + .3 * dark, .3, 2.4); b.ground([(75, y - 40), (600, y - 70), (1200, y - 30), (1845, y - 70)], 899, 'yellow', .10 + .45 * dark, .08, 2.4); [b.line([(100 + i * 95, 900), (150 + i * 95 * .9, y - 30)], 1.8) for i in range(19)]
    if t < c[1] - .1:
        k = s.c(0, 1)
        if t < k - .1: u = ss(.2, 2.6, t); q = t * .9; b.maps = [Place(mix(goode, robin, .5 + .5 * cos(q * 2)), CX, CY, 236)]; dress(b, s, t, look=(.7, -.6), mood='up'); return
        land(); man(b, 330, 900, 3.1, t, 'ink', None, None, hair='brown', arm=(52, 0)); label(b, 420, 150, 'Lewis Carroll', '刘易斯 卡罗尔', 58); u = ss(k + 1.2, s.e(0) - .2, t); x0, w = 640, lerp(90, 1140, u); b.fill([(x0, 520), (x0 + w, 520 - 60 * u), (x0 + w, 820 - 40 * u), (x0, 850)], 'white', line=3.4, smooth=False); [b.line([(x0 + w * v, 520 - 60 * u * v), (x0 + w * v, 850 - 70 * u * v)], 1.4) for v in np.linspace(0, 1, 9)]; b.line([(x0 + 10, 660), (x0 + w * .5, 560), (x0 + w - 6, 640)], 4); b.line([(x0 + w * .3, 850 - 20 * u), (x0 + w * .45, 640), (x0 + w * .4, 520 - 25 * u)], 9, 'blue'); u > .6 and (village(b, x0 + w * .66, 700, 1.1), b.text('1 mile : 1 mile', x0 + w * .52, 800 - 30 * u, 52, 'red', 'it')); b.fill([(x0 + w - 24, 505 - 60 * u), (x0 + w + 24, 505 - 60 * u), (x0 + w + 24, 835 - 40 * u), (x0 + w - 24, 835 - 40 * u)], 'ochre', .4, .5, 3, smooth=False); return
    b.clip()
    if t < c[2] - .1:
        sh = s.c(1, 1); u = ss(sh, sh + 2.0, t); b.ell(1480, 210, 84, c='yellow', line=3.4); [b.line([(1480 + 104 * cos(v), 210 + 104 * sin(v)), (1480 + (150 if i % 2 else 134) * cos(v), 210 + (150 if i % 2 else 134) * sin(v))], 4) for i, v in enumerate(np.linspace(0, 2 * pi, 21)[:-1] + t * .1)]; land(.9 * u)
        if u > 0: e = lerp(66, 1854, u); b.fill([(66, 66), (e, 66), (e, 330), (66, 380)], 'white', .25, .1, 3.4, smooth=False); [b.line([(66 + (e - 66) * v, 66), (66 + (e - 66) * v, 376 - 46 * v)], 1.5) for v in np.linspace(0, 1, 13)]; b.line([(80, 240), (lerp(66, e, .4), 160), (e - 10, 250)], 4); u > .5 and village(b, lerp(66, e, .6), 250, .9); b.fill([(e - 22, 50), (e + 22, 50), (e + 22, 350), (e - 22, 350)], 'ochre', .4, .5, 3, smooth=False)
        for i, (x, h) in enumerate(((420, 'straw'), (700, None), (980, 'straw'), (1250, 'straw'))): up_ = -58 - 12 * abs(sin(t * 6 + i)); man(b, x, 896, 2.1, t + i, ('blue', 'brown', 'green', 'violet')[i], h, (None, 'short', 'long', None)[i], arm=(18, up_), mood='cross', talk=.5 + .5 * sin(t * 9 + i) if t < s.w(1, 'objected') + 1.2 else 0); X, Y = x + 2.1 * 38, 896 + 2.1 * (-110 + up_); b.line([(X, Y + 130), (X, Y - 110)], 8); [b.line([(X + d * 22, Y - 170), (X + d * 22, Y - 118), (X, Y - 106)], 5, smooth=False) for d in (-1, 0, 1)]
        return
    b.ell(1480, 210, 84, c='yellow', line=3.4); [b.line([(1480 + 104 * cos(v), 210 + 104 * sin(v)), (1480 + (150 if i % 2 else 134) * cos(v), 210 + (150 if i % 2 else 134) * sin(v))], 4) for i, v in enumerate(np.linspace(0, 2 * pi, 21)[:-1] + t * .1)]; land(); village(b, 1420, 640, 1.5); b.line([(660, 900), (820, 760), (1100, 700), (1400, 660)], 26); b.line([(660, 900), (820, 760), (1100, 700), (1400, 660)], 20, 'paper'); X = 900; b.fill([(X - 170, 380), (X + 170, 380), (X + 170, 520), (X - 170, 520)], 'white', line=3.4, smooth=False); b.line([(X, 520), (X, 850)], 14); b.line([(X, 520), (X, 850)], 8, 'ochre'); label(b, X, 446, 'You are here', '你在这里', 50, 'red'); man(b, 560, 900, 2.6, t, 'brown', 'straw', None, arm=(40, -20)); rose(b, 215, 230, 96, t, s.talk(t), (.7, .7), mood='ok')
@shot
def end(s, t, b):
    frame_(b); c = [s.c(i) for i in range(4)]
    if t < c[1] - .1:
        q = s.c(0, 1); b.maps = [Place(globe(t * 12 - 40, 18, 1.4), CX, CY, 262)]; b.ring(CX, CY, 385, w=2.4); dress(b, s, t, look=(.8, -.3)); a = ss(q + 1.6, q + 2.1, t); a > 0 and b.text('?', CX, CY + 170, 520, 'red', 'rm', a); return
    if t < c[2] - .1:
        on = [c[1] - .1, s.w(1, 'this', 1) - .1, s.c(1, 1) - .1]; xs = (380, 960, 1540); W_ = 500
        for i, x in enumerate(xs):
            if t > on[i]: u = ss(on[i], on[i] + .35, t); paper(b, x - W_ / 2, 230 + 60 * (1 - u), W_, 420, 'white', line=3.4)
        L = []; m1, m2 = Place(merc, xs[0], 432, 77), Place(peters, xs[1], 440, 108); t > on[0] and L.append(m1); t > on[1] and L.append(m2); b.maps = L
        for i, x in enumerate(xs[:2]):       # the maps lie on the sheets: leave a hole in the paper
            if t > on[i]: [q.drawRect(skia.Rect.MakeLTRB(x - (77 * pi, 108 * pi * .7071)[i], (432 - 77 * 1.886, 440 - 108 * 1.4142)[i], x + (77 * pi, 108 * pi * .7071)[i], (432 + 77 * 1.80, 440 + 108 * 1.4142)[i]), skia.Paint(BlendMode=skia.BlendMode.kClear)) for q in (b.wash,)]
        if t > on[0]: P = track(m1, (-43, -22.9), (-9.3, 38.6)); b.line(P, 5, 'red', 1, False); ship(b, *P[int(ss(on[0], on[1], t) * 79)], .5, t); label(b, xs[0], 730, 'to Lisbon', '去里斯本', 50)
        if t > on[1]:
            for lo, la in ((-60, -5), (-70, 0), (20, 0), (25, -4), (100, 60), (60, 60), (-100, 55), (-120, 55), (110, 0), (30, 62)): x, y, _ = m2.deg(lo, la); b.fill([(x - 9, y + 6), (x, y - 20), (x + 9, y + 6)], 'green', .5, .3, 2., smooth=False)
            label(b, xs[1], 730, 'to count forests', '数森林', 50)
        if t > on[2]: x = xs[2]; b.line([(x - 200, 600), (x - 120, 500), (x + 10, 540), (x + 60, 400), (x + 150, 330)], 7, 'ink', .8); dashes(b, np.array([(lerp(x - 200, x + 150, v), 600 - 270 * v + 50 * sin(v * 7)) for v in np.linspace(0, 1, 60)]), 1, 5, 'red', 3, 2); village(b, x + 130, 320, 1.); [b.fill([(x - 90 + q * 50 - 15, 440 - q * 30), (x - 90 + q * 50, 390 - q * 30), (x - 90 + q * 50 + 15, 440 - q * 30)], 'green', .4, .3, 2.4) for q in range(3)]; b.text('X', x + 196, 336, 60, 'red', 'it'); label(b, x, 730, 'home', '家', 50)
        rose(b, 960, 150, 52, t, s.talk(t), ((-.9, 0, .9)[sum(t > o for o in on) - 1] if t > on[0] else 0, -.6)); return
    u = ss(c[3] + .5, c[3] + 1.4, t); m = Place(robin, CX - 60, CY, 252); b.maps = [m]; b.nz = t > c[3] + .55; X, Y, _ = m.deg(172, -42); w = ss(s.e(2) + .1, s.e(2) + .9, t); kx = lerp(1960, X + 62, w); dress(b, s, t, look=(.9, .3 if t > s.e(2) else 0), mood='ok' if t < s.e(2) + .7 else 'sad' if t > s.e(2) + .7 else 'up')
    if w > 0: kiwi(b, kx, Y + 172, 1.05, t, 'New Zealand', '新西兰', t > c[3] + 1.0, w < 1)
    if t > c[3] + .55: b.ring(X, Y, 56 + 6 * sin(t * 5), w=4.4, c='red', a=1 - ss(c[3] + 1.6, c[3] + 2.4, t) * .0)
    monster(b, 560, 800, .34, t, 'ok' if w < .5 else 'shock' if t < c[3] else 'ok', look=.8)
def kiwi(b, x, y, k, t, en, zh, happy, walk):
    with b.at(x, y - (4 * abs(sin(t * 9)) if walk else 0), k):
        f = 7 * sin(t * 9) if walk else 0; b.line([(-8, -8), (-10 + f, 24), (-20 + f, 26)], 4); b.line([(10, -8), (10 - f, 24), (0 - f, 26)], 4); b.fill([(-28, -20), (-22, -48), (4, -58), (34, -44), (44, -16), (28, 0), (-8, 2)], 'brown', .5, .32, 2.8); b.ell(-34, -54, 16, 14, 'brown', .4, .3, 2.6); b.line([(-48, -52), (-72, -38), (-88, -24)], 5); b.ell(-38, -58, 4.6, c='white', line=1.6); b.dot(-39, -58, 2.2); [b.line([(-10 + v * 10, -40 + 8 * (v % 2)), (-6 + v * 10, -26 + 8 * (v % 2))], 1.6) for v in range(5)]; happy or b.line([(-44, -68), (-32, -64)], 2.6)
        b.line([(30, -30), (40, -128)], 6); b.line([(30, -30), (40, -128)], 3, 'ochre'); b.fill([(-62, -216), (152, -222), (154, -126), (-60, -122)], 'white', line=3, smooth=False); b.text(en, 46, -176, 38, 'ink' if happy else 'red', 'it'); b.text(zh, 46, -138, 30, 'ink', 'zh')
@shot
def credit(s, t, b):
    frame_(b); b.nz = True; b.maps = [Place(heart, CX - 120, CY + 50, 204)]; monster(b, 1590, 850, .5, t, 'ok', d=-1, look=0.); kiwi(b, 420, 850, .9, t, 'Thank you', '谢谢', True, False); ribbon(b, CX - 120, 330, 760, 'Uio  &  Claude', None, 92); rose(b, CX - 120, 700, 104, t, s.talk(t), mood='ok')
