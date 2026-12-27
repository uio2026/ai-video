"""Who and what is painted: people, animals, trees, water. Everything stands on (0, 0) of its own small sheet and looks to the right."""
from ink import *
def rnd(*a): return np.random.default_rng([abs(int(x)) % 99991 for x in a])
def butterfly(s, x, y, t, k=1., rot=0., rest=0., show=1., speed=1.):
    """The only colour in the film. rest folds the wings slowly."""
    f = abs(math.cos(t * 11 * speed)) if rest < .5 else .55 + .45 * math.sin(t * 1.6)
    with s.at((x, y), k, rot):
        for sd in (-1, 1):
            w = .22 + .78 * f
            s.dot(sd * 21 * w, -13, 25 * w + 3, 1.05 * show, ry=19, rot=sd * -.45, hue=1., wet=.22, dry=.12); s.dot(sd * 15 * w, 11, 17 * w + 2, .92 * show, ry=14, rot=sd * .55, hue=1., wet=.25)
            s.stroke([(sd * 3, -8), (sd * 26 * w, -26), (sd * 43 * w, -21), (sd * 34 * w, -3)], [1.2, 2.6, 2.4, .8], 1.0 * show, wet=.1); s.dot(sd * 31 * w, -16, 3.2 * w + .8, .9 * show); s.stroke([(sd * 1, -13), (sd * 5, -27), (sd * 11, -34)], [1, .8], .9 * show, wet=0)
        s.stroke([(0, -14), (0, 2), (0, 17)], [2.4, 3.2, 1.2], 1.4 * show, wet=.1)
def head(s, x, y, t, who='z', tilt=0., eyes=1., talk=0., look=0., old=0., brow=0.):
    with s.at((x, y), 1., tilt):
        s.dot(0, 0, 25, .035, ry=30, cover=.99, wet=.1); a = np.linspace(-2.5, 2.45, 26); s.stroke(np.c_[np.sin(a) * 25, -np.cos(a) * 30 + 0], [1.4, 1.2, 1.7, 2.1, 1.3], .85, wet=.08)
        if who == 'h':      # a scholar's cap, very straight
            s.ribbon([(-27, -15), (0, -21), (28, -15)], [(-23, -50), (0, -56), (24, -50)], 1.25, kind=2, wet=.12); s.stroke([(-34, -14), (0, -21), (36, -13)], 3.4, 1.35, wet=.1); s.stroke([(-23, -50), (0, -66), (24, -50)], [2, 4, 2], 1.2, wet=.1)
        elif who == 'd':     # a court hat: a cap, a flat board and two strings
            s.ribbon([(-24, -18), (0, -26), (25, -18)], [(-17, -44), (0, -48), (18, -44)], .9, kind=2, wet=.12); s.stroke([(-40, -46), (0, -50), (46, -56)], 5, 1.2, wet=.1); [s.stroke([(x, -50), (x + 2 * math.sin(t * 2 + x), -30)], 1.2, .9, wet=0) for x in (-36, -30, 36, 42)]
        else:
            g = lerp(1.1, .26, old); s.ribbon([(-27, 0), (-24, -22), (0, -34), (22, -23), (25, -8)], [(-17, -6), (-13, -18), (0, -23), (11, -19), (17, -12)], g, kind=2, wet=.2, dry=.18); s.dot(-6, -40, 12, g * 1.05, ry=10, wet=.2, dry=.2); s.stroke([(-20, -41), (9, -38)], 1.4, .95, wet=0); [s.stroke([(-25, -8 + 5 * i), (-31 - 3 * i, 8 + 7 * i), (-29 - 2 * i, 24 + 9 * i)], [1.3, .6], g * .8, wet=.05) for i in range(2)]
        for ex in (5 + look * 3, 17 + look * 2):
            if eyes > .5: s.dot(ex, -3 - look * 0, 2.3, 1.5, ry=2.9, wet=.05)
            else: s.stroke([(ex - 5, -3), (ex, -.5), (ex + 5, -3)], 1.05, 1.1, wet=0)
            s.stroke([(ex - 6, -12 - brow * 4), (ex, -14.5 - brow * 5), (ex + 6, -12 - brow * 2)], [1.1, 1.6, .7], 1.0 if who == 'h' else lerp(.9, .4, old), wet=.05)
        s.stroke([(13 + look * 2, -2), (18 + look * 2, 6), (12 + look, 8)], .95, .75, wet=0); m = talk * (.5 + .5 * abs(math.sin(t * 13))); s.dot(11 + look, 15, 4.4, .95, ry=1.1 + 3.4 * m, wet=.05)
        if who == 'h': s.stroke([(5, 11), (-1, 16), (-2, 21)], [1.4, .7], 1.1, wet=0); s.stroke([(17, 11), (23, 16), (24, 21)], [1.4, .7], 1.1, wet=0); s.stroke([(11, 21), (12, 31), (10, 38)], [2.6, .8], 1.15, wet=.05)
        else: [s.stroke([(11 + 4 * j, 20 - abs(j)), (12 + 5 * j + 2 * math.sin(t * 1.3 + j), 36), (10 + 5 * j + 5 * math.sin(t * 1.1 + j * .6), 56 - 5 * abs(j))], [1.3, 1.1, .5], lerp(.8, .3, old), wet=.05) for j in (-1, 0, 1)]
