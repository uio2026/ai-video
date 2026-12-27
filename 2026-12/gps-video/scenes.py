"""Inside a watch: the Earth on its spindle, the clocks round it, the people, and one function for each shot."""
from machine import *
pi = math.pi; sin, cos = math.sin, math.cos; hop = lambda u: max(sin(pi * min(max(u, 0), 1)), 0)
def view(eye, at, focus=None, **k): return dict(eye=V(*eye), at=V(*at), focus=V(*(focus if focus is not None else at)), **k)
def drift(a, b, u): return lerp(np.asarray(a, 'f8'), np.asarray(b, 'f8'), u)
# ---------------------------------------------------------------- parts
def gear(S, p, r, n, t, w=.5, col='brass', h=.05, R=I3, ph=0.): S.add(f'gear{n}', p, (r, h, r), col, R @ ry(-w * t + ph), mat='metal', rough=.24)
def jewel(S, p, r=.09, R=I3): p = np.asarray(p, 'f8'); S.cyl(p, r * 1.5, .02, 'brass', R, mat='metal', rough=.2); S.ball(p + R @ V(0, .015, 0), r, 'jewel')
def screw(S, p, r=.10, a=.4): p = np.asarray(p, 'f8'); S.cyl(p, r, .025, 'blued', mat='metal', rough=.22); S.box(p + V(0, .022, 0), (r * .85, .006, r * .10), 'black', ry(a), .002)
def works(S, t, y=0., seed=0):
    """The movement we are standing on: plates, wheels, rubies and blued screws."""
    S.cyl((0, y - .16, 0), 13., .10, V(.20, .17, .13), mat='metal', rough=.42); S.add('hoop', (0, y - .05, 0), (9.2, 4., 9.2), 'brass', mat='metal', rough=.25); S.add('hoop', (0, y - .05, 0), (5.6, 3., 5.6), 'steel', mat='metal', rough=.25)
    for x, z, r, n, w in ((-4.6, -3.4, 2.1, 48, .30), (-1.55, -4.6, 1.2, 24, -.525), (4.4, -3.7, 2.4, 80, -.22), (7.25, -2.0, 1.0, 24, .528), (-6.9, -.9, 1.35, 24, -.467), (1.35, -5.6, 1.75, 48, .36), (6.3, 1.6, 1.8, 48, .24), (-6.2, 2.4, 1.7, 48, .21)): gear(S, (x, y + .02, z), r, n, t, w, 'brass' if n != 24 else 'steel', .05, ph=x); S.cyl((x, y + .05, z), .10, .14, 'steel', mat='metal', rough=.2); jewel(S, (x, y + .20, z), .07)
    for a in range(9): screw(S, (8.4 * cos(a * .7 + .3), y - .04, 8.4 * sin(a * .7 + .3)), .13, a)
_st = None
def studs():
    """Land as brass studs on enamel: about 1,700 of them, evenly spread over the ball."""
    global _st
    if _st is None:
        g = json.loads((HERE / 'build/land.geojson').read_text('utf8'))['features']; im = np.zeros((900, 1800), 'u1')
        for f in g:
            c = f['geometry']['coordinates']
            for p in (c if f['geometry']['type'] == 'MultiPolygon' else [c]): q = np.array(p[0]); cv2.fillPoly(im, [np.round(np.stack([(q[:, 0] + 180) * 5, (90 - q[:, 1]) * 5], 1)).astype(np.int32)], 1)
        n = 5600; k = np.arange(n) + .5; la = np.arcsin(1 - 2 * k / n); lo = (k * 137.50776) % 360 - 180; on = im[np.clip(((90 - np.degrees(la)) * 5).astype(int), 0, 899), np.clip(((lo + 180) * 5).astype(int), 0, 1799)] > 0; la, lo = la[on], np.radians(lo[on]); _st = np.stack([np.cos(la) * np.cos(lo), np.sin(la), -np.cos(la) * np.sin(lo)], 1)
    return _st
def point(lon, lat): lo, la = math.radians(lon), math.radians(lat); return V(cos(la) * cos(lo), sin(la), -cos(la) * sin(lo))
def earth(S, c, r, R=I3, stand=True):
    c = np.asarray(c, 'f8'); S.ball(c, r, 'enamel', R, mat='lacquer', rough=.12); P = studs() @ R.T; B = np.zeros((len(P), len(row((0, 0, 0), (1, 1, 1), 'brass')))); B[:] = row((0, 0, 0), (r * .024,) * 3, 'brass', I3, r * .024, mat='metal', rough=.25); B[:, :3] = c + P * r * 1.002; S.block('box', B)
    if stand: a = R @ V(0, 1, 0); S.rod(c + a * r * 1.18, c - a * r * 1.18, r * .035, 'brass', mat='metal', rough=.2); S.ball(c + a * r * 1.2, r * .07, 'brass', mat='metal', rough=.2)
def dial_(d, w, h, num=True, title=None):
    g, k = (60, 44, 34, 255), (32, 26, 24, 255); d.ellipse((6, 6, w - 6, h - 6), fill=(246, 238, 218, 255)); c = w / 2
    for i in range(60): a = i * pi / 30; r0 = .455 if i % 5 else .43; d.line([(c + w * r0 * sin(a), c - w * r0 * cos(a)), (c + w * .475 * sin(a), c - w * .475 * cos(a))], fill=k, width=3 if i % 5 else 8)
    if num: [d.text((c + w * .355 * sin(i * pi / 6), c - w * .355 * cos(i * pi / 6)), x, font=font('cap', w * .098), fill=k, anchor='mm') for i, x in enumerate('XII I II III IV V VI VII VIII IX X XI'.split()) if num != 'few' or i % 3 == 0]
    title and title(d, w, h, c)
def clock(S, p, r, tm, R=I3, col='brass', key='dial', fn=dial_, sec=True, case=True, hand='blued', d=.07):
    """A clock face that looks along its own z. tm in turns of the long hand; the short one follows."""
    p = np.asarray(p, 'f8'); F_ = R @ rx(pi / 2); case and (S.cyl(p - R @ V(0, 0, d * r), r * 1.10, d * r, col, F_, mat='metal', rough=.22), S.add('hoop', p + R @ V(0, 0, .02 * r), (r * 1.06, r * 3.2, r * 1.06), col, F_, mat='metal', rough=.2)); im = print_(key, 1024, 1024, fn); S.card(p + R @ V(0, 0, .012 * r), 2 * r, 2 * r, im, R, .006 * r, 'cream', glow=-1.)
    for a, L, w, z in ((tm * 2 * pi / 12, .50, .045, .05), (tm * 2 * pi, .78, .030, .075)): q = R @ rz(-a); S.box(p + q @ V(0, L * r * .42, z * r), (w * r, L * r * .55, .010 * r), hand, q, .006 * r, mat='metal', rough=.2)
    if sec: q = R @ rz(-tm * 60 * 2 * pi); S.box(p + q @ V(0, r * .30, .10 * r), (.010 * r, r * .52, .008 * r), 'wax', q, .004 * r, mat='lacquer', rough=.3)
    S.ball(p + R @ V(0, 0, .09 * r), .06 * r, col, mat='metal', rough=.2)
def digit_(x):
    def f(d, w, h): d.rounded_rectangle((8, 8, w - 8, h - 8), 90, fill=(26, 22, 20, 255)); d.text((w / 2, h * .52), x, font=font('text', w * (1.02 if len(x) == 1 else .62)), fill=(248, 236, 206, 255), anchor='mm'); d.line([(0, h / 2), (w, h / 2)], fill=(8, 6, 6, 255), width=10)
    return f
