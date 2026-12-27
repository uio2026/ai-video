"""Type and drawings: captions, notes, big numbers, and the few diagrams. Drawn with Skia, handed over as arrays."""
import math, sys
from functools import lru_cache
from pathlib import Path
import numpy as np, skia
sys.path.insert(0, str(Path(__file__).parent / 'toys'))
from print import P, R, col, fill, font, line, poly, shade, text
W, H = 1920, 1080; CREAM, GOLD, DARK, RED = '#f6ecd2', '#e8c468', '#17191b', '#b8322a'
def han(s): return any('\u3000' <= c <= '\u9fff' or c in '“”‘’，。' and False for c in s) or any('\u4e00' <= c <= '\u9fff' for c in s)
def ease(x): x = min(1., max(0., x)); return x * x * x * (x * (6 * x - 15) + 10)
def surf(w=W, h=H): return skia.Surface.MakeRasterN32Premul(w, h)
def arr(s): return np.array(s.makeImageSnapshot().toarray(colorType=skia.kBGRA_8888_ColorType, alphaType=skia.kPremul_AlphaType))
def fit(s, f, lim): m = f.measureText(s); return f if m <= lim else skia.Font(f.getTypeface(), f.getSize() * lim / m)


@lru_cache(64)
def caption(en, zh):
    """English over Chinese, premultiplied BGRA, 190 rows high."""
    s = surf(W, 190); cv = s.getCanvas(); cv.clear(0); a = fit(en, font('LibreFranklin', 38, 560), 1640); b = fit(zh, font('NotoSansSC', 34, 500), 1640); sh = skia.Paint(Color=skia.Color(0, 0, 0, 235), AntiAlias=True, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 7)); s2 = skia.Paint(Color=skia.Color(0, 0, 0, 200), AntiAlias=True, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 2))
    for t, f, y, c in ((en, a, 72, '#fbf5e6'), (zh, b, 126, '#f0cf7f')):
        x = W / 2 - f.measureText(t) / 2; [cv.drawString(t, x, y + 1, f, p) for p in (sh, sh, s2)]; cv.drawString(t, x, y, f, fill(c))
    return arr(s)
@lru_cache(32)
def note(t):
    """The small printed plate that says what is on the screen."""
    f = font('Oswald', 27, 480); w = int(f.measureText(t) + 44); s = surf(w + 12, 62); cv = s.getCanvas(); cv.clear(0); cv.drawRoundRect(R.MakeXYWH(5, 7, w, 46), 7, 7, skia.Paint(Color=skia.Color(0, 0, 0, 110), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 4), AntiAlias=True)); cv.drawRoundRect(R.MakeXYWH(4, 4, w, 46), 7, 7, fill(CREAM, .96)); cv.drawRoundRect(R.MakeXYWH(8, 8, w - 8, 38), 5, 5, line('#2b2622', 1.6, .7)); cv.drawString(t, 26, 37, f, fill('#2b2622')); return arr(s)
@lru_cache(32)
def number(t):
    f = font('AlfaSlabOne', 92); w = int(f.measureText(t) + 110); s = surf(w + 24, 180); cv = s.getCanvas(); cv.clear(0); cv.drawRoundRect(R.MakeXYWH(12, 16, w, 146), 18, 18, skia.Paint(Color=skia.Color(0, 0, 0, 130), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 8), AntiAlias=True)); cv.drawRoundRect(R.MakeXYWH(10, 10, w, 146), 18, 18, fill(RED)); cv.drawRoundRect(R.MakeXYWH(20, 20, w - 20, 126), 11, 11, line(CREAM, 4)); cv.drawString(t, 65, 115, f, fill(CREAM)); return arr(s)
