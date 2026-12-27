"""A small band for a dance in the margin: python score.py -> build/mix.wav

Everything is in the old mode of D without a sharp or a flat. Each candidate has a tune and an instrument; when somebody wins, the
tune is sung, and a bell is struck. The knight keeps time, badly, on the Snail."""
from band import *
from scenes import RING, T
P = {k: [] for k in ('fiddle', 'recorder', 'shawm', 'lute', 'harp', 'bassoon', 'clarinet', 'choir', 'bells', 'pipe', 'bass', 'drums')}; GM = dict(fiddle=110, recorder=74, shawm=68, lute=24, harp=46, bassoon=70, clarinet=71, choir=52, bells=14, pipe=109, bass=43, drums=128); B_ = .40
def n(i, t, k, v=70, d=.3): P[i].append((t, k, v, d))
def t_(k, l, c=0): return T[k].start + T[k].c(l, c)
def w_(k, l, x, j=0): return T[k].start + T[k].w(l, x, j)
DANCE = [('D4', 1), ('F4', 1), ('G4', 1), ('A4', 2), ('G4', 1), ('F4', 1), ('E4', 1), ('D4', 1), ('E4', 2), ('C4', 1), ('D4', 1), ('F4', 1), ('G4', 1), ('A4', 1), ('C5', 1), ('B4', 1), ('A4', 2), ('E4', 1), ('D4', 3)]; BASS = ['D', 'D', 'D', 'C', 'D', 'F', 'A', 'D']
TUNES = dict(A=('bassoon', [('D3', 2), ('E3', 1), ('F3', 2), ('E3', 1), ('D3', 2), ('C3', 1), ('D3', 3)], -12 + 12), B=('recorder', [('A4', .5), ('C5', .5), ('A4', .5), ('G4', .5), ('A4', 1), ('F4', .5), ('G4', .5), ('F4', .5), ('E4', .5), ('D4', 1)], 12), C=('clarinet', [('A4', 1.5), ('G4', .5), ('F4', 1), ('E4', 1.5), ('F4', .5), ('D4', 2)], 0), D=('shawm', [('D5', .5), ('D5', .5), ('C5', .5), ('D5', 1.5), ('A4', .5), ('A4', .5), ('G4', .5), ('A4', 1.5)], 0), E=('fiddle', [('D4', .5), ('A4', 1), ('G4', .5), ('A4', .5), ('B4', .5), ('C5', 1), ('B4', .5), ('G4', .5), ('A4', 1), ('D5', 1)], 0))
def tune(c, t, v=78, beat=B_, up=0, inst=None):
    i, N_, o = TUNES[c]
    for k, d in N_: n(inst or i, t, midi(k) + (0 if inst else 0) + up, v, d * beat * .92); t += d * beat
    return t
def win(c, t):
    """His tune, sung, with a bell and a drum."""
    beat = .34; e = tune(c, t, 96, beat, {'A': 12, 'B': 0, 'C': 0, 'D': -12, 'E': 0}[c], 'choir'); tune(c, t, 74, beat, {'A': 24, 'B': 12, 'C': 12, 'D': 0, 'E': 12}[c], 'recorder'); [n('bells', t + x, k, v, 1.5) for x, k, v in ((0, 'D5', 88), (beat * 2, 'A4', 66))]; [n('drums', t + beat * j, 41 if j % 2 == 0 else 54, 86, .2) for j in range(int((e - t) / beat))]; [n('lute', t, k, 80, .8) for k in ('D3', 'A3', 'D4')]; return e
