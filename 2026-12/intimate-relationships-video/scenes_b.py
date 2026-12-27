"""The second half of the sheet, from talking to the screw."""
from scenes import *
from scenes import SCENES, scene, slide


def two_(S, u, t, seat, **k):
    """The couple on their bench."""
    for w, x, o in (('A', -.6, k.get('a', {})), ('B', .6, k.get('b', {}))): person(S, k.get(w, w), x, .1, 0, y=.33, at=seat, **(SIT | dict(t=t) | o))
@scene
def talk(s, u, t):
    L = [s.line(i) for i in range(5)]
    def a():
        S = Scene(); k = ease(u, .8, 1.7); j = .10 * math.sin(u * 16) * (u > 1.7) * (u < 2.5); x1, x2 = lerp(-1.3, -.42, k) + j, lerp(1.3, .50, k); person(S, 'A', -2.5, .1, 1.35, t=t, L=(.32, 1.6, .75), R=(-.2, 1.6, .75), mouth='o' if u > 1.7 else 'smile', brow=.8, look=.1); person(S, 'B', 2.5, .1, -.2, t=t, L=(.2, 1.7, .72), R=(-.32, 1.7, .72), mouth='o' if u > 1.7 else 'smile', brow=.8, look=-.1)
        for x, sg in ((x1, 1), (x2, -1)): S.group(); S.hose(bez((x - sg * .3, 1.62, .8), (x - sg * 1.0, 1.5, .85), (x - sg * 1.35, 1.6, .75)), .06, DARK); S.cyl(x, 1.62, .8, .26, .26, WHITE if sg > 0 else GREY, R=rot(0, 0, PI / 2))
        [S.cyl(x1 + .40, 1.62 + dy, .8 + dz, .045, .15, RED, R=rot(0, 0, PI / 2)) for dy, dz in ((.12, .05), (-.12, .05))]; [S.box(x2 - .27, 1.62, .8 + dz, .012, .10, .05, INK, plain=True) for dz in (-.12, .12)]; p = pic(S, drift(u, x=0, y=1.65, h=5.8)); q = p.cam(.05, 2.45, .8); p.text('!?', q[0], q[1], 130 * pop(u, 1.8, .3), 1, 'head', RED); return p.im
    def b():
        f = s.cap(1, 1); S = Scene(); say = L[2][0]; ask = say + 1.15
        for n, (z, W_) in enumerate(((0, ('A', 'B')), (-2.6, ('w1', 'm2')), (-5.2, ('old1', 'old2')))):
            if n: k = 1 - ramp(u, say - .6, say - .2)
            else: k = 1.
            S.fade = k * (1 if n == 0 else .55 if n == 1 else .3)
            for w, sg in zip(W_, (-1, 1)): C_ = At(sg * .62, 0, z, sg * PI / 2 * .86); chair(S, C_); person(S, w, 0, .05, 0, y=.0, at=C_, **(SIT | dict(sit=.40, feet=((.17, .10, .60), (-.17, .10, .60)))), t=t + n, mouth='talk' if (n == 0 and w == 'A' and (f < u < f + 1.6 or say < u < say + 1)) else 'smile' if u < ask else ('flat' if w == 'A' else 'grin'), brow=.4 if u < ask else (-.4 if w == 'A' else .8), look=(.5 if sg > 0 else -.5) * (.4 if u < say else 1))
        S.fade = 1.; p = pic(S, drift(u, x=0, y=path(u, (f, 1.75), (say, 1.55)), h=path(u, (0, 7.6), (f, 7.6), (say, 6.0)))); q, r = p.cam(-1.0, 2.75, 0), p.cam(1.0, 2.95, 0)
        if u < say - .3: p.tag('24 couples', '24对夫妻', 1560, 120, 46, ramp(u, s.cue('married') - .1, s.cue('married') + .15)); return p.im
        p.say("It's a bit cold in here.", '这儿有点冷。', 940, 130, (q[0] + 10, q[1] + 10), 48, ramp(u, say - .05, say + .1))
        M = [('Close the window.', '把窗户关上。', 300, 420), ('Come and sit closer.', '坐近一点。', 270, 580), ('Did you pay the heating bill?', '你交暖气费了吗？', 330, 740)]
        [p.tag(en, zh, x, y, 36, ramp(u, say + .55 + .22 * i, say + .75 + .22 * i), al=.5, col=RED) for i, (en, zh, x, y) in enumerate(M)]; p.say('Soup?', '要喝汤吗？', 1480, 150, (r[0], r[1] + 10), 52, ramp(u, ask + .35, ask + .5)); return p.im
    def d():
        S = Scene(); n0 = L[3][0]; no = s.cap(3, 1); up = 1.15 * out(u, n0 + .6, n0 + 2.2); dn = ease(u, no + .1, no + .8); h1, h2 = lerp(.9 + up, 1.2, dn), lerp(.9, 1.2, dn)
        for x, h, c, w in ((-.8, h1, RED, 'B'), (2.1, h2, WHITE, 'n1')): S.group(); S.box(x, h / 2, 0, .72, h / 2, .55, c); person(S, w, x, 0, .62, y=h, t=t, k=.72, mouth='grin' if w == 'B' and u < no else 'o' if w == 'B' and u < no + 1 else 'flat' if w == 'B' else 'smile', brow=.8, look=(.5 if w == 'B' else -.5) * dn, L=(.62, 2.35, .1) if w == 'B' and u < no else None, R=(-.62, 2.35, .1) if w == 'B' and u < no else None)
        p = pic(S, drift(u, x=0, y=1.95, h=6.6)); q, r = p.cam(-.8, .30, .56), p.cam(2.1, .30, .56); p.two('husband or wife', '丈夫或妻子', q[0] - 6, q[1] - 6, 30, 1, 'body', WHITE); p.two('a stranger', '陌生人', r[0] - 6, r[1] - 6, 30); a_ = 1 - ramp(u, no, no + .2); p.tag('expected understanding', '以为能听懂多少', 1500, 130, 42, ramp(u, n0 + .3, n0 + .5) * a_); p.tag('actual understanding', '实际听懂多少', 1500, 130, 42, ramp(u, no + .2, no + .4), col=RED); return p.im
    def e():
        S = Scene(); one = u < s.cap(4, 1) - .1; c = L[4][0] if one else s.cap(4, 1); person(S, 'A', -2.1, .1, 1.35, t=t, L=(.35, 1.75, .6) if one else None, R=(-.1, 1.6, .6) if one else None, mouth='talk', brow=.4, look=.05, nod=0 if one else .1)
        if one: person(S, 'n1', 2.1, .1, -.2, t=t, look=-.05, mouth='smile', nod=.12 * math.sin(u * 6), brow=.4)
        else: person(S, 'B', 2.1, .1, -.2, t=t, look=-.05, mouth='o', brow=1, L=(.42, 1.25, .62), R=(-.42, 1.25, .62)); toaster(S, At(1.52, 1.12, .52, -.62, k=.80))
        spare(S, u, s.dur - 1.2, -.4, 2.0); p = pic(S, drift(u, x=0, y=2.05, h=6.6)); spare(S, u, s.dur - 1.2, -.4, 2.0, p); q = p.cam(-2.1, 2.7, .1); a_ = ramp(u, c + .15, c + .35)
        if one:
            p.bubble(1110, 190, 760, 300, (q[0] + 50, q[1] + 20), a_); 
            for i in range(3): x = 840 + 270 * i; p.text(str(i + 1), x - 60, 118, 56, a_ * ramp(u, c + .3 + .3 * i, c + .45 + .3 * i), 'head', RED); aa = a_ * ramp(u, c + .3 + .3 * i, c + .45 + .3 * i); z = [[(0, 60), (0, -20), (70, -20)], [(-40, 40), (30, 40), (30, -30), (80, -30)], [(-30, 50), (60, -40)]][i]; p.line([(x + a__, 222 + b__) for a__, b__ in z], 1, 9, INK, aa, head=30, smooth=False); p.rect(x - 60, 292, 130, 12, GREY, aa); p.rect(x - 60, 314, 90, 12, GREY, aa)
        else: p.say('Pass me the thing. By the thing.', '把那个递给我，就在那个旁边。', 1060, 150, (q[0] + 40, q[1] + 15), 46, a_)
        return p.im
    im = panels(u, (0, a), (L[1][0] - .3, b), (L[3][0] - .3, d), (L[4][0] - .3, e)); return step(im, '3', 'Connect the parts', '连接零件', u) if not (L[2][0] - .4 < u < L[3][0] - .3) or 1 else im


