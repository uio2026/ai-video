"""Both covers: python covers.py"""
from scenes import *
def wide(p): p.show('drop', 78, .9, at=(560, 40, 1700, 956), cols=('sun', 'rose')); p.wet = .5; cat(p, 1410, 1060, 1., 2.05, paw=1., look=(-.6, .1)); p.w.text('Nobody Asked', 590, 330, 220, 'indigo'); p.w.text('the Cat', 590, 580, 270, 'indigo'); p.w.text('没人问过那只猫', 590, 850, 142, 'red', 'zh')
def tall(p): p.show('drop', 70, .9, at=(360, 330, 1200, 675), cols=('sun', 'rose')); p.wet = .5; p.w.text('Nobody', 960, 170, 150, 'indigo'); p.w.text('Asked', 960, 300, 150, 'indigo'); p.w.text('the Cat', 960, 450, 160, 'indigo'); cat(p, 940, 955, 1., 1.12, paw=1.); p.w.text('没人问过那只猫', 960, 1045, 74, 'red', 'zh')
def save(im, n): Image.fromarray(np.ascontiguousarray(im[..., :3])).save(HERE / n, quality=93, subsampling=0)
save(Stage().draw(wide, fr=1), 'cover.jpg'); save(Stage(3416, 1920).draw(tall, fr=1)[:, 1168:2248], 'cover-vertical.jpg')
