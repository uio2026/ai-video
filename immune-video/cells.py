"""The cast and the props. Everybody is drawn around (0, 0), about 100 units in radius, unless noted.

Each kind of cell keeps one colour and one outline all through the film:
  germ      bile green rod with stars on it, hat and suitcase     platelet   small sand-coloured crumb
  redcell   coral disc with a dimple                              mast       plum, full of mustard grains, spectacles
  neutrophil cream, a nucleus in three lobes, tin helmet          macrophage big and teal, a bib and a mouth
  dendritic mustard, many arms, a courier's cap and satchel       tcell      sky blue, one keyhole on its head
  bcell     lilac, Y-shaped keyholes all round                    antibody   coral letter Y
A star is the germ's shape: on the germ, on the courier's coat, in the keyhole and in the arms of the antibody.
"""
import math
import poster as P
from poster import at, bump, clamp, clip, dot, ease, ell, jelly, lerp, line, noise, pop, ramp, rect, rnd, shape, star, text
KEYS = ('round', 'square', 'tri', 'moon', 'plus', 'drop', 'hex', 'bar')


def key(kind, x, y, r, color, a=1., rot=0.):
    """One of the shapes that a T cell can recognise."""
    if kind == 'star': shape(star(x, y, r * 1.15, 5, .5, rot - math.pi / 2), color, a, smooth=False)
    elif kind == 'round': dot(x, y, r * .85, color, a)
    elif kind == 'square': shape(ell(x, y, r * 1.1, n=4, rot=rot + math.pi / 4), color, a, smooth=False)
    elif kind == 'tri': shape(ell(x, y, r * 1.15, n=3, rot=rot - math.pi / 2), color, a, smooth=False)
    elif kind == 'hex': shape(ell(x, y, r, n=6, rot=rot), color, a, smooth=False)
    elif kind == 'plus': [rect(x - w / 2, y - h / 2, w, h, color, a) for w, h in ((r * 2, r * .75), (r * .75, r * 2))]
    elif kind == 'bar': rect(x - r * 1.1, y - r * .42, r * 2.2, r * .84, color, a)
    elif kind == 'drop': shape([(x, y - r * 1.2), (x + r * .8, y + r * .3), (x, y + r), (x - r * .8, y + r * .3)], color, a)
    elif kind == 'moon': shape([(x + r * .5, y - r), (x - r * .7, y - r * .7), (x - r, y), (x - r * .7, y + r * .7), (x + r * .5, y + r), (x - r * .1, y)], color, a)


def eyes(x, y, d=26, r=8, look=(0, 0), seed=0, mood='ok', color='black', blink=True, lid='sky'):
    """Two eyes; mood: ok, cross, tired, wide, happy, shut."""
    shut = mood in ('shut', 'happy') or (blink and P.noise(P.now * .9, seed + 40) > .86)
    for s in (-1, 1):
        u, v = x + s * d + look[0] * 5, y + look[1] * 4
        if shut: line([(u - r, v + (2 if mood != 'happy' else 3)), (u, v + (5 if mood != 'happy' else -5)), (u + r, v + (2 if mood != 'happy' else 3))], r * .5, color); continue
        k = 1.35 if mood == 'wide' else 1.; P.c.save()
        P.c.drawOval(P.skia.Rect.MakeXYWH(u - r * k * .85, v - r * k * 1.2, r * k * 1.7, r * k * 2.4), P.fill(color)); dot(u + r * .25 - look[0] * 1, v - r * .45, r * .3, 'white')
        if mood == 'tired': rect(u - r * 1.3, v - r * 1.5, r * 2.6, r * 1.3, lid)
        P.c.restore()
        if mood == 'cross': line([(u - s * r * 1.5, v - r * 1.4), (u + s * r * 1.3, v - r * 2.4)], r * .6, color, smooth=False)
def mouth(x, y, w=22, bend=8, op=0., color='black', lw=5):
    if op > .05: shape(ell(x, y, w * .62, 3 + 15 * op), color); return
    line([(x - w, y - bend * .5), (x, y + bend * .7), (x + w, y - bend * .5)], lw, color)