def counter(S, p, s_, k=1., R=I3, prev=None, u=1., lab=None, zh=None, glow=0.):
    """A row of flaps, as at an old railway station. Between prev and s_ the changed flaps turn over."""
    p = np.asarray(p, 'f8'); n = len(s_); w = .27 * k; prev = (prev or s_).rjust(n)[-n:]; W_ = n * w / 2 + .07 * k; S.box(p, (W_, .27 * k, .06 * k), 'brass', R, .04 * k, mat='metal', rough=.25); lab and S.card(p + R @ V(0, -.47 * k, .0), max(2 * W_, 1.5 * k), .26 * k, print_(('lab', lab, zh), 1600, int(1600 * .26 * k / max(2 * W_, 1.5 * k)), lambda d, a, h: (d.rounded_rectangle((0, 0, a, h), 40, fill=(236, 214, 160, 255)), d.text((a / 2, h * .5), lab + ('   ' + zh if zh else ''), font=font('zh', min(h * .62, a / max(len(lab) * .5 + (len(zh) + 1.5 if zh else 0), 1) * .92)), fill=(48, 34, 26, 255), anchor='mm'))), R, .03 * k, 'brass')
    for i, (a, b) in enumerate(zip(prev, s_)):
        x = (i - (n - 1) / 2) * w; q = p + R @ V(x, 0, .068 * k); im = lambda c: print_(('dg', c), 512, 832, digit_(c))
        if a == b or u >= 1: S.card(q, w * .92, .46 * k, im(b), R, .010 * k, 'black', glow=glow)
        else: v = min(max(u * 1.6 - i * .6 / n, 0), 1); g = pi * v; c = b if v > .5 else a; S.card(q + R @ V(0, 0, .02 * k), w * .92, .46 * k * max(abs(cos(g)), .04), im(c), R, .010 * k, 'black', glow=glow)
def person(S, p, coat='coat', hair='wig', turn=0., k=1., t=0., wild=False, tash=None, cap=None, arms=None, look_=(0, 0), blink=False, tie='wax', nod=0., glasses=False):
    """A turned wooden figure. arms: how high the hands are, left and right."""
    p = np.asarray(p, 'f8'); R = ry(turn); q = lambda x, y, z: p + R @ (V(x, y, z) * k); S.add('peg', p, (1.15 * k, 1.0 * k, 1.05 * k), coat, R, mat='lacquer', rough=.35); S.cyl(q(0, .03, 0), .40 * k, .03 * k, 'brass', mat='metal', rough=.25); h = q(0, 1.16 + nod, .02); Rh = R @ ry(look_[0]) @ rx(look_[1]); f = lambda x, y, z: h + Rh @ (V(x, y, z) * k); S.ball(h, .235 * k, 'skin', mat='lacquer', rough=.4); S.ball(f(0, -.03, .235), .042 * k, 'skin', mat='lacquer', rough=.4)
    for e in (-1, 1): S.box(f(e * .085, .035, .208), (.026 * k, (.032 if not blink else .006) * k, .012 * k), 'black', Rh, .02 * k, mat='lacquer', rough=.1); S.box(f(e * .09, .105, .205), (.050 * k, .013 * k, .016 * k), hair, Rh @ rz(-e * .15), .012 * k, mat='cloth'); glasses and S.add('hoop', f(e * .085, .035, .225), (.062 * k, .2 * k, .062 * k), 'black', Rh @ rx(pi / 2), mat='metal', rough=.3)
    if tash: S.box(f(0, -.092, .212), (.092 * k, .026 * k, .030 * k), tash, Rh, .024 * k, mat='cloth')
    if wild: g = np.random.default_rng(3); [S.ball(f(*(V(sin(a) * cos(b), sin(b), -cos(a) * cos(b)) * (.235 + .035 * g.random()) + V(0, .03, -.02))), (.075 + .045 * g.random()) * k, hair, mat='cloth') for a, b in [(g.uniform(-1.9, 1.9), g.uniform(-.25, 1.25)) for _ in range(34)]]
    elif cap: S.ball(f(0, .07, -.01), .245 * k, cap, mat='lacquer', rough=.25); S.box(f(0, .10, .24), (.16 * k, .014 * k, .11 * k), cap, Rh @ rx(.12), .012 * k, mat='lacquer', rough=.25)
    else: S.ball(f(0, .055, -.035), .242 * k, hair, mat='cloth')
    S.box(q(0, .80, .185), (.045 * k, .10 * k, .02 * k), tie, R @ rx(-.22), .012 * k, mat='cloth')
    if arms:
        for e, a in zip((-1, 1), arms): sh = q(e * .20, .84, .02); el = q(e * .42, .84 + .30 * a - .12, .10); ha = q(e * (.40 - .10 * a), .84 + .62 * a, .30); S.rod(sh, el, .055 * k, coat, mat='lacquer', rough=.35); S.rod(el, ha, .048 * k, coat, mat='lacquer', rough=.35); S.ball(el, .056 * k, coat, mat='lacquer', rough=.35); S.ball(ha, .065 * k, 'skin', mat='lacquer', rough=.4)
einstein = lambda S, p, turn=0., k=1., t=0., **q: person(S, p, 'grey', 'wig', turn, k, t, True, 'grey', blink=(t % 3.1) < .12, **q)
def sat(S, p, R=I3, k=1., tm=0., col='brass'):
    """A satellite is a clock with wings."""
    p = np.asarray(p, 'f8'); f = lambda x, y, z: p + R @ (V(x, y, z) * k); S.box(p, (.16 * k, .16 * k, .12 * k), col, R, .02 * k, mat='metal', rough=.25); clock(S, f(0, 0, .125), .125 * k, tm, R, 'steel', case=False, key='small', fn=lambda d, w, h: dial_(d, w, h, False), sec=False)
    for e in (-1, 1): S.rod(f(e * .16, 0, 0), f(e * .24, 0, 0), .014 * k, 'steel', mat='metal', rough=.2); [S.box(f(e * (.36 + .22 * i), 0, 0), (.10 * k, .15 * k, .010 * k), 'enamel', R, .005 * k, mat='lacquer', rough=.1) for i in range(2)]; S.box(f(e * .47, 0, -.008), (.22 * k, .162 * k, .006 * k), 'brass', R, .004 * k, mat='metal', rough=.25)
    S.add('cone', f(0, -.27, 0), (.07 * k, .12 * k, .07 * k), 'steel', R, mat='metal', rough=.25)
def pizza(S, p, r=.5, R=I3, t=0., steam=True, slice_=0):
    p = np.asarray(p, 'f8'); f = lambda x, y, z: p + R @ V(x * r, y * r, z * r); S.cyl(p, r, .05 * r, 'dough', R, mat='cloth'); S.add('hoop', f(0, .06, 0), (r * .94, r * 5., r * .94), 'dough', R, mat='cloth'); S.cyl(f(0, .05, 0), r * .90, .02 * r, 'tomato', R, mat='lacquer', rough=.4); g = np.random.default_rng(4); [S.cyl(f(q * cos(a), .075, q * sin(a)), r * g.uniform(.09, .20), .012 * r, 'cheese', R, mat='lacquer', rough=.3) for q, a in zip(np.sqrt(g.random(34)) * .74, g.random(34) * 7)]; [S.cyl(f(q * cos(a), .10, q * sin(a)), r * .115, .016 * r, 'wax', R, mat='lacquer', rough=.35) for q, a in ((.12, .5), (.52, .2), (.55, 1.3), (.50, 2.4), (.58, 3.4), (.52, 4.5), (.56, 5.5))]; [S.ball(f(q * cos(a), .11, q * sin(a)), r * .05, 'leaf', mat='cloth') for q, a in ((.33, .9), (.35, 3.), (.3, 5.), (.66, 2.), (.68, 4.9))]
