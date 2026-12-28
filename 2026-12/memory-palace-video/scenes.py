"""What happens in the house, one function for each shot. Each returns the arguments of look.house for a moment of its shot."""
from functools import lru_cache
from look import *

ONE = (1.,) * 10; NONE = (0.,) * 10; CLOSE = looking((-1.72, -.12, 1.42), (.4, -.12, 1.17))
def stops(t, T, back=False):
    """Stand at each place of T, a list of (place, arrive, leave), and walk between them. Returns the stop as a number."""
    if t <= T[0][2]: return float(T[0][0])
    for (p, _, l), (q, a, l2) in zip(T, T[1:]):
        if t < a: x = clamp((t - l) / (a - l)); return lerp(p, q, x * .25 + ss(0, 1, x) * .75)
        if t <= l2: return float(q)
    return float(T[-1][0])
def pop(t, a, d=.55):
    """From nothing to its full size, a little beyond it, and back."""
    x = clamp((t - a) / d); return 0. if x <= 0 else 1. if x >= 1 else 1 + 2.4 * (x - 1) ** 3 + 1.4 * (x - 1) ** 2
def passing(u): return dict(squeeze=ss(1.03, 1.35, u) * (1 - ss(1.75, 2., u)), shut=ss(9.0, 9.24, u) * (1 - ss(9.75, 9.95, u)))

TITLE = (("Don’t", 20, 300, 330, 0), ("Write", 20, 590, 330, 0), ("This Down", 20, 880, 262, 0), ("别记下来", 24, 1110, 170, 1)); WALL = dict(wall=1, rect=(.98, .72, 3.28, 3.02))
def cold(s, t): u = ss(0, s.dur, t); v = looking((lerp(-1.95, -1.62, u), -.12, 1.42), (.4, -.12, 1.17)); return dict(**sway(v, t, .5), light='morning', door=0., fov=50, fade=ss(.1, 1.4, t))
def title(s, t):
    a = looking((-1.62, -.12, 1.42), (.4, -.12, 1.17)); b = looking((-3.35, 1.05, 1.50), (0., 1.32, 1.52)); u = ss(0, 2.6, t); return dict(**sway(between(a, b, u), t, .5), light='morning', door=ss(3.4, 6.2, t), fov=lerp(50, 54, u), text=writing(TITLE), rise=ss(1.2, 3.2, t) * 1.25, ink=.13 * ss(1.2, 3.2, t), **WALL)
def empty(s, t):
    T = [(0, -9, s.c(0) + 2.2)] + [(i, s.c(i) + (.5 if i > 1 else -.5), s.c(i + 1) - (1.75 if i < 10 else 0) + (.55 if i < 10 else 0)) for i in range(1, 11)]; u = stops(t, T); a = looking((-3.35, 1.05, 1.50), (0., 1.32, 1.52))
    return dict(**sway(between(a, way(u), ss(0, 3.4, t)), t), light='morning', fov=lerp(54, 62, ss(0, 3, t)), text=writing(TITLE), rise=1.25, ink=.13, fade=1 - ss(s.dur - .5, s.dur, t), **WALL)
def poet(s, t): u = t / s.dur; v = looking((lerp(9.45, 10.05, u), lerp(-1.12, -.85, u), lerp(1.45, 1.30, u)), (11.75, 1.02, .82)); return dict(**v, light='dusk', fov=50, fade=ss(0, .8, t) * (1 - ss(s.dur - .7, s.dur, t)), gain=.85)
def full(s, t):
    L = {1: 1, 2: 2, 3: 3, 4: 4, 5: 5, 7: 6, 8: 7, 9: 8, 10: 9, 11: 10}; T = [(0, -9, s.c(1) - 1.4)]; q = list(L.items())
    for k, (i, p) in enumerate(q): T.append((p, s.c(i) + (.75 if i > 1 else .2), s.c(q[k + 1][0]) - .85 if k < 9 else s.dur + 1))
    u = stops(t, T); on = [1.] * 10; on[1] = ss(s.c(2) + .5, s.c(2, 1) + 2.0, t) if t < s.c(3) else 1.; on[7] = ss(s.c(9, 1) - .35, s.c(9, 1) + 1.1, t); on[9] = ss(s.c(11, 0) + 1.0, s.c(11, 0) + 3.6, t); z = s.w(10, 'opened') - .1; p = passing(u); on[8] = .30 + .70 * pop(t, z, .5)
    v = way(u); w = s.c(12); up = ss(w, w + 5, t); v = dict(eye=v['eye'], dir=(v['dir'][0] - .50 * up, v['dir'][1] + .10 * up)); return dict(**sway(v, t), light='noon', on=on, fade=ss(0, .5, t) * (1 - ss(s.dur - .5, s.dur, t)), **p)
