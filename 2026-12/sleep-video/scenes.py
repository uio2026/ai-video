"""One night: python film.py ... shows it. The storeys: 1 the attic with the eyes, 0 the street, -1 dreams, -2 drowsing, -3 light sleep, -4 Records."""
from store import *
T = timeline()['by']
def cu(s, u, *a): return ss(*a, u)
def mix(a, b, k): k = ss(0, 1, k); return tuple(tuple(lerp(x, y, k) for x, y in zip(p, q)) if isinstance(p, tuple) else lerp(p, q, k) for p, q in zip(a, b))
def cam(e, a, f=42., ap=.06, focus=None): return e, a, f, focus or float(np.linalg.norm(np.array(e) - np.array(a))), ap
WIDE = cam((0, -1.0, 9.6), (0, -1.08, 0), 62., .06); SKY = cam((0, 1.25, 5.4), (0, 1.0, 0), 62., .06)
def off(l, k): return (*l[:3], max(l[3] * k, .0009), *l[4:])      # a lamp that is out still hangs there
L_ = dict(attic=(1.9, 1.74, -.55, .09, WARM), attic2=(-1.35, 1.74, -.5, .09, WARM), shop=(-1.75, .74, -.5, .12, WARM), door=(1.35, .74, -.6, .11, WARM), dream=(-1.75, -.20, -.4, .13, PINK), stage=(1.65, -.12, -.25, .16, MOON, (0, -.9, -.5), .72), bed=(-1.8, -1.28, -.4, .06, COLD), chair=(1.85, -1.55, -.72, .08, WARM), light=(1.75, -2.26, -.45, .11, WARM), light2=(-1.8, -2.26, -.5, .06, WARM), rec=(-1.8, -3.30, -.45, .12, WARM), rec2=(1.6, -3.28, -.45, .10, WARM))
def lamps(st, only=None, dim=None, lift=None):
    d = dim or {}; out_ = [off(L_[k], d.get(k, 1.) if only is None or k in only else 0.) for k in L_]; return out_ + [(0, lift + .84, -.62, .11, WARM)] if lift is not None else out_
def torch(x, y, z, dx, dy, dz, p=.55): return (x, y, z, p, WARM, (dx, dy, dz), .88)
def staff(t, **mv):
    """Everybody at their post; mv moves somebody: name = tuple."""
    b = lambda i: .04 * math.sin(t * (1.1 + .13 * i) + i * 2.); P = dict(lift=(0, -4, -.55, 'lift', 'cap', b(1), 0, .2), clerk=(-1.02, -4, -.52, 'clerk', 'none', -.7 + b(2), .10, .1), clerk2=(2.02, -4, -.42, 'clerk2', 'hair', -.5 + b(3), 0, -.7), a=(1.35, -3, -.42, 'a', 'cap', .7 + b(4), 0, -.2), b=(2.12, -3, -.42, 'b', 'scarf', -.8 + b(5), 0, -.4), d=(-.72, -1, -.34, 'dress', 'hair', -.4 + b(6), 0, .5), boss=(2.0, 1, -.42, 'boss', 'bowler', -.3 + b(7), .06, -.6)); P.update(mv); return [q for q in P.values() if q]
