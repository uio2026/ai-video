"""The four covers, each composed for its shape: the title laid in slips, and the table half turned over, with sheep on its back. python covers.py [16x9 9x16 4x3 3x4]"""
import sys
from PIL import Image
from look import *
from scenes import GRID, cell, pencil
W3 = ('A', 'HUNDRED', 'THOUSAND', 'SHEEP')
def words(rows, x0, y0, step, lead, s, center=False):
    """rows: the words of each line. The slips are the ones of the film, in the order of its title."""
    R = np.random.default_rng(4); S = []; at0 = {'A': 0, 'HUNDRED': 1, 'THOUSAND': 8, 'SHEEP': 16}
    for r, line in enumerate(rows):
        n = sum(len(w) for w in line) + .55 * (len(line) - 1); x = x0 - (n - 1) * step / 2 if center else x0
        for w in line:
            for k in range(len(w)): S.append(slip(f't.{at0[w] + k}', x, y0 - lead * r, .05, R.uniform(-3.5, 3.5), s=s)); x += step
            x += .55 * step
    return S
def zh(x, y, step, s): R = np.random.default_rng(8); return [slip(f'z.{k}', x + step * k, y, .05, R.uniform(-3, 3), s=s) for k in range(4)]
def table(ox, oy, s, turned):
    S = []
    for (i, j) in GRID:
        f = 180. if (i, j) in turned else 0.; c = cell(i, j, 1., flip=f)[0]; c[0] = c[0] * s + ox; c[1] = c[1] * s + oy; c[4] *= s; c[5] *= s; c[24] = .02; S.append(c)
    return S
HALF = {(0, 0), (1, 0), (2, 0), (0, 1), (1, 1), (2, 1), (3, 1)}
C = {'16x9': ('out/cover.jpg', (1920, 1080), Cam((0, -15, 48), (0, -.6, 0), 32, aper=6.), lambda: words((('A', 'HUNDRED'), ('THOUSAND',), ('SHEEP',)), -21.6, 9.0, 3.62, 4.9, .84) + zh(-20.4, -6.7, 3.6, .74) + table(13.6, -4.3, .80, HALF) + [], lambda: pencil(-20.5, -11.0, 5)),
     '4x3': ('out/cover-4x3.jpg', (1440, 1080), Cam((0, -15, 49), (0, -.4, 0), 32, aper=6.), lambda: words((('A', 'HUNDRED'), ('THOUSAND',)), 0, 10.6, 3.95, 5.0, .90, True) + words((('SHEEP',),), -14.6, .5, 3.95, 5., .90) + zh(5.6, .4, 3.3, .68) + table(0, -8.2, .62, HALF), lambda: []),
     '3x4': ('out/cover-3x4.jpg', (1080, 1440), Cam((0, -15, 60), (0, 0, 0), 33, aper=6.), lambda: words((('A',), ('HUNDRED',), ('THOUSAND',), ('SHEEP',)), -10.6, 14.6, 3.05, 4.1, .70) + zh(-6.6, 14.7, 3.1, .60) + table(0, -8.6, .92, HALF), lambda: []),
     '9x16': ('out/cover-vertical.jpg', (1080, 1920), Cam((0, -15, 78), (0, 0, 0), 32, aper=6.), lambda: words((('A',), ('HUNDRED',), ('THOUSAND',), ('SHEEP',)), -10.4, 18.0, 2.98, 4.05, .69) + zh(-6.4, 18.1, 3.1, .60) + table(0, -6.2, .90, HALF), lambda: pencil(-7.5, -17.2, 7))}
if __name__ == '__main__':
    (HERE / 'out').mkdir(exist_ok=True); gl(W, H)
    for k in sys.argv[1:] or C: name, size, cam, S, T_ = C[k]; im = shoot(cam, S(), T_(), size=size, seed=1.); Image.fromarray(im).save(HERE / name, quality=94, subsampling=0); print(name)
