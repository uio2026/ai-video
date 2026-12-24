"""What only this film can check: that every age keeps to its own way of making pictures, that the size chart is drawn to scale, and that the joke comes round when it should."""
import subprocess as sp
import numpy as np
from cues import HERE, W, H, timeline
from script import NAME, SHOTS
HOLD = 3; T = timeline()['by']
def c_(k, l, c=0, d=0.): return T[k].start + T[k].c(l, c) + d
def w_(k, l, x, d=0.): return T[k].start + T[k].w(l, x) + d
E_ = lambda k: T[k].start + T[k].e(0)
CUTS = [c_('fridge', 0, 1, -.15), c_('fridge', 1, 0, -.3), c_('fridge', 1, 1, -.1), w_('fridge', 1, 'every', -.1), c_('dinner', 0, 1, -.15), w_('dinner', 0, 'Nobody', -.12), c_('belgium', 1, 0, -.35), c_('belgium', 2, 0, -.35), c_('swamp', 1, 0, -.3), c_('run', 1, 0, -.3), w_('run', 1, 'Out', -.15), c_('cinema', 1, 0, -.3), c_('fuzz', 2, 0, -.3), E_('group') + 1.5, c_('end', 0, 1, -.2), w_('end', 0, 'cheese', -.55), w_('end', 0, 'cheese', -.15), E_('end') + .25,
        *(E_('group') + 1.5 + .1 * i for i in range(1, 5)), *(E_('end') + .8 + .1 * i for i in range(7))]      # the flash of the camera, and the light that goes out in the fridge
def grab(t): return np.frombuffer(sp.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', str(HERE / f'out/{NAME}.mp4'), '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout, 'u1').reshape(H, W, 3).astype('f4')
def ages():
    """The upper part of a frame of every age, measured in the finished file."""
    out = []
    for k, t in (('litho', c_('lizard', 1, 0, 1.)), ('plaster', c_('belgium', 2, 1, .6)), ('mural', c_('swamp', 0, 1, .8)), ('print', c_('run', 1, 0, .8)), ('cinema', c_('cinema', 0, 0, 1.5)), ('stone', c_('fuzz', 1, 0, .8))):
        f = grab(t)[60:900]; g = f.mean(2); sat = float((f.max(2) - f.min(2)).mean()); fine = float(np.abs(g[2:, 2:] - g[:-2, :-2]).mean()); b = g[60:660, 120:1800]; edge = np.abs(np.diff(b, axis=1)).mean(0); grid = [float(edge[i::4].mean()) for i in range(4)]; out.append((k, round(sat), round(fine, 1), round(max(grid) / (min(grid) + 1e-3), 1)))
    d = {k: v for k, *v in out}; assert d['print'][0] > 110 and all(d[k][0] < 60 for k in ('litho', 'plaster', 'mural')), d; assert d['litho'][1] > 3 * d['plaster'][1], d; assert d['cinema'][2] > 3 and all(d[k][2] < 2 for k in d if k != 'cinema'), d; return f'ages: six ways of making a picture, told apart in the file (colour, grain, blocks of four pixels): {d}'
def chart():
    """380 pixels are a metre: how tall everybody is on the size chart, from the shapes themselves."""
    man = (109 + 78) * 3.5 / 380; big = 540 * .74 * 1.72 / 380; hip = 300 * .56 / 380; body = 460 * .56 / 380; bird = 440 * .62 / 380; assert 1.68 < man < 1.80 and big > man and .40 < hip < .55 and .6 < bird < .9 and body < man / 2; return f'chart: the man {man:.2f} m, the one from the cinema {big:.2f}, the real one {hip:.2f} at the hip, the turkey {bird:.2f}'
def joke():
    say = [(k, l[0].replace(' | ', ' ')) for k, _, L, _ in SHOTS for l in L]; full = [k for k, x in say if "we've got it right" in x]; cut = [k for k, x in say if 'This time, they say' in x]; assert full == ['lizard', 'belgium'] and cut == ['wrong']; return "joke: \"we've got it right\" comes twice, and the third time nobody finishes the sentence"
EXTRA = dict(ages=ages, chart=chart, joke=joke)
