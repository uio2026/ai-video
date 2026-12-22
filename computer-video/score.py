"""The sound: original electronic music, the noises of the machine, and the mix. python score.py writes build/mix.wav.

Everything is synthesized here from sines and noise. The idiot has a little tune that it can play with one finger. The music is
built the way the computer is: first a switch, which knows two notes; gates give it a rhythm, the adder a bass, memory an echo,
the clock its drums, the processor an arpeggio, and people the melody on top. At the very end somebody says stop, and it stops.
"""
import math, pathlib, re, subprocess
from functools import lru_cache
import numpy as np, soundfile as sf
from scipy.ndimage import maximum_filter1d, uniform_filter1d
from scipy.signal import butter, fftconvolve, sosfilt, sosfiltfilt
import city as M
HERE = pathlib.Path(__file__).parent; SR = 48000; rng = np.random.default_rng(52)
N = {k: i for i, k in enumerate(('C', 'C#', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'Ab', 'A', 'Bb', 'B'))} | {'Db': 1, 'D#': 3, 'Gb': 6, 'G#': 8, 'A#': 10}
def midi(s): m = re.match(r'([A-G][b#]?)(\d)', s); return N[m[1]] + 12 * int(m[2]) + 12
CH = {'': (0, 4, 7), 'M7': (0, 4, 7, 11), '7': (0, 4, 7, 10), 'm7': (0, 3, 7, 10), 'm': (0, 3, 7), '5': (0, 7, 12), '9': (0, 4, 7, 14)}
def chord(s): m = re.match(r'([A-G][b#]?)(.*)', s); return N[m[1]], CH[m[2]]
def tt(d): return np.arange(int(d * SR)) / SR
EV, DR = [], []                                          # notes (time, voice, key, loudness, length); drums (time, which, loudness)
def note(t, ins, k, v, d): EV.append((t, ins, midi(k) if isinstance(k, str) else int(k), v, d))


# ---- the voices, each a sum of sines
def ends(t, d, a=.004, r=.05): return np.minimum(1, t / a) * np.clip((d + r - t) / r, 0, 1)
def tones(f, t, parts): return sum(a * np.sin(2 * np.pi * f * k * t) * (np.exp(-t * q) if q else 1) for k, a, q in parts if f * k < 15000)
def v_blip(f, d): t = tt(min(d, .5) + .1); return tones(f, t, [(k, .8 / k, 7 + 3 * k) for k in (1, 3, 5, 7)]) * ends(t, d)
def v_pluck(f, d): t = tt(min(1.2, d + .5)); return tones(f, t, [(k, .9 / k, 3.5 + 1.9 * k) for k in range(1, 14)]) * ends(t, d + .4, .002)
def v_bass(f, d): t = tt(d + .08); return tones(f, t, [(k, 1.2 / k, .8 + .9 * k) for k in range(1, 12)]) * ends(t, d, .006)
def v_lead(f, d): t = tt(d + .1); p = f * t + .0035 * f * np.sin(2 * np.pi * 5.2 * t) * np.clip(t / .25 - .6, 0, 1) / 5.2; return sum(a * np.sin(2 * np.pi * k * p) for k, a in ((1, .8), (2, .16), (3, .26), (5, .10), (7, .04))) * ends(t, d, .012, .09) * (.6 + .4 * np.exp(-t * 3))
def v_pad(f, d): t = tt(d + .9); return sum(tones(f * w, t + p, [(k, .24 / k ** 1.4, 0) for k in range(1, 7)]) for w, p in ((.9965, .1), (1., .37), (1.0038, .71))) * ends(t, d, min(.5, d * .3), .85)
def v_bell(f, d): t = tt(1.8); return np.sin(2 * np.pi * f * t + 1.6 * np.exp(-t * 5) * np.sin(2 * np.pi * f * 3.5 * t)) * np.exp(-t * 2.6) * .7
def v_box(f, d): t = tt(1.6); return tones(f * 2, t, [(1, .6, 3.2), (2.98, .22, 6), (5.4, .10, 11)]) * np.minimum(1, t / .002)
def v_keys(f, d): t = tt(d + .3); return np.sin(2 * np.pi * f * t + (1.1 * np.exp(-t * 4) + .15) * np.sin(2 * np.pi * f * t)) * np.exp(-t * 1.3) * ends(t, d, .004, .25) * .7
#           loudness, pan, echo, room
VOICE = dict(blip=(.30, -.25, .30), pluck=(.34, .35, .32), bass=(.50, 0, 0), lead=(.30, .12, .18), pad=(.26, -.1, .0), bell=(.22, .45, .3), box=(.34, -.2, .25), keys=(.32, -.35, .15))
@lru_cache(3000)
def sound(ins, k, d): return globals()['v_' + ins](440 * 2 ** ((k - 69) / 12), d).astype('f4')
def kick(): t = tt(.34); return 1.1 * np.sin(2 * np.pi * (47 * t + 9 * (1 - np.exp(-t * 34)))) * np.exp(-t * 11)
def snare(): t = tt(.22); return .7 * hiss(.22, 900, 7500) * np.exp(-t * 24) + .35 * np.sin(2 * np.pi * 185 * t) * np.exp(-t * 28)
def hat(): t = tt(.07); return .5 * hiss(.07, 6500, 14000) * np.exp(-t * 75)
def rim(): t = tt(.06); return .6 * np.sin(2 * np.pi * 1650 * t) * np.exp(-t * 85) + .3 * hiss(.06, 1500, 6000) * np.exp(-t * 120)

