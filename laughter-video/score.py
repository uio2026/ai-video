"""A small club: piano, bass, vibraphone and a drummer who misses his cue: python score.py -> build/mix.wav

After every joke comes his rimshot, too late, too early or in the wrong place. Until the last one. The laughter before "It's a tape" is
one recording, played again and again and thin as an old tape; the laughter at the end is twenty people, one after another."""
from band import *
from crowd import LAUGHS, OUT, VOICES
from scenes import T, YELL
GM = dict(piano=0, bass=32, vibes=11, drums=128, muted=59, clarinet=71); P = {k: [] for k in GM}
def n(i, t, k, v=60, d=.3): P[i].append((t, k, v, d))
def c_(k, l, c=0): return T[k].start + T[k].c(l, c)
def e_(k, l): return T[k].start + T[k].e(l)
def w_(k, l, x, j=0): return T[k].start + T[k].w(l, x, j)
CH = [('F2', 'A3', 'C4', 'E4'), ('D2', 'A3', 'C4', 'F4'), ('G2', 'A#3', 'D4', 'F4'), ('C2', 'A#3', 'D4', 'E4'), ('A2', 'G3', 'C4', 'E4'), ('D2', 'F#3', 'C4', 'D#4'), ('G2', 'A3', 'A#3', 'F4'), ('C2', 'A#3', 'D#4', 'A4')]
TUNE = [('C5', 1), ('A4', .66), ('C5', .34), ('F5', 1.5), ('E5', .5), ('D5', 1), ('C5', 1), ('A4', 2), ('A#4', 1), ('D5', .66), ('F5', .34), ('A5', 1.5), ('G5', .5), ('E5', 1), ('D5', .66), ('A#4', .34), ('G4', 2), ('C5', .66), ('E5', .34), ('G5', 1), ('F5', .66), ('D#5', .34), ('D5', 1), ('C5', 1), ('A4', 1), ('F#4', 2), ('G4', .66), ('A#4', .34), ('D5', 1), ('F5', 1), ('E5', 1), ('F5', 4)]
def trio(t0, t1, v=56, beat=.44, lead='vibes', bar=0, drum=True, tune=True):
    j = 0
    while t0 + j * beat < t1 - .15:
        t, c, q = t0 + j * beat, CH[(j // 4 + bar) % 8], j % 4; m = midi(c[0]); n('bass', t, m + (0, 4 if c[0][0] in 'FCG' else 3, 7, 9)[q], v + 8, beat * .9); drum and (n('drums', t, 51, v - 14, .1), q % 2 and (n('drums', t + .66 * beat, 51, v - 24, .1), n('drums', t, 44, v - 16, .1)))
        if q in (1, 3) and t + .66 * beat < t1 - .1: [n('piano', t + (.66 * beat if q == 1 else 0), k, v - 18, .16) for k in c[1:]]
        j += 1
    p = -4. * bar
    for _ in range(4):
        for k, d in TUNE if tune else ():
            t = t0 + p * beat; t0 - .01 <= t < t1 - .15 and n(lead, t, k, v + 4, d * beat * .9); p += d
def rim(t, v=70, sp=.13, tss=True): n('drums', t, 38, v, .1); n('drums', t + sp, 41, v, .1); tss and (n('drums', t + 2 * sp + .05, 38, v + 8, .1), n('drums', t + 2 * sp + .05, 49, v, .9))
s = T['joke']; trio(s.start + .1, c_('joke', 0) - .5, 40, .5, bar=6, tune=False); rim(e_('joke', 0) + 2.1, 42, .19); n('drums', e_('joke', 1) + 1.75, 38, 40, .1); n('drums', e_('joke', 1) + 2.1, 38, 34, .1)
s = T['title']; trio(s.start + .1, s.end - .7, 76, .30, 'piano'); trio(s.start + .1, s.end - .7, 60, .30, 'vibes', drum=False); rim(s.end - .62, 80, .10)
s = T['count']; trio(s.start + .1, c_('count', 1, 2) - .3, 42, .50, tune=False); rim(c_('count', 0, 1) + 1.0, 44); trio(e_('count', 1) + 2.0, s.end - .2, 42, .46, 'clarinet')
s = T['company']; trio(s.start + .1, s.end - .2, 44, .44, 'vibes', 2); s = T['rat']; trio(s.start + .1, c_('rat', 0, 2) - .1, 40, .48, tune=False, bar=4); rim(e_('rat', 0) + 2.55, 46); trio(c_('rat', 1), s.end - .2, 40, .48, 'clarinet', 4)
s = T['tickle']; trio(s.start + .1, c_('tickle', 1) - .2, 40, .46, 'vibes', 0); rim(c_('tickle', 1, 1) - .32, 40)
s = T['theories']; X = [c_('theories', i) for i in (1, 3, 5, 7)]; Y = [c_('theories', i) for i in (2, 4, 6, 8)]; [n('muted', x - .34 + .13 * i, k, 64, .12) for x in X for i, k in enumerate(('C4', 'F4', 'A4'))]; trio(s.start + .1, X[0] - .5, 42, .44, tune=False); [trio(a, b - .5, 40, .46, tune=False, bar=2 * i) for i, (a, b) in enumerate(zip((e_('theories', 2) + .3, e_('theories', 4) + 1.0), X[1:3]))]; rim(e_('theories', 1) + .08, 60); rim(Y[1] - .40, 44); rim(c_('theories', 6, 1) - .45, 44); n('drums', e_('theories', 8) + 2.2, 49, 36, .6); trio(c_('theories', 9) - .1, s.end - .2, 42, .46, 'clarinet', 4)
s = T['tape']; [rim(t, 58, .11) for t in (w_('tape', 0, 'doctor') + .5, w_('tape', 0, 'me') + .35, e_('tape', 0) + .1)]; trio(c_('tape', 2) - .2, s.end - .3, 40, .48, 'vibes', 2)
s = T['lose']; trio(s.start + .1, c_('lose', 0, 1) - .1, 38, .5, tune=False); n('drums', c_('lose', 1) + .3, 38, 50, .1); y = T['again'].start + YELL(T['again']); rim(y + .52, 104, .115); q = c_('again', 1) - .1; trio(q, T['again'].end - .2, 44, .46, 'piano', 4); s = T['credit']; trio(s.start + .1, s.end - 1.6, 78, .29, 'piano'); trio(s.start + .1, s.end - 1.6, 62, .29, 'vibes', drum=False); rim(s.end - 1.45, 92, .11); [n('piano', s.end - 1.14, k, 76, 1.) for k in ('F2', 'C3', 'A3', 'E4', 'G4')]
def person(name): x, _ = sf.read(OUT / f'{name}.wav'); return resample_poly(x, 2, 1)
def tape_laugh():
    """The one recording: eleven people, three seconds, thin and a little unsteady."""
    R = np.random.default_rng(3); o = np.zeros(int(3.1 * SR))
    for i in range(26): x = person(f'laugh-{VOICES[(i * 7) % 20]}-{i % 3}'); a = int(R.uniform(0, 1.3) * SR); m = min(len(x), len(o) - a); o[a:a + m] += x[:m] * R.uniform(.5, 1.)
    t = np.arange(len(o)); o = np.interp(t + 34 * np.sin(2 * np.pi * 5.1 * t / SR) + 90 * np.sin(2 * np.pi * .7 * t / SR), t, o); o = bp(np.tanh(o / rms(o) * .55), 420, 3300) * env(tt(3.1), 3.1, .12, .5); return o / rms(o) * .05
def noises(_):
    b = Bus(11); R = b.R; q = tt(DUR); b.put(bp(R.normal(0, 1, len(q)), 150, 1600) * .8, 0, .0042, 0, .1); TL = tape_laugh(); end_ = c_('tape', 1, 1)
    hiss = lambda t, d: b.put(bp(R.normal(0, 1, int(d * SR)), 2500, 9000) * env(tt(d), d, .02, .05), t, .006, 0, 0)
    def tape(t, g=1., d=3.1, off=0.): x = TL[int(off * SR):int((off + d) * SR)] * env(tt(d), d, .01, .03)[:len(TL[int(off * SR):int((off + d) * SR)])]; b.put(x, t, g, 0, .06); hiss(t - .1, d + .15)
    def clink(t, g=.1, p=0., f=2500): b.put(add(bell(f * R.uniform(.9, 1.15), .7, .6), tick(R, f * 1.6, .01, .4)), t, g, p, .4)
    def cough(t, g=.12, p=.4): [b.put(bp(R.normal(0, 1, int(.13 * SR)), 350, 2100) * np.exp(-tt(.13) * 26) * (1 + .6 * np.sign(np.sin(2 * np.pi * 95 * tt(.13)))), t + k, g * a, p, .5) for k, a in ((0, 1.), (.28, .8))]
    def napkin(t): b.put(paper(R, .5, 1, 900, 6000), t, .22, .2, .15)
    [napkin(T[k].start + .02) for k in ('title', 'count', 'company', 'rat', 'tickle', 'theories', 'tape', 'lose', 'credit')]; [clink(t, .035, R.uniform(-.8, .8), R.uniform(1800, 3400)) for t in R.uniform(1, DUR - 8, 16)]
    s = T['joke']; [b.put(add(thump(150, .06), tick(R, 600, .02, .5)), s.start + .55 + .4 * i, .14, -.5 + .06 * i, .3) for i in range(5)]; b.put(np.sin(2 * np.pi * 2350 * tt(.8)) * env(tt(.8), .8, .15, .3), c_('joke', 0) - .75, .03, 0, .5); cough(e_('joke', 0) + 1.15); clink(e_('joke', 1) + 1.0, .20, -.4, 1900); b.put(thump(190, .08), e_('joke', 1) + 1.0, .3, -.4, .3)
    def pen(t, d, g=.07): x = tt(d); b.put(bp(R.normal(0, 1, len(x)), 1500, 6000) * np.abs(np.sin(2 * np.pi * 4.3 * x)) ** .7 * env(x, d, .01, .04), t, g, .2, .05)
    [pen(w_('joke', 1, w), .5) for w in ('notice', 'complained', 'funny')]; pen(T['title'].start + .5, 1.6); pen(T['title'].start + 1.9, 1.); a, z = w_('count', 0, '1200') - .4, c_('count', 1) - .3; [pen(t, .07, .05) for t in np.linspace(a, z, 60)]
    tape(w_('count', 1, 'too') + .5, .85); tape(c_('company', 0, 1) - .2, .35, 1.2, .5); tape(e_('theories', 2) + .15, .8, 1.5, .3); tape(e_('theories', 4) + .35, .8, 1.4, .3); cough(e_('theories', 6) + .7, .10, -.5); cough(e_('theories', 8) + 1.3, .12, .5)
    s = T['theories']; b.put(add(whoosh(R, .35, 300, 1800, .5), thump(90, .3)), e_('theories', 1) + .10, .35, .2, .3); y = tt(.4); b.put(np.sin(2 * np.pi * np.cumsum(1500 - 1000 * y / .4) / SR) * env(y, .4, .01, .1), e_('theories', 1) + .05, .05, .2, .3); y = tt(1.7); f = np.interp(y, [0, .7, 1.7], [900, 2350, 2300]); b.put((np.sin(2 * np.pi * np.cumsum(f) / SR) + .25 * bp(R.normal(0, 1, len(y)), 1500, 5000)) * env(y, 1.7, .5, .15), e_('theories', 3) + .1, .035, .2, .4); a = c_('theories', 6) - .1; z = c_('theories', 7) - .4; y = tt(z - a); b.put(bp(R.normal(0, 1, len(y)), 900, 7000) * env(y, z - a, .3, .3), a, .035, .2, .1); y = tt(.35); b.put(np.sin(2 * np.pi * np.cumsum(300 + 900 * y / .35) / SR) * env(y, .35, .01, .1), w_('theories', 5, 'another'), .09, .2, .3)
    def chirps(t, d, hi=1.):
        while t < d: k = tt(R.uniform(.05, .11)); f0 = R.uniform(1700, 3000) * hi; f = f0 * (1 + R.uniform(.05, .35) * np.sin(np.pi * np.arange(len(k)) / len(k) * R.uniform(1, 2.5))); b.put(np.sin(2 * np.pi * np.cumsum(f) / SR) * env(k, len(k) / SR, .008, .02), t, .07, .1, .3); t += R.uniform(.07, .17)
    chirps(e_('rat', 0) + .25, e_('rat', 0) + 2.45); chirps(c_('rat', 1, 2) + 1.4, T['rat'].end - .15)
    y = c_('tickle', 1, 1) + 1.0; [b.put(np.sin(2 * np.pi * 4100 * tt(.05)) * np.sin(np.pi * tt(.05) / .05) * (1 + .5 * np.sin(2 * np.pi * 90 * tt(.05))), y + .5 * i + .065 * j, .022, -.5, .4) for i in range(4) for j in range(4)]
    s = T['tape']; [tape(t, g, d) for t, g, d in ((w_('tape', 0, 'doctor') + .28, .9, .95), (w_('tape', 0, 'me') + .15, 1.0, 1.15), (e_('tape', 0) + .02, 1.5, 2.5))]; t0 = w_('tape', 1, 'tape'); x = TL; k = np.arange(int(2.4 * SR)) / SR; pos = np.cumsum(np.interp(k, [0, .5, 1.5], [1, .75, .02])) + .3 * SR; b.put(np.interp(pos, np.arange(len(x)), x) * np.interp(k, [0, .1, 1.3, 1.6], [0, 1, .9, 0]), t0 - .25, 1.1, 0, .06); b.put(add(tick(R, 700, .06), thump(110, .12)), t0 + 1.2, .35, 0, .2)
    # a room full of people
    def room_(t0, t1, dens, g=.045, seed=1):
        R2 = np.random.default_rng(seed); t = t0; i = seed
        while t < t1: u = (t - t0) / (t1 - t0); x = person(f'laugh-{VOICES[i % 20]}-{int(R2.integers(0, 3))}'); x = x / rms(x[np.abs(x) > .01]) * g * R2.uniform(.45, 1.1); b.put(x, t, 1., R2.uniform(-.85, .85), .35); i += 7; t += R2.exponential(1 / max(dens(u), .3))
    l = T['lose']; room_(c_('lose', 2) + 1.1, l.end + .5, lambda u: 1.2 + 9 * u ** 1.3, .038, 2); y = T['again'].start + YELL(T['again'])
    for i, v in enumerate(VOICES): x = person(f'next-{v}'); b.put(x / rms(x[np.abs(x) > .01]) * .062 * R.uniform(.8, 1.1), y + R.uniform(-.03, .06), 1., -.85 + 1.7 * i / 19, .35)
    room_(y + .55, y + 4.0, lambda u: 17 * (1 - u) + 2, .050, 3); room_(y + .75, y + 2.4, lambda u: 12, .045, 4); room_(e_('again', 1) + .1, T['again'].end + .4, lambda u: 5, .030, 5)
    c0 = y + 1.0; [b.put(bp(R.normal(0, 1, int(.02 * SR)), 900, 4200) * np.exp(-tt(.02) * 230), t, .16 * R.uniform(.5, 1.) * float(np.interp(t, [c0, c0 + .8, c0 + 2.6, c0 + 3.4], [.3, 1, .8, .0])), R.uniform(-.9, .9), .4) for t in R.uniform(c0, c0 + 3.4, 330)]; s = T['credit']; [b.put(bp(R.normal(0, 1, int(.02 * SR)), 900, 4200) * np.exp(-tt(.02) * 230), t, .11 * R.uniform(.5, 1.), R.uniform(-.9, .9), .4) for t in R.uniform(s.start, s.end - 1.2, 420)]; return b.dry, b.wet
if __name__ == '__main__':
    with ProcessPoolExecutor(1) as ex: f = ex.submit(noises, 0); I = band({k: (GM[k], P[k]) for k in P}, 4); fx = f.result()
    G = dict(piano=.8, bass=1.2, vibes=.8, drums=.75, muted=.6, clarinet=.65); PAN = dict(piano=-.35, vibes=.35, clarinet=.2, muted=.3, drums=.1, bass=-.1); pan = lambda x, p: x * np.array([[1 - max(p, 0)], [1 + min(p, 0)]])
    mus = sum(pan(I[k], PAN.get(k, 0.)) * G[k] for k in I); mus = mus * (.075 / rms(mus)); mus = mus + room(mus * .22, .9); v = voice(); v = v + room(np.stack([v, v]) * .10, .7)[0]; dk = duck(v, 1.4); sfx = fx[0] + room(fx[1], 1.0, seed=3) * .6; x = mus * dk * 1.0 + sfx * (.65 + .35 * dk) + v; master(x); sf.write(HERE / 'build/room.wav', sfx.T.astype('f4'), SR, 'PCM_24'); said_ = np.abs(v) > .01; q = lambda z: round(20 * np.log10(rms(z)), 1); y = T['again'].start + YELL(T['again']); print('voice', q(v[said_]), '| music under it', q((mus * dk)[:, said_]), '| effects', q(sfx), '| the room at the end', q(sfx[:, int(y * SR):int((y + 3) * SR)]))
