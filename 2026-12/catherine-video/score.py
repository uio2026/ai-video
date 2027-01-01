"""The sound: a chisel, a wax pencil, a rope, and a small court band.

One bass line of eight notes runs under the whole film, as the dark layer runs under the stone. The bright instruments play above it. In the eighth
scene they are taken away, and what is left is what was there all the time. At the end the tune stops one note early: that place is empty too.
"""
import subprocess as sp
from concurrent.futures import ProcessPoolExecutor
import numpy as np, soundfile as sf
from band import *
from look import timeline
from scenes import plan
TL = timeline(); T = TL['by']; DUR = TL['duration']; L = int(round(DUR * SR)); N = {}
def note(layer, t, k, v, l):
    if 0 <= t < DUR: N.setdefault(layer, []).append((float(t), int(k), int(np.clip(v, 1, 120)), float(l)))
BASS = (38, 36, 34, 33, 31, 29, 28, 33); CHORD = ((62, 65, 69), (60, 64, 69), (62, 65, 70), (61, 64, 69), (62, 67, 70), (62, 65, 69), (61, 64, 67), (61, 64, 69)); MAJOR = ((62, 66, 69), (61, 64, 69), (62, 66, 71), (61, 66, 69), (62, 67, 71), (62, 66, 69), (62, 64, 67), (61, 64, 69))
TUNE = ((74, 1), (77, .5), (76, .5), (76, 1), (72, 1), (74, 1), (70, .5), (74, .5), (73, 2), (70, 1), (74, .5), (72, .5), (69, 1), (74, 1), (76, .5), (77, .5), (79, .5), (76, .5), (73, 2)); END = ((74, 1), (77, .5), (76, .5), (76, 1), (72, 1), (74, 1), (70, .5), (74, .5), (73, 2), (74, 3))
def ground(a, b, one=1.0, v=1., layers=('cello',), pluck=False, off=0):
    """The bass from a to b, one note for each length 'one'. Returns when each note falls."""
    n = max(int((b - a) / one), 1); O = [a + i * one for i in range(n)]
    for i, t in enumerate(O):
        k = BASS[(i + off) % 8] + 12 * pluck
        for y in layers: note(y, t, k + (12 if y == 'cello' and not pluck else 0), 62 * v, one * .96)
        if pluck: note('pizz', t, k + 12, 66 * v, .2)
    return O
def broken(O, one, layer='cembalo', v=1., C=CHORD, per=4, up=0, off=0):
    for i, t in enumerate(O):
        c = C[(i + off) % 8]; p = (c[0], c[1], c[2], c[1]) if per == 4 else (c[0], c[2], c[1], c[2] + 12, c[2], c[1]); [note(layer, t + one * j / per, p[j % len(p)] + up, (56 if j % 2 == 0 else 46) * v, one / per * 1.1) for j in range(per)]
def chords(O, one, layer='strings', v=1., C=CHORD, off=0): [note(layer, t, k, 42 * v, one * 1.02) for i, t in enumerate(O) for k in C[(i + off) % 8]]
def tune(a, b, one, layer, v=60, up=0, notes=TUNE):
    t = a
    for k, d in notes * 6:
        if t + d * one > b: break
        note(layer, t, k + up, v, d * one * .95); t += d * one
