"""The four covers, each composed for its shape and rendered for it. Upright: the door, with the title on its glass as on a lawyer's door. Lying: the wall, with the title painted on it.
python covers.py [16x9 9x16 4x3 3x4]"""
import sys
from PIL import Image
from look import *
from hall import draw, HALL
C = {'16x9': ('out/cover.jpg', (1920, 1080), 'wide', dict(eye=(-.62, .16, .30), lens=29., shift=(0., .045), yaw=27.)), '4x3': ('out/cover-4x3.jpg', (1440, 1080), 'wide', dict(eye=(-.56, .10, .32), lens=29., shift=(0., .06), yaw=24.)),
     '9x16': ('out/cover-vertical.jpg', (1080, 1920), 'door', dict(eye=(-.27, .02, .62), lens=43., shift=(0., .085), yaw=0.)), '3x4': ('out/cover-3x4.jpg', (1080, 1440), 'door', dict(eye=(-.27, -.05, .62), lens=43., shift=(0., .060), yaw=0.))}
SIGN = ((('No', .185, 0), ('Further', .185, 0), ('Questions', .150, 0)), ('没有问题了', .098, 1))
def sign(im, size, cam):
    """Lettering on the upper pane, in dark green, where a lawyer would have his name."""
    big = max(size) * cam['lens'] / 36.; e = cam['eye']; d = 3.06 - e[1]; P = lambda x, z: ((x - e[0]) / d * big + size[0] / 2, size[1] / 2 - ((z - e[2]) / d * big - cam['shift'][1] * max(size))); k = big / d; a = np.zeros((size[1], size[0], 4), 'u1'); c = skia.Surface(a, colorType=skia.kRGBA_8888_ColorType).getCanvas()
    for tx, z, s, zh in (('No', 1.655, .200, 0), ('Further', 1.480, .172, 0), ('Questions', 1.315, .138, 0), ('没有问题了', 1.105, .108, 1)):
        f = font('NotoSerifSC', s * k, wght=700) if zh else font('Fraunces', s * k, **dict(EN, wght=640)); x, y = P(-.27, z); w = f.measureText(tx); c.drawString(tx, x - w / 2, y, f, skia.Paint(AntiAlias=True, Color=skia.Color(14, 40, 42)))
    m = a[..., 3:].astype('f4') / 255 * .93; return np.clip(im * (1 - m) + a[..., :3] * m, 0, 255).astype('u1')
if __name__ == '__main__':
    todo = sys.argv[1:] or list(C); L = ('sky', 'glow', 'sun', 'kitchen')
    for k in todo: _, size, pose, cam = C[k]; draw([dict(out=str(HALL / f'C{k}-{l}.npy'), light=l, day=63, state=dict(shoes=pose, umb='dry' if pose == 'wide' else None, coat=pose != 'wide' or True), size=size, spp=110, cam=dict(p=cam['eye'], lens=cam['lens'], shift=cam['shift'], yaw=cam['yaw'], focus=1.75 if pose == 'wide' else 2.0, f=8.)) for l in L])
    for k in todo:
        name, size, pose, cam = C[k]; w = weights(63); w['kitchen'] = w['kitchen'] * 1.7; glass = .72 if pose == 'door' else 1.; T_ = (('No Further', .02, .60, .185, 0), ('Questions', .02, .405, .185, 0), ('没有问题了', .03, .245, .098, 1)); im = mixed([(f'C{k}-{l}', w[l] * (glass if l != 'kitchen' else 1.6 if pose == 'door' else 1)) for l in L], T_ if pose == 'wide' else None, 1.15, 1., 0., .5, expo=1.12, down=1., size=size, **cam)
        Image.fromarray(im if pose == 'wide' else sign(im, size, cam)).save(HERE / name, quality=94, subsampling=0); print(name)
