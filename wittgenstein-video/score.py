"""Music, sound effects and the mix.

The music is Schubert and Brahms from public-domain Mutopia MIDI files, played here on the sampled
Salamander grand with some rubato, shaped dynamics and pedal, and now and then whistled: Wittgenstein
was famous for his whistling. Effects are synthesised. Output: build/mix.wav, 48 kHz stereo.
"""
import subprocess, json, math, pathlib, sys
from concurrent.futures import ProcessPoolExecutor
import mido, numpy as np, soundfile as sf
from scipy.signal import butter, fftconvolve, resample_poly, sosfilt
import ink as I
HERE = pathlib.Path(__file__).parent
SR = 48000; PIANO = HERE / 'build/piano'
NOTES = {n: i for i, n in enumerate(['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B'])}
ROOTS = [12 * (o + 1) + NOTES[n] for o in range(9) for n in ('C', 'D#', 'F#', 'A') if 21 <= 12 * (o + 1) + NOTES[n] <= 108]
LAYERS = (3, 6, 9, 12)
_cache = {}
def sample(root, layer):
    if (root, layer) not in _cache:
        n = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B'][root % 12] + str(root // 12 - 1)
        a, sr = sf.read(PIANO / f'{n}v{layer}.wav', dtype='float32', frames=44100 * 9); _cache[root, layer] = a
    return _cache[root, layer]
def lp(x, f, o=2): return sosfilt(butter(o, f / (SR / 2), output='sos'), x, axis=0)
def hp(x, f, o=2): return sosfilt(butter(o, f / (SR / 2), 'high', output='sos'), x, axis=0)
def bp(x, a, b, o=2): return sosfilt(butter(o, [a / (SR / 2), b / (SR / 2)], 'band', output='sos'), x, axis=0)


def notes(name):
    """[(start s, length s, pitch, track)] with the file's own tempi."""
    m = mido.MidiFile(HERE / f'build/midi/{name}.mid'); tp = [(0, 500000)]
    for tr in m.tracks:
        k = 0
        for e in tr:
            k += e.time
            if e.type == 'set_tempo': tp.append((k, e.tempo))
    tp.sort(key=lambda x: x[0]); acc = [0.]
    for (k0, u0), (k1, _) in zip(tp, tp[1:]): acc.append(acc[-1] + (k1 - k0) * u0 / 1e6 / m.ticks_per_beat)
    ks = [k for k, _ in tp]
    def sec(k): i = np.searchsorted(ks, k, side='right') - 1; return acc[i] + (k - ks[i]) * tp[i][1] / 1e6 / m.ticks_per_beat
    out = []
    for j, tr in enumerate(m.tracks):
        k, on = 0, {}
        for e in tr:
            k += e.time
            if e.type == 'note_on' and e.velocity: on.setdefault((e.channel, e.note), []).append(k)
            elif e.type in ('note_off', 'note_on') and on.get((e.channel, e.note)): s = on[e.channel, e.note].pop(0); out.append((sec(s), sec(k) - sec(s), e.note, j))
    return sorted(out)


