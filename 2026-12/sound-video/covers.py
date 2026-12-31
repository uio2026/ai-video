"""python covers.py [16x9 9x16 4x3 3x4]: the four covers. The dog, half in mono and half in stereo; each shape has its own layout."""
import sys
from PIL import Image
from kit import *
GREY = dict(coat='7f7b75', dark='4c4945', pale='e2ded5', nose='1f1d1b', eye='1f1d1b', tongue='8d8882', flat=0)
#        file                  size          dog (x, y, scale)   title: lines, left edge, baseline, size, line height   Chinese (x, y, size)   foot
SHAPES = {'16x9': ('out/cover.jpg', (1920, 1080), (1330, 500, 1.36), ('Testing,', 'One,', 'Two'), 96, 330, 236, 226, (104, 910, 96), (104, 996)),
          '9x16': ('out/cover-vertical.jpg', (1080, 1920), (540, 1090, 1.62), ('Testing,', 'One, Two'), 74, 270, 198, 200, (80, 590, 92), (540, 1850)),
          '4x3': ('out/cover-4x3.jpg', (1440, 1080), (1010, 480, 1.22), ('Testing,', 'One,', 'Two'), 64, 300, 176, 172, (70, 768, 74), (70, 1010)),
          '3x4': ('out/cover-3x4.jpg', (1080, 1440), (540, 800, 1.26), ('Testing,', 'One, Two'), 66, 220, 200, 188, (72, 492, 82), (540, 1398))}
def rings(c, x, y, cols, r1, gap=74, w=30, a=1.):
    for i in range(int(r1 / gap)): ring(c, x, y, 300 + gap * i, cols[i % len(cols)], w, a)
def cover(k):
    f, (w, h), (dx, dy, z), lines, tx, ty, size, lh, (hx, hy, hs), (fx, fy) = SHAPES[k]; a = np.zeros((h, w, 4), 'u1'); s = skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(w, h, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType), a); c = s.getCanvas(); L, R = SL['mono'], SL['two']; wide = w > h; y0 = dy + 100 * z
    F = JOST(size, 800); X = tx + max(width(q, F, -4) for q in lines) + 40; Y = hy + 60
    for S, x0, x1, coat in ((L, 0, dx, GREY), (R, dx, w, None)):
        c.save(); c.clipRect(skia.Rect.MakeLTRB(x0, 0, x1, h)); c.clear(hexc(S['bg'])); rings(c, dx, y0, (S['a'], S['b']) if S is R else (S['b'],), max(w, h) * 1.3, 74 * z, 30 * z, 1. if S is R else .55)
        # the title stands on a plain field, so that the rings don't run through it
        g = fill(S['bg']); g.setShader(skia.GradientShader.MakeLinear([skia.Point(X, 0), skia.Point(X + 120, 0)] if wide else [skia.Point(0, Y), skia.Point(0, Y + 110)], [hexc(S['bg']), hexc(S['bg'], 0)])); c.drawRect(skia.Rect.MakeLTRB(0, 0, X + 120, h) if wide else skia.Rect.MakeLTRB(0, 0, w, Y + 110), g) if not wide or S is L else None
        disc(c, dx, y0, 285 * z, S['c']); dog(c, dx, dy, z, (0., 1.08), 0, (0, 0), coat=coat); c.restore()
    c.drawLine(dx, 0, dx, h, line('ffffff', 5, .9, skia.Paint.kButt_Cap))
    for i, q in enumerate(lines): text(c, q, tx, ty + i * lh, F, L['ink'], 0, -4)
    text(c, '试音，一、二', hx, hy, HAN(hs, 800), L['ink'], 0, 8)
    if wide: text(c, 'A history of sound, on two sides', fx, fy, SANS(40 if w > 1500 else 31, 650), L['ink'], 0, .4)
    z_, y_ = dict([('16x9', (1.5, 70)), ('9x16', (1.7, h - 82)), ('4x3', (1.4, h - 62)), ('3x4', (1.3, h - 52))])[k]
    for q, x, S in (('MONO', dx - (40 if wide else 90), L), ('STEREO', w - 50, R)):
        if q == 'STEREO' or k != '4x3': badge(c, x, y_, q, S['ink'], S['bg'], 1, z_)
    s.flushAndSubmit(); Image.fromarray(finish(a)).save(HERE / f, quality=93, subsampling=0); print(f, w, h)
if __name__ == '__main__': [cover(k) for k in (sys.argv[1:] or SHAPES)]