def dance(t0, t1, lead='fiddle', v=74, up=0, drum=True, sparse=False, beat=B_, start=0):
    t, j = t0, 0
    while t < t1 - .2:
        for k, d in DANCE:
            if t >= t1 - .15: break
            n(lead, t, midi(k) + up, v, min(d * beat * .9, t1 - t)); t += d * beat
    q = 0; t = t0
    while t < t1 - .15:
        r = BASS[(q // 3) % 8]
        if q % 3 == 0: n('lute', t, r + '3', 66, beat * 2.6); not sparse and n('bass', t, r + '2', 60, beat * 1.6); drum and n('drums', t, 41, 74, .2)
        elif not sparse: n('lute', t, midi(r + '3') + 7, 48, beat); drum and n('drums', t, 54, 44 if q % 3 == 1 else 56, .15)
        t += beat; q += 1
def crowd(t0, t1, v=56): dance(t0, t1, 'harp', v, 0, False, True, .36)      # while somebody is talking
s = T['hook']; crowd(s.start + .6, t_('hook', 0, 1) - .2, 60); a = t_('hook', 0, 1) - .1; [n('bells', a + .16 * i + .1, k, 84, 1.2) for i, k in enumerate(('D5', 'F5', 'A5', 'C6', 'D6'))]
s = T['title']; dance(s.start, s.end - .1, 'fiddle', 92, 0, True, False, .30); dance(s.start, s.end - .1, 'recorder', 84, 12, False, True, .30)
s = T['ballots']; [tune(c, w_('ballots', 0, x) - .1, 60, .20, 0) for c, x in zip('ABCDE', ('Snail', 'Rabbit', 'Cat', 'Goose', 'Fox'))]; n('bells', w_('ballots', 0, 'bell'), 'D5', 70, 1.6); crowd(t_('ballots', 1) - .1, s.end - .3, 52)
s = T['knight']; dance(s.start, s.end - .1, 'shawm', 66, 0, True, False, .30)
for k, c, l, x in (('first', 'A', 0, 'Snail'), ('second', 'B', 0, 'wins'), ('third', 'C', 1, 'wins')): crowd(T[k].start + .1, w_(k, l, x) - .35, 54); win(c, w_(k, l, x) - .2)
s = T['first']; tune('A', t_('first', 2) + .3, 66, .5); s = T['fourth']; crowd(s.start + .1, t_('fourth', 1, 1) + .3, 54); win('D', t_('fourth', 1, 1) + .75); [n('shawm', t_('fourth', 1, 2) + .3 + .22 * i, 'D5' if i % 2 else 'C5', 92, .16) for i in range(5)]
s = T['fifth']; crowd(s.start + .1, w_('fifth', 0, 'Snail') - .6, 54); [tune('E', w_('fifth', 0, x) - .1, 62, .13, 0) for x in ('Snail', 'Rabbit', 'Cat')]; [n('drums', w_('fifth', 0, 'Goose') + .1 * i, 41, 40 + 4 * i, .1) for i in range(12)]; win('E', t_('fifth', 1) - .1)
s = T['old']; dance(s.start, t_('old', 1) - .3, 'recorder', 56, 0, False, True, .46); dance(t_('old', 1) - .2, t_('old', 1, 1) - .2, 'shawm', 50, 0, False, True, .46); a = t_('old', 1, 1) - .1; [n('recorder', a + .13 * i, ('A5', 'G5', 'A5', 'F5')[i % 4], 70, .11) or n('shawm', a + .065 + .13 * i, ('D4', 'E4', 'C4', 'D4')[i % 4], 66, .11) for i in range(12)]
s = T['arrow']; crowd(s.start + .1, t_('arrow', 1) - .3, 50); [n('harp', t_('arrow', 1, i) - .1 + .12 * j, k, 62, 1.6) for i, ks in enumerate((('D4', 'A4', 'D5'), ('C4', 'G4', 'C5'), ('A3', 'E4', 'A4'))) for j, k in enumerate(ks)]; a = t_('arrow', 2) - .3 + 1.0; [[n('fiddle', a + 1.15 * i + .01, k, 50, 1.0) for k in ks] or n('bass', a + 1.15 * i, ks[0][:-1] + '2', 60, 1.) for i, ks in enumerate((('D3', 'F3'), ('E3', 'B3'), ('F3', 'B3'), ('E3', 'B3'), ('D3', 'F3'), ('E3', 'B3'))) if a + 1.15 * i < s.end - .6]
s = T['moral']; crowd(s.start + .1, s.end - .3, 56); s = T['tower']; tune('A', s.start + .3, 66, .62); tune('A', s.start + 7., 60, .62); [n('choir', RING + .3, k, 46, 3.) for k in ('D3', 'A3', 'D4')]
s = T['credit']; dance(s.start + .1, s.end - 1.4, 'fiddle', 90, 0, True, False, .28); dance(s.start + .1, s.end - 1.4, 'recorder', 80, 12, False, True, .28); [n(i, s.end - 1.4, k, 88, 1.1) for i, k in (('fiddle', 'D4'), ('recorder', 'D6'), ('lute', 'D3'), ('lute', 'A3'), ('bass', 'D2'), ('choir', 'D4'), ('choir', 'A4'), ('drums', 41))]
def noises(_):
    b = Bus(5); R = b.R
    def clang(t, g=.2, p=0.): b.put(add(tick(R, 3300, .05), bell(2350 * R.uniform(.95, 1.05), .5, .5), thump(240, .08, .6)), t, g, p, .4)
    def fight(t0, t1, g=.16, p=0., off=0.):
        for k in range(200):
            t = t0 + (k + .5 - off) / .9
            if t0 <= t < t1: clang(t, g, p)
    x = 0; [b.put(paper(R, R.uniform(.08, .2), 1, 2500, 9000), T['hook'].start + .15 + .17 * i, .22, -.6 + 1.2 * ((i * .17) % 1.05), .1) for i in range(34)]; fight(T['title'].start, T['title'].end, .10, .1); fight(T['knight'].start, T['knight'].end, .26, .1)
    a = T['ballots'].start + T['ballots'].c(1) - .35; [b.put(paper(R, .35, 1, 900, 5000), a + .1 * i, .35, -.6 + .2 * i, .2) for i in range(6)]; o = t_('ballots', 1, 1) - .3; [b.put(add(tick(R, 1500, .02), thump(300, .03, .5)), o + .38 * j + .03 * i, .12, -.6 + .22 * i, .2) for j in range(5) for i in range(6)]; b.put(add(thump(70, .3), tick(R, 400, .06)), t_('ballots', 2) + .15, .6, .5, .3)
    def rattle(t, k, n_, g=.10): [b.put(add(tick(R, R.uniform(1300, 2300), .02), thump(R.uniform(280, 420), .03, .4)), t + k * (.45 + .5 * j / n_), g, R.uniform(-.6, .6), .2) for j in range(n_)]
    rattle(T['first'].start + .4, 2.2, 55); rattle(t_('second', 0, 1) - .3, 2.2, 25); [rattle(w_('third', 0, x) - .15, .95, m, .13) for x, m in (('Fox', 6), ('Goose', 9), ('Rabbit', 16))]; [b.put(whoosh(R, .5, 200, 1500, .4), w_('fourth', 0, x) - .3, .12, .3) or b.put(bell(1568, .8), w_('fourth', 0, x) - .02, .07, .3, .4) for x in ('Four', 'three', 'two', 'one', 'nothing')]; [b.put(add(tick(R, 520, .05), thump(120, .12)), w_('fourth', 0, 'Four') + 5 + .1 * i, .0) for i in range(2)]
    [rattle(w_('fifth', 0, x) - .4, .5, 20, .09) for x in ('Snail', 'Rabbit', 'Cat', 'Goose')]; [b.put(np.sin(2 * np.pi * np.cumsum(190 + 60 * np.sin(np.linspace(0, 9, int(.55 * SR)))) / SR) * env(tt(.55), .55, .1, .2) * np.sign(np.sin(2 * np.pi * 47 * tt(.55))), w_('fifth', 0, x) - .1, .035, .0, .3) for x in ('Snail', 'Rabbit', 'Cat', 'Goose')]
    [b.put(add(paper(R, .25, 1, 700, 4000), thump(140, .06, .5)), t_('old', 0, 1) - .2 + .22 * i, .18, .2, .2) for i in range(10)]; [b.put(add(thump(80, .2), tick(R, 420, .05)), t_('arrow', 1, i) - .2, .5, -.5, .3) for i in range(3)]; a = t_('arrow', 2) - .3 + 1.; [b.put(add(tick(R, 900, .08), thump(100, .2), tick(R, 2600, .04)), a + 1.15 * i, .42, -.4, .4) for i in range(20) if a + 1.15 * i < T['arrow'].end - .3]
    o = t_('moral', 1, 1) + .3; b.put(np.sin(2 * np.pi * np.cumsum(110 + 90 * np.linspace(0, 1, SR) + 20 * np.sin(np.linspace(0, 60, SR))) / SR) * np.sign(np.sin(2 * np.pi * 31 * tt(1.))) * env(tt(1.), 1., .1, .3), o, .05, -.3, .4); b.put(add(tick(R, 700, .05), thump(130, .1)), o - .25, .4, -.3, .3); [b.put(paper(R, .2, 1, 900, 5000), t_('moral', 1) - .3 + .12 * i, .2, .4, .2) for i in range(5)]
    fight(T['tower'].start, RING + 1.5, .12, .0); t = tt(7.); f = 196.; big = sum(a * np.sin(2 * np.pi * f * r * t + R.random() * 6) * np.exp(-t * k) for r, a, k in ((.5, .8, .45), (1, 1., .6), (1.19, .6, .8), (1.5, .4, 1.1), (2., .7, 1.2), (2.52, .3, 1.9), (3.01, .25, 2.4), (4.1, .15, 3.4))) * np.minimum(t / .002, 1); b.put(big, RING, .20, .3, .7); clang(RING + 1.95, .2, -.1); fight(T['credit'].start, T['credit'].end - 1.4, .08, .1); return b.dry, b.wet
if __name__ == '__main__':
    with ProcessPoolExecutor(1) as ex: f = ex.submit(noises, 0); I = band({k: (GM[k], P[k]) for k in P}, 4); fx = f.result()
    G = dict(fiddle=.8, recorder=.5, shawm=.45, lute=1.1, harp=1., bassoon=.9, clarinet=.6, choir=.9, bells=.7, pipe=.3, bass=1.1, drums=.7); PAN = {}
    mus = sum(I[k] * G[k] for k in I); mus = mus * (.075 / rms(mus)); mus = mus + room(mus * .34, 2.4); v = voice(); dk = duck(v, 1.5); sfx = fx[0] + room(fx[1], 2.2, seed=3) * .6; x = mus * dk * .85 + sfx * (.55 + .45 * dk) * .75 + v; master(x); said_ = np.abs(v) > .01; q = lambda z: round(20 * np.log10(rms(z)), 1); print('voice', q(v[said_]), '| music under it', q((mus * dk * .85)[:, said_]), '| effects', q(sfx * .75), '| the bell', q(sfx[:, int(RING * SR):int((RING + 2) * SR)] * .75))
