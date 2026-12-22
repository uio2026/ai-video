"""The shots from the drifting sounds to the end."""
import math
import matter as M
from matter import W, H, at, bump, carve, clamp, dot, ease, ell, glyph, inn, lerp, line, noise, on, out, pop, ramp, rect, rnd, scratch, shape, text, tw
from scenes import SCENES, body, cjk, crosshalberd, fragment, label, lead, plastron, scene, sheet_, slips, split, turtle, waves
SLAB = [(120, 150), (760, 90), (1460, 120), (1810, 280), (1790, 740), (1200, 835), (520, 815), (110, 690)]
PAPER = dict(mat='paper', light=(.35, .1, .85), cam=(0, 0, .02, 1.))
def type_(ch, x, y, z, a=1., lift=1., f='tc', color='#0d0c0c'):
    """A piece of metal type: a block with its character standing up on it."""
    with on('cut'): rect(x - z / 2, y - z / 2, z, z, 'raise', .55 * a * lift, z * .04); text(ch, x, y + z * .30, z * .80, 'raise', .45 * a, f)
    text(ch, x, y + z * .30, z * .80, color, .9 * a, f)


@scene
def drift(s, u):
    A, B, C, D = s.line(1)[0] - .2, s.line(2)[0] - .2, s.line(3)[0], s.line(4)[0] - .2; ap = s.cap(1, 2)
    if u < A:                                               # sounds that people go on changing
        sheet_()
        for i in range(9): x = 260 + i * 175; y = 430 + 60 * math.sin(i * 1.3 + u * .5); k = ease(u, .3 + .16 * i, .7 + .16 * i); old = i / 8; shape(ell(x, y - 60, 40, 48), 'blue', .25 + .7 * old * k); shape([(x - 62, y + 100), (x - 44, y + 10), (x + 44, y + 10), (x + 62, y + 100)], 'blue', .25 + .7 * old * k); waves(x + 48, y - 56, u + i * .3, k)
        label('3,000 years of talking', '说了三千年的话', 960, 730, 62, ease(u, s.cap(0, 2) - .1, s.cap(0, 2) + .3), 'black', zc='red'); return PAPER
    if u < B:
        sheet_(); d = ease(u, ap, ap + 1.6); g, j = s.cue('gōng'), s.cue('jiāng'); split('江', 960, 400, 520, 0, ease(u, A + .1, A + .5)); label('water', '水', 620, 300, 60, ease(u, s.cue('water'), s.cue('water') + .3), 'red', zc='red')
        label('gōng', '工', lerp(820, 420, d), 740, 78, ease(u, g - .1, g + .2), 'blue', zc='blue'); label('jiāng', '江', lerp(1100, 1500, d), 740, 78, ease(u, j - .1, j + .2), 'black', zc='red'); line([(lerp(920, 520, d), 715), (lerp(1000, 1390, d), 715)], 5, 'red', .8 * ease(u, s.cap(1, 1), s.cap(1, 1) + .4), dash=(16, 5 + 18 * d) if d > .02 else None); return PAPER
    if u < D:                                               # knight
        sheet_(); w = 'KNIGHT'; z = 270; x0 = 960 - tw(w, z) / 2; quiet = ease(u, C - .2, C + .5); ev = s.line(2)[0] + 1.9
        for i, ch in enumerate(w): k = ease(u, B + .1 + .06 * i, B + .4 + .06 * i); mute = ch in 'KG' or i == 4; hop = 26 * bump(u, ev + .22 * i, ev + .3 + .22 * i, .12); text(ch, x0 + tw(w[:i], z), 430 - hop, z, 'red' if mute and quiet > .5 else 'black', k * (1 - .62 * quiet * mute), al='l')
        gx = lerp(960, 2300, inn(u, C + .1, C + 1.8)); y = 760 - 16 * abs(math.sin(u * 7)); a = ease(u, B + .3, B + .7)
        with at(gx, y - 60, .42, .06 * math.sin(u * 7)):                                   # the knight, who leaves
            shape([(-230, 60), (-190, -40), (0, -60), (160, -90), (230, -200), (300, -190), (330, -110), (270, -90), (200, 60), (60, 100), (-190, 100)], '#5a4633', a); [line([(q, 80), (q + 34 * math.sin(u * 14 + q), 230)], 28, '#5a4633', a) for q in (-170, -90, 80, 160)]; shape([(-50, -50), (-60, -230), (60, -230), (60, -50)], 'grey', a); shape(ell(0, -290, 62, 70), 'grey', a); rect(-20, -306, 90, 16, 'black', a); line([(70, -160), (420, -330)], 12, 'black', a); shape([(-10, -360), (-50, -430), (30, -450), (40, -370)], 'red', a)
        u > C + 1.9 and label('…', '', 960, 700, 110, ease(u, C + 2., C + 2.4), 'black'); return PAPER
    sheet_(); f = s.cap(4, 1); glyph('工@kai', 560, 420, 420, 'blue', ease(u, D, D + .4)); k = ease(u, f - .1, f + .3)
    with at(1250, 430, 1, .02 * math.sin(u * 2)): shape([(-330, -170), (330, -170), (330, 130), (-120, 130), (-220, 220), (-190, 130), (-330, 130)], 'white', k, False); line([(-330, -170), (330, -170), (330, 130), (-120, 130), (-220, 220), (-190, 130), (-330, 130), (-330, -170)], 6, 'blue', k, smooth=False); text('try “gong”?', 0, -30, 100, 'blue', k); text('大概念“工”吧？', 0, 70, 62, 'blue', k, 'zh')
    return PAPER


