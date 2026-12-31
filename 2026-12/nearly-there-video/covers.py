"""The four covers, each composed for its shape in the film's own hills. python covers.py [16x9 9x16 4x3 3x4]"""
import sys
from PIL import Image
from scenes import *
from scenes import _cl
def words(lines, stretch, box=(-26, 26, 6, 46)):
    c = Cloth(box, 3600); c.c.scale(1, stretch); [c.text(t, x, y / stretch, z, CREAM, 1., edge=None if zh else REDT, zh=zh, wght=800) for t, x, y, z, zh in lines]; return c.done()
def shot(eye, to, fov, y, side, lines, stretch, sheep_=True, big=1.6):
    return dict(name='way', eye=eye, to=to, fov=fov, focus=30, aper=3, light=daylight(.16), flags=[flag('way', P(45), 45, big)], cloth=words(lines, stretch), sheep=[friend('way', y + .1, side - 1.6, -.15)] if sheep_ else [], look=[.6], **walker('way', y, side=side))
C = {'16x9': ('out/cover.jpg', (1920, 1080), shot((3.2, -1.5, 8.2), (1.6, 24, 6.4), 42, 13.7, 0., (('Three Minutes,', .6, 28.6, 5.4, 0), ('Tops', -5.6, 20.0, 6.4, 0), ('最多三分钟', 9.0, 20.8, 2.6, 1)), 1.5)),
     '4x3': ('out/cover-4x3.jpg', (1440, 1080), shot((3.0, -4.0, 8.8), (1.0, 24, 6.4), 45, 12.5, 0., (('Three Minutes,', .2, 28.8, 5.0, 0), ('Tops', -5.2, 20.8, 6.2, 0), ('最多三分钟', 8.0, 21.6, 2.5, 1)), 1.5)),
     '3x4': ('out/cover-3x4.jpg', (1080, 1440), shot((2.0, -5.0, 9.6), (.4, 23, 6.6), 56, 8.6, 0., (('Three', -.6, 31.0, 5.6, 0), ('Minutes,', -.6, 24.4, 5.2, 0), ('Tops', -.6, 17.2, 6.4, 0), ('最多三分钟', -.6, 12.8, 2.5, 1)), 1.45)),
     '9x16': ('out/cover-vertical.jpg', (1080, 1920), shot((1.6, -6.4, 11.0), (.1, 23, 7.0), 64, 8.0, 0., (('Three', -.6, 31.0, 5.4, 0), ('Minutes,', -.6, 24.6, 4.5, 0), ('Tops', -.6, 17.8, 5.8, 0), ('最多三分钟', -.6, 13.4, 2.25, 1)), 1.45))}
if __name__ == '__main__':
    for k in sys.argv[1:] or C: n, size, v = C[k]; Image.fromarray(shoot(**v, size=size, spp=4, down=1.)).save(HERE / n, quality=94, subsampling=0); print(n)