def robe(s, L, R_, who, seed=0, light=None):
    d = (.045 if who == 'z' else .92) if light is None else light; A, B = curve(L, 26), curve(R_, 26); s.ribbon(A, B, .02, kind=2, cover=.99, wet=.1); s.ribbon(A, B, d, kind=2, wet=.55, dry=0 if who == 'z' else .10)
    if who == 'z': s.stroke(L, [2.2, 3.4, 5.2, 3.6], .95, wet=.12, dry=.12); s.stroke(R_, [2, 3, 4.6, 2.6], .9, wet=.12, dry=.12)
    else: s.stroke(L, [3, 6, 9, 5], 1.1, wet=.35); s.stroke(R_, [3, 5, 8, 4], 1.1, wet=.35)
def sleeve(s, a, b, who, w=17, droop=26):
    a, b = np.array(a, 'f8'), np.array(b, 'f8'); m = (a + b) / 2 + (0, droop * .55); d = .06 if who == 'z' else 1.0; P = [a, m, b]; s.stroke(P, [w * .75, w * 1.05, w * 1.25], .02, cover=.99, wet=.1); s.stroke(P, [w * .75, w * 1.05, w * 1.25], d, wet=.45); u = curve(P, 14); g = np.gradient(u, axis=0); g /= np.linalg.norm(g, axis=1, keepdims=True) + 1e-9; N = np.c_[-g[:, 1], g[:, 0]] * np.linspace(w * .75, w * 1.25, 14)[:, None]
    if who == 'z': s.stroke((u + N)[::4], [1.6, 2.8, 2.2], .85, wet=.1); s.stroke((u - N)[::4], [1.4, 2, 1.6], .8, wet=.1); s.stroke([u[-1] + N[-1], u[-1] - N[-1]], 1.8, .85, wet=.1)
    s.dot(*(b + (b - m) * .10), 7, .04, cover=.99); s.dot(*(b + (b - m) * .10), 6.4, .22, wet=.1)