@scene
def bronze(s, u):
    A, B, cor, fat, sun = s.line(1)[0] - .2, s.line(2)[0] - .3, s.cue('corners') - .6, s.cap(2, 1), s.cap(2, 2)
    if u < A: k = u / A; body(SLAB); [carve(f'{g}-oracle', 480 + i * 480, 430, 330, stain=.7) for i, g in enumerate('日馬魚')]; return dict(mat='bone', light=(lerp(.2, .7, k), .1, .45), cam=(0, 0, .10, 1.03), seed=31.)
    if u < B:
        body(SLAB); carve('日-oracle', 700, 430, 500, prog=ease(u, A + .2, A + 1.8), stain=.75); label('SUN, on bone', '日 · 甲骨', 1370, 400, 64, ease(u, A + .5, A + .9)); k = ease(u, cor, cor + .3)
        with on('top'): [line([(700 + a * 215 + a * 44 * c0, 430 + b * 170 + b * 44 * c1) for c0, c1 in ((-.9, .9), (.9, .9), (.9, -.9))], 7, 'red', k, smooth=False) for a in (-1, 1) for b in (-1, 1)]
        return dict(mat='bone', light=(.4, .1, .45), cam=(0, 0, .10, 1.03), seed=32.)
    v = u - B; sheet_(); pour = ease(v, .5, 2.2); hot = pour * (1 - ease(v, 2.4, 4.4)); m = ease(u, sun - .1, sun + .5)
    for i, g in enumerate('日馬魚'):
        x, y, z = 480 + i * 480, 430, 380 * (1 + .12 * m * (i == 0))
        with on('cut'): glyph(f'{g}-bronze', x, y, z, 'heat', .95 * hot, prog=pour); glyph(f'{g}-bronze', x, y, z, 'raise', pour * (1 - .5 * m * (i > 0)), prog=pour, bold=.004)
        glyph(f'{g}-bronze', x, y, z, '#d9a14a', .55 * pour * (1 - .7 * m * (i > 0)), prog=pour)
    label('SUN, in bronze', '日 · 青铜', 480, 750, 58, ease(u, sun - .1, sun + .3)); return dict(mat='bronze', light=(.15 + .5 * ramp(v, 0, 8), .1, .42), lcol=(1.25, 1.1, .9), cam=(0, 0, .06, 1.03), seed=33.)


HORSES = ('馬-bronze-warring', '馬-bronze-warring-2', '馬-bronze-warring-3', '馬-silk', '馬-silk-2', '馬-slip', '馬-ancient')
@scene
def qin(s, u):
    A, wt, ax, ho, B, day = s.line(1)[0] - .3, s.cue('weights'), s.cue('axles'), s.cap(1, 2), s.line(2)[0] - .1, s.cap(2, 1)
    if u < A:                                               # one horse breaks into seven
        fall = s.cap(0, 0) + 1.2; tiles = []
        for i, h in enumerate(HORSES):
            t = s.cap(0, 1) + .22 * i; m = out(u, fall + .04 * i, fall + .9 + .04 * i); fx, fy = (340 + (i % 4) * 413, 235) if i < 4 else (547 + (i - 4) * 413, 610); cx, cy = 960 + (i % 4 - 1.5 + .5 * (i > 3)) * 190, 420 + (90 if i > 3 else -90); x, y = lerp(cx, fx, m), lerp(cy, fy, m); w, q = lerp(94, 175, m), lerp(89, 165, m)
            body([(x - w, y - q), (x + w, y - q), (x + w, y + q), (x - w, y + q)], False); glyph(h, x, y, 270, 'black', ease(u, t, t + .3))
        glyph('馬-bronze', 960, 420, 380, 'black', ease(u, .1, .5) * (1 - ease(u, fall, fall + .3))); return dict(mat='bamboo', light=(.45, .05, .6), cam=(0, 0, .06, 1.), seed=34., thick=8)
    if u < wt - .3:                                         # a stone lands
        k = inn(u, A, A + .35); y = lerp(-420, 430, k); body([(480, y - 250), (1440, y - 250), (1440, y + 250), (480, y + 250)], False)
        with on('cut'): text('221 BC', 960, y + 40, 260, 'raise', 1, 'head')
        text('221 BC', 960, y + 40, 260, '#d8c9a4', .75, 'head'); text('公元前221年', 960, y + 170, 92, '#d8c9a4', .9, 'zh'); return dict(mat='stone', light=(.45, .05, .42), lcol=(1.35, 1.2, 1.), cam=(10 * math.exp(-max(0, u - A - .35) * 8) * (u > A + .35) * math.sin(u * 80), 0, .10, 1.), seed=35.)
    if u < B:
        for w_, x, en, zh in ((wt, 420, 'WEIGHTS', '度量衡'), (ax, 960, 'AXLES', '车轨'), (ho, 1500, 'THE HORSE', '马')):
            k = out(u, w_ - .3, w_ + .05); y = lerp(-500, 420, k); body([(x - 210, y - 230), (x + 210, y - 230), (x + 210, y + 230), (x - 210, y + 230)], False); label(en, zh, x, 740, 58, ease(u, w_, w_ + .3))
            with on('cut'):
                if x == 420: shape([(x - 90, y + 110), (x - 110, y - 10), (x - 60, y - 80), (x + 60, y - 80), (x + 110, y - 10), (x + 90, y + 110)], 'carve'); line(ell(x, y - 110, 40, 34) + [ell(x, y - 110, 40, 34)[0]], 16, 'carve')
                if x == 960: [line(ell(x + q * 110, y, 74, 74) + [(x + q * 110 + 74, y)], 15, 'carve') or [line([(x + q * 110, y), (x + q * 110 + 70 * math.cos(j * math.tau / 8 + u), y + 70 * math.sin(j * math.tau / 8 + u))], 8, 'carve') for j in range(8)] for q in (-1, 1)]; line([(x - 110, y), (x + 110, y)], 18, 'carve')
            x == 1500 and carve('馬-seal', x, y, 340, stain=0)
        return dict(mat='stone', light=(.45, .05, .42), lcol=(1.35, 1.2, 1.), cam=(9 * math.exp(-max(0, u - ho) * 8) * (u > ho) * math.sin(u * 80), 0, .10, 1.), seed=35.)
    sheet_(); carve('馬-seal', 700, 430, 640, prog=ramp(u, B + .2, s.dur + 1.2), stain=0); label('SEAL SCRIPT', '小篆', 1370, 380, 90, ease(u, B + .1, B + .4)); label('still going…', '还没写完……', 1370, 580, 58, ease(u, day, day + .3)); return dict(mat='stone', light=(.5, .05, .42), lcol=(1.4, 1.25, 1.05), cam=(0, 0, .10, 1.03), seed=36.)


