"""The sound: a street that one hears and can't see, a tune whose notes get shorter as the exposures do, shutters, and one note that holds still.

Every chord contains the note D. One quiet D sounds from the moment when the shutter is opened until the end: when everything else is taken away,
it is what is left. The grey chapters have only a piano and low strings, and the other instruments come back with the colours. When all pictures
fall on one plate, everything that has been said and played so far is heard at once.
"""
import subprocess as sp
from concurrent.futures import ProcessPoolExecutor
import numpy as np, soundfile as sf
from band import *
from look import timeline
from scenes import all_beats
TL = timeline(); T = TL['by']; DUR = TL['duration']; L = int(round(DUR * SR)); N = {}
def note(layer, t, k, v, l):
    if 0 <= t < DUR: N.setdefault(layer, []).append((float(t), int(k), int(np.clip(v, 1, 120)), float(l)))
# chords: bass and three voices, and every one has a D (38, 50, 62) in it
C = dict(D=(38, 57, 62, 66), G=(43, 59, 62, 67), Bm=(47, 57, 62, 66), Em=(40, 59, 62, 67), Gm=(43, 58, 62, 64), Bb=(46, 58, 62, 65), As=(45, 57, 62, 64), C=(48, 58, 62, 64), F=(41, 57, 62, 65), Df=(42, 57, 62, 69), Dm=(38, 57, 62, 65), Bo=(47, 56, 62, 65))
BRIGHT = ('D', 'G', 'Bm', 'As', 'G', 'Df', 'Em', 'As'); GREY = ('Dm', 'Bb', 'Gm', 'As', 'F', 'Gm', 'Bo', 'As'); WIDE = ('D', 'Bb', 'G', 'C', 'D', 'Gm', 'F', 'As')
# the tune keeps coming back to a long D, and the other notes walk round it: (key, beats)
TUNE = ((74, 2), (76, .5), (78, .5), (79, .5), (78, .5), (74, 2), (71, 1), (69, 1), (74, 2), (78, .5), (79, .5), (81, 1), (83, .5), (81, .5), (78, 1), (76, 2), (74, 2), (79, .5), (78, .5), (76, .5), (78, .5), (74, 2), (81, 1), (78, 1), (74, 1.5), (76, .5), (74, .5), (71, .5), (69, 1), (76, 1), (73 + 1, 3))
TUNEG = tuple((k - 1 if k in (78, 71, 83) else k, d) for k, d in TUNE)                                # the same in minor
def go(a, b, beat, ch=BRIGHT, how='oom', acc='pizzhi', bass='pizz', tune=None, pad=None, v=1., up=0, tv=56, first=0, rest=2):
    """Bars of four beats from a to b. how: what the accompaniment does in each of them."""
    bar, i = 4 * beat, 0
    while a + i * bar < b - .3:
        x = a + i * bar; c = C[ch[(i + first) % len(ch)]]; end = min(x + bar, b); q = lambda l, t, k, vv, d: t < b - .1 and note(l, t, k, vv * v, min(d, b - t + .25))
        if bass: q(bass, x, c[0] + (12 if c[0] < 40 and bass == 'pizz' else 0), 62, bar * .45); how in ('oom', 'run') and q(bass, x + 2 * beat, c[0] + 7 if c[0] < 45 else c[0] - 5, 48, bar * .4)
        if how == 'oom': [q(acc, x + (1 + 2 * j) * beat, k, 44, beat * .5) for j in (0, 1) for k in c[1:]]
        if how == 'arp': [q(acc, x + j * beat / 2, c[1 + (0, 1, 2, 1, 2, 1, 2, 1)[j]] + (12 if j in (4, 6) else 0), 50 if j % 4 == 0 else 38, beat * .9) for j in range(8)]
        if how == 'run': [q(acc, x + j * beat / 4, c[1 + (0, 1, 2, 1)[j % 4]] + 12 * ((j // 4) % 2), 50 if j % 4 == 0 else 34, beat * .3) for j in range(16)]
        if how == 'trot': [q(acc, x + (j + o) * beat, c[1 + n_], 52 if n_ == 0 else 40, beat * .3) for j in range(4) for o, n_ in ((0, 0), (.5, 1), (.75, 2))]
        if how == 'long': [q(acc, x + .05 * n_, k, 44, bar * 1.05) for n_, k in enumerate(c[1:])]
        if how == 'slow': [q(acc, x + n_ * beat, k + (12 if n_ == 3 else 0), 46 - 3 * n_, bar) for n_, k in enumerate((*c[1:], c[2]))]
        if pad: [q(pad, x, k, 40, bar * 1.04) for k in c[1:]]
        i += 1
    if tune:
        x, n, m = a, 0, 0; U = TUNEG if ch is GREY else TUNE; total = sum(d for _, d in U) * beat
        while x < b - 2 * beat:
            for k, d in U:
                if x + d * beat > b + .1: break
                (n + 1) % (rest + 1) and note(tune, x, k + up, tv * v, d * beat * .96); x += d * beat
            n += 1
            if x + 4 * beat > b: break
def music():
    c = lambda i, l, k=0: T[i].start + T[i].c(l, k); e = lambda i, l: T[i].start + T[i].e(l); s = lambda i: T[i].start; z = lambda i: T[i].end; w = lambda i, l, q, n=0: T[i].start + T[i].w(l, q, n)
    go(c('street', 1, 1) + 1.6, c('street', 3) - .2, 1.3, GREY, 'long', 'strings', 'cello', v=.66); go(c('street', 3), z('street') - .1, .62, GREY, 'slow', 'piano', 'cello', 'clarinet', v=.74, up=-12, tv=46)
    go(s('title') + .2, z('title') + .1, .44, BRIGHT, 'oom', 'pizzhi', 'pizz', 'clarinet', 'strings', v=1.1, tv=70); [note('vibes', s('title') + .2 + .11 * i, k, 64, 3.) for i, k in enumerate((62, 66, 69, 74, 78))]
    go(c('plan', 0), c('plan', 1) - .2, .50, BRIGHT, 'oom', 'pizzhi', 'pizz', None, v=.72)
    go(s('boots') + .2, z('boots') - .2, .48, BRIGHT, 'oom', 'pizzhi', 'pizz', 'clarinet', v=.76, tv=52); go(s('hole') + .2, z('hole') - .1, .52, BRIGHT, 'arp', 'vibes', 'pizz', 'clarinet', v=.70, tv=46, first=2, rest=1)
    go(c('old', 0), c('old', 6) - .4, .56, BRIGHT, 'arp', 'harp', 'cello', 'flute', v=.72, tv=46, rest=1); go(c('old', 6) - .2, w('old', 6, 'Cover'), .78, WIDE, 'long', 'strings', 'cello', 'flute', v=.84, tv=48); go(w('old', 6, 'Cover') + .9, z('old'), .9, WIDE, 'long', 'strings', None, v=.4)
    go(s('bright') + .2, z('bright') - .1, .46, BRIGHT, 'oom', 'pizzhi', 'pizz', None, v=.72); go(s('lens') + .3, c('lens', 5) - .3, .50, BRIGHT, 'arp', 'vibes', 'pizz', 'clarinet', 'strings', v=.72, tv=50, rest=1); go(c('lens', 5) - .1, z('lens') - .3, .60, WIDE, 'arp', 'harp', 'cello', 'flute', v=.72, tv=48)
    go(s('window') + .4, z('window') - .2, 1.55, GREY, 'long', 'piano', 'cello', v=.70); go(s('silver') + .4, c('silver', 1) - .3, 1.0, GREY, 'slow', 'piano', 'cello', v=.70); go(c('silver', 1) - .1, w('silver', 1, 'mercury') - .1, 1.2, GREY, 'long', 'piano', None, v=.56); go(w('silver', 1, 'mercury'), c('silver', 3) - .3, .95, WIDE, 'slow', 'piano', 'cello', None, 'strings', v=.84); go(c('silver', 3) - .1, c('silver', 5) - .3, .80, GREY, 'slow', 'piano', 'cello', v=.66); go(c('silver', 5) - .1, z('silver') - .2, .62, GREY, 'arp', 'piano', 'cello', 'cellohi', v=.72, up=-12, tv=48, rest=1)
    go(s('portrait') + .3, c('portrait', 3) - .3, .64, GREY, 'oom', 'piano', 'cello', None, v=.70); go(c('portrait', 3) - .1, c('portrait', 4) - .3, .58, GREY, 'oom', 'piano', 'cello', 'cellohi', v=.72, up=-24, tv=56); go(c('portrait', 4) - .1, z('portrait') - .1, .46, BRIGHT, 'oom', 'piano', 'cello', None, v=.80)
    go(s('race') + .2, z('race') - .1, .42, GREY, 'arp', 'piano', 'cello', 'cellohi', v=.76, up=-12, tv=50, rest=1); go(s('shutter') + .2, z('shutter') - .1, .36, GREY, 'run', 'piano', 'cello', None, v=.70)
    go(s('horse') + .2, c('horse', 2) - .2, .40, GREY, 'trot', 'piano', 'cello', None, 'strings', v=.86); go(c('horse', 2) - .1, z('horse') - .1, .34, BRIGHT, 'trot', 'piano', 'cello', 'cellohi', v=.84, up=-12, tv=56); go(s('bill') + .2, z('bill') - .2, .44, GREY, 'arp', 'piano', 'cello', v=.64)
    go(s('button') + .2, c('button', 2) - .2, .40, BRIGHT, 'oom', 'piano', 'cello', 'pianohi', v=.80, tv=54); go(c('button', 2) - .1, c('button', 3) - .3, .36, BRIGHT, 'oom', 'piano', 'cello', 'pianohi', v=.92, tv=64); go(c('button', 3) - .1, z('button') - .2, .42, BRIGHT, 'arp', 'piano', 'cello', 'pianohi', v=.72, tv=46, rest=1)
    go(s('grey') + .3, c('grey', 2) - .2, 1.1, GREY, 'slow', 'piano', 'cello', v=.62); go(w('grey', 2, 'Shine') - .1, e('grey', 2) + .7, .46, BRIGHT, 'arp', 'harp', 'cello', 'flute', 'strings', v=.90, tv=58); go(c('grey', 3) - .1, c('grey', 4) - .2, .70, GREY, 'slow', 'piano', 'cello', v=.64); go(c('grey', 4), z('grey') - .2, .50, WIDE, 'arp', 'harp', 'cello', 'clarinet', v=.74, tv=50, rest=1)
    go(s('potato') + .3, w('potato', 1, 'back') - .2, .44, BRIGHT, 'oom', 'pizzhi', 'pizz', 'bassoon', v=.78, up=-24, tv=62); t = c('potato', 2) - .35; go(t, z('potato') + .3, .42, BRIGHT, 'arp', 'harp', 'cello', 'flute', 'strings', v=1.25, tv=70); [note('vibes', t + .07 * i, k, 74, 4.) for i, k in enumerate((50, 57, 62, 66, 69, 74, 78, 81, 86))]; note('horn', t, 62, 62, 3.4); note('horn', t, 57, 58, 3.4); note('clarinet', t, 78, 54, 3.)
    go(s('number') + .2, c('number', 4) - .3, .40, BRIGHT, 'run', 'marimba', 'pizz', None, v=.66); go(c('number', 4) - .1, c('number', 6) - .2, .46, BRIGHT, 'oom', 'pizzhi', 'pizz', 'bassoon', v=.78, up=-24, tv=62); go(c('number', 6) - .1, z('number') - .1, .40, BRIGHT, 'run', 'marimba', 'pizz', 'vibes', v=.66, tv=42, rest=1)
    go(s('phone') + .3, c('phone', 2) - .3, .50, BRIGHT, 'arp', 'vibes', 'pizz', 'clarinet', v=.76, tv=52); go(c('phone', 2) - .1, c('phone', 4) - .5, .92, WIDE, 'long', 'strings', 'cello', None, v=.62); go(s('far') + .3, z('far') - .3, .84, WIDE, 'slow', 'harp', 'cello', 'horn', 'strings', v=.84, up=-12, tv=46); note('clarinet', e('far', 2) + .15, 74, 50, .25); note('bassoon', e('far', 2) + .45, 50, 56, .7)
    x = e('plate', 2) + .2; y = c('plate', 4) - .2; [note('strings', x + .9 * i, k, 24 + 5 * i, y - x - .9 * i + .6) for i, k in enumerate((50, 57, 62, 69, 74))]; t = c('plate', 6) + .3; go(t, z('plate') + .6, 1.35, WIDE, 'long', 'piano', None, None, v=.44)
    go(s('end') + .1, c('end', 1) - .5, .58, BRIGHT, 'arp', 'harp', 'pizz', 'clarinet', v=.74, tv=52); t = c('end', 1) + .9; [note('pizz', t + .23 * i, (38, 45)[i % 2] + 12, 60 - i, .2) for i in range(12)]; [note('bassoon', t + .46 * i, k, 60, .3) for i, k in enumerate((50, 54, 57, 54, 50, 45))]; [note('vibes', DUR - 1.5 + .06 * i, k, 46, 2.) for i, k in enumerate((62, 69, 74))]
PROG = dict(piano=(0, -.1, -25), pianohi=(0, .2, -26), cello=(42, .08, -27), cellohi=(42, .15, -25), pizz=(45, .2, -27), pizzhi=(45, -.25, -29), strings=(48, 0., -30), clarinet=(71, -.2, -26), flute=(73, .25, -27), bassoon=(70, .2, -25), horn=(60, .3, -28), vibes=(11, .3, -29), harp=(46, -.35, -28), marimba=(12, -.3, -28))
def even(x, dbfs): e = np.sqrt((x[:, :x.shape[1] // 2400 * 2400] ** 2).mean(0).reshape(-1, 2400).mean(1)); e = e[e > e.max(initial=0) * .06]; return x * (db(dbfs) / np.sqrt((e ** 2).mean()) if len(e) else 0.)
def layer(a): nm, notes = a; prog, p, lv = PROG[nm]; x = play((prog, notes, DUR)); g = np.array([[np.cos((p + 1) * np.pi / 4)], [np.sin((p + 1) * np.pi / 4)]]) * 1.414; return even(x * g, lv)

# ---------------------------------------------------------------- what one hears of the world
R = np.random.default_rng(41); rnd = lambda d: R.normal(0, 1, len(tt(d)))
def ping(f, d, k, g=1.): t = tt(d); return g * np.sin(2 * np.pi * f * t + R.uniform(0, 6)) * np.exp(-t * k)
def tick_(d=.05, lo=1800, hi=9000, k=160): return bp(rnd(d), lo, hi) * np.exp(-tt(d) * k)
def shutter(big=1.):
    """Blades: a spring, metal on metal, twice."""
    o = np.zeros(int(.34 * SR))
    for t0, g in ((0., 1.), (.085, .8)):
        x = add(tick_(.05, 1500, 11000, 130) * 1.2, ping(2310, .08, 60, .25), ping(3970, .06, 80, .18), ping(410, .05, 70, .35 * big)); i = int(t0 * SR); o[i:i + len(x)] += x * g
    return o
def mirror_():
    """A reflex camera: the mirror goes up, the curtains run, the mirror comes down."""
    o = np.zeros(int(.5 * SR))
    for t0, x in ((0., add(ping(150, .12, 34, 1.), ping(720, .07, 60, .4), tick_(.06, 700, 6000, 90) * 1.1)), (.060, bp(rnd(.05), 2500, 12000) * np.hanning(len(tt(.05))) * .6), (.125, add(ping(128, .16, 28, 1.), ping(610, .09, 45, .5), tick_(.07, 600, 5200, 80) * 1.2))): i = int(t0 * SR); o[i:i + len(x)] += x
    return o
def hoof(f=None): f = f or R.uniform(520, 760); return add(ping(f, .07, 70), ping(f * 1.73, .05, 90, .5), tick_(.03, 900, 5000, 180) * .5)
def street_(d):
    """A busy morning: hooves, iron wheels, voices that are too many to understand, a bell."""
    n = int(d * SR); o = np.zeros((2, n)); v, _ = sf.read(HERE / 'build/voice.wav', dtype='float32')
    for i in range(16):                                                           # the crowd is the narrator, sixteen times
        m = int((d + 1) * SR); a = int(R.integers(0, max(len(v) - m * 2, 1))); k = R.uniform(.72, 1.18); x = np.interp(np.arange(n) * k, np.arange(m * 2), v[a:a + m * 2]) if a + m * 2 <= len(v) else np.zeros(n); x = bp(x, 250, 2200) / max(rms(x), 1e-6); o += pan(x, R.uniform(-.9, .9)) * .030
    for c_, per in ((-.5, .31), (.45, .44), (.1, .37)):
        t = R.uniform(0, .5); p0, p1 = c_ - .8, c_ + .8
        while t < d - .2:
            for q in (0, .11): x = hoof(); i = int((t + q) * SR); x = x[:n - i]; o[:, i:i + len(x)] += pan(x * .085 * R.uniform(.6, 1.), np.clip(p0 + (p1 - p0) * t / d, -1, 1))
            t += per * R.uniform(1.5, 1.7)
    w = bp(R.normal(0, 1, n), 70, 900) * (.6 + .4 * np.sin(2 * np.pi * 7.3 * np.arange(n) / SR) * np.sin(2 * np.pi * .7 * np.arange(n) / SR)); o += pan(w / rms(w) * .018, .2)
    for t0 in (1.3, 3.1): x = add(*(ping(f, 2.6, k_, g) for f, k_, g in ((587, 1.6, 1.), (1174, 2.4, .5), (1480, 3., .3)))); i = int(t0 * SR); x = x[:n - i]; o[:, i:i + len(x)] += pan(x * .018, -.6)
    return o
def rain_(d, fast=False): n = int(d * SR); x = bp(R.normal(0, 1, n), 700, 9000) * .10; o = np.stack([x, np.roll(x, 777)]); [o.__setitem__((slice(None), slice(i, i + 900)), o[:, i:i + 900] + pan(ping(R.uniform(1200, 4200), 900 / SR, 160, .30), R.uniform(-.9, .9))[:, :900]) for i in R.integers(0, n - 1000, int(d * 46))]; return fade(o, .3, .4)
def whirr(d, f=61.): t = tt(d); x = np.sign(np.sin(2 * np.pi * f * t + .6 * np.sin(2 * np.pi * 3.1 * t))) * .4 + R.normal(0, 1, len(t)) * .3; return bp(x, 300, 3800) * np.minimum(t / .05, 1) * np.minimum((d - t) / .08, 1)
def hum(): 
    """The note that holds still."""
    t = np.arange(L) / SR; f = 293.665; o = np.zeros((2, L))
    for c_, d in ((0, -.12), (1, .12)): ph = 2 * np.pi * (f + d) * t; o[c_] = np.sin(ph) + .16 * np.sin(2 * ph + .4) + .05 * np.sin(3 * ph) + .22 * np.sin(ph / 2)
    a = T['plan'].start + T['plan'].w(1, 'shutter'); p = T['plate']; q = p.start + p.c(4) - .6; lv = np.interp(t, (0, a, a + 2, q, q + 2.2, p.start + p.e(6) + 1.6, T['end'].start + 1.5, DUR), (-90, -90, -47, -47, -29, -31, -47, -60)); return o * db(lv) * (1 + .07 * np.sin(2 * np.pi * .13 * t))
def world():
    n = L + 3 * SR; o = np.zeros((2, n)); B = all_beats(); c = lambda i, l, k=0: T[i].start + T[i].c(l, k); w = lambda i, l, q, m=0: T[i].start + T[i].w(l, q, m); e = lambda i, l: T[i].start + T[i].e(l)
    def put(x, t, g, p=0.):
        i = max(int(t * SR), 0); x = np.asarray(x); y = pan(x / max(np.abs(x).max(), 1e-9) * g * 1.9, p) if x.ndim == 1 else x * g; y = y[:, :max(n - i, 0)]; o[:, i:i + y.shape[1]] += y
    d = c('street', 1, 1) + .25; x = street_(d + .9); put(x * np.interp(np.arange(x.shape[1]) / SR, (0, .8, d - .25, d + .15, d + .9), (0, 1, 1, .0, 0)), 0, 1.0)            # it stops at the question
    for b in B:
        if b.get('blade'): put(shutter(), b['at'] - .07, .125)
    put(shutter(), B[[b['sid'] for b in B].index('title')]['at'] - .07, .10); x = T['lens']; put(tick_(.09, 500, 4000, 60), x.start + x.w(0, 'hole') + .2, .05); [put(tick_(.02, 2500, 9000, 300), w('lens', 4, 'hole') + .07 * i, .022, .2) for i in range(14)]
    x = T['portrait']; put(add(ping(900, .1, 40), tick_(.05, 600, 5000, 90)), x.start + x.w(0, 'cap'), .06); x = T['shutter']; put(add(ping(300, .1, 45), tick_(.05, 400, 3000, 90)), x.start + x.w(0, 'cap'), .07); put(shutter(), w('shutter', 2, 'open'), .10); put(shutter(.4), w('shutter', 2, 'across') - .1, .10)
    t, z = c('horse', 0) + .2, c('horse', 1) - .5
    while t < z: u = (t - c('horse', 0)) / max(z - c('horse', 0), 1); [put(add(hoof(R.uniform(150, 260)), ping(85, .09, 40, 1.2)), t + q, .085 * (.35 + .65 * np.sin(np.pi * min(u, 1))), -.8 + 1.6 * u) for q in (0, .10, .21)]; t += .47
    for i in range(12): put(tick_(.03, 2500, 11000, 220), c('horse', 0, 1) + .11 * i, .055, -.7 + .12 * i)
    x = T['bill']; a, z = x.start + x.c(1) - .2, x.end; put(rain_(z - a), a, .55); x = T['button']; put(shutter(.3), x.start + x.w(1, 'button') + .1, .09); m = x.start + x.e(4) + .18; put(mirror_(), m, .22); put(mirror_(), m + .62, .18)
    for k in range(5): a = x.start + x.c(2) - .30 + k * (x.e(2) + .8 - x.c(2) + .30) / 5; put(shutter(.3), a, .07)
    put(whirr(1.0), x.start + x.e(5) + .05, .055, .1); x = T['number']; put(whirr(4.6, 47.), x.start + x.w(4, 'cassette') - .3, .030, .2); x = T['grey']; [put(tick_(.05, 900, 6000, 90), x.start + x.c(2) + .05 + .3 * i, .05, -.5 + .5 * i) for i in range(3)]
    x = T['phone']; t = x.start + x.c(2, 1) - .2; [put(tick_(.015, 2600, 8000, 320), t + .295 * i, .03, .1) for i in range(15)]; x = T['plate']; put(shutter(1.), x.start + x.w(1, 'close') + .02, .20); x = T['end']; t = x.start + x.c(1) - .1
    for i in range(7): put(add(ping(118, .11, 36), bp(rnd(.07), 200, 1500) * np.exp(-tt(.07) * 50) * .9), t + .25 + .23 * i, .11 * .86 ** i, -.1 + .15 * i)
    return (o + room(o, 1.0, 200, 6000, 3) * .22)[:, :L]
def everything(x):
    """All that has been heard so far, at once: the sound of the film cut into lengths and laid on top of each other."""
    p = T['plate']; a, z = p.start + p.c(1) - .2, p.start + p.w(1, 'close') + .05; n = int((z - a) * SR); m = int(a * SR) // n; s = sum(x[:, i * n:(i + 1) * n] for i in range(m)); s = bp(s, 120, 7000); s = s / rms(s) * db(-27) * np.linspace(.05, 1, n) ** 1.6; s[:, -int(.03 * SR):] *= np.linspace(1, 0, int(.03 * SR)); o = np.zeros((2, L)); i = int(a * SR); o[:, i:i + n] = s[:, :L - i]; return o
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
    music(); bad = [k for k, c_ in C.items() if not any(n_ % 12 == 2 for n_ in c_)]; assert not bad, bad; v, _ = sf.read(HERE / 'build/voice.wav', dtype='float32'); v = np.pad(v, (0, max(L - len(v), 0)))[:L]; v = flt(v, 65, 'high'); v = v / rms(v[np.abs(v) > .01]) * db(-19); hall = room(np.stack([v, v]), .5, 250, 6000, 11); m = np.zeros((2, L), 'f4')
    with ProcessPoolExecutor(3) as ex:
        for x in ex.map(layer, N.items()): m += x[:, :L]
    n = world(); m = (m + room(m, 1.5, 180, 6000, 5) * .28) * 1.2; d = duck(v, .52); x = m * d + n * 1.5 * (.6 + .4 * d) + np.stack([v, v]) + hall * .06; x = x + everything(x) + hum(); said = np.abs(v) > .01; q = lambda y: round(20 * np.log10(rms(y)), 1); print('voice', q(v[said]), '| music under it', q((m * d)[:, said]), '| world', q(n)); print({k: len(a) for k, a in N.items()}); master(x)
