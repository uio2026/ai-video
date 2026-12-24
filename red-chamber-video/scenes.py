"""The cloth, turned over and over: python film.py ... shows it."""
from pieces import *
T = timeline()['by']; PI = math.pi
def z(s, l, tx, k=0):
    """When the narrator says these characters."""
    W_ = s.lines[l]['words']; q = ''.join(w[0] for w in W_); i = -1
    for _ in range(k + 1): i = q.index(tx, i + 1)
    n = 0
    for w in W_:
        if n >= i: return w[1] - s.start
        n += len(w[0])
def sewn(u, p, keys, side=0):
    """How much is sewn: keys are (time, mark or share), in order."""
    a, m = p[2 + 5 * side], p[3 + 5 * side]; v = [m[k] / a if isinstance(k, str) else k for _, k in keys]; return float(np.interp(u, [t for t, _ in keys], v))
def turn(u, *ts, d=1.5):
    """Each time in ts turns the cloth over once."""
    return sum(PI * ss(t, t + d, u) for t in ts)
def mv(a, b, k): k = ss(0, 1, k); return (lerp(a[0][0], b[0][0], k), lerp(a[0][1], b[0][1], k)), a[1] * (b[1] / a[1]) ** k
def cam(x, y, k): return (x, y), k
ALL = cam(960, 540, .985)
def put(L, st, key, C, needle_=True, col=None, rest=False, **k):
    p = L.piece(key, *PIECES[key]); li = (-.45 + .30 * math.sin(st.t * .27), -.55 + .12 * math.cos(st.t * .19), .72); im = L.show(st.f, p, cam=C[0], zoom=C[1], t=st.t, light=li, **k); fl = k.get('flip', 0.)
    if needle_ and abs(math.sin(fl)) < .05:
        b = math.cos(fl) < 0; pr = k.get('progb' if b else 'prog', 1.); cm = C[0]
        if pr < .9995: im = needle(im if not b else im[:, ::-1].copy(), p, pr, (cm[0], cm[1]) if not b else (cm[0], cm[1]), C[1], st.t, int(b), rest, col); im = im[:, ::-1].copy() if b else im
    return im
def P_(L, key): return L.piece(key, *PIECES[key])
def bcam(x, y, k): return (x, y), k      # on the back: x as on the front
class St: pass
def stone(L, st, s, u):
    p = P_(L, 'stone'); a, b, e = z(s, 0, '女娲'), s.c(1), s.c(2); pr = sewn(u, p, [(0, .10), (a, 'hole'), (s.e(0) + .3, 'sky'), (b + .1, 'sky'), (s.e(1) + .9, 'stone'), (e + 1, 1.)]); C = mv(cam(880, 330, 1.7), cam(880, 330, 1.55), u / b) if u < b - .2 else mv(cam(960, 640, 1.75), ALL, (u - e) / 6) if u > e - .2 else mv(cam(900, 420, 1.5), cam(960, 640, 1.75), (u - b + .2) / 1.6); return put(L, st, 'stone', C, prog=pr)
def title(L, st, s, u): p = P_(L, 'title'); return put(L, st, 'title', mv(cam(960, 500, 1.1), ALL, u / 5), prog=sewn(u, p, [(0, 0), (.2, .02), (3.2, 1.)]), flip=turn(u, 4.0, d=1.4), col='b8322c')
def two(L, st, s, u):
    p = P_(L, 'garden'); a, b, c = s.c(1) - .2, s.c(2) - .5, s.c(3) - .7; fl = turn(u, b, c); C = mv(ALL, cam(900, 640, 1.42), (u - .5) / (a + 1)) if u < a else mv(cam(560, 700, 1.75), cam(1330, 690, 1.75), (u - a) / (b - a)) if u < b else mv(ALL, cam(960, 540, 1.10), (u - b) / 7); return put(L, st, 'garden', C, prog=sewn(u, p, [(0, .12), (a, .92), (a + 1.5, 1.)]), progb=ss(b + .8, z(s, 2, '做活') + .8, u), flip=fl, ghost=.62)
def three(L, st, s, u):
    p = P_(L, 'three'); a, b, c, e = s.c(1) - .2, s.c(2) - .2, s.c(3) - .2, s.c(3, 1) - .5; pr = sewn(u, p, [(0, .10), (z(s, 0, '宝玉') + .5, 'bao'), (a + .2, 'bao'), (z(s, 1, '步步') + 1.2, 'dai'), (c, 'dai'), (z(s, 3, '金锁') + 1.2, 1.)]); C = mv(cam(960, 520, 1.45), cam(960, 420, 1.9), u / a) if u < a else mv(cam(560, 560, 1.4), cam(545, 430, 1.95), (u - a) / (b - a)) if u < b else mv(cam(750, 380, 2.1), cam(750, 370, 2.3), (u - b) / (c - b)) if u < c else mv(cam(1330, 560, 1.4), cam(1200, 540, 1.2), (u - c) / 4) if u < e else mv(cam(960, 540, 1.1), cam(960, 540, 1.22), (u - e) / 6); return put(L, st, 'three', C, prog=pr, flip=turn(u, e), progb=ss(e + 1.1, e + 3.6, u), ghost=.25)
