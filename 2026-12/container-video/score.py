"""The sound: the box is the band. Struck steel, bars and hinges make the rhythm, and a brass quintet stands outside. When the docks empty, one hammer is left."""
import subprocess as sp
from concurrent.futures import ProcessPoolExecutor
import numpy as np, soundfile as sf
from band import *
from look import timeline
import scenes
TL = timeline(); T = TL['by']; DUR = TL['duration']; L = int(DUR * SR); Q = .46       # one beat
M = lambda x: [midi(k) for k in x.split()]
# (bass, chord), one bar of four beats each
MARCH = [('C2', M('Eb3 G3 C4')), ('C2', M('Eb3 G3 Bb3')), ('Ab1', M('Eb3 Ab3 C4')), ('Bb1', M('D3 F3 Bb3'))]; SUN = [('F2', M('A3 C4 F4')), ('C2', M('G3 C4 E4')), ('Bb1', M('F3 Bb3 D4')), ('C2', M('G3 Bb3 E4'))]; SEA = [('F2', M('A3 C4 E4')), ('D2', M('F3 A3 D4')), ('Bb1', M('F3 A3 D4')), ('C2', M('G3 Bb3 D4'))]
TUNE = [(0, .5, 0), (.5, .5, 3), (1, 1, 7), (2.5, .5, 7), (3, .5, 5), (3.5, .5, 3), (4, 1.5, 2), (6, .5, 0), (6.5, .5, 2), (7, 1, 3), (8, .5, 3), (8.5, .5, 5), (9, 1, 8), (10.5, .5, 7), (11, .5, 5), (11.5, .5, 3), (12, 1, 2), (13, 1, -2), (14, 2, 0)]
N = {}; HITS = []
def put(layer, t, k, v, l):
    if 0 <= t < DUR: N.setdefault(layer, []).append((float(t), int(midi(k)), int(v), float(l)))
