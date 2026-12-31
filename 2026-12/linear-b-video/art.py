"""Everything that is printed, inked or scratched: the slips with their signs, the greeting cards that they were cut from, and the clay tablets.

Every item is drawn once and packed into sheets of 2048 by 2048 points; atlas.json says where it lies. The signs come from the Unicode chart, by name.
"""
import json, math, unicodedata
from pathlib import Path
import numpy as np, skia
HERE = Path(__file__).resolve().parent; PX = 100                                  # points for each centimetre of paper
SEA, DEEP, CORAL, SUN, MINT, CREAM, INK, PINK = (28, 64, 168), (20, 36, 104), (240, 92, 72), (255, 200, 60), (92, 196, 164), (255, 248, 232), (30, 34, 62), (255, 170, 170)
PAPER, PENCIL = (252, 248, 238), (92, 94, 110)
SIGN = {unicodedata.name(chr(i)).split(' ')[-1].lower(): chr(i) for i in range(0x10000, 0x1005E) if 'SYLLABLE' in unicodedata.name(chr(i), '')}; RAM = chr(0x10087)
def signs(word): return ''.join(SIGN[s] for s in word.split('-'))
def number(n):
    """The way the scribes wrote a number: strokes, dashes, circles, rayed circles, and rayed circles with a dash for ten thousand, the largest first."""
    return ''.join(chr(0x10107 + 9 * k + d - 1) for k in (4, 3, 2, 1, 0) for d in [n // 10 ** k % 10] if d)
CONS, VOW = ('t', 's', 'n', 'm', 'w'), ('i', 'o'); GRID = {(i, j): CONS[i] + VOW[j] for i in range(5) for j in range(2)}
CW, CH = 5.08, 7.62                                                               # two inches by three
# the tablets: number, lines of (word, sheep). The transcriptions are those of LiBER.
TABLETS = {'Dn1094': [('pa-i-to', 1509), ('da-wo', 2440)], 'Dn1096': [('ra-ja', 904), ('pu-na-so', 330)], 'Dn1088': [(None, 19200)], 'Dn1089': [('su-ri-mo', 2390)], 'Dn1092': [('e-ko-so', 2252), ('su-ki-ri-ta', 517)]}

# ---------------------------------------------------------------- type and paint
_f, _k = {}, []
def face(name, **axes):
    key = name, tuple(sorted(axes.items()))
    if key not in _f:
        f = skia.Typeface.MakeFromFile(str(HERE / f'build/fonts/{name}.ttf')); assert f, name
        if axes: V = skia.FontArguments.VariationPosition; c = V.Coordinates([V.Coordinate(int.from_bytes(k.encode(), 'big'), float(v)) for k, v in axes.items()]); a = skia.FontArguments(); a.setVariationDesignPosition(V(c)); _k.append((a, c)); f = f.makeClone(a)
        _f[key] = f
    return _f[key]
def font(name, size, **axes): f = skia.Font(face(name, **axes), size); f.setSubpixel(True); f.setEdging(skia.Font.Edging.kAntiAlias); f.setHinting(skia.FontHinting.kNone); return f
def P(col, a=1., w=0):
    p = skia.Paint(AntiAlias=True, Color=skia.Color(*col, int(255 * a)))
    if w: p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(w); p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join)
    return p
def text(c, tx, x, y, f, p, align=0.): w = f.measureText(tx); c.drawString(tx, x - w * align, y, f, p); return w
def fresh(w, h, col=PAPER): a = np.zeros((int(h), int(w), 4), 'u1'); c = skia.Surface(a, colorType=skia.kRGBA_8888_ColorType).getCanvas(); c.drawRect(skia.Rect.MakeWH(w, h), P(col)); return a, c
def inked(c, tx, x, y, size, col=INK, align=.5):
    """A sign drawn with a broad pen: the outline of the letter, a little fattened."""
    f = font('LinearB', size); w = f.measureText(tx); p = P(col); p.setStyle(skia.Paint.kStrokeAndFill_Style); p.setStrokeWidth(size * .022); p.setStrokeJoin(skia.Paint.kRound_Join); c.drawString(tx, x - w * align, y, f, p); return w

# ---------------------------------------------------------------- slips
def slip(s, sound=None, tone=PAPER):
    a, c = fresh(CW * PX, CH * PX, tone); inked(c, SIGN[s], CW * PX / 2, 430, 380)
    if sound: text(c, sound, CW * PX / 2, 680, font('Hand', 190, wght=700), P(CORAL), .5)
    return a
def blank(n=0):
    a, c = fresh(CW * PX, CH * PX); R = np.random.default_rng(n + 5); s = list(SIGN)[int(R.integers(0, 60))]; inked(c, SIGN[s], CW * PX / 2, 330, 250); y = 440
    for k in range(4): m = int(R.integers(3, 13)); [c.drawLine(70 + 26 * i + (i // 5) * 14, y, 74 + 26 * i + (i // 5) * 14, y + 44, P(PENCIL, .9, 5)) for i in range(m) if i % 5 != 4]; y += 76
    return a
def strip(word, mark=0, w=15.6):
    """A word on a long slip; mark says how many signs at the end are underlined."""
    S = word.split('-'); a, c = fresh(w * PX, 4.7 * PX); x = 130; f = font('LinearB', 300)
    for i, s in enumerate(S): q = f.measureText(SIGN[s]); inked(c, SIGN[s], x, 330, 300, align=0); (i >= len(S) - mark) and c.drawLine(x + 10, 418, x + q - 10, 414, P(CORAL, 1, 17)); x += q + 46
    return a
def latin(parts, mark=1, w=15.6):
    a, c = fresh(w * PX, 4.7 * PX); x = 130; f = font('Hand', 330, wght=700)
    for i, s in enumerate(parts): q = c and f.measureText(s); c.drawString(s, x, 320, f, P(INK)); (i >= len(parts) - mark) and c.drawLine(x, 408, x + q, 404, P(CORAL, 1, 17)); x += q + 66
    return a
def letter(ch, bg, fg): a, c = fresh(4.1 * PX, 5.2 * PX, bg); text(c, ch, 205, 412, font('Grotesk', 440, wght=850), P(fg), .5); return a
def hanzi(ch, bg, fg): a, c = fresh(4.6 * PX, 4.6 * PX, bg); text(c, ch, 230, 356, font('NotoSansSC', 350, wght=800), P(fg), .5); return a
def typed(lines, w=13., h=7.6, size=78, zh=()):
    a, c = fresh(w * PX, h * PX); y = 150
    for tx in lines: text(c, tx, 90, y, font('Type', size), P(INK)); c.drawString(tx, 91.5, y, font('Type', size), P(INK)); y += size * 1.45
    for tx in zh: text(c, tx, 90, y + 6, font('NotoSansSC', size * .72, wght=500), P(PENCIL)); y += size * 1.2
    return a
def guess(tx, zh, col): a, c = fresh(11 * PX, 5.2 * PX); text(c, tx, 550, 270, font('Hand', 250, wght=700), P(col), .5); text(c, zh, 550, 430, font('NotoSansSC', 88, wght=600), P(PENCIL), .5); return a
def reading(sound, n, zh=None):
    a, c = fresh(17.5 * PX, 5.0 * PX); x = 90 + (text(c, sound, 90, 310, font('Hand', 270, wght=700), P(INK)) if sound else text(c, '– – –', 90, 300, font('Hand', 220, wght=700), P(PENCIL))) + 60; s = f'{n:,}'; f = font('Grotesk', 230, wght=800); w = f.measureText(s); c.drawString(s, 1660 - w, 320, f, P(CORAL)); return a
def header(k, w=17.5, h=3.2): a, c = fresh(w * PX, h * PX, (214, 222, 236)); text(c, k, w * PX / 2, h * PX / 2 + 66, font('Grotesk', 190, wght=700), P(PENCIL), .5); return a
def ticket(tx): a, c = fresh(17.5 * PX, 5.0 * PX); text(c, tx, 875, 320, font('Hand', 270, wght=700), P(INK), .5); return a
def grave():
    a, c = fresh(12.7 * PX, 7.62 * PX); text(c, 'Alice Kober', 635, 330, font('Hand', 250, wght=700), P(INK), .5); text(c, '1906 – 1950', 635, 520, font('Type', 96), P(INK), .5); c.drawLine(180, 400, 1090, 396, P(CORAL, 1, 8)); return a

# ---------------------------------------------------------------- what is on their backs
def sheep(c, x, y, s, flip=1, look=False, wool=CREAM, line=(222, 206, 190)):
    c.save(); c.translate(x, y); c.scale(s * flip, s); c.drawOval(skia.Rect.MakeXYWH(-78, 58, 160, 20), P(DEEP, .22)); [c.drawRoundRect(skia.Rect.MakeXYWH(q - 6, 26, 12, 46), 5, 5, P(INK)) for q in (-42, -22, 24, 44)]
    [c.drawCircle(math.cos(a) * 62, math.sin(a) * 36 - 6, 22, P(wool)) for a in np.linspace(0, 2 * math.pi, 13, False)]; c.drawOval(skia.Rect.MakeXYWH(-64, -42, 128, 74), P(wool)); [c.drawArc(skia.Rect.MakeXYWH(q - r, w - r, 2 * r, 2 * r), 20, 230, False, P(line, 1, 4)) for q, w, r in ((-30, -14, 13), (4, -20, 14), (-8, 8, 13), (34, 2, 12), (-42, 10, 10))]
    c.save(); c.translate(76, -30); c.rotate(0 if look else 14)
    for e in (-1, 1): c.save(); c.translate(e * 20, -10); c.rotate(e * 24); c.drawOval(skia.Rect.MakeXYWH(-13, -6, 26, 13), P(INK)); c.restore()
    c.drawRoundRect(skia.Rect.MakeXYWH(-18, -24, 36, 56), 17, 17, P(INK)); [c.drawCircle(q, -22, 10, P(wool)) for q in (-11, 1, 12)]
    if look: [c.drawCircle(q, 0, 5.6, P(CREAM)) for q in (-8, 8)]; [c.drawCircle(q + .8, .8, 2.8, P(INK)) for q in (-8, 8)]; c.drawArc(skia.Rect.MakeXYWH(-7, 12, 14, 10), 10, 160, False, P(CREAM, 1, 2.6))
    else: c.drawArc(skia.Rect.MakeXYWH(-11, -4, 11, 9), 10, 160, False, P(CREAM, 1, 2.6)); c.drawArc(skia.Rect.MakeXYWH(3, -4, 11, 9), 10, 160, False, P(CREAM, 1, 2.6))
    c.restore(); c.restore()
def flower(c, x, y, r, col=CORAL, mid=SUN): [c.drawCircle(x + r * math.cos(k * 1.2566), y + r * math.sin(k * 1.2566), r * .62, P(col)) for k in range(5)]; c.drawCircle(x, y, r * .55, P(mid))
def shepherds():
    """The Christmas card that the ten slips of the table were cut from: 5 by 2 slips."""
    w, h = round(5 * CW * 80), round(2 * CH * 80); a, c = fresh(w, h); c.scale(w / 1700, h / 1014); c.drawRect(skia.Rect.MakeWH(1700, 1020), skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, 0), (0, 640)], [skia.Color(*DEEP), skia.Color(*SEA)]))); R = np.random.default_rng(4)
    for _ in range(70): c.drawCircle(R.uniform(0, 1700), R.uniform(0, 520), R.choice([2., 3., 4.5]), P(CREAM, .9))
    c.save(); c.translate(1190, 210)
    for i in range(8): c.save(); c.rotate(45 * i); L = 138 if i % 2 == 0 else 76; p = skia.Path(); p.moveTo(0, -L); p.lineTo(14, -14); p.lineTo(-14, -14); p.close(); c.drawPath(p, P(SUN)); c.restore()
    c.drawCircle(0, 0, 25, P(SUN)); c.restore()
    def hill(q, col): p = skia.Path(); p.moveTo(-10, 1100); p.lineTo(*q[0]); [p.cubicTo(*q[i], *q[i + 1], *q[i + 2]) for i in range(1, len(q), 3)]; p.lineTo(1710, 1100); p.close(); c.drawPath(p, P(col))
    hill([(-10, 560), (260, 400), (520, 420), (800, 560), (1100, 700), (1400, 470), (1710, 520)], (38, 120, 150)); hill([(-10, 700), (300, 640), (500, 520), (860, 640), (1200, 750), (1450, 600), (1710, 640)], MINT); hill([(-10, 800), (420, 700), (800, 900), (1100, 800), (1350, 720), (1560, 760), (1710, 820)], (58, 160, 130))
    for x, y, s in ((180, 560, 1.), (1580, 610, .9), (1010, 632, .72)):
        c.drawRect(skia.Rect.MakeXYWH(x - 7 * s, y, 14 * s, 70 * s), P((120, 70, 60)))
        for i in range(3): q = skia.Path(); q.moveTo(x - (70 - i * 16) * s, y + (20 - i * 48) * s); q.lineTo(x + (70 - i * 16) * s, y + (20 - i * 48) * s); q.lineTo(x, y - (70 + i * 48) * s); q.close(); c.drawPath(q, P((18, 92, 96) if i % 2 else (24, 108, 108)))
    for x, y, s, f, l, w_ in ((420, 640, .62, 1, 0, CREAM), (700, 664, .66, -1, 0, CREAM), (1240, 668, .66, 1, 0, CREAM), (300, 800, 1.05, 1, 0, CREAM), (640, 868, 1.25, -1, 0, PINK), (1010, 850, 1.3, 1, 1, CREAM), (1400, 846, 1.15, -1, 0, CREAM), (860, 600, .5, 1, 0, CREAM), (1560, 760, .8, -1, 0, CREAM)): sheep(c, x, y, s, f, bool(l), w_)
    [flower(c, x, y, 18) for x, y in ((160, 930), (520, 980), (820, 985), (1240, 970), (1600, 930))]; return a
