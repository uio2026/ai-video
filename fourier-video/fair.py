"""The fairground: tents, a big wheel, strings of bulbs, a small cat on the wet ground, and the machine with its arms."""
from light import *
import cat
import functools
WARM, GOLD, WHITE, RED, BLUE, GREEN, STEEL, PINK = 'ffb45a', 'ffd890', 'fff0d0', 'ff5a3c', '6fa8ff', '7dffb0', '6d83a8', 'ff8ab0'
MID, SC = np.array((0., 4.05, 0.)), .034      # where the big cat hangs, and how large
def V(z, mid=MID, sc=SC, tilt=0., spin=0.):
    """Complex numbers to points of the fairground; tilt lays the wheel down like a merry-go-round."""
    z = np.asarray(z); x, y = z.real * sc, z.imag * sc; Y, Z = y * math.cos(tilt), -y * math.sin(tilt); X, Z = x * math.cos(spin) + Z * math.sin(spin), -x * math.sin(spin) + Z * math.cos(spin); return np.stack([X, Y, Z], -1) + mid
_R = np.random.default_rng(5); TENTS = [(-15.5, -16, 5.2, 4.6), (-9.6, -21, 4.0, 3.7), (10.6, -19, 4.6, 4.2), (17.5, -15, 5.6, 5.4), (3.5, -28, 4.4, 3.4), (-24, -20, 6, 5)]
def ground(d, t, k=1., wheel=True):
    """k: how many of the fair's own lights are on."""
    for x, z, w, h in TENTS:
        n = 7; top = (x, h * 1.55, z); e = [(x + w * (i / (n - 1) - .5) * 1.12, h * .72 - .22 * (i % 2), z) for i in range(n)]; d.shape([(x - w / 2, 0, z), (x - w / 2, h * .66, z), *e, (x + w / 2, h * .66, z), (x + w / 2, 0, z)], '010103'); d.shape([e[0], *[(lerp(e[0][0], x, v), lerp(e[0][1], top[1], v ** 1.35), z) for v in np.linspace(.1, 1, 8)], *[(lerp(x, e[-1][0], v), lerp(top[1], e[-1][1], 1 - (1 - v) ** 1.35), z) for v in np.linspace(.1, 1, 8)]], '020205')
        if k > 0: v = np.linspace(0, 1, 15); q = np.concatenate([np.stack([x - w * .56 * (1 - v), h * .72 + (h * .83) * v ** 1.35, 0 * v + z + .1], 1), np.stack([x + w * .56 * (1 - v), h * .72 + (h * .83) * v ** 1.35, 0 * v + z + .1], 1)]); d.bulbs(q, GOLD, .55 * k, 1.5, .10, 9, gain=.75 + .25 * np.sin(t * 3 + 7 * q[:, 0] + 3 * q[:, 1]))
    if wheel:
        c = np.array((-12.5, 7.4, -30)); r = 6.2; a = np.linspace(0, 2 * math.pi, 73); rim = np.stack([c[0] + r * np.cos(a), c[1] + r * np.sin(a), 0 * a + c[2]], 1); d.trail(rim, STEEL, .06 + .05 * k, 1.4, 0); [d.trail([c, c + r * np.array((math.cos(b + t * .06), math.sin(b + t * .06), 0))], STEEL, .05, 1.1, 0) for b in np.linspace(0, 2 * math.pi, 16, endpoint=False)]; b = np.linspace(0, 2 * math.pi, 32, endpoint=False) + t * .06; k > 0 and d.bulbs(np.stack([c[0] + r * np.cos(b), c[1] + r * np.sin(b), 0 * b + c[2] + .1], 1), RED, .7 * k, 1.7, .12, 11); d.trail([c + (-2.4, -7.4, 0), c, c + (2.4, -7.4, 0)], STEEL, .07, 2, 0)
    if k > 0:
        for (x0, y0, z0), (x1, y1, z1) in (((-19, 6.8, -9), (-7.5, 5.6, -13)), ((7.5, 5.6, -13), (19, 7.0, -9))): v = np.linspace(0, 1, 26); p = np.stack([lerp(x0, x1, v), lerp(y0, y1, v) - 1.5 * np.sin(math.pi * v), lerp(z0, z1, v)], 1); d.trail(p, STEEL, .05, 1, 0); d.bulbs(p - (0, .12, 0), WARM, .8 * k, 1.9, .14, 13)