def section(a, b, H, play, v=1., key=0, steel='abcd'):
    n = int((b - a) / Q); n -= n % 4; R = np.random.default_rng(int(a * 10)); major = H is not MARCH
    for i in range(n):
        t = a + i * Q; bs, c = H[(i // 4) % len(H)]; w = i % 4; bs = midi(bs) + key
        if 'tuba' in play and w in (0, 2): put('tuba', t, bs + (12 if bs < 34 else 0) + (7 if w == 2 else 0) - (12 if bs > 40 and w == 2 else 0), 74 * v, .7 * Q)
        if 'stab' in play and w in (1, 3): [put(nm, t, x + key, 60 * v, .32 * Q) for nm, x in zip(('bone', 'horn', 'trumpet2'), c)]
        if 'long' in play and w == 0: [put(nm, t, x + key, 50 * v, 3.9 * Q) for nm, x in zip(('bone', 'horn', 'horn'), c)]
        if 'a' in steel and w == 0: HITS.append((t, 'drum', .9 * v, 0.))
        if 'b' in steel and w == 2: HITS.append((t, 'plate', .7 * v, -.35))
        if 'c' in steel: HITS.append((t + Q / 2, 'bar', (.34 if w % 2 else .22) * v, .45)); w == 3 and HITS.append((t + Q * .75, 'bar', .2 * v, .5))
        if 'd' in steel and w in (1, 3): HITS.append((t, 'pin', .4 * v, .2))
    m = {3: 4, 8: 9, -2: -1} if major else {}
    for k in range(n // 16 + 1):
        for o, l, x in TUNE:
            if o + 16 * k + l > n: continue
            t = a + (o + 16 * k) * Q; x = m.get(x, x)
            if 'tune' in play: put('trumpet', t, 72 + x + key - (12 if key > 6 else 0) - 5 * major, 72 * v, l * Q * .8)
            if 'low' in play: put('bone', t, 48 + x + key + 7 * major, 78 * v, l * Q * .8)
            if 'hum' in play: put('horn', t, 60 + x + key - 5 * major, 62 * v, l * Q * .95)
def at_(i, *k): return T[i].start + T[i].c(*k)
def music():
    s = lambda i: T[i].start; o = 1.7                                            # the doors are open by then
    a = s('cold') + T['cold'].e(0) + 2.6; section(at_('cold', 2) - .2, s('title') - .9, MARCH, (), .7, steel='cd'); [put(nm, a, x, 54, 1.6) for nm, x in (('tuba', 36), ('bone', 51), ('horn', 55), ('trumpet', 60))]
    t = s('title') + .7
    for i in range(6): HITS.append((t + .5 * i, 'plate' if i % 2 else 'drum', .9, (-1) ** i * .3)); [put(nm, t + .5 * i, x, 70 + 3 * i, .3) for nm, x in zip(('bone', 'horn', 'trumpet2'), [(51, 55, 60), (51, 55, 60), (53, 56, 60), (53, 58, 62), (55, 58, 63), (55, 60, 63)][i])]
    [put(nm, t + 3.1, x, 84, 2.4) for nm, x in (('tuba', 36), ('bone', 55), ('horn', 60), ('trumpet2', 63), ('trumpet', 67))]; HITS.append((t + 3.1, 'drum', 1., 0.))
    section(s('hold') + o, s('lorry') - 1.0, MARCH, ('tuba', 'low'), .95, 0, 'abd'); section(s('lorry') + o, at_('lorry', 1, 1) - .1, SUN, ('tuba', 'stab'), .9, 0, 'acd'); section(at_('lorry', 1, 1) + .1, s('ideal') - 1., SUN, ('tuba', 'stab', 'tune'), .95, 0, 'abcd')
    section(s('ideal') + o, s('corner') - 1.1, SEA, ('long', 'hum', 'tuba'), .95, 0, 'c'); section(s('corner') + 2.2, at_('corner', 1, 1) - .3, MARCH, ('tuba',), .7, 2, 'cd'); section(at_('corner', 3) - .1, s('length') - 1., SUN, ('tuba', 'stab', 'hum'), .9, 2, 'abcd')
    section(s('length') + o, s('docks') - 2.4, SUN, ('tuba', 'stab', 'low'), .9, -2, 'abcd')
    D = T['docks']; k = s('docks') + 3.0
    while k < s('ports') - 2.: HITS.append((k, 'hammer', .8, .25)); k += 3.4                                                               # one hammer
    [put('horn', at_('docks', i) + d, x, 44, l) for i, d, x, l in ((1, 2., 55, 3.), (1, 5., 51, 3.4), (2, 1.5, 53, 3.), (2, 4.8, 50, 3.6), (3, .6, 51, 2.4), (3, 3.2, 48, 4.))]
    section(s('ports') + o, s('shop') - 1., SUN, ('tuba', 'stab', 'tune'), .95, 3, 'abcd'); section(s('shop') + o, s('shut') - 1., SEA, ('long', 'hum', 'tuba'), .85, 5, 'cd')
    S = T['shut']; section(at_('shut', 1) + .1, s('end') - .5, MARCH, ('tuba',), .6, 0, 'd')
    e = s('end'); section(at_('end', 1) - .1, at_('end', 3) - .3, SEA, ('long', 'hum', 'tuba'), 1.0, 0, 'ac'); section(at_('end', 3) - .1, DUR - 6.2, SUN, ('tuba', 'stab', 'tune', 'long'), 1., 0, 'abcd'); z = DUR - 5.6; [put(nm, z, x, 74, 4.2) for nm, x in (('tuba', 29), ('bone', 48), ('horn', 57), ('trumpet2', 60), ('trumpet', 65))]; HITS.append((z, 'drum', 1., 0.)); HITS.append((DUR - 1.4, 'hammer', .5, .25))
PROG = dict(tuba=(58, 0, -26), bone=(57, -.35, -28), horn=(60, .3, -28), trumpet=(56, .15, -27), trumpet2=(59, -.15, -31))
def even(x, dbfs):
    e = np.sqrt((x[:, :x.shape[1] // 2400 * 2400] ** 2).mean(0).reshape(-1, 2400).mean(1)); e = e[e > e.max(initial=0) * .06]; return x * (db(dbfs) / np.sqrt((e ** 2).mean()) if len(e) else 0.)
def layer(a): nm, notes = a; prog, p, lv = PROG[nm]; x = play((prog, notes, DUR)); g = np.array([[np.cos((p + 1) * np.pi / 4)], [np.sin((p + 1) * np.pi / 4)]]) * 1.414; return even(x * g, lv)

# ---------------------------------------------------------------- steel
rnd = lambda R, d: R.normal(0, 1, len(tt(d)))
def modal(R, F, D, d, click=.4, hard=4000): t = tt(d); return sum(np.sin(2 * np.pi * f * t + R.uniform(0, 6)) * np.exp(-t * k) * a for f, k, a in zip(F, D, np.geomspace(1, .25, len(F)))) + bp(rnd(R, d), 700, hard) * np.exp(-t * 160) * click * 3
def steel(kind, R):
    j = R.uniform(.985, 1.015)
    if kind == 'drum': return modal(R, np.array([58, 93, 131, 187, 244, 322]) * j, [7, 9, 11, 14, 18, 22], .9, .5, 1800)
    if kind == 'plate': return modal(R, np.array([214, 347, 521, 733, 1019, 1423, 1877]) * j, [9, 10, 12, 15, 18, 24, 30], .7, .5)
    if kind == 'bar': return modal(R, np.array([1290, 2210, 3470, 5030]) * j, [22, 28, 34, 40], .35, .25, 7000)
    if kind == 'pin': return modal(R, np.array([612, 987, 1633, 2590]) * j, [18, 22, 26, 34], .4, .35, 6000)
    return modal(R, np.array([392, 1046, 2055, 3380, 4990]) * j, [2.2, 3.4, 5, 7, 10], 2.6, .5, 6000)                                   # hammer
def slam(R): t = tt(2.6); x = modal(R, [41, 67, 88, 121, 163, 229, 311, 437], [3.5, 4, 4.6, 6, 7, 9, 12, 15], 2.6, 1.2, 2600); return x + bp(rnd(R, 2.6), 60, 500) * np.exp(-t * 7) * 1.6
def creak(R, d, a=170, b=330): t = tt(d); f = a + (b - a) * (t / d) + 45 * np.sin(2 * np.pi * 1.7 * t + R.uniform(0, 6)) + 20 * np.sin(2 * np.pi * 4.1 * t); ph = np.cumsum(f) / SR; x = 2 * (ph % 1) - 1; return (bp(x, 600, 2400) + .6 * bp(x, 2400, 5200)) * np.sin(np.pi * np.clip(t / d, 0, 1)) ** .6 * (.6 + .4 * np.sin(2 * np.pi * 9 * t + 3 * np.sin(2 * np.pi * 1.3 * t)))
def spray(R, d=.45): t = tt(d); return bp(rnd(R, d), 2500, 11000) * np.minimum(t / .03, 1) * np.clip((d - t) / .06, 0, 1)
def clank(R): return add(steel('plate', R), np.concatenate([np.zeros(int(.09 * SR)), steel('pin', R)]))
def noises():
    o = np.zeros((2, L + SR * 6)); R = np.random.default_rng(12)
    def add_(x, t, g, p=0.): i = max(int(t * SR), 0); x = np.asarray(x) / max(np.abs(x).max(), 1e-9); o[:, i:i + len(x)] += pan(x * g, p)[:, :o.shape[1] - i]
    lv = dict(drum=.17, plate=.075, bar=.055, pin=.055, hammer=.10); [add_(steel(k, R), t, lv[k] * v, p) for t, k, v, p in HITS]
    for S in TL['S']:                                                             # the doors, heard as they are seen
        K = np.array([scenes.SC[S.id](S, k / 60)['doors'] for k in range(int(S.dur * 60))]); 
        for q, p in ((0, -.5), (1, .5)):
            v = np.diff(K[:, q]) * 60; mv = np.abs(v) > .06; e = np.flatnonzero(np.diff(np.concatenate([[0], mv.astype(int), [0]])))
            for a, b in zip(e[::2], e[1::2]):
                d = (b - a) / 60
                if d > .35 and v[a:b].mean() > 0 and S.id != 'shut': add_(clank(R), S.start + a / 60 - .30, .10, p); add_(creak(R, d, R.uniform(140, 200), R.uniform(260, 380)), S.start + a / 60, .055 if S.id != 'docks' else .075, p); add_(steel('drum', R), S.start + b / 60 - .02, .10, p)
                elif d > .35 and v[a:b].mean() < 0: add_(creak(R, d, 300, 190), S.start + a / 60, .035, p)
        if K[-1].max() < .25 and K.max() > 1: z = S.start + S.dur; add_(slam(R), z, .34 if S.id != 'docks' else .20, .15); add_(slam(R), z - .18, .20 if S.id != 'docks' else .12, -.4)
    I = T['title']; [add_(spray(R, .3), I.start + .72 + .5 * i, .035, (-1) ** (i + 1) * .3) for i in range(6)]
    H = T['hold']; B = H.start; g = [scenes.hold(H, k / 30)['act'][0] * 27 for k in range(int((H.dur - 1.5) * 30))]; [add_(add(bp(rnd(R, .3), 90, 700) * np.exp(-tt(.3) * 18), .3 * bp(rnd(R, .3), 700, 3000) * np.exp(-tt(.3) * 50)), B + k / 30 + .02, .10, R.uniform(-.4, .4)) for k in range(1, len(g)) if int(g[k]) > int(g[k - 1])]; [add_(spray(R, .3), B + x, .035) for x in (H.w(1, 'hundred') - .5, H.c(1, 1) - .1, H.c(3) + .1)]; t = tt(.18); add_(np.sin(2 * np.pi * (500 * t + 1400 * t * t)) * np.exp(-t * 18), B + H.w(3, 'missing') + .2, .06, .4)
    Y = T['lorry']; d = Y.c(1, 1) - 1.0; t = tt(d); eng = np.tanh(2.5 * bp((((t * 17.5) % 1) < .22) * 1. - .2 + .25 * rnd(R, d), 45, 420)) * np.minimum(t / .5, 1) * np.clip((d - t) / .4, 0, 1); add_(eng, Y.start + 1.0, .030, .2); a = Y.start + Y.c(1, 1) + .1; w = tt(2.8); add_(bp(np.sin(2 * np.pi * np.cumsum(180 + 60 * np.minimum(w / .4, 1)) / SR) + .4 * rnd(R, 2.8), 150, 1500) * np.sin(np.pi * w / 2.8) ** .5, a, .030); add_(clank(R), a - .05, .10)
    X = T['ideal']; n = len(tt(X.dur - 1.5)); k = tt(X.dur - 1.5); sea = bp(R.normal(0, 1, n), 180, 1400) * (.6 + .4 * np.sin(2 * np.pi * k / 4.8)) * np.minimum(k / 1.2, 1) * np.clip((k[-1] - k) / .7, 0, 1); add_(sea, X.start + .8, .040); [add_(steel('pin', R), X.start + 1.4 + (X.c(0, 1) + .2) * i / 29, .020, R.uniform(-.4, .4)) for i in range(29)]; [add_(spray(R, .3), X.start + x, .035) for x in (X.w(1, 'five') - .2, X.c(1, 1) + .5)]
    C = T['corner']; b = C.start + C.c(1, 1); add_(creak(R, .9, 120, 100), b - .4, .02); add_(steel('drum', R), b + 1.25, .20); add_(creak(R, .6, 260, 420), C.start + C.w(1, 'quarter') - .1, .05); add_(slam(R), C.start + C.w(1, 'quarter') + .55, .30); add_(steel('hammer', R), C.start + C.w(1, 'quarter') + .55, .06)
    G = T['length']; [add_(steel('drum', R), G.start + G.w(1, w, 0) + .15, .14, p) for w, p in (('thirtyfive', -.2), ('twentyfour', -.3), ('twenty', 0), ('forty', 0))]; e = G.start + G.dur - 2.0; [add_(clank(R), e + x, .18) for x in (.42, .80, 1.28)]; add_(creak(R, 1.9, 110, 90), G.start + G.c(2) + .2, .02); add_(creak(R, .7, 110, 150), e + 1.2, .04)
    P = T['ports']; q = [scenes.ports(P, k / 30)['act'] for k in range(int((P.dur - 1.5) * 30))]; c = [int(min(a, 1) + .02) + int(b * 8 + .02) for a, b, _ in q]; [add_(steel('drum', R), P.start + k / 30, .13, .2) for k in range(1, len(c)) if c[k] > c[k - 1]]; add_(spray(R, .3), P.start + P.w(1, 'seven') - .2, .035, -.3)
    S = T['shut']; u = S.start + S.e(0) + .5; [add_(clank(R), u + x, .13, p) for x, p in ((0, .3), (.18, .3), (.36, -.2), (.95, .3), (1.13, .3), (1.31, -.2))]
    E = T['end']; d = DUR - E.start - E.c(1); k = tt(d); wind = bp(R.normal(0, 1, len(k)), 120, 900) * (.6 + .4 * np.sin(2 * np.pi * k / 7.1)) * np.minimum(k / 5, 1); add_(wind, E.start + E.c(1), .055); f = tt(3.4); add_((np.sin(2 * np.pi * 98 * f) + .7 * np.sin(2 * np.pi * 147 * f) + .4 * np.sin(2 * np.pi * 196 * f) + .3 * saw(98, 3.4, 700)) * np.minimum(f / .3, 1) * np.clip((3.4 - f) / .6, 0, 1), DUR - 5.4, .05)
    dry = o; return (dry + room(dry, .55, 120, 5000, 3) * .42 + room(dry, 1.9, 90, 3000, 8) * .10)[:, :L]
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
    music(); v, _ = sf.read(HERE / 'build/voice.wav'); v = np.pad(v, (0, max(L - len(v), 0)))[:L]; v = flt(v, 70, 'high'); v = v / rms(v[np.abs(v) > .01]) * db(-19); hall = room(np.stack([v, v]), .35, 200, 4000, 11)
    with ProcessPoolExecutor(3) as ex: m = sum(ex.map(layer, N.items()))
    m = m * .92 + room(m, 1.4, 200, 5000, 5) * .24; n = noises(); d = duck(v); x = m * d * db(.6) + n * (.35 + .65 * d) + np.stack([v, v]) + hall * .06
    said = np.abs(v) > .01; q = lambda y: round(20 * np.log10(rms(y)), 1); print('voice', q(v[said]), '| music under it', q((m * d * db(.6))[:, said]), '| noises', q(n)); master(x)