def birthday():
    """The card that is cut up before our eyes."""
    w, h = 2032, 1219; a, c = fresh(w, h, (255, 214, 206)); c.scale(w / 1700, h / 1020); R = np.random.default_rng(9)
    for i in range(60): c.drawCircle(R.uniform(0, 1700), R.uniform(0, 1020), R.uniform(6, 15), P([CORAL, SUN, MINT, SEA, CREAM][i % 5]))
    c.drawRect(skia.Rect.MakeXYWH(0, 850, 1700, 200), P(SEA))
    for i, (y, w_, h_, col) in enumerate(((640, 820, 220, CREAM), (450, 600, 200, CORAL), (290, 380, 170, CREAM))): c.drawRoundRect(skia.Rect.MakeXYWH(850 - w_ / 2, y, w_, h_ + 10), 26, 26, P(col)); [c.drawCircle(850 - w_ / 2 + 34 + k * 68, y + 16, 34, P(MINT if i % 2 == 0 else SUN)) for k in range(int(w_ / 68))]
    for i in range(5): x = 720 + 65 * i; c.drawRoundRect(skia.Rect.MakeXYWH(x - 9, 190, 18, 104), 6, 6, P([SEA, MINT, SEA, MINT, SEA][i])); p = skia.Path(); p.moveTo(x, 118); p.quadTo(x + 26, 164, x, 184); p.quadTo(x - 26, 164, x, 118); c.drawPath(p, P(SUN))
    for x, y, col in ((190, 300, CORAL), (360, 180, MINT), (1390, 210, SEA), (1540, 380, SUN)): c.drawLine(x, y + 100, x + 20, y + 420, P(INK, .7, 4)); c.drawOval(skia.Rect.MakeXYWH(x - 88, y - 108, 176, 214), P(col)); c.drawOval(skia.Rect.MakeXYWH(x - 52, y - 78, 34, 56), P(CREAM, .7))
    text(c, 'Many Happy Returns', 850, 985, font('Hand', 150, wght=700), P(CREAM), .5); return a
