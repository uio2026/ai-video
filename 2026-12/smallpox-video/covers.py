"""Both covers. python covers.py"""
from scenes import *
def wide(b):
    b.form([(0, 0), (1920, 0), (1920, 1080), (0, 1080)], .07, .8, smooth=False, edge=0); bust(b, 1400, 420, 2.05, .9, .12, -1, .3); head(b, 1400, 420, 2.05, DARK, 'curly', -1, wear='cook'); b.text('The Last', 90, 330, 230, 'sc', an='l', back=True); b.text('Case', 90, 540, 230, 'sc', an='l', back=True); b.text('最后一例', 100, 900, 150, 'zh', an='l', back=True); b.thread([(-40, 690), (260, 640), (560, 668), (840, 740), (1080, 860), (1300, 930), (1470, 900)], 17)
def tall(b):
    b.form([(0, 0), (1080, 0), (1080, 1920), (0, 1920)], .07, .8, smooth=False, edge=0); bust(b, 540, 1130, 2.3, .9, .12, -1, .3); head(b, 540, 1130, 2.3, DARK, 'curly', -1, wear='cook'); b.text('The Last', 540, 270, 230, 'sc', back=True); b.text('Case', 540, 480, 230, 'sc', back=True); b.text('最后一例', 540, 680, 150, 'zh', back=True); b.thread([(-40, 1330), (90, 1420), (260, 1600), (460, 1690), (640, 1660)], 17)
if __name__ == '__main__':
    Image.fromarray(np.ascontiguousarray(Stage().draw(wide, 5, 1., 1.3)[..., :3])).save(HERE / 'cover.jpg', quality=94, subsampling=0); Image.fromarray(np.ascontiguousarray(Stage(1080, 1920, 1080, 1920).draw(tall, 5, 1., 1.3)[..., :3])).save(HERE / 'cover-vertical.jpg', quality=94, subsampling=0)
