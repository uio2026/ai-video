"""The groove: the film's own sound, eight octaves lower, so that the eye can follow it. python groove.py -> build/groove.npy (100 values a second)

A steady note becomes a steady wave, speech becomes a rough wall, and silence is a straight line."""
import numpy as np, subprocess as sp
from pathlib import Path
B = Path(__file__).resolve().parent / 'build'; SR, HOP, WIN, DOWN = 16000, 160, 2048, 256
if __name__ == '__main__':
    x = np.frombuffer(sp.run(['ffmpeg', '-v', 'error', '-i', str(B / 'mix.wav'), '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, 'f4'); x = np.pad(x, WIN // 2); n = (len(x) - WIN) // HOP; w = np.hanning(WIN); k = np.arange(4, 400)      # 31 to 3100 Hz
    F = np.stack([np.fft.rfft(x[i * HOP:i * HOP + WIN] * w)[k] for i in range(n)]); ph = np.angle(F); a = np.abs(F); e = 2 * np.pi * k * HOP / WIN; d = np.diff(ph, axis=0, prepend=ph[:1]) - e; f = e + (d + np.pi) % (2 * np.pi) - np.pi
    top = (a >= np.pad(a, ((0, 0), (1, 1)))[:, :-2]) & (a >= np.pad(a, ((0, 0), (1, 1)))[:, 2:]); a = a * top; a = np.stack([np.convolve(c, np.hanning(9) / np.hanning(9).sum(), 'same') for c in a.T], 1)      # only the peaks of the spectrum
    y = (a * np.cos(np.cumsum(f / DOWN, 0) + k * 1.7) / (1 + (k / 90.) ** .5)).sum(1); env = np.sqrt(np.convolve(y ** 2, np.hanning(161) / np.hanning(161).sum(), 'same')); y = y / (env + .02 * env.max()) ** .8; y = np.tanh(y / np.percentile(np.abs(y), 97) * 1.1); np.save(B / 'groove.npy', y.astype('f4')); print(len(y) / 100, 'seconds', np.abs(y).max())
