"""The four covers, each composed for its shape: the boots, upside down in the dark box. python covers.py [16x9 9x16 4x3 3x4]"""
import sys
from PIL import Image
from look import *
from scenes import inside, bundle, TOP, TOE, WARM, COOL
def shot(k, cam, w, h, rays=()):
    """A studio picture with the picture in the box, cut for a cover: cam is the centre and the width of the window."""
    g = gl(); src = room(k, decals=[inside(.97, .0011, 1.12)], rays=rays, thick=.0026); import moderngl
    t = g['c'].texture((w, h), 4, dtype='f2'); fb = g['c'].framebuffer([t]); fb.use(); P = g['plate']; src.use(0); depth(k).use(1); sh = shape(k); hx = cam[2] / 2; hy = hx * sh * h / w
    q = dict(grey=0., silver=0., dev=1., gain=1., cells=0., mosaic=0., guess=0., noise=0., frames=1., jit=0., neg=0., hold=0., dots=(0., 0.), paper=(.7, .7, .7), sep=(0., 0., 0.), off=(0.,) * 9, org=(0., 0.)); put(P, img=0, far=1, view=(cam[0], cam[1], hx, hy), push=(0., 0., 0.), hdr=1., res=(float(w), float(h)), time=0., **q); g['vplate'].render(vertices=3); a = np.frombuffer(t.read(), 'f2').reshape(h, w, 4)[::-1, :, :3].astype('f4'); a = a * (1 + a * .10) / (1 + a * .30) * 1.19; return np.clip(a, 0, 1) ** (1 / 2.2) * 255
def text(a, L, light=False):
    h, w = a.shape[:2]
    def d(c, p):
        for tx, x, y, size, wght, al, align in L: write(c, tx, x, y, size, p(al), wght, align)
    c, m = text_block(w, h, d, light); return np.clip(a * (1 - m) + c, 0, 255).astype('u1')
A, B, C1, Z = 'Hold Still', 'How the Camera Works', 'and Where It Came From', '别动！相机的原理与历史'
C = {'16x9': ('out/cover.jpg', lambda: text(shot('lens', (.52, .50, .99), 1920, 1080), [(A, 1846, 886, 226, 600, 1., 1.), (f'{B} {C1}', 1842, 962, 56, 500, 1., 1.), (Z, 1842, 1034, 54, 600, .95, 1.)])),
     '4x3': ('out/cover-4x3.jpg', lambda: text(shot('cov43', (.5, .5, 1.), 1440, 1080), [(A, 58, 206, 214, 600, 1., 0.), (f'{B} {C1}', 66, 940, 56, 500, 1., 0.), (Z, 66, 1016, 54, 600, .95, 0.)])),
     '3x4': ('out/cover-3x4.jpg', lambda: text(shot('cov34', (.5, .5, 1.), 1080, 1440), [(A, 540, 212, 214, 600, 1., .5), (B, 540, 1228, 66, 500, 1., .5), (C1, 540, 1304, 66, 500, 1., .5), (Z, 540, 1392, 62, 600, .97, .5)])),
     '9x16': ('out/cover-vertical.jpg', lambda: text(shot('cov916', (.5, .5, 1.), 1080, 1920), [(A, 540, 330, 220, 600, 1., .5), (B, 540, 1560, 72, 500, 1., .5), (C1, 540, 1642, 72, 500, 1., .5), (Z, 540, 1752, 70, 600, .97, .5)]))}
if __name__ == '__main__':
    (HERE / 'out').mkdir(exist_ok=True)
    for k in sys.argv[1:] or C: f, make = C[k]; Image.fromarray(make()).save(HERE / f, quality=94, subsampling=0); print(f)
