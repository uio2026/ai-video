"""Two music boxes: python score.py -> build/mix.wav

They play the same tune, and one of them is a little fast or a little slow, just as the narrator says. So they drift apart and make patterns that
nobody wrote. Whenever the clocks are right, the two are together. Everything else is ticking."""
import subprocess as sp
from functools import lru_cache
import soundfile as sf
from scipy.signal import butter, fftconvolve, lfilter, sosfilt
from scenes import *
SR = 48000; S = {s.id: s for s in timeline()['S']}; DUR = timeline()['duration']; L = int((DUR + 1) * SR); NOTE = {n: i for i, n in enumerate('C C# D D# E F F# G G# A A# B'.split())}; R = np.random.default_rng(5)
hz = lambda n: 440 * 2 ** ((NOTE[n[:-1]] + 12 * int(n[-1]) - 57) / 12); tt = lambda d: np.arange(int(d * SR)) / SR; flt = lambda x, f, k, o=2: sosfilt(butter(o, f, k, fs=SR, output='sos'), x); N = lambda d: R.normal(0, 1, int(d * SR))
class Bus:
    def __init__(s): s.dry, s.wet = np.zeros((2, L)), np.zeros((2, L))
    def put(s, x, t, g=1., pan=0., send=.25):
        i = int(t * SR)
        if i < 0 or i >= L: return
        x = x[:L - i]; a = (pan + 1) * np.pi / 4
        for c, k in enumerate((np.cos(a), np.sin(a))): s.dry[c, i:i + len(x)] += x * g * k * 1.3; s.wet[c, i:i + len(x)] += x * g * k * send * 1.3
M, F = Bus(), Bus()

