"""The four covers: python covers.py"""
import sys
from scenes import *
WANT = lambda k: k in (sys.argv[1:] or [k])     # python covers.py 4x3 3x4 draws only those
def wide(b):
    b.form([(0, 0), (1920, 0), (1920, 1080), (0, 1080)], .07, .8, smooth=False, edge=0); bust(b, 1400, 420, 2.05, .9, .12, -1, .3); head(b, 1400, 420, 2.05, DARK, 'curly', -1, wear='cook'); b.text('The Last', 90, 330, 230, 'sc', an='l', back=True); b.text('Case', 90, 540, 230, 'sc', an='l', back=True); b.text('最后一例', 100, 900, 150, 'zh', an='l', back=True); b.thread([(-40, 690), (260, 640), (560, 668), (840, 740), (1080, 860), (1300, 930), (1470, 900)], 17)
def tall(b):
    b.form([(0, 0), (1080, 0), (1080, 1920), (0, 1920)], .07, .8, smooth=False, edge=0); bust(b, 540, 1130, 2.3, .9, .12, -1, .3); head(b, 540, 1130, 2.3, DARK, 'curly', -1, wear='cook'); b.text('The Last', 540, 270, 230, 'sc', back=True); b.text('Case', 540, 480, 230, 'sc', back=True); b.text('最后一例', 540, 680, 150, 'zh', back=True); b.thread([(-40, 1330), (90, 1420), (260, 1600), (460, 1690), (640, 1660)], 17)
def wide_4x3(b):
    b.form([(0, 0), (1440, 0), (1440, 1080), (0, 1080)], .07, .8, smooth=False, edge=0); bust(b, 1070, 440, 1.9, .9, .12, -1, .3); head(b, 1070, 440, 1.9, DARK, 'curly', -1, wear='cook'); b.text('The Last', 70, 310, 190, 'sc', an='l', back=True); b.text('Case', 70, 490, 190, 'sc', an='l', back=True); b.text('最后一例', 78, 880, 132, 'zh', an='l', back=True); b.thread([(-40, 650), (190, 600), (420, 630), (630, 706), (800, 822), (980, 902), (1130, 876)], 16)
def tall_3x4(b):
    b.form([(0, 0), (1080, 0), (1080, 1440), (0, 1440)], .07, .8, smooth=False, edge=0); bust(b, 540, 915, 1.78, .9, .12, -1, .3); head(b, 540, 915, 1.78, DARK, 'curly', -1, wear='cook'); b.text('The Last', 540, 222, 212, 'sc', back=True); b.text('Case', 540, 408, 212, 'sc', back=True); b.text('最后一例', 540, 556, 122, 'zh', back=True); b.thread([(-40, 1060), (110, 1130), (290, 1272), (460, 1345), (630, 1322)], 16)
if __name__ == '__main__':
    if WANT('4x3'): Image.fromarray(np.ascontiguousarray(Stage(1440, 1080, 1440, 1080).draw(wide_4x3, 5, 1., 1.3)[..., :3])).save(HERE / 'out/cover-4x3.jpg', quality=94, subsampling=0)
    if WANT('3x4'): Image.fromarray(np.ascontiguousarray(Stage(1080, 1440, 1080, 1440).draw(tall_3x4, 5, 1., 1.3)[..., :3])).save(HERE / 'out/cover-3x4.jpg', quality=94, subsampling=0)
    if not WANT('16x9') and not WANT('9x16'): sys.exit()
    Image.fromarray(np.ascontiguousarray(Stage().draw(wide, 5, 1., 1.3)[..., :3])).save(HERE / 'out/cover.jpg', quality=94, subsampling=0); Image.fromarray(np.ascontiguousarray(Stage(1080, 1920, 1080, 1920).draw(tall, 5, 1., 1.3)[..., :3])).save(HERE / 'out/cover-vertical.jpg', quality=94, subsampling=0)
