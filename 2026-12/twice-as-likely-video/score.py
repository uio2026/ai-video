"""The sound: rice on enamel, a fist on the table, and a dry marimba that plays one note for each grain that turns red.

The noises come from the pictures: every hop of every grain is known, so each landing ticks where it happens. The newspaper has a fanfare of its own.
"""
import subprocess as sp
from concurrent.futures import ProcessPoolExecutor
import numpy as np, soundfile as sf
from band import *
from look import timeline, landings, states
import scenes
TL = timeline(); T = TL['by']; DUR = TL['duration']; L = int(round(DUR * SR)); N = {}
def put(layer, t, k, v, l):
    if 0 <= t < DUR: N.setdefault(layer, []).append((float(t), int(k), int(np.clip(v, 1, 127)), float(l)))
def heard():
    """What happens in each shot, in seconds of the film: asked from the scenes themselves."""
    out = []
    for s in TL['S']:
        scenes.HEARD.clear()
        for t in np.linspace(0, s.dur - .02, 40): scenes.SCENES[s.id](s, float(t))
        out += [(s.id, s.start, *e) for e in sorted(scenes.HEARD, key=str)]
    return out
C = dict(G=(43, 55, 59, 62), Em=(40, 52, 55, 59), C=(36, 52, 55, 60), D=(38, 54, 57, 60), Am=(45, 52, 57, 60), Bm=(47, 54, 59, 62), B7=(35, 51, 57, 59), F=(41, 53, 57, 60))
def groove(a, b, names, v=1., beat=.46, lead=True):
    """Walking bass and a marimba that says everything twice: once, and once an octave higher."""
    n = max(int((b - a) / beat), 1); per = max(n / len(names), 1)
    for i in range(n):
        k = C[names[min(int(i / per), len(names) - 1)]]; t = a + i * beat
        put('bass', t, k[0] if i % 4 == 0 else k[0] + (7, 12, 7)[i % 4 - 1] if i % 2 == 0 else k[0] + 12, (66 if i % 4 == 0 else 46) * v, beat * .8) if i % 2 == 0 or i % 8 == 7 else None
        if lead and i % 8 in (1, 2, 3): put('marimba', t, k[1 + (i % 8 - 1) % 3] + 12, 44 * v, .3); put('marimba', t + 2 * beat, k[1 + (i % 8 - 1) % 3] + 24, 36 * v, .3)
        if i % 2 == 1: put('pizz', t, k[2], 34 * v, .2); put('pizz', t, k[3], 32 * v, .2)
def pad(t, keys, l, v=1., who='cello'): [put(who, t, k, 46 * v, l) for k in keys]
def fanfare(t, v=1.):
    """The evening news."""
    for d, ks in ((0, (55, 59, 62)), (.13, (55, 59, 62)), (.26, (55, 59, 62)), (.42, (60, 64, 67)), (.80, (62, 66, 69, 74))): [put('brass', t + d, k, 78 * v, .11 if d < .4 else .30 if d < .8 else .9) for k in ks]
    [put('timpani', t + d, k, 80 * v, .5) for d, k in ((0, 43), (.42, 48), (.80, 38))]