def slip(c, x, y, k, r, F, a=1., fade=0.):
    """The pink message pad. F: (to, from, message lines, ticks); fade: how far the ink has gone."""
    c.save(); c.translate(x, y); c.rotate(math.degrees(r)); c.scale(k, k); P = lambda col, al=1., w=0, bl=0: _paint(col, al * a, w, bl); c.drawRect(skia.Rect.MakeXYWH(-392, -478, 810, 1000), P('000000', .5, 0, 26)); c.drawRect(skia.Rect.MakeXYWH(-400, -500, 800, 1000), P('f2a3b0')); c.drawRect(skia.Rect.MakeXYWH(-400, -500, 800, 26), P('d98593')); ink, hand = '5a1f33', '1d2f6b'; T_ = lambda tx, px, py, z, col=ink, f='Limelight', wt=None, al=.5, o=1.: text(c, tx, px, py, font(f, z, wt), hexc(col, o * a), al)
    T_('WHILE YOU WERE OUT', 0, -400, 66); T_('您不在的时候', 0, -345, 38, f='NotoSansSC', wt=600); to, fr, ms, ticks = F; ln = lambda px, py, w: c.drawLine(px, py, px + w, py, P(ink, .8, 2.4))
    for lb, zh, v, yy in (('To', '致', to, -270), ('From', '自', fr, -190)): T_(lb, -350, yy, 38, f='Jost', wt=500, al=0.); T_(zh, -254 if lb == 'From' else -300, yy - 2, 26, f='NotoSansSC', wt=400, al=0.); ln(-215, yy + 8, 565); T_(v[0], -195, yy - 4, 60, hand, 'Hand', al=0., o=1 - fade); T_(v[1], 345, yy - 4, 37, hand, 'HandSC', al=1., o=1 - fade)
    for i, (lb, zh) in enumerate((('Telephoned', '来过电话'), ('Came to see you', '来访'), ('Will call again', '会再打来'), ('Please call back', '请回电'))): px, py = -350 + 370 * (i % 2), -124 + 76 * (i // 2); c.drawRect(skia.Rect.MakeXYWH(px, py - 26, 32, 32), P(ink, 1, 3)); T_(lb, px + 48, py - 6, 31, f='Jost', wt=500, al=0.); T_(zh, px + 48, py + 22, 23, f='NotoSansSC', wt=400, al=0.); i in ticks and c.drawPath(S([(px + 2, py - 14), (px + 13, py + 2), (px + 38, py - 40)], False), P(hand, 1 - fade * (i != 2), 6))
    T_('Message', -350, 34, 38, f='Jost', wt=500, al=0.); T_('留言', -196, 32, 26, f='NotoSansSC', wt=400, al=0.)
    for i in range(4): ln(-350, 122 + 100 * i, 700)
    for i, (en, zh) in enumerate(ms): o = clamp(1 - fade * 1.6 + .2 * i) if fade else 1.; T_(en, -330, 106 + 100 * i, 78, hand, 'Hand', al=0., o=o); T_(zh, 345, 108 + 100 * i, 46, hand, 'HandSC', al=1., o=o)
    c.restore()
def _paint(col, a=1., w=0., blur=0.):
    p = skia.Paint(AntiAlias=True, Color=hexc(col, a))
    if w: p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(w); p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join)
    if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    return p
def feathers(c, u, n=26, seed=2, a=1.):
    R = np.random.default_rng(seed)
    for i in range(n): x0, v, ph, z = R.uniform(0, 1920), R.uniform(60, 130), R.uniform(0, 6), R.uniform(.5, 1.7); y = -120 + ((u * v + R.uniform(0, 900)) % 1300) if a >= 1 or True else 0; x = x0 + 90 * math.sin(u * .9 + ph); c.save(); c.translate(x, y); c.rotate(40 * math.sin(u * 1.1 + ph) + 90 * R.random()); c.scale(z, z); bl = 6 * abs(z - 1.05); c.drawPath(S([(-46, 0), (-20, -11), (24, -10), (46, 0), (24, 10), (-20, 11)]), _paint('f4e9e4', .62 * a, 0, bl + .6)); c.drawLine(-52, 0, 40, 0, _paint('b79aa0', .5 * a, 2, bl * .5)); c.restore()
