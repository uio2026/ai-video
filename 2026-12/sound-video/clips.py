"""Every sound that the film demonstrates: python clips.py [name ...] -> build/clips/NAME.wav

Nothing here is a sound effect that only pretends. The tinfoil, the horn, the tape and the telephone are filters, noise and an unsteady speed
applied to the narrator or to the band; the note that lies is really sampled too seldom; the MP3 is really an MP3, and what was thrown away is
the one subtracted from the other; the singing computer is the narrator's own throat, measured as a row of tubes, with a buzzer at the end.
"""
import json, os, subprocess as sp, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np, soundfile as sf
from band import *
from music import band, STYLE
from script import EXTRA
C = HERE / 'build/clips'; REC = HERE / 'build/rec'
def say(k):
    """One of the extra sentences, at 48 kHz, with its words."""
    from voice import times, doubled
    x, sr, d = times(EXTRA[k]); return level(doubled(x, sr), -20), d['words']
def cut(x, a, b, i=.05, o=.15): return fade(x[..., int(a * SR):int(b * SR)], i, o)
def rec(f, a, b, lo=120, hi=5000, dbfs=-20, **k): return level(cut(flt(flt(load(REC / f), lo, 'high'), hi), a, b, **k), dbfs)
def mono(x): return x.mean(0)
def quiet(d): return np.zeros(int(d * SR))

# ---------------------------------------------------------------- recordings
def clair(): return rec('clair-2009.ogg', 0, 9.6, 90, 3000, -21, i=.3, o=.8)
def clair2008(): return rec('clair-2008.ogg', 0, 6.4, 150, 4000, -21, i=.2, o=.5)
def clair2009(): return rec('clair-2009.ogg', 0, 12.0, 90, 3000, -21, i=.3, o=1.0)
def edison1(): return rec('edison-ad.flac', 2.75, 10.95, 150, 4800, -19, i=.1, o=.12)
def edison2(): return rec('edison-ad.flac', 106.35, 111.9, 150, 4800, -19, i=.08, o=.12)
def johnson(): return rec('johnson-1903.mp3', *LAUGH, 150, 4800, -20, i=.15, o=.5)
def caruso(): return rec('caruso.opus', *TENOR, 120, 4800, -20, i=.4, o=.9)
LAUGH, TENOR = (35.0, 41.2), (103.4, 110.4)

# ---------------------------------------------------------------- waves
SWEEP = (120., 45000., 9.0)
def climb(f0, f1, d, stop=None):
    """A note that climbs evenly for the ear, and its phase; silent above stop."""
    t = tt(d); f = f0 * (f1 / f0) ** (t / d); return f, np.sin(2 * np.pi * np.cumsum(f) / SR) * (np.clip((stop - f) / (stop * .06), 0, 1) if stop else 1)
def sweep():
    f, x = climb(*SWEEP, 20500.); g = np.interp(np.log2(f), np.log2([120, 400, 2000, 3500, 6000, 12000, 20000]), [1., .7, .34, .24, .32, .5, .5]); return fade(x * g * .22, .2, .05)
def hold1(): return quiet(2.3)
def hold2(): return quiet(2.6)
def hold3(): return quiet(5.2)
band1, band2, band3 = hold1, hold2, hold3      # the band itself plays through from here on: see score.py
def stem(k): return mono(band('trio', 75., 3, only=(k,)))

# ---------------------------------------------------------------- machines
def tinfoil_(): return level(tinfoil(say('mary')[0]), -20)
def era(f, a=0., d=5.0): x = mono(band('dance', a + d + .5, 3)); return fade(level(f(x)[int(a * SR):int((a + d) * SR)], -20), .03, .35)
def acoustic_(): return era(acoustic)
def electric_(): return era(electric)
def speaker(boxed, d=5.2):
    """A cone in the open: front and back cancel, and the more so the longer the wave (6 dB for each octave below the path round its edge)."""
    x = mono(band('cool', d + .5, 5))[:int(d * SR)]; x = x + flt(x, 160, 'low') * .8; y = x if boxed else flt(flt(x, 480, 'high', 1), 170, 'high', 1) * 1.5; return fade(y / rms(x) * .1, .03, .35)
