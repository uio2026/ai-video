"""The four covers, each composed for its shape from the film's own boxes. python covers.py [16x9 9x16 4x3 3x4]"""
import sys
from PIL import Image
from scenes import *
WORDS = stencil((('THE MOST', -.585, 1.80, .50, 'S', 1.06), ('BORING', .585, 1.80, .50, 'S', 1.06), ('BOX IN', -.585, 1.24, .50, 'S', 1.06), ('THE WORLD', .585, 1.24, .50, 'S', 1.06), ('世界上最', -.585, .72, .27, 'Z', 1.05), ('无聊的箱子', .585, .72, .27, 'Z', 1.05)), 2.5)
Z = dict(name='end', doors=(0., 0.), wide=1., colour=1., text=WORDS, high=2.5, reach=(-.2, .045), ink=1., time=1., expo=.84, paint=(.20, .22, .23))
C = {'16x9': ('out/cover.jpg', (1920, 1080), dict(eye=(-3.55, -.55, 1.10), look=(0., -.05, 1.24), fov=50.)), '4x3': ('out/cover-4x3.jpg', (1440, 1080), dict(eye=(-3.5, -.50, 1.10), look=(0., -.03, 1.24), fov=50.)),
     '3x4': ('out/cover-3x4.jpg', (1080, 1440), dict(eye=(-4.6, -.6, 1.0), look=(0., -.02, 1.20), fov=52.)), '9x16': ('out/cover-vertical.jpg', (1080, 1920), dict(eye=(-5.6, -.7, .9), look=(0., -.02, 1.15), fov=54.))}
if __name__ == '__main__':
    for k in sys.argv[1:] or C: n, size, v = C[k]; Image.fromarray(box(**Z, **v, size=size, spp=6, down=1.)).save(HERE / n, quality=94, subsampling=0); print(n)
