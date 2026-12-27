"""The sound of the film: python score.py -> build/mix.wav

Until Alan Blumlein goes to the cinema everything is in mono, and the music sounds as the machines of each age would have let it: through a
horn, then through a microphone, then on tape. After that it is in stereo. The tune is always "Au clair de la lune".
In "tools" the narrator is really put into a bad room, and really mended with the four ffmpeg filters that are on the screen.
"""
import sys
from band import *
from music import band
from look import timeline, bump, ss
from clips import paw, jingle, bark
TL = timeline(); T = TL['by']; DUR = TL['duration']; L = int(round(DUR * 30)) * SR // 30
def c_(k, i, j=0): return T[k].start + T[k].c(i, j)
def e_(k, i): return T[k].start + T[k].e(i)
def w_(k, i, x, n=0): return T[k].start + T[k].w(i, x, n)
def k_(k, x): a, b = T[k].k(x); return T[k].start + a, T[k].start + b
STEREO = c_('two', 1, 1)      # the moment when the film gets its second ear
class Bus:
    def __init__(s, seed=1): s.x = np.zeros((2, L)); s.R = np.random.default_rng(seed)
    def put(s, y, t, g=1., p=0.):
        y = np.asarray(y, 'f8'); y = pan(y, p if t >= STEREO else 0.) if y.ndim == 1 else (y if t >= STEREO - .02 else np.repeat(y.mean(0, keepdims=True), 2, 0)); i = int(t * SR)
        if i < 0: y = y[:, -i:]; i = 0
        if i < L: y = y[:, :L - i]; s.x[:, i:i + y.shape[1]] += y * g

# ---------------------------------------------------------------- the narrator
def filtered(x, af):
    """What ffmpeg makes of a sound."""
    r = sp.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', af, '-ar', str(SR), '-ac', '1', '-f', 'f32le', '-'], input=x.astype('f4').tobytes(), capture_output=True, check=True).stdout; y = np.frombuffer(r, 'f4').astype('f8'); return np.pad(y, (0, max(len(x) - len(y), 0)))[:len(x)]
def late(x, y):
    """How many samples y comes after x."""
    n = 2 * len(x); c = np.fft.irfft(np.fft.rfft(y, n) * np.conj(np.fft.rfft(x, n))); k = int(np.argmax(np.concatenate([c[:9600], c[-9600:]]))); return k if k < 9600 else k - 19200
def narrator():
    from side2 import CHAIN, mended
    v, _ = sf.read(HERE / 'build/voice.wav'); v = np.pad(v, (0, max(L - len(v), 0)))[:L]; v = flt(v, 72, 'high'); v = v + .12 * bp(v, 2200, 5200, 1); g = np.sqrt(np.maximum(flt(v ** 2, 5, 'low', 1), 1e-9)); v = v * (.1 / np.maximum(g, .035)) ** .28; v = v / rms(v[np.abs(v) > .01]) * .118
    s = T['tools']; a, b = s.start + 3.0, s.start + s.c(4) - .25; i, j = int(a * SR), int(b * SR); x = v[i:j]; R = np.random.default_rng(12); t = np.arange(j - i) / SR
    k = np.arange(0, t[-1] + 2, .8); uneven = 10 ** (np.interp(t, k, R.uniform(-9, 3.5, len(k))) / 20); bad = bp(x * uneven, 130, 7600, 2); bad = bad + room(bad[None], .4, 300, 4500, 3)[0] * .40; hum = np.sin(2 * np.pi * 120 * t) * .034 + np.sin(2 * np.pi * 60 * t) * .012; bad = bad * .62 + hum + flt(R.normal(0, 1, len(t)), 6500, 'low', 1) * .0085
    V = [bad]
    for af, _ in CHAIN: y = filtered(V[-1], af); V.append(np.roll(y, -late(V[-1], y)))
    lv = [1., 1., 1., None, None]; V[3] = V[3] / rms(V[3][np.abs(V[3]) > .01]) * .062; V[4] = V[4] / rms(V[4][np.abs(V[4]) > .01]) * .118; cuts = [s.start + q - a for q in mended(s)]; o = V[0].copy()
    for q, y in zip(cuts, V[1:]): u = np.clip((t - q) / .12, 0, 1); o = o * (1 - u) + y * u
    k = np.clip(t / .15, 0, 1) * np.clip((t[-1] - t) / .15, 0, 1); v[i:j] = o * k; sf.write(HERE / 'build/clips/tools-voice.wav', o * k, SR, 'PCM_24'); from scipy.ndimage import uniform_filter1d; q = uniform_filter1d(np.abs(x), 9600); print('mended: the voice stands above the noise by', *(f'{20 * np.log10(rms(y[uniform_filter1d(np.abs(x), 4800) > .02]) / rms(y[q < 5e-4])):.0f}' for y in V), 'dB'); return v