def limb(pts, w, color): line(pts, w, color)
def legs(t, color, y=80, d=34, w=15, go=1., h=48):
    """Two legs that walk while go is 1."""
    for s in (-1, 1): q = t * 9 + (s > 0) * math.pi; f = math.sin(q) * 20 * go; u = max(0, math.cos(q)) * 13 * go; limb([(s * d, y), (s * d + f * .4, y + h * .5), (s * d + f, y + h - u)], w, color); limb([(s * d + f, y + h - u), (s * d + f + 13, y + h - u)], w, color)


# ---------- the enemy ----------
def germ(seed=0, hat=True, case=True, mood='happy', look=(0, 0), walk=0., spots=3, a=1.):
    t = P.now; q = [(-62, -44), (0, -52), (62, -44), (92, 0), (62, 44), (0, 52), (-62, 44), (-92, 0)]; q = [(x * (1 + .05 * noise(t * 2 + i, seed)), y * (1 + .07 * noise(t * 2 + i, seed + 9))) for i, (x, y) in enumerate(q)]
    for i in range(6): x = -60 + 24 * i; s = -1 if i % 2 else 1; line([(x, s * 40), (x + 8 * math.sin(t * 6 + i), s * 62), (x + 14 * math.sin(t * 6 + i + 1), s * 78)], 5, 'moss')
    if walk: legs(t, 'moss', 40, 26, 9, walk, 34)
    shape(q, 'bile', shade='moss')
    for i in range(spots): key('star', (-58, 60, 4)[i], (-14, 18, 34)[i], (13, 12, 9)[i], 'mustard')
    eyes(4, -10, 19, 7, look, seed, mood); mouth(6, 12, 14, 9)
    if hat: shape(ell(2, -46, 54, 11), 'sand', shade='amber'); shape([(-26, -48), (-20, -78), (24, -78), (30, -48)], 'sand', smooth=False); rect(-25, -58, 54, 10, 'coral')
    if case: line([(78, 18), (104, 30), (110, 40)], 8, 'moss'); rect(100, 33, 26, 12, 'navy', r=3); rect(82, 42, 62, 44, 'amber', r=5, shade='brick', sa=.6); rect(92, 42, 6, 44, 'navy'); rect(128, 42, 6, 44, 'navy')
def pollen(mood='ok', look=(0, 0)):
    for i in range(16): q = i * math.tau / 16 + .05 * math.sin(P.now); shape([(74 * math.cos(q - .13), 74 * math.sin(q - .13)), (104 * math.cos(q), 104 * math.sin(q)), (74 * math.cos(q + .13), 74 * math.sin(q + .13))], 'amber', smooth=False)
    shape(ell(0, 0, 80), 'mustard', shade='amber'); [dot(56 * math.cos(q), 56 * math.sin(q), 5, 'amber') for q in (.6, 1.5, 2.6, 3.6, 5.6)]; eyes(0, -8, 24, 8, look, 7, mood, blink=False); mouth(0, 24, 14, -6)


# ---------- the first on the scene ----------
def redcell(turn=0.):
    k = .35 + .65 * abs(math.cos(turn)); shape(ell(0, 0, 60, 60 * k), 'coral', shade='brick'); shape(ell(0, 0, 27, 27 * k), 'brick', .75)
def platelet(seed=0, mood='cross', a=1.):
    n = 7; shape([(46 * (.8 + .35 * rnd(seed, i)) * math.cos(i * math.tau / n), 38 * (.8 + .35 * rnd(seed, i, 2)) * math.sin(i * math.tau / n)) for i in range(n)], 'sand', a, smooth=False, shade='amber'); eyes(0, 0, 12, 5, seed=seed, mood=mood)
def mast(mood='ok', look=(0, 0), grains=1., arm=0., talk=0.):
    shape(jelly(100, 5, .04), 'plum', shade='wine')
    for i in range(26):
        q = i * 2.4; r = 20 + 13.5 * math.sqrt(i); x, y = r * math.cos(q), r * math.sin(q)
        if (abs(x) > 52 or y > 34 or y < -34) and i / 26 < grains: dot(x, y, 7.5, 'mustard')
    shape(ell(0, -4, 58, 40), 'lilac'); eyes(0, -10, 25, 8, look, 5, mood, lid='lilac')
    for s in (-1, 1): P.c.drawCircle(s * 25, -10, 19, P.skia.Paint(AntiAlias=True, Style=P.skia.Paint.kStroke_Style, StrokeWidth=4.5, Color=P.col('mustard')))
    line([(-6, -12), (6, -12)], 4.5, 'mustard'); mouth(0, 19, 13, 4, talk)
