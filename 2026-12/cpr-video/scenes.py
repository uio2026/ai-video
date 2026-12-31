"""One function for each shot: where the camera stands, what lies in the room, and what is written on its walls."""
from look import *
from things import CH, lying
X0, Y0 = AT; PLASTER, SHADE = (.86, .84, .81), (.62, .60, .60)
# ---------------------------------------------------------------- lettering and pictures
def title(c):
    for i, tx in enumerate(('Until', 'Somebody', 'Comes')): text(c, tx, 0, 330 + 335 * i, latin(400, 800))
    text(c, '直到有人来', 1010, 330, chinese(170, 700), (190, 30, 42))
def number(big, small, zh):
    def f(c): text(c, big, 0, 520, latin(620, 800)); text(c, small, 12, 650, latin(104, 600)); text(c, zh, 12, 780, chinese(84, 600), (80, 76, 86))
    return f
def screen(sec, on):
    def f(c):
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeWH(420, 880), 44, 44), paint((24, 30, 40)))
        text(c, 'Emergency call', 210, 190, latin(50, 600), (240, 244, 250), .5); text(c, '急救电话', 210, 258, chinese(40, 500), (168, 180, 196), .5); text(c, f'{sec // 60:02d}:{sec % 60:02d}' if sec >= 0 else '· · ·', 210, 400, latin(96, 700), (240, 244, 250), .5)
        c.drawCircle(210, 590, 74, paint((240, 244, 250) if on else (58, 68, 84))); p = skia.Path(); p.moveTo(176, 574); p.lineTo(194, 574); p.lineTo(218, 552); p.lineTo(218, 628); p.lineTo(194, 606); p.lineTo(176, 606); p.close(); k = (24, 30, 40) if on else (220, 226, 236); c.drawPath(p, paint(k)); q = paint(k); q.setStyle(skia.Paint.kStroke_Style); q.setStrokeWidth(7); [c.drawArc(skia.Rect.MakeLTRB(214 - r, 590 - r, 214 + r, 590 + r), -38, 76, False, q) for r in (24, 40)]
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(120, 760, 180, 60), 30, 30), paint((214, 44, 52)))
    return f
def ruler(c):
    c.drawRect(skia.Rect.MakeWH(240, 1200), paint((236, 206, 150))); c.drawRect(skia.Rect.MakeXYWH(0, 480, 240, 80), paint((214, 26, 40), .92))
    for i in range(0, 121): y = 80 + 8 * i + 0.; L = 96 if i % 10 == 0 else 66 if i % 5 == 0 else 40; c.drawRect(skia.Rect.MakeXYWH(240 - L, y - 1.6, L, 3.2), paint((40, 34, 34) if not 50 <= i <= 60 else PAPER))
    for i in range(0, 13): text(c, str(i), 116, 80 + 80 * i + 22, latin(58, 700), (40, 34, 34) if i not in (5, 6) else PAPER, 1.)
def boxlabel(c):
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeWH(800, 640), 60, 60), paint((0, 132, 92))); p = skia.Path(); p.moveTo(400, 520); p.cubicTo(120, 330, 130, 130, 270, 120); p.cubicTo(340, 118, 385, 160, 400, 205); p.cubicTo(415, 160, 460, 118, 530, 120); p.cubicTo(670, 130, 680, 330, 400, 520); p.close(); c.drawPath(p, paint(PAPER)); q = skia.Path(); [q.moveTo(*x) if i == 0 else q.lineTo(*x) for i, x in enumerate(((432, 170), (330, 330), (396, 330), (368, 450), (476, 280), (408, 280)))]; q.close(); c.drawPath(q, paint((0, 132, 92))); text(c, 'AED', 400, 612, latin(84, 800), PAPER, .5)
def padlabel(k):
    def f(c):
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeWH(360, 480), 50, 50), paint((246, 246, 244))); q = paint((60, 92, 128)); q.setStyle(skia.Paint.kStroke_Style); q.setStrokeWidth(9); q.setStrokeCap(skia.Paint.kRound_Cap); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(90, 90, 180, 250), 60, 60), q); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(*((112, 130) if k == 0 else (202, 235)), 48, 66), 12, 12), paint((214, 26, 40))); text(c, str(k + 1), 180, 440, latin(80, 800), (60, 92, 128), .5)
    return f
