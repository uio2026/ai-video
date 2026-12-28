"""The sound: ten short figures on plucked strings, one for each place, and what goes on in the house.

The ten figures in a row are the tune. On the third walk each one comes before the thing that it belongs to. On the fourth walk the tune is
played backwards, note for note, so every figure begins and ends on a note of its chord and the chords make sense from either side.
"""
import subprocess as sp
from concurrent.futures import ProcessPoolExecutor
import numpy as np, soundfile as sf
from band import *
from look import timeline
import scenes
TL = timeline(); T = TL['by']; DUR = TL['duration']; L = int(DUR * SR); Q = .55       # one beat
# (bass, chord, the four notes of the figure)
FIG = [('G2', 'G3 B3 D4', 'G4 B4 D5 B4'), ('D2', 'F#3 A3 D4', 'A4 D5 F#5 A4'), ('E2', 'G3 B3 E4', 'G4 E5 D5 B4'), ('C3', 'G3 C4 E4', 'E5 C5 G4 E4'), ('G2', 'G3 B3 D4', 'D5 G5 B5 D5'),
       ('C3', 'G3 C4 E4', 'G4 C5 E5 G5'), ('A2', 'A3 C4 E4', 'E5 C5 A4 E4'), ('D2', 'F#3 A3 D4', 'F#4 A4 C5 D5'), ('E2', 'G3 B3 E4', 'B4 E5 G5 E5'), ('G2', 'G3 B3 D4', 'D5 B4 D5 G5')]
FIG = [(midi(a), [midi(x) for x in b.split()], [midi(x) for x in c.split()]) for a, b, c in FIG]; N = {}
def put(layer, t, k, v, l):
    if 0 <= t < DUR: N.setdefault(layer, []).append((float(t), int(k), int(v), float(l)))
def figure(i, t, v=1., back=False, how=('lute',), step=Q / 2, ring=2.6):
    b, c, m = FIG[i]; m = m[::-1] if back else m
    for k, x in enumerate(m): [put(h, t + k * step, x + (12 if h == 'harp' else 0), (76 if k in (0, 3) else 66) * v, ring - k * step) for h in how]
def bed(i, t, beats=6, v=1., play=('bass', 'guitar')):
    b, c, _ = FIG[i]
    if 'bass' in play: put('bass', t, b, 74 * v, 2.6 * Q); beats > 4 and put('bass', t + 3 * Q, b + 7 if b < 43 else b - 5, 60 * v, 2.2 * Q)
    if 'guitar' in play: [put('guitar', t + (k + 1) * Q, c[k % 3], 46 * v, 1.6 * Q) for k in range(beats - 1) if k % 3 != 2]; 
    if 'pad' in play: [put('pad', t, x, 44 * v, beats * Q) for x in c]
    if 'tamb' in play: [put('kit', t + k * Q, 54 if k % 3 else 41, (26 if k % 3 else 40) * v, .1) for k in range(beats)]