def puss(d, x=-4.3, z=5.4, k=.98, t=0., look_=1., eyes=0.):
    """The real one, from behind and in the dark."""
    s = k / 157; b = cat.outline(False)[::32]; tail = .0; p = np.stack([x + look_ * b.real * s, (b.imag + 51) * s, 0 * b.real + z], 1); d.shape(p, '000001'); eyes > 0 and d.bulbs([(x + sx * 15 * s + look_ * 3 * s, (64 + 51) * s, z + .02) for sx in (-1, 1)], GREEN, 1.3 * eyes, 1.5, .08, 6)
def machine(d, n, tau, whiskers=False, a=1., show=40, circles=10, P=V, lamp_=1., arm=1.):
    """The arms at one moment, the circles on which their ends run, and the lamp."""
    k, c, m = cat.arms(whiskers); n = min(n, len(k)); s = c[:n] * np.exp(2j * np.pi * k[:n] * tau); j = m + np.r_[0, np.cumsum(s)]; q = min(n, show); e = np.arange(65) / 64 * 2 * np.pi
    for i in range(min(circles, n)): r = abs(c[i]); r * SC > .02 and d.trail(P(j[i] + r * np.exp(1j * e)), BLUE, .085 * a / (1 + i * .10), 1.1, 0)
    d.trail(P(j[:q + 1]), STEEL, .55 * a * arm, 1.7, .05, 8, gain=1 / (1 + .06 * np.arange(q))); d.bulbs(P(j[:min(q, 14)]), WHITE, .30 * a * arm, 1.5, .05, 7); lamp_ > 0 and d.bulbs(P(j[-1:]), WHITE, 2.6 * a * lamp_, 2.8, .10, 24); return j[-1]
def drawn(d, n, a, b, whiskers=False, col=GOLD, amp=1., m=2600, P=V, w=1.8, halo=.11):
    """What the lamp has drawn between the times a and b."""
    if b - a < 1e-4: return
    t = np.linspace(a, b, max(int(m * min(b - a, 1)), 8)); d.trail(P(cat.lamp(n, t, whiskers)), col, amp, w, halo)
@functools.lru_cache(64)
def glyphs(tx, size=100, f='Jost', wt=500):
    """Letters as closed lines, each walked at a steady pace, and their arms: [(turns, lengths, middle), ...]; also the width."""
    fo = font(f, size, wt); g = fo.textToGlyphs(tx); x, out = 0., []
    for a, w in zip(g, fo.getWidths(g)):
        p = fo.getPath(a)
        if p:
            me = skia.PathMeasure(p, True)
            while True:
                L = me.getLength()
                if L > 1: M = 512; z = np.array([(lambda q: complex(q[0].x() + x, -q[0].y()))(me.getPosTan(L * i / M)) for i in range(M)]); c = np.fft.fft(z) / M; k = np.fft.fftfreq(M, 1 / M).astype(int); o = [i for i in np.argsort(-np.abs(c)) if k[i] != 0]; out.append((k[o], c[o], c[0], L))
                if not me.nextContour(): break
        x += w
    return out, x
def letters(d, tx, x, y, size, n=60, k=1., col=GOLD, amp=1., f='Jost', wt=500, w=1.7, z=0., world=None, align=.5):
    """A word written by lamps, n arms each; k: how far round they are."""
    G, W_ = glyphs(tx, 100, f, wt); s = size / 100
    for q, c, m, L in G:
        t = np.linspace(0, k, max(int(k * np.clip(L * s / 3, 60, 700)), 6)); p = m + np.exp(2j * np.pi * np.outer(t, q[:n])) @ c[:n]; X, Y = x + (p.real - align * W_) * s, y - p.imag * s; d.trail(np.stack([X, Y], 1), col, amp, w, .12 * min(size / 150, 1), 11, flat=True); 0 < k < 1 and d.bulbs([(X[-1], Y[-1])], WHITE, 1.8 * min(size / 170, 1) ** 1.6, 2.0, .12, 16 * min(size / 170, 1), flat=True)
