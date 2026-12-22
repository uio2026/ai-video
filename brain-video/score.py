"""A slow piano, a bass, a clarinet, and the ticks in the pipes: python score.py -> build/mix.wav"""
import subprocess as sp
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
import soundfile as sf
from scipy.signal import butter, fftconvolve, sosfilt
from scenes import *
SR = 48000; S = {s.id: s for s in timeline()['S']}; DUR = timeline()['duration']; L = int((DUR + 1) * SR); NOTE = {n: i for i, n in enumerate('C C# D D# E F F# G G# A A# B'.split())}
hz = lambda n: 440 * 2 ** ((NOTE[n[:-1]] + 12 * int(n[-1]) - 57) / 12); tt = lambda d: np.arange(int(d * SR)) / SR; flt = lambda x, f, k, o=2: sosfilt(butter(o, f, k, fs=SR, output='sos'), x)
class Bus:
    def __init__(s, seed): s.dry, s.wet, s.R = np.zeros((2, L)), np.zeros((2, L)), np.random.default_rng(seed)
    def put(s, x, t, g=1., pan=0., send=.35):
        i = int(t * SR)
        if i < 0 or i >= L: return
        x = x[:L - i]; a = (pan + 1) * np.pi / 4
        for c, k in enumerate((np.cos(a), np.sin(a))): s.dry[c, i:i + len(x)] += x * g * k * 1.3; s.wet[c, i:i + len(x)] += x * g * k * send * 1.3
def piano(f, d=5., v=.6):
    t = tt(d); x = sum(np.sin(2 * np.pi * f * k * np.sqrt(1 + 3.5e-4 * k * k) * t * (1 + e) + k) / k ** (1.75 - .5 * v) * (.7 * np.exp(-t * (.9 + .55 * k) * (f / 220) ** .45) + .3 * np.exp(-t * (.30 + .2 * k))) for k in range(1, 16) for e in (0, 4e-4) if f * k < 9000); return x * np.minimum(t / .004, 1) * np.minimum((d - t) / .3, 1) * .22 * v
def bass(f, d=2.4): t = tt(d); return sum(np.sin(2 * np.pi * f * k * t + .4 * k) / k ** 1.3 * np.exp(-t * (.9 + 1.2 * k)) for k in range(1, 10)) * np.minimum(t / .008, 1) * np.minimum((d - t) / .15, 1) * .6
def clarinet(R, f, d, v=1., slide=None):
    """Mostly odd harmonics, a breath of air, and a slow start."""
    n = int((d + .15) * SR); t = np.arange(n) / SR; g = f * (1 + .0035 * np.sin(2 * np.pi * 4.8 * t + 1) * np.clip((t - .5) / .6, 0, 1))
    if slide: g = g * (1 + (slide / f - 1) * np.exp(-t / .10))
    w = 2 * np.pi * np.cumsum(g) / SR; e = np.minimum(t / .10, 1) ** 1.3 * np.minimum(np.maximum(d + .15 - t, 0) / .18, 1) * (.82 + .18 * np.sin(np.pi * np.minimum(t / d, 1))); x = sum(np.sin(k * w) / k ** (1.15 if k % 2 else 1.9) * (1 if k % 2 else .45) * e ** (k * .12) for k in range(1, 16) if f * k < 7000); return (x + flt(R.normal(0, 1, n), (f * 2, 6000), 'band') * .03) * e * v * .17
