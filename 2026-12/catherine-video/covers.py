"""The four covers, each composed for its shape from the film's own stone. python covers.py [16x9 9x16 4x3 3x4]"""
import sys
from PIL import Image
from art import *
LOW = dict(light=(-.84, .34, .36), key=1.5, amb=.72)
def cover(x, y, s, lines, zh_):
    """Her profile, the people in the dark layer round her, and the title in white."""
    R = crowd(Relief(.10), 'people', DARK_, 11, (-11.5, x + .4), False, -5.6, 2.45, (.92, 1.16), 5, 2.1); crowd(R, 'people', DARK_, 14, (x + 1.5, 12.), True, -5.6, 2.45, (.92, 1.16), 5, 2.1); P = [lettering(tx, lx, ly, w / width(tx, 100, 800) * 100, 800, 0.) for tx, lx, ly, w in lines] + [lettering(zh_[0], zh_[1], zh_[2], zh_[3] / width(zh_[0], 100, 700) * 100, 700, 0.)]
    for i, p in enumerate(P):
        o = skia.Path(); pen(.55).getFillPath(p, o); R.press(skia.Op(o, p, skia.PathOp.kUnion_PathOp) or o, .105, .16); R.dome(p, *((.93, .64) if i < len(P) - 1 else (.57, .42)), r=.10)
    return empress(x, y, s, R=R).done()
C = {'16x9': ('out/cover.jpg', (1920, 1080), 10.8, lambda: cover(-4.9, -.45, 1.42, (('Тёмный', -.55, .95, 9.1), ('слой', -.55, -1.65, 6.0)), ('深色的那一层', -.45, -3.75, 6.0))),
     '4x3': ('out/cover-4x3.jpg', (1440, 1080), 10.8, lambda: cover(-3.5, -.45, 1.42, (('Тёмный', .25, .75, 6.3), ('слой', .25, -1.05, 4.15)), ('深色的那一层', .3, -2.75, 4.4))),
     '3x4': ('out/cover-3x4.jpg', (1080, 1440), 12.6, lambda: cover(-.35, -3.15, 1.42, (('Тёмный слой', -4.05, 4.15, 8.1),), ('深色的那一层', -4.0, 2.75, 3.1))),
     '9x16': ('out/cover-vertical.jpg', (1080, 1920), 13.2, lambda: cover(-.15, -4.1, 1.45, (('Тёмный', -3.15, 4.35, 6.3), ('слой', -3.15, 2.6, 2.6)), ('深色的那一层', -.1, 2.72, 3.2)))}
if __name__ == '__main__':
    (HERE / 'out').mkdir(exist_ok=True); Z = tex('z', lambda: np.zeros((PH, PW), 'f4'))
    for k in sys.argv[1:] or C: name_, size, view, f = C[k]; a = f(); T = tex('c' + k, lambda: a); im = shoot(T, T, Z, 1., pan=(0., 0.), view=view, ledge=-40., low=0., size=size, **LOW); Image.fromarray(im).save(HERE / name_, quality=94, subsampling=0); print(name_)
