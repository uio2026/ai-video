"""An egg as a ball of two materials, and the heat that walks into it: python egg.py prints the table the film uses.

Heat is conducted from the water through the white into the yolk (no convection: a white that has begun to set doesn't stir). The yolk's
radius is that of its share of the volume. Properties are the usual published ones for white and yolk. The state of an egg is judged by
temperature at three places, with the temperatures at which its proteins set.
"""
import math, functools
import numpy as np
WHITE = dict(k=.54, rho=1034., c=3800.); YOLK = dict(k=.36, rho=1032., c=3000.)     # W/mK, kg/m3, J/kgK
N = 160; SET_WHITE, FIRM_WHITE, SET_YOLK, FIRM_YOLK = 62., 80., 65., 70.
def size(grams=60.):
    """Radius of the ball without the shell, and of the yolk (31 % of the volume of what is eaten)."""
    v = grams * .89 / 1.034e6; r = (3 * v / (4 * math.pi)) ** (1 / 3); return r, r * .31 ** (1 / 3)
@functools.lru_cache(64)
def cook(water, grams=60., start=5., secs=1200, h=1500.):
    """water: a temperature, or a tuple of (seconds, temperature) steps. Returns T[second, shell of the ball], from the middle out."""
    R, Ry = size(grams); r = (np.arange(N) + .5) * R / N; e = np.arange(N + 1) * R / N; yolk = r < Ry; k = np.where(yolk, YOLK['k'], WHITE['k']); C = np.where(yolk, YOLK['rho'] * YOLK['c'], WHITE['rho'] * WHITE['c']); dr = R / N; V = (e[1:] ** 3 - e[:-1] ** 3) / 3; A = e ** 2; kf = 2 * k[1:] * k[:-1] / (k[1:] + k[:-1]); shell = 1 / (1 / h + .00035 / 2.2 + dr / 2 / k[-1])      # water film, shell, half a step
    n = int(math.ceil(1 / (.2 * dr ** 2 * C.min() / k.max()))); dt = 1 / n; T = np.full(N, float(start)); out = [T.copy()]
    plan = ((1e9, water),) if not isinstance(water, tuple) else water; ends = np.cumsum([p[0] for p in plan])
    for s in range(secs):
        w = plan[min(int(np.searchsorted(ends, s, 'right')), len(plan) - 1)][1]
        for _ in range(n): q = np.zeros(N + 1); q[1:-1] = kf * A[1:-1] * np.diff(T) / dr; q[-1] = shell * A[-1] * (w - T[-1]); T = T + dt * np.diff(q) / (V * C)
        out.append(T.copy())
    return np.array(out)
def at(T, s, where, grams=60.): R, Ry = size(grams); r = {'middle': 0., 'edge': Ry, 'white': (R + Ry) / 2, 'skin': R}[where] if isinstance(where, str) else where * R; return float(np.interp(r, (np.arange(N) + .5) * R / N, T[int(s)]))
def when(T, where, temp, grams=60.): return next((s for s in range(len(T)) if at(T, s, where, grams) >= temp), None)
def williams(grams=57., start=4., yolk=63., water=100.): return 60 * 4.5 * (grams / 57) ** (2 / 3) * math.log(.76 * (start - water) / (yolk - water)) / math.log(.76 * (4 - 100.) / (63 - 100.))
def boils(metres): return 100 - metres / 300.
if __name__ == '__main__':
    T = cook(100.)
    for m in (4, 5, 6, 7, 8, 9, 10, 11, 12, 13): print(m, 'min  middle', *(f'{w} {at(T, m * 60, w):.0f}' for w in ('middle', 'edge', 'white', 'skin')))
    print('yolk edge sets', when(T, 'edge', 65) / 60, 'middle sets', when(T, 'middle', 65) / 60, 'middle firm', when(T, 'middle', 70) / 60); print('formula, yolk edge 63:', williams(60, 5) / 60, 'here', when(T, 'edge', 63) / 60)
    for g in (50, 60, 70): print(g, 'g', when(cook(100., g), 'edge', 65, g) / 60, when(cook(100., g), 'middle', 65, g) / 60)
    for s in (5., 20.): print('from', s, when(cook(100., 60., s), 'edge', 65) / 60)
    for h in (0, 1500, 3000): print(h, 'm', boils(h), when(cook(boils(h)), 'edge', 65) / 60)
    P = cook(tuple((120, 100. if i % 2 == 0 else 30.) for i in range(16)), 60., 20., 1920); print('two baths, last cycle: middle', [round(at(P, s, 'middle')) for s in range(1680, 1921, 60)], 'edge', [round(at(P, s, 'edge')) for s in range(1680, 1921, 60)], 'white', [round(at(P, s, 'white')) for s in range(1680, 1921, 60)], 'white max', round(max(at(P, s, 'white') for s in range(1921))))