def perform(ns, dur, start=0., rate=1., soft=.5, pedal=.35, seed=0, skip=()):
    """Play notes from `start` seconds into the piece for `dur` seconds."""
    g = np.random.default_rng(seed); out = np.zeros((int((dur + 6) * SR), 2), np.float32)
    ns = [((s - start) / rate, d / rate, p, j) for s, d, p, j in ns if s >= start - 1e-6 and (s - start) / rate < dur and j not in skip]
    groups = {}
    for n in ns: groups.setdefault(round(n[0], 2), []).append(n[2])
    for s, d, p, j in ns:
        ch = groups[round(s, 2)]; top, bot = p == max(ch), p == min(ch)
        ph = .5 + .5 * math.sin(s * .55) * .6                                    # slow swell over the phrases
        v = soft * (.8 + .4 * ph) * (1.18 if top else .95 if bot else .72) * (1 + .07 * g.normal())
        t = max(0, s + .035 * math.sin(s * .9) + g.normal() * .006 + (.012 if top and len(ch) > 2 else 0))
        root = min(ROOTS, key=lambda r: abs(r - p)); L = LAYERS[int(np.clip(v * 4, 0, 3))]; a = sample(root, L)
        f = 2 ** ((p - root) / 12) * 44100 / SR; n = min(int((d + pedal + .5) * SR), int(len(a) / f) - 2)
        if n < 100: continue
        x = np.arange(n) * f; i = x.astype(int); fr = (x - i)[:, None]; y = a[i] * (1 - fr) + a[i + 1] * fr
        r = int(min(.35, pedal + .1) * SR); r = min(r, n); y[-r:] *= np.linspace(1, 0, r)[:, None] ** 2
        k = int(t * SR); m = min(n, len(out) - k)
        if m > 0: out[k:k + m] += y[:m] * v * {3: 2.4, 6: 1.6, 9: 1.1, 12: .85}[L]
    return out


def whistle(ns, dur, start, rate, seed=0, up=0):
    """One voice, whistled: a wandering sine with breath, slides and vibrato."""
    g = np.random.default_rng(seed); N = int((dur + 1) * SR); f = np.zeros(N); a = np.zeros(N); last = None
    for s, d, p, _ in ns:
        t = (s - start) / rate
        if t < -1e-6 or t >= dur: continue
        i, j = int(t * SR), min(N, int((t + d / rate * .93) * SR)); hz = 440 * 2 ** ((p + up - 69) / 12)
        if j - i < 200: continue
        f[i:j] = hz; e = np.minimum(1, np.arange(j - i) / (.035 * SR)) * np.minimum(1, np.arange(j - i, 0, -1) / (.05 * SR)); a[i:j] = np.maximum(a[i:j], e * (.8 + .2 * g.random()))
    idx = np.where(f > 0, np.arange(N), 0); np.maximum.accumulate(idx, out=idx); f = f[idx]; f[f == 0] = 880
    k = int(.03 * SR); f = np.convolve(np.pad(f, (k, 0), 'edge'), np.ones(k) / k, 'valid')[:N]
    tt = np.arange(N) / SR; f = f * (1 + .006 * np.sin(math.tau * 5.4 * tt) + .002 * np.sin(math.tau * .7 * tt)); ph = np.cumsum(f) * math.tau / SR
    br = bp(g.normal(0, 1, N), 1200, 5000) * .10
    y = (np.sin(ph) + .05 * np.sin(2 * ph) + br) * lp(a, 40); return np.repeat(y[:, None], 2, 1).astype(np.float32)


def room(x, t=1.7, wet=.2, seed=1):
    g = np.random.default_rng(seed); n = int(t * SR); e = np.exp(-6.9 * np.arange(n) / n)[:, None]; ir = lp(hp(g.normal(0, 1, (n, 2)), 180), 4500) * e; ir[:int(.012 * SR)] = 0; ir /= np.sqrt((ir ** 2).sum(0))
    y = np.stack([fftconvolve(x[:, c], ir[:, c]) for c in (0, 1)], 1)[:len(x)]; return x * (1 - wet * .4) + y * wet


# ---------- effects ----------
G = np.random.default_rng(5)
def T(d): return np.arange(int(d * SR)) / SR
def clang(k=1., f0=620, d=1.6):
    t = T(d); return sum(a * np.sin(math.tau * f0 * r * t + r) * np.exp(-t * q) for r, a, q in ((1, .5, 3), (2.76, .4, 5), (5.4, .28, 8), (8.93, .2, 13), (11.3, .1, 20))) * k + bp(G.normal(0, 1, len(t)), 2000, 8000) * np.exp(-t * 90) * .5 * k
