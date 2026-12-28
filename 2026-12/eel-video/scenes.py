"""What happens in the tray, one function for each shot. Each returns the arguments of look.water for a moment of its shot."""
from look import *

def hop(a, b, t, x, y): u = ss(a, b, t); return mixv(x, y, u) if isinstance(x, tuple) else lerp(x, y, u)
def drift(t, k=1.): return 14 * k * math.sin(t * .23), 9 * k * math.sin(t * .31 + 1)
def cam(x=0., y=0., z=1., r=0., t=0., k=1.): a, b = drift(t, k); return (x + a / z, y + b / z, z, r)
def seed(i, k=0): return (math.sin(i * 127.1 + k * 311.7) * 43758.5453) % 1
def small(x, y, L, ang, t, i=0, w=.032, amp=.07, bend=.25):
    """A small eel for the ink: its middle, its length, its direction."""
    u = np.linspace(0, 1, 22); s = (u - .5) * L; c = bend * (seed(i, 5) - .5) * L * (4 * (u - .5) ** 2 - .33); o = c + amp * L * (.2 + .8 * u) * np.sin(2 * math.pi * 1.2 * u - t * 5 + i * 1.7); a, b = math.cos(ang), math.sin(ang); return np.stack([x - s * a - o * b, y - s * b + o * a], 1), L * w

# ---------------------------------------------------------------- a wet field
@lru_cache(1)
def _grass():
    R = np.random.default_rng(3); o = []
    for i in range(600):
        x, y = R.uniform(-1500, 1500), R.uniform(-820, 900); far = abs(y + 40 + 60 * math.sin(x * .003)); 
        if far < 175 and R.random() < .86: continue
        a = R.normal(-1.25, .38) + (.5 if y > 0 else 0); L = R.uniform(170, 520); w = R.uniform(4, 13); u = np.linspace(0, 1, 16); b = R.normal(0, .5); d = a + b * u; P = np.array([x, y]) + np.cumsum(np.stack([np.cos(d), np.sin(d)], 1) * L / 16, 0); o.append((P, w, R.uniform(.55, .95), R.uniform(0, 6)))
    return o
