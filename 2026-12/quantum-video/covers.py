"""The four covers: python covers.py"""
import sys
from scenes import *
WANT = lambda k: k in (sys.argv[1:] or [k])     # python covers.py 4x3 3x4 draws only those
def wide(p): p.show('drop', 78, .9, at=(560, 40, 1700, 956), cols=('sun', 'rose')); p.wet = .5; cat(p, 1410, 1060, 1., 2.05, paw=1., look=(-.6, .1)); p.w.text('Nobody Asked', 590, 330, 220, 'indigo'); p.w.text('the Cat', 590, 580, 270, 'indigo'); p.w.text('没人问过那只猫', 590, 850, 142, 'red', 'zh')
def tall(p): p.show('drop', 70, .9, at=(360, 330, 1200, 675), cols=('sun', 'rose')); p.wet = .5; p.w.text('Nobody', 960, 170, 150, 'indigo'); p.w.text('Asked', 960, 300, 150, 'indigo'); p.w.text('the Cat', 960, 450, 160, 'indigo'); cat(p, 940, 955, 1., 1.12, paw=1.); p.w.text('没人问过那只猫', 960, 1045, 74, 'red', 'zh')
def save(im, n): Image.fromarray(np.ascontiguousarray(im[..., :3])).save(HERE / n, quality=93, subsampling=0)
def wide_4x3(p):      # the middle 1440 of the paper is kept
    p.show('drop', 78, .9, at=(460, 60, 1660, 934), cols=('sun', 'rose')); p.wet = .5; cat(p, 1290, 1050, 1., 1.72, paw=1., look=(-.6, .1)); p.w.text('Nobody', 645, 250, 200, 'indigo'); p.w.text('Asked', 645, 442, 200, 'indigo'); p.w.text('the Cat', 645, 654, 218, 'indigo'); p.w.text('没人问过那只猫', 645, 880, 88, 'red', 'zh')
def tall_3x4(p): p.show('drop', 70, .9, at=(300, 330, 1320, 742), cols=('sun', 'rose')); p.wet = .5; p.w.text('Nobody Asked', 960, 165, 152, 'indigo'); p.w.text('the Cat', 960, 330, 176, 'indigo'); cat(p, 935, 958, 1., 1.22, paw=1.); p.w.text('没人问过那只猫', 960, 1048, 82, 'red', 'zh')
if WANT('4x3'): save(Stage().draw(wide_4x3, fr=1)[:, 240:1680], 'out/cover-4x3.jpg')
if WANT('3x4'): save(Stage(2560, 1440).draw(tall_3x4, fr=1)[:, 740:1820], 'out/cover-3x4.jpg')
if WANT('16x9'): save(Stage().draw(wide, fr=1), 'out/cover.jpg')
if WANT('9x16'): save(Stage(3416, 1920).draw(tall, fr=1)[:, 1168:2248], 'out/cover-vertical.jpg')
