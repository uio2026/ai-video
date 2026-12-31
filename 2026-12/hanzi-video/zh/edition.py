"""The Chinese edition: the original film's shots, drawn to the Mandarin narration, with Chinese alone on the screen.

Nothing in the parent folder is changed. This module loads the original's engine and shots, points them at this folder's
timeline, writes every label in Chinese only, and puts new drawings in place of the shots that differ:

title     another title
machine   苗 + 犭 = 猫 takes the place of 馬 + 女 = 媽
voice     喵 瞄 描, and the seedling that was hired for its voice
typing    m-a-o instead of m-a
emoji     a message about the cat, and a duck instead of the English eye
"""
import functools, json, math, os, pathlib, re, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path.append(str(HERE.parent))
import matter as M
import script
TIMELINE = pathlib.Path(os.environ.get('TIMELINE') or HERE / 'build/timeline.json').resolve()
M.timeline = functools.lru_cache(None)(lambda: json.loads(TIMELINE.read_text('utf8')))
import film, scenes as A, scenes_b as B
from matter import W, H, at, bump, clamp, dot, ease, ell, glyph, lerp, line, on, pop, ramp, rect, rnd, shape, tw
from scenes import SCENES, body, sheet_, waves
film.HERE = HERE
text = M.text


# ---------- words on the screen: Chinese only
SPELT = {'bǔ', 'jīng', 'gōng', 'jiāng', 'māo', 'miáo', 'yáng, sheep'}         # how a character sounds stays above it
SAID = {'BEIJING, 1899': '一八九九年，北京', 'WANG YIRONG': '王懿荣', 'yáng, sheep': '羊', 'SUN, on bone': '甲骨上的“日”', 'SUN, in bronze': '青铜上的“日”', 'characters': '个字', 'ANYANG': '安阳', 'ONE ROOM': '一间屋子', 'WHALE': '鲸鱼', 'OXYGEN': '氧气', 'fish': '鱼', 'MADE: 1': '仅此一台', 'Something was lost.': '丢了些东西', 'Easier to learn.': '更好学了', 'NEW YORK, a basement': '纽约州，一个地下室',
        'This video was created by Uio and Claude.': '本视频由 Uio 和 Claude 共同制作'}
def face(q): return 'zh' if all(M.face('zh').unicharToGlyph(ord(c)) for c in q) else 'tc'
def label(en, zh, x, y, z=46, a=1., color='white', al='c', gap=.92, zc='#ffeec2'):
    """A museum label. Where the original has English above Chinese, the Chinese takes the middle of both lines."""
    if a <= 0: return
    if zh and re.search('[A-Za-z]', en) and en not in SPELT: rows = [(SAID.get(en, zh), y + z * gap * .42, z * .98, color, None)]
    else: rows = [(en.split(',')[0] if en in SPELT else en, y, z, color, 'head')] + ([(SAID.get(en, zh), y + z * gap, z * .78, zc, None)] if zh else [])
    dark = color in ('black', 'red', 'blue')
    with on('top'):
        if not dark: M.c.saveLayer(None, M.skia.Paint(ImageFilter=M.skia.ImageFilters.DropShadow(0, 2, 7, 7, M.col('#050403', 1))))
        for q, y_, z_, co, f in rows: text(q, x, y_, z_, co, a, f or face(q), al)
        if not dark: M.c.restore()
def words(s, x, y, size, color='black', a=1., f='head', al='c'):
    """The few words that the original's shots draw without a label."""
    if s == '221 BC': text('公元前', x, y - 150, 120, color, a, 'kaib'); text('二二一年', x, y + 65, 200, color, a, 'kaib')
    elif s in ('公元前221年', 'try “gong”?'): return
    elif s.startswith('大概念'): text(s, x, y - 62, size * 1.2, color, a, f, al)
    else: text(s, x, y, size, color, a, f, al)
A.label = B.label = label; A.text = B.text = words
A.cjk = B.cjk = face