def nobox(): return speaker(False)
def box(): return speaker(True)
def splice():
    """The words of one take, cut apart and joined in another order."""
    x, W = say('mary2'); i = lambda s: int(s * SR); e = np.convolve(x ** 2, np.ones(480) / 480, 'same')
    def seam(s): a, b = i(s - .07), i(s + .05); return (a + int(np.argmin(e[a:b]))) / SR      # cut where it is quietest
    t = [0.] + [seam(w[1]) for w in W[1:]] + [len(x) / SR]; P = {w[0].strip('.').lower(): x[i(t[k]):i(t[k + 1])] for k, w in enumerate(W)}
    first = x; R = np.random.default_rng(2); snip = lambda: fade(bp(R.normal(0, 1, int(.05 * SR)), 1800, 9000) * np.exp(-tt(.05) * 60) * .5 + np.sin(2 * np.pi * 3100 * tt(.05)) * np.exp(-tt(.05) * 90) * .15, .001, .01)
    blade = np.concatenate([np.concatenate([snip(), quiet(.13)]) for _ in range(4)]); gap = quiet(.05); second = np.concatenate([np.concatenate([fade(P[w], .006, .008), gap]) for w in ('a', 'little', 'lamb', 'had', 'mary')])
    a = len(first) / SR + .25; o = np.concatenate([first, quiet(.25), blade, quiet(.15), second, quiet(.1)]); json.dump(dict(cuts=[a + .75], pieces=[(w, t[k], t[k + 1]) for k, (w, *_) in enumerate(W)], second=(len(first) + int(.25 * SR) + len(blade) + int(.15 * SR)) / SR), open(C / 'splice.json', 'w')); return o
def gen(n): x = np.concatenate([quiet(.2), say('mary2')[0], quiet(.25)]); return fade(level(tape(x, n), -20), .05, .1)
def gen1(): return gen(1)
def gen8(): return gen(8)
def gen20(): return gen(20)

# ---------------------------------------------------------------- two ears
def open_(): return quiet(5.0)
WALK = 13.0
def walk_path():
    """Where the dog is: the angle round the listener and the distance, for each sample; it stops at the right ear to sniff."""
    t = tt(WALK); u = np.interp(t, [0, 5.6, 7.9, WALK], [0, .75, .75, 1.5]); az = -np.pi * .5 + 2 * np.pi * u; d = np.interp(t, [0, 1.5, 5.0, 5.8, 7.8, 8.6, WALK - 1.2, WALK], [2.6, 1.2, 1.1, .32, .30, 1.1, 1.3, 3.0]); return az, d
def paw(R, g=1.):
    t = tt(.09); return (bp(R.normal(0, 1, len(t)), 1800, 7500) * np.exp(-t * 170) * .8 + np.sin(2 * np.pi * R.uniform(1500, 2100) * t) * np.exp(-t * 210) * .5 + np.sin(2 * np.pi * R.uniform(150, 210) * t) * np.exp(-t * 60) * .45) * g
def sniff(R, d=.14): t = tt(d); return bp(R.normal(0, 1, len(t)), 900, 5200) * np.sin(np.pi * t / d) ** .7 * (1 + .3 * np.sin(2 * np.pi * 70 * t))
def pant(R, d):
    t = tt(d); o = np.zeros(len(t)); n = R.normal(0, 1, len(t)); e = np.maximum(np.sin(2 * np.pi * 2.9 * t), 0) ** .8; f = np.maximum(-np.sin(2 * np.pi * 2.9 * t), 0) ** .8; return bp(n, 600, 2400) * e + bp(n, 1500, 5500) * f * .6
