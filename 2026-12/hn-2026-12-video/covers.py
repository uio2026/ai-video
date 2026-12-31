"""The four covers, each composed for its shape: the largest door is open, the title is printed inside it, and the key lies among the chocolates.
In the wide ones the door hangs on its left edge, in the tall ones on its upper edge. python covers.py [16x9 9x16 4x3 3x4]"""
import sys
from PIL import Image
from direct import *
D_ = 'made'; W_, H_ = size(D_)
def title(lines, zh, y0, step, s):
    def d(c, w, h, ink):
        y = y0
        for l in lines: write(c, l, w / 2, y, s, fill('#1f2f86'), 900, .5, fit=w - 1.0); y += step
        write(c, zh, w / 2, y - step * .22, s * .56, fill('#c41f2c'), 900, .5); write(c, 'Hacker News, December 2026', w / 2, y + s * .30, .62, fill('#33241e'), 600, .5)
    return d
def tray_(tall):
    L = [item('key', 5.45, 5.1, 1.42, r=.42, z=.25, col=GOLD, mat=FOIL)]; ring_ = [('horse', 2.0, 8.0, .36), ('lockL', 4.95, 8.6, .42), ('lockR', 5.85, 8.45, .42), ('bug', 9.1, 8.1, .60), ('praline', 7.35, 8.9, .92), ('praline2', 1.2, 5.5, 1.0), ('no', 1.55, 3.35, .40), ('laptop', 9.0, 2.2, .32), ('star', 9.8, 5.3, .72), ('heart', 1.2, 1.3, .72), ('praline', 3.4, 1.5, 1.0), ('owl', 5.6, 1.9, .56), ('note', 7.3, 1.5, .72), ('gear', 9.9, 3.75, .46), ('plane', 8.0, 3.75, .52), ('small', 3.5, 6.6, .9)]
    return L + [item(m, x, y, s, r=.18 * math.sin(i * 2.3), col=(DARK, MILK, WHITE, RUBY)[(i * 3) % 4] if m not in ('bug', 'owl', 'lockL', 'lockR') else {'bug': (.50, .035, .035), 'owl': MILK}.get(m, DARK)) for i, (m, x, y, s) in enumerate(ring_)]
C_ = {'16x9': ('out/cover.jpg', (1920, 1080), 0, (-.25, 4.95, 24.2, .07, .03), (['Who has', 'the key?'], 3.6, 2.35, 2.35)), '4x3': ('out/cover-4x3.jpg', (1440, 1080), 0, (-.25, 4.9, 24.6, .07, .03), (['Who has', 'the key?'], 3.6, 2.35, 2.35)),
      '3x4': ('out/cover-3x4.jpg', (1080, 1440), 2, (5.4, 9.3, 16.4, .05, -.10), (['Who has', 'the key?'], 3.5, 2.3, 2.35)), '9x16': ('out/cover-vertical.jpg', (1080, 1920), 2, (5.45, 9.6, 12.7, .05, -.09), (['Who has', 'the key?'], 3.5, 2.3, 2.35))}
if __name__ == '__main__':
    Path('out').mkdir(exist_ok=True); r, u = R_[D_], unit(D_)
    for k in sys.argv[1:] or C_:
        name, (w, h), hang, (x, y, span, ox, oy), (lines, y0, step, s) = C_[k]; hf = 2 * math.atan(math.tan(math.radians(15)) * w / h); dist = span * u / (2 * math.tan(hf / 2)); X, Y = r[0] + x * u, r[1] + y * u; hi = 1 if w * h > 2e6 else 1
        im = shoot((X + ox * dist, Y + oy * dist, dist), (X, Y, 0.), {D_: 2.80, 'breakins': .4, 'open': 0.}, D_, tray_(hang == 2), inside=sheet(D_, title(lines, '谁有钥匙？', y0, step, s), k), hinge={D_: hang}, size_=(w * 2, h * 2) if hi else (w, h), aper=14, focus=dist + 2, warm=.3, down=1., time=1.)
        Image.fromarray(im).resize((w, h), Image.LANCZOS).save(HERE / name, quality=94, subsampling=0); print(name)