def scooter(S, p, turn=0., k=1., t=0., go=1., rider=True, box=True):
    p = np.asarray(p, 'f8') + V(0, .02 * abs(sin(t * 17)) * go, 0); R = ry(turn); f = lambda x, y, z: p + R @ (V(x, y, z) * k)
    for x in (-.55, .55): S.cyl(f(x, .20, 0), .20 * k, .055 * k, 'black', R @ rx(pi / 2), mat='cloth'); S.cyl(f(x, .20, 0), .10 * k, .062 * k, 'steel', R @ rx(pi / 2) @ ry(t * 14 * go), mat='metal', rough=.2)
    S.box(f(-.30, .46, 0), (.34 * k, .16 * k, .15 * k), 'wax', R, .12 * k, mat='lacquer', rough=.2); S.box(f(.12, .24, 0), (.32 * k, .035 * k, .15 * k), 'wax', R, .03 * k, mat='lacquer', rough=.2); S.box(f(.44, .52, 0), (.05 * k, .32 * k, .17 * k), 'wax', R @ rz(.18), .04 * k, mat='lacquer', rough=.2); S.rod(f(.40, .80, 0), f(.34, .98, 0), .025 * k, 'steel', mat='metal', rough=.2); S.rod(f(.34, .98, -.24), f(.34, .98, .24), .022 * k, 'steel', mat='metal', rough=.2); S.ball(f(.50, .84, 0), .08 * k, 'pearl', mat='glow', glow=1.2); S.box(f(-.28, .65, 0), (.24 * k, .04 * k, .13 * k), 'black', R, .035 * k, mat='cloth')
    if box: S.box(f(-.68, .84, 0), (.21 * k, .16 * k, .21 * k), 'cream', R, .02 * k, mat='lacquer', rough=.4); S.card(f(-.68, .84, .212), .36 * k, .26 * k, print_('pz', 700, 500, lambda d, w, h: d.text((w / 2, h / 2), 'PIZZA', font=font('cap', 190), fill=(170, 30, 24, 255), anchor='mm')), R, .003 * k, 'cream')
    if rider: person(S, f(-.22, .62, 0), 'blue', 'dark', turn + pi / 2, .78 * k, t, cap='wax', arms=(.15, .15), tie='cream')
def phone(S, p, R=I3, k=1., scr=('4', 'min', '分钟'), pos=.5):
    p = np.asarray(p, 'f8'); S.box(p, (.52 * k, 1.05 * k, .05 * k), 'black', R, .05 * k, mat='lacquer', rough=.12)
    def f(d, w, h):
        d.rectangle((0, 0, w, h), fill=(226, 232, 224, 255)); g = np.random.default_rng(8)
        for x in range(0, w, 125): d.line([(x + g.integers(-20, 20), 0), (x + g.integers(-20, 20), h)], fill=(255, 255, 255, 255), width=22)
        for y in range(0, h, 150): d.line([(0, y + g.integers(-20, 20)), (w, y + g.integers(-20, 20))], fill=(255, 255, 255, 255), width=22)
        d.polygon([(0, h * .22), (w * .4, h * .30), (w, h * .16), (w, 0), (0, 0)], fill=(146, 196, 222, 255)); P = [(w * .20, h * .72), (w * .45, h * .70), (w * .47, h * .48), (w * .78, h * .45)]; d.line(P, fill=(44, 104, 220, 255), width=20, joint='curve'); d.ellipse((w * .78 - 34, h * .45 - 34, w * .78 + 34, h * .45 + 34), fill=(210, 40, 30, 255)); i = min(int(pos * 3), 2); v = pos * 3 - i; x, y = lerp(P[i][0], P[i + 1][0], v), lerp(P[i][1], P[i + 1][1], v); d.ellipse((x - 46, y - 46, x + 46, y + 46), fill=(255, 255, 255, 255)); d.ellipse((x - 34, y - 34, x + 34, y + 34), fill=(240, 170, 40, 255))
        d.rectangle((0, h * .80, w, h), fill=(28, 26, 30, 255)); d.text((w * .32, h * .90), scr[0], font=font('text', 190), fill=(255, 240, 200, 255), anchor='mm'); d.text((w * .68, h * .875), scr[1], font=font('text', 86), fill=(255, 240, 200, 255), anchor='mm'); d.text((w * .68, h * .94), scr[2], font=font('zh', 60), fill=(236, 190, 110, 255), anchor='mm')
    S.card(p + R @ V(0, 0, .052 * k), .94 * k, 1.96 * k, print_(('ph', *scr, round(pos * 40)), 720, 1500, f), R, .004 * k, 'black', glow=.10)
def cuckoo(S, p, u, turn=0., k=1., t=0., year=None):
    """A brass cabinet with two doors; Einstein comes out when u goes to 1."""
    p = np.asarray(p, 'f8'); R = ry(turn); f = lambda x, y, z: p + R @ (V(x, y, z) * k); [S.box(f(x, .95, -.35), (.05 * k, .95 * k, .42 * k), 'walnut', R, .02 * k) for x in (-.68, .68)]; S.box(f(0, .95, -.76), (.70 * k, .95 * k, .04 * k), 'walnut', R, .02 * k); S.box(f(0, 1.93, -.35), (.80 * k, .05 * k, .50 * k), 'walnut', R, .02 * k); [S.box(f(e * .40, 2.18, -.30), (.52 * k, .045 * k, .50 * k), 'maple', R @ rz(-e * .52), .02 * k) for e in (-1, 1)]; a = 1.9 * ss(0, .45, u)
    for e in (-1, 1): Rd = R @ ry(e * a); S.box(f(e * .63, .95, .08) + Rd @ V(-e * .31 * k, 0, 0), (.31 * k, .88 * k, .025 * k), 'green', Rd, .012 * k, mat='lacquer', rough=.25); S.ball(f(e * .63, .95, .08) + Rd @ V(-e * .54 * k, 0, .04 * k), .035 * k, 'brass', mat='metal', rough=.2)
    v = ss(.25, 1, u); v > .01 and (einstein(S, f(0, .05, -.45 + .80 * v), turn, 1.05 * k, t, arms=(.3 + .5 * v, .3 + .5 * v)), S.rod(f(0, .05, -.7), f(0, .05, -.45 + .80 * v), .05 * k, 'steel', mat='metal', rough=.2))
# ---------------------------------------------------------------- the shots
SCENES = {}
def shot(f): SCENES[f.__name__] = f; return f
@shot
def hook(s, t):
    S = Set(); works(S, t); tw = s.w(0, 'twice') - .15; e1 = s.w(0, 'einstein') - .25; u1, u2 = ss(e1, e1 + .5, t), ss(tw, tw + .5, t); phone(S, (-1.55, 1.25, .4), ry(.28) @ rx(-.10), 1.12, pos=.25 + .02 * t); cuckoo(S, (.85, 0, -.6), u1, -.10, 1.0, t); cuckoo(S, (2.65, 0, -.5), u2, -.28, 1.0, t + 1); q = ss(0, s.dur, t); return S, view(drift((-1.3, 1.9, 5.2), (.4, 1.9, 7.0), ss(s.c(0, 1) - .6, s.c(0, 1) + 1.2, t)), drift((-1.45, 1.3, 0), (.65, 1.12, 0), ss(s.c(0, 1) - .6, s.c(0, 1) + 1.2, t)), radius=5.5, lens=.035)
