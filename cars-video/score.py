"""The sound: original music, the noise of the line, and the mix. python score.py writes build/mix.wav.

There is one tune in the film. Its first four notes say the title: short, short, short, long. Every age plays it in the
manner of its day: a tack piano for the first cars, a hot band for the twenties, a march for the war, a twist for the fins,
a drum machine for the eighties. The music has the same rule as the line: it does not stop. So when somebody stops the line,
the music stops as well, and one hears the room.
"""
import json, math, re, subprocess, sys
from pathlib import Path
import numpy as np, soundfile as sf
from scipy.ndimage import maximum_filter1d, uniform_filter1d
from scipy.signal import butter, fftconvolve, resample_poly, sosfilt, sosfiltfilt
from shots import plan
HERE = Path(__file__).parent; SR = 48000; T = json.loads((HERE / 'build/timeline.json').read_text('utf8')); S = {s['id']: s for s in T['shots']}; P, JOBS, TOTAL = plan()
def cap(i, k): q = [c for l in S[i]['lines'] for c in l['caps']]; return q[k]['start'] + .05
def st(i): return S[i]['start']
def en(i): return S[i]['end']
N = {k: i for i, k in enumerate(('C', 'C#', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'Ab', 'A', 'Bb', 'B'))} | {'Db': 1, 'D#': 3, 'Gb': 6, 'G#': 8, 'A#': 10}
def midi(s): m = re.match(r'([A-G][b#]?)(-?\d)', s); return N[m[1]] + 12 * int(m[2]) + 12
CH = {'': (0, 4, 7), '6': (0, 4, 7, 9), 'M7': (0, 4, 7, 11), '7': (0, 4, 7, 10), '9': (0, 4, 10, 14), 'm7': (0, 3, 7, 10), 'm': (0, 3, 7), 'm6': (0, 3, 7, 9), 's': (0, 5, 7), 'o': (0, 3, 6, 9)}
def chord(s): m = re.match(r'([A-G][b#]?)(.*)', s); return N[m[1]], CH[m[2]]
# instrument: channel, bank, program, pan, trim
BAND = dict(tack=(0, 0, 3, 54, 0), piano=(1, 0, 0, 60, 0), tuba=(2, 0, 58, 60, 0), banjo=(3, 0, 105, 84, -14), clar=(4, 0, 71, 46, -2), mute=(5, 0, 59, 78, -8), strs=(6, 0, 48, 64, 0), cello=(7, 0, 42, 56, 2), brass=(8, 0, 61, 70, -10), flute=(10, 0, 73, 48, 2), bass=(11, 0, 32, 62, 4), gtr=(12, 0, 26, 86, -4), sax=(13, 0, 66, 50, -8), vibe=(14, 0, 11, 82, 0), kit=(9, 128, 0, 64, 0),
    acc=(0, 1, 21, 74, -10), pizz=(1, 1, 45, 44, 2), harm=(2, 1, 22, 74, -4), nylon=(3, 1, 24, 84, 2), ep=(4, 1, 4, 52, 0), fbass=(5, 1, 33, 62, 2), mar=(6, 1, 12, 46, 4), synb=(7, 1, 38, 62, -4), lead=(8, 1, 80, 72, -22), pad=(10, 1, 89, 64, -6), clav=(11, 1, 7, 84, -14), glock=(12, 1, 9, 78, -8), bari=(13, 1, 70, 52, 0), muted=(14, 1, 28, 86, -2), kit2=(9, 129, 25, 64, 0))
EV = []                                                           # (time, instrument, key, velocity, length)
def note(t, i, k, v, d): EV.append((t, i, midi(k) if isinstance(k, str) else int(k), int(max(1, min(127, v + BAND[i][4]))), d))

A = 'G4.5 G4.5 A4.5 C5.1.5 r|A4.5 A4.5 G4.5 E4.1.5 r|G4.5 G4.5 A4.5 C5.5 D5.5 C5.5 A4.5 G4.5|D5.3 r|E5.5 E5.5 D5.5 C5.1.5 r|A4.5 C5.5 D5.5 C5.1.5 A4|G4.5 G4.5 A4.5 C5.5 E5.5 D5.5 C5.5 B4.5|C5.3 r'
AC = 'C Am7 C G7 C F6 G7 C'.split()
B = 'A4 C5 E5.2|D5.5 C5.5 A4 r.2|A4 C5 F5.2|E5.5 D5.5 C5 r.2|F5.5 E5.5 D5 A4.2|G5.5 F5.5 D5 B4.2|G4.5 G4.5 A4.5 C5.1.5 D5|G4.3 r'
BC = 'Am7 D7 F6 C Dm7 G7 C G7'.split()
MIN = str.maketrans({}); 
def minor(s): return s.replace('A4', 'Ab4').replace('E5', 'Eb5').replace('E4', 'Eb4').replace('B4', 'Bb4')
MC = 'Cm Ab Cm Gm Cm Fm Gm Cm'.split(); MB = 'Ab Fm Ab Eb Fm Gm Cm Gm'.split()


def melody(s, t0, beat, ins, v, tr=0, t1=1e9, leg=.9, swing=0.):
    b = 0.
    for tok in s.replace('|', ' ').split():
        m = re.match(r'(r|[A-G][b#]?\d)(?:\.(.+))?$', tok); d = 1. if not m[2] else .5 if m[2] == '5' else float(m[2]); sw = swing if abs(b % 1 - .5) < .01 else 0; t = t0 + (b + sw) * beat
        if m[1] != 'r' and t < t1 - .1: note(t, ins, midi(m[1]) + tr, v + 5 * (b % 4 == 0) + 2 * (b % 2 == 0), min((d - sw) * beat * leg, max(.08, t1 - t)))
        b += d