def cat(S, at): S.group(); S.ball(0, .30, 0, (.30, .30, .22), DARK, at); S.ball(0, .72, .05, .21, DARK, at); [S.lathe(((0, 0), (.09, 0), (0, .18)), x, .86, .05, DARK, at) for x in (-.12, .12)]; [S.ball(x, .75, .23, .035, WHITE, at) for x in (-.08, .08)]; S.hose([(.25, .1, 0), (.45, .2, .1), (.42, .45, .1)], .05, DARK, at)
@scene
def scale(s, u, t):
    L = [s.line(i) for i in range(6)]
    def a():
        S = Scene(); B = bench(S, At(.6, 0, 0, .30), lambda n: 1 if n not in ('post1', 'post2', 'back1', 'back2') else ease(u, .4, 1.6) if n.startswith('post') else .62); person(S, 'A', -2.1, .5, 1.3, t=t, lean=.55, sit=.0, look=0, nod=-.2, L=(.5, .95, .75), mouth='flat', brow=.6); person(S, 'B', 3.1, .3, .1, t=t, look=-.35, nod=-.35, L=(.15, 1.7, .45), mouth='flat', brow=.7); p = pic(S, drift(u, x=.45, y=1.95, h=6.2)); hp = s.cue('happiness'); q = p.cam(.6, 3.3, .3); z = pop(u, hp - .2, .35); f_ = 1; [p.poly([(900 + 80 * z * x, 140 - 80 * z * y) for x, y in HEART], c, 1, w) for c, w in ((RED, 0), (INK, 5))] if z > 0 else None; p.text('+ ?', 1070, 175, 110, ramp(u, hp + .3, hp + .5), 'head'); return p.im
    def b():
        g, i_, o = s.cap(1, 0) + 1.9, s.cap(1, 1), s.cap(1, 2); e1, e2 = s.cap(2, 0), s.cap(2, 1); S = Scene(); kg, ki, ko = (pop(u, c, .4) for c in (g, i_ + .3, o + .3)); good = lerp(1., .35, ease(u, e2, e2 + .6)); invest = lerp(1., .25, ease(u, e1, e1 + .5)); invest = lerp(invest, 1.35, ease(u, e2 + .2, e2 + .8)); out_ = lerp(1., 1.3, ease(u, e1 + .2, e1 + .8)); out_ = lerp(out_, .8, ease(u, e2 + .2, e2 + .8))
        def tilt(v): q = lambda c: ease(v, c, c + .9); bal = .8 * q(g) + .9 * q(i_ + .3) - 1.25 * q(o + .3); bal += -1.35 * ease(v, e1 + .3, e1 + 1.3) + 1.75 * ease(v, e2 + .3, e2 + 1.3); return .22 * math.tanh(1.3 * bal)
        r = tilt(u) + .02 * math.sin(u * 4) ; S.group(); S.lathe(((0, 0), (.8, 0), (.7, .16), (.12, .2), (.09, 2.5), (0, 2.5)), 0, 0, 0, GREY); S.group(); bm = At(0, 2.5, 0, 0, 0, r); S.box(0, 0, 0, 2.35, .07, .08, DARK, bm); S.ball(0, 0, .02, .16, RED, bm); PAN = []
        for sg in (-1, 1):
            e = bm(sg * 2.25, 0, 0); S.group(); y0 = e[1] - 1.55; [S.hose([e, (e[0] + .85 * math.sin(a_), y0 + .06, e[2] + .85 * math.cos(a_))], .018, INK, plain=True) for a_ in (0, 2.1, 4.2)]; S.lathe(((0, -.05), (.75, -.05), (.95, .08), (.90, .08), (.72, .0), (0, .0)), e[0], y0, e[2], WHITE); PAN.append((e[0], y0 + .02, e[2]))
        l_, r_ = PAN; heart(S, At(l_[0] - .30, l_[1] + .50 * kg * good + .06, l_[2], .3), .50 * kg * good, .14) if kg > 0 else None
        if ki > 0: z = ki; q = At(*l_).at(.40, 0, .1, .25, k=z * invest ** .5); S.group(); S.box(0, .20, 0, .30, .20, .24, CARD, q); S.box(0, .43, 0, .31, .03, .25, CARD, q); S.group(); S.box(.02, .64, 0, .24, .18, .18, GREY, q); S.box(.02, .84, .0, .08, .03, .04, DARK, q); cat(S, q.at(0, .86, 0, .1, k=.62))
        if ko > 0: q = At(*r_).at(0, 0, 0, -.2, k=ko * out_); S.group(); S.box(0, .75, -.05, .42, .75, .04, WHITE, q); S.box(0, .72, .0, .34, .70, .02, INK, q, plain=True); S.group(); S.box(.34, .72, 0, .34, .70, .025, GREY, At(R=q.R @ rot(-1.1 - .1 * math.sin(u * 3)), o=q(-.34, 0, .03)).at(0, 0, 0)); [S.ball(.18 * math.sin(i * 2.4), .35 + .3 * i, .03, .035, RED, q, plain=True) for i in range(4)]
        p = pic(S, drift(u, x=0, y=1.65, h=5.9)); a_, b_ = p.cam(l_[0], l_[1] - .15, 1.0), p.cam(r_[0], r_[1] - .15, 1.0)
        p.tag('how good it is', '过得好不好', a_[0] - 220, a_[1] + 50, 36, ramp(u, g, g + .2)); p.tag('what you put in', '投入了多少', a_[0] + 120, a_[1] + 50, 36, ramp(u, i_ + .3, i_ + .5)); p.tag('what else is out there', '外面有什么', b_[0], b_[1] + 50, 36, ramp(u, o + .3, o + .5)); z1 = ramp(u, e1 + .9, e1 + 1.1) * (1 - ramp(u, e2, e2 + .2)); p.tag('ends', '结束', 1540, 160, 60, z1, col=RED); p.tag('stays', '不散', 700, 160, 60, ramp(u, e2 + .9, e2 + 1.1), col=RED); return p.im
    def c():
        away = L[4][0]; S = Scene(); C_ = At(-2.0, 0, .9, 1.7); chair(S, C_); ea = ramp(u, s.cap(4, 0) + .4, s.cap(4, 0) + .9); person(S, 'A', 0, .05, 0, at=C_, sit=.40, feet=SIT['feet'], t=t, look=lerp(0, -.95, ea), nod=.15 * ea, mouth='flat' if ea < .5 else 'grin', brow=.3, L=(.3, 1.5 + .12 * ea, .55), R=(-.25, 1.45, .55)); S.group(); S.box(0, 0, 0, .22, .05, .16, CARD, At(R=C_.R, o=C_(.02, 1.52 + .1 * ea, .62))); S.box(0, .06, 0, .20, .02, .15, RED, At(R=C_.R, o=C_(.02, 1.52 + .1 * ea, .62))); S.box(0, .12, 0, .22, .05, .16, CARD, At(R=C_.R, o=C_(.02, 1.52 + .1 * ea, .62)))
        F_ = At(1.7, .55, -.6, -.35); S.group(); S.box(0, 1.35, -.12, 1.25, 1.45, .06, WHITE, F_); S.box(0, 2.82, .02, 1.33, .07, .14, DARK, F_); S.box(0, -.12, .02, 1.33, .07, .14, DARK, F_); [S.box(x, 1.35, .02, .07, 1.5, .14, DARK, F_) for x in (-1.33, 1.33)]; [S.box(x, -.28, -.1, .06, .28, .06, DARK, F_) for x in (-.9, .9)]
        i = int(max(0, (u - s.cap(3, 1)) / 1.35)) ; w = ('m1', 'w1', 't1', 'w2', 'm2')[i % 5]; v = (u - s.cap(3, 1)) % 1.35; wk = .10 * math.sin(u * 5)
        if u > s.cap(3, 1) - .1: person(S, w, 0, .22, 0, at=F_, k=.86, t=1, L=(.75, 2.2 + wk, .1) if i % 2 else (.45, 1.35, .35), R=(-.45, 1.35, .35), mouth='grin', brow=(1, 0), look=.25, tilt=.06 * math.sin(u * 3))
        p = pic(S, drift(u, x=-.1, y=1.7, h=5.8)); q = p.cam(F_(0, 1.4, .4))
        if u > s.cap(3, 1) - .1:
            for j in range(5): a__ = -2.6 + j * .52; e = .5 + .5 * math.sin(u * 5 + j * 1.9); x, y = q[0] + 200 * math.cos(a__), q[1] - 40 + 215 * math.sin(a__); r = 26 * e; p.poly([(x + (r if k % 2 == 0 else r * .32) * math.cos(k * PI / 4), y + (r if k % 2 == 0 else r * .32) * math.sin(k * PI / 4)) for k in range(8)], RED)
        if u > away: r = p.cam(C_(0, 2.75, 0)); p.say('Nice sandwich.', '这三明治真香。', 520, 330, (r[0] - 30, r[1] + 20), 44, ramp(u, s.cap(4, 1), s.cap(4, 1) + .2))
        else: p.tag("Miller's test, 1997", '米勒的实验，1997年', 640, 330, 40, ramp(u, L[3][0] + .3, L[3][0] + .5) * (1 - ramp(u, away - .3, away)))
        return p.im
    def d():
        S = Scene(); t0 = L[5][0]; k = ease(u, t0 + .9, t0 + 2.6); person(S, 'A', -1.0, 1.1, .8, t=t, look=.1, nod=.30, L=(.45, 1.45, .55), mouth='smile', R=(-.2, 1.35, .55)); S.group(); cn = At(-.62, 1.28, 1.6, .4, .3 + .1 * math.sin(u * 2)); S.cyl(0, 0, 0, .18, .16, GREY, cn); S.hose([(.1, -.08, .1), (.12, .12, .42)], .035, GREY, cn)
        def flower(x, z, h, c, r=.11): S.group(); sw = .05 * math.sin(u * 1.8 + x); S.hose([(x, 0, z), (x + sw / 2, h / 2, z), (x + sw, h, z)], .025, DARK, plain=True); [S.ball(x + sw + r * 1.1 * math.cos(a), h + r * 1.1 * math.sin(a), z, r * .75, c, part=int(1e5 + x * 97 + z * 991)) for a in np.linspace(0, 2 * PI, 6)[:-1]]; S.ball(x + sw, h, z + r * .4, r * .7, WHITE)
        [flower(-.5 + .55 * i, 2.0 + .25 * (i % 2), .42 + .1 * (i % 3), RED if i in (1, 3) else WHITE) for i in range(5)]; [(S.group(), S.slab(((-.13, 0), (.13, 0), (.13, 1.12), (0, 1.32), (-.13, 1.12)), -3.8 + .34 * i, 0, -1.2, 1, .03, WHITE)) for i in range(24)]; S.group(); [S.box(0, y, -1.26, 4.2, .05, .03, GREY) for y in (.35, .9)]; [flower(-3.6 + .62 * i, -2.2 - .5 * (i % 3), 1.7 + .5 * ((i * 7) % 5) / 4, RED if i % 3 else GREY, .24) for i in range(13)]
        spare(S, u, L[5][1] - .1, 1.6, 2.6); p = pic(S, Cam(lerp(-1.75, .1, k) + .05 * math.sin(u * .3), lerp(1.45, 2.0, k), lerp(1.6, 0, k), lerp(4.2, 7.2, k), .15, .40)); spare(S, u, L[5][1] - .1, 1.6, 2.6, p); return p.im
    im = panels(u, (0, a), (L[1][0] - .3, b), (L[3][0] - .3, c), (L[5][0] - .3, d)); return step(im, '4', 'What holds it together?', '是什么在维系它？', u, u > L[5][0])


