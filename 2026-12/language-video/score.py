"""Nothing here but what people can do with a mouth, and wind, water and sand: python score.py -> build/mix.wav

The chords are hummed, the tune is whistled, the drums are tongues and lips, all made in code. The whistled talk, the ten "huh"s, the
newborns and the children who count come from voices.py. While the deaf children invent their language there is no music and no voice but
the narrator's, and in "last" one hummed note stays and then stops."""
from functools import lru_cache
from band import *
from scenes import T, z, CALL, REPLY, LASTCALL, HUHS, KIDS, CRY, length, tones, SEAWAY
V_ = HERE / 'build/voices'
def c_(k, l, c=0): return T[k].start + T[k].c(l, c)
def e_(k, l): return T[k].start + T[k].e(l)
def z_(k, l, x, j=0): return T[k].start + z(T[k], l, x, j)
VOW = dict(m=((280, 70, 1.), (1000, 180, .05), (2200, 250, .02)), o=((430, 90, 1.), (820, 110, .45), (2600, 220, .06)), a=((720, 120, 1.), (1180, 130, .6), (2650, 220, .14)), u=((320, 80, 1.), (720, 110, .25), (2400, 220, .03)))
@lru_cache(None)
def sung(k, d, v='m', men=0):
    """Three people on one note, humming or singing a vowel; nobody is quite together."""
    t = tt(d); o = np.zeros(len(t)); R = np.random.default_rng(int(k * 100) + men)
    for j in range(3):
        f = hz(1) * 2 ** ((k - 1) / 12) * (1 + R.normal(0, .0022)) * (1 + .0042 * np.sin(2 * np.pi * R.uniform(4.6, 5.8) * t + R.uniform(0, 6)) * np.clip((t - .35) / .7, 0, 1)); f = f * (1 - .018 * np.exp(-t * 9)); ph = 2 * np.pi * np.cumsum(f) / SR + R.uniform(0, 6); x = np.zeros(len(t)); f0 = float(f.mean())
        for h in range(1, int(4200 / f0)): x += np.sin(h * ph) * h ** -.55 * sum(a * math.exp(-((h * f0 - F) / (B * 1.5)) ** 2) for F, B, a in VOW[v])
        a = R.uniform(.10, .22); o += x * np.minimum(t / a, 1) ** 1.5 * np.clip((d - t) / min(.5, d * .4), 0, 1)
    o += bp(R.normal(0, 1, len(t)), 700, 3200) * np.abs(o).max() * .012; return o / np.abs(o).max()
S = []
def hum(t, k, d, g=.05, v='m', pan=0., send=.5): S.append((t, midi(k), round(d, 2), g, v, pan, send))
def chord(t, ks, d, g=.032, v='m', send=.6): [hum(t + .03 * i, k, d, g, v, -.6 + 1.2 * i / max(len(ks) - 1, 1), send) for i, k in enumerate(ks)]
W_ = []      # the whistled tune: (time, note, length, loudness)
TUNE = [('G4', 1), ('C5', 1), ('D5', 1), ('E5', 2), ('D5', 1), ('C5', 1), ('A4', 1), ('G4', 1), ('E4', 3), ('G4', 1), ('A4', 1), ('C5', 1), ('D5', 2), ('C5', 1), ('E5', 1), ('D5', 1), ('A4', 1), ('C5', 3)]
CH = [('C3', 'G3', 'E4'), ('A2', 'G3', 'C4'), ('F2', 'A3', 'C4'), ('G2', 'D3', 'B3'), ('C3', 'G3', 'E4'), ('F2', 'C4', 'A3'), ('G2', 'D4', 'B3'), ('C3', 'G3', 'C4')]
def tune(t0, t1, beat=.34, g=.028, up=12, start=0):
    t, i = t0, start
    while t < t1 - .2: k, d = TUNE[i % len(TUNE)]; W_.append((t, midi(k) + up, min(d * beat, t1 - t), g)); t += d * beat; i += 1
