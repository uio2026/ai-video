"""The hum of the tube, a siren behind a wall, a telephone, and almost no music: python score.py -> build/mix.wav

The buzz is the beam itself. Its pitch is the rate at which the drawing comes round (build/beam.npy), so when there is too much to
draw it sinks into a flutter that can be counted, and when only one line is left it is steady."""
from band import *
from scenes import ALARM, HITS, SAID, T
P = {k: [] for k in ('piano', 'cello', 'strings', 'bass')}; GM = dict(piano=0, cello=42, strings=48, bass=43)
def n(i, t, k, v=50, d=2.): P[i].append((t, k, v, d))
def t_(k, l, c=0): return T[k].start + T[k].c(l, c)
def e_(k, l): return T[k].start + T[k].e(l)
[n('strings', T['title'].start + .2, k, 40, 4.6) for k in ('D3', 'A3')]; n('piano', T['title'].start + .3, 'D4', 46, 4.); n('piano', T['title'].start + 2.2, 'A3', 38, 3.)
[n('cello', t_('autumn', 1) - .1, k, 44, 3.6) for k in ('D2', 'A2')]
a = t_('sun', 0); [n('strings', a + x, k, v, d) for x, d, v, ks in ((-.3, 4.6, 34, ('D3', 'A3', 'F#4')), (4.2, 4.6, 36, ('B2', 'F#3', 'D4')), (8.7, 6.6, 34, ('G2', 'D3', 'B3', 'A4'))) for k in ks]; [n('piano', a + x, k, 40, 3.) for x, k in ((.2, 'F#5'), (2.4, 'A5'), (4.6, 'D5'), (6.8, 'F#5'), (9.2, 'B4'), (12., 'A4'))]
a = T['end'].start; [n('cello', a + x, k, 46, d) for x, d, k in ((.6, 3.4, 'D3'), (4.2, 3.2, 'A2'), (7.6, 4.2, 'B2'), (12., 4., 'G2'))]; [n('piano', a + x, k, 38, 3.) for x, k in ((1., 'A4'), (2.6, 'F#4'), (4.6, 'E4'), (8., 'D4'), (10., 'F#4'), (12.4, 'B3'))]; b = e_('end', 2) + .5; [n('piano', b, k, 40, 5.) for k in ('D3', 'A3', 'D4')]; n('piano', T['credit'].start + 1., 'A4', 36, 4.); n('piano', T['credit'].start + 2.6, 'D4', 34, 4.)
def siren(d, R):
    """Two notes that climb and fall, as they come through a thick wall."""
    t = tt(d); f = 330 + 150 * (.5 - .5 * np.cos(2 * np.pi * t / 1.9)); x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * .5 + np.sin(2 * np.pi * np.cumsum(f) / SR); return flt(flt(x, 720), 160, 'high') * env(t, d, .25, .9) * .105
def tube():
    b = np.load(HERE / 'build/beam.npy'); m = len(b); k = np.arange(L) / SR; q = np.arange(m) / FPS; rate = np.where(b[:, 1] >= 1, 60., 30. * b[:, 1] * 2); rate = np.interp(k, q, np.convolve(np.pad(rate, 6, 'edge'), np.ones(13) / 13, 'valid')); ph = np.cumsum(rate) / SR; saw = 2 * (ph % 1) - 1; pulse = np.exp(-(ph % 1) * 9) - .11; much = np.interp(k, q, np.convolve(np.pad(np.clip(b[:, 0] / 16000, 0, 3), 6, 'edge'), np.ones(13) / 13, 'valid'))
    x = bp(pulse, 90, 1700) * (.10 + .42 * np.clip(much, 0, 2.2)) + bp(saw, 60, 400) * .10; h = .5 * np.sin(2 * np.pi * 50 * k) + .8 * np.sin(2 * np.pi * 100 * k + .3) + .25 * np.sin(2 * np.pi * 150 * k) + .10 * np.sin(2 * np.pi * 300 * k); w = .012 * np.sin(2 * np.pi * 7812 * k); on = np.interp(k, [0, .3, 1.4, T['credit'].start + 4.4, DUR - .5, DUR], [0, 0, 1, 1, .5, 0]); return (x * .8 + h * .22 + w) * on
