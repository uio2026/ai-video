"""The first half of the sheet, from the toaster to the scales. Each shot takes (shot, seconds since it began, seconds since the
film began) and returns a picture (BGRA). A shot is a row of panels; the page slides from one to the next."""
import math
import numpy as np, skia
from cast import *
from leaflet import *
SCENES = {}
def scene(f): SCENES[f.__name__] = f; return f
def slide(a, b, k, way='x', fold=False):
    """The page moves on: a leaves, b follows, with a printed rule or a fold between them."""
    k = k * k * (3 - 2 * k) if k < 1 else 1.; ax = 1 if way == 'x' else 0; n = a.shape[ax]; d = int(round(n * k)); im = np.concatenate([a[:, d:], b[:, :d]], 1) if ax else np.concatenate([a[d:], b[:d]], 0)
    if 0 < d < n:
        e = np.arange(n) - (n - d)
        if fold: g = 1 - .13 * np.exp(-np.abs(e) / 26) * (e < 0) - .05 * np.exp(-np.abs(e) / 50) * (e >= 0); im[..., :3] = (im[..., :3] * (g[None, :, None] if ax else g[:, None, None])).astype('u1')
        else: q = np.abs(e) < 4; im[(slice(None), q) if ax else q] = [26, 23, 23, 255]
    return np.ascontiguousarray(im)
def panels(u, *k, d=.42):
    """k: (time, draw) pairs in order; draw() gives the picture of a panel."""
    i = max(j for j, (t0, _) in enumerate(k) if j == 0 or u >= t0); im = k[i][1]()
    return slide(k[i - 1][1](), im, (u - k[i][0] + 1 / FPS) / d) if i and u - k[i][0] < d else im
def step(im, n, en, zh, u, box=False):
    """The number of the step, and what to do."""
    p = Pen(im); a = pop(u, .15, .4); p.c.save(); p.c.translate(70, 0); (p.rect(-24, 36, tw(n, 180, 'head') + 60 + max(tw(en, 46, 'head'), tw(zh, 38, 'zh')), 166, PAPER, 1, 12) if box else None); p.text(n, 0, 60 + 125 * a, 180 * a, 1, 'head', INK, 0); w = tw(n, 180, 'head'); p.text(en, w + 30, 118, 46, ramp(u, .4, .6), 'head', INK, 0); p.text(zh, w + 30, 174, 38, ramp(u, .5, .7), 'zh', INK, 0); p.c.restore(); return p.im
def drift(u, **k): return Cam(k.pop('x', 0) + .10 * math.sin(u * .23), k.pop('y', 1.45) + .04 * math.sin(u * .31), k.pop('z', 0), k.pop('h', 6.) * (1 + .012 * math.sin(u * .19)), k.pop('yaw', .15) + .035 * math.sin(u * .17), **k)
def pic(S, cam): return Pen(shoot(S, cam))
def spare(S, u, t0, x, z, p=None, k=.42):
    """The screw at the end of every step; without p it is added to the scene, with p it gets its label."""
    if p is None: return leftover(S, u, t0, x, z, k)
    if u > t0 + .5: q = p.cam(x + .5, .3, z + .1); p.text('1×', q[0] + 78, q[1] + 2, 62 * pop(u, t0 + .5, .3), 1, 'head', RED)
def toaster(S, at, toast=0.):
    S.group(); S.box(0, .42, 0, .62, .34, .36, WHITE, at); S.box(0, .05, 0, .56, .05, .32, DARK, at); [S.box(0, .765, z, .46, .012, .07, INK, at, plain=True) for z in (-.14, .14)]; S.box(.66, .55 - .25 * (1 - min(1, toast * 9)), 0, .05, .04, .08, INK, at, plain=True); S.cyl(-.2, .3, .37, .07, .03, DARK, at, R=rot(0, PI / 2))
    if toast > 0: y = .50 + 2.2 * math.sin(PI * clamp(toast)) ; [S.group().box(0, y + .1 * i, z, .34, .30, .045, CARD, at, R=rot(0, 0, .5 * toast * (1 if i else -1))) for i, z in enumerate((-.14, .14))]
def zigzag(S, at, n, w=.42, d=.52, a=.5, op=1.):
    """A folded leaflet pulled open, n pages long, along x."""
    S.group(); x = 0.; e = a + (PI / 2 - .03 - a) * (1 - op); c, s = math.cos(e) * w, math.sin(e) * w
    for i in range(n): S.box(x + c / 2, s / 2, 0, w / 2, .008, d, WHITE, at, R=rot(0, 0, e if i % 2 == 0 else -e)); x += c
    return x
def crowd_of(S, L, t):
    for i, (w, x, z, yaw, kw) in enumerate(L): person(S, w, x, z, yaw, t=t + i, **kw)
def warp(S, i0, f):
    """Bend everything added since i0: f changes an array of points."""
    for v in S.v[i0:]: v[:, :3] = f(v[:, :3].astype('f8'))


