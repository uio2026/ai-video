"""picture(t): the whole film, one moment at a time."""
from kit import *
from side1 import SCENES1
try: from side2 import SCENES2
except ModuleNotFoundError: SCENES2 = {}
SCENES = {**SCENES1, **SCENES2}; FALL = .62      # how long a sleeve takes to fall forward
NOFALL = ('line', 'back', 'cold', 'numbers')      # these begin in the picture that is already there
def kind(s, t):
    """Mono until Alan Blumlein; then stereo; then numbers."""
    if s.id in SIDE2: return 'DIGITAL'
    return 'STEREO' if s.id == 'flip' or (s.id == 'two' and t >= s.c(1, 1)) else 'MONO'
def sleeve(s, t):
    if s.id == 'two': return SL['two'] if t >= s.c(1, 1) else SL['mono']
    if s.id == 'flip': return {**SL['numbers'], 'halo': '141414', 'cap': 'fff3d6', 'cap2': 'f5c518'} if t > s.e(0) + 2 else {**SL['two'], 'halo': '2b0d3a', 'cap': 'fff3d6', 'cap2': 'ffd84a'}
    if s.id == 'less': from side2 import mood; return mood(s, t)
    return SL[s.id]
def _canvas(): a = np.zeros((H, W, 4), 'u1'); return a, skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(W, H, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType), a)
def scene(c, s, t, caps=True):
    S = sleeve(s, t); c.save(); c.clear(hexc(S['bg'])); SCENES[s.id](c, s, t, S); c.restore()
    if s.id not in ('cold', 'title', 'flip', 'back', 'end'): head(c, S, 2 if s.id in SIDE2 else 1, kind(s, t), ss(2.9, 3.1, t) if s.id != 'line' else 1.)
    if caps: captions(c, s.start + t, S)
_last = {}
def old(s):
    """The last picture of the shot before s, for the crate."""
    if s.id not in _last: S = timeline()['S']; p = S[S.index(s) - 1]; a, f = _canvas(); scene(f.getCanvas(), p, p.dur - 1 / FPS, False); f.flushAndSubmit(); _last.clear(); _last[s.id] = (skia.Image.fromarray(a.copy(), colorType=skia.kRGBA_8888_ColorType),)
    return _last[s.id][0]
def picture(t, caps=True):
    s = at(t); u = t - s.start; a, f = _canvas(); c = f.getCanvas(); scene(c, s, u, caps)
    if u < FALL and s.start > 0 and s.id not in NOFALL: crate(c, old(s), (u / FALL) ** 1.7)
    if s.id in ('back', 'numbers') and u < .5: c.drawImage(old(s), 0, 0, skia.SamplingOptions(), skia.Paint(Alphaf=1 - ss(0, .5, u)))
    f.flushAndSubmit(); return finish(a, 1.5 if s.id in ('cold', 'soot', 'back') else 1.)