def neutrophil(seed=0, mood='ok', look=(0, 0), helmet=True, walk=0., talk=0., rifle=False):
    t = P.now
    if walk: legs(t + seed * .0, 'sand', 78, 30, 15, walk)
    shape(jelly(92, seed, .06, speed=2), 'cream', shade='sand'); [shape(ell(x, y, 27, 23), 'lilac', shade='plum') for x, y in ((-34, 44), (4, 58), (40, 42))]; line([(-34, 46), (4, 60), (40, 44)], 9, 'lilac')
    eyes(0, -8, 25, 9, look, seed, mood, lid='cream'); mouth(0, 16, 13, 5, talk)
    if helmet: shape([(-84, -36), (-62, -92), (0, -112), (62, -92), (84, -36)], 'teal', shade='sea', smooth=True); rect(-104, -44, 208, 15, 'sea', r=7)
def macrophage(mood='ok', look=(0, 0), op=0., bib=True, fork=0., seed=2):
    """The big eater, about 170 units in radius. op opens the mouth."""
    t = P.now; n = 14; shape([((1 + .10 * noise(t * .9 + i * 1.3, seed)) * (170 + 14 * (i % 2)) * math.cos(i * math.tau / n), (1 + .10 * noise(t * .9 + i * 1.3, seed + 3)) * (150 + 14 * (i % 2)) * math.sin(i * math.tau / n)) for i in range(n)], 'teal', shade='sea')
    shape([(-126, -20), (-116, -66), (-84, -74), (-92, -30), (-84, 8), (-112, 18)], 'sea', .8); eyes(8, -62, 38, 13, look, seed, mood, lid='teal')
    if op > .05:
        shape(ell(10, 18, 78, 10 + 62 * op), 'black'); shape(ell(10, 18 + 40 * op, 44, 24 * op), 'coral')
        with clip(ell(10, 18, 78, 10 + 62 * op), True): rect(-44, 18 - 72 * op - 8, 108, 22, 'white')
    else: mouth(10, 6, 36, 14, lw=8)
    if bib: shape([(-50, 82 + 10 * op), (0, 96 + 10 * op), (66, 82 + 10 * op), (58, 150), (8, 178), (-42, 150)], 'paper', shade='sand'); line([(-22, 124), (38, 124)], 4, 'coral'); line([(-16, 138), (32, 138)], 4, 'coral')
    if fork: limb([(150, 40), (196, 20 - 20 * fork)], 22, 'teal'); line([(196, 40), (204, -90)], 9, 'cream'); [line([(204 + d, -90), (206 + d, -132)], 6, 'cream', smooth=False) for d in (-16, 0, 16)]; line([(186, -92), (222, -92)], 8, 'cream')


# ---------- the office ----------
def dendritic(mood='ok', look=(0, 0), badge=1., walk=0., talk=0., cap=True, hold=0.):
    """The courier. badge pins the germ's star to its coat; hold lifts the star up in one arm."""
    t = P.now; arms = []
    for i in range(9):
        q = -math.pi / 2 + (i - 4) * .62 + .10 * math.sin(t * 2.2 + i * 1.9); L = 128 + 14 * math.sin(t * 1.7 + i * 2.3)
        if walk: q += .10 * math.sin(t * 8 + i)
        if i == 7 and hold: q = lerp(q, -.35, hold); L = lerp(L, 150, hold)
        arms.append((L * math.cos(q), L * math.sin(q)))
        line([(40 * math.cos(q), 40 * math.sin(q)), (L * .62 * math.cos(q + .10), L * .62 * math.sin(q + .10)), arms[-1]], 25, 'mustard'); line([(L * .75 * math.cos(q), L * .75 * math.sin(q)), (L * .95 * math.cos(q + .26), L * .95 * math.sin(q + .26))], 12, 'mustard')
    shape(jelly(74, 11, .03), 'mustard', shade='amber'); eyes(0, -14, 22, 8.5, look, 11, mood, lid='mustard'); mouth(0, 10, 12, 5, talk)
    if cap: shape([(-46, -52), (-40, -84), (6, -94), (48, -80), (46, -52)], 'navy'); shape([(-52, -50), (10, -58), (66, -46), (60, -38), (4, -46), (-50, -40)], 'black'); dot(4, -72, 8, 'coral')
    line([(-54, -30), (20, 58)], 9, 'brick'); rect(6, 34, 58, 44, 'brick', r=6, shade='wine'); rect(6, 34, 58, 15, 'wine', r=4)
    if badge: key('star', -28, 34, 17 * badge, 'bile')
    if hold: x, y = arms[7]; key('star', x + 14, y - 4, 26 * hold, 'bile', rot=.1 * math.sin(t * 3))
    return arms[7]
