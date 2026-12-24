"""What only this film can check: nothing in it is blue before anybody had blue, and the cuts inside its shots."""
import subprocess as sp
import numpy as np
from cues import timeline
from script import NAME
from paints import PIGMENTS, allowed
HOLD = 3; T = timeline()['by']
def _(k, l, c=0, d=0.): s = T[k]; return s.start + s.c(l, c) + d
CUTS = [_('egypt', 1, 0, -.35), _('egypt', 3, 0, -.35), _('egypt', 4, 0, -.3), _('mine', 1, 0, -.35), _('florence', 0, 1, -.25), _('florence', 1, 0, -.4), _('mexico', 1, 0, -.3), _('mexico', 2, 0, -.3), _('mexico', 2, 2, -.3), _('berlin', 2, 0, -.35), _('berlin', 3, 0, -.35), _('berlin', 4, 0, -.3), _('green', 2, 0, -.35), _('mummy', 1, 0, -.3), _('mummy', 2, 0, -.35), _('mummy', 3, 0, -.4), _('mauve', 1, 1, -.3), *(_('now', 1, 1, -.1 + .08 * i) for i in range(8))]      # the last ones: the screen lights up
def blue():
    """Every fifteenth frame of the finished film, looked through for anything that is more blue than red and green."""
    a = np.frombuffer(sp.run(['ffmpeg', '-v', 'error', '-threads', '3', '-i', f'out/{NAME}.mp4', '-an', '-vf', 'select=not(mod(n\\,15)),scale=480:270:flags=area:in_color_matrix=bt709:in_range=tv,format=rgb24', '-fps_mode', 'passthrough', '-f', 'rawvideo', '-'], capture_output=True, check=True).stdout, 'u1').reshape(-1, 270, 480, 3).astype('i2'); share = ((a[..., 2] - a[..., :2].max(-1)) > 14).mean((1, 2)); t = np.arange(len(a)) * .5; first = t[share > .001][0]; found = _('egypt', 0, 1, -.1); assert first >= found - .1, f'something is blue at {first} s, before {found:.1f} s'; berlin = share[(t > _('berlin', 4)) & (t < _('berlin', 5))].mean(); return f'blue: none in the finished film before {first:.1f} s, when it is first made; {berlin:.0%} of the picture when Prussian blue is cheap'
EXTRA = dict(blue=blue)
