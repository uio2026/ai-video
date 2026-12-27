"""The sound: two recordings of 1923, a crowd, a pen, and once an orchestra of our own. python score.py -> build/mix.wav, build/notes.npz

CLIPS says which seconds of which recording are heard where. The notes found in the music are kept for the pictures, and so is
the outline of the whole mix, which the film carries along its edge as an optical soundtrack."""
import subprocess as sp
from concurrent.futures import ThreadPoolExecutor
import soundfile as sf
from scipy.signal import butter, fftconvolve, sosfilt, sosfiltfilt
from scratch import *
SR = 48000; S = {s.id: s for s in timeline()['S']}; DUR = timeline()['duration']; L = int((DUR + 1) * SR); NOTE = {n: i for i, n in enumerate('C C# D D# E F F# G G# A A# B'.split())}
hz = lambda n: 440 * 2 ** ((NOTE[n[:-1]] + 12 * int(n[-1]) - 57) / 12); tt = lambda d: np.arange(int(d * SR)) / SR; flt = lambda x, f, k, o=2: sosfilt(butter(o, f, k, fs=SR, output='sos'), x); R = np.random.default_rng(10)
at = lambda k, *c: S[k].start + S[k].c(*c); end = lambda k, l: S[k].start + S[k].e(l); st = lambda k: S[k].start
VN = st('tune') + S['tune'].w(2, 'violins') - .4
#        where it starts, recording, from second, how long, level, fade in, fade out
CLIPS = [(st('title') - .1, 'co1', 827.9, 8.0, 1.1, .3, .2), (st('poem') + .1, 'sw4', 143.0, 8.6, .9, .6, 1.2),
 (st('first') + .1, 'co1', 24.3 - (end('first', 1) + 3.0 - st('first') - .1), end('first', 1) + 3.0 - st('first') - .1, 1.5, .5, .0), (end('first', 1) + 3.0, 'co1', 24.3, st('scherzo') - end('first', 1) - 3.2, 1.0, 0., .3),
 (st('scherzo') + .3, 'co2', 1.2, end('scherzo', 1) - st('scherzo') - .1, 1.0, .1, .5), (end('scherzo', 1) + .5, 'co2', 1.2, 3.75, 1.15, .02, .1), (end('scherzo', 1) + 4.25, 'co2', 26.35, st('slow') - end('scherzo', 1) - 4.3, 1.1, .03, .3),
 (st('slow') + .1, 'sw3', 6.0, S['slow'].dur - .2, 1.3, .8, .5), (st('crash') + .05, 'sw4', 1.35, 7.4, 1.25, 0., .3), (st('no') + .2, 'sw4', 10.0, end('no', 0) - st('no') - .2, .9, .2, .3)]
