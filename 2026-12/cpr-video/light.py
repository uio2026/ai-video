"""The light in the room: a white box with four windows, calculated by letting light go back and forth between its walls (radiosity).

Three solutions are kept, and the camera mixes them: the sky in the windows, the Sun's patches after their first bounce, and the open door.
"""
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
LO, HI = np.array([-260., -260., 0.]), np.array([260., 1040., 330.])          # x across, y into the depth, z up, in centimetres
WIN = [(-20., 80.), (300., 80.), (620., 80.), (940., 60.)]; WZ = (62., 292.)       # the windows in the left wall: the middle and half the width
SUN = np.array([.93, .18, -.30]); SUN = SUN / np.linalg.norm(SUN); DOOR = (30., 128., 216.)       # the way sunlight goes; the door in the far wall: from x, to x, height
N = (18, 44, 12); WALLS = [(0, 0), (0, 1), (1, 0), (1, 1), (2, 0), (2, 1)]                        # axis, side
def net():
    P, Nn, A, sh = [], [], [], []
    for ax, sd in WALLS:
        u, w = [k for k in range(3) if k != ax]; a = LO[u] + (np.arange(N[u]) + .5) / N[u] * (HI[u] - LO[u]); b = LO[w] + (np.arange(N[w]) + .5) / N[w] * (HI[w] - LO[w]); q = np.zeros((N[w], N[u], 3)); q[..., ax] = (LO, HI)[sd][ax]; q[..., u] = a[None]; q[..., w] = b[:, None]; n = np.zeros(3); n[ax] = 1 if sd == 0 else -1
        P.append(q.reshape(-1, 3)); Nn.append(np.tile(n, (q.shape[0] * q.shape[1], 1))); A.append(np.full(q.shape[0] * q.shape[1], (HI[u] - LO[u]) / N[u] * (HI[w] - LO[w]) / N[w])); sh.append(q.shape[:2])
    return np.concatenate(P), np.concatenate(Nn), np.concatenate(A), sh
def solve():
    P, Nn, A, sh = net(); n = len(P); F = np.zeros((n, n), 'f4')
    for i in range(0, n, 400): d = P[None] - P[i:i + 400, None]; r2 = (d ** 2).sum(-1) + 1e-6; c1 = np.maximum((d * Nn[i:i + 400, None]).sum(-1), 0); c2 = np.maximum(-(d * Nn[None]).sum(-1), 0); F[i:i + 400] = c1 * c2 / (np.pi * r2 * r2 + A[None] * r2) * A[None]
    F /= np.maximum(F.sum(1, keepdims=True), 1e-9); k = np.cumsum([0] + [a * b for a, b in sh]); rho = np.full((n, 3), .84); fl = slice(k[4], k[5]); rho[fl] = (.62, .55, .47); rho[k[0]:k[1]] = .8
    E = {}; i = np.arange(k[0], k[1]); y, z = P[i, 1], P[i, 2]; hy, hz = (HI[1] - LO[1]) / N[1] / 2, (HI[2] - LO[2]) / N[2] / 2; ov = lambda c, h, a, b: np.clip(np.minimum(c + h, b) - np.maximum(c - h, a), 0, None) / (2 * h); f = sum(ov(y, hy, m - w, m + w) for m, w in WIN) * ov(z, hz, *WZ); E['sky'] = np.zeros((n, 3)); E['sky'][i] = f[:, None] * np.array([.86, .95, 1.06]) * 6.2
    q = np.zeros((n, 3)); R = np.random.default_rng(1)
    for s in range(24):                                                        # the Sun's patches, sampled
        for j, (ax, sd) in enumerate(WALLS):
            if (ax, sd) not in ((2, 0), (0, 1), (1, 1)): continue
            i = np.arange(k[j], k[j + 1]); p = P[i].copy()
            for a in range(3):
                if a != ax: p[:, a] += R.uniform(-.5, .5, len(i)) * (HI[a] - LO[a]) / N[a]
            t = (p[:, 0] - LO[0]) / SUN[0]; h = p - SUN * t[:, None]; lit = sum((np.abs(h[:, 1] - m) < w) for m, w in WIN) * (h[:, 2] > WZ[0]) * (h[:, 2] < WZ[1]); q[i] += lit[:, None] * max(-(SUN @ Nn[i[0]]), 0) * np.array([1.06, .95, .80]) * 5.2 / 24
    E['sun'] = q * rho; j = k[3]; i = np.arange(k[3], k[4]); x, z = P[i, 0], P[i, 2]; hx = (HI[0] - LO[0]) / N[0] / 2; E['door'] = np.zeros((n, 3)); E['door'][i] = (ov(x, hx, DOOR[0], DOOR[1]) * ov(z, hz, 0, DOOR[2]))[:, None] * np.array([1.1, 1.0, .86]) * 9; out = []
    for nm in ('sky', 'sun', 'door'):
        B = E[nm].copy()
        for _ in range(60): B = E[nm] + rho * (F @ B)
        G = F @ B                                                                # what arrives at each patch (before the Sun itself, which the shader adds sharply)
        for K_, j, (a, b) in [(K_, j, s_) for K_ in (G, B) for j, s_ in enumerate(sh)]: m = np.zeros((44, 44, 3), 'f4'); g = K_[k[j]:k[j + 1]].reshape(a, b, 3); yy, xx = np.linspace(0, a - 1, 44), np.linspace(0, b - 1, 44); y0, x0 = np.minimum(yy.astype(int), a - 2), np.minimum(xx.astype(int), b - 2); fy, fx = (yy - y0)[:, None, None], (xx - x0)[None, :, None]; m[:] = (g[y0][:, x0] * (1 - fx) + g[y0][:, x0 + 1] * fx) * (1 - fy) + (g[y0 + 1][:, x0] * (1 - fx) + g[y0 + 1][:, x0 + 1] * fx) * fy; out.append(m)
        print(nm, 'floor', G[fl].mean(0).round(2), 'far wall', G[k[3]:k[4]].mean(0).round(2))
    o = np.stack(out).reshape(3, 2, 6, 44, 44, 3); np.save(HERE / 'build/light.npy', o.transpose(1, 0, 2, 3, 4, 5))         # first what arrives, then what each wall gives
if __name__ == '__main__': solve()
