"""One tune through a century and a half: "Au clair de la lune", the song of the first recording, arranged in the manner of each age.

arrange(style, seconds) returns a list of layers (name, program, notes, pan, gain, level) for the sound font; synths(style, seconds) adds what is
made of sine waves. band(style, seconds) plays it all and returns stereo at 48 kHz, without the marks that an old machine would leave.
"""
import numpy as np
from band import *
# (beat, length, semitones above the key note)
A = [(0, 1, 0), (1, 1, 0), (2, 1, 0), (3, 1, 2), (4, 2, 4), (6, 2, 2), (8, 1, 0), (9, 1, 4), (10, 1, 2), (11, 1, 2), (12, 4, 0)]
B = [(0, 1, 2), (1, 1, 2), (2, 1, 2), (3, 1, 2), (4, 2, -3), (6, 2, -3), (8, 1, 2), (9, 1, 0), (10, 1, -1), (11, 1, -3), (12, 4, -5)]
TUNE = [(b + 16 * i, l, s) for i, P in enumerate((A, A, B, A)) for b, l, s in P]      # 64 beats
CH = {'': (0, 4, 7), 'm': (0, 3, 7), '7': (0, 4, 10), 'M7': (0, 4, 7, 11), 'm7': (0, 3, 7, 10), '6': (0, 4, 7, 9), '9': (0, 4, 10, 14)}
# two chords a bar: (steps above the key note, kind)
PLAIN = [(0, ''), (0, ''), (0, ''), (7, '7'), (9, 'm'), (7, '7'), (0, ''), (0, '')]; PLAINB = [(7, ''), (7, ''), (2, 'm'), (2, 'm'), (7, ''), (2, '7'), (7, ''), (7, '7')]
JAZZ = [(0, 'M7'), (9, 'm7'), (4, 'm7'), (2, 'm7'), (9, 'm7'), (7, '9'), (0, '6'), (7, '7')]; JAZZB = [(2, 'm7'), (7, '9'), (2, 'm7'), (9, 'm7'), (11, 'm7'), (2, '9'), (7, 'M7'), (7, '7')]
POP = [(9, 'm7'), (5, 'M7'), (0, ''), (7, ''), (9, 'm7'), (7, ''), (5, 'M7'), (0, '')]; POPB = [(2, 'm7'), (7, ''), (5, 'M7'), (5, 'M7'), (7, ''), (2, 'm7'), (7, ''), (7, '')]
STYLE = dict(library=(104, 60, 'jazz'), musicbox=(66, 60, 'plain'), rag=(176, 60, 'plain'), dance=(168, 58, 'jazz'), cool=(116, 58, 'jazz'), bossa=(132, 60, 'jazz'), pulse=(112, 57, 'pop'), pads=(92, 60, 'pop'), synthpop=(118, 57, 'pop'), house=(124, 57, 'pop'), orchestra=(72, 55, 'plain'), lofi=(80, 58, 'jazz'), piano=(58, 60, 'jazz'), finale=(148, 60, 'jazz'), trio=(138, 58, 'jazz'))
def chords(kind): a, b = dict(plain=(PLAIN, PLAINB), jazz=(JAZZ, JAZZB), pop=(POP, POPB))[kind]; return a + a + b + a
LEVEL = dict(bass=-23, tuba=-24, kit=-28, shaker=-34, congas=-29, rim=-33, saxes=-28, low=-26, timpani=-27, pad=-29, harmonium=-33)      # how loud each player is, in decibels; those who have the tune are at -21
def even(x, dbfs):
    """A layer at its level, measured only where it plays. The instruments of the sound font differ by more than twenty decibels."""
    e = np.sqrt((x[:, :x.shape[1] // 2400 * 2400] ** 2).mean(0).reshape(-1, 2400).mean(1)); e = e[e > e.max(initial=0) * .06]; return x * (db(dbfs) / np.sqrt((e ** 2).mean()) if len(e) else 0.)
def arrange(style, secs, seed=1):
    bpm, key, kind = STYLE[style]; q = 60 / bpm; H = chords(kind); N = int(secs / q) + 2; R = np.random.default_rng(seed); L = {}
    leads = set(); swing = dict(library=.62, dance=.64, cool=.66, lofi=.60, trio=.66, finale=.64, rag=.5).get(style, .5)
    def T(b): i = np.floor(b); f = b - i; return (i + (f / .5 * swing if f <= .5 else swing + (f - .5) / .5 * (1 - swing))) * q
    def put(name, prog, b, k, v, l, p=0., g=1.):
        if 0 <= b < N and T(b) < secs: L.setdefault((name, prog, p, g), []).append((T(b) + R.uniform(0, .008), int(k), float(np.clip(v + R.normal(0, 3), 8, 127)), l * q))
    def tune(name, prog, up=0, v=80, legato=.92, p=0., g=1., every=1, fancy=0., only=None):
        leads.add(name)
        for r in range(0, N // 64 + 1):
            for i, (b, l, s) in enumerate(TUNE):
                if only and int(b // 16) not in only: continue
                b_ = b + 64 * r; put(name, prog, b_, key + up + s, v, l * legato, p, g)
                if fancy and l >= 1 and R.random() < fancy: put(name, prog, b_ + .5, key + up + s + R.choice([2, 4, -1 if s else 2]), v - 14, .4, p, g)
    def harmony(b): r, k = H[int(b // 2) % 32]; return r, CH[k]
    beats = range(N)
    def voicing(r, c, lo): return sorted((key + r + x - lo) % 12 + lo for x in c)
    if style == 'library':
        tune('vibes', 11, 12, 70, 1.1, .25); [put('bass', 32, b, key - 24 + harmony(b)[0] % 12 + (7 if b % 4 == 2 else 0), 76, .8) for b in beats if b % 2 == 0]
        [put('pizz', 45, b + .5, x, 46, .3, -.3) for b in beats if b % 2 for x in voicing(*harmony(b), 60)]; [put('kit', 128, b + o, k, v, .1) for b in beats for k, o, v in ((42, 0, 26), (42, .5, 16)) if b % 2 or o]
    if style == 'musicbox':
        tune('box', 10, 12, 62, 1.3); [put('box', 10, b + .5 * i, x + 12, 34, .9) for b in beats if b % 2 == 0 for i, x in enumerate(voicing(*harmony(b), 60)[:3])]; [put('harmonium', 20, b, x, 30, 2.02, 0., .5) for b in beats if b % 2 == 0 for x in [key - 12 + harmony(b)[0] % 12, *voicing(*harmony(b), 52)[:2]]]
    if style == 'rag':
        tune('clarinet', 71, 12, 88, .8, fancy=.5); tune('piano', 3, 12, 74, .6, fancy=.7)
        for b in beats: r, c = harmony(b); put('tuba', 58, b, key - 24 + (r % 12) + (0 if b % 2 == 0 else 7 - 12 * (r % 12 > 4)), 92, .5) if b % 2 == 0 else [put('banjo', 105, b, x, 74, .3) for x in voicing(r, c, 58)]
        [put('piano', 3, b, x, 62, .3) for b in beats if b % 2 for x in voicing(*harmony(b), 55)]; [put('kit', 128, b, 76 if b % 4 else 77, 46, .1) for b in beats if b % 2]
    if style in ('dance', 'finale'):
        tune('clarinet', 71, 12, 78, .9, .35, .9, fancy=.35); tune('trumpet', 59, 0, 74, .85, -.3, .9, only=(1, 3) if style == 'dance' else None)
        for b in beats:
            r, c = harmony(b); put('bass', 32, b, key - 24 + (r + (0, c[1], c[2], 9)[b % 4]) % 12, 90, .85); [put('guitar', 26, b, x, 44, .22, .4) for x in voicing(r, c, 53)]
            if b % 4 == 0: [put('saxes', 65 if i % 2 else 66, b, x, 50, 1.7, -.45 + .25 * i, .8) for i, x in enumerate(voicing(r, c, 55))]
            if b % 4 == 2: r2, c2 = harmony(b); [put('saxes', 65 if i % 2 else 66, b + .5, x, 50, 1.2, -.45 + .25 * i, .8) for i, x in enumerate(voicing(r2, c2, 55))]
            put('kit', 128, b, 51, 48, .2); put('kit', 128, b + .5, 51, 32, .2) if b % 2 else None; put('kit', 128, b, 38 if b % 2 else 36, 26 if b % 2 else 40, .1)
        if style == 'finale': tune('strings', 48, 12, 62, 1., 0., .8); tune('flute', 73, 24, 56, .8, .5, .7)
    if style in ('cool', 'trio'):
        walk = 0; tune('vibes' if style == 'cool' else 'clarinet', 11 if style == 'cool' else 71, 12, 66 if style == 'cool' else 80, 1.2 if style == 'cool' else .9, .3, fancy=.3)
        for b in beats:
            r, c = harmony(b); root = key - 24 + r % 12; put('bass', 32, b, root + (0, c[1], c[2], 11 if b % 4 == 3 else 9)[b % 4], 92 if b % 2 == 0 else 84, .95)
            if R.random() < .55 or b % 4 == 1: [put('piano', 0, b + (.5 if b % 2 else 0), x, 46, .35 if R.random() < .6 else 1.2, -.3) for x in voicing(r, c, 56)]
            put('kit', 128, b, 51, 52, .2, .2); put('kit', 128, b + .5, 51, 34, .2, .2) if b % 2 else None; put('kit', 128, b, 44, 44, .1, .2) if b % 2 else None
            if R.random() < .25: put('kit', 128, b + .5, 38, 24, .1, .2)
    if style == 'bossa':
        tune('flute', 73, 12, 74, .95, .5, fancy=.25)
        for b in beats:
            r, c = harmony(b); V = voicing(r, c, 57)
            put('bass', 32, b, key - 24 + r % 12 + (7 if b % 2 else 0), 84, .8 if b % 2 == 0 else .4); [put('guitar', 24, b + o, x, 60, .4, -.55) for o in ((0, .5) if b % 4 in (0, 3) else (.5,)) for x in V]
            [put('shaker', 128, b + o, 70, 40 - 14 * (o == .5), .1, .85, 1.2) for o in (0, .5)]; [put('congas', 128, b + o, k, v, .1, -.85, 1.1) for o, k, v in ((0, 64, 50), (.5, 63, 66)) if b % 2]; put('rim', 128, b + (.5 if b % 4 == 1 else 0), 37, 46, .1, .15) if b % 4 in (0, 1, 3) else None
            if b % 8 == 0: [put('organ', 16, b, x, 34, 3.8, 0., .6) for x in V]
    if style == 'pulse':
        [put('kit', 128, b, 36, 60, .1) for b in beats if b % 4 == 0]; [put('kit', 128, b + o, 42, 26, .1, .4) for b in beats for o in (.25, .5, .75) if (b + int(o * 4)) % 3]
    if style == 'pads':
        tune('epiano', 5, 12, 62, 1.1, .2)
        for b in beats:
            r, c = harmony(b); [put('pad', 89, b, x, 50, 2.05, -.5 + .33 * i) for i, x in enumerate(voicing(r, c, 55))] if b % 2 == 0 else None; put('bass', 38, b, key - 24 + r % 12, 74, .4 if b % 2 else .9)
            put('kit', 128, b, 36, 64, .1) if b % 4 == 0 else None; put('kit', 128, b, 40, 50, .1) if b % 4 == 2 else None; [put('kit', 128, b + o, 42, 28, .1, .4) for o in (0, .5)]
    if style == 'synthpop':
        tune('lead', 80, 12, 58, .8, .2, .55)
        for b in beats:
            r, c = harmony(b); V = voicing(r, c, 60); [put('bass', 38, b + o, key - 24 + r % 12 + (12 if o else 0), 86, .35) for o in (0, .5)]; [put('arp', 81, b + .25 * i, V[(i + b) % len(V)] + 12 * ((i + b) % 2), 40, .2, -.5 + .33 * i, .6) for i in range(4)]
            put('kit', 128, b, 36, 92, .1) if b % 2 == 0 else put('kit', 128, b, 40, 88, .1); [put('kit', 128, b + o, 42, 40, .1, .3) for o in (0, .5)]
    if style == 'house':
        tune('lead', 81, 12, 62, .6, .15, .55, only=(1, 3))
        for b in beats:
            r, c = harmony(b); V = voicing(r, c, 60); put('kit', 128, b, 36, 104, .1); put('kit', 128, b + .5, 46, 56, .1, .2); put('kit', 128, b, 39, 74, .1) if b % 2 else None; put('bass', 38, b + .5, key - 24 + r % 12, 96, .4)
            [put('piano', 2, b + o, x + 12 * (i == 0), 82, .22, -.2) for o in ((0, .75) if b % 2 == 0 else (.5,)) for i, x in enumerate(V)]; [put('pad', 50, b, x, 40, 2.05, .3, .7) for x in V] if b % 2 == 0 else None
    if style == 'orchestra':
        tune('horns', 60, -12, 86, 1., -.35); tune('violins', 48, 12, 70, 1., .3, only=(1, 2, 3))
        for b in beats:
            r, c = harmony(b); [put('low', 48, b + o, key - 24 + r % 12, 78, .22, .35) for o in (0, .25, .5, .75)]; [put('mid', 49, b, x, 56, 2.0, .1) for x in voicing(r, c, 55)] if b % 2 == 0 else None; put('timpani', 47, b, key - 24 + r % 12, 74, .9) if b % 4 == 0 else None
            if b % 16 == 15: [put('timpani', 47, b + i / 6, key - 24 + 7, 40 + 7 * i, .2) for i in range(6)]
    if style == 'lofi':
        tune('epiano', 4, 0, 58, 1.2, .25, fancy=.2)
        for b in beats:
            r, c = harmony(b); [put('epiano2', 4, b, x, 44, 1.9, -.25) for x in voicing(r, c, 54)] if b % 2 == 0 else None; put('bass', 33, b, key - 24 + r % 12, 80, 1.6) if b % 2 == 0 else None
            put('kit', 128, b + (.5 if b % 4 == 2 else 0), 36, 74, .1) if b % 4 in (0, 2) else put('kit', 128, b, 38, 58, .1); [put('kit', 128, b + o, 42, 34 - 12 * (o > 0), .1, .2) for o in (0, .5)]
    if style == 'piano':
        tune('piano', 0, 12, 60, 1.05)
        for b in beats:
            r, c = harmony(b)
            if b % 2 == 0: V = voicing(r, c, 50); put('piano', 0, b, key - 24 + r % 12, 46, 2.); [put('piano', 0, b + .5 * (i + 1), x, 36, 1.4) for i, x in enumerate(V[:3])]
    return [(name, prog, notes, p, g, LEVEL.get(name, -21 if name in leads else -28)) for (name, prog, p, g), notes in L.items()]
def synths(style, secs):
    """Layers made of nothing but arithmetic, for the ages that could do that: a list of (sound, pan, gain, start)."""
    bpm, key, kind = STYLE[style]; q = 60 / bpm; H = chords(kind); out = []
    if style == 'pulse':
        for i in range(int(secs / (q / 4))):
            r, k = H[int(i // 8) % 32]; V = CH[k]; f = hz(key + r + V[(i * 3) % len(V)] + 12 * ((i // 2) % 2)); t = tt(.13); out.append((np.sign(np.sin(2 * np.pi * f * t)) * np.exp(-t * 26) * .20 * (1 if i % 4 == 0 else .55), .7 * np.sin(i * 1.7), .5, i * q / 4))
        for r in range(int(secs / (64 * q)) + 1): out += [(np.sin(2 * np.pi * hz(key + 12 + s) * tt(l * q * .9)) * np.exp(-tt(l * q * .9) * 2.2) * .5, 0., .55, (b + 64 * r) * q) for b, l, s in TUNE if (b + 64 * r) * q < secs - .1]
    if style in ('pads', 'synthpop'):
        for r in range(int(secs / (64 * q)) + 1): out += [(fm(hz(key + 12 + s), l * q * 1.5, 14 if style == 'pads' else 1, .5 if style == 'pads' else 2.5, 2.4), .15, .16, (b + 64 * r) * q) for b, l, s in TUNE if (b + 64 * r) * q < secs - .1]
    return out
def band(style, secs, seed=1, only=None, skip=()):
    """Everybody together; only and skip name layers."""
    secs = max(secs, .5); o = np.zeros((2, int(round(secs * SR))))
    for name, prog, notes, p, g, l in arrange(style, secs, seed):
        if (only and name not in only) or name in skip: continue
        x = even(play((prog, notes, secs)).astype('f8'), l); m = x.mean(0) if p else None; o += (pan(m, p) if p else x) * g
    if not only:
        for x, p, g, t in synths(style, secs): i = int(t * SR); x = pan(x, p)[:, :o.shape[1] - i] * g * .25; o[:, i:i + x.shape[1]] += x
    return o
