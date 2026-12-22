"""The music and every sound, written as notes and made in code. python score.py -> build/mix.wav"""
import os
from pathlib import Path
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve
from scenes import *
os.chdir(HERE); SR = 48000; L = int((TOTAL + 1) * SR); B = .75; dry, wet = np.zeros((2, L)), np.zeros((2, L)); R = np.random.default_rng(4)
NOTE = {n: i for i, n in enumerate('C C# D D# E F F# G G# A A# B'.split())}
hz = lambda n: 440 * 2 ** ((NOTE[n[:-1]] + 12 * int(n[-1]) - 57) / 12)
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], 'band', fs=SR, output='sos'), x)
def lp(x, f, o=2): return sosfilt(butter(o, f, fs=SR, output='sos'), x)
def put(x, t, g=1., pan=0., send=.35):
    i = int(t * SR); x = x[:max(L - i, 0)]; a = (pan + 1) * np.pi / 4
    for c, k in enumerate((np.cos(a), np.sin(a))): dry[c, i:i + len(x)] += x * g * k * 1.2; wet[c, i:i + len(x)] += x * g * k * send * 1.2
def tt(d): return np.arange(int(d * SR)) / SR
def bell(f, d=4., soft=0.):
    t = tt(d); x = sum(a * np.sin(2 * np.pi * f * r * t + p) * np.exp(-t * k) for r, a, k, p in ((.5, .22, .7, 0), (1, 1, 1.1, 1), (1.183, .30, 1.9, 2), (1.506, .22, 2.4, 0), (2, .55, 2.2, 1), (2.51, .20, 4, 3), (2.66, .16, 5, 2), (3.01, .18, 5.5, 0), (4.17, .10 * (1 - soft), 9, 1), (5.43, .07 * (1 - soft), 14, 2)))
    return x * np.minimum(t / .0015, 1) * np.minimum((d - t) / .3, 1) * .30
def pluck(f, d=2.4, br=.5):
    """A harp string: harmonics that die sooner the higher they are, plucked a third of the way along."""
    t = tt(d); x = sum(np.sin(np.pi * k * .31) / k ** (1.7 - br * .5) * np.sin(2 * np.pi * f * k * np.sqrt(1 + 9e-5 * k * k) * t) * np.exp(-t * (1.1 + .55 * k) * (f / 300) ** .35) for k in range(1, 15) if f * k < 15000)
    return x * np.minimum(t / .002, 1) * np.minimum((d - t) / .1, 1) * .5
def pizz(f, d=.5): t = tt(d); return sum(np.sin(2 * np.pi * f * k * t) / k ** 1.4 * np.exp(-t * (7 + 3.2 * k)) for k in range(1, 10)) * np.minimum(t / .002, 1) * .7
def flute(f, d, v=1., slide=None):
    n = int((d + .12) * SR); t = np.arange(n) / SR; vib = np.minimum(np.maximum(t - .22, 0) / .4, 1) * .0042 * np.sin(2 * np.pi * 5.1 * t + R.random() * 6); pf = f * (1 + vib) * (1 - .012 * np.exp(-t / .03))
    if slide: pf = pf * (1 + (slide / f - 1) * np.exp(-t / .05))
    ph = 2 * np.pi * np.cumsum(pf) / SR; env = np.minimum(t / .055, 1) ** .8 * np.minimum(np.maximum(d + .12 - t, 0) / .14, 1) * (.86 + .14 * np.sin(np.pi * np.minimum(t / d, 1))) * (1 + 14 * vib)
    x = np.sin(ph) + .34 * np.sin(2 * ph + .4) * env + .13 * np.sin(3 * ph) * env ** 2 + .04 * np.sin(4 * ph) * env ** 2; br = bp(R.normal(0, 1, n), max(f * .9, 300), min(f * 2.6, 9000)) * .10
    return (x + br * (1 + 1.6 * np.exp(-t / .04))) * env * v * .32
def strings(fs, d, g=1., att=.9, rel=1.2, bright=1700):
    n = int((d + rel) * SR); t = np.arange(n) / SR; o = np.zeros((2, n))
    for f in fs:
        for v in range(6):
            det = 1 + R.normal(0, .0018); ph = 2 * np.pi * np.cumsum(f * det * (1 + .0022 * np.sin(2 * np.pi * (4.6 + R.random()) * t + R.random() * 6))) / SR; ph0 = R.random() * 6
            s = sum(np.sin(k * (ph + ph0)) / k ** 1.25 for k in range(1, 11) if f * k < 7000); o[v % 2] += s
    env = np.minimum(t / att, 1) ** 1.3 * np.minimum(np.maximum(d + rel - t, 0) / rel, 1) ** 1.2; return np.stack([lp(c, bright) for c in o]) * env * g * .030
