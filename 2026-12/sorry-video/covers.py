"""The four covers, each composed for its shape from the film's own table. python covers.py [16x9 9x16 4x3 3x4]"""
import sys
from PIL import Image
from scenes import *
WORDS = (('Sorry,', 500, 430, 215, 0), ('but', 500, 610, 190, 0), ('对不起，但是', 512, 725, 78, 1))
def opened(d): return [pose(*((shape()[1][i][:2] * d).tolist() if i != 5 else (shape()[1][5][:2] * d * 2.0).tolist()), 0, ((0, 0, 1), (3, -2, 2, -4, 5, -11)[i])) for i in range(6)]
C = {'16x9': ('out/cover.jpg', (1920, 1080), dict(**cam((1.5, -27, 42), (.2, -.9, 0), 32))),
     '4x3': ('out/cover-4x3.jpg', (1440, 1080), dict(**cam((1.5, -26, 44), (0, -1.0, 0), 34))),
     '3x4': ('out/cover-3x4.jpg', (1080, 1440), dict(**cam((1.5, -26, 50), (0, -1.0, 0), 41))),
     '9x16': ('out/cover-vertical.jpg', (1080, 1920), dict(**cam((1.5, -28, 54), (0, -1.2, 0), 52)))}
if __name__ == '__main__':
    for k in sys.argv[1:] or C: n, size, v = C[k]; Image.fromarray(shoot(**v, P=opened(.10), words=WORDS, light=LIGHT['evening'], need=('MUG',), mug=(-24., 23., 0.) if k in ('16x9', '4x3') else (-9., 34., 0.), size=size, spp=6, down=1., aper=8, expo=1.05)).save(HERE / n, quality=94, subsampling=0); print(n)