def thud(f=70, d=.5, k=1.): t = T(d); return np.sin(math.tau * (f * t + 30 * (1 - np.exp(-t * 20)) / 20)) * np.exp(-t * 11) * k + lp(G.normal(0, 1, len(t)), 700) * np.exp(-t * 32) * k
def slam(): y = thud(58, .7, 1.2); z = thud(120, .4, .5); k = int(.03 * SR); y[k:k + len(z)] += z; return y
def popp(f=420): t = T(.12); return np.sin(math.tau * (f * t + 900 * t * t)) * np.exp(-t * 38) * np.minimum(1, t * 900)
def tick(f=2400, k=1.): t = T(.05); return bp(G.normal(0, 1, len(t)), f * .6, min(f * 1.6, 20000)) * np.exp(-t * 130) * k
def whoosh(d=.6, a=300, b=2600): t = T(d); return bp(G.normal(0, 1, len(t)), a, b) * np.sin(math.pi * t / d) ** 2
def scratch(d=.6): t = T(d); return bp(G.normal(0, 1, len(t)), 2600, 7500) * (.35 + .65 * np.abs(np.sin(t * 24))) * np.minimum(1, (d - t) * 20) * .5
def buzz(d, f=205, wob=26, seed=0):
    t = T(d); g = np.random.default_rng(seed); n = np.interp(t, np.linspace(0, d, int(d * 5) + 2), g.normal(0, 1, int(d * 5) + 2)); ph = np.cumsum(f + wob * n) * math.tau / SR
    y = sum(np.sin(ph * k) / k ** .9 for k in range(1, 12)); am = .55 + .45 * np.interp(t, np.linspace(0, d, int(d * 3) + 2), g.random(int(d * 3) + 2)); return bp(y, 180, 4200) * am * np.minimum(1, t * 6) * np.minimum(1, (d - t) * 6) * .3
def crackle(d):
    y = lp(G.normal(0, 1, int(d * SR)), 220) * .10
    for _ in range(int(d * 9)): i = int(G.random() * (len(y) - 4000)); n = tick(1200 + 3500 * G.random(), .25 + .6 * G.random() ** 3); y[i:i + len(n)] += n
    return y
def murmur(d, n=9):
    y = np.zeros(int(d * SR))
    for i in range(n):
        t = T(d); f = 95 + 90 * G.random(); ph = np.cumsum(f * (1 + .1 * np.interp(t, np.arange(0, d + 1, .25), G.normal(0, 1, len(np.arange(0, d + 1, .25)))))) * math.tau / SR; s = np.sign(np.sin(ph)) * .3; env = np.interp(t, np.arange(0, d + 1, .14), np.clip(G.normal(.35, .5, len(np.arange(0, d + 1, .14))), 0, 1)); y += bp(s, 300 + 250 * G.random(), 1100 + 900 * G.random()) * env
    return y / n * 2
def steam(d): t = T(d); return bp(G.normal(0, 1, len(t)), 400, 5000) * np.exp(-t * 2.6 / d) * .5
def chug(d):
    y = np.zeros(int(d * SR)); t = 0.; dt = .16
    while t < d - .3: n = bp(G.normal(0, 1, int(.13 * SR)), 200, 1800) * np.exp(-T(.13) * 26); i = int(t * SR); y[i:i + len(n)] += n * (1 - t / d * .5); t += dt; dt *= 1.075
    return y
def ding(f=880, d=1.6): t = T(d); return sum(np.sin(math.tau * f * r * t) * np.exp(-t * q) * a for r, a, q in ((1, .5, 3), (2, .22, 4), (3.01, .12, 7)))
def rip(d=.8): t = T(d); return hp(G.normal(0, 1, len(t)), 900) * (.3 + .7 * (G.random(len(t)) > .6)) * np.interp(t, [0, .05, d * .7, d], [0, .6, 1, 0]) * .5