@lru_cache(4)
def ground(kind='dark'):
    """Worn black tin under the type."""
    rng = np.random.default_rng(4); a = np.zeros((H, W, 3), 'f4'); y, x = np.mgrid[0:H, 0:W].astype('f4'); v = 1 - .55 * (((x - W / 2) / W) ** 2 + ((y - H * .45) / H) ** 2) * 2; import cv2
    n = cv2.GaussianBlur(rng.standard_normal((H // 4, W // 4)).astype('f4'), (0, 0), 9); n = cv2.resize(n, (W, H), interpolation=cv2.INTER_CUBIC); base = np.array((31, 27, 25) if kind == 'dark' else (42, 50, 184), 'f4'); a[:] = base * v[..., None] * (1 + .9 * n[..., None]) + rng.standard_normal((H, W, 1)).astype('f4') * 1.1; return a.clip(0, 255).astype('u1')


def dark(cv, a, t, D):
    """Plain type on a dark ground, for what should not be decorated."""
    L = [x for x in a if x]; big = [x for x in L if not han(x)]; zh = [x for x in L if han(x)]; y = H * .43 - 52 * (len(big) - 1)
    for i, s in enumerate(big):
        z = 118 if i == 0 and len(s) < 34 and not (len(big) > 1 and '·' in s) else 62 if '·' in s else 54; f = fit(s, font('Oswald', z, 420), 1500); u = ease((t - .15 - .45 * i) / .7); text(cv, s, W / 2, y, f, fill(CREAM if i == 0 or '·' in s else '#b9b2a0', u)); y += 92 if '·' in s else 84
    for s in zh: text(cv, s, W / 2, y + 6, fit(s, font('NotoSansSC', 46, 400), 1500), fill('#b89f6a', ease((t - .7) / .7))); y += 70
def num(cv, a, t, D):
    u = ease(t / .45); f = fit(a[0], font('AlfaSlabOne', 250), 1500); cv.save(); cv.translate(W / 2, H * .43); k = 1.12 - .12 * u + .012 * t; cv.scale(k, k); text(cv, a[0], 0, 60, f, fill(CREAM, u)); cv.restore()
    if a[1:]: text(cv, a[1], W / 2, H * .60, fit(a[1], font('Oswald', 58, 420), 1500), fill('#d9cba4', ease((t - .35) / .5)))
    if a[2:]: text(cv, a[2], W / 2, H * .60 + 74, font('NotoSansSC', 46, 500), fill(GOLD, ease((t - .55) / .5)))
ZH = dict(GARAGE='车库', CHASSIS='底盘', AUTOMOBILE='汽车', CHAUFFEUR='司机，本义：烧锅炉的人')
def words(cv, a, t, D):
    n = len(a)
    for i, s in enumerate(a):
        x, y = W / 2 + (-430, 430, -430, 430)[i], (300, 300, 600, 600)[i]; u = ease((t - 1.6 - .62 * i) / .35); bg = (RED, '#234f73', '#2f5f4a', '#e9bd3b')[i]; ink = CREAM if i < 3 else '#2b2622'; cv.save(); cv.translate(x, y - 260 * (1 - u)); cv.rotate((-2.2, 1.6, 1.2, -1.4)[i] * u); cv.drawRoundRect(R.MakeXYWH(-370, -110, 740, 220), 24, 24, fill(bg, u)); cv.drawRoundRect(R.MakeXYWH(-354, -94, 708, 188), 15, 15, line(ink, 5, u)); text(cv, s, 0, 18, fit(s, font('AlfaSlabOne', 96), 640), fill(ink, u)); text(cv, ZH[s], 0, 76, font('NotoSansSC', 38, 600), fill(ink, .9 * u)); cv.restore()
def five(cv, a, t, D):
    """The five dollars, split in two."""
    u, v = ease((t - .2) / .6), ease((t - 3.0) / .9); x0, w, y, h = 460, 1000, 330, 190; g = 46 * v; cv.drawRoundRect(R.MakeXYWH(x0 - g, y, w * .47, h), 16, 16, fill('#3f7d5a', u)); cv.drawRoundRect(R.MakeXYWH(x0 + w * .47 + g, y, w * .53, h), 16, 16, fill(RED if v > .01 else '#3f7d5a', u))
    if v < .02: cv.drawRect(R.MakeXYWH(x0 + w * .4, y, w * .15, h), fill('#3f7d5a', u))
    text(cv, '$5 a day', W / 2, 262, font('AlfaSlabOne', 104), fill(CREAM, u))
    for s, z, x in (('WAGE', '工资', x0 - g + w * .235), ('SHARE OF THE PROFITS', '利润分红', x0 + w * .735 + g)): text(cv, s, x, y + 92, fit(s, font('Oswald', 62, 600), 470), fill(CREAM, v)); text(cv, z, x, y + 152, font('NotoSansSC', 42, 600), fill(CREAM, v))
    text(cv, 'if you live properly · 前提：生活“得体”', W / 2 + 235 + g, y + h + 78, font('NotoSansSC', 44, 500), fill(GOLD, ease((t - 4.2) / .6)))
def ethyl(cv, a, t, D):
    u = ease(t / .5); cv.save(); cv.translate(W / 2, 430); cv.rotate(-3); cv.drawOval(R.MakeXYWH(-560, -210, 1120, 420), fill('#e9bd3b', u)); cv.drawOval(R.MakeXYWH(-530, -184, 1060, 368), line('#2b2622', 9, u)); text(cv, 'ETHYL', 0, 66, font('AlfaSlabOne', 210), fill('#2b2622', u)); cv.restore(); text(cv, 'lead · 铅', W / 2, 740, font('NotoSansSC', 46, 400), fill('#8d8778', .75 * ease((t - 3.2) / 1.2)))
def twothirds(cv, a, t, D):
    """Every figure is a thousand people. Eleven of seventeen were there by force."""
    text(cv, 'April 1944', W / 2, 190, font('Oswald', 74, 420), fill('#b9b2a0', ease(t / .6)))
    for i in range(17):
        x = W / 2 + (i - 8) * 92; u = ease((t - .3 - .06 * i) / .5); f = i < 11; v = ease((t - 2.2 - .05 * i) / .6) if f else 0; c = CREAM if f and v > .5 else '#6b665c'; cv.drawCircle(x, 390, 26, fill(c, u)); cv.drawRoundRect(R.MakeXYWH(x - 31, 426, 62, 176), 24, 24, fill(c, u))
    v = ease((t - 2.8) / .7); cv.drawLine(W / 2 - 8 * 92 - 34, 640, W / 2 + 2 * 92 + 34, 640, line(CREAM, 3, v)); text(cv, '11,300 forced labourers · 强制劳工', W / 2 - 3 * 92, 712, font('NotoSansSC', 48, 500), fill(CREAM, v)); text(cv, 'of 17,300 · 共17,300人', W / 2 + 5.5 * 92, 712, font('NotoSansSC', 40, 400), fill('#8d8778', v))
def outline(cv, x, y, k, c, w=5.):
    """A saloon of 1965 in one line."""
    p = skia.Path(); q = [(0, 128), (6, 86), (40, 76), (176, 70), (236, 18), (258, 8), (424, 8), (452, 20), (512, 74), (640, 84), (672, 98), (680, 128)]; p.moveTo(x + q[0][0] * k, y + q[0][1] * k); [p.lineTo(x + a * k, y + b * k) for a, b in q[1:]]; s = line(c, w); s.setPathEffect(skia.CornerPathEffect.Make(26 * k)); cv.drawPath(p, s); [cv.drawCircle(x + a * k, y + 128 * k, 42 * k, line(c, w)) for a in (150, 540)]; cv.drawLine(x + 194 * k, y + 128 * k, x + 496 * k, y + 128 * k, line(c, w))
def crash(cv, a, t, D):
    """Two collisions, drawn as an engineer would."""
    B, L = '#1f4a6b', '#dfeaf0'; cv.drawColor(col(B)); [cv.drawLine(i * 60, 0, i * 60, H, line('#2d5f84', 1.5)) for i in range(33)]; [cv.drawLine(0, i * 60, W, i * 60, line('#2d5f84', 1.5)) for i in range(19)]; k = 1.55; wall = 1500; t1, t2 = 3.0, 6.0; hit = wall - 680 * k; x = hit - 900 * (1 - min(1, t / t1)) ** 1 if t < t1 else hit; sq = 26 * ease((t - t1) / .15); x += sq * .4; y = 330
    cv.drawRect(R.MakeXYWH(wall, 200, 60, 460), line(L, 6)); [cv.drawLine(wall, 200 + i * 46, wall + 60, 246 + i * 46 - 0, line(L, 2)) for i in range(10)]; cv.drawLine(120, 595, wall, 595, line(L, 4)); outline(cv, x, y, k, L, 6)
    d = 0 if t < t2 else 92 * min(1, (t - t2) / .22); bx, by = x + 330 * k + d, y + 46 * k; c = '#ffd36a'; cv.drawCircle(bx + 8 + .25 * d, by, 25, line(c, 6)); cv.drawLine(bx, by + 28, bx - 14 + .0 * d, by + 104, line(c, 7)); cv.drawLine(bx - 14, by + 104, bx + 72, by + 98, line(c, 7)); cv.drawLine(bx + 72, by + 98, bx + 104, by + 142, line(c, 7)); cv.drawLine(bx, by + 46, bx + 78, by + 58, line(c, 6)); sx = x + 428 * k; cv.drawCircle(sx, by + 58, 34, line(L, 5)); cv.drawLine(sx + 8, by + 62, sx + 92, by + 112, line(L, 5))
    for n, tt, px, py, e, z in ((1, t1, wall - 6, y + 120, 'the car hits something', '车撞上东西'), (2, t2, sx - 14, by + 34, 'you hit the car', '你撞上车')):
        u = ease((t - tt) / .3)
        if u > 0: r = 34 + 46 * (1 - math.exp(-5 * max(0, t - tt))); cv.drawCircle(px, py, r, line(RED if n == 2 else '#ff9b6a', 7, u)); tx = 560 if n == 1 else 1130; cv.drawCircle(tx - 250, 742, 34, fill(RED if n == 2 else '#ff9b6a', u)); text(cv, str(n), tx - 250, 758, font('Oswald', 46, 700), fill('#ffffff', u)); text(cv, e, tx - 200, 736, font('Oswald', 46, 500), fill(L, u), 'l'); text(cv, z, tx - 200, 786, font('NotoSansSC', 36, 500), fill(GOLD, u), 'l')
def belt(cv, a, t, D):
    B, L, O = '#1f4a6b', '#dfeaf0', '#ff9b6a'; cv.drawColor(col(B)); [cv.drawLine(i * 60, 0, i * 60, H, line('#2d5f84', 1.5)) for i in range(33)]; [cv.drawLine(0, i * 60, W, i * 60, line('#2d5f84', 1.5)) for i in range(19)]; cx = 720; u = ease(t / 1.2)
    cv.drawRoundRect(R.MakeXYWH(cx - 190, 210, 380, 440), 70, 70, line(L, 4, .55 * u)); cv.drawRoundRect(R.MakeXYWH(cx - 95, 120, 190, 110), 40, 40, line(L, 4, .55 * u)); cv.drawCircle(cx, 206, 62, line(L, 6, u)); p = skia.Path(); p.moveTo(cx - 44, 276); p.quadTo(cx - 150, 290, cx - 164, 400); p.lineTo(cx - 150, 610); p.lineTo(cx + 150, 610); p.lineTo(cx + 164, 400); p.quadTo(cx + 150, 290, cx + 44, 276); cv.drawPath(p, line(L, 6, u)); [cv.drawRoundRect(R.MakeXYWH(cx + d - 62, 610, 124, 150), 46, 46, line(L, 6, u)) for d in (-78, 78)]
    def strap(q, v):
        if v <= 0: return
        s = skia.Path(); s.moveTo(*q[0]); s.quadTo(*q[1], *q[2]); m = skia.PathMeasure(s, False); d = skia.Path(); m.getSegment(0, m.getLength() * v, d, True); cv.drawPath(d, line(O, 34)); cv.drawPath(d, line('#7a3a1f', 3))
    hip, chest, buck = ease((t - 9.6) / 1.0), ease((t - 11.0) / 1.2), ease((t - 12.6) / .3); strap(((cx - 186, 640), (cx, 690), (cx + 176, 652)), hip); strap(((cx - 176, 250), (cx - 60, 420), (cx + 176, 652)), chest)
    if buck: cv.drawRoundRect(R.MakeXYWH(cx + 150, 624, 60, 56), 10, 10, fill(RED, buck)); cv.drawCircle(cx + 180, 652, 40 + 60 * (1 - math.exp(-4 * max(0, t - 12.6))), line(RED, 5, .8 * math.exp(-1.2 * max(0, t - 12.6))))
    text(cv, '1959', 1330, 330, font('AlfaSlabOne', 150), fill(L, ease((t - .5) / .8))); text(cv, 'Nils Bohlin, Volvo', 1330, 410, font('Oswald', 56, 480), fill(L, ease((t - 2.2) / .8))); text(cv, 'three-point belt · 三点式安全带', 1330, 478, font('NotoSansSC', 42, 500), fill(GOLD, ease((t - 4.4) / .8))); v = ease((t - 15.4) / .5)
    if v: cv.save(); cv.translate(1330, 610); cv.rotate(-5); cv.scale(1.3 - .3 * v, 1.3 - .3 * v); cv.drawRoundRect(R.MakeXYWH(-300, -74, 600, 148), 14, 14, line(O, 9, v)); text(cv, 'FREE FOR ALL', 0, 12, font('AlfaSlabOne', 66), fill(O, v)); text(cv, '人人可用', 0, 56, font('NotoSansSC', 36, 700), fill(O, v)); cv.restore()
def silent(cv, a, t, D):
    """How do you pronounce DaimlerChrysler?"""
    f = font('AlfaSlabOne', 170); a_, b = 'Daimler', 'Chrysler'; w = f.measureText(a_) + f.measureText(b); x = W / 2 - w / 2; v = ease((t - 2.9) / .6); cv.drawString(a_, x, 470, f, fill(CREAM)); cv.drawString(b, x + f.measureText(a_), 470, f, fill(CREAM, 1 - .88 * v)); text(cv, '（不发音）', x + f.measureText(a_) + f.measureText(b) / 2, 570, font('NotoSansSC', 48, 500), fill(GOLD, v))
CODE = ['if (steering_wheel_moves()) {', '    // on the road', '    drive();', '} else {', '    // being tested', '    behave();', '}']
def code(cv, a, t, D):
    cv.drawColor(col('#0c1512')); n = int(max(0, t - .2) * 32); y = 210
    for i, l in enumerate(CODE):
        s = l[:max(0, n)]; n -= len(l); f = skia.Font(skia.Typeface('Consolas', skia.FontStyle.Bold()), 62); hot = 'behave' in l and t > 5; cv.drawString(s, 380, y, f, fill('#ff9b6a' if hot else '#5f7f70' if '//' in l else '#8ff0b4')); y += 88
    text(cv, 'a joke, but not by much · 玩笑，但差不多就这意思', W / 2, 868, font('NotoSansSC', 34, 400), fill('#5f7f70', ease((t - 5.2) / .6)))
KINDS = dict(dark=dark, num=num, words=words, five=five, ethyl=ethyl, twothirds=twothirds, crash=crash, belt=belt, silent=silent, code=code)
def card(spec, t, D):
    """A frame of a card as BGR."""
    k, *a = spec.split('|'); s = surf(); cv = s.getCanvas(); cv.clear(0); KINDS[k](cv, a, t, D); b = arr(s); g = ground(); al = b[..., 3:].astype('u2'); return (b[..., :3] + (g.astype('u2') * (255 - al) // 255)).astype('u1')