def tcell(kind='round', mood='ok', look=(0, 0), seed=0, paper=True, talk=0., hat=False, badge=None, glow=0., arm=0.):
    """A T cell: the hole in the plate on its head is the only shape it knows."""
    if glow: dot(0, 0, 150 + 8 * math.sin(P.now * 5), 'mustard', .35 * glow)
    line([(0, -74), (0, -104)], 13, 'sky'); shape(ell(0, -132, 38), 'cream', shade='sand'); key(kind, 0, -132, 21, 'navy' if kind != 'star' else 'moss')
    shape(jelly(84, seed + 20, .04), 'sky', shade='teal'); eyes(0, -14, 24, 8.5, look, seed, mood); mouth(0, 14, 13, 5 if mood != 'tired' else -3, talk)
    if paper:
        with at(-34 - 74 * arm, 48 - 120 * arm, 1 + .25 * arm, -.10 + .02 * arm): rect(-30, -26, 60, 76, 'paper', r=2); key(kind, 0, 0, 13, 'navy'); [line([(-19, y), (19, y)], 3.5, 'grey', smooth=False) for y in (24, 34)]
        line([(-74, 24), (-66 - 40 * arm, 62 - 128 * arm)], 15, 'sky')
    if badge: text(badge, 34, 50, 22, 'navy', f='type')
def bcell(kind='star', mood='ok', look=(0, 0), piece=0., talk=0., pen=0.):
    t = P.now
    for i in range(9):
        q = -math.pi / 2 + i * math.tau / 9 + .04 * math.sin(t * 2 + i)
        with at(94 * math.cos(q), 94 * math.sin(q), .34, q + math.pi / 2): antibody()
    shape(jelly(96, 31, .035), 'lilac', shade='plum'); eyes(0, -14, 27, 9.5, look, 31, mood, lid='lilac'); mouth(0, 18, 15, 6, talk)
    if piece: key('star', 0, -152, 20 * piece, 'bile')
def antibody(a=1., color='coral', tip='star'):
    """The letter Y, about 100 units tall, its arms ending in the shape it fits."""
    line([(0, 62), (0, 0)], 26, color, a); line([(0, 2), (-40, -46)], 24, color, a); line([(0, 2), (40, -46)], 24, color, a)
    if tip: [key(tip, s * 43, -52, 15, 'mustard', a) for s in (-1, 1)]