def effects(S, put):
    """put(sound, film time, gain, pan)"""
    C = lambda s, w, n=0: S[s].start + S[s].cue(w, n)
    st = lambda s, i=None: S[s].start + (0 if i is None else S[s].line(i)[0])
    for s in ('room', 'poker', 'again'): put(crackle(S[s].dur), S[s].start, .30, .35)
    put(murmur(S['room'].line(1)[0] + .3), st('room'), .5, 0); put(buzz(C('room', 'problems') - st('room') - .2, seed=1), st('room') + .2, .20, .1); 
    put(clang(.35, 760, 1), C('poker', 'picks') + .3, .35, .4); [put(whoosh(.3, 500, 3000), C('poker', 'picks') + 1.2 + i * .42, .16, .3) for i in range(7)]
    put(clang(1.), C('poker', 'threw') + .55, .5, .2); put(clang(.4, 700, .8), C('poker', 'threw') + .78, .4, .1); put(slam(), C('poker', 'threw') + 2.3, .75, -.6); put(murmur(2.4), C('poker', 'threw') + .6, .5, 0)
    for i in range(3): put(popp(360 + 60 * i), S['versions'].start + S['versions'].line(i)[0] - .15, .3, -.5 + .5 * i)
    put(steam(1.2), C('versions', 'cold') - .1, .35, .5); put(murmur(S['versions'].end - st('versions', 3), 14), st('versions', 3), .55, 0); [put(popp(380 + 40 * i), st('versions', 3) - .05 + i * .2, .18, -.8 + i * .27) for i in range(7)]
    e = S['title'].start + S['title'].line(1)[1] + .35; put(buzz(1.4, seed=3), e + .85, .25, .1)
    [put(tick(900 + 90 * i, .7), C('vienna', 'youngest') + i * .09, .3, .1 + i * .08) for i in range(9)]; [put(thud(85 + 9 * i, .5), C('vienna', 'grand') - .25 + i * .16 + .32, .38, -.8 + i * .26) for i in range(7)]
    [put(steam(.7), C('brothers', 'three') + .5 + i * .75, .07, -.4 + i * .2) for i in range(3)]; b = C('brothers', 'ten') - .4; [put(tick(700 + 60 * (i % 5), 1), b + .2 + i * .14, .3, 0) for i in range(14)]; [put(tick(1500, .8), b + 2.9 + i * .23, .28, .1) for i in range(max(0, int((S['brothers'].end - b - 2.9) / .23)))]
    put(whoosh(3.4, 200, 900), st('kite'), .22, .3); d = S['kite'].line(2)[0] - S['kite'].cue('patented'); t = T(d); put(np.sin(np.cumsum(60 + 90 * t / d) * math.tau / SR * 1.) * .25 + bp(G.normal(0, 1, len(t)), 150, 900) * (.4 + .6 * np.abs(np.sin(np.cumsum(1.2 + 4 * t / d) * math.tau / SR))) * .5, C('kite', 'patented'), .22, 0)
    t = T(2.4); put(np.sin(np.cumsum(900 * np.exp(-t * .9)) * math.tau / SR) * np.minimum(1, (2.4 - t) * 2) * .5, st('kite', 2) + .3, .13, 0)
    [put(thud(150, .2, .8), st('rhino') + .35 + i * .2, .4, -.6) for i in range(3)]; lk = C('rhino', 'looked'); [put(thud(52, .4, 1), lk + .5 + i * .26, .5, .0 + i * .09) for i in range(int((C('rhino', 'rhinoceros', 1) + .55 - lk - .5) / .26))]; put(scratch(1.0), st('rhino', 4), .3, -.2); put(scratch(.8), C('rhino', 'think'), .3, 0)
    put(whoosh(.8), C('hippo', 'hippopotamus') - .1, .3, 0); put(popp(220), C('hippo', 'hippopotamus') + .5, .4, 0); put(popp(330), C('hippo', 'step') - .1, .35, .2); put(thud(80, .4), C('hippo', 'step') + .55, .4, .2)
    [put(lp(thud(40, 1.6, 1), 160), st('war') + x, g, p) for x, g, p in ((.6, .5, .5), (2.7, .35, -.4), (5.2, .4, .6), (8.6, .22, .2))]; [put(scratch(.5), st('war', 1) + i * .6, .22, 0) for i in range(3)]
    o = C('court', 'order'); put(popp(500), C('court', 'toy') - .1, .3, -.4); put(popp(560), C('court', 'doll') - .1, .3, .4); put(tick(1500, 1), o + .6, .6, 0); put(clang(.3, 1500, .5), o + .6, .3, 0)
    [put(tick(1700, 1), C('picture', w) - .1, .4, p) for w, p in (('fly', -.5), ('is', 0), ('poker', .4))]; put(thud(130, .25), C('picture', 'true') - .1, .4, .6); put(thud(100, .25), C('picture', 'false') - .1, .45, .6); put(buzz(5, seed=7), C('picture', 'not') - .1, .17, .3)
    [put(ding(f, 3), C('limits', 'show') - .3 + i * .22, .11, p) for i, (f, p) in enumerate(((1046, -.6), (1318, .6), (1568, .5)))]
    [put(tick(1900, .8), C('tractatus', 'numbered') - .3 + i * .13, .3, .1) for i in range(15)]; ld = C('tractatus', 'climb'); [put(thud(180 + 18 * i, .15, .6), ld + i * (C('tractatus', 'throw') - ld) / 6, .35, 0) for i in range(6)]; put(thud(70, .6), C('tractatus', 'throw') + .95, .6, -.4); put(clang(.2, 300, .5), C('tractatus', 'throw') + .95, .3, -.4)
    z = st('silence'); [put(tick(3200, .25), z + 1.6 + i * .085, .14, .5 - i * .025) for i in range(19)]; [put(tick(2600, .3), z + 4.75 + i * .14, .10, 0) for i in range(11)]; [put(tick(3200, .25), z + 6.8 + i * .085, .13, -i * .03) for i in range(14)]
    [put(scratch(.22), st('quit') + .5 + i * .28, .35, -.4 + i * .1) for i in range(7)]; [put(clang(.18, 1900 + 200 * (i % 3), .4), st('quit', 1) + 1.3 + i * .42, .3, .3) for i in range(9)]
    put(scratch(.7), C('house', 'handles') - .5, .28, -.4); put(scratch(.7), C('house', 'radiators') - .4, .28, .4); put(bp(G.normal(0, 1, int(1.5 * SR)), 90, 420) * (.5 + .5 * np.sin(T(1.5) * 50)), C('house', 'raised'), .30, 0); put(thud(95, .3), C('house', 'three') + .2, .4, 0)
    g = S['train'].cue('god') - .2; put(chug(g - .6), st('train'), .55, .2); put(steam(2.2), st('train') + g - .8, .5, -.3); [put(ding(f, 4), st('train') + g + i * .07, .13, 0) for i, f in enumerate((523, 659, 784, 1046, 1318))]; put(clang(.35, 1400, 1.2), C('train', 'doctorate') + 1.0, .4, 0)
    put(thud(160, .2), C('viva', 'tractatus') + .3, .4, .1); [put(thud(120, .12, .5), C('viva', 'worry') + .1 + i * .785, .3, .1) for i in range(3)]; put(thud(75, .4, 1.3), st('viva', 2), .7, -.2)
    [put(tick(1200, .8), C('gesture', 'apart') - .4 + i * .1, .25, -.4 + i * .13) for i in range(7)]; [put(whoosh(.22, 900, 6000), x, .32, 0) for x in (C('gesture', 'flicked') + .2, C('gesture', 'flicked') + 1.1, C('gesture', 'what') - .55, st('gesture', 2) + .05)]; put(rip(.5), st('gesture', 2) - .1, .35, .2); put(rip(.7), C('gesture', 'everyone') - .2, .45, .2); put(rip(1.4), C('gesture', 'picture') - .1, .55, 0)
    put(scratch(.35), C('tools', 'look') - .5, .4, 0); put(scratch(.35), C('tools', 'look') - .25, .4, 0); [put(clang(.22, f, .5), C('tools', w) + .05, .35, p) for w, f, p in (('hammer', 900, -.4), ('saw', 1500, -.1), ('pot', 500, .2))]
    f0 = C('slab', 'urgent') - .15; put(whoosh(.62, 300, 1500), f0, .35, .1); put(thud(48, .9, 1.4), f0 + .62, 1.0, .1); put(lp(G.normal(0, 1, SR), 900) * np.exp(-T(1) * 6), f0 + .62, .4, .1); put(thud(110, .25), st('slab', 0) + 1.6, .2, .5)
    [put(popp(330 + 60 * i), C('city', w) - .15, .3, p) for i, (w, p) in enumerate((('giving', -.5), ('telling', .5), ('thanking', -.6), ('cursing', .6), ('praying', .3)))]; put(buzz(S['city'].end - st('city', 1), seed=9), st('city', 1), .10, .1)
    [put(popp(400 + 50 * i), C('games', w) - .2, .32, p) for i, (w, p) in enumerate((('chess', -.4), ('football', .4), ('patience', -.4), ('child', .4)))]; put(popp(700), C('games', 'look'), .4, 0)
    [put(popp(300 + 40 * i), st('faces') + .1 + i * .13, .2, -.6 + (i % 4) * .4) for i in range(8)]
    put(popp(260), C('beetle', 'pain') - .1, .45, .4); [put(thud(200 + 30 * i, .15, .6), C('beetle', w, n), .4, p) for i, (w, n, p) in enumerate((('yours', 0, -.6), ('mine', 0, 0), ('might', 2, .6)))]; put(murmur(5, 12), st('beetle', 3), .4, 0)
    q = st('duck') + S['duck'].cue('duck') + .15
    for i in range(2): t = T(.22); put(bp(np.sign(np.sin(math.tau * (240 - 90 * t) * t)), 500, 2600) * np.sin(math.pi * t / .22) ** .6, q + .4 + i * .27, .22, .3)
    b = st('bottle'); put(buzz(S['bottle'].dur, 215, 20, 11), b, .26, 0); [put(tick(3800, 1.), b + i * 1.25 + .52, .5, .3) for i in range(int(S['bottle'].dur / 1.25))]
    r = C('cinema', 'then') - .15; put(bp(np.tile(tick(1400, 1), 1), 500, 3000), r, .3, 0); [put(tick(1300, .5), r + i * .062, .10, 0) for i in range(int((S['cinema'].end - r) / .062))]; [put(thud(210 - 40 * (i % 3 == 0), .07, .5), r + 1.0 + i * .13, .22, -.4 + (i % 14) * .06) for i in range(int((S['cinema'].end - r - 1) / .13))]
    [put(tick(5200, .35), st('hospital') + .4 + i * .19, .2, -.6 + i * .02) for i in range(25)]; put(whoosh(.5), C('hospital', 'not') + .3, .25, 0); put(clang(.4, 2300, .6), C('hospital', 'not') + .95, .4, .1)
    a = C('again', 'diagram') - 1.6; put(scratch(1.2), a + .2, .3, 0); [put(crackle(.6) * 3, C('again', 'stir') + i * .5, .35, .3) for i in range(2)]; [put(whoosh(.3, 500, 3000), C('again', 'point') - .4 + i * .42, .16, .1) for i in range(3)]; put(slam(), C('again', 'end') - .15 + .9, .75, -.5)
    w = st('way_out'); go = C('way_out', 'what') - .3; ex = st('way_out', 2) - .3; put(buzz(go - w, 215, 20, 21), w, .26, .1); [put(tick(3800, 1), w + i * 1.1 + .45, .45, .3 * (-1) ** i) for i in range(int((go - w) / 1.1))]; put(buzz(ex + 5.2 - go, 200, 14, 22) * np.interp(T(ex + 5.2 - go), [0, ex - go, ex + 5.2 - go], [1, .9, .15]), go, .26, -.2)
    y = np.zeros(int(7 * SR))
    for i in range(11): t = T(.16); k = int((i * .55 + .3 * G.random()) * SR); f = 2900 + 900 * G.random(); n = np.sin(math.tau * (f * t + 1600 * np.sin(t * 38) / 38)) * np.sin(math.pi * t / .16) ** 2; y[k:k + len(n)] += n
    put(y, ex + 3, .07, -.6); put(y, st('coda') + .3, .06, -.6); put(bp(G.normal(0, 1, int(.5 * SR)), 120, 500) * np.sin(math.pi * T(.5) / .5) ** 2, C('coda', 'probably') + 1.1, .6, -.3)     # a snort
    put(buzz(3.7, seed=31), st('credit') + .9, .15, 0)


