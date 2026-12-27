"""What only this film can check: that one beam is enough, that the picture stands still when he has decided, and the cuts inside its shots."""
import subprocess as sp
import numpy as np
from cues import HERE, FPS, timeline
from script import NAME
from scenes import ALARM, HITS, SAID, T
def _(k, l, c=0, d=0.): s = T[k]; return s.start + s.c(l, c) + d
CUTS = [_('dark', 1, 0, -.4), _('dark', 2, 0, -.4), _('autumn', 2, 0, -.5), _('autumn', 2, 1, -.3), ALARM, _('alarm', 1, 0, -.4), _('alarm', 1, 1, -.3), _('alarm', 1, 2, -.1), _('alarm', 2, 0, -.5), _('phone', 0, 1, -.3), _('phone', 1, 0, -.3), _('phone', 2, 0, -.5), *HITS, _('more', 3, 0, -.4), _('think', 1, 0, -.3), _('think', 1, 1, -.3), _('think', 1, 2, -.2), _('think', 2, 0, -.4), _('think', 3, 0, -.4), _('think', 4, 0, -.5), _('sun', 1, 0, -.5), _('log', 0, 1, -.3), _('log', 1, 0, -.3), _('log', 2, 0, -.4), _('others', 0, 2, -.3), _('end', 1, 0, -.5)]
STILL = [(T['autumn'].start + T['autumn'].c(1) - 1.5, T['autumn'].start + T['autumn'].c(2))]      # after the airliner nothing moves
def beam():
    b = np.load(HERE / 'build/beam.npy'); f = lambda a, z: b[int(a * FPS):int(z * FPS)]; assert len(b) == round(timeline()['duration'] * FPS); m = f(_('more', 3), T['more'].end)[:, 1]; w = f(T['wait'].start + 1, T['wait'].end - 1)[:, 1]; assert m.max() < 1 and w.min() > 1; return f'beam: at the worst moment it needs {1 / m.min():.1f} frames for one turn, while he waits it could go round {w.min():.0f} times in one frame'
def still():
    """While he waits the line must not move: its height is measured in the finished film."""
    a, z = T['wait'].start + 1.5, _('wait', 1) - 1; g = np.frombuffer(sp.run(['ffmpeg', '-v', 'error', '-ss', f'{a}', '-t', f'{z - a}', '-i', f'out/{NAME}.mp4', '-an', '-vf', 'crop=200:200:500:440,fps=5,format=gray', '-f', 'rawvideo', '-'], capture_output=True, check=True).stdout, 'u1').reshape(-1, 200, 200).astype('f4'); y = [(np.arange(200) * r).sum() / r.sum() for r in (np.clip(q.mean(1) - 40, 0, None) for q in g)]; assert np.ptp(y) < .15, np.ptp(y); return f'line: it stands still to {np.ptp(y):.3f} of a pixel for {z - a:.0f} seconds'
EXTRA = dict(beam=beam, still=still)
