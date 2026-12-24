"""What only this film can check: that the sand is really the voice, that the numbers agree, and who asks "huh?"."""
import re
import numpy as np, soundfile as sf
from cues import timeline, HERE
from script import SHOTS
from scenes import z, spectrum, tones, seven, png, HUHS, KIDS, CALL, REPLY, LASTCALL, length, NHUH
T = timeline()['by']; D = timeline()['duration']
def c_(k, l, c=0, d=-.3): return T[k].start + T[k].c(l, c) + d
def z_(k, l, x, d=0.): return T[k].start + z(T[k], l, x) + d
CUTS = [c_('gomera', 1), c_('gomera', 1, 1, -.2), c_('gomera', 2), c_('sand', 1), c_('sand', 2), c_('sand', 2, 2, -.2), *(c_('count', i) for i in (1, 2, 3)), c_('count', 3, 2), *(c_('rivers', i) for i in (1, 2, 5)), c_('tea', 1), c_('tea', 2), *(c_('brain', i) for i in (1, 2)), c_('gene', 1), c_('gene', 1, 1, -.1), *(c_('baby', i) for i in (1, 2, 3)), *(c_('hands', i) for i in (1, 2)), *(c_('ways', i) for i in (1, 3, 5)), *(c_('huh', i) for i in (1, 2, 3, 4)), c_('back', 2)]
SAID = ' '.join(l[0] for _, _, L_, _ in SHOTS for l in L_)
def dunes():
    """The ridges are made from the narrator's own voice: where it is silent, the sand is flat, and the other way round."""
    S = spectrum().mean(1); a, sr = sf.read('build/voice.wav'); h = sr // 100; n = min(len(a) // h, len(S)); e = np.sqrt((a[:n * h].reshape(n, h) ** 2).mean(1)); loud, quiet = S[:n][e > .03].mean(), S[:n][e < 1e-4].mean(); assert loud > .25 and quiet < .03, (loud, quiet); return f'dunes: {loud:.2f} high where the narrator speaks, {quiet:.3f} where the narrator is silent'
def slopes():
    """mā, má, mǎ, mà: level, up, down and up, down, as they are really spoken."""
    v = [q for _, q in tones(T['sand'])]; r = lambda x: 12 * np.log2(x / 200.); e = [r(np.asarray(x)[int(len(x) * .15):int(len(x) * .9)]) for x in v]; d = [float(x[-1] - x[0]) for x in e]; assert abs(d[0]) < 2.5 and d[1] > 1.5 and e[2].min() < min(x.mean() for x in (e[0], e[1])) - 2 and d[3] < -3, [round(x, 1) for x in d] + [round(float(e[2].min()), 1)]; return f'slopes: level ({d[0]:+.1f} semitones), rising ({d[1]:+.1f}), low ({e[2].min() - e[0].mean():+.1f} below the first), falling ({d[3]:+.1f})'
def numbers():
    """What is said is what lies on the table, and the sums are right."""
    assert len(seven()) == 7000 and len(png()[1]) == 840 and all(x in SAID for x in ('七千种', '八百多种', '十二个', '六个', '五个', '四个里面，有三个', '四成多', '三十九比特', '十七种语言', '三十一种语言', '不到五十个', '两千来个孩子'))
    pop, man, spa, eng, engall = 8.23e9, 990e6, 484e6, 390e6, 1.53e9; assert [round(100 * x / pop) for x in (man, spa, eng)] == [12, 6, 5] and .70 < 1 - eng / engall < .78 and 3193 / 7170 > .44; return f'numbers: 7,000 and 840 marks; {100 * man / pop:.1f}, {100 * spa / pop:.1f} and {100 * eng / pop:.1f} of a hundred people; {1 - eng / engall:.0%} of those who speak English learned it'
def huh():
    """Ten times "huh?" in the pause for them, five numbers in the children's pause, and every whistle in silence."""
    s = T['huh']; h = HUHS(s); assert h[0] > s.e(1) and h[-1] + .5 < s.c(2) and NHUH == 10; k = T['back']; q = KIDS(k); assert q[0] > k.e(1) and q[-1] + .8 < k.c(2); w = T['whistle']; assert w.e(0) < CALL(w) and CALL(w) + length('call') < w.c(1) and w.e(2) < REPLY(w) and REPLY(w) + length('what') < w.c(3); L_ = LASTCALL(T['end']); s = T['end']; assert L_[2][0] + length('call2') < s.start + s.c(0) and L_[3][0] + length('come') < s.start + s.c(1); return f'huh: ten in {h[-1] - h[0] + .5:.1f} s, nobody talks over them, nor over the children or the whistles'
EXTRA = dict(dunes=dunes, slopes=slopes, numbers=numbers, huh=huh)
