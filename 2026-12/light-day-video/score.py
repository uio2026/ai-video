"""The music, the noises and the mix: python score.py -> build/mix.wav

One steady note, the D of the carrier, runs through the whole film and every chord is built round it. When the spacecraft
stops sending data the band stops too, and only the note is left. When it speaks again the note spells HELLO in ASCII, five tones a letter.
While the engineers switch things off, the band loses one player at a time."""
from band import *
T = timeline()['by']; NOTE_D = hz('D4'); P = {k: [] for k in ('piano', 'celesta', 'harp', 'strings', 'cello', 'bass', 'pizz', 'horn', 'flute', 'marimba')}; GM = dict(piano=0, celesta=8, harp=46, strings=48, cello=42, bass=43, pizz=45, horn=60, flute=73, marimba=12)
C = dict(D=('D2', 'A3', 'D4', 'F#4'), G=('G2', 'B3', 'D4', 'G4'), Bm=('B1', 'B3', 'D4', 'F#4'), Em=('E2', 'B3', 'D4', 'G4'), A=('A2', 'A3', 'D4', 'E4'), Gm=('G2', 'A#3', 'D4', 'G4'), Bb=('A#1', 'A#3', 'D4', 'F4'), F=('F2', 'A3', 'D4', 'F4'), D5=('D2', 'A3', 'D4', 'A4'))
ARPS = []
def n(i, t, k, v=70, d=.5): P[i].append((t, k, v, d))
def bars(t0, t1, chords, length=3.):
    """Bars that fill the time exactly, whatever the length of the speech."""
    k = max(1, round((t1 - t0) / length)); d = (t1 - t0) / k; return [(t0 + i * d, d, C[chords[i % len(chords)]]) for i in range(k)]
def pad(B, v=50, i='strings', up=0): [n(i, t, midi(k) + up, v, d * 1.02) for t, d, c in B for k in c[1:]]
def low(B, v=62, i='bass'): [n(i, t, c[0], v, d * .96) for t, d, c in B]
def arp(B, g=1., q=8, wide=2):
    for t, d, c in B:
        ks = [midi(k) + 12 * o for o in range(wide) for k in c[1:]]; seq = ks + ks[-2:0:-1]
        for j in range(q): ARPS.append((t + j * d / q, seq[j % len(seq)], g * (1. if j % 4 == 0 else .72), (-1) ** j * .35))
MOTIF = [('A4', 1), ('D5', 1.5), ('F#5', .5), ('E5', 1), ('D5', 2)]
def motif(i, t, beat=.62, v=78, up=0, k=99):
    for m, d in MOTIF[:k]: n(i, t, midi(m) + up, v, d * beat * 1.05); t += d * beat
    return t