@scene
def hook(s, u, t):
    L = [s.line(i) for i in range(4)]; dr, sp, ca = s.cue('drawings'), s.cue('spare'), s.cue('number'); one = s.cue('one') - .1
    def a():
        S = Scene(); table(S, At(-1.5, 0, 0, .40), .95, 1.15, .6); toaster(S, At(-1.5, 1.15, 0, .40), ramp(u, s.cue('manual') + .15, s.cue('manual') + 1.0)); op = ease(u, .7, 2.9); n = 1 + int(19 * op); L_ = zigzag(S, At(-1.1, 0, 1.45), n, op=.35 + .65 * op); look = lerp(.2, .75, op); person(S, 'A', -3.3, .1, .95, L=(.55, 1.75 - .3 * op, .55), look=look - .4, mouth='smile' if u < 1.8 else 'o', brow=op, t=t)
        p = pic(S, drift(u, x=lerp(-1.6, .6, op), y=1.15, h=lerp(4.6, 7.2, op))); q = p.cam(-1.1 + L_, .1, 1.45); p.text(f'{2 * n}', q[0] + 60, q[1] - 122, 74, ramp(u, .8, 1.), 'head', RED); p.text('pages 页', q[0] + 60, q[1] - 78, 34, ramp(u, .8, 1.), 'zh', RED); return p.im
    def b():
        k = L[1][0]; S = Scene(); op = ease(u, k + 1.4, k + 2.3); hop = abs(math.sin(PI * ramp(u, one + .52, one + .95))) * .35; S.group(); at = At(.7, 0, 0, .30); [S.box(x, 1.55, 0, .03, 1.55, .72, CARD, at) for x in (-.95, .95)]; S.box(0, 1.55, -.72, .98, 1.55, .03, CARD, at); S.box(0, .03, 0, .95, .03, .72, CARD, at)
        for q in (1, -1): S.box(-q * .475, 1.55, 0, .475, 1.55, .025, CARD, At(R=at.R @ rot(q * op * 2.35), o=at(q * .95, 0, .74)))
        person(S, 'B', 0, 0, 0, .06 + hop, t=t, at=at, look=lerp(0, -.5, ramp(u, k + 3, k + 3.4)), nod=-.35 * bump(u, one - .1, one + .6, .15), mouth='smile' if u < L[2][0] + 1 else 'flat', brow=.6, L=None if u < k + 3 else (.75, 1.35, .35), R=None if u < k + 3 else (-.75, 1.35, .35))
        w = ramp(u, k - .2, k + 1.2); x = lerp(-4.2, -1.7, w); person(S, 'A', x, .75, 1.3 if w < 1 else 1.1, hop, walk=u * 9 if w < 1 else None, L=None if w < 1 else (.6, 1.3 + .5 * ramp(u, k + 1.2, k + 1.7), .6), t=t, look=.1, nod=-.4 * bump(u, one - .1, one + .6, .15), mouth='smile' if u < k + 3.4 else 'flat', brow=.8 * ramp(u, k + 3.4, k + 3.8))
        y = fall(u, one, 6.5, 26, .16)
        if u > one: book(S, At(2.75, y, .9, .55), .62, .84, .17)
        p = pic(S, drift(u, x=path(u, (k, .1), (L[2][0], .9)), y=1.35, h=path(u, (k, 5.6), (L[2][0], 6.2)))); fd = 1 - ramp(u, one - .5, one - .2)
        for i, (c, en, zh) in enumerate(((dr, 'drawings', '图纸'), (sp, 'spare parts', '备件'), (ca, 'number to call', '客服电话'))):
            z = pop(u, c - .15, .35); x, y_ = 1330 + 0 * i, 0
            if z <= 0 or fd <= 0: continue
            x = 330 + 460 * 0 + (0, 0, 0)[i]; x, y_ = ((1440, 200), (1440, 410), (1440, 620))[i]; x += 0; r = 88 * z; p.rect(x - r, y_ - r, 2 * r, 2 * r, WHITE, fd, 10, 5)
            if i == 0: p.dot(x, y_ - 34 * z, 22 * z, INK, fd, 5); p.poly([(x - 30 * z, y_ + 52 * z), (x - 24 * z, y_ - 6 * z), (x + 24 * z, y_ - 6 * z), (x + 30 * z, y_ + 52 * z)], INK, fd, 5); [p.line([(x + 46 * z, y_ - 56 * z), (x + 46 * z, y_ + 54 * z)], 1, 3, INK, fd), p.line([(x + 38 * z, y_ - 56 * z), (x + 54 * z, y_ - 56 * z)], 1, 3, INK, fd), p.line([(x + 38 * z, y_ + 54 * z), (x + 54 * z, y_ + 54 * z)], 1, 3, INK, fd)]
            if i == 1: p.poly([(x + a_ * 26 * z - 26 * z, y_ - b_ * 26 * z - 8) for a_, b_ in HEART], INK, fd, 5); p.poly([(x + 14 * z, y_ + 48 * z), (x + 58 * z, y_ + 48 * z), (x + 58 * z, y_ + 26 * z), (x + 14 * z, y_ + 26 * z)], INK, fd, 5); p.dot(x + 38 * z, y_ - 30 * z, 14 * z, INK, fd, 5); p.line([(x + 38 * z, y_ - 16 * z), (x + 38 * z, y_ + 12 * z)], 1, 8, INK, fd)
            if i == 2: p.line([(x - 52 * z, y_ - 14 * z), (x - 30 * z, y_ - 44 * z), (x + 30 * z, y_ - 44 * z), (x + 52 * z, y_ - 14 * z)], 1, 20 * z, INK, fd); p.rect(x - 38 * z, y_ - 14 * z, 76 * z, 58 * z, None, fd, 10, 5); p.dot(x, y_ + 14 * z, 15 * z, INK, fd, 5)
            p.cross(x, y_, 72, ramp(u, c + .30, c + .62) * (fd > .3), 16); p.text(en, x + 112, y_ - 2, 44, fd * ramp(u, c, c + .2), 'body', INK, 0); p.text(zh, x + 112, y_ + 44, 34, fd * ramp(u, c, c + .2), 'zh', INK, 0)
        return p.im
    return panels(u, (0, a), (L[1][0] - .35, b))
@scene
def title(s, u, t):
    S = Scene(); T0 = {n: .45 + .22 * i for i, n in enumerate(ORDER)}; bench(S, At(3.1, 0, 0, .28), lambda n: out(u, T0[n], T0[n] + .55), one=u > 2.4); q = u - 2.6
    for w, x, z, y in (('A', .55, .9, 1.0), ('B', 5.35, .9, .1)): person(S, w, x, z, y, t=t, look=(.5 if w == 'A' else -.6) * ramp(u, .3, .6), nod=-.25 * bump(u, .2, 2.3) + .3 * ramp(u, 3.0, 3.3), mouth='o' if u < 2.4 else 'smile', brow=.6, R=(-.35, 2.15 + .06 * math.sin(u * 9), .30) if w == 'A' and u < 2.6 else None)
    spare(S, u, 2.75, 2.3, 2.0); p = pic(S, drift(u, x=-.15, y=1.55, h=6.9)); spare(S, u, 2.75, 2.3, 2.0, p)
    for i, (w, z) in enumerate((('SOME', 106), ('ASSEMBLY', 106), ('REQUIRED', 106))): k = out(u, .25 + .30 * i, .60 + .30 * i); p.text(w, 90 - 900 * (1 - k), 330 + 116 * i, z, 1, 'wide', INK, 0)
    k = out(u, 1.25, 1.6); p.text('需自行组装', 92 - 900 * (1 - k), 690, 88, 1, 'zb', RED, 0); return p.im


CH = [('The Building Blocks', '关系的基石'), ('Research Methods', '研究方法'), ('Attraction', '吸引力'), ('Social Cognition', '社会认知'), ('Communication', '沟通'), ('Interdependency', '相互依赖'), ('Friendship', '友谊'), ('Love', '爱情'), ('Sexuality', '性'), ('Stresses and Strains', '压力与紧张'), ('Conflict', '冲突'), ('Power and Violence', '权力与暴力'), ('Dissolution and Loss', '分手与失去'), ('Maintaining and Repairing', '维护与修复')]
def cover(q, big=True):
    q.rect(0, 0, 640, 880, None); q.rect(44, 44, 552, 792, None, line=7, ink=WHITE); q.text('INTIMATE', 320, 226, 86, 1, 'head', WHITE); q.text('RELATIONSHIPS', 320, 304, 56, 1, 'head', WHITE); q.text('亲密关系', 320, 430, 82, 1, 'zb', WHITE); q.text('Rowland S. Miller', 320, 770, 52, 1, 'body', WHITE); [q.dot(260 + 120 * i, 590, 46, WHITE, 1, 8) for i in (0, 1)]
