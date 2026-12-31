"""The four covers: python covers.py"""
import sys
from scenes import *
WANT = lambda k: k in (sys.argv[1:] or [k])     # python covers.py 4x3 3x4 draws only those
def paint_(b):
    clipwin(b); b.fill([(0, 0), (1600, 0), (1600, 1018), (0, 1018)], 'hex', .35, 74, False); b.shape(frame(110, 908, 130, 1470), 0, 9); b.text('茶', 745, 520, 330, 'brush'); b.text('Tea,', 380, 440, 220, 'en'); b.text('or Cha?', 1170, 440, 172, 'en'); waves(b, 700, 1., 3, 140, 1460, 50); camel(b, 350, 700, .72, 1., 1., -1); ship(b, 1220, 740, .72, 1.)
def shot(tall, eye=None, at=None, cup=None):
    L = dict(static()); L[1] = canvas(paint_).copy()
    def f(o):
        S = Set(); S.box((0, -.05, 0), (40, .05, 20), (.36, .145, .048), mat='table'); S.box((0, 8, -5.5), (40, 10, .1), (.42, .165, .052), mat='cloth'); S.add('vase', (0, 0, 0), (1, 1, 1), 'pearl', ry(0), mat='vase'); cx = cup or (-1.15 if tall else -2.15); S.add('cup', (cx, 0, 1.75 if tall else 1.0), (.80,) * 3, 'pearl', ry(.4), mat='cup', tex=2.); S.cyl((cx, .525, 1.75 if tall else 1.0), .465, .004, (.30, .085, .012), mat='tea')
        return S, dict(ink=L, slot=(1, 0, 0), eye=V(0, 1.9, eye or (7.3 if tall else 5.35)), at=V(0, at or (1.75 if tall else 1.55), 0), focus=V(0, 1.6, 1.46), centre=V(0, 1.4, 0), radius=3.8, fov=33, lens=.05, soft=.18)
    return f
if __name__ == '__main__':
    if WANT('4x3'): Image.fromarray(np.ascontiguousarray(Stage(1440, 1080, 96).draw(shot(False, 6.1, 1.62, -1.72))[..., :3])).save(HERE / 'out/cover-4x3.jpg', quality=94, subsampling=0)
    if WANT('3x4'): Image.fromarray(np.ascontiguousarray(Stage(1080, 1440, 96).draw(shot(True, 7.3, 1.70, -1.35))[..., :3])).save(HERE / 'out/cover-3x4.jpg', quality=94, subsampling=0)
    if not WANT('16x9') and not WANT('9x16'): sys.exit()
    Image.fromarray(np.ascontiguousarray(Stage(1920, 1080, 96).draw(shot(False))[..., :3])).save(HERE / 'out/cover.jpg', quality=94, subsampling=0); Image.fromarray(np.ascontiguousarray(Stage(1080, 1920, 96).draw(shot(True))[..., :3])).save(HERE / 'out/cover-vertical.jpg', quality=94, subsampling=0)