def face_title(d, w, h, c): d.text((c, h * .39), 'Thirty-Eight', font=font('cap', w * .092), fill=(150, 30, 26, 255), anchor='mm'); d.text((c, h * .60), 'Microseconds', font=font('cap', w * .080), fill=(150, 30, 26, 255), anchor='mm'); d.text((c, h * .685), '三十八微秒', font=font('zh', w * .062), fill=(40, 60, 130, 255), anchor='mm')
@shot
def title(s, t):
    S = Set(); works(S, t, -3.2); R = rx(-.10); clock(S, (0, 0, 0), 2.35, 9.25 + t / 60., R, key='title', fn=lambda d, w, h: dial_(d, w, h, 'few', face_title), hand='blued'); [gear(S, (x, y, -1.2), r, n, t, w, R=rx(pi / 2), h=.09) for x, y, r, n, w in ((-4.0, .9, 1.8, 48, .4), (4.1, -.8, 2.0, 80, -.3), (-3.3, -2.1, 1.25, 24, -.58), (3.4, 2.3, 1.3, 24, .46))]; return S, view(drift((.9, .4, 7.4), (0, .15, 6.6), ss(0, s.dur, t)), (0, -.10, 0), radius=5.6, lens=.05)
ORB = [(ry(a) @ rx(.95), a) for a in (0., 1.05, 2.1, 3.15, 4.2, 5.25)]
def sats(S, c, r, t, k=.8, n=4, col='brass', w=.22, hoops=True):
    P = []
    for i, (R, a) in enumerate(ORB):
        hoops and S.add('hoop', c, (r, r * .55, r), 'steel' if i % 2 else 'brass', R, mat='metal', rough=.25)
        for j in range(n): b = 2 * pi * j / n + w * t + i * .7; p = np.asarray(c) + R @ V(cos(b), 0, -sin(b)) * r; y = unit(p - np.asarray(c)); x = unit(np.cross(V(0, 1, 0), y) + 1e-6); z = np.cross(x, y); P.append((p, y, z)); sat(S, p, np.stack([x, y, z], 1), k, t / 6 + i * .1)
    return P
_bi = {}
def _best(s, C0, c1):
    """The satellite that looks most kindly into the camera while it is being talked about."""
    if 'i' not in _bi: _bi['i'] = int(np.argmax([q[2] @ unit(V(.1, .45, .9)) + .3 * q[1][1] for q in sats(Set(), C0, 2.45, c1 + 2.2, .62)]))
    return _bi['i']
@shot
def clocks(s, t):
    c1, l1 = s.c(0, 1), s.c(1) - .3
    if t < l1:
        S = Set(); works(S, t, -1.4); C0 = V(0, 1.7, 0); earth(S, C0, 1.15, rx(.2) @ rz(-.35) @ ry(.35 * t + 1.)); P = sats(S, C0, 2.45, t, .62)
        u = ss(c1 - .5, c1 + 1.0, t); b = .22 * t + .7 * 1 + 2 * pi * 0 / 4; i = _best(s, C0, c1); p, o, z = P[i]; eye = V(1.2, 2.9, 8.2); e2 = p + z * 1.75 + o * .35 + V(.3, .1, 0); return S, view(drift(eye, e2, u), drift(C0, p, u), radius=lerp(4.6, 1.8, u), centre=drift(C0, p, u), lens=lerp(.05, .02, u), amb=lerp(.5, .8, u), sun=tuple(drift((.55, 1.05, .62), unit(z + V(.35, .45, 0)), u)))
    S = Set(); works(S, t, -.2); T = t - l1; p0, p1 = V(-3.0, 3.0, -.8), V(2.7, .62, .3); R = ry(.5); sat(S, p0, R @ rz(-.2), 1.9, t / 6); phone(S, (3.0, .95, .2), ry(-.55), .85, ('4', 'min', '分钟'), .5); S.rod(p0 + V(.35, -.2, 0), p1, .022, 'brass', mat='metal', rough=.2); [S.ball(lerp(p0 + V(.35, -.2, 0), p1, i / 12), .045, 'steel', mat='metal', rough=.2) for i in range(1, 12)]; v = (T * .42) % 1.25; v < 1 and S.ball(lerp(p0 + V(.35, -.2, 0), p1, v) + V(0, .11, 0), .11, 'pearl', mat='glow', glow=2.4)
    clock(S, (-2.55, 1.05, .7), .62, .0 + T / 60, ry(.25)); clock(S, (.95, 1.05, 1.1), .62, .0 + T / 60 - .055, ry(-.12)); w = s.w(1, 'late') if any(x[0].lower().startswith('late') for x in s.lines[1]['words']) else 0; a = ss(s.c(1, 1) + .2, s.c(1, 1) + .9, t)
    if a > 0: q = V(.55, 2.85 + .5 * (1 - a), .55); S.box(q, (.75, .11, .04), 'maple', rz(-.0), .02); [S.box(q + V(-.7 + .14 * i, .03, .042), (.006, .07 if i % 5 == 0 else .045, .004), 'black') for i in range(11)]; S.card(q + V(0, .33, 0), 1.7, .36, print_('30cm', 1700, 360, lambda d, w_, h: d.text((w_ / 2, h / 2), '30 cm = 0.000 000 001 s', font=font('text', 150), fill=(60, 30, 24, 255), anchor='mm')), I3, .01, 'cream')
    return S, view(drift((.2, 2.3, 7.4), (.5, 2.0, 6.6), ss(0, 7, T)), (.1, 1.55, 0), radius=4.4, lens=.03)
def cage(S, c, r, col, R=I3, a=1., n=5):
    """A sphere one can look through: a cage of wires."""
    c = np.asarray(c, 'f8'); [S.add('wire', c, (r * a, r * 1.1, r * a), col, R @ ry(k * pi / n) @ rx(pi / 2), mat='lacquer', rough=.3) for k in range(n)]; [S.add('wire', c + R @ V(0, r * a * sin(q), 0), (r * a * cos(q), r, r * a * cos(q)), col, R, mat='lacquer', rough=.3) for q in (-.9, -.45, 0, .45, .9)]
