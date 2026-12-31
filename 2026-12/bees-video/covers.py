"""The four covers: python covers.py"""
import sys
import glass
from scenes import *
WANT = lambda k: k in (sys.argv[1:] or [k])     # python covers.py 4x3 3x4 draws only those
def wide(b):
    day(b, 1., sun=(1560, 220)); branch(b, 150, X0, X1 + 40); cluster(b, 480, 520, 1.42, 1., 110, crown=.0); b.pane([(1300 + 520 * cos(a), 540 + 370 * sin(a)) for a in np.linspace(0, 2 * pi, 7)[:-1]], 'straw', 14, False); b.text('The Bees', 1300, 480, 180); b.text('Hold a Meeting', 1300, 610, 142); b.text('蜜蜂开会', 1300, 740, 100, 'zh'); side(b, 1660, 215, 1.0, 1., 1); side(b, 960, 850, .9, 2., 1)
def tall(b):
    day(b, 1., sun=(820, 420)); branch(b, 900, X0, X1 + 40); cluster(b, 530, 1330, 1.55, 1., 110); b.pane([(120, 180), (960, 180), (1010, 460), (960, 760), (120, 760), (70, 460)], 'straw', 14, False); b.text('The Bees', 540, 380, 215); b.text('Hold a', 540, 520, 165) if 0 else b.text('Hold a Meeting', 540, 540, 150); b.text('蜜蜂开会', 540, 690, 120, 'zh'); side(b, 880, 860, .9, 1., 1)
def wide_4x3(b):
    day(b, 1., sun=(1130, 220)); branch(b, 150, X0, X1 + 40); cluster(b, 372, 520, 1.20, 1., 110, crown=.0); b.pane([(980 + 392 * cos(a), 540 + 330 * sin(a)) for a in np.linspace(0, 2 * pi, 7)[:-1]], 'straw', 14, False); b.text('The Bees', 980, 482, 150); b.text('Hold a Meeting', 980, 596, 108); b.text('蜜蜂开会', 980, 712, 86, 'zh'); side(b, 1240, 215, .92, 1., 1); side(b, 720, 850, .84, 2., 1)
def tall_3x4(b):
    day(b, 1., sun=(820, 320)); branch(b, 690, X0, X1 + 40); cluster(b, 530, 1015, 1.14, 1., 110); b.pane([(120, 110), (960, 110), (1010, 350), (960, 590), (120, 590), (70, 350)], 'straw', 14, False); b.text('The Bees', 540, 285, 196); b.text('Hold a Meeting', 540, 425, 142); b.text('蜜蜂开会', 540, 552, 106, 'zh'); side(b, 880, 660, .86, 1., 1)
class Tall(Stage):
    """The same window, standing on its short side."""
    def __init__(s, w=1080, h=1920):
        super().__init__(w, h); g = s.g; P = lambda f: g.program(vertex_shader=VS, fragment_shader=f.replace('vec2 P=vec2(1920.,1080.)', f'vec2 P=vec2({w}.,{h}.)')); s.p, s.po = P(FS), P(POST); s.q[s.p], s.q[s.po] = g.vertex_array(s.p, []), g.vertex_array(s.po, []); s.a = [np.zeros((h, w, 4), 'u1') for _ in '12']; s.t = [g.texture((w, h), 4) for _ in '123']
        for q in s.t: q.repeat_x = q.repeat_y = False
if __name__ == '__main__':
    if WANT('16x9'): Image.fromarray(np.ascontiguousarray(Stage().draw(wide)[..., :3])).save(HERE / 'out/cover.jpg', quality=94, subsampling=0)
    import scenes
    make = skia.Surface.MakeRasterDirect; skia.Surface.MakeRasterDirect = staticmethod(lambda info, a: make(skia.ImageInfo.Make(a.shape[1], a.shape[0], skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType), a))
    for k, name, w, h, x, y, fn in (('9x16', 'out/cover-vertical.jpg', 1080, 1920, 1020, 1800, tall), ('4x3', 'out/cover-4x3.jpg', 1440, 1080, 1380, 916, wide_4x3), ('3x4', 'out/cover-3x4.jpg', 1080, 1440, 1020, 1330, tall_3x4)):
        if not WANT(k): continue
        for m in (glass, scenes): m.X1, m.Y1 = x, y      # the edges of the glass
        X1, Y1 = x, y; Image.fromarray(np.ascontiguousarray(Tall(w, h).draw(fn)[..., :3])).save(HERE / name, quality=94, subsampling=0)
