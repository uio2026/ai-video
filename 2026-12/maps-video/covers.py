"""Both covers. python covers.py"""
from scenes import *
def cartouche(b, x, y, k, two=False):
    with b.at(x, y, k):
        q = 1.0 if not two else 1.42; b.fill([(px, py * q) for px, py in ((-560, -150), (-300, -200), (0, -182), (300, -200), (560, -150), (580, 0), (540, 160), (300, 206), (0, 188), (-300, 206), (-540, 160), (-580, 0))], 'white', line=5)
        if two: b.text('Every Map', 0, -92, 200, 'ink', 'sc'); b.text('Is Lying', 0, 88, 205, 'red', 'sc'); b.text('每张地图都在撒谎', 0, 214, 118, 'ink', 'zh')
        else: b.text('Every Map', -10, -44, 160, 'ink', 'sc'); b.text('Is Lying', -10, 82, 158, 'red', 'sc'); b.text('每张地图都在撒谎', 0, 166, 78, 'ink', 'zh')
def wide(b):
    b.box = (0, 0, 1920, 1080); b.maps = [Place(goode, 960, 520, 292)]; cartouche(b, 960, 520, 1.0); rose(b, 250, 830, 170, 1., 0., (.8, -.5), mood='up'); monster(b, 1490, 960, .95, 1., 'shock', sign='!', look=-.8, d=-1)
def tall(b):
    b.box = (0, 0, 1080, 1920); b.maps = [Place(globe(20, 10, 1.4), 540, 1000, 350)]; b.ring(540, 1000, 508, w=3); cartouche(b, 540, 330, .88, True); rose(b, 250, 1560, 190, 1., 0., (.6, -.8), mood='up'); monster(b, 860, 1790, .95, 1., 'shock', sign='!', look=-.5)
if __name__ == '__main__':
    Image.fromarray(np.ascontiguousarray(Stage().draw(wide)[..., :3])).save(HERE / 'cover.jpg', quality=94, subsampling=0); Image.fromarray(np.ascontiguousarray(Stage(1080, 1920, 1080, 1920).draw(tall)[..., :3])).save(HERE / 'cover-vertical.jpg', quality=94, subsampling=0)
