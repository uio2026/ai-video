"""The four covers, each composed for its shape: the network at the end of the film, on the land round Tokyo, with the title on its paper label. python covers.py [16x9 9x16 4x3 3x4]"""
import sys
from PIL import Image
from look import *
import look
from scenes import cam
def label(im, box, big, small, lines, zh, turn=-2.5):
    """The paper label, lying on the picture: box is its middle and size; big and small are the heights of the letters."""
    h, w = im.shape[:2]; a = np.zeros((h, w, 4), 'u1'); a[..., :3] = im; a[..., 3] = 255; s = skia.Surface(a, colorType=skia.kRGBA_8888_ColorType); c = s.getCanvas(); x, y, bw, bh = box; c.save(); c.translate(x, y); c.rotate(turn); R = skia.Rect.MakeXYWH(-bw / 2, -bh / 2, bw, bh); d = skia.Paint(AntiAlias=True, Color=skia.Color(18, 9, 24, 170)); d.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 14)); c.save(); c.translate(14, 16); c.drawRect(R, d); c.restore(); c.drawRect(R, skia.Paint(AntiAlias=True, Color=skia.Color(226, 218, 203)))
    f, g = font('Figtree', big / .70, wght=760), font('NotoSansSC', small / .86, wght=700); ink = skia.Paint(AntiAlias=True, Color=skia.Color(44, 32, 52)); step = big * 1.46; down = small * 1.75; top = -(big + step * (len(lines) - 1) + down) / 2 + big
    for i, l in enumerate(lines): c.drawString(l, -f.measureText(l) / 2, top + i * step, f, ink)
    c.drawString(zh, -g.measureText(zh) / 2, top + step * (len(lines) - 1) + down, g, ink); c.restore(); return a[..., :3].copy()
A = TOKYO
C = {'16x9': ('out/cover.jpg', (1920, 1080), cam(37.6, .6, 21.5, 34, -8), dict(box=(480, 700, 790, 470), big=112, small=84, lines=('It Has', 'No Idea'), zh='它什么都不知道')),
     '4x3': ('out/cover-4x3.jpg', (1440, 1080), cam(38.4, .2, 24.5, 34, -6), dict(box=(400, 790, 690, 450), big=98, small=74, lines=('It Has', 'No Idea'), zh='它什么都不知道')),
     '3x4': ('out/cover-3x4.jpg', (1080, 1440), cam(40.2, -2.4, 32, 25, 0), dict(box=(540, 1150, 840, 500), big=112, small=84, lines=('It Has', 'No Idea'), zh='它什么都不知道')),
     '9x16': ('out/cover-vertical.jpg', (1080, 1920), cam(40.4, -2.9, 41, 24, 0), dict(box=(540, 1500, 880, 540), big=122, small=90, lines=('It Has', 'No Idea'), zh='它什么都不知道'))}
if __name__ == '__main__':
    t = timeline()['by']['not'].start + timeline()['by']['not'].c(2, 1); look.print_.cache_clear()
    for k in sys.argv[1:] or C: n, size, v, l = C[k]; Image.fromarray(label(shoot(t, **v, size=size, aper=3), **l)).save(HERE / n, quality=94, subsampling=0); print(n)
