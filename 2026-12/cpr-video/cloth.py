"""The ribbon: nine and a half metres of silk, simulated for the whole film. It flies while somebody presses, and never for any other reason.

Each press sends a gust down the room and adds a little to the wind. Without presses the wind is gone in about two seconds. How fast it grows and
falls was set by hand, after what has been measured in animals; the way the silk moves in that wind is calculated.
"""
import math, sys
from pathlib import Path
import numpy as np
from numba import njit
from beats import *
NU, NV = 191, 6; LONG, WIDE = 950., 22.; X0, Y0 = -62., 64.; SUB = 14; SCALE = 25.
@njit(cache=True)
def path(y):
    u = min(max((y - Y0) / 830., 0.), 1.); return X0 + 141. * u * u * (3 - 2 * u)
@njit(cache=True, fastmath=True)
def step(p, v, pin, P, U, t, tp, dt, n):
    nu, nv = NU, NV; du, dv = LONG / (nu - 1), WIDE / (nv - 1); dd = math.sqrt(du * du + dv * dv); front = Y0 - 60 + 1090. * P ** .75
    q = np.empty_like(p)
    for s in range(n):
        q[:] = p
        for i in range(nu):
            y = p[i, 2, 1]; e = min(max((front + 90 - y) / 180., 0.), 1.); e = e * e * (3 - 2 * e); g = 0.                      # the air, the same across the ribbon
            if e > 0:
                for k in range(len(tp)):
                    age = t - tp[k]; d = (y - Y0 - 520. * age) / 62.
                    if 0 <= age < 2.6 and abs(d) < 3: g += math.exp(-d * d)
            h = P * (92. + 34. * math.sin(y * .0052 + .55 * t + .4)) + e * (16. + 14. * P) * math.sin(y * .0236 - 4.7 * t) + g * 30. * P; px = path(y); sl = (path(y + 8.) - path(y - 8.)) / 16.; wy = e * U * (1. + .55 * g); side = 46. * math.sin(y * .0131 - 2.1 * t + 1.) + 22. * math.sin(y * .031 + 1.3 * t); kn, kt = 10.5, 2.3 + 1.6 * e
            for j in range(nv):
                if pin[i, j]: continue
                i1, i0, j1, j0 = min(i + 1, nu - 1), max(i - 1, 0), min(j + 1, nv - 1), max(j - 1, 0); a0, a1, a2 = p[i1, j, 0] - p[i0, j, 0], p[i1, j, 1] - p[i0, j, 1], p[i1, j, 2] - p[i0, j, 2]; b0, b1, b2 = p[i, j1, 0] - p[i, j0, 0], p[i, j1, 1] - p[i, j0, 1], p[i, j1, 2] - p[i, j0, 2]
                nx, ny, nz = a1 * b2 - a2 * b1, a2 * b0 - a0 * b2, a0 * b1 - a1 * b0; l = 1. / (math.sqrt(nx * nx + ny * ny + nz * nz) + 1e-9); nx *= l; ny *= l; nz *= l
                wx = wy * sl + e * ((px - p[i, j, 0]) * 1.7 + side); wz = e * min(max((h - p[i, j, 2]) * 5., -150.), 330.)
                rx, ry, rz = wx - v[i, j, 0], wy - v[i, j, 1], wz - v[i, j, 2]; c = rx * nx + ry * ny + rz * nz
                v[i, j, 0] += dt * (kn * c * nx + kt * rx); v[i, j, 1] += dt * (kn * c * ny + kt * ry); v[i, j, 2] += dt * (kn * c * nz + kt * rz - 981.)
                for k in range(3): p[i, j, k] += v[i, j, k] * dt
        for it in range(4):
            fw = it % 2 == 0
            for ii in range(nu):
                i = ii if fw else nu - 1 - ii
                for j in range(nv):
                    for di, dj, L, w in ((1, 0, du, 1.), (0, 1, dv, 1.), (1, 1, dd, .35), (1, -1, dd, .35), (2, 0, 2 * du, .045), (0, 2, 2 * dv, .25)):
                        a, b = i + di, j + dj
                        if a >= nu or b < 0 or b >= nv: continue
                        x, y, z = p[a, b, 0] - p[i, j, 0], p[a, b, 1] - p[i, j, 1], p[a, b, 2] - p[i, j, 2]; l = math.sqrt(x * x + y * y + z * z) + 1e-9; m0, m1 = 0. if pin[i, j] else 1., 0. if pin[a, b] else 1.
                        if m0 + m1 == 0: continue
                        c = w * (l - L) / l / (m0 + m1)
                        p[i, j, 0] += c * x * m0; p[i, j, 1] += c * y * m0; p[i, j, 2] += c * z * m0; p[a, b, 0] -= c * x * m1; p[a, b, 1] -= c * y * m1; p[a, b, 2] -= c * z * m1
            for i in range(nu):
                for j in range(nv):
                    f = .35 + .25 * ((i * 7 + j * 3) % 5) / 5.
                    if p[i, j, 2] < f and not pin[i, j]: p[i, j, 2] = f; p[i, j, 0] = q[i, j, 0] + (p[i, j, 0] - q[i, j, 0]) * .55; p[i, j, 1] = q[i, j, 1] + (p[i, j, 1] - q[i, j, 1]) * .55
        for i in range(nu):
            for j in range(nv):
                for k in range(3): v[i, j, k] = min(max((p[i, j, k] - q[i, j, k]) / dt, -1500.), 1500.) * .9995
        t += dt