def ask(s, t):
    T = [(0, -9, s.c(1) - 1.6)] + [(i, s.c(i) + (1.0 if i > 1 else .1), s.c(i + 1) - .95 if i < 10 else s.dur + 1) for i in range(1, 11)]; u = stops(t, T); on = [pop(t, s.e(i) + 2.9) if i != 2 else ss(s.e(i) + 2.7, s.e(i) + 3.9, t) for i in range(1, 11)]; on[7] = ss(s.e(8) + 2.8, s.e(8) + 3.6, t); on[9] = ss(s.e(10) + 2.7, s.e(10) + 4.0, t)
    return dict(**sway(way(u), t), light='late', on=on, fade=ss(0, .5, t) * (1 - ss(s.dur - .4, s.dur, t)), **passing(u))
FAR = lambda u: looking((lerp(20.5, 16.5, u), lerp(-15.2, -13.8, u), lerp(3.9, 3.3, u)), (lerp(20.5, 17.5, u), 0., 2.35)); SEEN = (1.,) * 9 + (0.,)
def test(s, t):
    a = s.c(1) - .35
    if t < a: return dict(**FAR(t / a), light='late', on=SEEN, fov=62, expo=.62, fade=ss(0, .4, t))
    v = looking((11.6, lerp(-1.55, -1.30, ss(a, s.dur, t)), 1.42), (11.6, 2.6, 1.46)); k = .92; x, y = s.w(1, 'eightythree') - .4, s.w(1, 'seventyone') - .3; b = s.c(2) - .1; q = ss(b, b + 1.6, t); A = (lerp(.83, .40, q) * k, lerp(.71, .61, q) * k); g = lambda n, p, sz, w=0: (n, p - font('Commissioner', sz, wght=800).measureText(n) / 2, w, sz, 0)
    l0, l1 = 420, 1180; key = [g('read ×4', l0, 92, 330), g('read, then asked ×3', l1, 92, 330)]; c1, c2 = s.w(2, 'forty') - .3, s.w(2, 'sixtyone') - .3
    if t < b: key += [g('83%', l0, 210, 220)] * (t > x) + [g('71%', l1, 210, 220)] * (t > y)
    else: key += [g('40%', l0, 210, 220)] * (t > c1) + [g('61%', l1, 210, 220)] * (t > c2)
    return dict(**v, light='late', pair=tuple(max(h, .02) for h in A), fov=50, text=writing(tuple(key), (1600, 400)), wall=2, rect=(9.6, 1.98, 13.6, 2.98), ink=.88, rise=0., sunk=0., fade=ss(a, a + .35, t) * (1 - ss(s.dur - .4, s.dur, t)))
STEP = 3.3
def marks(s): t0 = s.e(0) + .1; return [t0 + .55 + STEP * k for k in range(10)]           # when each place comes into view, from the roof down
def back(s, t):
    M = marks(s); T = [(10 - k, M[k], M[k] + 1.45) for k in range(10)]; T[0] = (10, -9, M[0] + 1.45); T[-1] = (1, M[9], 999); u = stops(t, T); on = [0.] * 10
    for k in range(10): i = 9 - k; on[i] = pop(t, M[k] + .75, .45) if i not in (1, 7, 9) else ss(M[k] + .55, M[k] + 1.35, t)
    p = passing(u); p['shut'] = ss(9.0, 8.80, u) * (1 - ss(8.45, 8.3, u)) if u < 9 else 0.; p['squeeze'] = 0.
    return dict(**sway(way(u, True), t), light='dusk', gain=.80 * lerp(.33, 1., ss(1.2, 2.3, u)), on=on, fade=ss(0, .5, t) * (1 - ss(s.dur - .5, s.dur, t)), **p)