def jingle(R): t = tt(.35); return sum(np.sin(2 * np.pi * f * t) * np.exp(-t * k) for f, k in ((4120, 16), (5630, 22), (6910, 26), (8350, 30))) * .16 * R.uniform(.5, 1)
def walk():
    R = np.random.default_rng(8); x = quiet(WALK); t = .15; put = lambda y, s: x.__setitem__(slice(int(s * SR), int(s * SR) + len(y)), x[int(s * SR):int(s * SR) + len(y)] + y[:len(x) - int(s * SR)])
    while t < WALK - .5:
        if not 5.7 < t < 7.9:
            put(paw(R, R.uniform(.7, 1.)), t); put(paw(R, R.uniform(.5, .8)), t + .055)
            if R.random() < .5: put(jingle(R), t + .02)
        t += R.uniform(.205, .235)
    for s in (5.95, 6.13, 6.30, 6.46, 6.95, 7.12, 7.28): put(sniff(R) * .55, s)
    put(sniff(R, .42) * 1.0, 7.42); y = pant(R, WALK) * np.interp(tt(WALK), [0, .5, 5.2, 5.7, 8.2, 8.7, WALK - .5, WALK], [0, 1, 1, 0, 0, 1, 1, 0]) * .16; x += y
    az, d = walk_path(); o = ears(x, az, d); o += room(np.stack([flt(x / np.maximum(d, 1), 5000)] * 2), .5, 300, 5000, 4) * .10; o = o / np.sqrt((o ** 2).mean()); return np.tanh(o * .55) * .20      # soft clipping, so that a paw isn't all peak
def anc():
    """The drone of an aeroplane, then the same drone upside down on top of it. As in real headphones only the low notes go; a little hiss stays."""
    d = 8.0; R = np.random.default_rng(4); t = tt(d); n = R.normal(0, 1, len(t)); low = flt(flt(n, 260, 'low', 2), 45, 'high') * 5 + sum(np.sin(2 * np.pi * f * t + p) * a for f, a, p in ((87, .35, 0), (89.2, .3, 1), (174, .2, 2), (261, .12, 3))); high = bp(n, 700, 4000, 1) * .10
    k = np.interp(t, [0, 3.0, 4.6, d], [0, 0, .985, .985]); music = mono(band('cool', d + .5, 9))[:len(t)]; return fade(low / rms(low) * .14 * (1 - k) + high * .14 / rms(low) * (1 - .45 * k) + music / rms(music) * .030 * np.interp(t, [0, 3.0, 4.6, d], [.7, .7, 1.7, 1.7]), .4, .5)

# ---------------------------------------------------------------- numbers
ALIAS = (300., 7900., 6.0, 8000)
def alias():
    f, _ = climb(*ALIAS[:3]); t = tt(ALIAS[2]); f = np.linspace(ALIAS[0], ALIAS[1], len(t)); x = np.sin(2 * np.pi * np.cumsum(f) / SR); return fade(sampled(x, ALIAS[3]) * .16, .05, .15)
