"""The four covers: python covers.py"""
import sys
from scenes import *
WANT = lambda k: k in (sys.argv[1:] or [k])     # python covers.py 4x3 3x4 draws only those
def face_c(d, w, h, c): d.text((c, h * .36), 'Thirty-Eight', font=font('cap', w * .100), fill=(150, 30, 26, 255), anchor='mm'); d.text((c, h * .60), 'Microseconds', font=font('cap', w * .088), fill=(150, 30, 26, 255), anchor='mm'); d.text((c, h * .70), '三十八微秒', font=font('zh', w * .080), fill=(40, 60, 130, 255), anchor='mm')
def wide(o, eye=None):
    S = Set(); works(S, 1., -2.6); clock(S, (-1.05, .1, -.6), 2.5, 9.25, rx(-.04), key='cov', fn=lambda d, w, h: dial_(d, w, h, 'few', face_c), sec=False); [gear(S, (x, y, -1.6), r, n, 1., 0, R=rx(pi / 2), h=.09) for x, y, r, n in ((-4.6, 1.2, 1.7, 48), (3.3, 1.5, 2.1, 80), (4.9, -.9, 1.2, 24), (-4.4, -1.9, 1.4, 24))]; S.box((0, -2.12, .9), (7., .08, 1.8), 'walnut', I3, .03); einstein(S, (2.45, -2.04, .8), -.30, 1.75, 1., arms=(.55, .55)); pizza(S, (3.42, -1.40, 1.55), .55, rx(1.1) @ ry(.3), 1.); sat(S, (3.05, 1.55, .2), ry(-.25) @ rz(.18), 1.5, .2); return S, eye or view((.2, .35, 7.6), (.2, -.05, 0), focus=(0, 0, 0), radius=5.6, lens=.03)
def tall(o, eye=None):
    S = Set(); works(S, 1., -4.4); clock(S, (0, 1.45, -.6), 1.95, 9.25, rx(-.04), key='cov', fn=lambda d, w, h: dial_(d, w, h, 'few', face_c), sec=False); [gear(S, (x, y, -1.6), r, n, 1., 0, R=rx(pi / 2), h=.09) for x, y, r, n in ((-2.1, -1.2, 1.5, 48), (2.1, -.9, 1.7, 80), (-1.9, 3.7, 1.3, 24), (1.9, 3.9, 1.2, 24))]; S.box((0, -3.6, .9), (5., .08, 1.8), 'walnut', I3, .03); einstein(S, (-.65, -3.52, .6), .15, 1.9, 1., arms=(.55, .55)); pizza(S, (1.05, -2.35, 1.1), .66, rx(1.1) @ ry(.3), 1.); sat(S, (1.05, -.95, .7), ry(-.2) @ rz(.16), 1.5, .2); return S, eye or view((0, .3, 13.2), (0, -.05, 0), radius=6.4, lens=.03, fov=38)
if __name__ == '__main__':
    if WANT('4x3'): Image.fromarray(np.ascontiguousarray(Stage(1440, 1080, 48).draw(lambda o: wide(o, view((.26, .35, 9.6), (.26, -.02, 0), focus=(0, 0, 0), radius=5.6, lens=.03)))[..., :3])).save(HERE / 'out/cover-4x3.jpg', quality=94, subsampling=0)
    if WANT('3x4'): Image.fromarray(np.ascontiguousarray(Stage(1080, 1440, 48).draw(lambda o: tall(o, view((0, .3, 11.6), (0, -.12, 0), radius=6.4, lens=.03, fov=38)))[..., :3])).save(HERE / 'out/cover-3x4.jpg', quality=94, subsampling=0)
    if not WANT('16x9') and not WANT('9x16'): sys.exit()
    Image.fromarray(np.ascontiguousarray(Stage(1920, 1080, 48).draw(wide)[..., :3])).save(HERE / 'out/cover.jpg', quality=94, subsampling=0); Image.fromarray(np.ascontiguousarray(Stage(1080, 1920, 48).draw(tall)[..., :3])).save(HERE / 'out/cover-vertical.jpg', quality=94, subsampling=0)
