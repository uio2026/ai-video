"""A night-club band that has gone home and left four people behind: python score.py -> build/mix.wav

The music breathes: one breath, in and out, takes five seconds, and every bar is one breath. The deeper the lift goes, the lower and
slower it gets; at the bottom there is only one note, three times in four seconds. On the dream floor the bars lose a beat now and then."""
from band import *
from scenes import T, night
GM = dict(vibes=11, bass=32, brush=128, piano=0, muted=59, clarinet=71, strings=49, celesta=8, organ=16, box=10); P = {k: [] for k in GM}; BAR = 5.0; BEAT = BAR / 4
def n(i, t, k, v=60, d=.5): P[i].append((t, k, v, d))
def c_(k, l, c=0): return T[k].start + T[k].c(l, c)
def e_(k, l): return T[k].start + T[k].e(l)
def w_(k, l, x, j=0): return T[k].start + T[k].w(l, x, j)
CH = [('C2', 'E3', 'B3', 'D4', 'G4'), ('A1', 'G3', 'C4', 'E4', 'B4'), ('D2', 'F3', 'C4', 'E4', 'A4'), ('G1', 'F3', 'B3', 'E4', 'A4'), ('E2', 'G3', 'D4', 'F#4', 'B4'), ('A1', 'G3', 'C#4', 'F4', 'A#4'), ('D2', 'F3', 'A3', 'E4', 'G4'), ('G1', 'F3', 'A#3', 'D#4', 'G#4')]
TUNE = [('G4', 1.5), ('B4', .5), ('D5', 2), ('C5', 1.5), ('B4', .5), ('G4', 2), ('A4', 1.5), ('C5', .5), ('E5', 2), ('D5', 3), ('B4', 1), ('B4', 1.5), ('D5', .5), ('F#5', 2), ('E5', 1.5), ('C#5', .5), ('A4', 2), ('F4', 1), ('A4', 1), ('C5', 1), ('E5', 1), ('D5', 4)]
def band_(t0, t1, v=52, up=0, lead='vibes', bar=0, beat=BEAT, brush=True, comp='piano', lv=8, tune=True):
    """Bass, brushes, a few chords, and somebody with the melody."""
    j = 0
    while t0 + 4 * beat * j < t1 - .3:
        t, c = t0 + 4 * beat * j, CH[(j + bar) % 8]
        for q, k in ((0, midi(c[0])), (2, midi(c[0]) + 7), (3.5, midi(c[0]) + 12)): t + q * beat < t1 - .1 and n('bass', t + q * beat, k + up, v + 12, beat * (1.8 if q < 3 else .4))
        for q in (.0, 2.5): [t + q * beat < t1 - .1 and n(comp, t + q * beat + .02 * i, midi(k) + up, v - 14, beat * 1.6) for i, k in enumerate(c[1:4])]
        if brush: [t + q * beat < t1 - .05 and n('brush', t + q * beat, k, w, .1) for q, k, w in ((1, 44, v - 14), (3, 44, v - 14), *((q + x, 40, v - 30 + (6 if x == 0 else 0)) for q in range(4) for x in (0, .66)))]
        j += 1
    p = 0.
    if tune:
        for _ in range(4):
            for k, d in TUNE:
                t = t0 + (p - 4 * bar) * beat
                if t0 - .01 <= t < t1 - .2: n(lead, t, midi(k) + up, v + lv, d * beat * .95)
                p += d