@scene
def clerk(s, u):
    A, B, sun, leg, C, D = s.line(1)[0] - .2, s.line(2)[0] - .2, s.cap(2, 1), s.cap(2, 2), s.line(3)[0] - .2, s.line(4)[0] - .3
    if u < A:                                               # a night shift: a desk, a lamp and a pile
        slips(16); k = ease(u, .2, .9)
        for i in range(3): x = 480 + i * 480; [shape([(x - 150, 780), (x - 120, 560), (x + 120, 560), (x + 150, 780)], '#2a2017', k), shape(ell(x, 470, 62, 74), '#2a2017', k), shape([(x - 60, 420), (x - 40, 360), (x + 40, 360), (x + 60, 420)], '#2a2017', k), line([(x + 90, 620), (x + 140, 640 + 26 * math.sin(u * (9 + 2 * i))), (x + 170, 700 + 26 * math.sin(u * (9 + 2 * i)))], 16, '#2a2017', k)]
        [glyph(f'{g}@kai', 1770, 170 + i * 110, 92, 'black', .7) for i, g in enumerate('回家回家')] if u > s.cap(0, 1) else None; return dict(mat='bamboo', light=(.5, -.05, .5), cam=(0, 0, .06, 1.02), seed=38., lcol=(1.1, .9, .6))
    if u < C:
        slips(12); t0 = s.cap(1, 1); ks = ease(u, sun - .1, sun + .9); kh = ease(u, leg - .2, leg + .9); sw = ease(u, A + .1, A + 1.5)
        glyph('日-seal', 560, 440, 470, 'black', prog=sw, to='日@kai', k=ks); glyph('馬-seal', 1330, 440, 560, 'black', prog=sw, to='馬@kai', k=kh); label('SUN', '日', 560, 770, 58, ease(u, sun, sun + .3)); label('HORSE', '馬', 1330, 770, 58, ease(u, leg, leg + .3)); e = ease(u, leg + 1.1, leg + 1.5)
        with on('top'): [line(ell(1238 + 64 * i, 605, 34, 40) + [ell(1238 + 64 * i, 605, 34, 40)[0]], 6, 'red', e) for i in range(4)]
        return dict(mat='bamboo', light=(.35 + .2 * ramp(u, A, C), .05, .55), cam=(0, 0, .06, 1.02), seed=39.)
    if u < D:
        slips(12); [glyph(f'{g}-seal', 330 + i * 252, 270, 200, 'black', ease(u, C + .05 * i, C + .3 + .05 * i), to=f'{g}@kai', k=ease(u, C + .3 + .16 * i, C + .8 + .16 * i)) for i, g in enumerate('日月山水雨木')]; n = s.cap(3, 1)
        glyph('龜-seal', 960, 610, 370, 'black', ease(u, n - .1, n + .3)); return dict(mat='bamboo', light=(.5, .05, .55), cam=(0, 40 * ease(u, n, n + 1.), .06, 1.02 + .10 * ease(u, n, n + 1.2)), seed=39.)
    slips(12); [glyph(f'{g}@kai', 420 + (i % 3) * 210, 280 + (i // 3) * 230, 170, 'black') for i, g in enumerate('日馬山水雨木')]; n = s.cap(4, 1); turtle('龜-seal', 1450, 450, 480, u, walk=0, layer='black'); label('THE MEETING', '开会', 630, 720, 58, ease(u, D + .2, D + .6)); label('?', '', 1450 + 220, 260, 130 * pop(u, n + .6, .3) + 1, float(u > n + .6)); return dict(mat='bamboo', light=(lerp(.35, .76, ease(u, n - .3, n + .5)), .15, .45), cam=(0, 0, .06, 1.02), seed=39.)


@scene
def book(s, u):
    num, B, C = s.cap(0, 2), s.line(1)[0] - .2, s.line(2)[0] - .2
    if u < B or u > C:
        sheet_(); gs = '日月山水火木金土人口手足目耳心女子魚鳥馬牛羊犬虎龍龜雨雪風雲電石田禾米竹糸衣車舟門戶刀弓矢玉貝酉食行走言見角身長高大小天'
        for j in range(5):
            for i in range(12):
                n = j * 12 + i; k = ease(u, .4 + .05 * n, .7 + .05 * n) if u < B else 1; x = 1660 - i * 122; y = 170 + j * 142; line([(x + 61, 90), (x + 61, 810)], 2, 'red', .35) if j == 0 else None; glyph(f'{gs[n]}@kai', x, y, 106, 'black', k * (.85 if u < num or u > B else .22))
        if u < B: q = ramp(u, num, s.line(0)[1] - .1); label(f'{int(9353 * (1 - (1 - q) ** 3)):,}', '', 960, 500, 330, ease(u, num - .1, num + .1), 'red'); label('characters', '個字', 960, 640, 84, ease(u, num + .2, num + .5), 'red', zc='red')
        else: glyph('好@kai', 960, 440, 520, 'red', ease(u, C + 1., C + 1.3) * .93, prog=ease(u, C + 1., C + 2.))
        return PAPER
    un = s.cap(1, 1); d = ease(u, un - .3, un + 1.)                       # a field, and what is under it
    sheet_()
    with on('ink'):
        rect(-50, -50, W + 100, H + 100, '#d9c49a'); shape([(0, 330)] + [(i * 120, 330 + 8 * math.sin(i)) for i in range(18)] + [(W + 100, H), (0, H)], '#5b4128', smooth=False); [line([(20 + i * 38, 336), (20 + i * 38 + 12 * math.sin(u * 1.7 + i * .5), 262 - 22 * rnd(i))], 5, '#8a7a2c') for i in range(51)]
        ox = 200 + 90 * (u - B); shape([(ox - 90, 250), (ox - 80, 190), (ox + 60, 180), (ox + 120, 170), (ox + 150, 200), (ox + 110, 230), (ox + 80, 260)], '#3a2a1c'); [line([(ox + q, 250), (ox + q + 12 * math.sin(u * 6 + q), 326)], 15, '#3a2a1c') for q in (-70, -30, 40, 74)]; line([(ox + 130, 172), (ox + 150, 140)], 8, '#3a2a1c')
        for i in range(14): x, y = 170 + (i % 7) * 262 + 60 * (i // 7) + 30 * (rnd(i, 5) - .5), 490 + (i // 7) * 190 + 60 * (rnd(i, 6) - .5); a = d * (.75 + .25 * rnd(i)); shape(fragment(x, y, .22 + .10 * rnd(i, 1), i, i), '#d8c08c', a); glyph(f'{"雨貞卜月日王來馬羊木人女子水"[i]}-oracle', x, y, 74, '#4a2e16', a)
    label('+ 1,800 years', '再等一千八百年', 1420, 120, 66, ease(u, s.cue('eighteen') - .2, s.cue('eighteen') + .2), 'black', zc='red'); return dict(mat='paper', light=(.5, -.1, .85), cam=(0, 0, .02, 1.), seed=41.)


MORSE = {'7': '--...', '8': '---..', '9': '----.'}
COMMON = '的一是不了在人有我他這中大來上國個到說們為子和你地出道也時年得就那要下以生會自著去之過家學對可她里後小么心多天而能好都然沒日於起還發成事只作當想看文無開手十用主行方又如前所本見經頭面公同三已老從動兩長'
@scene
def press(s, u):
    A, room, B, num, C, sev = s.line(1)[0] - .2, s.cap(1, 1), s.line(2)[0] - .2, s.cap(2, 1), s.line(3)[0] - .2, s.cue('seven')
    if u < B:
        sheet_()
        if u < A: [type_(ch, 960 + (i - 1) * 330, 430, 270 * pop(u, .3 + .25 * i, .35) + 1, f='head') for i, ch in enumerate('ABC')]; return dict(mat='lead', lcol=(1.55, 1.42, 1.25), light=(.3, .05, .45), cam=(0, 0, .08, 1.02), seed=43.)
        z = ease(u, room - .2, room + 1.4)
        k = 1 - ease(u, room - .3, room)
        if u < room: [type_(ch, 420 + (i % 9) * 135, 260 + (i // 9) * 150, 118, k, f='head') for i, ch in enumerate('ABCDEFGHIJKLMNOPQRSTUVWXYZ')]; label('ONE BOX', '一盒', 960, 770, 60, ease(u, A + .5, A + .8) * k)
        else:
            q = 200 * math.pow(.22, z); nx, ny = int(W / q / 2) + 2, int(H / q / 2) + 2
            with on('cut'): [rect(960 + i * q - q * .46, 440 + j * q - q * .46, q * .92, q * .92, 'raise', .6) for j in range(-ny, ny + 1) for i in range(-nx, nx + 1)]
            [text(COMMON[(i * 7 + j * 31) % len(COMMON)], 960 + i * q, 440 + j * q + q * .28, q * .74, '#0d0c0c', .9, 'tc') for j in range(-ny, ny + 1) for i in range(-nx, nx + 1)]; label('ONE ROOM', '一整间屋子', 960, 450, 120, ease(u, room + 1., room + 1.4))
        return dict(mat='lead', lcol=(1.55, 1.42, 1.25), light=(.35 + .2 * ramp(u, A, B), .05, .45), cam=(0, 0, .08, 1.02), seed=43.)
    sheet_()
    if u < C:
        for i, (g, n) in enumerate((('馬', '7456'), ('雨', '7183'), ('龜', '7898'))): k = ease(u, num + .5 * i, num + .4 + .5 * i); x = 440 + i * 520; type_(g, x, 330, 260, ease(u, B + .3 + .15 * i, B + .6 + .15 * i)); label(n, '', x, 680, 130, k)
        a = 1 - ease(u, num - .3, num); label('·  —', '', 960, 700, 170, bump(u, B + .3, num, .2)); return dict(mat='lead', lcol=(1.55, 1.42, 1.25), light=(.4, .05, .45), cam=(0, 0, .08, 1.02), seed=44.)
    type_('龜', 420, 400, 440); step = (s.cap(3, 1) - .4 - sev) / 4
    for i, ch in enumerate('7898'):
        t = sev + i * step; k = ease(u, t - .05, t + .12); label(ch, '', 850 + i * 270, 390, 230, k); px = 850 + i * 270 - 92
        for j, m in enumerate(MORSE[ch]):
            w = 36 if m == '-' else 13; kk = ease(u, t + .10 * j, t + .06 + .10 * j)
            with on('top'): rect(px, 480, w, 14, 'white', kk, 7)
            px += w + 11
    label('easy to write', '总算好写了', 1255, 680, 66, ease(u, s.cue('easy') - .1, s.cue('easy') + .3)); return dict(mat='lead', lcol=(1.55, 1.42, 1.25), light=(.45, .05, .45), cam=(0, 0, .08, 1.02), seed=45.)


@scene
def typewriter(s, u):
    tray, ty, B, one, C = s.cap(0, 1), s.cap(0, 2), s.line(1)[0] - .2, s.cap(1, 1), s.cap(1, 2) - .2
    if u < B:
        sheet_(); q = 48; X = 960 + 700 * noise(u * .6, 3) * 1.6; Y = 420 + 300 * noise(u * .7, 9) * 1.5; hit = abs(math.sin(u * 3.2)) ** 8
        with on('cut'): [rect(24 + i * q, 14 + j * q, q - 7, q - 7, 'raise', .6) for j in range(18) for i in range(39)]
        [text(COMMON[(i * 11 + j * 37) % len(COMMON)], 24 + i * q + 20, 14 + j * q + 33, 32, '#0d0c0c', .85, 'tc') for j in range(18) for i in range(39)]
        if u > tray: i, j = round((X - 44) / q), round((Y - 34) / q); label('2,500', '个铅字', 1640, 250, 120, bump(u, tray + .6, ty + 3, .3)); 
        if u > ty:
            with on('top'): cx, cy = 24 + i * q + 20, 14 + j * q + 20; line([(cx - 34, cy - 34), (cx + 34, cy - 34), (cx + 34, cy + 34), (cx - 34, cy + 34), (cx - 34, cy - 34)], 6, 'red', smooth=False); line([(cx, cy + 40), (cx + 100, 1000)], 24, '#1b1a1a', .8)
        return dict(mat='lead', lcol=(1.55, 1.42, 1.25), light=(clamp(X / W, .2, .8), .15, .45), cam=(0, 0, .08, 1.04), seed=47.)
    found = ease(u, s.cue('turned') - .2, s.cue('turned') + .5); dark = ease(u, C, C + .6) * (1 - found); body([(480, 700), (520, 330), (640, 250), (1280, 250), (1400, 330), (1440, 700), (1380, 790), (540, 790)], False)      # one machine
    with on('cut'): rect(660, 160 + 60, 600, 90, 'raise', .9, 40); [rect(590 + (i % 12) * 63, 480 + (i // 12) * 66, 52, 54, 'raise', .9, 12) for i in range(48)]; rect(840, 350, 240, 80, 'carve', 1, 10)
    [glyph(f'{g}@kai', 880 + 53 * i, 390, 46, 'white', .8) for i, g in enumerate('明快打')]
    label('ONE KEYBOARD', '一个键盘', 960, 130, 64, bump(u, B + .5, one, .3)); label('MADE: 1', '共造：一台', 1660, 420, 74, ease(u, one, one + .3) * (1 - dark)); label('NEW YORK, a basement', '纽约，地下室', 960, 140, 66, found); return dict(mat='lead', light=(lerp(.35, .62, found), -.05, .40), lcol=tuple(q * (1 - .93 * dark) for q in (1.2, 1.12, 1.)), cam=(0, 0, .12, 1.), seed=48., bg=tuple(q * (1 - .9 * dark) for q in (.13, .11, .10)))


@scene
def simple(s, u):
    A, B, thr, C, old, D, ez, lost, both = s.cap(0, 1), s.line(1)[0] - .2, s.cap(0, 2), s.line(1)[0], s.cap(1, 1), s.line(2)[0] - .2, s.cap(2, 2), s.cap(2, 3) if len(s.lines[2]['caps']) > 3 else s.cue('something') - .1, s.cue('both') - .3; sheet_()
    if u < B:
        rows = '讓國難龍體點藝聽畫顯'; f = ease(u, thr + .8, thr + 2.4)
        for i, g in enumerate(rows): x, y = 360 + (i % 5) * 300, 270 + (i // 5) * 300; k = ease(u, .3 + .07 * i, .6 + .07 * i); glyph(f'{g}@kai', x + f * 260 * (rnd(i) - .2), y + inn(f, 0, 1) * 900 * (.7 + rnd(i, 1)), 230, 'black', k)
        if f > 0: label('OUT', '扔掉', 960, 430, 150, ease(f, .5, .9), 'red', zc='red')
        return PAPER
    if u < D:
        for i, (a_, b_) in enumerate((('馬', '马'), ('來', '来'), ('車', '车'), ('門', '门'))):
            x = 360 + i * 400; t = B + .5 + .35 * i; k = ease(u, t, t + .7); glyph(f'{a_}@kai', x, 270, 260, 'black', ease(u, B, B + .3)); line([(x, 420), (x, 490)], 7, 'red', k); k > 0 and line([(x - 20, 472), (x, 496), (x + 20, 472)], 7, 'red', k, smooth=False); glyph(f'{a_}@kai', x, 640, 260, 'red', k, to=f'{b_}@kai', k=k)
        return PAPER
    k = ease(u, D, D + .4); by = ease(u, both, both + .5); tip = .06 * math.sin(u * 1.5) * (1 - by)
    with at(960, 470, 1, tip): line([(-520, 0), (520, 0)], 14, 'black', k)
    line([(960, 470), (960, 790)], 18, 'black', k); rect(840, 780, 240, 18, 'black', k)
    for q, g, nm, zh, tx, tz, t in ((-1, '愛', 'FULL', '繁体', 'Something was lost.', '丢了点什么。', lost), (1, '爱', 'SIMPLIFIED', '简体', 'Easier to learn.', '更好学。', ez)):
        x = 960 + q * 520; y = 470 + q * 520 * tip; glyph(f'{g}@kai', x, y - 190, 340, 'black' if q < 0 else 'red', k); label(nm, zh, x, 560, 54, k, 'black', zc='red'); label(tx, tz, x, 720, 56, ease(u, t, t + .3), 'blue', zc='blue')
    return PAPER


@scene
def break_(s, u):
    A, sv, B = s.line(1)[0] - .2, s.cue('seven'), s.line(2)[0]; sheet_(); m = ease(u, sv - .5, sv + .5); hop = 60 * bump(u, B + .3, B + .7, .2)
    if u < A: glyph('龜@kai', 960, 430, 620 + 14 * u, 'black', ease(u, .2, .7)); return dict(PAPER, light=(.5, .2, .55))
    glyph('龜@kai', 960, 420 - hop, 620, 'black', to='龟@kai', k=m); label('16', '畫', 420, 480, 190, ease(u, A + .5, A + .8) * (1 - .75 * m), 'black', zc='red'); label('7', '画', 1500, 480, 190, m, 'red', zc='red')
    if u > B: [line([(960 + (330 + 60 * math.sin(i)) * math.cos(i * math.tau / 18), 420 + 330 * math.sin(i * math.tau / 18)), (960 + (330 + 60 * math.sin(i) + 60 * ramp(u, B + .3, B + .9)) * math.cos(i * math.tau / 18), 420 + (330 + 60 * ramp(u, B + .3, B + .9)) * math.sin(i * math.tau / 18))], 8, 'red', bump(u, B + .3, s.dur - .3, .3)) for i in range(18)]
    return PAPER


def key(ch, x, y, z, k=0.):
    with on('ink'): rect(x - z / 2, y - z / 2 + 8 * k, z, z, '#39455c', 1, 14); rect(x - z / 2 + 5, y - z / 2 + 8 * k + 3, z - 10, z - 16, '#56657f' if k < .5 else '#e9c98a', 1, 11); text(ch, x, y + z * .18 + 8 * k, z * .5, 'white' if k < .5 else '#1a2030', 1, 'head')
@scene
def typing(s, u):
    A, snd, shows, ch, B, same = s.line(1)[0] - .2, s.cap(1, 0), s.cap(1, 1), s.cap(1, 2), s.line(2)[0], s.cap(2, 1); sheet_()
    if u < A:
        for r_, row in enumerate(('QWERTYUIOP', 'ASDFGHJKL', 'ZXCVBNM')): [key(q, 500 + 102 * i + 48 * r_, 540 + 102 * r_, 92) for i, q in enumerate(row)]
        for i, q in enumerate([q for q in COMMON if M.face('pix').unicharToGlyph(ord(q))][:80]): t = 1.2 + .045 * i; k = ramp(u, t, t + .9); 0 < k < 1 and glyph(f'{q}@pix', 480 + (i * 137) % 980, lerp(-60, 480, k * k), 78, 'white', 1 - ramp(k, .85, 1))
        return dict(mat='screen', light=(.5, .5, .8), cam=(0, 0, 0, 1.))
    kM, kA = bump(u, snd + 1.0, snd + 1.2, .06), bump(u, snd + 1.35, snd + 1.55, .06); typed = 'm' if u > snd + 1.05 else ''; typed += 'a' if u > snd + 1.4 else ''; pick = u > ch + .8; rect(260, 130, 1400, 130, '#1d2740', 1, 16); text('媽' if pick else typed, 310, 222, 88, 'white', 1, 'kai' if pick else 'head', 'l'); not pick and math.sin(u * 7) > 0 and rect(320 + tw(typed, 88), 155, 5, 80, '#e9c98a')
    [key(q, 860 + 200 * i, 700, 150, k) for i, (q, k) in enumerate((('M', kM), ('A', kA)))]
    for i, g in enumerate('媽馬嗎碼螞罵麻瑪'): k = pop(u, shows + .06 * i, .25); x = 345 + i * 176; sel = i == 0 and u > ch + .4; k > 0 and (rect(x - 76, 330, 152, 200, '#e9c98a' if sel else '#26324f', 1, 14), glyph(f'{g}@kai', x, 415, 130 * k, '#1a2030' if sel else 'white'), text(str(i + 1), x, 512, 34, '#1a2030' if sel else '#8fa0c0'))
    label('HALF A SOUND', '一半是声音', 460, 700, 62, ease(u, B, B + .3)); label('HALF A HINT', '一半是提示', 1460, 700, 62, ease(u, s.cue('hint') - .3, s.cue('hint'))); return dict(mat='screen', light=(.5, .5, .8), cam=(0, 0, 0, 1.))


def face_(x, y, r, a=1., mood=0, col='#f4c542'):
    dot(x, y, r, col, a); [dot(x + q * r * .36, y - r * .18, r * .11, '#3a2a10', a) for q in (-1, 1)]
    line([(x + r * .5 * q, y + r * (.42 - (.16 if mood == 0 else -.16) * abs(q) * 1.2 if mood < 2 else .36 + .09 * math.sin(q * 6))) for q in [i / 6 - 1 for i in range(13)]], r * .09, '#3a2a10', a)
@scene
def emoji(s, u):
    A, d1, d2, B, C, eye, bad = s.line(1)[0] - .2, s.cap(1, 1), s.cap(1, 2) if len(s.lines[1]['caps']) > 2 else s.cue('because'), s.line(2)[0], s.line(3)[0] - .2, s.cue('eye'), s.cap(3, 2); sheet_()
    if u < A: [face_(960 + (i - 2) * 300, 420 - 50 * abs(math.sin(u * 3 + i)), 110 * pop(u, .3 + .12 * i, .3) + .1, mood=i % 3) for i in range(5)]; return dict(mat='screen', light=(.5, .5, .8), cam=(0, 0, 0, 1.))
    if u < C:
        t = d1; xs = [320 + i * 256 for i in range(6)]; k = [ease(u, d1 + .1 + .55 * i, d1 + .3 + .55 * i) for i in range(6)]; rect(170, 250, 1580, 330, '#26324f', 1, 60)
        if k[0]: glyph('目-oracle', -999, 0, 1); dot(xs[0], 380, 40, 'white', k[0]); shape([(xs[0] - 66, 500), (xs[0] - 46, 432), (xs[0] + 46, 432), (xs[0] + 66, 500)], 'white', k[0]); line([(xs[0] - 70, 540), (xs[0] + 40, 540)], 8, '#e9c98a', k[0])
        face_(xs[1], 420, 74, k[1], 2)
        for q in (0, 1): rect(xs[2] - 80 + 60 * q, 350 + 26 * q, 112, 116, 'white', k[2], 12); rect(xs[2] - 80 + 60 * q, 350 + 26 * q, 112, 34, 'red', k[2], 10)
        text('+2', xs[2] + 34, 482, 60, '#1a2030', k[2]); text('?', xs[3], 480, 190, '#e9c98a', k[3]); line([(xs[4] - 80, 420), (xs[4] + 60, 420)], 14, 'white', k[4]); line([(xs[4] + 20, 380), (xs[4] + 66, 420), (xs[4] + 20, 460)], 14, 'white', k[4], smooth=False)
        dot(xs[5], 390, 46, '#e6cfa8', k[5]); shape(ell(xs[5], 356, 56, 36), '#8a5a34', k[5]); dot(xs[5] + 20, 320, 24, '#8a5a34', k[5]); shape([(xs[5] - 70, 520), (xs[5] - 44, 440), (xs[5] + 44, 440), (xs[5] + 70, 520)], 'red', k[5])
        label('delivered. not understood.', '已送达，未看懂', 960, 720, 60, ease(u, B - .1, B + .2)); return dict(mat='screen', light=(.5, .5, .8), cam=(0, 0, 0, 1.))
    k = ease(u, eye - .2, eye + .4)                          # I, written with an eye
    with at(700, 420, 1.2): shape([(-210, 0), (-100, -92), (0, -116), (100, -92), (210, 0), (100, 92), (0, 116), (-100, 92)], 'white', k); dot(30 * math.sin(u * 1.6), 0, 82, '#3d7c93', k); dot(30 * math.sin(u * 1.6), 0, 38, '#0c1018', k); dot(30 * math.sin(u * 1.6) + 22, -24, 14, 'white', k)
    label('= I', '= 我', 1290, 450, 210, ease(u, eye + .3, eye + .7), gap=.72); label('A PUN', '谐音梗', 960, 730, 76, ease(u, bad - .1, bad + .2), '#e9c98a'); return dict(mat='screen', light=(.5, .5, .8), cam=(0, 0, 0, 1.))


@scene
def rain(s, u):
    mus, hun, B, wor, kid, C = s.cap(0, 1), s.cap(0, 2), s.line(1)[0] - .3, s.cap(1, 1), s.cap(1, 2), s.line(2)[0]
    if u < B:
        body(SLAB); known = '龜魚貞來王目自羊'
        for i in range(40): x, y = 330 + (i % 10) * 140, 230 + (i // 10) * 150; k = ease(u, .3 + .03 * i, .6 + .03 * i); st = [(x + 46 * (rnd(i, j) - .5) * 2, y + 50 * (rnd(i, j + 9) - .5) * 2) for j in range(5 + i % 3)]; scratch(st, 7, .8 * k); scratch([(x - 34, y + 40 * (rnd(i, 40) - .5)), (x + 36, y + 60 * (rnd(i, 41) - .5))], 7, .8 * k); i % 3 == 0 and scratch(ell(x, y - 10, 22, 26) + [ell(x, y - 10, 22, 26)[0]], 6, .8 * k)
        label('ANYANG', '安陽', 960, 420, 80, bump(u, mus, hun, .2)); label('¥100,000 each', '每字十万元', 960, 440, 130, ease(u, hun, hun + .3)); return dict(mat='bone', light=(.2 + .5 * ramp(u, 0, B), .1, .42), cam=(0, 0, .10, 1.03), seed=51.)
    m = ease(u, kid - .1, kid + .8); q = ease(u, C - .4, C + .8)                          # the bone becomes a page of an exercise book
    if m < 1: body(SLAB)
    if m > 0:
        with on('body'): rect(-50, -50, W + 100, H + 100, 'white', m)
    x, y, z = 960, 420, 560; a = ease(u, kid + .2, kid + .9)
    for r_ in ([(x - 300, y - 300), (x + 300, y - 300), (x + 300, y + 300), (x - 300, y + 300), (x - 300, y - 300)],): line(r_, 6, 'red', a, smooth=False)
    line([(x - 300, y), (x + 300, y)], 3, 'red', .6 * a, dash=(18, 14)); line([(x, y - 300), (x, y + 300)], 3, 'red', .6 * a, dash=(18, 14))
    if m < 1: carve('雨-oracle', x, y, z, a=1 - m, prog=ease(u, B + .2, B + 1.8), stain=.8)
    if m > 0: glyph('雨-oracle', x, y, z, 'black', m, to='雨@kai', k=ease(u, kid + .6, C - .1))
    if u > C - .1:
        for i in range(90): X = (i * 211) % 1920; Y = ((u - C) * (900 + 300 * rnd(i)) + 1100 * rnd(i, 3)) % 1150 - 60; line([(X, Y), (X - 5, Y + 34)], 4, 'blue', .45 * ease(u, C, C + .8))
    label('RAIN', '雨', 1560, 440, 130, ease(u, C - .05, C + .25), 'black', zc='red'); return dict(mat='bone', to='paper', mix=m, light=(.35, .1, .5 + .35 * m), cam=(0, 0, .10 * (1 - m), 1.03), seed=52.)


@scene
def end(s, u):
    A, B = s.cap(0, 1), s.cap(0, 2); k = ease(u, B - .1, B + .6); body([(660, 170), (1260, 150), (1290, 740), (640, 760)], False)
    with on('cut'): line([(610, 455), (1330, 455)], 9, 'raise', 1 - k); line([(960, 130), (960, 780)], 9, 'raise', 1 - k); [line(q, 10, 'raise', .8, smooth=False) for q in ([(660, 170), (960, 470), (1260, 150)], [(640, 760), (960, 470), (1290, 740)])]
    line([(610, 455), (1330, 455)], 7, 'red', 1 - k); line([(960, 130), (960, 780)], 7, 'red', 1 - k); rect(846, 300, 228, 330, '#c5332a', .96); text('龍', 960, 440, 138, '#f7e6c0', f='kaib'); text('骨', 960, 580, 138, '#f7e6c0', f='kaib'); label('READ ME', '先读一读', 1570, 440, 84, ease(u, B + .2, B + .5)); 
    with on('top'): turtle('龟@kai', lerp(-160, 340, out(u, .4, 2.6)), 560, 300, u, walk=1 - ease(u, 2.2, 2.6), layer='white')
    return dict(mat='paper', light=(.35, .1, .5), cam=(0, 0, .12, 1.), thick=12, bg=(.20, .10, .06), seed=1.)


@scene
def credit(s, u):
    body(SLAB); forms = ('龜-oracle', '龜-bronze', '龜-seal', '龜@kai', '龟@kai'); k = clamp((u - .4) / (s.dur - 2.4)) * 4; i = min(int(k), 3); f = ease(k - i, .45, 1.); x = lerp(330, 1590, clamp((u - .2) / (s.dur - 1.4)))
    turtle(forms[i], x, 300, 260, u, walk=1., to=forms[i + 1], k=f, stain=.75); label('This video was created by Uio and Claude.', '本视频由 Uio 与 Claude 制作', 960, 590, 74, ease(u, .5, .9)); label('Thanks for watching!', '感谢观看！', 960, 730, 60, ease(u, s.cap(0, 1), s.cap(0, 1) + .3)); return dict(mat='bone', light=(clamp(x / W, .2, .8), .05, .42), cam=(0, 0, .10, 1.03), seed=60.)