def liu_(L, st, s, u):
    p = P_(L, 'liu'); a, b, c = s.c(1) - .2, s.c(2) - .2, s.c(3) - .2; pr = sewn(u, p, [(0, .02), (.9, 'house'), (z(s, 0, '刘姥姥') + 1.4, 'liu'), (a, 'liu'), (z(s, 1, '二十') - .1, 'feng'), (s.e(1) + .2, 1.)]); C = mv(ALL, cam(720, 620, 1.55), (u - .8) / 3) if u < a else mv(cam(1180, 600, 1.4), cam(1120, 660, 1.6), (u - a) / 4) if u < b else mv(cam(640, 420, 2.5), cam(640, 420, 2.7), u - b) if u < c else mv(cam(960, 560, 1.1), ALL, (u - c) / 2); return put(L, st, 'liu', C, prog=pr)
def crab_(L, st, s, u):
    p, h_ = P_(L, 'crab'), P_(L, 'hen'); a, sm, am, b, c, e = s.c(1) - .2, z(s, 1, '五五') - .7, s.w(1, '阿') - .8, s.c(2) - .2, s.c(3) - .2, s.c(4) - .2
    if u < c: pr = sewn(u, p, [(0, .04), (z(s, 0, '正赶'), .30), (s.e(0) - .6, 'crabs'), (a + .2, .97), (a + .8, 1.)]); C = mv(ALL, cam(1050, 600, 1.3), u / a) if u < a else mv(cam(1420, 520, 1.7), cam(1440, 480, 1.9), (u - a) / 2) if u < sm else mv(cam(960, 480, 1.12), cam(960, 460, 1.25), (u - sm) / 4) if u < am else mv(cam(1500, 460, 2.0), cam(1500, 450, 2.2), (u - am) / 5) if u < b else ALL; return put(L, st, 'crab', C, prog=pr, flip=turn(u, sm, am, d=.9), progb=sewn(u, p, [(sm, .55), (sm + 3.4, 1.)], 1), ghost=.7)
    pr = sewn(u, h_, [(c, .02), (c + 1.8, 'plum'), (z(s, 4, '十来只') - .3, 'plum'), (s.e(4) + .5, 1.)]); C = mv(cam(960, 540, 1.9), cam(960, 560, 1.7), (u - c) / 4) if u < e else mv(cam(960, 620, 1.35), ALL, (u - e) / 4); return put(L, st, 'hen', C, prog=pr)
def mirror(L, st, s, u):
    a, bk, b, c = s.c(1) - .3, z(s, 1, '只照') - .5, s.c(2) - .5, z(s, 2, '有人') - .5; fl = turn(u, bk, b, c, d=1.0); C = mv(cam(960, 480, 1.0), cam(960, 430, 1.4), u / a) if u < a else mv(cam(960, 430, 1.4), cam(960, 400, 1.75), (u - a) / 7) if u < c else mv(cam(960, 400, 1.75), cam(960, 460, 1.15), (u - c) / 5); return put(L, st, 'mirror', C, False, flip=fl, prog=1., progb=1., dim=1 - .55 * ss(z(s, 2, '死了') - .1, z(s, 2, '死了') + .3, u) * (1 - ss(c, c + .8, u)), ghost=0.)
def flowers(L, st, s, u):
    p = P_(L, 'flowers'); b = s.c(1) - .3; C = mv(cam(620, 500, 1.45), cam(1060, 560, 1.35), u / b) if u < b else mv(cam(1150, 440, 1.75), cam(940, 520, 1.05), (u - b) / (s.dur - b)); return put(L, st, 'flowers', C, prog=sewn(u, p, [(0, .06), (z(s, 0, '黛玉') + .2, .52), (s.e(0) + .4, .72), (b + 4.5, 1.)]), spec=1.25)
def back(L, st, s, u):
    p, q = P_(L, 'back'), P_(L, 'qing'); a, b, t_, e = s.c(1) - .2, s.c(2) - .3, s.c(3) - .3, s.c(4) - .4; f0 = .9
    if u < e: pr = sewn(u, p, [(f0 + 1, .02), (s.e(1) + .2, 'well'), (b + .4, 'well'), (s.e(2), 'search'), (t_ + .2, .99), (t_ + .5, 1.)], 1); C = ALL if u < f0 else mv(ALL, cam(470, 700, 1.75), (u - f0 - .8) / 3) if u < b else mv(cam(940, 560, 1.35), cam(1180, 560, 1.45), (u - b) / 5) if u < t_ else mv(cam(1600, 430, 1.9), cam(1600, 400, 2.2), (u - t_) / 4); return put(L, st, 'back', C, flip=turn(u, f0, d=1.7), prog=1., progb=pr, night=.62 * ss(f0 + .5, f0 + 1.8, u), ghost=.82)
    C = mv(cam(960, 620, 1.2), cam(820, 660, 1.6), (u - e) / (s.dur - e)); return put(L, st, 'qing', C, flip=PI, prog=1., progb=sewn(u, q, [(e, .25), (z(s, 4, '四五日') + 1.5, .93), (s.e(4) - 1.5, 1.)], 1), night=lerp(.62, .85, ss(e, s.dur, u)), ghost=.86)
