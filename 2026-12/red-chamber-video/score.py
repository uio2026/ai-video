"""Silk strings: python score.py -> build/mix.wav

The needle keeps the time: it goes through the cloth every .42 seconds, and all music lies on that grid. There is one tune. On the front
it is played by a zheng, a pipa and a flute. On the back it is the same tune from behind: the last note first, on the low strings of a qin.
At chapter eighty it stops in the middle of a bar, and somebody else goes on, in another key."""
from functools import lru_cache
from band import *
from scenes import T, z, KNOCK
GM = dict(xiao=77, zheng=107, fiddle=110, strings=48, wood=115, drums=128); P = {k: [] for k in GM}
G = math.pi / 7.5; Q = lambda t: math.ceil(t / G - 1e-6) * G      # the needle, and the next time it goes in
def n(i, t, k, v=60, d=.4): P[i].append((t, k, v, d))
def c_(k, l, c=0): return T[k].start + T[k].c(l, c)
def e_(k, l): return T[k].start + T[k].e(l)
def z_(k, l, x, j=0): return T[k].start + z(T[k], l, x, j)
# ------------------------------------------------------------------ strings, one partial at a time
@lru_cache(None)
def silk(k, kind='qin', slide=0.):
    """A plucked string. qin: long and dark, with a finger that rocks on it; pipa: short, near the bridge; flag: a harmonic, like a small bell."""
    f = hz(k); d, m, p, k0, k1, B = dict(qin=(5.2, 22, .16, .42, .030, 5e-5), pipa=(1.5, 26, .07, 2.4, .022, 1.2e-4), flag=(4.6, 5, .5, .55, .22, 0.), zheng=(3.0, 24, .10, 1.0, .026, 1e-4))[kind]; t = tt(d); ph = np.cumsum(f * (1 - slide * np.exp(-t * 7)) * (1 + (.0045 * np.sin(2 * np.pi * 4.6 * t) * np.clip((t - .5) / .8, 0, 1) if kind == 'qin' else 0.))) / SR; x = np.zeros(len(t))
    for i in range(1, m):
        if i * f > 9000: break
        x += np.sin(2 * np.pi * i * math.sqrt(1 + B * i * i) * ph) * math.sin(math.pi * i * p) / i ** (1.05 if kind != 'flag' else 1.8) * np.exp(-t * (k0 + k1 * i * i))
    R = np.random.default_rng(3); a = int(.03 * SR); x[:a] += bp(R.normal(0, 1, a), 300, 2600) * np.exp(-np.arange(a) / a * 6) * (.05 if kind == 'qin' else .10 if kind == 'pipa' else .02); x *= np.minimum(t / .0015, 1) * np.clip((d - t) / .25, 0, 1); return x / np.abs(x).max()
S = []      # (time, note, kind, loudness, place)
def q(t, k, g=.10, kind='qin', pan=0., slide=0.): S.append((t, midi(k), kind, g, pan, slide))
TUNE = [('D4', 2), ('F4', 1), ('G4', 1), ('A4', 3), ('G4', 1), ('C5', 2), ('A4', 1), ('G4', 1), ('F4', 2), ('D4', 2), ('C4', 1), ('D4', 1), ('F4', 1), ('A4', 1), ('G4', 4), ('A4', 2), ('C5', 1), ('D5', 1), ('C5', 1), ('A4', 1), ('G4', 2), ('F4', 1), ('G4', 1), ('A4', 1), ('F4', 1), ('D4', 4)]
BASS = ['D2', 'D3', 'A2', 'D3', 'F2', 'C3', 'G2', 'D3', 'C3', 'G2', 'D2', 'A2', 'F2', 'C3', 'D2', 'A2']
def tune(t0, t1, f, beat=G, up=0, start=0, back=False, keep=lambda i: True):
    """Calls f(time, note, length) along the tune, once or as often as there is room."""
    X = TUNE[::-1] if back else TUNE; t, i = Q(t0), start
    while t < t1 - .15:
        k, d = X[i % len(X)]; keep(i) and f(t, midi(k) + up, min(d * beat, t1 - t)); t += d * beat; i += 1