# ---------- the programme ----------
def cues(S):
    """(piece, film start, film end, offset in the piece, tempo ratio, level, options)"""
    s = lambda k, d=0.: S[k].start + d
    c = lambda k, w, n=0: S[k].start + S[k].cue(w, n)
    return [
        ('MomentsNo3', s('room', .8), c('poker', 'threw') + .5, 0, .96, .62, {}),
        ('MomentsNo3', s('versions', .1), s('title', .2), 24.0, .96, .55, {}),
        ('MomentsNo3', S['title'].start + S['title'].line(1)[0] - .5, s('title', S['title'].dur + .5), 48.0, .8, .62, dict(soft=.4)),
        ('waltz-op39-15', s('vienna', .3), c('brothers', 'three') - .1, 0, .92, .66, dict(soft=.45)),
        ('waltz-op39-15', c('brothers', 'among'), s('kite', .0), 31.0, .92, .5, dict(soft=.4)),
        ('forelle', s('kite'), s('kite', S['kite'].dur - .6), 0, 1.05, .55, {}),
        ('forelle', s('rhino', .5), c('rhino', 'refused') + .2, 26.0, 1.0, .5, dict(whistle=1)),
        ('forelle', c('hippo', 'by') - .3, s('war', -.2), 52.0, 1.0, .5, dict(whistle=1)),
        ('SchubertF-D899-1-Impromptu', s('war', .2), s('court', -.2), 0, .95, .72, dict(soft=.45)),
        ('SchubertF-D935-2-Impromptu', s('court', .1), s('limits', .3), 0, 1.0, .6, dict(soft=.4)),
        ('SchubertF-D899-3-Impromptu', s('limits', .5), s('tractatus', .2), 0, 1.0, .6, dict(soft=.35, pedal=.6)),
        ('SchubertF-D899-1-Impromptu', s('tractatus', .3), S['tractatus'].start + S['tractatus'].line(3)[0] + .6, 3.6, 1.05, .6, dict(soft=.45)),
        ('Ungarische', s('quit', .2), s('school', .2), 0, 1.0, .55, {}),
        ('Ungarische', s('house', .3), s('train', -.3), 34.0, .92, .5, dict(soft=.4)),
        ('SchubertF-D733-1-TroisMarches', s('train', .3), s('gesture', -.1), 0, .92, .46, dict(soft=.42)),
        ('SchubertF-D764-DerMusensohn', c('gesture', 'picture') + .2, s('games', .1), 0, .92, .50, dict(whistle=1)),
        ('SchubertF-D257-Heidenroeslein', s('games', .2), s('beetle', .1), 0, 1.0, .55, dict(whistle=1)),
        ('Ungarische', s('beetle', .3), s('duck', 0), 0, .95, .48, dict(soft=.4)),
        ('SchubertF-D935-2-Impromptu', s('duck', .2), s('bottle', .4), 0, 1.0, .58, dict(soft=.38)),
        ('MomentsNo3', s('cinema', .3), s('hospital', S['hospital'].dur), 0, 1.0, .5, {}),
        ('intermezzo', s('end', .5), s('again', .4), 0, .88, .74, dict(soft=.38, pedal=.55)),
        ('SchubertF-D899-3-Impromptu', s('way_out', S['way_out'].line(1)[0] - .3), s('coda', .4), 0, 1.0, .72, dict(soft=.42, pedal=.6)),
        ('MomentsNo3', c('coda', 'probably') + .9, s('credit', S['credit'].dur), 0, .96, .6, dict(whistle=0)),
    ]