def music():
    s = lambda i: T[i].start; c = lambda i, *k: T[i].start + T[i].c(*k); e = lambda i, k: T[i].start + T[i].e(k)
    figure(0, .5, .8); [figure(i, e('cold', 2) + 2.2 + 2.2 * k, .34, ring=2.) for k, i in enumerate((3, 6, 2))]                       # the wait
    t = s('title') + .9
    for k, i in enumerate((0, 1, 2, 3, 4)): figure(i, t + k * 3.3, .95, how=('lute', 'harp') if i == 4 else ('lute',)); bed(i, t + k * 3.3, 6, .85)
    E = T['empty']; [(figure(i, E.start + E.c(i + 1) + .15, .85, ring=3.2), bed(i, E.start + E.c(i + 1) + .15, 3, .6, ('bass',))) for i in range(10)]; z = c('empty', 11); [bed(i, z + k * 3.3, 6, .7, ('pad', 'guitar')) for k, i in enumerate((5, 0))]
    P = T['poet']; [([put('pad', P.start + .4 + k * 5.2, x, 40, 5.3) for x in C], put('cello', P.start + .4 + k * 5.2, C[0] - 12, 50, 5.1)) for k, C in enumerate([(52, 55, 59), (48, 52, 55), (45, 52, 57), (47, 50, 54), (52, 55, 59), (48, 55, 60), (45, 52, 57), (50, 54, 57), (43, 50, 59)]) if .4 + k * 5.2 < P.dur - 3]
    F = T['full']; at_ = {1: 0, 2: 1, 3: 2, 4: 3, 5: 4, 6: 4, 7: 5, 8: 6, 9: 7, 10: 8, 11: 9, 12: 0}; [figure(i, F.start + .3 + 3.3 * k, .8) or bed(i, F.start + .3 + 3.3 * k, 6, .8, ('bass', 'guitar', 'tamb')) for k, i in enumerate((0, 5)) if .3 + 3.3 * k < F.c(1) - 1]
    for l, i in at_.items():
        a = F.start + F.c(l) - .1; b = F.start + (F.c(l + 1) if l < 12 else F.dur - .5); n = max(round((b - a) / (3 * Q)), 1); st = (b - a) / n; figure(i, a, 1., how=('lute', 'harp') if i == 4 else ('lute',))
        for k in range(n):
            u = a + k * st; r = st / 3; bs, ch, m = FIG[i]; put('bass', u, bs + (7 if k % 2 and bs < 43 else 0), 72, 2 * r); [put('guitar', u + (q + 1) * r, x, 44, r) for q in range(2) for x in ch[q:q + 2]]; [put('kit', u + q * r, 54 if q else 41, 24 if q else 38, .1) for q in range(3)]
            if k and k % 2 == 0: figure(i, u, .62, how=('mandolin',), step=r / 2, ring=2 * r)
    A = T['ask']; [bed(i, A.start + .3 + 3.3 * k, 6, .5, ('pad',)) for k, i in enumerate((3, 9)) if 3.3 * k < A.c(1) - 1]
    for i in range(10): a = A.start + A.e(i + 1) + .55; figure(i, a, .9, ring=2.8); figure(i, a + 2.35, .8, how=('harp',), step=.07, ring=2.); put('bass', a + 2.35, FIG[i][0], 80, 1.8)
    X = T['test']; [bed(i, X.start + .5 + 3.3 * k, 6, .62, ('guitar', 'bass')) for k, i in enumerate([0, 2, 3, 1] * 5) if .5 + 3.3 * k < X.dur - 3.4]
    B = T['back']; M = scenes.marks(B); bed(9, B.start + .4, 6, .6, ('pad',))
    for k in range(10):
        i = 9 - k; a = B.start + M[k]; bed(i, a, 6, .95, ('bass', 'guitar', 'tamb')); figure(i, a, 1., True, step=Q / 2, ring=1.8); figure(i, a + 3 * Q, .75, True, how=('mandolin',), step=Q / 2, ring=1.4)
    a = B.start + M[9] + 3.3; figure(0, a, .8, True); bed(0, a, 6, .8); [bed(i, c('back', 1) + 3.3 * k, 6, .6, ('pad', 'guitar')) for k, i in enumerate((2, 0)) if 3.3 * k < B.dur - B.c(1) - 3]
    G = T['good']; K = [0, 5, 6, 1, 2, 3, 7, 0]; [(bed(i, G.start + .4 + 3.3 * k, 6, .62, ('guitar', 'bass', 'pad') if k % 4 > 1 else ('guitar', 'bass')), k % 3 == 0 and figure(i, G.start + .4 + 3.3 * k, .5)) for k, i in enumerate(K * 3) if .4 + 3.3 * k < G.c(3) - 2]
    q = G.start + G.c(3, 1); [figure(i, q + .22 * i + .1, .5 - .03 * i, step=.11, ring=1.2) for i in range(10)]
    Z = T['keys']; [bed(i, Z.start + .3 + 3.3 * k, 6, .7, ('guitar', 'bass')) for k, i in enumerate((0, 1)) if 3.3 * k < Z.c(1) - 1]; a = Z.start + Z.c(3); [bed(i, a + 3.3 * k, 6, .7, ('guitar', 'bass')) for k, i in enumerate((5, 3))]; a = c('keys', 4) + 1.0; O = [0, 1, 4, 9, 0]
    for k, i in enumerate(O[:3]): figure(i, a + 3.3 * k, .8); bed(i, a + 3.3 * k, 6, .75)
    z = a + 9.9; [put('lute', z + .16 * k, x, 66, 4) for k, x in enumerate((55, 59, 62, 67, 71, 74))]; put('bass', z, 31, 72, 4)
