"""The sound: a small piece for vibraphone and low clarinet that the slime plays by itself.

Its pulse is the beat. How many notes of the pattern are played depends on how many tubes are alive in the part of the plate that one sees: the more it spreads,
the busier it gets, and every tube that withers takes something away. Each knot of the mesh that is reached makes one very small wet sound.
The praise has a harp. When the narrator takes the praise back, the harp has to go.
"""
import subprocess as sp
from concurrent.futures import ProcessPoolExecutor
import numpy as np, soundfile as sf
from band import *
from look import timeline, grown, food, MX, TOWN, EXIT, ENTRY, AFTER
TL = timeline(); T = TL['by']; DUR = TL['duration']; L = int(round(DUR * SR)); N = {}; STEP = 2.6 / 8          # eight steps for each pulse of the slime
def put(layer, t, k, v, l):
    if 0 <= t < DUR: N.setdefault(layer, []).append((float(t), int(k), int(np.clip(v, 1, 127)), float(l)))
def alive():
    """How much of the slime is there in each part of the plate: the length of all tubes that carry something, for each stored moment."""
    g = grown(); D = (g['D'] / 65535.) ** 4 * 1.4; x = g['P'][g['E'][:, 0], 0]; Z = dict(open=x < MX - .2, maze=(x > MX - .2) & (x < MX + 9.2), fork=(x > MX + 9.2) & (x < 29), map=x > 31.5); return g['t'], {k: ((D[:, m] > .008) * g['L'][m]).sum(1) for k, m in Z.items()}