def bass(t0, t1, g=.09, every=4, up=0, start=0):
    t, i = Q(t0), start
    while t < t1 - .4: q(t, midi(BASS[i % 16]) + up, g, pan=-.1); t += every * G; i += 1
def gliss(t, a, b, d=.7, g=.045):
    K = [k for k in range(midi(a), midi(b) + 1) if k % 12 in (2, 5, 7, 9, 0)]; [q(t + d * (i / len(K)) ** .85, k, g * (.6 + .4 * i / len(K)), 'zheng', -.5 + i / len(K)) for i, k in enumerate(K)]
def roll(t, k, d, g=.05, pan=.3):
    """The five fingers of the pipa, round and round."""
    m = int(d / .068); [q(t + .068 * i, k, g * (.55 + .45 * math.sin(math.pi * (i + .5) / m)) * (1.15 if i % 5 == 0 else .9), 'pipa', pan) for i in range(m)]
def front(t0, t1, g=1., start=0, flute=True, up=0):
    tune(t0, t1, lambda t, k, d: q(t, k + up, .075 * g, 'zheng', -.25), start=start); flute and tune(t0, t1, lambda t, k, d: n('xiao', t, k + 12 + up, int(52 * g ** .5), d * .96), start=start); bass(t0, t1, .075 * g, 4, up)
    t, i = Q(t0), 0
    while t < t1 - .2: q(t + G * .5, ('A4', 'D5', 'F4', 'A4', 'C5', 'G4', 'D5', 'A4')[i % 8], .026 * g, 'pipa', .35); t += G; i += 1