@shot
def spheres(s, t):
    S = Set(); works(S, t, -2.6); E = V(0, .1, 0); P = E + unit(V(.25, .75, .62)) * .8; cs = [V(-2.0, 2.4, .3), V(2.1, 2.2, -.2), V(.25, 2.9, 1.5)]; cols = ['wax', 'enamel', 'gold']; t0 = [.3, s.c(0, 1) - .3, s.c(1) - .3]; l2 = s.c(2) - .2
    if t < l2:
        earth(S, E, .8, rx(.3) @ ry(-1.2), False); S.rod(E - V(0, 2.6, 0), E - V(0, .78, 0), .05, 'brass', mat='metal', rough=.2); g = t > s.c(0, 1) + .8; two = t > s.c(1) + .7; S.ball(P, .085, 'pearl', mat='glow', glow=1.8)
        for c, col, q in zip(cs, cols, t0):
            if t > q - .2: u = ss(q, q + .9, t); c = c + V(0, 3 * (1 - ss(q - .2, q + .3, t)), 0); sat(S, c, ry(.2), .95, t / 6); cage(S, c, np.linalg.norm(c - P), col, ry(cols.index(col)), max(u, .02)) if u > 0 else 0
        a, b = cs[0], cs[1]; d = b - a; D_ = np.linalg.norm(d); d = d / D_; ra, rb = np.linalg.norm(a - P), np.linalg.norm(b - P); h = (D_ ** 2 + ra ** 2 - rb ** 2) / (2 * D_); m = a + d * h; rc = math.sqrt(ra ** 2 - h ** 2); u_ = unit(np.cross(d, V(0, 0, 1))); Rc = np.stack([u_, d, np.cross(u_, d)], 1)
        if g: k = ss(s.c(0, 1) + .8, s.c(0, 1) + 1.3, t); S.add('wire', m, (rc * k, rc * 2.2, rc * k), 'pearl', Rc, mat='glow', glow=.6)
        if two:         # the other place: the same point, mirrored in the plane of the three clocks
            nn = unit(np.cross(cs[1] - cs[0], cs[2] - cs[0])); P2 = P - 2 * ((P - cs[0]) @ nn) * nn; k = ss(s.c(1) + .7, s.c(1) + 1.2, t); S.ball(P2, .085 * k, 'pearl', mat='glow', glow=1.8); q = s.c(1, 1) - .1; v = ss(q, q + 1., t); v > 0 and (person(S, P2 + V(.25, -.45 + .06 * sin(t * 1.5), 0), 'pearl', 'dark', -.5, .62, t, arms=(.1, .35), cap='wax', tie='wax'), pizza(S, P2 + V(-.12, .06 + .06 * sin(t * 1.5), .32), .24, rx(.5), t))
        v = ss(s.c(1, 1) - .4, s.c(1, 1) + .9, t); return S, view(drift((.8, 2.0, 11.2), (1.1, 3.6, 10.8), v), drift((0, 1.75, 0), (0, 2.6, 0), v), radius=5.8, lens=.03, amb=.55)
    T = t - l2; rub = s.w(2, 'rubbish') - .1; S = Set(); works(S, t, -.05); phone(S, (-1.25, 1.2, -.2), ry(.35), 1.05, ('4?', 'min', '分钟')); cr = .16 * sin(t * 9) * (T > 1); f = ss(rub, rub + .35, t); clock(S, (.95, .92, .5), .62, .62 + .035 * sin(t * 6) + t * .02, ry(-.2) @ rz(.12 + cr * .35), 'copper', sec=False); S.add('bell', (.70, 1.60 + .10 * f, .45), (.22, .20, .22), 'copper', rz(.35 + f * 1.1), mat='metal', rough=.3); S.add('bell', (1.25 + .5 * f, 1.62 - 1.5 * f * f, .45), (.22, .20, .22), 'copper', rz(-.35 - f * 2.), mat='metal', rough=.3); [S.box((.95 + q * .4, .22, .5), (.035, .18, .035), 'copper', rz(-q * .35), .02, mat='metal', rough=.3) for q in (-1, 1)]
    if t > rub: v = t - rub; g = np.random.default_rng(6); [S.add('gear12' if i % 2 else 'gear24', (1.0 + g.uniform(-.7, 1.1) * min(v * 1.8, 1.4), max(.8 + g.uniform(1, 3) * v - 4.5 * v * v, .03), .9 + g.uniform(.1, 1.3) * min(v * 1.8, 1.4)), (r_, .02, r_), 'brass' if i % 3 else 'steel', rx(g.uniform(-1, 1) * max(1 - v, 0)) @ ry(v * 4), mat='metal', rough=.25) for i in range(9) for r_ in (g.uniform(.07, .16),)]; q = V(1.3, .16, 1.35); S.add('spring', q, (.26, .9, .26), 'steel', rx(-.3 + .2 * sin(v * 14) * math.exp(-v * 2)), mat='metal', rough=.2)
    return S, view(drift((.3, 1.9, 5.4), (.5, 1.5, 4.7), ss(0, 4, T)), (.0, .95, .2), radius=3.4, lens=.035)
@shot
def slow(s, t):
    S = Set(); works(S, t, -.05); l1 = s.c(1) - .2; yr = s.w(0, '1905') if any(x[0].startswith('1905') for x in s.lines[0]['words']) else 1.5; T = max(t - s.c(0, 1) + .3, 0)
    if t < l1:
        einstein(S, (-2.75, 0, .3), .55, 1.25, t, arms=(.35, .1 + .5 * ss(1.2, 1.7, t)), look_=(.35 * sin(t * .8), 0)); counter(S, (-2.7, 2.45, -.4), '1905', 1.15, ry(.25), '1904', ss(yr - .1, yr + .6, t)); clock(S, (.15, 1.35, 0), .52, .05 + T / 14, ry(-.05)); S.rod((.15, 0, -.05), (.15, .82, -.05), .05, 'brass', mat='metal', rough=.2)      # the one that stands still
        c = V(1.0, .05, .1); r = 2.1; [S.add('hoop', c + V(0, .02, 0), (q, q * 1.1, q * .62), 'steel', mat='metal', rough=.2) for q in (r - .12, r + .12)]; a = -(2.4 * T) + 2.; p = c + V(r * cos(a), 0, r * .62 * sin(a)); tw = math.atan2(-(r * .62 * cos(a)) * -1, -r * sin(a) * -1); S.box(p + V(0, .19, 0), (.30, .07, .15), 'wax', ry(-math.atan2(.62 * cos(a), -sin(a)) + 0), .04, mat='lacquer', rough=.2); [S.cyl(p + V(dx, .08, dz), .07, .03, 'black', rx(pi / 2), mat='cloth') for dx in (-.16, .16) for dz in (-.1, .1)]; clock(S, p + V(0, .72, 0), .44, .05 + T / 14 * .86, ry(-.05)); return S, view(drift((-1., 2.3, 6.9), (.1, 2.2, 6.7), ss(0, l1, t)), (-.3, 1.05, 0), radius=4.6, lens=.03)
    T = t - l1; S = Set(); works(S, t, -2.2); C0 = V(-1.4, .9, 0); earth(S, C0, .95, rx(.2) @ rz(-.35) @ ry(.35 * t + 2.)); R, _ = ORB[1]; r = 2.0; S.add('hoop', C0, (r, r * .7, r), 'brass', rx(.35), mat='metal', rough=.25); a = 1.5 * T + 1.2
    for i in range(3): b = a + i * 2 * pi / 3; p = C0 + rx(.35) @ V(cos(b), 0, -sin(b)) * r; sat(S, p, ry(b + pi / 2 - .3), .95, t / 7); [S.rod(C0 + rx(.35) @ V(cos(b - .16 - .05 * j), 0, -sin(b - .16 - .05 * j)) * (r + .10 * (j - 1)), C0 + rx(.35) @ V(cos(b - .34 - .05 * j), 0, -sin(b - .34 - .05 * j)) * (r + .10 * (j - 1)), .012, 'pearl', mat='glow', glow=.3) for j in range(3)]
    k = s.w(1, 'seven') - .3; n = int(np.clip((t - k) / .10, 0, 7)); S.rod((2.5, -2.2, -.2), (2.5, .7, -.2), .06, 'brass', mat='metal', rough=.2); counter(S, (2.5, 1.35, 0), f'−{n}'.rjust(3), 1.75, ry(-.22), lab='μs / day', zh='微秒 / 天'); return S, view((.4, 1.9, 7.2), (.35, .85, 0), radius=4.4, lens=.035, amb=.5)
