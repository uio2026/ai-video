"""One function for each shot. The print on the pages is the beginning of the book, in the spelling of 1605."""
from cast import *
ES = """En vn lugar de la Mancha, de cuyo nombre no quiero acordarme, no ha mucho tiempo que viuia vn hidalgo de los de lança en astillero, adarga antigua, rozin flaco, y galgo corredor. Vna olla de algo mas vaca que carnero, salpicon las mas noches, duelos y quebrantos los Sabados, lantejas los Viernes, algun palomino de añadidura los Domingos, consumian las tres partes de su hazienda. El resto della concluian, sayo de velarte, calças de velludo para las fiestas, con sus pantuflos de lo mesmo, y los dias de entre semana se honraua con su vellori de lo mas fino. Tenia en su casa vna ama que passaua de los quarenta, y vna sobrina que no llegaua a los veynte, y vn moço de campo y plaça, que assi ensillaua el rozin, como tomaua la podadera. Frisaua la edad de nuestro hidalgo con los cincuenta años: era de complexion rezia, seco de carnes, enjuto de rostro, gran madrugador, y amigo de la caça.""".split()
def setlines(w, z, start=0, n=40, f='rm'):
    """Break the text into lines that fit."""
    ft = skia.Font(tface(*FT[f]), z); out, cur, i = [], [], start
    while len(out) < n:
        x = ES[i % len(ES)]
        if ft.measureText(' '.join(cur + [x])) > w: out.append(' '.join(cur)); cur = []
        cur.append(x); i += 1
    return out
_ln = {}
def lines(w, z, start=0, n=40):
    k = w, z, start, n
    if k not in _ln: _ln[k] = setlines(w, z, start, n)
    return _ln[k]
def printed(b, x, y, w, n, z=26, lead=34, start=0, a=.42, bend=None, c='ink'): b.on('page').printed(lines(w, z, start, n), x, y, w, z, lead, c, a, bend)
def ground(b, y=800, a=.55, amp=16, ph=0., n=6, z=30, lead=36, start=20, x=-30, w=1980):
    """The plain of La Mancha is made of print."""
    h = lambda X: amp * sin(X * .0042 + ph) + amp * .5 * sin(X * .011 + ph * 1.7); b.on('page').printed(lines(w, z, start, n), x, y, w, z, lead, 'ink', a, lambda X, Y: (h(X) * (1 - (Y - y) / (lead * n) * .7), h(X + 3) / 3 - h(X) / 3)); return lambda X: y - 26 + h(X)
def table(b, y, x0=60, x1=1860): b.on('up'); b.shape([(x0, y), (x1, y), (x1 + 30, y + 34), (x0 - 30, y + 34)], 3.6, smooth=False); [b.pen([(x0 + 40 + i * 190, y + 12 + (i % 3) * 6), (x0 + 150 + i * 190, y + 14 + (i % 3) * 5)], 1.6) for i in range(9)]
def openbook(b, x, y, k, t, left=None, right=None, a=1.):
    """A book lying open; left and right draw on its pages."""
    with b.at(x, y, k): b.shape([(-330, 20), (0, 44), (330, 20), (330, 34), (0, 60), (-330, 34)], 3.4); b.shape([(0, 40), (-20, 10), (-150, -10), (-320, 14), (-300, -300), (-150, -322), (-20, -300), (0, -276)], 3.6); b.shape([(0, 40), (20, 10), (150, -10), (320, 14), (300, -300), (150, -322), (20, -300), (0, -276)], 3.6); b.pen([(0, 40), (0, -276)], 3.); left and left(); right and right()
def pagetext(b, x, y, w, n, z=13, lead=17, start=0, a=.6): c = b.c; b.printed(lines(w, z, start, n), x, y, w, z, lead, 'ink', a)
def label(b, x, y, en, zh=None, z=52, c='ink', a=1.): b.text(en, x, y, z, c, 'it', a, halo='paper'); zh and b.text(zh, x, y + z * .92, z * .80, c, 'zh', a, halo='paper')
credit_ = lambda b, a: b.text('Uio & Claude', 1430, 330, 116, 'ink', 'rm', a, halo='paper')
SCENES = {}
def shot(f): SCENES[f.__name__] = f; return f
@shot
def hook(s, t, b):
    c = [s.c(0), s.c(0, 1), s.c(1)]; printed(b, 120, 90, 1680, 24, a=.16); op = ss(c[0] + 1.2, c[0] + 2.4, t); table(b, 830, 160, 1760); cervantes(b, 460, 832, 3.1, t, 0, .9 if op > .3 else .3, mood=-.5 if t > c[1] + 1 else .2, pen=(96, -60)); b.on('up'); pop = ss(c[1] + .3, c[1] + 1.4, t)
    if op < .5: book(b, 1270, 690, 2.9, 0, 'II', z=34)
    else:
        def L(): pagetext(b, -282, -272, 250, 15, start=60)
        def R(): b.text('SEGVNDO', 160, -262, 26, f='sc'); b.text('Tomo', 160, -234, 22, f='it'); b.text('Don Quixote', 160, -204, 27, f='sc'); pagetext(b, 34, -176, 250, 9, start=4); b.text('1614', 160, -20, 22, f='rm')
        openbook(b, 1330, 806, 1.55, t, L, R)
    if pop > 0: k = 1.9 * pop * (1 + .12 * hop((t - c[1] - 1.2) / .4)); falseq(b, 1350, lerp(720, 600, pop), k, t, talk=abs(sin(t * 8)) * (t < c[2]))
    q = s.e(1) - .2; t > q and [b.pen([(690 + 60 * cos(v), 330 + 60 * sin(v)), (690 + 110 * cos(v), 330 + 110 * sin(v))], 6, u=min((t - q) / .2, 1)) for v in (-1.1, -.6, -.1)]
@shot
def title(s, t, b):
    printed(b, 200, 116, 1520, 25, a=.13 + .0 * t); b.on('page'); a = ss(.2, .9, t); b.text('THE WRONG', 960, 330, 150, 'ink', 'sc', a); b.text('Don Quixote', 960, 500, 190, 'ink', 'rm', ss(.7, 1.4, t)); b.text('冒牌堂吉诃德', 960, 620, 96, 'rust', 'zh', ss(1.3, 1.9, t)); [b.pen([(560, 200 + 470 * e), (760, 188 + 470 * e), (960, 204 + 470 * e), (1160, 188 + 470 * e), (1360, 200 + 470 * e)], 4, u=ss(.1, 1., t)) for e in (0, 1)]
    b.on('up'); u = (t - .4) / 4.; knight(b, lerp(-260, 1190, ss(0, 1, u)), 960, .95, t, 1. if u < .98 else 0., lance=-.12 + .03 * sin(t * 6)); falseq(b, lerp(2100, 1560, ss(.25, 1., u)), 960, .95, t, d=-1)
