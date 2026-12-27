"""Both covers. python covers.py"""
from scenes import *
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
if __name__ == '__main__':
    Image.fromarray(np.ascontiguousarray(Stage().draw(wide)[..., :3])).save(HERE / 'cover.jpg', quality=94, subsampling=0); Image.fromarray(np.ascontiguousarray(Stage(1080, 1920, 1080, 1920).draw(tall)[..., :3])).save(HERE / 'cover-vertical.jpg', quality=94, subsampling=0)