THREE = (('closeness', '亲近', WHITE), ('desire', '欲望', RED), ('staying', '留下来', DARK))
def stool(S, at, k=(1, 1, 1), top=1.):
    """Three legs under one seat."""
    for i, (_, _, c) in enumerate(THREE):
        a = (-2.3, 0., 2.3)[i]; e = 1 - k[i]
        if k[i] > .01: S.group(); S.hose([(1.0 * math.sin(a) * (1 + 1.3 * e), .10, .75 * math.cos(a) * (1 + 1.3 * e)), (.38 * math.sin(a) * (1 + 3 * e), 1.45, .30 * math.cos(a) * (1 + 3 * e))], .13, c, at)
    if top > .01: S.group(); S.cyl(0, 1.55 + 2.2 * (1 - top), 0, .95, .10, PALE, at)
@scene
def love(s, u, t):
    L = [s.line(i) for i in range(3)]
    def a():
        C = [s.cue(w) - .15 for w in ('closeness', 'desire', 'decision')]; S = Scene(); at = At(0, 0, 0, .15); k = [out(u, c, c + .5) for c in C]; tp = max(1e-3, 1 - fall(u, C[2] + .8, 1, 9, .3)); y = 1.55 + 2.4 * (1 - tp)
        stool(S, at, k, 0)
        ln = ease(u, C[0] - .7, C[0]); hy = lerp(1.45 + .10 * abs(math.sin(u * 3.2)), 4.0, ln)
        if u < C[0]: heart(S, At(0, hy, 0, .3 * math.sin(u * .9)), 1.15, .30); S.fade = 1 - ln; person(S, 'A', -2.6, .3, 1.2, t=t, look=.1, mouth='o', brow=.8, R=(-.12, 2.2, .42)); person(S, 'B', 2.6, .3, -.1, t=t, look=-.1, mouth='smile', brow=.6); S.fade = 1.
        if u > C[2] + .8: S.group(); S.cyl(0, y, 0, .95, .10, PALE, at); heart(S, At(0, y + .62, 0, .5 * math.sin(u * .8)), .50, .16)
        p = pic(S, drift(u, x=0, y=1.55, h=5.6))
        for i, (en, zh, c) in enumerate(THREE): q = p.cam(at(*((-.95, .55, -.5), (.12, .55, .75), (.95, .55, -.5))[i])); x, y_ = ((430, 470), (1330, 760), (1500, 470))[i]; p.tag(en, zh, x, y_, 54, ramp(u, C[i], C[i] + .25), col=RED if i == 1 else INK); sd = 1 if q[0] > x else -1; w = tw(en, 54, 'body') / 2 + 22; p.line([(x + sd * w, y_ - 14), (q[0], q[1])], ramp(u, C[i] + .1, C[i] + .35), 4, RED if i == 1 else INK)
        return p.im
    def b():
        S = Scene(); C = [s.cap(1, i) for i in (1, 2, 3)]; X = (-3.3, 0, 3.3); K = ((1, 0, 1), (0, 1, 0), (0, 0, 1)); al = [pop(u, c - .15, .35) for c in C]
        if u < C[0] + .1: ot = s.cue('out'); q_ = [1 - ease(u, ot + .15 * i, ot + .15 * i + .7) for i in range(3)]; S.fade = 1 - ramp(u, C[0] - .3, C[0]); stool(S, At(0, 0, .3, .15, k=1.25), (1, 1, 1) if u < ot else (1, q_[1], 1), 1); heart(S, At(0, 2.7 - .22 * ease(u, ot + .3, ot + .8), .3, .3), .55 * (1 - .4 * ease(u, ot, ot + .8)), .16); S.fade = 1.
        for x, k, a_ in zip(X, K, al): stool(S, At(x, 0, -1.6, .15, k=.8 * max(a_, .001)), k, 1) if a_ > 0 else None
        if al[0] > 0: person(S, 'w2', X[0] - .62, .7, 1.0, t=t, k=.80 * al[0], look=.2, mouth='open', nod=-.2 + .15 * math.sin(u * 11), brow=.5, L=(.45, 1.3, .5)); person(S, 't1', X[0] + .62, .7, .1, t=t, k=.80 * al[0], look=-.2, mouth='grin', nod=.15 * math.sin(u * 11 + 1), brow=.5)
        if al[1] > 0: person(S, 'x1', X[1] + .75, .3, .9, t=t, k=.80 * al[1], look=.45, mouth='flat', L=(.12, 1.7, .5), R=(-.12, 1.7, .5), nod=.3); person(S, 'm2', X[1] - .62, 1.0, 1.1, t=t, k=.80 * al[1], look=.35, mouth='wave', brow=.9, L=(.15, 1.65, .4), R=(-.15, 1.65, .4), eyes=(.5, 0))
        if al[2] > 0: bw = .5 * max(0, math.sin((u - C[2]) * 2.6)); person(S, 'n1', X[2] - .85, .7, 1.45, t=t, k=.78 * al[2], lean=bw, mouth='smile'); person(S, 'h1', X[2] + .85, .7, -.35, t=t, k=.78 * al[2], lean=.5 * max(0, math.sin((u - C[2]) * 2.6 + PI)), mouth='smile')
        p = pic(S, drift(u, x=0, y=1.35, h=7.3))
        for x, a_, c, en, zh in zip(X, al, C, ('a friendship', 'a crush', 'a very polite marriage'), ('一段友谊', '一场迷恋', '一桩客气的婚姻')): q = p.cam(x, 0, 1.2); p.tag(en, zh, q[0], q[1] + 50, 40, ramp(u, c, c + .25))
        if al[1] > 0: h_ = p.cam(X[1] - .62, 2.3, 1.0); [p.poly([(h_[0] - 20 + 26 * math.sin(i * 2 + u * 2) + 22 * x, h_[1] - 30 - 40 * ((u * 1.2 + i * .33) % 1) * 2 - 22 * y) for x, y in HEART], RED, 1 - ((u * 1.2 + i * .33) % 1)) for i in range(3)]
        return p.im
    def c():
        S = Scene(); t0 = L[2][0]; yr = ramp(u, t0 + .3, s.cap(2, 1) - .4); X = (-2.7, 0, 2.7); lv = (lerp(.55, 1.55, ease(yr)), lerp(1.75, .72, ease(yr, 0, .7)), lerp(.45, 1.45, ease(yr)))
        for i, x in enumerate(X): S.group(); S.lathe(((0, 0), (.36, 0), (.48, .62), (.54, .62), (.54, .74), (0, .74)), x, 0, 0, CARD)
        for i in (0, 2):
            h = lv[i]; x = X[i]; S.group(); S.hose([(x + .06 * math.sin(3 * q + u) * q, .7 + 1.75 * h * q / 1.0 * .75, 0) for q in np.linspace(0, 1, 8)], .055, DARK, plain=True)
            for j in range(int(4 + 8 * h)): q = (j + .8) / (4 + 8 * h); sd = 1 if j % 2 else -1; y = .7 + 1.31 * h * q; S.group(); S.ball(x + sd * (.12 + .20 * (1 - q * .4)), y, .05, (.21, .10, .12), (WHITE, None, GREY)[i])
        f_ = lv[1]; fl = tuple((round(a, 3), round(b, 3)) for a, b in ((0, 1.35 + .10 * math.sin(u * 9)), (.24, .70), (.38, .92 + .08 * math.sin(u * 7)), (.50, .25), (.36, -.25), (0, -.42), (-.36, -.25), (-.50, .25), (-.34, .85 + .08 * math.sin(u * 8)), (-.22, .62))); S.group(); S.slab(fl, X[1], .74 + .42 * f_ * .75, 0, .75 * f_, .10, RED)
        p = pic(S, drift(u, x=0, y=1.45, h=6.4)); [p.tag(en, zh, *(lambda q: (q[0], q[1] + 52))(p.cam(X[i], 0, .5)), 42, 1, col=RED if i == 1 else INK) for i, (en, zh, _) in enumerate(THREE)]; p.text(f'{int(1 + 24 * yr)}', 1590, 150, 110, 1, 'head'); p.text('years 年', 1590, 196, 38, 1, 'zh'); return p.im
    def d():
        S = Scene(); t0 = s.cap(2, 1); G = [('old2', -3.2, .2, .9), ('w2', -1.75, .2, .8), ('h1', -.45, .3, .62), ('t1', .85, .2, .5), ('n1', 2.1, .3, .4), ('m1', 3.4, .2, .2)]; crowd_of(S, [(w, x, z, y, dict(k=pop(u, t0 - .1 + .10 * i, .35) or .001, mouth=('grin', 'open', 'smile')[i % 3], brow=.4, nod=.10 * math.sin(u * 5 + i), look=.3 * math.sin(i * 2), L=(.62, 2.25 + .1 * math.sin(u * 6 + i), .1) if i in (1, 4) else None)) for i, (w, x, z, y) in enumerate(G)], t); D = L[2][1]; spare(S, u, D, 1.2, 2.0); p = pic(S, drift(u, x=0, y=1.75, h=6.2)); spare(S, u, D, 1.2, 2.0, p); p.tag('Chapter 7: Friendship', '第七章：友谊', 1500, 120, 52, ramp(u, s.cue('chapter') - .1, s.cue('chapter') + .15), col=RED); return p.im
    im = panels(u, (0, a), (L[1][0] - .3, b), (L[2][0] - .3, c), (s.cap(2, 1) - .3, d)); return step(im, '5', 'Love', '爱', u)


