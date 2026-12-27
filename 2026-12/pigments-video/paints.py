"""The paint box: how much light of each colour every pigment gives back, and the year in which somebody could first have it.

Curves are measured (FORS spectral database of historical pigments, A. Cosentino, CHSOS, 2014; powders). Every curve contains some
light mirrored by the surface, about as much as lampblack shows, so that is taken off. The five in MADE_UP are not in the database, or not usable from it, and are drawn after published
descriptions. Mixtures follow Kubelka and Munk: absorption and scattering add up, not colours.
"""
import csv, io, zipfile
import numpy as np
from pathlib import Path
HERE = Path(__file__).resolve().parent; WL = np.arange(400, 751, 10); NW = len(WL)
#            name in the database, first year, strength in mixtures, English, Chinese
PIGMENTS = dict(soot=('lampblack', -40000, 1.6, 'soot', '烟炱'), chalk=('chalk', -40000, .9, 'chalk', '白垩'), redochre=('redochre', -40000, 1.3, 'red ochre', '赭石'), ochre=('yellowochre', -40000, 1.2, 'yellow ochre', '黄土'), umber=('burntumber', -40000, 1.2, 'umber', '赭褐'),
    egyptian=('egyptianBlue', -3100, .9, 'Egyptian blue', '埃及蓝'), malachite=('malachite@linseed oil', -3100, .8, 'malachite', '石绿'), orpiment=('orpiment', -3100, 1., 'orpiment', '雌黄'), vermilion=('vermilion@gum Arabic', -500, 1.3, 'cinnabar', '朱砂'), leadwhite=('leadwhite', -400, 1.4, 'lead white', '铅白'), hanblue=('cobaltblue', -500, .8, 'Han blue', '汉蓝'),
    ultramarine=('ultramarine@egg tempera+gum arabic refletion probe', 600, 1.1, 'ultramarine', '群青'), leadtin=('leadTinYellow..II', 1300, 1., 'lead-tin yellow', '铅锡黄'), carmine=('carminelake', 1523, 1.2, 'cochineal red', '胭脂虫红'), prussian=(None, 1706, 1.7, 'Prussian blue', '普鲁士蓝'), emerald=(None, 1814, 1., 'emerald green', '巴黎绿'), mummy=(None, 1600, 1., 'mummy brown', '木乃伊棕'), indigo=('indigo', -4000, 1.5, 'indigo', '靛蓝'), mauve=(None, 1856, 1.3, 'mauve', '苯胺紫'), titanium=('titaniumwhite', 1921, 1.6, 'titanium white', '钛白'), yinmn=(None, 2009, 1.1, 'YInMn blue', '钇铟锰蓝'))
KEYS = list(PIGMENTS); bump = lambda c, w: np.exp(-((WL - c) / w) ** 2); step = lambda c, w: 1 / (1 + np.exp(-(WL - c) / w))
MADE_UP = dict(emerald=.045 + .50 * bump(522, 40) + .03 * step(720, 12), mummy=.035 + .20 * step(610, 38) + .03 * step(520, 30), mauve=.05 + .42 * bump(425, 38) + .62 * step(628, 13), yinmn=.03 + .62 * bump(455, 36) + .05 * bump(495, 26) + .25 * step(712, 12), prussian=.014 + .085 * bump(455, 42) + .035 * bump(490, 30))
def table(name='powder'):
    r = list(csv.reader(io.StringIO(zipfile.ZipFile(HERE / 'build/fors.zip').read(f'CSV/{name}.csv').decode('utf8', 'ignore')))); h = [x.strip().lower().replace(' ', '').replace('.', '') for x in r[0]]; a = np.array([[float(v) if v else 0. for v in x] for x in r[1:] if len(x) == len(h)]); s = lambda y: np.interp(WL, a[:, 0], np.convolve(y, np.hanning(41) / np.hanning(41).sum(), 'same')); return {k: s(a[:, i]) / 100 for i, k in enumerate(h) if i}
def curves():
    """What each pigment reflects. `name@binder+binder` takes the mean of the layers measured in those binders instead of the powder."""
    T, o = {}, []
    def one(n, b):
        if b not in T: T[b] = table(b)
        gloss = np.minimum(T[b].get('lampblack', T['powder']['lampblack']), .3) * .93; return (T[b][n.lower().replace('.', '')] - gloss) / (1 - gloss)
    T['powder'] = table()
    for k, (n, *_) in PIGMENTS.items():
        if n is None: r = MADE_UP[k]
        else: n, _, b = n.partition('@'); r = np.mean([one(n, x) for x in (b or 'powder').split('+')], 0)
        o.append(np.clip(r, .012, .97))
    return np.array(o)
def ks(R): return (1 - R) ** 2 / (2 * R)
def back(q): return 1 + q - np.sqrt(q * q + 2 * q)
def cmf():
    g = lambda m, a, b: np.exp(-.5 * ((WL - m) * np.where(WL < m, a, b)) ** 2)
    return np.stack([.362 * g(442., .0624, .0374) + 1.056 * g(599.8, .0264, .0323) - .065 * g(501.1, .0490, .0382), .821 * g(568.8, .0213, .0247) + .286 * g(530.9, .0613, .0322), 1.217 * g(437., .0845, .0278) + .681 * g(459., .0385, .0725)])
D65 = np.array([82.75, 91.49, 93.43, 86.68, 104.86, 117.01, 117.81, 114.86, 115.92, 108.81, 109.35, 107.80, 104.79, 107.69, 104.41, 104.05, 100., 96.33, 95.79, 88.69, 90.01, 89.60, 87.70, 83.29, 83.70, 80.03, 80.21, 82.28, 78.28, 69.72, 71.61, 74.35, 61.60, 69.89, 75.09, 63.59]); XYZ = np.array([[3.2406, -1.5372, -.4986], [-.9689, 1.8758, .0415], [.0557, -.2040, 1.0570]])
_c = {}
def data():
    """K/S of every pigment times its strength, the strengths, and the matrix from 36 kinds of light to linear RGB."""
    if not _c: C = curves(); st = np.array([PIGMENTS[k][2] for k in KEYS]); w = cmf() * D65; _c.update(R=C, ks=ks(C), st=st, rgb=(XYZ @ (w / w[1].sum())).T)
    return _c
def mix(**parts):
    """The linear colour of a mixture, parts by weight."""
    d = data(); w = np.array([parts.get(k, 0.) for k in KEYS]) * d['st']; return np.clip(back((w[:, None] * d['ks']).sum(0) / w.sum()) @ d['rgb'], 0, 1)
def allowed(year): return [k for k in KEYS if PIGMENTS[k][1] <= year]
if __name__ == '__main__':
    from PIL import Image, ImageDraw
    im = Image.new('RGB', (1500, 900), (240, 240, 240)); d = ImageDraw.Draw(im); q = lambda c: tuple(int(255 * v ** (1 / 2.2)) for v in c)
    for i, k in enumerate(KEYS):
        x, y = i % 7 * 212 + 8, i // 7 * 290 + 8; [d.rectangle([x + 66 * j, y, x + 66 * j + 64, y + 230], fill=q(c)) for j, c in enumerate((mix(**{k: 1}), mix(**{k: 1, 'leadwhite': 1.5}), mix(**{k: 1, 'leadwhite': 6})))]; d.text((x, y + 236), f'{k} {PIGMENTS[k][1]}', fill=(0, 0, 0))
    im.save(HERE / 'build/check/paints.png')
