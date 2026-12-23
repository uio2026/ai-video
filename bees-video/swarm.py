"""The debate on the branch, played by the rules that Thomas Seeley and others found: python swarm.py runs it a thousand times.

Every scout is on her own. She may find a house by herself, or meet a dancer and go to see that dancer's house. If she likes it she dances for it, the longer the better it is,
and each time she comes back she dances less. A dancer who is butted by a scout from another house may stop. When enough scouts stand at one house at the same time, the meeting is over."""
import json, sys
from pathlib import Path
import numpy as np
HOUSES = (.92, .66, .52, .40, .30)      # how good each house is, from 0 to 1. The first is the best.
SCOUTS, QUORUM, STEP = 250, 25, 1.      # bees; bees at a house at once; minutes
def meeting(seed, stop=True, trace=False, first=None):
    """One meeting. Returns the house that won, the minutes it took, and the history if asked for."""
    R = np.random.default_rng(seed); q = np.array(HOUSES); n = len(q); st = np.zeros(SCOUTS, int); home = np.full(SCOUTS, -1); left = np.zeros(SCOUTS); runs = np.zeros(SCOUTS); hist = []; found = np.zeros(n, bool)      # 0 waiting, 1 out looking at a house, 2 dancing
    for t in range(60 * 48):
        at = np.bincount(home[st == 1], minlength=n); on = np.bincount(home[st == 2], minlength=n); trace and hist.append([*map(int, at), *map(int, on)])
        if at.max() >= QUORUM: w = int(at.argmax()); return (w, t, hist) if trace else (w, t)
        tot = on.sum(); idle = np.flatnonzero(st == 0); u = R.random(len(idle)); follow = u < 1 - np.exp(-.00025 * tot); alone = ~follow & (R.random(len(idle)) < .0015)
        if tot and follow.any(): k = idle[follow]; home[k] = R.choice(n, len(k), p=on / tot); st[k] = 1; left[k] = R.uniform(14, 30, len(k)); runs[k] = 0
        if alone.any(): k = idle[alone]; home[k] = R.integers(0, n, len(k)) if first is None or found[first] else first; found[home[k]] = True; st[k] = 1; left[k] = R.uniform(20, 45, len(k)); runs[k] = 0
        if stop:      # a butt from somebody who dances for another house
            d = np.flatnonzero(st == 2); rival = (tot - on[home[d]]) / SCOUTS; hit = d[R.random(len(d)) < 1.6 * rival]; st[hit] = 0; home[hit] = -1
        left -= STEP * (st > 0); done = np.flatnonzero((st > 0) & (left <= 0))
        for i in done:
            if st[i] == 1:
                z = 26 * q[home[i]] ** 1.7 - 4.2 * runs[i] + R.normal(0, 1.5); runs[i] += 1
                if z > 1: st[i] = 2; left[i] = z
                else: st[i] = 0; home[i] = -1
            else: st[i] = 1; left[i] = R.uniform(12, 24)
    return (-1, 60 * 48, hist) if trace else (-1, 60 * 48)
def many(n=1000, **k): r = [meeting(s, **k) for s in range(n)]; w = np.array([a for a, _ in r]); m = np.array([b for _, b in r]); return [int((w == i).sum()) for i in range(-1, len(HOUSES))], float(np.median(m[w >= 0])) / 60
if __name__ == '__main__':
    w, h = many(); print('won (nobody, then house 1 to 5):', w, 'median hours', round(h, 1)); w2, h2 = many(stop=False); print('without head-butts:', w2, round(h2, 1))
    f = Path(__file__).parent / 'build/meeting.json'
    for seed in range(1500):      # a meeting for the film: the second-best house is found first and leads for a while, and the best one wins
        a = meeting(seed, trace=True, first=1); H = np.array(a[2])
        if a[0] == 0 and len(H) > 300: sup = H[:, :5] + H[:, 5:]; lead = (sup[:, 1] > sup[:, 0] + 12).sum(); late = np.flatnonzero(sup[:, 1] > sup[:, 0]).max() / len(H); 
        else: continue
        if lead > .30 * len(H) and .45 < late < .80 and sup[-1, 1:].max() < 10 and (sup.max(0) > 5).sum() >= 4: f.parent.mkdir(exist_ok=True); f.write_text(json.dumps(dict(seed=seed, winner=a[0], minutes=a[1], hist=a[2], wins=w, hours=h))); print('film: seed', seed, 'minutes', a[1], 'lead until', round(late, 2), 'peak supporters', sup.max(0)); break
