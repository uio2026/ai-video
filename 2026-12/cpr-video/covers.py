"""The four covers, each composed for its shape: the ribbon flies down the room, the hands press, and the title stands on the wall. python covers.py [16x9 9x16 4x3 3x4]"""
import sys
from PIL import Image
from look import *
from scenes import hands, title, wall
WHEN = cues()['enough'] - 1.6                                                    # a moment at which the ribbon flies well
def flat(im, lines):
    h, w = im.shape[:2]; a = np.zeros((h, w, 4), 'u1'); c = skia.Surface(a, colorType=skia.kRGBA_8888_ColorType).getCanvas()
    for tx, f, x, y, col in lines: text(c, tx, x, y, f, col)
    m = a[..., 3:].astype('f4') / 255; im[:] = np.clip(im * (1 - m) + a[..., :3] * m, 0, 255).astype('u1'); return im
def big(x, y, width, zh):
    """Three lines as wide as the space there is; y is the first baseline, zh the size of the Chinese beside the first line."""
    s = 200 * width / latin(200, 800).measureText('Somebody'); return [(t, latin(s, 800), x, y + s * .86 * i, INK) for i, t in enumerate(('Until', 'Somebody', 'Comes'))] + [('直到有人来', chinese(zh, 700), x + width - chinese(zh, 700).measureText('直到有人来'), y - s * .02, (200, 26, 40))]
C = {'16x9': ('out/cover.jpg', (1920, 1080), Cam((-212, -238, 136), (74, 300, 62), 40, focus=420, aper=3.), big(930, 236, 890, 84)),
     '4x3': ('out/cover-4x3.jpg', (1440, 1080), Cam((-212, -240, 140), (56, 330, 84), 44, focus=420, aper=3.), big(690, 196, 670, 62)),
     '3x4': ('out/cover-3x4.jpg', (1080, 1440), Cam((-156, -244, 152), (10, 330, 124), 55, focus=420, aper=3.), big(80, 236, 920, 86)),
     '9x16': ('out/cover-vertical.jpg', (1080, 1920), Cam((-146, -240, 160), (8, 330, 134), 64, focus=420, aper=3.), big(80, 350, 920, 86))}
if __name__ == '__main__':
    (HERE / 'out').mkdir(exist_ok=True)
    for k in sys.argv[1:] or C: name, size, cam, L = C[k]; d = 4.4; im = shoot(cam, hands(WHEN, d), WHEN, press=d, size=size, seed=1.); Image.fromarray(flat(im, L)).save(HERE / name, quality=94, subsampling=0); print(name)