def patterns():
    """Backs of the many: envelopes, wrapping, announcements."""
    w, h = 2032, 1219; a, c = fresh(w, h, CREAM); T = 5
    for i in range(T * 2):
        x, y = i % T * w / T, i // T * h / 2; c.save(); c.clipRect(skia.Rect.MakeXYWH(x, y, w / T, h / 2)); c.translate(x, y); W, H = w / T, h / 2
        bg = [CREAM, MINT, CORAL, SUN, SEA, PINK, CREAM, DEEP, CREAM, MINT][i]; c.drawRect(skia.Rect.MakeWH(W, H), P(bg))
        if i == 0: [c.drawRect(skia.Rect.MakeXYWH(-40, k * 66, W + 80, 30), P(SEA if k % 2 else CORAL)) for k in range(12)]
        if i == 1: [flower(c, 60 + (k % 4) * 100 + (k // 4 % 2) * 50, 60 + k // 4 * 100, 24, CREAM, CORAL) for k in range(28)]
        if i == 2: [c.drawCircle(50 + (k % 5) * 84, 50 + k // 5 * 84, 21, P(CREAM)) for k in range(40)]
        if i == 3: [text(c, t, 30, 100 + 104 * k, font('Grotesk', 92, wght=850), P(INK)) for k, t in enumerate(('LECTURE', 'TONIGHT', '8 P.M.', 'ROOM 12', 'BRING'))]
        if i == 4: [c.drawLine(k * 58 - 300, -10, k * 58 + 330, H + 10, P(CREAM, 1, 13)) for k in range(14)]
        if i == 5: c.drawRoundRect(skia.Rect.MakeXYWH(210, 40, 160, 196), 6, 6, P(SEA)); text(c, '3¢', 290, 164, font('Grotesk', 96, wght=850), P(CREAM), .5); [c.drawArc(skia.Rect.MakeXYWH(-20, 60 + 24 * k, 300, 44), 200, 140, False, P(INK, .8, 6)) for k in range(5)]
        if i == 6: [c.drawLine(40, 100 + 74 * k, W - 40 - (k % 3) * 60, 100 + 74 * k, P(PENCIL, .7, 9)) for k in range(7)]
        if i == 7: [c.drawCircle(np.random.default_rng(k).uniform(0, W), np.random.default_rng(k + 90).uniform(0, H), 7, P(SUN)) for k in range(46)]
        if i == 8: [c.drawRect(skia.Rect.MakeXYWH(k * 82, 0, 41, H), P(CORAL)) for k in range(6)]; [c.drawRect(skia.Rect.MakeXYWH(0, k * 82, W, 41), P(CORAL, .5)) for k in range(9)]
        if i == 9: [c.drawArc(skia.Rect.MakeXYWH(-60 - 46 * k, 200 - 46 * k, 300 + 92 * k, 300 + 92 * k), 0, 360, False, P(DEEP, 1, 15)) for k in range(7)]
        c.restore()
    return a
def carton():
    a, c = fresh(1700, 700, CORAL); c.drawRect(skia.Rect.MakeXYWH(0, 0, 1700, 150), P(CREAM)); c.drawRect(skia.Rect.MakeXYWH(0, 540, 1700, 60), P(CREAM)); text(c, '200 CIGARETTES', 850, 400, font('Grotesk', 176, wght=850), P(CREAM), .5); text(c, 'FINE VIRGINIA', 850, 112, font('Grotesk', 96, wght=800), P(CORAL), .5); return a

# ---------------------------------------------------------------- clay
def clay(key):
    """How deep the stylus went, and the shape of the tablet: two pictures in one."""
    L = TABLETS[key]; w, h = 2048, 420 * len(L) + 120; sh = np.zeros((h, w, 4), 'u1'); c = skia.Surface(sh, colorType=skia.kRGBA_8888_ColorType).getCanvas(); b = key == 'Dn1088'; p = skia.Path()
    if b: p.moveTo(70, 60); p.lineTo(150, 170); p.lineTo(96, 290); p.lineTo(170, 400); p.lineTo(120, h - 30); p.quadTo(1000, h - 6, 1990, h - 60); p.quadTo(2040, h / 2, 1990, 50); p.quadTo(1000, 6, 70, 60); p.close()
    else: p.moveTo(90, h * .5); p.cubicTo(90, h * .12, 160, 34, 330, 24); p.quadTo(1000, 4, 1760, 26); p.cubicTo(1930, 40, 1994, h * .2, 1990, h * .5); p.cubicTo(1994, h * .82, 1930, h - 36, 1760, h - 24); p.quadTo(1000, h - 4, 330, h - 26); p.cubicTo(160, h - 36, 90, h * .88, 90, h * .5); p.close()
    c.drawPath(p, P((255, 255, 255))); shape = sh[..., 3].astype('f4') / 255; g = np.zeros((h, w, 4), 'u1'); c = skia.Surface(g, colorType=skia.kRGBA_8888_ColorType).getCanvas()
    for i, (word, n) in enumerate(L):
        y = 60 + 420 * i + 300; x = 190.
        if word: x += inked(c, signs(word), x, y, 270, (255, 255, 255), 0) + 70
        f = font('LinearB', 290); x = max(x, 860. if word else 330.); c.drawString(RAM, x, y + 8, f, P((255, 255, 255))); x += f.measureText(RAM) + 60; tx = number(n); s = 235; q = font('LinearB', s)
        while q.measureText(tx) > 1900 - x: s *= .96; q = font('LinearB', s)
        c.drawString(tx, x, y - 20, q, P((255, 255, 255))); i and c.drawLine(120, 60 + 420 * i, 1960, 60 + 420 * i + 6, P((255, 255, 255), .8, 9))
    return shape, g[..., 3].astype('f4') / 255

# ---------------------------------------------------------------- packing
def items():
    O = {}
    for s in ('ko', *(c + v for c in CONS for v in VOW), 'a', 'ru', 'ki', 'ri', 'pa', 'i', 'da', 'ra', 'ja'): O[f's.{s}'] = lambda s=s: slip(s); O[f's.{s}+'] = lambda s=s: slip(s, s)
    for k in range(12): O[f'b.{k}'] = lambda k=k: blank(k)
    for w in ('ru-ki-ti-ja', 'ru-ki-ti-jo', 'ru-ki-to', 'ko-no-si-ja', 'ko-no-si-jo', 'ko-no-so'): O[f'w.{w}'] = lambda w=w: strip(w); O[f'w.{w}+'] = lambda w=w: strip(w, 2 if len(w.split('-')) == 4 else 1)
    O['l.no'] = lambda: latin(('buo', 'no')); O['l.na'] = lambda: latin(('buo', 'na')); pal = [(SEA, CREAM), (CORAL, CREAM), (SUN, INK), (MINT, INK), (CREAM, SEA), (PINK, DEEP), (DEEP, SUN)]
    for i, ch in enumerate('AHUNDREDTHOUSANDSHEEP'): O[f't.{i}'] = lambda ch=ch, i=i: letter(ch, *pal[(i * 3 + i // 8) % 7])
    for i, ch in enumerate('十万只羊'): O[f'z.{i}'] = lambda ch=ch, i=i: hanzi(ch, *[(CORAL, CREAM), (CREAM, SEA), (SUN, INK), (SEA, CREAM)][i])
    for i, (e, z, c) in enumerate((('Etruscan?', '伊特鲁里亚语？', SEA), ('Basque?', '巴斯克语？', CORAL), ('Hittite?', '赫梯语？', (30, 140, 110)))): O[f'g.{i}'] = lambda e=e, z=z, c=c: guess(e, z, c)
    
    for k in TABLETS:
        for w, n in TABLETS[k]: O[f'r.{n}'] = lambda w=w, n=n: reading(w, n)
    for k in 'AB': O[f'h.{k}'] = lambda k=k: header(k)
    for k in '1234': O[f'h.{k}'] = lambda k=k: header(k, 3.4, 5.0)
    O['knossos'] = lambda: ticket('Knossos!'); O['bbc'] = lambda: typed(('1 July 1952', 'BBC Third Programme', '', '"...but Greek', ' nevertheless."')); O['1948'] = lambda: typed(('American Journal', 'of Archaeology', '1948'), 13., 5.4); O['grave'] = grave; return O
def pack():
    S = 2048; sheets, at = [], {}; x = y = row = S
    for k, f in items().items():
        a = f(); h, w = a.shape[:2]
        if x + w > S: x, y, row = 0, y + row + 4, 0
        if y + h > S or not sheets: sheets.append(np.zeros((S, S, 4), 'u1')); x = y = row = 0
        s = sheets[-1]; s[y:y + h, x:x + w] = a; at[k] = [len(sheets) - 1, x / S, y / S, (x + w) / S, (y + h) / S, w / PX, h / PX]; x += w + 4; row = max(row, h)
    np.save(HERE / 'build/sheets.npy', np.stack(sheets)); (HERE / 'build/atlas.json').write_text(json.dumps(at)); np.save(HERE / 'build/backs.npy', np.stack([np.pad(b, ((0, 1219 - b.shape[0]), (0, 2032 - b.shape[1]), (0, 0)), 'edge')[:1219, :2032] for b in (shepherds(), birthday(), patterns())])); from PIL import Image; Image.fromarray(carton()).save(HERE / 'build/carton.png'); print(len(at), 'items on', len(sheets), 'sheets')
    for k in TABLETS: np.savez(HERE / f'build/clay-{k}.npz', shape=clay(k)[0], cut=clay(k)[1])
if __name__ == '__main__': pack()