def music():
    s = lambda i: T[i].start; c = lambda i, *k: T[i].start + T[i].c(*k); e = lambda i, k: T[i].start + T[i].e(k); w = lambda i, l, x, n=0: T[i].start + T[i].w(l, x, n); z = lambda i: T[i].end
    fanfare(.12); groove(c('cold', 2) + .2, c('cold', 3) - .3, ('G', 'Em', 'C', 'D'), .6, lead=False); pad(e('cold', 3) + .2, (43, 55), 4.2, .8); [put('marimba', e('cold', 3) + .5 + .46 * i, (67, 71, 74, 71)[i % 4], 26 + 3 * i, .3) for i in range(8)]
    groove(s('title') + .3, z('title') + .2, ('G', 'C', 'Em', 'D'), 1.25, .40); groove(c('pill', 0) + .2, c('pill', 1) - .6, ('Em', 'Am', 'C', 'B7'), .62); pad(c('pill', 1) - .2, (40, 52), 8., .7); groove(c('pill', 2) + .1, c('pill', 3) - .4, ('Em', 'C', 'Am', 'D'), .55, lead=False); pad(c('pill', 3) - .1, (40, 47), 6., .8)
    a, b = s('cost') + .5, z('cost') - .2; q = (b - a) / 5; [pad(a + i * q, ks, q * 1.04, .72) for i, ks in enumerate(((40, 47), (36, 48), (45, 52), (42, 51), (40, 47)))]; [put('vibes', a + i * q + j * q / 3, k, 27, 5.) for i, ks in enumerate(((71, 67, 64), (72, 67, 64), (69, 64, 60), (69, 66, 63), (71, 67, 64))) for j, k in enumerate(ks)]
    fanfare(w('names', 0, 'shouting') + .55, .55); groove(c('names', 1) - .2, c('names', 2) - .3, ('G', 'Em', 'Am', 'D'), .55); fanfare(c('names', 2, 1) + .15, .5); pad(c('names', 3) + .2, (42, 45), 6., .6); groove(c('names', 5) - .2, z('names') - .2, ('C', 'G', 'Am', 'Em', 'F', 'D'), .5, lead=False)
    groove(s('sausage') + .2, c('sausage', 1) - .35, ('G', 'D'), .9); fanfare(c('sausage', 1) - .25); groove(c('sausage', 4) - .2, z('sausage'), ('G', 'Em', 'C', 'D', 'G'), .52, lead=False); [put('marimba', c('sausage', 5, 1) + 1.0 + .115 * i, 67 + (0, 2, 4, 7, 9, 12, 14, 16)[i % 8], 40, .15) for i in range(8)]
    fanfare(c('lottery', 0) - .3); groove(c('lottery', 2) - .1, z('lottery') - .3, ('C', 'F', 'C', 'G'), .8, .42); fanfare(c('smoke', 0) - .3); pad(c('smoke', 2) - .3, (40, 47), c('smoke', 3) - c('smoke', 2), .7); a = c('smoke', 3); pad(a, (36, 43), 5.6, .8); pad(a + 5.4, (35, 42), 5., .8); pad(c('smoke', 5), (40, 47, 55), 7.5, .8)
    groove(s('sieve') + .3, c('sieve', 2) - .3, ('Em', 'C', 'Am', 'B7'), .6); a = e('sieve', 2) + .1; [put('marimba', a + .46 * i, 64 + 12 * (i % 2), 30, .2) for i in range(8)]; pad(c('sieve', 3), (45, 52), 8., .6); g = e('sieve', 4) + .5; [put('pizz', g + .21 * i, (52, 59, 64, 59)[i % 4] + (i // 8) * 2, 34 + i, .15) for i in range(20)]; pad(c('sieve', 5), (43, 50), 7., .7); groove(c('sieve', 6), c('sieve', 8) - .2, ('G', 'Em', 'C', 'D', 'G'), .5); pad(c('sieve', 8), (45, 52), 5., .6); pad(c('sieve', 8, 1) - .1, (40, 47), 5.6, .8)
    groove(s('keep') + .4, c('keep', 2) - .3, ('G', 'Em', 'C', 'Am', 'F', 'D'), .55); a = c('keep', 2); pad(a, (36, 48, 55), 5., .9); pad(a + 4.9, (43, 50, 59), z('keep') - a - 4.4, .9); put('vibes', w('keep', 2, 'hundred'), 79, 40, 6.)
    fanfare(c('end', 0) - .35); groove(c('end', 2), e('end', 2), ('G', 'C', 'Em', 'D'), .7, .42); g = e('end', 3) + .15; fanfare(g, .75)
    for sh, t0, kind, *q in EV:
        if kind == 'red':
            cnt, t, each, x = q; sc = (0, 2, 4, 7, 9); quiet = max(.42, 1 - cnt / 120)
            for i in range(cnt): j = i % 20; put('marimba', t0 + t + .40 + i * each, (67 if cnt < 60 else 55) + sc[j % 5] + 12 * (j // 5), (78 if cnt < 3 else 58) * quiet, .5)
PROG = dict(marimba=(12, .18, -23), bass=(32, -.05, -25), pizz=(45, -.3, -31), cello=(42, -.15, -27), vibes=(11, .25, -30), brass=(61, .05, -21), timpani=(47, -.1, -25))
def layer(a):
    nm, notes = a; prog, p, lv = PROG[nm]; x = play((prog, notes, DUR)); g = np.array([[np.cos((p + 1) * np.pi / 4)], [np.sin((p + 1) * np.pi / 4)]]) * 1.414; return even(x * g, lv)

# ---------------------------------------------------------------- rice
rnd = lambda R, d: R.normal(0, 1, len(tt(d)))
def tick(R): t = tt(.045); f = R.uniform(3200, 6800); return (np.sin(2 * np.pi * f * t) * np.exp(-t * 330) + .6 * np.sin(2 * np.pi * f * 1.71 * t) * np.exp(-t * 480) + .5 * bp(rnd(R, .045), 2500, 11000) * np.exp(-t * 600) + .20 * np.sin(2 * np.pi * R.uniform(700, 1100) * t) * np.exp(-t * 190))
def fist(R): t = tt(.7); return np.sin(2 * np.pi * (62 + 40 * np.exp(-t * 38)) * t) * np.exp(-t * 9) + .5 * bp(rnd(R, .7), 120, 900) * np.exp(-t * 34) + .22 * np.sin(2 * np.pi * 311 * t) * np.exp(-t * 13) + .12 * np.sin(2 * np.pi * 743 * t) * np.exp(-t * 11)
def noises():
    o = np.zeros((2, L + SR * 3)); R = np.random.default_rng(6); n = o.shape[1]; k = np.arange(n) / SR; KIND = 7; hits = np.zeros((KIND, 2, n)); cnt = 0
    def drop(t, x, g):
        nonlocal cnt; t = np.asarray(t); i = (t * SR).astype(int); m = (i >= 0) & (i < n); p = (np.clip(np.broadcast_to(x, t.shape) / 46, -1, 1) + 1) * np.pi / 4; q = R.integers(0, KIND, t.shape); g = np.broadcast_to(g, t.shape) * R.uniform(.4, 1.2, t.shape); cnt += int(m.sum()); np.add.at(hits, (q[m], 0, i[m]), (np.cos(p) * g)[m]); np.add.at(hits, (q[m], 1, i[m]), (np.sin(p) * g)[m])
    def add_(x, t, g, p=0.): i = max(int(t * SR), 0); x = np.asarray(x) / max(np.abs(x).max(), 1e-9); y = pan(x * g, p)[:, :n - i]; o[:, i:i + y.shape[1]] += y
    ends = {}
    for sh, t0, kind, *q in EV:
        if kind == 'way':
            a, b, t, opt = q
            if (a == b and not opt) or t > T[sh].dur: continue
            e, x, v = landings(a, b, **dict(opt)); u = t0 + t + e; stop = min([t0 + r[2] for r_ in EV if r_[0] == sh and r_[2] == 'way' for r in [r_[3:]] if r[2] > t + .01] + [T[sh].end]); drop(np.where(u < stop, u, -1), x, v * .035)
        elif kind == 'knock': add_(fist(R), t0 + q[0], .34)
        elif kind == 'red' and q[0] < 100: drop(t0 + q[1] + .42 + np.arange(q[0]) * q[2], q[3], .10)
    S = T['sieve']; lift, go = S.start + S.c(4) + .2, S.start + S.e(4) + .6; from look import SEED; f = go + .25 + 3. * SEED[1000:1902] ** 1.2 + .17; drop(f, R.uniform(-10, 10, 902), .055); drop(f + .14, R.uniform(-10, 10, 902), .025); sw = np.zeros(n); m = (k > go) & (k < go + 3.8); sw[m] = (.35 + .65 * np.abs(np.sin((k[m] - S.start) * 15.))) * np.clip((k[m] - go) / .2, 0, 1) * np.clip((go + 3.8 - k[m]) / .4, 0, 1); o += np.stack([bp(R.normal(0, 1, n), 1800, 7500) for _ in range(2)]) * sw * .016
    off = S.start + S.c(5) + .5; add_(fist(R), off, .10, .3); print(cnt, 'grains land')
    for i in range(KIND): h = tick(R); o += np.stack([fftconvolve(hits[i, j], h)[:n] for j in range(2)])
    q = np.sqrt(np.maximum(flt((o ** 2).sum(0), 12, 'low', 1), 0)); o = o / np.maximum(1, q / .055) ** .6          # seven thousand at once are not seven thousand times as loud
    air = np.stack([bp(R.normal(0, 1, n), 80, 450) for _ in range(2)]); o += air / rms(air) * db(-57); return (o + room(o, .45, 300, 7000, 3) * .16)[:, :L]
EV = heard()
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
    m = m * .95 + room(m, .9, 200, 5500, 5) * .20; d = duck(v, .65); x = m * d * db(-1.5) + n * (.55 + .45 * d) + np.stack([v, v]) + hall * .06
    said = np.abs(v) > .01; q = lambda y: round(20 * np.log10(rms(y)), 1); print('voice', q(v[said]), '| music under it', q((m * d * db(-1.5))[:, said]), '| noises', q(n)); master(x)
