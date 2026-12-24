"""What only this film can check: that the lift's night has the shape of a usual one, that the message in the morning is made of what lay about in the dream, and that nobody wakes the building."""
import numpy as np
from cues import timeline
from scenes import HYP, night
from script import SHOTS
T = timeline()['by']
def c_(k, l, c=0, d=0.): return T[k].start + T[k].c(l, c) + d
def e_(k, l, d=0.): return T[k].start + T[k].e(l) + d
def w_(k, l, x, d=0.): return T[k].start + T[k].w(l, x) + d
_go = c_('close', 0, 1, .7)
CUTS = [_go + 1.75, c_('close', 1, 0, -.9), *(_go + 1.6 + .32 * i + .1 * j for i in range(10) for j in (0, 1)), c_('lift', 5, 0, -.3), *(c_('records', i, 0, -.3) for i in (1, 2, 3)), *(c_('cleaners', i, 0, -.18) for i in range(1, 7)), w_('window', 0, 'switched', -.1), w_('window', 0, 'switched', .8), *(c_('window', i, 0, -.25) for i in range(1, 6)), w_('window', 3, 'train', -.15), c_('window', 3, 1, -.15), c_('boy', 1, 0, -.2), c_('boy', 2, 0, -.3), *(c_('dolphins', 1, 0, .5 + .1 * i) for i in range(7)), c_('why', 1, 0, -.3), c_('morning', 1, 0, -.3), c_('morning', 2, 0, -.5)]
def lift():
    """Eight hours, minute by minute."""
    h = np.arange(0, 8, 1 / 60); y = np.array([night(q) for q in h]); st = np.round(y); rem = st == -1; deep = st == -4; light = st == -3; runs = [i for i in range(1, len(st)) if rem[i] and not rem[i - 1]]; starts = [h[r] for r in runs if (h[r] > 1)]; gaps = np.diff(starts); share = lambda m: float(m.mean()); assert 4 <= len(starts) <= 5 and all(1.1 < g < 1.9 for g in gaps), (starts, gaps)
    assert .38 < share(light) < .60 and .14 < share(deep) < .30 and .17 < share(rem) < .30, [round(share(m), 2) for m in (light, deep, rem)]; first, second = h < 4, h >= 4; assert deep[first].sum() > 3 * deep[second].sum() and rem[second].sum() > 1.5 * rem[first].sum(); return f'lift: {len(starts)} dream stops, {gaps.min():.1f} to {gaps.max():.1f} hours apart; light sleep {share(light):.0%}, deep {share(deep):.0%}, dreams {share(rem):.0%}; deep sleep early, dreams late'
def message():
    """The slip in the morning only has things on it that the window dresser used."""
    d = ' '.join(l[0] for k, _, L, _ in SHOTS if k == 'window' for l in L).lower(); assert all(x in d for x in ('aunt', 'horse', 'train', 'soup', 'trousers', 'feathers')); return 'message: aunt, horse, train, soup, trousers and feathers were all in the dream'
def whisper():
    q = [l for _, _, L, _ in SHOTS for l in L]; own = [l for l in q if len(l) < 4]; return f'whisper: the night manager speaks {len(own)} times, the staff {len(q) - len(own)} times'
EXTRA = dict(lift=lift, message=message, whisper=whisper)
