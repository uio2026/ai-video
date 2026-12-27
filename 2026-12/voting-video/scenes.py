"""What stands on each page, drawn twelve times a second; the candle moves in every frame. python film.py ... shows it."""
from beasts import *
from ballots import BALLOTS, N, NAMES, ZH, duel, points, rounds, tops
T = timeline()['by']; XS = dict(A=330, B=645, C=960, D=1275, E=1590); FLOOR = 868
VOTERS = [b for b, n in BALLOTS for _ in range(n)]                                    # one entry for every ballot
def frame_(P, u=1., seed=1, right=True):
    """Branches down the margin and along the foot of the page."""
    vine(P, [(70, 130), (52, 300), (84, 480), (54, 660), (80, 850), (66, 1010)], u, seed); right and vine(P, [(1850, 90), (1868, 280), (1838, 470), (1866, 650), (1842, 830), (1856, 1010)], u, seed + 1); vine(P, [(90, 60), (300, 40), (520, 62), (760, 40), (1000, 60), (1240, 42), (1480, 62), (1700, 42), (1836, 66)], u, seed + 2)
def heading(P, n, tx, zh, k=1.):
    """The title of a chapter in red, with a golden letter."""
    if k <= 0: return
    P.push(150, 96); P.fill(box(0, 0, 118, 118, 6), BLUE); P.line(box(0, 0, 118, 118, 6), INK, 4); P.line(box(9, 9, 100, 100, 4), WHITE, 2, .7); P.goldtext(str(n), 59, 92, 112, edge=3); P.pop(); L = len(tx); P.text(tx[:int(L * k + .5)], 292, 164, 66, RED, wt=650, align=0.); k > .6 and P.text(zh[:int(len(zh) * (k - .6) / .4 + .5)], 294, 208, 34, INK, 'NotoSerifSC', 700, 0., 4)