WHERE = {'cold': 'open', 'title': 'open', 'what': 'open', 'maze': 'maze', 'how': 'fork', 'tokyo': 'map', 'rail': 'map', 'not': 'map', 'cut': 'map'}
#            bass            the notes of the pattern, from low to high
C = dict(Dm=(38, (62, 65, 69, 72, 76, 77)), G=(43, (59, 62, 67, 69, 74, 79)), F=(41, (60, 65, 67, 69, 76, 77)), Am=(45, (60, 64, 67, 69, 72, 79)), Bb=(34, (62, 65, 69, 70, 76, 77)), C=(36, (60, 64, 67, 74, 76, 79)), Em=(40, (59, 64, 67, 71, 74, 76)))
PLAN = {'cold': ('Dm', 'F'), 'title': ('G', 'C'), 'what': ('Dm', 'F', 'Am', 'G'), 'maze': ('Dm', 'G', 'Bb', 'C'), 'how': ('F', 'Em', 'Dm', 'C'), 'tokyo': ('Bb', 'C', 'Dm', 'F'), 'rail': ('F', 'C', 'Bb', 'G'), 'not': ('Dm', 'Am', 'Bb', 'F'), 'cut': ('Dm', 'G', 'Bb', 'F')}
SHAPE_ = (0, 3, 1, 4, 2, 5, 3, 1, 4, 0, 2, 5, 1, 3, 5, 2)
def harp(t, notes, v=1.): [put('harp', t + .065 * i, k, (52 + 4 * i) * v, 2.2) for i, k in enumerate(notes)]
def music():
    s = lambda i: T[i].start; c = lambda i, *k: T[i].start + T[i].c(*k); e = lambda i, k: T[i].start + T[i].e(k); tt_, Z = alive(); R = np.random.default_rng(2); hush = [(e('maze', 5) + .1, e('maze', 6) + .5), (e('rail', 3), e('rail', 4) + .9), (food()['cut'] - .9, c('cut', 2) - .2), (c('cut', 5) - .3, DUR)]
    rank = {k: R.permutation(16) for k in T}; top = {k: max(Z[z].max(), 1e-6) for k, z in WHERE.items()}
    for k in range(int(DUR / STEP)):
        t = k * STEP; sh = next((x for x in TL['S'] if x.start <= t < x.end), TL['S'][-1]); z = Z[WHERE[sh.id]]; d = float(np.interp(t, tt_, z)) / top[sh.id]; plan = PLAN[sh.id]; ch = C[plan[int((t - sh.start) / (STEP * 16)) % len(plan)]]; quiet = any(a < t < b for a, b in hush); u = (t - sh.start) / sh.dur
        if not quiet and rank[sh.id][k % 16] < 1.6 + 12.5 * d ** .75: put('vibes', t, ch[1][SHAPE_[k % 16]], 44 + 12 * (k % 8 == 0) + 5 * d, 1.5)
        if not quiet and d > .62 and k % 2 == 1 and rank[sh.id][(k + 5) % 16] < 9: put('marimba', t, ch[1][SHAPE_[(k * 3 + 2) % 16]] - 12, 34, .3)
        if k % 8 == 0 and not (quiet and t < DUR - 20): put('clarinet', t, ch[0] + 12 if ch[0] < 40 else ch[0], 50, STEP * 3.7); put('clarinet', t + STEP * 4, (ch[0] + 12 if ch[0] < 40 else ch[0]) + 7, 42, STEP * 3.6)
        if k % 32 == 0 and not quiet: [put('strings', t, x, 34, STEP * 33) for x in ch[1][:3]]
    # praise, and what becomes of it
    UP = (60, 64, 67, 72, 76, 79, 84, 88); a = c('maze', 5) + .1; harp(a, UP); [put('strings', a + .5, k, 58, e('maze', 5) - a + .2) for k in (60, 64, 67, 72)]; b = c('maze', 6) + .05; put('pizz', b, 43, 74, .4); put('pizz', b + .34, 36, 78, .6)
    a = c('rail', 3, 1) + .1; harp(a, [k + 2 for k in UP], 1.08); [put('strings', a + .5, k + 2, 62, e('rail', 3) - a - .1) for k in (60, 64, 67, 72)]; b = c('rail', 4) + .02; put('pizz', b, 38, 86, .7)
    # the light goes down, and it could be the sky
    a, b = c('not', 3) - .6, T['not'].end; [put('strings', a, k, 46, b - a) for k in (58, 65, 69, 76)]; [put('celesta', a + .9 + .52 * i, k, 40, 1.6) for i, k in enumerate((81, 76, 84, 77, 88, 81, 89, 84, 76, 88, 93, 84)) if a + .9 + .52 * i < b - .5]
    # nobody takes it back the last time
    a = c('cut', 5) + .15; harp(a, [k + 5 for k in UP], .9); m = c('cut', 6) - .1; [put('strings', a + .5, k, 48, m - a + .3) for k in (65, 69, 72, 77)]; [put('strings', m + .6, k, 44, DUR - m - 1.6) for k in (53, 60, 65, 69, 76)]; put('clarinet', m + .6, 41, 54, DUR - m - 1.8); [put('vibes', m + 1.4 + .65 * i, k, 40 - 2 * i, 3.) for i, k in enumerate((77, 76, 72, 69, 65, 72, 77))]
PROG = dict(vibes=(11, .15, -24), marimba=(12, -.25, -31), clarinet=(71, -.1, -26), strings=(48, 0, -33), harp=(46, .2, -24), pizz=(45, -.1, -25), celesta=(8, .3, -31))
def layer(a):
    nm, notes = a; prog, p, lv = PROG[nm]; x = play((prog, notes, DUR)); g = np.array([[np.cos((p + 1) * np.pi / 4)], [np.sin((p + 1) * np.pi / 4)]]) * 1.414; x = x * g
    if nm == 'clarinet': x = np.stack([flt(y, 1300, 'low', 1) for y in x])                               # as far down as a clarinet can sound like a bass clarinet
    return even(x, lv)

