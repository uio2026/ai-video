"""The cat, as one closed line, and what it costs in circles: python cat.py

A line is walked once round at a steady pace. Its position, as a complex number, is a sum of steady turns (the Fourier series). The arms
are put on in order of length, the longest first. An arm that turns k times while the lamp goes round once has the whole number k."""
import functools
import numpy as np
from scipy.interpolate import CubicSpline
# a sitting cat, seen from the front, one side of it: (x, y) up is positive; corner points are given twice
RIGHT = [(0, 86), (12, 85), (22, 84), (22, 84), (32, 106), (32, 106), (39, 78), (42, 66), (40, 55), (33, 46), (30, 40), (38, 22), (45, 2), (47, -18), (45, -36), (50, -44), (46, -50), (30, -51), (12, -51), (0, -48)]
TAIL = [(47, -30), (62, -44), (80, -40), (86, -22), (78, -8), (74, 4), (80, 14), (88, 12), (90, 6), (97, 10), (92, 24), (76, 26), (64, 12), (68, -8), (74, -22), (70, -31), (62, -30), (49, -14)]
WHISK = [((41, 63), (72, 72)), ((42, 59), (76, 59)), ((40, 55), (71, 45))]
def smooth(pts, n=60):
    """A smooth line through the points; a point that is given twice is a corner."""
    out, run = [], [pts[0]]
    for p in pts[1:]:
        if p == run[-1]: out.append(run); run = [p]
        else: run.append(p)
    out.append(run); L = []
    for r in out:
        r = np.array(r, 'f8'); s = np.r_[0, np.cumsum(np.hypot(*np.diff(r, axis=0).T))]; q = np.linspace(0, s[-1], n * len(r)); L.append(np.stack([np.interp(q, s, r[:, i]) if len(r) < 3 else CubicSpline(s, r[:, i])(q) for i in (0, 1)], 1))
    return np.concatenate(L)
def spikes(line, wh, side=1):
    """Whiskers: from the cheek straight out and straight back."""
    for (a, b) in wh:
        i = int(np.argmin(np.hypot(line[:, 0] - side * a[0], line[:, 1] - a[1]))); t = np.linspace(0, 1, 90)[:, None]; p, q = line[i], np.array((side * b[0], b[1])); line = np.concatenate([line[:i + 1], p + (q - p) * t, q + (p - q) * t, line[i:]])
    return line
@functools.lru_cache(4)
def outline(whiskers=False, n=8192):
    """n points at equal distances along the line, as complex numbers; the cat is about 157 high."""
    r = smooth(RIGHT); l = smooth([(-x, y) for x, y in RIGHT[::-1]]); i0 = int(np.argmin(np.hypot(r[:, 0] - 47, r[:, 1] + 14))); i1 = int(np.argmin(np.hypot(r[:, 0] - 47, r[:, 1] + 30))); tail = smooth(TAIL[::-1]); r = np.concatenate([r[:i0], tail, r[i1:]])
    if whiskers: r = spikes(r, WHISK); l = spikes(l, WHISK, -1)
    p = np.concatenate([r, l]); z = p[:, 0] + 1j * p[:, 1]; z = z[np.r_[True, np.abs(np.diff(z)) > 1e-9]]; z = np.r_[z, z[0]]; s = np.r_[0, np.cumsum(np.abs(np.diff(z)))]; q = np.arange(n) / n * s[-1]; return np.interp(q, s, z.real) + 1j * np.interp(q, s, z.imag)
@functools.lru_cache(4)
def arms(whiskers=False):
    """(turns, complex length) of every arm, the longest first; the arm that doesn't turn only says where the middle is."""
    z = outline(whiskers); c = np.fft.fft(z) / len(z); k = np.fft.fftfreq(len(z), 1 / len(z)).astype(int); o = [i for i in np.argsort(-np.abs(c)) if k[i] != 0]; return k[o], c[o], c[0]
def lamp(n, t, whiskers=False):
    """Where the lamp is, with n arms, at the times t (one round = 1)."""
    k, c, m = arms(whiskers); t = np.atleast_1d(t); return m + np.exp(2j * np.pi * np.outer(t, k[:n])) @ c[:n]
def miss(n, whiskers=False, m=2048):
    """The largest distance between the lamp's line and the cat, as a share of the cat's height."""
    z = outline(whiskers); s = z[::len(z) // m]; return float(np.abs(lamp(n, np.arange(m) / m, whiskers) - s).max() / 157)
def cost(tol, whiskers=False):
    """How many arms are needed so that the line is nowhere further off than tol."""
    a, b = 1, 4000
    while a < b: q = (a + b) // 2; a, b = (a, q) if miss(q, whiskers, 1024) <= tol else (q + 1, b)
    return a
if __name__ == '__main__':
    for tol in (.02, .015, .01, .0075): a, b = cost(tol), cost(tol, True); print(f'off by at most {tol:.2%}: {a} circles, with whiskers {b}, each whisker {(b - a) / 6:.0f}')
    for n in (1, 3, 5, 10, 20, 40, 60): print(n, f'{miss(n):.1%}')
    import skia; from PIL import Image
    s = skia.Surface(1920, 1080); c = s.getCanvas(); c.clear(0xff101420)
    for i, (n, w) in enumerate(((3, 0), (10, 0), (40, 0), (cost(.01), 0), (40, 1), (200, 1), (cost(.01, True), 1), (0, 1))):
        z = outline(True) if n == 0 else lamp(n, np.arange(3000) / 3000, bool(w)); p = skia.Path(); [(p.lineTo if j else p.moveTo)(240 + 480 * (i % 4) + 2.6 * q.real, 330 + 540 * (i // 4) - 2.6 * q.imag) for j, q in enumerate(z)]; p.close(); c.drawPath(p, skia.Paint(AntiAlias=True, Color=0xffffd9a0, Style=skia.Paint.kStroke_Style, StrokeWidth=2.4)); c.drawString(str(n), 30 + 480 * (i % 4), 40 + 540 * (i // 4), skia.Font(skia.Typeface('Arial'), 26), skia.Paint(Color=0xffffffff))
    s.makeImageSnapshot().save('cat.png', skia.kPNG)
