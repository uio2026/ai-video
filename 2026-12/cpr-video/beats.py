"""When the film presses. Everything else follows from this: the hands, the ribbon and the band.

One beat runs through the whole film, 110 a minute, from the first second. A press is at its deepest on the beat.
"""
import json, math, re
from functools import lru_cache
from pathlib import Path
from script import BPM
HERE = Path(__file__).resolve().parent; BEAT = 60 / BPM; W, H, FPS = 1920, 1080, 30
def clamp(x, a=0., b=1.): return min(max(x, a), b)
def ss(a, b, x): x = clamp((x - a) / (b - a)) if a != b else float(x >= a); return x * x * (3 - 2 * x)
def lerp(a, b, u): return a + (b - a) * u
def mixv(a, b, u): return tuple(lerp(x, y, u) for x, y in zip(a, b))
def keys(t, *K):
    """Smoothly from one value to the next: (time, value) pairs."""
    if t <= K[0][0]: return K[0][1]
    for (a, x), (b, y) in zip(K, K[1:]):
        if t < b: u = ss(a, b, t); return mixv(x, y, u) if isinstance(x, tuple) else lerp(x, y, u)
    return K[-1][1]
class Shot:
    """s.c(i, k) is the start of caption k of line i, s.w(i, 'word', n) of a word, s.e(i) the end of a line; seconds from the start of the shot."""
    def __init__(s, d): s.id, s.start, s.end, s.lines = d['id'], d['start'], d['end'], d['lines']; s.dur = s.end - s.start
    def c(s, i, k=0): return s.lines[i]['caps'][k]['start'] - s.start
    def e(s, i): return s.lines[i]['end'] - s.start
    def w(s, i, word, n=0):
        k = lambda x: re.sub(r'[^\w]', '', x).lower(); f = [x for x in s.lines[i]['words'] if k(x[0]) == k(word)]; assert len(f) > n, (s.id, i, word); return f[n][1] - s.start
_t = None
def timeline():
    global _t
    if _t is None: _t = json.loads((HERE / 'build/timeline.json').read_text('utf8')); _t['S'] = [Shot(d) for d in _t['shots']]; _t['by'] = {s.id: s for s in _t['S']}
    return _t
def at(t): S = timeline()['S']; return next((s for s in S if s.start <= t < s.end), S[-1])
def up(t): return math.ceil(t / BEAT - 1e-6) * BEAT                            # the next beat
def T(i, x): return timeline()['by'][i].start + x
@lru_cache(1)
def cues():
    """The moments that several parts need, in seconds of the film."""
    b = timeline()['by']; s = b['stop']; x = b['box']; d = b['door']
    return dict(land=T('fetch', b['fetch'].e(0) + 5.1), title=b['title'].start, begin=up(T('beat', b['beat'].e(1) + .45)), halt=T('stop', s.w(0, 'stop')) + .35, again=up(T('stop', s.e(2) + .25)), change=up(T('tired', b['tired'].e(3) + .15)),
                analyse=T('box', x.c(2) + 1.1), shock=T('box', x.e(2) + .35), resume=up(T('box', x.c(3) + .75)), door=d.start - 1.7, enough=T('door', d.e(1) + .30), call=T('call', b['call'].c(1) + 1.2), ring=T('call', b['call'].c(1, 1) + 1.6))
@lru_cache(1)
def windows(): c = cues(); return [(c['begin'], c['halt']), (c['again'], c['analyse']), (c['resume'], c['enough'])]
def pressing(t): return any(a - 1e-6 <= t < b for a, b in windows())
@lru_cache(1)
def presses(): return [k * BEAT for k in range(int(timeline()['duration'] / BEAT) + 1) if pressing(k * BEAT)]
def strength(t):
    """How well somebody presses: fresh, tired, and fresh again after changing over."""
    c = cues(); tired = T('tired', 0); return .97 - .50 * ss(tired - 14, tired + 9, t) * (1 - ss(c['change'], c['change'] + 1.2, t))
def depth(t, q=True):
    """How far the cushion is pressed down now, in centimetres."""
    for a, b in windows():
        if a - BEAT / 2 <= t < b + BEAT / 2:
            k = round(t / BEAT); u = t / BEAT - k
            if a - 1e-6 <= k * BEAT < b: return 5.6 * (.5 + .5 * math.cos(2 * math.pi * u)) * (strength(t) ** .8 if q else 1.)
    return 0.