def captions(t, S):
    """One line of Chinese, a little larger than in the original."""
    k = M.L['top'].getCanvas()
    if S.lines: k.drawRect(M.skia.Rect.MakeXYWH(0, 860, W, 220), M.skia.Paint(Shader=M.skia.GradientShader.MakeLinear([(0, 860), (0, 1000)], [M.col('#050403', 0), M.col('#050403', .78)])))
    for s in M.shots():
        if not s.start - 1 < t < s.end + 1: continue
        for l in s.lines:
            for i, q in enumerate(l['caps']):
                a = ramp(t, q['start'], q['start'] + .1) * (1 - ramp(t, q['end'] - (.05 if i < len(l['caps']) - 1 else .2), q['end']))
                if a <= 0: continue
                s_ = shown(q['zh']); z = min(46, 46 * 1640 / tw(s_, 46, 'zh')); x = (W - tw(s_, z, 'zh')) / 2; fo = M.font('zh', z)
                for b, v in ((8, .7), (2.5, .8)): k.drawString(s_, x, 1012, fo, M.skia.Paint(AntiAlias=True, Color=M.col('#050403', v * a), Style=M.skia.Paint.kStrokeAndFill_Style, StrokeWidth=5, MaskFilter=M.skia.MaskFilter.MakeBlur(M.skia.kNormal_BlurStyle, b)))
                k.drawString(s_, x, 1010, fo, M.paint('white', a))
def shown(q): return re.sub('[，。]$', '', q)              # a caption doesn't need the comma or the full stop that ends it
film.captions = captions


# ---------- the shots that differ
ORIGINAL = dict(SCENES)
def scene(name): return lambda fn: SCENES.__setitem__(name, fn) or fn
PAPER = dict(mat='paper', light=(.35, .1, .85), cam=(0, 0, .02, 1.), seed=22.)


@scene('title')
def title(s, u):
    body([(180, 210), (560, 120), (1100, 150), (1640, 110), (1790, 380), (1730, 760), (1300, 850), (760, 810), (330, 860), (130, 560)])
    small, big = script.TITLE; z = min(170, 1100 / len(small)); x = 960 - z * 1.06 * (len(small) - 1) / 2
    for i, ch in enumerate(small): M.carve(f'{ch}@kaib', x + z * 1.06 * i, 300, z, prog=ease(u, .5 + .24 * i, 1. + .24 * i), stain=.8)
    n = len(big); Z = min(390, 1300 / n); X = 960 - Z * 1.0 * (n - 1) / 2
    for i, ch in enumerate(big): M.carve(f'{ch}@kaib', X + Z * 1.0 * i, 590, Z, prog=ease(u, 2.1 + .6 * i, 3. + .6 * i), stain=.8)
    return dict(mat='bone', light=(lerp(.1, .75, ease(u, 0, s.dur)), .15, .45), cam=(0, 0, .10, 1 + .02 * u), seed=5.)


# 苗 is the part they share. 犭 leans over it, so characters are taken apart stroke by stroke here, not with a straight cut.
_field = M.field
@functools.lru_cache(None)
def field_(n):
    """猫@kai#0 is the left part of 猫 and 猫@kai#1 the right one; any other name is as before."""
    if '#' not in n: return _field(n)
    from scipy.ndimage import distance_transform_edt as edt, label as parts
    n, side = n.split('#'); d = _field(n); lab, k = parts(d > 0); left = [i for i in range(1, k + 1) if np.where(lab == i)[1].mean() < .46 * M.G]; mine = np.isin(lab, left) if side == '0' else (lab > 0) & ~np.isin(lab, left)
    _, (iy, ix) = edt(lab == 0, return_indices=True); near = mine[iy, ix]; return np.where(near, d, -edt(~mine).astype('f4') / M.G).astype('f4')
M.field = field_
def split(ch, x, y, z, apart=0., a=1., red=1., blue=1.): glyph(f'{ch}@kai#0', x - 130 * apart, y, z, 'red', a * red); glyph(f'{ch}@kai#1', x + 130 * apart, y, z, 'blue', a * blue)
A.split = B.split = split
DOG, FUR = '#7a5230', '#3b3431'
def sprout(x, y, k, u, grow=1., color='blue'):
    """A seedling in ink: two leaves on a stem, in the colour of sound."""
    with at(x, y, k, .05 * math.sin(u * 2.1)):
        line([(0, 0), (5, -70), (-3, -150)], 13, color, 1, grow); g = ease(grow, .45, 1.)
        for q in (-1, 1):
            if g > 0: shape([(0, -140), (q * 40 * g, -200 * g - 10), (q * 118 * g, -232 * g), (q * 104 * g, -172), (q * 50 * g, -138)], color); line([(0, -142), (q * 50 * g, -182), (q * 100 * g, -218)], 3, 'paper', .5 * g)