# ---------------------------------------------------------------- wet things
rnd = lambda R, d: R.normal(0, 1, len(tt(d)))
def drop(R): d = .05; t = tt(d); f = R.uniform(700, 1500); return np.sin(2 * np.pi * (f * t - f * .35 * t * t / d)) * np.exp(-t * 95) + .25 * bp(rnd(R, d), 1200, 5000) * np.exp(-t * 200)
def flake(R): t = tt(.12); return bp(rnd(R, .12), 900, 5200) * np.exp(-t * 75) + .7 * np.sin(2 * np.pi * 210 * t) * np.exp(-t * 60)
def noises():
    g = grown(); n = L + SR * 3; o = np.zeros((2, n)); R = np.random.default_rng(6); k = np.arange(n) / SR; f = food(); s = lambda i: T[i].start; c = lambda i, *q: T[i].start + T[i].c(*q); e = lambda i, q: T[i].start + T[i].e(q)
    def add_(x, t, gain, p=0.): i = max(int(t * SR), 0); x = np.asarray(x) / max(np.abs(x).max(), 1e-9); y = pan(x * gain, float(np.clip(p, -.9, .9)))[:, :n - i]; o[:, i:i + y.shape[1]] += y
    # growing: one very small sound for each knot of the mesh that it reaches
    KIND = 9; hits = np.zeros((KIND, 2, n), 'f4'); b = g['born']; ok = np.isfinite(b) & (b < DUR); t = b[ok] + R.uniform(0, .10, int(ok.sum())); x = g['P'][ok, 0]; mid = np.interp(t, [q.start for q in TL['S']], [3.5, 8.5, 10., 18.5, 26., 39.7, 39.7, 39.7, 39.7]); p = (np.clip((x - mid) / 9, -1, 1) + 1) * np.pi / 4; q = R.integers(0, KIND, len(t)); i = (t * SR).astype(int); v = R.uniform(.3, 1.2, len(t)); np.add.at(hits, (q, 0, i), np.cos(p) * v); np.add.at(hits, (q, 1, i), np.sin(p) * v); w = np.zeros((2, n))
    for j in range(KIND): h = drop(R); w += np.stack([fftconvolve(hits[j, a], h)[:n] for a in range(2)])
    lev = np.sqrt(np.maximum(flt((w ** 2).sum(0), 6, 'low', 1), 0)); o += w / np.maximum(1, lev / .5) ** .7 * .030
    # the stream inside, near by: one way, then back
    near = np.zeros(n); a, b = s('how') + 1., c('how', 2) + 1.; near += np.clip((k - a) / 1.5, 0, 1) * np.clip((b - k) / 2., 0, 1); a, b = c('how', 3), T['how'].end; near += .45 * np.clip((k - a) / 1.5, 0, 1) * np.clip((b - k) / 1.5, 0, 1); vel = np.cos(2 * np.pi * k / 9.); st = bp(R.normal(0, 1, n), 160, 720); st /= rms(st); o += np.stack([st * np.clip(vel, 0, 1), st * np.clip(-vel, 0, 1)]) * near * np.abs(vel) * db(-31); beat = np.clip(np.sin(2 * np.pi * k / 2.6), 0, 1) ** 3; lowp = np.sin(2 * np.pi * 52 * k); o += lowp * beat * near * db(-27)
    for q_, t0 in ((ENTRY, f['both'] - .03), (EXIT, f['both'] + .27), (AFTER, f['after'] + .47)): add_(flake(R), t0, .16, (q_[0] - 18.5) / 9)
    # the railway: a lamp is switched on, and somewhere a train goes over the joints of its rails
    a = c('rail', 0) - .1; add_(bp(rnd(R, .12), 900, 6000) * np.exp(-tt(.12) * 120) + .6 * np.sin(2 * np.pi * 180 * tt(.12)) * np.exp(-tt(.12) * 60), a, .13)
    for j in range(7):
        for dt in (0., .17): x = bp(rnd(R, .16), 90, 700) * np.exp(-tt(.16) * 38) + .5 * np.sin(2 * np.pi * 88 * tt(.16)) * np.exp(-tt(.16) * 30); add_(x, a + .5 + .62 * j + dt, .085 * (1 - j / 9), -.5 + .16 * j)
    b = c('rail', 4) - .05; add_(bp(rnd(R, .12), 900, 6000) * np.exp(-tt(.12) * 120) + .6 * np.sin(2 * np.pi * 150 * tt(.12)) * np.exp(-tt(.12) * 60), b, .13)
    # one cut
    a = f['cut']; d = .62; t = tt(d); add_(bp(rnd(R, d), 3800, 9500) * np.sin(np.pi * t / d) ** 2 + .10 * np.sin(2 * np.pi * 4300 * t) * np.sin(np.pi * t / d) ** 2, a - .62, .055, .2); d = .22; t = tt(d); add_(bp(rnd(R, d), 300, 2600) * np.exp(-t * 26) * (1 + .8 * np.sin(2 * np.pi * 47 * t)), a - .02, .13)
    air = np.stack([bp(R.normal(0, 1, n), 80, 450) for _ in range(2)]); o += air / rms(air) * db(-57); return (o + room(o, .5, 250, 6000, 3) * .18)[:, :L]