def put2(x, t, send=.5):
    i = int(t * SR); x = x[:, :max(L - i, 0)]; dry[:, i:i + x.shape[1]] += x; wet[:, i:i + x.shape[1]] += x * send
def thump(d=.12, f=90): t = tt(d); return np.sin(2 * np.pi * f * t * (1 + .6 * np.exp(-t * 60))) * np.exp(-t * 34) + lp(R.normal(0, 1, len(t)), 900) * np.exp(-t * 60) * .5
def step(t0, g=.05, pan=0., hard=False): t = tt(.16); x = bp(R.normal(0, 1, len(t)), 500 if not hard else 900, 3800) * np.exp(-((t - .035) / .03) ** 2) * .8 + lp(R.normal(0, 1, len(t)), 220) * np.exp(-t * 40); put(x, t0, g, pan, .1)
def plink(f=1300, g=.3): t = tt(.35); return np.sin(2 * np.pi * np.cumsum(f * (1 + .9 * np.minimum(t / .05, 1))) / SR) * np.exp(-t * 22) * np.minimum(t / .002, 1) * g
def noise_bed(a, b, lo, hi, g, fade=1.5, gust=.5, seed=1):
    n = int((b - a) * SR); r = np.random.default_rng(seed); t = np.arange(n) / SR; k = np.interp(t, np.arange(0, b - a + 2, .9), 1 - gust + gust * r.random(len(np.arange(0, b - a + 2, .9)))); k = k * np.minimum(np.minimum(t / fade, 1), np.minimum((b - a - t) / fade, 1))
    put2(np.stack([bp(r.normal(0, 1, n), lo, hi) for _ in '12']) * k * g, a, .2)
PITCH = dict(zip(SCALE + [SMALL], ('A4', 'B4', 'D5', 'E5', 'F#5', 'A5', 'D6')))
def ding(i, t, g=.5, pan=0.): put(bell(hz(PITCH[i])), t, g * (1.15 if i == SMALL else 1), pan, .5)

THEME = [('D5', 1.5), ('E5', .5), ('F#5', 1), ('A5', 1), ('B5', 2), ('A5', 2), ('F#5', 1.5), ('E5', .5), ('D5', 1), ('E5', 1), ('B4', 3.5), (None, .5), ('D5', 1.5), ('E5', .5), ('F#5', 1), ('A5', 1), ('D6', 2), ('B5', 2), ('A5', 1), ('F#5', 1), ('E5', 1), ('F#5', 1), ('D5', 4)]
CH = {'D': ('D3', 'A3', 'D4', 'F#4'), 'G': ('G2', 'D3', 'B3', 'D4'), 'Bm': ('B2', 'F#3', 'B3', 'D4'), 'Em': ('E3', 'B3', 'E4', 'G4'), 'A': ('A2', 'E3', 'A3', 'C#4'), 'Asus': ('A2', 'E3', 'A3', 'D4'), 'F#m': ('F#2', 'C#3', 'A3', 'C#4')}
def tune(notes, t, b=B, inst=flute, g=.6, pan=-.1, oct=1., send=.5):
    prev = None
    for n, d in notes:
        if n: f = hz(n) * oct; x = inst(f, d * b * .97, 1., prev) if inst is flute else inst(f); put(x, t, g, pan, send); prev = f
        t += d * b
def harp(ch, t, pat=(0, 1, 2, 3, 2, 1, 2, 3), b=B / 2, g=.30, up=1.):
    for k, i in enumerate(pat): put(pluck(hz(CH[ch][i]) * up), t + k * b + R.normal(0, .006), g * (1.15 if k % 4 == 0 else .85) * R.uniform(.9, 1.05), .25 - .1 * i, .4)
def pad(ch, t, d, g=1., att=.9, up=1., bright=1700): put2(strings([hz(n) * up for n in CH[ch]], d, g, att, bright=bright), t)
def tip(t, seq, g=.36, b=B / 2):
    for k, n in enumerate(seq):
        if n: put(pizz(hz(n)), t + k * b, g, -.25 + .08 * (k % 4), .25)