def person(s, x, y, t, who='z', k=1., face=1, pose='stand', arm=None, arm2=None, tilt=0., eyes=1., talk=0., look=0., old=0., brow=0., bob=0., walk=None, lean=0.):
    """who: z Zhuangzi, h Hui Shi, o anybody else. arm: where the near hand goes."""
    w = 'h' if who == 'h' else 'z'; L0 = .20 if who == 'd' else None; br = 1.6 * math.sin(t * 1.7 + x)
    if walk is not None: bob = -abs(math.sin(walk)) * 5
    with s.at((x, y + bob), k, lean, flip=face < 0):
        if pose == 'stand':
            sw = 0 if walk is None else 9 * math.sin(walk); [s.stroke([(-20 + 34 * i + (sw if i else -sw), -4), (-8 + 34 * i + (sw if i else -sw), 0), (8 + 34 * i + (sw if i else -sw), -1)], [5, 6, 3], 1.15, wet=.1) for i in range(2)]
            if arm2 is not None: sleeve(s, (-22, -196), arm2, w)
            robe(s, [(-24, -222), (-50, -160), (-60, -80), (-70 - sw * .4, -4)], [(24, -222), (47, -160), (50, -80), (64 + sw * .5, -4)], w, light=L0); s.stroke([(-60, -3), (0, 3), (58, -5)], [2, 3.5, 2], .9, wet=.2); s.stroke([(16, -222), (-4, -190), (8, -140)], [2.4, 1.4], .85 if w == 'z' else .0001, wet=.1); s.stroke([(-50, -138), (0, -130), (48, -140)], [2, 3, 2], .9 if w == 'z' else .001, wet=.1)
            if w == 'h': s.stroke([(18, -222), (0, -196), (4, -170)], 3.2, .02, cover=.99)
            head(s, 4, -256 + br * .3, t, 'd' if who == 'd' else w, tilt, eyes, talk, look, old, brow); sleeve(s, (20, -194), arm if arm is not None else (34, -128), w)
        elif pose == 'sit':
            if arm2 is not None: sleeve(s, (-24, -112), arm2, w)
            robe(s, [(-24, -140 - br), (-58, -92), (-86, -40), (-120, -2)], [(26, -140 - br), (60, -92), (96, -42), (134, -4)], w, light=L0); s.stroke([(-118, -2), (-30, 6), (60, 3), (134, -4)], [3, 5, 5, 2], .95, wet=.25); s.stroke([(-40, -18), (30, -44), (100, -16)], [1.6, 3, 1.6], .7 if w == 'z' else .001, wet=.15); s.stroke([(16, -140), (-2, -112), (6, -76)], [2.4, 1.2], .8 if w == 'z' else .001, wet=.1)
            if w == 'h': s.stroke([(18, -140), (2, -116), (6, -92)], 3.2, .02, cover=.99)
            head(s, 5, -174 - br, t, 'd' if who == 'd' else w, tilt, eyes, talk, look, old, brow); sleeve(s, (22, -112), arm if arm is not None else (52, -56), w)
        else:      # lying on his back, head to the left
            robe(s, [(-86, -34), (0, -72 - br * 2), (110, -58), (226, -22)], [(-80, -2), (0, 2), (110, 2), (232, -2)], w); s.stroke([(120, -56), (150, -84), (196, -24)], [2, 4, 2.4], .85, wet=.12); s.stroke([(226, -16), (246, -30), (252, -8)], [4, 6, 3], 1.1, wet=.1); head(s, -118, -30, t, w, -1.25 + tilt, eyes, talk, look, old, brow); sleeve(s, (-62, -48), arm if arm is not None else (30, -52 - br * 2), w, droop=10)
def mountain(s, x0, x1, y, h, dark, depth, seed, wet=.55, show=1., n=80, peaks=1.):
    r = rnd(seed); u = np.linspace(0, 1, n); x = x0 + (x1 - x0) * u; e = sum(a * np.sin(u * f * 6.283 * peaks + r.random() * 6) for a, f in ((.5, 1.1), (.28, 2.3), (.14, 4.7), (.06, 9.1), (.03, 17))); top = y - h * (.55 + .45 * e) * np.sin(np.pi * u) ** .6; s.ribbon(np.c_[x, top], np.c_[x, top + depth], dark * show, kind=1, wet=wet); return x, top
def pines(s, X, Y, idx, k=1., dark=1.):
    for i in idx: x, y = X[i], Y[i]; s.stroke([(x, y + 4), (x + 2 * k, y - 26 * k)], [2 * k, 1], dark, wet=.1); [s.stroke([(x - (13 - 3 * j) * k, y - (8 + 7 * j) * k), (x + (14 - 3 * j) * k, y - (10 + 7 * j) * k)], [1.5 * k, 3.4 * k, 1.2 * k], dark, dry=.4, wet=.15) for j in range(3)]
def water(s, y0, y1, t, n=9, dark=.35, x0=0, x1=1920, seed=1):
    r = rnd(seed)
    for i in range(n): y = y0 + (y1 - y0) * (i / max(n - 1, 1)) ** 1.3; x = x0 + (x1 - x0) * r.random(); L = 90 + 260 * r.random(); x += 16 * math.sin(t * .5 + i); X = np.linspace(x - L, x + L, 9); s.stroke(np.c_[X, y + 3.5 * np.sin(X * .02 + t * 1.2 + i)], [.6, 2.2, .6], dark * (.6 + .6 * r.random()), dry=.35, wet=.2)
def grass(s, x, y, n, h, t, dark=.8, spread=60, seed=0):
    r = rnd(seed, x)
    for i in range(n): a = x + spread * (r.random() * 2 - 1); H_ = h * (.5 + .7 * r.random()); b = (r.random() - .5) * 50 + 7 * math.sin(t * 1.3 + i); s.stroke([(a, y), (a + b * .3, y - H_ * .6), (a + b, y - H_)], [2.2, 1.8, .4], dark * (.6 + .5 * r.random()), dry=.2, wet=.1)
