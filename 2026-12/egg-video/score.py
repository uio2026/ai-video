"""A harpsichord that keeps time for an egg: python score.py -> build/mix.wav

From the word "Now" on, one beat is one second, and the clock on the table ticks with it. Below lies a bass of eight notes that comes
round every eight seconds; above it the variations get busier or calmer with the picture. In Naples the hands move between a high and a
low keyboard, every two beats, while one note in the middle never changes."""
from band import *
from scenes import now, T_ as T
GM = dict(harpsi=6, harpsi2=6, gamba=42, flute=74, lute=24, bells=14); P = {k: [] for k in GM}; NOW = now()
def n(i, t, k, v=70, d=.3): P[i].append((t, k, v, d))
def c_(k, l, c=0): return T[k].start + T[k].c(l, c)
def w_(k, l, x, j=0): return T[k].start + T[k].w(l, x, j)
GROUND = ['G2', 'F#2', 'E2', 'D2', 'C2', 'B1', 'C2', 'D2']; CH = [('G', 'B', 'D'), ('D', 'F#', 'A'), ('E', 'G', 'B'), ('B', 'D', 'F#'), ('C', 'E', 'G'), ('G', 'B', 'D'), ('A', 'C', 'E'), ('D', 'F#', 'A')]
SONG = [('B4', 1.5), ('C5', .5), ('A4', 1), ('D5', 1), ('G4', 1.5), ('A4', .5), ('F#4', 1), ('B4', 1), ('E4', 1.5), ('G4', .5), ('D4', 1), ('G4', 1), ('C5', 1), ('B4', .5), ('A4', .5), ('A4', 1.5), ('D4', .5)]
def beats(t0, t1):
    """(time, which note of the bass) for every second of the egg between two moments."""
    j = int(np.ceil(t0 - NOW - 1e-6))
    while NOW + j < t1 - .05: yield NOW + j, j % 8, j; j += 1
def bass(t0, t1, v=60, who='gamba', oct=0): [n(who, t, midi(GROUND[b]) + 12 * oct, v, .92) for t, b, j in beats(t0, t1)]
def chords(t0, t1, v=58, o='3', roll=.03): [[n('harpsi', t + roll * i, midi(k + o), v, .8) for i, k in enumerate(CH[b])] for t, b, j in beats(t0, t1)]
def song(t0, t1, who='flute', v=62, up=0, rate=1.):
    """The melody, two rounds of the bass long at rate 1."""
    p = 0.; ev = []
    for k, d in SONG * 12: ev.append((NOW + p / rate, k, d / rate)); p += d
    [n(who, t, midi(k) + up, v, d * .93) for t, k, d in ev if t0 - .01 <= t < t1 - .1]
def run(t0, t1, per=4, v=60, up=0, who='harpsi', seed=1):
    """Broken chords and steps, so many notes to a second."""
    for t, b, j in beats(t0, t1):
        ns = [midi(k + '4') for k in CH[b]]; ns += [ns[0] + 12]; pat = {2: (0, 2), 4: ((0, 1, 2, 3), (3, 2, 1, 2), (1, 0, 2, 1), (2, 3, 2, 1))[(j * 7 + seed) % 4], 6: (0, 1, 2, 3, 2, 1), 8: (0, 2, 1, 3, 2, 3, 1, 2)}[per]
        for i, q in enumerate(pat): t + i / per < t1 and n(who, t + i / per, ns[q] + up, v + (8 if i == 0 else 0), .9 / per)