HYP = [(0, 0), (.12, -2), (.25, -3), (.5, -3), (.6, -4), (1.2, -4), (1.28, -3), (1.5, -3), (1.55, -1), (1.68, -1), (1.73, -3), (2.1, -3), (2.2, -4), (2.68, -4), (2.75, -3), (3.0, -3), (3.05, -1), (3.3, -1), (3.35, -3), (4.0, -3), (4.08, -4), (4.3, -4), (4.38, -3), (4.6, -3), (4.65, -1), (5.05, -1), (5.1, -3), (6.1, -3), (6.15, -1), (6.6, -1), (6.65, -3), (7.3, -3), (7.35, -1), (7.92, -1), (8.0, 0)]      # hours and storeys: a usual night, in round shape
def night(h): return float(np.interp(h, [q[0] for q in HYP], [q[1] for q in HYP]))
# ------------------------------------------------------------------
def close(st, s, u, t, c):
    go_ = s.c(0, 1) + .7; out_ = go_ + 1.6; k = clamp((u - go_ + .8) / 1.7); x = lerp(.95, 2.15, ss(0, 1, clamp((u - .6) / (go_ - .6)))) if u < go_ else 2.15 + .0 * k; ld = ss(go_ + 1.2, go_ + 2.9, u); w = go_ + 1.6; D = {n: 1 - ss(w + .32 * i, w + .32 * i + .10, u) for i, n in enumerate(('shop', 'door', 'dream', 'stage', 'bed', 'chair', 'light', 'light2', 'rec', 'rec2'))}; D['attic'] = D['attic2'] = 1 - ss(go_ + 2.4, go_ + 2.9, u); tr = ss(s.c(1) - .7, s.c(1) - .5, u); near = u > s.c(1) - .9; L = lamps(st, dim=D); L += [torch(-1.0, .36, -.30, .5 + .5 * math.sin(u * .8), -.06, -.35, .7 * tr)] if near else []
    gent = None if u > out_ else (x if u < go_ else 2.15 + .30 * math.sin(3.1 * k), 0, -.42 if u < go_ else -.55 + .16 * math.cos(3.1 * k), 'gent', 'bowler', 1.45, .05 * math.sin(t * 9) * (u < go_), -1.1)
    st.draw(st.f, (mix(cam((.7, .62, 2.7), (1.1, .40, -.45), 46., .08), cam((1.6, .60, 2.5), (1.9, .42, -.45), 46., .08), u / go_) if u < out_ + .15 else mix(SKY, cam((0, .75, 6.0), (0, .70, 0), 62.), (u - out_) / 4)) if not near else mix(cam((-.6, .62, 3.6), (-.75, .42, -.4), 44., .08), cam((-.6, .60, 3.1), (-.75, .42, -.4), 44., .08), (u - s.c(1)) / 6), staff(t, g=gent, boss=(-1.12, 0, -.38, 'boss', 'bowler', .5, .04, .1) if near else (2.0, 1, -.42, 'boss', 'bowler', -.3, 0, -.6)), L, lids=ld, shut=2.6 * k * (1 if u < out_ + .4 else 1), t=t, lift=0., amb=lerp(.75, .22, ss(go_, w + 3, u)))
