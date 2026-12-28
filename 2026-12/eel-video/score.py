"""The sound: a low clarinet for the eel, glass rubbed with a wet finger, a slow drum for the ship, and water.

The eel has one winding figure. It is played whole only once, at the very end; until then something always stops it before the last note.
"""
import subprocess as sp
from concurrent.futures import ProcessPoolExecutor
import numpy as np, soundfile as sf
from band import *
from look import timeline
import scenes
TL = timeline(); T = TL['by']; DUR = TL['duration']; L = int(round(DUR * SR)); N = {}; GLASS = []
EEL = [(0, 50), (1, 53), (1.5, 52), (2, 51), (2.5, 50), (3, 48), (4, 49), (4.5, 51), (5, 53), (5.5, 56), (6, 55), (7, 53)]; LAST = (8, 50)      # beats and keys
def put(layer, t, k, v, l):
    if 0 <= t < DUR: N.setdefault(layer, []).append((float(t), int(k), int(v), float(l)))
def eel(t, beat=.62, up=0, v=1., n=99, last=False, who=('clar',)):
    F = (EEL + [LAST] if last else EEL)[:n]
    for (a, k), (b, _) in zip(F, F[1:] + [(F[-1][0] + 1.4, 0)]): [put(w, t + a * beat, k + up - (12 if w == 'bassoon' else 0), 66 * v, (b - a) * beat * 1.04) for w in who]
    return t + F[-1][0] * beat