def panel(c):
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeWH(1000, 840), 50, 50), paint((226, 230, 232))); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(80, 90, 480, 300), 24, 24), paint((40, 54, 60))); [c.drawCircle(150 + 40 * (i % 9), 500 + 40 * (i // 9), 9, paint((90, 98, 104))) for i in range(36)]; c.drawCircle(780, 300, 128, paint((0, 132, 92))); c.drawCircle(780, 640, 108, paint((236, 120, 30)))
    p = skia.Path(); [p.moveTo(*x) if i == 0 else p.lineTo(*x) for i, x in enumerate(((800, 570), (740, 655), (780, 655), (764, 716), (824, 628), (784, 628)))]; p.close(); c.drawPath(p, paint(PAPER))
def beatline(k):
    def f(c):
        q = paint((120, 240, 190)); q.setStyle(skia.Paint.kStroke_Style); q.setStrokeWidth(7); p = skia.Path(); p.moveTo(10, 130)
        for i in range(1, 47): x = i * 10; p.lineTo(x, 130 + (34 * math.sin(i * 1.1 + k * .8) + 22 * math.sin(i * 2.3 + k * 1.7)))
        c.drawPath(p, q)
    return f

# ---------------------------------------------------------------- things
def hands(t, d, rise=0., second=False, side=0., apart=0.):
    """Two hands on the cushion, one on the other, going down with it. rise lifts them off."""
    z = 2 * CH * .97 - d + .3 + rise; k = SHADE if second else PLASTER; M = move(X0 + side, Y0 + (2.5 if not second else -2.5), z) @ rot(2, 180. if second else 0.); L = rot(0, -.6 * d); o = []
    o.append(thing('low', M @ move(-1.2, 0, 0) @ rot(2, -14) @ rot(1, 11.), k, .35)); o.append(thing('high', M @ move(1.6, -.6, 3.4 + apart) @ rot(2, 14) @ rot(1, -11.), k, .35)); return o
def handpair(t, d):
    """Whoever is pressing now. At the change the first pair leaves on one beat and the second one is there on the next."""
    c = cues()['change']; a = ss(c - .02, c + BEAT * 1.0, t); b = ss(c - BEAT * .95, c - .05, t); o = []
    if a < 1: o += hands(t, d if t < c + .1 else 0., 34 * a, side=-30 * a)
    if b > 0: o += hands(t, d if t > c - .1 else 0., 34 * (1 - b), True, 30 * (1 - b))
    return o
def phone(t, a=1.):
    c = cues(); p = np.array([-122 - 60 * (1 - a), 20., .1]); M = move(*p) @ rot(2, 24. + 60 * (1 - a)); sec = int(t - c['ring']) if t > c['ring'] else -1; on = t > c['call'] + .55; return [thing('phone', M, (.16, .17, .20), 1.), card(('screen', sec, on), lambda: art(420, 880, screen(sec, on)), M @ move(-3.45, -7.35, .90), 1.05, 6.9, 14.7)]
def aed(t, op, pads=0., k=0., d=0.):
    """The box, its lid, and the pads on their way to the chest."""
    P = np.array([30., 34., 0.]); M = move(*P) @ rot(2, -16.); H_ = M @ move(0, 11.5, 8.2) @ rot(0, -112. * op) @ move(0, -11.5, 0.); o = [thing('case', M, (.88, .89, .88), .8), thing('lid', H_, (.88, .89, .88), .8), card('aed', lambda: art(800, 640, boxlabel), H_ @ move(-10, -8, 2.66), None, 20, 16), card('panel', lambda: art(1000, 840, panel), M @ move(-12.5, -10.5, 8.06), None, 25, 21)]
    if op > .5 and k > 0: j = int(t * 12); o.append(card(('beat', j), lambda: art(480, 300, beatline(j)), M @ move(-10.5, .6, 8.12), 1.6 * k, 12, 7.5))
    for i, (x, y, r, z) in enumerate(((-13.5, 11., 20., 15.0), (14.5, -10., 12., 14.9))):
        u = ss(i * .30, .62 + i * .30, pads); a = P + (-6 + 7 * i, 2, 10.5); b = np.array([X0 + x, Y0 + y, z]); q = a + (b - a) * u + (0, 0, 22 * math.sin(math.pi * u))
        if u >= 1:                                                               # stuck on: it follows the cloth
            g, h = np.meshgrid(np.linspace(0, 1, 13), np.linspace(0, 1, 15), indexing='ij'); c_, s_ = math.cos(math.radians(r)), math.sin(math.radians(r)); px, py = (g - .5) * 9.4, (h - .5) * 12.6; X, Y = x + px * c_ - py * s_, y + px * s_ + py * c_; v = np.stack([X + X0, Y + Y0, lying(X, Y, d) + .28], -1).reshape(-1, 3); f = sheet(13, 15); o.append(dict(name=f'stuck{i}', net=(v, f, normals(v, f), np.stack([g, h, 0 * g], -1).reshape(-1, 3)), M=np.eye(4), col=(1, 1, 1), gloss=.4, kind=2, tex=(('pad', i), lambda i=i: art(360, 480, padlabel(i))))); continue
        if pads > 0: N_ = move(*q) @ rot(2, r) @ rot(0, (6 if i else -9) * u) @ rot(1, (14 if i else -14) * u); o += [thing('pad', N_, (.93, .93, .92), .3), card(('pad', i), lambda i=i: art(360, 480, padlabel(i)), N_ @ move(-4.5, -6., .36), None, 9., 12.)]
    return o
def wall(key, draw, w, h, rect, al=1., on=1): return (key, lambda: art(w, h, draw), on, rect, al)

# ---------------------------------------------------------------- the shots
class Q:
    def __init__(s, cam, things=(), **k): s.cam, s.things, s.k = cam, list(things), k
def drift(t, a, b, D): return mixv(a, b, clamp(t / D))
def leaf(o): a = 104. * o; w = DOOR[1] - DOOR[0]; return [thing('leaf', move(DOOR[1], HI[1] - 1., 0) @ rot(2, a) @ scale(w, 4., DOOR[2]) @ move(-.5, .5, 0), (.92, .91, .90), .5), thing('knob', move(DOOR[1], HI[1] - 1., 0) @ rot(2, a) @ move(-w + 8, -3.5, 100) @ rot(0, 90) @ scale(.7, .7, .6), (.72, .62, .42), 1.)]
def fetch(s, t):
    c = cues(); f = c['land'] - s.start; u = clamp((t - f + .42) / .42); fall = 230 * (1 - u * u) if t < f else 0.; b = math.exp(-(t - f) * 5.) * math.sin((t - f) * 21.) if t >= f else 0.
    return Q(Cam(drift(t, (-168, -205, 52), (-140, -172, 58), s.dur), drift(t, (4, 300, 44), (-14, 220, 34), s.dur), 40, focus=300 if t < f - 1 else 230, aper=6), [], press=max(b, 0) * 3.2, puff=max(-b, 0) * .16, cush=t > f - .5, lift=fall, turn=20 * (1 - u) if t < f else 0.)
def title_(s, t): return Q(Cam(drift(t, (-216, 268, 112), (-206, 300, 116), s.dur), drift(t, (260, 402, 142), (260, 396, 142), s.dur), 45, aper=5), decals=[wall('title', title, 2060, 1100, (654, 58, 139, 333), ss(.1, .7, t))])
def call(s, t):
    c = cues(); a = ss(c['call'] - s.start - .7, c['call'] - s.start, t); g = s.c(4) + .15; gasp = max(math.sin(clamp((t - g) / .62) * math.pi), 0) * .20 + max(math.sin(clamp((t - g - .72) / .5) * math.pi), 0) * .06
    k = s.c(3); e = keys(t, (0, (52, -112, 74)), (s.c(1), (20, -118, 82)), (s.c(1, 1) + 1.5, (-104, -28, 56)), (k, (-102, -30, 52)), (k + 1.6, (40, -58, 34)), (s.dur, (28, -64, 32))); to = keys(t, (0, (-56, 52, 8)), (s.c(1), (-70, 50, 6)), (s.c(1, 1) + 1.5, (-111, 26, 0)), (k, (-109, 28, 0)), (k + 1.6, (-60, 44, 10)), (s.dur, (-60, 44, 10)))
    return Q(Cam(e, to, 33, aper=8), phone(t + s.start, a) if a > 0 else [], puff=gasp)
def hands_(s, t):
    lo = s.c(2) - .3; a = ss(.1, s.w(0, 'middle') + .2, t); top = ss(s.c(0, 1) - .3, s.c(0, 1) + .5, t); lean = ss(s.c(1, 1) - .1, s.c(1, 1) + 1.0, t) * (1 - ss(s.c(2) - .8, s.c(2) - .1, t)); d = 2.2 * lean + 5.5 * ss(s.c(2) + .1, s.c(2) + 1.7, t) * (1 - ss(s.c(3) + .7, s.c(3) + 2.2, t)); j = s.c(4) + .2
    H = hands(t, d, 40 * (1 - a) + 46 * ss(s.c(4, 1) + .3, s.c(4, 1) + 1.6, t), apart=26 * (1 - top)); r = ss(lo - .2, lo + .8, t) * (1 - ss(s.c(3, 0) + 2.4, s.c(3) + 3.2, t)); X = H + phone(t + s.start)
    if r > 0: X.append(card('ruler', lambda: art(240, 1200, ruler), move(X0 - 31.5, Y0 - 3., 16.2 + 1.0 + 26 * (1 - r)) @ rot(0, 90) @ move(0, -15., 0), None, 3., 15.))
    cam = Cam(keys(t, (0, (-20, -72, 74)), (s.c(1), (-4, -74, 64)), (lo - .1, (-6, -76, 60)), (lo + 1.3, (-58, -72, 22)), (s.c(3) + 2.4, (-56, -70, 23)), (j + .9, (44, -84, 52)), (s.dur, (40, -92, 50))), keys(t, (0, (-60, 40, 19)), (s.c(1), (-60, 38, 28)), (lo - .1, (-60, 38, 28)), (lo + 1.3, (-66, 36, 16)), (s.c(3) + 2.4, (-66, 36, 16)), (j + .9, (-60, 42, 14))), 34, aper=9); return Q(cam, X, press=d)
def eyes(t, sway=0.): return Cam((X0 + 44 + sway, Y0 - 62, 118), (X0 + 26, Y0 + 150, 0), 46, focus=190, aper=4)
def pressing_(s, t, cam, extra=(), **k): T_ = s.start + t; d = depth(T_); return Q(cam, handpair(T_, d) + phone(T_) + list(extra), press=d, **k)
def beat(s, t):
    T_ = s.start + t; c = cues(); b = c['begin'] - s.start; a = ss(b - 1.9, b - .7, t)
    if t < s.c(1) - .2: return Q(Cam(drift(t, (-120, -40, 92), (-104, 10, 96), 7), (-52, 1040, 168), 20, focus=1000, aper=7), [*hands(T_, 0, 40), *phone(T_)], decals=[wall('110', number('110', 'a minute', '每分钟'), 1300, 820, (30 - 272, 92, 30 - 272 + 254, 252), ss(s.c(0, 1) - .1, s.c(0, 1) + .5, t), 3)])
    d = depth(T_)
    if t < s.c(2) - .2: return Q(eyes(t), hands(T_, d, 38 * (1 - a)) + phone(T_), press=d)
    if t < s.c(3, 1) - .25: u = t - s.c(2); return pressing_(s, t, Cam(drift(u, (150, -70, 150), (176, 10, 164), 9), drift(u, (-34, 150, 14), (-22, 210, 26), 9), 42, aper=6))
    if t < s.c(4) - .2: u = t - s.c(3, 1); return pressing_(s, t, Cam(drift(u, (-96, -20, 84), (-84, 40, 88), 4), (66, 960, 84), 34, focus=700, aper=7))
    u = t - s.c(4); return pressing_(s, t, Cam(drift(u, (-150, 330, 186), (-120, 560, 196), 7), drift(u, (20, 560, 40), (62, 800, 64), 7), 46, focus=260, aper=7))
def stop(s, t):
    T_ = s.start + t; d = depth(T_); cam = Cam(drift(t, (-206, -214, 118), (-196, -196, 114), s.c(3)), drift(t, (20, 330, 12), (20, 340, 14), s.c(3)), 44, focus=420, aper=4)
    if t > s.c(3) - .2: u = t - s.c(3); cam = Cam(drift(u, (-190, 60, 150), (-170, 300, 190), 12), drift(u, (0, 250, 14), (44, 560, 50), 12), 44, aper=6)
    return Q(cam, hands(T_, d) + phone(T_), press=d)
def fears(s, t):
    a, b, c, d = s.c(1) - .2, s.c(2) - .2, s.c(3) - .2, s.c(4) - .2
    if t < a: cam = Cam((-4, -78, 66), (-60, 40, 20), 36, aper=9)
    elif t < b: u = t - a; cam = Cam(drift(u, (-22, -30, 40), (-30, -26, 37), 7), (-62, 36, 14), 32, aper=11)
    elif t < c: u = t - b; cam = Cam(drift(u, (-238, 250, 100), (-226, 330, 110), 10), drift(u, (20, 330, 52), (50, 420, 70), 10), 46, focus=250, aper=6)
    elif t < d: cam = eyes(t)
    else: u = t - d; cam = Cam(drift(u, (-186, -40, 30), (-178, -52, 32), 8), (-90, 44, 14), 34, aper=8)
    return pressing_(s, t, cam)
def tired(s, t):
    c = cues(); a, b, k = s.c(1, 1) - .3, s.c(2) - .2, s.c(3) - .2
    if t < a: u = t; cam = Cam(drift(u, (40, -62, 46), (30, -56, 44), 5), (-60, 38, 20), 34, aper=10)
    elif t < b: u = t - a; cam = Cam(drift(u, (-170, 330, 140), (-160, 370, 136), 5), (20, 620, 14), 46, focus=320, aper=6)
    elif t < k: u = t - b; cam = Cam(drift(u, (-150, -150, 96), (-120, -140, 90), 13), drift(u, (-20, 260, -14), (-20, 220, -14), 13), 42, focus=320, aper=5)
    elif t < s.c(4) - .3: u = t - k; cam = Cam(drift(u, (28, -86, 58), (18, -82, 56), 12), (-60, 40, 24), 38, aper=8)
    else: u = t - s.c(4); cam = Cam(drift(u, (178, 130, 176), (190, 230, 186), 4), drift(u, (-10, 330, 30), (16, 450, 44), 4), 46, aper=6)
    return pressing_(s, t, cam)
def box(s, t):
    T_ = s.start + t; c = cues(); d = depth(T_); op = ss(s.c(0, 1) - .3, s.c(0, 1) + .8, t); pads = ss(s.c(1, 1) - .3, s.c(1, 1) + 2.6, t); inn = ss(.0, .9, t); free = ss(c['analyse'] - s.start + .15, c['analyse'] - s.start + .9, t) * (1 - ss(c['resume'] - s.start - .75, c['resume'] - s.start - .1, t)); X = [dict(x, M=move(130 * (1 - inn), -30 * (1 - inn), 0) @ x['M']) for x in aed(T_, op, pads, ss(s.c(2) - .2, s.c(2) + .5, t), d + 1.6 * math.exp(-max(T_ - c['shock'], 0) * 5) * (T_ >= c['shock']))]
    fl = math.exp(-max(T_ - c['shock'], 0) * 5) * (T_ >= c['shock']); X += hands(T_, d, 34 * free, True, 26 * free) + phone(T_)
    cam = Cam(keys(t, (0, (74, -84, 62)), (s.c(1), (66, -82, 66)), (s.c(1, 1) + 1.5, (36, -84, 86)), (s.c(2) + 1.5, (10, -110, 92)), (s.dur, (-10, -120, 92))), keys(t, (0, (12, 34, 6)), (s.c(1), (8, 34, 6)), (s.c(1, 1) + 1.5, (-30, 38, 10)), (s.c(2) + 1.5, (-22, 110, 20)), (s.dur, (-22, 120, 22))), 38, aper=7); return Q(cam, X, press=d + 1.6 * fl)
def truth(s, t):
    a, b = s.c(2) - .2, s.c(3, 1) + .9; T_ = s.start + t; X = aed(T_, 1., 1., 1., depth(T_))
    if t < a: cam = Cam(drift(t, (170, 950, 96), (150, 900, 90), a), drift(t, (-20, 380, 50), (-20, 330, 46), a), 40, focus=430, aper=6)
    elif t < b: u = t - a; cam = Cam(drift(u, (-216, -150, 150), (-200, -120, 140), b - a), (24, 420, 44), 44, focus=460, aper=4)
    else:
        u = clamp((t - b) / (s.dur - b)); y = 110 + 760 * u * u * (3 - 2 * u); from cloth import path; x = path(y); cam = Cam((x - 92 + 30 * u, y - 120, 128 + 22 * u), (x + 24, y + 130, 84 + 14 * u), 48, focus=165, aper=8)
    return pressing_(s, t, cam, X) if False else Q(cam, hands(T_, depth(T_), 0, True) + phone(T_) + X, press=depth(T_))
def door(s, t):
    T_ = s.start + t; c = cues(); o = ss(c['door'] - s.start + .9, c['door'] - s.start + 2.4, t); u = max(t, 0); up_ = ss(c['enough'] - s.start + .5, c['enough'] - s.start + 2.6, t); X = aed(T_, 1., 1., 1., depth(T_)) + phone(T_) + leaf(o) + hands(T_, depth(T_), 74 * up_, True, 8 * up_)
    if t < s.c(1) - .3: cam = Cam(drift(u, (-150, 560, 110), (-132, 600, 112), 4), (78, 1040, 108), 40, focus=420, aper=4)
    elif t < c['enough'] - s.start + 2.5: v = t - s.c(1); cam = Cam(drift(v, (22, -98, 60), (14, -96, 58), 4), (-52, 48, 22), 38, aper=7)
    else: X = aed(T_, 1., 1., 1.) + phone(T_) + leaf(o); v = t - s.c(1); cam = Cam(drift(v, (-190, -190, 116), (-168, -150, 108), 8), drift(v, (20, 420, 56), (24, 460, 60), 8), 42, focus=440, aper=4)
    return Q(cam, X, press=depth(T_), door=o)
def end(s, t):
    T_ = s.start + t; bow = 0.
    if t < s.c(1) - .3: cam = Cam(drift(t, (30, -70, 34), (22, -66, 33), 4), (-60, 38, 9), 32, aper=10)
    elif t < s.c(3) - .3: u = t - s.c(1); cam = Cam(drift(u, (-216, -90, 66), (-216, 40, 78), 16), drift(u, (10, 260, 50), (30, 380, 66), 16), 46, focus=330, aper=5)
    else: cam = Cam(drift(t - s.c(3), (24, -80, 38), (26, -84, 38), 7), (-60, 40, 9), 32, aper=10); k = t - s.e(3) - .5; bow = max(math.sin(k * 11) * math.exp(-k * 3.2), 0) if k > 0 else 0.
    return Q(cam, leaf(1.), door=1., puff=.24 * bow, fade=1 - ss(s.dur - .9, s.dur - .05, t))
SCENES = dict(fetch=fetch, title=title_, call=call, hands=hands_, beat=beat, stop=stop, fears=fears, tired=tired, box=box, truth=truth, door=door, end=end)
def picture(t, caps=True):
    s = at(t); q = SCENES[s.id](s, t - s.start); k = dict(q.k); k.setdefault('door', 0.)
    if t > cues()['door'] and s.id == 'truth': k['door'] = ss(cues()['door'] + .9, cues()['door'] + 2.4, t); q.things += leaf(k['door'])
    im = shoot(q.cam, q.things, t, seed=t, **k); return caption(im, t) if caps else im