# ---------- stationery ----------
def form(no, title, zh, w=460, h=600, lines=6, fillin=1., stampt=None, shape_=None, prog=1.):
    """A form, centred. fillin writes the answers; stampt is (text, zh, how far, colour)."""
    rect(-w / 2 + 12, -h / 2 + 16, w, h, 'black', .30); rect(-w / 2, -h / 2, w, h, 'paper', shade='sand', sa=.6, frm=(0, 0), to=(w * .7, h * .75)); rect(-w / 2, -h / 2, w, 78, 'navy')
    text(no, -w / 2 + 24, -h / 2 + 57, 52, 'cream', al='l'); text('人体国防部', w / 2 - 22, -h / 2 + 52, 30, 'sand', al='r', f='zhead'); s = 44 * min(1, (w - 60) / max(1, P.tw(title, 44))); text(title, 0, -h / 2 + 134, s, 'navy'); text(zh, 0, -h / 2 + 180, 34, 'brick', f='zhead')
    y0 = -h / 2 + 232; dy = (h - 262) / lines
    for i in range(lines):
        y = y0 + i * dy; rect(-w / 2 + 30, y, 86 + 30 * rnd(i, 4), 9, 'grey', .8); line([(-w / 2 + 158, y + 11), (w / 2 - 30, y + 11)], 2.5, 'grey', smooth=False, cap=False)
        k = clamp(fillin * lines - i); q = [(-w / 2 + 166 + j * 13, y + 2 + 9 * math.sin(j * 1.9 + i * 2) * (.5 + .5 * rnd(i, j))) for j in range(int((w - 250) / 13 * (.55 + .45 * rnd(i, 8))))]
        if not (shape_ and i == 0): line(q, 3.6, 'teal', prog=k)
        elif k: key(shape_, -w / 2 + 196, y - 6, 26 * pop(k, 0, 1), 'moss')
    if stampt: stampmark(*stampt)
def stampmark(s, zh, k, color='coral', x=20, y=110, r=-.16, size=86):
    if k <= 0: return
    w = max(P.tw(s, size), P.tw(zh, size * .55, 'zhead')) + 54
    with at(x, y, 1 + .5 * (1 - clamp(k * 3)), r, a=clamp(k * 4) * .94):
        P.c.drawRoundRect(P.skia.Rect.MakeXYWH(-w / 2, -size * .92, w, size * 1.86), 14, 14, P.skia.Paint(AntiAlias=True, Style=P.skia.Paint.kStroke_Style, StrokeWidth=9, Color=P.col(color))); text(s, 0, size * .12, size, color); text(zh, 0, size * .74, size * .52, color, f='zhead')
def stamp(y=0., color='coral'):
    """The rubber stamp itself, its foot at (0, 0)."""
    with at(0, y): rect(-120, -46, 240, 42, 'brick', r=6, shade='wine'); rect(-126, -8, 252, 12, 'black', r=4); shape([(-34, -46), (-20, -120), (-44, -190), (0, -226), (44, -190), (20, -120), (34, -46)], 'amber', shade='brick')
def cabinet(x, y, w=150, n=4, color='teal', shade='sea', opened=None, k=0., labels=None):
    """A filing cabinet standing on y; drawer `opened` slides out by k."""
    h = 104; rect(x, y - n * h - 14, w, n * h + 14, shade, r=4)
    for i in range(n):
        o = k * 46 if i == opened else 0; u = y - (n - i) * h
        if o: rect(x + 8, u - 2, w - 16, h - 8 + o * .4, 'black'); [rect(x + 18, u - 26 * k + 3 * j, w - 36, 40, ('paper', 'sand')[j % 2]) for j in range(4)]
        rect(x + 7 - o * .12, u + o * .7, w - 14 + o * .24, h - 10, color, r=3, shade=shade, sa=.7); rect(x + w / 2 - 28, u + 20 + o * .7, 56, 24, 'paper'); rect(x + w / 2 - 20, u + 60 + o * .7, 40, 9, 'sand', r=4)
        if labels: text(labels[i], x + w / 2, u + 41 + o * .7, 23, 'navy', f='type')
def paperstack(x, y, n, w=120, seed=0): [rect(x - w / 2 + 14 * (rnd(seed, i) - .5), y - 7 * (i + 1), w, 6, 'paper' if i % 3 else 'sand') for i in range(n)]
def badge(s, zh, x, y, k, color='navy', al='c'):
    """The name of someone new, on a plate."""
    if k <= 0: return
    w = max(P.tw(s, 54), P.tw(zh, 36, 'zhead')) + 60; x += {'c': 0, 'l': w / 2, 'r': -w / 2}[al]
    with at(x, y, 1, sx=clamp(k)): rect(-w / 2 + 7, -51, w, 116, 'black', .3); rect(-w / 2, -58, w, 116, color); rect(-w / 2 + 6, -52, w - 12, 104, 'cream', .16); text(s, 0, 2, 54, 'cream'); text(zh, 0, 44, 34, 'mustard', f='zhead')