@shot
def fast(s, t):
    l1 = s.c(1) - .2
    if t < l1:
        S = Set(); works(S, t, -.05); up = s.w(0, 'higher') - .3; T = t; einstein(S, (-2.6, 0, .4), .5, 1.25, t, arms=(.2, .75 if t > up else .2), look_=(.5, -.35 if t > up else 0)); counter(S, (-2.6, 2.45, -.4), '1915', 1.15, ry(.25), '1905', ss(.5, 1.3, t)); S.box((1.25, .10, -.2), (1.5, .12, .7), 'walnut', I3, .03)
        for i, (x, y) in enumerate(((.35, .62), (1.45, 1.75), (2.45, 2.9))): S.rod((x, .2, -.15), (x, y - .4, -.15), .05, 'brass', mat='metal', rough=.2); clock(S, (x, y, 0), .46, .1 + T / 16 * (1 + .22 * i), ry(-.12))
        [S.rod((1.95 + e * .16, .1, .35), (1.95 + e * .16, 3.3, -.35), .03, 'maple') for e in (-1, 1)]; [S.rod((1.79, .35 + .33 * i, .30 - .075 * i), (2.11, .35 + .33 * i, .30 - .075 * i), .022, 'maple') for i in range(9)]; return S, view(drift((-.6, 2.0, 7.2), (.2, 2.5, 7.2), ss(0, l1, t)), (-.1, 1.45, 0), radius=4.8, lens=.03)
    T = t - l1; S = Set(); works(S, t, -2.2); C0 = V(-1.7, -.10, 0); earth(S, C0, 1.15, rx(.2) @ rz(-.35) @ ry(.3 * t + 2.)); top = C0 + V(.5, 3.2 + .04 * sin(t), .3); [S.add('hoop', C0, (q, q * f_, q), 'steel', rx(pi / 2 * .0) @ rx(1.35), mat='metal', rough=.3) for q, f_ in ((1.55, 1.2), (2.05, .8), (2.75, .5), (3.6, .3))]; sat(S, top, ry(.15) @ rz(.06 * sin(t * 1.3)), 1.35, .1 + T / 6); clock(S, C0 + unit(V(.1, .55, .9)) * 1.24, .26, .1 + T / 9, rx(-.5) @ ry(.1)); k = s.w(1, 'forty-five') - .4 if any('forty' in x[0].lower() for x in s.lines[1]['words']) and any(x[0].lower().strip('.,') == 'forty-five' for x in s.lines[1]['words']) else s.e(1) - 1.3; n = int(np.clip((t - k) / .024, 0, 45)); S.rod((2.5, -2.2, -.2), (2.5, .7, -.2), .06, 'brass', mat='metal', rough=.2); counter(S, (2.5, 1.35, 0), f'+{n:02d}', 1.75, ry(-.22), lab='μs / day', zh='微秒 / 天'); return S, view((.4, 2.1, 7.6), (.3, 1.05, 0), radius=4.8, lens=.035, amb=.5)
@shot
def sum_(s, t):
    l1 = s.c(1) - .2
    if t < l1:
        S = Set(); works(S, t, -.05); a, b, c = [s.w(0, x) - .2 for x in ('forty-five', 'seven', 'thirty-eight')] if all(any(q[0].lower().strip('.,') == x for q in s.lines[0]['words']) for x in ('forty-five', 'seven', 'thirty-eight')) else (.4, 1.5, 2.4)
        for x, q, tx, z0 in ((-2.55, a, '45', 1.35), (0, b, '7', 1.35), (2.25, c, '38', 1.75)): u = ss(q, q + .5, t); S.rod((x, 0, -.1), (x, 1.0, -.1), .055, 'brass', mat='metal', rough=.2); counter(S, (x, 1.35, 0), tx.rjust(2), z0, rx(-.05), '  ', u, glow=.0)
        [S.box((-1.32, 1.35, .05), (.20, .035, .035), 'wax', I3, .03, mat='lacquer', rough=.25)] if t > b else 0; [S.box((1.15, 1.35 + e * .10, .05), (.20, .035, .035), 'wax', I3, .03, mat='lacquer', rough=.25) for e in (-1, 1)] if t > c else 0; gear(S, (-1.3, .5, -.7), .62, 24, t, 1.2, R=rx(pi / 2)); gear(S, (1.2, .55, -.7), .78, 24, t, -1.0, 'steel', R=rx(pi / 2)); q = s.c(0, 1); t > q and einstein(S, (lerp(5.2, 3.75, ss(q - .2, q + .8, t)), 0, -.2), -.35, 1.2, t, arms=(.5, .5)); return S, view(drift((0, 2.1, 6.9), (.5, 2.0, 7.9), ss(.8, l1, t)), drift((0, 1.12, 0), (.5, 1.12, 0), ss(.8, l1, t)), radius=4.8, lens=.03)
    S = Set(); works(S, t, -.45); w1, w2, w3 = s.c(1), s.w(1, 'day') - .3 if any(x[0].lower().strip('.,') == 'day' for x in s.lines[1]['words']) else s.c(1, 1), s.w(1, 'week') - .2
    def board(d, w, h):
        d.rectangle((0, 0, w, h), fill=(232, 226, 200, 255)); g = np.random.default_rng(9); [d.line([(x + g.integers(-14, 14), 0), (x + g.integers(-14, 14), h)], fill=(255, 252, 240, 255), width=16) for x in range(60, int(w * .62), 110)]; [d.line([(0, y + g.integers(-14, 14)), (w * .66, y + g.integers(-14, 14))], fill=(255, 252, 240, 255), width=16) for y in range(50, h, 110)]; d.polygon([(w * .66, 0), (w * .70, h * .3), (w * .65, h * .6), (w * .72, h), (w, h), (w, 0)], fill=(74, 134, 184, 255)); [d.arc((x, y, x + 120, y + 60), 200, 340, fill=(190, 220, 236, 255), width=7) for x, y in ((w * .75, h * .2), (w * .85, h * .42), (w * .76, h * .62), (w * .86, h * .8))]; d.line([(w * .17, h * .5), (w * .62, h * .5)], fill=(180, 40, 30, 255), width=9); [d.line([(w * (.17 + .45 * i / 11), h * .47), (w * (.17 + .45 * i / 11), h * .53)], fill=(180, 40, 30, 255), width=7) for i in range(12)]; d.text((w * .40, h * .62), '11 km', font=font('text', 96), fill=(180, 40, 30, 255), anchor='mm')
    R = rx(-pi / 2 + .20); C1 = V(0, .55, .2); q = lambda u, v, z=0.: C1 + R @ V((u - .5) * 6.6, (.5 - v) * 3.3, z); S.box(C1 - R @ V(0, 0, .08), (3.45, 1.80, .08), 'walnut', R, .03); S.card(C1, 6.6, 3.3, print_('board', 1600, 800, board), R, .01, 'cream'); [S.box(q(.13 + dx, .36 + dy, .16), (.14, .16, .16), col, R, .01, mat='lacquer', rough=.4) for dx, dy, col in ((0, 0, 'cream'), (.06, -.06, 'maple'), (-.05, -.09, 'rose'))]; S.box(q(.13, .36, .40), (.12, .12, .12), 'wax', R @ rx(pi / 4), .01, mat='lacquer', rough=.3)
    u1, u2 = ss(w1 + 1.2, w1 + 3.2, t), ss(w3, w3 + 1.5, t); x = lerp(lerp(.17, .62, u1), .86, u2); v = .5 + .03 * sin(t * 9) * (0 < u1 < 1); y0 = 0. if u2 < 1 else -.10; bob = .05 * sin(t * 3) * (u2 >= .9); p = q(x, v, .06 + bob); scooter(S, p + V(0, -.12 * ss(.6, 1, u2), 0), 0, .95, t, 1. if 0 < u1 < 1 or 0 < u2 < 1 else 0.); l_ = (t - w1) * .9; 0 < l_ < 1 and S.ball(q(lerp(.17, .62, l_), .5, .12), .10, 'pearl', mat='glow', glow=2.5)
    if u2 > .6: [S.add('hoop', q(.86, .5, .03), (k * .55, k * .8, k * .55), 'pearl', R @ rx(pi / 2), mat='lacquer', rough=.2) for k in (((t * .7 + i / 3) % 1) * 1.6 + .2 for i in range(3))]
    d_ = '0' if t < w1 + 3.2 else '1' if u2 < .5 else '7'; km = f'{round(11.4 * u1 + (79.9 - 11.4) * u2):02d}'; counter(S, (-1.5, 2.35, -1.55), km, 1.25, rx(-.05), lab='km', zh='公里'); counter(S, (1.3, 2.35, -1.55), d_, 1.25, rx(-.05), lab='day', zh='天'); return S, view(drift((-.4, 3.4, 7.3), (.7, 3.1, 7.0), ss(w1, s.dur, t)), drift((-.2, 1.12, 0), (.5, 1.12, 0), ss(w1, s.dur, t)), radius=5.0, lens=.03)
