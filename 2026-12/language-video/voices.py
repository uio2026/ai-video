"""The small voices, spoken sound by sound: python voices.py -> build/voices/

"Huh?" in ten languages, in the form that the study of 2013 gives for each; children who count in Hawaiian; two newborns; and the Spanish
that is whistled. For a whistle only the second resonance of the voice is kept, which is what the whistlers of La Gomera follow."""
import json, pathlib, sys
import numpy as np, soundfile as sf
from scipy.signal import resample_poly
OUT = pathlib.Path(__file__).resolve().parent / 'build/voices'; SR = 48000
HUH = [('zh', 'ˈɑ̃ː?', 'zf_001'), ('en', 'hˈʌ?', 'am_michael'), ('es', 'ˈe?', 'af_bella'), ('nl', 'hˈɜ?', 'bm_george'), ('it', 'ˈɛː?', 'af_sarah'), ('is', 'hˈa?', 'bf_emma'), ('lo', 'ˈa?', 'af_kore'), ('cbi', 'ʔˈaː?', 'am_puck'), ('akp', 'ˈɑ̃?', 'am_eric'), ('ru', 'hˈa?', 'am_onyx')]
FALL = ('is', 'cbi')      # in these two languages it falls, everywhere else it rises
SAID = {'call': ('bˈen a komˈeɾ!', 'af_bella', .82, 1.7), 'what': ('kˈe?', 'am_fenrir', .8, 1.9), 'call2': ('bˈen, a, komˈeɾ!', 'af_bella', .62, 1.18), 'come': ('jˈa bˈoj!', 'am_fenrir', .75, 1.7)}      # sounds, voice, speed, and how much longer a whistle takes
COUNT = ['ʔekˈɑhi', 'ʔelˈuɑ', 'ʔekˈolu', 'ʔehˈɑː', 'ʔelˈimɑ']; KIDS = ('af_heart', 'af_nova', 'bf_lily', 'af_aoede', 'am_puck')
_m = {}
def speak(ps, voice, speed=1.):
    import torch
    from kokoro import KModel, KPipeline
    zh = voice[0] == 'z'; r = 'hexgrad/Kokoro-82M-v1.1-zh' if zh else 'hexgrad/Kokoro-82M'
    if r not in _m: torch.set_num_threads(4); m = KModel(repo_id=r).eval(); _m[r] = m, KPipeline(lang_code='z' if zh else 'a', repo_id=r, model=m)
    m, p = _m[r]; pack = p.load_voice(voice); ps = ''.join(c for c in ps if c in m.vocab)
    with torch.no_grad(): a = m(ps, pack[len(ps) - 1], speed).numpy()
    a = np.asarray(a, 'f8').ravel(); l = np.abs(a) > .012 * max(np.abs(a).max(), 1e-6) * 2; i, j = np.argmax(l), len(a) - np.argmax(l[::-1]); a = a[max(i - 300, 0):j + 900]; return resample_poly(a, 2, 1) / np.abs(a).max() * .6
def second(a):
    """The second resonance of a voice, 100 times a second, by linear prediction, and how loud it is."""
    from scipy.linalg import solve_toeplitz
    x = resample_poly(a, 1, 6); sr = 8000; x = np.append(x[0], x[1:] - .94 * x[:-1]); n, h = 320, 80; f2, e = [], []
    for i in range(0, max(len(x) - n, 1), h):
        w = x[i:i + n] * np.hamming(len(x[i:i + n])); r = np.correlate(w, w, 'full')[len(w) - 1:][:11]; e.append(float(np.sqrt((x[i:i + n] ** 2).mean())))
        if r[0] < 1e-7: f2.append(np.nan); continue
        c = solve_toeplitz(r[:10] * np.r_[1.0005, np.ones(9)], r[1:11]); z = np.roots(np.r_[1, -c]); z = z[z.imag > .02]; f = np.angle(z) * sr / 2 / np.pi; b = -np.log(np.abs(z)) * sr / np.pi; q = np.sort(f[(b < 420) & (f > 240)]); q2 = [v for v in q if 850 < v < 2700]; f2.append(q2[0] if q2 else np.nan)
    f2, e = np.array(f2), np.array(e); e /= e.max(); ok = ~np.isnan(f2) & (e > .10); f2 = np.interp(np.arange(len(f2)), np.flatnonzero(ok), f2[ok]); k = np.hanning(9); k /= k.sum(); f2 = np.convolve(np.pad(f2, 4, 'edge'), k, 'valid'); e = np.convolve(np.pad(e, 3, 'edge'), np.hanning(7) / np.hanning(7).sum(), 'valid'); return f2, np.clip(e * 1.6, 0, 1)