def place(col, i, base=566, per=6, d=37): return XS[col] - (per - 1) * d / 2 + (i % per) * d, base - (i // per) * d
def heaps(P, a, b, k, gone='', base=566, r=16):
    """The ballots on their way from one heap to the next. a and b say who has which ballot."""
    ia, ib = dict.fromkeys('ABCDE', 0), dict.fromkeys('ABCDE', 0); J = []
    for j in range(N): ca, cb = a[j], b[j]; J.append((ca, ia[ca], cb, ib[cb])); ia[ca] += 1; ib[cb] += 1
    for j, (ca, i0, cb, i1) in enumerate(J):
        q = ss(j / N * .45, j / N * .45 + .55, k); (x0, y0), (x1, y1) = place(ca, i0, base), place(cb, i1, base); h = 120 * math.sin(math.pi * q) if ca != cb else 0; seal(P, lerp(x0, x1, q), lerp(y0, y1, q) - h, ca if q < .5 else cb, r)
def five(P, u, crowned=None, k=0., gone='', say=None, scale=.76, only='ABCDE', **kw):
    for c in only:
        a = dict(u=u + ord(c), mood=(1. if crowned == c and k > .3 else -.6 if crowned and k > .3 else 0.)); a.update(kw.get(c, {})); g = c in gone; crowned == c and k > 0 and a.update(crowned=clamp(k)); face = -1 if c in 'DE' else 1
        if g: P.c.saveLayerAlpha(None, 60)
        DRAW[c](P, XS[c] - (18 if c == 'A' else 0), FLOOR, scale, face=face, **a)
        if g: P.c.restore()
def counts(P, t, k=1., base=566, gone='', size=74):
    for c, n in t.items(): y = base - ((max(n, 1) - 1) // 6) * 37 - 40; k > 0 and c not in gone and P.text(str(n), XS[c], y, size, RED, wt=700, a=clamp(k))
def names_(P, k=1., y=918, gone=''): [P.text(NAMES[c], XS[c] - 6, y, 34, INK, wt=600, align=1., a=k) or P.text(ZH[c], XS[c] + 8, y - 2, 27, RED, 'NotoSerifSC', 700, 0., a=k) for c in 'ABCDE' if c not in gone]
def first_of(left): return [next(c for c in b if c in left) for b in VOTERS]
# ------------------------------------------------------------------ the shots
def written(P, x, y, w, rows, u, seed=3, size=34, dy=46):
    """A column of text that is being written; returns where the quill is."""
    words = "in the yere whan the old belle ringer dyed the beestes of the toun cam togidre and eche of hem wolde ringe the belle and noon wolde yeve wey to another so they seyde lat us write doun whom we loven beste and whom we loven leest and lat us telle the leves trewely for no beest shal chaunge that is writen and yet as ye shal here ther were fyve weyes to telle hem and fyve that wonne".split(); f = font('GrenzeGotisch', size, 450); i = 0; tot = rows * w; done = u * tot; pen = (x, y)
    for r in range(rows):
        line_, L = [], 0
        while L < w - 60: line_.append(words[i % len(words)]); i += 1; L = f.measureText(' '.join(line_))
        s_ = ' '.join(line_); a = clamp((done - r * w) / w)
        if a <= 0: break
        P.c.save(); P.c.clipRect(skia.Rect.MakeXYWH(x - 10, y + r * dy - size, w * a + 10, size * 1.5)); text(P.c, s_, x, y + r * dy, f, hexc(RED if r == 0 else INK, .92), 0.); P.c.restore(); pen = (x + w * a, y + r * dy)
    return pen
def quill(P, x, y, u): P.push(x, y, 1, .1 * math.sin(u * 9)); P.shape(S([(0, 0), (30, -60), (70, -150), (150, -270), (176, -240), (150, -150), (90, -70), (14, -4)]), WHITE, 3.4); P.line([(0, 0), (60, -100), (164, -262)], INK, 3); [P.line([(46 + 14 * i, -84 - 27 * i), (80 + 13 * i, -80 - 26 * i)], INK, 2, .5) for i in range(6)]; P.pop()
def hook(s, u, P):
    k = ss(0, 2.4, u); a = s.c(0, 1) - .1; frame_(P, ss(.2, 4.2, u), 1); pen = written(P, 260, 190, 1400, 6, ss(.1, 6.4, u) * .98 + .02, size=46, dy=62); u < a and quill(P, *pen, u); five(P, u, scale=.84, **{c: dict(crowned=ss(a + .16 * i, a + .16 * i + .35, u), mood=ss(a + .16 * i, a + .16 * i + .35, u), **({'wings': ss(a + .5, a + .8, u)} if c == 'D' else {})) for i, c in enumerate('ABCDE')})
def title(s, u, P):
    k = ss(0, 1.2, u); frame_(P, 1., 1); P.goldtext('Five Winners', 960, 470, 280 * lerp(.94, 1, ss(0, 5, u)), wt=850, edge=6); q = ss(1., 1.8, u); q > 0 and P.text('五个赢家', 960, 690, 150, RED, 'NotoSerifSC', 900, track=34, a=q); x = lerp(260, 1560, u / 5.2); snail(P, x, 912, .62, u * 2, 1.); knight(P, x - 250 - 40 * math.sin(u * 3), 912, .72, u, 1, .5 + .5 * math.sin(u * 5.5))
def ballots(s, u, P):
    a, b = s.c(1) - .35, s.c(2) - .3; frame_(P, 1., 4)
    if u < a:
        bx = 960; bell(P, bx, 150, 1., 0, ss(s.w(0, 'bell') - .1, s.w(0, 'bell') + .3, u)); t = [s.w(0, w) - .1 for w in ('Snail', 'Rabbit', 'Cat', 'Goose', 'Fox')]
        for c, w in zip('ABCDE', t): k = out((u - w) / .4) if u > w else 0; k > 0 and (P.push(0, 60 * (1 - k)), DRAW[c](P, XS[c], FLOOR, .95, u + ord(c), 1. if u < w + 1 else 0, face=-1 if c in 'DE' else 1), P.text(NAMES[c], XS[c] - 6, 918, 36, INK, wt=600, align=1.), P.text(ZH[c], XS[c] + 8, 916, 28, RED, 'NotoSerifSC', 700, 0.), P.pop())
    else:
        q = u - a; keep = ss(b + .1, b + .6, u); order = ss(s.c(1, 1) - .3, s.c(1, 1) + 2.4, u); P.text('Fifty-five ballots', 290, 164, 66, RED, wt=650, align=0.); P.text('五十五张选票', 292, 208, 34, INK, 'NotoSerifSC', 700, 0., 4); P.push(150, 96); P.fill(box(0, 0, 118, 118, 6), GREEN); P.line(box(0, 0, 118, 118, 6), INK, 4); P.goldtext('55', 59, 84, 84, edge=3); P.pop(); x = 300
        for i, (b_, n) in enumerate(BALLOTS):
            w = 96 + 7 * n; k = out((q - .1 * i) / .5) if q > .1 * i else 0
            if k > 0:
                P.push(x + w / 2, 560 + 40 * (1 - k)); P.shape(S([(-w / 2, -270), (w / 2, -270), (w / 2 + 6, -254), (w / 2, 250), (w / 2 + 8, 268), (-w / 2, 268), (-w / 2 - 8, 250), (-w / 2, -250)], k=.25), 'f5e9c8', 3.4); [P.line([(-w / 2 + 6, -262 + 5 * v), (w / 2 - 4, -262 + 5 * v)], BROWN, 1.6, .5) for v in (0, 1)]
                for j, c in enumerate(b_): kk = ss(j * .16, j * .16 + .2, order); kk > 0 and (seal(P, 0, -206 + 92 * j, c, 36 * (.6 + .4 * kk)), P.text(str(j + 1), -w / 2 + 14, -196 + 92 * j, 22, BROWN, wt=600, a=.8))
                P.text(f'×{n}', 0, 326, 60, RED, wt=700, a=ss(.8, 1.4, q)); P.pop()
            x += w + 44
        if keep > 0: P.push(1660, 760, lerp(1.6, 1., keep), .12); P.fill(oval(0, 0, 92, 88), 'a5231a', keep); P.line(oval(0, 0, 92, 88), INK, 4, keep); P.line(oval(0, 0, 70, 66), INK, 3, .5 * keep); P.goldtext('55', 0, 34, 92, edge=3) if keep > .6 else None; P.pop()
def bell(P, x, y, k=1., swing=0., show=1., c=None):
    if show <= 0: return
    P.push(x, y, k * show, swing); P.shape(box(-16, -46, 32, 40, 8), BROWN); P.shape(oval(8 * math.sin(swing * 6), 152, 20), GREY); P.gold(S([(-34, -14), (34, -14), (52, 40), (62, 96), (96, 140), (-96, 140), (-62, 96), (-52, 40)], k=.4), 5); P.line([(-60, 98), (60, 98)], INK, 3); P.line([(-86, 126), (86, 126)], INK, 3); P.pop()
def duelling(P, u, x, y, k=1.):
    """The knight and the Snail, who has never noticed him."""
    snail(P, x + 230 * k, y, .95 * k, u, 1.); h = (u * .9) % 1; knight(P, x - 60 * k + 70 * k * ss(.35, .5, h) * (1 - ss(.6, .95, h)), y, 1.05 * k, u, 1, ss(.35, .5, h) * (1 - ss(.7, 1, h)))
def knight_(s, u, P):
    frame_(P, 1., 9); b = s.c(0, 1) - .2; q = float(u >= b); duelling(P, u, 860, 860, 1.62) if q < .5 else None
    if q >= .5:
        R = np.random.default_rng(1)
        for i, (x, y) in enumerate(((330, 480), (960, 480), (1590, 480), (330, 880), (960, 880), (1590, 880))): t = u + i * 1.37; P.fill(box(x - 270, y - 330, 540, 350, 10), (BLUE, RED, GREEN)[i % 3], .16); P.line(box(x - 270, y - 330, 540, 350, 10), INK, 4); duelling(P, t, x - 60, y, .72); [P.fill(oval(x - 240 + 60 * j, y - 300, 5), OCHRE) for j in range(9)]
def tally(P, s, u, n, tx, zh, seed): frame_(P, 1., seed); heading(P, n, tx, zh, ss(0, 1., u))
def first(s, u, P):
    tally(P, s, u, 1, 'Most first places', '第一名最多', 11); a = first_of('ABCDE'); k = ss(.4, 2.6, u); t = s.w(0, 'Snail') - .2; go = ss(s.c(2) - .1, s.c(2) + 6, u); last = ss(s.c(1) - .1, s.c(1) + .3, u) * (1 - ss(s.e(1) + .3, s.e(1) + .7, u))
    for j in range(N): i = sum(x == a[j] for x in a[:j]); q = clamp((k * 1.35 - j / N * .35) / 1.); x, y = place(a[j], i); q > 0 and seal(P, x, lerp(y - 520, y, out(q, 2)), a[j], 16)
    counts(P, tops(), ss(1.9, 2.5, u)); five(P, u, 'A', ss(t, t + .5, u), only='BCDE' if go > 0 else 'ABCDE'); names_(P, 1.); go > 0 and (snail(P, XS['A'] - 18 + 260 * go, FLOOR, .78, u * 3, 1., crowned=1.))
    if last > 0: [P.push(XS[c], 800, lerp(.7, 1, last), -.12) or P.shape(box(-104, -34, 208, 62, 8), 'f5e9c8', 3.4, last) or P.text('S: last', 0, 14, 44, RED, wt=700, a=last) or P.pop() for c in 'BCDE']
def second(s, u, P):
    tally(P, s, u, 2, 'The best two again', '前两名再比一次', 14); a, b = first_of('ABCDE'), first_of('AB'); k0 = s.c(0, 1) - .3; k = ss(k0, k0 + 2.2, u); heaps(P, a, b, k); counts(P, tops(), 1 - ss(k0, k0 + .4, u)); counts(P, tops('AB'), ss(k0 + 1.7, k0 + 2.2, u)); t = s.w(0, 'wins') - .3; five(P, u, 'B', ss(t, t + .5, u), gone='CDE' if u > k0 else ''); names_(P, 1., gone='CDE' if u > k0 else '')
def third(s, u, P):
    tally(P, s, u, 3, 'Send the weakest home', '让票最少的回家', 17); L = ['ABCDE', 'ABCD', 'ABC', 'AC']; t = [s.w(0, 'Fox') - .15, s.w(0, 'Goose') - .15, s.w(0, 'Rabbit', 0) - .15]; i = sum(u >= x for x in t); left = L[i]; q = u - (t[i - 1] if i else 0); a, b = first_of(L[max(i - 1, 0)]), first_of(left); heaps(P, a, b, ss(0, .95, q) if i else 1.); counts(P, tops(left), ss(.7, 1., q) if i else 1.); w = s.w(1, 'wins') - .3; home = [c for c in 'ABCDE' if c not in left]; five(P, u, 'C', ss(w, w + .5, u), only=left); names_(P, 1., gone=''.join(home))
    if home: c = home[-1]; p = ss(0, 1.5, q); p < 1 and DRAW[c](P, XS[c] + (900 if c != 'B' else -900) * p, FLOOR, .78, u * 3, -1., face=1 if c != 'B' else -1)
def fourth(s, u, P):
    tally(P, s, u, 4, 'Points for every place', '每个名次都有分', 20); pt = points()[1]; a = s.c(1) - .3
    if u < a:
        b_ = 'BEDCA'; P.shape(S([(700, 260), (1220, 260), (1232, 282), (1220, 850), (1234, 872), (700, 872), (688, 850), (700, 282)], k=.25), 'f5e9c8', 4); w = [s.w(0, x) - .1 for x in ('Four', 'three', 'two', 'one', 'nothing')]
        for j, c in enumerate(b_): y = 330 + 114 * j; seal(P, 800, y, c, 44); P.text(NAMES[c], 880, y + 18, 54, INK, wt=600, align=0.); q = ss(w[j], w[j] + .25, u); q > 0 and (P.push(1140, y, lerp(1.8, 1, q)), P.goldtext(str(4 - j), 0, 30, 88, edge=3), P.pop())
    else:
        q = u - a; g = ss(0, 1.8, q); w = s.c(1, 1) + .7; top = lambda v: 330 * v / 136
        for c in 'ABCDE':
            h = top(pt[c]) * g; x = XS[c]; P.fill(box(x - 58, 566 - h, 116, h + 4, 5), TINT[c]); P.hatch(box(x - 58, 566 - h, 116, h + 4, 5), INK, 10, .7, .22); P.line(box(x - 58, 566 - h, 116, h + 4, 5), INK, 4); show = {'E': ss(s.c(1, 0) + .6, s.c(1, 0) + 1.1, u), 'D': ss(s.c(1, 1) + .4, s.c(1, 1) + .9, u)}.get(c, ss(1.4, 1.9, q)); P.text(str(pt[c]), x, 566 - h - 16, 76 if c in 'DE' else 58, RED, wt=700, a=show)
        five(P, u, 'D', ss(w, w + .5, u), D=dict(wings=ss(s.c(1, 2) - .2, s.c(1, 2) + .2, u), open_=float(u > s.c(1, 2)))); names_(P)
def fifth(s, u, P):
    tally(P, s, u, 5, 'Everybody meets everybody', '人人都交手', 23); t = [s.w(0, 'Snail') - .5, s.w(0, 'Rabbit') - .3, s.w(0, 'Cat') - .3, s.w(0, 'Goose') - .3]; e = s.c(1) - .2
    if u < e:
        i = max(sum(u >= x for x in t) - 1, 0); c = 'ABCD'[i]; q = u - t[i]; x_, y_ = duel('E', c), duel(c, 'E'); til = (x_ - y_) / N * .55 * (ss(.1, .8, q) if u > t[0] else 0) * (1 + .5 * math.exp(-2.2 * max(q - .5, 0)) * math.cos(9 * max(q - .5, 0))); cx, cy, r = 960, 330, 400; show = u > t[0] - .1
        P.shape(S([(930, 330), (946, 780), (880, 850), (1040, 850), (974, 780), (990, 330)], k=.25), BROWN); P.gold(oval(cx, cy - 34, 26), 4); ends = [(cx - r * math.cos(til), cy + r * math.sin(til)), (cx + r * math.cos(til), cy - r * math.sin(til))]; P.line([ends[0], ends[1]], INK, 25); P.line([ends[0], ends[1]], OCHRE, 16); P.shape(oval(cx, cy, 20), RED)
        for sd, (ex, ey), n, k_, col in ((0, ends[0], x_, 'E', 'E'), (1, ends[1], y_, c, c)):
            [P.line([(ex, ey), (ex + d, ey + 210)], INK, 4) for d in (-176, 176)]; P.shape(S([(ex - 200, ey + 208), (ex + 200, ey + 208), (ex + 120, ey + 262), (ex - 120, ey + 262)], k=.4), OCHRE)
            if show: [seal(P, ex - 150 + 33.4 * (j % 10), ey + 194 - 32 * (j // 10), col, 15) for j in range(n)]; P.text(str(n), ex, ey + 322, 84, RED, wt=700)
        show and (fox(P, 250, 880, .86, u, 1. if q > .8 else 0, arm=ss(.8, 1.1, q)), DRAW[c](P, 1670 + 260 * (1 - out(q / .5)), 880, .86, u, -1. if q > .8 else 0, face=-1)); [seal(P, 1420 + 62 * j, 150, 'ABCD'[j], 24) or (P.line([(1400 + 62 * j, 130), (1440 + 62 * j, 172)], INK, 6), P.line([(1440 + 62 * j, 130), (1400 + 62 * j, 172)], INK, 6)) for j in range(i + (1 if q > .9 else 0))] if show else None
    else:
        q = u - e; k = ss(.1, .6, q); five(P, u, 'E', k, scale=.9, E=dict(arm=k)); w = ss(s.c(1, 1) - .1, s.c(1, 1) + .5, u); a = first_of('ABCDE'); names_(P)
        for j in range(N): i = sum(x == a[j] for x in a[:j]); x, y = place(a[j], i, 540); (a[j] == 'E' or w < 1) and seal(P, x, y, a[j], 17 * (1 if a[j] == 'E' else 1 - w) + .01)
        P.text('6', XS['E'], 456, 110, RED, wt=700, a=w)
def llull(P, x, y, k, u): P.push(x, y, k); P.shape(S([(-120, 0), (-108, -190), (-60, -290), (60, -290), (108, -190), (120, 0)]), BROWN); P.hatch(S([(-120, 0), (-108, -190), (-60, -290), (-40, -100), (-30, 0)]), INK, 10, .8, .3); P.shape(S([(-52, -330), (-56, -380), (-30, -420), (30, -420), (56, -380), (52, -330), (0, -300)]), SKIN); P.shape(S([(-50, -350), (-24, -330), (0, -336), (24, -330), (50, -350), (44, -250), (0, -190), (-44, -250)]), WHITE); P.shape(S([(-58, -366), (-66, -410), (-30, -446), (30, -446), (66, -410), (58, -366), (36, -410), (-36, -410)]), BROWN); [eye(P, sx, -374, 7, .6) for sx in (-20, 20)]; P.line([(-12, -322), (0, -318), (12, -322)], INK, 4); hx, hy = 150, -210 + 8 * math.sin(u * 3); P.line([(80, -240), (120, -190), (hx, hy)], INK, 42); P.line([(80, -240), (120, -190), (hx, hy)], BROWN, 32); P.shape(oval(hx, hy, 17), SKIN); P.pop()
def nun(P, x, y, k, u, c='5b5148'): P.push(x, y, k); P.shape(S([(-60, 0), (-54, -130), (-30, -200), (30, -200), (54, -130), (60, 0)]), c); P.shape(S([(-46, -190), (-50, -260), (0, -300), (50, -260), (46, -190), (0, -170)]), c); P.shape(oval(0, -236, 30, 34), WHITE, 3); P.shape(oval(0, -232, 22, 26), SKIN, 3); [P.fill(oval(sx, -238, 3.4, 1 if (u % 3) < .12 else 4.4), INK) for sx in (-8, 8)]; P.line([(-7, -220), (0, -217), (7, -220)], INK, 3); P.pop()
def old(s, u, P):
    frame_(P, 1., 27); b = s.c(1) - .35; c2 = s.c(0, 2) - .3
    if u < b:
        P.goldtext('1299', 330, 220, 120, edge=4); llull(P, 330, 880, 1.25, u); g = ss(s.c(0, 1) - .2, s.c(0, 1) + 2., u); nn = 5; x0, y0, d = 900, 300, 104; pairs = [(i, j) for j in range(1, nn) for i in range(j)]; hide = ss(c2, c2 + .5, u)
        if hide < 1:
            for m, (i, j) in enumerate(pairs): k = clamp(g * len(pairs) - m); k > 0 and (P.push(x0 + d * i + 110, y0 + d * (j - 1) + 30, 1), P.shape(box(-46, -46, 92, 92, 6), ('f5e9c8', 'ecd9ae')[(i + j) % 2], 3.4, 1 - hide), seal(P, -18, 0, 'ABCDE'[i], 22, 1 - hide), seal(P, 20, 0, 'ABCDE'[j], 22, 1 - hide), P.pop())
        if hide > 0: P.push(); [nun(P, 760 + 210 * i, 880 - 26 * (i % 2), 1.25 * out((u - c2 - .16 * i) / .45), u + i) for i in range(5) if u > c2 + .16 * i + .02]; q = ss(c2 + 1.6, c2 + 2.2, u); q > 0 and (P.line([(1180, 520), (1180, 300)], INK, 13), P.line([(1180, 520), (1180, 300)], OCHRE, 7), P.gold(S([(1180, 306), (1176, 250), (1216, 230), (1240, 262), (1216, 286), (1204, 266)], False), 6), P.goldline([(1180, 306), (1176, 250), (1216, 230), (1240, 262), (1216, 286)], 10)); P.pop()
    else:
        q = u - b; P.goldtext('1433', 1560, 220, 120, edge=4); x = 1560; P.push(x, 880, 1.25, 0, -1); P.shape(S([(-130, 0), (-118, -190), (-64, -290), (64, -290), (118, -190), (130, 0)]), RED); P.hatch(S([(-130, 0), (-118, -190), (-64, -290), (-40, -100), (-30, 0)]), INK, 10, .8, .3); P.shape(S([(-50, -326), (-54, -384), (-28, -420), (28, -420), (54, -384), (50, -326), (0, -296)]), SKIN); P.shape(S([(-110, -400), (-60, -424), (-40, -470), (40, -470), (60, -424), (110, -400), (0, -392)]), RED); [eye(P, sx, -366, 7, .6) for sx in (-20, 20)]; P.line([(-14, -324), (0, -320), (14, -324)], INK, 4); [P.line([(sx * 104, -398), (sx * 112, -300), (sx * 96, -250)], RED, 6) for sx in (-1, 1)]; P.pop()
        for i in range(5): k = out((q - .12 * i) / .4) if q > .12 * i else 0; k > 0 and (P.push(420 + 190 * i, 700), P.shape(box(-70, -70 * (5 - i) * k, 140, 70 * (5 - i) * k + 60, 6), (RED, BLUE, GREEN, OCHRE, GREY)[i]), P.goldtext(str(4 - i), 0, -70 * (5 - i) * k - 18, 84, edge=3), P.pop())
        w = s.c(1, 1) - .1; u > w and (P.push(700, 880, .001 + .9 * ss(w, w + .4, u)), llull(P, 0, 0, .9, u * 3), P.pop(), speech(P, 1010, 330, 1., u * 3))
def speech(P, x, y, k, u): P.push(x, y, k); P.shape(S([(-150, -70), (0, -92), (150, -66), (170, 10), (90, 70), (30, 66), (-10, 120), (-30, 68), (-120, 60), (-172, 0)]), WHITE); [P.line([(-110 + 34 * i, 6 + 22 * math.sin(u * 2 + i * 1.7)), (-90 + 34 * i, -8 + 22 * math.sin(u * 2 + i * 1.7 + 1))], RED, 9) for i in range(7)]; P.pop()
RULES = (('If everybody prefers one, so does the result', '大家都更喜欢它，结果也是'), ('Two are compared without a third', '两个相比，不看第三个'), ('Nobody decides alone', '没有谁说了就算'))
def arrow(s, u, P):
    frame_(P, 1., 31); a = s.c(1) - .35; pr = s.c(2) - .3; P.goldtext('1951', 330, 210, 120, edge=4); t = [s.c(1, i) - .25 for i in range(3)]; q0 = u - pr
    if u < a: k = ss(.2, 1., u); five(P, u, scale=.9, A=dict(crowned=k), B=dict(crowned=k), C=dict(crowned=k), D=dict(crowned=k), E=dict(crowned=k)); names_(P); w = ss(s.c(0, 1) - .1, s.c(0, 1) + .5, u); [P.shape(oval(700 + 170 * i, 180, 58 * w), WHITE, 4) or P.text('?', 700 + 170 * i, 206, 84 * w + .1, RED, wt=700) for i in range(3)] if w > 0 else None; return
    broken = int(q0 / 1.15) % 3 if q0 > 1.0 else -1
    for i, (tx, zh) in enumerate(RULES):
        k = out((u - t[i]) / .5) if u > t[i] else 0
        if k <= 0: continue
        y = 330 + 200 * i; no = i == broken; P.push(0, 40 * (1 - k)); P.fill(box(200, y - 76, 1520, 170, 14), (GREEN, BLUE, RED)[i], .12); P.line(box(200, y - 76, 1520, 170, 14), INK, 4); P.push(310, y + 8, 1., 0); no and P.push(0, 0, 1, .05); P.shape(oval(0, 0, 62), 'a5231a' if not no else GREY); P.line(oval(0, 0, 46), INK, 3, .6); P.text(str(i + 1), 0, 30, 84, WHITE, wt=700); no and P.line([(-62, -20), (-20, 6), (6, -14), (30, 26), (62, 14)], 'efe0bd', 11); no and P.pop(); P.pop(); P.text(tx, 420, y + 8, 58, INK if not no else GREY, wt=600, align=0.); P.text(zh, 422, y + 60, 34, RED if not no else GREY, 'NotoSerifSC', 700, 0., 3)
        if no: P.line([(410, y - 8), (1500, y - 12)], RED, 9)
        P.push(1620, y + 80, .42)
        if i == 0: [(P.push(x_, 0, .8), fox(P, 0, 0, .9, u + x_, 1., 1 if x_ < 0 else -1, arm=1.), P.pop()) for x_ in (-120, 130)]; crown(P, 0, -260, 1.1)
        elif i == 1: cat(P, -150, 0, .95, u); goose(P, 20, 0, .85, u, face=-1); P.shape(box(110, -300, 130, 300, 10), RED); [P.line([(130 + 30 * v, -296), (126 + 30 * v, -8)], INK, 4, .5) for v in range(4)]
        else: rabbit(P, 0, 0, 1.15, u, -1. if no else 1., crowned=1.); P.line([(-130, -320), (130, 10)], RED, 24); P.line([(130, -320), (-130, 10)], RED, 24)
        P.pop(); P.pop()
def moral(s, u, P):
    frame_(P, 1., 35); b = s.c(1) - .3; k = ss(b, b + 1., u); op = ss(s.c(1, 1) + .3, s.c(1, 1) + 1.4, u); P.push(960, 860)
    x = -330 * k; P.push(x, 0); lid = -1.0 * op; P.push(-250, -260, 1, lid); P.shape(S([(0, 0), (6, -70), (120, -110), (380, -110), (494, -70), (500, 0)], k=.4), BROWN); [P.line([(120 + 130 * i, -106), (120 + 130 * i, 0)], INK, 6) for i in range(3)]; P.pop()
    if op > .05: P.fill(S([(-230, -262), (-300, -262 - 260 * op), (300, -262 - 300 * op), (230, -262)], k=.3), 'f6d77a', .55 * op, 26); [seal(P, -190 + 42 * i, -268 - 14 * abs(math.sin(i * 2.1)) - 30 * op, 'ABCDE'[i % 5], 21) for i in range(10)]
    P.shape(box(-250, -262, 500, 262, 10), BROWN); P.hatch(box(-250, -262, 500, 262, 10), INK, 13, .8, .25); [P.shape(box(x_, -262, 34, 262), GREY) for x_ in (-190, 156)]; op < .5 and (P.gold(box(-40, -290, 80, 96, 10), 4), P.fill(oval(0, -244, 11), INK), P.fill(box(-5, -240, 10, 26), INK)); op < .02 and P.shape(box(-60, -272, 120, 12, 4), INK); P.pop()
    if k > 0: P.push(420 - 60 * (1 - k), 0, 1.); [P.push(0, -86 * (5 - i) + 30 + 40 * (1 - ss(b + .12 * i, b + .12 * i + .4, u)), 1) or P.shape(box(-230, -40, 460, 72, 8), 'f5e9c8', 3.4, ss(b + .12 * i, b + .12 * i + .4, u)) or P.text(('Most first places', 'The best two again', 'Send the weakest home', 'Points for every place', 'Everybody meets everybody')[i], -150, 12, 36, INK, wt=600, align=0., a=ss(b + .12 * i, b + .12 * i + .4, u)) or P.shape(box(-212, -22, 36, 36, 4), WHITE, 3.4) or (i == 0 and u > b + 1.6 and P.line([(-206, -8), (-196, 8), (-172, -30)], RED, 9)) or P.pop() for i in range(5)]; P.pop()
    P.pop(); k < 1 and (P.push(960, 0), P.text('=', 0, 0, 1, INK), P.pop()); 
    if k < 1: a_ = 1 - k; P.text('the vote', 520, 330, 92, INK, wt=700, a=a_ * ss(s.c(0, 1) - .2, s.c(0, 1) + .3, u)); P.text('=', 780, 326, 100, RED, wt=700, a=a_ * ss(s.c(0, 1), s.c(0, 1) + .4, u)); P.text('the ballots + the counting', 1290, 330, 92, INK, wt=700, a=a_ * ss(s.c(0, 1) + .3, s.c(0, 1) + 1., u)); P.text('投票 ＝ 选票 ＋ 数法', 960, 420, 44, RED, 'NotoSerifSC', 800, track=8, a=a_ * ss(s.c(0, 1) + .8, s.c(0, 1) + 1.4, u))
RING = T['tower'].start + T['tower'].e(2) + .35
def tower(s, u, P):
    t = s.start + u; a, b = s.c(1) - .3, s.c(2) - .4; e = t - RING; sw = .5 * math.exp(-e * .5) * math.cos(e * 3.4) if e > 0 else 0; close = ss(b - .2, b + .8, u); vine(P, [(70, 130), (52, 300), (84, 480), (54, 660), (80, 850), (66, 1010)], 1., 41)
    P.fill(S([(-60, 860), (400, 800), (1000, 840), (1500, 800), (2000, 850), (2000, 1200), (-60, 1200)]), GREEN, .75); P.line(S([(-60, 860), (400, 800), (1000, 840), (1500, 800), (2000, 850)], False), INK, 4); [(P.shape(box(x, 730 - 20 * (i % 2), 130, 110, 3), 'e8d2a4'), P.shape(Z([(x - 18, 732 - 20 * (i % 2)), (x + 65, 650 - 20 * (i % 2)), (x + 148, 732 - 20 * (i % 2))]), RED), P.fill(box(x + 48, 780 - 20 * (i % 2), 34, 58), INK, .8)) for i, x in enumerate((180, 370, 560))]
    P.shape(box(1230, 250, 340, 620), 'dcc79a'); P.hatch(box(1230, 250, 110, 620), INK, 12, .8, .3); [P.line([(1230, 330 + 66 * i), (1570, 330 + 66 * i)], INK, 2.6, .5) for i in range(8)]; P.shape(Z([(1190, 252), (1400, 40), (1610, 252)]), RED); P.gold(oval(1400, 36, 15), 3); P.fill(S([(1290, 520), (1290, 370), (1400, 300), (1510, 370), (1510, 520)], k=.4), '3a241a'); P.line(S([(1290, 520), (1290, 370), (1400, 300), (1510, 370), (1510, 520)], k=.4), INK, 5); bell(P, 1400, 350, .92, sw); P.fill(box(1360, 780, 80, 90), INK, .85)
    if u < a: x = lerp(700, 1080, u / a); snail(P, x, 868, .60, u * 2, 1., crowned=1.); [P.fill(oval(x - 110 - 26 * i, 866, 9, 3), 'cfe0c4', .9) for i in range(int((x - 240) / 26))]
    else: h = ss(a, b + .4, u); y = lerp(860, 540, h); P.push(1226, y, .60, -1.45 * (1 - ss(b - .3, b + .4, u))); snail(P, 60, 0, 1., u * 2, 1. if e > 0 else .3, crowned=1., pull=.8 * ss(b + .6, RING - s.start, u) * (1 - ss(0, .3, e))); P.pop()
    [P.fill(oval(1226, 868 - 22 * i, 3, 8), 'cfe0c4', .9) for i in range(int((868 - lerp(860, 540, ss(a, b + .4, u))) / 22))] if u >= a else None
    sulk = ss(1.6, 2.4, e); knight(P, 1010, 880, .95, u, 1, ss(.35, .5, (u * .9) % 1) * (1 - ss(.7, 1, (u * .9) % 1)) if sulk <= 0 else .3, sulk=sulk); e > 0 and [P.line(S([(1400 + (150 + 90 * i + 60 * e) * math.cos(v), 440 + (150 + 90 * i + 60 * e) * .8 * math.sin(v)) for v in np.linspace(-.7 + (0 if sd > 0 else math.pi), .7 + (0 if sd > 0 else math.pi), 9)], False), OCHRE, 9, clamp(1.2 - .28 * e)) for i in range(3) for sd in (-1, 1)]
def credit(s, u, P):
    frame_(P, 1., 1); P.goldtext('Explicit', 960, 280, 150, edge=4); P.text('Here ends the book of the five winners.', 960, 390, 60, INK, wt=550, a=ss(.4, 1., u)); P.text('Written by Uio and Claude', 960, 500, 74, RED, wt=700, a=ss(.9, 1.5, u)); P.text('由 Uio 和 Claude 制作', 960, 580, 50, INK, 'NotoSerifSC', 700, track=5, a=ss(1.3, 1.9, u)); P.text('Thanks for watching · 谢谢观看', 960, 656, 38, BROWN, 'NotoSerifSC', 700, a=ss(1.8, 2.4, u)); x = lerp(1500, 300, u / 6.4); knight(P, x + 330 - 30 * math.sin(u * 3), 925, .62, u * 1.4, -1, .5 + .5 * math.sin(u * 5.5)); snail(P, x, 925, .52, u * 2, 1., -1, crowned=1.)
SCENES = dict(hook=hook, title=title, ballots=ballots, knight=knight_, first=first, second=second, third=third, fourth=fourth, fifth=fifth, old=old, arrow=arrow, moral=moral, tower=tower, credit=credit)
_st = {}; _last = {}
def picture(t, w=W, h=H):
    if (w, h) not in _st: _st[w, h] = Stage(w, h)
    st = _st[w, h]; s = at(t); u = math.floor((t - s.start) * 12 + 1e-4) / 12; key = s.id, u, w; v = t - s.start; z = 1.012 + .012 * v / s.dur; cam = (14 * math.sin(v * .13), 6 * math.sin(v * .17), z)
    if _last.get('k') != key: st.pen.begin(w, h, cam); SCENES[s.id](s, u, st.pen); st.lay(); _last['k'] = key
    dusk = ss(3., 11., v) if s.id == 'tower' else 1 - ss(0, 2., v) if s.id == 'credit' else 0.; fade = ss(0, .5, t) * (1 - ss(-.9, -.1, t - timeline()['duration'])); return st.light(t, None, .85 * dusk, fade)