def gauges(S, u, t0, L4, t):
    """What the researchers bring: a list of questions, a stopwatch, a camera, a calendar."""
    k = [pop(u, c - .15, .35) for c in L4]
    if k[0] > 0: at = At(-3.3, 0, 1.0, .5, k=k[0]); S.group(); S.box(0, 1.25, 0, .55, .75, .04, CARD, at); S.box(0, 1.2, .05, .47, .64, .01, WHITE, at); S.box(0, 1.98, .07, .2, .07, .05, DARK, at); S.box(0, .25, -.1, .05, .3, .05, DARK, at)
    if k[1] > 0: at = At(-1.1, 0, 1.3, .55, k=k[1]); S.group(); S.cyl(0, .85, 0, .62, .10, WHITE, at, R=rot(0, PI / 2)); S.cyl(0, 1.58, 0, .09, .12, DARK, at); a = -(u - t0) * 2.4; S.hose([(0, .85, .13), (.45 * math.sin(-a), .85 + .45 * math.cos(a), .13)], .035, RED, at)
    if k[2] > 0:
        at = At(1.1, 0, 1.3, .3 + PI, k=k[2] * .85); S.group(); [S.hose([(0, 1.2, 0), (.45 * math.sin(a), .03, .45 * math.cos(a))], .035, DARK, at) for a in (0, 2.1, 4.2)]; S.box(0, 1.5, 0, .30, .26, .50, GREY, at); S.cyl(0, 1.5, .62, .18, .14, WHITE, at, R=rot(0, PI / 2)); [S.cyl(0, 1.98, z, .24, .06, WHITE, at, R=rot(0, 0, PI / 2)) for z in (-.26, .26)]
    if k[3] > 0: at = At(3.3, 0, 1.0, .5, k=k[3]); S.group(); S.box(0, 1.0, 0, .62, .66, .06, WHITE, at); S.box(0, 1.55, .02, .62, .14, .07, RED, at); [S.cyl(x, 1.72, 0, .05, .12, DARK, at) for x in (-.35, .35)]
@scene
def book_(s, u, t):
    L = [s.line(i) for i in range(5)]; asked, timed, filmed, again = s.cue('asked'), s.cue('timed'), s.cue('filmed'), s.cue('asked', 1)
    def a():
        S = Scene(); at = At(.5, 0, -.2, .62, k=1.75); f = book(S, at, .8, 1.1, .22); [person(S, w, x, z, y, t=t, look=lk, nod=-.45, mouth='o' if w == 'A' else 'smile', brow=.6) for w, x, z, y, lk in (('A', -2.6, .5, 1.35, .2), ('B', -1.35, 1.5, 1.35, .15))]; p = pic(S, drift(u, x=.45, y=1.85, h=path(u, (0, 6.8), (L[0][1], 5.9)))); p.on(f, 640, 880, cover, .8, 1.1)
        p.tag('a psychologist in Texas', '得克萨斯州的心理学家', 1530, 560, 42, ramp(u, s.cue('psychologist'), s.cue('psychologist') + .25), to=p.cam(f(.50, -.80, .05))); return p.im
    def b():
        S = Scene(); t0 = L[1][0]; F = []
        for i in range(9):
            c = t0 + .1 if i == 0 else s.cue('joined') - .9 + .35 * i if i < 3 else s.cue('ninth') - 1.4 + .2 * (i - 3); k = pop(u, c, .32); F.append(k)
            if k > 0: book(S, At(-3.3 + .84 * i, 0, 0, PI / 2 - .22, k=k), .55 + .02 * i, .80 + .035 * i, .15 + .022 * i, col=RED if i in (0, 2, 8) else GREY)
        p = pic(S, drift(u, x=.1, y=1.65, h=6.0, yaw=.10, pitch=.36))
        for i, k in enumerate(F):
            if k > .9: q = p.cam(-3.3 + .84 * i, 2 * (.80 + .035 * i) * k + .05, -.5); p.text(str(i + 1), q[0] + 14, q[1] - 34, 58, 1, 'head', RED if i in (0, 2, 8) else MID)
        for i, c, en, zh, x, y in ((0, t0 + .3, 'Sharon Brehm, 1985', '莎伦·布雷姆，1985', 270, 130), (2, s.cue('joined'), '+ Miller, Perlman, Campbell', '加入：米勒、珀尔曼、坎贝尔', 830, 130), (8, s.cue('ninth') + .4, 'Rowland S. Miller', '罗兰·米勒', 1560, 130)):
            q = p.cam(-3.3 + .84 * i, 2 * (.80 + .035 * i) + .42, -.5); p.tag(en, zh, x, y, 40, ramp(u, c, c + .25), to=(q[0], q[1] - 26))
        return p.im
    def c():
        S = Scene(); t0 = L[2][0]; f = s.cue('useful') - .1; k = ease(u, f, f + .01) and ramp(u, f, f + .42) ** 2; fl = k if k < 1 else 1 - .05 * math.sin(clamp((u - f - .42) * 9, 0, PI)); at = At(.35, .03, .2, .62, fl * PI / 2, 0, k=1.15); w = book(S, At(R=at.R, o=at.o), .62, .86, .15, col=PALE)
        person(S, 'A', -2.2, .2, 1.45, t=t, look=0, nod=.25 * k, mouth='smile' if u < f + .4 else 'o', brow=1 if u > f + .4 else 0); person(S, 'B', 2.8, -.1, -.35, t=t, look=-.2, nod=.25 * k, mouth='smile' if u < f + .4 else 'flat', R=(-.12, 2.25, .42) if u > f + .8 else None)
        p = pic(S, drift(u, x=.2, y=1.25, h=4.9))
        def face_(q): q.rect(30, 30, 560, 800, None, line=7); q.text('EMBAR-', 310, 170, 108, 1, 'head'); q.text('RASSMENT', 310, 262, 84, 1, 'head'); q.text('尴尬', 310, 385, 90, 1, 'zb'); q.dot(210, 560, 17); q.dot(410, 560, 17); [q.dot(x, 625, 46, RED, .85 * ease(u, t0 + 1.0, t0 + 2.6)) for x in (150, 470)]; q.line([(270, 655), (300, 640), (330, 660), (360, 642)], 1, 9)
        if k < .98: p.on(w, 620, 860, face_, .62, .86)
        return p.im
    def d():
        S = Scene(); t0 = L[3][0]; k = ease(u, t0 + .2, t0 + 1.5); at = At(0, 0, 0, .62); gap = .17 + .13 * k
        for i in range(14): S.group(); S.box(0, .22 + gap * (13 - i), 0, 1.0, .055, .72, WHITE if i % 2 else PALE, at)
        S.group(); S.box(0, .06, 0, 1.06, .03, .78, RED, at); S.group(); S.box(0, .30 + gap * 13.6 + .35 * k, 0, 1.06, .03, .78, RED, at); mr = s.cue('marry'); p = pic(S, drift(u, x=0, y=2.35, h=6.9))
        for i, (en, zh) in enumerate(CH):
            z = .22 + gap * (13 - i); sd = -1 if i % 2 == 0 else 1; q = p.cam(at(sd * 1.0, z, .72 * (1 if sd < 0 else -1))); a_ = ramp(u, t0 + .5 + .10 * i, t0 + .7 + .10 * i) * k; x = 960 + sd * 420; p.line([(q[0] + sd * 6, q[1]), (x - sd * 8, q[1])], 1, 3, INK, a_); w = tw(str(i + 1), 40, 'head'); p.text(str(i + 1), x if sd > 0 else x, q[1] + 14, 40, a_, 'head', RED, 0 if sd > 0 else 1); p.text(en, x + sd * (w + 16), q[1] + 1, 31, a_, 'body', INK, 0 if sd > 0 else 1); p.text(zh, x + sd * (w + 16), q[1] + 31, 25, a_, 'zh', INK, 0 if sd > 0 else 1)
        return p.im
    def d2():
        S = Scene(); t0 = L[4][0] - .3; m = s.cue('marry'); L_ = [('m1', -2.6), ('w2', -1.3), ('B', 0.), ('x1', 1.3), ('n1', 2.6)]; crowd_of(S, [(w, x, -.2, .62, dict(mouth='smile' if i != 2 else 'o', brow=.5, look=0)) for i, (w, x) in enumerate(L_)], t); p = pic(S, drift(u, x=0, y=1.85, h=6.2)); x = L_[int(clamp((u - t0) * 4, 0, 99)) % 5][1] if u < m else 0.; q = p.cam(x, 3.3, -.2); p.line([(q[0], q[1] - 190), (q[0], q[1] + 10)], 1, 26, RED, 1, head=70); p.text('this one? 是这位吗？', q[0] + 60, q[1] - 110, 44, 1, 'zh', INK, 0); r = p.cam(0, 1.5, -.2); p.cross(960, r[1] - 40, 260, ramp(u, m + .15, m + .55), 34); return p.im
    def e():
        S = Scene(); C = (asked, timed, filmed, again); B_ = At(0, 0, -1.3, .30); bench(S, B_); [person(S, w, x, .1, 0, y=.33, at=B_, **SIT, t=t, look=l_, mouth=m_, brow=.5) for w, x, l_, m_ in (('A', -.6, .5, 'talk' if u < timed else 'flat'), ('B', .6, .45, 'flat' if u < again else 'talk'))]; gauges(S, u, asked, C, t); p = pic(S, drift(u, x=0, y=1.1, h=6.9))
        if u > asked: p.on(At(-3.3, 1.2, 1.0, .5).at(0, 0, .07), 300, 400, lambda q: [(q.rect(30, 40 + 84 * i, 34, 34, None, line=5), q.rect(84, 50 + 84 * i, 170, 10, INK), q.tick(47, 56 + 84 * i, 20, ramp(u, asked + .4 + .4 * i, asked + .6 + .4 * i), 8, RED)) for i in range(4)], .47, .64)
        if u > again: yr = 1 + int(clamp((u - again) / .28, 0, 9)); p.on(At(3.3, .92, 1.0, .5).at(0, 0, .065), 300, 260, lambda q: q.two(f'+{yr}', 'years 年', 150, 130, 100, 1, 'head', zk=.5), .58, .5)
        [p.tag(en, zh, q[0], q[1] + 66, 40, ramp(u, c_, c_ + .2)) for (en, zh, c_), q in zip((('asked', '询问', asked), ('timed', '计时', timed), ('filmed', '拍摄', filmed), ('and again', '再问一次', again)), [p.cam(x, y, z) for x, y, z in ((-3.3, 0, 1.1), (-1.1, 0, 1.3), (1.1, 0, 1.5), (3.3, 0, 1.1))])]; return p.im
    return panels(u, (0, a), (L[1][0] - .3, b), (L[2][0] - .3, c), (L[3][0] - .3, d), (L[4][0] - .3, d2), (s.cap(4, 1) - .25, e))