@scene
def wobble(s, u, t):
    L = [s.line(i) for i in range(5)]
    def a():
        S = Scene(); ev = s.cap(0, 1); w = .055 * (1 if math.sin(u * 6.5) > 0 else -1) * abs(math.sin(u * 6.5)) ** .5; B = bench(S, At(0, 0, .4, .25), wob=w); two_(S, u, t, B, a=dict(tilt=-w * 1.5, mouth='wave', brow=.8, look=.3), b=dict(tilt=-w * 1.5, mouth='wave', brow=.8, look=-.3)); k = ramp(u, ev - .2, ev + .5)
        for i, (x, a_, b_) in enumerate(((-3.9, 'old1', 'old2'), (3.9, 'm1', 'm2'))):
            if k > 0: w2 = .055 * math.sin(u * 6.5 + 2 + i * 2); B2 = bench(S, At(x, 0, -.9, .25), wob=w2); two_(S, u, t + i, B2, A=a_, B=b_, a=dict(tilt=-w2, mouth='flat', brow=.8), b=dict(tilt=-w2, mouth='o', brow=.8))
        p = pic(S, drift(u, x=0, y=path(u, (ev - .4, 1.7), (ev + .6, 1.9)), h=path(u, (ev - .4, 5.4), (ev + .6, 7.6)))); return p.im
    def b():
        S = Scene(); rl = s.cue('rolling'); sh = s.cue('quarrel'); roll = u > rl - .2; what = s.cue('matters')
        if not roll:
            j = .02 * math.sin(u * 40); person(S, 'A', -1.45 + j, .3, 1.35, t=t, mouth='open', brow=-1, look=.05, lean=.12, L=(.6, 1.7, .5), R=(-.5, 1.75, .45)); person(S, 'B', 1.45 - j, .3, -.2, t=t, mouth='open' if u > what else 'flat', brow=-1, look=-.05, lean=.10, L=(.5, 1.75, .45), R=(-.6, 1.7, .5)); p = pic(S, drift(u, x=0, y=1.6, h=5.4)); q, r = p.cam(-1.0, 2.35, .6), p.cam(1.0, 2.5, .6)
            for (x, y, tp, c0) in ((800, 150, q, L[1][0]), (1440, 170, r, what)):
                a_ = ramp(u, c0, c0 + .1)
                if a_ > 0: n = 15; pts = [(x + (230 if i % 2 else 170) * math.cos(2 * PI * i / n / 1.0) * (1 + .04 * math.sin(u * 30 + i)), y + (110 if i % 2 else 76) * math.sin(2 * PI * i / n)) for i in range(n)]; p.poly(pts, WHITE); p.poly(pts, INK, 1, 6); p.text('THE LID! 盖子！' if x < 1000 else 'WHICH LID? 哪个盖子？', x, y + 14, 36, 1, 'zb')
            return p.im
        e = ease(u, rl, rl + .35); a_ = lerp(0, PI * .97, ease(u, rl + .1, rl + 1.0)); D = person(S, 'B', 0, 0, .35, t=t, big=1, eyes=(-math.cos(a_) * .9 * e, math.sin(a_) * 1.0 * e), mouth='flat', brow=.6, look=-.05, nod=-.12 * e, roll=.12 * e)
        for i in range(9):
            c = rl + .75 + .16 * i; k = u - c
            if k > 0: x0 = -2.3 + 4.6 * rnd(i, 3); vx = (rnd(i, 5) - .5) * 1.6; screw(S, At(x0 + vx * k, 1.1 + 5.6 * k * (.7 + .4 * rnd(i, 6)) - 7 * k * k, 1.0 + .3 * rnd(i, 7), 0, 6 * k + i, 5 * k), .36)
        p = pic(S, drift(u, x=0, y=2.15, h=lerp(4.2, 3.6, e))); f_ = s.cue('shouting') - .4
        if u > f_: p.tag('shouting: 1', '大喊大叫：1颗', 1560, 330, 44, ramp(u, f_, f_ + .2)); 
        p.tag(f'eye-rolling: {int(clamp((u - rl - .75) / .16, 0, 9))}', f'翻白眼：{int(clamp((u - rl - .75) / .16, 0, 9))}颗', 1560, 180, 52, ramp(u, rl + .7, rl + .9), col=RED); return p.im
    def c():
        S = Scene(); f = s.cap(2, 1); c5 = s.cue('five') - .1; un = s.cue('unfriendly') - .1; person(S, 'A', -2.7, 0, 1.25, t=t, mouth='talk' if u < c5 or u > un else 'smile', brow=-.6 if u < c5 else .3, look=.05, L=(.55, 1.65, .5)); person(S, 'B', 2.7, 0, -.1, t=t, mouth='flat' if u < c5 else 'smile', brow=-.4 if u < c5 else .4, look=-.05, R=(-.55, 1.65, .5))
        for i in range(6):
            k = pop(u, c5 + .22 * i if i < 5 else un, .35); x = -1.55 + .62 * i; y = 1.55 + .06 * math.sin(u * 3 + i)
            if k <= 0: continue
            if i < 5: heart(S, At(x, y, .5, .3), .27 * k, .07)
            else: S.group(); S.slab(tuple((a * .30, b * .30) for a, b in ((-.1, 1.2), (.65, 1.2), (.25, .25), (.75, .25), (-.35, -1.3), (-.05, -.1), (-.6, -.1))), x, y, .5, k, .07, INK, At(), plain=True)
        p = pic(S, drift(u, x=0, y=1.6, h=6.0)); q, r = p.cam(-.31, .85, .5), p.cam(1.55, .85, .5); p.text('5', q[0], q[1] + 60, 130, ramp(u, c5 + .9, c5 + 1.1), 'head', RED); p.text('1', r[0], r[1] + 60, 130, ramp(u, un, un + .2), 'head'); p.text(':', (q[0] + r[0]) / 2 + 40, q[1] + 52, 110, ramp(u, un, un + .2), 'head'); return p.im
    def d():
        S = Scene(); f = s.cap(3, 1); hp, bc, nb = s.cap(4, 0), s.cap(4, 1), s.cap(4, 2); M_ = At(.9, 0, -.3, .0); S.group(); S.box(0, 1.35, 0, 1.45, 1.35, .70, WHITE, M_); S.box(0, .10, 0, 1.52, .10, .76, DARK, M_); S.box(0, 1.55, .71, 1.05, .62, .02, INK, M_, plain=True); [S.cyl(x, 2.95, 0, .24, .12, GREY, M_, R=rot(0, PI / 2)) for x in (-.8, .8)]; [S.box(-.8 + .32 * i, .62, .73, .11, .07, .02, RED if (int(u * 6) + i) % 3 == 0 else GREY, M_) for i in range(6)]
        for i in range(12):
            k = ramp(u, f + .25 * i, f + .25 * i + .55)
            if 0 < k < 1: S.group(); S.box(lerp(-4.4, -.9, k), .9 + 1.2 * math.sin(PI * k * .8) + .1, .3, .30, .22, .03, CARD if i % 3 else RED)
        n = clamp((u - f) / 2.8); person(S, 'x1', -2.6, .5, .9, t=t, look=.2, L=(.5, 1.5, .5), mouth='smile' if u < bc else 'o', brow=.6); p = pic(S, drift(u, x=-.35, y=1.65, h=5.7)); face_ = M_.at(0, 1.55, .735)
        def screen(q):
            g = (.55, .95, .62)
            if u < hp - .1: q.text(f'{int(43 * n)}', 190, 120, 88, 1, 'head', WHITE); q.text('studies 项研究', 190, 164, 30, 1, 'zh', WHITE); q.text(f'{int(11196 * n):,}', 490, 120, 72, 1, 'head', WHITE); q.text('couples 对伴侣', 490, 164, 30, 1, 'zh', WHITE); q.rect(80, 230, 540, 40, None, line=5, ink=WHITE); q.rect(88, 238, 524 * n, 24, RED)
            else:
                a1 = ramp(u, hp + .6, hp + .8); q.text('Happy now? 现在幸福吗？', 60, 90, 36, 1, 'zh', WHITE, 0); q.tick(590, 78, 34, a1, 14, RED); a2 = ramp(u, bc, bc + .2); q.text('Happier next year? 明年呢？', 60, 200, 36, a2, 'zh', WHITE, 0); q.text('?' if u % .6 < .42 else '', 590, 226, 90, a2, 'head', RED); q.text('(' + '.' * (int(u * 4) % 4) + ')', 60, 290, 40, a2, 'head', WHITE, 0)
        p.on(face_, 700, 413, screen, 1.05, .62); return p.im
    def e():
        nb = s.cap(4, 2); S = Scene(); at = At(.2, 0, 0, .35); S.group(); S.box(0, .07, 0, 1.75, .05, 1.15, RED, at); S.box(-.86, .22, 0, .80, .12, 1.05, WHITE, at, R=rot(0, 0, .04)); S.box(.86, .22, 0, .80, .12, 1.05, WHITE, at, R=rot(0, 0, -.04)); person(S, 'A', -2.9, .3, 1.0, t=t, look=.1, nod=.3, brow=.7, mouth='o'); person(S, 'B', 2.9, .0, .15, t=t, look=-.2, nod=.35, brow=.7, mouth='flat', R=(-.1, 1.7, .45)); spare(S, u, L[4][1] - .1, 1.4, 2.2); p = pic(S, drift(u, x=0, y=1.2, h=5.6, pitch=.62)); spare(S, u, L[4][1] - .1, 1.4, 2.2, p)
        pg = lambda x, r: At(R=at.R @ rot(0, 0, r) @ rot(0, -PI / 2), o=at(x, .345, 0)); p.on(pg(-.86, .04), 480, 640, lambda q: [q.text('14', 60, 110, 80, 1, 'head', INK, 0)] + [q.rect(60, 160 + 44 * i, 360 - 70 * (i % 3 == 2), 12, GREY) for i in range(10)], .78, 1.03); p.on(pg(.86, -.04), 480, 640, lambda q: (q.text('15', 60, 110, 80, 1, 'head', RED, 0), q.rect(56, 160, 368, 420, None, 1, 14, 6, RED, (22, 18)), q.text('?', 240, 450, 230, 1, 'head', RED)), .78, 1.03); return p.im
    im = panels(u, (0, a), (L[1][0] - .3, b), (L[2][0] - .3, c), (L[3][0] - .3, d), (s.cap(4, 2) - .3, e)); return step(im, '6', 'It wobbles', '它晃了', u)