def good(s, t):
    a, b, c = s.c(1) - .35, s.c(2) - .35, s.c(3) - .35
    if t < a: return dict(**FAR(1 - t / a), light='dusk', on=SEEN, fov=62, expo=1.9, fade=ss(0, .5, t))
    if t < b: return dict(**sway(way(lerp(.35, .95, ss(a, b, t))), t), light='late', on=ONE)
    if t < c: return dict(**sway(way(lerp(5.95, 6.1, ss(b, c, t))), t), light='late', on=[1., 1., 1., 1., 1., 1 - ss(b + .6, b + 1.6, t), 1., 1., 1., 1.])
    q = s.c(3, 1); on = [1 - ss(q + .22 * i, q + .22 * i + .5, t) for i in range(9)] + [0.]; return dict(**FAR(-.15 * (t - c) / (s.dur - c)), light='dusk', on=on, fov=62, expo=1.9 * (1 - .45 * ss(q, q + 2.6, t)), fade=1 - ss(s.dur - .5, s.dur, t))
def ending(s, t):
    a = s.e(1) + .35; z = s.c(4) - .5; h = way(lerp(1.6, 1.25, ss(0, a, t)), True); y = .55 * math.sin(clamp((t - s.c(1)) / max(a - s.c(1), .1)) * 2 * math.pi) * ss(s.c(1), s.c(1) + .5, t) * (1 - ss(a - .4, a, t)); h = dict(eye=h['eye'], dir=(h['dir'][0] + y, h['dir'][1] - .3 * abs(y))); k = looking((1.16, .02, 1.24), (1.625, .64, .965)); h['dir'] = (h['dir'][0] - 2 * math.pi * round((h['dir'][0] - k['dir'][0]) / (2 * math.pi)), h['dir'][1])
    if t < z: u = ss(a, a + 1.25, t); return dict(**sway(between(h, k, u), t, lerp(1, .25, u)), light='morning', fov=lerp(62, 40, u), fade=ss(0, .5, t), gain=lerp(.36, 1.15, u))
    return dict(**sway(CLOSE, t, .4), light='morning', door=1 - ss(z + .1, z + 1.3, t) if t < z + 1.3 else 0., keys_=0., fov=50, fade=1 - ss(s.dur - 1.6, s.dur - .2, t))
SC = dict(cold=cold, title=title, empty=empty, poet=poet, full=full, ask=ask, test=test, back=back, good=good, keys=ending)
@lru_cache(12)
def opening(sid):
    """The exposure of a shot, frame by frame. An eye takes about half a second to get used to another room; a cut is a cut."""
    s = timeline()['by'][sid]; K = [SC[sid](s, k / FPS) for k in range(int(s.dur * FPS) + 2)]; e = np.log([k['expo'] if 'expo' in k else exposure(**{'on': NONE, **k}) * k.get('gain', 1.) for k in K]); cut = [0] + [i for i in range(1, len(K)) if K[i]['light'] != K[i - 1]['light'] or math.dist(K[i]['eye'], K[i - 1]['eye']) > .5] + [len(K)]; w = np.hanning(33)[1:-1]; w /= w.sum()
    return np.exp(np.concatenate([np.convolve(np.pad(e[a:b], 15, 'edge'), w, 'valid') for a, b in zip(cut, cut[1:])]))
def picture(t, spp=4): s = at(t); u = t - s.start; k = SC[s.id](s, u); k.update(gain=1., expo=float(np.interp(u * FPS, np.arange(len(opening(s.id))), opening(s.id)))); return caption(house(**k, time=t, spp=spp), t)
