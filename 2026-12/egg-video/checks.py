"""What only this film can check: the clock, the numbers that are spoken, and that the cook goes on eating."""
import egg
from cues import timeline
from scenes import GONE, now
from script import SHOTS
from still import BATHS
T = timeline()['by']
def c_(k, l, c=0, d=0.): return T[k].start + T[k].c(l, c) + d
def w_(k, l, x, d=0.): return T[k].start + T[k].w(l, x) + d
CUTS = [w_('hook', 0, 'egg', -.2), w_('hook', 0, 'Water', -.15), w_('hook', 0, 'Heat', -.15), c_('hook', 1, 0, -.35), c_('hook', 2, 0, -.35), w_('start', 0, 'lower', -.3), c_('start', 1, 0, -.3), c_('two', 1, 0, -.3), c_('two', 2, 0, -.3), c_('threads', 3, 0, -.35), c_('late', 2, 0, -.3), c_('three', 0, 1, -.2), *(c_('three', i, 0, -.3) for i in range(1, 6)), c_('changes', 0, 1, -.2), c_('changes', 0, 2, -.2), c_('changes', 1, 0, -.35), c_('changes', 2, 0, -.35), c_('peel', 1, 0, -.3), c_('naples', 2, 0, -.3), c_('naples', 3, 0, -.3), *(c_('perfect', i, 0, -.3) for i in range(1, 5)), c_('end', 1, 0, -.9)]
def clock():
    s = T['end']; a, z = s.start + s.w(0, 'halfway') - now(), s.start + s.e(0) - now(); assert a - 1.5 < 180 < z + 1.5, (a, z); return f'clock: he says "halfway" {a:.1f} s after "Now" and has finished after {z:.1f} s; half of six minutes is 180'
def numbers():
    """Every number in the narration, from egg.py."""
    A = egg.cook(100.); at = lambda w, m, X=A, g=60.: egg.at(X, m * 60, w, g); assert round(at('skin', 4)) == 97 and round(at('middle', 4)) == 10
    assert at('white', 6) > 80 and at('edge', 6) > 65 and at('middle', 6) < 40; assert at('edge', 8) > 70 and at('middle', 8) < 60; assert at('middle', 12) > 65 and at('white', 12) < 100
    b = egg.when(A, 'edge', 65.); big, warm, high = egg.when(egg.cook(100., 70.), 'edge', 65., 70.) - b, egg.when(egg.cook(100., 60., 20.), 'edge', 65.) - b, egg.when(egg.cook(egg.boils(3000)), 'edge', 65.) - b; assert 25 <= big <= 38 and -60 <= warm <= -42 and 60 < high < 90 and egg.boils(3000) == 90, (big, warm, high)
    B = egg.cook(BATHS, start=20., secs=1920); last = [egg.at(B, s, 'middle') for s in range(1680, 1921, 20)]; assert len(BATHS) * 2 == 32 and max(last) - min(last) < 1.5 and 63.5 < sum(last) / len(last) < 66.5; f = egg.williams(60, 5) / 60; assert abs(egg.when(A, 'edge', 63.) / 60 - f) < .35
    return f'numbers: 97 and 10 degrees after four minutes; bigger {big:+d} s, from the table {warm:+d} s, at 3000 m {high:+d} s; between two baths the yolk stays at {min(last):.1f} to {max(last):.1f}; Williams\'s formula {f:.1f} min, here {egg.when(A, "edge", 63.) / 60:.1f}'
def eaten():
    """Nothing comes back to the table."""
    left = [g.get('ngrape', 16.) for g in GONE]; loaf = [0. if g.get('loaf', (1,) * 4)[3] == 0 else 1.05 + g.get('loafcut', .62) for g in GONE]; che = [0. if g.get('cheese', (1,) * 4)[3] == 0 else 2 - g.get('cheesecut', 0.) for g in GONE]; assert all(x == sorted(x, reverse=True) for x in (left, loaf, che)) and left[-1] == loaf[-1] == che[-1] == 0 and all(a != b for a, b in zip(zip(left, loaf, che), list(zip(left, loaf, che))[1:])); cook = sum(1 for _, _, L, _ in SHOTS for l in L if len(l) > 3); return f'eaten: the cook speaks {cook} times; grapes {[int(x) for x in left]}, and at the end no bread, no cheese, no egg'
EXTRA = dict(clock=clock, numbers=numbers, eaten=eaten)