def behind(t0, t1, g=1., up=-12, start=0): tune(t0, t1, lambda t, k, d: q(t, k + up, .115 * g, 'qin', .1, .06), 2 * G, 0, start, True)
def play_():
    s = T['stone']; [q(Q(s.start + .5 + i * 4 * G), k, .12, slide=.04) for i, k in enumerate(('D2', 'A2', 'D3', 'C3', 'G2', 'D2', 'A2', 'F2', 'C3', 'G2', 'D3', 'A2', 'D2', 'A2', 'D3', 'D2')) if s.start + .5 + i * 4 * G < s.end - 1]; [q(Q(c_('stone', 1) + .2) + G * i, k, .06, 'flag', .2) for i, k in enumerate(('D5', 'A5', 'D6'))]; tune(c_('stone', 2), s.end - .3, lambda t, k, d: q(t, k, .07, 'qin', 0., .05), 1.5 * G)
    s = T['title']; gliss(s.start + .1, 'D3', 'D6', .9, .06); front(s.start + .8, s.start + 4.0, 1.25); [q(Q(s.start + 4.7) + 2 * G * i, k, .13, slide=.06) for i, k in enumerate(('D3', 'F3'))]
    s = T['two']; b, c = c_('two', 2) - .5, c_('two', 3) - .7; front(s.start + .3, b, .8); behind(b + 1.0, c - .1, .9); gliss(c + .3, 'G3', 'D6', .8, .04); front(c + .9, s.end - .1, .8, 8)
    s = T['three']; a, b, c, e = (c_('three', i) - .2 for i in (0, 1, 2, 3)); e2 = c_('three', 3, 1) - .5; tune(a, b, lambda t, k, d: q(t, k, .06, 'pipa', .2)); bass(a, b, .07); tune(b, c + 2.2, lambda t, k, d: n('xiao', t, k + 12, 54, d * 2 * .96), 2 * G); bass(b, c + 2.2, .06, 8); [q(Q(c + 2.6) + G * i, k, .055, 'flag', .2) for i, k in enumerate(('A5', 'D6'))]; front(e, e2, .7, 15, False); [q(Q(e2 + 1.2) + 2 * G * i, k, .10, 'qin', p_, .05) for i, (k, p_) in enumerate((('D3', -.4), ('G#3', .4), ('A2', 0.), ('D#3', -.4), ('G#3', .4), ('A2', 0.)))]
    s = T['liu']; C_ = [('D4', 1), ('D4', 1), ('A4', 1), ('G4', 1), ('F4', 1), ('G4', 1), ('D4', 2), ('C4', 1), ('D4', 1), ('F4', 1), ('D4', 1), ('G4', 2), ('D4', 2)]
    def country(t0, t1, g=1.):
        t, i = Q(t0), 0
        while t < t1 - .2: k, d = C_[i % len(C_)]; q(t, k, .080 * g, 'pipa', .1); d == 2 and q(t + G * .5, midi(k) + 7, .05 * g, 'pipa', .1); n('wood', t, 72, 34, .1); q(t, ('D2', 'A2')[i % 2], .06 * g, 'zheng', -.2); t += d * G; i += 1
    country(s.start + .2, c_('liu', 1) - .2); [q(Q(z_('liu', 1, '二十') + .1) + .11 * i, ('D5', 'A5', 'D6')[i % 3], .03, 'flag', .3) for i in range(12)]; country(c_('liu', 3), s.end - .2, .8)
    s = T['crab']; country(s.start + .2, c_('crab', 1) - .2, .8); x = c_('crab', 2); [q(x + .15 * i, k, .06, 'pipa', .3) for i, k in enumerate(('A4', 'C5', 'A4', 'G4', 'A4'))]; front(c_('crab', 3), c_('crab', 4) - .2, .6, 4, False); country(e_('crab', 4) - .1, s.end - .1, .8)
    s = T['mirror']; bk = z_('mirror', 1, '只照') - .5; [q(Q(s.start + .3) + 2 * G * i, k, .055, 'flag', .3 * (-1) ** i) for i, k in enumerate(('D5', 'A5', 'G5', 'D6', 'C6', 'A5', 'D5', 'G5')) if s.start + 2 * G * i < c_('mirror', 1) - 1]; [n('strings', bk, k, 40, c_('mirror', 2) - bk) for k in ('D2', 'D#3')]; d_ = z_('mirror', 2, '死了'); q(d_, 'D2', .20, slide=.12); behind(z_('mirror', 2, '有人') + .4, s.end - .2, .8)
    s = T['flowers']; tune(s.start + .3, s.end - .3, lambda t, k, d: q(t, k - 12, .115, 'qin', -.1, .05), 2 * G); tune(s.start + .3, s.end - .3, lambda t, k, d: n('xiao', t, k + 12, 50, d * 2 * .97), 2 * G, keep=lambda i: i > 5); [q(e_('flowers', 1) + .5 + .42 * i, k, .05, 'flag', .3) for i, k in enumerate(('A5', 'G5', 'D5', 'C5', 'A4'))]
    s = T['back']; behind(s.start + 2.0, c_('back', 2) - 1.0, .9); [n('strings', c_('back', 2) - .3, k, 42, c_('back', 3) - c_('back', 2)) for k in ('D2', 'A2')]; behind(c_('back', 2), c_('back', 3) - .3, .8, -12, 6); [q(c_('back', 3) - .25, k, .16, slide=.1) for k in ('D2', 'G#2')]; behind(c_('back', 4) - .3, e_('back', 4) + .4, .7, -12, 12)
    s = T['needle']; stop_ = e_('needle', 0) - .35; front(s.start + .2, stop_, .8); r = c_('needle', 1); [q(Q(r) + 6 * G * i, k, .10, slide=.05) for i, k in enumerate(('D2', 'A2', 'D3', 'F2')) if r + 6 * G * i < c_('needle', 2) - 1.4]; a, x = c_('needle', 2) + .3, z_('needle', 3, '家抄') - .1; tune(a, x, lambda t, k, d: n('fiddle', t, k + 1, 50, d * .95), start=6); t = Q(a); [q(t + 4 * G * i, midi(BASS[i % 16]) + 1, .07) for i in range(int((x - a) / 4 / G))]; [n('strings', x, k, 44, s.end - x - .2) for k in ('D#2', 'A2')]
    s = T['again']; [q(Q(s.start + .3) + 3 * G * i, k, .10, slide=.05) for i, k in enumerate(('D2', 'F2', 'G2')) if s.start + 3 * G * i < e_('again', 0) - .6]; g0 = c_('again', 2) - .2; country(g0 + 1.1, c_('again', 3) - .1, .9); front(c_('again', 3), e_('again', 3) + .3, .9, 15); [q(Q(e_('again', 3) + .9) + G * i, k, .09, 'qin') for i, k in enumerate(('A2', 'D3'))]; q(e_('again', 4) + .9, 'D3', .10, 'flag')
    s = T['snow']; e = c_('snow', 1) - .5; R = np.random.default_rng(4); i_ = [0]
    def thin(t, k, d): i_[0] += 1; u = (t - s.start) / (e - s.start); R.random() > u * 1.15 and q(t, k, .085 * (1 - .4 * u), 'zheng', R.uniform(-.4, .4))
    tune(s.start + .2, e - 1.6, thin); [q(Q(c_('snow', 1) - .1) + 3 * G * i, k, .11, slide=.05) for i, k in enumerate(('D2', 'A2', 'D3', 'C3')) if c_('snow', 1) + 3 * G * i < c_('snow', 2) - .5]; [q(Q(c_('snow', 2) + .2) + 2 * G * i, k, .06, 'flag', .2) for i, k in enumerate(('D5', 'C5', 'A4', 'G4', 'A4', 'D5'))]; f_ = c_('snow', 3) - .4; tune(f_, f_ + 1.4, lambda t, k, d: q(t, k, .09, 'zheng')); behind(f_ + 1.6, e_('snow', 3) + .6, .9)
    s = T['credit']; gliss(s.start + .1, 'D3', 'D6', .9, .06); front(s.start + .8, s.end - 2.0, 1.15); [q(s.end - 1.9, k, .12, kind) for k, kind in (('D2', 'qin'), ('A2', 'qin'), ('D4', 'zheng'), ('D5', 'flag'))]
