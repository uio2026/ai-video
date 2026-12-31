"""The four covers: python covers.py"""
import sys
from scenes import *
WANT = lambda k: k in (sys.argv[1:] or [k])     # python covers.py 4x3 3x4 draws only those
def wide(b):
    sheet(b, 'red'); star(b, 960, 470, 1400, 'yellow', 26, .05); [cloud(b, x, y, k, c, d) for x, y, k, c, d in ((260, 170, 1.2, None, 1), (1680, 170, 1.1, 'blue', -1), (200, 900, 1.5, 'blue', 1), (1740, 910, 1.5, None, -1))]
    b.rect(330, 74, 1260, 426, None, 8, 26); b.rect(352, 96, 1216, 382, 'red', 5, 18); [b.text(c, 528 + 288 * i, 318, 244, 'zh', col='paper') for i, c in enumerate('到了没有')]; b.text('Are We There Yet?', 960, 438, 112, 'en', col='paper'); ground(b, 900); party(b, 940, 896, 1.0, .72, .6, 1.25, dict(p=.9), look=dict(m=(6, -2), p=(-6, -2)))
def tall(b):
    """The vertical print is drawn on its side of the press: 1080 wide and 1920 high, scaled to the block."""
    sheet(b, 'yellow'); star(b, 540, 1000, 1700, None, 22, .1); [cloud(b, x, y, k, c, d) for x, y, k, c, d in ((190, 1010, 1.0, 'blue', 1), (900, 960, 1.0, 'pink', -1))]
    b.rect(70, 90, 940, 740, None, 8, 26); b.rect(92, 112, 896, 696, 'red', 5, 18); [b.text(c, 330 + 420 * (i % 2), 370 + 300 * (i // 2), 290, 'zh', col='paper') for i, c in enumerate('到了没有')]; b.text('Are We There Yet?', 540, 780, 100, 'en', col='paper')
    b.shape([(-60, 1770), (400, 1750), (800, 1774), (1200, 1756), (1200, 2000), (-60, 2000)], 'green', 6); pig(b, 800, 1800, 1.75, 1., None, talk=.9, look=(-7, -2)); tang(b, 300, 1800, 1.6, 1., None, look=(6, 0), smile=-.3, sweat=1, staff=True)
def wide_4x3(b):
    sheet(b, 'red'); star(b, 720, 470, 1200, 'yellow', 26, .05); [cloud(b, x, y, k, c, d) for x, y, k, c, d in ((190, 560, 1.0, None, 1), (1270, 560, 1.0, 'blue', -1))]
    b.rect(120, 84, 1200, 400, None, 8, 26); b.rect(142, 106, 1156, 356, 'red', 5, 18); [b.text(c, 318 + 268 * i, 314, 226, 'zh', col='paper') for i, c in enumerate('到了没有')]; b.text('Are We There Yet?', 720, 424, 104, 'en', col='paper')
    b.shape([(-60, 930), (400, 914), (900, 936), (1500, 918), (1500, 1200), (-60, 1200)], 'green', 6); party(b, 710, 922, 1.0, .72, .6, .92, dict(p=.9), look=dict(m=(6, -2), p=(-6, -2)))
def tall_3x4(b):
    sheet(b, 'yellow'); star(b, 540, 780, 1500, None, 22, .1); [cloud(b, x, y, k, c, d) for x, y, k, c, d in ((190, 640, .9, 'blue', 1), (900, 600, .9, 'pink', -1))]
    b.rect(76, 84, 928, 392, None, 8, 26); b.rect(98, 106, 884, 348, 'red', 5, 18); [b.text(c, 540 + 212 * (i - 1.5), 294, 194, 'zh', col='paper') for i, c in enumerate('到了没有')]; b.text('Are We There Yet?', 540, 412, 98, 'en', col='paper')
    b.shape([(-60, 1300), (400, 1282), (800, 1304), (1200, 1288), (1200, 1500), (-60, 1500)], 'green', 6); pig(b, 790, 1332, 1.55, 1., None, talk=.9, look=(-7, -2)); tang(b, 310, 1332, 1.42, 1., None, look=(6, 0), smile=-.3, sweat=1, staff=True)
class Tall(Stage):
    size = 1080, 1920
    def draw(s, fn):
        import types; w, h = s.size
        s.a = [np.zeros((h, w, 4), 'u1') for _ in '12']; S_ = [skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(w, h, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType), a) for a in s.a]; b = Block(S_[0].getCanvas(), S_[1].getCanvas())
        for q in (b.c, b.k): q.save(); q.clipRect(skia.Rect.MakeLTRB(44, 40, w - 44, h - 40))
        fn(b); b.c.restore(); b.k.restore(); b.k.drawRect(skia.Rect.MakeLTRB(44, 40, w - 44, h - 40), b._pen(7)); b.k.drawRect(skia.Rect.MakeLTRB(33, 29, w - 33, h - 29), b._pen(2.5)); [q.flushAndSubmit() for q in S_]; del b, S_
        s.p = s.g.program(vertex_shader=VS, fragment_shader=FS.replace('uv.x*1920.,(1.-uv.y)*1080.', f'uv.x*{w}.,(1.-uv.y)*{h}.').replace('P=vec2(1920.,1080.)', f'P=vec2({w}.,{h}.)')); s.va = s.g.vertex_array(s.p, []); s.t = [s.g.texture((w, h), 4, a.tobytes()) for a in s.a]; [t.use(i) for i, t in enumerate(s.t)]
        for k, x in dict(col=0, key=1, fade=1., seed=4., frame=0., res=(float(w), float(h))).items():
            if k in s.p: s.p[k].value = x
        s.p['pal'].write((np.array([RGB[i] for i in INKS]) / 255).astype('f4').tobytes()); s.p['off'].write((np.random.default_rng(3).uniform(-1, 1, (5, 2)) * 3.6).astype('f4').tobytes()); s.p['on_'].write(np.ones(5, 'f4').tobytes()); s.f.use(); s.va.render(vertices=3); return np.frombuffer(s.o.read(), 'u1').reshape(h, w, 4)[::-1].copy()
def press(w, h, fn, name): Tall.size = w, h; Image.fromarray(Tall(w, h).draw(fn)[..., :3]).save(HERE / name, quality=94, subsampling=0)
if __name__ == '__main__':
    if WANT('4x3'): press(1440, 1080, wide_4x3, 'out/cover-4x3.jpg')
    if WANT('3x4'): press(1080, 1440, tall_3x4, 'out/cover-3x4.jpg')
    if not WANT('16x9') and not WANT('9x16'): sys.exit()
    Tall.size = 1080, 1920; im = Stage().draw(lambda b: wide(b), 0, 1., 4)[..., :3]; m = im[29:934, 33:1888]; Image.fromarray(np.ascontiguousarray(m)).resize((1856, 1016), Image.LANCZOS).save(HERE / 'build/_w.png'); big = np.asarray(Image.open(HERE / 'build/_w.png')); im = im.copy(); y0, x0 = 32, 32; im[:] = np.asarray(Image.fromarray(im[938:1060, 300:1620]).resize((1920, 1080), Image.LANCZOS)); im[y0:y0 + 1016, x0:x0 + 1856] = big; Image.fromarray(im).save(HERE / 'out/cover.jpg', quality=94, subsampling=0); Image.fromarray(Tall(1080, 1920).draw(tall)[..., :3]).save(HERE / 'out/cover-vertical.jpg', quality=94, subsampling=0)
