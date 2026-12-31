"""The four covers, each composed for its shape from the film's own house. python covers.py [16x9 9x16 4x3 3x4]"""
import sys
from PIL import Image
from scenes import *
WIDE = writing((("Don’t", 20, 300, 330, 0), ("Write", 20, 600, 330, 0), ("This Down", 20, 890, 268, 0), ("别记下来", 22, 1190, 262, 1)))
TALL = writing((("Don’t Write", 110, 230, 232, 0), ("This Down", 110, 452, 248, 0), ("别记下来", 115, 660, 190, 1)), (1400, 700))
ON = (1.,) * 9 + (0.,); Z = dict(light='noon', on=ON, wall=1, ink=.92, rise=.5, time=1., expo=.70)
C = {'16x9': ('out/cover.jpg', (1920, 1080), dict(text=WIDE, rect=(.80, .66, 3.22, 3.08), fov=44, **looking((-3.75, 1.02, 1.45), (0, 1.18, 1.50)))),
     '4x3': ('out/cover-4x3.jpg', (1440, 1080), dict(text=WIDE, rect=(.80, .76, 3.12, 3.08), fov=51, **looking((-3.85, 1.12, 1.45), (0, 1.12, 1.55)))),
     '3x4': ('out/cover-3x4.jpg', (1080, 1440), dict(text=TALL, rect=(-1.25, 2.22, 1.25, 3.47), fov=56, **looking((-3.75, .02, 1.60), (0, .02, 1.75)))),
     '9x16': ('out/cover-vertical.jpg', (1080, 1920), dict(text=TALL, rect=(-1.25, 2.22, 1.25, 3.47), fov=66, **looking((-3.7, .02, 1.60), (0, .02, 1.72))))}
if __name__ == '__main__':
    for k in sys.argv[1:] or C: n, size, v = C[k]; Image.fromarray(house(**Z, **v, size=size, spp=6, down=1.)).save(HERE / n, quality=94, subsampling=0); print(n)