SCENES['book'] = book_


@scene
def tools(s, u, t):
    L = [s.line(i) for i in range(5)]
    def a():
        S = Scene(); heart(S, At(.3, 1.75 + .05 * math.sin(u * 2), 0, .62), 1.15 + .05 * abs(math.sin(u * 3.2)), .34); k = ease(u, .6, 2.6); S.group(); c = At(.3, 1.75, 0, .62); n = max(3, int(50 * k)); S.hose([(1.42 * math.sin(q), .1, .72 * math.cos(q)) for q in np.linspace(-2.6, -2.6 + 6.0 * k, n)], .075, WHITE, c); person(S, 'A', -2.2, .5, 1.1, t=t, L=(.75, 1.85, .45), R=(-.1, 1.7, .6), mouth='flat', brow=.7, look=.1); person(S, 'B', 2.8, .2, .1, t=t, look=-.5, mouth='wry', L=(.35, 1.6, .5), R=(-.2, 1.5, .55)); p = pic(S, drift(u, x=.3, y=1.5, h=5.6)); q = p.cam(.3, 3.3, 0); v = s.cue('measure'); p.text(f'{37 + 23 * math.sin(u * 5):.0f} cm?' if u < v + .7 else '? ? ?', q[0], q[1] - 10, 90, ramp(u, v, v + .2), 'head', RED); return p.im
    def b():
        S = Scene(); C = (s.cue('questionnaires'), s.cue('diaries'), s.cue('cameras')); k = [pop(u, c - .1, .35) for c in C]; b0 = s.cap(1, 1) + .5; bn = ease(u, b0, b0 + .5) + .12 * math.sin((u - b0 - .5) * 9) * math.exp(-max(0, u - b0 - .5) * 3) * (u > b0 + .5)
        X = (-2.6, 0, 2.6)
        for i, x in enumerate(X):
            if k[i] <= 0: continue
            i0 = len(S.v); at = At(x, 0, 0, .62, k=1.5 * k[i]); rib = lambda x_, y_, z_, a_, b_, c_, col: S.add(m_rib(14), 0, (a_, b_, c_), at, col, (x_, y_, z_))
            if i == 0: S.group(); rib(0, .93, 0, .55, .84, .04, CARD); rib(0, .83, .05, .47, .70, .01, WHITE); S.box(0, 1.74, .07, .2, .07, .05, DARK, at)
            if i == 1: S.group(); rib(0, .80, 0, .54, .73, .16, WHITE); [rib(0, .80, z, .58, .77, .02, RED) for z in (-.18, .18)]; rib(-.585, .80, 0, .03, .776, .206, RED)
            if i == 2: S.group(); [S.hose([(q * .45 * math.sin(a), 1.1 - 1.07 * q, q * .45 * math.cos(a)) for q in np.linspace(0, 1, 8)], .035, DARK, at) for a in (0, 2.1, 4.2)]; S.box(0, 1.35, 0, .42, .25, .26, GREY, at); S.cyl(0, 1.35, .40, .17, .13, WHITE, at, R=rot(0, PI / 2)); [S.cyl(q, 1.80, 0, .21, .06, WHITE, at, R=rot(0, PI / 2)) for q in (-.24, .24)]
            sd = (1, -1, 1)[i]; warp(S, i0, lambda P, x=x, sd=sd: P + np.stack([sd * .115 * bn * P[:, 1] ** 2, -.03 * bn * P[:, 1] ** 2, 0 * P[:, 1]], 1))
        p = pic(S, drift(u, x=.1, y=1.15, h=6.3))
        for i, (en, zh) in enumerate((('questionnaire', '问卷'), ('diary', '日记'), ('camera', '摄像机'))): q = p.cam(X[i], 0, 1.2); p.tag('1×  ' + en, zh, q[0], q[1] + 40, 42, ramp(u, C[i], C[i] + .2))
        return p.im
    def c():
        S = Scene(); f = s.cap(2, 1); S1 = u > f - .1; person(S, 'B', .9, 0, .35, t=t, L=(.8, 1.75, .4) if not S1 else None, R=(-.8, 1.75, .4) if not S1 else None, mouth='wry' if not S1 else 'grin', brow=1 if not S1 else .3, look=-.25, eyes=(0, 0) if not S1 else (.9 * math.sin(u * 2.3), 0)); person(S, 'n1', -2.1, .4, 1.2, t=t, L=(.35, 1.6, .5), R=(-.05, 1.55, .5), look=0, mouth='talk' if (u < L[2][0] + 1.4 or f < u < f + .9) else 'flat'); S.group(); at = At(-1.72, 1.30, .98, .73, -.5); S.box(0, 0, 0, .28, .36, .03, CARD, at); S.box(0, 0, .035, .24, .31, .01, WHITE, at)
        if S1: person(S, 'A', 2.6, .1, .1, t=t, look=-.55, mouth='flat', brow=(-.8, 1.2))
        p = pic(S, drift(u, x=.35, y=1.6, h=5.2)); q, r = p.cam(-2.1, 2.85, .4), p.cam(.9, 3.0, 0)
        if not S1: p.say('Why did you do that?', '你为什么那样做？', 620, 130, (q[0] + 10, q[1] + 10), 44, ramp(u, L[2][0], L[2][0] + .2)); p.text('?', r[0] + 10, r[1] - 40, 150 * pop(u, L[2][0] + 1.3, .35), 1, 'head', RED)
        else: p.say('Do you snore?', '你打呼噜吗？', 620, 130, (q[0] + 10, q[1] + 10), 44, ramp(u, f, f + .15)); p.say('No.', '不打。', r[0] + 130, 130, (r[0] + 10, r[1] + 10), 54, ramp(u, f + 1.0, f + 1.15))
        return p.im
    def d():
        S = Scene(); t0 = L[3][0]; a_ = s.cue('toss') - .1; k = ramp(u, a_, a_ + 2.1); y = .6 + 3.4 * math.sin(PI * k) if k < 1 else .18; [person(S, w, x, z, yw, t=t, L=(.10, 1.25, .5) if w == 'x1' else None, R=(-.10, 1.25, .5) if w == 'x1' else None, nod=-.4 * math.sin(PI * k), look=lk, mouth='o' if k < 1 else 'flat', brow=1) for w, x, z, yw, lk in (('x1', -1.9, -.2, .9, .1), ('m2', 1.9, -.2, .3, -.3))]; S.group(); b_ = At(-1.62, 1.12, .32); S.lathe(((0, -.3), (.10, -.3), (.24, .15), (0, .15)), 0, 0, 0, WHITE, b_); [S.ball(.13 * math.sin(i * 1.05), .22 + .06 * (i % 2), .13 * math.cos(i * 1.05), .10, RED if i % 2 else WHITE, b_) for i in range(7)]; S.group(); C_ = At(0, y, .6, .62, k * 22 if k < 1 else -PI / 2 + 0); S.cyl(0, 0, 0, .52, .06, (.98, .86, .40), C_, R=rot(0, PI / 2)); S.cyl(0, 0, 0, .40, .075, (1, .94, .62), C_, R=rot(0, PI / 2)); p = pic(S, drift(u, x=0, y=1.75, h=5.8)); m = s.cue('married'); p.cross(960, 440, 270, ramp(u, m + .1, m + .5), 36); q = p.cam(0, 2.9, .6); p.text('heads: marry · 正面：结婚', q[0], 130, 44, ramp(u, t0 + .2, t0 + .4) * (1 - ramp(u, m + .1, m + .3)), 'zh'); return p.im
    def e():
        av = s.cue('averages'); z0 = s.cap(3, 1) - .2; you = s.cap(4, 1); S = Scene(0); zoom = ease(u, z0 + .3, you - .6); back = ease(u, you + .1, you + 1.2); V = pegs(); S.v.append(V); S.g = 5000; a_ = .5 + .5 * back; w = person(S, 't1', 0, 0, .62, t=t, k=.62 * 1.0, L=(.75, 2.25 + .12 * math.sin(u * 11), .2) if u > you + .9 else None, look=0, mouth='smile' if back > .6 else 'flat', brow=.4)
        p = pic(S, Cam(lerp(0, 1.5, zoom) * (1 - back), .8, 0, lerp(lerp(4.2, 24, zoom), 4.0, back), .62 + .1 * zoom, .46 + .16 * zoom * (1 - back))); f_ = ramp(u, av - .1, av + .15) * (1 - ramp(u, you, you + .3))
        if f_ > 0: p.rect(560, 60, 800, 150, WHITE, f_, 12, 5); p.two('averages', '平均情况', 960, 128, 66, f_, 'head', zk=.62)
        q = p.cam(0, 1.95, 0); k = ramp(u, you + 1.0, you + 1.3); p.say('you', '你', q[0] + 250, q[1] - 60, (q[0] + 70, q[1] + 50), 74 * max(k, .01), k, 'head', WHITE, RED); return p.im
    return panels(u, (0, a), (L[1][0] - .3, b), (L[2][0] - .3, c), (L[3][0] - .3, d), (s.cap(3, 1) - .2, e))