# The number after the last dot is the length in beats: C5 is one beat, C5.5 a half. Four beats to a bar.
TUNE = 'G4.5 G4.5 G4.5 C5.5 E5 C5|D5.5 D5.5 D5.5 F5.5 E5.2|G5.5 G5.5 E5.5 C5.5 A4 D5|C5.5 B4.5 A4.5 B4.5 G4.2|G4.5 G4.5 G4.5 C5.5 E5 C5|D5.5 D5.5 D5.5 F5.5 A5.2|G5.5 F5.5 E5.5 D5.5 E5.5 C5.5 D5|C5.3 r'
CS = 'C G7 Am7 G C Dm G7 C'.split(); SAD = TUNE.replace('E5', 'Eb5').replace('A4', 'Ab4').replace('A5', 'Ab5').replace('B4', 'Bb4'); SAD_C = 'Cm Gm Ab Gm Cm Fm Gm Cm'.split()
def melody(s, t0, beat, ins, v, tr=0, t1=1e9, leg=.8):
    b = 0.
    for tok in s.replace('|', ' ').split():
        m = re.match(r'(r|[A-G][b#]?\d)(?:\.(.+))?$', tok); d = 1. if not m[2] else .5 if m[2] == '5' else float(m[2]); t = t0 + b * beat
        if m[1] != 'r' and t < t1 - .06: note(t, ins, midi(m[1]) + tr, v * (1.12 if b % 4 == 0 else 1), min(d * beat * leg, max(.06, t1 - t)))
        b += d
    return b
def comp(cs, t0, t1, beat, use, v, tr=0):
    """The band under the tune. use names who plays: two (a switch), gate, bass, arp, pad, kit, half."""
    n = int((t1 - t0) / beat + .02)
    for i in range(n):
        t = t0 + i * beat; bar, b = divmod(i, 4); root, q_ = chord(cs[bar % len(cs)]); lo = 28 + (root + tr - 4) % 12; hi = sorted((lambda k: k + 12 * (k < 55))(48 + (root + tr + x) % 12) for x in q_)
        if 'two' in use: note(t, 'blip', lo + 24 + 7 * (b % 2), v * .8, beat * .3)
        if 'gate' in use:
            for q, x in ((0, b != 3), (.5, b in (1, 3)), (.75, b == 2)):
                if x: note(t + q * beat, 'blip', hi[(b + bar) % len(hi)], v * .8, beat * .2)
        if 'bass' in use: note(t, 'bass', lo + 12 * (lo < 31) + (0, 0, 7, 0)[b], v, beat * .55); (note(t + beat / 2, 'bass', lo + 12 * (lo < 31) + 12, v * .7, beat * .3) if b in (1, 3) else None)
        if 'arp' in use: [note(t + q * beat / 4, 'pluck', (hi + [hi[0] + 12, hi[1] + 12])[(4 * b + q) * 3 % (len(hi) + 2)], v * (.62 if q else .8), beat * .2) for q in range(4)]
        if 'pad' in use and b == 0: [note(t, 'pad', h, v * .8, min(beat * 4, t1 - t)) for h in hi[:4]]
        if 'kit' in use:
            if b % 2 == 0: DR.append((t, 'kick', v))
            else: DR.append((t, 'snare', v * .75))
            DR.extend((t + q * beat, 'hat', v * (.35 if q else .22)) for q in (0, .5)); (DR.append((t + beat * .75, 'kick', v * .6)) if b == 2 and bar % 2 else None)
        if 'half' in use: DR.append((t, 'rim', v * .5)) if b % 2 else (DR.append((t, 'kick', v * .7)) if b == 0 else None)
def tune(t0, t1, beat, use, lead, v, tr=0, s=TUNE, cs=CS, low=.62):
    """Play the tune round and round until t1, at a tempo near the one asked for that ends on a bar line."""
    if t1 - t0 < 1.5: return
    b = (t1 - t0) / max(4, 4 * round((t1 - t0) / beat / 4)); t = t0
    while t < t1 - .3:
        for ins, oc, g in lead: melody(s, t, b, ins, v * g, tr + 12 * oc, t1)
        t += 32 * b
    comp(cs, t0, t1, b, use, v * low, tr)
def hold(ks, t, d, ins, v): [note(t, ins, k, v, d) for k in ks.split()]
def run(ks, t, dt, ins, v, d=.2): [note(t + dt * i, ins, k, v, d) for i, k in enumerate(ks.split())]
def clock(): S = {s.id: s for s in M.shots()}; return S, lambda i, w, n=0: S[i].start + S[i].cue(w, n), lambda i, k, e=0: S[i].start + S[i].line(k)[e], lambda i, k, j: S[i].start + S[i].cap(k, j), lambda i: S[i].start, lambda i: S[i].end


