"""The sound: one beat of 110 from the first second, a band that is only as full as the ribbon is high, and two silences.

The band listens to the same number that moves the ribbon. When somebody presses well, everybody plays; when they tire, the players drop out one after
the other; and when they stop, so does the music.
"""
import subprocess as sp
from concurrent.futures import ProcessPoolExecutor
import numpy as np, soundfile as sf
from band import *
from beats import *
TL = timeline(); DUR = TL['duration']; L = int(round(DUR * SR)); N = {}; C_ = cues(); B = TL['by']; R = np.random.default_rng(8)
P_ = np.load(HERE / 'build/cloth.npz')['P']; wind = lambda t: float(P_[min(max(int(t * FPS), 0), len(P_) - 1)])
def note(layer, t, k, v, l):
    if 0 <= t < DUR and v > 3: N.setdefault(layer, []).append((float(t), midi(k), int(np.clip(v, 1, 120)), float(l)))
CH = {'F': (41, (57, 60, 65, 69)), 'Dm': (38, (57, 62, 65, 69)), 'Bb': (46, (58, 62, 65, 70)), 'C': (48, (55, 60, 64, 67)), 'Gm': (43, (58, 62, 67, 70)), 'Am': (45, (57, 60, 64, 69)), 'C7': (36, (58, 60, 64, 67))}
LOOP = ('F', 'F', 'Dm', 'Dm', 'Bb', 'Gm', 'C', 'C7'); BAR = 4
TUNE = [(0, 'C5', 1.5), (1.5, 'A4', .5), (2, 'C5', 1), (3, 'D5', 1), (4, 'F5', 3), (8, 'E5', 1.5), (9.5, 'D5', .5), (10, 'C5', 1), (11, 'A4', 1), (12, 'D5', 3), (16, 'D5', 1.5), (17.5, 'C5', .5), (18, 'Bb4', 1), (19, 'D5', 1), (20, 'G5', 2), (22, 'F5', 1), (23, 'D5', 1), (24, 'E5', 2), (26, 'G5', 1), (27, 'E5', 1), (28, 'C5', 3)]
def beats_in(a, b): return range(int(math.ceil(a / BEAT - 1e-6)), int(math.floor(b / BEAT - 1e-6)) + 1)
QUIET = [(C_['halt'], C_['again']), (C_['analyse'], C_['resume']), (C_['enough'], DUR)]                                  # nothing plays here
def silent(t): return any(a + .02 < t < b - .02 for a, b in QUIET)
def talk(t): return any(l['start'] - .1 < t < l['end'] + .1 for s in TL['shots'] for l in s['lines'])
TICK = []; KICK = []; CLAP = []; HAT = []
def music():
    n = int(DUR / BEAT); t0 = C_['title']
    for k in range(n + 1):
        t = k * BEAT
        if silent(t): continue
        TICK.append((t, 1. if not pressing(t) else .45)); nm = LOOP[(k // BAR) % 8]; root, ch = CH[nm]; j = k % BAR
        if not pressing(t):
            title = t0 - .1 < t < B['title'].end; body = t > C_['land'] - .1
            if body and j == 0: note('bass', t, root, 70 if title else 52, BEAT * (1.7 if title else 2.6))
            if body and j == 2: note('bass', t + (0 if title else 0), root + 7, 58 if title else 34, BEAT * 1.4)
            if title: KICK.append((t, .8)); (j % 2 == 1) and CLAP.append((t, .8)); [note('piano', t + BEAT * .5, q, 62, BEAT * .4) for q in ch]; HAT.extend(((t, .5), (t + BEAT / 2, .8)))
            elif t > B['call'].start and j in (0, 2) and (k // BAR) % 2 == 0: [note('rhodes', t + (.012 * i), q, 34 if j == 0 else 26, BEAT * 1.8) for i, q in enumerate(ch[:3])]
            if t > B['hands'].start and j == 3 and (k // BAR) % 2 == 1: note('rhodes', t, ch[3], 36, BEAT * .9)
            continue
        p = wind(t); hush = .82 if talk(t) else 1.; full = ss(.18, .85, p); KICK.append((t, .85))
        note('bass', t, root if j in (0, 3) else root + (7 if j == 2 else 0), (64 + 14 * p) * (1 if j != 1 else .75), BEAT * .82); (j == 3) and note('bass', t + BEAT / 2, root + 5, 52, BEAT * .4)
        if p > .20: HAT.extend(((t, .35 * full), (t + BEAT / 2, .8 * full)))
        if p > .32 and j % 2 == 1: CLAP.append((t, .55 + .45 * full))
        if p > .26: [note('piano', t + (BEAT / 2 if j in (0, 2) else 0), q, (36 + 30 * full) * hush, BEAT * (.42 if j != 3 else .8)) for q in ch]
        if p > .46 and j == 0: [note('organ', t, q, 44 * full * hush, BEAT * 3.9) for q in ch]
        if p > .62 and j == 0: [note('strings', t, q + 12, 46 * full * hush, BEAT * 4.0) for q in (ch[1], ch[3])]
    def tune(a, b, layer, v, shift=0):
        """The tune, on the bar lines of the loop."""
        k0 = int(math.ceil(a / BEAT / 32 - 1e-6)) if False else None; s = math.ceil(a / BEAT - 1e-6)
        for k in range(s, int(b / BEAT) + 1):
            for q, key, l in TUNE:
                if k % 32 == int(q): t = (k + q - int(q)) * BEAT; (t < b and not silent(t) and wind(t) > .40) and note(layer, t, midi(key) + shift, v, l * BEAT * .92)
    tr = B['truth']; tune(C_['title'], B['title'].end, 'clarinet', 60); tune(T('beat', B['beat'].e(4)), C_['halt'], 'clarinet', 58); tune(T('stop', B['stop'].e(4)), T('fears', .4), 'clarinet', 50); tune(T('tired', B['tired'].e(3) + 1.), T('tired', B['tired'].e(4) + 1.5), 'clarinet', 58); a = T('truth', tr.e(3)); tune(a, C_['enough'], 'trumpet', 72); tune(a, C_['enough'], 'clarinet', 60, -12); tune(a + 8 * BEAT, C_['enough'], 'violin', 58, 12)
    for a in (C_['title'],): [note('clarinet', a + (i + .5) * BEAT / 1. * .5, k, 58, .22) for i, k in enumerate(('C5', 'D5', 'F5', 'A5', 'G5', 'F5'))] if not any(x[0] < a + 2 and x[0] > a for x in N.get('clarinet', [])) else None
    for q in (C_['halt'], C_['analyse']):                                                                        # one after the other they notice, and leave off
        nm = LOOP[(int(q / BEAT) // BAR) % 8]; ch = CH[nm][1]; note('bass', q + BEAT * .4, CH[nm][0], 44, .5); note('piano', q + BEAT * .9, ch[2], 34, .5); note('piano', q + BEAT * 1.6, ch[1], 24, 1.0)
    e = B['end']; t = e.start + .3                                                                              # nobody has to hurry any more
    for i, (nm, tops) in enumerate((('Bb', (74, 77)), ('F', (72, 77)), ('Gm', (74, 70)), ('C', (72, 76)), ('F', (77, 81)), ('Dm', (77, 74)), ('Bb', (74, 77)), ('C', (76, 79)), ('F', (77, 72)))):
        a = t + 2.9 * i
        if a > DUR - 3.2: break
        r, ch = CH[nm]; note('soft', a, r, 40, 2.8); [note('soft', a + .35 * (j + 1), q, 30, 2.4) for j, q in enumerate(ch[:3])]; [note('soft', a + 1.45 + .7 * j, q, 38, 1.8) for j, q in enumerate(tops)]
    q = DUR - 2.0; [note('soft', q + .05 * j, k, 40, 2.) for j, k in enumerate((41, 57, 60, 65, 72))]
PROG = dict(bass=(32, 0., -20), piano=(0, -.28, -25), rhodes=(4, -.2, -27), organ=(16, .3, -30), strings=(48, .15, -29), clarinet=(71, .25, -25), trumpet=(56, -.15, -24), violin=(40, .35, -29), soft=(0, -.1, -24))
def even(x, dbfs):
    e = np.sqrt((x[:, :x.shape[1] // 2400 * 2400] ** 2).mean(0).reshape(-1, 2400).mean(1)); e = e[e > e.max(initial=0) * .06]; return x * (db(dbfs) / np.sqrt((e ** 2).mean()) if len(e) else 0.)
def layer(a): nm, notes = a; prog, p, lv = PROG[nm]; x = play((prog, notes, DUR)); g = np.array([[np.cos((p + 1) * np.pi / 4)], [np.sin((p + 1) * np.pi / 4)]]) * 1.414; return even(x * g, lv)

# ---------------------------------------------------------------- the beat, and the room
rnd = lambda d: R.normal(0, 1, len(tt(d)))
def tick(): t = tt(.09); return (np.sin(2 * np.pi * 1180 * t) * np.exp(-t * 90) + .6 * np.sin(2 * np.pi * 760 * t) * np.exp(-t * 70) + .25 * bp(rnd(.09), 900, 5000) * np.exp(-t * 160))
def kick(): t = tt(.24); return np.sin(2 * np.pi * (52 * t + 3.6 * (1 - np.exp(-t * 34)))) * np.exp(-t * 15) + .10 * bp(rnd(.24), 200, 2500) * np.exp(-t * 90)
def clap(): return add(*(np.pad(bp(rnd(.18), 800, 5200) * np.exp(-tt(.18) * 34), (int(a * SR), 0)) for a in (0, .009, .019)))
def hat(): t = tt(.06); return bp(rnd(.06), 5000, 13000) * np.exp(-t * 80)
def press_(): t = tt(.30); return bp(rnd(.30), 120, 900) * np.sin(np.pi * t / .3) ** 2 + .5 * np.sin(2 * np.pi * 70 * t) * np.exp(-t * 16)
def plump(): t = tt(.5); return np.sin(2 * np.pi * (60 * t + 2.2 * (1 - np.exp(-t * 22)))) * np.exp(-t * 11) + .55 * bp(rnd(.5), 150, 1600) * np.exp(-t * 14)
def slide(d=.6): t = tt(d); return bp(rnd(d), 500, 3500) * np.sin(np.pi * t / d) ** 1.5 * (1 + .4 * np.sin(2 * np.pi * 37 * t))
def tone(f, d, k=0.): t = tt(d); return fade(sum(np.sin(2 * np.pi * q * t) for q in np.atleast_1d(f)) * np.exp(-t * k), .008, .02)
def gasp_(): d = .62; t = tt(d); return bp(rnd(d), 350, 2600) * np.sin(np.pi * t / d) ** .8 * (.5 + .5 * np.sin(2 * np.pi * 31 * t))
def step_(g=1.): t = tt(.16); return bp(rnd(.16), 90, 1300) * np.exp(-t * 34) + .8 * np.sin(2 * np.pi * 92 * t) * np.exp(-t * 32)
def latch(): return add(bp(rnd(.05), 900, 6000) * np.exp(-tt(.05) * 110), np.pad(tone([310, 690], .22, 18) * .5, (int(.05 * SR), 0)), np.pad(bp(rnd(.09), 300, 3000) * np.exp(-tt(.09) * 50), (int(.13 * SR), 0)))
def world():
    n = L + 2 * SR; o = np.zeros((2, n)); k = np.arange(n) / SR
    def put(x, t, g, p=0.): i = max(int(round(t * SR)), 0); x = np.asarray(x) / max(np.abs(x).max(), 1e-9); y = pan(x * g, p)[:, :max(n - i, 0)]; o[:, i:i + y.shape[1]] += y
    air = np.stack([bp(R.normal(0, 1, n), 90, 700) for _ in range(2)]); o += air / rms(air) * db(-58)
    f = np.interp(k, np.arange(len(P_)) / FPS, P_); w = np.stack([bp(R.normal(0, 1, n), 260, 2400) for _ in range(2)]); beat_ = .62 + .38 * np.cos(2 * np.pi * (k / BEAT - .25)); o += w / rms(w) * db(-37) * f ** 1.4 * beat_                                                     # the silk
    a, b, c, d = tick(), kick(), clap(), hat(); q = press_()
    for t, v in TICK: put(a, t - .001, .085 * v, .08)
    for t, v in KICK: put(b, t, .19 * v)
    for t, v in CLAP: put(c, t, .055 * v, .22)
    for t, v in HAT: put(d, t, .020 * v, -.35)
    for t in presses(): put(q, t - .16, .075 * strength(t), -.1)
    for h in (C_['halt'], C_['analyse'], C_['enough']): put(slide(1.3), h + .75, .040, .15)
    put(plump(), C_['land'], .30, -.05); put(slide(.45), C_['land'] - .5, .02, -.05); put(slide(.7), C_['call'] - .65, .05, -.5); put(tone([660, 990], .07, 20), C_['call'] + .55, .05, -.4)
    t = C_['call'] + 1.4
    while t < C_['ring'] - .3: put(bp(tone([425.], 1.0), 300, 3400), t, .018, -.4); t += 2.
    s = B['call']; g = s.start + s.c(4) + .15; put(gasp_(), g, .085, 0.); put(gasp_()[:int(.45 * SR)], g + .72, .03, 0.)
    s = B['hands']; put(press_(), s.start + s.w(0, 'middle') + .15, .10); put(press_(), s.start + s.c(0, 1) + .45, .09); put(press_(), s.start + s.c(2) + .9, .12); put(tone([880.], .10, 30) , s.start + s.c(2) + .3, .015, -.4)
    x = C_['change']; put(slide(.4), x - .5, .05, .3); put(slide(.4), x + .1, .04, -.3)
    s = B['box']; put(slide(.9), s.start, .05, .5); put(latch(), s.start + s.c(0, 1), .08, .45); [put(tone([1046.5], .11), s.start + s.c(0, 1) + .7 + .2 * i, .03, .45) for i in range(2)]; [put(slide(.35), s.start + s.c(1, 1) + .8 + .75 * i, .045, .1) for i in range(2)]
    t = C_['analyse'] + .8
    while t < C_['shock'] - .5: put(tone([1046.5], .09), t, .028, .45); t += 1.0
    put(add(tone([90., 61.], .30, 14), bp(rnd(.05), 800, 7000) * np.exp(-tt(.05) * 90) * .5), C_['shock'], .22, 0.)
    d = C_['door']; [put(step_(), d - 2.6 + .43 * i, .030 + .012 * i, .42) for i in range(8)]; put(latch(), d + .75, .16, .30)
    for i in range(7): put(step_(), d + 2.5 + .40 * i, .10 - .005 * i, .28 - .05 * i)
    s = B['end']; put(plump(), s.start + s.e(3) + .52, .13)
    return (o + room(o, 1.1, 180, 7000, 3) * .24)[:, :L]
def duck(v, depth=.85): e = np.sqrt(np.maximum(flt(v ** 2, 2.0, 'low', 1), 0)); e = np.maximum(e, np.roll(e, -int(.12 * SR))); return 1 / (1 + e / .05 * depth)
def limit(x, top=.70):
    from scipy.ndimage import maximum_filter1d, uniform_filter1d
    p = maximum_filter1d(np.abs(x).max(0), 481); return x * uniform_filter1d(np.minimum(1, top / np.maximum(p, 1e-9)), 481)
def master(x, lufs=-16.):
    k = np.arange(L) / SR; x = x * np.minimum(k / .02, 1) * np.clip((DUR - k) / .4, 0, 1)
    for _ in range(3):
        sf.write(HERE / 'build/premix.wav', x.T, SR, 'FLOAT'); e = sp.run(['ffmpeg', '-hide_banner', '-i', str(HERE / 'build/premix.wav'), '-af', 'ebur128', '-f', 'null', '-'], capture_output=True).stderr.decode(errors='replace'); I = float(e[e.rindex('Summary:'):].split('I:')[1].split()[0]); x = limit(x * db(lufs - I))
        if abs(lufs - I) < .15: break
    sf.write(HERE / 'build/mix.wav', x.T, SR, 'PCM_24'); (HERE / 'build/premix.wav').unlink(); print(f'mix: {DUR:.1f} s, last correction {lufs - I:+.1f} dB, peak {np.abs(x).max():.2f}')
if __name__ == '__main__':
    NOTE.update(Bb=10, Eb=3); music(); v, _ = sf.read(HERE / 'build/voice.wav'); v = np.pad(v, (0, max(L - len(v), 0)))[:L]; v = flt(v, 65, 'high'); v = v / rms(v[np.abs(v) > .01]) * db(-19); hall = room(np.stack([v, v]), .7, 250, 6000, 11)
    with ProcessPoolExecutor(4) as ex: j = ex.map(layer, N.items()); n = world(); m = sum(j)
    k = np.arange(L) / SR; gate = np.ones(L)
    for h in (C_['halt'], C_['analyse'], C_['enough']): u = np.clip((k - h - 1.6) / .5, 0, 1); e = next(b for a, b in QUIET if a == h); e = B['end'].start if h == C_['enough'] else e; gate *= np.where(k < e - .01, 1 - u, 1.)                         # the last notes die away, and then it is really quiet
    m = m + room(m, 1.0, 180, 6000, 5) * .20; m *= gate; d = duck(v, .62); x = m * d + n * (.6 + .4 * d) + np.stack([v, v]) + hall * .07
    said = np.abs(v) > .01; q = lambda y: round(20 * np.log10(rms(y)), 1); print('voice', q(v[said]), '| music under it', q((m * d)[:, said]), '| noises', q(n)); master(x)