def bend(x, a, b):
    """Gives a short word the melody that is wanted: from a to b times its own middle pitch, by playing it faster and slower."""
    y = resample_poly(x, 1, 4); sr = SR // 4; T_, F = [], []
    for i in range(0, len(y) - 900, 120):
        w = y[i:i + 450]; c = np.array([(w * y[i + l:i + l + 450]).sum() / (np.sqrt((w ** 2).sum() * (y[i + l:i + l + 450] ** 2).sum()) + 1e-6) for l in range(sr // 400, sr // 75)]); j = int(np.argmax(c > .9 * c.max()))
        while j + 1 < len(c) and c[j + 1] > c[j]: j += 1
        if c.max() > .6 and np.sqrt((w ** 2).mean()) > .02: T_.append((i + 225) * 4); F.append(sr / (j + sr // 400))
    if len(F) < 5: return x
    F = np.array(F); m = float(np.median(F)); F = np.clip(F, m * .6, m * 1.6); f = np.interp(np.arange(len(x)), T_, np.convolve(np.pad(F, 2, 'edge'), np.ones(5) / 5, 'valid')); t0, t1 = T_[0], T_[-1]; o, p = [], 0.
    while p < len(x) - 2: i = int(p); u = min(max((p - t0) / max(t1 - t0, 1), 0.), 1.); o.append(x[i] + (x[i + 1] - x[i]) * (p - i)); p += min(max(m * (a + (b - a) * u ** 1.3) / f[i], .5), 2.2)
    return np.array(o)
def whistle(f, e):
    """One pure tone with a little breath, as loud as the voice was."""
    m = len(f) * SR // 100; t = np.arange(m) / SR; g = np.interp(t, np.arange(len(f)) / 100, f); v = np.interp(t, np.arange(len(e)) / 100, e); v = np.clip((v - .12) / .5, 0, 1) ** .7; R = np.random.default_rng(2); br = np.convolve(R.normal(0, 1, m), np.ones(24) / 24, 'same'); p = 2 * np.pi * np.cumsum(g * (1 + .0016 * br)) / SR; return (np.sin(p) + .06 * np.sin(2 * p) + .10 * R.normal(0, 1, m) * np.abs(np.sin(p)) * .3) * v
def cry(up):
    """A newborn, one breath long: up for the French ones, down for the German ones."""
    d = 1.05; t = np.arange(int(d * SR)) / SR; u = t / d; f = 330 + 190 * (u ** 1.3 if up else (1 - u) ** 1.1 * np.minimum(u / .16, 1)); f = f * (1 + .012 * np.sin(2 * np.pi * 7 * t)); p = 2 * np.pi * np.cumsum(f) / SR; x = sum(np.sin(k * p) * np.exp(-((k * f - 1150) / 900) ** 2) + .35 * np.sin(k * p) * np.exp(-((k * f - 3300) / 800) ** 2) for k in range(1, 14)); return x * np.minimum(u / .08, 1) * np.clip((1 - u) / .15, 0, 1) * .4, f[::480]
def make():
    OUT.mkdir(parents=True, exist_ok=True); J = {}
    for k, (l, ps, v) in enumerate(HUH): sf.write(OUT / f'huh{k}.wav', bend(speak(ps, v, .80), *((1.12, .78) if l in FALL else (.88, 1.45))), SR)
    for i, w in enumerate(COUNT):
        X = [resample_poly(speak(w, v, .74), 100, int(100 * q)) for v, q in zip(KIDS, (1.24, 1.30, 1.20, 1.34, 1.52))]; o = np.zeros(max(len(x) for x in X) + 6000)
        for j, x in enumerate(X): a = int(np.random.default_rng(i * 7 + j).uniform(0, .06) * SR); o[a:a + len(x)] += x * (.9 if j == 0 else .5)
        sf.write(OUT / f'count{i}.wav', o / np.abs(o).max() * .6, SR)
    for k, (ps, v, sp, long) in SAID.items():
        a = speak(ps, v, sp); f, e = second(a); f = 1250 + (f - 850) * .92; n = int(len(f) * long); f, e = (np.interp(np.linspace(0, len(q) - 1, n), np.arange(len(q)), q) for q in (f, e)); sf.write(OUT / f'said-{k}.wav', a, SR); sf.write(OUT / f'{k}.wav', whistle(f, e) * .5, SR); J[k] = dict(f=[round(float(x), 1) for x in f], e=[round(float(x), 3) for x in e])
    sf.write(OUT / 'tan.wav', speak('tˈɑ̃.', 'bm_lewis', .8), SR)      # the patient in Paris
    for k, up in (('fr', True), ('de', False)): x, f = cry(up); sf.write(OUT / f'cry-{k}.wav', x, SR); J['cry-' + k] = dict(f=[round(float(q), 1) for q in f], e=[1.] * len(f))
    (OUT / 'lines.json').write_text(json.dumps(J)); print({k: (round(len(v['f']) / 100, 2), round(min(v['f'])), round(max(v['f']))) for k, v in J.items()})
if __name__ == '__main__': make()
