"""The four covers, each composed for its shape: a warm hand and the blue chilli, and the title written on the table with a warm finger. python covers.py [16x9 9x16 4x3 3x4]"""
import sys
from PIL import Image
from look import *
from scenes import TABLE, pod
from heat import flow
def warm(lines, rect, dx=.1):
    """The title on the table, as warm as it is a moment after the last letter was written."""
    w, h = round((rect[2] - rect[0]) / dx), round((rect[3] - rect[1]) / dx); a = np.zeros((h, w, 4), 'u1'); c = skia.Surface(a, colorType=skia.kRGBA_8888_ColorType).getCanvas()
    for tx, name, size, x, y in lines: f = font(name, size / dx); c.drawString(tx, (x - rect[0]) / dx - f.measureText(tx) / 2, (rect[3] - y) / dx, f, skia.Paint(AntiAlias=True, Color=skia.ColorWHITE))
    m = a[::-1, :, 3].astype('f4') / 255; T = flow((h, w), .001, 1.3, lambda s: (m * 2.6 * (s < 1.1), 50.))[0][-1]; return [(T, rect)]
B, K = 'CaveatBrush', 'KuaiLe'
# name, size, camera, the chilli (where, how it is turned, how many times its size), the title
C = {'16x9': ('out/cover.jpg', (1920, 1080), Cam((0, -50, 44), (0, -1.5, 0), 48, focus=66, aper=5.), ((11.5, -13.5), 55., 2.75), [('Nobody Is', B, 12.6, -9.5, 7.6), ('on Fire', B, 12.6, -11.6, -3.4), ('没有人着火', K, 6.2, -10.0, -12.6)]),
     '4x3': ('out/cover-4x3.jpg', (1440, 1080), Cam((0, -50, 46), (0, -.5, 0), 41, focus=68, aper=5.), ((-10., -12.), 6., 2.9), [('Nobody Is', B, 13.4, 0, 14.6), ('on Fire', B, 13.4, 0, 2.6), ('没有人着火', K, 6.2, 0, -20.)]),
     '3x4': ('out/cover-3x4.jpg', (1080, 1440), Cam((0, -52, 62), (0, -1., 0), 32, focus=81, aper=5.), ((-9., -13.), 22., 2.9), [('Nobody', B, 16.5, 0, 19.), ('Is on Fire', B, 12.4, 0, 7.6), ('没有人着火', K, 6.4, 0, -24.)]),
     '9x16': ('out/cover-vertical.jpg', (1080, 1920), Cam((0, -58, 78), (0, -2., 0), 25, focus=98, aper=5.), ((-7., -19.), 50., 2.9), [('Nobody', B, 16.2, 0, 26.), ('Is on Fire', B, 12.2, 0, 14.5), ('没有人着火', K, 7.0, 0, -34.)])}
if __name__ == '__main__':
    for k in sys.argv[1:] or C:
        name, size, cam, ((x, y), turn, big), T_ = C[k]; rect = (-36., -44., 36., 46.); q = quat((0, 0, 1), turn); p = np.array((x, y, 1.02 * big)); X = [thing(n, p, q, big, grain=.12, rim=.10) for n in ('chilli0', 'stem0')]
        im = shoot(cam, X, table=TABLE, warm=warm(T_, rect), size=size, seed=1., noise_=.10, far_=400.); a, c = sheet(im); u = min(size) / 1080; sx, sy = cam.see(p + qrot(q, (4.2, .7, 0)) * big + (0, 0, big * .6), *size); spot(c, sx, sy, COLD, k=1.55 * u); Image.fromarray(lay(im, a)).save(HERE / name, quality=94, subsampling=0); print(name)