#       bar by bar: bass, the chord, and the tune (in beats of a slow four)
TUNE = [('D2', ('F3', 'A3', 'E4'), [('A4', 1.5), ('D5', .5), ('C#5', 2)]), ('A#1', ('D3', 'A3', 'C4'), [('A4', 1), ('F4', 1), ('G4', 2)]), ('G2', ('F3', 'A#3', 'D4'), [('A#4', 1.5), ('A4', .5), ('F4', 1), ('E4', 1)]), ('A1', ('G3', 'C#4', 'F4'), [('E4', 3), (None, 1)]), ('D2', ('F3', 'C4', 'E4'), [('F4', 1), ('A4', 1), ('D5', 1), ('F5', 1)]), ('G2', ('F3', 'B3', 'E4'), [('E5', 1.5), ('D5', .5), ('B4', 2)]), ('E2', ('G3', 'A#3', 'D4'), [('C5', 1), ('A#4', 1), ('G4', 1), ('E4', 1)]), ('A1', ('G3', 'A#3', 'C#4'), [('A4', 3), (None, 1)])]
#      shot, level, what plays: p piano, b bass, c clarinet; first bar; seconds for a beat
PLAN = [('title', 1.5, 'pbc', 0, .66), ('office', .8, 'pbc', 0, .70), ('eye', .75, 'pb', 4, .70), ('edge', .6, 'b', 0, .70), ('hole', .55, 'p', 2, .80), ('shadow', .7, 'pbc', 4, .72), ('guess', .75, 'pb', 0, .66), ('file', .75, 'pbc', 4, .70), ('inside', .8, 'pbc', 0, .74), ('end', .9, 'pb', 6, .72), ('credit', 1.5, 'pbc', 4, .66)]
def music(_):
    b = Bus(3); R = b.R
    for id_, g, w, i0, bt in PLAN:
        t0, t1 = S[id_].start + .1, S[id_].end; n = max(round((t1 - t0) / (4 * bt)), 1); q = (t1 - t0) / n / 4; stop = S['edge'].c(1) + S['edge'].start if id_ == 'edge' else 1e9
        for i in range(n):
            t = t0 + i * 4 * q; lo, ch, tn = TUNE[(i0 + i) % 8]; last = i == n - 1 and id_ in ('title', 'end', 'credit')
            if t > stop: break
            if last: lo, ch, tn = 'D2', ('A3', 'C4', 'E4', 'F4'), [('D5' if id_ != 'end' else 'A4', 3.6)]
            if 'b' in w: b.put(bass(hz(lo), 3.4 if last else 2.2), t, g * .60, -.05, .15); last or b.put(bass(hz(lo) * 1.5, 1.4), t + 2.5 * q, g * .34, -.05, .15)
            if 'p' in w: [b.put(piano(hz(c), 5, .55), t + q * (1 if not last else 0) + .035 * j, g * .52, -.25 + .1 * j, .45) for j, c in enumerate(ch)]; last or [b.put(piano(hz(c), 4, .4), t + q * 3.64 + .02 * j, g * .28, -.2, .45) for j, c in enumerate(ch[1:])]
            if 'c' in w:
                k, pv = 0., None
                for m, d in tn:
                    if m: b.put(clarinet(R, hz(m), d * q * .97, 1., pv), t + k * q + (.02 if k else 0), g * .52, .22, .6); pv = hz(m)
                    k += d
    a = S['hook']; [b.put(piano(hz(c), 7, .5), a.start + a.c(1) + .02 * j, .42, -.2, .7) for j, c in enumerate(('D2', 'A2', 'F3', 'E4'))]; [b.put(piano(hz(c), 7, .5), a.start + a.c(3) + .02 * j, .42, -.2, .7) for j, c in enumerate(('A#1', 'F2', 'D3', 'A3', 'C4'))]
    # the test with the colours: one long low note, and then all the colours at once
    c = S['colour']; now = c.start + c.c(4) - .05; d = now - c.start; t = tt(d + .4); r = sum(np.sin(2 * np.pi * f * t + p) * a_ for f, a_, p in ((hz('D2'), 1, 0), (hz('A2'), .6, 1), (hz('D3') * 1.003, .35, 2), (hz('A3'), .22 * 1, 0))) * np.minimum(t / 6, 1) * np.minimum((d + .4 - t) / .3, 1) * (.75 + .25 * np.sin(2 * np.pi * t / 7)); b.put(r, c.start, .085, 0, .5)
    for j, m in enumerate(('D2', 'A2', 'F#3', 'A3', 'C#4', 'E4', 'F#4', 'A4', 'C#5', 'E5')): b.put(piano(hz(m), 9, .75), now + .055 * j, .50, -.5 + .1 * j, .8); b.put(clarinet(R, hz(m), 5.2, .5), now + .1, .10, .5 - .1 * j, .9) if 3 <= j <= 7 else None
    [b.put(piano(hz(m), 6, .5), now + 5.6 + .7 * j, .34, -.2 + .1 * j, .7) for j, m in enumerate(('B3', 'D4', 'F#4', 'A4', 'E5', 'D5', 'A4', 'F#4', 'D4'))]
    # exhibit three: a figure that goes round and round and arrives nowhere
    m0 = S['motion']; e = m0.c(2) - .3; [b.put(piano(hz(n_), 1.6, .4), m0.start + .3 + .263 * i, .26, .5 * math.sin(i * .8), .5) for i, n_ in enumerate(('D4', 'F4', 'G#4', 'B4') * 40) if .3 + .263 * i < e]; [b.put(piano(hz(n_), 5, .5), m0.start + m0.c(2, 1) + q, .34, -.1, .6) for n_, q in (('D3', 0), ('A3', 1.6), ('F3', 3.3), ('E3', 5.0))]
    return b.dry, b.wet