# before the egg is in the water nobody counts yet
a = T['hook'].start + .7; [n('harpsi', a + .16 * i, k, 58 - i, 2.2) for i, k in enumerate(('G2', 'D3', 'G3', 'B3', 'D4', 'G4', 'B4', 'D5'))]; [n('harpsi', w_('hook', 0, x) - .12 + .05 * i, k, 62, 1.) for x, ks in (('egg', ('B3', 'D4', 'G4')), ('Water', ('A3', 'D4', 'F#4')), ('Heat', ('G3', 'C4', 'E4'))) for i, k in enumerate(ks)]
a = T['title'].start; [n('harpsi', a + .5 * p + .02, k, 76, .5 * d * .95) for p, k, d in zip(np.cumsum([0] + [d for _, d in SONG[:8]]), [k for k, _ in SONG[:8]], [d for _, d in SONG[:8]])]; [[n('harpsi', a + 1. * i + .03 * j, midi(k + '3'), 60, .9) for j, k in enumerate(CH[i])] for i in range(5)]; [n('gamba', a + i, GROUND[i], 70, .95) for i in range(5)]; [n('flute', a + .5 * p, midi(k) + 12, 54, .5 * d * .95) for p, k, d in zip(np.cumsum([0] + [d for _, d in SONG[:8]]), [k for k, _ in SONG[:8]], [d for _, d in SONG[:8]])]
# and now one beat is one second
S = lambda k: T[k].start; E = lambda k: T[k].end; cook = [c_('two', 1) - .3, c_('threads', 3) - .3, c_('late', 2) - .3, c_('three', 5) - .3, c_('naples', 2) - .3]
bass(NOW, E('two'), 52); chords(NOW + 1.9, cook[0], 48); song(c_('start', 1) - .1, E('start') + 1., 'flute', 50); run(c_('two', 2) - .1, E('two'), 2, 52)
s = S('threads'); bass(s, cook[1], 50); run(s, c_('threads', 1), 2, 50); run(c_('threads', 1), c_('threads', 1, 1), 4, 50); run(c_('threads', 1, 1), c_('threads', 2), 6, 48); song(c_('threads', 2), cook[1], 'flute', 46)
s = S('late'); bass(s, cook[2], 54); chords(s, cook[2], 44); [n('lute', t + .5, midi(CH[b][2] + '4'), 46, .4) for t, b, j in beats(s, cook[2])]
s = S('three'); bass(s, cook[3], 52); run(s, c_('three', 1) - .3, 4, 52); [([n('harpsi', c_('three', i) - .28 + .07 * j, k, 64, 1.4) for j, k in enumerate(ks)], song(c_('three', i) + .4, c_('three', i + 1) - .4, w, 50, u)) for i, ks, w, u in ((1, ('G3', 'B3', 'D4', 'G4'), 'flute', 12), (2, ('E3', 'G3', 'B3', 'E4'), 'lute', 0), (3, ('C3', 'E3', 'G3', 'C4'), 'gamba', -12))]; run(c_('three', 4) - .2, cook[3], 4, 50)
s = S('changes'); a, b = c_('changes', 1) - .35, c_('changes', 2) - .35; bass(s, E('changes'), 54); run(s, a, 4, 52); chords(a, b, 42, '4'); song(a, b, 'flute', 50, 12); run(b, c_('changes', 2, 1) - .2, 8, 66); run(b, c_('changes', 2, 1) - .2, 8, 56, -12, 'harpsi2', 3); chords(c_('changes', 2, 1) - .1, E('changes'), 36)
s = S('peel'); bass(s, E('peel'), 48); song(s, E('peel') - .2, 'lute', 58); chords(s, E('peel'), 38)
s = S('naples'); a = c_('naples', 1) - .2; m = c_('naples', 3) - .3; bass(s, a, 48); run(s, a, 2, 48)
def two_baths(t0, t1):
    for t, b, j in beats(t0, t1): hot = (j // 2) % 2 == 0; ks = [midi(k + ('5' if hot else '3')) for k in CH[b]]; [n('harpsi' if hot else 'harpsi2', t + i / 4, ks[(0, 1, 2, 1)[i]], 58 if hot else 54, .24) for i in range(4)]; n('gamba', t, 'D3', 50, 1.02)
two_baths(a, cook[4]); two_baths(m, c_('naples', 3, 2) - .1); [n('gamba', c_('naples', 3, 2), 'D3', 46, 3.0)]; [n('harpsi', w_('naples', 5, 'Sixtyfive') + .55 + .06 * i, k, 66, 1.5) for i, k in enumerate(('G3', 'B3', 'D4', 'G4', 'B4'))]
s = S('perfect'); b = c_('perfect', 0, 2); bass(s, b + .5, 54); song(s, b + 1.1, 'flute', 58, 12); run(s, b + .9, 4, 56); [n('harpsi', c_('perfect', 2) - .45, 'G3', 40, .5)]
s = S('end'); bass(s, E('end') - .4, 50); chords(s, E('end') - .6, 42); c = T['credit']; bass(c.start, c.end - 1.6, 66); chords(c.start, c.end - 1.6, 56); song(c.start, c.end - 1.7, 'flute', 62, 12); run(c.start, c.end - 1.6, 4, 54); [n('harpsi', c.end - 1.5 + .07 * i, k, 70, 1.4) for i, k in enumerate(('G2', 'D3', 'G3', 'B3', 'D4', 'G4'))]; n('gamba', c.end - 1.5, 'G2', 60, 1.3)
WET = [('hook', 0, 'Water', 1.4), ('start', 0, 'lower', 2.8), ('two', 2, 'pot', 2.4)]
def noises(_):
    b = Bus(7); R = b.R; full = tt(DUR)
    def boil(t, d, g=.1, p=0., rough=1.):
        q = tt(d); x = bp(R.normal(0, 1, len(q)), 150, 900) * .5; b.put(x * env(q, d, .12, .15), t, g * .8, p, .15)
        for _ in range(int(d * 34 * rough)): f = R.uniform(180, 620); k = tt(R.uniform(.025, .07)); b.put(np.sin(2 * np.pi * np.cumsum(f * (1 + 1.1 * np.arange(len(k)) / len(k))) / SR) * env(k, k[-1] + 1e-3, .003, .02), t + R.uniform(0, max(d - .1, .01)), g * R.uniform(.3, 1.), p + R.uniform(-.25, .25), .2)
    def crunch(t, g=.22, m=5, p=.15):
        """Somebody eats, off the picture."""
        for i in range(m): b.put(add(bp(R.normal(0, 1, int(.09 * SR)), 900, 5200) * np.exp(-tt(.09) * 38) * (R.random(int(.09 * SR)) > .45), thump(150, .05, .4)), t + .19 * i + R.uniform(-.02, .02), g * (.95 ** i), p, .15)
    [b.put(add(tick(R, 2100 if j % 2 else 1750, .02, .9), thump(420, .02, .35)), t, .085, .42, .3) for t, _b, j in beats(NOW, DUR - 1.5)]; [b.put(add(bell(1318, 1.2, .8), bell(1760, 1., .4)), NOW + .02, .12, .3, .4)]
    boil(T['hook'].start, T['hook'].end - T['hook'].start, .028, -.4, .5); boil(T['title'].start, 5.4, .022, -.4, .4); [boil(T[k].start + T[k].w(l, x) - .15, d, .13, -.1) for k, l, x, d in WET]
    a = T['hook'].start; [b.put(np.sign(np.sin(2 * np.pi * 172 * tt(.7))) * bp(R.normal(0, 1, int(.7 * SR)), 150, 900) * env(tt(.7), .7, .15, .2), a + x, .020, p, .2) for x, p in ((.9, .5), (2.4, .3))]; a = w_('hook', 0, 'Heat') - .15; [b.put(tick(R, R.uniform(900, 2600), .02), a + R.uniform(0, 1.5), R.uniform(.05, .2), -.2, .2) for _ in range(26)]
    b.put(add(bp(R.normal(0, 1, int(.25 * SR)), 400, 2400) * np.exp(-tt(.25) * 16), thump(210, .16)), NOW + .08, .30, -.1, .3); b.put(add(tick(R, 620, .05), thump(240, .06, .5)), NOW + .55, .22, -.1, .3)
    [crunch(t - .95 + d, .20 + .02 * i, 4 if i < 4 else 6, .2) for i, (t, d) in enumerate(zip(cook, (.15, .1, .1, .05, .1)))]; crunch(c_('perfect', 2) - .9, .24, 5); crunch(c_('perfect', 4) - .75, .2, 4); crunch(T['credit'].start + 1.1, .10, 5)
    k = T['threads']; [b.put(np.sin(2 * np.pi * np.cumsum(R.uniform(260, 420) * (1 + .5 * tt(.12) / .12)) / SR) * env(tt(.12), .12, .01, .05), c_('threads', 1) + .22 * i, .035, R.uniform(-.6, .6), .3) for i in range(12)]
    a = c_('three', 0, 1) - .2; boil(a, c_('three', 1) - .3 - a, .11, -.1); b.put(add(bp(R.normal(0, 1, int(.2 * SR)), 400, 2400) * np.exp(-tt(.2) * 18), thump(210, .14)), a + 1.6, .25, -.1, .3); d = c_('three', 0, 1) - .2 - T['three'].start - .6; [b.put(tick(R, 2600, .012), T['three'].start + .6 + d * i / 48, .10, .2, .2) for i in range(48)]
    a, z = c_('changes', 2) - .35, T['changes'].end; boil(a, c_('changes', 2, 1) - a - .1, .22, -.45, 2.4); boil(c_('changes', 2, 1) - .1, z - c_('changes', 2, 1), .035, .4, .3); [b.put(add(tick(R, 2900, .03), bp(R.normal(0, 1, int(.12 * SR)), 1800, 7000) * np.exp(-tt(.12) * 30)), T['peel'].start + .9 + .33 * i + R.uniform(-.06, .06), .15, R.uniform(-.2, .2), .2) for i in range(14)]
    a, z = c_('naples', 1) - .2, T['naples'].start + T['naples'].e(1) + .1; [b.put(add(bp(R.normal(0, 1, int(.16 * SR)), 500, 2600) * np.exp(-tt(.16) * 20), thump(230, .1)), a + (z - a) * (i + 1) / 9, .20, .45 if i % 2 == 0 else -.45, .3) for i in range(8)]; boil(T['naples'].start, cook[4] - T['naples'].start, .045, -.45, .7)
    b.put(add(bell(1200, .8, .5), tick(R, 1700, .05)), c_('perfect', 1) - .55, .16, 0, .5); a = c_('perfect', 3) - .25; b.put(np.sign(np.sin(2 * np.pi * np.cumsum(172 + 14 * np.sin(2 * np.pi * 3 * tt(1.5))) / SR)) * bp(R.normal(0, 1, int(1.5 * SR)), 150, 900) * env(tt(1.5), 1.5, .2, .3), a, .03, 0, .2); a = c_('end', 1) - .9; b.put(whoosh(R, 1.3, 180, 700, .7), a, .06, .3); b.put(whoosh(R, .5, 400, 2200, .4), T['end'].start + T['end'].e(1) - .1, .16, .4); boil(a, T['end'].end - a, .06, -.2); return b.dry, b.wet
if __name__ == '__main__':
    with ProcessPoolExecutor(1) as ex: f = ex.submit(noises, 0); I = band({k: (GM[k], P[k]) for k in P}, 4); fx = f.result()
    G = dict(harpsi=1., harpsi2=.95, gamba=.9, flute=.75, lute=1., bells=.7); PAN = dict(harpsi=.18, harpsi2=-.3, flute=-.3, lute=.35, gamba=-.1); pan = lambda x, p: x * np.array([[1 - max(p, 0)], [1 + min(p, 0)]])
    mus = sum(pan(I[k], PAN.get(k, 0.)) * G[k] for k in I); mus = mus * (.075 / rms(mus)); mus = mus + room(mus * .34, 2.0); v = voice(); dk = duck(v, 1.4); sfx = fx[0] + room(fx[1], 1.6, seed=3) * .6; x = mus * dk * 1.05 + sfx * (.6 + .4 * dk) * .8 + v; master(x); said_ = np.abs(v) > .01; q = lambda z: round(20 * np.log10(rms(z)), 1); print('voice', q(v[said_]), '| music under it', q((mus * dk * 1.05)[:, said_]), '| effects', q(sfx * .8))