def field(x, y, n, u, a=1.):
    """Furrows with young rice in rows."""
    for r in range(3):
        yy = y + 62 * r; line([(x - 330 - 26 * r, yy), (x + 330 + 26 * r, yy)], 5, 'brown', .55 * a)
        for i in range(n): xx = x - 300 - 24 * r + (600 + 48 * r) * i / (n - 1); [line([(xx, yy), (xx + q * 9, yy - 24), (xx + q * 20 + 3 * math.sin(u * 2 + i), yy - 42 - 4 * r)], 5, 'green', .95 * a) for q in (-1, 0, 1)]
def dog(x, y, k, u, a=1.):
    """A dog, side view, very pleased to be here."""
    with at(x, y, k):
        [line([(q, 60), (q + 7 * math.sin(u * 7 + q), 178)], 27, DOG, a) for q in (-118, -78, 66, 104)]
        w = .5 * math.sin(u * 13); line([(-140, -20), (-190, -70), (-190 - 46 * math.cos(1 + w), -86 - 60 * math.sin(1 + w))], 21, DOG, a)
        shape([(-150, 40), (-140, -40), (-40, -62), (70, -58), (130, -20), (136, 50), (70, 84), (-100, 84)], DOG, a)
        shape([(70, -20), (92, -120), (140, -172), (206, -168), (246, -132), (306, -118), (310, -86), (252, -66), (196, -60), (150, 10)], DOG, a); shape([(120, -160), (150, -172), (150, -100), (118, -62), (96, -92)], '#573617', a)
        dot(208, -134, 8, 'black', a); dot(306, -108, 13, 'black', a); shape([(238, -70), (268, -72), (264, -34 + 5 * math.sin(u * 9)), (246, -34 + 5 * math.sin(u * 9))], 'red', a); line([(112, -44), (150, -20), (166, -8)], 13, 'red', a)
def cat(x, y, k, u, mouth=0., cross=0., look=0., a=1., tail=1.):
    """A sitting cat, from the front. mouth: how far it is open. cross: how it takes the news."""
    with at(x, y, k):
        tail and line([(96, 250), (190, 236), (236, 160), (214, 78 + 16 * math.sin(u * (2.2 + 3 * cross))), (240 + 14 * math.sin(u * (2.2 + 3 * cross)), 26)], 34, FUR, a)
        shape([(-128, 268), (-136, 130), (-92, 10), (0, -26), (92, 10), (136, 130), (128, 268)], FUR, a); shape([(-52, 262), (-56, 120), (0, 60), (56, 120), (52, 262)], '#e9dfca', a); [shape(ell(q * 62, 262, 46, 24), '#e9dfca', a) for q in (-1, 1)]
        e = 1 - .42 * cross                                 # ears go flat
        for q in (-1, 1): shape([(q * 36, -152), (q * (92 + 40 * cross), -176 - 82 * e), (q * 128, -96)], FUR, a, False); shape([(q * 60, -158), (q * (90 + 32 * cross), -176 - 46 * e), (q * 110, -118)], '#c98d84', a, False)
        shape(ell(0, -92, 134, 108), FUR, a); shape([(-66, -46), (-30, -84), (0, -66), (30, -84), (66, -46), (44, -2), (0, 10), (-44, -2)], '#e9dfca', a)
        for q in (-1, 1):
            o = 27 * (1 - .62 * cross) * (1 if (u * .31 + .2) % 1 > .035 else .12); shape(ell(q * 58, -108, 29, o), '#d9b13b', a); shape(ell(q * 58 + 11 * look, -108, 8, o * .92), 'black', a)
            if cross > 0: line([(q * 92, -142), (q * 30, -142 + 28 * cross)], 13, FUR, a)
            [line([(q * 54, -44 + 13 * j), (q * 158, -62 + 27 * j)], 3, 'black' if j == 9 else '#8b827a', .9 * a) for j in range(3)]
        shape([(-13, -68), (13, -68), (0, -52)], '#b3564e', a, False)
        if mouth > .03: shape(ell(0, -28 + 9 * mouth, 22 + 7 * mouth, 5 + 24 * mouth), '#5b1c1a', a); shape(ell(0, -16 + 18 * mouth, 14, 11 * mouth), '#c9645c', a)
        else: line([(-26, -38 + 9 * cross), (-10, -34 - 6 * cross), (0, -48), (10, -34 - 6 * cross), (26, -38 + 9 * cross)], 5, 'black', a)