def blur_store(st, t, **k): st.draw(st.f, cam((-.4, -1.6, 4.6), (.2, -1.75, -.4), 58., .10, 4.4), staff(t), lamps(st, lift=-2. - math.sin(t * .4)), t=t, lift=-2. - math.sin(t * .4), lids=1., n=8, expo=.62, haze=44., **k)
def title(st, s, u, t, c): blur_store(st, t); k = 1 - out(u / .9); slip(c, 960, 590 + 900 * k + 5 * math.sin(u), 1.0 + .012 * u, -.05 + .15 * k, (('You', '您'), ('the night staff', '夜班全体'), (), (1, 2)))
FL = {0: (cam((.3, .62, 2.9), (.1, .45, -.5), 46., .08)), -1: cam((.35, -.40, 2.9), (.15, -.55, -.5), 46., .08), -2: cam((-.35, -1.38, 2.9), (-.15, -1.55, -.5), 46., .08), -3: cam((.35, -2.38, 2.9), (.15, -2.55, -.5), 46., .08), -4: cam((-.35, -3.38, 2.9), (-.15, -3.55, -.5), 46., .08)}
def lift(st, s, u, t, c):
    a, b, d, e, g = s.c(1, 1) - .2, s.w(1, 'light') - .2, s.c(2) - .1, s.c(3), s.c(3, 1); w = s.c(5) - .3
    if u < w:
        y = float(np.interp(u, [0, .9, a, a + .9, b, b + .9, d, d + 1.3, e + .2, g + .3, 99], [0, 0, -.4, -2, -2, -3, -3, -4, -4, -1, -1])); y = y - .015 * math.sin(u * 30) * (abs(y - round(y)) > .02); q = max(min(y, 0), -4); lo, hi = math.floor(q), math.ceil(q); f = q - lo; C = mix(FL[lo], FL[hi], f) if hi != lo else FL[lo]; st.draw(st.f, (*C[:2], C[2], C[3], .08), staff(t, lift=(0, y, -.50, 'lift', 'cap', .12, 0, .5 if (u % 5) < .8 else -.4)), lamps(st, lift=y), t=t, lift=y, lids=1.); return
    k = clamp((u - w) / (s.e(5) + .4 - w)); h = 8 * k; y = night(h); st.draw(st.f, cam((1.75, -1.0, 9.8), (1.75, -1.08, 0), 62., .06), staff(t, lift=(0, y, -.50, 'lift', 'cap', 0, 0, 0)), lamps(st, lift=y), t=t, lift=y, lids=1., flut=t * 7 if abs(y + 1) < .1 else 0.)
    X = lambda q: 1290 + 560 * q / 8; Y = lambda v: 298 + (-v) * 143; hs = np.linspace(0, h, max(int(h * 24), 2)); p = skia.Path(); p.moveTo(X(0), Y(0)); [p.lineTo(X(q), Y(night(q))) for q in hs]; c.drawPath(p, _paint('ffb45a', .35, 13, 7)); c.drawPath(p, _paint('ffdfae', .95, 4)); c.drawCircle(X(h), Y(y), 9, _paint('fff3d6'))
    for v, en, zh in ((0, 'awake', '醒'), (-1, 'dreams', '梦'), (-2, 'drowsing', '打盹'), (-3, 'light sleep', '浅睡'), (-4, 'deep sleep', '深睡')): text(c, en, 1282, Y(v) - 10, font('Jost', 25, 500), hexc('f2d2b0', .95), 1.); text(c, zh, 1282, Y(v) + 18, font('NotoSansSC', 21, 400), hexc('e0a8a0', .9), 1.); c.drawLine(1290, Y(v), 1850, Y(v), _paint('8a7a86', .28, 1.5))
    [text(c, f'{q} h', X(q), 918, font('Jost', 22, 400), hexc('c9b6b0', .85), .5) for q in (0, 2, 4, 6, 8)]