def ding(t, k='E5', v=70): n('celesta', t, k, v, .8); n('celesta', t + .28, midi(k) - 4, v - 8, 1.)
s = T['close']; band_(s.start + .3, c_('close', 0, 1) + 1.6, 56); g = c_('close', 0, 1) + 2.3; [n('piano', g + .32 * i, midi('C4') - 2 * i, 44 - 2 * i, .5) for i in range(10)]; [n('bass', c_('close', 1) + 1.25 * i, ('C2', 'G1')[i % 2], 46, 1.) for i in range(int((s.end - c_('close', 1)) / 1.25))]
s = T['title']; band_(s.start + .1, s.end - .1, 66, lead='clarinet', beat=.75); band_(s.start + .1, s.end - .1, 50, lead='vibes', beat=.75, brush=False, up=0)
s = T['lift']; ding(s.start + .5); a = c_('lift', 2) - .1; band_(s.start + 1.6, a, 48, tune=False); [n('vibes', t, midi(k), 50, 3.) for t, k in ((c_('lift', 1, 1) - .1, 'E4'), (w_('lift', 1, 'light') - .1, 'C4'), (a, 'G3'))]; [n('strings', a, k, 44, c_('lift', 3) - a + .6) for k in ('G2', 'D3')]; ding(c_('lift', 4) - .35, 'B5', 72); b = c_('lift', 5) - .3; band_(b, s.end - .2, 50, lead='vibes', bar=4)
s = T['records']; q = c_('records', 1) - .3; [n('organ', s.start + .2 + 4 / 3 * i, 'G1', 58, 1.0) or n('strings', s.start + .2 + 4 / 3 * i, 'G2', 44, 1.0) for i in range(int((q - s.start) / (4 / 3)))]; [n('box', q + .42 * i, midi(k) + 12, 40, .6) for i, k in enumerate([k for k, _ in TUNE] * 3) if q + .42 * i < s.end - .3]; [n('bass', q + 2.52 * i, midi(CH[i % 8][0]), 50, 2.2) for i in range(int((s.end - q - .3) / 2.52))]
s = T['cleaners']; [n('muted', s.start + .2 + .55 * i, k, 44, .2) for i, k in enumerate(('C4', 'E4', 'G4', 'E4'))]; band_(s.start + 2.4, s.end - .3, 42, tune=False, beat=.62, comp='clarinet', bar=2)
s = T['window']; a = c_('window', 1) - .25; [n('strings', s.start + .1, k, 40, a - s.start) for k in ('F3', 'B3', 'D#4', 'A4')]; t, j = a, 0
while t < s.end - .4:      # a waltz that isn't always one
    m = (3, 3, 4, 3, 5)[j % 5]; c = CH[(3 * j + 2) % 8]; n('celesta', t, midi(c[3]) + 12, 52, .6); n('bass', t, midi(c[0]) + (6 if j % 3 == 2 else 0), 54, .6); [n('vibes', t + .46 * q, midi(c[1 + q % 4]) + 12 + (1 if j % 2 else 0), 46, .7) for q in range(1, m)]; t += .46 * m; j += 1