def bits(n): x = np.concatenate([quiet(.08), say('testing')[0], quiet(.1)]); y = steps(x / np.abs(x).max() * .97, n); return fade(level(y, -20 if n > 1 else -23), .01, .02)
def bits16(): return bits(16)
def bits4(): return bits(4)
def bits1(): return bits(1)
FADE = 5.0; STEP = .11      # one step of the ruler, as large as it would be with about four bits
def dying(): t = tt(FADE); return sum(np.sin(2 * np.pi * 330 * k * t) * a for k, a in ((1, 1), (2, .35), (3, .15))) * STEP * 2.4 * np.exp(-t * .95) * np.minimum(t / .02, 1)
def fade_(): return fade(np.round(dying() / STEP) * STEP * .62, .01, .05)
def dither(): R = np.random.default_rng(6); n = int(FADE * SR); return fade(np.round(dying() / STEP + R.random(n) - R.random(n)) * STEP * .62, .01, .4)
def mark1():
    """Baa, Baa, Black Sheep, with the one thing the computer of 1951 could do: a click, or no click, again and again."""
    o = quiet(5.0); t = .25
    for s, l in ((0, 1), (0, 1), (7, 1), (7, 1), (9, .5), (11, .5), (12, .5), (9, .5), (7, 2)):
        f = hz('G3') * 2 ** (s / 12); f = 1 / round(1 / f / .00024) / .00024; n = tt(l * .44 * .93); y = ((f * n) % 1 < .18) * 1. - .18; i = int(t * SR); o[i:i + len(n)] += fade(y, .002, .01); t += l * .44
    R = np.random.default_rng(1); return fade(level(warp(bp(o, 180, 3600, 2), .002, .8, 3), -21) + crackle(5.0, 30, .06, 7, 60 / 78), .1, .3)
def tubes(x, sr=16000, order=18, hop=.01):
    """What the throat does in each hundredth of a second, as the reflections in a row of tubes (Kelly and Lochbaum's model, found by linear prediction)."""
    import librosa
    y = librosa.resample(x, orig_sr=SR, target_sr=sr); y = np.append(y[0], y[1:] - .94 * y[:-1]); n, w = int(hop * sr), int(.03 * sr); F = [y[i:i + w] * np.hanning(w) for i in range(0, len(y) - w, n)]; K, G, U = [], [], []
    for f in F:
        r = np.correlate(f, f, 'full')[w - 1:w + order]; r[0] = r[0] * 1.0005 + 1e-7; a = np.array([1.]); e = r[0]; k = []
        for i in range(1, order + 1): q = -np.dot(a, r[i:0:-1][:len(a)]) / e; a = np.append(a, 0) + q * np.append(a, 0)[::-1]; e *= 1 - q * q; k.append(q)
        K.append(k); G.append(np.sqrt(e / w)); c = np.fft.irfft(np.abs(np.fft.rfft(f, 2 * w)) ** 2)[:w]; U.append(c[int(sr / 300):int(sr / 70)].max() / (c[0] + 1e-9))
    return np.array(K), np.array(G), np.array(U)