def records(st, s, u, t, c):
    a, b, d = s.c(1) - .3, s.c(2) - .3, s.c(3) - .3; bn = s.c(3, 1) - .3; hm = .5 + .5 * math.sin(2 * math.pi * .75 * t); D = {k: .55 + .45 * hm if u < a else .85 + .15 * hm for k in L_}; P = dict(t=t, lift=-4., lids=1., hum=hm, reel=t * 1.6, dot_=t * 1.25); F = staff(t)
    if u < a: st.draw(st.f, mix(cam((0, -3.0, 5.6), (0, -3.5, -.5), 52.), cam((0, -3.2, 4.4), (0, -3.52, -.5), 52.), u / a), F, lamps(st, dim=D, lift=-4.), **P)
    elif u < b: st.draw(st.f, mix(cam((1.2, -3.30, 2.3), (1.45, -3.52, -.9), 44., .09), cam((1.3, -3.35, 1.7), (1.35, -3.50, -.95), 44., .09), (u - a) / (b - a)), F, lamps(st, dim=D, lift=-4.), **P)
    elif u < d: st.draw(st.f, mix(cam((-1.1, -3.10, 1.7), (-1.7, -3.72, -.62), 42., .09), cam((-1.5, -3.18, .85), (-1.8, -3.76, -.62), 42., .09), (u - b) / (d - b)), staff(t, clerk=(-1.05, -4, -.80, 'clerk', 'none', -.9, .28, -.9)), lamps(st, dim=D, lift=-4.), **P)
    else:
        th = s.w(3, 'bin') - .35; k = clamp((u - th) / .5); st.draw(st.f, mix(cam((2.0, -3.35, 2.0), (2.25, -3.62, -.5), 42., .09), cam((2.1, -3.4, 1.7), (2.3, -3.64, -.5), 42., .09), (u - d) / 7), staff(t, clerk2=(2.02, -4, -.42, 'clerk2', 'hair', lerp(-.5, .8, ss(th - .4, th, u)), 0, lerp(-.7, .6, ss(th - .2, th + .1, u)))), lamps(st, dim=D, lift=-4.), **P)
        if 0 < k < 1: x, y = lerp(880, 1390, k), lerp(610, 830, k) - 260 * math.sin(math.pi * k) + 60 * k; c.save(); c.translate(x, y); c.rotate(320 * k); c.drawRect(skia.Rect.MakeXYWH(-30, -22, 60, 44), _paint('efe3c8', 1, 0, 1.4)); c.drawLine(-20, -8, 18, -8, _paint('7a6a5a', .8, 2)); c.drawLine(-20, 4, 10, 4, _paint('7a6a5a', .8, 2)); c.restore()
def cleaners(st, s, u, t, c):
    i = sum(u > s.c(j) - .18 for j in range(1, 7)); mop = math.sin(t * 3.2); A_ = (1.38 + .03 * mop * (i not in (0, 2, 4)), -3, -.42, 'a', 'cap', .85 if i < 6 else .2 + .2 * mop, .06 * (i in (0, 2, 4)) + .03, .5 * abs(math.sin(t * 5)) - .1 if i in (0, 2, 4) else -.5 + .2 * mop); B_ = (2.12 - .03 * mop * (i not in (1, 3, 5)), -3, -.42, 'b', 'scarf', -.95 if i < 6 else -.2 - .2 * mop, .06 * (i in (1, 3, 5)) + .03, .5 * abs(math.sin(t * 5)) - .1 if i in (1, 3, 5) else -.5 - .2 * mop); two = cam((1.75, -2.44, 1.75), (1.75, -2.66, -.45), 42., .09); ca, cb = cam((1.72, -2.60, .72), (1.42, -2.62, -.45), 40., .07), cam((1.80, -2.60, .72), (2.08, -2.62, -.45), 40., .07); C = [two, two, ca, cb, ca, cb, cam((1.75, -2.38, 2.6), (1.75, -2.62, -.45), 42., .09)][i]; st.draw(st.f, C, staff(t, a=A_, b=B_), lamps(st, lift=-2.), t=t, lift=-2., lids=1.)
    if i in (2, 3): text(c, ('2013', '2024')[i - 2], 960, 190, font('Limelight', 104), hexc('f6d9a8', .9 * ss(.1, .5, u - s.c(i) + .18)), .5)
