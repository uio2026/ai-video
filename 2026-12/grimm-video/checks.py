"""What only this film can check: that every quotation is printed in the edition the play names, that the sums of years are right, and that the band is silent while the pen writes."""
import re
import numpy as np, soundfile as sf
from cues import HERE, timeline
from quotes import QUOTES
from scenes import strokes
from script import SHOTS
T = timeline()['by']
def c_(k, l, c=0, d=0.): return T[k].start + T[k].c(l, c) + d
def e_(k, l, d=0.): return T[k].start + T[k].e(l) + d
CUTS = [c_('mother', 0, 1, -.1), c_('mother', 1, 0, -.2), c_('mother', 3, 0, -.15), e_('mother', 3, .3), c_('brothers', 1, 0, -.3), c_('brothers', 2, 0, -.4), *(c_('rapunzel', i, 0, d) for i, d in ((1, -.3), (2, -.2), (5, -.3), (6, -.3))), *(c_('frog', i, 0, d) for i, d in ((1, -.2), (2, -.2), (3, -.3), (4, -.3))), c_('frog', 4, 1, -.2), T['frog'].start + T['frog'].w(2, 'bratsch') + .08, *(T['frog'].start + T['frog'].w(2, 'bratsch') + .1 * i for i in range(8)), c_('hansel', 2, 0, -.2), c_('hansel', 3, 0, -.3), c_('tellers', 1, 0, -.3), c_('tellers', 2, 0, -.2), c_('tellers', 3, 0, -.3), c_('stayed', 1, 0, -.4), c_('stayed', 2, 0, -.4), c_('end', 1, 0, -.3), c_('end', 3, 0, -.3)]
flat = lambda s: re.sub(r'[^a-zäöüß0-9 ]', '', s.lower()).split()
def quotes():
    play = {k: flat(' '.join(l[0].replace('|', ' ') for l in L)) for k, _, L, _ in SHOTS}; text = [w for k in play for w in play[k]]
    for year, printed, spoken, where in QUOTES: p, q = flat(printed), flat(spoken); assert p == q, (printed, spoken); assert any(text[i:i + len(q)] == q for i in range(len(text))), spoken; assert str(year) in where or year == 1819, where
    return f'quotes: {len(QUOTES)} passages, word for word as printed in 1812 and 1819, only spelling of capitals and commas changed'
def years():
    t = ' '.join(l[0] for _, _, L, _ in SHOTS for l in L); assert 1857 - 1819 == 38 and 'achtunddreißig Jahre' in t; assert 1840 - 1812 == 28 and 'Achtundzwanzig Jahre' in t; assert 1857 - 1812 == 45 and 'Fünfundvierzig Jahre' in t; return 'years: 28, 38 and 45 agree with the editions of 1812, 1819, 1840 and 1857'
def silence():
    """The band alone (build/band.wav): how loud while the pen writes, against the second before."""
    x, sr = sf.read(HERE / 'build/band.wav'); r = lambda a, b: float(np.sqrt((x[int(a * sr):int(b * sr)] ** 2).mean()) + 1e-9); out = {k: round(20 * np.log10(r(a + .45, b) / r(a - 1.1, a - .05)), 1) for k, (a, b) in strokes().items()}; assert all(v < -9 for v in out.values()), out; a, z = c_('stayed', 2), e_('stayed', 2, 1.5); q = 20 * np.log10(r(a, z)); assert q < -70, q; return f'silence: while the pen writes the band is {min(out.values())} to {max(out.values())} dB quieter than before, and while the last tale is named it does not play'
EXTRA = dict(quotes=quotes, years=years, silence=silence)