def sounds(_):
    b = Bus(7); R = b.R; N = lambda d: R.normal(0, 1, int(d * SR)); at = lambda k, *c: S[k].start + S[k].c(*c)
    def tick(t, g=.2, p=0., f=1700): x = tt(.05); b.put((np.sin(2 * np.pi * f * x) + .6 * np.sin(2 * np.pi * f * 1.63 * x)) * np.exp(-x * 170) + flt(N(.05)[:len(x)], 2500, 'high') * np.exp(-x * 400) * .5, t, g, p, .30)
    def thud(t, g=.5, f=90, p=0.): x = tt(.3); b.put(np.sin(2 * np.pi * f * x * (1 + .4 * np.exp(-x * 40))) * np.exp(-x * 20) + flt(N(.3)[:len(x)], 600, 'low') * np.exp(-x * 40), t, g, p, .3)
    def swish(t, d, g, lo, hi, p=0.): x = tt(d); b.put(flt(N(d)[:len(x)], (lo, hi), 'band') * np.sin(np.pi * x / d) ** 2, t, g, p, .3)
    def key_(t, g=.22): x = tt(.07); b.put(flt(N(.07)[:len(x)], (900, 5200), 'band') * np.exp(-x * 95) + np.sin(2 * np.pi * 320 * x) * np.exp(-x * 90) * .7, t, g * R.uniform(.7, 1.1), R.uniform(-.1, .1), .2)
    def pipes(k, a, z, rate, seed, g=.16):      # exactly the ticks that the pipes show
        for i in range(8):
            for q in range(0, int(z * rate) + 1):
                u = (q + rnd(q, i, seed).random()) / rate
                if rnd(q, i, seed, 7).random() < .55 and a <= u < z: tick(S[k].start + u, g, PIPES[i][0] / 2.2, 1250 + 160 * i)
    h, o, y, e_ = S['hook'], S['office'], S['eye'], S['end']; [tick(q, .30, R.uniform(-.6, .6), 1300 + 200 * (i % 5)) for i, q in enumerate((.25, .7, .95, 1.5, 1.62))]; pipes('hook', 1., h.dur, 2.2, 1, .17); pipes('title', 0, S['title'].dur, 1.6, 2, .10); pipes('office', 0, o.dur, 2.4, 3, .13); pipes('eye', y.c(2) - .25, y.dur, 2.4, 4, .12); pipes('hole', 0, S['hole'].c(1) - .8, 2, 5, .13); pipes('inside', 0, S['inside'].c(1) - .3, 2, 8, .11); pipes('inside', S['inside'].c(1) - .3, S['inside'].dur, 1.2, 9, .13); pipes('end', 0, e_.c(1) + 1.6, 1.6, 10, .15)
    [tick(y.start + y.c(0, 1) - .3 + q, .10, .4, 1900) for q in np.cumsum(R.uniform(.05, .2, 60)) if q < y.c(1) - y.c(0, 1)]; hum = tt(DUR); b.put(np.sin(2 * np.pi * 50 * hum) + .5 * np.sin(2 * np.pi * 100 * hum) + .25 * np.sin(2 * np.pi * 150 * hum), 0, .006, 0, 0)
    E = S['edge']; [thud(E.start + 1.5 * i, .12, 300, -.3) for i in range(1, int(E.c(1) / 1.5))]; swish(E.start + E.c(1) + .5, .9, .10, 900, 5000, -.3)      # the slide, and then the cell, as often as the loudspeaker shows it
    go = E.c(1) + 1.0; w = E.c(2) - .2; u = go
    while u < E.c(3) - .25:
        k = int(u * 15) / 15; ang = .62 if k < w + .2 else round((.62 + .9 * math.sin((k - w) * 1.3)) * 20) / 20; loud = max(1 - abs(ang - .62) / .16, 0)
        if loud > .05: x = tt(.022); b.put(flt(N(.022)[:len(x)], (700, 6000), 'band') * np.exp(-x * 180) * 2.4, E.start + u, .62 * loud * R.uniform(.7, 1), .35, .15)
        u += .034 * R.uniform(.7, 1.5) if loud > .05 else .03
    [tick(E.start + E.c(3) - .25 + .42 * i, .16, -.5 + .14 * (i % 8), 900 + 60 * (i % 12)) for i in range(int((E.end - E.start - E.c(3) + .25) / .42))]
    H_ = lambda *a: at('hole', *a); [thud(H_(3, 1) - .1 + .12 * i + .3, .16, 180 + 12 * i) for i in range(9)]; swish(H_(4, 2) + .1, 1.6, .16, 700, 4200, .3); thud(H_(4, 2) + 1.8, .4, 130, .2); thud(at('shadow', 2) + .1, .3, 150); swish(at('shadow', 2) + .2, .9, .08, 400, 2400)
    m = S['motion']; l3 = m.c(2, 2) - .3
    for q in np.arange(m.start + l3 - 1.4, m.end - .3, .07): x = tt(.09); b.put(np.sin(2 * np.pi * np.cumsum(R.uniform(380, 760) * (1 + 4 * x)) / SR) * np.sin(np.pi * x / .09) ** 2, q + R.normal(0, .01), .075 * R.uniform(.5, 1), 0, .2)
    g = S['guess']; pipes('guess', 1.2, 2.4, 2, 6); pipes('guess', 3.6, 4.8, 2, 6); pipes('guess', 6.0, 7.2, 2, 6); J = g.start + g.c(2, 1) + .7; [b.put(piano(hz(n), 3, 1.), J, .55, 0, .6) for n in ('D2', 'G#2', 'D3', 'G#3', 'A3')]; click = g.start + g.e(2) - .4; tick(click, .5, .3, 700)
    F = S['file']; c1 = F.c(0, 1) - .3; seg = (F.dur - .4 - F.c(0, 1)) / 4; [key_(F.start + q) for q in np.arange(.3, c1, .11) if R.random() < .75]; [([key_(F.start + c1 + j * seg + .09 * i) for i in range(10)], tick(F.start + c1 + j * seg + .98, .3, .4, 2600), swish(F.start + c1 + j * seg + 1.05, .25, .12, 1200, 5000)) for j in range(4)]
    C_ = S['colour']; [tick(C_.start + q, .10 + .10 * (q / C_.c(4)), 0, 1100) for q in np.arange(C_.c(0) + 1.4, C_.c(4) - .1, 1.)]; [tick(C_.start + C_.c(4) - k, .28, 0, 1500) for k in (3, 2, 1)]
    I = S['inside']; bang = I.start + I.c(0, 2) - .1 + 1.35; thud(bang, 1.0, 70, .2); thud(bang + .07, .5, 210, .3); [thud(I.start + I.c(0, 2) + .1 + .33 * i, .14, 110, -.3 + .1 * i) for i in range(4)]; thud(at('inside', 2) - .1, .45, 120); K = S['credit']; tot = 60; [key_(K.start + .5 + i / 15) for i in range(tot) if R.random() < .85]; tick(K.start + .5 + 22 / 15, .3, .4, 2600); tick(K.start + .5 + tot / 15, .35, .4, 2600); return b.dry, b.wet