def noises(_):
    b = Bus(3); R = b.R; w = lambda k, l, x, j=0: T[k].start + T[k].w(l, x, j); click = lambda f=900, g=1.: add(tick(R, f, .04), thump(150, .05, .6)) * g
    b.put(add(click(500), thump(60, .3, .6)), .35, .5); t = tt(1.2); b.put(np.sin(2 * np.pi * np.cumsum(7000 * (1 - np.exp(-t * 4)) + 200) / SR) * env(t, 1.2, .1, .8), .4, .03)
    [b.put(click(1500, .5), T['dark'].start + T['dark'].c(2) + 1.2 + i / 9, .08, .4, .3) for i in range(10)]; [b.put(click(1300, .5), T['title'].start + .1 + .115 * i, .10, -.5 + .05 * i, .3) for i in range(20)]
    x = b.noise(3.2); b.put(bp(x, 60, 500) * env(tt(3.2), 3.2, 1.6, 1.2), w('autumn', 0, 'fighter') - .4, .30, -.2, .4)      # something passes, high up
    b.put(siren(5.2, R), ALARM, .34, 0, .8); b.put(siren(3.6, R), ALARM + 5.4, .10, 0, .8); [b.put(siren(2.4, R), h, .22 + .03 * i, .2 * (-1) ** i, .8) for i, h in enumerate(HITS)]; b.put(siren(4.6, R), t_('more', 3) - .4, .30, 0, .9); b.put(siren(2.2, R), T['think'].start - .3, .10, 0, .9)
    [b.put(click(700, 1.), x, .30, 0, .4) for x in (ALARM - .05, *HITS, t_('more', 3) - .42)]; [b.put(click(2100 + 300 * R.random(), .6), t_('alarm', 1, 1) + .06 * i + .015 * R.random(), .14, .3, .3) for i in range(24)]
    [b.put(bell(f, .5) * (np.sin(2 * np.pi * 22 * tt(.5)) > 0), x + j * .03, g, p, .5) for x, g, p in ((w('phone', 0, 'ring'), .07, -.1), (w('phone', 0, 'ring') + .55, .07, -.1), (w('phone', 0, 'wake') - .3, .05, .4), (w('phone', 0, 'wake') + .25, .05, .4)) for j, f in enumerate((1180, 1480))]; b.put(click(420, 1.2), t_('phone', 0) - .3, .25)
    h = t_('phone', 2); [b.put(thump(52, .22) * .9, h - .3 + .86 * i + d, g, 0, .1) for i in range(5) for d, g in ((0, .5), (.24, .34))]      # a heart
    [b.put(tick(R, 2600, .02), t_('think', 1, 1) + .012 * i + .1, .06, R.uniform(-.8, .8), .4) for i in range(120)]; [b.put(add(tick(R, 700, .05), thump(120, .1, .5)), t_('think', 2) + .4 + x, .14, p, .4) for x, p in ((0, -.4), (.5, -.3), (.8, -.35), (1.6, .3), (2.1, .35))]; [b.put(np.sin(2 * np.pi * 1250 * tt(.09)) * env(tt(.09), .09, .004, .05), t_('think', 3) + 1.1 * i, .035, .5, .7) for i in range(5)]
    b.put(add(click(380, 1.4), np.r_[np.zeros(int(.09 * SR)), click(640, .8)]), w('decide', 0, 'telephone') - .45, .5, .1, .2); d = SAID - w('decide', 0, 'telephone') - .1; b.put(np.sin(2 * np.pi * 425 * tt(d)) * env(tt(d), d, .05, .05), w('decide', 0, 'telephone') + .1, .025, .1); b.put(click(460, 1.), e_('decide', 0) + .5, .3, .1)
    a, z = T['wait'].start + .6, t_('wait', 1) - .2; [b.put(add(tick(R, 1900 if i % 2 else 1500, .025), thump(260, .03, .4)), a + i, .11, .1, .35) for i in range(int(z - a))]; q = z - a; b.put(flt(b.noise(q), 90) * env(tt(q), q, 6., .3), a, .55, 0, .2)      # it ticks until nothing has come
    b.put(paper(R, .7), t_('log', 0, 1) + .2, .22, .1, .3); b.put(paper(R, .5), t_('log', 0, 1) + 1.1, .18, -.1, .3); [b.put(click(520, 1.), x - .2, .25, p, .2) for x, p in ((w('log', 1, 'telephone'), -.4), (w('log', 1, 'intercom'), .4))]; b.put(add(thump(85, .22), tick(R, 380, .06)), t_('log', 2) - .4 + 1.25, .6, -.1, .3)
    b.put(click(420, 1.), w('end', 0, 'flat') + 1.6, .22, .1, .3); [b.put(bell(f, .6), t_('end', 1) + x, .05, p, .3) for x, f, p in ((.4, 2900, -.4), (.62, 3300, -.4), (3.1, 2700, .4))]; t = tt(1.4); b.put(np.sin(2 * np.pi * np.cumsum(5200 * np.exp(-t * 3.2) + 60) / SR) * env(t, 1.4, .01, .9), DUR - 1.7, .05); b.put(click(420, 1.), DUR - 1.72, .3); return b.dry, b.wet
if __name__ == '__main__':
    with ProcessPoolExecutor(1) as ex: f = ex.submit(noises, 0); I = band({k: (GM[k], P[k]) for k in P}, 3); hum = tube(); fx = f.result()
    mus = sum(I[k] * dict(piano=1.3, cello=1.2, strings=.8, bass=1.)[k] for k in I if len(P[k])); mus = mus * .55; mus = mus + room(mus * .5, 3.2); v = voice(); dk = duck(v, .9); sfx = fx[0] + room(fx[1], 2.4, lo=120, hi=3000, seed=3) * .9; k = np.arange(L) / SR; quiet = np.interp(k, [0, SAID, SAID + 2.2, t_('wait', 1), t_('wait', 1) + 2, DUR], [1, 1, .45, .45, .8, .8]); hum = hum * quiet * .085; x = mus * dk + sfx * (.6 + .4 * dk) * .8 + hum * (.55 + .45 * dk) + v; master(x, fade=(.05, .3)); said_ = np.abs(v) > .01; q = lambda z: round(20 * np.log10(rms(z)), 1); i0, i1 = int((T['wait'].start + 6) * SR), int((T['wait'].start + 9) * SR); print('voice', q(v[said_]), '| hum under it', q((hum * (.55 + .45 * dk))[said_]), '| music', q(mus), '| siren', q(sfx[:, int(ALARM * SR):int((ALARM + 4) * SR)] * .8), '| waiting', q((x)[:, i0:i1]))