def comp(cs, t0, t1, beat, style, v, tr=0):
    """The accompaniment of one age, bar by bar."""
    n = int((t1 - t0) / beat + .02); rnd = np.random.default_rng(int(t0 * 10))
    for i in range(n):
        t = t0 + i * beat; bar, b = divmod(i, 4); root, q = chord(cs[bar % len(cs)]); lo = 28 + (root + tr - 4) % 12; hi = sorted((lambda k: k + 12 * (k < 54))(48 + (root + tr + x) % 12) for x in q); fill_ = bar % 8 == 7; half = beat / 2
        if style == 'rag':
            if b % 2 == 0: note(t, 'tack', lo + 12 + 7 * (b == 2), v, beat * .7); note(t, 'tuba', lo + 7 * (b == 2 and lo < 34) + 12 * (lo < 32), v - 4, beat * .5)
            else: [note(t, 'tack', h, v - 8, beat * .35) for h in hi[:3]]
            if b == 3 and bar % 2: note(t + half, 'tack', hi[-1] + 12, v - 10, beat * .3)
        if style == 'hot':
            if b % 2 == 0: note(t, 'tuba', lo + 7 * (b == 2 and lo < 34) + 12 * (lo < 32), v + 4, beat * .6)
            [note(t + e * .012, 'banjo', h + 12, v - 4 - 8 * (b % 2 == 0), beat * .3) for e, h in enumerate(hi[:4])]; note(t, 'kit', 37 if b % 2 else 36, v - 26, .1)
            if b == 3: note(t + half * 1.2, 'kit', 49 if fill_ else 42, v - 30, .1)
        if style == 'blues':
            if b in (0, 2): note(t, 'bass', lo + 12 * (lo < 31) + 7 * (b == 2), v, beat * 1.7)
            if b in (1, 3): [note(t, 'gtr', h, v - 16, beat * .8) for h in hi[:3]]
        if style == 'pad':
            if b == 0: [note(t, 'strs', h, v - 14, beat * 3.95) for h in hi[:3]]; note(t, 'cello', lo + 12, v - 2, beat * 3.9)
        if style == 'pulse':
            if b == 0: [note(t, 'strs', h, v - 18, beat * 3.95) for h in hi[:3]]
            [note(t + e * half, 'pizz', (lo + 12, hi[1], hi[2], hi[1])[(2 * b + e) % 4], v - 6 - 6 * e, half * .8) for e in (0, 1)]
        if style == 'march':
            [note(t + e * beat, 'kit', 38, v - 18 - g, .08) for e, g in (((0, 0), (.5, 14), (.75, 10)) if b % 2 == 0 else ((0, 4), (.25, 16), (.5, 8), (.75, 14)))]
            if b % 2 == 0: note(t, 'tuba', lo + 12 * (lo < 32) + 7 * (b == 2 and lo < 34), v + 2, beat * .6); note(t, 'kit', 36, v - 10, .1)
            else: [note(t, 'brass', h, v - 8, beat * .3) for h in hi[:3]]
        if style == 'waltz': pass
        if style == 'cafe':
            if b % 2 == 0: note(t, 'bass', lo + 12 * (lo < 31) + 7 * (b == 2), v, beat * .9)
            else: [note(t, 'acc', h, v - 12, beat * .4) for h in hi[:3]]; [note(t, 'nylon', h, v - 10, beat * .3) for h in hi[:3]]
        if style == 'twist':
            for e in (0, 1): note(t + e * half, 'fbass', lo + 12 * (lo < 30) + (0, 0, 7, 7, 9, 9, 7, 7)[2 * b + e], v - 2 * e, half * .9)
            note(t, 'kit', 36 if b % 2 == 0 else 38, v - 8, .1); [note(t + e * half, 'kit', 51 if not fill_ else 42, v - 26 - 6 * e, .1) for e in (0, 1)]
            if b % 2: [note(t + half * .0, 'gtr', h, v - 10, half * .6) for h in hi[:3]]
            if fill_ and b == 3: [note(t + e * beat / 4, 'kit', 48 - 2 * e, v - 6, .1) for e in range(4)]
        if style == 'bossa':
            if b % 2 == 0: note(t, 'bass', lo + 12 * (lo < 31) + 7 * (b == 2), v, beat * 1.4); note(t + beat * 1.5, 'bass', lo + 12 * (lo < 31) + 7 * (b == 0), v - 10, half * .8)
            if (bar % 2, b) in ((0, 0), (0, 1), (0, 3), (1, 1), (1, 2)): [note(t + (half if b in (1, 3) else 0), 'nylon', h, v - 8, half * .9) for h in hi]
            [note(t + e * half, 'kit', 42, v - 34 - 6 * e, .05) for e in (0, 1)]; b in (0, 3) and note(t, 'kit', 37, v - 30, .05)
        if style == 'funk':
            [note(t + e * beat / 4, 'fbass', lo + 12 * (lo < 30) + k, v - g, beat * .2) for e, k, g in ((0, 0, 0), (3, 10, 10), (0, 0, 4), (2, 12, 8))[(b * 2) % 4:(b * 2) % 4 + 2]]; note(t, 'kit', 36 if b in (0, 2) else 38, v - 6, .1); [note(t + e * beat / 4, 'kit', 42, v - 28 - 8 * (e % 2), .05) for e in range(4)]
            [note(t + e * beat / 4, 'clav', h, v - 14, beat * .15) for e in ((1, 3) if b % 2 else (2,)) for h in hi[:3]]
        if style == 'machine':
            [note(t + e * half, 'mar', hi[(2 * b + e) % len(hi)] + 12, v - 8 - 6 * e, half * .8) for e in (0, 1)]; b == 0 and note(t, 'bass', lo + 12 * (lo < 31), v - 2, beat * 1.8); b % 2 and note(t, 'kit', 37, v - 30, .05); [note(t + e * half, 'kit', 42, v - 34, .05) for e in (0, 1)]
        if style == 'synth':
            [note(t + e * half, 'synb', lo + 12 * (lo < 30) + 12 * (e % 2), v - 4, half * .7) for e in (0, 1)]; note(t, 'kit2', 36 if b % 2 == 0 else 38, v - 8, .1); [note(t + e * half, 'kit2', 42, v - 24, .05) for e in (0, 1)]; b == 0 and [note(t, 'pad', h, v - 12, beat * 3.9) for h in hi[:3]]
            [note(t + e * half, 'ep', hi[(b + e) % 3] + 12, v - 18, half) for e in ((1,) if b % 2 else (0, 1))]
        if style == 'thin':
            b == 0 and note(t, 'ep', lo + 24, v - 8, beat * 3.6); note(t + (half if b % 2 else 0), 'ep', hi[(b + bar) % len(hi)] + 12, v - 16, beat * 1.4); b == 0 and [note(t, 'pad', h, v - 20, beat * 3.95) for h in hi[:3]]