s = T['hook']; GONE = s.start + s.e(0) + .02; MOON = GONE + 1.28                       # the hello leaves, and light needs 1.28 seconds to the Moon
B = bars(s.start + s.c(2) - .2, s.end, ('D', 'G', 'Bm', 'A')); arp(B, .5); pad(B, 34); [n('harp', GONE + .055 * i, 62 + [0, 4, 7, 9][i % 4] + 12 * (i // 4), 66 - i, 1.) for i in range(14)]; n('celesta', MOON, 'D6', 74, 1.5); n('bass', MOON, 'D2', 60, 2.)
s = T['title']; B = bars(s.start, s.end, ('D', 'G'), 2.8); arp(B, .9, 12); pad(B, 74); pad(B, 54, 'horn', -12); low(B, 84); motif('flute', s.start + .1, .55, 92, 12); motif('celesta', s.start + .1, .55, 84, 12); motif('strings', s.start + .1, .55, 84)
s = T['ship']; B = bars(s.start, s.end, ('D', 'Bm', 'Em', 'A', 'D', 'G', 'Em', 'A')); arp(B, .42); low(B, 54, 'pizz'); [n('pizz', t + d / 2, midi(c[0]) + 12, 44, .3) for t, d, c in B]; [n('marimba', t + d * q / 8, c[1 + (q * 3) % 3], 40 + 8 * (q % 4 == 0), .2) for t, d, c in B[2:] for q in (0, 3, 4, 6, 7)]; motif('celesta', s.start + s.c(4) + 1.9, .3, 74, 12)
s = T['planets']; j, r = s.start + s.c(0, 0), s.start + s.c(1, 0); B = bars(s.start, r - .1, ('D', 'Bb', 'Gm', 'D')); pad(B, 66); pad(B, 60, 'horn', -12); low(B, 80); arp(B, .5, 12); B = bars(r - .1, s.start + s.c(2) - .1, ('G', 'D', 'Em', 'A')); arp(B, .8, 12, 3); pad(B, 52); low(B, 60); motif('flute', r, .6, 72, 12); B = bars(s.start + s.c(2) - .1, s.end, ('Bm', 'G')); arp(B, .5); low(B, 44)
s = T['dot']; B = bars(s.start, s.end, ('Gm', 'D', 'Bb', 'F', 'Gm', 'D')); [n('piano', t + d * q / 4, midi((c[1], c[2], c[3], c[2])[q]) + (12 if q == 2 else 0), 46 - 4 * q, d * .6) for t, d, c in B for q in range(4)]; low(B, 40, 'cello'); motif('piano', s.start + s.c(0, 1) + .2, .8, 58, 12)
s = T['edge']; B = bars(s.start, s.end, ('Bb', 'F', 'Gm', 'D')); pad(B, 40); low(B, 50, 'cello'); arp(B[2:], .35)
s = T['line']; e = s.start + s.lines[2]['caps'][2]['end'] - s.start - .25; B = bars(s.start, e, ('D', 'G', 'Bm', 'A', 'D', 'Bb', 'Gm', 'A')); arp(B, .6, 12); pad(B, 54); low(B, 70); [n('pizz', t + d * q / 4, midi(c[0]) + 12, 52, .25) for t, d, c in B for q in (1, 2, 3)]; motif('horn', s.start + s.c(0, 2) - .2, .62, 78); motif('flute', s.start + s.c(0, 2) - .2, .62, 80, 12); STOP = e
s = T['repair']; B = bars(s.start + .3, s.end, ('Gm', 'Bb', 'Gm', 'D')); low(B, 46, 'cello'); [n('pizz', t + d * q / 4, c[1 + q % 3], 42 + 6 * (q == 0), .25) for t, d, c in B[1:] for q in range(4)]; [n('piano', t + d * .5, midi(c[3]) + 12, 38, 1.) for t, d, c in B[3:]]
s = T['speaks']; TALK = s.start + s.w(0, 'talk') - .1; BACK = s.start + s.c(1) - .2; B = bars(TALK + 1.2, s.end, ('D', 'G', 'Bm', 'A'), 2.8); arp(B, .8, 12, 3); pad(B, 70); pad(B, 54, 'horn', -12); low(B, 76); motif('flute', TALK + 1.4, .55, 90, 12); motif('celesta', TALK + 1.4, .55, 80, 24); motif('strings', BACK + 3.4, .6, 76, 12)
s = T['care']; OFF = [s.start + s.c(0, 1) + .75 + .62 * i for i in range(7)]; B = bars(s.start, s.end, ('D', 'Bm', 'G', 'Gm', 'D', 'Bm')); low(B, 58); pad(B, 48); arp(B, .55, 12)
for i, (k, v) in enumerate((('horn', 44), ('flute', 48), ('marimba', 44), ('pizz', 46), ('harp', 46), ('strings', 0), ('bass', 0))):      # who stops at which switch
    if v: [n(k, t + d * (i % 3) / 6, midi(c[1 + i % 3]) + (12 if k in ('flute', 'harp') else 0), v, d * .5) for t, d, c in B if t + d * (i % 3) / 6 < OFF[i]]
    else: P[k] = [(t, m, w, min(d, OFF[i] - t)) if t < OFF[i] else None for t, m, w, d in P[k] if not (OFF[i] <= t < s.end)]; P[k] = [x for x in P[k] if x]
ARPS = [a for a in ARPS if not s.start + s.c(1, 0) - .3 < a[0] < s.end]; [n('piano', t + d * q / 4, midi(c[1 + q % 3]), 34, d * .5) for t, d, c in B if t > s.start + s.c(1, 0) for q in range(4)]
s = T['hello']; B = bars(s.start, s.end, ('D', 'G', 'Bm', 'G', 'D', 'A')); arp(B, .5); pad(B, 36); low(B[2:], 46, 'cello'); motif('celesta', s.start + s.e(1) + .1, .5, 70, 12)
s = T['credit']; B = bars(s.start, s.end - 2.4, ('G', 'D5'), 2.6); arp(B[:1], .5); pad(B, 48); low(B, 54); motif('flute', s.start + .2, .55, 66, 12); motif('celesta', s.start + .2, .55, 70, 12)
def pluck(f, g):
    t = tt(1.1); x = sum(np.sin(2 * np.pi * f * k * t) / k ** 1.35 * np.exp(-t * (2.6 + 1.5 * k)) for k in range(1, 9) if f * k < 9000); return x * np.minimum(t / .004, 1) * g
def carrier():
    """The note itself: quiet under the band, alone in the middle, and it spells HELLO when it starts to talk."""
    k = np.arange(L) / SR; a, b = T['tone'], T['repair']; pts = [(0, 0), (1.0, 0), (2.4, .5), (GONE + 1, .30), (STOP - .3, .30), (STOP + .5, 1.), (a.end, .95), (b.start + b.c(0) + 1, .42), (b.end, .55), (TALK - .6, .95), (TALK + 1.6, .8), (TALK + 3.4, .28), (T['care'].start + T['care'].c(1), .30), (T['care'].end, .5), (T['hello'].start + 3, .28), (T['credit'].start + 3, .30), (DUR - 1.7, .55), (DUR - .1, .0)]
    g = np.interp(k, *zip(*pts)); bits = ''.join(f'{ord(x):08b}'[3:] for x in 'HELLO'); f = np.full(L, NOTE_D); st = .105
    for i, c in enumerate(bits * 2):
        i0, i1 = int((TALK + i * st) * SR), int((TALK + (i + 1) * st) * SR); f[i0:i1] = hz('A4') if c == '1' else hz('D4') if i < 25 else hz('F#4')
    w = 2 * np.pi * np.cumsum(f) / SR; return (np.sin(w) + .10 * np.sin(2 * w + .4) + .03 * np.sin(3 * w)) * g
def noises(_):
    b = Bus(7); R = b.R; k = np.arange(L) / SR; m = R.normal(0, 1, L); hiss = bp(m, 500, 7000) * .012; dust = np.zeros(L); i = R.integers(0, L, int(DUR * 9)); dust[i] = R.exponential(.5, len(i)) * R.choice((-1, 1), len(i)); dust = bp(dust, 900, 7500, 1) * .9; near = np.interp(k, [0, .35, .4, 3, 12, STOP, STOP + 1, T['speaks'].start, T['speaks'].end, T['credit'].start, DUR - .2, DUR], [0, 0, 1.4, 1., .35, .35, .8, .8, .35, .5, 1., .0]); b.put((hiss + dust) * near, 0, 1., 0, 0)
    b.put(add(thump(52, .5), bp(R.normal(0, 1, int(.12 * SR)), 300, 4000) * np.exp(-tt(.12) * 40) * .5), .38, .7)      # the needle comes down
    t = tt(1.5); b.put(np.sin(2 * np.pi * np.cumsum(900 + 1500 * np.exp(-t * 3)) / SR) * np.exp(-t * 3.2) * np.minimum(t / .004, 1), GONE, .16, 0, .8); b.put(whoosh(R, 1.6, 200, 3000, .12), GONE - .1, .30, .1, .4); b.put(whoosh(R, 1.3, 90, 900, .5), MOON - .62, .55, .5, .3)
    s = T['title']; b.put(whoosh(R, 1.8, 120, 1500, .8), s.start - 1.5, .35, 0, .4); b.put(whoosh(R, 1.3, 120, 1800, .3), s.end - .9, .3, 0, .4)
    s = T['ship']; [b.put(tick(R, 1800 + 60 * (i % 5), .03), s.start + s.c(2, 1) + .035 * i, .10, -.6 + 1.2 * (i % 13) / 12) for i in range(50)]; b.put(paper(R, .5), s.start + s.c(4), .10, .3)
    s = T['planets']; b.put(flt(b.noise(3.4), 160) * env(tt(3.4), 3.4, .4, 2.4), s.start + s.w(0, 'volcano') - .1, 1.1, .3, .3); b.put(whoosh(R, 1.8, 150, 2400, .55), s.start + s.w(1, 'threw') - .5, .5, .1, .4)
    s = T['dot']; b.put(tick(R, 1500, .05) , s.start + s.w(0, 'picture') - .05, .5, .1, .4); b.put(add(tick(R, 900, .06), tick(R, 600, .06)), s.start + s.w(1, 'off') - .05, .7, 0, .5); b.put(thump(60, .5), s.start + s.w(1, 'off') - .05, .5)
    s = T['edge']; o = s.start + s.c(1); hi, lo = s.start + s.c(1, 2) - .05, s.start + s.w(1, 'inside') - .1
    for t0, f, d in ((lo, 'D3', 2.6), (hi, 'D6', 4.2)): t = tt(d); b.put(sum(np.sin(2 * np.pi * hz(f) * r * t + R.random()) * a for r, a in ((1, 1), (2.01, .22), (1.004, .6))) * env(t, d, .35, 1.8), t0, .15 if f == 'D3' else .055, .1, .9)      # the gas rings low inside and high outside
    s = T['line']; b.put(whoosh(R, .9, 200, 3500, .5), s.start + s.w(0, 'line') - .5, .35, 0, .3); [b.put(add(thump(88 + 10 * (i % 2), .14), tick(R, 700, .04, .4)), s.start + s.c(1, 1) - .1 + .30 * i * (.955 ** i), .28 * .97 ** i, .25 * (-1) ** i, .1) for i in range(26)]
    s = T['tone']; b.put(add(tick(R, 1100, .05), tick(R, 500, .07)), s.start + s.c(2) - .3, .35, 0, .4)
    s = T['repair']; [b.put(tick(R, 2100 if i % 2 else 1500, .025), s.start + .4 + i * .75, .10, .1, .3) for i in range(int((s.end - s.start - .6) / .75))]; [b.put(paper(R, .45), s.start + s.c(1) + x, .22, y) for x, y in ((.1, -.3), (.7, .2), (1.3, -.1), (3.6, .3))]; [b.put(add(tick(R, 1300, .03), tick(R, 700, .03)), s.start + s.c(2, 1) - .3 + .11 * i, .22, -.5 + .05 * i) for i in range(16)]
    [b.put(add(tick(R, 900, .05), thump(120, .12, .6)), x, .6, -.6 + .2 * i, .3) for i, x in enumerate(OFF)]; s = T['care']; x = s.start + s.w(1, 'fridge') - .2; b.put(add(tick(R, 700, .06), thump(90, .2, .7)), x, .5, .1, .2); t = tt(3.); b.put((np.sin(2 * np.pi * 100 * t) + .5 * np.sin(2 * np.pi * 200 * t)) * env(t, 3., .3, .25), x, .035); y = s.start + s.c(1, 2) - .25; b.put(add(thump(75, .3), tick(R, 500, .05)), y, .7)
    s = T['credit']; [b.put(add(tick(R, 500, .05), thump(66, .2, .8)), s.end - 5.4 + 1.8 * i, .26, 0, .1) for i in range(3)]; return b.dry, b.wet
def plucks(_):
    b = Bus(3); m = {}
    for t, k, g, p in ARPS:
        if k not in m: m[k] = pluck(hz(k), 1.)
        b.put(m[k], t, g * .10, p, .5); b.put(m[k], t + .375, g * .035, -p, .5)
    return b.dry, b.wet
if __name__ == '__main__':
    with ProcessPoolExecutor(2) as ex: a, c = ex.submit(noises, 0), ex.submit(plucks, 0); I = band({k: (GM[k], P[k]) for k in P}, 4); fx, ar = a.result(), c.result()
    G = dict(piano=1.5, celesta=.75, harp=.8, strings=.75, cello=1.2, bass=1.3, pizz=1.2, horn=.6, flute=.55, marimba=1.0); PAN = dict(celesta=.3, harp=-.35, cello=-.2, pizz=.25, horn=-.25, flute=.2, marimba=.4); mus = sum(I[k] * G[k] for k in I); mus = mus * (.075 / rms(mus)) + ar[0] * 1.15
    cut = np.clip((STOP - np.arange(L) / SR) / .05, 0, 1); back = np.clip((np.arange(L) / SR - T['tone'].end) / .05, 0, 1); mus = (mus + room(mus * .30 + ar[1], 2.6)) * np.maximum(cut, back)
    v = voice(); dk = duck(v, 1.4); ton = carrier() * .052; sfx = fx[0] + room(fx[1], 2.0, seed=4) * .6; x = mus * dk * .80 + sfx * .55 * (.6 + .4 * dk) + ton * (.65 + .35 * dk) + v
    master(x); said_ = np.abs(v) > .01; q = lambda z: round(20 * np.log10(rms(z)), 1); print('voice', q(v[said_]), '| music under it', q((mus * dk * .8)[:, said_]), '| effects', q(sfx * .55), '| note alone', q(ton[int((T['tone'].start + 5) * SR):int((T['tone'].start + 6) * SR)]))