SONG = [('Dai', 'D3', 3), ('sy', 'B2', 3), ('Dai', 'G2', 3), ('sy', 'D2', 3), ('give', 'E2', 1), ('me', 'F#2', 1), ('your', 'G2', 1), ('an', 'E2', 2), ('swer', 'G2', 1), ('do', 'D2', 5)]
def daisy(beat=.40):
    x, W = say('daisy'); K, G, U = tubes(x); sr = 16000; w = {}; ts = [q[1] for q in W]; te = [q[2] for q in W]      # Daisy, Daisy, give me your answer, do.
    S = [(ts[0], ts[0] + .45 * (te[0] - ts[0])), (ts[0] + .45 * (te[0] - ts[0]), te[0]), (ts[1], ts[1] + .45 * (te[1] - ts[1])), (ts[1] + .45 * (te[1] - ts[1]), te[1]), (ts[2], te[2]), (ts[3], te[3]), (ts[4], te[4]), (ts[5], ts[5] + .5 * (te[5] - ts[5])), (ts[5] + .5 * (te[5] - ts[5]), te[5]), (ts[6], te[6])]
    n = int(sum(b for *_, b in SONG) * beat * sr); src, f0 = np.zeros(n), np.zeros(n); i = 0
    for (a, b), (_, k, l) in zip(S, SONG):
        m = int(l * beat * sr); u = np.arange(m) / m; long = l * beat; d = b - a; c = min(.16, d * .4) / long; mid = a + d * .55      # the ends at their own speed, the vowel held
        src[i:i + m] = np.interp(u, [0, c, 1 - min(.12, d * .25) / long, 1], [a, a + min(.16, d * .4), b - min(.12, d * .25), b]); f0[i:i + m] = hz(k) * 2; i += m
    f0 = lfilter([1 - .997], [1, -.997], f0 - f0[0]) + f0[0]; ph = np.cumsum(f0 / sr); buzz = np.append(0, np.diff(np.floor(ph))) * np.sqrt(sr / f0); R = np.random.default_rng(2); j = np.clip(src / .01, 0, len(K) - 1.001); i0 = j.astype(int); fr = (j - i0)[:, None]; k = K[i0] * (1 - fr) + K[i0 + 1] * fr; g = np.interp(j, np.arange(len(G)), G); v = np.interp(j, np.arange(len(U)), U) > .40
    k = np.clip(k, -.985, .985); ex = np.where(v, buzz, R.normal(0, 1, n) * .5) * g; b = np.zeros(K.shape[1] + 1); y = np.zeros(n); P = K.shape[1]
    for t in range(n):      # the wave runs up and down the tubes
        f = ex[t]; q = k[t]
        for m in range(P - 1, -1, -1): f = f - q[m] * b[m]; b[m + 1] = b[m] + q[m] * f
        b[0] = f; y[t] = f
    y = lfilter([1], [1, -.94], y); area = np.cumprod((1 - k[::533, :14]) / (1 + k[::533, :14]), 1); np.save(C / 'daisy-tubes.npy', np.clip(area, .02, 60)); v_ = resample_poly(y / np.abs(y).max(), 3, 1); v_ = np.tanh(v_ * 1.6); v_ = v_ + .9 * bp(v_, 1800, 5200, 1); o = level(bp(v_, 110, 6600), -20)
    # the machine accompanies itself, as it did then
    t = 0.; acc = np.zeros(len(o))
    for bar, r in enumerate(('G2', 'G2', 'C3', 'G2', 'C3', 'G2', 'D3', 'D3')):
        for q_, s in ((0, 0), (1, 12), (2, 16)):
            s0 = int((bar * 3 + q_) * beat * SR); y_ = np.sign(np.sin(2 * np.pi * hz(r) * 2 ** (s / 12) * tt(beat * .5))) * np.exp(-tt(beat * .5) * 9) * .022
            if s0 < len(acc): acc[s0:s0 + len(y_)] += y_[:len(acc) - s0]
    return fade(o + acc, .02, .5)
FMT = 7.0
def fm_():
    """A vibrato of four wobbles a second, then faster and faster, until the wobble itself is as fast as a note."""
    t = tt(FMT); rate = np.interp(t, [0, 1.2, 5.0, FMT], np.log([4.5, 4.5, 220, 220])); rate = np.exp(rate); index = np.interp(t, [0, 1.2, 5.0, 5.4, FMT], [2.2, 2.2, 1.6, 5.0, .6]); y = np.sin(2 * np.pi * 220 * t + index * np.sin(2 * np.pi * np.cumsum(rate) / SR)); return fade(y * np.interp(t, [0, .05, 5.2, FMT], [0, .16, .17, .02]), .02, .3)