STYLE = {        # accompaniment, beats a minute, leads in turn (instrument, octave, velocity), swing
 'rag': ('rag', 104, (('tack', 1, 0), ('clar', 0, 4), (None, 0, 0), ('banjo', 0, 12)), .0), 'hot': ('hot', 116, (('clar', 0, 6), ('mute', 0, 4), (None, 0, 0), ('clar', 1, -4)), .12), 'blues': ('blues', 72, (('harm', 0, 0), (None, 0, 0), ('clar', -1, 0), (None, 0, 0)), .16), 'march': ('march', 108, (('brass', 0, 6), ('flute', 1, 2), (None, 0, 0), ('brass', 0, 6)), .0),
 'cafe': ('cafe', 100, (('acc', 0, 6), ('clar', 0, 0), (None, 0, 0), ('flute', 0, 4)), .10), 'twist': ('twist', 138, (('gtr', 0, 10), ('sax', 0, 4), (None, 0, 0), ('gtr', 0, 10)), .0), 'bossa': ('bossa', 122, (('flute', 0, 4), ('vibe', 0, 6), (None, 0, 0), ('nylon', 0, 14)), .0), 'funk': ('funk', 100, (('muted', 0, 10), ('sax', 0, 2), (None, 0, 0), ('ep', 0, 10)), .0),
 'machine': ('machine', 112, (('flute', 0, 0), ('vibe', 0, 4), (None, 0, 0), ('mar', 1, 4)), .0), 'synth': ('synth', 112, (('lead', 0, 4), ('ep', 0, 10), (None, 0, 0), ('glock', 0, 4)), .0), 'thin': ('thin', 84, (('ep', 0, 6), (None, 0, 0), ('vibe', 0, 0), (None, 0, 0)), .0), 'pad': ('pad', 66, ((None, 0, 0), ('cello', -1, 6), (None, 0, 0), ('piano', 0, 0)), .0), 'pulse': ('pulse', 92, ((None, 0, 0), ('cello', -1, 8), (None, 0, 0), ('clar', 0, -4)), .0)}
CUES = []      # (t0, t1, style, minor, transposition, loudness)
def cue(a, b, style, mi=False, tr=0, v=0): CUES.append((a, b, style, mi, tr, v))
def run(c):
    a, b, style, mi, tr, v = c; name, bpm, leads, sw = STYLE[style]; bars = max(1, round((b - a) * bpm / 60 / 4)); beat = (b - a) / (4 * bars); v0 = 60 + v; L = [(minor(A), MC), (minor(A), MC), (minor(B), MB), (minor(A), MC)] if mi else [(A, AC), (A, AC), (B, BC), (A, AC)]; t = a; k = 0
    while t < b - .2:
        tune, cs = L[k % 4]; ins, oc, dv = leads[k % 4]; e = min(b, t + 32 * beat)
        comp(cs, t, e, beat, name, v0 - 4, tr)
        if ins and bars > 1: melody(tune, t, beat, ins, v0 + 2 + dv, tr + 12 * oc, e, swing=sw)
        t += 32 * beat; k += 1
    if b in STOPS: return
    r = chord((MC if mi else AC)[0])[0]; [note(b, 'piano', 36 + (r + tr) % 12 + x, v0 - 6, 1.6) for x in (0, 7, 12, 16 - mi)]          # the last chord falls on the cut
STOPS = {}
def signal(num, tr=0):
    """The four notes of the title, when a chapter's sign comes down."""
    t = st(num + '.sign') + .42; o = {'01': ('tack', 'banjo'), '02': ('tack', 'clar'), '03': ('tack', 'brass'), '04': ('mute', 'clar'), '05': ('clar', 'cello'), '06': ('acc', 'clar'), '07': ('brass', 'cello'), '08': ('acc', 'gtr'), '09': ('sax', 'gtr'), '10': ('gtr', 'vibe'), '11': ('mar', 'ep'), '12': ('flute', 'mar'), '13': ('ep', 'cello'), '14': ('ep', 'glock')}[num]
    for j, i in enumerate(o):
        for q, (k, d) in enumerate((('G4', .20), ('G4', .20), ('A4', .22), ('C5', 1.5))): note(t + .24 * q, i, midi(k) + tr - 12 * (j == 1 and i in ('cello', 'brass')), 82, d)
    [note(t + .72, 'piano', k, 74, 2.6) for k in (36, 43, 52, 60)]; note(t + .72, 'kit', 49, 58, 1)