def tree(s, x, y, t, k=1., show=1., leaves=1., seed=4, lean=0., dark=1.1, snow=0., bloom=0., depth=5):
    """A crooked tree. show paints it from the root upwards."""
    r = rnd(seed); tips = []
    def limb(p, a, L, w, d, u0):
        q = [p]; b = a
        for j in range(4): b += (r.random() - .5) * 1.15; q.append(q[-1] + np.array([math.cos(b), math.sin(b)]) * L / 4)
        u = min(max((show * (depth + 1) - u0), 0), 1); s.stroke(q, [w, w * .82, w * .9, w * .62], dark, dry=[.15, .62 if w > 9 else .3], wet=.15, show=u, n=30); w > 16 and [s.stroke([q[j] + (w * .3, 0), q[j + 1] + (-w * .2, 0)], [1, 3, 1], dark * .9, dry=.5, show=u) for j in (0, 1, 2)]
        if snow > 0 and w > 3: s.stroke([v - (0, w * .8) for v in q], [w * .5, w * .7, w * .4], .02, cover=.99, show=min(u, snow))
        if d == 0 or w < 2.4: tips.append((q[-1], u)); return
        m = 2 if d < 3 else 3
        for i in range(m): limb(q[4 - (i % 2)], b * .55 + a * .45 + (i - (m - 1) / 2) * (.95 + .3 * r.random()), L * (.62 + .22 * r.random()), w * (.60 + .10 * r.random()), d - 1, u0 + 1)
    with s.at((x, y), k): limb(np.array([0., 0.]), -math.pi / 2 + lean, 190, 34, depth - 1, 0)
    r = rnd(seed, 2)
    with s.at((x, y), k):
        for p, u in tips:
            for j in range(3):
                z = r.normal(0, 26, 2); g = .25 + .75 * r.random(); sz = 9 + 17 * r.random()
                if leaves > 0 and u > .9: s.dot(p[0] + z[0] + 3 * math.sin(t + p[0]), p[1] + z[1], sz * min(leaves, 1), .75 * g, ry=sz * .6, rot=r.random() * 3, wet=.55)
                if bloom > 0 and u > .9: [s.dot(p[0] + z[0] + 6 * math.cos(a), p[1] + z[1] + 6 * math.sin(a), 5.5 * bloom, .22, wet=.4) for a in np.linspace(0, 6.28, 6)[:-1]]; s.dot(p[0] + z[0], p[1] + z[1], 2.2 * bloom, 1.0)
    return [(x + p[0] * k, y + p[1] * k) for p, _ in tips]
def fish(s, x, y, t, k=1., rot=0., dark=1., flip=False, stare=0.):
    with s.at((x, y), k, rot, flip):
        u = np.linspace(0, 1, 9); b = 7 * np.sin(t * 6 - u * 4) * u; P = np.c_[46 - 92 * u, b]; s.stroke(P, [2, 9, 12, 11, 8, 5, 2.4], [dark * .75, dark * .55, dark * .8], wet=.35); s.stroke(P - (0, 5), [1, 4, 5, 3, 1], dark * .7, wet=.3)
        for sd in (-1, 1): s.stroke([P[-1], P[-1] + (-15, sd * 7 + b[-1] * .3), P[-1] + (-31, sd * 15 + b[-1] * .6)], [2, 4.6, .8], dark * .85, dry=.45, wet=.2)
        s.stroke([(14, -9), (0, -20), (-14, -14)], [1, 3.4, .8], dark * .8, dry=.4); s.stroke([(16, 7), (6, 17), (-2, 16)], [1, 2.8, .6], dark * .6, dry=.3); s.dot(36, -3 + b[0], 4.2 + stare * 1.5, .02, cover=.99); s.dot(36.5, -3 + b[0], 2 + stare * .4, 1.5); s.stroke([(47, 2), (42, 5)], .9, .9)
