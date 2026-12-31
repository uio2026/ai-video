"""The four covers: python covers.py"""
import sys
from scenes import *
WANT = lambda k: k in (sys.argv[1:] or [k])     # python covers.py 4x3 3x4 draws only those
def art(v):
    def f(b, a, z):
        base(b, a, z, 2.)
        if v == '4x3':
            b.box(2392, 34, 1316, 310, 'navy', 14); b.text('Punchline First', 3050, 176, 158, 'yellow'); b.text('包袱先到', 3050, 310, 116, 'white', 'zh')
            for i, n in enumerate((2, 4, 1, 3)): packet(b, n, 3528 - 322 * i, 742 - 40 * (i == 0), .7 + i, 2.55, 1., (.8, 0), rot=-.06)
        elif v == '3x4':
            for i, n in enumerate((2, 4, 1, 3)): packet(b, n, 3215 - 330 * (i % 2) + 14 * (i > 1), 610 + 262 * (i // 2) + 22 * (i % 2), .7 + i, 2.25, 1., (.8, 0), rot=-.06)
        elif not v:
            b.box(2300, 34, 1500, 300, 'navy', 14); b.text('Punchline First', 3050, 170, 150, 'yellow'); b.text('包袱先到', 3050, 300, 112, 'white', 'zh')
            for i, n in enumerate((2, 4, 1, 3)): packet(b, n, 3560 - 340 * i, 742 - 40 * (i == 0), .7 + i, 2.7, 1., (.8, 0), rot=-.06)
        else:
            for i, n in enumerate((2, 4, 1, 3)): packet(b, n, 3110 - 34 * (i % 2) + 60 * (i in (1, 2)) - 40, 560 + 118 * i, .7 + i, 1.55, 1., (.8, 0), rot=-.06)
    return f
def save(im, n): Image.fromarray(np.ascontiguousarray(im[..., :3])).save(HERE / n, quality=93, subsampling=0)
def sign(im, y, words):
    """The title on a board, laid over the picture."""
    h, w = im.shape[:2]; sf = np.dstack([im[..., :3], np.full((h, w), 255, 'u1')]).copy(); u = skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(w, h, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType), sf); b = Brush(u.getCanvas()); b.box(50, 45, w - 100, y, 'navy', 26); [b.text(*q) for q in words]; u.flushAndSubmit(); return sf
if WANT('4x3'): save(Stage().draw(art('4x3'), 3050, 1.0, (960, 540))[:, 240:1680], 'out/cover-4x3.jpg')
if WANT('3x4'): save(sign(Stage(2560, 1440).draw(art('3x4'), 3050, 1.0, (960, 540))[:, 740:1820], 556, [('Punchline', 540, 222, 186, 'yellow'), ('First', 540, 400, 200, 'yellow'), ('包袱先到', 540, 562, 142, 'white', 'zh')]), 'out/cover-3x4.jpg')
if WANT('16x9'): save(Stage().draw(art(False), 3050, 1.0, (960, 540)), 'out/cover.jpg')
if not WANT('9x16'): sys.exit()
im = Stage(3416, 1920).draw(art(True), 3050, 1.0, (960, 540)); im = im[:, 1168:2248].copy(); sf = np.dstack([im[..., :3], np.full(im.shape[:2], 255, 'u1')]).copy(); u = skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(1080, 1920, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType), sf); b = Brush(u.getCanvas()); b.box(50, 60, 980, 700, 'navy', 26); b.text('Punchline', 540, 270, 190, 'yellow'); b.text('First', 540, 470, 220, 'yellow'); b.text('包袱先到', 540, 680, 170, 'white', 'zh'); u.flushAndSubmit(); save(sf, 'out/cover-vertical.jpg')