s = T['boy']; a, b = c_('boy', 1) - .2, c_('boy', 2) - .3; t, bt, j = s.start + .1, .34, 0
while t < b - .4:      # eleven days: the band can't stop, and gets tired
    c = CH[j // 4 % 8]; n('bass', t, midi(c[0]) + (0, 4, 7, 9)[j % 4], 60, bt * .9); n('brush', t, 40 if j % 2 else 44, 46, .1); j % 2 and [n('piano', t + .12 * bt, midi(k) - (1 if t > a and i == 1 else 0), 44, .15) for i, k in enumerate(c[1:4])]; t += bt; bt *= 1.012 if t < a else 1.05; j += 1
[n('strings', b + .2, k, 42, 5.) for k in ('C2', 'G2', 'E3', 'B3')]; [n('vibes', b + .8 + 2.5 * i, k, 40, 3.) for i, k in enumerate(('G4', 'E4', 'C4'))]
s = T['dolphins']; sw = c_('dolphins', 1) + .5; [n('strings', s.start + .1, k, 42, sw - s.start) for k in ('D2', 'A2', 'F3', 'E4')]; [n('strings', sw + .2, k, 42, s.end - sw - .4) for k in ('A#1', 'F2', 'D3', 'A3')]; [n('vibes', s.start + .6 + .9 * i, midi(('A4', 'E5', 'D5', 'A5', 'F5')[i % 5]) - (0 if s.start + .6 + .9 * i < sw else 4), 44, 1.6) for i in range(int((s.end - s.start - 1.4) / .9))]
s = T['why']; band_(s.start + .2, s.end - .3, 44, lead='muted', bar=4, brush=False, lv=2)
s = T['morning']; ding(s.start + .7); d = c_('morning', 2) - .5; [n('piano', c_('morning', 1) + .155 * i, midi(('C4', 'E4', 'G4', 'A4', 'C5', 'A4', 'G4', 'E4')[i % 8]) + (5 if (i // 8) % 2 else 0), 46, .14) for i in range(int((d - c_('morning', 1)) / .155))]; [n('bass', c_('morning', 1) + .62 * i, ('C2', 'G2')[i % 2], 56, .4) for i in range(int((d - c_('morning', 1)) / .62))]; [n('strings', d + .3, k, 50, 6.) for k in ('C3', 'G3', 'E4', 'B4', 'D5')]; band_(d + 1.2, s.end - .2, 50, lead='vibes', beat=.95)
s = T['credit']; band_(s.start + .1, s.end - 1.6, 64, lead='clarinet', beat=.72, bar=4); [n(i, s.end - 1.5, k, 52, 1.4) for i, k in (('piano', 'C4'), ('piano', 'E4'), ('piano', 'B4'), ('vibes', 'G5'), ('bass', 'C2'))]
def noises(_):
    b = Bus(9); R = b.R; q = tt(DUR)
    breath = .5 + .5 * np.sin(2 * np.pi * q / BAR - np.pi / 2); awake = np.interp(q, [0, c_('close', 0, 1) + 3, c_('close', 0, 1) + 6, T['boy'].start - .5, T['boy'].start, c_('boy', 2), c_('boy', 2) + 1, c_('morning', 2) - 1, c_('morning', 2) + 1, DUR], [0, 0, 1, 1, 0, 0, 1, 1, 0, 0]); nz = R.normal(0, 1, len(q)); b.put((bp(nz, 180, 900) * breath ** 2 + bp(nz, 600, 2200) * np.roll(breath, int(BAR / 2 * SR)) ** 3 * .35) * awake, 0, .014, 0, .2)      # somebody is breathing
    def clunk(t, g=.35, p=0., f=85): b.put(add(thump(f, .25), tick(R, 480, .05), tick(R, 1500, .02, .5)), t, g, p, .4)
    def step(t, g=.10, p=0.): b.put(add(thump(160, .06), tick(R, 700, .02, .5)), t, g, p, .4)
    def hum_(t, d, f0, f1, g=.05): k = tt(d); f = np.interp(k, [0, .3, d - .3, d], [f0 * .5, f0, f1, f1 * .5]); b.put((np.sin(2 * np.pi * np.cumsum(f) / SR) + .5 * np.sin(2 * np.pi * np.cumsum(f * 2.01) / SR) + .25 * bp(R.normal(0, 1, len(k)), 200, 900)) * env(k, d, .2, .25), t, g, 0, .3)
    s = T['close']; go_ = c_('close', 0, 1) + .7; [step(s.start + .6 + .42 * i, .12, -.4 + .1 * i) for i in range(int((go_ - s.start - .8) / .42))]; b.put(whoosh(R, 1.5, 120, 700, .5), go_ - .5, .25, .4); [b.put(paper(R, .16, .8, 300, 1500), go_ - .3 + .38 * i, .25, .4, .3) for i in range(4)]; [clunk(go_ + 1.6 + .32 * i, .30 - .012 * i, -.3 + .06 * i, 90 - 3 * i) for i in range(10)]; b.put(add(paper(R, 1.4, .7, 200, 1400)), go_ + 1.3, .22, 0, .3); b.put(tick(R, 2600, .02), c_('close', 1) - .62, .4, -.2, .3)
    b.put(add(paper(R, .5, 1, 900, 6000), thump(150, .1, .5)), T['title'].start + .15, .4, 0, .2); [b.put(bp(R.normal(0, 1, int(.12 * SR)), 2500, 8000) * env(tt(.12), .12, .02, .05), T['title'].start + 1.0 + .17 * i, .05, .1, .1) for i in range(6)]
    a, m, d, e, g = c_('lift', 1, 1) - .2, w_('lift', 1, 'light') - .2, c_('lift', 2) - .1, c_('lift', 3) + .2, c_('lift', 3, 1) + .3; [hum_(*v) for v in ((T['lift'].start + .9, a + .9 - T['lift'].start - .9, 74, 70), (m, .9, 70, 64), (d, 1.3, 64, 52), (e, g - e, 52, 78))]; [clunk(t, .30) for t in (a + .9, m + .9, d + 1.35, g + .05)]; w = c_('lift', 5) - .3; z = e_('lift', 5) + .4; hum_(w, z - w, 60, 66, .025); h = [i / 100 for i in range(800)]; [b.put(tick(R, 900, .03, .6), w + (z - w) * x / 8, .10, .2, .3) for x, y in zip(h, h[1:]) if (int(-night(x) + .02) != int(-night(y) + .02))]
    s = T['records']; [b.put(tick(R, 1800, .012), s.start + 1 + .5 * i, .035, .3, .2) for i in range(int((s.end - s.start - 1) / .5))]; x = tt(s.end - s.start); b.put(np.sin(2 * np.pi * 49 * x) * (.55 + .45 * np.sin(2 * np.pi * .75 * (x + s.start))) * env(x, x[-1], 1., .6), s.start, .055, 0, .3); a, z = c_('records', 2) - .3, c_('records', 3) - .3; [b.put(np.sin(2 * np.pi * R.uniform(2200, 3400) * tt(.006)) * env(tt(.006), .006, .0005, .003), t, .10, R.uniform(-.4, .4), .3) for c0 in np.arange(a + .3, z, .52) for t in c0 + np.sort(R.uniform(0, .22, 7))]; b.put(add(paper(R, .3, 1, 900, 5000), thump(210, .08)), w_('records', 3, 'bin') + .12, .4, .5, .3)
    s = T['cleaners']; [b.put(bp(R.normal(0, 1, int(.42 * SR)), 400, 2600) * env(tt(.42), .42, .15, .2), t, .05, (-.4, .4)[i % 2], .2) for i, t in enumerate(np.arange(s.start + .2, s.end - .5, .98))]; [b.put(np.sin(2 * np.pi * np.cumsum(R.uniform(500, 900) * (1 + tt(.07) / .07)) / SR) * env(tt(.07), .07, .004, .04), t, .05, 0, .4) for t in R.uniform(s.start, s.end - .2, 14)]
    clunk(w_('window', 0, 'switched'), .5, 0, 70); b.put(tick(R, 1200, .06), w_('window', 0, 'switched') + .02, .4, 0, .3); b.put(whoosh(R, 1.6, 500, 3000, .4), c_('window', 1) + .5, .10, 0, .4); y = tt(.75); b.put(bp(np.tanh(2 * np.sin(2 * np.pi * np.cumsum(560 - 260 * y / .75 + 40 * np.sin(2 * np.pi * 13 * y)) / SR)), 300, 3000) * env(y, .75, .05, .3), e_('window', 4) + .1, .06, -.3, .4); y = tt(1.); b.put(bp(R.normal(0, 1, len(y)), 700, 3000) * (np.sin(2 * np.pi * 7 * y) > 0) * env(y, 1., .1, .3), w_('window', 3, 'soup') + .2, .07, .3, .4)
    s = T['boy']; a = c_('boy', 1) - .3
    def ring(t, g=.10): x = tt(.42); b.put((np.sin(2 * np.pi * 440 * x) + np.sin(2 * np.pi * 480 * x)) * (np.sin(2 * np.pi * 20 * x) > -.3) * env(x, .42, .01, .05), t, g, .3, .4)
    [ring(t + k, .06 + .02 * (t > a)) for t in np.arange(c_('boy', 0, 1), c_('boy', 2) - 1.4, 1.9) for k in (0, .5)]; clunk(c_('boy', 2) + .4, .3); [b.put(tick(R, 1500 if i % 2 else 1200, .015), t, .03, -.2, .3) for i, t in enumerate(np.arange(s.start, c_('boy', 2), .5))]
    s = T['dolphins']; [b.put(np.sin(2 * np.pi * np.cumsum(R.uniform(300, 700) * (1 + 1.3 * tt(.09) / .09)) / SR) * env(tt(.09), .09, .005, .04), t, .06, R.uniform(-.7, .7), .5) for t in R.uniform(s.start, s.end - .2, 30)]
    for t in (s.start + .7, c_('dolphins', 1) + 1.1): y = tt(.7); b.put(np.sin(2 * np.pi * np.cumsum(5200 + 2600 * np.sin(2 * np.pi * 1.6 * y) + 900 * y) / SR) * env(y, .7, .08, .2), t, .022, 0, .7); [b.put(tick(R, 5200, .004), t + .9 + .035 * i, .07, 0, .5) for i in range(12)]
    clunk(c_('dolphins', 1) + .55, .3); b.put(add(bell(2093, .7, .5), tick(R, 1100, .04)), c_('dolphins', 1) + .9, .14, .5, .4)
    b.put(paper(R, .4, 1, 900, 5000), c_('why', 1, 2) - .2, .35, 0, .3); s = T['morning']; hum_(s.start, c_('morning', 0) + .3 - s.start, 74, 82, .05); clunk(c_('morning', 0) + .3, .3); [step(t, .12, R.uniform(-.7, .7)) for t in np.arange(c_('morning', 1) - .1, c_('morning', 2) - .8, .085)]; d = c_('morning', 2) - .5; [b.put(tick(R, 700 + 25 * i, .035, .8), d + .3 + .052 * i, .22, -.2 + .02 * i, .3) for i in range(24)]; b.put(add(thump(75, .3), tick(R, 420, .1)), d + 1.6, .5, 0, .4)
    for i in range(15): f = R.uniform(3000, 4600); y = tt(R.uniform(.06, .14)); b.put(np.sin(2 * np.pi * np.cumsum(f * (1 + .25 * np.sin(2 * np.pi * R.uniform(9, 16) * y))) / SR) * env(y, y[-1] + 1e-3, .01, .04), d + 1.2 + R.uniform(0, 7), .03, R.uniform(-.9, .9), .6)
    b.put(paper(R, .5, 1, 900, 6000), e_('morning', 2) + .3, .35, 0, .2); b.put(add(paper(R, .5, 1, 900, 6000), thump(150, .1, .5)), T['credit'].start + .1, .35, 0, .2); return b.dry, b.wet
if __name__ == '__main__':
    with ProcessPoolExecutor(1) as ex: f = ex.submit(noises, 0); I = band({k: (GM[k], P[k]) for k in P}, 4); fx = f.result()
    G = dict(vibes=1.1, bass=1.25, brush=.55, piano=.7, muted=.6, clarinet=.65, strings=.6, celesta=.8, organ=.8, box=.9); PAN = dict(vibes=.25, piano=-.3, clarinet=-.2, muted=.3, celesta=.3, brush=-.15); pan = lambda x, p: x * np.array([[1 - max(p, 0)], [1 + min(p, 0)]])
    mus = sum(pan(I[k], PAN.get(k, 0.)) * G[k] for k in I); mus = mus * (.075 / rms(mus)); mus = mus + room(mus * .40, 2.6); v = voice(); dk = duck(v, 1.5); sfx = fx[0] + room(fx[1], 2.0, seed=3) * .6; x = mus * dk * 1.0 + sfx * (.6 + .4 * dk) * .8 + v; master(x); said_ = np.abs(v) > .01; q = lambda z: round(20 * np.log10(rms(z)), 1); print('voice', q(v[said_]), '| music under it', q((mus * dk)[:, said_]), '| effects', q(sfx * .8))
