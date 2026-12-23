"""Music, effects, voices in their rooms, and the mix. Everything that isn't a voice, a sampled instrument or the piano is synthesized here."""
import math, sys, subprocess, pathlib
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, sosfiltfilt, fftconvolve, resample_poly
import shots, cards
from acting import path
from shots import SHOT
from script import BY
from timeline import T, FPS
HERE = pathlib.Path(__file__).resolve().parent; B = HERE / 'build'; SR = 48000
DUR = T['dur']; N = int((DUR + 3) * SR); rng = np.random.default_rng(79)
at = lambda s, x=0.: T['shots'][s][0] + x
end = lambda s, x=0.: T['shots'][s][1] + x
L0 = lambda i: T['lines'][i][0]
L1 = lambda i: T['lines'][i][1]


# ---------- filters and rooms ----------
def bp(x, a, b, o=2): return sosfilt(butter(o, (a, min(b, 23000)), 'band', fs=SR, output='sos'), x)
def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)
tt = lambda d: np.arange(int(d * SR)) / SR
noise = lambda d: rng.normal(size=int(d * SR))


def room(rt, bright=5200, pre=.012, seed=1, early=()):
    t = tt(rt * 1.3); r = np.random.default_rng(seed); ir = np.stack([lp(r.normal(size=len(t)), bright) * np.exp(-6.9 * t / rt) for _ in (0, 1)]); ir = np.concatenate([np.zeros((2, int(pre * SR))), ir], 1); ir /= np.sqrt((ir ** 2).sum(1, keepdims=True))
    for d, g in early: ir[:, int(d * SR)] += g
    return ir
ROOMS = dict(hall=room(2.3, 4200, .024, 1, ((.011, .22), (.019, .16))), booth=room(.35, 5200, .003, 2, ((.004, .3),)), staff=room(.42, 3800, .006, 3, ((.007, .2),)), moon=room(.8, 6500, .010, 4, ((.009, .2),)), dry=room(.22, 4000, .004, 5), sea=room(.5, 2500, .02, 6), big=room(2.8, 6000, .02, 7))
WET = dict(hall=.26, booth=.22, staff=.20, moon=.20, dry=.10, sea=.05, big=.32)


class Bus:
    def __init__(s): s.dry = np.zeros((2, N), 'f4'); s.send = {}
    def put(s, x, t, g=1., pan=0., rm='hall', wet=None):
        x = np.asarray(x, 'f8'); i = int(round(t * SR)); j = max(0, -i); i = max(i, 0); n = min(x.shape[-1] - j, N - i)
        if n <= 0: return
        w = WET[rm] if wet is None else wet; a = (pan + 1) * math.pi / 4; S = np.stack([x * math.cos(a), x * math.sin(a)]) * 1.414 if x.ndim == 1 else x; S = S[:, j:j + n] * g; s.dry[:, i:i + n] += S.astype('f4')
        if w > 0: s.send.setdefault(rm, np.zeros((2, N), 'f4'))[:, i:i + n] += (S * w).astype('f4')
    def out(s):
        o = s.dry.astype('f8')
        for k, x in s.send.items(): o += np.stack([fftconvolve(x[c], ROOMS[k][c])[:N] for c in (0, 1)])
        return o


# ---------- the band ----------
BAND = dict(vibe=(0, 0, 11, 74), organ=(1, 0, 17, 50), nylon=(2, 0, 24, 44), bass=(3, 0, 32, 64), mute=(4, 0, 59, 80), clar=(5, 0, 71, 50), acc=(6, 0, 21, 96), strs=(7, 0, 48, 64), cello=(8, 0, 42, 60), kit=(9, 128, 40, 64), glock=(10, 0, 9, 78), pizz=(11, 0, 45, 34), pizz2=(12, 0, 45, 94), brass=(13, 0, 61, 60), flute=(14, 0, 73, 44), tuba=(15, 0, 58, 60))
NOTE = {n: i for i, n in enumerate(['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B'])}; NOTE.update(Db=1, Eb=3, Gb=6, Ab=8, Bb=10)
def midi(s): return 12 * (int(s[-1]) + 1) + NOTE[s[:-1]]


class Tune:
    """Notes for one bus of music."""
    def __init__(s): s.ev = []; s.pno = []
    def n(s, t, i, k, v=70, d=.4):
        k = midi(k) if isinstance(k, str) else int(k)
        (s.pno if i == 'piano' else s.ev).append((t, i, k, int(np.clip(v, 1, 127)), d))
    def play(s):
        import tinysoundfont as tsf
        o = np.zeros((2, N), 'f4')
        if s.ev:
            y = tsf.Synth(samplerate=SR); f = y.sfload(str(B / 'sf/MuseScore_General.sf3'))
            for c, bank, p, pan in BAND.values(): y.program_select(c, f, 128 if bank else 0, p, bool(bank)); y.control_change(c, 10, pan)
            ev = sorted([(t, 1, BAND[i][0], k, v) for t, i, k, v, d in s.ev] + [(t + max(d, .04), 0, BAND[i][0], k, 0) for t, i, k, v, d in s.ev]); n = 0
            for t, on, c, k, v in ev + [(N / SR, 0, 0, 0, 0)]:
                m = min(int(t * SR), N)
                while m > n: q = min(m - n, 48000); o[:, n:n + q] += np.frombuffer(y.generate(q), 'f4').reshape(-1, 2).T; n += q
                y.noteon(c, k, v) if on else y.noteoff(c, k)
        for t, _, k, v, d in s.pno:
            x = grand(k, v, d); i = int(t * SR); m = min(x.shape[1], N - i)
            if m > 0: o[:, i:i + m] += x[:, :m].astype('f4')
        return o


PIANO = HERE.parent / 'euphoria-video/assets/piano'; _g = {}
def grand(k, v, d):
    """One note of the sampled grand piano, let go after d seconds."""
    f = sorted(PIANO.rglob('*v8.*')) if 'names' not in _g else None
    if f is not None:
        import re
        _g['names'] = {}
        for p in PIANO.rglob('*'):
            m = re.match(r'^([A-G]#?)(\d)v(\d+)\.(flac|wav|ogg)$', p.name)
            if m: _g['names'][12 * (int(m[2]) + 1) + NOTE[m[1]], int(m[3])] = p
    if not _g['names']: raise SystemExit('The piano is missing: run python ../euphoria-video/assets.py')
    ks = sorted({a for a, _ in _g['names']}); r = min(ks, key=lambda a: abs(a - k)); vs = sorted(b for a, b in _g['names'] if a == r); q = min(vs, key=lambda b: abs(b - v / 127 * 16)); key = (r, q)
    if key not in _g: x, sr = sf.read(_g['names'][key], always_2d=True); x = x[:int(9 * sr)].T; _g[key] = np.stack([resample_poly(c, SR, sr) for c in x]) if sr != SR else x
    x = _g[key]; s = 2 ** ((k - r) / 12); n = min(int((d + .9) * SR), int(x.shape[1] / s) - 2); i = np.arange(n) * s; j = i.astype(int); f = i - j; y = x[:, j] * (1 - f) + x[:, j + 1] * f; e = np.ones(n); a = int(d * SR)
    if a < n: e[a:] = np.exp(-(np.arange(n - a) / SR) * 7.)
    return y * e * (v / 80) ** 1.3 * 1.6