PROG = dict(lute=(24, .12, -23), mandolin=(25, -.45, -31), guitar=(24, -.30, -29), harp=(46, .35, -27), bass=(32, 0, -25), pad=(49, 0, -32), cello=(42, -.15, -29), kit=(128, .2, -36))
def even(x, dbfs):
    e = np.sqrt((x[:, :x.shape[1] // 2400 * 2400] ** 2).mean(0).reshape(-1, 2400).mean(1)); e = e[e > e.max(initial=0) * .06]; return x * (db(dbfs) / np.sqrt((e ** 2).mean()) if len(e) else 0.)
def layer(a): nm, notes = a; prog, p, lv = PROG[nm]; x = play((prog, notes, DUR)); g = np.array([[np.cos((p + 1) * np.pi / 4)], [np.sin((p + 1) * np.pi / 4)]]) * 1.414; return even(x * g, lv)

# ---------------------------------------------------------------- the house
rnd = lambda R, d: R.normal(0, 1, len(tt(d)))
def step(R): t = tt(.22); return np.sin(2 * np.pi * 95 * t) * np.exp(-t * 60) * .5 + bp(rnd(R, .22), 500, 3800) * np.exp(-t * 48) * .7 + bp(rnd(R, .22), 1500, 6000) * np.exp(-((t - .07) / .03) ** 2) * .16
def creak(R, d=1.8, f0=240, f1=420): t = tt(d); f = f0 + (f1 - f0) * t / d + 30 * np.sin(t * 7); ph = np.cumsum(f) / SR; x = np.sign(np.sin(2 * np.pi * ph * .12)) * 0 + ((ph * 1.) % 1 < .06) * R.uniform(.5, 1, len(t)); return bp(x, 500, 3000) * np.sin(np.pi * t / d) ** .5
def jingle(R, d=.9, n=9): t = tt(d); o = np.zeros(len(t)); [o.__iadd__(np.where(t > a, np.exp(-(t - a) * R.uniform(9, 20)) * np.sin(2 * np.pi * R.uniform(3300, 8800) * (t - a)), 0) * R.uniform(.3, 1)) for a in np.sort(R.uniform(0, d * .55, n * 2))]; return o
def splash(R, d=1.2): t = tt(d); o = bp(rnd(R, d), 400, 5000) * np.exp(-t * 5) * .5; [o.__iadd__(np.where(t > a, np.sin(2 * np.pi * (f * (t - a) + 260 * (t - a) ** 2)) * np.exp(-(t - a) * 22), 0) * .5) for a, f in zip(R.uniform(0, d * .7, 12), R.uniform(400, 1300, 12))]; return o
def squeak(d=.35, a=700, b=1250): t = tt(d); f = a + (b - a) * np.sin(np.pi * t / d); return np.sin(2 * np.pi * np.cumsum(f) / SR + .8 * np.sin(2 * np.pi * np.cumsum(f * 2) / SR)) * np.sin(np.pi * t / d) ** .7
def rice(R, d=2.4): t = tt(d); o = bp(rnd(R, d), 2500, 11000) * .25; k = R.integers(0, len(t) - 300, int(900 * d)); [o[i:i + 300].__iadd__(np.sin(2 * np.pi * f * np.arange(300) / SR) * np.exp(-np.arange(300) / 50) * .5) for i, f in zip(k, R.uniform(2200, 7000, len(k)))]; return o * np.sin(np.pi * np.clip(t / d, 0, 1) ** .6) 
def fwump(R): t = tt(.5); return bp(rnd(R, .5), 80, 900) * np.exp(-t * 14) + bp(rnd(R, .5), 900, 4000) * np.exp(-t * 30) * .4
def click(R, f=1500): t = tt(.09); return np.sin(2 * np.pi * f * t) * np.exp(-t * 90) + bp(rnd(R, .09), 2000, 8000) * np.exp(-t * 200) * .4
def twang(f, d=.7): t = tt(d); return sum(np.sin(2 * np.pi * f * k * t * (1 + .01 * np.exp(-t * 8))) / k * np.exp(-t * (4 + 2 * k)) for k in range(1, 7))
def snore(R):                                                     # a muted trumpet asleep: in, and out
    a, b = tt(1.5), tt(1.9); f = 58.3 * 2; x = np.tanh(3 * saw(f / 2, 1.5, 900) * (1 + .7 * np.sign(np.sin(2 * np.pi * 23 * a)))) * np.sin(np.pi * a / 1.5) ** 1.3; y = (saw(f * 2, 1.9, 1700) * .5 + bp(rnd(R, 1.9), 300, 1500) * .25) * np.sin(np.pi * b / 1.9) ** 2 * (1 + .25 * np.sin(2 * np.pi * 6 * b)); return np.concatenate([bp(x, 90, 1300), np.zeros(6000), bp(y, 180, 1800) * .7])
def pop_(f=420): t = tt(.16); return np.sin(2 * np.pi * (f * t + 900 * t ** 2)) * np.exp(-t * 26)
def noises():
    o = np.zeros((2, L + SR * 6)); R = np.random.default_rng(9)
    def add_(x, t, g, p=0.): i = max(int(t * SR), 0); x = np.asarray(x) / max(np.abs(x).max(), 1e-9); o[:, i:i + len(x)] += pan(x * g, p)[:, :o.shape[1] - i]
    # footsteps: the way that the camera goes
    for sid in ('title', 'empty', 'full', 'ask', 'back', 'keys'):
        S = T[sid]; far = 0.; last = None; side = 1
        for k in range(int(S.dur * 30)):
            e = np.array(scenes.SC[sid](S, k / 30)['eye'][:2]); d = 0. if last is None else float(np.linalg.norm(e - last)); last = e
            if d > .5: far = 0.; continue
            far += d
            if far > .74: far = 0.; side = -side; add_(step(R), S.start + k / 30, .085 * R.uniform(.8, 1.1), .12 * side)
    C = T['cold']; w = C.start + C.e(3); add_(jingle(R, .5, 2), w + 1.6, .010, -.6); add_(bp(rnd(R, .5), 600, 3000) * np.sin(np.pi * tt(.5) / .5), C.start + C.c(3) + 1.2, .02, -.4); add_(bp(rnd(R, .6), 600, 3000) * np.sin(np.pi * tt(.6) / .6), w + .7, .025, .4)
    I = T['title']; add_(creak(R, 2.4), I.start + 3.5, .085, .1); add_(fwump(R), I.start + 6.1, .05, .1)
    P = T['poet']; t = tt(4.); q = P.w(0, 'came'); add_(bp(rnd(R, 4.), 28, 130) * np.exp(-t * 1.1) * np.minimum(t / .15, 1), P.start + q, .10)
    F = T['full']; f = lambda *k: F.start + F.c(*k); g = lambda l, x, n=0: F.start + F.w(l, x, n)
    [add_(squeak(.30 + .1 * i, 520 + 90 * i, 900 + 150 * i), f(1, 1) + 1.5 + .42 * i, .035, .15) for i in range(3)]; add_(squeak(.5, 420, 300), f(2) - .9, .04, .2); [add_(twang(196 * 2 ** (k / 12)), f(2) + 1.2 + .42 * i, .030, (-1) ** i * .5) for i, k in enumerate((0, 4, 7, 5, 9, 12, 7, 11, 14))]
    add_(splash(R), f(3) + .9, .06, .4); add_(splash(R, .8), f(3, 1) + 2.4, .045, .4); [add_(bp(rnd(R, .12), 900, 5000) * np.exp(-tt(.12) * 40), f(4) + 1 + .7 * i, .02, -.3 + .2 * i) for i in range(4)]
    [add_(np.sin(2 * np.pi * 1760 * tt(1.6)) * np.exp(-tt(1.6) * 3.4) + .5 * np.sin(2 * np.pi * 4720 * tt(1.6)) * np.exp(-tt(1.6) * 6), x, .028, -.2) for x in (f(5) + 1.6, g(5, 'waving'))]
    [add_(squeak(.5, 380, 820), x, .035, .4) for x in (f(7) + 2.2, f(7, 1) + .2)]; add_(fwump(R), f(7, 1) + .9, .05, .4); [add_(snore(R), f(8) + x, .085, -.35) for x in (.9, 5.2)]
    add_(creak(R, .8, 300, 500), f(9, 1) - .5, .05, .3); add_(rice(R, 3.2), f(9, 1) - .2, .10, .3); add_(fwump(R), g(10, 'opened'), .14); add_(squeak(.4, 300, 420), f(10, 1) + .6, .03); [add_(click(R, 1200 + 60 * i), f(11) + 1.15 + .26 * i, .05, -.6 + .13 * i) for i in range(10)]
    A = T['ask']; h = lambda i: A.start + A.e(i) + 2.9; add_(squeak(.3, 520, 900), h(1), .035); [add_(twang(196 * 2 ** (k / 12)), h(2) - .1 + .13 * i, .03, (-1) ** i * .5) for i, k in enumerate((0, 4, 7, 12, 11, 7))]; add_(splash(R), h(3), .06, .4); [add_(pop_(300 + 90 * i), h(4) + .06 * i, .04, -.3) for i in range(4)]; add_(np.sin(2 * np.pi * 1760 * tt(1.4)) * np.exp(-tt(1.4) * 3.4), h(5), .03); add_(squeak(.4, 380, 820), h(6), .035, .4); add_(snore(R), A.start + A.e(7) + .25, .06, -.35); add_(pop_(), h(7), .04, -.3); add_(rice(R, 1.6), h(8), .08, .3); add_(fwump(R), h(9), .13); [add_(click(R, 1200 + 60 * i), h(10) + .13 * i, .045, -.6 + .13 * i) for i in range(10)]
    B = T['back']; M = [B.start + m + .75 for m in scenes.marks(B)]; [add_(click(R, 1700 - 60 * i), M[0] + .09 * i, .04, .6 - .13 * i) for i in range(10)]; add_(fwump(R), M[1], .12); add_(rice(R, 1.1), M[2] - .2, .07, -.3); add_(snore(R)[int(1.5 * SR):], M[3], .05, .3); add_(squeak(.35, 380, 820), M[4], .035, -.4); add_(np.sin(2 * np.pi * 1760 * tt(1.4)) * np.exp(-tt(1.4) * 3.4), M[5], .03); [add_(pop_(300 + 90 * i), M[6] + .05 * i, .04, .3) for i in range(4)]; add_(splash(R, .9), M[7], .055, -.4); [add_(twang(196 * 2 ** (k / 12)), M[8] - .1 + .1 * i, .03, (-1) ** i * .5) for i, k in enumerate((14, 11, 7, 4, 0))]; add_(squeak(.3, 520, 900), M[9], .035)
    G = T['good']; add_(squeak(.35, 520, 800), G.start + G.c(2) - .75, .03)
    Z = T['keys']; a = Z.start + Z.e(1) + .35; add_(jingle(R, 1.0, 6), a + .75, .055, .15); add_(jingle(R, .8, 3), a + 3.1, .03, .15); z = Z.start + Z.c(4) - .5; add_(jingle(R, .9, 9), z - .75, .07, .2); add_(creak(R, 1.1, 420, 260), z + .1, .07); add_(fwump(R), z + 1.25, .16); [add_(click(R, f), z + 1.75 + x, .09) for f, x in ((900, 0), (650, .16))]
    # outside: the sea a long way down, and cicadas when it is hot
    n = o.shape[1]; k = np.arange(n) / SR; sea = np.stack([bp(R.normal(0, 1, n), 120, 900) for _ in range(2)]); sea *= (.55 + .45 * np.sin(2 * np.pi * k / 7.3) * np.sin(2 * np.pi * k / 11.9 + 1)); cic = np.stack([bp(R.normal(0, 1, n), 4200, 6200) for _ in range(2)]) * (.5 + .5 * np.sign(np.sin(2 * np.pi * 31 * k))) * (.6 + .4 * np.sin(2 * np.pi * k / 3.1)); e = np.zeros(n // 1600 + 1); ho = np.zeros_like(e)
    for i in range(len(e)):
        u = i / 30
        if u < DUR: S = at_shot(u); K = scenes.SC[S.id](S, u - S.start); x, y = K['eye'][:2]; out = max(np.clip((.6 - x) / 1.5, 0, 1), np.clip((x - 32.6) / 1.5, 0, 1), float(y < -8)); e[i] = .12 + .88 * out; ho[i] = e[i] * {'noon': 1., 'late': .45, 'morning': .12, 'dusk': 0.}[K['light']]
    sm = lambda v: np.interp(k, np.arange(len(v)) / 30, np.convolve(v, np.ones(15) / 15, 'same')); o += sea / rms(sea) * db(-41) * sm(e) + cic / rms(cic) * db(-47) * sm(ho)
    return (o + room(o, .8, 250, 6000, 3) * .30)[:, :L]
from look import at as at_shot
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
    music(); v, _ = sf.read(HERE / 'build/voice.wav'); v = np.pad(v, (0, max(L - len(v), 0)))[:L]; v = flt(v, 70, 'high'); v = v / rms(v[np.abs(v) > .01]) * db(-19); hall = room(np.stack([v, v]), .45, 250, 5000, 11)
    with ProcessPoolExecutor(3) as ex: m = sum(ex.map(layer, N.items()))
    m = m * .92 + room(m, 1.5, 200, 6000, 5) * .26; n = noises(); d = duck(v); x = m * d * db(.6) + n * (.5 + .5 * d) + np.stack([v, v]) + hall * .07
    said = np.abs(v) > .01; q = lambda y: round(20 * np.log10(rms(y)), 1); print('voice', q(v[said]), '| music under it', q((m * d * db(.6))[:, said]), '| noises', q(n)); master(x)