def dx(): d = 4.6; return fade(level(mono(band('synthpop', d + .4, 2))[:int(d * SR)], -19), .02, .4)
NURSERY = [4, 2, 0, 2, 4, 4, 4, 4, 2, 2, 4, 2, 0]      # Mary had a lit-tle lamb, its fleece was white as snow
def tune():
    """The spoken sentence with every syllable pushed onto the note of the nursery rhyme, at once."""
    import parselmouth
    from parselmouth.praat import call
    x, W = say('mary'); beat = .40; syl = []
    for w, a, b in W: n = {'mary': 2, 'little': 2}.get(w.strip('.,').lower(), 1); syl += [(a + (b - a) * i / n, a + (b - a) * (i + 1) / n) for i in range(n)]
    B = [1, 1, 1, 1, 1, 1, 2, 1, 1, 1, 1, 1, 3]; assert len(syl) == len(NURSERY) == len(B), len(syl); s = parselmouth.Sound(x, SR); m = call(s, 'To Manipulation', .01, 70, 220); p = call(m, 'Extract pitch tier'); call(p, 'Remove points between', 0, len(x) / SR); D = call(m, 'Extract duration tier')
    edge = [q[0] for q in syl] + [syl[-1][1]]
    for i, (st, b) in enumerate(zip(NURSERY, B)):
        a, z = edge[i], edge[i + 1]; f = hz('C3') * 2 ** (st / 12); call(p, 'Add point', a + .001, f); call(p, 'Add point', z - .001, f); r = b * beat / max(z - a, .05); call(D, 'Add point', a + .001, r); call(D, 'Add point', z - .001, r)
    call([p, m], 'Replace pitch tier'); call([D, m], 'Replace duration tier'); y = call(m, 'Get resynthesis (overlap-add)').values[0]; y = level(y, -19)
    out = add(y, quiet(len(y) / SR + .3)); out += .30 * np.concatenate([quiet(beat * .75), out])[:len(out)] * .6; t = 0.
    for r, c in ((0, (0, 4, 7)), (0, (0, 4, 7)), (0, (0, 4, 7)), (7, (0, 4, 7)), (0, (0, 4, 7))):
        for i in range(8):
            s0 = int((t + i * beat / 2) * SR); z = fm(hz('C4') * 2 ** ((r + c[i % 3] - (12 if r else 0)) / 12), beat * .9, 1, 2.2, 6) * .035
            if s0 < len(out): out[s0:s0 + len(z)] += z[:len(out) - s0]
        for i in range(4):
            s0 = int((t + i * beat) * SR); z = np.sin(2 * np.pi * np.cumsum(48 + 90 * np.exp(-tt(.2) * 30)) / SR) * np.exp(-tt(.2) * 14) * .22
            if s0 < len(out): out[s0:s0 + len(z)] += z[:len(out) - s0]
        t += 4 * beat
    json.dump(dict(notes=NURSERY, start=[beat * sum(B[:i]) for i in range(len(B))], beats=B, beat=beat), open(C / 'tune.json', 'w')); return fade(out, .01, .3)
def little(d=4.0):
    o = quiet(d)
    for b, s in enumerate((0, 4, 7, 4, 9, 7, 4, 2, 0)): t0 = .1 + b * .40; n = tt(.36); o[int(t0 * SR):int(t0 * SR) + len(n)] += np.sin(2 * np.pi * 880 * 2 ** (s / 12) * n) * np.minimum(n / .02, 1) * np.clip((.36 - n) / .06, 0, 1)
    return o * .028
def mask1(): return little()
def mask2(): R = np.random.default_rng(3); n = bp(R.normal(0, 1, int(4.0 * SR)), 780, 1750, 3); return fade(little() + n / rms(n) * .12, .02, .1)
def _mp3():
    f = C / 'mp3-parts.npz'
    if not f.exists():
        d = 4.6; x = band('house', d + 1, 2)[:, :int((d + .6) * SR)]; x = x / np.abs(x).max() * .7; x = resample_poly(x, 147, 160, axis=1); w, m = str(C / 'part.wav'), str(C / 'part.mp3'); sf.write(w, x.T, 44100, 'PCM_16'); sp.run(['ffmpeg', '-v', 'error', '-y', '-i', w, '-c:a', 'libmp3lame', '-b:a', '64k', '-ac', '2', m], check=True)
        r = sp.run(['ffmpeg', '-v', 'error', '-i', m, '-f', 'f32le', '-'], capture_output=True, check=True).stdout; y = np.frombuffer(r, 'f4').reshape(-1, 2).T.astype('f8'); n = min(x.shape[1], y.shape[1]); c = np.fft.irfft(np.fft.rfft(y[0, :n], 2 * n) * np.conj(np.fft.rfft(x[0, :n], 2 * n))); lag = int(np.argmax(np.concatenate([c[:4000], c[-4000:]]))); lag = lag if lag < 4000 else lag - 8000
        y = np.roll(y, -lag, 1)[:, :n]; x = x[:, :n]; k = int(d * 44100); up = lambda z: resample_poly(z[:, 2000:2000 + k], 160, 147, axis=1); a, b = up(x), up(y); g = .1 / rms(a); print(f'mp3: moved by {lag} samples; what is missing lies {20 * np.log10(rms(a - b) / rms(a)):.1f} dB under the music; {Path(m).stat().st_size / Path(w).stat().st_size:.1%} of the size'); np.savez(f, a=a * g, b=b * g)
    return np.load(f)
