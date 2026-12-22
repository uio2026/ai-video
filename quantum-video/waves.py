"""The waves in the film, from the Schrödinger equation itself: python waves.py -> build/waves/*.npy

A split-step solver on a grid of 480 x 270 (one cell is four pixels; hbar = m = 1). Each frame keeps the square root of the
density, scaled to its highest value, and the cosine of the phase, which is what makes the ripples."""
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from scipy.fft import fft2, ifft2
NX, NY = 480, 270; OUT = Path(__file__).resolve().parent / 'build/waves'; Y, X = np.mgrid[:NY, :NX].astype('f8')
def packet(x, y, s, kx=0., ky=0., sy=None): sy = sy or s; return np.exp(-(X - x) ** 2 / (4 * s * s) - (Y - y) ** 2 / (4 * sy * sy) + 1j * (kx * X + ky * Y))
def solve(psi, V, frames, per, dt=.5):
    """per is how much time passes in one frame. The edge of the page soaks up what reaches it."""
    K = 2 * np.pi * np.fft.fftfreq(NX)[None], 2 * np.pi * np.fft.fftfreq(NY)[:, None]; n = max(int(round(per / dt)), 1); dt = per / n; kin = np.exp(-.5j * (K[0] ** 2 + K[1] ** 2) * dt); half = np.exp(-.5j * V * dt)
    e = np.minimum(np.minimum(X, NX - 1 - X), np.minimum(Y, NY - 1 - Y)); soak = 1 - .06 * np.clip(1 - e / 22, 0, 1) ** 2; psi = (psi / np.sqrt((abs(psi) ** 2).sum())).astype('c8' if 0 else 'c16'); out = np.empty((frames, NY, NX, 2), 'u1'); total = []
    for f in range(frames):
        r = abs(psi); out[f, ..., 0] = r / r.max() * 255; out[f, ..., 1] = np.where(r > 1e-9, psi.real / np.maximum(r, 1e-12), 0) * 127 + 128; total.append((r ** 2).sum())
        for _ in range(n): psi = half * ifft2(kin * fft2(half * psi)) * soak
    return out, np.array(total), psi
HILLS = [(205, 78, 15), (262, 176, 19), (338, 96, 14), (150, 205, 13)]
WALL, SLIT = (166, 174), (24, 7)      # the wall's columns; how far each slit is from the middle, and its half-width
def job(k):
    z = np.zeros((NY, NX))
    if k == 'drop': r = solve(packet(240, 112, 6.), z, 150, 5.)
    if k == 'wave': V = sum(.30 * np.exp(-((X - x) ** 2 + (Y - y) ** 2) / (2 * (s * .62) ** 2)) for x, y, s in HILLS); r = solve(packet(48, 122, 15, .55, 0, 24), V, 260, 3.6)
    if k == 'slit': V = np.where((X >= WALL[0]) & (X < WALL[1]) & (abs(abs(Y - 118) - SLIT[0]) > SLIT[1]), 4., 0.); r = solve(packet(88, 118, 17, .72, 0, 34), V, 90, 5.2, .25)
    if k == 'squeeze': a, b = solve(packet(130, 112, 4.5), z, 100, 2.6), solve(packet(350, 112, 17), z, 100, 2.6); o = a[0].copy(); o[:, :, 240:] = b[0][:, :, 240:]; r = o, a[1], None
    if k == 'tunnel': V = np.where((X >= 236) & (X < 241), .20, 0.); r = solve(packet(110, 112, 17, .52, 0, 30), V, 130, 4.2)
    if k == 'pair': r = solve(packet(240, 100, 7) * np.cos(.6 * (X - 240)), z, 90, 4.6)
    np.save(OUT / f'{k}.npy', r[0]); np.save(OUT / f'{k}_total.npy', r[1])
    if k == 'slit': np.save(OUT / 'slit_end.npy', (r[0][66, ..., 0].astype('f8') / 255) ** 2)
    if k == 'tunnel': p = (r[0][-1, ..., 0].astype('f8') / 255) ** 2; return f'tunnel: {p[:, 241:].sum() / p.sum():.3f} got through; what was left on the page {r[1][-1]:.3f}'
    return f'{k}: norm at the end {r[1][-1]:.3f}'
# the game: win when a xor b == x and y. The best plan answers 0 to everything; the pair uses angles 22.5 degrees apart
def game(rounds=10000, seed=12):
    R = np.random.default_rng(seed); x, y = R.integers(0, 2, (2, rounds)); plan = ~((x == 1) & (y == 1)); A, B = np.radians([0, 45])[x], np.radians([22.5, -22.5])[y]; a = R.integers(0, 2, rounds); same = R.random(rounds) < np.cos(A - B) ** 2; b = np.where(same, a, 1 - a); return x, y, a, b, plan, (a ^ b) == (x & y)
if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(5) as ex: [print(r, flush=True) for r in ex.map(job, ['wave', 'slit', 'drop', 'tunnel', 'squeeze', 'pair'])]
    x, y, a, b, plan, pair = game(); print('plan', plan.mean(), 'pair', pair.mean(), '| each room alone says yes', a.mean(), b.mean()); big = game(400000, 3); assert abs(big[4].mean() - .75) < .004 and abs(big[5].mean() - .8536) < .004