def music():
    # dawn and waking
    pad('D', 1.5, 5.5, .7, 3.); pad('G', 6.8, 3.4, .8, 1.2)
    for t, n in ((3.0, 'A4'), (4.5, 'D5'), (5.25, 'E5'), (6.0, 'A4'), (7.5, 'B4'), (8.25, 'D5')): put(pluck(hz(n), 3.), t, .24, .2, .6)
    for k, t in enumerate((12., 13.5, 15., 16.5)): tip(t, (('D3', None, 'A3', 'F#3'), ('G2', None, 'D3', 'B3'), ('A2', None, 'E3', 'C#4'), ('D3', None, 'A3', None))[k], .34)
    # the count: tiptoe, a stop, and tiptoe back
    for k, c in enumerate((('D3', 'A3', 'F#3', 'A3', 'D3', 'A3', 'F#3', 'A3'), ('B2', 'F#3', 'D3', 'F#3', 'B2', 'F#3', 'D3', 'F#3'))): tip(18 + 3 * k, c, .32)
    tip(24., ('G2', 'D3', None, None), .34); tip(26.25, ('A2', None, 'C#3', None, 'E3', None, 'C#3', None, 'A2', None), .34, B / 2)
    for k, n in enumerate(('D5', 'F#5', 'A5', 'D6')): put(pluck(hz(n), 2.), 28.45 + k * .055, .26, .1, .5)
    for k, n in enumerate(('A4', 'G4', 'F#4')): put(flute(hz(n), .30), 30.75 + .375 * k, .34, 0, .4)
    put(flute(hz('E4'), 1.0), 31.875, .32, 0, .4)
    # title: the tune, first half, then it is distracted by a petal
    for k, c in enumerate(('D', 'G', 'Bm', 'Em')): harp(c, 33 + 3 * k); pad(c, 33 + 3 * k, 2.8, .85, .5)
    tune(THEME[:12], 33); 
    for t, n, d in ((44.25, 'A5', .4), (44.625, 'B5', .4), (45., 'D6', .9), (46.125, 'B5', .35), (46.5, 'A5', .35), (46.875, 'F#5', 1.3)): put(flute(hz(n), d), t, .36, .25, .7)
    pad('Asus', 45, 4.2, .7, 1.)
    # the dry valley
    pad('Bm', 49.5, 4.2, .75, 1.5, 1., 1100); pad('Em', 54, 3.6, .7, 1.2, 1., 1100)
    for t, n in ((50.25, 'F#5'), (51., 'D5'), (51.75, 'B4'), (54., 'G5'), (54.75, 'E5'), (55.5, 'B4')): put(pluck(hz(n), 3.), t, .20, .15, .7)
    for t, s in ((57.75, ('B4', 'D5')), (59.25, ('F#5', 'E5')), (61.5, ('E5', 'D5')), (63.375, ('B4', 'D5', 'F#5'))):
        for k, n in enumerate(s): put(pluck(hz(n), 2.), t + k * .375, .24, .1, .5)
    pad('G', 60.75, 3., .4, 1.4); pad('Asus', 64.0, 2.8, .4, 1.2)
    # rain: the tune at half speed, thinning out with the cloud
    for k, c in enumerate(('D', 'G', 'Bm')): pad(c, 67.5 + 3 * k, 3., (1., .9, .7)[k], .8); harp(c, 67.5 + 3 * k, g=(.26, .22, .15)[k])
    tune([('D5', 1.5), ('E5', .5), ('F#5', 1), ('A5', 1), ('B5', 2), ('A5', 2), ('F#5', 1.5), ('E5', .5), ('D5', 1)], 67.5, inst=lambda f: bell(f * 2, 2.5, 1.), g=.22, pan=.1)
    pad('Em', 76.8, 1.6, .35, .5, 1., 900)
    # missing, and found
    pad('Asus', 83.4, 3.6, .55, 1., 1., 1000); pad('F#m', 87., 1.5, .4, .6, 1., 900)
    pad('Bm', 88.5, 5.6, .6, 1.5, 1., 1000); pad('G', 94.5, 4.4, .5, 1.5, 1., 1000); pad('Bm', 99, 3.8, .4, 1.5, 1., 900)
    for t, n, d in ((90, 'B4', 1.1), (91.125, 'A4', .37), (91.5, 'F#4', .75), (92.25, 'E4', .75), (93, 'D4', 2.6), (96.75, 'D4', .75), (97.5, 'E4', .75), (98.25, 'F#4', .75), (99, 'B3', 2.8)): put(flute(hz(n), d), t, .42, -.1, .75)
    # mist: everything climbs towards the one note that was missing
    pad('Em', 102.6, 3., .5, 1.8); pad('G', 105, 3., .7, 1.2); pad('Asus', 108, 2.9, .95, 1.); 
    for k in range(24): put(pluck(hz(('E4', 'G4', 'B4', 'D5', 'G4', 'B4', 'D5', 'E5', 'A4', 'D5', 'E5', 'A5')[k // 2 % 12 if k < 16 else 8 + k % 4]), 1.6), 105 + k * .25, .08 + .008 * k, .3 - .05 * (k % 8), .6)
    pad('D', 111.05, 3.6, 1.1, .12); harp('D', 111.05, g=.34)
    tune([('F#5', 1), ('A5', 1), ('D6', 2)], 112.5, g=.5); harp('G', 114., (0, 1, 2, 3), g=.28)
    # the last count
    for k, c in enumerate((('D3', 'A3', 'F#3', 'A3', 'G2', 'D3', 'B2', 'D3'),)): tip(115.5, c, .34)
    tip(118.5, ('A2', 'E3', 'D3', None), .34); 
    for k, n in enumerate(('D5', 'A5', 'D6', 'F#6')): put(pluck(hz(n), 1.4), ODD - .02 + k * .045, .26, .2, .5)
    for t, n, d in ((122.25, 'A5', .2), (122.5, 'B5', .2), (123.375, 'A5', .2), (123.625, 'F#5', .2)): put(flute(hz(n), d), t, .32, .2, .5)
    tip(124.5, ('A2', None, 'C#3', 'E3'), .34)
    # home
    for k, c in enumerate(('D', 'G')): harp(c, 126 + 3 * k, g=.32); pad(c, 126 + 3 * k, 2.8, 1.05, .3)
    tune([('D5', 1.5), ('E5', .5), ('F#5', 1), ('A5', 1), ('B5', 1), ('A5', 1), ('F#5', 1), ('E5', 1), ('D5', 3.6)], 126); pad('D', 132, 1.9, 1.0, .3)
    for k, i in enumerate(SCALE + [SMALL]): ding(i, 132 + k * .17, .20, -.6 + .2 * k)
def effects():
    noise_bed(0, 40, 180, 900, .022, seed=1); noise_bed(39, 50.2, 220, 1200, .028, seed=2); noise_bed(49, 68.5, 140, 620, .040, seed=3); noise_bed(75, 88.8, 180, 800, .022, seed=5); noise_bed(88, 104, 120, 520, .024, seed=6); noise_bed(102, 134.6, 180, 900, .020, seed=7)
    w = lambda a, b, r, g, p, hard=False: [step(t, g * R.uniform(.7, 1.1), p, hard) for t in np.arange(a, b, r)]
    w(1.2, 8.6, math.pi / 5.2, .16, -.4); w(18.8, 24.5, math.pi / 5.4, .13, 0); w(26.6, 29.2, math.pi / 6.2, .15, .2); w(33.2, 40, math.pi / 5.2, .06, .2); w(79.6, 83.4, math.pi / 7.5, .16, .1); w(86.3, 88.4, math.pi / 9, .2, .3); w(88.6, 93.4, math.pi / 7, .22, .4, True); w(115.6, 119.4, math.pi / 7.5, .14, .1)
    for t in TAPS: put(thump(), t, .55, -.45, .25)
    for i, t in RISE:
        n = tt(.45); put(bp(R.normal(0, 1, len(n)), 300, 1800) * np.sin(np.pi * n / .45) ** 2, t, .10, SLEEP[i][0] / 8, .3); ding(i, t + .28, .42, SLEEP[i][0] / 7)
    for k, i in enumerate(ROW): ding(i, COUNT[k], .5, -.6 + .15 * k)
    ding(SMALL, COUNT[7], .55, .6); put(thump(.2, 70), 28.5, .22, .1, .2)
    for k in range(34): i = [5, 0, 3, 1, 4, 2, 6][k % 7]; put(bell(hz(PITCH[i]) * 2, 1.4, 1.), 33.3 + k * .36 + R.normal(0, .06), .035 * (1 if k * .36 < 8 else .6), R.uniform(-.7, .7), .6)
    for t, g in ((46.2, .16), (52.3, .10), (54.9, .13), (58.0, .20), (59.5, .22), (60.4, .22), (62.2, .2), (63.8, .22)): ding(SMALL, t, g, float(np.clip((t - 55) * .05, -.3, .3)))
    put(plink(1100), 65.25, .8, .05, .5); ding(SMALL, 65.4, .2)
    # rain, falling on dry ground first and on water later
    n = int(9.2 * SR); t = np.arange(n) / SR; e = np.interp(t, (0, 1.4, 5, 7.6, 9.2), (0, 1, .85, .25, 0)); put2(np.stack([bp(R.normal(0, 1, n), 1400, 9000, 1) for _ in '12']) * e * .035, 67.7, .15)
    for k in range(230):
        a = 67.9 + 8.2 * R.random() ** 1.1; v = np.interp(a - 67.7, (0, 1.4, 5, 7.6, 8.6), (.2, 1, .9, .4, .1)); wetness = ss(70, 74, a); put(plink(R.uniform(700, 2300), 1.) if R.random() < wetness else bp(R.normal(0, 1, 1400), 600, 4000) * np.exp(-np.arange(1400) / 260) * 1.2, a, v * R.uniform(.03, .11), R.uniform(-.7, .7), .3)
    for t, g in ((69.75, .25), (71.25, .21), (72.75, .17), (74.25, .13), (75.75, .09)): ding(SMALL, t, g)
    x = bell(hz('D6'), .5) * np.exp(-tt(.5) * 14); put(x, FALL, .8, .1, .3); put(plink(500), FALL + .02, .7, .1, .3); put(thump(.2, 120), FALL, .4, .1, .3)
    for t, f in ((77.7, 1500), (78.6, 1150)): put(plink(f), t, .28, .1, .6)
    for k, i in enumerate(SIX): ding(i, MISS[k], .46, -.6 + .2 * k)
    for t in np.arange(96.5, 104.5, .92):      # a cricket or two
        for k in range(4): m = tt(.045); put(np.sin(2 * np.pi * 4150 * m) * np.sin(np.pi * m / .045) ** 2, t + k * .062, .016 * min((t - 96) / 1.5, 1, (105 - t) / 2), .5, .3)
    ding(SMALL, 97.2, .10, .4); ding(SMALL, 111.05, .75, .2); ding(SMALL, 113.3, .22, .1)
    for k, i in enumerate(LAST): ding(i, LCOUNT[k], .46, -.6 + .2 * k)
    m = tt(.14); put(np.sin(2 * np.pi * np.cumsum(260 + 2600 * m) / SR) * np.exp(-m * 16), ODD, .22, .3, .3)
def master():
    ir = R.normal(0, 1, (2, int(3.2 * SR))) * np.exp(-np.arange(int(3.2 * SR)) / SR * 2.4) * np.minimum(np.arange(int(3.2 * SR)) / SR / .018, 1); ir = np.stack([bp(c, 180, 5200, 1) for c in ir]); ir /= np.sqrt((ir ** 2).sum(1, keepdims=True))
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(2) as ex: x = dry + np.stack(list(ex.map(lambda q: fftconvolve(*q)[:L], zip(wet, ir)))) * .75
    x = np.stack([sosfilt(butter(2, 32, 'high', fs=SR, output='sos'), c) for c in x])[:, :int(TOTAL * SR)]; t = np.arange(x.shape[1]) / SR; x *= np.minimum(t / .4, 1) * np.minimum((TOTAL - t) / 1.4, 1)
    import subprocess as sp; Path('build').mkdir(exist_ok=True); sf.write('build/premix.wav', (x / np.abs(x).max() * .8).T, SR, 'FLOAT')
    e = sp.run(['ffmpeg', '-hide_banner', '-i', 'build/premix.wav', '-af', 'ebur128', '-f', 'null', '-'], capture_output=True).stderr.decode(); I = float(e[e.rindex('Summary:'):].split('I:')[1].split()[0])
    y = x / np.abs(x).max() * .8 * 10 ** ((-17 - I) / 20); pk = .80; y = np.where(np.abs(y) > pk * .7, np.sign(y) * (pk * .7 + pk * .3 * np.tanh((np.abs(y) - pk * .7) / (pk * .3))), y); sf.write('build/mix.wav', y.T, SR, 'PCM_24'); print('loudness before', I, 'peak', np.abs(y).max())
    for a in range(0, int(TOTAL), 9): s = y[:, a * SR:(a + 9) * SR]; print(f'{a:4d}s {20 * np.log10(np.sqrt((s ** 2).mean()) + 1e-9):6.1f} dB', end='  ')
def part(k):
    global R; R = np.random.default_rng(40 + k); (music if k == 0 else effects)(); return dry, wet
if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(2) as ex:
        for d, w in ex.map(part, (0, 1)): dry += d; wet += w
    master()