@scene
def page(s, u, t):
    """The plain page: no number, no arrow, no screw."""
    L = [s.line(i) for i in range(4)]; slow = dict(brow=.8, blink=.25)
    def lone(S, x, near=0.): person(S, 'x1', x, 0, .75, t=t * .6, sit=.86, feet=((.17, .10, .78), (-.17, .10, .78)), L=(.10, .72, .72), R=(-.10, .72, .72), lean=.18, nod=lerp(.42, .12, near), look=.45 * near, mouth='flat', **slow)
    def a(): S = Scene(0); lone(S, 0); return pic(S, Cam(0, 1.0, 0, lerp(8.2, 6.2, ramp(u, 0, 8)), .15, .42)).im
    def b():
        c = s.cap(1, 1); m = s.cap(1, 2); S = Scene(0); k = ramp(u, c - .2, c + .8); d = ramp(u, s.cue('one') if 0 else c + .4, c + 1.6)
        for i, (w, x) in enumerate((('w1', -2.3), ('x1', 0), ('h1', 2.3))): S.fade = k * (1 if i == 1 else lerp(1, .35, d)); person(S, w, x - 1.0 * ramp(u, m, m + 1), 0, .15 if i != 1 else .30, t=t * .6 + i, mouth='flat', nod=.10 if i != 1 else .30, **slow)
        S.fade = ramp(u, m, m + .9); person(S, 'm1', 3.4, 0, .0, t=t * .6, mouth='flat', nod=.30, **slow) if S.fade > .01 else None; S.fade = 1.; p = pic(S, Cam(0, 1.7, 0, 6.6, .15, .42)); q = p.cam(-1.0 * ramp(u, m, m + 1), 0, .6); p.tag('nearly 1 woman in 3', '将近三分之一的女性', q[0], q[1] + 40, 42, d); q = p.cam(3.4, 0, .6); p.tag('men too', '男性也有', q[0], q[1] + 40, 42, ramp(u, m + .4, m + 1.2)); return p.im
    def c():
        S = Scene(0); n = s.cue('never'); k = ramp(u, n - .1, n + 1.1); lone(S, 1.5); S.fade = 1 - k; S.group(); T_ = At(-1.6, .14, .7, .9); S.cyl(0, 0, -.35, .14, .42, RED, T_, R=rot(0, PI / 2)); S.cyl(0, 0, .45, .045, .45, GREY, T_, R=rot(0, PI / 2)); S.fade = 1.; p = pic(S, Cam(0, 1.15, 0, 6.2, .15, .42)); p.two('Not a repair job.', '这不是修理的活。', 640, 420, 60, ramp(u, n + .6, n + 1.5), 'head'); return p.im
    def d():
        S = Scene(0); t0 = L[3][0]; k = ramp(u, t0 + .1, t0 + 1.7); w = k < 1; near_ = ramp(u, t0 + 1.9, t0 + 2.9); lone(S, .8, near_); h = s.cap(3, 1)
        if w: person(S, 'w2', lerp(-4.6, -.55, k), 0, 1.2, t=t, walk=u * 6.5, mouth='flat', **slow)
        else: dn = ease(u, t0 + 1.7, t0 + 2.6); person(S, 'w2', -.55, 0, lerp(1.2, .45, dn), t=t * .6, sit=.86 * dn, feet=((.17, .10, .55 * dn + .1), (-.17, .10, .55 * dn + .1)), L=(lerp(.44, 1.05, dn), lerp(.75, .98, dn), lerp(.1, -.15, dn)), look=.35 * dn, mouth='smile', brow=.6)
        p = pic(S, Cam(0, 1.15, 0, 5.8, .15, .42)); a_ = ramp(u, h, h + .6); q = 1500; p.rect(q - 34, 300, 68, 120, WHITE, a_, 12, 5); p.rect(q - 24, 318, 48, 74, PALE, a_, 4); p.dot(q, 406, 5, INK, a_); [p.c.drawArc(skia.Rect.MakeXYWH(q - r, 360 - r, 2 * r, 2 * r), a0, 60, False, P(INK, a_ * (.4 + .6 * abs(math.sin(u * 2.5 - i))), 5)) for i, r in enumerate((62, 86)) for a0 in (-30, 150)]; p.two('a helpline where you live', '当地的求助热线', q, 500, 42, a_); return p.im
    def fd(f, t0): return f
    k = [(0, a), (L[1][1] * 0 + s.cap(1, 1) - .3, b), (L[2][0] - .3, c), (L[3][0] - .2, d)]; i = max(j for j, (x, _) in enumerate(k) if j == 0 or u >= x); im = k[i][1](); v = ramp(u, k[i][0], k[i][0] + .7) if i else 1
    if v < 1: import cv2; im = cv2.addWeighted(k[i - 1][1](), 1 - v, im, v, 0)                                       # this page does not slide; it changes quietly
    return np.ascontiguousarray(im)