def hit(t, C, v=80, l=1.2): [note('cembalo', t, k, v, l) for k in C]; [note('strings', t, k, v * .7, l) for k in C]; note('timpani', t, 38 if C[0] % 12 in (2, 1) else 33, v, l); note('cello', t, 38, v * .8, l)
def music():
    c = lambda i, l, k=0: T[i].start + T[i].c(l, k); e = lambda i, l: T[i].start + T[i].e(l); s = lambda i: T[i].start; z = lambda i: T[i].end; w = lambda i, l, q, n=0: T[i].start + T[i].w(l, q, n)
    O = ground(c('order', 0), c('order', 2) - .2, 1.1, .62, pluck=True); broken(O[8:], 1.1, v=.62); O = ground(c('order', 2), z('order') - .2, 1.1, .7); [note('celesta', e('order', 2) + .1 + .22 * i, k, 44, 1.5) for i, k in enumerate((81, 77, 74))]
    a = s('title') + .15; O = ground(a, z('title'), .62, 1.1, ('cello', 'bass')); broken(O, .62, v=1.15); chords(O, .62, v=1.1); tune(a, z('title') - .3, .62, 'oboe', 72); [note('timpani', t, 38 if i % 2 == 0 else 33, 74, .5) for i, t in enumerate(O[::2])]
    a = c('stone', 0); [note('celesta', w('stone', 0, 'белый') + .1 * i, k, 54, 2.) for i, k in enumerate((81, 86, 89))]; [note('harp', w('stone', 0, 'медовый') + .09 * i, k, 58, 2.) for i, k in enumerate((57, 62, 65, 69))]; note('cello', w('stone', 0, 'тёмный'), 38, 60, 3.6); note('bass', w('stone', 0, 'тёмный'), 26, 58, 3.6)
    O = ground(c('sophie', 0) - .1, c('sophie', 3) - .3, 1., .68, pluck=True); broken(O, 1., v=.62); tune(c('sophie', 1), c('sophie', 3) - .3, 1., 'flute', 54); O = ground(c('sophie', 3) - .1, c('sophie', 4) - .4, 1.25, .55); broken(O, 1.25, 'celesta', .62, per=6, up=12); O = ground(c('sophie', 4) - .1, c('sophie', 7) - .5, 1.9, .72); chords(O[::1], 1.9, v=.62); tune(c('sophie', 6), c('sophie', 7) - .5, 1.3, 'flute', 40, 0, TUNE[5:])
    a = c('sophie', 7) - .2; O = ground(a, z('sophie') - .2, 1., .8); broken(O, 1., v=.8, C=MAJOR); chords(O, 1., v=.7, C=MAJOR); hit(c('sophie', 7, 1) + .9, (62, 66, 69), 66)
    a = c('rat', 0) - .2; O = ground(a, c('rat', 4) - .3, .56, .85, pluck=True); [note('snare', t + .28 * j, 38, (40, 26)[j], .1) for t in O for j in (0, 1)]; [note('snare', t + .42, 38, 24, .1) for t in O[3::4]]; tune(a + .56 * 8, c('rat', 1, 1) - .5, .56, 'bassoon', 66, -24); tune(c('rat', 2), c('rat', 4) - .4, .56, 'bassoon', 60, -24); tune(c('rat', 2) + .56 * 8, c('rat', 4) - .4, .56, 'piccolo', 46, 12)
    [note('bassoon', e('rat', 4) + .15 + .2 * i, k, 70, .3 if i < 2 else 1.) for i, k in enumerate((50, 45, 38))]; O = ground(c('rat', 5) - .1, z('rat') - .3, 1., .62, pluck=True); broken(O, 1., v=.55)
    a = s('uniform') + .2; O = ground(a, c('uniform', 1) - .5, .8, .8); chords(O, .8, v=.8); hit(w('uniform', 0, 'полгода') + .5, (62, 65, 69), 58); a = c('uniform', 1) - .3; O = ground(a, c('uniform', 2) - .4, .5, 1., ('cello', 'bass')); broken(O, .5, v=.8); chords(O, .5, v=.95); tune(a + 2., c('uniform', 2) - .5, .5, 'horn', 68, -12); [note('timpani', t, 38, 60, .3) for t in O[::2]]; [note('snare', t + .125 * j, 38, 26 + 8 * (j == 0), .1) for t in O for j in (0, 1, 2)]
    O = ground(c('uniform', 2), c('uniform', 3) - .4, 2.1, .8); O = ground(c('uniform', 3) - .1, z('uniform') - .2, 1., .8); broken(O, 1., v=.6); chords(O, 1., v=.7)
    O = ground(s('law') + .3, c('law', 1) - .2, .8, .78, pluck=True); broken(O, .8, v=.72); tune(s('law') + .3 + 3.2, c('law', 1) - .3, .8, 'oboe', 52); O = ground(c('law', 1) - .1, c('law', 1, 1) - .1, .8, .7, pluck=True); broken(O, .8, v=.6); note('cello', c('law', 1, 1), 38, 66, 2.6); O = ground(c('law', 2), c('law', 3) - .5, .8, .7, pluck=True); broken(O, .8, v=.6)
    for q, C in zip(('Великая', 'Премудрая', 'Мать'), ((62, 66, 69), (64, 67, 71), (66, 69, 74))): hit(w('law', 3, q) + .02, C, 76, 1.3)
    O = ground(c('law', 4), c('law', 5) - .3, 1., .62, pluck=True); broken(O, 1., v=.5); [note('bassoon', e('law', 4) + .1 + .2 * i, k, 64, .3 if i < 2 else .9) for i, k in enumerate((50, 45, 38))]; O = ground(c('law', 5), z('law') - .2, 1., .7); broken(O, 1., v=.6)
    O = ground(s('scratch') + .3, c('scratch', 2) - .3, 1.5, .78); chords(O, 1.5, 'tremolo', .72); note('celesta', c('scratch', 1, 1) + 1.0, 93, 62, 2.); O = ground(c('scratch', 2) - .1, c('scratch', 3) - .2, .5, .72, pluck=True); [note('block', t + .5 * j / 3, 76 + (j == 0), 40 - 8 * j, .05) for t in O for j in (0, 1, 2)]; O = ground(c('scratch', 4) - .2, z('scratch') - .2, .9, .85); broken(O, .9, v=.8, C=MAJOR); chords(O, .9, v=.85, C=MAJOR)
    O = ground(s('fever') + .2, c('fever', 1) - .3, .8, .7, pluck=True); broken(O, .8, v=.7); tune(s('fever') + .2, c('fever', 1) - .3, .8, 'flute', 50); O = ground(c('fever', 1) - .2, c('fever', 2) - .3, .7, .6, pluck=True); broken(O, .7, 'celesta', .95, per=6, up=12); broken(O, .7, 'harp', .7)
    O = ground(c('fever', 2), c('fever', 4) - .3, .7, .85, pluck=True); tune(c('fever', 2) + .7, c('fever', 4) - .4, .7, 'bassoon', 58, -24); O = ground(c('fever', 4) - .1, z('fever') - .1, .55, .85, pluck=True); broken(O, .55, 'celesta', 1., per=6, up=12); broken(O, .55, v=.8); broken(O, .55, 'harp', .7)
    a = s('dark') + .6; ground(a, z('dark') - .8, 2.3, .92, ('cello', 'bass'))                                                     # nothing but the dark layer
    O = ground(c('map', 0) - .2, c('map', 2) - .4, 1.1, .85, ('cello', 'bass')); chords(O, 1.1, v=.85); tune(c('map', 0) + 2., c('map', 1) - .2, 1.1, 'horn', 54, -12); O = ground(c('map', 2), c('map', 4) - .2, .85, .7, pluck=True); broken(O, .85, v=.66); tune(c('map', 3), c('map', 4) - .2, .85, 'oboe', 46); O = ground(c('map', 4), z('map') - .2, .85, .8); broken(O, .85, v=.7); [note('bassoon', e('map', 4) + .1 + .2 * i, k, 64, .3 if i < 2 else .9) for i, k in enumerate((50, 45, 38))]
    O = ground(c('posterity', 0) - .2, c('posterity', 2) - .5, 1.7, .78); chords(O, 1.7, v=.62); O = ground(c('posterity', 2) - .1, c('posterity', 3) - .3, 1.1, .7); broken(O, 1.1, v=.6); q = [c('posterity', 3) + i * 1.1 for i in range(int((c('posterity', 3, 1) - c('posterity', 3)) / 1.1))]; broken(q, 1.1, v=.62, up=12); tune(q[0], q[-1] + 1., 1.1, 'flute', 48, 12); ground(c('posterity', 3, 1) + .3, c('posterity', 4) - .4, 1.4, .95, ('cello', 'bass'))
    a = c('posterity', 4) - .1; O = ground(a, a + 1.15 * 8 * max(int((z('credit') - 1. - a) / 9.2), 1) + .01, 1.15, .78); broken(O[:-1], 1.15, v=.62); chords(O[:-1], 1.15, v=.6); end = O[-1] - 1.15 * 6; tune(a, end - .1, 1.15, 'oboe', 46) if end > a + 4 else None; t = max(end, a)
    for k, d in END[:-1]: note('oboe', t, k, 50, d * 1.15 * .95); t += d * 1.15                                                     # it stops on the leading note, over the dominant: the last note is left out
