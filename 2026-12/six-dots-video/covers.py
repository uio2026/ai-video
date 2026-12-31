"""The four covers, each composed for its shape: the title, and the six dots that are its letters' only material. python covers.py [16x9 9x16 4x3 3x4]"""
import sys
from PIL import Image
from scenes import *
def six_(cx, cy, k): return [(cx + PITCH * k * (i // 3 - .5), cy + PITCH * k * (1 - i % 3), HIGH * k * .72, R * k * 1.05) for i in range(6)]
def side(p): p.text(0, 'Six', 30, 9, 33, .95, 1.1, wght=700); p.text(0, 'Dots', 30, -20, 33, .95, 1.1, wght=700); p.text(0, '六个点', 30, -37, 13, .7, .8, name='NotoSansSC', wght=600)
def tall(p): p.text(0, 'Six Dots', 0, -24, 21, .8, .9, wght=700); p.text(0, '六个点', 0, -40, 11.5, .6, .7, name='NotoSansSC', wght=600)
def shot(x, y, wide, tilt, make, dots, el=11., az=152., name='c', hours=LAMP): return dict(rect=(0, 0, 220), **cam(x, y, wide, tilt), art=art(name, (0, 0, 220), make), dots=dots, el=el, az=az, hours=hours, far=230, aper=3)
C = {'16x9': ('out/cover.jpg', (1920, 1080), shot(-1, -4, 152, 14, side, six_(-37, -3, 10.5), name='side')),
     '4x3': ('out/cover-4x3.jpg', (1440, 1080), shot(-1, -4, 200, 14, side, six_(-37, -3, 10.5), name='side')),
     '3x4': ('out/cover-3x4.jpg', (1080, 1440), shot(0, 0, 226, 12, tall, six_(0, 27, 9.5), name='tall')),
     '9x16': ('out/cover-vertical.jpg', (1080, 1920), shot(0, -2, 300, 12, tall, six_(0, 30, 9.5), name='tall'))}
if __name__ == '__main__':
    for k in sys.argv[1:] or C: n, size, v = C[k]; Image.fromarray(shoot(**v, size=size)).save(HERE / n, quality=94, subsampling=0); print(n)
