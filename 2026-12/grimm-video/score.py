"""A band of six in the pit: python score.py -> build/mix.wav

It has one waltz. When the pen starts to write, everybody stops; when the line is changed, they play the same bars again, a little more
decently. In the last part of "what the pen left standing" nobody plays."""
from band import *
from scenes import T, strokes
GM = dict(violin=40, clarinet=71, bassoon=70, horn=60, bass=45, glock=9, drums=128, flute=73, accordion=21, tremolo=44, musicbox=10); P = {k: [] for k in GM}; ST = strokes()
def n(i, t, k, v=70, d=.3): P[i].append((t, k, v, d))
def c_(k, l, c=0): return T[k].start + T[k].c(l, c)
def e_(k, l): return T[k].start + T[k].e(l)
def w_(k, l, x, j=0): return T[k].start + T[k].w(l, x, j)
WALTZ = [('D5', 1), ('B4', 1), ('G4', 1), ('E5', 1.5), ('D5', .5), ('C5', 1), ('A4', 1), ('C5', 1), ('F#4', 1), ('G4', 2), ('D4', 1), ('D5', 1), ('B4', 1), ('G4', 1), ('E5', 1), ('F#5', 1), ('G5', 1), ('D5', 1), ('C5', 1), ('A4', 1), ('G4', 3)]
CH = ['G', 'C', 'D', 'G', 'G', 'C', 'D', 'G']; TRI = dict(G=('G', 'B', 'D'), C=('G', 'C', 'E'), D=('F#', 'A', 'C'), Gm=('G', 'A#', 'D'), Cm=('G', 'C', 'D#'), Em=('G', 'B', 'E'))
def tune(i, t0, t1, beat, v=70, up=0, minor=False, bar=0, short=.92):
    q = -3. * bar
    for _ in range(12):
        for k, d in WALTZ:
            t = t0 + q * beat
            if t >= t1 - .1: return
            m = midi(k) + up - (1 if minor and k[0] in 'BE' and k[1] != '#' else 0); t >= t0 - .01 and n(i, t, m, v + (5 if abs(q % 3) < .01 else 0), min(d * beat * short, t1 - t)); q += d