SCENES['sum'] = sum_; SCENES.pop('sum_')
@shot
def wrong(s, t):
    l2 = s.c(2) - .2
    if t < l2:
        S = Set(); works(S, t, -.05); q = s.c(1); u = np.clip((t - q) / (s.e(1) - q), 0, 1); tx = '10.23000000000' if t < s.c(0, 1) else '10.23000000000'; new = '10.22999999543'; k = int(3 + u * 11.2) if t > q - .1 else 0; tx = new[:k] + tx[k:] if k else tx; counter(S, (0, 2.35, -.5), tx, .98, rx(.04), lab='MHz', zh='兆赫'); [S.rod((x, 0, -.6), (x, 2.0, -.6), .06, 'brass', mat='metal', rough=.2) for x in (-1.5, 1.5)]
        clock(S, (.55, .82, .2), .72, .08 + t / 20, ry(-.12) @ rx(-.10)); S.add('spring', (1.75, .30, .6), (.42 * (1 + .06 * sin(t * 9)), .8, .42 * (1 + .06 * sin(t * 9))), 'steel', rx(-.2), mat='metal', rough=.2); einstein(S, (-1.35, 0, .3), .75, 1.1, t, arms=(.25, .28 + .05 * sin(t * 8)), look_=(.1, .15)); a = V(-.80, 1.12, .55); S.rod(a, V(-.10, .98, .62), .028, 'steel', mat='metal', rough=.2); S.rod(a - V(.28, -.03, 0), a, .05, 'wax', mat='lacquer', rough=.3); screw(S, (-.06, .97, .62), .08, t * 2); return S, view(drift((.2, 1.9, 6.2), (0, 1.9, 5.7), ss(0, l2, t)), (.05, 1.35, 0), radius=3.8, lens=.03)
    T = t - l2; S = Set(); works(S, t, -2.2); C0 = V(-.4, -.6, 0); earth(S, C0, 1.25, rx(.2) @ rz(-.35) @ ry(.3 * t + 2.)); u = ss(0, 1.6, T); p = C0 + V(.55, lerp(1.35, 3.0, u), .55); S.rod(C0 + V(.5, 1.1, .4), p, .03, 'steel', mat='metal', rough=.2); sat(S, p, ry(.1), 1.5, .1 + t / 6); ok = ss(1.3, 1.7, T); ok > 0 and (S.rod(p + V(.95, .02, .2), p + V(1.12, -.16 * ok, .2), .045, 'leaf', mat='lacquer', rough=.2), S.rod(p + V(1.12, -.16, .2), p + V(1.12 + .36 * ok, -.16 + .42 * ok, .2), .045, 'leaf', mat='lacquer', rough=.2)); [S.add('hoop', C0, (q, q * .8, q), 'brass', rx(1.35), mat='metal', rough=.3) for q in (3.0,)]; return S, view((.4, 1.9, 7.2), (.2, 1.0, 0), radius=4.6, lens=.035, amb=.5)
@shot
def switch(s, t):
    S = Set(); works(S, t, -.05); l1, l2 = s.c(1), s.w(2, 'switched') - .1; on = ss(l2, l2 + .45, t); S.box((.3, .95, -.55), (1.55, .95, .12), 'walnut', I3, .04); S.box((.3, .95, -.42), (1.40, .82, .03), 'brass', I3, .02, mat='metal', rough=.3)
    def lab(d, w, h): d.rounded_rectangle((0, 0, w, h), 30, fill=(246, 238, 218, 255)); d.text((w * .5, h * .16), 'Einstein', font=font('cap', 92), fill=(40, 90, 50, 255), anchor='mm'); d.text((w * .5, h * .30), '要', font=font('zh', 80), fill=(40, 90, 50, 255), anchor='mm'); d.text((w * .5, h * .72), 'no Einstein', font=font('cap', 74), fill=(150, 30, 26, 255), anchor='mm'); d.text((w * .5, h * .86), '不要', font=font('zh', 80), fill=(150, 30, 26, 255), anchor='mm')
    S.card((1.05, .95, -.385), .95, 1.40, print_('sw', 640, 940, lab), I3, .008, 'cream'); piv = V(-.15, .95, -.36); a = lerp(-.95, .95, on) + .06 * sin(t * 40) * hop((t - l2 - .4) / .3); S.cyl(piv, .20, .06, 'steel', rx(pi / 2), mat='metal', rough=.2); tip = piv + V(.10, .62 * sin(a), .55 * cos(a) + .1); S.rod(piv, tip, .05, 'steel', mat='metal', rough=.2); S.ball(tip, .12, 'wax', mat='lacquer', rough=.15); S.ball((-.72, 1.45, -.33), .10, 'leaf' if on > .5 else 'dark', mat='glow' if on > .5 else 'glass', glow=1.6)
    day = int(np.clip((t - l1) / (l2 - .5 - l1) * 20, 0, 20)) if t > l1 else 0; n = day * 38; y = 2.75; counter(S, (-.75, y, -.6), f'{day:02d}', 1.05, rx(.05), lab='day', zh='天'); counter(S, (1.35, y, -.6), f'{n:03d}', 1.05, rx(.05), lab='μs', zh='微秒', glow=.0); [S.rod((x, 1.8, -.7), (x, 2.5, -.7), .045, 'brass', mat='metal', rough=.2) for x in (-.75, 1.35)]
    for i, (x, z, c, h_, g_) in enumerate(((-2.95, .5, 'green', 'dark', True), (-2.05, .95, 'blue', 'walnut', False), (-1.35, .35, 'wine', 'grey', True))): sh = .35 * sin(t * 6 + i) * (s.c(0) < t < s.c(0, 1) - .2) ; person(S, (x, 0, z), c, h_, .55 + .1 * i, 1.0, t + i, look_=(sh + (.3 if t < l2 else .45), 0 if t < l2 else -.05), glasses=g_, arms=(.05, .05) if t < l2 + .3 else (.7, .7) if i == 1 else (.2, .2), blink=((t + i) % 2.9) < .12)
    cuckoo(S, (3.05, 0, -.2), ss(l2 + .35, l2 + .85, t), -.35, .95, t); return S, view(drift((-.7, 2.4, 7.6), (.5, 2.2, 7.0), ss(0, s.dur, t)), drift((-.3, 1.45, 0), (.45, 1.4, 0), ss(l2 - 1, l2 + .5, t)), radius=5.0, lens=.03)
