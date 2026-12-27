"""The organ of a merry-go-round: python score.py -> build/mix.wav

It has one waltz. In the first shot every new circle brings a new voice into it. When the great mathematicians say no, it stops with the
lamps. For "This is one tone. Two. Three. Four." nobody plays: these are pure waves, added one by one, until they are an organ."""
from band import *
from scenes import T
GM = dict(organ=19, reed=20, piccolo=72, glock=9, tuba=58, box=10, clarinet=71, strings=48, celesta=8, drums=128, pizz=45); P = {k: [] for k in GM}
def n(i, t, k, v=70, d=.3): P[i].append((t, k, v, d))
def c_(k, l, c=0): return T[k].start + T[k].c(l, c)
def e_(k, l): return T[k].start + T[k].e(l)
def w_(k, l, x, j=0): return T[k].start + T[k].w(l, x, j)
WALTZ = [('A4', 1), ('D5', 1), ('F#5', 1), ('A5', 2), ('F#5', 1), ('G5', 1), ('E5', 1), ('C#5', 1), ('D5', 3), ('B4', 1), ('E5', 1), ('G5', 1), ('B5', 2), ('A5', 1), ('G5', 1), ('F#5', 1), ('E5', 1), ('D5', 3)]
CH = [('D2', 'A3', 'D4', 'F#4'), ('D2', 'A3', 'D4', 'F#4'), ('A1', 'A3', 'C#4', 'G4'), ('D2', 'A3', 'D4', 'F#4'), ('E2', 'G3', 'B3', 'E4'), ('G2', 'G3', 'B3', 'D4'), ('A1', 'G3', 'C#4', 'E4'), ('D2', 'A3', 'D4', 'F#4')]
def tune(i, t0, t1, beat, v=66, up=0, bar=0, minor=False, short=.92):
    q = -3. * bar
    for _ in range(9):
        for k, d in WALTZ:
            t = t0 + q * beat
            if t >= t1 - .1: return
            t >= t0 - .01 and n(i, t, midi(k) + up - (1 if minor and k[:2] in ('F#', 'C#', 'B4', 'B5') else 0), v + (5 if q % 3 < .01 else 0), min(d * beat * short, t1 - t)); q += d