def ox(s, x, y, t, k=1., split=0., nod=0.):
    """Mostly one big wet shape. split lets it fall apart along its natural gaps."""
    with s.at((x, y), k):
        g = lambda dx, dy: (dx * split, dy * split); r = split * .25
        parts = [((-140, -158), 150, 104, -.04, 1.15, (-120, -20)), ((10, -172), 165, 112, .05, 1.2, (0, -70)), ((165, -172), 118, 100, .10, 1.15, (110, -30))]
        for (px, py), a, b, ro, d, (dx, dy) in parts: ox_, oy = g(dx, dy); s.dot(px + ox_, py + oy, a, d * .92, ry=b, rot=ro + r * np.sign(dx or 1) * .4, wet=.62, dry=.10)
        for lx, dx in ((-205, -150), (-130, -90), (90, 60), (165, 130)): a, b = g(dx, 40); s.stroke([(lx + a, -100 + b), (lx + 6 + a, -44 + b), (lx - 4 + a, -2 + b)], [30, 19, 15], 1.15, wet=.4, dry=.12); s.stroke([(lx - 17 + a, 0 + b), (lx + 13 + a, 0 + b)], 6, 1.4, wet=.1)
        s.stroke([(-285 - 100 * split, -190), (-150 - 60 * split, -262 - 20 * split), (20, -272 - 60 * split), (190 + 60 * split, -262 - 20 * split), (262 + 90 * split, -222)], [5, 15, 17, 13, 5], 1.25 * (1 - split), dry=[.1, .5], wet=.3); a, b = g(210, -40)
        with s.at((290 + a, -196 + b), 1., nod): s.dot(10, 10, 62, 1.2, ry=42, rot=.75, wet=.5); s.dot(38, 44, 30, 1.0, ry=24, rot=.4, wet=.4); s.stroke([(-16, -28), (-52, -66), (-22, -104), (18, -106)], [11, 10, 7, 1.5], .75, dry=.35, wet=.15); s.stroke([(14, -30), (62, -52), (74, -92), (48, -112)], [11, 10, 7, 1.5], .75, dry=.35, wet=.15); s.dot(24, 0, 5.5, .02, cover=.99); s.dot(25, 1, 2.6, 1.5); s.stroke([(-20, -10), (-54, -4), (-66, 12)], [4, 10, 3], 1.1, wet=.3)
        a, b = g(-200, -20); s.stroke([(-262 + a, -190 + b), (-300 + a, -130 + b), (-288 + a + 9 * math.sin(t * 2), -60 + b)], [5, 4, 2], 1.1, wet=.1); s.stroke([(-288 + a + 9 * math.sin(t * 2), -62 + b), (-292 + a + 14 * math.sin(t * 2), -26 + b)], [3, 9, 2], 1.1, dry=.5)
def turtle(s, x, y, t, k=1., walk=0., dead=False, head_=1.):
    with s.at((x, y), k):
        if not dead:
            for i, lx in enumerate((-52, -18, 34, 62)): a = 9 * math.sin(walk * 2 + i * 1.7); s.stroke([(lx, -18), (lx + a * .5, -6), (lx + a, 2)], [9, 8, 6], 1.0, wet=.3)
            s.stroke([(76, -30), (106, -38 - 3 * math.sin(walk)), (130, -48)], [11, 10, 12], .9, wet=.35, show=head_); s.dot(132, -48, 13, 1., ry=10, wet=.3); s.dot(137, -51, 2.6, .02, cover=.99); s.stroke([(-82, -12), (-112, -4), (-142, 0)], [6, 3, 1], 1., wet=.1)
        a = np.linspace(math.pi, 0, 24); T_ = np.c_[86 * np.cos(a), -14 - 66 * np.sin(a)]; B = np.c_[86 * np.cos(a), -8 + 0 * a]; s.ribbon(T_, B, .04, kind=2, cover=.99); s.ribbon(T_, B, .62 if not dead else .28, kind=2, wet=.6); s.stroke(T_[::3], [3, 6, 6, 3], 1.1, wet=.2, dry=.15); s.stroke([(-90, -9), (0, -4), (90, -9)], [3, 5, 3], 1.1, wet=.2)
        for cx, cy, rr in ((0, -52, 17), (-38, -40, 14), (38, -40, 14), (-18, -26, 11), (20, -26, 11)): q = np.linspace(0, 2 * math.pi, 7) + .5; s.stroke(np.c_[cx + rr * np.cos(q), cy + rr * .72 * np.sin(q)], 1.5, 1.1, n=30, wet=.1)
def bridge(s, x0, x1, y, h, show=1.):
    u = np.linspace(0, 1, 40); X = x0 + (x1 - x0) * u; Y = y - h * np.sin(np.pi * u); s.ribbon(np.c_[X, Y], np.c_[X, Y + 34], .16, kind=2, wet=.4, show=show); s.stroke(np.c_[X, Y][::5], [3, 5, 5, 3], 1.0, dry=.3, wet=.1, n=60, show=show); s.stroke(np.c_[X, Y + 34][::5], [2, 3.5, 3.5, 2], .85, dry=.4, wet=.1, n=60, show=show)
    for i in range(3, 38, 4): s.stroke([(X[i], Y[i] + 3), (X[i] + 2, Y[i] + 32)], 1.4, .6 * (show > u[i]), wet=.1)
    return lambda x: y - h * math.sin(math.pi * min(max((x - x0) / (x1 - x0), 0), 1))