CLIPS += [(end('no', 0) + .25, 'sw4', 49.2, 4.7, 1.0, .1, .3), (end('no', 1) + .2, 'sw4', 65.6, 3.9, 1.2, .1, .3), (end('no', 2) + .1, 'sw4', 89.0, 3.5, 1.1, .05, .3), (end('no', 3) + .2, 'sw4', 95.6, 3.7, 1.2, .1, .3), (end('no', 4) + .1, 'sw4', 112.2, 4.9, 1.3, .2, .4), (end('no', 5) + .1, 'sw4', 125.6, 4.0, 1.2, .2, .4)]
CLIPS += [(end('tune', 0) + .4, 'sw4', 180.4, at('tune', 2) - end('tune', 0) - .5, 1.9, .1, .4), (at('tune', 2) - .1, 'sw4', 218.2, VN - at('tune', 2) + .2, 1.6, .2, .2), (VN, 'sw4', 254.9, end('tune', 2) - VN, 1.4, .1, .2), (end('tune', 2) - .1, 'sw4', 290.2, 17.0, 1.0, .1, .5)]
CLIPS += [(end('voice', 0) + .3, 'sw4', 371.7, 12.9, 1.25, .1, .5), (st('chorus') + .05, 'sw4', 798.3, 21.0, 1.05, .1, .5), (end('evening', 1) + .55 - (1406.2 - 1391.8), 'sw4', 1391.8, 14.4, .9, 1.5, .05), (st('since') + .1, 'sw4', 594.0, S['since'].dur - .2, 1.5, .8, .8), (st('credit') + .1, 'sw4', 1387.4, 18.75, .95, .5, .05)]
if __name__ == '__main__':
    names = sorted({c[1] for c in CLIPS}); read = lambda n: np.frombuffer(sp.run(['ffmpeg', '-v', 'error', '-i', str(HERE / f'build/rec/{n}.flac'), '-af', 'highpass=f=45,afftdn=nr=9:nf=-34', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, 'f4')
    with ThreadPoolExecutor(5) as ex: rec = dict(zip(names, ex.map(read, names)))
    old = np.zeros(L)
    for t, n, a, d, g, fi, fo in CLIPS:
        x = rec[n][int(a * SR):int((a + d) * SR)].astype('f8'); q = np.abs(rec[n][::50]); x = x / np.sqrt((q[q > np.quantile(q, .5)] ** 2).mean()) * .085 * g; k = np.arange(len(x)) / SR; x *= np.minimum(k / max(fi, .008), 1) * np.clip((len(x) / SR - k) / max(fo, .02), 0, 1); i = int(t * SR); old[i:i + len(x)] += x[:L - i]
    x = np.abs(old); lim = .34; old = np.where(x > .2, np.sign(old) * (.2 + (lim - .2) * np.tanh((x - .2) / (lim - .2))), old); ir = lambda d, k, s_: np.random.default_rng(s_).normal(0, 1, int(d * SR)) * np.exp(-tt(d) * k); hall = np.stack([flt(ir(1.6, 4.6, q), (200, 5200), 'band') for q in (1, 2)]); hall /= np.sqrt((hall ** 2).sum(1, keepdims=True)); music = np.stack([old, old]) * .95 + np.stack([fftconvolve(old, h_)[:L] for h_ in hall]) * .20
    # inside his head: no crackle, all the strings
    clean = np.zeros((2, L)); ODE = [('F#', 1), ('F#', 1), ('G', 1), ('A', 1), ('A', 1), ('G', 1), ('F#', 1), ('E', 1), ('D', 1), ('D', 1), ('E', 1), ('F#', 1)]; ODE = ODE + [('F#', 1.5), ('E', .5), ('E', 2)] + ODE + [('E', 1.5), ('D', .5), ('D', 3)]; t0 = at('inside', 0, 1) - .1; bt = (st('credit') - .5 - t0) / 33
    def bow(f, d, soft, n=6):
        t = tt(d + .25); y = 0
        for _ in range(n): w = 2 * np.pi * np.cumsum(f * (1 + R.normal(0, .0015) + .0032 * np.sin(2 * np.pi * R.uniform(4.8, 5.8) * t + R.random() * 6))) / SR + R.random() * 6; y = y + sum(np.sin(k * w) / k for k in range(1, 15) if f * k < 8000)
        return flt(y, soft, 'low', 1) / n * np.minimum(t / .09, 1) * np.clip((d + .25 - t) / .25, 0, 1)
    def add(y, t, g, pan):
        i = int(t * SR); y = y[:max(L - i, 0)]; a = (pan + 1) * np.pi / 4; clean[0, i:i + len(y)] += y * g * np.cos(a); clean[1, i:i + len(y)] += y * g * np.sin(a)
    p = 0
    for m, d in ODE: grow = .7 + .5 * p / 32; add(bow(hz(m + '4'), d * bt, 2600), t0 + p * bt, .15 * grow, -.35); add(bow(hz(m + '3'), d * bt, 1500), t0 + p * bt, .15 * grow, .3); p > 15.5 and add(bow(hz(m + '5'), d * bt, 3800), t0 + p * bt, .09, -.5); p += d
    for i, (lo, ch) in enumerate([('D2', 'A3'), ('A2', 'C#4'), ('B2', 'B3'), ('A2', 'C#4'), ('D2', 'A3'), ('A2', 'C#4'), ('G2', 'B3'), ('D2', 'A3')]): add(bow(hz(lo), 4 * bt * (1.1 if i == 7 else 1), 700), t0 + i * 4 * bt, .16, .1); add(bow(hz(ch), 4 * bt, 1200), t0 + i * 4 * bt, .07, .5)
    clean = clean + np.stack([fftconvolve(c_, h_)[:L] for c_, h_ in zip(clean, hall)]) * .45; clean *= .085 / np.sqrt((clean[:, int(t0 * SR):int((t0 + 12) * SR)] ** 2).mean()); music_all = music + clean
    # the hall: hands, and voices
    def crowd(d, per=260, g=1.):
        out = np.zeros((2, int(d * SR) + 4000)); N = int(per * d); who = [flt(R.normal(0, 1, 1700), (R.uniform(500, 1100), R.uniform(1500, 3600)), 'band') * np.exp(-tt(1700 / SR)[:1700] * R.uniform(110, 260)) for _ in range(60)]
        for q in R.uniform(0, d, N): w = who[R.integers(60)] * R.uniform(.3, 1); i = int(q * SR); a = R.uniform(0, np.pi / 2); out[0, i:i + 1700] += w * np.cos(a); out[1, i:i + 1700] += w * np.sin(a)
        out = out[:, :int(d * SR)]; t = tt(d); roar = 0
        for _ in range(26): f = R.uniform(150, 420) * (1 + .12 * np.sin(2 * np.pi * R.uniform(.15, .5) * t + R.random() * 6)); w = 2 * np.pi * np.cumsum(f) / SR; roar = roar + sum(np.sin(k * w) * math.exp(-((k * f.mean() - 750) / 420) ** 2) for k in range(1, 7)) * np.clip(np.sin(2 * np.pi * R.uniform(.2, .6) * t + R.random() * 6), 0, 1)
        return (out / out.std() * .8 + flt(roar + R.normal(0, 2.2, len(t)), (250, 2600), 'band') / roar.std() * .45) * g
    fx = np.zeros((2, L)); put = lambda y, t, g=1.: fx.__setitem__((slice(None), slice(int(t * SR), int(t * SR) + y.shape[-1])), fx[:, int(t * SR):int(t * SR) + y.shape[-1]] + (y if y.ndim == 2 else np.stack([y, y]) * .75)[:, :max(L - int(t * SR), 0)] * g)
    h = S['hook']; cut = h.c(1, 1) - .15; a = crowd(cut + .5, 300); k = tt(cut + .5)[:a.shape[1]]; put(a * np.minimum(k / .5, 1) * np.clip((cut + .12 - k) / .12, 0, 1), 0, .16)
    def dull(t, d, g): y = crowd(d, 200); y = np.stack([sosfiltfilt(butter(3, 150, 'low', fs=SR, output='sos'), c_) for c_ in y]); y /= y.std(); k = np.arange(y.shape[1]) / SR; put(y * np.minimum(k / .6, 1) * np.clip((d - k) / .8, 0, 1), t, g)      # what may be left of it for him
    dull(cut + .1, h.c(2) - cut - .4, .016); dull(end('evening', 2) - .3, st('since') - end('evening', 2) - .8, .016); c = st('credit'); a = crowd(DUR - c - 16.2, 320); k = np.arange(a.shape[1]) / SR; put(a * np.minimum(k / .8, 1), c + 16.2 if c + 16.2 < DUR else c, .15)
    def pen(t, n_, g=.05): [put(flt(R.normal(0, 1, int(.075 * SR)), (1800, 7500), 'band') * np.sin(np.pi * tt(.075) / .075) * R.uniform(.5, 1), t + i * .085 + R.uniform(0, .02), g) for i in range(n_)]
    def shout(t, g=.5):      # what he answered: a voice with no words in it
        q = 0
        for d in (.22, .16, .30, .42): x = tt(d); f = R.uniform(105, 165) * (1 + .3 * np.sin(np.pi * x / d)); w = 2 * np.pi * np.cumsum(f) / SR; F = R.choice((420, 560, 700)); y = sum(np.sin(j * w) * (math.exp(-((j * 135 - F) / 130) ** 2) + .5 * math.exp(-((j * 135 - F * 2.3) / 220) ** 2) + .05) for j in range(1, 26)); put(flt(y, 900, 'low') * np.sin(np.pi * x / d) ** .6 * .16, t + q, g); q += d + .05
    import json as _j; EX = {}
    for k_, l_, first, second in (('books', 2, 16, 13), ('voice', 2, 27, 23), ('inside', 1, 17, 20)): t = end(k_, l_) + .35; q1 = t + first * .085 + .35; q2 = q1 + 1.55; EX[k_] = [t - st(k_), q1 - st(k_), q2 - st(k_)]; pen(t, first); shout(q1, .5 if k_ != 'inside' else .28); pen(q2, second)
    (HERE / 'build/talks.json').write_text(_j.dumps(EX)); drum = lambda t, g=.3: put(np.sin(2 * np.pi * np.cumsum(87 * (1 + .25 * np.exp(-tt(.9) * 30))) / SR) * np.exp(-tt(.9) * 5) * np.minimum(tt(.9) / .002, 1), t, g)
    [put(flt(R.normal(0, 1, int(.35 * SR)), (900, 5000), 'band') * np.sin(np.pi * tt(.35) / .35) ** 2, t, .05) for t in (2.1, st('books') + .2, end('books', 2) + .1, st('evening') + .2)]; drum(at('scherzo', 0) + S['scherzo'].w(0, 'drum') - S['scherzo'].c(0) + .55, .28)
    # the notes, for the pictures
    m = music_all.mean(0); y = sosfilt(butter(6, 7000, fs=SR, output='sos'), m)[::3]; sr = SR // 3; F = round(DUR * FPS); N = 6144; w = np.hanning(N); yp = np.pad(y, (N // 2, N + sr)); f = np.arange(N // 2 + 1) * sr / N; md = 69 + 12 * np.log2(np.maximum(f, 1) / 440); K = np.arange(38, 90); idx = [np.where(abs(md - k) < max(.5, .55 * sr / N / (2 ** ((k - 69) / 12) * 440) * 17.3))[0] for k in K]; C_ = np.zeros((F, len(K)), 'f4')
    for i in range(F): z = np.abs(np.fft.rfft(yp[int(i * sr / FPS):int(i * sr / FPS) + N] * w)); C_[i] = [z[q].max() for q in idx]
    pk = C_ > np.maximum(np.pad(C_, ((0, 0), (1, 0)))[:, :-1], np.pad(C_, ((0, 0), (0, 1)))[:, 1:]) * .98; loc = np.maximum.accumulate(C_.max(1)[::-1])[::-1] * 0 + np.array([C_[max(i - 25, 0):i + 26].max() for i in range(F)]); on = pk & (C_ > .20 * loc[:, None]) & (C_ > .012 * C_.max()); ev = []
    for k in range(len(K)):
        i = 0
        while i < F:
            if on[i, k]:
                j = i
                while j < F and (on[j, k] or on[min(j + 1, F - 1), k] or on[min(j + 2, F - 1), k]): j += 1
                j - i >= 2 and ev.append((i / FPS, j / FPS, K[k], C_[i:j, k].max() / C_.max())); i = j
            i += 1
    lv = np.sqrt(np.array([(m[int(i * SR / FPS):int((i + 1) * SR / FPS) + 1] ** 2).mean() for i in range(F)])); lv /= np.quantile(lv, .995); hit = np.clip(np.diff(lv, prepend=0), 0, None)
    v, _ = sf.read(HERE / 'build/voice.wav'); v = np.pad(v, (0, max(L - len(v), 0)))[:L]; v = flt(v, 85, 'high'); say = np.abs(v) > .01; v = v / np.sqrt((v[say] ** 2).mean()) * .115; rms = lambda x: np.sqrt((x ** 2).mean()); e = np.sqrt(np.maximum(sosfiltfilt(butter(1, 1.1, fs=SR, output='sos'), v ** 2), 0)); duck = 1 / (1 + (e / .05) * 1.7)
    x = music_all * 1.25 * duck + fx * (.35 + .65 * duck) + v * .98; k = np.arange(L) / SR; x = x * np.minimum(k / .1, 1) * np.clip((DUR - k) / 1.6, 0, 1); x = x[:, :round(DUR * FPS) * SR // FPS]; sf.write(HERE / 'build/premix.wav', x.T, SR, 'FLOAT')
    s = sp.run(['ffmpeg', '-hide_banner', '-i', str(HERE / 'build/premix.wav'), '-af', 'ebur128', '-f', 'null', '-'], capture_output=True).stderr.decode(); I = float(s[s.rindex('Summary:'):].split('I:')[1].split()[0]); g = 10 ** ((-16 - I) / 20); y = x * g; y = np.where(np.abs(y) > .55, np.sign(y) * (.55 + .17 * np.tanh((np.abs(y) - .55) / .17)), y); sf.write(HERE / 'build/mix.wav', y.T, SR, 'PCM_24')
    q = np.abs(y).max(0); q = q[:len(q) // 80 * 80].reshape(-1, 80).max(1); np.savez(HERE / 'build/notes.npz', ev=np.array(sorted(ev)), lv=lv, hit=hit, chroma=np.stack([C_[:, (K % 12) == c_].max(1) if ((K % 12) == c_).any() else np.zeros(F) for c_ in range(12)], 1) / C_.max(), track=q.astype('f4'))
    db = lambda x: round(20 * np.log10(rms(x) + 1e-9), 1); free = ~(e > .004)[:music_all.shape[1]]; print('loudness before', I, '| voice', db(v[say] * g), '| music under the voice', db((music_all * duck)[:, say] * g), '| music alone', db(music_all[:, free] * g), '| effects', db(fx * g), '| peak', round(np.abs(y).max(), 3), '| notes', len(ev)); print({k: [round(q, 1) for q in v_] for k, v_ in EX.items()})
