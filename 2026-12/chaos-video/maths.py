"""Every curve in the film, really computed: python maths.py prints and checks them."""
import math
from functools import lru_cache
import numpy as np
GAP = .000127      # what Lorenz left out
def rk4(f, y, h, n):
    y = np.asarray(y, 'f8'); out = np.empty((n + 1, *y.shape)); out[0] = y
    for i in range(n): a = f(y); b = f(y + h / 2 * a); c = f(y + h / 2 * b); d = f(y + h * c); y = y + h / 6 * (a + 2 * b + 2 * c + d); out[i + 1] = y
    return out
def lorenz(y): x, v, z = y[..., 0], y[..., 1], y[..., 2]; return np.stack([10 * (v - x), x * (28 - z) - v, x * v - 8 / 3 * z], -1)
@lru_cache(None)
def twins(T=40., h=.005):
    """Two runs of the three equations. The second starts .000127 lower, as .506 lies below .506127."""
    s = rk4(lorenz, (1., 1., 1.), h, 4000)[-1]; s = s * 1.; s[0] = 5.06127; return rk4(lorenz, np.stack([s, s - (GAP * 10, 0, 0)]), h, int(T / h))
@lru_cache(None)
def attractor(T=95., h=.005): return rk4(lorenz, rk4(lorenz, (1., 1., 1.), h, 3000)[-1], h, int(T / h))
@lru_cache(None)
def crowd(n=36, T=30., h=.01, seed=4): s = attractor()[2200]; r = np.random.default_rng(seed); return rk4(lorenz, s + r.normal(0, .02, (n, 3)), h, int(T / h))
def double(y, g=9.81):      # two equal rods, two equal weights
    a, b, u, v = (y[..., i] for i in range(4)); d = a - b; m = 3 - np.cos(2 * d); return np.stack([u, v, (-3 * g * np.sin(a) - g * np.sin(a - 2 * b) - 2 * np.sin(d) * (v * v + u * u * np.cos(d))) / m, 2 * np.sin(d) * (2 * u * u + 2 * g * np.cos(a) + v * v * np.cos(d)) / m], -1)
@lru_cache(None)
def pendulums(T=40., h=1 / 960): return rk4(double, [(2.05, 2.35, 0, 0), (2.0502, 2.35, 0, 0)], h, int(T / h))
def energy(y, g=9.81): a, b, u, v = (y[..., i] for i in range(4)); return u * u + .5 * v * v + u * v * np.cos(a - b) - 2 * g * np.cos(a) - g * np.cos(b)
@lru_cache(None)
def rabbits(w=2600, lo=2.6, hi=4., keep=420, skip=900):
    r = np.linspace(lo, hi, w); x = np.full(w, .4)
    for _ in range(skip): x = r * x * (1 - x)
    o = np.empty((keep, w), 'f4')
    for i in range(keep): x = r * x * (1 - x); o[i] = x
    return r, o
if __name__ == '__main__':
    t = twins(); d = np.linalg.norm(t[:, 0] - t[:, 1], axis=1); print('one part in', round(.506127 / GAP)); print('the gap reaches a tenth of the picture after', round(float(np.argmax(d > 4) * .005), 1), 'units of time; it doubles about every', round(float(np.log(2) / np.polyfit(np.arange(600, 2400) * .005, np.log(d[600:2400]), 1)[0]), 2)); p = pendulums(); e = energy(p); assert np.abs(e - e[0]).max() < 1e-3, np.abs(e - e[0]).max(); q = np.abs(np.sin((p[:, 0, 1] - p[:, 1, 1]) / 2)); print('the pendulums differ visibly after', round(float(np.argmax(q > .15)) / 960, 1), 's; energy kept'); r, o = rabbits(); f = lambda x: len(np.unique(np.round(o[:, np.argmin(np.abs(r - x))], 4))); print('rabbits: numbers visited at 2.8, 3.2, 3.5, 3.55, 3.7, 3.835:', [f(x) for x in (2.8, 3.2, 3.5, 3.55, 3.7, 3.835)]); assert [f(x) for x in (2.8, 3.2, 3.5, 3.55)] == [1, 2, 4, 8] and f(3.835) == 3
