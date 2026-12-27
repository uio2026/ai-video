"""How the beam keeps up: for every frame the length of the drawing, how many times it is gone round, and where the beam stands.
python beam.py -> build/beam.npy, which the picture uses to carry on where the last frame stopped, and the sound for its hum."""
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from cues import HERE, FPS, timeline
def some(r):
    from scenes import lines_at
    o = []
    for i in r: (S, W_, L), V = lines_at(i / FPS); o.append((L.sum(), V / FPS / max(L.sum(), 1.)))
    return o
if __name__ == '__main__':
    N = round(timeline()['duration'] * FPS)
    with ProcessPoolExecutor(6) as ex: a = np.array([x for q in ex.map(some, [range(k, min(k + 160, N)) for k in range(0, N, 160)]) for x in q])
    turn = np.minimum(a[:, 1], 1); np.save(HERE / 'build/beam.npy', np.column_stack([a, np.r_[0, np.cumsum(turn)[:-1]] % 1])); print(f'{(a[:, 1] < 1).mean():.0%} of the frames have more to draw than one turn; the longest drawing takes {1 / a[:, 1].min():.1f} frames')