# the tune: its first four notes are the chime of the booths, E G A B, which never lands on C until it is allowed to
A_ = [(.5, 'E5', .5), (1, 'G5', .5), (1.5, 'A5', .5), (2, 'B5', 2), (4, 'A5', 1), (5, 'G5', .5), (5.5, 'E5', 1.5), (8.5, 'D5', .5), (9, 'F5', .5), (9.5, 'A5', .5), (10, 'C6', 1.5), (11.5, 'B5', .5), (12, 'A5', .5), (12.5, 'G5', 1.5), (14, 'F5', .5), (14.5, 'G5', 1.5),
      (16.5, 'E5', .5), (17, 'G5', .5), (17.5, 'A5', .5), (18, 'B5', 1.5), (19.5, 'D6', .5), (20, 'C#6', 1), (21, 'B5', .5), (21.5, 'A5', 1.5), (23, 'G5', 1), (24.5, 'F5', .5), (25, 'A5', .5), (25.5, 'C6', .5), (26, 'E6', 1), (27, 'D6', 1), (28, 'B5', 1.5), (29.5, 'A5', .5), (30, 'G5', 2)]
B_ = [(0, 'A5', 1.5), (1.5, 'C6', .5), (2, 'E6', 2), (4, 'D6', 1.5), (5.5, 'C6', .5), (6, 'Ab5', 2), (8, 'G5', 1.5), (9.5, 'B5', .5), (10, 'D6', 1.5), (11.5, 'B5', .5), (12, 'C#6', 1), (13, 'Bb5', 1), (14, 'A5', 2), (16, 'F5', 1), (17, 'A5', 1), (18, 'C6', 1), (19, 'E6', 1), (20, 'D6', 1.5), (21.5, 'B5', .5), (22, 'A5', 1), (23, 'G5', 1), (24.5, 'E5', .5), (25, 'G5', .5), (25.5, 'A5', .5), (26, 'C6', 5)]
CH = {'CM7': (0, 4, 7, 11), 'Am7': (9, 0, 4, 7), 'Dm7': (2, 5, 9, 0), 'G7': (7, 11, 2, 5), 'Em7': (4, 7, 11, 2), 'A7': (9, 1, 4, 7), 'FM7': (5, 9, 0, 4), 'Fm6': (5, 8, 0, 2), 'C6': (0, 4, 7, 9)}
CA, CB = ['CM7', 'Am7', 'Dm7', 'G7', 'Em7', 'A7', 'Dm7', 'G7'], ['FM7', 'Fm6', 'Em7', 'A7', 'Dm7', 'G7', 'C6', 'C6']


def melody(M, mel, t, b, ins, v=74, tr=0, stop=1e9, start=-1e9, leg=.92):
    for x, k, d in mel:
        s = t + x * b
        if start <= s < stop - .05: M.n(s, ins, midi(k) + tr, v + rng.integers(-4, 5), min(d * b * leg, stop - s))


def bossa(M, chords, t, b, v=56, gtr='nylon', bass='bass', drums=1, stop=1e9, start=-1e9):
    """Guitar, bass and brushes, eight bars."""
    for i, c in enumerate(chords):
        t0 = t + i * 4 * b; r = CH[c]; vo = sorted(52 + (x - 52) % 12 for x in r)
        ok = lambda s: start - .02 <= s < stop - .08
        if gtr:
            for x, d in ((0, .4), (1, .4), (1.5, .3), (2.5, .8), (3.5, .4)): s = t0 + x * b; ok(s) and [M.n(s + .006 * j, gtr, k, v - 6 + rng.integers(-4, 4), d * b) for j, k in enumerate(vo)]
        if bass:
            for x, k, d in ((0, r[0], 1.4), (1.5, r[0], .45), (2, (r[0] + 7) % 12 if c not in ('Fm6',) else 0, 1.4), (3.5, (r[0] + 7) % 12, .45)): s = t0 + x * b; ok(s) and M.n(s, bass, 36 + (k - 4) % 12, v + 14, d * b)
        if drums:
            for x in np.arange(0, 4, .5): s = t0 + x * b; ok(s) and M.n(s, 'kit', 42 if x % 1 else 44, v * drums - 14 + 8 * (x % 1 == 0), .1)
            for x in (0, 1.5, 3) if i % 2 == 0 else (1, 2.5): s = t0 + x * b; ok(s) and M.n(s, 'kit', 37, v * drums - 4, .1)
            for x in (0, 2): s = t0 + x * b; ok(s) and M.n(s, 'kit', 36, v * drums - 8, .1)


def lobby(M, a, z, bpm=112, lead='vibe', off=0, v=60, second='organ'):
    """The loudspeaker, from a to z. off: bars into the tune."""
    b = 60 / bpm; t = a - off * 4 * b; k = 0
    while t < z:
        sec = 'AAB'[k % 3]; mel, ch = (A_, CA) if sec == 'A' else (B_, CB); melody(M, mel, t, b, lead if k % 2 == 0 else second, v + 8 - 8 * (second == 'organ') * (k % 2), 0 if k % 2 == 0 else -12, z, a); bossa(M, ch, t, b, v - 8, stop=z, start=a); t += 32 * b; k += 1


def chime(t, land=False, ins=('glock', 'vibe'), v=84, M=None, step=.13):
    """You have arrived: E G A B. Landed, the last note is C."""
    for i, k in enumerate(('E5', 'G5', 'A5', 'C6' if land else 'B5')): [M.n(t + i * step, q, midi(k) + (12 if q == 'glock' else 0), v - 14 * j, 1.6 if i == 3 else .3) for j, q in enumerate(ins)]


def pad(M, t, d, ks, v=44, ins='strs'): [M.n(t, ins, k, v, d) for k in ks]