PROG = dict(bass=(43, -.05, -25), cello=(42, .05, -24), pizz=(45, .25, -27), cembalo=(6, -.25, -27), strings=(48, 0., -29), tremolo=(44, .1, -31), oboe=(68, .3, -26), flute=(73, -.3, -26), piccolo=(72, .2, -31), bassoon=(70, .2, -24), horn=(60, -.15, -26), celesta=(8, .35, -28), harp=(46, -.4, -28), timpani=(47, .1, -28), snare=(128, .1, -35), block=(128, -.2, -34))
def even(x, dbfs): e = np.sqrt((x[:, :x.shape[1] // 2400 * 2400] ** 2).mean(0).reshape(-1, 2400).mean(1)); e = e[e > e.max(initial=0) * .06]; return x * (db(dbfs) / np.sqrt((e ** 2).mean()) if len(e) else 0.)
def layer(a): nm, notes = a; prog, p, lv = PROG[nm]; x = play((prog, notes, DUR)); g = np.array([[np.cos((p + 1) * np.pi / 4)], [np.sin((p + 1) * np.pi / 4)]]) * 1.414; return even(x * g, lv)

# ---------------------------------------------------------------- the bench
R = np.random.default_rng(21); rnd = lambda d: R.normal(0, 1, len(tt(d)))
def chisel(d, low=False):
    """Stone being cut: strokes of a steel point, grit between them, and now and then a chip that falls."""
    t = tt(d); o = np.zeros(len(t)); k = 0.; f = .62 if low else 1.
    while k < d - .12:
        m = float(R.uniform(.13, .30)); u = tt(min(m, d - k)); i = int(k * SR); x = bp(rnd(len(u) / SR), 900 * f, 5200 * f)[:len(u)] * np.sin(np.pi * np.clip(u / m, 0, 1)) ** .6 * (.6 + .4 * np.sin(2 * np.pi * R.uniform(38, 60) * u)) * R.uniform(.55, 1.); o[i:i + len(x)] += x[:len(o) - i]; k += m * R.uniform(.9, 1.35)
    for i in R.integers(0, max(len(t) - 3000, 1), int(d * 5)): u = tt(.05); x = np.sin(2 * np.pi * R.uniform(2400, 5200) * u) * np.exp(-u * 130) * R.uniform(.15, .8); o[i:i + len(x)] += x[:len(o) - i]
    return o * np.clip(t / .08, 0, 1) * np.clip((d - t) / .25, 0, 1)
def wax(d): t = tt(d); return bp(rnd(d), 700, 3600) * (.35 + .65 * np.abs(np.sin(2 * np.pi * 3.3 * t + np.sin(t * 5)))) * np.clip(t / .03, 0, 1) * np.clip((d - t) / .08, 0, 1)
def creak(d=.7): t = tt(d); f = 210 + 60 * np.sin(np.pi * t / d); x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR * .25)) * np.exp(-((t - d / 2) / (d / 3)) ** 2); return bp(x + .3 * rnd(d), 350, 2400)
def snort(d=.55): t = tt(d); return bp(rnd(d), 250, 1500) * (.5 + .5 * np.sin(2 * np.pi * 27 * t)) * np.sin(np.pi * t / d) ** .8
def wind(d): t = tt(d); return bp(rnd(d), 120, 520) * (.55 + .45 * np.interp(t, np.linspace(0, d, max(int(d / 1.3), 3)), R.uniform(0, 1, max(int(d / 1.3), 3)))) * np.sin(np.pi * np.clip(t / d, 0, 1)) ** .5
def put_down(): t = tt(.35); return bp(rnd(.35), 500, 4200) * np.exp(-t * 48) + .6 * np.sin(2 * np.pi * 1850 * t) * np.exp(-t * 16) + .5 * np.sin(2 * np.pi * 190 * t) * np.exp(-t * 30)
def bench():
    n = L + 3 * SR; o = np.zeros((2, n))
    def put(x, t, g, p=0.): i = max(int(t * SR), 0); x = np.asarray(x) / max(np.abs(x).max(), 1e-9); y = pan(x * g * 1.9, p)[:, :max(n - i, 0)]; o[:, i:i + y.shape[1]] += y
    air = np.stack([bp(R.normal(0, 1, n), 70, 500) for _ in range(2)]); o += air / rms(air) * db(-60)
    for s in TL['S']:
        B = plan(s.id)
        for i, b in enumerate(B):
            if not b['cut']: continue
            a = max(b['cut'][0], b['t'], 0.); z = min(b['cut'][1] + .2, B[i + 1]['t'] if i + 1 < len(B) else s.dur); low = b['light'] is not None and b['light'].get('key', 1.) > 1.3
            if z - a > .3 and not b['b'].startswith('empire'): put(chisel(z - a, low), s.start + a, .085 if s.id != 'dark' else .055, R.uniform(-.25, .25))
    c = lambda i, l, k=0: T[i].start + T[i].c(l, k); e = lambda i, l: T[i].start + T[i].e(l)
    put(wax(2.2), c('order', 0) + .3, .030, -.3); put(wax(max(e('order', 0) + .3 - c('order', 0, 1), .5)), c('order', 0, 1), .030, .35); put(wax(1.4), c('sophie', 0) + .1, .030, .3); put(wax(.7), e('sophie', 0) - 2., .05, .3); put(wax(2.2), c('sophie', 1), .028, .3)
    [put(creak(R.uniform(.5, .8)), c('rat', 1, 1) - .4 + 1.256 * k, .040 * .8 ** k, .05) for k in range(4)]; [put(creak(.6), c('rat', 3) + 1.256 * k, .028, .05) for k in range(4)]; [put(creak(.6), c('rat', 4, 1) + 1.256 * k, .05, 0) for k in range(2)]
    put(snort(), c('scratch', 3) - .1, .07, .3); put(snort(.4), e('scratch', 3) + .25, .05, .4); q = T['dark']; put(wind(e('dark', 5) - c('dark', 4) + 2.), c('dark', 4) - .5, .045); [put(creak(.9), c('dark', 5) + .6 + 2.1 * k, .022, (-.4, .4)[k % 2]) for k in range(3)]; put(put_down(), e('posterity', 2) + .35, .16, .25); return (o + room(o, .55, 200, 7000, 3) * .16)[:, :L]
def duck(v, depth=.85): e = np.sqrt(np.maximum(flt(v ** 2, 2.0, 'low', 1), 0)); e = np.maximum(e, np.roll(e, -int(.12 * SR))); return 1 / (1 + e / .05 * depth)
def limit(x, top=.70):
    from scipy.ndimage import maximum_filter1d, uniform_filter1d
    p = maximum_filter1d(np.abs(x).max(0), 481); return x * uniform_filter1d(np.minimum(1, top / np.maximum(p, 1e-9)), 481)
def master(x, lufs=-16.):
    k = np.arange(L) / SR; x = x * np.minimum(k / .05, 1) * np.clip((DUR - k) / .4, 0, 1)
    for _ in range(3):
        sf.write(HERE / 'build/premix.wav', x.T, SR, 'FLOAT'); e = sp.run(['ffmpeg', '-hide_banner', '-i', str(HERE / 'build/premix.wav'), '-af', 'ebur128', '-f', 'null', '-'], capture_output=True).stderr.decode(errors='replace'); I = float(e[e.rindex('Summary:'):].split('I:')[1].split()[0]); x = limit(x * db(lufs - I))
        if abs(lufs - I) < .15: break
    sf.write(HERE / 'build/mix.wav', x.T, SR, 'PCM_24'); (HERE / 'build/premix.wav').unlink(); print(f'mix: {DUR:.1f} s, last correction {lufs - I:+.1f} dB, peak {np.abs(x).max():.2f}')
if __name__ == '__main__':
    music(); v, _ = sf.read(HERE / 'build/voice.wav'); v = np.pad(v, (0, max(L - len(v), 0)))[:L]; v = flt(v, 65, 'high'); v = v / rms(v[np.abs(v) > .01]) * db(-19); hall = room(np.stack([v, v]), .4, 250, 6000, 11)
    with ProcessPoolExecutor(3) as ex: j = ex.map(layer, N.items()); n = bench(); m = sum(j)
    m = m + room(m, 1.3, 180, 6000, 5) * .26; d = duck(v, .52); x = m * d + n * (.6 + .4 * d) + np.stack([v, v]) + hall * .06
    said = np.abs(v) > .01; q = lambda y: round(20 * np.log10(rms(y)), 1); print('voice', q(v[said]), '| music under it', q((m * d)[:, said]), '| noises', q(n)); print({k: len(a) for k, a in N.items()}); master(x)