@scene
def apart(s, u, t):
    L = [s.line(i) for i in range(3)]
    def a():
        S = Scene(); w = ramp(u, 1.6, s.cap(1, 0) + 1.5); T0 = {n: .5 + .28 * i for i, n in enumerate(reversed(ORDER))}; bench(S, At(.2, 0, 0, .25), lambda n: 1 - .55 * ease(u, T0[n], T0[n] + 1.4), one=False); person(S, 'A', -3.4, .7, 1.0, t=t, look=.1, nod=.25, mouth='sad', brow=.9); x = lerp(3.2, 5.6, w); person(S, 'B', x, .7, lerp(.0, 1.6, ramp(u, 1.0, 1.6)), t=t, walk=u * 5 if u > 1.6 else None, mouth='sad', brow=.9, nod=.15, L=(.36, 1.25, .55), R=(-.36, 1.25, .55)); yw = lerp(.0, 1.6, ramp(u, 1.0, 1.6)) - .47; S.group(); S.box(0, 1.42, .72, .42, .27, .28, CARD, At(x, 0, .7, yw)); S.box(-.1, 1.75, .70, .16, .10, .16, GREY, At(x, 0, .7, yw)); return pic(S, drift(u, x=.1, y=1.6, h=6.8)).im
    def b():
        S = Scene(); g = s.cap(1, 0); had = s.cap(1, 1); h0 = L[2][0]; k = ramp(u, h0, L[2][1] - .2); real = lambda q: 1.25 * math.exp(-((q - .10) / .12) ** 2 if q < .10 else -(q - .10) * 6.5); fear = lambda q: 3.0 * math.exp(-((q - .12) / .12) ** 2 if q < .12 else -(q - .12) * 2.0); X = lambda q: -3.4 + 7.0 * q
        pq = .02 + .90 * k; person(S, 't1', X(pq), 0, .95, y=real(pq) if u > h0 else real(.02), t=t, k=.46, walk=u * 7 if 0 < k < 1 else None, mouth='sad' if k < .45 else 'flat' if k < .8 else 'smile', nod=.3 * (1 - k) if u > had else -.15, brow=.9, look=.2 if u < had else 0); p = pic(S, Cam(.05 * math.sin(u * .3), 1.75 + .03 * math.sin(u * .4), 0, 6.1, 0, .16)); Q = lambda q, y: p.cam(X(q), y, 0)[:2]
        p.line([Q(0, 2.9), Q(0, 0), Q(1, 0)], ramp(u, g + .1, g + .8), 6, INK, smooth=False); p.tag('distress', '难受程度', Q(0, 2.9)[0] + 10, Q(0, 2.9)[1] - 78, 34, ramp(u, g + .5, g + .7)); p.tag('weeks', '周', Q(1, 0)[0] - 40, Q(1, 0)[1] + 50, 34, ramp(u, g + .7, g + .9)); N = np.linspace(0, .98, 60); p.line([Q(q, fear(q)) for q in N], ramp(u, g + 1.0, g + 2.6), 9, RED, dash=(26, 20)); q = Q(.34, fear(.34)); p.tag('what they feared', '担心的样子', q[0] + 200, q[1] - 70, 42, ramp(u, g + 2.0, g + 2.3), col=RED)
        p.line([Q(q, real(q)) for q in N], k, 11, INK); q = Q(.24, real(.24)); p.tag('what they felt', '实际的感受', q[0] + 200, q[1] - 10, 42, ramp(k, .62, .72)) ; return p.im
    return panels(u, (0, a), (L[1][0] - .3, b))