# ---------------------------------------------------------------- the music
KINDS = dict(acoustic=acoustic, electric=electric, telephone=telephone, warm=lambda x: tape(x, 2))
def tune(b, style, t0, t1, g=0., kind=None, ins=.5, outs=1.2, seed=1, skip=(), only=None):
    """The tune in one of its manners from t0 to t1, at -25 dB plus g, through an old machine if kind says so."""
    if t1 - t0 >= 1: b.append((style, t0, t1 - t0, g, kind, ins, outs, seed, tuple(skip), only))
def played(job):
    style, t0, d, g, kind, ins, outs, seed, skip, only = job; x = band(style, d + .3, seed, only, skip)[:, :int(d * SR)]
    if kind: y = KINDS[kind](x.mean(0)); x = np.stack([y, y])
    x = x / rms(x) * db(-25 + g); k = np.arange(x.shape[1]) / SR; return t0, (x * np.clip(k / ins, 0, 1) * np.clip((d - k) / outs, 0, 1)).astype('f4')
def music():
    from concurrent.futures import ProcessPoolExecutor
    out, b = Bus(2), []; s = lambda k: T[k].start; z = lambda k: T[k].end
    tune(b, 'finale', s('title') + .25, c_('title', 0) - .1, 7, ins=.02, outs=.5); tune(b, 'library', c_('title', 0) - .1, z('title') + .3, 0)
    tune(b, 'library', s('air') + .4, c_('air', 5, 1), 1); tune(b, 'library', c_('air', 7) + .2, z('air') - .1, 2, ins=.1, outs=.4)
    t0 = k_('line', 'band1')[0]; on = {'bass': t0, 'piano': k_('line', 'band2')[0], 'kit': k_('line', 'band3')[0], 'clarinet': k_('line', 'band3')[0]}; j = z('line') + .2
    for k, a in on.items(): x, _ = sf.read(HERE / f'build/clips/trio-{k}.wav'); n = min(int((j - t0) * SR), len(x)); t = np.arange(n) / SR + t0; g = 1.25 * np.clip((t - a) / .04, 0, 1) * np.clip((j - t) / 1.2, 0, 1) * np.interp(t, [k_('line', 'band3')[1], k_('line', 'band3')[1] + .6, c_('line', 6, 1) + 3, c_('line', 7) + 1.5, c_('line', 8)], [1, .34, .34, .42, .34]); out.put(np.stack([x[:n] * g] * 2), t0)
    tune(b, 'musicbox', s('soot') + .3, k_('soot', 'tinfoil')[0] - .3, 0); tune(b, 'musicbox', k_('soot', 'tinfoil')[1] + .6, z('soot') + .2, 0, seed=2)
    tune(b, 'rag', s('horn') + .4, c_('horn', 0) + .1, 6, 'acoustic', .05, .4); tune(b, 'rag', c_('horn', 3) + .5, k_('horn', 'johnson')[0] - .1, -1, 'acoustic'); tune(b, 'rag', k_('horn', 'johnson')[1] + .1, k_('horn', 'caruso')[0] - .2, -1, 'acoustic', seed=3); tune(b, 'rag', k_('horn', 'caruso')[1] + .3, z('horn') + .2, 0, 'acoustic', seed=4)
    tune(b, 'rag', s('wire') + .4, c_('wire', 0) + .2, 5, 'acoustic', .05, .4, seed=5); tune(b, 'dance', c_('wire', 5) - .1, k_('wire', 'nobox')[0] - .3, 0, 'electric', seed=2); tune(b, 'dance', k_('wire', 'box')[1] + .3, z('wire') + .2, 1, seed=4)
    tune(b, 'cool', s('tape') + .3, k_('tape', 'splice')[0] - .3, 1, 'warm'); tune(b, 'cool', k_('tape', 'splice')[1] + .3, c_('tape', 7, 1) - .2, 0, 'warm', seed=2); tune(b, 'cool', k_('tape', 'gen20')[1] + .3, z('tape') + .2, 1, 'warm', seed=3)
    tune(b, 'cool', s('two') + .3, STEREO - .25, 0, 'telephone', outs=.2, seed=4); a, e = k_('two', 'open'); tune(b, 'bossa', STEREO + .35, e + .6, 11, ins=.02, outs=.9); tune(b, 'bossa', e - .2, c_('two', 4) - .1, 0, seed=2); tune(b, 'bossa', k_('two', 'walk')[1] + .3, k_('two', 'anc')[0] - .2, 1, seed=3); tune(b, 'bossa', k_('two', 'anc')[1] + .2, z('two') + .3, 2, seed=4)
    tune(b, 'pulse', s('numbers') + .4, k_('numbers', 'alias')[0] - .3, 1); tune(b, 'pulse', k_('numbers', 'alias')[1] + .2, c_('numbers', 7) + .5, 0, seed=2); tune(b, 'pulse', c_('numbers', 18), z('numbers') + .2, 1, seed=3)
    tune(b, 'pads', s('disc') + .3, z('disc') + .3, 1); tune(b, 'synthpop', s('sing') + .3, k_('sing', 'mark1')[0] - .3, 0); tune(b, 'synthpop', k_('sing', 'mark1')[1] + .3, k_('sing', 'daisy')[0] - .3, -1, seed=2); tune(b, 'pads', c_('sing', 9) - .2, k_('sing', 'fm')[0] - .2, -2); tune(b, 'synthpop', k_('sing', 'dx')[1] - .3, k_('sing', 'tune')[0] - .3, -1, seed=3)
    tune(b, 'house', s('less') + .3, c_('less', 0) + .3, 7, ins=.02, outs=.5); tune(b, 'house', c_('less', 0), c_('less', 2) - .1, -2, seed=2, skip=('piano',)); tune(b, 'house', c_('less', 6), c_('less', 7) - .1, -2, seed=3, skip=('piano',)); tune(b, 'house', k_('less', 'mpdiff')[1] + .2, c_('less', 14) - .1, -2, seed=4, skip=('piano',)); tune(b, 'house', c_('less', 15) - .1, z('less') + .2, 0, seed=5)
    tune(b, 'orchestra', s('dark') + .3, k_('dark', 'taps2')[0] - .2, 2); tune(b, 'orchestra', k_('dark', 'taps1')[1] + .2, k_('dark', 'quake')[0] - .1, 1, seed=2); tune(b, 'orchestra', k_('dark', 'quake')[1], k_('dark', 'bee')[0] - .3, 2, seed=3)
    tune(b, 'lofi', s('tools') + .3, c_('tools', 0) + .1, 4, ins=.05, outs=.4); tune(b, 'lofi', c_('tools', 4) - .2, z('tools') + .1, 2, seed=2)
    tune(b, 'piano', c_('back', 6) + .2, c_('back', 9) - .1, 2, ins=.2, outs=2.); tune(b, 'finale', k_('end', 'woof')[0] + .62, z('end'), 6, ins=.02, outs=1.6)
    with ProcessPoolExecutor(4) as ex: [out.put(x, t0) for t0, x in ex.map(played, b)]
    return out.x