def meow(u, t, d=.62): return math.sin(math.pi * ramp(u, t, t + d)) ** .7 if t < u < t + d else 0.


@scene('machine')
def machine(s, u):
    two, P, Q, tog, li, C = s.cap(0, 1), s.line(1)[0], s.line(2)[0], s.cap(2, 2), s.cap(2, 3), s.line(3)[0]; sheet_(); snd = s.cap(1, 1)
    if u < Q - .1:                                          # as in the original: two parts that click together
        for i, t in enumerate((s.cap(0, 0) + .5, two)):
            k = pop(u, t - .3, .45); x = 640 + i * 640; r = .15 * math.sin(u * 1.4 + i * math.pi); c = 'red' if i == 0 else 'blue'
            with at(x, 430, max(k, .001), r * .25): rect(-230, -230, 460, 460, c, .95, 26); rect(-206, -206, 412, 412, 'paper', 1, 16); [rect(230 if i == 0 else -270, -60 + 80 * j, 40, 40, c, .95) for j in (0, 1)]
        label('MEANING', '意思', 640, 450, 100, ease(u, P, P + .3), 'red'); label('SOUND', '读音', 1280, 450, 100, ease(u, snd, snd + .3), 'blue'); u > snd and waves(1550, 430, u)
    elif u < C - .1:
        wm = s.cap(2, 1); k = ease(u, tog - .1, tog + .5); a = 1 - k; m = ease(u, li - .2, li + .5)
        if k < 1:
            glyph('犭@kai', lerp(620, 860, k), 400, 460 * lerp(1, .8, k), 'red', a * ease(u, wm - .1, wm + .3)); glyph('苗@kai', lerp(1300, 1060, k), 400, 430 * lerp(1, .8, k), 'blue', a * ease(u, Q, Q + .4))
            g = ease(u, Q + .3, Q + 1.3) * a; g > 0 and sprout(1650, 640, .95, u, g); label('miáo', '禾苗', 1300, 730, 70, a * ease(u, Q + .2, Q + .5), 'blue', zc='blue')
            d = a * ease(u, wm + .3, wm + .7); d > 0 and dog(280, 560, .74, u, d); label('dog', '狗', 620, 745, 80, a * ease(u, wm + .1, wm + .4), 'red')
        if k > 0:
            split('猫', lerp(960, 560, m), 410, lerp(640, 560, m), 0, k); label('māo', '猫', lerp(1420, 560, m), lerp(430, 745, m), 84, ease(u, tog + .4, tog + .7) * (1 - m), 'black', zc='red')
            if m > 0:                                       # it calls itself by its name
                w = max(meow(u, li + .5 + 1.15 * i, .8) for i in range(4)); cat(1240, 470, .98, u, w, a=m); w > .15 and waves(1420, 400, u, clamp(w * 1.4))
                label('Li', '《本草纲目》：“其名自呼”', 560, 760, 48, ease(u, li + .5, li + .9), 'black')
    else:
        split('猫', 520, 420, 560); no, sees = ease(u, s.cap(3, 1), s.cap(3, 1) + .3), ease(u, s.cap(3, 1) + .6, s.cap(3, 1) + 1.2)      # what it does not mean, and who must not hear of it
        field(1330, 640, 11, u); dog(1330, 470 - 8 * abs(math.sin(u * 5)), .92, u)
        line([(1060, 230), (1600, 760)], 26, 'red', .9, no); line([(1600, 230), (1060, 760)], 26, 'red', .9, ease(u, s.cap(3, 1) + .25, s.cap(3, 1) + .55))
        if sees > 0:
            with at(900, lerp(1190, 648, sees), 1): cat(0, 0, .74, u, 0, ease(u, s.cap(3, 1) + 1.9, s.cap(3, 1) + 2.4), look=ease(u, s.cap(3, 1) + 1.4, s.cap(3, 1) + 1.7), tail=0)
    return PAPER


FAMILY = (('喵', '口 + 苗', 'miāo'), ('瞄', '目 + 苗', 'miáo'), ('描', '手 + 苗', 'miáo'))
def microphone(x, y, k=1.):
    with at(x, y, k): line([(0, 260), (0, -10)], 13, 'black'); line([(0, -10), (76, -58)], 11, 'black'); shape(ell(104, -76, 44, 30, rot=.5), 'black'); rect(-90, 252, 180, 18, 'black')
