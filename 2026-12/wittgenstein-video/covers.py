"""The covers: the philosopher is in the bottle, and the fly is not. Each orientation is composed on its own."""
import math, skia
import cast, ink as I
from ink import text, line, shape, ell, fillrect, at, HERE
from cast import person, bottle, fly
from PIL import Image


def scene(bx, by, k, fx, fy, fk, trail, sun):
    shape(ell(*sun, n=26), '#f0b63a', 0, amp=0, off=False)
    fillrect(0, by - 10, 4000, 3000, '#d9b27a', raw=True); line([(-50, by - 10), (4000, by - 10)], 7, amp=.6)
    bottle(bx, by, k, front=False)
    line(trail, 7, 'accent', dash=(22, 17), amp=0)
    person(bx + 128 * k, by - 32 * k, .8 * k, 'w', f=-1, hands=((132, -330), (112, -246)), lean=.13, brow=1, look_=1, seed=3)
    bottle(bx, by, k, back=False)
    print_ = cast.shape; cast.shape = lambda *a, **q: print_(*a, **{**q, 'off': False})   # drawn this large, the misprinted colour would look like a mistake
    with at(fx, fy, 1, 0, -1): fly(0, 0, fk, -.12, on=True)
    cast.shape = print_


def make(w, h, draw, out):
    s = skia.Surface(w, h); c = s.getCanvas(); I.begin(c, 3.02, 'paper'); I.look('paper')
    c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeRadial((w * .5, h * .42), max(w, h) * .72, [I.col('#fbf2dc', 1, True), I.col('#e9d6ae', 1, True)])))
    draw()
    for y in range(0, h, 1080): c.save(); c.translate(0, y); I.grain(.8); c.restore()
    im = Image.fromarray(s.toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3].copy()); im.save(HERE / out, quality=94, subsampling=0); print(out, im.size)


def wide():
    scene(1400, 1010, 1.46, 905, 330, 3.3, [(1400, 730), (1400, 850), (1390, 985), (1250, 1030), (1050, 960), (1010, 760), (1090, 600), (1040, 440), (985, 380)], (1400, 560, 500, 500))
    for i, s in enumerate(('The Fly', 'in the', 'Bottle')): text(s, 110, 300 + i * 165, 178, 'text', al='l')
    text('瓶中之蝇', 116, 775, 104, 'accent', f='zh', al='l')
    text('Ludwig Wittgenstein', 116, 880, 56, 'text', f='ital', al='l'); text('维特根斯坦 · 1889–1951', 116, 950, 40, 'text', f='zh', al='l')


def tall():
    scene(590, 1700, 1.56, 215, 790, 3.4, [(590, 1400), (590, 1530), (580, 1675), (430, 1760), (200, 1690), (120, 1420), (190, 1180), (130, 1000), (185, 860)], (590, 1230, 470, 470))
    text('The Fly', 540, 235, 200, 'text'); text('in the Bottle', 540, 410, 172, 'text')
    text('瓶中之蝇', 540, 560, 116, 'accent', f='zh')
    text('Ludwig Wittgenstein', 540, 1822, 62, 'text', f='ital'); text('维特根斯坦 · 1889–1951', 540, 1886, 40, 'text', f='zh')


def wide_4x3():
    b = lambda *q: [(1062 + .9 * x, 1012 + .9 * y) for x, y in q]
    scene(1062, 1012, 1.31, 712, 236, 2.7, [*b((0, -280), (0, -160), (-10, -25), (-150, 20), (-350, -50), (-390, -250), (-310, -410), (-352, -570)), (772, 280)], (1062, 600, 440, 440))
    for i, s in enumerate(('The Fly', 'in the', 'Bottle')): text(s, 74, 270 + i * 142, 152, 'text', al='l')
    text('瓶中之蝇', 78, 676, 88, 'accent', f='zh', al='l'); text('Ludwig Wittgenstein', 78, 766, 47, 'text', f='ital', al='l'); text('维特根斯坦 · 1889–1951', 78, 824, 33, 'text', f='zh', al='l')
def tall_3x4():
    b = lambda *q: [(600 + .7 * x, 1262 + .7 * y) for x, y in q]
    scene(600, 1262, 1.09, 222, 620, 2.7, [*b((0, -300), (0, -170), (-10, -25), (-160, 60), (-390, -10), (-470, -280), (-400, -520), (-470, -700)), (198, 680)], (600, 935, 345, 345))
    text('The Fly', 540, 175, 164, 'text'); text('in the Bottle', 540, 318, 144, 'text'); text('瓶中之蝇', 540, 438, 96, 'accent', f='zh')
    text('Ludwig Wittgenstein', 540, 1366, 50, 'text', f='ital'); text('维特根斯坦 · 1889–1951', 540, 1416, 32, 'text', f='zh')
def make_4x3(): make(1440, 1080, wide_4x3, 'out/cover-4x3.jpg')
def make_3x4(): make(1080, 1440, tall_3x4, 'out/cover-3x4.jpg')


if __name__ == '__main__':      # python covers.py 4x3 3x4 draws only those
    import sys
    ALL = {'16x9': lambda: make(1920, 1080, wide, 'out/cover.jpg'), '9x16': lambda: make(1080, 1920, tall, 'out/cover-vertical.jpg'), '4x3': make_4x3, '3x4': make_3x4}; [ALL[k]() for k in sys.argv[1:] or ALL]