@scene
def upkeep(s, u, t):
    L = [s.line(i) for i in range(4)]
    def a():
        S = Scene(); er = s.cap(0, 1); st = s.cue('nothing') - .2; k = .16 * ease(u, st, st + 2.2); fr = 1 - ramp(u, st - .5, st - .1)
        if u < st - .3: person(S, 'A', -3.0, .3, 1.1, t=t, look=.1, lean=.12, mouth='o', brow=.9, L=(.7, 1.7, .5)); person(S, 'B', 3.0, .3, .05, t=t, look=-.15, mouth='flat', brow=.9, R=(-.12, 2.25, .42))
        else: B = bench(S, At(0, 0, .2, .25), lambda n: 1 if n == 'seat' else 1 - k * (.5 + rnd(len(n), ord(n[0]))), wob=.05 * ease(u, st, st + 2)); two_(S, u, t, B, a=dict(mouth='flat', brow=.8, tilt=-.04, nod=.2), b=dict(mouth='flat', brow=.8, tilt=-.04, nod=.2))
        p = pic(S, drift(u, x=0, y=1.6, h=5.7))
        if u < st - .3: p.rect(620, 260, 680, 520, WHITE, 1, 16, 6, INK, (30, 22)); p.text('?', 960, 640, 300, .9, 'head', GREY)
        return p.im
    def b():
        S = Scene(); ty = s.cue('thank'); person(S, 'B', 1.25, .2, -.2, t=t, look=-.05, mouth='smile', L=(.05, 1.35, .85), R=(-.2, 1.4, .9), brow=.4); person(S, 'A', -1.25, .2, 1.3, t=t, look=.05, mouth='smile' if u < ty else 'talk' if u < ty + .8 else 'smile', L=(.2, 1.45, .85), R=(-.05, 1.35, .85), brow=.5, nod=.15 * bump(u, ty + 1.0, ty + 2.0)); S.group(); C_ = At(.06, 1.36, .75); S.lathe(((0, 0), (.13, 0), (.20, .30), (.17, .30), (.12, .05), (0, .05)), 0, 0, 0, RED, C_); S.hose([(.17, .23, 0), (.30, .19, 0), (.15, .06, 0)], .028, RED, C_); p = pic(S, drift(u, x=0, y=1.75, h=4.8)); q, r = p.cam(.06, 1.75, .75), p.cam(-1.25, 2.75, .2); [p.line([(q[0] + 24 * (i - 1) + 10 * math.sin(u * 3 + i + j * .8), q[1] - 14 - 22 * j) for j in range(5)], 1, 5, MID, .7) for i in range(3)]; p.say('Thank you.', '谢谢你。', 800, 130, (r[0] + 30, r[1] + 20), 54, ramp(u, ty, ty + .15)); return p.im
    def c():
        S = Scene(); t0 = s.cap(2, 1) if 0 else L[2][0]; go = s.cap(2, 1) - .3; lk = s.cap(2, 2); e = clamp((u - go) / (lk - go + .2)); x = -2.7 + 5.6 * e if u > go else -2.7; R_ = .52; dx = abs(x - .1); up = max(0., 1.0 * math.sqrt(max(0, 1 - (dx / 1.5) ** 2))) if u > go else 0; done = u > lk + .1; tip = .55 * bump(u, go + .2, lk - .1, .4) * math.sin((x - .1) * 1.3)
        S.group(); S.box(0, .04, 0, 4.7, .04, 1.3, PALE); S.group(); S.cyl(.1, R_ + .08, 0, R_, 1.2, RED, R=rot(0, PI / 2)); [S.cyl(.1, R_ + .08, z, R_ * .45, .02, WHITE, R=rot(0, PI / 2)) for z in (1.21,)]
        for i, (w, z) in enumerate((('A', .42), ('B', -.42))): person(S, w, x + ((-.40, .46)[i] if not done else -.62 if i == 0 else .62), z if not done else .2, 1.75 if not done else (.95 if i == 0 else .25), y=.08 + up + (.12 * abs(math.sin(u * 7)) if done else 0), t=t, walk=u * 10 + PI * i * 0 if go < u < lk + .1 else None, lean=.25 * (u > go) * (not done) + tip * .4, mouth='o' if go < u < lk else 'open' if done else 'smile', brow=.8, look=(-.3 if i == 0 else .1) if u > go else -.5, L=((.55, 2.3, .1) if i == 0 else None) if done else ((.40, 1.25, .30) if i == 0 else (.7, 1.9, .3)) if 1 else None, R=((-.55, 1.3, .1) if done else (-.7, 1.9, .3) if i == 0 else (-.40, 1.25, .30)))
        tied = ramp(u, s.cue('tied') - .1, s.cue('tied') + .1); S.group(); [S.hose([(x - .40 + dx_, y + .08 + up, .60), (x + .03 + dx_, y - .02 + up, .25), (x + .40 + dx_, y + .08 + up, -.10)], .07, RED) for y, dx_ in ((.24, 0), (1.20, .12))] if tied > .5 and not done else None
        p = pic(S, drift(u, x=.2, y=1.95, h=7.0))
        if done: z = p.cam(x, 3.6, .2); k = pop(u, lk + .5, .4); [p.poly([(z[0] + 62 * k * a_, z[1] - 62 * k * b_) for a_, b_ in HEART], cc, 1, w_) for cc, w_ in ((RED, 0), (INK, 5))] if k > 0 else None
        return p.im
    def d():
        S = Scene(); t0 = L[3][0]; ph = s.cue('put') - .1; ak = s.cue('ask') - .1; k = ramp(u, t0, t0 + .9); table(S, At(1.4, 0, .5, .25), .85, 1.05, .55); C_ = At(1.7, 0, -.5, -.35); chair(S, C_); dn = ease(u, ph, ph + .5); person(S, 'B', 0, .05, 0, at=C_, sit=.40, feet=SIT['feet'], t=t, look=lerp(.1, -.55, dn), nod=lerp(.35, 0, dn), mouth='flat' if dn < .5 else 'open' if u > ak else 'smile', brow=.8 * dn, L=(.25, lerp(1.62, 1.32, dn), .75), R=(-.12, lerp(1.62, 1.32, dn), .75), lean=.12 * dn); q = C_(.06, lerp(1.74, 1.14, dn), .86); S.group(); S.box(0, 0, 0, .13, .24, .022, DARK, At(*q, -.35, lerp(-.5, -PI / 2, dn)))
        person(S, 'A', lerp(-4.6, -1.6, k), .4, 1.2, t=t, y=.18 * abs(math.sin(u * 6)) * (k == 1) * (u < ak + 3), walk=u * 11 if k < 1 else None, L=(.62, 2.35, .1), R=(-.62, 2.35, .1), mouth='open', brow=.8, look=.05); spare(S, u, L[3][1] - .1, .0, 2.2); p = pic(S, drift(u, x=-.1, y=1.65, h=5.9)); spare(S, u, L[3][1] - .1, .0, 2.2, p); r, z = p.cam(-1.6, 3.0, .4), p.cam(1.7, 2.6, -.4); p.say('I got it!', '我拿到了！', 760, 160, (r[0] + 40, r[1]), 54, ramp(u, t0 + .9, t0 + 1.05) * (1 - ramp(u, ak - .1, ak))); p.say('Tell me everything!', '快，从头讲！', 1420, 190, (z[0], z[1] + 20), 54, ramp(u, ak, ak + .15)); return p.im
    im = panels(u, (0, a), (L[1][0] - .3, b), (L[2][0] - .3, c), (L[3][0] - .3, d)); return step(im, '7', 'Upkeep', '日常保养', u)