def job(k): return (music if k else sounds)(0)
if __name__ == '__main__':
    with ProcessPoolExecutor(2) as ex: (fd, fw), (md, mw) = ex.map(job, (0, 1))
    R = np.random.default_rng(1); t = np.arange(int(2.2 * SR)) / SR; ir = np.stack([flt(R.normal(0, 1, len(t)) * np.exp(-t * 3.3) * np.minimum(t / .012, 1), (170, 4600), 'band') for _ in '12']); ir /= np.sqrt((ir ** 2).sum(1, keepdims=True))
    with ThreadPoolExecutor(4) as ex: V_ = list(ex.map(lambda q: fftconvolve(*q)[:L], [(w, i) for W_ in (mw, fw) for w, i in zip(W_, ir)]))
    music_, fx = md + np.stack(V_[:2]) * .85, fd + np.stack(V_[2:]) * .7; v, _ = sf.read(HERE / 'build/voice.wav'); v = np.pad(v, (0, max(L - len(v), 0)))[:L]; v = flt(v, 85, 'high'); say_ = np.abs(v) > .01; v = v / np.sqrt((v[say_] ** 2).mean()) * .115; rms = lambda x: np.sqrt((x ** 2).mean())
    e = np.sqrt(np.maximum(sosfilt(butter(1, 2., fs=SR, output='sos'), v ** 2), 0)); duck = 1 / (1 + (e / .05) * 1.2); music_ *= .052 / rms(music_); fx *= .015 / rms(fx); fx = .34 * np.tanh(fx / .34); x = music_ * duck + fx * (.55 + .45 * duck) + v * .98; k = np.arange(L) / SR; x = x * np.minimum(k / .2, 1) * np.clip((DUR - k) / 1.3, 0, 1); x = x[:, :round(DUR * FPS) * SR // FPS]; sf.write(HERE / 'build/premix.wav', x.T, SR, 'FLOAT')
    s = sp.run(['ffmpeg', '-hide_banner', '-i', str(HERE / 'build/premix.wav'), '-af', 'ebur128', '-f', 'null', '-'], capture_output=True).stderr.decode(); I = float(s[s.rindex('Summary:'):].split('I:')[1].split()[0]); g = 10 ** ((-16 - I) / 20); y = x * g; y = np.where(np.abs(y) > .55, np.sign(y) * (.55 + .17 * np.tanh((np.abs(y) - .55) / .17)), y); sf.write(HERE / 'build/mix.wav', y.T, SR, 'PCM_24')
    db = lambda x: round(20 * np.log10(rms(x) + 1e-9), 1); print('loudness before', I, '| voice', db(v[say_] * g), '| music under the voice', db((music_ * duck)[:, say_] * g), '| effects', db(fx * g), '| peak', round(np.abs(y).max(), 3))