# ---------------------------------------------------------------- small noises
def tick(R, f=2400, d=.03): t = tt(d); return np.sin(2 * np.pi * f * t) * np.exp(-t * 180) + bp(R.normal(0, 1, len(t)), f * .6, f * 2.4) * np.exp(-t * 260) * .8
def thump(f=70, d=.35): t = tt(d); return np.sin(2 * np.pi * np.cumsum(f * (1 + 1.2 * np.exp(-t * 40))) / SR) * np.exp(-t * 9) * np.minimum(t / .002, 1)
def whoosh(R, d=.6, lo=250, hi=2600, peak=.6): n = int(d * SR); u = np.arange(n) / n; e = np.where(u < peak, (u / peak) ** 2, ((1 - u) / (1 - peak)) ** 1.5); x = R.normal(0, 1, n); return (bp(x, lo, lo * 3) * (1 - e) + bp(x, lo * 2, hi) * e) * e * 1.5
def pop(f=420, d=.09): t = tt(d); return np.sin(2 * np.pi * np.cumsum(f * (1 + 1.6 * t / d)) / SR) * np.sin(np.pi * t / d) ** 1.5
def scratchy(R, d=.4, lo=1500, hi=7000): n = int(d * SR); m = np.interp(np.arange(n), np.linspace(0, n, max(int(d * 40), 4)), R.random(max(int(d * 40), 4)) ** 2); return bp(R.normal(0, 1, n), lo, hi) * m * np.sin(np.pi * np.arange(n) / n) ** .5
def noises():
    b = Bus(5); R = b.R; put = b.put
    for s in TL['S'][1:]:      # one sleeve falls forward in the crate
        if s.id not in ('line', 'back', 'numbers'): put(whoosh(R, .55, 200, 1800), s.start + .02, .045); put(thump(95, .22) + 0, s.start + .56, .16); put(scratchy(R, .12, 700, 4000), s.start + .54, .10)
    s0 = T['cold'].start; put(add(thump(60, .3), scratchy(R, .25, 900, 6000) * .5), .7, .16); put(crackle(T['cold'].dur + .5, 9, .16, 3), s0); put(scratchy(R, .8, 2000, 7000), k_('cold', 'clair')[0] - .5, .03)
    n0, n1 = w_('cold', 6, 'silence'), w_('cold', 6, 'years') + .4; [put(tick(R, 1500 + 6 * i, .02), t, .02) for i, t in enumerate(np.linspace(n0, n1, 60))]
    for i in range(3): put(pop(300 + 90 * i), T['title'].start + .35 + .42 * i, .09)
    put(pop(520), c_('title', 1) + .02, .08); [put(thump(74, .3), t, .20) for t in (w_('air', 0, 'push'), w_('air', 0, 'moves'))]; h = w_('air', 2, 'hard'); [put(thump(66, .3), h + .67 * i, .22) for i in range(4)]; put(tick(R, 900, .05), h + .95, .10)
    k0, _ = k_('air', 'sweep'); [put(pop(260 + 40 * i, .10), k0 + 9 * np.log(q / 120) / np.log(375), .05) for i, q in enumerate((9000, 12000, 13500, 15500, 17500))]; [put(paw(R), c_('soot', 5, 1) + .605 * i, .10) for i in range(int((e_('soot', 5) - c_('soot', 5, 1)) / .605))]
    [put(tick(R, 700, .05), c_('soot', 1) + 0 + q, .05) for q in (0.1,)]; put(scratchy(R, 1.2), c_('soot', 2) + .1, .04); d = w_('soot', 6, 'Then') + .4; put(warp(bp(np.sign(np.sin(2 * np.pi * 70 * tt(.6))) * 1., 400, 1800) * np.sin(np.pi * tt(.6) / .6), .05, 3), d, .05); put(thump(110, .2), d + 1.1, .10)
    a, e = c_('horn', 5, 1) + .2, e_('horn', 5) - .1; [put(tick(R, 1100 + 12 * i, .03), a + (e - a) * i / 50, .035) for i in range(50)]; q = w_('horn', 8, 'stamped') - .2; end_ = T['horn'].start + T['horn'].c(9) - .3
    for i in range(int((end_ - q) * 1.6)): put(thump(58, .3), q + (i + .25) / 1.6, .22); put(bp(R.normal(0, 1, 9600), 2500, 8000) * np.exp(-np.arange(9600) / 2400), q + (i + .30) / 1.6, .03)
    [put(scratchy(R, .16, 900, 4200), w_('horn', 12, 'machine') - .3 + .10 * i, .05) for i in range(26)]
    put(tick(R, 500, .05), c_('wire', 0) - .5, .10); v = w_('wire', 9, 'cancel'); put(thump(50, .4), c_('wire', 11) + .2, .22); q = c_('wire', 15, 1) + .6; put(whoosh(R, 1.3, 120, 900, .4), q, .06); put(thump(90, .2), c_('wire', 15, 2) + .7, .12); [put(tick(R, 260, .05), c_('wire', 15, 2) + .8 + .05 * i, .05) for i in range(6)]
    g = w_('tape', 3, 'golf', 1) - .4; put(tick(R, 1900, .05), g, .12); put(tick(R, 700, .06), g + 1.12, .10); put(thump(170, .1), g + 1.12, .10); g = w_('tape', 3, 'golf', 0) - .2; put(tick(R, 1900, .05), g, .08); put(tick(R, 700, .06), g + 1.12, .06); a, e = c_('tape', 7), c_('tape', 7, 1); x = flt(R.normal(0, 1, int((e - a) * SR)), 1500, 'high', 1); put(x * np.linspace(.1, 1, len(x)) ** 1.6 * np.clip((len(x) - np.arange(len(x))) / 4000, 0, 1), a, .020)
    [put(add(tick(R, 480, .05), scratchy(R, .10, 900, 5000)), c - .15, .09) for c in (c_('tape', 7, 1), c_('tape', 9), c_('tape', 11))]
    put(np.stack([bp(R.normal(0, 1, 40000), 300, 7000) * np.exp(-np.arange(40000) / 9000)] * 2) * np.array([[1.], [-1.]]) * .5, STEREO, .10); put(np.stack([thump(62, .6)] * 2), STEREO, .30)
    [put(scratchy(R, .30, 1800, 7000), c_('two', 6, 1) + .55 + .35 * i, .035, .45) for i in range(5)]; [put(pop(500 + 20 * i, .05), c_('two', 7) + .06 * i, .04, -.4 + .08 * i) for i in range(10)]; put(tick(R, 600, .05), c_('two', 9) + .2, .10); [put(tick(R, 900, .04), w_('two', 9, 'two') + .16 * i, .09, (-.5, .5)[i]) for i in (0, 1)]
    f0, f1 = T['flip'].start, e_('flip', 0); j = f1 + 1.0; put(np.stack([crackle(j + .6 - f0, 16, .24, 8, 1.8)] * 2), f0 + .4); put(scratchy(R, .18, 600, 5000), j + .1, .16); put(whoosh(R, 1.5, 160, 1500, .55), j + .3, .13); put(whoosh(R, .8, 500, 3000, .5), j + .5, .06); put(thump(60, .4), j + 2.15, .30); put(scratchy(R, .3, 700, 5000), j + 2.12, .10); [put(paw(R), j + 2.2 + .07 * i, .16, .4) for i in range(3)]; put(jingle(R), j + 2.25, .25, .4); put(np.stack([crackle(T['flip'].end - j - 2.6, 5, .07, 9)] * 2), j + 2.6)
    m = w_('numbers', 1, 'Measure') - .2; [put(tick(R, 900 + 40 * i, .02), m + .07 * i, .035, -.8 + .065 * i) for i in range(24)]; [put(pop(200, .12), w_('numbers', 2, 'fifty-five') + .2 + .09 * i, .10, -.2 + .07 * i) for i in range(10)]; put(thump(48, .5), w_('numbers', 2, 'fifty-five') - .25, .26)
    [put(tick(R, 1500, .03), w_('disc', 2, x), .07, .5) for x in ('Three', '245', 'Sixty')]; put(add(*(fm(f, 1.1, 2, 1.5, 4) for f in (659, 988))), c_('disc', 2, 1) + .4, .05, .4); [put(tick(R, 1500, .03), w_('disc', 3, x), .07, .5) for x in ('three', '294', 'fifty')]; put(add(*(fm(f, 1.3, 2, 1.5, 4) for f in (659, 988, 1319))), w_('disc', 3, 'fifty') + .65, .05, .4); put(scratchy(R, .4, 1500, 9000), w_('disc', 7, 'Scratch'), .14); [put(tick(R, 2200 + 30 * i, .02), c_('disc', 7, 1) + .5 + .06 * i, .02, -.7 + .045 * i) for i in range(30)]
    j = w_('sing', 3, 'broke') - .2; put(warp(np.sign(np.sin(2 * np.pi * np.cumsum(np.linspace(220, 45, int(.9 * SR))) / SR)) * np.linspace(1, 0, int(.9 * SR)), .02, 7), j, .05, .3); q = c_('sing', 7, 1); [put(add(tick(R, R.uniform(1500, 2300), .03), thump(170, .04) * .5), q + 1.6 * i / 27, .05, -.3) for i in range(27)]; x = c_('sing', 13); [put(thump(42, .6), x + .9 + 2.14 * i, .26) for i in range(2)]
    m = w_('less', 0, 'modem'); t = tt(1.5); put(fade((np.sin(2 * np.pi * 1200 * t) + np.sin(2 * np.pi * 2400 * t + 2 * np.sin(2 * np.pi * 150 * t)) * .6 + bp(R.normal(0, 1, len(t)), 700, 3200) * .8) * (np.sin(2 * np.pi * 3 * t) > -.5), .02, .2), m, .010, 0.); q = w_('less', 15, 'folds') - .5; [put(scratchy(R, .14, 1200, 6000), q + .14 * i, .05) for i in range(8)]; [put(pop(400 + 14 * i, .05), w_('less', 16, 'thousand') - .2 + .05 * i, .022, R.uniform(-.8, .8)) for i in range(26)]
    a, e = T['dark'].start + 2.8, c_('dark', 1); t = tt(e - a); put(bp(R.normal(0, 1, len(t)), 900, 4000) * (np.maximum(np.sin(2 * np.pi * 24 * t), 0) ** 6) * np.clip(t / .5, 0, 1) * np.clip((t[-1] - t) / .6, 0, 1), a, .030, .7); put(scratchy(R, .2, 1500, 8000), c_('dark', 0, 1) + .1, .12, -.3); [put(tick(R, 420, .06), w_('dark', 5, 'eight') - .2 + .1 * i, .07, -.6 + .17 * i) for i in range(8)]
    a = c_('dark', 8) + .3; t = tt(1.5); f = np.interp(t, [0, .3, 1.5], [95, 150, 62]); g = np.tanh((np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) + R.normal(0, 1, len(t)) * .8) * (1 + .6 * np.sin(2 * np.pi * 27 * t))); put(sum(bp(g, c * .7, c * 1.4, 1) * q for c, q in ((260, 1), (700, .7), (1500, .3))) * np.sin(np.pi * np.clip(t / 1.5, 0, 1)) ** .6, a, .16, -.3); put(np.stack([thump(38, .8)] * 2), c_('dark', 9, 1) + .2, .34)
    q, e = c_('tools', 4, 1), e_('tools', 4) - .8; [put(add(tick(R, R.uniform(1500, 2300), .03), thump(170, .04) * .5), t, .035, -.2) for t in np.arange(q, e, .062)]; [put(fm(f, .8, 1, .6, 5), c_('tools', 5, 1) + 1.0 + .22 * i, .045, -.6 + .2 * i) for i, f in enumerate((880, 1175, 988, 1319, 1175, 1568))]
    put(np.stack([crackle(T['back'].dur, 9, .13, 21)] * 2), T['back'].start); q = w_('back', 1, 'scanned') - .4; t = tt(1.8); put(fade(np.sin(2 * np.pi * np.cumsum(np.linspace(300, 420, len(t))) / SR) * .4 + bp(R.normal(0, 1, len(t)), 1500, 5000) * .25, .1, .2), q, .025); z = e_('back', 10); x, _ = sf.read(HERE / 'build/clips/clair2009.wav'); put(room(fade(x[int(3.0 * SR):int(6.6 * SR)], .6, 1.6)[None].repeat(2, 0), 2.6, 250, 3000, 5), z - .1, .55)
    s = T['end']; put(np.stack([crackle(k_('end', 'woof')[0] - s.start - .6, 9, .16, 22, 1.8)] * 2), s.start + .7); return b.x + room(b.x, 1.1, 250, 5000, 7) * .16

