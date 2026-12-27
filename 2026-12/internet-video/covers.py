"""Both covers: python covers.py"""
from scenes import *
def art(v):
    def f(b, a, z):
        base(b, a, z, 2.)
        if not v:
            b.box(2300, 34, 1500, 300, 'navy', 14); b.text('Punchline First', 3050, 170, 150, 'yellow'); b.text('包袱先到', 3050, 300, 112, 'white', 'zh')
            for i, n in enumerate((2, 4, 1, 3)): packet(b, n, 3560 - 340 * i, 742 - 40 * (i == 0), .7 + i, 2.7, 1., (.8, 0), rot=-.06)
        else:
            for i, n in enumerate((2, 4, 1, 3)): packet(b, n, 3110 - 34 * (i % 2) + 60 * (i in (1, 2)) - 40, 560 + 118 * i, .7 + i, 1.55, 1., (.8, 0), rot=-.06)
    return f
def save(im, n): Image.fromarray(np.ascontiguousarray(im[..., :3])).save(HERE / n, quality=93, subsampling=0)
save(Stage().draw(art(False), 3050, 1.0, (960, 540)), 'cover.jpg')
im = Stage(3416, 1920).draw(art(True), 3050, 1.0, (960, 540)); im = im[:, 1168:2248].copy(); sf = np.dstack([im[..., :3], np.full(im.shape[:2], 255, 'u1')]).copy(); u = skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(1080, 1920, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType), sf); b = Brush(u.getCanvas()); b.box(50, 60, 980, 700, 'navy', 26); b.text('Punchline', 540, 270, 190, 'yellow'); b.text('First', 540, 470, 220, 'yellow'); b.text('包袱先到', 540, 680, 170, 'white', 'zh'); u.flushAndSubmit(); save(sf, 'cover-vertical.jpg')