CHANT = {'forelle': 1, 'SchubertF-D764-DerMusensohn': 1, 'SchubertF-D257-Heidenroeslein': 1}
def play(cue):
    name, a, b, off, rate, lev, o = cue; d = b - a; ns = notes(name); w = CHANT.get(name)
    # begin on a note, not in the gap before one
    first = min(x[0] for x in ns if x[0] >= off - 1e-6); y = perform(ns, d, first, rate, o.get('soft', .5), o.get('pedal', .22), seed=int(a), skip=(w,) if w else ())
    rms = np.sqrt((y[:int(d * SR)] ** 2).mean()) + 1e-9; y = y / rms * .055
    if w: v = whistle([n for n in ns if n[3] == w], d, first, rate, up=12 if name != 'forelle' else 12); y[:len(v)] += v[:len(y)] * .050
    n = len(y); t = np.arange(n) / SR; y *= (np.minimum(1, t / .15) * np.clip((d + .7 - t) / 1.1, 0, 1))[:, None]
    return a, room(y, 1.8, .22) * lev


def main():
    S = {s.id: s for s in I.shots()}; N = int(I.timeline()['duration'] * SR); mus = np.zeros((N, 2)); fx = np.zeros((N, 2))
    with ProcessPoolExecutor(6) as ex:
        for a, y in ex.map(play, cues(S)): i = int(a * SR); n = min(len(y), N - i); mus[i:i + n] += y[:n]
    def put(x, t, g=1., pan=0.):
        i = int(t * SR); x = np.asarray(x) / (np.abs(x).max() + 1e-9) * g * .5; n = min(len(x), N - i)
        if n > 0: fx[i:i + n, 0] += x[:n] * math.cos((pan + 1) * math.pi / 4); fx[i:i + n, 1] += x[:n] * math.sin((pan + 1) * math.pi / 4)
    effects(S, put); fx = room(fx, .9, .12, 3)
    v, _ = sf.read(HERE / 'build/voice.wav'); v = np.pad(v, (0, max(0, N - len(v))))[:N]; v = hp(v, 75); v = v + .22 * hp(v, 3200); v *= .115 / np.sqrt((v[np.abs(v) > .01] ** 2).mean())
    env = np.convolve(np.abs(v), np.ones(4800) / 4800, 'same')[::480]; talk = np.clip(env / .02, 0, 1); k = np.ones(35) / 35; talk = np.convolve(np.convolve(talk, k, 'same'), k, 'same'); duck = np.interp(np.arange(N), np.arange(len(talk)) * 480, talk)
    mix = mus * 1.55 * (1 - .56 * duck)[:, None] + fx * .75 * (1 - .32 * duck)[:, None] + room(np.repeat(v[:, None], 2, 1), .5, .06, 9)
    mix *= np.minimum(1, np.arange(N, 0, -1) / (1.2 * SR))[:, None]
    mix = np.tanh(mix * 1.0 / .9) * .9; sf.write(HERE / 'build/mix_raw.wav', mix, SR, subtype='PCM_24')
    # lift to about -16 LUFS; the limiter only catches the few peaks
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(HERE / 'build/mix_raw.wav'), '-af', 'volume=2.3dB,alimiter=limit=0.82:attack=4:release=90:level=false:latency=true', '-ar', str(SR), '-c:a', 'pcm_s24le', str(HERE / 'build/mix.wav')], check=True)
    for n, x in (('music', mus), ('fx', fx)): sf.write(HERE / f'build/{n}.wav', np.clip(x, -1, 1), SR, subtype='PCM_16')
if __name__ == '__main__': main()