def compose():
    global STOPS
    halt = {k: JOBS[k]['start'] + x for k, x in (('04.silence.stopped', 1.0), ('13.lehman.credit_stops', JOBS['13.lehman.credit_stops']['cue'][1]), ('14.chips.stop20', JOBS['14.chips.stop20']['cue'][1] - .3), ('11.okay.okay', max(1.2, JOBS['11.okay.okay']['cue'][1] - 1) + .4), ('11.habit.andon', JOBS['11.habit.andon']['cue'][4] + 1.5), ('14.thanks.okay', max(1.2, JOBS['14.thanks.okay']['cue'][1] - 1) + .4))}
    STOPS = {round(v, 3): k for k, v in halt.items()}; h = {k: round(v, 3) for k, v in halt.items()}; sit = round(cap('05.sitdown', 2) + 1.9, 3); STOPS[sit] = 'sit'; pause = round(cap('03.clock', 2) + 1.6, 3); STOPS[pause] = 'pause'; ford = round(cap('04.fifteen', 4) + 1.4, 3); STOPS[ford] = 'ford'
    s = lambda i, k=0: cap(i, k) - .1 if k else st(i); [signal(f'{i:02}', (0, 0, 2, 0, -2, 0, 2, -5, 0, 2, 0, 2, 4, -3, 0)[i]) for i in range(1, 15)]
    # the opening: a low pulse under the rope, then the line starts
    cue(.8, s('00.rule'), 'pulse', True, 0, -8); cue(s('00.rule'), cap('00.rule', 2) + .1, 'machine', True, 0, -2); cue(s('00.cast'), en('00.waiting') - .1, 'hot', False, 0, -2); t = st('00.title') + .1; [note(t + .22 * q, i, midi(k) - 12 * (i == 'brass'), 96, d) for i in ('brass', 'clar', 'tack') for q, (k, d) in enumerate((('G4', .2), ('G4', .2), ('A4', .2), ('C5', 2.2)))]; [note(t + .66, 'strs', k, 78, 2.4) for k in (48, 55, 64, 72)]; note(t + .66, 'kit', 49, 80, 2)
    cue(s('01.horses'), s('01.cugnot'), 'rag'); cue(s('01.cugnot'), s('01.nocustomer', 2), 'rag', False, 5, -4); cue(s('01.bertha', 1), s('01.pharmacy', 2), 'cafe', False, 0, 2); cue(s('01.pharmacy', 2), en('01.pharmacy'), 'thin', False, 0, 0); cue(s('01.roadtest'), s('01.roadtest', 3), 'rag', False, 0, 0); cue(s('01.france'), en('01.furniture') - 1.2, 'cafe', False, 3, -2)
    cue(s('02.steam'), en('02.census'), 'rag', False, 2, -2); cue(s('02.jamais'), en('02.jamais'), 'hot', False, 2, 0); cue(s('02.firstask', 3), en('02.spindletop'), 'rag', False, -3, -3); cue(s('02.crank', 1), s('02.crank', 5) + .1, 'pad', True, -3, 0); cue(s('02.kettering'), s('02.irony', 2), 'rag', False, 0, -2); cue(s('02.clara'), s('02.clara', 3), 'rag', False, 2, -4)
    cue(s('03.henry'), en('03.modelt'), 'rag', False, 0, 0); cue(s('03.slaughter'), en('03.rope1913'), 'machine', False, 0, 0); cue(s('03.clock'), pause, 'machine', False, 2, 4); cue(s('03.clock', 3), en('03.nut'), 'machine', False, 2, 6); cue(s('03.leave'), en('03.inspect'), 'rag', False, -3, -4); cue(s('03.cheaper'), en('03.flood') + 6.2, 'hot', False, 0, 0)
    cue(s('04.sloan'), en('04.durant'), 'hot', False, 0, -4); cue(s('04.ladder'), en('04.earl'), 'hot', False, 3, 0); cue(s('04.fifteen'), ford, 'rag', False, 0, 2); cue(s('04.silence') + .02, h['04.silence.stopped'], 'machine', True, 0, -4); cue(s('04.knock'), s('04.knock', 4), 'hot', True, 0, -5); cue(s('04.bayway'), en('04.bayway') - .6, 'pad', True, 0, -2)
    cue(s('05.crash'), en('05.crash'), 'blues', True, -2, -2); cue(s('05.hunger'), en('05.hunger') - 1.2, 'pad', True, -2, -4); cue(s('05.speedup'), en('05.speedup'), 'machine', True, -2, 4); cue(s('05.strikeold'), sit, 'pulse', True, -2, 0); cue(s('05.simple'), en('05.simple'), 'blues', False, -2, -2); cue(s('05.bulls'), en('05.bulls'), 'pulse', True, -2, 2); cue(s('05.genora'), en('05.guard'), 'march', False, -2, -8); cue(s('05.signed'), en('05.signed'), 'blues', False, 0, 0); cue(s('05.overpass'), en('05.overpass'), 'pulse', True, 0, -2); cue(s('05.nothing', 1), s('05.nothing', 3), 'blues', False, 0, 0)
    cue(s('06.notes'), en('06.eiffel'), 'cafe', False, 0, 0); cue(s('06.traction'), s('06.traction', 3), 'cafe', False, 2, 0); cue(s('06.traction', 3), en('06.traction'), 'cafe', True, 0, -5); cue(s('06.lingotto'), en('06.seven'), 'hot', False, -2, 0); cue(s('06.fewer'), en('06.fewer'), 'pulse', True, 0, 0); cue(s('06.promise'), en('07.stamps'), 'pad', True, -5, -5)
    cue(s('07.porsche'), en('07.ruhen') - 1.5, 'pad', True, -5, -6); cue(s('07.america'), en('07.hourly'), 'march', False, -5, -2); cue(s('07.women'), en('07.women') - 1.0, 'blues', False, -5, -3)
    cue(s('08.hirst'), en('08.nobody'), 'cafe', False, 0, -1); cue(s('08.dime'), s('08.dime', 2), 'thin', False, 0, 0); cue(s('08.beetle'), en('08.thinksmall'), 'twist', False, 0, -4); cue(s('08.twocv'), en('08.fiat'), 'cafe', False, 3, 0); cue(s('08.trabant'), en('08.trabant'), 'thin', True, 3, 0); cue(s('08.mini'), en('08.togliatti'), 'twist', False, 2, -4); cue(s('08.asksmall'), s('08.asksmall', 2), 'thin', False, 0, 0)
    cue(s('09.big'), en('09.p38'), 'bossa', False, 0, 0); cue(s('09.grow'), s('09.grow', 4) + 2.2, 'twist', False, 0, 4); cue(s('09.grow', 5), en('09.obsolete'), 'bossa', False, 2, 0); cue(s('09.highway'), s('09.highway', 3), 'twist', False, 0, -4); cue(s('09.highway', 3), en('09.highway'), 'pulse', True, 0, -4); cue(s('09.edsel'), s('09.moore', 4), 'bossa', False, 0, 2); cue(s('09.moore', 4) + 6.0, en('09.moore') - .8, 'thin', False, 0, 0)
    cue(s('10.number'), en('10.stapp'), 'pulse', True, 0, -4); cue(s('10.twocrash', 3), s('10.bohlin', 5), 'pulse', False, 0, -4); cue(s('10.bohlin', 5), en('10.bohlin'), 'bossa', False, 0, -2); cue(s('10.nader'), en('10.apology'), 'funk', True, 0, -3); cue(s('10.law'), s('10.law', 5), 'funk', False, 0, -5); cue(s('10.law', 5), en('10.law') - 1.0, 'pad', True, 0, -4); cue(s('10.smog'), en('10.cleanair'), 'bossa', True, 0, -2); cue(s('10.honda'), s('10.honda', 8), 'funk', False, 2, -2)
    cue(s('11.loom'), s('11.loom', 3), 'machine', False, 0, -2); cue(s('11.loom', 4), en('11.near'), 'pad', False, 0, -2); cue(s('11.eiji'), en('11.waste'), 'machine', True, 0, -2); cue(s('11.ohno'), h['11.habit.andon'], 'machine', False, 0, 2); cue(s('11.less'), en('11.less') - .8, 'machine', False, 2, 2); cue(s('11.lostrope'), en('11.lostrope'), 'thin', False, 2, 0); cue(s('11.lordstown'), en('11.lordstown'), 'funk', True, 0, 3); cue(s('11.embargo'), en('11.imports'), 'funk', False, 2, -2); cue(s('11.chin', 1), en('11.chin') - 1.8, 'pad', True, 0, -8); cue(s('11.fremont'), en('11.fremont'), 'blues', True, 0, -4); cue(s('11.nummi'), h['11.okay.okay'], 'synth', False, 0, -2); cue(s('11.okay', 2), s('11.okay', 4), 'synth', False, 0, 2); cue(s('11.okay', 4), en('11.okay') - 1.2, 'thin', False, 0, -2)
    cue(s('12.countries'), en('12.mexico'), 'bossa', False, 4, 0); cue(s('12.india'), en('12.pony'), 'machine', False, 4, 0); cue(s('12.parts'), en('12.parts'), 'synth', False, 4, -4); cue(s('12.merger'), s('12.merger', 3), 'synth', False, 2, -2); cue(s('12.suv'), s('12.asksuv', 2), 'synth', False, 0, -1); cue(s('12.nano'), s('12.nano', 6), 'bossa', False, 4, -2)
    cue(s('13.lehman'), h['13.lehman.credit_stops'], 'synth', False, -3, 0); cue(s('13.lehman', 3), en('13.lehman'), 'pulse', True, -3, -4); cue(s('13.jets'), s('13.jets', 3), 'march', False, -3, -4); cue(s('13.bankrupt'), en('13.towns'), 'pulse', True, -3, -5); cue(s('13.sold'), s('13.sold', 3), 'thin', True, -3, -4); cue(s('13.dieselgate'), en('13.software') - .8, 'synth', True, -3, -3)
    cue(s('14.ev1'), en('14.ev1'), 'thin', False, 0, 0); cue(s('14.funeral'), s('14.funeral', 3), 'pad', True, 0, -4); cue(s('14.battery'), en('14.underrated'), 'synth', False, 0, -2); cue(s('14.jiefang'), en('14.santana'), 'machine', False, 0, -2); cue(s('14.wangang'), en('14.third'), 'synth', False, 2, -1); cue(s('14.chips'), h['14.chips.stop20'], 'synth', False, 2, 0); cue(s('14.chips', 3), en('14.chips') - 1.0, 'pulse', True, 0, -4); cue(s('14.justincase'), en('14.justincase'), 'machine', False, 0, 0)
    cue(s('14.isittime', 1), en('14.nearly') - .8, 'synth', False, 0, 0); cue(s('14.honest'), en('14.honest') - 1.2, 'pad', True, 0, -5); cue(s('14.dark'), en('14.driverless'), 'synth', True, 0, -2); cue(s('14.question'), s('14.question', 3) - .2, 'pulse', True, 0, -4); cue(s('14.thanks'), h['14.thanks.okay'], 'pad', False, 0, 2); cue(s('14.now'), s('14.now', 3), 'thin', False, 0, 0)
    z = cap('14.now', 4) + 1.0; cue(z, en('14.now') - .1, 'hot', False, 0, 6); cue(s('14.credit') + .1, en('14.credit') - 2.6, 'hot', False, 0, 6); e = en('14.credit') - 2.6; [note(e, i, k, 84, 2.2) for i, k in (('brass', 48), ('brass', 55), ('brass', 64), ('strs', 60), ('strs', 67), ('strs', 76), ('clar', 84), ('tuba', 36))]; note(e, 'kit', 49, 80, 2)
    for c in sorted(CUES): assert c[1] > c[0] + .3, c; run(c)
    return dict(sit=sit, pause=pause, ford=ford, **h)


