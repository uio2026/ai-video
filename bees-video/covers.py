"""Both covers. python covers.py"""
import glass
from scenes import *
def wide(b):
    day(b, 1., sun=(1560, 220)); branch(b, 150, X0, X1 + 40); cluster(b, 480, 520, 1.42, 1., 110, crown=.0); b.pane([(1300 + 520 * cos(a), 540 + 370 * sin(a)) for a in np.linspace(0, 2 * pi, 7)[:-1]], 'straw', 14, False); b.text('The Bees', 1300, 480, 180); b.text('Hold a Meeting', 1300, 610, 142); b.text('蜜蜂开会', 1300, 740, 100, 'zh'); side(b, 1660, 215, 1.0, 1., 1); side(b, 960, 850, .9, 2., 1)
def tall(b):
    day(b, 1., sun=(820, 420)); branch(b, 900, X0, X1 + 40); cluster(b, 530, 1330, 1.55, 1., 110); b.pane([(120, 180), (960, 180), (1010, 460), (960, 760), (120, 760), (70, 460)], 'straw', 14, False); b.text('The Bees', 540, 380, 215); b.text('Hold a', 540, 520, 165) if 0 else b.text('Hold a Meeting', 540, 540, 150); b.text('蜜蜂开会', 540, 690, 120, 'zh'); side(b, 880, 860, .9, 1., 1)
class Tall(Stage):
    """The same window, standing on its short side."""
    def __init__(s):
        super().__init__(1080, 1920); g = s.g; P = lambda f: g.program(vertex_shader=VS, fragment_shader=f.replace('vec2 P=vec2(1920.,1080.)', 'vec2 P=vec2(1080.,1920.)')); s.p, s.po = P(FS), P(POST); s.q[s.p], s.q[s.po] = g.vertex_array(s.p, []), g.vertex_array(s.po, []); s.a = [np.zeros((1920, 1080, 4), 'u1') for _ in '12']; s.t = [g.texture((1080, 1920), 4) for _ in '123']
        for q in s.t: q.repeat_x = q.repeat_y = False
if __name__ == '__main__':
    Image.fromarray(np.ascontiguousarray(Stage().draw(wide)[..., :3])).save(HERE / 'cover.jpg', quality=94, subsampling=0)
    import scenes
    for m in (glass, scenes): m.X1, m.Y1 = 1020, 1800
    X1, Y1 = 1020, 1800; make = skia.Surface.MakeRasterDirect; skia.Surface.MakeRasterDirect = staticmethod(lambda info, a: make(skia.ImageInfo.Make(a.shape[1], a.shape[0], skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType), a)); Image.fromarray(np.ascontiguousarray(Tall().draw(tall)[..., :3])).save(HERE / 'cover-vertical.jpg', quality=94, subsampling=0)