def stop(L, st, s, u):
    p = P_(L, 'needle'); a, b, c, e = s.e(0) - .35, s.c(1) - .3, s.c(2) - .1, s.c(3) - .2; cut = p[3]['cut'] / p[2]; pr = sewn(u, p, [(0, .20), (a, cut - .02), (b + 99, cut - .02)]) if u < c + .4 else sewn(u, p, [(c + .4, cut), (s.e(2) + 1.5, .86), (z(s, 3, '死了'), 1.)]); C = mv(cam(620, 580, 1.5), cam(760, 600, 1.5), u / a) if u < b else mv(cam(760, 600, 1.5), cam(1160, 560, 1.25), (u - b) / (c - b)) if u < c else mv(cam(1200, 580, 1.35), cam(1330, 600, 1.45), (u - c) / 6) if u < e else mv(cam(1330, 600, 1.45), ALL, (u - e) / 5); return put(L, st, 'needle', C, prog=pr, rest=a < u < c + .4, col='c8433a' if u < c + .4 else '8a7f6e', pull=.42 * ss(z(s, 3, '家抄'), s.dur, u) if u > z(s, 3, '家抄') else 0.)
KNOCK = lambda s: s.e(1) + .35
def again(L, st, s, u):
    p = P_(L, 'again'); k, b, c, e = KNOCK(s), s.c(2) - .3, s.c(3) - .2, s.c(4) - .5; pr = sewn(u, p, [(0, .05), (s.e(0), 'child'), (k - .6, 'door'), (b - .2, 'door'), (b + .8, 'night'), (b + 2.3, 1.)]); C = mv(cam(620, 640, 1.6), cam(640, 660, 1.75), u / s.c(1)) if u < s.c(1) - .2 else mv(cam(900, 560, 1.2), cam(960, 540, 1.1), (u - s.c(1)) / 3) if u < b else mv(cam(1240, 520, 1.5), cam(1240, 470, 1.8), (u - b) / 4) if u < c else mv(cam(960, 560, 1.15), ALL, (u - c) / 4); return put(L, st, 'again', C, prog=pr, flip=turn(u, e, d=1.6), night=.42, ghost=.55)
def snow(L, st, s, u):
    a, b, c, e = z(s, 0, '落了'), s.c(1) - .5, s.c(2) - .3, s.c(3) - .4; w = ss(.5, a + 1.2, u); mixh = lambda x, y, k: mixc(x, y, k)
    if u < b: return put(L, st, 'garden', mv(cam(960, 560, 1.2), ALL, u / b), False, prog=1., pull=max(ss(.3, a + 1.6, u), .001), ground=mixh('e2cd9c', 'f4f1e8', w), dim=lerp(1., 1.12, w))
    p = P_(L, 'white'); C = mv(ALL, cam(960, 640, 1.35), (u - b) / 4) if u < c else mv(cam(960, 640, 1.35), cam(960, 660, 2.1), (u - c) / 3) if u < e else mv(cam(960, 660, 2.1), ALL, (u - e) / 3.5); return put(L, st, 'white', C, prog=sewn(u, p, [(b, .03), (b + .6, 'snow'), (s.e(1), .55), (s.e(2) - .3, 1.)]), ground='f4f1e8', gback='e4dfd2', flip=turn(u, z(s, 3, '背面') - .4, s.e(3) - .2, d=1.4), ghost=.3)
def credit(L, st, s, u): p = P_(L, 'credit'); return put(L, st, 'credit', mv(cam(960, 520, 1.08), ALL, u / 6), prog=sewn(u, p, [(0, .02), (4.0, 1.)]), col='3f6a5a')
SCENES = dict(stone=stone, title=title, two=two, three=three, liu=liu_, crab=crab_, mirror=mirror, flowers=flowers, back=back, needle=stop, again=again, snow=snow, credit=credit); _s = {}
def picture(t, w=W, h=H):
    if (w, h) not in _s: _s[w, h] = Loom(w, h)
    L = _s[w, h]; s = at(t); st = St(); st.t, st.f = t, round(t * FPS); im = SCENES[s.id](L, st, s, t - s.start); D = timeline()['duration']; f = ss(0, 1.2, t) * (1 - ss(D - 1.4, D - .1, t)); return im if f >= 1 else (im * f).astype('u1')
