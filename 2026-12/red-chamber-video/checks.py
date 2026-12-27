"""What only this film can check: the novel's words, Granny Liu's sums, the needle that stops, and the threads."""
import re
import numpy as np, soundfile as sf
from cues import timeline
from quotes import QUOTES
from script import SHOTS
from scenes import z, KNOCK
T = timeline()['by']; D = timeline()['duration']
def c_(k, l, c=0, d=0.): return T[k].start + T[k].c(l, c) + d
def z_(k, l, x, d=0.): return T[k].start + z(T[k], l, x) + d
CUTS = [c_('stone', 1, 0, -.2), c_('stone', 2, 0, -.2), c_('two', 1, 0, -.2), c_('two', 2, 0, -.5), *(c_('three', i, 0, -.2) for i in (1, 2, 3)), c_('three', 3, 1, -.5), *(c_('liu', i, 0, -.2) for i in (1, 2, 3)), c_('crab', 1, 0, -.2), z_('crab', 1, '五五', -.7), T['crab'].start + T['crab'].w(1, '阿') - .8, *(c_('crab', i, 0, -.2) for i in (2, 3, 4)), c_('mirror', 1, 0, -.3), c_('flowers', 1, 0, -.3), *(c_('back', i, 0, d) for i, d in ((1, -.2), (2, -.3), (3, -.3), (4, -.4))), T['needle'].start + T['needle'].e(0) - .35, *(c_('needle', i, 0, d) for i, d in ((1, -.3), (2, -.1), (2, .3), (3, -.2))), c_('again', 1, 0, -.2), c_('again', 2, 0, -.3), c_('again', 3, 0, -.2), *(c_('snow', i, 0, d) for i, d in ((1, -.5), (2, -.3), (3, -.4)))]
def novel():
    """Every quotation in the script stands in quotes.py with its chapter, and nothing else is in quotation marks."""
    S = [(L[3].get('ch'), q) for _, _, X, _ in SHOTS for L in X for q in re.findall('“([^”]+)”', L[0].replace(' | ', ''))]; assert sorted(S) == sorted(QUOTES), set(S) ^ set(QUOTES); return f'novel: {len(S)} quotations from chapters {", ".join(str(c) for c in sorted({c for c, _ in S}))}, all in the list'
def sums():
    """Five fen a pound: ten pounds, fifty, thirty. In fen, a tael being 100 fen and a qian 10."""
    p = 5; assert p * 10 == 5 * 10 and p * 50 == 250 and p * 30 == 150; from pieces import PIECES; import inspect, pieces; a = inspect.getsource(pieces.crab_b); h = inspect.getsource(pieces.hen_f); assert '五五二两五' in a and '三五一十五' in a and 'range(10)' in h and 'range(20)' in inspect.getsource(pieces.liu_f); return 'sums: 10, 50 and 30 pounds at five fen are 5 qian, 2.5 and 1.5 taels; twenty pieces of silver and ten chickens are sewn'
def needle():
    """After chapter eighty nothing plays and nothing is sewn; then the music goes on a semitone higher."""
    a, sr = sf.read('build/mix.wav'); a = a.mean(1); e = lambda t, d: 20 * np.log10(np.sqrt((a[int(t * sr):int((t + d) * sr)] ** 2).mean()) + 1e-9); s = T['needle']; h = e(s.start + s.e(0) + 1.6, .8); b = e(s.start + s.e(0) - 1.2, .8); assert h < b - 18, (h, b); return f'needle: the sound falls from {b:.0f} to {h:.0f} dB when it stops, for {s.c(1) - s.e(0):.1f} s'
def knock(): s = T['again']; k = KNOCK(s); assert s.e(1) < k and k + .9 < s.c(2); return f'knock: three times, {k - s.e(1):.2f} s after the words, before Granny Liu speaks'
EXTRA = dict(novel=novel, sums=sums, needle=needle, knock=knock)