def glass(t, keys, l, v=1.): GLASS.extend([(t + .08 * i, k, l, v) for i, k in enumerate(keys)])
def pad(t, keys, l, v=1., who='strings'): [put(who, t, k, 42 * v, l) for k in keys]
def music():
    s = lambda i: T[i].start; c = lambda i, *k: T[i].start + T[i].c(*k); e = lambda i, k: T[i].start + T[i].e(k); w = lambda i, l, x, n=0: T[i].start + T[i].w(l, x, n); z = lambda i: T[i].end
    eel(1.0, .74, v=.8); eel(c('cold', 1) + 2.0, .66, v=.6, n=8); a = c('cold', 3) - .4; off = c('cold', 3, 1) + 2.0; k = 0
    while a + .5 < off: put('pizz', a, (38, 45, 41, 45)[k % 4], 58 + 2 * k, .3); k % 2 and put('clar', a, (50, 53, 56, 59)[min(k // 2, 3)], 50, .4); a += .5; k += 1
    a = s('title') + .4; [glass(a + .36 * i, (x,), 2.6, .7) for i, x in enumerate((62, 65, 64, 63, 62, 69, 68, 65, 74, 72, 69, 77))]; glass(a + 4.5, (50, 57, 62, 65), 2.6, .8); put('bass', a + 4.5, 38, 60, 2.4)
    a = s('mud') + .2; b = c('mud', 1) - .4; pad(a, (38, 45, 53), b - a, .8, 'cello'); eel(b + .3, .52, 0, .9, who=('clar', 'bassoon')); f = c('mud', 2) - .4; pad(f, (43, 50, 58), 4.2, .8); pad(f + 4.2, (45, 52, 57), max(c('mud', 3) - f - 4.6, 1), .8); g = c('mud', 3) - .3; k = 0
    while g + .3 * k < z('mud') - .7: put('pizz', g + .3 * k, (38, 50, 45, 50, 41, 53, 44, 50)[k % 8], 60, .2); k % 8 in (3, 5, 6) and put('bassoon', g + .3 * k, (53, 56, 55)[(3, 5, 6).index(k % 8)], 62, .2); k += 1
    a = s('knife') + .2; b = c('knife', 1) - .4; q = .46; W = [(50, 65, 69), (45, 64, 67), (46, 62, 65), (45, 61, 67)]
    for i in range(int((c('knife', 3) - .2 - a) / (3 * q))): r, x, y = W[i % 4]; u = a + i * 3 * q; put('pizz', u, r - 12, 56, .4); [put('strings', u + j * q, k_, 30, .3) for j in (1, 2) for k_ in (x, y)]; i % 2 == 0 and glass(u, (y + 12,), 3.2 * q, .5); i % 4 == 2 and [put('clar', u + j * q, k_, 50, q) for j, k_ in enumerate((57, 58, 61))]
    a = c('knife', 3) + .4; f = w('knife', 3, 'Freud'); [glass(a + (f - a) * i / 9, (x,), 2.2, .6) for i, x in enumerate((62, 65, 64, 63, 62, 60, 61, 63, 65))]; put('pizz', f + .55, 38, 74, .5); put('pizz', f + .55, 50, 60, .5)
    a = s('leaf') + .3; n = int((z('leaf') - a) / 3.6); C = [(62, 69, 74, 77), (60, 67, 74, 76), (58, 65, 74, 77), (57, 64, 73, 76)]; [glass(a + 3.6 * i, C[i % 4], 4.2, .62) for i in range(n)]
    S = T['ship']; a = s('ship') + .3; stop = e('ship', 7) + .5; i = 0
    while a + 2.4 * i < stop - 2: u = a + 2.4 * i; put('timp', u, 38, 62, 1.); put('timp', u + 1.2, 38, 40, .6); put('timp', u + 1.8, 45, 34, .5); i % 2 == 0 and pad(u, ((38, 45, 50), (36, 43, 51), (34, 41, 50), (33, 45, 49))[(i // 2) % 4], 4.9, .85, 'cello'); i += 1
    eel(c('ship', 1), .60, 0, .8); [(glass(c('ship', 3 + j) - .05, (62 + (0, 3, 5, 8)[j], 69 + (0, 3, 5, 8)[j]), 2.4, .8), put('clar', c('ship', 3 + j), 50 + (0, 3, 5, 8)[j], 64, 1.8)) for j in range(4)]; m = c('ship', 7); [put('timp', m + .11 * i, 38, 20 + 1.6 * i, .2) for i in range(int((stop - m) / .11))]; pad(m, (57, 62, 65, 69), stop - m, 1.3); put('pizz', c('ship', 8) - .10, 38, 80, .5); pad(c('ship', 8) + 1.2, (38, 45, 53), z('ship') - c('ship', 8) - 1.6, .8, 'cello')
    V = T['lives']; H = [c('lives', i) - .4 for i in range(7)]; [glass(s('lives') + .25 + .42 * i, (62 + (0, 3, 5, 7, 12)[i],), 1.8, .8) for i in range(4)]; R = [(38, 57, 62, 65), (41, 57, 60, 65), (43, 58, 62, 67), (34, 58, 62, 65), (45, 57, 61, 64)]
    for j in range(4): u = H[j + 1]; d = H[j + 2] - u; put('bass', u, R[j][0], 58, d); pad(u, R[j][1:], d, .9); put('bass', u + d / 2, R[j][0] + 7 if R[j][0] < 40 else R[j][0] - 5, 48, d / 2); [put('harp', u + .32 * q_, (R[j][1:] + (R[j][1] + 12,))[(q_ * 3) % 4] + 0, 40, .9) for q_ in range(int(d / .32) - 1)]
    eel(H[3] + .5, .55, 0, .7); eel(H[4] + .5, .66, 0, .8); glass(H[5] + .6, (57, 61, 64, 67), H[6] - H[5] + 1.4, .7)
    a = s('tags'); G = T['tags']; go = a + G.w(0, 'let') - .2; po = c('tags', 1) + 2.2; pad(a + .3, (38, 45, 50), go - a, .8, 'cello'); q = .42; i = 0
    while go + q * i < c('tags', 3, 1) - .2: put('harp', go + q * i, (50, 57, 62, 65, 69, 65, 62, 57)[i % 8] + (0, -2, 3, 0)[(i // 16) % 4], 44, .8); i % 16 == 0 and pad(go + q * i, ((38, 50, 57), (36, 48, 55), (41, 53, 56), (38, 50, 57))[(i // 16) % 4], 16 * q, .8); i += 1
    [glass(po + .8 * scenes.seed(j, 9), (74 + (0, 3, 5, 7, 10)[j % 5],), 1.6, .42) for j in range(26) if j != 5]; glass(c('tags', 2, 1) + .1, (81, 86), 3.6, .9); u = c('tags', 3, 1); d = e('tags', 3) - u; pad(u, (57, 62, 65, 69), d, 1.3); [put('timp', u + .11 * i, 38, 22 + 2 * i, .2) for i in range(int(d / .11))]; put('pizz', c('tags', 4) - .1, 38, 78, .5); eel(c('tags', 4) + 1.6, .62, 0, .7, n=7)
    a = s('fewer') + .6; b = c('fewer', 2) + .1; f = w('fewer', 3, 'one'); pad(a, (38, 45, 50, 53), b - a, .8); [put('harp', a + 1.2 + (b - a - 1.2) * i / 40, 50 + (0, 3, 7, 12, 15, 19, 24)[(i * 5) % 7], 40, .7) for i in range(40)]; [put('harp', b + .5 + .5 * i, (74, 69, 65, 62, 57, 53)[i], 44, 1.) for i in range(6)]; put('clar', f, 62, 56, 4.); put('clar', c('fewer', 4), 57, 48, 4.6); put('clar', c('fewer', 4, 1), 53, 46, 4.4); put('clar', c('fewer', 5), 50, 48, 5.)
    D = T['dark']; put('cello', s('dark') + .4, 38, 42, 5.5); lit = c('dark', 4, 1) - .3; [glass(lit + 3.0 * i, x, 4.4, .72) for i, x in enumerate(((62, 69, 74), (60, 67, 76), (58, 65, 74), (57, 64, 73), (62, 69, 74, 77)))]; eel(max(lit + 2.2, s('end') + .2), .60, 12, .62, last=True)
PROG = dict(clar=(71, -.05, -25), bassoon=(70, .2, -29), pizz=(45, .1, -27), strings=(49, 0, -32), cello=(42, -.2, -28), bass=(32, 0, -28), harp=(46, .3, -30), timp=(47, 0, -28))
def layer(a): nm, notes = a; prog, p, lv = PROG[nm]; x = play((prog, notes, DUR)); g = np.array([[np.cos((p + 1) * np.pi / 4)], [np.sin((p + 1) * np.pi / 4)]]) * 1.414; return even(x * g, lv)
def rubbed():
    """A wet finger on the rim of a glass: it takes a moment to speak, and it never holds quite still."""
    o = np.zeros((2, L + SR * 8)); R = np.random.default_rng(4)
    for t, k, l, v in GLASS:
        n = tt(l + 1.4); f = hz(k) * (1 + .0016 * np.sin(2 * np.pi * R.uniform(4, 5.5) * n + R.uniform(0, 6))); ph = 2 * np.pi * np.cumsum(f) / SR; e = np.minimum(n / .28, 1) ** 1.5 * np.where(n < l, 1, np.exp(-(n - l) * 4.2)) * (1 + .12 * np.sin(2 * np.pi * R.uniform(2, 3) * n)); x = (np.sin(ph) + .20 * np.sin(2 * ph + 1) + .07 * np.sin(3 * ph) + .05 * bp(R.normal(0, 1, len(n)), hz(k) * .9, hz(k) * 1.1)) * e * v * (440 / hz(k)) ** .25; i = int(t * SR)
        if i < L: o[:, i:i + len(x)] += pan(x, R.uniform(-.5, .5))[:, :o.shape[1] - i]
    return even(o[:, :L], -26)

# ---------------------------------------------------------------- water and whoever moves in it
rnd = lambda R, d: R.normal(0, 1, len(tt(d)))
def drip(R, f=700): t = tt(.22); return np.sin(2 * np.pi * (f * t + f * 2.6 * t * t)) * np.exp(-t * 24) * np.minimum(t / .003, 1)
def slide(R, d=1.6, lo=300, hi=2600): t = tt(d); return bp(rnd(R, d), lo, hi) * np.sin(np.pi * t / d) ** 1.3 * (.6 + .4 * np.sin(2 * np.pi * 3.1 * t + 1))
def click(R): t = tt(.12); return bp(rnd(R, .12), 900, 6000) * np.exp(-t * 180) + np.sin(2 * np.pi * 190 * t) * np.exp(-t * 60) * .7
def cut(R, d=1.3): t = tt(d); return bp(rnd(R, d), 1800, 7500) * np.sin(np.pi * t / d) ** .8 * (.7 + .3 * np.sin(2 * np.pi * 17 * t))
def thud(R, f=60, d=1.2): t = tt(d); return np.sin(2 * np.pi * f * t * (1 - .15 * t)) * np.exp(-t * 5) + bp(rnd(R, d), 60, 500) * np.exp(-t * 14) * .8
def noises():
    o = np.zeros((2, L + SR * 8)); R = np.random.default_rng(12); n = o.shape[1]; k = np.arange(n) / SR
    def add_(x, t, g, p=0.): i = max(int(t * SR), 0); x = np.asarray(x) / max(np.abs(x).max(), 1e-9); o[:, i:i + len(x)] += pan(x * g, p)[:, :o.shape[1] - i]
    s = lambda i: T[i].start; c = lambda i, *q: T[i].start + T[i].c(*q); w = lambda i, l, x, m=0: T[i].start + T[i].w(l, x, m); K = T['cold']; b = c('cold', 3) - .5
    [add_(slide(R, 1.5, 500, 5200), t, .030, -.7 + 1.2 * t / b) for t in np.arange(.8, c('cold', 2) + .3, 1.05)]; add_(slide(R, 1.7, 500, 6000), K.start + K.e(2) + .5, .075, .6); off = c('cold', 3, 1) + 2.0; add_(click(R), off, .10); add_(click(R), c('cold', 4) - .4, .09)
    for i in range(int(b / .52)): t = .4 + .52 * i + R.uniform(-.03, .03); f = 4300 + 120 * (i % 3); q = tt(.30); add_(np.sin(2 * np.pi * f * q) * (np.sin(2 * np.pi * 27 * q) > 0) * np.sin(np.pi * q / .3), t, .0075, .7 if i % 2 else -.6)                     # crickets
    M = T['mud']; z = M.w(0, 'cut') - .1; add_(cut(R), M.start + z, .035, .1); [add_(drip(R, R.uniform(300, 620)), c('mud', 1) + .5 + .85 * i, .035, -.6 + .2 * i) for i in range(7)]; g = c('mud', 3); [add_(slide(R, .8, 200, 1500), g + .4 + .92 * i, .035, .1 * (-1) ** i) for i in range(5)]
    F = T['knife']; a = F.start + F.c(1) - .2; [add_(click(R), a + 3.4 * (i / 60) ** (1 / 1.7), .012 + .006 * R.random(), R.uniform(-.7, .7)) for i in range(60)]; add_(slide(R, 2.2, 100, 900), a + 3.6, .05)
    A = T['leaf']; b = A.start + A.w(1, 'turned') - .5; add_(slide(R, 2.6, 200, 2200), b, .04); [add_(drip(R, 500 + 90 * i), b + .5 + .28 * i, .02) for i in range(6)]
    S = T['ship']; e = S.start + S.e(7); q = np.clip((k - S.start) / 2, 0, 1) * np.clip((e - k) / 1.5, 0, 1); eng = np.sin(2 * np.pi * 46 * k) * (.5 + .5 * np.sin(2 * np.pi * 3.2 * k)) ** 3 + .3 * bp(R.normal(0, 1, n), 60, 300); o += np.stack([eng, eng]) * q * .010; add_(thud(R, 52, 1.6), S.start + S.w(2, 'wrecked') - .05, .12, -.5); add_(thud(R, 38, 2.2), S.start + S.w(2, 'war') - .1, .10)
    [add_(drip(R, 420 + 130 * i), c('ship', 3 + i), .05, .1) for i in range(4)]; G = T['tags']; [add_(drip(R, 900), c('tags', 1) + 2.2 + .8 * scenes.seed(j, 9), .012, R.uniform(-.5, .5)) for j in range(26)]; y = c('tags', 2, 1)
    [add_(np.sin(2 * np.pi * 1320 * tt(.9)) * np.exp(-tt(.9) * 5), y + 2.86 * i, .016 * .9 ** i, 0) for i in range(int((c('tags', 4) - y) / 2.86) + 1)]; add_(drip(R, 380), c('tags', 4) + .9, .05); add_(thud(R, 70, 1.), c('fewer', 4) - .1, .13, .3); H = T['lives']; [add_(slide(R, 1.6, 200, 2000), H.start + H.c(i) - .1, .025, 0) for i in (2, 3, 4)]
    D = T['dark']; add_(click(R), D.start + D.c(1) + .9, .05); add_(click(R), D.start + D.c(4, 1) - .6, .035)
    # the water itself: always there, low, and at the end nothing else
    wave = np.stack([bp(R.normal(0, 1, n), 90, 700) for _ in range(2)]); wave = wave / rms(wave) * (.6 + .4 * np.sin(2 * np.pi * k / 6.1 + np.array([[0.], [.8]])) * np.sin(2 * np.pi * k / 9.7)); deep = np.stack([bp(R.normal(0, 1, n), 25, 140) for _ in range(2)]); deep /= rms(deep); a0, a1, a2 = D.start, D.start + D.c(1), D.start + D.c(4, 1); lv = np.interp(k, [0, a0, a1, a2 - 2, a2 + 1, DUR], [.30, .34, 1., 1., .45, .35]); o += wave * lv * db(-39) + deep * np.interp(k, [0, a0, a1, a2 - 2, a2 + 1, DUR], [.05, .1, 1., 1., .1, .05]) * db(-34)
    for t in np.sort(R.uniform(a1 + .5, a2, 9)): add_(drip(R, R.uniform(160, 420)), t, .022, R.uniform(-.8, .8))
    return (o + room(o, 1.1, 200, 5000, 3) * .25)[:, :L]
def even(x, dbfs):
    e = np.sqrt((x[:, :x.shape[1] // 2400 * 2400] ** 2).mean(0).reshape(-1, 2400).mean(1)); e = e[e > e.max(initial=0) * .06]; return x * (db(dbfs) / np.sqrt((e ** 2).mean()) if len(e) else 0.)
def duck(v, depth=.85): e = np.sqrt(np.maximum(flt(v ** 2, 2.0, 'low', 1), 0)); e = np.maximum(e, np.roll(e, -int(.12 * SR))); return 1 / (1 + e / .05 * depth)
def limit(x, top=.70):
    from scipy.ndimage import maximum_filter1d, uniform_filter1d
    p = maximum_filter1d(np.abs(x).max(0), 481); return x * uniform_filter1d(np.minimum(1, top / np.maximum(p, 1e-9)), 481)
def master(x, lufs=-16.):
    k = np.arange(L) / SR; x = x * np.minimum(k / .05, 1) * np.clip((DUR - k) / 1.4, 0, 1)
    for _ in range(3):
        sf.write(HERE / 'build/premix.wav', x.T, SR, 'FLOAT'); e = sp.run(['ffmpeg', '-hide_banner', '-i', str(HERE / 'build/premix.wav'), '-af', 'ebur128', '-f', 'null', '-'], capture_output=True).stderr.decode(errors='replace'); I = float(e[e.rindex('Summary:'):].split('I:')[1].split()[0]); x = limit(x * db(lufs - I))
        if abs(lufs - I) < .15: break
    sf.write(HERE / 'build/mix.wav', x.T, SR, 'PCM_24'); (HERE / 'build/premix.wav').unlink(); print(f'mix: {DUR:.1f} s, last correction {lufs - I:+.1f} dB, peak {np.abs(x).max():.2f}')
if __name__ == '__main__':
    music(); v, _ = sf.read(HERE / 'build/voice.wav'); v = np.pad(v, (0, max(L - len(v), 0)))[:L]; v = flt(v, 70, 'high'); v = v / rms(v[np.abs(v) > .01]) * db(-19); hall = room(np.stack([v, v]), .4, 250, 5000, 11)
    with ProcessPoolExecutor(3) as ex: m = sum(ex.map(layer, N.items()))
    m = m + rubbed(); m = m * .92 + room(m, 2.0, 200, 5500, 5) * .32; n = noises(); d = duck(v, .55); x = m * d * db(-2) + n * (.5 + .5 * d) + np.stack([v, v]) + hall * .06
    said = np.abs(v) > .01; q = lambda y: round(20 * np.log10(rms(y)), 1); print('voice', q(v[said]), '| music under it', q((m * d * db(-2))[:, said]), '| noises', q(n)); master(x)