def mporig(): return fade(_mp3()['a'], .02, .3)
def mpsmall(): return fade(_mp3()['b'], .02, .3)
def mpdiff(): q = _mp3(); return fade(q['a'] - q['b'], .02, .4) * 1.6

# ---------------------------------------------------------------- the dark room
STEPS_ = [0, .25, .375, .5, .75, .875, 1., 1.125, 1.25, 1.5, 1.75, 1.875, 2., 2.25, 2.375, 2.5, 2.625, 2.75, 3.]
def taps(late):
    R = np.random.default_rng(5); o = quiet(3.6)
    for i, s in enumerate(STEPS_):
        t = tt(.12); hi = (bp(R.normal(0, 1, len(t)), 2200, 9000) * np.exp(-t * 190) + np.sin(2 * np.pi * 2650 * t) * np.exp(-t * 160) * .5) * .22; lo = (np.sin(2 * np.pi * 190 * t) * np.exp(-t * 55) + bp(R.normal(0, 1, len(t)), 200, 900) * np.exp(-t * 120) * .8) * .30; g = 1. if i % 3 == 0 else .7
        for y, d in ((hi, 0), (lo, late)): a = int((.1 + s + d) * SR); o[a:a + len(y)] += y * g
    return o + room(o, 1.2, 250, 5000)[0] * .12
TAPLATE = .055
def taps2(): return taps(TAPLATE)
def taps1(): return taps(0.)
def quake():
    d = 5.0; t = tt(d); R = np.random.default_rng(3); e = np.interp(t, [0, .5, 3.2, d], [0, 1, 1, 0]) ** 1.3; r = flt(R.normal(0, 1, len(t)), 55, 'low', 4); r = np.tanh(r / rms(r) * 1.4); r = r * .22 + bp(np.abs(r), 60, 160) * .5 + bp(R.normal(0, 1, len(t)), 60, 220) * .10; o = r * e * (.75 + .25 * np.sin(2 * np.pi * 5.3 * t))
    for _ in range(46): a = R.uniform(.8, d - .3); y = bp(R.normal(0, 1, 3000), R.uniform(400, 1500), 6000) * np.exp(-np.arange(3000) / R.uniform(200, 900)) * R.uniform(.02, .10); i = int(a * SR); o[i:i + 3000] += y[:len(o) - i]
    return np.stack([o, o]) + room(np.stack([o, o]), 1.6, 80, 2500, 9) * .2
BEE = 6.0
def bee_path(): t = tt(BEE); az = np.interp(t, [0, 1.0, 2.6, 4.6, BEE], [-.9, -.6, 1.4, 4.6, 5.45]) + .10 * np.sin(2 * np.pi * 1.7 * t); d = 1.0 + .35 * np.sin(2 * np.pi * .5 * t) + np.interp(t, [0, .6, 5.2, BEE], [2, 0, 0, -.45]); return az, d
def bee():
    t = tt(BEE); f = 205 * (1 + .05 * np.sin(2 * np.pi * 1.9 * t) + .025 * np.sin(2 * np.pi * 5.3 * t)); p = 2 * np.pi * np.cumsum(f) / SR; x = sum(np.sin(k * p) / k ** .75 for k in range(1, 14)) * (.8 + .2 * np.sin(2 * np.pi * 23 * t)); x = bp(x, 150, 5200); e = np.interp(t, [0, .3, 5.42, 5.45, BEE], [0, 1, 1, 0, 0]); az, d = bee_path(); o = ears(x * e, az, d); o = o / rms(o) * .055; R = np.random.default_rng(1); i = int(5.44 * SR); y = add(bp(R.normal(0, 1, 2400), 500, 2500) * np.exp(-np.arange(2400) / 260) * .35, np.sin(2 * np.pi * 130 * tt(.12)) * np.exp(-tt(.12) * 40) * .4); o[:, i:i + len(y)] += pan(y, -.45)[:, :o.shape[1] - i]; return o