@lru_cache(None)
def comb_(f, d=1.9): t = tt(d); return (np.sin(2 * np.pi * f * t) * np.exp(-t * 3.2) + .42 * np.sin(2 * np.pi * f * 2.005 * t) * np.exp(-t * 5) + .20 * np.sin(2 * np.pi * f * 5.41 * t) * np.exp(-t * 16) + .10 * np.sin(2 * np.pi * f * 9.1 * t) * np.exp(-t * 34)) * np.minimum(t / .001, 1) * np.minimum((d - t) / .2, 1) * .42
@lru_cache(None)
def low(f, d=2.2): t = tt(d); return sum(np.sin(2 * np.pi * f * k * t) / k ** 1.4 * np.exp(-t * (1.3 + .9 * k)) for k in range(1, 8)) * np.minimum(t / .004, 1) * np.minimum((d - t) / .2, 1) * .45
def reed(f, d, v=1.): n = int((d + .1) * SR); t = np.arange(n) / SR; return sum(np.sin(2 * np.pi * f * k * t * (1 + .0009 * np.sin(2 * np.pi * 4.6 * t)) + k) / k ** 1.25 for k in range(1, 9) if k % 2 or k < 5) * np.minimum(t / .12, 1) * np.minimum(np.maximum(d + .1 - t, 0) / .1, 1) * v * .16
CELL = 'E5 G5 B5 D6 B5 G5 C5 E5 A5 C6 A5 E5'.split(); CELL2 = 'D5 F#5 A5 D6 A5 F#5 B4 D5 G5 B5 G5 D5'.split(); CELL3 = 'C5 E5 G5 B5 G5 E5 D5 F#5 A5 C6 A5 F#5'.split(); BASS = [('C3', 'A2'), ('D3', 'G2'), ('C3', 'D3'), ('E3', 'B2')]; LINES = [CELL, CELL2, CELL3, CELL]
def box(a, b, q, rate=1., g=.2, pan=0., octave=1., start=0):
    """One music box from a to b: rate is how fast its clock runs, compared with the other's."""
    i = start; t = a
    while t < b - .05: f = hz(LINES[(i // 24) % 4][i % 12]) * octave; M.put(comb_(f), t, g * (1.25 if i % 6 == 0 else .85) * min(1, (b - t) / .8), pan, .45); i += 1; t = a + (i - start) * q / rate
def floor_(a, b, q, g=.26, hold=True):
    i = 0
    while a + i * q * 12 < b - .3:
        t = a + i * q * 12
        for j, n in enumerate(BASS[i % 4]): u = t + j * q * 6; u < b - .3 and (M.put(low(hz(n)), u, g, -.05, .2), hold and M.put(reed(hz(n) * 2, min(q * 6, b - u)), u, g * .32, .2, .4))
        i += 1
def tick(a, b, q, g=.10, pan=0., f=2600):
    i = 0
    while a + i * q < b: z = tt(.03); F.put((flt(N(.03), (1800, 9000), 'band') + .7 * np.sin(2 * np.pi * (f if i % 2 == 0 else f * .8) * z)) * np.exp(-z * 260) * np.minimum(z / .0006, 1), a + i * q, g * (1. if i % 2 == 0 else .8), pan, .25); i += 1
c = lambda k, *a: S[k].start + S[k].c(*a); w = lambda k, l, x, n=0: S[k].start + S[k].w(l, x, n); e = lambda k, l: S[k].start + S[k].e(l); Q = .205
def pair(a, b, rate, g=1., fl=True): box(a, b, Q, 1., .20 * g, -.55); box(a, b, Q, rate, .20 * g, .55); fl and floor_(a, b, Q, .26 * g)
def music():
    s = S['hook']; box(s.start + .3, w('hook', 0, 'einstein') - .3, Q, 1., .18, -.3); box(w('hook', 0, 'einstein') - .2, s.end, Q, 1., .22, -.55, 1., 12); box(w('hook', 0, 'twice') - .1, s.end, Q, 1.04, .22, .55, 1., 0); s = S['title']; box(s.start, s.end + .1, Q * .9, 1., .30, -.55); box(s.start, s.end + .1, Q * .9, 1., .26, .55, 2.); floor_(s.start, s.end + .2, Q * .9, .40)
    s = S['clocks']; pair(s.start + .2, c('clocks', 1) - .2, 1.012, .85); box(c('clocks', 1), s.end, Q * 2, 1., .20, -.6); box(c('clocks', 1) + .33, s.end, Q * 2, 1., .15, .6); floor_(c('clocks', 1), s.end, Q, .20)
    s = S['spheres']; a = [s.start + .3, c('spheres', 0, 1) - .3, c('spheres', 1) - .3]; b = c('spheres', 2) - .2; [box(x, b, Q * k, 1., .18, p, o) for x, k, p, o in zip(a, (3, 2, 1.5), (-.6, .6, 0), (.5, 1., 1.))]; floor_(s.start + .3, b, Q, .24); g = np.random.default_rng(4); t = b + .3; i = 0
    while t < w('spheres', 2, 'rubbish') - .3: M.put(comb_(hz(CELL[i % 12]) * (1 + g.normal(0, .012))), t, .20, .3, .3); t += Q * 2 * g.uniform(.5, 1.6); i += 1
    s = S['slow']; pair(s.start + .3, s.end - .1, .955, .9); s = S['fast']; pair(s.start + .3, s.end - .1, 1.075, .9); s = S['sum']; pair(s.start + .2, c('sum', 1) - .3, 1.03, .7); [M.put(low(hz(n)), t, .34, 0, .3) for n, t in (('E3', s.start + .5), ('B2', w('sum', 0, 'seven') - .1), ('E3', w('sum', 0, 'thirty-eight') - .1))] if any(x[0].lower().strip('.,') == 'thirty-eight' for x in s.lines[0]['words']) else 0; t = c('sum', 1); i = 0
    while t < s.end - .5: M.put(comb_(hz(('E5 G5 B5 E6'.split())[i % 4]) * 2 ** (i // 4 / 12)), t, .17, .8 * sin(i * .7), .4); i % 8 == 0 and M.put(low(hz('E2') * 2 ** (i // 8 / 6)), t, .28, 0, .2); t += Q * .8; i += 1
    s = S['wrong']; r = s.start; pair(r + .2, c('wrong', 2) - .5, .97, .8); a = c('wrong', 2) - .15; box(a, s.end + .1, Q, 1., .24, -.5); box(a, s.end + .1, Q, 1., .22, .5, .5); floor_(a, s.end + .1, Q, .34); l = w('switch', 2, 'switched') - .1; s = S['switch']; box(s.start + .3, l - .15, Q, 1., .18, -.6); box(c('switch', 0, 1), l - .15, Q, 1.05, .18, .6); floor_(s.start + .3, l - .2, Q, .22, False); a = l + .45; box(a, s.end + .1, Q, 1., .28, -.5); box(a, s.end + .1, Q, 1., .24, .5, 2.); floor_(a, s.end + .1, Q, .38)
    s = S['head']; box(s.start + .2, s.end, Q * 1.5, 1., .18, -.4, .5); box(s.start + .2, s.end, Q * 1.5, 1.02, .18, .4); floor_(s.start + .2, s.end, Q * 1.5 / 1.5, .24); s = S['end']; a, b = s.start + .2, w('end', 1, 'door') - .55; [box(a, b, Q * 1.5, r_, .10, p, o) for r_, p, o in ((1., -.8, 1.), (1.03, -.3, .5), (.96, .3, 2.), (1.07, .8, 1.))]; floor_(a, b, Q, .20); a = c('end', 2) - .1; box(a, s.end - .3, Q * 1.25, 1., .22, -.5); box(a, s.end - .3, Q * 1.25, .985, .20, .5); floor_(a, s.end - .3, Q * 1.25, .30)
    s = S['credit']; box(s.start, s.end - 1.3, Q * .95, 1., .26, -.5); box(s.start, s.end - 1.3, Q * .95, 1., .22, .5, 2.); floor_(s.start, s.end - 1.3, Q * .95, .36); [M.put(comb_(hz(n), 3.), s.end - 1.3 + .05 * i, .26, 0, .5) for i, n in enumerate(('E5', 'G5', 'B5', 'E6'))]; M.put(low(hz('E2'), 3.), s.end - 1.3, .4, 0, .3)
def bell(t, g=.2, f=2100, n=1, gap=.09, pan=0.): [F.put(sum(a * np.sin(2 * np.pi * f * m * z) * np.exp(-z * k) for m, a, k in ((1, 1, 4), (2.7, .5, 8), (5.2, .25, 15))) * np.minimum(z / .001, 1), t + gap * i, g * .5, pan, .4) for i in range(n) for z in (tt(1.),)]
def flap(t, g=.16, n=5): [F.put(flt(N(.04), (600, 5000), 'band') * np.exp(-tt(.04) * 130), t + .035 * i, g, 0, .15) for i in range(n)]
def scoot(a, b, g=.14, pan=(0., .3)): n = int((b - a) * SR); t = np.arange(n) / SR; f = 62 + 26 * np.minimum(t / .8, 1) + 6 * np.sin(2 * np.pi * .9 * t); ph = 2 * np.pi * np.cumsum(f) / SR; F.put(flt(np.tanh(2.2 * sum(np.sin(k * ph) / k for k in range(1, 14))), (90, 1700), 'band') * np.minimum(t / .15, 1) * np.minimum((b - a - t) / .3, 1), a, g, .1, .15)
def doors(t): F.put(np.sin(2 * np.pi * np.cumsum(np.interp(tt(.3), (0, .3), (700, 1000)) * (1 + .1 * np.sin(2 * np.pi * 50 * tt(.3)))) / SR) * np.sin(np.pi * tt(.3) / .3), t, .04, .2, .2); [F.put(comb_(hz(n), .8), t + .42 + .20 * i, .30, .2, .4) for i, n in enumerate(('B5', 'G5'))]
def sounds():
    end = timeline()['duration']; t0 = 0.
    tick(.2, S['slow'].start, .5, .055, -.2); tick(c('slow', 0, 1) - .3, c('slow', 1) - .2, .5, .09, -.3, 2700); tick(c('slow', 0, 1) - .3, c('slow', 1) - .2, .5 / .86, .09, .4, 2100); [tick(S['fast'].start + .3, c('fast', 1) - .2, .5 / r_, .07, p, f) for r_, p, f in ((1., -.4, 1900), (1.22, .1, 2400), (1.44, .6, 3000))]; tick(c('slow', 1), S['fast'].start, .5, .05); tick(c('fast', 1), S['head'].start, .5, .05); tick(S['head'].start + .2, c('head', 1), .5, .08, -.4, 2300); tick(S['head'].start + .2, c('head', 1), .5 / 1.05, .08, .4, 2700); [tick(S['end'].start + .1 * i, w('end', 1, 'door') - .5, .5 / r_, .035, p, 1700 + 260 * i) for i, (r_, p) in enumerate(((1., -.9), (1.07, -.5), (.93, -.1), (1.15, .3), (.88, .7), (1.03, .9)))]; tick(c('end', 2), end - 1.2, .5, .05)
    doors(w('hook', 0, 'einstein') - .25); doors(w('hook', 0, 'twice') - .15); k = c('clocks', 0, 1); [bell(k + .7 + 1.0 * i, .10, 1568, 1) for i in range(3)]; [F.put(np.sin(2 * np.pi * np.cumsum(1900 - 1300 * z / .5) / SR) * np.sin(np.pi * z / .5) ** 2, c('clocks', 1) + 2.95 * i, .035, .2, .6) for i in range(3) for z in (tt(.5),)]; k = w('spheres', 2, 'rubbish') - .1; bell(k, .22, 1500, 6, .06, .3); [bell(k + .25 + .11 * i, .10 * .85 ** i, 900 + 370 * ((i * 5) % 7), 1, .1, .5) for i in range(10)]; z = tt(1.2); F.put(np.sin(2 * np.pi * np.cumsum(180 + 60 * np.sin(2 * np.pi * 14 * z) * np.exp(-z * 3)) / SR) * np.exp(-z * 3.2), k + .1, .18, .4, .3)
    n = c('slow', 1) - c('slow', 0, 1); [F.put(flt(N(.05), (300, 1600), 'band') * np.exp(-tt(.05) * 90), t, .06, .4, .2) for t in np.arange(c('slow', 0, 1) - .3, c('slow', 1) - .2, .21)]; k = w('slow', 1, 'seven') - .3; [flap(k + .10 * i, .12, 2) for i in range(7)]; [flap(t, .10, 2) for t in np.linspace(e('fast', 1) - 1.3, e('fast', 1) - .2, 18)]; [flap(t, .2, 6) for t in (S['slow'].start + 1.6, S['fast'].start + .6, S['sum'].start + .4, w('sum', 0, 'seven') - .2)]; bell(w('sum', 0, 'thirty-eight') if any(x[0].lower().strip('.,') == 'thirty-eight' for x in S['sum'].lines[0]['words']) else e('sum', 0) - 3, .16, 2350, 1)
    k = c('sum', 1); scoot(k + 1.2, k + 3.2); q = w('sum', 1, 'week') - .2; scoot(q, q + 1.3); bub = np.random.default_rng(2); z = tt(1.); F.put(flt(N(1.), (300, 4500), 'band') * np.minimum(z / .02, 1) * np.exp(-z * 5), q + 1.1, .22, .4, .4); [F.put(np.sin(2 * np.pi * np.cumsum(f0 * (1 + 1.5 * y / .07)) / SR) * np.sin(np.pi * y / .07), q + 1.3 + .13 * i, .10, .4, .4) for i, f0 in enumerate(bub.uniform(350, 900, 9)) for y in (tt(.07),)]; [flap(t, .11, 2) for t in np.linspace(c('wrong', 1), e('wrong', 1), 14)]; [F.put(flt(N(.05), (1500, 6000), 'band') * np.exp(-tt(.05) * 70), t, .06, -.2, .2) for t in np.arange(S['wrong'].start + .4, c('wrong', 1), .19)]; bell(c('wrong', 2) + 1.4, .18, 2350, 2, .14)
    l = w('switch', 2, 'switched') - .1; z = tt(.5); F.put(np.sin(2 * np.pi * 95 * z) * np.exp(-z * 14) * 1.2 + flt(N(.5), (500, 5000), 'band') * np.exp(-z * 40), l + .3, .40, 0, .4); doors(l + .4); bell(l + .5, .14, 2350, 3, .1); [flap(t, .07, 2) for t in np.linspace(c('switch', 1), l - .5, 20)]; k = w('head', 0, 'lifted') - .2; F.put(flt(N(1.6), (400, 2200), 'band') * (np.sin(2 * np.pi * 9 * tt(1.6)) > .3) * .8, k, .06, .3, .2); q = c('head', 1, 1); [F.put(flt(N(.06), (200, 1400), 'band') * np.exp(-tt(.06) * 60), t, .10, .2, .4) for t in np.arange(q + .4, S['head'].end, .285)]; d = w('end', 1, 'door') - .55; bell(d - .1, .30, 1320, 1); bell(d + .35, .30, 1046, 1); z = tt(.7); F.put(np.sin(2 * np.pi * np.cumsum(260 + 160 * z + 30 * np.sin(2 * np.pi * 23 * z)) / SR) * np.sin(np.pi * z / .7) * .5, d + .55, .07, -.2, .4)
if __name__ == '__main__':
    music(); sounds(); t = tt(2.0); ir = np.stack([flt(np.random.default_rng(i).normal(0, 1, len(t)) * np.exp(-t * 3.2) * np.minimum(t / .01, 1), (180, 4800), 'band') for i in (1, 2)]); ir /= np.sqrt((ir ** 2).sum(1, keepdims=True)); full = lambda b, k: b.dry + np.stack([fftconvolve(w, i)[:L] for w, i in zip(b.wet, ir)]) * k
    m, fx = full(M, .9), full(F, .6); v, _ = sf.read(HERE / 'build/voice.wav'); v = np.pad(v, (0, max(L - len(v), 0)))[:L]; v = flt(v, 85, 'high'); say_ = np.abs(v) > .01; v = v / np.sqrt((v[say_] ** 2).mean()) * .115; rms = lambda x: np.sqrt((x ** 2).mean()); e = np.sqrt(np.maximum(sosfilt(butter(1, 2.0, fs=SR, output='sos'), v ** 2), 0)); duck = 1 / (1 + (e / .05) * 1.5); m *= .062 / rms(m); m = .45 * np.tanh(m / .45); fx *= .024 / rms(fx); fx = .30 * np.tanh(fx / .30)
    x = m * duck + fx * (.4 + .6 * duck) + v * .98; k = np.arange(L) / SR; x = x * np.minimum(k / .1, 1) * np.clip((DUR - k) / 1.0, 0, 1); x = x[:, :round(DUR * FPS) * SR // FPS]; sf.write(HERE / 'build/premix.wav', x.T, SR, 'FLOAT')
    s = sp.run(['ffmpeg', '-hide_banner', '-i', str(HERE / 'build/premix.wav'), '-af', 'ebur128', '-f', 'null', '-'], capture_output=True).stderr.decode(); I = float(s[s.rindex('Summary:'):].split('I:')[1].split()[0]); g = 10 ** ((-16 - I) / 20); y = x * g; y = np.where(np.abs(y) > .44, np.sign(y) * (.44 + .13 * np.tanh((np.abs(y) - .44) / .13)), y); sf.write(HERE / 'build/mix.wav', y.T, SR, 'PCM_24')
    db = lambda x: round(20 * np.log10(rms(x) + 1e-9), 1); print('loudness before', I, '| voice', db(v[say_] * g), '| music under the voice', db((m * duck)[:, say_] * g), '| music between lines', db((m * duck)[:, ~say_] * g), '| effects', db(fx * g), '| peak', round(np.abs(y).max(), 3))