play_()
def plucks(_):
    b = Bus(3)
    for t, k, kind, g, pan, sl in S: 0 <= t < DUR - .1 and b.put(silk(k, kind, sl), t, g, pan, .45 if kind != 'pipa' else .3)
    return b.dry, b.wet
# ------------------------------------------------------------------ needle, abacus, hens and the rest
def noises(_):
    b = Bus(12); R = b.R; w = tt(DUR); b.put(flt(R.normal(0, 1, len(w)), 600, 'low', 2), 0, .0016, 0, .1)
    def prick(t, g=1.): b.put(add(thump(210, .05, .8), tick(R, 1300, .012, .5)), t, .055 * g, -.1, .15); y = tt(.20); b.put(bp(R.normal(0, 1, len(y)), 2200, 6500) * np.sin(np.pi * y / .2) ** 2, t + .15, .010 * g, .15, .15)
    def sew(a, z_, g=1.): t = Q(a); [prick(t + G * i, g * R.uniform(.75, 1.1)) for i in range(max(int((z_ - t) / G), 0))]
    s = T['stone']; sew(s.start + .2, e_('stone', 0) + .3); sew(c_('stone', 1) + .1, e_('stone', 1) + .9); sew(T['title'].start + .2, T['title'].start + 3.3, .8); s = T['two']; sew(s.start + .2, c_('two', 1), .8); sew(c_('two', 2) + .4, z_('two', 2, '做活') + .8, .8); s = T['three']; sew(s.start + .1, z_('three', 0, '宝玉') + .5, .8); sew(c_('three', 1), z_('three', 1, '步步') + 1.2, .8); sew(c_('three', 3) - .2, z_('three', 3, '金锁') + 1.2, .8); sew(T['liu'].start + .2, z_('liu', 0, '刘姥姥') + 1.4, .7); sew(z_('liu', 1, '二十'), e_('liu', 1), .7); s = T['crab']; sew(s.start + .2, c_('crab', 1) + .6, .7); sew(c_('crab', 3), c_('crab', 3) + 1.8, .7); sew(T['flowers'].start + .3, e_('flowers', 0) + .4, .7); s = T['back']; sew(s.start + 2.4, e_('back', 1) + .2, .9); sew(c_('back', 2), e_('back', 2), .9); sew(c_('back', 4), z_('back', 4, '四五日') + 1.5, .7); sew(T['needle'].start + .1, e_('needle', 0) - .3); sew(c_('needle', 2) + .3, z_('needle', 3, '死了'), .8); sew(T['again'].start + .2, KNOCK(T['again']) + T['again'].start - .6, .8); sew(c_('again', 2) - .3, c_('again', 2) + 1.6, .8); sew(c_('snow', 1) - .5, e_('snow', 2) - .3, .7); sew(T['credit'].start + .2, T['credit'].start + 4.0, .8)
    def turn(t, d=1.5, g=1.): b.put(bp(R.normal(0, 1, int(d * SR)), 120, 900) * np.sin(np.pi * tt(d) / d) ** 2, t, .075 * g, 0, .3); b.put(add(thump(95, .3), tick(R, 500, .05, .7)), t + d * .96, .20 * g, 0, .35); y = tt(.5); b.put(np.sin(2 * np.pi * np.cumsum(180 + 60 * np.sin(2 * np.pi * 3 * y)) / SR) * bp(R.normal(0, 1, len(y)), 40, 160) * env(y, .5, .2, .2), t + d * .3, .03 * g, .3, .3)
    s = T['crab']; sm, am = z_('crab', 1, '五五') - .7, s.start + s.w(1, '阿') - .8; m1, m2, m3 = z_('mirror', 1, '只照') - .5, c_('mirror', 2) - .5, z_('mirror', 2, '有人') - .5
    [turn(t, d) for t, d in ((T['title'].start + 4.0, 1.4), (c_('two', 2) - .5, 1.5), (c_('two', 3) - .7, 1.5), (c_('three', 3, 1) - .5, 1.5), (sm, .9), (am, .9), (m1, 1.), (m2, 1.), (m3, 1.), (T['back'].start + .9, 1.7), (c_('again', 4) - .5, 1.6), (z_('snow', 3, '背面') - .4, 1.4), (e_('snow', 3) - .2, 1.4))]
    def bead(t, g=.09, p=.2): b.put(add(tick(R, R.uniform(1500, 2100), .025), tick(R, R.uniform(700, 900), .03, .6)), t, g, p, .15)
    [bead(t + .03 * R.uniform(-1, 1)) for t in np.arange(sm + .9, am - .1, .165) if R.random() > .18]; [bead(e_('liu', 2) + .12 + .055 * i, .07) for i in range(9)]; [bead(e_('crab', 1) + .1 + .07 * i, .05) for i in range(6)]
    def laugh(t, m=7, g=.02): [b.put(bp(sum(np.sin(2 * np.pi * f0 * k * tt(.13)) / k for k in range(1, 9)) + R.normal(0, .5, int(.13 * SR)), 600, 3200) * env(tt(.13), .13, .02, .08), t + R.uniform(0, 1.3), g, R.uniform(-.8, .8), .6) for f0 in R.uniform(320, 560, m) for _ in range(5)]
    laugh(e_('crab', 2) - .3); t0, t1 = z_('crab', 4, '十来只') - .3, e_('crab', 4) + .5
    for i in range(10):
        t = t0 + (t1 - t0) * i / 10 + .1
        for j in range(3): y = tt(.09 if j < 2 else .22); f = np.interp(y / y[-1], [0, .3, 1], [520, 760, 480]) * (1 + .06 * i % .2); b.put(bp(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)), 500, 2600) * env(y, y[-1], .01, .05), t + .13 * j, .022, -.7 + .15 * i, .3)
    def gong(t, f=70, g=.2, d=6.): y = tt(d); b.put(sum(np.sin(2 * np.pi * f * r * y + 2 * np.sin(2 * np.pi * .7 * r * y)) * a * np.exp(-y * k) for r, a, k in ((1, 1., .8), (1.52, .6, 1.1), (2.03, .5, 1.5), (2.74, .35, 2.), (3.9, .2, 3.))) * np.minimum(y / .02, 1), t, g, 0, .6)
    gong(m1 + .9, 66, .14); gong(z_('mirror', 2, '死了') - .05, 49, .20); gong(c_('needle', 3, 1) - .2, 58, .12)
    s = T['back']; w_ = z_('back', 1, '投') + .5; y = tt(1.6); b.put(add(thump(80, .7, 1.2), bp(R.normal(0, 1, len(y)), 180, 1500) * np.exp(-y * 3.2) * np.minimum(y / .03, 1) * .9), w_, .16, -.25, .9)
    def drip(t, g=.05): y = tt(.16); b.put(np.sin(2 * np.pi * np.cumsum(700 + 1500 * y / .16 * np.exp(-y * 9)) / SR) * np.exp(-y * 30), t, g, -.3, .9)
    [drip(w_ + 1.0 + k, .05) for k in (0, .75, 1.6)]; [drip(e_('back', 4) + .5 + .9 * i, .035) for i in range(2)]; [b.put(add(tick(R, 820, .06, 1.4), tick(R, 1240, .05)), c_('back', 2) - .6 + k, .12, .4, .7) for k in (0, .42, .84)]; [b.put(add(thump(120, .18), tick(R, 420, .06), tick(R, 900, .03, .5)), t, .15, R.uniform(-.6, .4), .4) for t in np.linspace(z_('back', 2, '一只') + .1, z_('back', 2, '三小姐') - .1, 5)]
    t = T['again'].start + KNOCK(T['again']); [b.put(add(thump(150, .2, 1.2), tick(R, 380, .07), tick(R, 950, .03, .5)), t + k, .34, .25, .5) for k in (0, .34, .68)]; y = tt(1.1); b.put(np.sin(2 * np.pi * np.cumsum(230 + 90 * y + 24 * np.sin(2 * np.pi * 7 * y)) / SR) * bp(R.normal(0, 1, len(y)), 30, 140) * env(y, 1.1, .3, .3), c_('again', 2) - .5, .05, .25, .5)
    s = T['snow']; d = T['credit'].start - s.start - .6; y = tt(d); b.put(bp(R.normal(0, 1, len(y)), 260, 900, 1) * (.55 + .45 * np.sin(2 * np.pi * y / 5.3 - 1)) * env(y, d, 5., 2.5), s.start + .6, .016, 0, .5)
    for i in range(20): t = s.start + 1.0 + i * (e_('snow', 0) - s.start - 1.4) / 20; y = tt(.30); b.put(bp(R.normal(0, 1, len(y)), 1800 + 90 * i, 6000) * (y / .3) ** 2 * env(y, .3, .02, .02), t, .020, R.uniform(-.7, .7), .4)
    return b.dry, b.wet
if __name__ == '__main__':
    with ProcessPoolExecutor(2) as ex: f, g = ex.submit(noises, 0), ex.submit(plucks, 0); I = band({k: (GM[k], P[k]) for k in P if P[k]}, 3); fx, pl = f.result(), g.result()
    LV = dict(xiao=.55, zheng=.5, fiddle=.5, strings=.55, wood=.4, drums=.4); gmus = sum(I[k] * LV[k] for k in I); mus = pl[0] + room(pl[1], 2.8, 160, 5200) * .5; mus = mus / rms(mus) * .055 + gmus / rms(gmus) * .030; mus = mus + room(mus * .22, 2.4)
    v = voice(); dk = duck(v, 1.3); sfx = fx[0] + room(fx[1], 2.4, seed=3) * .6; x = mus * dk * 1.1 + sfx * (.55 + .45 * dk) * .9 + v; master(x); said_ = np.abs(v) > .01; l_ = lambda y_: round(20 * np.log10(rms(y_)), 1); print('voice', l_(v[said_]), '| music under it', l_((mus * dk * 1.1)[:, said_]), '| effects', l_(sfx * .9))
