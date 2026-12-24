"""What only this film can check: that the lines on the screen are what the narrator says, computed again."""
import numpy as np
import cat
from cues import timeline
from scenes import square, pic, ripples, rings
from script import SHOTS
T = timeline()['by']; D = timeline()['duration']
def c_(k, l, c=0, d=0.): return T[k].start + T[k].c(l, c) + d
def w_(k, l, x, d=0., j=0): return T[k].start + T[k].w(l, x, j) + d
_no = w_('fourier', 3, 'no', -.05)
CUTS = [c_('hook', 1, 0, -.2), c_('hook', 2, 0, -.1), c_('hook', 2, 0, 1.8), *(c_('cat', i, 0, -.15) for i in (1, 2, 3)), c_('sky', 1, 0, -.3), c_('sky', 2, 0, -.3), c_('fourier', 1, 1, -.3), c_('fourier', 2, 0, -.3), c_('fourier', 3, 0, -.3), *(_no + .1 * i for i in range(4)), *(_no + .55 + .1 * i for i in range(5)), *(w_('corner', 1, x, -.05) for x in ('One', 'Three', 'Ten')), w_('corner', 1, 'hundred', -.2), c_('ear', 1, 0, -.4), *(w_('ear', 2, x) for x in ('Two', 'Three', 'Four')), c_('ear', 3, 0, -.1), c_('photo', 0, 1, .4), c_('photo', 2, 0, -.3), c_('whiskers', 1, 0, -.2), c_('whiskers', 4, 0, -.2)]
def shape():
    """3 circles, 10, 40, 200: how far the lamp's line is from the cat, as a share of its height."""
    m = {n: cat.miss(n) for n in (3, 10, 40)}; w = {n: cat.miss(n, True) for n in (40, 200)}; assert m[3] > .2 > m[10] > .05 > .025 > m[40] and w[40] > .025 and w[200] < .01, (m, w)
    z = cat.lamp(200, np.linspace(0, 1, 40001), True); v = np.gradient(z); bend = np.abs(np.imag(np.conj(v) * np.gradient(v))) / np.abs(v) ** 3; assert np.isfinite(bend).all() and bend.max() < 1e4; k = cat.arms(True)[0][:200]; assert len(set(k)) == 200 and all(float(q).is_integer() for q in k); return f'shape: off by {m[3]:.0%}, {m[10]:.0%} and {m[40]:.1%} with 3, 10 and 40 circles; whiskers {w[40]:.1%} with 40 and {w[200]:.1%} with 200; no point on the line is sharp'
def horn():
    """The highest point beside the jump, for more and more waves."""
    h = [float(square(np.linspace(1e-6, 1.5 * np.pi / (2 * n), 6000), n).max()) for n in (10, 100, 1000)]; o = [(q - 1) / 2 for q in h]; x = [float(np.pi / (2 * n)) for n in (10, 100, 1000)]; assert all(.088 < q < .092 for q in o) and x[0] > x[1] > x[2]; return f'horn: {o[0]:.1%}, {o[1]:.1%} and {o[2]:.1%} of the jump with 10, 100 and 1000 waves: thinner, never shorter'
def pictures():
    a, r = pic('cat'), ripples(16); e = float(np.sqrt(((a - r) ** 2).mean())); full = float(np.abs(rings(32)[0] - pic('scan')).max()); half = float(np.sqrt(((rings(6)[0] - pic('scan')) ** 2).mean())); assert e < .12 and full < .35 and half > .05; return f'pictures: 16 of 64 ripples in every square leave an error of {e:.0%}; the scanner\'s picture comes back from its ripples'
def paces():
    s = ' '.join(l[0] for _, _, L, _ in SHOTS for l in L); assert all(x in s for x in ('Three circles', 'Ten make', 'Forty make', 'two hundred circles')); return 'numbers: 3, 10, 40 and 200 are said and shown'
EXTRA = dict(shape=shape, horn=horn, pictures=pictures, paces=paces)
