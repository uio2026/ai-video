"""What only this film can check: the hello keeps the speed of light, and the lonely note really is alone."""
import numpy as np
from cues import HERE, timeline
from scenes import GONE, MOON, LIGHT, SUN, T
def _(k, *a): s = T[k]; return s.start + s.c(*a) - .3
CUTS = [_('ship', i) + .05 for i in (1, 2, 3)] + [_('planets', 1), _('planets', 2), T['dot'].start + T['dot'].w(1, 'off') - .02, _('line', 1), _('line', 2), _('tone', 2), _('tone', 3), _('repair', 1), _('repair', 2), _('repair', 2, 1) + 1.3, _('repair', 2, 2) + .2, T['repair'].start + T['repair'].w(2, 'came'), T['repair'].start + T['repair'].w(2, 'waited', 1) + .9,
        _('speaks', 1), _('speaks', 1, 2) + .05, _('care', 1), _('care', 1, 2) - .2, _('care', 1, 2) + .15, _('hello', 0, 2), _('hello', 1), T['hello'].start + T['hello'].w(2, 'light') - .15, MOON]
def hello():
    said = T['hook'].start + T['hook'].e(0); assert abs(GONE - said) < .05 and abs((MOON - GONE) * LIGHT / 384400 - 1) < .01; s = T['hello']; km = (s.start + s.c(0, 2) - GONE) * LIGHT; assert km < SUN; end = (timeline()['duration'] - GONE) * LIGHT; assert end < SUN; return f'hello: passes the Moon after {MOON - GONE:.2f} s; {km / 1e6:.0f} million km when the Sun is mentioned, {end / 1e6:.0f} at the end, and the Sun is {SUN / 1e6:.0f} away'
def alone():
    g = np.load(HERE / 'build/groove.npy'); s = T['tone']; a = int((s.start + s.e(0) + .9) * 100); x = g[a:a + 200]; f = np.abs(np.fft.rfft(x * np.hanning(200), 4096)); k = int(f.argmax()); hz = k * 100 / 4096 * 256; r = float((f[max(k - 60, 0):k + 61] ** 2).sum() / (f ** 2).sum()); assert abs(hz - 293.7) < 12 and r > .97, (hz, r); return f'groove: when only the note is left the wall is one wave of {hz:.0f} Hz ({r:.1%} of its energy)'
EXTRA = dict(hello=hello, alone=alone)