# ---------------------------------------------------------------- everything
def duck(v, depth=1.05): e = np.sqrt(np.maximum(flt(v ** 2, 2.0, 'low', 1), 0)); e = np.maximum(e, np.roll(e, -int(.12 * SR))); return 1 / (1 + e / .05 * depth)
def limit(x, top=.70):
    """Turns the loudest moments down, a few milliseconds ahead of time."""
    from scipy.ndimage import maximum_filter1d, uniform_filter1d
    p = maximum_filter1d(np.abs(x).max(0), 481); return x * uniform_filter1d(np.minimum(1, top / np.maximum(p, 1e-9)), 481)
def master(x, lufs=-16.):
    k = np.arange(L) / SR; x = x * np.minimum(k / .05, 1) * np.clip((DUR - k) / .8, 0, 1)
    for _ in range(3):
        sf.write(HERE / 'build/premix.wav', x.T, SR, 'FLOAT'); e = sp.run(['ffmpeg', '-hide_banner', '-i', str(HERE / 'build/premix.wav'), '-af', 'ebur128', '-f', 'null', '-'], capture_output=True).stderr.decode(errors='replace'); I = float(e[e.rindex('Summary:'):].split('I:')[1].split()[0]); x = limit(x * db(lufs - I))
        if abs(lufs - I) < .15: break
    sf.write(HERE / 'build/mix.wav', x.T, SR, 'PCM_24'); (HERE / 'build/premix.wav').unlink(); print(f'mix: {DUR:.1f} s, last correction {lufs - I:+.1f} dB, peak {np.abs(x).max():.2f}')