def compose():
    tin, film_, band_, solo = Tune(), Tune(), Tune(), Tune()           # the loudspeaker, the company film, the staff, the piano
    fl = at('flash', 1.55); lobby(tin, at('open', .5), fl, off=0)
    b0 = at('burst', .22); [tin.n(b0 + i * .1, q, midi(k) + o, 92, .5) for i, k in enumerate(('E5', 'G5', 'A5')) for q, o in (('brass', -12), ('glock', 12))]       # and nothing
    lobby(tin, at('same', 1.1), at('book', 1.9), off=0); [tin.n(at('book', 1.9), 'vibe', k, 50, 2.5) for k in ('E4', 'B4', 'D5', 'F5')]
    t = at('title'); [band_.n(t + i * .125, q, midi(k) + o, 104, .16 if i < 3 else 2.3) for i, k in enumerate(('E5', 'G5', 'A5', 'B5')) for q, o in (('brass', -12), ('brass', 0), ('clar', 0), ('glock', 12))]; [band_.n(t + .375, q, k, v, 2.3) for q, k, v in (('tuba', 'G2', 100), ('strs', 'F4', 92), ('strs', 'D5', 92), ('strs', 'B4', 92), ('bass', 'G2', 100))]; [band_.n(t + x, 'kit', k, 96, .3) for x, k in ((0, 36), (.125, 38), (.25, 38), (.375, 36), (.375, 49))]; band_.n(t + 3.1, 'kit', 55, 60, .3)
    # how it works: a jolly thing for clarinet, tuba and glockenspiel
    a, k4, z = at('how'), L1('how4'), end('how'); b = 60 / 138; hush = (k4 - .15, k4 + 1.5); ch = [('C', 0), ('C', 0), ('F', 5), ('G', 7)] * 2 + [('A', 9), ('D', 2), ('G', 7), ('C', 0)]; J = ['E5', 'G5', 'E5', 'C5', None, 'E5', 'G5', 'A5', 'B5', None, 'A5', 'F5', 'D5', None, 'B4', 'D5', 'G5', None, 'E5', 'G5', 'E5', 'C5', None, 'E5', 'A5', 'G5', 'F5', None, 'D5', 'B4', 'C5', None]; i = 0; t = a + .25
    while t < z - .9:
        for x in range(4):
            s = t + x * b; r = ch[(i // 4) % 12][1]
            if not hush[0] < s < hush[1] and s < z - 1.2:
                film_.n(s, 'tuba', 36 + r if x % 2 == 0 else 31 + r if r > 4 else 43 + r - 5, 78, .2); x % 2 and [film_.n(s, 'acc', 60 + (r + q) % 12, 44, .12) for q in (0, 4, 7)]; m = J[(i + x) % 32]; m and [film_.n(s, q, midi(m) + o, v, b * .8) for q, o, v in (('clar', 0, 76), ('glock', 12, 52))]; film_.n(s, 'kit', 36 if x % 2 == 0 else 38, 50, .1)
        t += 4 * b; i += 4
    [film_.n(z - 1.25 + i * .13, q, midi(k) + o, 84, .9 if i == 3 else .12) for i, k in enumerate(('E5', 'G5', 'A5', 'B5')) for q, o in (('clar', 0), ('glock', 12))]
    # at the counter
    lobby(tin, at('gone', .2), at('again', 1.0), bpm=104, off=8, v=54); lobby(tin, L1('icould') + .4, at('crt2', 1.2), bpm=104, off=2, v=50)
    p = solo; q = at('crt2', 1.6)
    def slow(t, seq, v=50, b=.62): [p.n(t + x * b, 'piano', k, v + (rng.integers(-3, 4)), d * b) for x, k, d in seq]
    slow(q, [(0, 'A3', 4), (0, 'E4', 4), (1, 'C5', 1), (2, 'E5', 1), (3, 'G5', 3), (6, 'F3', 4), (6, 'C4', 4), (7, 'A4', 1), (8, 'C5', 1), (9, 'E5', 3), (12, 'D3', 4), (12, 'A3', 4), (13, 'F4', 1), (14, 'A4', 1), (15, 'C5', 3)], 44)
    q = at('blow', 2.9) + .35; slow(q, [(0, 'E5', 1), (1, 'G5', 1), (2, 'A5', 1), (3, 'B5', 5), (3, 'E3', 5), (3, 'B3', 5), (3, 'G4', 5)], 46, .56); q = L1('wish') + .1; slow(q, [(0, 'C3', 5), (0, 'G3', 5), (0, 'E4', 5), (1.6, 'D5', 1), (2.4, 'B4', 4)], 40, .6)
    [tin.n(at('read', .25 + 1.86 * j), 'vibe', k, 46, 1.8) for j, ks in enumerate((('A3', 'E4', 'G4'), ('F3', 'C4', 'E4'), ('D3', 'A3', 'F4'))) for k in ks]; [tin.n(at('read', .25 + 1.86 * j + x), 'vibe', k, 40, .8) for j, ks in enumerate((('B4', 'C5', 'E5'), ('A4', 'C5', 'G5'), ('A4', 'C5', 'B4'))) for x, k in zip((.45, .9, 1.35), ks)]
    # the seaside, as she tells it
    g = lambda t, ks, v=50: [solo.n(t + .16 * i, 'nylon', k, v - 2 * (i > 0), 2.2) for i, k in enumerate(ks)]
    g(L0('thirty') + .2, ('A2', 'E3', 'C4', 'G4', 'B4')); g(L1('thirty') - .7, ('D3', 'A3', 'F4', 'C5')); g(at('back', 1.2), ('F2', 'C3', 'A3', 'E4', 'G4', 'C5')); g(at('back', 2.75), ('E4', 'G4', 'A4', 'B4'), 56); g(L1('polite') - .3, ('G2', 'D3', 'B3', 'F4', 'A4'))
    # the staff room: somebody is trying out a bass line, and stops
    b = 60 / 104; d0 = at('door', 1.7); [solo.n(d0 + i * b, 'bass', k, 62 + 10 * (i > 4), b * .9) for i, k in enumerate(('C2', 'E2', 'G2', 'A2', 'A#2', 'A2', 'G2')) if d0 + i * b < at('staff', .5)]
    solo.n(at('lob', .2), 'tuba', 'C2', 74, .5); solo.n(at('lob', .62), 'tuba', 'G1', 70, .9); solo.n(L1('fancy') + .45, 'tuba', 'Db2', 60, .35); solo.n(L1('fancy') + .85, 'tuba', 'C2', 60, .9)
    c = L1('lamps') + .7; pad(solo, c, at('million', .6) - c + 1.2, ('D3', 'A3'), 46, 'cello'); c = L0('million'); pad(solo, c, 4.2, ('F2', 'C3'), 46, 'cello'); pad(solo, c + 2.2, at('drawer', 1.6) - c, ('A3', 'C4', 'E4'), 34); c = at('drawer', 1.6); pad(solo, c, at('warm', 1.) - c + .6, ('G2', 'D3'), 44, 'cello'); pad(solo, c, at('warm', 1.) - c + .6, ('B3', 'F4', 'A4'), 34)
    c = L0('warm') - .2; pad(solo, c, L0('whyme') - c, ('A2', 'E3'), 42, 'cello'); pad(solo, c, L0('whyme') - c + .3, ('C4', 'E4', 'G4'), 32); q = L1('pract') + .15; slow(q, [(0, 'E5', 1), (.8, 'G5', 1), (1.6, 'A5', 1), (2.4, 'B5', 5), (2.4, 'C3', 5), (2.4, 'G3', 5), (2.4, 'E4', 5)], 58, .5); pad(solo, q + 1.2, 2.6, ('C3', 'G3', 'E4'), 34)
    # the weekend: the same tune, and every arrival brings a player
    a, z = at('jacket', .15), end('band', -.35); b = (z - a) / 66; k = dict(A=a, B=a + 32 * b); J_ = lambda s: at(s)
    bossa(band_, CA, a, b, 62, gtr=None, drums=0, stop=J_('ladder')); bossa(band_, CA, a, b, 66, start=J_('ladder'), drums=.9); bossa(band_, CB, k['B'], b, 72, drums=1.); melody(band_, A_, a, b, 'mute', 82, -12, start=J_('ladder') - 1.2); melody(band_, A_, a, b, 'clar', 66, 0, start=J_('vegas')); melody(band_, B_, k['B'], b, 'mute', 88, 0, start=J_('sauna') - 20); melody(band_, B_, k['B'], b, 'acc', 62, -12, start=J_('sauna')); melody(band_, B_, k['B'], b, 'vibe', 74, 0, start=J_('sauna'))
    for i, c in enumerate(CB): s = k['B'] + i * 4 * b; s >= J_('church') - .5 and pad(band_, s, 4 * b, [60 + x % 12 for x in CH[c]], 58)
    e = k['B'] + 32 * b; [band_.n(e, q, n_, v, 1.6) for q, n_, v in (('bass', 'C2', 84), ('nylon', 'E4', 70), ('nylon', 'A4', 70), ('mute', 'C5', 70), ('strs', 'G4', 56), ('kit', 49, 50))]
    # Sunday
    lobby(tin, at('sunday', .3), L0('arr5') - 1.1, bpm=96, off=4, v=50); fp = at('cakein', 2.35)
    def twins(t, ks, v=66): [solo.n(t + x, i, k, v, .3) for x, k in ks for i in ('pizz', 'pizz2')]
    m0 = at('mirror'); twins(m0 + .15, [(0, 'C4'), (.3, 'E4'), (.6, 'G4'), (1.0, 'B4')]); twins(L1('how_a') + .15, [(0, 'A4'), (.22, 'G4'), (.44, 'E4')]); twins(at('glance', .7), [(0, 'D#4')], 60); twins(at('glance', 1.65), [(0, 'D4')], 60)
    q = L0('reads') + 1.6; slow(q, [(0, 'A3', 4), (0, 'E4', 4), (1, 'C5', 1), (2, 'B4', 2.5)], 40); c = L0('page41') + .6; pad(solo, c, L1('page41') - c + .8, ('F3', 'C4', 'A4'), 34); c = L0('slice') - .1; pad(solo, c, 3.0, ('D3', 'A3', 'F4'), 36); pad(solo, c + 3.0, end('slice') - c - 2.6, ('G3', 'D4', 'B4', 'F4'), 36); slow(L1('slice') + .5, [(0, 'F4', 1), (.8, 'A4', 1), (1.6, 'C5', 1), (2.4, 'E5', 4)], 48, .5)
    slow(L0('two') + .1, [(0, 'C3', 6), (0, 'G3', 6), (0, 'E4', 6)], 38); q = L1('two') + .25; slow(q, [(0, 'E5', 1), (.7, 'G5', 1), (1.4, 'A5', 1), (2.1, 'B5', 4), (2.1, 'E3', 4), (2.1, 'B3', 4)], 54, .5); q = L1('turn') + .25; slow(q, [(0, 'A3', 4), (0, 'E4', 4), (.8, 'C5', 1), (1.6, 'E5', 3)], 44, .55); q = L0('takesme') + .2; slow(q, [(0, 'F3', 6), (0, 'C4', 6), (0, 'A4', 6), (1, 'E5', 5)], 46, .6)
    solo.n(L0('oh') - .55, 'tuba', 'B1', 58, .5); solo.n(L0('oh') + .35, 'tuba', 'Bb1', 56, 1.)
    b = 60 / 100; a = at('leave', .1); bossa(band_, CA[:2], a, b, 50, drums=.7, stop=end('leave', .6)); melody(band_, A_[:7], a, b, 'clar', 62, 0, stop=end('leave', .4)); a = at('eat', .3); bossa(band_, CA[2:] + CB, a, b, 46, drums=.0, stop=L0('theSea') - .1); melody(band_, [(x - 8, k, d) for x, k, d in A_ if x >= 8], a, b, 'vibe', 54, -12, stop=L0('theSea') - .2)
    lobby(tin, at('lisbon', .2), L0('lisbon') - .15, bpm=112, off=0, v=54); a = at('cake', 1.45); b = 60 / 92; bossa(band_, ['FM7', 'Em7', 'Dm7', 'G7', 'C6', 'C6'], a, b, 50, drums=.55, stop=end('cake', .5)); melody(band_, [(x, k, d) for x, k, d in B_[:3]] + [(8, 'G5', 2), (10, 'B5', 2), (12, 'A5', 1.5), (13.5, 'F5', .5), (14, 'G5', 2)], a, b, 'clar', 56, -12, stop=end('cake', .3)); c = L1('cake') + .2; pad(band_, c, end('cake') - c + .6, ('F3', 'C4', 'A4', 'E5'), 48)
    # a year later
    lobby(tin, at('desk', .15), end('desk', -.3), bpm=112, off=0, v=58, lead='clar'); a = at('sand', .5); b = .62
    home = [(0, 'C3', 4), (0, 'G3', 4), (.5, 'E5', .5), (1, 'G5', .5), (1.5, 'A5', .5), (2, 'B5', 2), (4, 'A2', 4), (4, 'E3', 4), (4, 'C4', 4), (4, 'A5', 1), (5, 'G5', .5), (5.5, 'E5', 2.5), (8, 'D3', 4), (8, 'A3', 4), (8.5, 'D5', .5), (9, 'F5', .5), (9.5, 'A5', .5), (10, 'C6', 1.5), (11.5, 'B5', .5), (12, 'G2', 4), (12, 'D3', 4), (12, 'B3', 4), (12, 'A5', .5), (12.5, 'G5', 3), (16, 'E3', 4), (16, 'B3', 4), (16.5, 'E5', .5), (17, 'G5', .5), (17.5, 'A5', .5), (18, 'B5', 1.5), (19.5, 'D6', .5),
            (20, 'A2', 4), (20, 'E3', 4), (20, 'C#4', 4), (20, 'C#6', 1), (21, 'B5', .5), (21.5, 'A5', 2.5), (24, 'F2', 4), (24, 'C3', 4), (24, 'A3', 4), (24, 'A5', 1.5), (25.5, 'C6', .5), (26, 'E6', 2), (28, 'F2', 4), (28, 'Ab3', 4), (28, 'D6', 1.5), (29.5, 'C6', .5), (30, 'Ab5', 2), (32, 'G2', 6), (32, 'D3', 6), (32, 'F4', 6), (32, 'G5', 2), (34, 'B5', 4)]
    b = (at('dock', 1.1) - a) / 34.5; slow(a, home, 56, b); [pad(solo, a + x * b, 4.2 * b, ks, v) for x, ks, v in ((8, ('D3', 'A3', 'F4'), 30), (12, ('G3', 'D4', 'B4'), 32), (16, ('E3', 'B3', 'G4'), 36), (20, ('A3', 'C#4', 'G4'), 38), (24, ('F3', 'C4', 'A4'), 40), (28, ('F3', 'Ab3', 'D4'), 38))]
    q = L1('ages') + .1; slow(q, [(0, 'A3', 3), (0, 'E4', 3), (0, 'C5', 3)], 34); q = L0('iknow') + 1.3; slow(q, [(0, 'F3', 4), (0, 'C4', 4), (0, 'A4', 4)], 36)
    # and there it lands
    a = at('hug', .55); w = at('hug', 3.62); b = (w - a) / 4; slow(a, [(0, 'G2', 4), (0, 'D3', 4), (0, 'F4', 4), (0, 'E5', 1), (1, 'G5', 1), (2, 'A5', 1), (3, 'B5', 1), (4, 'C6', 7), (4, 'C3', 7), (4, 'G3', 7), (4, 'E4', 7), (4, 'E5', 7), (5.5, 'G4', 1), (6, 'C5', 1), (6.5, 'E5', 1), (7, 'G5', 5)], 64, b); pad(solo, a, w - a + .1, ('G3', 'D4', 'F4', 'B4'), 46); pad(solo, w, 3.6, ('C3', 'G3', 'C4', 'E4', 'G4', 'C5'), 58); pad(solo, w, 3.6, ('C2', 'C3'), 50, 'cello'); chime(w - .39, True, ('glock',), 46, solo)
    a = at('credits', .7); b = (cards.TICKS[-1] + .9 - .7 + .0) / 32; bossa(band_, CB, a, b, 58, drums=.9); melody(band_, B_, a, b, 'mute', 76, -12); melody(band_, B_, a, b, 'vibe', 62, 0); [band_.n(a + 32 * b, q, n_, v, 1.8) for q, n_, v in (('bass', 'C2', 80), ('nylon', 'E4', 64), ('nylon', 'A4', 64), ('vibe', 'D5', 60), ('kit', 49, 44))]
    lobby(tin, at('sting', .1), end('sting', -.04), bpm=112, off=0, v=58)
    bell = Tune(); land = {'arr7': False}
    for i in ('arr1', 'arr2', 'arr3', 'arr4', 'arr5', 'arr6', 'arr7'): chime(L0(i) - .50, False, v=80, M=bell)
    chime(L0('ready') - .55, False, v=62, M=bell); chime(L0('pa') - .62, False, v=60, M=bell); return tin, film_, band_, solo, bell


# ---------- effects ----------
def tone(f, d, k=6., h=((1, 1.),)): t = tt(d); return sum(a * np.sin(2 * np.pi * f * m * t) for m, a in h) * np.exp(-t * k)
def shoe_(g=1.): t = tt(.16); return g * (np.sin(2 * np.pi * (95 * t + 6 * (1 - np.exp(-t * 60)))) * np.exp(-t * 38) + .5 * bp(noise(.16), 700, 3800) * np.exp(-t * 85))
def flap():
    """A flip-flop: the sole on the floor, and then on the heel."""
    a = tt(.10); x = .9 * bp(noise(.10), 260, 2600) * np.exp(-a * 60) + .8 * np.sin(2 * np.pi * 170 * a) * np.exp(-a * 60); y = bp(noise(.07), 900, 5200) * np.exp(-tt(.07) * 75) * .75; o = np.zeros(int(.34 * SR)); o[:len(x)] += x; i = int(.185 * SR); o[i:i + len(y)] += y; return o
def slide(d=.6): t = tt(d); u = t / d; return bp(noise(d), 500, 3600) * (np.sin(np.pi * np.clip(u, 0, 1)) ** .6) * .5 + lp(noise(d), 240) * .7 * np.sin(np.pi * u) + np.pad(shoe_(.8), (int(d * SR) - int(.16 * SR), 0))[:int(d * SR)]
def clink(f=3100., d=.5, k=16): return tone(f, d, k, ((1, 1.), (1.51, .55), (2.33, .4), (3.1, .2))) + .25 * bp(noise(d), 3000, 9000) * np.exp(-tt(d) * 90)
def squeak(d=.22, f=900): t = tt(d); p = np.cumsum(f * (1 + .28 * np.sin(np.pi * t / d)) * (1 + .02 * np.sin(2 * np.pi * 31 * t))) / SR * 2 * np.pi; return np.sin(p + .8 * np.sin(p * 2)) * np.sin(np.pi * t / d) ** 1.5
def paper_(d=.35, g=1.): t = tt(d); return g * bp(noise(d), 1500, 9000) * np.sin(np.pi * t / d) ** 1.2 * (.6 + .4 * np.sin(2 * np.pi * 17 * t))
def whoomp(): t = tt(1.6); p = 2 * np.pi * np.cumsum(38 + 110 * np.exp(-t * 7)) / SR; return np.sin(p) * np.exp(-t * 3.2) * 1.2 + bp(noise(1.6), 900, 9000) * np.exp(-t * 6.5) * .9 + tone(2350, 1.6, 4, ((1, .10), (1.5, .07)))
def tink(): return clink(4200, .4, 22) * .8 + np.pad(clink(3600, .3, 30) * .4, (int(.10 * SR), 0))[:int(.4 * SR)]
def flump(): t = tt(.7); return lp(noise(.7), 420) * np.exp(-t * 9) * 2.2 + np.sin(2 * np.pi * np.cumsum(150 * np.exp(-t * 9) + 45) / SR) * np.exp(-t * 7) * 1.0 + bp(noise(.7), 400, 1800) * np.exp(-((t - .10) / .07) ** 2) * .5
def thud(g=1.): t = tt(.4); return g * (np.sin(2 * np.pi * (70 * t + 5 * (1 - np.exp(-t * 40)))) * np.exp(-t * 14) + .3 * bp(noise(.4), 200, 1500) * np.exp(-t * 40))
def cloth(d=.4): t = tt(d); return bp(noise(d), 300, 2400) * np.sin(np.pi * t / d) ** 2 * .6
def pop(): t = tt(.12); return np.sin(2 * np.pi * np.cumsum(300 + 900 * np.exp(-t * 45)) / SR) * np.exp(-t * 34)
def printer(): t = tt(.24); return bp(noise(.24), 1200, 6000) * (np.sin(2 * np.pi * 48 * t) > 0) * np.minimum(1, np.minimum(t * 60, (.24 - t) * 30)) * .8 + .3 * np.sin(2 * np.pi * 420 * t) * (np.sin(2 * np.pi * 48 * t) > 0) * np.minimum(1, (.24 - t) * 30)
def hum(d, f=50, g=1.): t = tt(d); return g * (np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * f * 2 * t + 1) + .22 * np.sin(2 * np.pi * f * 4 * t)) * np.minimum(1, np.minimum(t * 3, (d - t) * 3))
def waves(d, seed=0):
    t = tt(d); w = .45 + .55 * np.clip(np.sin(2 * np.pi * t / 5.6 + seed) * .8 + .35 * np.sin(2 * np.pi * t / 3.9 + 1.3 + seed), 0, 1.2) ** 1.6; r = np.random.default_rng(seed); s = [lp(r.normal(size=len(t)), 620) * 1.5 * w + bp(r.normal(size=len(t)), 900, 7000) * .30 * w ** 2.2 for _ in (0, 1)]; return np.stack(s) * np.minimum(1, np.minimum(t * 1.2, (d - t) * 1.5))
def blowout(): t = tt(.55); return bp(noise(.55), 500, 3500) * np.sin(np.pi * t / .55) ** .7 * np.exp(-t * 2)
def chew(): t = tt(.09); return bp(noise(.09), 250, 1300) * np.sin(np.pi * t / .09) ** 2


def walkers(put, sid, t0, p0, v, p1, L, f, g=.16, pan=(0, 0), rm='hall', until=1e9):
    """A step each time a foot lands on its way, as the picture walks it."""
    d = T['shots'][sid][1] - T['shots'][sid][0]; k0 = None
    for t in np.arange(0, d, 1 / 96):
        k = int(path(t, t0, p0, v, p1)[1] / (L / 2) + 1e-6)
        if k0 is not None and k > k0 and t < until: put(f(), at(sid, t), g * rng.uniform(.85, 1.1), pan[0] + (pan[1] - pan[0]) * t / d, rm)
        k0 = k


def effects(X):
    put = X.put; S = shoe_
    hall = ['open', 'bench', 'walk', 'booth', 'watch', 'flash', 'burst', 'same', 'window', 'counter', 'crt1', 'me', 'book', 'gone', 'tidies', 'terms', 'sign', 'again', 'crt2', 'blow', 'wish', 'read', 'nosign', 'flip', 'lean', 'card', 'back', 'door', 'ladder', 'vegas', 'sauna', 'church', 'sunday', 'cakein', 'mirror', 'glance', 'reads', 'slice', 'wish2', 'which', 'turn', 'oh', 'leave', 'eat', 'lisbon', 'cake', 'desk', 'sting']
    def runs(ids):
        o = []
        for s in T['order']:
            if s in ids: a, b = T['shots'][s]; (o.append([a, b]) if not o or o[-1][1] < a - .01 else o[-1].__setitem__(1, b))
        return o
    for a, b in runs(hall): d = b - a; put(np.stack([lp(noise(d), 300), lp(noise(d), 300)]) * np.minimum(1, np.minimum(tt(d) * 4, (d - tt(d)) * 4)), a, .010, rm='dry', wet=0); put(hum(d, 100, 1.), a, .0022, rm='dry', wet=0)
    for a, b in runs(['staff', 'lob', 'lamps', 'million', 'drawer', 'warm', 'pract', 'jacket', 'band']): d = b - a; put(lp(noise(d), 220) * np.minimum(1, np.minimum(tt(d) * 4, (d - tt(d)) * 4)), a, .012, rm='dry', wet=0); put(hum(d, 120), a, .0018, rm='dry', wet=0)
    # the lamp is taken out, while he practises
    b = at('bench'); down = L0('ready') - at('bench') - 1.9
    [put(squeak(.16, 1250 + 90 * i), b + .25 + .42 * i, .010, .45) for i in range(3)]; put(tink(), L1('prac1') + .3, .030, .45); [put(S(.6), b + down - 1.35 + .24 * i, .05, .45) for i in range(5)]; walkers(put, 'bench', down, (.9, -3.0), 1.25, (4.6, -1.6), .62, flap, .055, (.4, .8)); put(thud(.5), b + down + .2, .06, .4); put(paper_(.5, .6), L0('prac2') + .75, .05, .15); put(cloth(.5), L0('ready') + .45, .10); put(S(), L0('ready') + .9, .12)
    walkers(put, 'walk', -.8, (-1.2, 1.2), 1.35, (0, -3.35), .95, S, .17, (-.3, 0)); put(slide(.8), at('walk', 1.2), .16); put(slide(.75), L1('lovely') + .1, .20, 0, 'booth'); put(paper_(.2), at('watch', .8), .05, -.3)
    f = at('flash', .5); put(hum(1.05, 180, 1.) * np.linspace(.1, 1, int(1.05 * SR)) ** 2, f, .10); put(whoomp(), at('flash', 1.55), .52); put(tink(), at('flash', 2.05), .13, .25); put(tink() * .7, at('flash', 2.22), .10, .25)
    b = at('burst'); put(slide(.28), b + .02, .30); put(S(1.3), b + .52, .26); put(S(1.), b + .60, .2); put(cloth(.6), at('same', 1.0), .10); put(paper_(.18), L0('nosir') - .5, .03, -.35); [put(S(), at('window', .25 + .2 * i), .10) for i in range(2)]; walkers(put, 'counter', -.6, (2.0, -.9), 1.5, (3.95, .20), .9, S, .17, (.4, .1)); put(squeak(.6, 520), L0('youhave') + .6, .035, -.1); put(thud(.5), L0('youhave') + 1.2, .10, -.1)
    for s in ('crt1', 'crt2'): d = end(s) - at(s); put(hum(d, 100) + .35 * bp(noise(d), 6000, 9000), at(s), .014, rm='dry')
    b = at('book'); put(thud(1.1), b + .42, .32); [put(paper_(.26, .8 + .2 * (i % 2)), b + .75 + .22 * i, .12) for i in range(3)]; [put(paper_(.10, .5), b + 1.35 + i * (L0('receipt') - b - 1.8) / 9, .045) for i in range(9)]; put(thud(.5), L0('receipt') - .42, .15)
    # the company film: a projector, and what lamp two does
    a, z = T['shots']['how']; d = z - a; t = tt(d); put(bp(noise(d), 700, 4200) * (.35 + .65 * (np.sin(2 * np.pi * 12 * t) > .6)) * np.minimum(1, np.minimum(t * 5, (d - t) * 5)), a, .014, rm='dry'); k = L1('how4') + .35; [put(pop(), a + .15 + .05 * i, .10, rm='dry') for i in range(2)]; put(tone(1320, .4, 9), L0('how2') + .05, .10, rm='dry'); put(clink(2400, .4), L0('how3') + (L1('how3') - L0('how3')) * .42, .10, rm='dry'); put(pop(), L1('how3') - .72, .22, rm='dry')
    q = tt(.42); put(np.sin(2 * np.pi * np.cumsum(1500 * np.exp(-q * 4.5)) / SR) * np.sin(np.pi * q / .42) ** .5, k - .12, .16, rm='dry'); put(pop(), k + .25, .34, rm='dry'); put(tone(880, .5, 8), k + 1.0, .05, rm='dry'); put(thud(.7), L0('how1') + 2.0, .16, rm='dry')
    # the form
    put(thud(.4), L0('terms') + .5, .10); put(thud(.3), L0('terms') + 1.0, .07); put(paper_(.55), at('sign', .4), .16); put(clink(1500, .16, 40), at('sign', 1.32), .07); put(paper_(.4), L1('icould') - 1.45, .16); put(thud(.4), L1('icould') - 1.08, .10); put(blowout(), at('blow', 2.72), .085, rm='dry'); [put(paper_(.3, .8), at('read', x), .10, -.1) for x in (.5, 2.45, 4.3)]; [put(tone(1900, .05, 80) + .5 * tone(900, .05, 70), t, .022, .2) for t in np.arange(at('read', .3), at('read', 5.4), .5)]; put(paper_(.4), at('nosign', .25), .13); put(paper_(.45), L1('once') + .5, .12)
    # and now, for the first time, the flip-flops
    walkers(put, 'flip', .15, (4.35, 1.98), .95, (6.95, 1.55), .60, flap, .36, (.35, -.25)); put(cloth(.4), at('lean', .1), .09); walkers(put, 'card', -1.2, (8.1, 5.6), 1.0, (7.72, 6.95), .6, flap, .22, (-.3, -.3)); put(clink(1200, .1, 60), at('back', .2), .05, rm='dry'); put(paper_(.42), at('back', 1.12), .13, rm='dry'); walkers(put, 'door', -.3, (7.4, 6.4), .95, (8.72, 7.15), .6, flap, .22); put(squeak(.8, 330), at('door', 1.55), .05); put(slide(.7), at('door', 1.5), .08)
    [put(squeak(.12, 700), at('staff', .45), .008, -.4, 'staff')]; put(cloth(.35), L1('lamps') + .75, .16, 0, 'staff'); put(cloth(.35), L1('lamps') + .9, .10, -.4, 'staff')
    walkers(put, 'million', -.4, (2.6, -.6), 1.1, (2.02, -1.75), .6, flap, .24, (.4, .3), 'staff'); a = L0('million') - .75; put(bp(noise(.62), 160, 1400) * np.sin(np.pi * tt(.62) / .62) ** .7, a, .16, .25, 'staff'); [put(clink(rng.uniform(2300, 3900), .3, 26), a + .18 + .055 * i + rng.uniform(0, .03), .030, .25, 'staff') for i in range(11)]; [put(clink(rng.uniform(2300, 3900), .35, 22), at('drawer', x), .06, 0, 'staff') for x in (2.36, 2.42, 2.56, 2.7)]; put(cloth(.4), at('jacket', .45), .20, 0, 'staff'); [put(cloth(.12), at('jacket', 1.7 + .2 * i), .14, .3, 'staff') for i in range(4)]
    for t in np.arange(2.55, 3.75, math.pi / 7): put(thud(.35) + np.pad(clink(700, .1, 60) * .4, (0, int(.4 * SR) - int(.1 * SR))), at('jacket', t), .16, -.4, 'staff')
    [put(squeak(.14, 1100 + 100 * i), at('ladder', .3 + .4 * i), .030, .1) for i in range(5)]; put(tink(), at('ladder', 2.38), .11, .1)
    for s, i in (('vegas', 'arr2'), ('sauna', 'arr3'), ('church', 'arr4'), ('lisbon', 'arr6'), ('sting', 'arr7')): put(whoomp(), at(s), .22); put(slide(.28), L1(i) - .16, .22); put(S(1.1), L1(i) + .28, .16)
    # Sunday
    on = L0('arr5') - 1.1; put(hum(.5, 180) * np.linspace(.1, 1, int(.5 * SR)) ** 2, on - .5, .06, -.2); put(whoomp(), on, .30, -.2); [put(paper_(.07, .6), at('sunday', .7 + .16 * i), .025, -.1) for i in range(14)]
    b = at('cakein'); put(slide(.3), b + .02, .24); walkers(put, 'cakein', .45, (0, -4.5), 1.0, (0, -3.3), .7, S, .15); w = np.arange(.5, 2.3, .285); [put(squeak(.10, 260 + 30 * (i % 2)), b + t, .012 + .010 * i / 6) for i, t in enumerate(w)]; put(flump(), b + 2.36, .62); put(cloth(.3), at('mirror', .5), .07); put(cloth(.3), at('slice', L0('slice') - at('slice') + .3), .06); put(clink(1900, .25, 30), L1('slice') + 1.3, .03)
    mid = (L0('yes2') + L1('yes2')) / 2; [put(flap(), mid + (i * .31) / 1.35, .20, .8 - .15 * (i + 4)) for i in range(-4, 7) if at('which') < mid + i * .31 / 1.35 < end('which')]; [put(clink(620 + 40 * (i % 3), .18, 30), mid + i * .46, .018, .3 - .1 * i) for i in range(-2, 3)]
    walkers(put, 'leave', -.9, (-.6, -2.0), 1.35, (-9, 1.4), .92, S, .13, (-.2, -.5), until=2.15); [put(S(), at('leave', 4.35 + .34 * i), .12, -.55 - .05 * i) for i in range(3)]
    for t in (L1('good') - .5 + .45, L1('taller2') + .1 + .45, L0('taller2') - .2 + .45): [put(chew(), t + .45 + .21 * i, .035, .1 if i % 2 else -.1, 'dry') for i in range(6)]; put(clink(2700, .2, 34), t - .40, .025)
    put(waves(3.4, 4) * np.linspace(0, 1, int(3.4 * SR)) ** 1.5, L1('theSea') - .6, .060, rm='dry')                  # she hears it, for a moment
    b = at('cake'); put(paper_(.5), b + .15, .16); put(clink(1500, .3, 26), b + 1.5, .10); put(flump() * .5, b + 1.5, .08); walkers(put, 'cake', L1('cake') - b - 1.2, (-3.2, -2.6), 1.05, (3.4, .10), .8, S, .11, (-.5, .1)); [put(paper_(.09, .7), at('desk', 3.9 + .17 * i), .03) for i in range(8)]
    # the sea, the ferry, the Moon
    a, z = at('sand'), end('sea'); d = z - a + 1.2; put(waves(d, 2), a - .5, .15, rm='dry'); [put(bp(noise(.22), 200, 1600) * np.sin(np.pi * tt(.22) / .22) ** 2, a + .45 + .5 * i, .05, .1, 'dry') for i in range(6)]; [put(lp(noise(.5), 900) * np.exp(-tt(.5) * 9) * np.minimum(tt(.5) * 40, 1), at('sea', x), .10, 0, 'dry') for x in (.8, 2.1)]
    d = end('ferry') - at('ferry'); put(hum(d, 58) + .8 * lp(noise(d), 180) + .10 * hum(d, 174), at('ferry'), .030, rm='dry'); [put(tone(1400, .08, 50), at('ferry', x), .012, .4) for x in (1.2, 3.2, 5.2)]
    d = at('dock', 1.15) - at('dock'); put(hum(end('iknow') - at('dock'), 58) + .5 * lp(noise(end('iknow') - at('dock')), 180), at('dock'), .012, rm='dry'); put(slide(1.15), at('dock', 1.13), .26, 0, 'moon'); put(bp(noise(.9), 1200, 7000) * np.exp(-tt(.9) * 4), at('dock', 1.12), .06, 0, 'moon'); put(cloth(.35), at('hug', .62), .14, -.3, 'moon'); put(cloth(.4), at('hug', 3.5), .20, .2, 'moon'); put(thud(.4) + .0, at('hug', 5.6), .10, .3, 'moon'); put(paper_(.25), at('hug', 5.72), .10, .15, 'moon')
    for i, t in enumerate(cards.TICKS): put(printer(), at('credits', t), .13 if cards.LINES[i][0][0] != '-' else .08, 0, 'dry')
    put(clink(1050, .5, 14), at('credits', cards.TICKS[-1] + .75), .06, 0, 'dry'); put(cloth(.4), L0('evening2') - .7, .05); [put(thud(.3) + np.pad(clink(700, .1, 60) * .5, (0, int(.4 * SR) - int(.1 * SR))), L1('evening2') + x, .13, p) for x, p in ((.6, -.2), (.95, .2), (1.15, -.2), (1.45, .2))]


# ---------- voices ----------
PLACE = {**{s: 'staff' for s in ('staff', 'lob', 'lamps', 'million', 'drawer', 'warm', 'pract', 'jacket', 'band')}, **{s: 'moon' for s in ('dock', 'iknow', 'hug')}, 'how': 'film', 'sand': 'sea', 'sea': 'sea'}
PAN = dict(maud=-.10, otis=.06, otis2=.12, booth=0., mina=0., lobster=-.05, staff=-.15)
GAIN = {'prac1': -2, 'prac2': 2.5, 'prac3': -3, 'birthd': 2, 'whoami': -1.5, 'wish': -2.5, 'wish2': -2.5, 'warm': -2, 'whyme': -2, 'pract': -1, 'oh': -1, 'iknow': -1, 'evening': -1, 'pa': -3, 'ready': -2}


def voices(X):
    for i, (a, b, s) in T['lines'].items():
        f = B / f'voice/{i}.wav'
        if not f.exists(): continue
        x, sr = sf.read(f); w = BY[i]['who']; rm = PLACE.get(s, 'hall'); g = .9 * 10 ** (GAIN.get(i, 0) / 20); x = hp(x, 70); wet = None
        if rm == 'film': x = np.tanh(bp(x, 260, 5200) * 2.2) / 1.7; rm = 'dry'; g *= .95
        elif w == 'booth': x = np.tanh(bp(x, 240, 7500) * 1.6) / 1.4; wet = .5 if i in ('pa', 'ready') else .34
        elif s == 'booth': rm = 'booth'
        if w == 'lobster': x = x + .35 * lp(x, 160)
        X.put(x, a, g, PAN.get(w, 0.), rm, wet)


def rms(x): return float(np.sqrt((x ** 2).mean() + 1e-12))
def level(x, win=.03): h = int(.01 * SR); e = (x ** 2).mean(0)[:N // h * h].reshape(-1, h).mean(1); k = np.ones(max(int(win / .01), 1)); return np.sqrt(np.convolve(e, k / k.sum(), 'same') + 1e-12), h


def wetter(y, rm, k): return y * (1 - k * .4) + k * np.stack([fftconvolve(y[c], ROOMS[rm][c])[:N] for c in (0, 1)])


def job(n):
    """One stem. Each runs in a process of its own."""
    if n == 'voice': X = Bus(); voices(X); y = X.out()
    elif n == 'sounds': X = Bus(); effects(X); y = X.out()
    else:
        y = compose()[('tin', 'film', 'band', 'solo', 'bell').index(n)].play().astype('f8')
        if n == 'tin': t = y.mean(0); t = np.tanh(bp(t, 330, 3700, 2) * 5) / 5; w = np.stack([fftconvolve(t, ROOMS['hall'][c])[:N] for c in (0, 1)]); y = np.stack([t, t]) * .60 + w * .42
        elif n == 'film': f = np.tanh(bp(y.mean(0), 220, 4600) * 4) / 4; y = np.stack([f, f])
        else: y = wetter(y, dict(band='staff', solo='big', bell='hall')[n], dict(band=.30, solo=.34, bell=.5)[n])
        e, _ = level(y, .4); k = np.percentile(e[e > e.max() * .08], 70); y = y * dict(tin=.050, film=.062, band=.080, solo=.060, bell=.050)[n] / k
    np.save(B / f'stem-{n}.npy', y.astype('f4')); return n


def main():
    import pyloudnorm
    from concurrent.futures import ProcessPoolExecutor
    J = ('solo', 'band', 'tin', 'sounds', 'voice', 'film', 'bell')
    todo = [n for n in J if not sys.argv[1:] or n in sys.argv[1:] or not (B / f'stem-{n}.npy').exists()]          # python score.py voice sounds: only these again
    with ProcessPoolExecutor(min(5, len(todo))) as ex: list(ex.map(job, todo))
    S = {n: np.load(B / f'stem-{n}.npy').astype('f8') for n in J}; v, x = S['voice'], S['sounds']; m = sum(S[n] for n in ('tin', 'film', 'band', 'solo', 'bell'))
    # the music leaves room for whoever is speaking
    e, h = level(v, .12); tl = np.arange(N) / h; d = np.clip(e / .035, 0, 1); k = np.exp(-np.arange(60) / 14.); k /= k.sum(); d = np.maximum(np.convolve(d, k)[:len(d)], np.convolve(d[::-1], np.ones(8) / 8)[:len(d)][::-1] * .8); duck = np.interp(tl, np.arange(len(d)), 1 - .52 * np.clip(d, 0, 1)); m *= duck; x *= np.interp(tl, np.arange(len(d)), 1 - .18 * np.clip(d, 0, 1))
    y = v + m + x; n = int(round(T['dur'] * FPS)) * SR // FPS; y = hp(y, 28)[:, :n]; q = np.arange(n) / SR; y *= np.clip((T['dur'] - q) / .03, 0, 1); M = pyloudnorm.Meter(SR); y *= 10 ** ((-16 - M.integrated_loudness(y.T)) / 20)
    for _ in range(2):          # a gentle limiter, looking ahead
        up = np.abs(resample_poly(y, 4, 1, axis=1)).max(0)[:n * 4].reshape(-1, 4).max(1); g = np.minimum(1, .80 / np.maximum(up, 1e-9)); w = int(.004 * SR); from_ = np.lib.stride_tricks.sliding_window_view(np.pad(g, (w, w), constant_values=1), 2 * w + 1).min(1); k = np.hanning(2 * w + 1); g = np.convolve(np.pad(from_, (w, w), mode='edge'), k / k.sum(), 'valid'); y *= g; y *= 10 ** ((-16 - M.integrated_loudness(y.T)) / 20)
    sf.write(B / 'mix.wav', y.T, SR, 'PCM_24'); sf.write(B / 'stem-voice.wav', v[:, :n].T, SR, 'PCM_16'); sf.write(B / 'stem-music.wav', m[:, :n].T, SR, 'PCM_16'); sf.write(B / 'stem-sounds.wav', x[:, :n].T, SR, 'PCM_16')
    print(f'mix {M.integrated_loudness(y.T):.1f} LUFS, peak {20 * np.log10(np.abs(y).max()):.1f} dB'); 
    for i in T['order']: a, z = (int(q * SR) for q in T['shots'][i]); print(f'{i:9} voice {20 * np.log10(rms(v[:, a:z])):6.1f}  music {20 * np.log10(rms(m[:, a:z])):6.1f}  sounds {20 * np.log10(rms(x[:, a:z])):6.1f}')


if __name__ == '__main__': main()