def wind():
    """The strength of the wind at every frame, 0 to 1."""
    n = round(timeline()['duration'] * FPS) + 1; P = np.zeros(n); p = 0.; pr = presses(); k = 0; last = -9.; en = cues()['enough']
    for i in range(n):
        t = i / FPS
        while k < len(pr) and pr[k] <= t: aim = strength(pr[k]); p += (aim - p) * (.115 if p < aim else .10); last = pr[k]; k += 1
        if t > en: p += (.96 - p) * .02                                        # somebody else has taken over
        elif t - last > .62: p *= math.exp(-1 / FPS / .62)
        P[i] = p
    return P
def start(seed=3, wavy=66.):
    """The ribbon as it lies on the floor before anything has happened."""
    s = np.linspace(0, LONG, NU); w = np.linspace(-WIDE / 2, WIDE / 2, NV); y = np.zeros(NU); x = np.zeros(NU); a = np.radians(wavy) * np.sin(s * .0215) * np.clip(s / 90, 0, 1); x[1:] = np.cumsum(np.sin(a[1:])) * LONG / (NU - 1); y[1:] = np.cumsum(np.cos(a[1:])) * LONG / (NU - 1); x += X0 + .11 * y; y += Y0; tx, ty = np.gradient(x), np.gradient(y); l = np.hypot(tx, ty)
    p = np.zeros((NU, NV, 3)); p[..., 0] = x[:, None] + ty[:, None] / l[:, None] * w; p[..., 1] = y[:, None] - tx[:, None] / l[:, None] * w; p[..., 2] = 7 + 5 * np.sin(s * .09)[:, None] + np.random.default_rng(seed).normal(0, .3, (NU, NV)); pin = np.zeros((NU, NV), 'b1'); pin[:2] = True; p[:2, :, 2] = 1.2; p[:2, :, 0] = X0 + w; p[0, :, 1] = Y0; p[1, :, 1] = Y0 + 5; return p, pin
def part(job):
    """One stretch of the film, a to b in frames, with a run-up before it that is thrown away."""
    a, b, P = job; pr = np.array(presses()); no = np.array([-99.]); p, pin = start(); v = np.zeros_like(p); dt = 1 / FPS / SUB; out = np.zeros((b - a, NU, NV, 3), 'i2')
    for i in range(75): step(p, v, pin, 0., 0., 0., no, dt, SUB)
    for i in range(max(a - 9 * FPS, 0), b):
        t = i / FPS; near = pr[(pr > t - 3) & (pr < t + .1)]; step(p, v, pin, float(P[i]), float(120 + 330 * P[i]) if P[i] > .01 else 0., t, near if len(near) else no, dt, SUB)
        if i >= a: out[i - a] = np.round(p * SCALE)
    assert np.isfinite(p).all(), (a, b); return a, out
CUTS = ('title', 'call', 'hands', 'beat', 'fears', 'tired', 'box', 'truth', 'end')          # at these cuts nobody sees that the ribbon was somewhere else a moment ago
def run():
    from concurrent.futures import ProcessPoolExecutor
    P = wind(); n = len(P); e = [0] + [round(timeline()['by'][c].start * FPS) for c in CUTS] + [n]; out = np.zeros((n, NU, NV, 3), 'i2')
    with ProcessPoolExecutor(5) as ex:
        for a, o in ex.map(part, [(a, b, P) for a, b in zip(e, e[1:])]): out[a:a + len(o)] = o
    np.savez(HERE / 'build/cloth.npz', p=out, P=P.astype('f4')); return out, P
if __name__ == '__main__':
    import time; a = time.time(); o, P = run(); q = o / SCALE; hi = q[..., 2].mean((1, 2)); c = cues(); print(f'{len(o)} frames in {time.time() - a:.0f} s, stretch {np.linalg.norm(np.diff(q[::50], axis=1), axis=-1).max() / (LONG / (NU - 1)):.2f}')
    for k in ('begin', 'halt', 'again', 'change', 'analyse', 'resume', 'enough'): i = int(c[k] * FPS); print(k, round(c[k], 1), 'height', [round(float(hi[min(i + d * 15, len(hi) - 1)])) for d in range(-2, 24, 2)])