def play(total):
    """All the notes with the sound font, on two synthesizers of sixteen channels."""
    import tinysoundfont as tsf
    out_ = np.zeros((int(total * SR) + 1, 2), 'f4')
    for half in (0, 1):
        y = tsf.Synth(samplerate=SR); f = y.sfload(str(HERE / 'build/sf/MuseScore_General.sf3')); mine = {k: b for k, b in BAND.items() if (b[1] in (1, 129)) == bool(half)}
        for c, bank, p, pan, _ in mine.values(): y.program_select(c, f, 128 if bank >= 128 else 0, p, bank >= 128); y.control_change(c, 10, pan)
        ev = [(t, 1, mine[i][0], k, v) for t, i, k, v, d in EV if i in mine] + [(t + max(.04, d), 0, mine[i][0], k, 0) for t, i, k, v, d in EV if i in mine]; ev.sort(); n = 0
        for t, on, c, k, v in ev + [(total, 0, 0, 0, 0)]:
            m = min(int(t * SR), int(total * SR))
            while m > n: q = min(m - n, 48000); out_[n:n + q] += np.frombuffer(y.generate(q), 'f4').reshape(-1, 2); n += q
            y.noteon(c, k, v) if on else y.noteoff(c, k)
    return out_


# ------------------------------------------------------------------ noises
rng = np.random.default_rng(78); tt = lambda d: np.arange(int(d * SR)) / SR
def band(x, a, b): return sosfilt(butter(2, (a, b), 'band', fs=SR, output='sos'), x)
def hiss(d, a, b): return band(rng.normal(size=int(d * SR)), a, b)
def sine(f, t): return np.sin(2 * np.pi * f * t)
_r = {}
def rec(name, a=0., d=None, fade=.05):
    """A stretch of a recording, levelled."""
    if name not in _r:
        x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', str(HERE / f'build/sounds/{name}.mp3'), '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, 'f4'); _r[name] = x / (np.percentile(np.abs(x), 99.7) + 1e-6)
    x = _r[name]; i = int(a * SR); n = int(d * SR) if d else len(x) - i; x = np.resize(x[i:], n) if n > len(x) - i else x[i:i + n]; x = x.copy(); m = min(len(x) // 2, int(fade * SR)); x[:m] *= np.linspace(0, 1, m); x[-m:] *= np.linspace(1, 0, m); return x
def clack(f=1.): t = tt(.12); return (.9 * sine(210 * f, t) + .5 * sine(560 * f, t) + .4 * sine(1330 * f, t)) * np.exp(-t * 55) + .7 * hiss(.12, 900, 5000) * np.exp(-t * 90)
def clang(): t = tt(1.6); return sum(a * sine(f, t) * np.exp(-t * d) for a, f, d in ((.6, 412, 4), (.5, 777, 5), (.35, 1530, 7), (.25, 2610, 9))) + 1.1 * hiss(1.6, 300, 6000) * np.exp(-t * 45)
def ding(f=1568.): t = tt(1.6); return (sine(f, t) + .45 * sine(f * 2.01, t) + .2 * sine(f * 3.02, t)) * np.exp(-t * 3.6)
def thud(): t = tt(.5); return np.sin(2 * np.pi * (52 * t + 9 * (1 - np.exp(-t * 40)))) * np.exp(-t * 10) + .4 * hiss(.5, 200, 1800) * np.exp(-t * 40)
def whoosh(d=.5): t = tt(d); return hiss(d, 500, 4200) * np.sin(np.pi * t / d) ** 2
def pop(): t = tt(.09); return np.sin(2 * np.pi * (420 * t - 1500 * t * t)) * np.exp(-t * 38)
def line_noise(d, rate, f=1.):
    """The slats of the conveyor going by, and the hum of its motor."""
    x = .10 * hiss(d, 60, 260) + .03 * sine(98 * f, tt(d)); k = 0.
    while k < d - .15: c = clack(f * rng.uniform(.94, 1.06)) * rng.uniform(.5, 1.); i = int(k * SR); x[i:i + len(c)] += .5 * c[:len(x) - i]; k += 1 / rate
    return x * np.minimum(1, np.minimum(tt(d) * 6, (d - tt(d)) * 6))
ERA_RATE = dict(rag=2.2, hot=2.6)
SPEED = dict(rope_hangs=.55, rope_ask=.55, cast=1.79, waiting=.7, title=1.3, firstask=.8, selden=.5, clock=1.2, black=1.05, loud=3., colour=1., notebooks=1.1, asksmall=.8, heaps=.8, andon=.62, fewerstops=.95, lordstown=3.1, nummi=.6, okay=.7, pony=.55, asksuv=.8, nano=.5, credit_stops=1.1, dark=1., question=.8, humanoids=.5, fired=1.1, goodbye=1.1, pulls=.55, choke=1., stop20=1.1, handshake=.45, piglet=.55, stopped=1.4, aboard=.9)


def effects(total, H):
    buf = np.zeros((int((total + 2) * SR), 2), 'f4')
    def put(t, x, g=.3, pan=0.):
        i = int(t * SR); a = (pan + 1) * math.pi / 4; j = max(0, -i); n = min(len(x) - j, len(buf) - max(i, 0))
        if n > 0: buf[i + j:i + j + n] += (g * x[j:j + n, None] * [math.cos(a), math.sin(a)]).astype('f4')
    stop = {'stopped': H['04.silence.stopped'], 'credit_stops': H['13.lehman.credit_stops'], 'stop20': H['14.chips.stop20'], 'clock': H['pause']}
    for t0, t1, p, nt, nm, job, off in P:
        d = t1 - t0
        if p[0] == 'T':
            n = p[2:]; v = SPEED.get(n) or (1. if n.startswith('sign') else .75 if n.startswith('pa_') else 0); e = stop.get(n, t1); e = H.get(job, e) if n in ('okay', 'andon') else e
            if v and min(t1, e) - t0 > .4: put(t0, line_noise(min(t1, e) - t0, v * 2, .9 if v < 1 else 1.05), .085 if n != 'loud' else .16)
            if n == 'clock' and t1 > cap('03.clock', 3): put(cap('03.clock', 3), line_noise(t1 - cap('03.clock', 3), 2.4), .085)
            if n.startswith('sign') or n in ('title', 'goodbye'): put(t0 + .30, rec('chain', 3.0, .9), .10, -.2); put(t0 + .52, clang(), .11, .1)
            if n not in ('bridge', 'headlamp', 'noask', 'rope_still', 'brigade', 'seated', 'question', 'ruse'): put(t0, rec('clockwork', (t0 * 7) % 9, d), .035, .3)
            c = JOBS[job]['cue'] + [d] * 9; z = JOBS[job]['start']; J = lambda x: z + x
            if n in ('waiting', 'firstask', 'loud', 'asksmall', 'asksuv') and off < .1:
                b = (c[2] + .1, c[2] + 1.0) if n == 'waiting' else (.15, 1.05); [put(J(x), ding(1318.5 if k else 1568.), .13, -.2) for k, x in enumerate(b)]
                if n in ('firstask', 'asksmall'): put(J(c[2]) + .1, clang(), .14, .4)
            if n == 'horse_exhaust': [put(J(.45 + (JOBS[job]['dur'] - 1.6) * (i / 70) ** .8), thud(), .05 * rng.uniform(.5, 1), -.2) for i in range(0, 70) if off - .01 <= .45 + (JOBS[job]['dur'] - 1.6) * (i / 70) ** .8 < off + d]; put(t0, rec('hooves', 2, min(d, 6)), .05)
            if n in ('trike_drive', 'push_hill'): put(t0, rec('cadillac', 6, d), .11)
            if n == 'crank': put(t0, rec('crank', 0, J(c[1]) + .9 - t0), .20); put(J(c[1]) + .9, thud(), .4); put(J(c[1]) + .95, rec('tin', 0), .20)
            if n == 'electric_go': put(t0, rec('motor', 3, d), .05)
            if n == 'census': [put(J(c[j + 1]) - .1 + i * .055 + .3, clack(1.2 + .02 * i), .13, (j - 1) * .5) for j, k in enumerate((17, 16, 9)) for i in range(k)]
            if n == 'slump': [put(J(.3 + i * .05 + .3), clack(1.), .10, -.4) for i in range(26)]; [put(J(c[1] + i * .05 + .3), clack(.8), .13, .4) for i in range(7)]
            if n == 'bridge': put(t0, rec('wind', 8, d), .10); put(J(c[2]) + 3.6, thud(), .35, .3)
            if n == 'irony': put(t0 + .5, rec('motor', 12, d - .5), .07)
            if n in ('piglet',): [put(J(c[1] - .2 + .32 * i), pop(), .20, .5 - .1 * i) for i in range(9)]; put(J(c[3]), whoosh(1.5), .2); put(J(c[3]) + 1.6, clang(), .16)
            if n == 'nut': [put(t0 + d / 7 * k + .9, rec('wrench', .3, .55), .05, .5) for k in range(1, 7)]
            if n == 'ladder': [put(J(c[1] + .28 * i) + .2, clang(), .07, -.6 + .3 * i) for i in range(5)]
            if n == 'credit': [put(J(c[2] + i * .32) + .6, ding(2400 + 60 * i), .035, .4) for i in range(12) if J(c[2] + i * .32) + .6 < t1]
            if n == 'lastyear': [put(J(x), clang(), .12, q) for x, q in ((c[1] + .1, .4), (c[2] + 1.8, -.4))]
            if n in ('fewer', 'hundreds'): put(J(c[2]) - .2, sum(np.pad(clack(rng.uniform(.8, 1.5)) * .4, (int(x * SR), int((3.2 - x) * SR))) for x in rng.uniform(0, 2.8, 90)), .12)
            if n == 'brigade': put(J(c[3]) - .4, rec('crowd', 5, min(6, t1 - J(c[3]))), .05)
            if n == 'eggs': [put(t0 + .75 * i, thud(), .10) for i in range(int(d / .75))]; put(t0, rec('cadillac', 20, d), .05)
            if n == 'overtakes': put(J(c[1]) + 2.4, clang(), .15, .4)
            if n == 'grow': [put(J(x), whoosh(.6), .16) for x in c[1:5]]; put(J(c[4]) + .9, clang(), .12)
            if n == 'poet': [put(J(x), clang(), .11) for x in (c[0] + .7, c[1] + 1.6, c[2] + .6)]; put(J(c[0]) + 1.4, whoosh(1.6), .10)
            if n == 'edsel': put(J(c[2]) + 2.3, clang(), .22); [put(J(c[2]) + 2.3 + .12 * i, thud(), .15) for i in range(4)]
            if n == 'flown': put(t0, rec('jet', 2, min(d, 12)), .12)
            if n == 'nose': J(c[1]) < t1 and put(J(c[1]) + 1.2, sum(np.pad(whoosh(.18), (int(x * SR), int((.8 - x) * SR))) for x in (0, .28, .56)), .25)
            if n in ('andon', 'okay', 'pulls'):
                pulls_ = [J(c[2]) - .1] if n == 'andon' else [J(max(1.2, c[1] - 1)) + .1] if n == 'okay' else [t0 + x for x in (.7, 1.9, 3.1, 4.1, 5.2, 6.1, 7.0, 7.9) if x < d]
                [(put(x, rec('chain', 9, .3), .08), [put(x + .25 + .17 * k, ding(f), .055, .2) for k, f in enumerate((1318.5, 1046.5, 1174.7, 784.) if n != 'pulls' else (1318.5, 1046.5))]) for x in pulls_ if t0 - .2 < x < t1]
            if n == 'fewerstops': [(put(t0 + a, thud(), .2), put(t0 + a + b, clack(), .2)) for a, b in ((.9, 1.5), (3.1, 1.3), (5.2, 1.1), (7.4, .8), (10.2, .5))]
            if n == 'imports': put(t0 + .4, rec('horn', 2, 4.5, .4), .09)
            if n == 'taller': put(J(c[2]) - .1, whoosh(.9), .22); put(J(c[2]) + .7, clang(), .16)
            if n == 'jets': [put(J(c[1] + .8 * i) + .6, rec('jet', 3 + i, 6), .10, .4 * (i - 1)) for i in range(3)]
            if n == 'headlamp': put(J(c[1]) + .1, clack(1.6), .4); put(J(c[1]) + .65, clack(1.6), .4)
            if n == 'twofaced': put(J(c[5]) - .1, rec('cadillac', 10, max(.5, t1 - J(c[5]))), .16)
            if n in ('dark', 'choke', 'question', 'humanoids'): [put(t0 + x, rec('servo', 0), .05, rng.uniform(-.6, .6)) for x in np.arange(.4, d - 1, .9)]; [put(t0 + x, hiss(.10, 2500, 12000) * np.exp(-tt(.10) * 40), .10, rng.uniform(-.5, .5)) for x in np.arange(1.1, d - .5, 1.37)]
            if n == 'cells': [put(J(c[3] + .8 + .07 * i) + .9, pop(), .10, .5) for i in range(12, 72, 2) if J(c[3] + .8 + .07 * i) + .9 < t1]
            if n == 'justincase': [put(t0 + .7 + .07 * i, thud(), .05, -.5 + i / 36) for i in range(36)]; put(J(c[2]) + 1.95, clang(), .11, .3)
            if n == 'shares': put(J(.15), ding(1568.), .13, -.2); put(J(1.05), ding(1318.5), .13, -.2); put(J(c[2]) - 2.0, rec('motor', 3, 2.5), .05, .4)
            if n == 'shares': [put(J(x + i * .024) + .3, clack(1.3), .06, q) for x, q in ((c[2], -.5), (c[3], 0), (c[4] + 1.0, .5)) for i in range(50)]
            if n == 'aboard': put(J(c[1]) + .3, rec('chain', 14, 3.2, .3), .13); put(J(c[1]) + 2.8, clang(), .13); put(J(c[1]) + 3.4, ding(1568), .10); put(J(c[1]) + 3.7, ding(2093), .10)
            if n == 'horse_end': put(t0 + .4, rec('hooves', 30, 1.6), .06); put(J(c[1]) + .1, clang(), .10, .5)
        if p[0] == 'A':
            k = p[2:].split('@')[0]
            if k in ('handsall', 't_line', 'modela', 'rouge', 'highland', 'wareffort', 'willow', 'brazil', 't_assembly'): put(t0, rec('workshop', (t0 * 3) % 25, d, .15), .055); [put(t0 + x, rec('hammer', (x * 3) % 10, .5), .035, rng.uniform(-.6, .6)) for x in np.arange(.6, d - .6, 1.9)]
            if k in ('market1906',): put(t0, rec('hooves', 34 + (t0 % 9), d, .2), .10); put(t0, rec('crowd', 3, d, .2), .025)
            if k in ('visit', 'fordcars'): put(t0, rec('crowd', (t0 * 2) % 20, d, .2), .035); k == 'fordcars' and put(t0, rec('cadillac', (t0 * 2) % 20, d, .2), .06)
            if k in ('freeway', 'corvair'): put(t0, rec('highway', (t0 * 3) % 60, d, .2), .07)
        if p.startswith('C:words'): [put(t0 + 1.95 + .62 * i, rec('stamp', 0), .30, (-.3, .3)[i % 2]) for i in range(4)]
        if p.startswith('C:crash'): put(t0 + 3.0, thud(), .5, .3); put(t0 + 3.0, clang(), .10, .3); put(t0 + 6.0, thud(), .5)
        if p.startswith('C:belt'): put(t0 + 12.6, clack(1.7), .5); put(t0 + 15.6, rec('stamp', 0), .35, .4)
        if p.startswith('C:code'): put(t0 + .2, rec('typewriter', 4, 4.2), .07)
        if p.startswith('C:num'): put(t0 + .05, rec('register' if '$' in p else 'stamp', 1.2 if '$' in p else 0, 1.4), .14)
        if nm: put(t0 + .5, rec('stamp', 0), .22, .4)
    for k in ('sit', 'ford', '13.lehman.credit_stops', '14.chips.stop20', '04.silence.stopped', '11.okay.okay', '14.thanks.okay', '11.habit.andon'): put(H[k], thud(), .40); put(H[k] + .02, clang(), .06)
    return buf[:int(total * SR)]


CEIL = .70                                                                            # 3 dB down: the AAC encoder adds more than one of its own
def master():
    """Bring the premix to -16 LUFS and hold its peaks. `python score.py master` repeats only this."""
    n = sf.info(str(HERE / 'build/premix.wav')).frames; B = 60 * SR
    e = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(HERE / 'build/premix.wav'), '-af', 'ebur128', '-f', 'null', '-'], capture_output=True).stderr.decode(); I = float(e[e.rindex('I:') + 2:].split()[0]); G = 10 ** ((-16 - I) / 20); q = int(.004 * SR); PAD = 4 * q; least = 1.; top = 0.
    with sf.SoundFile(HERE / 'build/premix.wav') as src, sf.SoundFile(HERE / 'build/mix.wav', 'w', SR, 2, subtype='PCM_24') as o:
        for a in range(0, n, B): i, j = max(0, a - PAD), min(n, a + B + PAD); src.seek(i); y = src.read(j - i, dtype='float32') * G; g = uniform_filter1d(np.minimum(1, CEIL / np.maximum(maximum_filter1d(np.abs(y).max(1), 2 * q + 1), 1e-6)), 2 * q + 1); y = (y * g[:, None])[a - i:min(n, a + B) - i]; o.write(y); least = min(least, float(g.min())); top = max(top, float(np.abs(y).max()))
    return I, top, least
