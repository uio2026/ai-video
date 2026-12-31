"""The four covers: python covers.py"""
import sys
from scenes import *
WANT = lambda k: k in (sys.argv[1:] or [k])     # python covers.py 4x3 3x4 draws only those
import neon, scenes
def wide(b):
    b.amb = 1.6
    with b.at(1180, 360, 1.0): sign(b, 0, 0, 1., 1.0)
    clerk(b, 330, 640, 1.05, 0, 0, .8, .45, 'cup'); lampman(b, 1800, G - 6, 300, 41, 0, 1., False, -.9, c='green'); guest(b, 0, 800, G - 6, 250, look=-.8)
def tall(b):
    b.amb = 1.6; b.gy = 1560
    with b.at(540, 390, .84):
        b.tube([(-610, -380), (570, -380), (610, -340), (610, 300), (570, 340), (-570, 340), (-610, 300)], 'violet', 11, 1., True, False); b.text('No', -210, -60, 320, 'pink', 'script', 1., w=10); b.text('Vacancy', 0, 205, 300, 'pink', 'script', 1., w=10)
    b.text('客满', 740, 890, 215, 'cyan', 'zh', 1., w=9); scenes.G = 1560; clerk(b, 420, 1330, 1.12, 0, 0, .8, .45, 'cup'); lampman(b, 910, 1554, 480, 41, 0, 1., False, -.9, c='green'); scenes.G = GROUND
def wide_4x3(b):
    b.amb = 1.6
    with b.at(893, 330, .80): sign(b, 0, 0, 1., 1.0)
    clerk(b, 252, 664, .92, 0, 0, .8, .45, 'cup'); lampman(b, 1352, G - 6, 280, 41, 0, 1., False, -.9, c='green'); guest(b, 0, 628, G - 6, 225, look=-.8)
def tall_3x4(b):
    b.amb = 1.6; b.gy = 1190
    with b.at(540, 312, .70):
        b.tube([(-610, -380), (570, -380), (610, -340), (610, 300), (570, 340), (-570, 340), (-610, 300)], 'violet', 11, 1., True, False); b.text('No', -210, -60, 320, 'pink', 'script', 1., w=10); b.text('Vacancy', 0, 205, 300, 'pink', 'script', 1., w=10)
    b.text('客满', 770, 700, 168, 'cyan', 'zh', 1., w=8); scenes.G = 1190; clerk(b, 400, 1000, .92, 0, 0, .8, .45, 'cup'); lampman(b, 870, 1184, 390, 41, 0, 1., False, -.9, c='green'); scenes.G = GROUND
if __name__ == '__main__':
    if WANT('4x3'): Image.fromarray(np.ascontiguousarray(Stage(1440, 1080, 1440, 1080).draw(wide_4x3)[..., :3])).save(HERE / 'out/cover-4x3.jpg', quality=94, subsampling=0)
    if WANT('3x4'): Image.fromarray(np.ascontiguousarray(Stage(1080, 1440, 1080, 1440).draw(tall_3x4)[..., :3])).save(HERE / 'out/cover-3x4.jpg', quality=94, subsampling=0)
    if not WANT('16x9') and not WANT('9x16'): sys.exit()
    Image.fromarray(np.ascontiguousarray(Stage().draw(wide)[..., :3])).save(HERE / 'out/cover.jpg', quality=94, subsampling=0); Image.fromarray(np.ascontiguousarray(Stage(1080, 1920, 1080, 1920).draw(tall)[..., :3])).save(HERE / 'out/cover-vertical.jpg', quality=94, subsampling=0)