def pads(t0, t1, beat=1.02, g=.026, v='m', start=0):
    t, i = t0, start
    while t < t1 - .4: d = min(2 * beat, t1 - t); chord(t, CH[i % 8], d + .15, g, v); t += 2 * beat; i += 1
K_ = []      # tongues and lips: (time, which, loudness)
def beat_(t0, t1, b=.34, g=1., pat='t.k.t.kk'):
    i = 0
    while t0 + i * b < t1 - .1: c = pat[i % len(pat)]; c != '.' and K_.append((t0 + i * b, c, g)); i += 1
def play_():
    s = T['title']; [hum(s.start + .3 + .18 * i, k, 3.4 - .18 * i, .035, 'a' if i > 1 else 'o', -.6 + .3 * i, .7) for i, k in enumerate(('C2', 'G2', 'C3', 'E3', 'G3'))]; tune(s.start + 1.2, s.end - .3, .30, .036); beat_(s.start + 2.4, s.end - .6, .30, 1.)
    s = T['gomera']; tune(s.start + .2, c_('gomera', 0, 1) - .1, .36, .016); pads(s.start + .2, c_('gomera', 1) - .4); beat_(c_('gomera', 1, 1), c_('gomera', 2) - .4, .34, .7); pads(c_('gomera', 1, 1) - .1, c_('gomera', 2) - .4, start=2); pads(c_('gomera', 2, 1), s.end - .1, g=.022, start=4)
    s = T['sand']; [hum(c_('sand', 1, 1) + .55 * i + .1, k, .5, .05, 'a', -.6 + .4 * i) for i, k in enumerate(('G3', 'E3', 'C3', 'A3'))]; pads(c_('sand', 2), s.end - .3, g=.022); beat_(c_('sand', 2, 2), s.end - .5, .34, .7, 't.k.t.k.')
    s = T['count']; beat_(s.start + .4, c_('count', 1) - .4, .17, .55, 't..t.k..'); pads(c_('count', 1) - .2, s.end - .3, g=.022); beat_(c_('count', 3), s.end - .4, .34, .6)
    s = T['rivers']; b, e, f, g = (c_('rivers', i) - .3 for i in (2, 3, 4, 5)); [hum(c_('rivers', 1, 2) + .1, k, b - c_('rivers', 1, 2), .034, 'o', p) for k, p in (('G2', -.4), ('D3', .4), ('G3', 0.))]; [hum(b + 2.4 * i, ('C3', 'F2', 'G2', 'C3')[i % 4], 2.5, .042, 'o', -.3) for i in range(int((g - b) / 2.4))]; [hum(e + 2.4 * i, ('E3', 'A3', 'B3', 'G3')[i % 4], 2.5, .036, 'o', .3) for i in range(int((g - e) / 2.4))]; beat_(f + .2, g - .2, .30, 1., 'b.k.b.bk'); tune(f + 1., g - .2, .30, .030); [hum(g + .4, k, 4.6, .034, 'u', 0.) for k in ('D3',)]
    s = T['tea']; beat_(c_('tea', 1) - .1, c_('tea', 1, 1) - .2, .32, .8, 'b..kb.k.'); pads(c_('tea', 1) - .1, c_('tea', 1, 1) - .2, .96, .024); [hum(c_('tea', 1, 1) + 1.9 * i, ('F2', 'C3')[i % 2], 1.8, .045, 'o', -.2) for i in range(int((c_('tea', 2) - c_('tea', 1, 1)) / 1.9))]; tune(c_('tea', 2), s.end - .2, .32, .018); beat_(c_('tea', 2), s.end - .3, .32, .7, 'b..kb.k.')
    s = T['brain']; [hum(s.start + .2, k, c_('brain', 1) - s.start - .3, .026, 'm', p) for k, p in (('A2', -.3), ('E3', .3))]; pads(c_('brain', 2, 1), c_('brain', 4) - .3, 1.2, .020, 'm', 1); [hum(c_('brain', 5) - .1, k, s.end - c_('brain', 5), .034, 'o', p) for k, p in (('F2', -.5), ('C3', .5), ('A3', 0.), ('E4', .2))]
    s = T['gene']; beat_(c_('gene', 1) - .1, z_('gene', 1, '回电话') - .5, .30, .9, 't.kkt.k.'); tune(c_('gene', 1), z_('gene', 1, '老鼠') - .1, .30, .024); [K_.append((z_('gene', 1, x) + .05, 'b', 1.3)) for x in ('老鼠', '鸟', '鳄鱼')]
    s = T['baby']; L_ = [('E4', 2), ('G4', 1), ('E4', 2), ('D4', 1), ('C4', 2), ('E4', 1), ('D4', 3), ('A3', 2), ('C4', 1), ('D4', 2), ('E4', 1), ('C4', 3)]; t, i = c_('baby', 1) - .2, 0
    while t < c_('baby', 2) - .4 or (i and False): k, d = L_[i % 12]; hum(t, k, d * .46 + .08, .034, 'm', .2, .5); i % 4 == 0 and hum(t, ('C3', 'G2', 'A2')[i // 4 % 3], 1.9, .03, 'm', -.2); t += d * .46; i += 1
    q = c_('baby', 3) - .2; t, i = q, 0
    while t < s.end - .3: k, d = L_[i % 12]; hum(t, k, d * .46 + .08, .036, 'm', .2, .5); t += d * .46; i += 1
    s = T['hands']; [hum(e_('hands', 3) + .1, k, 2.6, .030, 'a', p) for k, p in (('C3', -.4), ('G3', .4), ('E4', 0.))]
    s = T['ways']; beat_(s.start + .3, c_('ways', 1, 2) - .2, .34, .8, 'b.k.b.kk'); pads(s.start + .3, c_('ways', 2) - .2, 1.02, .020); beat_(c_('ways', 3), c_('ways', 4) - .3, .34, .5, 'b...k...'); a = c_('ways', 5) - .1; beat_(a + .3, c_('ways', 5, 1) - .1, .085, .8, 'tktbtkkt'); beat_(c_('ways', 5, 1) + .2, c_('ways', 5, 2) - .1, .34, 1., 'b...'); pads(c_('ways', 5, 2) - .1, s.end - .2, 1.1, .026, 'o')
    s = T['speed']; pads(c_('speed', 1), s.end - .2, 1.1, .024, 'o', 2)
    s = T['huh']; pads(c_('huh', 2), c_('huh', 3) - .2, 1.02, .018); beat_(c_('huh', 3), e_('huh', 3), .30, .6); pads(c_('huh', 4) - .2, s.end - .3, 1.1, .030, 'a')
    s = T['last']; [hum(s.start + .2, k, c_('last', 2) - s.start - .4, .024, 'm', p) for k, p in (('A2', -.4), ('E3', .4), ('C4', 0.))]; hum(c_('last', 2) - .4, 'A3', e_('last', 2) - c_('last', 2) + 1.3, .034, 'm', -.05, .8)
    s = T['back']; k0 = T['back'].start + KIDS(s)[0]; pads(c_('back', 0, 1), k0 - .3, 1.1, .024, 'm'); [chord(k0 + .95 * i, CH[(0, 1, 2, 3, 4)[i]], 1.0, .026, 'o') for i in range(5)]; tune(c_('back', 2) + .1, s.end - .2, .34, .026); pads(c_('back', 2), s.end - .1, 1.02, .028, 'o')
    s = T['end']; pads(e_('end', 0) - 3.4, s.end - .3, 1.3, .020, 'm'); s = T['credit']; pads(s.start + .1, s.end - 1.4, .90, .028, 'a'); tune(s.start + .1, s.end - 1.7, .30, .034); beat_(s.start + .7, s.end - 1.8, .30, 1.); chord(s.end - 1.6, ('C2', 'G2', 'C3', 'E3', 'G3', 'C4'), 1.4, .04, 'a')
play_()
def choir(_):
    b = Bus(4)
    for t, k, d, g, v, pan, send in S: 0 <= t < DUR - .1 and b.put(sung(k, max(d, .25), v), t, g, pan, send)
    R = b.R
    for t, k, d, g in W_:
        if not 0 <= t < DUR - .3: continue
        y = tt(d + .06); f = 440 * 2 ** ((k - 69) / 12) * (1 - .06 * np.exp(-y * 28)) * (1 + .006 * np.sin(2 * np.pi * 5.2 * y) * np.clip((y - .2) / .3, 0, 1)); b.put((np.sin(2 * np.pi * np.cumsum(f) / SR) + .05 * bp(R.normal(0, 1, len(y)), 1200, 5200)) * env(y, d + .06, .035, .09), t, g, .15, .55)
    for t, c, g in K_:      # t: the tip of the tongue, k: its side, b: the lips
        if not 0 <= t < DUR - .3: continue
        y = tt(.09); f, dc, n = dict(t=(1900, 75, .5), k=(1050, 55, .7), b=(170, 34, .25))[c]; b.put((np.sin(2 * np.pi * f * (1 - .25 * np.minimum(y / .05, 1)) * y) * np.exp(-y * dc) + n * bp(R.normal(0, 1, len(y)), f * .7, min(f * 3.2, 9000)) * np.exp(-y * dc * 1.6)) * np.minimum(y / .0008, 1), t, .050 * g * (1.7 if c == 'b' else 1.), R.uniform(-.35, .35), .25)
    return b.dry, b.wet
# ------------------------------------------------------------------ what really sounds in the picture
def noises(_):
    b = Bus(9); R = b.R; w = tt(DUR); air = bp(R.normal(0, 1, len(w)), 180, 750, 1) * (.55 + .45 * np.sin(2 * np.pi * w / 9.1) * np.sin(2 * np.pi * w / 3.7)); lv = np.full(len(w), .0035)
    for k, g in (('whistle', .011), ('last', .010), ('end', .010), ('hands', .0045)): i, j = int(T[k].start * SR), int(T[k].end * SR); lv[i:j] = g
    lv = flt(lv, 1.2, 'low', 1); b.put(air * lv, 0, 1., 0, .2)
    def clip(name, t, g, pan=0., send=.5, far_=0.):
        x, _ = sf.read(V_ / f'{name}.wav'); x = x / (np.abs(x).max() + 1e-9); x = flt(x, 5200, 'low', 1) if far_ else x; b.put(x, t, g, pan, send); [b.put(flt(x, 3000 - 700 * i, 'low', 1), t + .42 * (i + 1) + .07 * i, g * .30 * .5 ** i * far_, -pan * (1 - .5 * i), .7) for i in range(3 if far_ else 0)]
    s = T['whistle']; clip('call', s.start + CALL(s), .20, -.5, .7, 1.); clip('what', s.start + REPLY(s), .17, .55, .7, 1.)
    for (t, k), p in zip(LASTCALL(T['end']), (-.5, .55, -.5, .55)): clip(k, t, .18, p, .7, 1.)
    q = c_('gomera', 0, 1); clip('call', q + .2, .06, -.4, .8, .8); clip('what', q + 2.4, .06, .4, .8, .8); q = c_('gomera', 1); clip('call', q + .1, .05, -.6, .5); q = c_('gomera', 1, 1) - .2; [clip('call', q + .3 + .22 * i, .024, -.8 + .26 * i, .5) for i in range(7)]
    [clip(f'huh{i}', T['huh'].start + t, .30, -.7 + 1.4 * (i % 5) / 4, .30) for i, t in enumerate(HUHS(T['huh']))]; q = c_('huh', 2, 1); [clip(f'huh{i}', q + .2 + .55 * j, .06, p, .5) for j, (i, p) in enumerate(((0, -.6), (1, 0.), (2, .6)))]
    [clip(f'count{i}', T['back'].start + t, .20, 0., .45) for i, t in enumerate(KIDS(T['back']))]; [clip(k, T['baby'].start + t, .115, p, .4) for k, t, p in zip(('cry-fr', 'cry-de'), CRY(T['baby']), (-.45, .35))]
    q = z_('brain', 1, 'tan'); [clip('tan', e_('brain', 1) + .15 + .62 * i, .27 * (1 - .28 * i), -.3, .7) for i in range(2) if (V_ / 'tan.wav').exists()]
    # sand that falls into place: with the narrator's own loudness
    v, _ = sf.read(HERE / 'build/voice.wav'); v = np.pad(v, (0, max(L - len(v), 0)))[:L]; e = np.sqrt(np.maximum(flt(v ** 2, 9, 'low', 1), 0)); e = np.roll(e / (np.percentile(e, 99) + 1e-9), int(.05 * SR)); m = np.zeros(L); 
    for a, z2, g in ((T['sand'].start, c_('sand', 1) - .3, 1.), (T['huh'].start, c_('huh', 0, 1), .8), (T['last'].start + 0, T['last'].start + .01, 0.)): m[int(a * SR):int(z2 * SR)] = g
    b.put(bp(R.normal(0, 1, L), 2600, 9000) * e * flt(m, 3, 'low', 1), 0, .020, 0, .15)
    def pour(t, d, g=.02, lo=2200, hi=8000, p=0.): y = tt(d); b.put(bp(R.normal(0, 1, len(y)), lo, hi) * np.sin(np.pi * np.clip(y / d, 0, 1)) ** .6 * (.7 + .3 * flt(R.normal(0, 1, len(y)), 14, 'low', 1) * 20), t, g, p, .2)
    def scratch(t, d=.6, g=.018, p=0.): n = max(int(d / .16), 1); [b.put(bp(R.normal(0, 1, int(.17 * SR)), 1200 + 260 * R.random(), 5200) * np.sin(np.pi * tt(.17) / .17) ** 1.4, t + d * i / n, g * R.uniform(.6, 1.1), p, .15) for i in range(n)]
    pour(T['title'].start + .3, 2.5, .040); scratch(T['title'].start + 2.2, 1.8, .026); scratch(z_('whistle', 3, '啊') - .1, .6, .03, .5); [scratch(T['sand'].start + t, .45, .024, -.6 + .4 * i) for i, (t, _) in enumerate(tones(T['sand']))]; pour(z_('count', 0, '七千') - .8, 2.2, .022, 3000, 9000); [pour(z_('count', 1, x) - .2, .6, .022, p=-.5) for x in ('十二个', '六个', '五个')]; pour(c_('count', 3) - .1, 1.3, .022, p=-.4); pour(c_('count', 3, 1) - .1, 1.7, .018, 3200, 9000, .5); scratch(T['rivers'].start + .4, 1.8, .024, .2); [scratch(z_('rivers', 1, x), .6, .026, p) for x, p in (('trayas', -.5), ('tres', 0.), ('treis', .5))]
    def water(t, d, g=.02): y = tt(d); x = bp(R.normal(0, 1, len(y)), 300, 1600) * (.6 + .4 * np.sin(2 * np.pi * y * .31) * np.sin(2 * np.pi * y * .17 + 1)) * env(y, d, .8, .8); b.put(x, t, g, 0, .3); [b.put(np.sin(2 * np.pi * np.cumsum(R.uniform(500, 1100) * (1 + 1.2 * tt(.05) / .05)) / SR) * np.exp(-tt(.05) * 70), t + R.uniform(.2, d - .3), g * .9, R.uniform(-.7, .7), .5) for _ in range(int(d * 5))]
    water(T['gomera'].start, c_('gomera', 1) - T['gomera'].start - .3, .014); water(c_('rivers', 1, 2) - .2, 2.6, .018); water(c_('rivers', 2) - .3, c_('rivers', 5) - c_('rivers', 2), .014); water(c_('rivers', 5) + .4, 3.6, .010); water(c_('tea', 1, 1) - .3, c_('tea', 2) - c_('tea', 1, 1), .018); water(c_('back', 2, 1) - 1.1, T['back'].end - c_('back', 2, 1) + .9, .016)
    [b.put(bell(R.uniform(1500, 1750) if i % 2 else R.uniform(1100, 1250), .9, .5), c_('tea', 1) + .3 + .46 * i, .018, -.3 + .1 * (i % 5), .5) for i in range(int((c_('tea', 1, 1) - c_('tea', 1)) / .46))]; [b.put(bell(1600 - 400 * (i % 2), .8, .5), z_('tea', 2, '骆驼') - .4 + .42 * i, .016, -.4, .5) for i in range(5)]
    s = T['speed']; m_ = z_('speed', 1, '三十九'); vt = z_('speed', 0, '越南语') - .2; [b.put(tick(R, R.uniform(1700, 2300), .02), t, .030, -.4 + .8 * i % .8, .2) for i, t in enumerate(np.arange(s.start + 1.0, m_, .20))]; [b.put(thump(105, .24), t, .11, .2, .25) for t in np.arange(vt + .3, m_, .907)]; pour(m_ - .2, .9, .035)
    [scratch(T['hands'].start + t, .9, .022, R.uniform(-.7, .7)) for t in [T['hands'].c(2) + .28 * i for i in range(14)] + [T['hands'].c(2, 1) + .26 * i for i in range(16)]]; [scratch(c_('hands', 1) + .2 * i, .7, .018, -.6 + .4 * i) for i in range(4)]
    q = z_('ways', 3, '狗咬') + .75; y = tt(.14); [b.put(bp(np.sign(np.sin(2 * np.pi * np.cumsum(np.interp(y / .14, [0, .3, 1], [330, 520, 240])) / SR)) + .5 * R.normal(0, 1, len(y)), 350, 1900) * env(y, .14, .008, .09), q + k, .06, -.1, .35) for k in (0, .24)]; [scratch(z_('ways', 3, x) - .1, .4, .024, -.6 + .4 * i) for i, x in enumerate(('看见的', '听见的', '猜的', '别人说'))]; scratch(c_('ways', 1) - .5, 1.4, .024)
    t = z_('gene', 0, '错了') - .1; b.put(add(tick(R, 700, .05), thump(140, .15)), t, .16, .1, .3); pour(z_('last', 0, '变少') - .4, 3.2, .020, 2600, 8000); [b.put(tick(R, 900, .03), c_('huh', 0, 1) + .8 + .5 * i, .035, 0, .3) for i in range(int((e_('huh', 0) - c_('huh', 0, 1)) / .5))]
    return b.dry, b.wet
if __name__ == '__main__':
    with ProcessPoolExecutor(2) as ex: f, g = ex.submit(noises, 0), ex.submit(choir, 0); fx, ch = f.result(), g.result()
    mus = ch[0] + room(ch[1], 3.0, 180, 5200) * .7; sfx = fx[0] + room(fx[1], 2.6, seed=3) * .65; v = voice(); dk = duck(v, 1.4); G = .055 / rms(mus); x = mus * G * dk * 1.05 + sfx * (.6 + .4 * dk) + v; master(x); said_ = np.abs(v) > .01; l_ = lambda y_: round(20 * np.log10(rms(y_)), 1); print('voice', l_(v[said_]), '| music under it', l_((mus * G * dk * 1.05)[:, said_]), '| effects', l_(sfx))