def main():
    """The mix, a minute at a time, because three quarters of an hour of sound do not fit in memory at once. Slow levels are kept at 100 a second."""
    v, r = sf.read(HERE / 'build/voice.wav', dtype='float32'); assert r == SR; n = math.ceil(TOTAL * 30) * SR // 30; total = n / SR; v = np.pad(v, (0, max(0, n - len(v))))[:n]; HOP = SR // 100; K = n // HOP + 1; B = 60 * SR
    H = compose(); m = play(total)[:n]; print(len(EV), 'notes', flush=True)
    for t in STOPS: i, w = int(t * SR), int(.5 * SR); m[i:i + w] *= (np.linspace(1, 0, w)[:, None] ** 3).astype('f4'); j = i + w; nx = min([c[0] for c in CUES if c[0] > t + .05] + [total]); m[j:int(nx * SR) - 200] = 0.              # the line stops, and so does the band
    x = effects(total, H)[:n]; print('effects', flush=True)
    def level(a): q = len(a) // HOP; z = a[:q * HOP].astype('f4'); z = (z.reshape(q, -1) ** 2).mean(1); return np.append(z, np.zeros(K - q))
    f = lambda a, s_: sosfiltfilt(butter(1, 1 / s_, 'low', fs=100, output='sos'), a); talk = level(v) > .012 ** 2 / 6; env = np.convolve(talk, np.ones(5) / 5, 'same') > .1; duck = np.clip(f(env.astype(float), .6) * 1.35, 0, 1); lm = level(m); lv = np.sqrt(np.maximum(f(lm, 1.8), 0)) + 1e-5; ride = np.clip((np.median(lv[lv > .001]) / lv) ** .6, .3, 4.); ride *= .050 / np.sqrt((lm * ride ** 2)[lm > .002 ** 2].mean())
    t = tt(1.3); ir = rng.normal(size=(len(t), 2)) * np.exp(-t * 6)[:, None]; ir = sosfilt(butter(1, (250, 5200), 'band', fs=SR, output='sos'), ir, axis=0); ir = (ir / np.sqrt((ir ** 2).sum(0))).astype('f4'); hp = butter(2, 70, 'high', fs=SR, output='sos'); zi = np.zeros((hp.shape[0], 2)); tail = np.zeros((2, len(ir) - 1, 2), 'f4'); S2 = np.zeros((3, K)); at = np.arange(K) * HOP
    with sf.SoundFile(HERE / 'build/premix.wav', 'w', SR, 2, subtype='FLOAT') as o:
        for a in range(0, n, B):
            b = min(n, a + B); q = np.arange(a, b); up = lambda z: np.interp(q, at, z).astype('f4')[:, None]; d = up(duck); vv, zi = sosfilt(hp, v[a:b], zi=zi); W = []
            for j, (src, wet, g) in enumerate(((m[a:b] * up(ride), .15, 1.22 - .93 * d), (x[a:b], .08, 2.5 * (1. - .42 * d)))):
                y = np.stack([fftconvolve(src[:, c], ir[:, c]) for c in (0, 1)], 1).astype('f4'); y[:len(tail[j])] += tail[j][:len(y)]; tail[j][:] = 0; e = y[b - a:]; tail[j][:len(e)] = e; W.append((src + wet * y[:b - a]) * g)
            y = vv[:, None].astype('f4') + W[0] + W[1]; y *= np.minimum(1, np.minimum((q + 1) / (.05 * SR), (n - q) / (.8 * SR)))[:, None].astype('f4'); o.write(y)
            for j, z in enumerate((vv, W[0], W[1])): l = level(z); i = a // HOP; h = (b - a) // HOP; S2[j, i:i + h] = l[:h]
    I, top, least = master()
    print(f'{I:.1f} LUFS before gain, peak {top:.2f}, least gain {least:.2f}'); R = lambda z: 10 * np.log10(z.mean() + 1e-12) if len(z) else -99
    for c in range(15): S_ = [s for s in T['shots'] if s['id'][:2] == f'{c:02}']; i, j = int(S_[0]['start'] * 100), int(S_[-1]['end'] * 100); k = talk[i:j]; print(f'{c:02} voice {R(S2[0, i:j][k]):6.1f}  music under it {R(S2[1, i:j][k]):6.1f}  effects under it {R(S2[2, i:j][k]):6.1f}  music alone {R(S2[1, i:j][~k]):6.1f}  effects alone {R(S2[2, i:j][~k]):6.1f}')
if __name__ == '__main__': print(master()) if sys.argv[1:] == ['master'] else main()
