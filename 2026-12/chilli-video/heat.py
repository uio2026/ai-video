"""Warmth that goes from a hand into a table and out again: a real calculation, in ten thin layers of wood.   python heat.py writes build/heat/*.npy

Each file is the surface of the table over time, one picture every STEP seconds. rect says which part of the table it is, in centimetres.
"""
import math
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; ROOM = 22.6; STEP = .1
# wood across the grain: conductivity 0.15 W/mK, 600 kg to the cubic metre, 1700 J/kgK
K, RC, DZ, LAYERS = .15, 600 * 1700., .0010, 10
def flow(shape, dx, seconds, touch, start=None, every=1):
    """touch(t) gives (how firmly the surface is touched, 0 to 1, and how warm the thing is), as arrays; the air takes warmth away all the time."""
    a = K / RC; dt = STEP / 2; T = np.zeros((LAYERS, *shape), 'f4') if start is None else start.copy(); out = []; n = round(seconds / STEP)
    for i in range(n):
        out.append(T[0].astype('f2').copy())
        for _ in range(2):
            m, w = touch(i * STEP); f = np.zeros_like(T); d = (T[1:] - T[:-1]) * K / DZ; f[:-1] += d; f[1:] -= d; f[0] += 420. * m * (w - ROOM - T[0]) - 11. * T[0]
            P = np.pad(T, ((0, 0), (1, 1), (1, 1)), 'edge'); f += (P[:, 2:, 1:-1] + P[:, :-2, 1:-1] + P[:, 1:-1, 2:] + P[:, 1:-1, :-2] - 4 * T) * K / (dx * dx) * DZ; T = T + f * dt / (RC * DZ)
    return np.stack(out), T
def pressed(v, t, rect, dx, below=.55):
    """Where a thing touches the table: its points that are nearly down, joined by their triangles."""
    import cv2
    w, h = round((rect[2] - rect[0]) / dx), round((rect[3] - rect[1]) / dx); m = np.zeros((h * 4, w * 4), 'u1'); low = v[t][:, :, 2].max(1) < below; p = np.stack([(v[:, 0] - rect[0]) / dx, (v[:, 1] - rect[1]) / dx], 1) * 4; [cv2.fillConvexPoly(m, q, 255) for q in np.round(p[t[low]]).astype('i4')]; return cv2.resize(cv2.GaussianBlur(m, (0, 0), 3), (w, h), interpolation=cv2.INTER_AREA).astype('f4') / 255
def runs():
    """The stretches of table that the film shows: hands that rest and go, the title written with a warm finger, and a table where people help themselves."""
    from look import arr, FLAT, tilt, qrot, timeline, font, skia, TITLE_RECT, letters
    from scenes import plan
    O = {}; v, t = arr('hand.flat')[:2]
    def print_(p, turn=0.): w = np.stack([qrot(tilt(0, turn), a) for a in v]); w = w + np.asarray(p) - (0, 0, w[:, 2].min()); return w
    # the first picture: the hand has rested there for a while when the film begins
    P = plan('cold'); r = (0, -14, 42, 18); m = pressed(print_((21, 2, 0)), t, r, .2); _, T0 = flow(m.shape, .002, 14., lambda s: (m, 33.)); O['cold'] = flow(m.shape, .002, timeline()['by']['cold'].dur, lambda s: (m * (s < P['lift']), 33.), T0)[0]; O['cold.r'] = r
    # the title: each letter is pressed down for a moment, one after the other
    r = TITLE_RECT; dx = .1; w, h = round((r[2] - r[0]) / dx), round((r[3] - r[1]) / dx); L = letters(w, h); M = np.stack([m for _, m in L]); at0 = np.array([a for a, _ in L])[:, None, None]
    O['title'] = flow((h, w), .001, timeline()['by']['title'].dur, lambda s: ((M * ((s >= at0) & (s < at0 + 1.0))).max(0) * 2.2, 44.))[0]; O['title.r'] = r
    P = plan('again'); r = (-34, -20, 34, 16); G = [(a, pressed(print_(p, q), t, r, .25)) for a, p, q in P['rests']]; O['again'] = flow(G[0][1].shape, .0025, timeline()['by']['again'].dur, lambda s: (np.max([m * (a <= s < a + 1.0) for a, m in G], 0) * 2.5, 33.5))[0]; O['again.r'] = r
    f = HERE / 'build/heat'; f.mkdir(exist_ok=True, parents=True); np.savez(f / 'table.npz', **O); print({k: (x.shape, round(float(x.max()), 1)) for k, x in O.items() if '.' not in k})
if __name__ == '__main__': runs()
