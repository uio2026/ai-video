"""Movement: keys with easing, walks, blinks, breath, and lips that follow the recorded voices."""
import numpy as np, zlib
from cast import Pose, mix, FACES
from timeline import T, FPS

sm = lambda x: float(np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1)))
lin = lambda t, a, b: float(np.clip((t - a) / max(b - a, 1e-6), 0, 1))
def ease(t, a, b): return sm(lin(t, a, b))
def back(t, a, b, s=1.4): x = lin(t, a, b) - 1; return 1 + (s + 1) * x ** 3 + s * x ** 2      # goes a little too far and settles
def on2(t, fps=12): return np.floor(t * fps + 1e-4) / fps
def lerp(a, b, u): return np.asarray(a, 'f8') * (1 - u) + np.asarray(b, 'f8') * u


def key(t, *ks, f=ease):
    """key(t, (0, a), (1.2, b), (2, c)): holds, and eases between the values."""
    if t <= ks[0][0]: return np.asarray(ks[0][1], 'f8') if np.ndim(ks[0][1]) else ks[0][1]
    for (t0, a), (t1, b) in zip(ks[:-1], ks[1:]):
        if t < t1: u = f(t, t0, t1); return a + (b - a) * u if not np.ndim(a) else lerp(a, b, u)
    return np.asarray(ks[-1][1], 'f8') if np.ndim(ks[-1][1]) else ks[-1][1]


def face(t, *ks, d=.22):
    """face(t, (0, 'calm'), (1.5, 'shock')): each face comes in over d seconds from its time on."""
    f = mix(ks[0][1], ks[0][1], 0)
    for (_, a), (t1, b) in zip(ks[:-1], ks[1:]): f = mix(f, b, ease(t, t1, t1 + d))
    return f


def rnd(s, i): return (zlib.crc32(f'{s}{i}'.encode()) % 10007) / 10007


def blink(who, t, every=3.4):
    i = int(t // every)
    for j in (i, i + 1):
        b = j * every + rnd(who, j) * every * .8
        for c in ((b, b + .24) if rnd(who, j + 99) > .82 else (b,)):
            if c - .02 < t < c + .15: return 1. if t < c + .10 else .5
    return 0.


def lips(line, G):
    """(open, wide, round) at global time G, or None when the line is not being said."""
    a, b, _ = T['lines'][line]
    if not a <= G < b: return None
    v = T['V'].get(line)
    if v: L = v['lips']; i = min(int((G - a) * FPS), len(L) - 1); return tuple(L[i])
    x = (G - a) * 5.2 + rnd(line, 1) * 9; o = abs(np.sin(x * np.pi)) ** .7 * (.55 + .45 * np.sin(x * 1.7)); return (float(np.clip(o, 0, 1)), float(np.sin(x * .9)), float(max(0, np.sin(x * .63 + 1)) * .6))


def alive(who, q, G, lines=(), nod=1., breath=1.):
    """Blinks, breathes, and moves the lips and the head to whatever this person says at time G."""
    q.blink = max(q.blink, blink(who, G)); q.squash = q.squash * (1 + .006 * breath * np.sin(G * 1.9 + rnd(who, 3) * 6))
    for l in lines:
        m = lips(l, G)
        if m:
            q.mouth = m; h = np.array(q.head, 'f8'); s = rnd(l, 5) * 6; q.head = tuple(h + nod * np.array([.045 * np.sin(G * 2.1 + s), .035 * m[0] - .02, .03 * np.sin(G * 1.6 + s)]))
    return q


def step(q, dist, L=.92, lift=.10, side=.09, arms=1., bob=.022, swing=.17, carry=False, foot=0.):
    """Feet for a person who has walked dist metres; a pace and the next one are L metres."""
    def f(u):
        u %= 1.
        if u < .56: return L * (.28 - u), 0., .22 * max(0, .10 - u) / .10 * -1 + .25 * max(0, u - .42) / .14
        w = (u - .56) / .44; return L * (-.28 + .56 * sm(w)), lift * np.sin(np.pi * w) ** .8, .55 * (1 - w) ** 1.5 - .25 * w
    u = dist / L; (rz, ry, ra), (lz, ly, la) = f(u), f(u + .5); q.fr = (-side, ry + foot, rz); q.fl = (side, ly + foot, lz); q.ar, q.al = ra, la; q.hip = q.hip - bob * (1 + np.cos(u * 4 * np.pi)) * .5; q.sway = .015 * np.sin(u * 2 * np.pi); q.side = q.side + .025 * np.sin(u * 2 * np.pi)
    if not carry:
        a = np.sin(u * 2 * np.pi + .4) * swing * arms; q.hr = (-.29, .78, .06 - a); q.hl = (.29, .78, .06 + a)
    q.hem = (0., .03 * np.sin(u * 4 * np.pi)); return q


def toward(a, b): return float(np.arctan2(b[0] - a[0], b[1] - a[1]))          # the yaw that faces from a to b, in x and z
def path(t, t0, p0, v, p1):
    """Walking from p0 to p1 at v metres a second from t0 on: place, metres walked, and whether they still walk."""
    p0, p1 = np.asarray(p0, 'f8'), np.asarray(p1, 'f8'); D = np.linalg.norm(p1 - p0); tt = max(t - t0, 0); a = .35; d = v * (tt * tt / (2 * a) if tt < a else tt - a / 2); d = min(d, D); return p0 + (p1 - p0) * d / max(D, 1e-6), d, 0 < d < D