@shot
def head(s, t):
    l1 = s.c(1) - .2; S = Set()
    if t < l1:
        works(S, t, -.05); lift = ss(s.w(0, 'lifted') - .2, s.c(0, 1) + .8, t); T = t; h = .55 * lift
        for x, y, w in ((-1.15, 0, 1.), (1.15, h, 1. + .16 * lift)): S.box((x, .32 + y, 0), (.62, .05, .45), 'maple', I3, .02); clock(S, (x, 1.02 + y, 0), .58, .05 + T / 18 + (w - 1) * max(t - 2, 0) / 5, ry(-.1 * np.sign(x)))
        [S.rod((-1.15 + e * .45, 0, 0), (-1.15 + e * .45, .3, 0), .05, 'brass', mat='metal', rough=.2) for e in (-1, 1)]; a = .30 + .5 * lift; [(S.rod((1.15 - .42, .03 + .14 * k * 0, z), (1.15 + .42, .28 + h, z), .03, 'steel', mat='metal', rough=.2), S.rod((1.15 + .42, .03, z), (1.15 - .42, .28 + h, z), .03, 'steel', mat='metal', rough=.2)) for k, z in enumerate((-.3, .3))]; q = V(2.35, .02, .1); S.box(q + V(0, (.33 + h) / 2 + .0, 0), (.05, (.33 + h) / 2, .02), 'maple', I3, .01); lift > .9 and S.card((2.15, 1.95, .1), .95, .34, print_('33', 1000, 360, lambda d, w, h_: d.text((w / 2, h_ / 2), '33 cm', font=font('text', 200), fill=(150, 30, 26, 255), anchor='mm')), ry(-.2), .01, 'cream'); person(S, (-3.0, 0, .3), 'pearl', 'dark', .7, 1.2, t, arms=(.1, .2 + .3 * lift), glasses=True, look_=(.2, 0)); return S, view(drift((-.6, 1.9, 6.7), (.1, 1.9, 6.5), ss(0, l1, t)), (-.25, 1.05, 0), radius=4.4, lens=.03)
    T = t - l1; q = s.c(1, 1) - .3; works(S, t, -2.9); S.box((0, -.1, -.5), (5.5, .10, 1.9), 'maple', I3, .02); S.box((0, -1.6, -2.3), (5.5, 1.5, .08), V(.16, .13, .12), I3, .02, mat='cloth'); u = ss(q, q + 1.0, t)
    person(S, (-1.2, 0, .1), 'wine', 'walnut', .15, 2.0, t, arms=(.1, .1), look_=(.2 * sin(t), -.1)); clock(S, (-1.2, 3.12, .05), .30, .1 + T / 9 * 1.1, I3); clock(S, (-.10, .32, .75), .30, .1 + T / 9, I3); [S.box((.9, 2.75 - i * 2.2, .1), (.03, .03, .03), 'wax') for i in (0,)] if 0 else 0; c = V(1.15, -1.28, .1); gear(S, c, 1.0, 48, t, -2.4 if u > 0 else 0., R=rx(pi / 2), h=.28); S.rod(c - V(0, 0, 1.), c + V(0, 0, .5), .10, 'steel', mat='metal', rough=.2); b = .05 * abs(sin(t * 11)); person(S, c + V(0, -.80 + b, .15), 'leaf', 'dark', .9, 1.0, t, arms=(.3 + .4 * sin(t * 11), .3 - .4 * sin(t * 11)), tie='pearl'); clock(S, (2.95, -1.05, .3), .42, .1 + T / 14, I3, 'copper')
    return S, view(drift((-.3, 2.0, 7.2), (.6, .3, 10.4), u), drift((-.7, 1.65, 0), (.35, .02, 0), u), radius=lerp(4.6, 6.0, u), centre=V(0, .2, 0), lens=.03, sun=(.35, lerp(1., .50, u), .95))
@shot
def end(s, t):
    S = Set(); l1, l2 = s.w(1, 'door') - .4, s.c(2) - .5; works(S, t, -.05); op = ss(l1 + .1, l1 + .9, t)
    if t < l1 - .3:
        g = np.random.default_rng(21); 
        for i in range(17): x, y = -4.4 + (i % 6) * 1.75 + (.85 if (i // 6) % 2 else 0), .75 + (i // 6) * 1.35; z = -1.6 + .35 * (i % 3); r = .40 + .18 * g.random(); clock(S, (x, y, z), r, g.uniform(0, 12) + t / 60 * g.uniform(.7, 1.4), ry(-.06 * x), ('brass', 'steel', 'copper')[i % 3], sec=False); S.rod((x, 0, z - .12), (x, y - r, z - .12), .03, 'brass', mat='metal', rough=.25)
        phone(S, (0, .92, 1.6), rx(-.06) @ ry(.25 * sin(t * .7)), .72, ('0', 'min', '分钟'), .99); einstein(S, (-1.35, 0, 1.5), .35, .95, t, arms=(.4, .4), look_=(.4 * sin(t * .9), -.15)); return S, view(drift((-.5, 1.9, 7.6), (.4, 1.7, 6.6), ss(0, l1, t)), (0, 1.45, 0), focus=(0, 1.2, 1.4), radius=5.2, lens=.05)
    S.box((-4.80, 2.5, -1.6), (4.0, 2.6, .10), 'felt', I3, .02, mat='cloth'); S.box((4.80, 2.5, -1.6), (4.0, 2.6, .10), 'felt', I3, .02, mat='cloth'); S.box((0, 3.9, -1.6), (.85, 1.2, .10), 'felt', I3, .02, mat='cloth'); [S.box((x, 1.38, -1.5), (.07, 1.40, .10), 'cream', I3, .02, mat='lacquer', rough=.4) for x in (-.85, .85)]; S.box((0, 2.76, -1.5), (.92, .07, .10), 'cream', I3, .02, mat='lacquer', rough=.4); Rd = ry(-1.75 * op); S.box(V(-.78, 1.34, -1.55) + Rd @ V(.78, 0, 0) * 1., (.76, 1.32, .04), 'wax', Rd, .02, mat='lacquer', rough=.25); S.box((0, 1.4, -5.6), (4.5, 3.2, .05), V(.95, .72, .38), I3, .02, mat='glow', glow=.25 * op)
    w = ss(l1 + .7, l2 + .6, t); p = V(lerp(-.2, .15, w), 0, lerp(-4.3, .55, w)); scooter(S, p + V(-1.75, 0, -.9 + .2 * w) if 0 else V(2.75, 0, -.6), 2.6, 1.0, t, 0, rider=False) if t > l2 else 0; person(S, p + V(0, .05 * abs(sin(t * 8)) * (0 < w < 1), 0), 'blue', 'dark', .0, 1.2, t, cap='wax', arms=(-.15, -.15), look_=(0, .05), tie='cream', blink=(t % 2.7) < .12); r = .62; q = p + V(0, .80, .92); S.box(q - V(0, .07, 0), (.68, .025, .68), 'cream', rx(.34), .01); pizza(S, q, r, rx(.34), t); f = ss(l2 + 1.2, l2 + 1.8, t); f > 0 and clock(S, q + V(.92, .75 + .4 * (1 - f), .1), .34 * f, .1 - .012 + t / 60, ry(-.15)); f > 0 and clock(S, (-2.0, 2.55, -1.38), .42, .1 + t / 60, I3)
    for i in range(9): v = (t * .45 + i / 9) % 1; S.ball(q + V(.35 * sin(i * 2.4) + .06 * sin(t * 2 + i), .15 + .75 * v, .25 * cos(i * 1.7)), .022 * (1 - v) + .006, 'pearl', mat='glow', glow=.05)
    return S, view(drift((-.6, 2.3, 6.4), (.35, 2.45, 5.3), ss(l2 - .6, s.dur, t)), drift((0, 1.45, -.8), (.15, 1.42, .3), ss(l2 - .6, l2 + 1.2, t)), radius=4.4, lens=.03, sun=(.45, .55, 1.0))
def face_end(d, w, h, c): d.text((c, h * .40), 'Uio', font=font('cap', w * .125), fill=(150, 30, 26, 255), anchor='mm'); d.text((c, h * .62), 'Claude', font=font('cap', w * .125), fill=(150, 30, 26, 255), anchor='mm')
@shot
def credit(s, t):
    S = Set(); works(S, t, -3.2); clock(S, (0, 0, 0), 2.35, 9.25 + t / 60., rx(-.10), key='endd', fn=lambda d, w, h: dial_(d, w, h, 'few', face_end)); [gear(S, (x, y, -1.2), r, n, t, w, R=rx(pi / 2), h=.09) for x, y, r, n, w in ((-4.0, .9, 1.8, 48, .4), (4.1, -.8, 2.0, 80, -.3), (-3.3, -2.1, 1.25, 24, -.58), (3.4, 2.3, 1.3, 24, .46))]; pizza(S, (3.0, -1.55, 1.3), .75, rx(.55) @ ry(t * .2), t); return S, view(drift((0, .15, 6.6), (-.7, .3, 7.2), ss(0, s.dur, t)), (.15, -.15, 0), radius=5.6, lens=.05)
