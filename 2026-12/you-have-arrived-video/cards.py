"""Title, and the credits, printed on a receipt."""
import numpy as np, skia
from sets import font, ck, pen, text, card
from acting import ease, back, on2, lin
from script import TITLE, CREDIT
W, H = 1920, 1080


def title(t, d):
    q = on2(t); s = skia.Surface(W, H); c = s.getCanvas(); c.clear(ck('#ee6a4c')); u = back(t, 0, .28, 1.0); c.save(); c.translate(960, 505); c.rotate(q * 3); [c.drawPath(_ray(i), pen('#e65f42')) for i in range(18)]; c.restore()
    c.save(); c.translate(960, 480); c.scale(u, u); c.rotate(-3); f = font('Righteous.ttf', 214)
    for dx, h in ((12, '#5b2a3e'), (0, '#fff3df')): text(c, 'YOU HAVE', dx, -70 + dx, f, h, .5); text(c, 'ARRIVED', dx, 150 + dx, f, h, .5)
    c.restore(); v = ease(t, .45, .8); z = font('ZCOOLKuaiLe.ttf', 118); text(c, TITLE[1], 960, 860 + 30 * (1 - v), z, '#ffd98a', .5) if v > .05 else None
    im = s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3].astype('f4'); r = np.random.default_rng(3); im += r.normal(0, 3.5, (H, W, 1)); return np.clip(im, 0, 255).astype('u1')


def _ray(i): p = skia.Path(); p.moveTo(0, 0); a, b = i * 2 * np.pi / 18, (i + .5) * 2 * np.pi / 18; p.lineTo(1500 * np.cos(a), 1500 * np.sin(a)); p.lineTo(1500 * np.cos(b), 1500 * np.sin(b)); p.close(); return p


LINES = [('ELSEWHERE', 74, 'R', .5), ('Be there already.', 34, 'S', .5), ('- - - - - - - - - - - - - - - - - - - -', 30, 'S', .5), (('1 x BIRTHDAY, NINTH', 'ON TIME'), 34, 'S', 0), (('1 x SEASIDE, TWO WEEKS', '31 YRS LATE'), 34, 'S', 0), (('2 x OTIS', 'BOTH KEPT'), 34, 'S', 0),
         (('1 x CAKE', 'WAS TALLER'), 34, 'S', 0), (('COMPLAINTS', '1'), 34, 'S', 0), ('- - - - - - - - - - - - - - - - - - - -', 30, 'S', .5), ('This video was created by', 38, 'S', .5), ('Uio and Claude Code.', 44, 'S', .5), ('Thanks for watching!', 38, 'S', .5), ('本片由 Uio 与 Claude Code 制作。感谢观看！', 29, 'Z', .5), ('- - - - - - - - - - - - - - - - - - - -', 30, 'S', .5), ('PLEASE KEEP THE RECEIPT', 42, 'R', .5), ('请保留存根', 38, 'K', .5)]
TICKS = [.9 + .52 * i for i in range(len(LINES))]          # when each line is printed; the sound uses them too
_paper = None


def _roll():
    """The whole receipt, once."""
    global _paper
    if _paper is None:
        w = 900; F = dict(R='Righteous.ttf', S='SpecialElite.ttf', Z='NotoSansSC.ttf', K='ZCOOLKuaiLe.ttf'); y = 26; pos = []; s = skia.Surface(w, 1400); c = s.getCanvas(); c.clear(ck('#fffaf0'))
        for q, z, f, a in LINES:
            y += int(z * 1.40); Fo = font(F[f], z, 500 if f == 'Z' else None)
            if isinstance(q, tuple): text(c, q[0], 70, y, Fo, '#1d2340'); text(c, q[1], w - 70, y, Fo, '#1d2340', 1.)
            else: text(c, q, w / 2, y, Fo, '#ee6a4c' if f == 'R' else '#1d2340', .5)
            pos.append(y + int(z * .55))
        pos[-1] += 34          # a little clean paper after the last line
        _paper = s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3], pos
    return _paper


def credits(t, d):
    """The receipt comes out of the machine, a line at a time."""
    P, pos = _roll(); n = sum(t >= x for x in TICKS); h = 30.
    if n: h = (pos[n - 2] if n > 1 else 30) + ((pos[n - 1]) - (pos[n - 2] if n > 1 else 30)) * ease(on2(t, 24), TICKS[n - 1], TICKS[n - 1] + .20)
    h = int(h); s = skia.Surface(W, H); c = s.getCanvas(); c.clear(ck('#0c0a16')); slot = 905; top = slot - h; q = skia.Path(); x0, x1 = 510, 1410; q.moveTo(x0, slot); q.lineTo(x0, top)
    for i in range(30): q.lineTo(x0 + 30 * i + 15, top - 14); q.lineTo(x0 + 30 * i + 30, top)
    q.lineTo(x1, slot); q.close(); c.drawPath(q, pen('#fffaf0')); 
    im = skia.Image.fromarray(np.dstack([P, np.full(P.shape[:2], 255, 'u1')]).copy(), colorType=skia.kRGBA_8888_ColorType); c.save(); c.clipRect(skia.Rect(x0, top, x1, slot)); c.drawImage(im, x0, top); c.restore(); c.drawRect(skia.Rect(x0, slot - 46, x1, slot), skia.Paint(Shader=skia.GradientShader.MakeLinear([skia.Point(0, slot - 46), skia.Point(0, slot)], [0x00000000, 0x55000000])))
    c.drawRoundRect(skia.Rect(410, slot - 8, 1510, slot + 130), 26, 26, pen('#5b3a6e')); c.drawRoundRect(skia.Rect(410, slot - 8, 1510, slot + 130), 26, 26, pen('#120f1c', 255, 6)); c.drawRoundRect(skia.Rect(480, slot - 4, 1440, slot + 14), 8, 8, pen('#120f1c')); text(c, 'ELSEWHERE', 960, slot + 92, font('Righteous.ttf', 58), '#f2c14e', .5); c.drawCircle(1452, slot + 72, 13, pen('#7fe0c0' if n and t - TICKS[n - 1] < .25 else '#3f6f66'))
    im = s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3].astype('f4'); r = np.random.default_rng(3); im = im * (1 + r.normal(0, .012, (H, W, 1))); k = ease(t, 0, .5) * (1 - ease(t, d - .35, d)); return np.clip(im * k, 0, 255).astype('u1')


CARD = dict(title=title, credits=credits)