def grass(k, t, a=1., part=1.):
    for i, (P, w, q, f) in enumerate(_grass()):
        u = np.linspace(0, 1, len(P)); S = P + np.stack([np.sin(t * .8 + f) * 7 * u ** 2, 0 * u], 1); d = np.gradient(S, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; m = np.stack([-d[:, 1], d[:, 0]], 1) * (w * np.sin(np.pi * np.clip(u * .9 + .1, 0, 1)) ** .7)[:, None]; k.area(np.concatenate([S + m, (S - m)[::-1]]), a * q)
FIELD = curve((-1500, 150), (-900, 40), (-420, 60), (0, -70), (430, -30), (900, -90), (1500, 20))
def cold(s, t):
    b = s.c(3) - .5; pers = s.c(2)
    if t < b:
        h = 420 + 1480 * clamp(t / (pers + .4)) + 40 * ss(pers + .4, pers + 2.2, t) + 620 * max(t - s.e(2) - .5, 0) ** 1.3; z = hop(s.c(1), pers + 1, t, 1.12, 1.34); return dict(cam=cam(lerp(-80, 130, t / b), 0, z, .04, t), dim=.7, glow='night', eels=[eel(swim(FIELD, h, 860, t, .055, 1.4, 4.2), 34)], draw=lambda k: grass(k, t), ripple=.35, net=.05, bubbles=0, dust=.4, lampk=1.15, fade=ss(.2, 2.2, t))
    d = s.c(3, 2) - .4; e = s.dur; w = t - b; A = curve((-1500, -260), (-700, -60), (-150, 40), (420, 60), (1500, 260)); B = curve((1500, -300), (800, -130), (190, -30), (-420, -70), (-1500, -250)); h = 520 + 250 * w; r = h if t < d else 520 + 250 * (d - b) - 500 * (t - d); m = s.c(3, 1) + 2.0
    off = bump(t, m, s.c(4) - .3, .22); lit = 1.12 * (1 - .992 * off) * (1 - .5 * bump(t, m - .5, m - .32, .06)); after_ = t > s.c(4) - .5; E = [eel(swim(A, min(h, 1500), 900, t), 32), eel(swim(B, min(h, 1500), 860, t + 1), 31)] if not after_ else [eel(swim(A, 1520 + 420 * (t - s.c(4) + .5), 900, t), 32)]
    return dict(cam=cam(0, 0, 1.06, -.03, t), glow='night', eels=E, ripple=.5, net=.12, bubbles=5, lampk=lit, fade=ss(b, b + .5, t) * (1 - ss(e - .3, e, t)))
NAME_, PEN = writing('Nobody Has Seen It', 205)
def title(s, t):
    a = .4; S = NAME_.L * ss(-.15, 1.08, (t - a) / 4.4) if t < 9 else 0; S = NAME_.L * clamp((t - a) / 4.3) + 900 * max(t - a - 4.3, 0) ** 1.2; way = NAME_
    def d(k): [k.line(upto(P, q, S - 20) + np.array([0, -70]), .96, 8.5) for P, q in PEN]; k.text('谁也没见过', 0, 215, 84, ss(4.5, 5.4, t), True)
    p, u = swim(way, S, 250 + 330 * ss(4.3 + a, 5.4 + a, t), t, .012 + .035 * ss(4.3 + a, 5.2 + a, t), 1.2, 9.); return dict(cam=cam(0, -10, 1., 0, t, .6), glow=mixglow('night', 'clear', ss(0, .9, t)), eels=[eel((p + np.array([0, -70]), u), 10.5, eye=1.3, wake=.6)], draw=d, bubbles=9, fade=ss(0, .4, t) * (1 - ss(s.dur - .3, s.dur, t)))

# ---------------------------------------------------------------- mud, rocks and a knife
LIE = curve((-820, 40), (-420, -90), (60, 10), (470, 90), (860, -30))
def mud(s, t):
    a, b, c = s.c(1) - .4, s.c(2) - .4, s.c(3) - .4
    if t < a:
        k0 = s.w(0, 'cut') - .1; cut = ss(k0, k0 + 1.4, t); x = .42 * ss(k0 + .9, k0 + 2.0, t); P = swim(LIE, LIE.L + 40, LIE.L + 80, 0., .0); e = s.c(0, 1) - .2
        def d(k):
            for i, (q, tx) in enumerate((('no eggs', '没有卵'), ('no milt', '没有精'))): z = ss(e + .3 + 1.5 * i, e + .8 + 1.5 * i, t); X = 60 + 420 * i; k.line(np.array([[X - 40 * i, 95 + 40 * i], [X + 40, 95 + 40 * i + 130 * z]]), z, 3); k.text(q, X + 46, 272 + 40 * i, 46, z, italic=True, align=0); k.text(tx, X + 200, 270 + 40 * i, 34, z * .9, True, align=0)
        def knife(k): d(k); g = LIE.at(LIE.L * (.90 - .5 * cut)); z = 1 - ss(k0 + 1.5, k0 + 2.2, t); k.c.save(); k.c.translate(float(g[0]) + 420 * (1 - ss(k0 - .9, k0, t)), float(g[1]) - 8 - 300 * (1 - ss(k0 - .9, k0, t)) - 500 * (1 - z)); k.c.rotate(-52); k.area([(0, 0), (150, -26), (190, -26), (190, 10), (60, 12)], .96); k.area([(190, -20), (480, -26), (496, -8), (480, 8), (190, 4)], .96); k.c.restore()
        return dict(cam=cam(40, 30, 1.02 + .05 * t / a, .02, t), glow='mud', eels=[eel(P, 92, inside=x, wake=.15)], draw=knife, ripple=.5, bubbles=6, fade=ss(0, .6, t))
    if t < b:
        g = s.c(1, 1); u = ss(a, a + 1.2, t)
        def d(k):
            for i in range(150): k.dot((seed(i, 3) - .5) * 2000, 480 - 620 * seed(i, 4) ** 2.2 - 6 * math.sin(t + i), 1.5 + 5 * seed(i, 6) ** 2, .8)
            cloud(k, t, .96 * ss(a, a + 1.6, t), lerp(.95, .50, ss(a, a + 3., t)))
        E = []
        for i in range(7): t0 = a + .5 + .85 * i; W_ = curve((-620 + 215 * i, 640), (-560 + 205 * i, 330), (-600 + 220 * i, 40), (-820 + 290 * i, -300), (-1000 + 340 * i, -760)); h = max(t - t0, 0) * 270; E.append(eel(swim(W_, h, 420 + 50 * seed(i, 7), t + i, .06), 15 + 5 * seed(i, 8), wake=.5))
        return dict(cam=cam(0, 0, 1.03, 0, t), glow='mud', eels=[e for e in E], draw=d, ripple=.8, net=.12, bubbles=8)
    if t < c:
        q = t - b; w1, I1 = writing('no eggs', 170); w2, I2 = writing('no milt', 170); v = 720.; S1 = v * (q - .2); S2 = v * (q - .5) - w1.L; O1, O2 = np.array([-330, -190]), np.array([330, 70])
        def d(k): [k.line(upto(P, r, S1) + O1, .95, 7) for P, r in I1]; [k.line(upto(P, r, S2) + O2, .95, 7) for P, r in I2]; z = ss(2.8, 3.6, q); k.text('Aristotle, about 350 BC', 640, 268, 38, z, italic=True, align=1); k.text('亚里士多德，约公元前350年', 640, 316, 30, z * .9, True, align=1)
        first = S2 < -40; p, u = swim(w1 if first else w2, S1 if first else S2, 210, t, .01); return dict(cam=cam(20, 20, 1.04, -.015, t), glow='mud', eels=[eel((p + (O1 if first else O2), u), 8.5, wake=.5, eye=1.3)], draw=d, bubbles=7)
    q = t - c; Y = curve((-1300, 420), (-500, 170), (-150, 30), (230, -70), (640, -170), (1500, -420)); h = 900 + 190 * q + 80 * math.sin(q * 3.4); m = s.c(3, 1) - .1
    def d(k):
        for (x, y, r, e) in ((-250, -210, 300, 1.), (360, 130, 250, 2.), (820, -420, 260, 3.), (-1010, 430, 260, 4.)): A_ = np.linspace(0, 2 * np.pi, 60); R_ = r * (1 + .10 * np.sin(A_ * 2 + e) + .06 * np.sin(A_ * 3 + e * 2) + .02 * np.sin(A_ * 9 + e)); k.area(np.stack([x + R_ * np.cos(A_), y + R_ * np.sin(A_) * .72], 1), .97)
        L = []
        for i in range(46):
            t0 = c + .8 + i * .11
            if t < t0: continue
            g = t - t0; p = Y.at(620 + 190 * (t0 - c) * .9 + 260 * seed(i, 1)); side = 1 if i % 2 else -1; x, y = p + np.array([.25, side]) * (34 + 26 * g ** .8) + np.array([60 * g * (seed(i, 2) - .3), 0]); live = ss(m + 1.5 * seed(i, 3), m + 1.5 * seed(i, 3) + .8, t); ang = seed(i, 4) * 6.3 + .4 * math.sin(t + i); L.append(small(x, y, lerp(13, 62, live), ang, t * (1.6 * live), i, lerp(.28, .045, live)))
        k.eels(L, .95)
    return dict(cam=cam(20, 0, 1.06, .02, t), glow='mud', eels=[eel(swim(Y, h, 1150, t, .035), 44)], draw=d, net=.12, fade=1 - ss(s.dur - .4, s.dur, t))
HAND, SIGN = writing('Sigmund Freud', 270)
def knife(s, t):
    a, b, c = s.c(1) - .4, s.c(2) - .4, s.c(3) - .4
    if t < a:
        def d(k):
            k.dot(330, -60, 366, 1., w=16); k.dot(330, -60, 382, .5, w=3); k.c.save(); k.c.translate(-560, 40 - 30 * ss(0, 3, t)); k.c.rotate(-78); k.area([(-330, 0), (-150, -26), (-20, -30), (-20, 8), (-200, 14)], .96); k.area([(-20, -22), (320, -30), (338, -10), (320, 8), (-20, 2)], .96); k.c.restore(); z = ss(s.c(0, 1) + 1.6, s.c(0, 1) + 2.4, t); k.text('?', 330, 30, 280, z * .92, italic=True)
            k.text('Trieste, 1876', -560, -430, 44, ss(.6, 1.4, t), italic=True); k.text('的里雅斯特，1876年', -560, -376, 32, .9 * ss(.6, 1.4, t), True)
        E = []
        for i in range(9): r = 215 + 95 * seed(i, 1) - 60 * (i % 3); A_ = np.linspace(0, 19, 300) * (1 if i % 2 else -1) + i * 2.1; W_ = Way(np.stack([330 + r * np.cos(A_) + 20 * np.sin(A_ * 3 + i), -60 + r * np.sin(A_) * .95 + 14 * np.cos(A_ * 2)], 1)); E.append(eel(swim(W_, 470 + (75 + 20 * seed(i, 2)) * t, 430, t + i, .03), 15 + 4 * seed(i, 3), wake=.35))
        return dict(cam=cam(0, 0, 1., 0, t), glow='steel', eels=E, draw=d, ripple=.8, net=.05, fade=ss(0, .6, t))
    if t < b:
        g = clamp((t - a - .2) / 3.4); n = int(400 * g ** 1.7); z0 = s.c(1, 0) + 3.6; z = ss(z0, z0 + 2.2, t); C = cam(lerp(0, 86, z), lerp(0, -20, z), lerp(1., 11.5, z ** 2), 0, t, 1 - z)
        def d(k):
            if z < .98: k.eels([small((i % 25 - 12) * 70 + 34 * (seed(i // 25) - .5), (i // 25 - 7.5) * 56 - 40, 58, .06 * (seed(i, 1) - .5), i * 1.3, i, .05, .06) for i in range(n) if not (i == 0 and False)], .95 * (1 - ss(.55, .9, z)))
        E = []
        if z > .25: M = curve((-60, -60), (30, -38), (90, -16), (160, -30), (250, 0)); E = [eel(swim(M, 262, 270, 0, 0), 23, inside=1., wake=.03, alpha=ss(.25, .6, z))]
        return dict(cam=C, glow='steel', eels=E, draw=d, ripple=.6 * (1 - .7 * z), net=.05 * (1 - z), dust=1 - z, bubbles=5)
    if t < c: u = (t - b) / (c - b); M = curve((-1500, 220), (-700, 60), (0, -60), (700, 60), (1500, -120)); sil = ss(.25, .6, u); return dict(cam=cam(0, 0, lerp(1.45, 1., ss(.15, .7, u)), 0, t), glow=mixglow('steel', 'grey', sil), eels=[eel(swim(M, 1950 + 520 * ss(.35, 1.1, u) + 8 * t, 1750, t, lerp(.006, .035, ss(.3, .6, u))), 118, inside=1 - .999 * ss(.5, .72, u), silver=sil, eye=lerp(1, 1.5, sil), wake=.3)], ripple=.7, bubbles=8)
    v = s.w(3, 'Freud') + .25; q0 = s.c(3) + .5; S = HAND.L * clamp((t - q0) / (v - q0)) + 800 * max(t - v, 0) ** 1.3; p, u = swim(HAND, S, 240 + 300 * ss(v, v + .8, t), t, .012 + .03 * ss(v, v + .6, t), 1.2, 9.); O = np.array([0, -40]); return dict(cam=cam(0, 0, 1., 0, t, .6), glow='steel', eels=[eel((p + O, u), 11.5, eye=1.3, wake=.6)], draw=lambda k: [k.line(upto(P, r, S - 20) + O, .96, 9) for P, r in SIGN], bubbles=7, fade=1 - ss(s.dur - .4, s.dur, t))
def leaf(s, t):
    b = s.w(1, 'turned') - .5; m = ss(b, b + 2.4, t); M = curve((-1300, 120), (-650, 80), (0, -60), (650, -90), (1300, 60)); z = lerp(1.0, .92, ss(0, 5, t))
    def d(k):
        q = ss(s.c(0, 1) - .1, s.c(0, 1) + .8, t) * (1 - ss(b - .4, b + .3, t)); k.text('Leptocephalus brevirostris', -40, 348, 58, q, italic=True); 
        x = ss(s.c(1) - .3, s.c(1) + .7, t); k.line([(-880, -430), (880, -430)], .9 * x, 7); k.line([(-880, -430), (-880, 390), (880, 390), (880, -430)], .9 * x, 7)
    L = lerp(1500, 1250, m); return dict(cam=cam(0, 0, z, 0, t), glow='clear', eels=[eel(swim(M, lerp(1960, 2040, t / s.dur), L, t, lerp(.012, .05, m), lerp(.8, 1.3, m), lerp(1.3, 5, 0) if m < .01 else 1.3 + .0), lerp(215, 52, m), clear=1 - .55 * ss(b + 1.6, b + 3.4, t), leaf=1 - m, wake=lerp(.35, .8, m), eye=lerp(1., 1.2, m))], draw=d, net=.2, bubbles=14, fade=ss(0, .7, t) * (1 - ss(s.dur - .4, s.dur, t)))

# ---------------------------------------------------------------- the Atlantic
def geo(lon, lat, L0=-36., P0=40., R=1330.):
    """Lambert's equal-area projection about the middle of the ocean."""
    l, p, q = np.radians(np.asarray(lon, 'f8') - L0), np.radians(np.asarray(lat, 'f8')), math.radians(P0); k = np.sqrt(2 / (1 + math.sin(q) * np.sin(p) + math.cos(q) * np.cos(p) * np.cos(l))); return np.stack([R * k * np.cos(p) * np.sin(l), -R * k * (math.cos(q) * np.sin(p) - math.sin(q) * np.cos(p) * np.cos(l))], -1)
@lru_cache(1)
def land():
    o = []
    for f in json.loads((HERE / 'build/land.geojson').read_text('utf8'))['features']:
        g = f['geometry']
        for poly in (g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]):
            P = np.array(poly[0], 'f8')
            if P[:, 1].max() < -5 or P[:, 0].max() < -130 or P[:, 0].min() > 60: continue
            n = np.maximum(np.ceil(np.linalg.norm(np.diff(P, axis=0), axis=1) / 2).astype(int), 1); Q = np.concatenate([np.linspace(a, b, k, endpoint=False) for a, b, k in zip(P, P[1:], n)]); near = np.cos(np.radians(Q[:, 1])) * np.cos(np.radians(Q[:, 0] + 36)) > -.25
            if near.sum() > 8: o.append(geo(Q[near, 0], Q[near, 1]))
    return o
def atlantic(k, a=1.):
    for P in land(): k.area(P, .90 * a); k.line(np.concatenate([P, P[:1]]), .35 * a, 12)
def oval(lon0, lon1, lat0, lat1, lean): u = np.linspace(0, 2 * np.pi, 180); x, y = np.cos(u), np.sin(u); return geo((lon0 + lon1) / 2 + (lon1 - lon0) / 2 * x, (lat0 + lat1) / 2 + (lat1 - lat0) / 2 * y + lean * x)
RINGS = [(45, oval(-76, -21, 18, 45, 5.)), (25, oval(-73, -38, 20, 38, 3.)), (10, oval(-66, -49, 22, 30.5, 1.))]
FIRST_ = geo(-10.5, 61.3); NEST = geo(-59, 26)
TRACK = curve(*[tuple(geo(a, b)) for a, b in ((11, 57.6), (3, 59.6), (-10.5, 61.3), (-24, 55), (-19, 46), (-31, 42), (-44, 45), (-55, 41), (-40, 33), (-34, 27), (-47, 22), (-64, 21.5), (-70, 27), (-61, 31), (-53, 27.5), (-59, 26))], n=900)
def onway(P): return float(TRACK.s[np.linalg.norm(TRACK.P - np.asarray(P), axis=1).argmin()])
def ship(k, S, a=1., z=1.):
    p, q = TRACK.at(S), TRACK.at(S - 4); k.c.save(); k.c.translate(*map(float, p)); k.c.rotate(math.degrees(math.atan2(*(p - q)[::-1]))); f = 1 / z; k.c.scale(f, f); k.area([(46, 0), (26, 11), (-30, 12), (-40, 8), (-40, -8), (-30, -12), (26, -11)], a); k.c.restore()
def ship_(s, t):
    A = onway(FIRST_); B = onway(geo(-20, 45.5)); C = onway(geo(-37, 30)); D = onway(geo(-65, 23)); c = [s.c(i) for i in range(9)]
    S = keys(t, (0, 40.), (s.c(0) + 2.6, A), (c[1] + .4, A), (c[2], A + 160), (c[3] - .1, B), (c[3] + .9, B + 40), (c[4] - .1, C), (c[4] + .9, C + 40), (c[5] - .1, D), (c[5] + .9, D + 40), (c[6] + 1.6, TRACK.L)); X = TRACK.at(S); z = keys(t, (0, 1.25), (4., 1.4), (c[1] + 2, 1.05), (c[2] + 1, 1.0), (c[5], 1.35), (c[6] + 1.2, 1.9), (c[7] - .2, 2.0), (c[7] + 2.6, 5.2), (c[8] + 2., 5.8)); f = ss(c[5] - 1, c[6] + 1.2, t); v = keys(t, (0, tuple(geo(-14, 52))), (c[1], tuple(geo(-16, 52))), (c[2] + 1.2, (-20., 60.)), (c[5] - 1, (-20., 60.)), (c[6] + 1.2, tuple(NEST + (0, 22)))); found = lambda i: ss(c[3 + i] - .1, c[3 + i] + .6, t)
    war = bump(t, s.w(2, 'war') - .5, c[3] - .2, .5); wreck = s.w(2, 'wrecked')
    def d(k):
        atlantic(k)
        for i, (mm, P) in enumerate(RINGS):
            u = found(i)
            if u <= 0: continue
            n = int(len(P) * u); k.line(np.concatenate([P[:-1], P[:3]]) if u >= 1 else np.roll(P, -20, 0)[:n + 3], .85, 3.4 / z ** .5); q = P[P[:, 1].argmin()]; k.text(f'{mm} mm', float(q[0]), float(q[1]) - 14 / z ** .5, 34 / z ** .6, u, w8=560)
        ship(k, S, 1 - ss(c[7] - 1, c[7] + .5, t), z)
        if t < c[2] + 1: k.text('75 mm', float(FIRST_[0]) - 175, float(FIRST_[1]) + 150, 34 / z ** .5, ss(s.c(0, 1), s.c(0, 1) + .5, t) * (1 - ss(c[2], c[2] + 1, t)), w8=560)
        w = ss(wreck, wreck + .4, t) * (1 - ss(c[3] - .5, c[3], t)); p = geo(-64.4, 18.7); [k.line([p + np.array([-14, -14 * j]), p + np.array([14, 14 * j])], w, 5) for j in (1, -1)]
        g = ss(c[6] + .4, c[6] + 1.2, t) * (1 - ss(c[7] - .4, c[7] + .6, t)); k.text('5 mm', float(NEST[0]) + 14, float(NEST[1]) - 22, 25, g, w8=560, align=0)
    E = [eel(swim(TRACK, S - 26 / z, min(620., S + 240), t, .010, 2.2, 3.), 5.2 / z ** .5, wake=.35, alpha=1 - ss(c[7] - 1, c[7] + .5, t))]
    def baby(p, mm, a, ang=.5): q = np.array([math.cos(ang), math.sin(ang)]); L = mm * 3.1; w = Way([p - q * L / 2, p + q * L / 2]); E.append(eel(swim(w, L, L, t, .02, .7, 2.), L * .125, clear=1, leaf=1, wake=.12, alpha=a, eye=1.7))
    u = ss(s.c(0) + 2.4, s.c(0) + 3.2, t) * (1 - ss(c[2], c[2] + 1, t)); u > .01 and baby(FIRST_ + np.array([-150, 95]), 75, u, .2)
    for i, (mm, q) in enumerate(((45, B), (25, C), (10, D))): u = bump(t, c[3 + i] - .1, c[3 + i] + 1.9, .35); u > .01 and baby(TRACK.at(q) + np.array([(70, 40), (70, 30), (30, 28)][i]), mm * 1.5, u, .3)
    u = ss(c[6] + .4, c[6] + 1.2, t); u > .01 and baby(NEST + np.array([0, 0]), 5 * 2.2, u, .25 + .1 * math.sin(t * .6)); lone = ss(c[7] - .6, c[7] + 1.4, t)
    return dict(cam=cam(*v, z, 0, t, .5), glow='sea', eels=E, draw=d, net=.18, dim=.62, ripple=.8, bubbles=5, lampk=1 - .50 * war - .25 * lone, fade=ss(0, .7, t) * (1 - ss(s.dur - .5, s.dur, t)))

# ---------------------------------------------------------------- five lives
NEWS = ['THE HARBOUR POST', 'Nothing unusual was seen in the bay on Tuesday,', 'according to those who were asked. The tide came', 'in at the usual hour and went out again. A number', 'of small transparent persons were observed near', 'the mouth of the river, travelling inland without', 'papers. They declined to say where they had come', 'from. The harbour master has promised to look', 'into the matter, and has been doing so ever since.', 'Weather: wet, particularly in the river.']
@lru_cache(1)
def _weed():
    R = np.random.default_rng(8); return [(R.uniform(-1200, 1200), R.choice([-1, 1]), R.uniform(150, 420), R.uniform(5, 12), R.uniform(0, 6), R.normal(0, .3)) for _ in range(70)]
def number(k, n, en, zh, a): k.text(str(n), -850, -330, 170, a, italic=True, align=0, w8=300); k.text(en, -745, -388, 48, a, italic=True, align=0); k.text(zh, -743, -336, 34, a * .9, True, align=0)
def lives(s, t):
    c = [s.c(i) - .4 for i in range(7)] + [s.dur]
    if t < c[1]:                                                           # all five at once, as far as they go
        u = t / c[1]; E = []
        for i in range(5):
            q = ss(.25 + .42 * i, .75 + .42 * i, t); y = -290 + 145 * i; P = Way([(-420 - 14 * i, y), (420 + 14 * i, y - 14)])
            if i < 4: E.append(eel(swim(P, P.L * (.93 + .02 * u), (520, 520, 800, 850)[i], t, (.012, .05, .045, .04)[i], 1.1, 3.), (62, 17, 25, 27)[i], clear=(1, 1, 0, 0)[i], leaf=float(i == 0), silver=float(i == 3), eye=(1, 1, 1, 1.6)[i], wake=.3, alpha=q))
        return dict(cam=cam(0, -20, 1.04, 0, t), glow='clear', eels=E, draw=lambda k: [k.text(str(i + 1), -600, -276 + 145 * i, 70, ss(.25 + .42 * i, .75 + .42 * i, t), italic=True) for i in range(5)] + [k.line([(-420 + 58 * j, 292), (-390 + 58 * j, 291.5)], .55 * ss(2.0, 2.6, t), 3) for j in range(15)], fade=ss(0, .6, t))
    if t < c[2]:
        w = t - c[1]; M = curve((-1500, 380), (-700, 200), (0, 40), (700, -160), (1500, -420)); return dict(cam=cam(0, 0, 1., .02 * math.sin(w * .3), t), glow='sea', eels=[eel(swim(M, 1500 + 95 * w, 1150, t, .025, .8, 1.5), 170, clear=1, leaf=1, wake=.3)], draw=lambda k: number(k, 1, 'leaf', '叶', ss(.2, .9, w)), net=.34, bubbles=16, ripple=1.3)
    if t < c[3]:
        w = t - c[2]; M = curve((-1500, 330), (-650, 80), (0, 30), (560, -120), (1500, -300))
        def d(k): number(k, 2, 'glass', '玻璃', ss(.2, .9, w)); k.text(NEWS[0], 170, -300, 74, 1, w8=700); k.line([(-330, -268), (670, -268)], 1, 3); [k.text(x, -330, -205 + 62 * i, 45, 1, align=0) for i, x in enumerate(NEWS[1:])]
        return dict(cam=cam(0, 0, 1.02, 0, t), glow='clear', eels=[eel(swim(M, 1050 + 215 * w, 1300, t, .045, 1.3, 3.6), 66, clear=1, wake=.6)], draw=d, bubbles=8, net=.10)
    if t < c[4]:
        w = t - c[3]; M = curve((-1700, -260), (-900, 60), (-250, 130), (300, 20), (820, -120), (1700, -80)); arr = 2350 * (1 - math.exp(-w * .75)) + 12 * w
        def d(k):
            for x, side, L, b, f, a in _weed():
                if (side > 0 and abs(x) < 640) or (side < 0 and x < -560): continue
                u = np.linspace(0, 1, 14); P = np.stack([x + L * .5 * (a + .28 * math.sin(t * .7 + f)) * u ** 1.5 * 2, side * 600 - side * L * u], 1); d_ = b * np.sin(np.pi * np.clip(u + .1, 0, 1)) ** .6; k.area(np.concatenate([P + np.stack([d_, 0 * u], 1), (P - np.stack([d_, 0 * u], 1))[::-1]]), .85)
            number(k, 3, 'yellow', '黄', ss(.2, .9, w))
        return dict(cam=cam(0, 0, 1.02, 0, t), glow='river', eels=[eel(swim(M, arr, 1500, t * (1 - .8 * ss(1.5, 4, w)), lerp(.05, .03, ss(1.5, 4, w)), 1.3, 4.), 82, wake=lerp(.8, .15, ss(1.5, 4, w)))], draw=d, net=.18, bubbles=10)
    if t < c[5]:
        w = t - c[4]; M = curve((-2400, 60), (-1200, -40), (-300, 40), (500, -30), (1500, 60), (4200, -300)); sil = ss(.4, 2.2, w); e = s.w(4, 'eyes') - .2; g = s.w(4, 'gut') - .2; st = s.c(4, 1) - .2; x = bump(t, g - .4, st + .2, .6); zoom = keys(t, (c[4], 1.), (e - .5, 1.1), (e + .4, 1.75), (g - .3, 1.6), (g + .5, 1.12), (st, 1.), (st + 3, .84)); X = keys(t, (c[4], 0.), (e - .5, 150.), (e + .4, 520.), (g - .3, 420.), (g + .5, 60.), (st, 0.)); h = 3150 + 30 * w + 330 * max(t - st - 3.0, 0) ** 1.5
        return dict(cam=cam(X, 0, zoom, 0, t), glow=mixglow('river', 'grey', sil), eels=[eel(swim(M, h, 1720, t, .022 + .02 * ss(st, st + 1, t), 1.2, 3.), 104, silver=sil, inside=.42 * x, eye=lerp(1., 1.75, ss(e, e + 1.4, t)), wake=.35)], draw=lambda k: number(k, 4, 'silver', '银', ss(.2, .9, w) * (1 - ss(e - .9, e - .4, t))), bubbles=9)
    w = t - c[5]; L = 1 - .35 * ss(0, 3, w); return dict(cam=cam(0, 0, 1., 0, t), glow=mixglow('grey', 'sea', .5), eels=(), draw=lambda k: number(k, 5, '', '', ss(.3, 1.2, w)), net=.28, ripple=1.2, bubbles=18, lampk=L, fade=1 - ss(s.dur - .5, s.dur, t))

# ---------------------------------------------------------------- twenty-six of them, and a hundred
AZ = geo(-31.2, 39.4); SAR = [(-49, 30.5), (-46.5, 33), (-51.5, 34), (-48, 27.5), (-52.5, 36)]; IN_ = (-53.5, 28.6)
@lru_cache(1)
def _tracks():
    R = np.random.default_rng(26); o = []
    for i in range(26):
        if i < 5: g = SAR[i]
        elif i == 5: g = IN_
        else:
            g = (-99, 0)
            while g[0] < -38.2: far = R.uniform(2.5, 14); a = math.radians(R.uniform(182, 246)); g = (-31.2 + far * math.sin(a) * 1.25, 39.4 + far * math.cos(a) * .9)          # the other twenty stop before the Sargasso Sea
        b = geo(*g); d = b - AZ; m = np.array([-d[1], d[0]]) / (np.linalg.norm(d) + 1e-6); w = np.linalg.norm(d); o.append(curve(tuple(AZ + R.normal(0, 3, 2)), tuple(AZ + d * .33 + m * w * R.normal(0, .06)), tuple(AZ + d * .68 + m * w * R.normal(0, .06)), tuple(b), n=60))
    return o
def tags(s, t):
    go = s.w(0, 'let') - .2; pop_ = s.c(1, 0) + 2.2; five = s.c(2) - .1; one = s.c(2, 1) + .1; fade5 = ss(one, one + 1, t); last = s.c(4) - .1; W_ = _tracks(); u = ss(go, pop_, t) if t < pop_ else 1.; z = keys(t, (0, 5.4), (go - .5, 5.0), (go + 2.4, 1.72), (five, 1.72), (one, 1.9), (one + 2, 2.7), (last - .5, 3.0), (last + 3, 5.0)); v = keys(t, (0, tuple(AZ)), (go - .5, tuple(AZ)), (go + 2.4, tuple(geo(-46, 33))), (one, tuple(geo(-47, 32.2))), (one + 2, tuple(geo(-53, 29))), (last, tuple(geo(*IN_)))); g = clamp((t - go) / (pop_ - go))
    def d(k):
        atlantic(k); [k.dot(*map(float, geo(a, b)), r, .95) for a, b, r in ((-31.2, 39.45, 2.6), (-28.7, 38.5, 3.4), (-28.2, 38.65, 2.6), (-27.2, 38.7, 2.6), (-25.4, 37.8, 4.), (-25.1, 37., 2.))]; k.text('Azores', float(AZ[0]) + 34, float(AZ[1]) - 16, 34 / z ** .85, ss(.5, 1.2, t) * (1 - ss(one, one + .6, t)), italic=True, align=0)
        h = ss(five - .3, five + .7, t); P = oval(-73, -39, 21.5, 37, 1.5); k.line(P, .45 * h, 2.6 / z ** .4); k.text('Sargasso Sea', *map(float, geo(-60.5, 33.2)), 26, h * .9 * (1 - ss(last, last + 1, t)), italic=True); q = ss(one - .2, one + .8, t); k.line(RINGS[2][1], .9 * q, 3.2 / z ** .5)
        L = []
        for i, w in enumerate(W_):
            q_ = clamp(g * (1.05 + .25 * seed(i, 3))) ** 1.15; S = w.L * q_; dim = 1 if i == 5 else 1 - .72 * ss(five, five + .8, t) if i > 5 else 1 - .6 * fade5; n = np.linspace(0, S, 50); k.line(w.at(n), .30 * dim * ss(0, .05, q_), 1.6)
            if q_ < 1 and t > go - 1.5: k.eels([(swim(w, S + 6, 30 if z < 3 else 26, t + i, .07, 1.2, 6., 22)[0], .85)], .95) if i != 5 else None
            f = ss(pop_ + .8 * seed(i, 9), pop_ + .8 * seed(i, 9) + .3, t)
            if f and i != 5: x, y = w.at(w.L); k.dot(float(x), float(y), 4.6 * (1 + .8 * (1 - f)), f * dim); i < 5 and k.dot(float(x), float(y), 8 + 5 * math.sin(t * 2) ** 2, .7 * dim * h, w=1.6)
        if t > pop_: x, y = W_[5].at(W_[5].L); r = clamp((t - last) / 6.); fl = ss(last, last + 1.2, t); k.dot(float(x) + 7 * fl, float(y) - 6 * fl, lerp(4.6, 2.4, ss(one, one + 2, t)), 1., warm=True); k.line([(x + 7 * fl, y - 6 * fl), (x + 7 * fl + 1.5, y - 6 * fl - 5)], ss(one, one + 2, t), .5); [k.dot(float(x) + 7 * fl, float(y) - 6 * fl, 5 + 16 * ((t * .35 + j / 2) % 1), .6 * (1 - (t * .35 + j / 2) % 1), w=.7) for j in range(2)]
    w = W_[5]; S = w.L * clamp(g * 1.12) ** 1.15; lone = S + (4 + 11 * max(t - last - .4, 0) ** 1.25 if t > last else 0); size = 34 if z < 2.4 else lerp(34, 30, ss(one, one + 2, t)); E = [eel(swim(w, lone + 6, size, t, .06, 1.2, 4.), 1.25, silver=1, wake=.10, eye=1.5, alpha=1 - ss(last + 2.6, last + 4.4, t))] if t > go - 1.5 else []
    return dict(cam=cam(*v, z, 0, t, .4), glow=mixglow('sea', LIGHT['night'], .35 * ss(last, last + 3, t)), eels=E, draw=d, net=.18, ripple=.8, bubbles=4, fade=ss(0, .7, t) * (1 - ss(s.dur - .5, s.dur, t)))
def fewer(s, t):
    a = s.c(1) - .1; full_ = s.c(1, 1) + .8; six = s.c(2) + .1; one = s.w(3, 'one') - .1; dam = s.c(4) - .2; end = s.c(5) - .2; keep = {23, 37, 45, 58, 71, 84}; last = 45
    def d(k):
        L = []; F = []
        for i in range(100):
            x, y = (i % 10 - 4.5) * 158 + 40 * (seed(i) - .5), (i // 10 - 4.5) * 78 + 22 * (seed(i, 1) - .5) - 60; born = a + (full_ - a) * seed(i, 2); q = ss(born, born + .5, t); go = six - .35 + 1.5 * seed(i, 4) if i not in keep else one - .3 + 1.0 * seed(i, 4) if i != last else 1e9; r = ss(go, go + .9, t)
            if t > born and r < 1 and i != last: F.append((small(x + 34 * (t - born) * .25 + 260 * r * r, y, 118, -.05 + .2 * (seed(i, 5) - .5), t, i, .036), q * (1 - r)))
        for e, al in F: k.eels([e], al * .92)
        z = ss(dam, dam + .8, t) * (1 - ss(end - .4, end + .4, t)); [k.area([(x, -560), (x + 34, -560), (x + 34, -560 + 1120 * z), (x, -560 + 1120 * z)], .96) for x in ((410, 0)[0],) if z > 0]
    i = last; x, y = (i % 10 - 4.5) * 158 + 40 * (seed(i) - .5), (i // 10 - 4.5) * 78 + 22 * (seed(i, 1) - .5) - 60; W_ = curve((x - 900, y + 40), (x - 300, y + 30), (x, y), (x + 330, y - 20), (x + 760, y - 200), (x + 1000, y - 760)); h = 900 + 34 * (t - a) * .25; h = min(h, 900 + 34 * (dam - a) * .25) + 38 * min(max(t - dam, 0), end - dam) + 150 * max(t - end - .5, 0) ** 1.3; E = [eel(swim(W_, h + 40, 140, t, .06, 1.2, 4.), 5.2, clear=.35, wake=.3, eye=1.5, alpha=ss(a + .3, a + .9, t))]
    return dict(cam=cam(0, 0, 1. + .10 * ss(one, one + 4, t), 0, t), glow=mixglow('grey', 'night', .25 * ss(dam, end, t)), eels=E, draw=d, net=.10, ripple=.8, bubbles=3, lampk=1 - .22 * ss(end, s.dur, t), fade=ss(0, .7, t) * (1 - ss(s.dur - .8, s.dur, t)))

# ---------------------------------------------------------------- the right place, and the lamp goes out
def dark(s, t):
    a = s.c(0, 1); off = s.c(1) + .2; on_ = s.c(4, 1) - .6; k = 1 - ss(.4, off + 1.2, t) ** .8; b = ss(on_, on_ + 4.0, t); G = mixglow('sea', LIGHT['night'], ss(0, off, t)); M = Way([(-60, 14), (60, -14)]); see = t > on_
    z = lerp(1.5, 3.6, ss(on_ + 1, s.dur + 10, t)); L = 118; w = t - on_; p, u = swim(M, M.L * .5 + L * .5 + 3 * w, L, t, .035, .8, 1.6); q = np.array([10 * math.sin(w * .3), -30 + 8 * math.sin(w * .23)])
    def d(c): 
        if not see: [c.dot((seed(i, 1) - .5) * 1900 + 10 * math.sin(t * .2 + i), ((seed(i, 2) + t * .006 * (1 + seed(i, 3))) % 1 - .5) * 1100, 1 + 2 * seed(i, 4), .35 + .5 * seed(i, 5)) for i in range(90)]
    return dict(cam=cam(0, 0, z if see else 1. + .15 * t / on_, 0, t, .6), glow=G if not see else mixglow('off', 'clear', b), eels=[eel((p + q, u), 15.5, clear=1, leaf=1, wake=.22, eye=1.7, alpha=ss(on_ + .3, on_ + 2, t))] if see else (), draw=d, ripple=1.1, net=.3 * k if not see else .15, bubbles=6 if see else 10 * float(k > .3), lampk=max(k, .006) if not see else 1., fade=ss(0, .6, t))
def end(s, t):
    L = 118; w = t + 12; M = Way([(-60, 14), (60, -14)]); S = timeline()['by']['dark']; w0 = S.dur - (S.c(4, 1) - .6); p, u = swim(M, M.L * .5 + L * .5 + 3 * (w0 + t), L, S.start + S.dur + t, .035, .8, 1.6); v = w0 + t; q = np.array([10 * math.sin(v * .3), -30 + 8 * math.sin(v * .23)]); z = lerp(1.5, 3.6, ss(1, w0 + 10, v))
    a, b = drift(S.dur, .6); return dict(cam=(a / z, b / z, z, 0), glow='clear', eels=[eel((p + q, u), 15.5, clear=1, leaf=1, wake=.22, eye=1.7)], ripple=1.1, net=.15, bubbles=6, fade=1 - ss(s.dur - 2.4, s.dur - .3, t))
SC = dict(cold=cold, title=title, mud=mud, knife=knife, leaf=leaf, ship=ship_, lives=lives, tags=tags, fewer=fewer, dark=dark, end=end)
def bright(sid, line, cap):
    """Whether the tray is bright behind a caption, so that ink reads better than light."""
    return not (sid in ('cold', 'ship') or (sid == 'mud' and line == 1) or (sid == 'dark' and (line, cap) != (4, 1)))
def veil(s, t):
    """How much the ink steps back behind a dark caption."""
    return max([min(ss(q['start'] - .5, q['start'], t), 1 - ss(q['end'], q['end'] + .5, t)) for i, l in enumerate(s.lines) for j, q in enumerate(l['caps']) if bright(s.id, i, j)], default=0.)
def picture(t): s = at(t); k = {'time': t, **SC[s.id](s, t - s.start)}; return caption(water(**k, veil=veil(s, t)), t)
