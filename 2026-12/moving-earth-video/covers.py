"""The four covers: python covers.py"""
import sys
from scenes import *
WANT = lambda k: k in (sys.argv[1:] or [k])     # python covers.py 4x3 3x4 draws only those
def art(v, new=False):
    b = Board('deep', 3)
    if new and v: return peak(b)
    if not v:
        for sd, c in ((-1, 'india'), (1, 'green')): y = np.linspace(-20, 740, 40); e = 640 + sd * (44 + 7 * np.sin(y * .03 + sd)); b.poly(np.r_[np.c_[e, y], [[640 + sd * 800, 740], [640 + sd * 800, -20]]], c, r=26, h=26, boil=0)
        for j, (c, w) in enumerate((('cream', 19), ('india', 15), ('cream', 17), ('green', 14), ('ochre', 18))): y = np.linspace(-20, 740, 40); b.coil(np.c_[640 + (j - 2) * 27 + 9 * np.sin(y * .02 + j * 1.7), y], w, c, h=40 - 6 * abs(j - 2), base=10, boil=0)
        if new: b.text('The Slowest', 640, 262, 132, 'cream', 'big', r=10, h=20, base=40); b.text('Crash', 640, 428, 178, 'cream', 'big', r=11, h=22, base=40); b.text('最慢的车祸', 640, 574, 100, 'yellow', 'zhbig', r=8, h=15, base=40, gap=16); return b
        b.text('The Slowest', 640, 270, 168, 'cream', 'big', r=11, h=22, base=40); b.text('Crash', 640, 440, 190, 'cream', 'big', r=11, h=22, base=40); b.text('最慢的车祸', 640, 590, 108, 'yellow', 'zhbig', r=9, h=16, base=40, gap=18)
    else:      # drawn on its side of the board: 405 x 720 of it is shown
        x = np.linspace(400, 880, 60); f = 1.
        b.box(380, 520, 520, 260, 'rust', r=20, h=8, boil=0); up = lambda k: 175 * np.exp(-((x - 640) / 74) ** 2) * k + 9 * np.sin(x * .16) * np.exp(-((x - 640) / 90) ** 2)
        for off, k, c, bs in ((0, 1., 'cream', 0), (24, .86, 'india', 6), (52, .70, 'ochre', 12), (92, .5, 'green', 18), (140, .3, 'brown', 24)): b.poly(np.r_[np.c_[x, 520 + off - up(k)], [[880, 800], [400, 800]]], c, r=11, h=16, base=bs, boil=0)
        [shell(b, x_, y_, .9, r_, 'white', base=16) for x_, y_, r_ in ((640, 362, .2), (607, 425, -.7), (674, 436, .8))]
        b.text('The', 640, 74, 62, 'cream', 'big', r=6, h=13, base=6); b.text('Slowest', 640, 158, 88, 'cream', 'big', r=8, h=16, base=6); b.text('Crash', 640, 244, 92, 'cream', 'big', r=8, h=16, base=6); b.text('最慢的车祸', 640, 306, 48, 'yellow', 'zhbig', r=5, h=11, base=6, gap=6)
    return b
def peak(b):      # 540 x 720 of the board is shown
    x = np.linspace(330, 950, 70); b.box(330, 560, 620, 230, 'rust', r=20, h=8, boil=0); up = lambda k: 158 * np.exp(-((x - 640) / 92) ** 2) * k + 9 * np.sin(x * .16) * np.exp(-((x - 640) / 110) ** 2)
    for off, k, c, bs in ((0, 1., 'cream', 0), (22, .86, 'india', 6), (48, .70, 'ochre', 12), (84, .5, 'green', 18), (126, .3, 'brown', 24)): b.poly(np.r_[np.c_[x, 556 + off - up(k)], [[950, 800], [330, 800]]], c, r=11, h=16, base=bs, boil=0)
    [shell(b, x_, y_, .9, r_, 'white', base=16) for x_, y_, r_ in ((640, 415, .2), (602, 474, -.7), (680, 484, .8))]
    b.text('The', 640, 98, 68, 'cream', 'big', r=7, h=14, base=6); b.text('Slowest', 640, 178, 108, 'cream', 'big', r=9, h=17, base=6); b.text('Crash', 640, 280, 112, 'cream', 'big', r=9, h=17, base=6); b.text('最慢的车祸', 640, 356, 58, 'yellow', 'zhbig', r=6, h=12, base=6, gap=8); return b
for k, name, w, h, v in (('4x3', 'out/cover-4x3.jpg', 1440, 1080, False), ('3x4', 'out/cover-3x4.jpg', 1080, 1440, True)):
    if WANT(k): full = h * 16 // 9; im = Stage(full, h, 12).draw(dict(board=art(v, True), view=(640, 369, 1.035) if v else (640, 360, 1.0), key=(160, -260, 560)))[..., :3]; Image.fromarray(np.ascontiguousarray(im[:, (full - w) // 2:(full + w) // 2])).save(HERE / name, quality=93, subsampling=0)
for k, name, w, h, v in (('16x9', 'out/cover.jpg', 1920, 1080, False), ('9x16', 'out/cover-vertical.jpg', 1080, 1920, True)):
    if not WANT(k): continue
    s = Stage(3416 if v else w, h, 12); im = s.draw(dict(board=art(v), view=(640, 372 if v else 360, 1.05 if v else 1.0), key=(160, -260, 560)))[..., :3]; im = im[:, (3416 - 1080) // 2:(3416 + 1080) // 2] if v else im; Image.fromarray(np.ascontiguousarray(im)).save(HERE / name, quality=93, subsampling=0)
