"""The four covers: python covers.py"""
import sys
import scenes
from scenes import *
from PIL import Image
PAL = ['soot', 'chalk', 'redochre', 'ochre', 'umber', 'prussian', 'carmine', 'leadwhite', 'ultramarine']
def shop(E, tall):
    """The cave at the start, with the one thing that isn't there."""
    st = dict(ERA['cave']); R = np.random.default_rng(3); E.wash(-400, -200, 2800, 2400, 'chalk:7 ochre:2.2', 'chalk:5 ochre:2.6 umber:.25'); [E.fill(S([(x + r * math.cos(a) * R.uniform(.7, 1.3), y + r * .5 * math.sin(a) * R.uniform(.7, 1.3)) for a in np.linspace(0, 6.28, 9)[:-1]]), p, .35, 24) for x, y, r, p in ((200, 160, 260, 'umber'), (1650, 160, 300, 'redochre'), (1780, 760, 260, 'umber'))]
def make(tall, new=False):
    w, h_ = ((1080, 1440) if new else (1080, 1920)) if tall else (1440, 1080) if new else (1920, 1080); st = Stage(w, h_); E = st.E; E.start(2026, PAL, 'rock', *((5, 1.6) if tall else (10, 3)), .4, 1., lw=6); [(c.resetMatrix(), c.scale(1, 1)) for c in st.cv]; E.tilt = .15; shop(E, tall); k = dict(ERA['cave'], k=1.75 if not tall else 1.75, ck=1.85)
    if new and tall:
        E.text('NOT AVAILABLE', 540, 205, 164, 'soot', 'CaveatBrush'); E.text('IN', 275, 375, 150, 'soot', 'CaveatBrush'); E.text('BLUE', 630, 400, 244, 'ultramarine:2 leadwhite:1.2', 'CaveatBrush'); E.text('蓝色缺货', 540, 585, 156, 'redochre:2 umber:1', 'MaShanZheng', track=10); customer(E, 800, 1432, {**k, 'k': 1.40, 'ck': 1.55}, .5, 0, 0, .3); keeper(E, 300, 1160, {**k, 'k': 1.30}, .5, 0, 0, 1, -.6); E.shape(S([(-60, 1168), (200, 1150), (500, 1160), (590, 1186), (580, 1560), (-60, 1560)], k=.35), 'chalk:2 soot:.8 umber:.8'); [pot(E, 74 + 112 * i, 1164, p, 1.0, 'shell', 'chalk:3 ochre') for i, p in enumerate(('soot', 'chalk', 'redochre', 'ochre', 'umber'))]
    elif new:
        E.text('NOT AVAILABLE', 720, 190, 168, 'soot', 'CaveatBrush'); E.text('IN', 505, 392, 164, 'soot', 'CaveatBrush'); E.text('BLUE', 818, 418, 252, 'ultramarine:2 leadwhite:1.2', 'CaveatBrush'); E.text('蓝色缺货', 738, 618, 142, 'redochre:2 umber:1', 'MaShanZheng', track=12); keeper(E, 232, 866, {**k, 'k': 1.42}, .5, 0, 0, 1, -.7); customer(E, 1238, 1080, {**k, 'k': 1.42, 'ck': 1.52}, .5, .0, 0, .3); E.shape(S([(-60, 872), (160, 850), (430, 864), (660, 850), (890, 868), (950, 900), (934, 1200), (-60, 1200)], k=.35), 'chalk:2 soot:.8 umber:.8'); [pot(E, 100 + 172 * i, 868, p, 1.4, 'shell', 'chalk:3 ochre') for i, p in enumerate(('soot', 'chalk', 'redochre', 'ochre', 'umber'))]
    elif tall:
        E.text('NOT AVAILABLE', 540, 250, 164, 'soot', 'CaveatBrush'); E.text('IN', 270, 440, 164, 'soot', 'CaveatBrush'); E.text('BLUE', 640, 470, 270, 'ultramarine:2 leadwhite:1.2', 'CaveatBrush'); E.text('蓝色缺货', 540, 690, 190, 'redochre:2 umber:1', 'MaShanZheng', track=10); customer(E, 800, 1790, {**k, 'ck': 1.95}, .5, 0, 0, .3); keeper(E, 320, 1500, {**k, 'k': 1.62}, .5, 0, 0, 1, -.6); E.shape(S([(-60, 1510), (200, 1490), (520, 1500), (610, 1530), (600, 2000), (-60, 2000)], k=.35), 'chalk:2 soot:.8 umber:.8'); [pot(E, 80 + 118 * i, 1506, p, 1.05, 'shell', 'chalk:3 ochre') for i, p in enumerate(('soot', 'chalk', 'redochre', 'ochre', 'umber'))]
    else:
        E.text('NOT AVAILABLE', 960, 210, 186, 'soot', 'CaveatBrush'); E.text('IN', 690, 440, 190, 'soot', 'CaveatBrush'); E.text('BLUE', 1080, 470, 300, 'ultramarine:2 leadwhite:1.2', 'CaveatBrush'); E.text('蓝色缺货', 1000, 690, 170, 'redochre:2 umber:1', 'MaShanZheng', track=14); keeper(E, 330, 830, k, .5, 0, 0, 1, -.7); customer(E, 1650, 1080, k, .5, .0, 0, .3); E.shape(S([(-60, 840), (200, 815), (560, 830), (860, 815), (1160, 835), (1230, 870), (1210, 1200), (-60, 1200)], k=.35), 'chalk:2 soot:.8 umber:.8'); [pot(E, 130 + 215 * i, 836, p, 1.7, 'shell', 'chalk:3 ochre') for i, p in enumerate(('soot', 'chalk', 'redochre', 'ochre', 'umber'))]
    im = st.finish(3., 3.); n = ('out/cover-3x4.jpg' if new else 'out/cover-vertical.jpg') if tall else 'out/cover-4x3.jpg' if new else 'out/cover.jpg'; Image.fromarray(im).save(HERE / n, quality=94, subsampling=0); print(n, im.shape)
if __name__ == '__main__':      # python covers.py 4x3 3x4 draws only those
    ALL = {'16x9': (False,), '9x16': (True,), '4x3': (False, True), '3x4': (True, True)}; [make(*ALL[k]) for k in sys.argv[1:] or ALL]