WHO['A2'] = WHO['A'] | dict(hc=(.80, .80, .82)); WHO['B2'] = WHO['B'] | dict(hc=(.88, .88, .89), top=PALE)
def evening(S, u, t, w, x=0., a={}, b={}): B = bench(S, At(x, 0, .1, .25), wob=w); two_(S, u, t, B, A='A2', B='B2', a=dict(tilt=-w) | a, b=dict(tilt=-w) | b); lamp_(S, At(x + 2.3, 0, -.9)); return B
@scene
def screw_(s, u, t):
    L = [s.line(i) for i in range(4)]
    def a(): S = Scene(); k = 1; y = fall(u, .0, 6, 30, .30); screw(S, At(0, 3.05 + y, 0, u * .5, .12, .18), 1.75); p = pic(S, drift(u, x=0, y=1.75, h=5.2)); p.text('1×', 1390, 600, 260 * pop(u, L[0][0] + 1.2, .4), 1, 'head', RED); return p.im
    def b():
        S = Scene(); dr = s.cap(1, 1); o = 1.35 * ease(u, dr, dr + .7); yr = ramp(u, s.cue('years') - .4, s.cap(1, 2) + .3); S.group(); S.box(0, 1.55, -.6, 2.6, 1.55, .9, WHITE); S.group(); S.box(0, 3.16, -.55, 2.75, .07, 1.0, GREY); [(S.group(), S.box(x, .82, .33, 1.18, .70, .04, PALE), S.box(x, 1.30, .40, .25, .04, .04, DARK)) for x in (-1.3, 1.3)]; [(S.group(), S.box(1.3, 2.35, .33, 1.18, .52, .04, PALE), S.box(1.3, 2.35, .40, .25, .04, .04, DARK))]
        D_ = At(-1.3, 0, .33 + o); S.group(); S.box(0, 2.35, 0, 1.18, .52, .04, PALE, D_); S.box(0, 2.35, .07, .25, .04, .04, DARK, D_); S.box(0, 1.95, -.72, 1.08, .03, .70, WHITE, D_); [S.box(q, 2.25, -.72, .03, .30, .70, WHITE, D_) for q in (-1.08, 1.08)]
        S.group(); S.hose([(-.7 + .25 * math.cos(a_), 2.06 + .02 * a_, -.75 + .22 * math.sin(a_)) for a_ in np.linspace(0, 11, 50)], .035, WHITE, D_); S.group(); [S.cyl(q, 2.12, -.95, .10, .24, DARK, D_, R=rot(.3, PI / 2)) for q in (.55, .82)]; S.group(); S.box(.15, 2.03, -1.0, .10, .04, .28, GREY, D_, R=rot(.5)); S.cyl(-.05, 2.2, -.45, .07, .2, WHITE, D_, R=rot(0, PI / 2 * .9)); y = fall(u, .4, 3.0, 16, .2) if u > dr + .6 else 0; screw(S, D_.at(.42, 2.16, -.42, .9 + 0, 0, 1.45), .52) if o > .1 else None
        z_ = ease(u, dr - .2, dr + 1.0); p = pic(S, Cam(lerp(0, -1.0, z_), lerp(1.75, 2.3, z_), lerp(0, .5, z_), lerp(5.8, 3.5, z_) + .02 * math.sin(u), .15, lerp(.5, 1.02, z_))); q = p.cam(1.1, 3.3, -.3); a_ = ramp(u, s.cue('years') - .4, s.cue('years') - .2); p.text(f'{int(1 + 26 * yr)}', 1500, 190, 150, a_, 'head', RED); p.text('years 年', 1500, 240, 42, a_, 'zh', RED); return p.im
    def c():
        S = Scene(); t0 = s.cap(1, 2) - .2; ask, end = L[2][0], L[3][1]; rel = end + .15; fix_ = ramp(u, end + .7, end + 1.7); w = (.075 * math.sin(u * 5.2) * (.4 + .6 * ramp(u, t0 + .8, t0 + 2.2))) * (1 - ramp(u, end + .2, end + .8)); lk = ramp(u, ask - .2, ask + .2); has = u > rel; hap = u > end + 1.6
        F0 = At(0, 0, .1, .25).at(.6, .33, .1, 0, 0, 0, WHO['B']['k']); Q0 = At(0, 0, .1, .25)(1.42, 1.16, .30); LOC = tuple(np.linalg.inv(F0.R) @ (Q0 + np.array([-.12, .62 + .30 * (1 - fix_), 0]) - F0.o))
        B = evening(S, u, t, w, 0, dict(look=.75 * lk if not hap else .1, brow=.8, mouth='talk' if L[3][0] < u < L[3][1] else 'flat' if not hap else 'smile', roll=.0 if not hap else -.22), dict(look=(-.75 * lk if not has else -.6) if not hap else -.1, brow=.8 if not has else .2, mouth='flat' if not has else 'grin' if not hap else 'smile', R=None, L=(.75, 1.95, .5) if has and u < end + .9 else LOC if has and not hap else None, roll=0 if not hap else .20))
        if has and not hap: H_ = B.at(.6, .33, .1, 0, 0, 0, WHO['B']['k'])(*((.75, 1.95, .5) if u < end + .9 else LOC)); S.group(); T_ = At(*H_, 0, 0, 0); up_ = u < end + .9; S.cyl(0, .12 if up_ else .10, 0, .10, .22, RED, T_); S.cyl(0, .62 if up_ else -.32, 0, .035, .32, GREY, T_)
        if hap: S.group(); T_ = At(1.9, .10, 1.1, 1.1); S.cyl(0, 0, -.35, .10, .22, RED, T_, R=rot(0, PI / 2)); S.cyl(0, 0, .19, .035, .32, GREY, T_, R=rot(0, PI / 2))
        q = B(1.42, 1.16, .30); k_ = 1 - fix_; 
        if u > end + .7: screw(S, At(q[0] - .12, q[1] + .02 + .30 * k_, q[2], u * 14 if fix_ < 1 else 0), .30)
        p = pic(S, drift(u, x=.35, y=1.7, h=path(u, (t0, 5.9), (end, 5.0)))); r = p.cam(B(-.6, 2.95, .1)); a_ = ramp(u, L[3][0], L[3][0] + .15) * (1 - ramp(u, end + .5, end + .7)); p.bubble(520, 170, 330, 170, (r[0] - 10, r[1] + 26), a_); p.c.save(); p.c.translate(480, 172); p.c.rotate(-28); p.rect(-100, -20, 96, 40, RED, a_, 12, 5); p.rect(-4, -7, 92, 14, GREY, a_, 0, 5); p.c.restore(); p.text('?', 632, 214, 120, a_, 'head')
        return p.im
    return panels(u, (0, a), (L[1][0] - .3, b), (s.cap(1, 2) - .3, c))
SCENES['screw'] = screw_


PICK = (('hook', 9.2), ('book', 17.), ('tools', 12.6), ('near', 17.4), ('look', 3.9), ('talk', 10.4), ('scale', 10.), ('love', 7.3), ('wobble', 3.6), ('apart', 3.), ('upkeep', 11.5), ('screw', 1.8))
@lru_cache(None)
def thumbs():
    from PIL import Image
    Q = {x.id: x for x in shots()}; R_ = []
    for k, v in PICK: im = SCENES[k](Q[k], v, Q[k].start + v); im = np.array(Image.fromarray(im).resize((640, 360), Image.LANCZOS)); im[..., 3] = 255; R_.append(skia.Image.fromarray(np.ascontiguousarray(im), colorType=skia.kBGRA_8888_ColorType))
    return R_
@scene
def credit(s, u, t):
    L = s.line(0); T_ = thumbs(); S = Scene(); k = ease(u, .1, 2.6); q = [s.cap(0, i) for i in range(3)]; F_ = []
    for c in range(4):                                                               # the whole sheet, unfolded on the floor
        for r in range(3): S.group() if r == 0 else None; tilt = (.07 if c % 2 else -.07); at = At(-4.05 + 2.7 * c, .12, -2.0 + 1.52 * r, 0, -PI / 2, 0); at = At(R=rot(0, 0, tilt) @ rot(0, -PI / 2), o=(-4.05 + 2.7 * c, .11, -2.0 + 1.52 * r)); S.box(0, 0, -.012, 1.35, .76, .010, WHITE, at, part=3000 + c); F_.append(at)
    B = evening(S, u, t, 0, 0, dict(roll=-.2, mouth='smile'), dict(roll=.2, mouth='smile', L=(.7, 2.1, .3) if u > q[2] - .1 else None)) if 0 else None
    b_ = pop(u, q[0] + 1.4, .4); book(S, At(6.15, 0, 1.0, .35, k=max(b_, .001)), .62, .86, .18) if b_ > 0 else None
    for w, x, l_, i in (('A2', -6.2, .1, 0), ('B2', 7.5, -.2, 1)): person(S, w, x, .8, .75 if i == 0 else .4, t=t, look=l_, mouth='grin', brow=.1, L=(.75, 2.2 + .12 * math.sin(u * 9), .15) if u > q[2] - .1 and i == 1 else None, R=(-.75, 2.2 + .12 * math.sin(u * 9), .15) if u > q[2] - .1 and i == 0 else None)
    cam = Cam(lerp(-1.35, .5, k), lerp(0, .75, k), lerp(-1.24, .2, k), lerp(3.6, 9.6, k) * (1 + .006 * math.sin(u)), lerp(.02, .12, k), lerp(1.2, .72, k)); p = pic(S, cam)
    for at, im in zip(F_, [T_[r * 4 + c] for c in range(4) for r in range(3)]): p.on(at, 640, 360, lambda z, im=im: (z.c.drawImage(im, 0, 0, skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)), z.rect(0, 0, 640, 360, None, 1, 0, 5)), 1.35, .76)
    if u > q[1] - .3: a_ = ramp(u, q[1] - .2, q[1] + .2); p.rect(500, 40, 920, 190, PAPER, a_, 14, 5); p.text('Some Assembly Required', 960, 120, 62, a_, 'head'); p.text('需自行组装   ·   Uio & Claude', 960, 188, 42, a_, 'zh', RED)
    return p.im