@shot
def mill(s, t, b):
    c = [s.c(i) for i in range(4)]; e = s.c(0, 1)
    if t < c[1] - .1:
        k = s.w(0, 'reads') - .2 if s.has(0, 'reads') else e + 1.5; mad = ss(s.w(0, 'goes') - .2 if s.has(0, 'goes') else k + 1, s.e(0), t); printed(b, 120, 90, 1680, 24, a=.14); b.on('up'); g = r_(3)
        for i in range(26): z = min(max((t - .1 - i * .16) / .3, 0), 1); z > 0 and book(b, 210 + (i % 2) * 34 + (0 if i < 13 else 1360) + 10 * sin(i), 856 - (i % 13) * 53 + 16 * hop(z) * 0 - 300 * (1 - z), 1.25, pi / 2 + .05 * sin(i * 3), c='white')
        b.shape([(620, 860), (640, 560), (700, 500), (790, 520), (820, 860)], 4.4); b.hatch([(620, 860), (640, 560), (700, 500), (740, 860)], .4, 10, 2.); b.at(800, 800, 2.7); quixote(b, t, 0, .4 * abs(sin(t * 7)) * mad, .5 + .1 * sin(t * 9) * mad, helm=False, arm=(60, -40), sad=0, sit=False); b.__exit__(); b.on('up'); openbook(b, 1035, 730, .58, t, lambda: pagetext(b, -282, -272, 250, 15), lambda: pagetext(b, 34, -272, 250, 15, start=40)); table(b, 760, 860, 1260); [b.pen([(1240, 794), (1240, 880)], 8), b.pen([(890, 794), (890, 880)], 8)]
        if mad > 0:     # what he reads gets up
            for i in range(7): a = t * 1.1 + i * .9; R = 210 + 26 * sin(t * 2 + i); x, y = 850 + R * 1.7 * cos(a), 420 + R * .8 * sin(a); b.c.save(); b.c.translate(x, y); b.c.scale(.42 * mad, .42 * mad); k0 = b.k; b.k *= .42 * mad; (knight(b, 0, 60, 1., t + i, rust=False) if i % 3 == 0 else gent(b, 0, 80, 1.2, t, hat=True) if i % 3 == 1 else devil(b, 0, 60, 1.1, t, swing=abs(sin(t * 3 + i)))); b.k = k0; b.c.restore()
        return
    gy = ground(b, 800, ph=t * .25); a = t * 1.25; go = 1.
    if t < c[2] - .1:
        g = ss(c[1] - .1, c[1] + .9, t); b.on('up'); mill_(b, 1500, gy(1500) + 20, 2.15, a, t, g); mill_(b, 1130, gy(1130) + 6, 1.1, a + .5, t, g); x = lerp(-150, 700, ss(c[1], c[2] + .4, t)); knight(b, x, gy(x) + 16, 2.0, t * 1.5, 1., lance=.02 + .05 * sin(t * 9), talk=.7); return
    if t < c[3] - .1:
        hit = s.e(2) + .15; T = t - hit; b.on('up'); mill_(b, 1500, gy(1500) + 20, 2.15, a * .9, t, 0.); mill_(b, 1130, gy(1130) + 6, 1.1, a + .5, t, 0.)
        if T < 0: x = lerp(700, 1130, ss(c[2], hit, t)); knight(b, x, gy(x) + 16, 2.0, t * 1.5, 1., lance=-.15); x2 = lerp(-120, 420, ss(c[2] - .1, c[2] + 1.8, t)); squire(b, x2, gy(x2) + 16, 2.1, t, 1. if t < c[2] + 1.8 else 0., s_talk(s, t), look=.1)
        else: u = min(T / 1.1, 1); b.at(1190 - 420 * u, gy(900) - 40 - 620 * u + 640 * u * u, 2., rot=-5.6 * u); quixote(b, t, -.8, .9, 0, sit=True); b.__exit__(); b.at(1000 - 60 * u, gy(1000) + 10, 1.9, rot=-.15 * hop(u)); nag(b, t, 0.); b.__exit__(); squire(b, 420, gy(420) + 16, 2.1, t, 0., look=-.2, mood=-1); [b.pen([(1230 + 50 * cos(v), 420 + 50 * sin(v)), (1230 + 120 * cos(v), 420 + 120 * sin(v))], 6, a=1 - ss(.3, .7, T)) for v in np.linspace(0, 2 * pi, 10)[:-1]]
        return
    b.on('up'); q = s.c(3, 1); [gent(b, 200 + i * 250 + 10 * sin(t * 9 + i), 850 + 14 * abs(sin(t * 7 + i)), 2.2, t + i, abs(sin(t * 9 + i)), d=1 if i % 2 else -1, arm=(20, -96), hat=i % 2 == 0, beard=i % 3 != 0) for i in range(4)]; [book(b, 262 + i * 250 + (0 if i % 2 else -120), 640 + 10 * sin(t * 9 + i), .9, .1 * sin(t * 5 + i)) for i in range(4)]
    n = int(np.clip((t - q) * 4.4, 0, 12)); [(b.shape([(1330, 850), (1330, 420), (1360, 420), (1360, 850)], 4, smooth=False), b.shape([(1700, 850), (1700, 420), (1730, 420), (1730, 850)], 4, smooth=False), b.shape([(1310, 400), (1750, 400), (1750, 440), (1310, 440)], 4, smooth=False))]; z = abs(sin(t * 6)) if t > q else 0; b.shape([(1505, 440), (1555, 440), (1555, 580 + 60 * z), (1505, 580 + 60 * z)], 3.6, smooth=False); b.hatch([(1505, 440), (1555, 440), (1555, 580 + 60 * z), (1505, 580 + 60 * z)], .4, 9, 2., smooth=False); b.shape([(1390, 580 + 60 * z), (1670, 580 + 60 * z), (1670, 620 + 60 * z), (1390, 620 + 60 * z)], 4, smooth=False); b.shape([(1340, 720), (1720, 720), (1720, 760), (1340, 760)], 4, smooth=False); b.pen([(1555, 510 + 60 * z), (1700 + 40 * sin(t * 6), 480)], 7); [book(b, 1480 + (i % 3) * 86 - 40, 860 - (i // 3) * 26 + 0, .8, pi / 2) for i in range(n)]; t > q and label(b, 1530, 340, 'Lisbon', '里斯本', 60)
s_talk = lambda s, t: next((.25 + .75 * abs(sin(t * 13)) for l in s.lines if l['start'] - s.start < t < l['end'] - s.start - .1), 0.)
mill_ = lambda b, x, y, k, a, t, g=0.: globals()['_mill'](b, x, y, k, a, t, g)
from cast import mill as _mill
@shot
def wait(s, t, b):
    c = [s.c(0), s.c(0, 1), s.c(1)]; printed(b, 120, 90, 1680, 24, a=.14); T = max(t - c[1], 0); table(b, 850, 120, 1800); yr = 1605 + int(np.clip(T / (c[2] - c[1] - .2) * 9, 0, 9)); slow = t > c[1]; b.on('up'); n = int(np.clip(T * 3.2, 0, 12))
    [book(b, 1560 + 8 * sin(i * 2), 812 - i * 0, .01) for i in range(0)]; b.shape([(1420, 848), (1420, 820 - n * 5), (1660, 820 - n * 5), (1660, 848)], 3.4, smooth=False); [b.pen([(1420, 844 - i * 6), (1660, 844 - i * 6)], 1.8) for i in range(4 + n)]; cervantes(b, 760, 852, 3.5, t, 0, .3 if not slow else .5 * sin(t * .7), blink=None if T < 1.5 or t > c[2] else sin(t * 1.4) > -.3, write=1. if (t * .5) % 1 < .55 else 0.); b.shape([(940, 846), (1180, 826), (1240, 850), (1000, 872)], 3., smooth=False); [b.pen([(980 + 8 * i, 852 - 3 * i), (1150 + 8 * i, 838 - 3 * i)], 1.6) for i in range(4)]; label(b, 1530, 330, str(yr), None, 170)
    if slow: k = int(np.clip(T * 2.4, 0, 9)); [b.pen([(330 + (i % 5) * 26 - (90 if i % 5 == 4 else 0), 300 + (i // 5) * 110 + (60 if i % 5 == 4 else 0)), (330 + (i % 5) * 26 + (24 if i % 5 == 4 else 0), 380 + (i // 5) * 110 - (60 if i % 5 == 4 else 0))], 7) for i in range(k)]
    u = back_(c[2] - .1, c[2] + .4, t)
    if u > 0: book(b, 1540, lerp(200, 640, ss(c[2] - .1, c[2] + .25, t)), 2.7, -.10 * u, 'II', 'grey', z=40)
back_ = lambda a, b_, x: (lambda u: 1 + 2.2 * (u - 1) ** 3 + 1.2 * (u - 1) ** 2)(min(max((x - a) / (b_ - a), 0.), 1.)) if x > a else 0.
@shot
def false(s, t, b):
    c = [s.c(0), s.c(0, 1), s.c(1), s.c(1, 1)]; printed(b, 120, 90, 1680, 24, a=.12); b.dark = .55; b.on('up')
    if t < c[2] - .1:
        b.shape([(560, 868), (600, 640), (720, 470), (900, 400), (1080, 470), (1200, 640), (1240, 868)], 5); b.hatch([(560, 868), (600, 640), (720, 470), (900, 400), (1080, 470), (1200, 640), (1240, 868)], .9, 11, 3.2, cross=True); b.shape([(760, 560), (780, 380), (900, 320), (1020, 380), (1040, 560), (980, 660), (820, 660)], 5); b.fill([(790, 560), (805, 410), (900, 360), (995, 410), (1010, 560), (960, 632), (840, 632)], 'ink'); k = back_(c[1], c[1] + .5, t); k > 0 and b.text('?', 900, 590, 230 * k, 'white', 'rm'); table(b, 860, 160, 1760); hx = 1130 + 26 * sin(t * 5); b.pen([(1180, 640), (1260, 760), (hx + 30, 822)], 60); b.shape(b.oval(hx + 10, 826, 30, 24), 4); feather(b, hx - 20, 850, 250, -1.05, 'grey', 4); b.shape([(860, 868), (1120, 846), (1180, 872), (920, 896)], 3.4, smooth=False); q = ss(c[0] + .8, c[0] + 2.4, t); label(b, 1480, 330, 'Avellaneda'[:int(11 * q)] or ' ', '阿维利亚内达' if q > .9 else None, 96); return
    b.dark = .25; k = ss(c[2], c[2] + .6, t); u = lambda a: ss(a, a + .5, t); b.at(960, 470 + 30 * (1 - k), 1.); b.shape([(-420, -360), (420, -360), (420, 400), (-420, 400)], 5, smooth=False); b.text('Prólogo', 0, -270, 80, 'ink', 'it'); pagetext(b, -350, -210, 700, 4, 25, 34, 30, .7); w1, w2 = c[3] + .1, (s.w(1, 'one') if s.has(1, 'one') else c[3] + 1.6) - .1; b.text('viejo', -140, 40, 130, 'ink', 'it', .25 + .75 * u(w1)); b.text('manco', 150, 190, 130, 'ink', 'it', .25 + .75 * u(w2)); b.text('老', -340, 40, 96, 'ink', 'zh', u(w1)); b.text('一只手', 0, 300, 1, 'ink', 'zh', 0); b.text('一只手', -140, 186, 80, 'ink', 'zh', u(w2)); pagetext(b, -350, 260, 700, 4, 25, 34, 70, .7); b.__exit__(); t > w1 and b.pen([(660, 540), (820, 550), (970, 538)], 7, 'grey', u=u(w1)); t > w2 and b.pen([(960, 690), (1110, 700), (1270, 688)], 7, 'grey', u=u(w2)); hop_ = abs(sin(t * 6)) * 14; falseq(b, 1610, 900 - hop_, 1.7, t, -1, .7 * abs(sin(t * 9)), horse=False)
def ship(b, x, y, k, t, sm=0., d=1):
    with b.at(x, y + 7 * sin(t * 1.4 + x), k * d, k, rot=.03 * sin(t * 1.1 + x)):
        b.shape([(-190, -20), (-170, 34), (140, 34), (230, -30), (160, -14)], 3.4); b.hatch([(-190, -20), (-170, 34), (140, 34), (230, -30), (160, -14)], .2, 7, 1.7); [b.pen([(-140 + 32 * i, 22), (-168 + 32 * i + 14 * sin(t * 2.6), 74)], 2.6) for i in range(9)]; b.pen([(-30, -14), (-30, -210)], 5); b.shape([(-30, -205), (120, -60), (-24, -46), (-70, -120)], 3.2); b.hatch([(-30, -205), (-70, -120), (-24, -46), (-10, -120)], .5, 7, 1.5); b.pen([(-30, -214), (10, -224), (40, -214)], 5)
@shot
def hand(s, t, b):
    c = [s.c(0), s.c(1), s.c(2), s.c(2, 1)]
    if t < c[1] - .1:       # a grave picture, without jokes
        b.dark = .45; printed(b, -30, 640, 1980, 12, 30, 34, 10, .55, lambda X, Y: (13 * sin(X * .010 + t * 1.3 + Y * .02), .10 * cos(X * .010 + t * 1.3 + Y * .02))); b.on('up'); ship(b, 460, 660, 1.45, t); ship(b, 1440, 680, 1.55, t + 2, d=-1); ship(b, 980, 560, .8, t + 4); g = r_(8)
        for i in range(9): u = (t * .5 + i * .37) % 1; x, y = (640, 640) if i % 2 else (1240, 660); X = x + (1 if i % 2 else -1) * (30 + 170 * u) + 20 * sin(i * 3); Y = y - 90 * u - 40 * (i % 3); b.scrib(b.oval(X, Y, 24 + 60 * u, 18 + 40 * u, i)[:11], 3, turns=8, amp=12 + 16 * u, a=1 - u)
        label(b, 960, 170, 'Lepanto, 1571', '勒班陀', 84); return
    if t < c[2] - .1:
        printed(b, 120, 90, 1680, 24, a=.12); b.on('page'); a = t * .22 - 1.2; X, Y, R = 1380, 470, 290; b.pen(b.oval(X, Y, R), 5, close=True); b.pen(b.oval(X, Y, R - 26), 2.4, close=True); [b.pen([(X + (R - 30) * cos(q), Y + (R - 30) * sin(q)), (X + (R - 62) * cos(q), Y + (R - 62) * sin(q))], 4) for q in np.linspace(0, 2 * pi, 13)[:-1]]; T = t - c[1]; [b.pen([(X, Y), (X + L * cos(q), Y + L * sin(q))], w, taper=.3) for L, q, w in ((150, -1.2 + T * .16, 9), (230, -2 + T * 1.9, 6))]; table(b, 862, 120, 1240); cervantes(b, 620, 864, 3.7, t, .8 * s_talk(s, t), .4, mood=.2); return
    printed(b, 120, 90, 1680, 24, a=.12); q = ss(c[3] - .2, c[3] + .9, t); table(b, 862, 120, 1800); cervantes(b, 560, 864, 3.6, t, 0, .9, mood=.6 * q, write=1. if t > c[3] - .4 else 0.); b.on('up')
    if t < c[3]: k = 1 - ss(c[3] - .5, c[3], t); b.at(1330, 820, 1.35 * max(k, .01)); b.shape([(-260, 0), (-260, -40), (260, -40), (260, 0)], 4, smooth=False); [b.shape([(x - 22, -40), (x - 18, -300), (x + 18, -300), (x + 22, -40)], 3.4, smooth=False) for x in (-200, -70, 70, 200)]; [b.pen([(x + e, -50), (x + e * .8, -292)], 1.6) for x in (-200, -70, 70, 200) for e in (-8, 4)]; b.shape([(-280, -300), (0, -430), (280, -300)], 4, smooth=False); b.text('LEX', 0, -326, 56, f='sc'); b.__exit__()
    else: knight(b, lerp(980, 1370, q), 852, 2.55 * lerp(.25, 1, q), t, 1 - q, lance=-.25, look=-.1)
def wallinn(b, x): b.shape([(x - 22, 60), (x + 22, 60), (x + 22, 900), (x - 22, 900)], 4, smooth=False); [b.pen([(x - 22, 100 + 58 * i), (x + 22, 100 + 58 * i)], 2.) for i in range(14)]; [b.pen([(x + (-8 if i % 2 else 8), 100 + 58 * i), (x + (-8 if i % 2 else 8), 158 + 58 * i)], 2.) for i in range(14)]
def dish(b, x, y, k=1.):
    with b.at(x, y, k): b.shape([(-70, 0), (-50, 22), (50, 22), (70, 0)], 3.4); b.shape([(-40, -2), (-30, -30), (10, -36), (44, -16), (40, 0)], 3.); b.pen([(40, -14), (72, -40)], 7); b.shape(b.oval(76, -44, 9, 8), 2.6)
@shot
def inn(s, t, b):
    c = [s.c(i) for i in range(5)]; e = s.c(0, 1); tk = s_talk(s, t)
    if t < c[2] - .2:
        printed(b, 120, 90, 1680, 24, a=.10); b.on('up'); table(b, 820, 90, 880); b.at(330, 812, 2.6); quixote(b, t, 0, 0, .3 if t < e else .1, arm=(64, -14) if t < e else (30, -66), sad=0 if t < c[1] else 1, sit=False); b.__exit__(); b.at(720, 806, 2.35, 2.35); b.at(0, 0, -1, 1); sancho(b, t, .6 * abs(sin(t * 6)) * (t < e), legs=False, arm=(40, -30)); b.__exit__(); b.__exit__(); table(b, 820, 90, 880); dish(b, 530, 806, 1.2); wallinn(b, 960)
        u = ss(e - .3, e + .4, t); b.at(1250, 890, 2.9); gent(b, 0, 0, 1, t, .8 * abs(sin(t * 8)) * (t < c[1]), arm=(46, -84), legs=True); b.__exit__(); b.at(1660, 890, 2.8); gent(b, 0, 0, 1, t + 1, .8 * abs(cos(t * 7)) * (t < c[1]), d=-1, arm=(46, -84), hat=False); b.__exit__(); openbook(b, 1455, 640, .52, t, lambda: pagetext(b, -282, -272, 250, 14), lambda: pagetext(b, 34, -272, 250, 14, start=33))
        if e < t < c[1] + 1.: k = back_(e + .9, e + 1.3, t); k > 0 and (b.shape([(1090, 330), (1130, 150), (1450, 110), (1780, 150), (1820, 260), (1700, 360), (1300, 370)], 4.4), b.text('Don Quixote...', 1455, 270, 88, 'grey', 'it'))
        t > c[1] - .1 and b.text('✗' if 0 else 'II', 1455, 540, 1, 'grey'); return
    if t < c[3] - .2:
        printed(b, 120, 90, 1680, 24, a=.10); b.on('up'); b.shape([(560, 110), (1360, 110), (1360, 880), (560, 880)], 5, smooth=False); pagetext(b, 630, 190, 660, 5, 27, 36, 12, .55); w1, w2 = (s.w(2, 'mari') if s.has(2, 'mari') else c[2] + 4) - .3, (s.w(2, 'teresa') if s.has(2, 'teresa') else c[2] + 6.5) - .2; b.text('Mari Gutiérrez', 960, 480, 100, 'grey', 'it', ss(w1, w1 + .4, t)); t > w2 and (b.pen([(640, 462), (900, 440), (1290, 452)], 10, 'ink', u=ss(w2, w2 + .3, t)), b.text('Teresa!', 960, 610, 150, 'ink', 'hand', ss(w2 + .2, w2 + .4, t)), b.text('特雷莎！', 960, 706, 74, 'ink', 'zh', ss(w2 + .3, w2 + .6, t))); pagetext(b, 630, 770, 660, 3, 27, 36, 52, .55); b.at(300, 930, 3.); quixote(b, t, 0, 0, .3, arm=(66, -60), sit=False); b.__exit__(); m = ss(w2, w2 + .3, t); j = 26 * abs(sin(t * 13)) * m; b.at(1620, 880 - j, 3.1); b.at(0, 0, -1, 1); sancho(b, t, m * abs(sin(t * 11)), legs=False, arm=(46, -84 - 10 * sin(t * 13)) if m > .5 else (40, -30), mood=-1 * m); b.__exit__(); b.__exit__(); m > .5 and [b.pen([(1620 + 150 * cos(v), 600 + 140 * sin(v)), (1620 + 210 * cos(v), 600 + 200 * sin(v))], 6) for v in (-2.4, -2., -1.57, -1.1, -.7)]; return
    if t < c[4] - .2: printed(b, 120, 90, 1680, 24, a=.10); b.on('up'); b.at(820, 960, 5.4); quixote(b, t, 0, tk, .15 * sin(t * 1.5), arm=(56, -96 - 4 * sin(t * 5)), sit=False); b.__exit__(); book(b, 1500, 740, 3.2, .16, 'II', 'grey', z=40); return
    printed(b, 120, 90, 1680, 24, a=.10); table(b, 862, 120, 1800); q = s.c(4, 1); cervantes(b, 760, 864, 3.9, t, 0, 1.0 * sin((t - c[4]) * 1.8) if t < q else -.9, mood=-.4 if t < q else .8); b.on('up'); openbook(b, 1400, 800, 1.05, t, lambda: pagetext(b, -282, -272, 250, 15), lambda: (pagetext(b, 34, -272, 250, 6, start=33), b.text('Mari Gutiérrez', 160, -130, 34, f='it'), pagetext(b, 34, -96, 250, 5, start=63))); u = back_(q + .1, q + .45, t); X, Y = 1400 + 160 * 1.05, 800 - 142 * 1.05; g = r_(9); u > 0 and (b.fill([(X + (128 if i % 2 else 100) * g.uniform(.85, 1.2) * u * cos(i * pi / 9), Y + (46 if i % 2 else 34) * g.uniform(.85, 1.25) * u * sin(i * pi / 9)) for i in range(18)], 'ink'), [b.dot(X + g.uniform(-190, 190) * u, Y + g.uniform(-80, 90) * u, g.uniform(2, 9)) for _ in range(12)], b.pen([(X + 40, Y + 30), (X + 44, Y + 30 + 120 * ss(q + .4, q + 2., t))], 9))
def post(b, x, y, k, L, R):
    with b.at(x, y, k): b.pen([(0, 0), (4, -250)], 11, taper=.1); b.shape([(-6, -236), (-190, -242), (-226, -212), (-190, -180), (-6, -184)], 3.8, smooth=False); b.shape([(8, -170), (190, -176), (226, -146), (190, -114), (8, -118)], 3.8, smooth=False); [b.text(tx, q, yy, 38, f='it') for tx, q, yy in ((L, -104, -198), (R, 104, -132))]
@shot
def road(s, t, b):
    c = [s.c(0), s.c(0, 1), s.c(1), s.c(2), s.c(2, 1)]; tn = s.e(1) + .1; gy = ground(b, 806, ph=.6)
    if t < c[1] - .1:
        b.on('up'); [b.shape([(200 + i * 290, 420), (200 + i * 290, 250 + 14 * (i % 2)), (330 + i * 290, 290), (200 + i * 290, 330)], 3.6, 'grey' if i % 2 else 'white') and None or b.pen([(200 + i * 290, 250), (200 + i * 290, 800)], 8, 'grey', taper=0.) for i in range(6)]; b.pen([(100, 700), (960, 712), (1820, 700)], 12, 'grey', taper=0.); x = (t * 420) % 2500 - 300; falseq(b, x, 850 - 22 * abs(sin(t * 8)), 2.3, t, talk=1.); label(b, 960, 150, 'Zaragoza', '萨拉戈萨', 90, 'grey'); return
    b.on('up'); post(b, 1330, gy(1330) + 30, 1.35, 'Barcelona', 'Zaragoza'); T = t - tn
    if T < 0: x = lerp(-300, 860, ss(c[1] - .2, c[2] + .2, t)); d = 1; sx = x - 420; go = 1. if t < c[2] + .2 else 0.
    else: d = 1 if T < .35 else -1; x = 860 - 0 * T if T < 1.2 else lerp(860, 420, ss(1.2, c[4] + 1 - tn, T)); sx = 440 if T < 2.2 else lerp(440, -60, ss(2.2, c[4] + 1 - tn, T)); go = 0. if T < 1.2 else 1.
    k = 2.15 * (max(abs(cos(min(max(T, 0) / .7, 1) * pi)), .12)); b.at(x, gy(x) + 18, k * d, 2.15); b.at(0, 0, 1); nag(b, t, go); b.shape([(-24, -122), (0, -116), (28, -122), (26, -96), (0, -90), (-22, -96)], 2.8); b.at(0, -122); quixote(b, t, -.10, s_talk(s, t) * (t > c[3]), .1); b.__exit__(); b.__exit__(); b.__exit__(); squire(b, sx, gy(sx) + 18, 2.0, t + 1, 1. if T < 0 and go else (0. if T < 2.2 else 1.), d=1 if T < 2.0 else -1, look=-.1 if 0 < T < 2 else 0)
    if t > c[4]: u = ss(c[4], c[4] + 1.6, t); falseq(b, lerp(2200, 1700, u), 850, 1.7, t, d=-1, talk=.2)
@shot
def devils(s, t, b):
    c = [s.c(0), s.c(0, 1), s.c(1), s.c(1, 1), s.c(2), s.c(2, 1)]; b.dark = .5; printed(b, 120, 60, 1680, 6, a=.18); b.on('up'); g = r_(4); b.shape([(560, 420), (600, 160), (960, 60), (1320, 160), (1360, 420), (1300, 420), (1250, 210), (960, 130), (670, 210), (620, 420)], 5); b.fill([(620, 420), (670, 210), (960, 130), (1250, 210), (1300, 420)], 'ink'); [b.scrib([(660 + i * 86, 430), (650 + i * 86 + 14 * sin(t * 6 + i), 340 - 40 * (i % 3)), (670 + i * 86, 250)], 5, 'white', turns=5, amp=13) for i in range(8)]; [b.pen([(x, 420), (x, 880)], 6) for x in (560, 1360)]; b.pen([(120, 890), (960, 880), (1800, 890)], 7, taper=.1); [b.pen([(960, 880 - 4 * i), (960, 720)], 5) for i in (0,)]; [b.pen([(902 + 2, 730 + 16 * i), (1018, 730 + 16 * i)], 1.8) for i in range(10)]; [b.pen([(904 + 14 * i, 726), (904 + 14 * i, 884)], 1.8) for i in range(9)]
    burst = c[2] + .9; per = 1.05; 
    if t < burst or t > c[5] + 99:
        q = (t % (2 * per)) / per; r = q < 1; u = q % 1; x0, x1 = (430, 1490) if r else (1490, 430); X, Y = lerp(x0, x1, u), 640 - 330 * 4 * u * (1 - u) * .8; s1, s2 = hop((((t % (2 * per)) + .25) % (2 * per)) / .5), hop((((t + per) % (2 * per) + .25) % (2 * per)) / .5)
        devil(b, 330, 880, 2.5, t, 1, s1, abs(sin(t * 6)), .8); devil(b, 1590, 880, 2.5, t + 1, -1, s2, abs(cos(t * 5)), .8); book(b, X, Y, 1.35, t * 9, c='white' if int(t / per) % 3 else 'grey'); t < c[0] + 3 and label(b, 1610, 200, 'Hell', '地狱', 84); return
    T = t - burst; devil(b, 330, 880, 2.5, t, 1, .4 if T > .3 else 1., s_talk(s, t) * (t > c[3] and t < c[4] or t > c[5]), .5); devil(b, 1590, 880, 2.5, t + 1, -1, .1, s_talk(s, t) * (c[4] < t < c[5]), .5); Y = min(560 + 260 * T * T * 2, 850); book(b, 960 + 90 * min(T, .75), Y, 1.8, 1.2 * min(T * 2, 1.4), 'II', 'grey', z=34)
    for i in range(34): v = g.uniform(-1, 1), g.uniform(-1.2, -.2); u = min(T, 3.2); x, y = 960 + v[0] * 560 * (1 - math.exp(-u * 1.4)), 560 + v[1] * 420 * (1 - math.exp(-u * 2)) + 110 * u; y = min(y, 866 - (i % 4) * 5); a = i + (u * 3 * v[0] if y < 860 else 0); b.at(x, y, 1., rot=a); b.shape([(-34, -24), (34, -24), (34, 24), (-34, 24)], 2.4, smooth=False); [b.pen([(-26, -12 + 9 * j), (26, -12 + 9 * j)], 1.4, 'grey') for j in range(3)]; b.__exit__()
    [b.pen([(960 + 70 * cos(v), 560 + 70 * sin(v)), (960 + 190 * cos(v), 560 + 190 * sin(v))], 8, a=1 - ss(.15, .5, T)) for v in np.linspace(0, 2 * pi, 13)[:-1]] if T < .5 else 0
@shot
def tarfe(s, t, b):
    c = [s.c(i) for i in range(4)]; e = s.c(0, 1); w0 = (s.w(0, 'walks') if s.has(0, 'walks') else e + 3) - .2
    if t < c[1] - .1:
        printed(b, 120, 90, 1680, 24, a=.09); b.on('up'); u = ss(w0, c[1] - .6, t); openbook(b, 500, 850, 1.28, t, lambda: b.printed(lines(250, 13, 60, 16), -282, -272, 250, 13, 17, 'grey', .8), lambda: b.printed(lines(250, 13, 90, 16), 34, -272, 250, 13, 17, 'grey', .8)); openbook(b, 1420, 850, 1.28, t, lambda: pagetext(b, -282, -272, 250, 16), lambda: pagetext(b, 34, -272, 250, 16, start=40)); label(b, 500, 180, '1614', None, 90, 'grey'); label(b, 1420, 180, '1615', None, 90); x = lerp(590, 1330, u); y = 790 - 150 * hop(u) ; g = u < .5; k = 2.6 * ss(e - .2, e + .5, t)
        k > .05 and gent(b, x, y, k, t, .3 * abs(sin(t * 7)), arm=(30, -60 - 20 * hop(u * 2)), line='grey' if g else 'ink', wob=2.6 if g else None); t > e and u < .05 and label(b, 890, 330, 'Don Álvaro Tarfe', '堂阿尔瓦罗·塔尔费' if 0 else '塔尔费', 74, 'grey'); return
    gx = lambda: None
    if t < c[3] - .1:
        printed(b, 120, 90, 1680, 24, a=.09); b.on('up'); table(b, 880, 60, 1860); q = c[2]; b.at(330, 960, 3.6); quixote(b, t, 0, s_talk(s, t) * (t < q), .5, arm=(70, -58 - 8 * sin(t * 3)) if t < q else (30, -30), sit=False); b.__exit__(); gent(b, 780, 1010, 3.3, t, .5 * abs(sin(t * 7)) * (t > q), d=1, arm=(-6, -140) if t > q - .8 else (40, -70), mood=.4); gent(b, 1600, 1010, 3.5, t + 1, .4 * abs(sin(t * 5)) * (q > t > c[1] + 3), d=-1, arm=(58, -88), mood=-.4); b.shape([(1130, 420), (1400, 400), (1412, 760), (1142, 780)], 4.4, smooth=False); pagetext(b, 1165, 470, 215, 8, 20, 27, 6, .7); label(b, 1290, 300, 'the mayor', '镇长', 64); u = ss(q + .1, q + 1.3, t); u > 0 and b.pen([(1170, 716), (1210, 690), (1230, 728), (1270, 696), (1300, 724), (1370, 700)], 5, u=u); t > q + 1.2 and (b.fill(b.oval(1364, 742, 26 * back_(q + 1.2, q + 1.5, t)), 'rust'), b.pen(b.oval(1364, 742, 15), 3, close=True)); return
    printed(b, 120, 90, 1680, 24, a=.09); b.on('up'); T = t - c[3]; n = 6       # a book in a book in a book
    for i in range(n):
        k = .40 ** (i - T * .16); 
        if k > 2.6: continue
        b.at(960, 500, k); b.shape([(-880, -470), (0, -440), (880, -470), (880, 470), (0, 440), (-880, 470)], 5 / max(k, .3) ** .5, smooth=False); b.pen([(0, -440), (0, 440)], 4); pagetext(b, -800, -370, 700, 17, 34, 46, 10 * i, .35); pagetext(b, 100, -370, 330, 17, 34, 46, 7 * i, .35) if 0 else None; k > .05 and (b.at(560, 440, 3.3), quixote(b, t, 0, s_talk(s, t) * .0, -.4, arm=(34, -56), sit=False), b.__exit__()); b.__exit__()
    q = s.lines[3]['end'] - s.start - 1.0; label(b, 1590, 180, '1615', None, 150, 'ink', ss(q, q + .3, t))
@shot
def death(s, t, b):
    c = [s.c(0), s.c(1), s.c(1, 1), s.c(2)]; b.dark = lerp(.25, .62, ss(0, 5, t)); printed(b, 120, 90, 1680, 24, a=.08); b.on('up'); home = ss(c[1] - .4, c[1] + .4, t)
    if t < c[1] - .3: gy = ground(b, 806, ph=.3, a=.4); b.on('up'); x = lerp(1500, 620, ss(0, c[1], t)); knight(b, x, gy(x) + 18, 1.7, t * .55, .5, lance=.9, look=.5, d=-1, sad=1); squire(b, x + 420, gy(x + 420) + 18, 1.65, t * .55, .5, d=-1, look=.4); return
    b.shape([(330, 900), (330, 420), (380, 420), (380, 900)], 4.6, smooth=False); b.shape([(1420, 900), (1420, 560), (1470, 560), (1470, 900)], 4.6, smooth=False); b.shape([(380, 720), (1420, 720), (1420, 840), (380, 840)], 4.6, smooth=False); b.hatch([(380, 720), (1420, 720), (1420, 840), (380, 840)], .9, 11, 2.2, smooth=False); b.shape([(390, 720), (400, 600), (520, 560), (660, 610), (680, 720)], 4.2); b.hatch([(390, 720), (400, 600), (450, 580), (470, 720)], .4, 8, 1.8); br = 5 * sin(t * 1.1) * (1 - ss(s.e(2) - .2, s.e(2) + 1., t)); b.shape([(600, 724), (640, 650 - br), (860, 620 - br), (1180, 640), (1400, 680), (1410, 724)], 4.4); b.hatch([(600, 724), (640, 650 - br), (860, 620 - br), (1180, 640), (1400, 680), (1410, 724)], 1.35, 13, 1.8); gone = t > s.e(2) + 1.
    b.at(566, 662, 3.1, rot=-1.15); b.at(-2, 88); 
    hd = 1 if not gone else 0; b.__exit__(); b.__exit__(); b.at(560, 640, 3.4, rot=-1.0); b.shape([(-12, 22), (-14, -6), (-8, -26), (6, -30), (17, -20), (18, -8), (30, 4), (19, 8), (18, 18), (10, 30), (-4, 30)], 2.6); b.hatch([(-12, 22), (-14, -6), (-8, -20), (-4, 4), (0, 26)], .4, 4.4, 1.2); b.pen([(8, -5), (15, -4)], 2.2) if gone or (t % 4) < .2 else b.dot(12, -5, 2.3); b.pen([(4, -14), (12, -17), (19, -13)], 2.8); m = s_talk(s, t) * (c[1] < t < c[3] - .5); b.shape([(4, 30), (14, 24), (20, 32 + 3 * m), (16, 52 + 3 * m), (10, 62 + 3 * m), (6, 48)], 2.); b.pen([(20, 14), (30, 16), (38, 8)], 3.); m > .2 and b.fill(b.oval(17, 21, 3.4, 1 + 2.4 * m), 'ink'); b.scrib([(-14, 0), (-10, -26), (8, -32)], 1.8, turns=9, amp=4); b.__exit__(); b.pen([(720, 640 - br), (820, 700), (930, 690)], 34); b.pen([(720, 640 - br), (820, 700), (930, 690)], 26, 'white'); b.shape(b.oval(942, 692, 20, 14), 3.4)
    cry = t > c[3] - .3; b.at(1160, 900, 3.0); b.at(0, 0, -1, 1); sancho(b, t, s_talk(s, t) * 0 + (.35 * abs(sin(t * 5)) if c[3] < t < s.e(2) else 0), arm=(66, -58), hat=False, mood=.6, legs=False, look=.5 if gone else .2, tear=(t * .55) if cry else 0.); b.__exit__(); b.__exit__(); b.shape([(1620, 900), (1620, 700), (1780, 700), (1780, 900)], 4, smooth=False); fl = 1 - ss(s.e(2) + 1.0, s.e(2) + 1.5, t); b.shape([(1686, 700), (1686, 610), (1714, 610), (1714, 700)], 3.4, smooth=False); fl > .02 and b.shape([(1700, 606), (1688, 580), (1700 + 5 * sin(t * 9), 546 - 6 * sin(t * 13)), (1712, 580)], 3.); fl < .98 and b.scrib([(1700, 600), (1712, 540), (1690, 470), (1708, 400)], 2.4, 'grey', turns=6, amp=10, a=1 - fl); b.pen([(200, 906), (960, 900), (1800, 906)], 6, taper=.1); b.pen([(210, 890), (270, 470)], 9, taper=.1); b.fill([(268, 480), (330, 500), (318, 560), (292, 620), (276, 560)], 'rust', a=1.)
@shot
def pen(s, t, b):
    c = [s.c(0), s.c(0, 1), s.c(1)]; b.dark = .5; printed(b, 120, 90, 1680, 24, a=.10); b.on('up'); sw = .10 * math.exp(-t * .25) * sin(t * 1.9); X = 960 + 260 * sin(sw); b.pen([(560, 64), (960, 58), (1360, 64)], 9, taper=.2); b.pen([(960, 60), (lerp(960, X, .6), 200), (X, 320)], 3.2, taper=0.); b.at(X, 320, 1., rot=-sw * 1.6); feather(b, 0, 420, 420, -pi / 2, w=4.4); b.shape([(-9, 420), (9, 420), (3, 474), (0, 486), (-3, 474)], 3.); b.__exit__(); u = ss(c[1], c[1] + 2.8, t); b.on('page'); tx = 'Para mi sola nacio don Quixote, y yo para el'; b.text(tx[:int(len(tx) * u)], 960, 880, 74, 'ink', 'it') if u > 0 else 0
    if t > c[2] - .2: b.text('1616', 1560, 420, 130, 'ink', 'rm', ss(c[2] - .1, c[2] + .6, t))
@shot
def end(s, t, b):
    c = [s.c(0), s.c(0, 1), s.c(1)]; printed(b, 120, 90, 1680, 24, a=.10); b.on('up'); W_ = [s.w(0, x) - .2 if s.has(0, x) else c[1] + .7 * i for i, x in enumerate(('painted', 'danced', 'filmed'))]
    if t < c[2] - .1:
        fr = lambda x, w, h: (b.shape([(x - w / 2 - 22, 440 - h / 2 - 22), (x + w / 2 + 22, 440 - h / 2 - 22), (x + w / 2 + 22, 440 + h / 2 + 22), (x - w / 2 - 22, 440 + h / 2 + 22)], 5, smooth=False), b.shape([(x - w / 2, 440 - h / 2), (x + w / 2, 440 - h / 2), (x + w / 2, 440 + h / 2), (x - w / 2, 440 + h / 2)], 3.4, smooth=False))
        if t < c[1] - .1: n = int(np.clip((t - c[0]) * 9, 0, 34)); [book(b, 170 + (i % 12) * 144, 330 + (i // 12) * 210, 1.45, .06 * sin(i * 5), ('Q', 'II', 'DQ', 'Q!')[i % 4], c='white' if i % 3 else 'grey', z=26) for i in range(n)]; return
        t > W_[0] and (fr(330, 420, 520), knight(b, 310, 610, 1.35, 0, 0., lance=-1.2)); t > W_[1] and (b.pen([(740, 706), (960, 700), (1180, 706)], 7), b.at(960, 700 - 60 * abs(sin(t * 4)), 2.3, rot=.12 * sin(t * 4)), b.pen([(0, -84), (-10, -40), (-4, 0)], 9), b.pen([(0, -84), (50, -60 - 16 * sin(t * 4)), (94, -78 - 30 * sin(t * 4))], 9), b.at(0, -84), quixote(b, t, -1.0, 0, 0, sit=False), b.__exit__(), b.__exit__())
        if t > W_[2]: b.at(1540, 720, 2.1); [b.pen([(0, -90), (x, 60)], 6) for x in (-50, 4, 54)]; b.shape([(-62, -170), (44, -170), (44, -90), (-62, -90)], 3.4, smooth=False); b.hatch([(-62, -170), (-20, -170), (-20, -90), (-62, -90)], .5, 6, 1.6, smooth=False); [(b.shape(b.oval(x, -200, 34), 3.2), [b.pen([(x, -200), (x + 30 * cos(t * 5 + v), -200 + 30 * sin(t * 5 + v))], 2.6) for v in (0, 2.1, 4.2)]) for x in (-38, 30)]; b.shape([(-62, -146), (-104, -156), (-104, -104), (-62, -114)], 3.2, smooth=False); b.__exit__()
        return
    gy = ground(b, 806, ph=.4); b.on('up'); T = t - c[2]; a1, a2, tn, go2 = .0, s.e(1) + .5 - c[2], s.e(1) + 1.6 - c[2], s.e(1) + 2.4 - c[2]; credit_(b, ss(.1, .5, T)); label(b, 1430, 420, '2026', None, 64, 'grey', ss(.1, .5, T)); d = 1 if T < tn + .35 else -1; u = min(max((T - tn) / .7, 0), 1); k = 2.5 * max(abs(cos(u * pi)), .12); x = 620 if T < go2 else 620 - (T - go2) ** 1.7 * 330; look = 0 if T < .4 else -.35 if T < a2 else .25; b.at(x, gy(x) + 20, k * d, 2.5); nag(b, t, 0. if T < go2 else 1.); b.shape([(-24, -122), (0, -116), (28, -122), (26, -96), (0, -90), (-22, -96)], 2.8); b.at(0, -122); quixote(b, t, -.5, 0, look, sad=1 if T > a2 - .3 else 0); b.__exit__(); b.__exit__()
@shot
def credit(s, t, b):
    gy = ground(b, 806, ph=.4); b.on('page'); n = 16; [b.fill([(620 - 44 * i - 8, gy(620 - 44 * i) + 22 + 9 * (i % 2)), (620 - 44 * i, gy(620 - 44 * i) + 14 + 9 * (i % 2)), (620 - 44 * i + 9, gy(620 - 44 * i) + 22 + 9 * (i % 2)), (620 - 44 * i, gy(620 - 44 * i) + 28 + 9 * (i % 2))], 'ink', a=.8) for i in range(n)]; b.on('up'); credit_(b, 1.); label(b, 1430, 420, '2026', None, 64, 'grey'); x = lerp(-200, 560, ss(.6, 3.0, t)); q = s.c(0, 1); squire(b, x if t < q + .6 else x - (t - q - .6) ** 1.6 * 190, gy(x) + 20, 2.2, t, 1. if t < 3. or t > q + .6 else 0., d=1 if t < q + .5 else -1, look=-.2 if 3. < t < q + .5 else 0)