def even(x, dbfs):
    e = np.sqrt((x[:, :x.shape[1] // 2400 * 2400] ** 2).mean(0).reshape(-1, 2400).mean(1)); e = e[e > e.max(initial=0) * .06]; return x * (db(dbfs) / np.sqrt((e ** 2).mean()) if len(e) else 0.)
def duck(v, depth=.85): e = np.sqrt(np.maximum(flt(v ** 2, 2.0, 'low', 1), 0)); e = np.maximum(e, np.roll(e, -int(.12 * SR))); return 1 / (1 + e / .05 * depth)
def limit(x, top=.70):
    from scipy.ndimage import maximum_filter1d, uniform_filter1d
    p = maximum_filter1d(np.abs(x).max(0), 481); return x * uniform_filter1d(np.minimum(1, top / np.maximum(p, 1e-9)), 481)
def master(x, lufs=-16.):
    k = np.arange(L) / SR; x = x * np.minimum(k / .05, 1) * np.clip((DUR - k) / .25, 0, 1)
    for _ in range(3):
        sf.write(HERE / 'build/premix.wav', x.T, SR, 'FLOAT'); e = sp.run(['ffmpeg', '-hide_banner', '-i', str(HERE / 'build/premix.wav'), '-af', 'ebur128', '-f', 'null', '-'], capture_output=True).stderr.decode(errors='replace'); I = float(e[e.rindex('Summary:'):].split('I:')[1].split()[0]); x = limit(x * db(lufs - I))
        if abs(lufs - I) < .15: break
    sf.write(HERE / 'build/mix.wav', x.T, SR, 'PCM_24'); (HERE / 'build/premix.wav').unlink(); print(f'mix: {DUR:.1f} s, last correction {lufs - I:+.1f} dB, peak {np.abs(x).max():.2f}')
if __name__ == '__main__':
    music(); v, _ = sf.read(HERE / 'build/voice.wav'); v = np.pad(v, (0, max(L - len(v), 0)))[:L]; v = flt(v, 65, 'high'); v = v / rms(v[np.abs(v) > .01]) * db(-19); hall = room(np.stack([v, v]), .4, 250, 5000, 11)
    with ProcessPoolExecutor(3) as ex: j = ex.map(layer, N.items()); n = noises(); m = sum(j)
    m = m * .95 + room(m, 1.6, 200, 5200, 5) * .30; d = duck(v, .65); x = m * d * db(-3.5) + n * (.55 + .45 * d) + np.stack([v, v]) + hall * .06
    said = np.abs(v) > .01; q = lambda y: round(20 * np.log10(rms(y)), 1); print('voice', q(v[said]), '| music under it', q((m * d * db(-3.5))[:, said]), '| noises', q(n)); master(x)