def window(st, s, u, t, c):
    a, b, d, e, f = (s.c(i) - .25 for i in range(1, 6)); cl = u - s.w(0, 'switched') + .1; D = {}; h, w2, w3 = s.w(3, 'horse') - .15, s.c(3, 0) + (s.w(3, 'train') - s.c(3, 0)) - .15, s.c(3, 1) - .15
    if cl > 0: D = dict(dream=1 if cl > .9 else 0, stage=1 if cl > .9 else 0)
    arm = .9 * abs(math.sin(t * 4)) if s.id and any(l['who'] == 'd' and l['start'] < t < l['end'] for l in s.lines) else .3; F = staff(t, d=(-.62, -1, -.34, 'dress', 'hair', -.5 if u < d else .4, .03, arm))
    if u < a: C = mix(cam((0, -.30, 4.4), (0, -.52, -.5), 50.), cam((0, -.34, 3.7), (0, -.52, -.5), 50.), u / a)
    elif u < b: C = cam((-1.2, -.42, 1.9), (-1.2, -.60, -.45), 42., .09)
    elif u < d: C = mix(cam((-.9, -.44, 1.5), (-.72, -.60, -.4), 40., .09), cam((-.8, -.46, 1.1), (-.66, -.60, -.35), 40., .09), (u - b) / (d - b)); 
    elif u < w2: C = cam((-1.30, -.52, .95), (-1.02, -.58, -.45), 44., .08)
    elif u < w3: C = cam((1.75, -.60, .85), (1.95, -.70, -.72), 40., .08)
    elif u < e: C = cam((1.30, -.42, .75), (1.15, -.48, -.72), 40., .08)
    elif u < f: C = cam((-.80, -.46, 1.1), (-.66, -.60, -.35), 40., .09)
    else: C = cam((.35, -.36, 2.6), (.1, -.55, -.5), 46., .09); F = staff(t, d=(-.62, -1, -.34, 'dress', 'hair', .5, .0, -.4), boss=(.80, -1, -.32, 'boss', 'bowler', -.4, .05, -1.))
    st.draw(st.f, C, F, lamps(st, dim=D, lift=-1.), t=t, lift=-1., lids=1.); fe = ss(s.c(1) + .5, s.c(1) + .9, u) * (1 - ss(d + .3, d + 1.2, u)); fe > 0 and feathers(c, u - s.c(1) + 3 * 0, 30, 2, fe)
def boy(st, s, u, t, c):
    a, b = s.c(1) - .2, s.c(2) - .3; day = min(1 + int(11 * clamp((u - s.c(0, 1) + .2) / (a - s.c(0, 1)))), 11) if u > s.c(0, 1) - .2 else 1; tired = ss(s.c(0, 1), a + 1, u)
    if u < b:
        D = {k: 1.15 - .55 * tired * max(math.sin(t * 1.9 + i * 2.4) * math.sin(t * .83 + i * 1.7), 0.) ** 2 for i, k in enumerate(L_)}; droop = lambda x: x * tired; F = staff(t, g=(-1.05, 0, -.40, 'boy', 'none', .3 * math.sin(t), .02 + .16 * tired * (1 + math.sin(t * 1.7)), .2), clerk=(-1.02, -4, -.52, 'clerk', 'none', -.7, .10 + droop(.45), .1), clerk2=(2.02, -4, -.42, 'clerk2', 'hair', -.5, droop(.4), -.7), a=(1.35, -3, -.42, 'a', 'cap', .7, droop(.5), -.2), b=(2.12, -3, -.42, 'b', 'scarf', -.8, droop(.35), -.4), d=(-.72, -1, -.34, 'dress', 'hair', -.4, droop(.45), .5))
        C = mix(cam((0, -.9, 8.4), (0, -1.0, 0), 60.), WIDE, u / a) if u < a else mix(cam((1.75, -2.45, 2.4), (1.75, -2.66, -.45), 42., .09), cam((1.75, -2.45, 2.1), (1.75, -2.66, -.45), 42., .09), (u - a) / 3); st.draw(st.f, C, F, lamps(st, dim=D, lift=-2.), t=t, lift=-2., lids=.25 * tired + .12 * tired * math.sin(t * 2), amb=.55, shut=0.); u < a and u > s.c(0, 1) - .3 and (text(c, str(day), 1690, 470, font('Limelight', 210), hexc('f6d9a8', .95), .5), text(c, 'days' if day > 1 else 'day', 1690, 540, font('Jost', 46, 500), hexc('f6d9a8', .9), .5), text(c, '天', 1690, 596, font('NotoSansSC', 40, 400), hexc('f0b8b0', .9), .5)); return
    k = ss(b + .3, b + 1.2, u); st.draw(st.f, mix(cam((-1.7, -1.05, 1.3), (-2.05, -1.74, -.85), 42., .08), cam((-1.85, -1.12, .7), (-2.15, -1.74, -.9), 42., .08), (u - b) / 9), staff(t, g=(-2.3, -2 + .222, -.60, 'boy', 'none', 0, 0, -1.2, 1, .95)), lamps(st, dim=dict(bed=lerp(1.6, .75, k)), lift=-4.), t=t, lift=-4., lids=1., amb=.30)