def compose():
    S, C, L, K, st, en = clock(); Q, J = 60 / 104, 60 / 124
    m = L('click', 3, 1) + .15; tune(L('click', 1) - .1, L('click', 2) - .5, Q, ('gate', 'half'), (), .8); hold('C3 G3 D4', L('click', 1) - .1, 7.6, 'pad', .5); tune(L('click', 2) - .3, L('click', 3) - .1, J, ('two',), (('blip', 0, 1.),), .95); melody('G4.5 G4.5 G4.5 C5.5 E5 C5|D5.5 D5.5 D5.5 F5.5 E5.2', L('click', 3), 3.6 / 8, 'blip', .6); run('C5 D5 E5 F5 G5 A5 B5 C6', m, .06, 'pluck', .8); run('C6 B5 A5 G5 F5 E5 D5 C5', m + 1., .055, 'pluck', .8); hold('F3 A3 D4 F#4', L('click', 4) - .2, 1.4, 'keys', .8)
    tune(K('click', 5, 1) - .4, en('click') - .2, Q, ('gate', 'pad'), (('box', 0, .8),), .8)
    t = st('title'); b = 5.2 / 12; melody('G4.5 G4.5 G4.5 C5.5 E5 C5|D5.5 D5.5 D5.5 F5.5 A5.2|G5.5 F5.5 E5.5 D5.5 C5.2', t + .1, b, 'lead', 1.); melody('G4.5 G4.5 G4.5 C5.5 E5 C5|D5.5 D5.5 D5.5 F5.5 A5.2|G5.5 F5.5 E5.5 D5.5 C5.2', t + .1, b, 'pluck', .8, 12); comp('C Dm G7'.split(), t + .1, t + 5.3, b, ('bass', 'kit', 'arp', 'pad'), .8)
    # the dive: everything the film will earn later is taken away, voice by voice
    a, b_, c = st('dive') + .2, L('dive', 2) - .4, L('dive', 3) - .7; tune(a, b_, Q, ('arp', 'pad', 'half'), (), .8, -3); tune(b_, c, Q * 1.15, ('pad', 'gate'), (('box', 0, .7),), .7, -3); run('A5 G5 E5 D5 C5 A4 G4 E4 D4 C4 A3 G3 E3 D3 C3 A2', c - .5, .12, 'pluck', .7); hold('A2 E3 B3', c, 4.4, 'pad', .7)
    # one switch: two notes
    s0 = st('switch'); hold('A2 E3', s0, L('switch', 3) - s0 - .4, 'pad', .6); [note(s0 + 1.1 * i, 'blip', 57 + 7 * (i % 2), .55, .18) for i in range(int((L('switch', 2) - s0) / 1.1))]; note(K('switch', 2, 1) - .1, 'bell', 'E5', .9, 1); note(K('switch', 2, 3) - .1, 'bell', 'A4', .9, 1); a = L('switch', 3); hold('F2 C3 A3 E4', a, L('switch', 4) - a - .3, 'pad', .7); run('A5 E6 C6 G6 B5 E6', C('switch', 'wrong') - .7, .1, 'bell', .4); w = C('switch', 'press') - .35; hold('A2 E3', L('switch', 4), w - L('switch', 4), 'pad', .5); [note(w + .32 * i, 'blip', k, .95, .25) for i, k in enumerate((57, 60, 64, 67, 69, 72, 76, 79))]; hold('A2 E3 C4 G4', w + .3, 2.8, 'pad', .7)
    # gates: a rhythm
    a, d = st('gate') + .2, L('gate', 3) - .4; tune(a, L('gate', 1) - .2, Q, ('two',), (), .9, -3); tune(L('gate', 1) - .2, d, Q, ('gate', 'two', 'half'), (), .95, -3); tune(d + .1, en('gate') - .1, Q, ('gate', 'half', 'pad'), (('keys', 0, .8),), .85, -3)
    # the adder: a bass
    a, c, d = st('add') + .1, L('add', 2) - .3, L('add', 3) - .3; tune(a, c, Q, ('gate', 'bass'), (), .9); tune(c, K('add', 2, 1) + .2, J, ('bass', 'gate', 'half'), (('blip', 0, .9),), .85); [note(K('add', 2, 1) + .3 + .155 * i, 'pluck', k, .9, .2) for i, k in enumerate((60, 62, 64, 65, 67, 69, 71, 72))]; hold('C3 G3 E4 C5', K('add', 2, 2) + .1, 1.2, 'keys', .9); tune(d + .2, en('add') - .1, Q, ('bass', 'gate'), (('box', 0, .8),), .85)
    # memory: the same two bars, again and again, until somebody pulls the plug
    a, c, x = st('memory') + .2, L('memory', 3) - .3, C('memory', 'trips') + .15; tune(a, c, Q, ('bass', 'gate'), (), .8, 2); q = (c - a) / 24 if c > a else .5; [melody('E5.5 G5.5 E5.5 C5.5 r.2', a + i * 4 * q, q, ('blip', 'keys')[i % 2], .8, 2) for i in range(6)]; tune(c + .1, x, J, ('bass', 'gate', 'half'), (('blip', 0, .7),), .85, 2); hold('D2 A2', x + .5, en('memory') - x - .8, 'pad', .6); melody('G4.5 G4.5 G4.5 C5.5 Eb5', L('memory', 4, 1) - 1.3, .42, 'box', .7, 2)
    # the clock: drums
    a, k = st('clock') + .1, C('clock', 'tick') - .1; [note(a + (k - a) * i / 34, ('blip', 'pluck')[i % 2], int(rng.choice((55, 58, 60, 61, 64, 66, 69, 71, 73))), .55, .12) for i in range(34)]; comp(['C5'], k, L('clock', 2) - .2, .5, ('kit', 'two'), .85); tune(L('clock', 2) - .2, K('clock', 2, 1) - .3, J, ('kit', 'bass', 'gate'), (('pluck', 0, .9),), .9); hold('C3 G3 E4 B4', K('clock', 2, 1) - .2, en('clock') - K('clock', 2, 1), 'pad', .8); [note(K('clock', 2, 1) + .2 + 1.9 * i, 'bell', 'G5', .5, 1) for i in range(4)]
    # the processor: an arpeggio that never gets bored
    a, r, e = st('cpu') + .1, L('cpu', 3), K('cpu', 3, 2) - .1; tune(a, L('cpu', 2) - .2, J, ('bass', 'half', 'arp'), (('blip', 0, .8),), .85); tune(L('cpu', 2) - .1, r - .2, J, ('bass', 'half', 'gate'), (), .85); tune(r, e, J * .92, ('kit', 'bass', 'arp'), (('blip', 0, .9), ('pluck', 1, .5)), .9); hold('C3 G3 C4 E4 G4 C5', e, 1.6, 'keys', .9); note(e, 'bell', 'C6', .9, 1)
    # the rocket: in the minor, and then hardly anything
    a, u, g, d = st('exact') + .2, L('exact', 1), L('exact', 2), L('exact', 3) - .4; tune(a, u - .3, Q, ('two', 'gate'), (('blip', 0, .8),), .8); tune(u - .2, K('exact', 1, 2) - .3, Q, ('bass', 'pad', 'half'), (), .85, s=SAD, cs=SAD_C); f = K('exact', 1, 2) - .3; [note(f + .24 * i, 'pluck', 48 + i % 12 + 2 * (i // 6), .5 + .012 * i, .18) for i in range(int((g - .3 - f) / .24))]; hold('C2 Gb2 C3 Eb3', g - .2, d - g, 'pad', .9); [note(g + .5 * i, 'bass', 36, .6, .2) for i in range(int((d - g) / .5))]; hold('C2 G2 Eb3', d + .3, en('exact') - d - .5, 'pad', .7); melody(SAD.split('|')[0], d + 3.4, .85, 'keys', .45)
    # the tower: a voice for every floor
    q = L('layers', 1); T = [q, C('layers', 'gates') - .1, K('layers', 1, 1) - .1, K('layers', 1, 2) - .1, K('layers', 1, 3) - .1]; ends_ = T[1:] + [L('layers', 2) - .2]; tune(st('layers') + .2, q - .3, Q, ('two',), (), .85)
    use, bt, t = ['two'], J, q - .2
    for i, (z, add) in enumerate(zip(ends_, ('two', 'gate', 'bass', 'kit', 'arp'))): use.append(add); comp(CS, t, z, (z - t) / max(1, round((z - t) / bt)), tuple(use), .8); hold(('C5 E5', 'D5 G5', 'E5 A5', 'F5 B5', 'G5 C6')[i], t, .3, 'keys', .7); t = z
    tune(L('layers', 2) - .2, K('layers', 3, 0) - .2, J, ('bass', 'kit', 'arp', 'gate'), (('lead', 0, .8),), .85); a = K('layers', 3, 0) - .1; run('G5 E5 C5 G4 E4 C4', a, .1, 'pluck', .7); hold('C3 G3 E4', a + .7, en('layers') - a - .9, 'pad', .7); note(C('layers', 'never') - .1, 'box', 'C5', .7, 1)
    # one waiter, fifty tables: every beat belongs to somebody else
    a, z = L('many', 1) - .2, en('many') - .1; tune(st('many') + .2, a - .1, Q, ('bass', 'half'), (('keys', 0, .8),), .85, 5); B = (z - a) / 32; toks = [t_ for t_ in TUNE.replace('|', ' ').split()]; comp(CS, a, z, B, ('bass', 'kit'), .7, 5); b = 0.
    for tk in toks:
        mm = re.match(r'(r|[A-G][b#]?\d)(?:\.(.+))?$', tk); d = 1. if not mm[2] else .5 if mm[2] == '5' else float(mm[2]); ins = ('blip', 'pluck', 'box', 'keys', 'lead', 'bell')[int(b) % 6]
        if mm[1] != 'r': note(a + b * B, ins, midi(mm[1]) + 5 - 12 * (ins in ('box',)), .85, d * B * .7)
        b += d
    # again, slowly, with everything we have
    s0, c2 = st('again'), L('again', 2) - .3; hold('A2 E3 B3', s0 + .2, L('again', 1) - s0 - .1, 'pad', .7); [note(s0 + .5 + 1.2 * i, 'blip', 57 + 7 * (i % 2), .5, .3) for i in range(3)]; tune(L('again', 1), c2 - .1, Q, ('two', 'gate', 'bass'), (), .85); hold('C3 Gb3 C4', c2 + .3, .8, 'keys', .9); tune(c2 + 1.2, L('again', 3) - .3, Q, ('two',), (('box', 0, .7),), .8); tune(L('again', 3) - .2, L('again', 4), J, ('bass', 'half', 'gate', 'arp'), (('blip', 0, .8),), .85); tune(L('again', 4), L('again', 5) - .4, J * .95, ('bass', 'kit', 'arp', 'pad'), (('lead', 0, .9), ('pluck', 1, .5)), .95); z = L('again', 5) - .3; hold('C3 G3 C4 E4 G4', z, 3.4, 'pad', .9); hold('C4 E4 G4 C5', z, 1.5, 'keys', .8); melody('G4.5 G4.5 G4.5 C5.5 E5', L('again', 5, 1) - .1, .24, 'box', .7)
    # is it clever? brass wheels, a net, a question, a brain
    a, c1, c2, c3 = st('clever'), L('clever', 1) - .4, L('clever', 2) - .4, L('clever', 3) - .5; tune(a + .2, c1, Q * 1.15, (), (('box', 0, 1.),), .85, -5); comp(CS, a + .2, c1, Q * 1.15 * .5, ('gate',), .4, -5); tune(c1 + .1, c2, J, ('arp', 'pad'), (), .8, -3); hold('F2 C3 A3 E4', c2 + .1, c3 - c2 - .2, 'pad', .8); melody('G4.5 G4.5 G4.5 C5.5 E5 D5.2', c2 + .5, .5, 'keys', .7); [note(c3 + .2 + .19 * i, ('bell', 'pluck')[i % 3 > 0], int(rng.choice((57, 60, 64, 67, 69, 72, 76, 79, 81))), .35 + .3 * rng.random(), .2) for i in range(int((en('clever') - c3 - .5) / .19))]; hold('A2 E3 C4 G4', c3 + .1, en('clever') - c3 - .4, 'pad', .8)
    # it is still waiting
    a, g = st('end'), L('end', 2, 1) + .5; melody('G4 G4 G4 C5|E5.2 r.2', a + .4, .72, 'blip', .5); melody('G4 G4 G4 C5|Eb5.2 r.2', L('end', 1) + .4, .72, 'blip', .5); hold('C3 G3', a + .2, g - a - .3, 'pad', .45); run('C5 D5 E5 F5 G5 A5 B5 C6 D6 E6', g, .06, 'pluck', .8); [run('E6 D6 C6 B5 A5 G5 F5 E5 D5 C5 B4 A4', x, .075, 'pluck', .8) for x in (L('end', 3) - .5, L('end', 3, 1) + .55)]
    a, z = st('credit') + .05, L('credit', 1) + .15; tune(a, z, J * .97, ('bass', 'kit', 'arp', 'pad', 'gate'), (('lead', 0, 1.), ('pluck', 1, .6), ('box', 0, .5)), 1.); compose.stop = z


def play(total):
    n = int((total + 3) * SR); dry, wet = np.zeros((n, 2), 'f4'), np.zeros((n, 2), 'f4'); z = int(compose.stop * SR)
    for t, ins, k, v, d in EV:
        x = sound(ins, k, round(d, 2)); g, pan, e = VOICE[ins]; i = int(t * SR); m = min(len(x), n - i); a = (pan + 1) * math.pi / 4
        if m > 0 and i >= 0: y = (g * v * x[:m, None]) * np.array([math.cos(a), math.sin(a)], 'f4'); dry[i:i + m] += y; wet[i:i + m] += e * y
    D = dict(kick=(kick(), .52, 0), snare=(snare(), .30, .05), hat=(hat(), .30, .3), rim=(rim(), .24, -.3))
    for t, w, v in DR: x, g, pan = D[w]; i = int(t * SR); a = (pan + 1) * math.pi / 4; dry[i:i + len(x)] += (g * v * x[:, None] * np.array([math.cos(a), math.sin(a)])).astype('f4')
    e, h = np.zeros_like(wet), int(.29 * SR); q = wet
    for _ in range(5): q = np.concatenate([np.zeros((h, 2), 'f4'), q[:-h, ::-1] * .55]); e += q            # an echo that jumps from side to side
    y = dry + e; y[z:] = 0; return y

# ---- effects, all made here
def band(x, a, b): return sosfilt(butter(2, (a, b), 'band', fs=SR, output='sos'), x)
def hiss(d, a, b): return band(rng.normal(size=int(d * SR)), a, b)
def sine(f, t): return np.sin(2 * np.pi * f * t)
def env(d, a=.3, b=.3): t = tt(d); return np.clip(t / a, 0, 1) * np.clip((d - t) / b, 0, 1)
def tick(f=2200): t = tt(.05); return hiss(.05, 1200, 7000) * np.exp(-t * 130) + .4 * sine(f, t) * np.exp(-t * 120)
def click(up=0): t = tt(.12); return 1.3 * hiss(.12, 700, 6000) * np.exp(-t * 90) + .6 * sine(340 + 190 * up, t) * np.exp(-t * 60)
def relay(): t = tt(.1); return hiss(.1, 900, 5200) * np.exp(-t * 95) + .7 * sine(760, t) * np.exp(-t * 70) + .3 * sine(1930, t) * np.exp(-t * 80)
def thunk(): t = tt(.4); return 1.2 * np.sin(2 * np.pi * (58 * t + 10 * (1 - np.exp(-t * 45)))) * np.exp(-t * 13) + .6 * hiss(.4, 250, 2200) * np.exp(-t * 45)
def steps(d, r=17.): x = np.zeros(int((d + .1) * SR)); [x.__setitem__(slice(i, i + len(p)), x[i:i + len(p)] + p) for j in range(int(d * r)) for i in (int(j / r * SR),) for u in (tt(.035),) for p in ((sine(520 + 170 * (j % 2), u) * np.exp(-u * 110) + .4 * hiss(.035, 900, 5000) * np.exp(-u * 160)),)]; return x
def zip_(d=.5, up=1): t = tt(d); f = 300 * 2 ** (3.2 * (t / d if up else 1 - t / d)); return .5 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / d) ** 2 + .6 * hiss(d, 700, 6000) * np.sin(np.pi * t / d) ** 2
def clink(f=2600): t = tt(.5); return sum(a * sine(f * m, t) * np.exp(-t * q) for a, m, q in ((.5, 1, 12), (.3, 1.73, 17), (.2, 2.6, 24)))
def plip(f=900): t = tt(.14); return np.sin(2 * np.pi * (f * t + f * 1.5 * t * t)) * np.exp(-t * 32) * np.minimum(1, t * 400)
def air(d, a=250, b=2200): t = tt(d); return hiss(d, a, b) * np.sin(np.pi * t / d) ** 2
def fall(d=1.3, a=900): t = tt(d); return .7 * np.sin(2 * np.pi * np.cumsum(a * np.exp(-t * 3.4) + 28) / SR) * np.exp(-t * 1.6) + .3 * hiss(d, 60, 500) * np.exp(-t * 3)
def hum(d): t = tt(d); return (sine(60, t) + .5 * sine(120, t) + .22 * sine(181, t) + .15 * hiss(d, 200, 900)) * env(d)
def pour(d): return hiss(d, 1800, 9000) * env(d, .2, .5) * (.7 + .3 * rng.random(int(d * SR)))
def tock(k): t = tt(.25); return hiss(.25, 700, 5000) * np.exp(-t * 110) + .9 * sine((880, 660)[k], t) * np.exp(-t * 34) + .5 * sine((210, 165)[k], t) * np.exp(-t * 22)
def buzz(d=.4): t = tt(d); return np.sign(sine(146, t)) * .4 * env(d, .01, .05) + .3 * np.sign(sine(110, t)) * env(d, .01, .05)
def rocket(d): t = tt(d); return (hiss(d, 35, 420) * 2.0 + .6 * hiss(d, 400, 3500) * (.7 + .3 * hiss(d, 5, 20))) * env(d, .5, .8)
def boom(): t = tt(3.); return hiss(3., 30, 380) * 2.4 * np.minimum(1, t * 60) * np.exp(-t * 1.9) + .8 * hiss(3., 400, 5000) * np.exp(-t * 7)
def paper(d=.35): t = tt(d); return hiss(d, 1200, 8000) * np.exp(-((t - d * .3) / (d * .2)) ** 2)
def ding(f=2100): t = tt(.7); return (sine(f, t) + .4 * sine(f * 2.76, t)) * np.exp(-t * 7)
def pop(): t = tt(.4); return hiss(.4, 60, 900) * np.exp(-t * 14)


def effects(total):
    buf = np.zeros((int((total + 3) * SR), 2)); S, C, L, K, st, en = clock()
    def put(t, x, g=.3, pan=0.):
        i = int(t * SR); a = (pan + 1) * math.pi / 4; n = min(len(x), len(buf) - i)
        if i >= 0 and n > 0: buf[i:i + n] += g * x[:n, None] * [math.cos(a), math.sin(a)]
    def many(ts, f, g, p=.6): [put(t, f(i), g, p * (2 * rng.random() - 1)) for i, t in enumerate(ts)]
    m = L('click', 3, 1) + .15; put(1.55, click(), .8, .3); a = L('click', 1) + .8; b = K('click', 1, 2) - .3; many([a + (b - a) * (i / 70) ** .6 for i in range(70)], lambda i: tick(1500 + 20 * i), .10); h = L('click', 2); put(h - .7, zip_(.4), .18, -.2); put(h + .08, thunk(), .22); put(m, steps(.55, 24), .35, .5); put(m, zip_(.5), .25, .5); put(m + 1., steps(.45, 24), .35, .5); put(m + 1., zip_(.45, 0), .22, .5); many([m + 1.46 + .07 * i for i in range(6)], lambda i: clink(2200 + 130 * i), .22, .4); put(L('click', 4) + 1.3, thunk(), .25, -.5)
    put(st('title'), steps(5.3, 15), .20); put(st('title'), hum(5.3), .10); put(st('dive') + .1, air(1.8), .30); put(L('dive', 1) + 2.4, air(1.6, 200, 3000), .35); put(L('dive', 3) - 1.1, air(1.6, 200, 3000), .35); c = K('dive', 2, 1); many([c + .55 * i for i in range(int((L('dive', 3) - .8 - c) / .55))], lambda i: tick(1200), .35, .1); put(st('switch'), hum(L('switch', 3) - st('switch') - .4), .10)
    put(K('switch', 2, 1) - .1, relay(), .8); put(K('switch', 2, 3) - .1, relay(), .8); q = L('switch', 3); put(q - .3, pour(2.2), .22); many([C('switch', 'cleaned') - .3 + .035 * i for i in range(42)], lambda i: plip(700 + 26 * i), .05); put(C('switch', 'wrong') - .9, buzz(.25), .14, .4); w = C('switch', 'press') - .35; [put(w + .32 * i, relay(), .7, -.7 + .2 * i) for i in range(8)]
    s0 = st('gate'); [put(s0 + x, relay(), .45, p) for x, p in ((1.6, -.4), (C('gate', 'dark') - .5 - 1.7 - s0, .3), (C('gate', 'dark') - .5 - s0, -.4), (L('gate', 1) + 1.2 - s0, -.4), (L('gate', 1) + 2.4 - s0, -.4), (L('gate', 1) + 3.6 - s0, .2), (L('gate', 1) + 4.6 - s0, .2))]; c, d = L('gate', 2) - .4, L('gate', 3) - .4; many([c + .85 * i for i in range(int((d - c) / .85))], lambda i: relay(), .35, .3); put(d, paper(.6), .7); many([d + 1. + .5 * i for i in range(12)], lambda i: relay(), .16, .8); put(C('gate', 'homework') + .02, thunk(), .9)
    q = L('add', 1); [put(q + x, plip(f), .3, p) for x, f, p in ((-.1, 420, -.4), (.7, 420, .5), (1.8, 640, -.4), (2.6, 640, .5), (K('add', 1, 1) - q, 820, -.4), (K('add', 1, 2) - q, 1050, .4))]; c = K('add', 2, 1) + .3; [put(c + .155 * i, relay(), .6, .7 - .2 * i) for i in range(8)]; f = C('add', 'fell') - .3; many([f + .10 * j + .05 * k for j in range(12) for k in (2, 4, 6)], lambda i: tick(900 + 15 * i), .26); put(f + 1.5, thunk(), .3)
    [put(K('memory', 1, i), plip((760, 560)[i % 2]), .35, (.4, -.4)[i % 2]) for i in range(3)]; a, x = L('memory', 3) - .4, C('memory', 'trips') + .15; many(np.arange(a, x, .16), lambda i: plip(500 + 260 * rng.random()), .07, .8); many(np.arange(a, x, 1 / .9), lambda i: air(.9, 600, 3500), .13, .3); put(x, click(), .9, .6); put(x + .02, fall(), .6); put(x + .3, thunk(), .4, .6)
    k = C('clock', 'tick') - .1; many(np.arange(st('clock'), k - .1, .055), lambda i: relay(), .10, .9); e = L('clock', 2) - .3; [put(k + i, tock(i % 2), .55, .4) for i in range(int(e - k) + 1)]; [put(e + sum(1 / (1.2 + 7.8 * j / 26) for j in range(i)), tock(i % 2), .32, .4) for i in range(26) if e + sum(1 / (1.2 + 7.8 * j / 26) for j in range(i)) < K('clock', 2, 1) - .4]; c = K('clock', 2, 1) - .3; [put(c + .5 + 1.9 * i, zip_(.8), .10, 0) for i in range(4)]
    a, b = L('cpu', 3), K('cpu', 3, 2) - .1; [put(t, relay(), .4, -.4) for t in (K('cpu', 1, 1) + .1 + 1.55 * i for i in range(3))]; t_ = [a + (b - a) * x for x in np.linspace(0, 1, 400)]; last = -1
    for i, t in enumerate(t_):
        x = i / 399; j = int(28 * (.25 * x + .75 * x ** 2))
        if j != last: put(t, relay(), .32, -.5 + .3 * (j % 3)); last = j
    put(b, ding(), .30, .3); put(C('cpu', 'numbers', 1) - .1, zip_(.3), .10, -.4)
    o, c, e, d = C('exact', 'took') - .1, K('exact', 1, 2) - .3, L('exact', 2) - .3, L('exact', 3) - .4; put(o - .3, rocket(c - o + .6), .50); g = C('exact', 'big') - .1; many([c + (g - c) * (i / 30) ** .7 for i in range(30)], lambda i: tick(1300 + 30 * i), .16); put(g + .1, buzz(.5), .32); put(C('exact', 'stopped'), fall(.8, 500), .35, -.5); put(K('exact', 2, 0) + 2., buzz(.3), .16, -.3); put(C('exact', 'steered') - .1, air(1.), .3, .4); put(d, rocket(3.4), .30); put(d + 2.95, boom(), .55)
    q = L('layers', 1); T = [C('layers', 'gates') - .1, K('layers', 1, 1) - .1, K('layers', 1, 2) - .1, K('layers', 1, 3) - .1, K('layers', 3, 0)]; [put(x + .02, thunk(), .7, 0) for x in T]; put(K('layers', 3, 0) + 1.6, click(), .8)
    put(st('many'), steps(L('many', 1) - st('many') - .2, 13), .22); a, b, z = L('many', 1), L('many', 2), en('many'); [(put(a + i / 1.6, steps(.26, 24), .3, .5 * math.sin(i * 2.1)), put(a + i / 1.6 + .25, ding(1500 + 130 * (i * 5 % 9)), .10, .5 * math.sin(i * 2.1))) for i in range(int((b - a) * 1.6))]; put(b, steps(z - b, 30), .28); many([b + (z - b) * (i / 60) ** .55 for i in range(1, 60)], lambda i: ding(1500 + 130 * (i * 5 % 9)), .07, .8)
    put(st('again') + 3.45, click(), 1., .3); put(st('again'), hum(L('again', 2) - st('again')), .08); x = K('again', 1, 1) + .3; put(x, zip_(max(.5, L('again', 2) - .3 - x)), .10, 0); c = L('again', 2) - .3; [put(c + .3 + .22 * i, ding(1250), .22, .3) for i in range(5)]; c2, bt = L('again', 3) - .3, C('again', 'button') - .2; put(c2 + .3, steps(bt - c2 - .3, 15), .30); [put(c2 + .3 + (bt - c2 - .3) * (i + 1) / 4, plip(500 + 90 * i), .30) for i in range(4)]; f = L('again', 4); many(np.arange(f, f + 1.4, .072), lambda i: relay(), .26, .3); w = f + 1.4 + .2; e = K('again', 4, 2) + .3; many([w + (e - w) * (i / 90) ** .62 for i in range(90)], lambda i: plip(500 + 11 * i), .10, .8); put(e, ding(), .22); put(L('again', 5) + 2.6, click(1), .5, .3)
    a = st('clever'); many(np.arange(a + .3, L('clever', 1) - .5, 1 / 2.2), lambda i: clink(1200 + 90 * (i * 3 % 5)), .10, .8); many(np.arange(a + .3, L('clever', 1) - .5, 1 / 2.2), lambda i: relay(), .30, .8); q = L('clever', 2) - .4; put(K('clever', 2, 1) - .6, steps(2.2, 34), .24); c = L('clever', 3) - .5; many(np.sort(rng.uniform(c, en('clever'), 60)), lambda i: tick(2600), .16, .8)
    put(st('end'), hum(8.), .06); g = L('end', 2, 1) + .5; put(g, steps(1., 26), .4, .4); put(g, zip_(.7), .28, .5); [(put(x, steps(1.25, 26), .4, 0), put(x, zip_(1.1), .14, 0)) for x in (L('end', 3) - .5, L('end', 3, 1) + .55)]; z = L('credit', 1) + .15; put(st('credit'), steps(z - st('credit'), 15), .16); put(z, click(), 1.); put(z, fall(1.6, 700), .5); put(z + .02, thunk(), .7)
    return buf[:int(total * SR)]


def main():
    v, r = sf.read(HERE / 'build/voice.wav'); assert r == SR; total = round(M.timeline()['duration'] * 30) / 30; n = round(total * SR); v = np.pad(v, (0, max(0, n - len(v))))[:n]; v = sosfiltfilt(butter(2, 75, 'high', fs=SR, output='sos'), v)
    compose(); m = play(total)[:n]; fx = effects(total)[:n]; fx = np.pad(fx, ((0, n - len(fx)), (0, 0)))
    t = tt(1.4); ir = rng.normal(size=(len(t), 2)) * np.exp(-t * 5.5)[:, None]; ir = sosfilt(butter(1, (250, 5200), 'band', fs=SR, output='sos'), ir, axis=0); ir /= np.sqrt((ir ** 2).sum(0)); room = lambda x, g: x + g * np.stack([fftconvolve(x[:, c], ir[:, c])[:n] for c in (0, 1)], 1)
    act = np.abs(v) > .012; k = int(.05 * SR); env = np.convolve(act.astype('f4'), np.ones(k) / k, 'same') > .02; f = lambda x, s: sosfiltfilt(butter(1, 1 / s, 'low', fs=SR, output='sos'), x); duck = np.clip(f(np.where(env, 1., 0.), .55) * 1.35, 0, 1)      # the band steps back while someone speaks
    lv = np.sqrt(np.maximum(f((m ** 2).mean(1), 1.6), 0)) + 1e-5; m *= np.clip((np.median(lv[lv > .001]) / lv) ** .62, .3, 5.)[:, None]      # a single blip and the full band end up nearer each other
    m *= .050 / np.sqrt((m[np.abs(m).max(1) > .002] ** 2).mean()); w = room(m, .16) * (1.25 - .85 * duck)[:, None]; x = room(fx, .07) * (.62 - .22 * duck)[:, None]
    y = v[:, None] + w + x; fade = np.minimum(1, np.minimum(np.arange(n) / (.05 * SR), (n - np.arange(n)) / (.05 * SR)))[:, None]; y *= fade
    sf.write(HERE / 'build/premix.wav', y.astype('f4'), SR, subtype='FLOAT'); e = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(HERE / 'build/premix.wav'), '-af', 'ebur128', '-f', 'null', '-'], capture_output=True).stderr.decode(); I = float(e[e.rindex('Summary:'):].split('I:')[1].split()[0]); y *= 10 ** ((-16 - I) / 20)
    q = int(.004 * SR); gain = uniform_filter1d(np.minimum(1, .80 / np.maximum(maximum_filter1d(np.abs(y).max(1), 2 * q + 1), 1e-6)), 2 * q + 1); y *= gain[:, None]
    sf.write(HERE / 'build/mix.wav', y, SR, subtype='PCM_24'); print(f'{len(EV)} notes, {I:.1f} LUFS before gain, peak {np.abs(y).max():.2f}, least gain {gain.min():.2f}'); R = lambda z: 20 * np.log10(np.sqrt((z ** 2).mean()) + 1e-6) if len(z) else -99
    for s in M.shots(): i, j = int(s.start * SR), int(s.end * SR); a = act[i:j]; print(f'{s.id:10} voice {R(v[i:j][a]):6.1f}  music under it {R(w[i:j][a]):6.1f}  effects under it {R(x[i:j][a]):6.1f}  bed alone {R((w + x)[i:j][~a]):6.1f}')


if __name__ == '__main__': main()