def bark(f0=430, d=.20, seed=0):
    t = tt(d); u = t / d; R = np.random.default_rng(seed); f = f0 * (np.interp(u, [0, .18, .5, 1], [.72, 1.12, 1., .62])); p = np.cumsum(f) / SR; src = np.maximum(np.sin(2 * np.pi * p), 0) ** 2.2 - .3 + .35 * np.sign(np.sin(np.pi * p)) * .5 + R.normal(0, 1, len(t)) * .22; y = sum(bp(src, c * .86, c * 1.16, 1) * a for c, a in ((620, 1.0), (1250, .95), (2300, .5), (3500, .22))); return np.tanh(y / rms(y) * .9) * np.minimum(u / .05, 1) * np.clip((1 - u) / .35, 0, 1) ** 1.2 * .30
def woof(): o = quiet(1.2); b = bark(); o[int(.12 * SR):int(.12 * SR) + len(b)] += b; return np.stack([o, o]) + room(np.stack([o, o]), .9, 250, 4500, 6) * .22
ALL = dict(**{'trio-' + k: (lambda k=k: stem(k)) for k in ('bass', 'piano', 'kit', 'clarinet')}, **{'mary-foil': lambda: say('mary')[0]}, clair=clair, sweep=sweep, band1=band1, band2=band2, band3=band3, tinfoil=tinfoil_, edison1=edison1, edison2=edison2, johnson=johnson, caruso=caruso, acoustic=acoustic_, electric=electric_, nobox=nobox, box=box, splice=splice, gen1=gen1, gen8=gen8, gen20=gen20, open=open_, walk=walk, anc=anc,
           alias=alias, bits16=bits16, bits4=bits4, bits1=bits1, fade=fade_, dither=dither, mark1=mark1, daisy=daisy, fm=fm_, dx=dx, tune=tune, mask1=mask1, mask2=mask2, mporig=mporig, mpsmall=mpsmall, mpdiff=mpdiff, taps2=taps2, taps1=taps1, quake=quake, bee=bee, clair2008=clair2008, clair2009=clair2009, woof=woof)
def make(k):
    x = np.asarray(ALL[k](), 'f8'); p = np.abs(x).max(); x = x * min(1, .95 / max(p, 1e-9)); sf.write(C / f'{k}.wav', x.T, SR, 'PCM_24'); return f'{k:9} {x.shape[-1] / SR:5.2f} s  {"stereo" if x.ndim == 2 else "mono  "}  {20 * np.log10(rms(x)):6.1f} dB  peak {p:.2f}'
if __name__ == '__main__':
    os.environ['PYTHONUTF8'] = '1'; C.mkdir(parents=True, exist_ok=True); todo = sys.argv[1:] or [k for k in ALL if not (C / f'{k}.wav').exists()]
    if {'mporig', 'mpsmall', 'mpdiff'} & set(todo): (C / 'mp3-parts.npz').unlink(missing_ok=True); _mp3()
    with ProcessPoolExecutor(4) as ex:
        for r in ex.map(make, todo): print(r, flush=True)
    sp.run([sys.executable, 'voice.py', 'lay'], check=True, cwd=HERE)