@lru_cache(None)
def pegs():
    """Two thousand couples in rows, each two pegs; one place in the middle is left free."""
    S = Scene(); r = np.random.default_rng(7); out_ = []; B = m_lathe(((0, 0), (.19, 0), (.15, .62), (0, .70)), 9); D = m_ball(6)
    for i in range(-24, 25):
        for j in range(-20, 21):
            if abs(i) < 1 and abs(j) < 2: continue
            x, z = i * 1.25 + .62 * (j % 2), j * 1.05; S.group(); q = r.random(6)
            for d in (-1, 1): h = .85 + .3 * q[d + 1]; c = (WHITE, PALE, GREY, MID, DARK)[int(q[d + 2] * 5)]; at = At(x + d * .19, 0, z + .05 * d, .62); S.add(B, 0, (1, h, 1), at, c, soft=True); S.add(D, 0, (.17, .18, .17), at, (WHITE, SKIN['b'], SKIN['c'])[int(q[d + 3] * 3)], (0, .80 * h, 0), soft=True)
    v = np.concatenate(S.v); v[:, 9] += 1e5; v[:, 10] += 6000; return v


@scene
def near(s, u, t):
    L = [s.line(i) for i in range(5)]; nd = s.cue('next', 0)
    def house(S, op=lambda i: 0.):
        S.group(); S.box(0, 1.75, -.9, 4.6, 1.75, .8, WHITE); S.group(); S.box(0, 3.58, -.8, 4.8, .08, 1.0, GREY); S.group(); S.box(0, 1.78, .12, 4.6, .05, .32, PALE); [S.box(x, .87, .40, .04, .87, .04, DARK) for x in (-4.5, -2.3, 0, 2.3, 4.5)]
        for i in range(10):
            x, y = -3.7 + 1.85 * (i % 5), 1.83 * (i // 5); S.group(); S.box(x, y + .72, -.085, .36, .72, .02, INK if op(i) > .02 else GREY); at = At(x - .36, y, -.04, -op(i) * 1.9); S.box(.36, .72, 0, .36, .72, .025, GREY, at); S.ball(.62, .70, .05, .05, INK, at, plain=True); S.group(); S.box(x + .80, y + .95, -.08, .26, .30, .02, PALE); S.box(x + .80, y + .95, -.055, .02, .30, .01, INK, plain=True)
    door = lambda i, y=1.1: (-3.7 + 1.85 * (i % 5), 1.83 * (i // 5) + y, .1)
    def a():
        S = Scene(); house(S); d = s.cue('destiny'); p = pic(S, drift(u, x=0, y=2.25, h=path(u, (0, 7.4), (L[1][1], 7.9)), yaw=.13, pitch=.32)); star = [(1330, 170), (1430, 110), (1530, 150), (1590, 240), (1540, 330), (1430, 410), (1330, 330), (1275, 240), (1330, 170)]; star = [(x + 40, y - 70) for x, y in star]; f_ = 1 - ramp(u, s.cap(1, 1) - .1, s.cap(1, 1) + .2); p.line(star, ramp(u, d - .3, d + .7), 3, RED, f_, dash=(4, 12), smooth=False); [p.dot(x, y, 10 * pop(u, d - .3 + .1 * i, .3), RED, f_) for i, (x, y) in enumerate(star[:-1])]
        k = s.cap(1, 1); PAIRS = [(0, 1, 7), (2, 3, 7), (5, 6, 7), (7, 8, 7), (8, 9, 7), (3, 4, 7), (0, 2, 4), (6, 8, 4), (1, 6, 4), (5, 9, 2.5)]
        for i, (m, n, w) in enumerate(PAIRS): c = k + .8 + .24 * i; A_, B_ = p.cam(*door(m)), p.cam(*door(n)); M = ((A_[0] + B_[0]) / 2, min(A_[1], B_[1]) - 40 - .22 * abs(A_[0] - B_[0])); p.line([A_, M, B_], ramp(u, c, c + .4), w, RED)
        for i in {q for x in PAIRS for q in x[:2]}: q = p.cam(*door(i)); p.dot(q[0], q[1], 13 * pop(u, k + .5 + .05 * i, .3), RED)
        p.tag('Friends, 1950', '朋友关系图，1950年', 1560, 110, 44, ramp(u, k + .3, k + .6)); return p.im
    def b():
        S = Scene(); c = s.cap(2, 1); V = ((41, 'next door', '隔壁'), (22, 'two doors away', '隔两扇门'), (10, 'at opposite ends', '最远两端')); X = (-1.9, .5, 2.9)
        for i, (v, *_ ) in enumerate(V): h = v / 41 * 2.6 * out(u, c + .5 * i, c + .6 + .5 * i) + .03; S.group(); S.box(X[i], h / 2, 0, .62, h / 2, .45, RED if i == 0 else WHITE, R=None)
        ch = L[2][0]; person(S, 'm2', -4.2, .4, 1.0, t=t, L=(.75, 2.0, .3), mouth='grin', brow=(1, -.4)) ; p = pic(S, drift(u, x=-.35, y=1.52, h=6.8)); q = p.cam(-4.2, 2.75, .4); p.tag('charm', '魅力', q[0] + 10, q[1] + 470, 46, ramp(u, ch + .3, ch + .5)); p.cross(q[0], q[1] + 170, 130, ramp(u, s.cue('charm') + .15, s.cue('charm') + .5), 22)
        for i, (v, en, zh) in enumerate(V): a_ = ramp(u, c + .3 + .5 * i, c + .5 + .5 * i); q, r = p.cam(X[i], v / 41 * 2.6, 0), p.cam(X[i], 0, .5); p.text(f'{v}%', q[0], q[1] - 64, 88, a_, 'head', RED if i == 0 else INK); p.tag(en, zh, r[0], r[1] + 66, 36, a_)
        p.text('chance of being friends · 成为朋友的比例', 1240, 110, 40, ramp(u, c, c + .3), 'zh'); return p.im
    def c():
        t0 = L[3][0] - .3; S = Scene(-.1); w = ease(u, t0 + .5, t0 + 1.1); m = ramp(u, t0 + 1.0, t0 + 2.0); house(S, lambda i: w if i in (2, 3) else 0.); z = lerp(-.3, 1.0, m); see = ramp(u, t0 + 2.1, t0 + 2.4)
        if m > 0: person(S, 'A', 0, z, lerp(0, 1.1, see), k=.62, walk=u * 9 if m < 1 else None, t=t, look=.35 * see, mouth='o' if see > .2 and u < t0 + 2.9 else 'smile', brow=see, L=(.30, 1.25, .45), R=(-.2, 1.25, .45)); person(S, 'B', 1.85, z, lerp(0, -1.1, see), k=.62, walk=u * 9 + 1 if m < 1 else None, t=t, look=-.35 * see, mouth='o' if see > .2 and u < t0 + 2.9 else 'smile', brow=see); S.group(); S.lathe(((0, 0), (.13, 0), (.15, .24), (0, .24)), 0, .72, z + .32, RED)
        k = pop(u, t0 + 2.6, .4)
        if k > 0: heart(S, At(.93, 2.75 + .05 * math.sin(u * 3), 1.0, .4), .30 * k, .10)
        return pic(S, drift(u, x=.9, y=1.25, h=4.5, yaw=.15, pitch=.32)).im
    def d():
        S = Scene(); f = s.cue('films'); x0 = -1.25; bob = .05 * math.sin(u * 4); melt = ease(u, f + .2, f + 1.6)
        S.group(); [S.ball(x0, y * (1 - .30 * melt) * (1 - .12 * melt), 0, (r * (1 + .32 * melt), r * (1 - .30 * melt), r * (1 + .32 * melt)), WHITE, part=77) for y, r in ((.62, .68), (1.55, .50), (2.25, .37))]; hy = 2.25 * .70 * (1 - .12 * melt) + 2.25 * .30 * (1 - melt); hy = 2.25 * (1 - .30 * melt) * (1 - .12 * melt)
        S.group(); hd = At(x0, hy, 0, .95); [S.ball(q, .08, .34, .045, INK, hd, plain=True) for q in (-.13, .13)]; S.lathe(((0, 0), (.08, 0), (0, .5)), 0, 0, 0, RED, At(R=hd.R @ rot(0, PI / 2), o=hd(0, -.03, .33))); S.hose([(-.14, -.15, .33), (0, -.21, .35), (.14, -.15, .33)], .025, INK, hd, plain=True); S.group(); S.cyl(0, .36, 0, .36, .03, DARK, hd); S.cyl(0, .56, 0, .25, .20, DARK, hd)
        S.group(); F_ = At(1.35, 0, 0, .3); [S.hose([(-.55 * math.cos(a), .08, -.55 * math.sin(a)), (.55 * math.cos(a), .20, .55 * math.sin(a))], .10, CARD, F_) for a in (.3, 1.4, 2.5)]; S.group(); fl = [(0, 2.05 + .12 * math.sin(u * 9)), (.30, 1.45), (.42, 1.70 + .08 * math.sin(u * 7)), (.62, .95), (.50, .42), (0, .22), (-.50, .42), (-.62, .95), (-.40, 1.60 + .08 * math.sin(u * 8)), (-.28, 1.35)]; S.slab(tuple((round(a, 3), round(b - .9, 3)) for a, b in fl), 0, .95, 0, 1, .10, RED, F_); S.group(); [S.ball(q, .98 + bob, .14, (.06, .09, .04), INK, F_, plain=True) for q in (-.17, .13)]; S.hose([(-.14, .72, .12), (0, .66, .13), (.12, .72, .12)], .03, INK, F_, plain=True)
        p = pic(S, drift(u, x=0, y=1.35, h=5.6, pitch=.24)); [p.rect(0, y, W, 118, INK) for y in (0, 790)]; [p.rect(40 + 120 * i - (u * 60) % 120, y, 62, 54, PAPER, 1, 10) for i in range(17) for y in (32, 822)]; k = pop(u, f - 1.0, .35); q = p.cam(.1, 2.75, 0); p.poly([(q[0] + 62 * k * a, q[1] - 62 * k * b) for a, b in HEART], RED); p.poly([(q[0] + 62 * k * a, q[1] - 62 * k * b) for a, b in HEART], INK, 1, 5) if k > 0 else None; return p.im
    def e():
        S = Scene(); t0 = s.cap(4, 2); w = math.sin(u * 3.4); P_ = [('m1', 'n1', -3.7), ('w1', 'x1', 0.), ('old1', 'old2', 3.7)]
        for i, (a_, b_, x) in enumerate(P_):
            k = pop(u, t0 + .25 * i, .35)
            if k <= 0: continue
            for j, (w_, d) in enumerate(((a_, -.62), (b_, .62))):
                pose = [dict(L=(.62, 2.2 + .15 * w, .2), R=None), dict(L=(.15, 1.45, .5), R=(-.15, 1.45, .5), nod=.35), dict(tilt=.13 * w, roll=.1 * w)][i]; D = person(S, w_, x + d * 1.0, 0, .62, t=t if i else 1, k=k, mouth=('grin', 'smile', 'smile')[i], brow=.3, **pose)
                if i == 0: S.cyl(0, .92, 0, .62, .05, RED, D); S.lathe(((.58, 0), (.50, .55), (0, .62)), 0, .92, 0, RED, D)
                if i == 1: q = WHO[w_]['k'] * k; h = At(x + d, 0, 0, .15, k=q); book(S, h.at(0, 1.38, .62, 0, .5), .20, .26, .05)
        spare(S, u, L[4][1] - .25, 1.2, 2.0); p = pic(S, drift(u, x=0, y=1.8, h=6.8)); spare(S, u, L[4][1] - .25, 1.2, 2.0, p); f_ = s.cue('most'); p.text('82–89%', 1500, 130, 96, ramp(u, f_ - .1, f_ + .2), 'head', RED); p.text('of the traits studied: alike', 1500, 182, 36, ramp(u, f_ - .1, f_ + .2), 'body'); p.text('研究过的特征里，伴侣相像的比例', 1500, 226, 32, ramp(u, f_ - .1, f_ + .2), 'zh'); return p.im
    im = panels(u, (0, a), (L[2][0] - .3, b), (L[3][0] - .3, c), (L[4][0] - .3, d), (s.cap(4, 2) - .3, e)); return step(im, '1', 'Find the other part', '找到另一个零件', u, True) if u < L[4][0] or u > s.cap(4, 2) + .1 else im


@scene
def look(s, u, t):
    L = [s.line(i) for i in range(4)]
    def a():
        k = s.cue('kindly') - .35; gl = ease(u, .9, 1.7); cam = drift(u, x=.35, y=1.65, h=5.2)
        def B(S, nice): D = person(S, 'B', 1.9, -.2, .25, t=t, mouth='grin' if nice else 'flat', brow=.5 if nice else (0, .4), look=-.2, tilt=0 if nice else .07, roll=0 if nice else .14, lean=0 if nice else .10, L=(.75, 2.1, .2) if nice else None, R=(-.55, 1.1, .3) if nice else None, blink=0 if nice else .45); return D
        S = Scene(); B(S, False); person(S, 'A', -1.75, .3, 1.15, t=t, L=(.75, 1.75, .6), R=None, mouth='o' if u < k else 'smile', brow=.5); C_ = At(lerp(.1, 1.15, gl), lerp(1.75, 2.0, gl), 1.1, .15); S.group(); S.hose([(1.0 * math.cos(q), 1.0 * math.sin(q), 0) for q in np.linspace(0, 2 * PI, 49)], .075, DARK, C_); S.group(); S.hose([(-.78, -.78, 0), (-1.45, -1.45, 0)], .11, RED, C_); p = pic(S, cam); kind = ramp(u, k, k + .35)
        c = p.cam(C_.o); sc = H / cam.h; q = skia.Path(); q.addOval(skia.Rect.MakeXYWH(c[0] - sc * .93, c[1] - sc * .93 * math.cos(.46), 2 * sc * .93, 2 * sc * .93 * math.cos(.46))); S2 = Scene(); D = B(S2, kind > .3); mag = 1.12
        if kind > .3: S2.group(); S2.lathe(((.55, 0), (.62, .42), (.0, .42)), 0, .98, 0, RED, D); [S2.ball(.60 * math.sin(i * 1.05), 1.50, .60 * math.cos(i * 1.05), .13, RED, D) for i in range(6)]
        hd = D(0, 0, 0); im2 = shoot(S2, Cam(*(hd + np.array([0, .22 * kind, 0])), cam.h / mag, .62 + .035 * math.sin(u * .17))); shoot.cam = cam; img = skia.Image.fromarray(im2, colorType=skia.kBGRA_8888_ColorType); p.c.save(); p.c.clipPath(q, True); p.c.drawImage(img, c[0] - W / 2, c[1] - H * .46)
        if kind > 0: [p.line([(c[0] + math.cos(g) * sc * lerp(.62, .70, abs(math.sin(u * 3 + i))), c[1] + math.sin(g) * sc * .62), (c[0] + math.cos(g) * sc * .84, c[1] + math.sin(g) * sc * .76)], kind, 9, RED) for i, g in enumerate(np.linspace(-2.9, -.25, 9))]
        p.c.restore(); return p.im
    def b():
        S = Scene(); t0 = L[1][0]; c1, c2 = s.cue('described') + .1, s.cap(1, 1) + .7; h1, h2 = 2.35 * out(u, c1, c1 + .7), 1.45 * out(u, c2, c2 + .7); S.group(); S.box(-1.0, h1 / 2 + .02, 0, .5, h1 / 2 + .02, .42, RED); S.group(); S.box(1.0, h2 / 2 + .02, 0, .5, h2 / 2 + .02, .42, WHITE); person(S, 'A', -2.9, .2, 1.0, t=t, look=.25, L=(.85, 1.9, .3), mouth='talk' if c1 - .3 < u < c1 + 1.7 else 'smile', brow=.5); person(S, 'B', 2.7, .2, .1, t=t, look=-.3, R=(-.2, 1.65, .45), mouth='talk' if u > c2 - .3 else 'smile', brow=.7); m = s.line(2); p = pic(S, drift(u, x=-.1, y=1.6, h=6.5)); q, r = p.cam(-2.9, 2.65, .2), p.cam(2.7, 2.95, .2); f_ = 1 - ramp(u, m[0], m[0] + .3)
        p.say('Clever, funny, kind!', '聪明、风趣、善良！', 830, 130, (q[0] + 60, q[1] + 20), 44, ramp(u, c1 - .2, c1) * f_); p.say('Fairly punctual.', '还算守时。', 1420, 150, (r[0] - 10, r[1] + 5), 44, ramp(u, c2 - .2, c2) * f_); a_, b_ = p.cam(-1.0, 0, .6), p.cam(1.0, 0, .6); p.tag("the partner's words", '伴侣的说法', a_[0] - 24, a_[1] + 62, 38, ramp(u, c1, c1 + .3)); p.tag('their own words', '自己的说法', b_[0] + 24, b_[1] + 62, 38, ramp(u, c2, c2 + .3)); g = p.cam(-.75, h1, 0); z = p.cam(.75, h2, 0)
        k = ramp(u, m[0] + .1, m[0] + .45); p.cross(960, g[1] - 90, 74, k, 26) if u < s.cue('seems') - .1 else p.poly([(960 + 96 * pop(u, s.cue('seems') - .1, .35) * x, g[1] - 90 - 96 * pop(u, s.cue('seems') - .1, .35) * y) for x, y in HEART], RED); return p.im
    def c():
        S = Scene(); t0 = L[3][0]; me, yo = s.cap(3, 1), s.cap(3, 2); S.group(); D_ = At(2.6, 0, -1.0, -.35); S.box(0, 1.35, .08, .72, 1.35, .05, GREY, D_); S.box(0, 1.35, 0, .84, 1.45, .05, WHITE, D_); S.group(); C_ = At(-.2, 2.75, -1.0, .3); S.cyl(0, 0, 0, .55, .07, WHITE, C_, R=rot(0, PI / 2)); a_ = -(u - t0) * 3.0; S.hose([(0, 0, .1), (.40 * math.sin(-a_), .40 * math.cos(a_), .1)], .03, INK, C_, plain=True); S.hose([(0, 0, .1), (.26 * math.sin(-a_ / 12 + 2), .26 * math.cos(-a_ / 12 + 2), .1)], .045, INK, C_, plain=True)
        first = u < yo - .1; w, o = ('A', 'B') if first else ('B', 'A'); t1 = me - .2 if first else yo - .1; k = ramp(u, t1, t1 + .7) if u > me - .4 else 0; person(S, o, -2.0, .1, .9, t=t, look=.15, L=(.05, 1.5, .42), R=(-.02, 1.6, .42), mouth='flat', brow=0 if first else -1.1, feet=None, nod=.10 * math.sin(u * 5) * (k < .5)); person(S, w, lerp(2.4, 1.2, k), lerp(-.6, .5, k), -.1, t=t, walk=u * 14 if 0 < k < 1 else None, look=-.25, mouth='open' if k < 1 else 'talk' if first else 'flat', brow=1, L=(.62, 1.9, .3) if k == 1 and first else None) if k > 0 else None
        spare(S, u, s.dur - 1.3, -3.5, 1.6); p = pic(S, drift(u, x=0, y=1.75, h=5.7)); spare(S, u, s.dur - 1.3, -3.5, 1.6, p); q = p.cam(1.2, 2.75, .5)
        if first and k == 1:
            a_ = ramp(u, me + .5, me + .7); p.bubble(1480, 165, 460, 190, (q[0] + 40, q[1] + 20), a_)
            for i in range(4): x = 1318 + 108 * i + 4 * math.sin(u * 20 + i); p.rect(x - 42, 158, 84, 32, RED if i == 2 else GREY, a_, 8, 4); p.rect(x - 24, 134, 48, 26, WHITE, a_, 8, 4); [p.dot(x + d, 192, 11, INK, a_) for d in (-22, 22)]
            p.text('The traffic! 堵车！', 1480, 243, 32, a_, 'zh')
        elif not first: k2 = pop(u, s.cue('character') - .35, .35); p.c.save(); p.c.translate(1440, 215); p.c.rotate(-7); p.c.scale(k2, k2); p.rect(-280, -80, 560, 160, PAPER, 1, 14, 11, RED); p.two('ALWAYS LIKE THIS', '一贯如此', 0, -2, 48, 1, 'head', RED); p.c.restore(); p.line([(1330, 305), (q[0] + 70, q[1] + 40)], ramp(u, s.cue('character'), s.cue('character') + .3), 9, RED, head=32)
        return p.im
    im = panels(u, (0, a), (L[1][0] - .3, b), (L[3][0] - .3, c))
    return step(im, '2', 'Look closely', '仔细看看', u)