def demos():
    b = Bus(3); q = np.zeros(L)
    for s in TL['S']:
        for l in s.lines:
            if l['clip']: x, _ = sf.read(HERE / f"build/clips/{l['clip']}.wav", always_2d=True); b.put(x.T if x.shape[1] == 2 else x[:, 0] / 1.3 * 2 ** .5, l['start'], 1.15); i, j = int(l['start'] * SR), int(l['end'] * SR); q[max(i, 0):j] = 1 if l['clip'] not in ('open', 'band1', 'band2', 'band3') else 0
    return b.x, q
if __name__ == '__main__':
    from concurrent.futures import ThreadPoolExecutor
    v = narrator()
    with ThreadPoolExecutor(3) as ex: m, n, d = (f.result() for f in (ex.submit(music), ex.submit(noises), ex.submit(demos)))
    dem, busy = d; keep = 1 - np.clip(flt(busy, 3.0, 'low', 1) * 1.15, 0, 1); dk = duck(v); x = m * dk * keep + n * (.55 + .45 * dk) + dem + v; i = int((STEREO - .001) * SR); x[:, :i] = x[:, :i].mean(0)
    said = np.abs(v) > .01; l_ = lambda y: round(20 * np.log10(rms(y)), 1); print('voice', l_(v[said]), '| music under it', l_((m * dk * keep)[:, said]), '| noises', l_(n)); master(x)