@scene('voice')
def voice(s, u):
    P, Q = s.line(1)[0] - .2, s.line(2)[0] - .2; sheet_()
    if u < P:
        for i, (ch, zh, py) in enumerate(FAMILY): t = s.cap(0, i); k = ease(u, t + .1, t + .5); split(ch, 420 + i * 540, 400, 420, .35 * (1 - ease(u, t + .7, t + 1.2)), k); label(py, '', 420 + i * 540, 715, 66, ease(u, t + .6, t + .9), 'blue'); words(zh, 420 + i * 540, 790, 52, 'red', ease(u, t + .6, t + .9), 'zh')
    elif u < Q:                                             # the cat opens its mouth; somebody else does the talking
        h = s.cap(1, 1); k = ease(u, h - .2, h + .3); [split(ch, lerp(420 + i * 540, 330 + i * 250, k), lerp(400, 230, k), lerp(420, 190, k), 0, 1, lerp(1, .28, k)) for i, (ch, *_) in enumerate(FAMILY)]
        if k > 0:
            v = u - h; w = max(meow(v, .45 + .95 * i, .7) for i in range(8)); hop = 12 * abs(math.sin(v * math.pi / .6))
            cat(1580, 480, 1.02 * k, u, w, look=-.8 * (w < .1)); rect(1310, 330, 20, 460, 'brown', k); rect(1190, 330, 260, 18, 'brown', k)
            for j in range(5): shape([(1194 + 50 * j, 344), (1246 + 50 * j, 344), (1244 + 52 * j + 5 * math.sin(u * 1.3 + j), 780), (1190 + 52 * j + 5 * math.sin(u * 1.3 + j), 780)], '#8f2f27' if j % 2 else '#a63a30', k, False)
            sprout(1034, 780 - hop, 1.25 * k, u); microphone(752, 520, k); text('苗！', 1034, 440, 110, 'blue', clamp(w * 1.6) * k, 'kaib')
        label('HIRED', '专职配音', 470, 560, 92, k, 'black')
    else:
        p2, p3 = s.cap(2, 1), s.cap(2, 2)
        for i in range(100): k = pop(u, Q + .006 * i, .25); x, y = 330 + (i % 10) * 62, 180 + (i // 10) * 62; r = i < 82; rect(x - 24 * k, y - 24 * k, 24 * k, 48 * k, 'red' if r else 'grey', .95 if r else .35); rect(x, y - 24 * k, 24 * k, 48 * k, 'blue' if r else 'grey', .95 if r else .35)
        label('HALF A SOUND', '一半是声音', 1400, 380, 96, ease(u, p3 - .1, p3 + .2), 'blue'); label('HALF A HINT', '一半是提示', 1400, 580, 96, ease(u, s.cue('hint') - .3, s.cue('hint')), 'red')
    return PAPER


CHOICE = '猫毛冒帽茂矛貌锚'
@scene('typing')
def typing(s, u):
    P, snd, shows, ch, Q = s.line(1)[0] - .2, s.cap(1, 0), s.cap(1, 1), s.cap(1, 2), s.line(2)[0]
    if u < P: return ORIGINAL['typing'](s, u)
    sheet_(); hits = [snd + 1. + .35 * i for i in range(3)]; typed = ''.join(c for c, t in zip('mao', hits) if u > t + .05); pick = u > ch + .8
    rect(260, 130, 1400, 130, '#1d2740', 1, 16); text('猫' if pick else typed, 310, 222, 88, 'white', 1, 'kai' if pick else 'head', 'l')
    if not pick and math.sin(u * 7) > 0: rect(320 + tw(typed, 88), 155, 5, 80, '#e9c98a')
    [B.key(c, 760 + 200 * i, 700, 150, bump(u, t, t + .2, .06)) for i, (c, t) in enumerate(zip('MAO', hits))]
    for i, g in enumerate(CHOICE):
        k = pop(u, shows + .06 * i, .25); x = 345 + i * 176; sel = i == 0 and u > ch + .4
        if k > 0: rect(x - 76, 330, 152, 200, '#e9c98a' if sel else '#26324f', 1, 14); glyph(f'{g}@kai', x, 415, 130 * k, '#1a2030' if sel else 'white'); text(str(i + 1), x, 512, 34, '#1a2030' if sel else '#8fa0c0')
    label('HALF A SOUND', '一半是声音', 380, 690, 72, ease(u, Q, Q + .3)); label('HALF A HINT', '一半是提示', 1540, 690, 72, ease(u, s.cue('hint') - .3, s.cue('hint'))); return dict(mat='screen', light=(.5, .5, .8), cam=(0, 0, 0, 1.))


def duckling(x, y, k, u, a=1.):
    """The duck of the messages: yellow, seen from the side."""
    with at(x, y, k, .05 * math.sin(u * 3)):
        shape([(-190, 10), (-214, -52), (-120, -30), (-10, -34), (40, -70), (150, -40), (150, 40), (90, 104), (-40, 120), (-150, 84)], '#f4c542', a); dot(92, -110, 88, '#f4c542', a)
        shape([(160, -128), (232, -112), (240, -92), (166, -80)], '#ef8a2c', a); shape([(-110, 10), (-20, -10), (50, 20), (10, 70), (-80, 66)], '#dba52c', a); dot(116, -132, 12, '#2a1c08', a); dot(120, -136, 4, 'white', a)
def catface(x, y, r, a=1.):
    [shape([(x + q * r * .30, y - r * .72), (x + q * r * .92, y - r * 1.28), (x + q * r * .96, y - r * .30)], '#f4c542', a, False) for q in (-1, 1)]; dot(x, y, r, '#f4c542', a)
    [dot(x + q * r * .38, y - r * .12, r * .12, '#3a2a10', a) for q in (-1, 1)]; shape([(x - r * .12, y + r * .16), (x + r * .12, y + r * .16), (x, y + r * .30)], '#b3564e', a, False)
    line([(x - r * .28, y + r * .40), (x - r * .12, y + r * .50), (x, y + r * .32), (x + r * .12, y + r * .50), (x + r * .28, y + r * .40)], r * .07, '#3a2a10', a); [line([(x + q * r * .55, y + r * (.16 + .2 * j)), (x + q * r * 1.15, y + r * (.06 + .28 * j))], r * .05, '#3a2a10', a) for q in (-1, 1) for j in (0, 1)]
@scene('emoji')
def emoji(s, u):
    P, d1, Q, C, eye, bad = s.line(1)[0] - .2, s.cap(1, 1), s.line(2)[0], s.line(3)[0] - .2, s.cue('eye'), s.cap(3, 2); look = dict(mat='screen', light=(.5, .5, .8), cam=(0, 0, 0, 1.))
    if u < P: return ORIGINAL['emoji'](s, u)
    sheet_()
    if u < C:                                               # because of / my cat / I / the day after tomorrow / perhaps / come
        x = [320 + i * 256 for i in range(6)]; k = [ease(u, d1 + .1 + .55 * i, d1 + .3 + .55 * i) for i in range(6)]; rect(170, 250, 1580, 330, '#26324f', 1, 60)
        text('?', x[0], 480, 190, '#e9c98a', k[0]); k[1] > 0 and catface(x[1], 428, 78, k[1])
        dot(x[2], 380, 40, 'white', k[2]); shape([(x[2] - 66, 500), (x[2] - 46, 432), (x[2] + 46, 432), (x[2] + 66, 500)], 'white', k[2])
        for q in (0, 1): rect(x[3] - 80 + 60 * q, 350 + 26 * q, 112, 116, 'white', k[3], 12); rect(x[3] - 80 + 60 * q, 350 + 26 * q, 112, 34, 'red', k[3], 10)
        text('+2', x[3] + 34, 482, 60, '#1a2030', k[3]); B.face_(x[4], 420, 74, k[4], 2); line([(x[5] - 80, 420), (x[5] + 60, 420)], 14, 'white', k[5]); line([(x[5] + 20, 380), (x[5] + 66, 420), (x[5] + 20, 460)], 14, 'white', k[5], smooth=False)
        label('delivered', '已送达，未看懂', 960, 700, 72, ease(u, Q - .1, Q + .2)); return look
    b, k = ease(u, C + .1, C + .5), pop(u, eye - .1, .4); rect(330, 250, 760, 340, '#2f7d4f', b, 60); text('来', 490, 490, 210, 'white', b, 'zh'); k > 0 and duckling(836, 438, .86 * k, u)
    label('= I', '= 来呀', 1420, 440, 150, ease(u, eye + .5, eye + .9)); label('A PUN', '谐音梗', 960, 690, 92, ease(u, bad - .1, bad + .2), '#e9c98a'); return look
