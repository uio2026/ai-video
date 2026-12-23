"""Both covers: python covers.py"""
from scenes import *
T = 1.3
def couple(b, xa, xb, k, y=G): fanchon(b, xb, y, k, -1, arms=((1.9, 2.6), (1.5, 2.0)), brow=-1., look=6, hd=-.05, mouth=.8); x, yy = nose(xb, y, k, -1); b.push(x + 6 * k, yy + 2, .16); sausage(b, -92 * k / 1.32, 0, 150, 22, 0, 6, k=k / 1.32); b.pop(); blaise(b, xa, y, k, 1, arms=((1.5, 1.6), (.4, .8)), mouth=.8, brow=-.7)
def wide(p):
    heads(p); b = p.at(0); lamp(b, 400, G, 1.3); p.genie = dict(spout=(596, 712), head=(540, 330), size=225, a=1., open=1.1, look=(.9, .15), hands=((300, 600), (800, 590)), smile=.35)
    b.text('The Third', 1260, 246, 205); b.text('Wish', 1096, 414, 205); b.text('第三个', 1442, 340, 90, 'crimson', 'zh'); b.text('愿望', 1396, 428, 90, 'crimson', 'zh'); couple(b, 1080, 1590, .90)
def tall(p):
    X0, X1 = 656, 1264; p.frame = 0.; p.apron = 3000.; p.L = [960., 500.]; p.reach = 760.; b = p.at(0); m = (X0 + X1) / 2
    b.text('The Third', m, 196, 142); b.text('Wish', m, 322, 158); b.text('第三个愿望', m, 398, 66, 'crimson', 'zh'); lamp(b, 858, 742, .62); p.genie = dict(spout=(951, 669), head=(960, 505), size=94, a=1., open=1.1, look=(.0, .2), hands=((805, 610), (1115, 605)), smile=.35); [star(b, m + 62 * (i - 1) + 170, 700, 22, 'red' if i == 2 else 'amber', 0. if i < 2 else 1., line=3) for i in range(3)]; couple(b, 800, 1120, .56, 1012)
    f = p.front.c; q = skia.Path(); q.addRect(skia.Rect.MakeLTRB(0, 0, W, H)); a = skia.Path(); a.addRoundRect(skia.Rect.MakeLTRB(X0 + 22, 24, X1 - 22, H - 26), 60, 60); n = 0
    for x in np.arange(X0 + 96, X1 - 90, 26.6): a.addPath(circ(x, 24, 9)); a.addPath(circ(x, H - 26, 9))
    for y in np.arange(100, H - 90, 26.6): a.addPath(circ(X0 + 22, y, 9)); a.addPath(circ(X1 - 22, y, 9))
    a = skia.Simplify(a); q = skia.Op(q, a, skia.PathOp.kDifference_PathOp); f.drawPath(q, skia.Paint(AntiAlias=True, Color=COL('3b1f10'))); f.drawPath(a, skia.Paint(AntiAlias=True, Color=COL('8a4f26'), Style=skia.Paint.kStroke_Style, StrokeWidth=5))
def save(im, n): Image.fromarray(np.ascontiguousarray(im[..., :3])).save(HERE / n, quality=94, subsampling=0)
if __name__ == '__main__': save(Stage().draw(wide, T), 'cover.jpg'); K = 16 / 9; save(Stage(3414, 1920, K).draw(tall, T)[:, 1167:2247], 'cover-vertical.jpg')