def pah(t0, t1, beat, v=60, minor=False, bar=0, bass='bass', mid='accordion', drum=True):
    j = 0
    while t0 + j * beat < t1 - .1:
        t, b = t0 + j * beat, (j // 3 + bar) % 8; c = CH[b]; tr = TRI[c + 'm' if minor and c != 'D' else c]
        if j % 3 == 0: n(bass, t, (c + '2') if (j // 3) % 2 == 0 or c == 'D' else TRI[c][2] + '2', v + 8, beat * .8); drum and n('drums', t, 36, v - 8, .1)
        else: [n(mid, t, k + '3' if k not in ('G', 'F#') else k + '3', v - 18, beat * .35) for k in tr]; drum and n('drums', t, 42, v - 26, .05)
        j += 1
def band_(t0, t1, beat, v=66, minor=False, bar=0, lead='violin', second=None, **k): tune(lead, t0, t1, beat, v, 0, minor, bar); second and tune(second, t0, t1, beat, v - 14, -12, minor, bar); pah(t0, t1, beat, v - 8, minor, bar, **k)
def roll(t0, t1, v=70): m = int((t1 - t0) / .055); [n('drums', t0 + .055 * i, 38, int(lerp_(24, v, i / m)), .04) for i in range(m)]
def lerp_(a, b, k): return a + (b - a) * k
def stab(t, ks, v=92, d=.5, who=('violin', 'clarinet', 'bassoon')): [n(i, t, k, v, d) for i, k in zip(who * 2, ks)]
# the queen, her end, and her return
s, a = T['mother'], ST['mother']; [n('drums', s.start + .3 + .3 * i, 38, 50, .1) for i in range(3)]; stab(s.start + 1.3, ('G4', 'D4', 'G2'), 80, .9); n('tremolo', s.start + 2.2, 'G3', 56, c_('mother', 0) - s.start + 2.4); n('tremolo', s.start + 2.2, 'A#3', 52, c_('mother', 0) - s.start + 2.4); stab(e_('mother', 0) + .08, ('C#5', 'G4', 'A#2'), 96, .4); band_(c_('mother', 1) - .1, a[0] - .02, .40, 56, True); roll(a[1] + .15, c_('mother', 2) + .7); n('glock', c_('mother', 2) + 1.32, 'G6', 80, .6); [n('clarinet', c_('mother', 2) + .76 + .06 * i, 60 + 2 * i, 74, .07) for i in range(10)]; b = e_('mother', 2) + .75; [n('bassoon', b + .07 * i, 66 - 2 * i, 78, .08) for i in range(8)]; stab(b + .72, ('D5', 'B4', 'G2'), 100, .3); band_(b + 1.1, c_('mother', 3) - .05, .34, 74, bar=0); stab(e_('mother', 3) + .1, ('F#4', 'C4', 'D2'), 86, .14); stab(e_('mother', 3) + .34, ('G4', 'B3', 'G2'), 92, .5)
s, a = T['title'], ST['title']; band_(s.start + .3, a[0] - .02, .29, 88, second='clarinet'); band_(a[1] + .15, s.end - .1, .29, 88, second='clarinet', bar=6)
s = T['brothers']; w = c_('brothers', 2); band_(s.start + .1, c_('brothers', 1) - .4, .44, 54, lead='clarinet'); stab(c_('brothers', 1) - .1, ('F#4', 'C4', 'D3'), 66, .3); band_(c_('brothers', 1, 1) - .3, w - .4, .5, 46, lead='flute'); tune('violin', w, s.end - .2, .36, 58); [n('bass', w + .36 * i, ('G2', 'D3')[i % 2], 48, .2) for i in range(int((s.end - w - .3) / .36))]
# Rapunzel, twice
s, a = T['rapunzel'], ST['rapunzel']; band_(s.start + .1, c_('rapunzel', 0, 1) - .2, .42, 58, lead='flute'); p = c_('rapunzel', 0, 1); [n('glock', p + .13 * i, 67 + (0, 4, 7, 12, 7, 4)[i % 6], 62, .12) for i in range(int((c_('rapunzel', 1) - p - .5) / .13))]; band_(c_('rapunzel', 1) - .1, c_('rapunzel', 2) - .1, .42, 52, lead='flute'); n('glock', w_('rapunzel', 1, 'eng') + .95, 'E6', 76, .5); stab(c_('rapunzel', 2) - .06, ('D#5', 'A4', 'F#2'), 98, .5); tune('clarinet', e_('rapunzel', 2) - .4, a[0] - .02, .30, 60); r = c_('rapunzel', 4) - .1; band_(r, c_('rapunzel', 5) - .15, .42, 52, lead='flute', drum=False); [n('bassoon', c_('rapunzel', 5) + .52 + .16 * i, k, 78, .15) for i, k in enumerate(('G2', 'F2', 'D#2'))]; band_(c_('rapunzel', 6) - .1, s.end - .2, .42, 54, lead='flute')
# the frog
s, a = T['frog'], ST['frog']; b = w_('frog', 2, 'bratsch') + .08; band_(s.start + .1, c_('frog', 1) - .1, .40, 56, lead='violin'); [n('bassoon', c_('frog', 1) + .5 * i, k, 60, .3) for i, k in enumerate(('G2', 'B2', 'D3', 'B2')) if c_('frog', 1) + .5 * i < c_('frog', 2) - .3]; [n('tremolo', c_('frog', 1, 1) + .9, k, 50, 1.1) for k in ('D4', 'F#4', 'A4')]; tune('clarinet', c_('frog', 2), b - .7, .40, 50); [n('flute', b - .55 + .05 * i, 67 + 2 * i, 78, .06) for i in range(10)]; stab(b, ('C5', 'F#4', 'G1'), 110, .25); n('drums', b, 49, 100, 1.); n('drums', b, 36, 110, .3); [n('bassoon', b + .9 + .22 * i, 55 - i, 58, .24) for i in range(6)]; [n('glock', e_('frog', 3) + .15 + .06 * i, 79 + (0, 4, 7, 12, 16)[i], 70, .4) for i in range(5)]; band_(c_('frog', 4) - .2, a[0] - .02, .40, 56); band_(a[1] + .15, s.end - .2, .40, 58)
# Hansel and Gretel
s, a = T['hansel'], ST['hansel']; tune('horn', s.start + .1, c_('hansel', 1) - .2, .52, 52, -12, True); pah(s.start + .1, c_('hansel', 1) - .2, .52, 48, True, mid='bass', drum=False); tune('violin', c_('hansel', 1), a[0] - .02, .46, 54, 0, True); b = e_('hansel', 2) + 1.15; [n('clarinet', b - .95 + .06 * i, 60 + 2 * i, 70, .07) for i in range(9)]; [n('bassoon', b + .06 * i, 66 - 2 * i, 76, .08) for i in range(9)]; stab(b + .66, ('D5', 'B4', 'G2'), 98, .3); band_(c_('hansel', 3) - .1, s.end - .2, .46, 50, True, lead='clarinet', drum=False)
s = T['tellers']; tune('accordion', s.start + .1, c_('tellers', 1) - .4, .56, 46, -12); [n('bass', s.start + .1 + .56 * 3 * i, 'G2', 46, .5) for i in range(5) if s.start + .1 + 1.68 * i < c_('tellers', 1) - .5]; band_(c_('tellers', 1) - .2, c_('tellers', 2, 1) - .1, .40, 58, lead='violin', second='flute'); m = c_('tellers', 2, 1) + .2; [n('glock', m + .09 * i, k, 74, .7) for i, k in enumerate(('G5', 'B5', 'D6', 'G6'))]; band_(m + .5, s.end - .2, .40, 60, second='clarinet', bar=4)
# what was left standing
s, a = T['stayed'], ST['stayed']; tune('musicbox', s.start + .2, a[0] - .02, .60, 52, 0, True); b, f = c_('stayed', 1) - .4, w_('stayed', 1, 'tot') - .1
q = 0.; t = b
for k, d in WALTZ * 3:      # the dance gets faster, and stops
    if t > f: break
    bt = lerp_(.42, .24, (t - b) / (f - b)); n('violin', t, midi(k) - (1 if k[0] in 'BE' else 0), 62 + 20 * (t - b) / (f - b), d * bt * .8); q % 3 == 0 and n('bass', t, 'G2', 66, .2); t += d * bt; q += d
stab(f + .08, ('C#4', 'G3', 'F#2'), 74, .9)
# the end, corrected
s, a = T['end'], ST['end']; band_(s.start + .3, c_('end', 1) - .1, .46, 54, lead='violin', second='horn'); band_(c_('end', 1), a[0] - .02, .40, 60); roll(a[1] - .1, c_('end', 2) - .25, 56); band_(c_('end', 2), c_('end', 3) - .3, .40, 60, second='clarinet', bar=4); b = e_('end', 3) + .35; [n('flute', b - .4 + .045 * i, 86 - 2 * i, 70, .06) for i in range(9)]; stab(b + .06, ('F#4', 'C4', 'D2'), 98, .3); stab(b + .62, ('G4', 'B3', 'G1'), 92, .5)
s, a = T['credit'], ST['credit']; band_(s.start + .2, a[0] - .02, .27, 90, second='clarinet'); band_(a[1] + .12, s.end - 1.1, .27, 92, second='clarinet', bar=0); [stab(s.end - 1.05 + d, ks, v, l) for d, ks, v, l in ((0, ('F#4', 'C5', 'D2'), 92, .12), (.27, ('G4', 'D5', 'G2'), 100, .9))]; n('glock', s.end - .78, 'G6', 80, .8)
def noises(_):
    b = Bus(8); R = b.R
    def scratch(t0, t1, g=.30, p=.2):
        x = R.normal(0, 1, int((t1 - t0) * SR)); q = np.arange(len(x)) / SR; st = np.abs(np.sin(2 * np.pi * 3.1 * q + 1.2 * np.sin(2 * np.pi * 1.3 * q))) ** .6; b.put(bp(x, 1700, 6800) * st * env(q, q[-1], .02, .05) * (.8 + .4 * np.interp(q, np.linspace(0, q[-1], 40), R.random(40))), t0, g, p, .12)
    [scratch(*v) for v in ST.values()]; s = T['brothers']; [scratch(t, t + .5, .10, .1) for t in np.arange(c_('brothers', 2) + .9, s.end - .5, .72)]
    def curtain(t, d=1.2, g=.16): q = tt(d); b.put(bp(R.normal(0, 1, len(q)), 300, 2600) * env(q, d, .15, .4) * (.7 + .3 * np.sin(2 * np.pi * 7 * q)), t, g, 0, .3)
    [curtain(T[k].start, .9, .12) for k in ('brothers', 'rapunzel', 'frog', 'hansel', 'tellers', 'stayed', 'end')]; curtain(T['mother'].start + .1, 1.6, .22); curtain(T['title'].start, .8, .18); curtain(T['credit'].start, .8, .18)
    def squeak(t, d=.55, f0=620, f1=1500, g=.045): q = tt(d); f = np.interp(q, [0, d], [f0, f1]) * (1 + .03 * np.sin(2 * np.pi * 31 * q)); b.put(np.tanh(3 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * env(q, d, .04, .1), t, g, .1, .3)
    def land(t, g=.4): b.put(add(thump(95, .22), tick(R, 520, .06), paper(R, .2, .4)), t, g, 0, .4)
    up = c_('mother', 2) + .75; squeak(up); dn = e_('mother', 2) + .75; squeak(dn, .6, 1500, 600); land(dn + .72); up = e_('hansel', 2) + .15; squeak(up, .45); squeak(up + 1., .6, 1500, 600); land(up + 1.66)
    [b.put(add(paper(R, .22, .8), tick(R, 900, .03, .4)), t, .22, .2, .3) for t in (c_('mother', 2) + .1, c_('brothers', 1), c_('brothers', 1, 1), c_('rapunzel', 1), c_('rapunzel', 3, 1) + .1, c_('rapunzel', 4) - .3, c_('frog', 4) + .1, c_('hansel', 0, 1) + .6, c_('hansel', 1) + .5, c_('tellers', 1, 1), c_('tellers', 1, 2) + .2, c_('stayed', 0, 1), c_('end', 1))]; [b.put(add(paper(R, .1, .5), tick(R, 1200, .02, .3)), c_('brothers', 0, 1) + .12 * i, .2, -.4 + .15 * i, .2) for i in range(6)]; [b.put(add(thump(150, .06, .5), tick(R, 800, .02, .3)), c_('brothers', 0, 2) - .2 + .17 * i, .16, .5 - .03 * i, .3) for i in range(8)]
    p = c_('rapunzel', 0, 1); [b.put(whoosh(R, .4, 300, 1500), p + .46 * i, .10, -.2, .2) for i in range(int((c_('rapunzel', 1) - p - .4) / .46))]; t = w_('rapunzel', 1, 'eng'); b.put(tick(R, 1900, .04), t, .3, .1, .3); b.put(bell(3100, .5, .4), t + 1., .14, .5, .4)
    f = w_('frog', 2, 'bratsch') + .08; b.put(whoosh(R, .5, 300, 2400, .8), f - .5, .3, .1); q = tt(.5); b.put(add(flt(R.normal(0, 1, int(.35 * SR)), 900) * np.exp(-tt(.35) * 14) * 2.4, thump(80, .35, 1.4), bp(R.normal(0, 1, int(.5 * SR)), 400, 2600) * np.exp(-q * 9) * (np.sin(2 * np.pi * 19 * q) > -.2) * .8), f, .5, .5, .3); y = tt(1.6); b.put(np.sin(2 * np.pi * np.cumsum(520 - 190 * y / 1.6 + 14 * np.sin(2 * np.pi * 9 * y)) / SR) * env(y, 1.6, .1, .3), f + .8, .035, .5, .2); b.put(add(whoosh(R, .4, 600, 4000), bell(1568, .6, .3)), e_('frog', 3) + .15, .2, .2, .3)
    # the children in the front row
    def ooh(t, g=.028, f0=330, d=.7):
        for i in range(9): f = f0 * R.uniform(.85, 1.5); q = tt(d * R.uniform(.7, 1.1)); fr = f * (1 + .10 * np.sin(np.pi * q / q[-1])) * (1 + .01 * np.sin(2 * np.pi * 5.5 * q)); src = sum(np.sin(2 * np.pi * np.cumsum(fr) / SR * k) / k ** 1.3 for k in range(1, 8)); b.put(bp(src, 280, 900) * env(q, q[-1], .09, .25), t + R.uniform(0, .12), g, R.uniform(-.8, .8), .5)
    def giggle(t, g=.030):
        for i in range(8):
            f = R.uniform(380, 620); t1 = t + R.uniform(0, .35)
            for j in range(int(R.integers(3, 7))): q = tt(.085); src = sum(np.sin(2 * np.pi * f * (1 - .035 * j) * (1 + .25 * np.sin(np.pi * q / .085)) * k * q) / k for k in range(1, 7)); b.put(bp(src + .3 * R.normal(0, 1, len(q)), 600, 3400) * env(q, .085, .012, .04), t1 + .15 * j, g * (.9 ** j), R.uniform(-.8, .8), .5)
    ooh(ST['mother'][1] + .1); giggle(e_('mother', 3) + .5); giggle(e_('rapunzel', 5) + .1, .024); ooh(f + .15, .034, 420, .5); giggle(f + .9, .036); giggle(e_('frog', 3) - .1, .024); giggle(e_('hansel', 2) + .1, .028); giggle(e_('tellers', 3) + .15, .022); giggle(e_('end', 3) + .55, .036); ooh(c_('stayed', 1, 1) + .4, .020, 280, .9)
    q = tt(DUR); b.put(bp(R.normal(0, 1, len(q)), 120, 700) * .5, 0., .0035, 0, .1); return b.dry, b.wet
if __name__ == '__main__':
    with ProcessPoolExecutor(1) as ex: f = ex.submit(noises, 0); I = band({k: (GM[k], P[k]) for k in P}, 4); fx = f.result()
    G = dict(violin=.75, clarinet=.75, bassoon=1., horn=.8, bass=1.2, glock=.55, drums=.75, flute=.8, accordion=.55, tremolo=.8, musicbox=1.1); PAN = dict(violin=-.35, clarinet=.25, bassoon=.4, horn=.5, glock=.1, flute=-.15, accordion=-.5, tremolo=-.3); pan = lambda x, p: x * np.array([[1 - max(p, 0)], [1 + min(p, 0)]])
    mus = sum(pan(I[k], PAN.get(k, 0.)) * G[k] for k in I); mus = mus * (.075 / rms(mus)); e = np.ones(L)
    for a, z in ST.values(): i, j = int(a * SR), int(z * SR); e[i:j] = np.minimum(e[i:j], np.maximum(1 - np.arange(j - i) / (.12 * SR), 0.))
    a, z = int((c_('stayed', 2) - .5) * SR), int(T['stayed'].end * SR); e[a:z] = 0.; mus = mus * e; mus = mus + room(mus * .26, 1.1) * e; sf.write(HERE / 'build/band.wav', mus.T.astype('f4'), SR, 'PCM_24'); v = voice(); v = v + room(np.stack([v, v]) * .10, .8)[0]; dk = duck(v, 1.6); sfx = fx[0] + room(fx[1], 1.2, seed=3) * .6; x = mus * dk * 1.1 + sfx * (.6 + .4 * dk) * .85 + v; master(x); said_ = np.abs(v) > .01; q = lambda z: round(20 * np.log10(rms(z)), 1); print('voice', q(v[said_]), '| music under it', q((mus * dk * 1.1)[:, said_]), '| effects', q(sfx * .85))
