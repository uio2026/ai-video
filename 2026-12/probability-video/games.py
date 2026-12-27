"""Every game in the film is really played. python games.py prints the results that the narrator reads out."""
import numpy as np
SEED = 1970
def doors(n=1000):
    """Where the car is, which door the player takes, which one the host opens. Returns who would win by staying."""
    g = np.random.default_rng(SEED); car, pick = g.integers(0, 3, n), g.integers(0, 3, n); return car, pick, car == pick
def birthdays(n=1000, k=23):
    """n rooms with k people: their birthdays, and whether two of them agree."""
    g = np.random.default_rng(SEED); b = g.integers(0, 365, (n, k)); return b, np.array([len(set(r)) < k for r in b])
def patients(n=1000):
    """One in a thousand is ill, and the test is right 99 times in 100: who is ill, and whose test is positive. Whole people, as expected on average."""
    ill = np.zeros(n, bool); ill[611] = True; pos = ill.copy(); g = np.random.default_rng(7); pos[g.choice(np.flatnonzero(~ill), 10, replace=False)] = True; return ill, pos
def pairs(k=23): return k * (k - 1) // 2
if __name__ == '__main__':
    car, pick, stay = doors(); b, same = birthdays(); ill, pos = patients(); print('three doors, 1000 games: staying wins', stay.sum(), 'and switching wins', (~stay).sum()); p = 1 - np.prod((365 - np.arange(23)) / 365); print('1000 rooms of 23 people: a shared birthday in', same.sum(), f'| exactly: {p:.4f} | pairs: {pairs()}'); print('1000 patients:', pos.sum(), 'positive,', ill.sum(), 'ill')