def dolphins(st, s, u, t, c):
    sw = s.c(1) + .5; k = ss(sw, sw + .6, u); L = [(5.45, 1.36, -.75, lerp(.20, .012, k), COLD), (7.75, 1.36, -.75, lerp(.012, .20, k), COLD), (6.6, 1.42, .55, .10, COLD, (0, -.5, -.6), .5)]; nod = lambda q: .55 * q + .03 * math.sin(t * 1.5) * q; F = [(5.45, 0, -.62, 'clerk', 'cap', .25 * (1 - k) + .1 * math.sin(t), nod(k), .3 - 1.2 * k), (7.75, 0, -.62, 'clerk2', 'cap', -.25 * k, nod(1 - k), .3 - 1.2 * (1 - k))]
    st.draw(st.f, mix(cam((6.6, 1.0, 4.6), (6.6, .76, -.6), 52., .06), cam((6.6, .95, 3.9), (6.6, .78, -.6), 52., .06), u / s.dur), F, L, scene=1., t=t, swap=float(u > sw + .3), amb=.62)
def why(st, s, u, t, c):
    b = s.c(1) - .3
    if u < b: st.draw(st.f, mix(SKY, cam((0, 1.35, 4.2), (0, 1.25, 0), 62.), u / b), staff(t), lamps(st, dim=dict(attic2=.02, shop=.3, door=.3), lift=-1.), t=t, lift=-1., lids=1., flut=t * 6., amb=.26); return
    st.draw(st.f, mix(cam((1.55, 1.62, .55), (1.82, 1.30, -.70), 44., .06), cam((1.62, 1.68, .15), (1.80, 1.29, -.70), 44., .05), (u - b) / 7), staff(t, boss=(2.30, 1, -.98, 'boss', 'bowler', -.35, .22, -.7)), lamps(st, dim=dict(attic=1.), lift=-1.), t=t, lift=-1., lids=0., amb=.3); k = ss(s.c(1, 2) - .3, s.c(1, 2) + .3, u); k > 0 and slip(c, 960, 432 + 900 * (1 - k), .80, .04, (('the management', '经理室'), ('everybody', '所有人'), (('Why do we close?', ''), ('', '我们为什么要关门？')), (0, 3)))
