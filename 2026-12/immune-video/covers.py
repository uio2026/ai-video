"""The covers: a finger, a tiny cut, and the department that has to deal with it. Each orientation is composed on its own."""
import skia
import scenes, cells as C, poster as P
from poster import at, fill, line, shape, text
from scenes_b import put
from PIL import Image


def finger(x, y, k, r):
    """The fingertip, pointing left, with the cut on its side."""
    with at(x, y, k, r):
        shape([(-330, -10), (-300, -96), (-200, -140), (200, -150), (900, -170), (1500, -190), (1500, 230), (900, 200), (200, 170), (-180, 150), (-296, 96)], 'flesh', shade='blush', frm=(0, -160), to=(200, 260))
        shape([(-336, -50), (-300, -106), (-180, -130), (-96, -112), (-84, -60), (-130, -22), (-250, -14)], 'sky', shade='pale')
        line([(330, -120), (360, 40)], 9, 'blush'); line([(-60, 62), (170, 34)], 26, 'brick'); line([(-44, 60), (154, 36)], 11, 'wine')
def crew(x, y, k):
    """Everyone turns up, with paperwork."""
    for f, dx, dy, z in ((lambda: C.macrophage('happy', fork=1), 0, -190, 1.25), (lambda: C.neutrophil(1, 'cross'), -330, -110, 1.1), (lambda: C.mast('wide'), 330, -110, 1.0), (lambda: C.dendritic('happy', badge=1), -590, -118, 1.0), (lambda: C.tcell('star', 'happy'), 585, -92, 1.0)): put(f, x + dx * k, y + dy * k, z * k)
def make(w, h, draw, out):
    s = skia.Surface(w, h); c = s.getCanvas(); P.begin(c, 3.0); draw()
    for x in range(0, w, 1920):
        for y in range(0, h, 1080): c.save(); c.translate(x, y); c.clipRect(skia.Rect.MakeWH(1920, 1080)); P.press(); c.restore()
    im = Image.fromarray(s.toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3].copy()); im.save(P.HERE / out, quality=94, subsampling=0); print(out, im.size)


def sky(w, h, x, y):
    P.c.drawPaint(fill('mustard')); P.c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeRadial((x, y), max(w, h) * .8, [P.col('cream', .55), P.col('amber', .75)]))); P.rays(x, y, 'coral', .20, 20, .1)
def wide():
    sky(1920, 1080, 700, 560); finger(860, 330, .92, -.04)
    P.rect(-20, 900, 1980, 220, 'brick', shade='wine', frm=(0, 900), to=(0, 1080)); crew(1240, 925, .88)
    text('A VERY', 90, 250, 210, 'navy', al='l')
    text('SMALL', 90, 460, 210, 'navy', al='l'); text('CUT', 90, 670, 210, 'brick', al='l'); text('一道小伤口', 94, 800, 100, 'navy', al='l', f='zhead')
def tall():
    sky(1080, 1920, 540, 1000); finger(420, 930, 1.0, -.05)
    P.rect(-20, 1560, 1120, 380, 'brick', shade='wine', frm=(0, 1560), to=(0, 1920)); crew(540, 1590, .71)
    text('A VERY', 540, 250, 250, 'navy'); text('SMALL CUT', 540, 480, 250, 'brick'); text('一道小伤口', 540, 620, 124, 'navy', f='zhead')


def wide_4x3():
    sky(1440, 1080, 560, 560); finger(790, 330, .84, -.04)
    P.rect(-20, 900, 1500, 220, 'brick', shade='wine', frm=(0, 900), to=(0, 1080)); crew(905, 922, .74)
    text('A VERY', 74, 240, 196, 'navy', al='l'); text('SMALL', 74, 436, 196, 'navy', al='l'); text('CUT', 74, 632, 196, 'brick', al='l'); text('一道小伤口', 78, 752, 88, 'navy', al='l', f='zhead')
def tall_3x4():
    sky(1080, 1440, 540, 780); finger(420, 735, .92, -.05)
    P.rect(-20, 1190, 1120, 280, 'brick', shade='wine', frm=(0, 1190), to=(0, 1440)); crew(540, 1218, .72)
    text('A VERY', 540, 205, 214, 'navy'); text('SMALL CUT', 540, 402, 224, 'brick'); text('一道小伤口', 540, 518, 104, 'navy', f='zhead')
def make_4x3(): make(1440, 1080, wide_4x3, 'out/cover-4x3.jpg')
def make_3x4(): make(1080, 1440, tall_3x4, 'out/cover-3x4.jpg')


if __name__ == '__main__':      # python covers.py 4x3 3x4 draws only those
    import sys
    ALL = {'16x9': lambda: make(1920, 1080, wide, 'out/cover.jpg'), '9x16': lambda: make(1080, 1920, tall, 'out/cover-vertical.jpg'), '4x3': make_4x3, '3x4': make_3x4}; [ALL[k]() for k in sys.argv[1:] or ALL]