def pah(t0, t1, beat, v=56, bar=0, bass='tuba', mid='reed', drum=False, minor=False):
    j = 0
    while t0 + j * beat < t1 - .1:
        t, c = t0 + j * beat, CH[(j // 3 + bar) % 8]
        if j % 3 == 0: n(bass, t, c[0], v + 6, beat * .8); drum and n('drums', t, 36, v - 6, .1)
        else: [n(mid, t, midi(k) - (1 if minor and '#' in k else 0), v - 14, beat * .4) for k in c[1:]]; drum and n('drums', t, 42, v - 22, .05)
        j += 1
def band_(t0, t1, beat, v=62, bar=0, lead='organ', **k): tune(lead, t0, t1, beat, v, 0, bar, k.get('minor', False)); pah(t0, t1, beat, v - 6, bar, **k)
s, B = T['hook'], .36; a, b = c_('hook', 1) - .2, c_('hook', 2) - .1; on = [s.start + .4, w_('hook', 1, 'small') - .1, c_('hook', 1, 1) - .1, w_('hook', 1, 'And', 1) - .1]; m = lambda t: s.start + .4 + math.ceil((t - s.start - .4) / (3 * B)) * 3 * B; bars = lambda t: round((m(t) - on[0]) / (3 * B)) % 8
[n('tuba', s.start + .4 + 3 * B * i, CH[i % 8][0], 60, B * 1.4) for i in range(int((b - s.start - .5) / (3 * B)))]; pah(m(on[1]), b - .1, B, 56, bars(on[1]), bass='pizz'); tune('box', m(on[2]), b - .1, B, 58, 0, bars(on[2])); tune('piccolo', m(on[3]), b - .1, B, 50, 0, bars(on[3])); [n('glock', b + .05 * i, midi('D5') + (0, 4, 7, 12, 16, 19, 24)[i], 60, .5) for i in range(7)]; band_(b + .4, s.end - .1, .30, 74, 4, drum=True)
s = T['title']; band_(s.start + .05, s.end - .1, .29, 84, 0, drum=True); tune('piccolo', s.start + .05, s.end - .1, .29, 60, 12); tune('glock', s.start + .05, s.end - .1, .29, 50, 12)
s = T['cat']; b, e, f, g = (c_('cat', i) - .15 for i in (1, 2, 3, 4)); band_(s.start + .2, b - .2, .42, 50, 0, 'reed', bass='pizz'); [n('tuba', b + .2 * i, k, 64, .18) for i, k in enumerate(('D2', 'A2', 'D3'))]; [n('clarinet', e + .16 * i, k, 62, .15) for i, k in enumerate(('D4', 'F#4', 'A4', 'F#4', 'D4'))]; [n('organ', f + .085 * i, midi('D4') + (0, 2, 4, 5, 7, 9, 11, 12, 14, 16, 17, 19)[i % 12] + 0, 58, .1) for i in range(12)]; band_(f + 1.3, s.end - .2, .36, 58, 4)
s = T['sky']; [n('strings', s.start + .1, k, 44, c_('sky', 2) - s.start) for k in ('D3', 'A3', 'E4')]; [n('celesta', s.start + .5 + .54 * i, midi(k) + 12, 44, 1.2) for i, (k, d) in enumerate((WALTZ * 3)[:int((c_('sky', 2) - s.start - .8) / .54)])]; band_(c_('sky', 2) - .1, s.end - .2, .38, 50, 0, 'reed', bass='pizz')
s = T['fourier']; b, e, f = c_('fourier', 1, 1) - .3, c_('fourier', 2) - .3, c_('fourier', 3) - .3; no = w_('fourier', 3, 'no') - .05; band_(s.start + .2, b, .46, 48, 0, 'clarinet', bass='pizz', minor=True); tune('organ', b, e - .1, .40, 54, 0, 0); pah(b, e - .1, .40, 46, 0); [n('strings', e, k, 48, f - e) for k in ('D3', 'F#3', 'A3', 'D4')]; [n('glock', e + .4 + .27 * i, midi('A4') + round(9 * math.sin(i * .72)), 42, .5) for i in range(int((f - e - .6) / .27))]; band_(f, no - .02, .32, 62, 0, 'organ', drum=True); band_(no + 1.0, s.end - .1, .42, 38, 0, 'box', bass='pizz')
s = T['corner']; w = [w_('corner', 1, x) for x in ('One', 'Three', 'Ten', 'hundred')]; band_(s.start + .2, w[0] - .3, .44, 48, 4, 'reed', bass='pizz'); [n('organ', w[0] + .11 * i, midi('D4') + round(12 * math.sin(math.pi * i / 10)), 54, .12) for i in range(11)]; [n('organ', t, k, 60, .5) for t, ks in zip(w[1:3], (('D4', 'A4'), ('D4', 'F#4', 'A4', 'D5'))) for k in ks]; [n('organ', w[3], k, 78, .8) for k in ('D3', 'A3', 'D4', 'F#4', 'A4', 'D5')]; a = c_('corner', 2); [n('glock', a + .3 + .10 * i, midi('D6') + (0 if i % 2 else 3), max(60 - 5 * i, 20), .3) for i in range(9)]; band_(c_('corner', 3) - .1, s.end - .2, .40, 52, 0, 'organ', bass='pizz')
s = T['ear']; x = e_('ear', 0); tune('box', s.start + .2, x - .1, .46, 46, 12); o_ = c_('ear', 3) - .1; band_(o_ + .1, s.end - .1, .27, 92, 0, drum=True); tune('piccolo', o_ + .1, s.end - .1, .27, 62, 12)
s = T['photo']; band_(s.start + .1, c_('photo', 2) - .3, .36, 58, 0, 'organ', bass='pizz'); tune('piccolo', s.start + .1, c_('photo', 0, 2), .36, 48, 12); a = c_('photo', 2) - .3; [n('strings', a, k, 46, s.end - a) for k in ('B2', 'F#3', 'D4', 'A4')]; [n('pizz', a + .24 * i, midi('B3') + (0, 3, 7, 10, 12, 10, 7, 3)[i % 8], 46, .14) for i in range(int((s.end - a - .5) / .24))]
s = T['whiskers']; g = c_('whiskers', 4) - .2; [n('clarinet', s.start + .2 + .30 * i, k, 60, .24) for i, k in enumerate(('A3', 'D4', 'C#4', 'D4', 'F#4', 'E4'))]; band_(c_('whiskers', 1) - .1, c_('whiskers', 2) - .2, .40, 48, 0, 'clarinet', bass='pizz'); [n('clarinet', c_('whiskers', 2) + .45 + .15 * i, k, 60, .13) for i, k in enumerate(('D4', 'C#4', 'C4', 'B3'))]; [n('organ', c_('whiskers', 3) + .055 * i, midi('D4') + i, 50, .06) for i in range(25)]; [n('strings', g, k, 42, s.end - g) for k in ('D3', 'A3', 'F#4')]; [n('celesta', g + .5 * i, midi('D5') + 2 * i, 40, 1.) for i in range(9)]
s = T['end']; band_(s.start + .2, s.end - .3, .46, 50, 0, 'box', bass='pizz', mid='celesta'); s = T['credit']; band_(s.start + .05, s.end - 1.6, .28, 84, 0, drum=True); tune('piccolo', s.start + .05, s.end - 1.6, .28, 58, 12); [n('organ', s.end - 1.5, k, 80, 1.2) for k in ('D3', 'A3', 'D4', 'F#4', 'A4', 'D5')]; n('tuba', s.end - 1.5, 'D2', 80, 1.); n('glock', s.end - 1.5, 'D6', 70, 1.)
ON = [(c_('ear', 1), 1, 1.), *((w_('ear', 2, x), h, a) for x, h, a in (('Two', 2, .7), ('Three', 3, .55), ('Four', 4, .45)))]
def noises(_):
    b = Bus(10); R = b.R; q = tt(DUR); x = bp(R.normal(0, 1, len(q)), 250, 1100) * (.6 + .4 * np.sin(2 * np.pi * q / 7.3)); b.put(x, 0, .0055, 0, .2)      # a crowd, far off
    def shutter(t, g=.4): b.put(add(tick(R, 2600, .02), tick(R, 900, .04, .6)), t, g, 0, .15)
    s = T['hook']; on, a, z = s.start + max(s.w(0, 'shutter') - .2, 0), c_('hook', 1) - .2, c_('hook', 2) - .1; shutter(on); shutter(z, .3)
    def turn(t, d, f, g=.03, sw=3.4): y = tt(d); b.put(np.sin(2 * np.pi * np.cumsum(f * (1 + .02 * np.sin(2 * np.pi * y / sw))) / SR) * (.6 + .4 * np.sin(2 * np.pi * y / sw)) * env(y, d, .2, .3), t, g, 0, .3)
    [turn(t, z - t, f, .028, sw) for t, f, sw in ((s.start + .1, 146.8, 3.4), (s.start + s.w(1, 'small') - .1, 220., .85), (s.start + s.c(1, 1) - .1, 293.7, .49), (s.start + s.w(1, 'And', 1) - .1, 440., .31))]; b.put(whoosh(R, 1.9, 300, 3200, .8), z, .13, 0, .4)
    [b.put(whoosh(R, .8, 400, 3000, .7), t, .10, 0, .3) for t in (c_('cat', 1), c_('cat', 2), c_('cat', 3), c_('sky', 1) - .3, c_('fourier', 2) - .2, c_('whiskers', 3), c_('whiskers', 4))]; y = tt(1.); [b.put(np.sin(2 * np.pi * (1800 + 700 * i) * y) * np.exp(-y * 5) * np.minimum(y / .002, 1), T['title'].start + .5 + .42 * i, .02, -.5 + .2 * i, .6) for i in range(6)]
    b.put(bp(R.normal(0, 1, int(3.4 * SR)), 1800, 7000) * env(tt(3.4), 3.4, .8, 1.2), T['fourier'].start + T['fourier'].w(0, 'sauna') - .4, .035, 0, .3); t = T['fourier'].start + T['fourier'].w(3, 'no') - .05; b.put(add(thump(62, .5, 1.3), tick(R, 380, .1), tick(R, 1500, .03)), t, .55, 0, .4); y = tt(.5); b.put(np.sin(2 * np.pi * 50 * y) * env(y, .5, .02, .4), t, .10, 0, .2); b.put(add(tick(R, 1500, .04), thump(120, .1, .5)), t + .55, .3, 0, .3)
    lo, hi = T['ear'].start + T['ear'].w(0, 'High'), T['ear'].start + T['ear'].w(0, 'low'); y = tt(.9); b.put(np.sin(2 * np.pi * 2637 * y) * env(y, .9, .02, .3), lo + .1, .030, -.3, .4); b.put(np.sin(2 * np.pi * 110 * y) * env(y, .9, .02, .3), hi + .1, .12, .3, .4); z = c_('ear', 3) - .05
    for t, h, a in ON: y = tt(z - t + .15); b.put(np.sin(2 * np.pi * 146.83 * 2 * h * y) * env(y, z - t + .15, .03, .12), t, .085 * a, 0, .3)
    y = tt(.9); b.put(sum(a * np.sin(2 * np.pi * 293.66 * h * y) for h, a in ((1, 1.), (2, .7), (3, .55), (4, .45), (5, .3), (6, .25), (8, .15))) * env(y, .9, .02, .5), z, .075, 0, .3)
    th = c_('photo', 0, 2); [b.put(add(bell(R.uniform(2400, 4200), .25, .5), tick(R, 3000, .01)), t, .05, R.uniform(.1, .7), .4) for t in th + .55 + np.sort(R.uniform(0, 1.1, 36))]; a, z2 = c_('photo', 2, 1), e_('photo', 2) - .3; [b.put(np.sign(np.sin(2 * np.pi * (180 + 14 * i) * tt(.07))) * env(tt(.07), .07, .003, .02), a + (z2 - a) * i / 24, .030, -.4, .3) for i in range(24)]
    t = T['end'].start + T['end'].e(1) + .55; y = tt(.62); f = np.interp(y, [0, .12, .4, .62], [430, 620, 560, 400]) * (1 + .02 * np.sin(2 * np.pi * 24 * y)); src = sum(np.sin(2 * np.pi * np.cumsum(f) / SR * k) / k ** .8 for k in range(1, 12)); b.put((bp(src, 700, 1500) + .7 * bp(src, 2000, 3400)) * env(y, .62, .05, .25) * (1 - .35 * (np.sin(2 * np.pi * 24 * y) > .4)), t, .055, -.5, .4); shutter(T['credit'].start - .05, .35); s = T['credit']; [b.put(tick(R, 700 - 40 * i, .04), s.start + 2.5 + .5 * i, .10, -.6 + .2 * i, .4) for i in range(6)]; return b.dry, b.wet
if __name__ == '__main__':
    with ProcessPoolExecutor(1) as ex: f = ex.submit(noises, 0); I = band({k: (GM[k], P[k]) for k in P}, 4); fx = f.result()
    G = dict(organ=.75, reed=.6, piccolo=.55, glock=.5, tuba=1., box=1.1, clarinet=.8, strings=.6, celesta=.8, drums=.6, pizz=1.); PAN = dict(organ=.1, reed=-.25, piccolo=.3, glock=-.3, box=.2, clarinet=-.2, celesta=.35); pan = lambda x, p: x * np.array([[1 - max(p, 0)], [1 + min(p, 0)]])
    mus = sum(pan(I[k], PAN.get(k, 0.)) * G[k] for k in I); mus = mus * (.075 / rms(mus)); low = np.stack([flt(m, 3800, 'low', 4) for m in mus]); a, z = int(c_('photo', 0, 2) * SR), int((c_('photo', 2) - .3) * SR); g = np.zeros(L); g[a:z] = np.minimum(np.minimum(np.arange(z - a) / (.6 * SR), 1), np.arange(z - a)[::-1] / (.3 * SR) + 0.); g = np.clip(g, 0, 1); mus = mus * (1 - g) + low * g      # the finest ripples of the music are thrown away too
    mus = mus + room(mus * .30, 1.9); v = voice(); dk = duck(v, 1.5); sfx = fx[0] + room(fx[1], 1.8, seed=3) * .6; x = mus * dk * 1.25 + sfx * (.6 + .4 * dk) * .85 + v; master(x); said_ = np.abs(v) > .01; q = lambda z: round(20 * np.log10(rms(z)), 1); print('voice', q(v[said_]), '| music under it', q((mus * dk * 1.25)[:, said_]), '| effects', q(sfx * .85))