def morning(st, s, u, t, c):
    b, d, rd, e = s.c(1) - .3, s.c(2) - .5, s.e(2) + .3, s.c(3)
    if u < b: st.draw(st.f, (*mix(FL[-1][:3], FL[0][:3], ss(0, s.c(0) + .3, u)), 3.4, .08), staff(t, lift=(0, lerp(-1, 0, ss(0, s.c(0) + .3, u)), -.50, 'lift', 'cap', .12, 0, .4)), lamps(st, lift=lerp(-1, 0, ss(0, s.c(0) + .3, u))), t=t, lift=lerp(-1, 0, ss(0, s.c(0) + .3, u)), lids=1., amb=.35); return
    if u < d:
        k = u - b; hop = lambda i: .03 * abs(math.sin(t * 11 + i)); mv = lambda x0, x1, i: lerp(x0, x1, ss(.1 * i, 1.6 + .15 * i, k)); st.draw(st.f, cam((0, -1.0, 8.2), (0, -1.05, 0), 60., .06), staff(t, clerk=(mv(-1.02, -.55, 1), -4 + hop(1), -.42, 'clerk', 'none', 1.2, 0, .3), clerk2=(mv(2.02, .55, 2), -4 + hop(2), -.42, 'clerk2', 'hair', -1.2, 0, .3), a=(mv(1.35, .55, 1), -3 + hop(3), -.42, 'a', 'cap', -1.2, 0, .3), b=(mv(2.12, .85, 3), -3 + hop(4), -.42, 'b', 'scarf', -1.2, 0, .3), d=(mv(-.72, -1.9, 2) if k < 2 else lerp(-1.9, -.6, ss(2, 3.6, k)), -1 + hop(5), -.34, 'dress', 'hair', -1.2 if k < 2 else 1.2, 0, .3)), lamps(st, dim={x: 1 - .7 * ss(1.5, 3.5, k) for x in L_}, lift=0.), t=t, lift=0., lids=1., amb=lerp(.35, .9, ss(1., 4, k))); return
    op = ss(d + .3, d + 1.6, u); x = lerp(2.15, 1.2, ss(s.c(2) - .2, s.c(2) + 1.4, u)); st.draw(st.f, mix(cam((0, .55, 6.6), (0, .45, 0), 62.), cam((0, .7, 5.8), (0, .6, 0), 62.), (u - d) / 10), staff(t, g=(x, 0, -.42, 'gent', 'bowler', -1.4 if u < s.c(2) + 1.4 else -.2, .04 * math.sin(t * 8) * (u < s.c(2) + 1.4), -.2), boss=(.62, 0, -.36, 'boss', 'bowler', .9, .12 * ss(s.c(2), s.c(2) + .4, u), .2)), lamps(st, dim=dict(dream=.0, stage=0., rec=.0, rec2=0.), lift=0.), t=t, lift=0., lids=1 - op, shut=-2. * ss(d, s.c(2), u), amb=lerp(.8, 1.9, op), day=op)
    if u > rd: k = out((u - rd) / .7); fd = ss(rd + 2.3, e + 1.4, u); gone = ss(e + 1.9, e + 2.8, u); slip(c, 960, 432 + 1000 * (1 - k) - 1200 * gone, .80, -.03, (('Sir', '先生'), ('your aunt (horse)', '姨妈（马）'), (('Train is soup.', '火车是汤。'), ('Bring trousers.', '带裤子。'), ('Feathers!!', '羽毛！！')), (0, 2)), 1., fd)
def credit(st, s, u, t, c): blur_store(st, t); k = 1 - out(u / .8); slip(c, 960, 590 + 900 * k + 5 * math.sin(u), 1.0, .04 - .12 * k, (('you', '您'), ('Uio & Claude', ''), (('Thanks for watching.', ''), ('', '谢谢观看。'), ('Sleep well.', '祝您好眠。')), (1, 2)))
SCENES = dict(close=close, title=title, lift=lift, records=records, cleaners=cleaners, window=window, boy=boy, dolphins=dolphins, why=why, morning=morning, credit=credit); _s = {}
def picture(t, w=W, h=H):
    if (w, h) not in _s: _s[w, h] = Store(w, h)
    st = _s[w, h]; s = at(t); u = t - s.start; st.f = round(t * FPS); c = st.c; c.restoreToCount(1); c.resetMatrix(); c.clear(0); c.scale(w / 1920, w / 1920); SCENES[s.id](st, s, u, t, c); im = st.read(st.out[1]); st.sf.flushAndSubmit(); o = st.a[..., :3].astype('u2'); a = st.a[..., 3:].astype('u2')
    if a.any(): im = (o + im.astype('u2') * (255 - a) // 255).clip(0, 255).astype('u1')
    D = timeline()['duration']; f = ss(0, 1.2, t) * (1 - ss(D - 1.3, D - .1, t)); return im if f >= 1 else (im * f).astype('u1')
