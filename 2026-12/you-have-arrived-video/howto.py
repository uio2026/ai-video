"""The company film: flat shapes in three inks, a little out of register, twelve pictures a second."""
import numpy as np, skia
from sets import font, ck, pen, text
from timeline import T
from acting import ease, back, on2, sm, lin, key
W, H = 1920, 1080
GRAIN = 1.          # 0 draws the same picture without its random grain, for the check
BG, RED, TEA, INK_, YEL, PAP = '#f6dfae', '#e5533d', '#1f7f80', '#1d2340', '#f3b43c', '#fff6e2'


def man(c, x, y, s=1., col_=RED, a=255, face='smile', arms=0., bow=True, lines=False, wob=0.):
    """The passenger of the instruction film: a round head on a round body."""
    c.save(); c.translate(x, y); c.rotate(wob); c.scale(s, s); P = pen(col_, a); K = pen(INK_, a, 9)
    if lines: P = pen(INK_, a, 7); K = P
    for k in (-1, 1): c.drawLine(k * 26, 118, k * 30, 188, pen(INK_, a, 20) if not lines else K); c.drawLine(k * 52, 20, k * (104 - 14 * arms), 70 - 130 * arms, pen(col_, a, 26) if not lines else K)
    q = skia.Path(); q.addRoundRect(skia.Rect(-66, -20, 66, 136), 58, 58); c.drawPath(q, P)
    c.drawCircle(0, -78, 66, pen('#fbe3c0', a) if not lines else K)
    if not lines:
        q = skia.Path(); q.addArc(skia.Rect(-66, -144, 66, -12), 180, 180); q.close(); c.save(); c.translate(0, -30); c.scale(1.04, .62); c.translate(0, -24); c.drawPath(q, pen(INK_, a)); c.restore()
        [c.drawCircle(k * 24, -76, 7.5, pen(INK_, a)) for k in (-1, 1)]; 
        if face == 'smile': c.drawArc(skia.Rect(-30, -84, 30, -36), 25, 130, False, pen(INK_, a, 7))
        else: c.drawLine(-16, -46, 16, -46, pen(INK_, a, 7))
        if bow: q = skia.Path(); q.addPoly([skia.Point(*p) for p in ((-30, -14), (0, -2), (30, -14), (30, 20), (0, 6), (-30, 20))], True); c.drawPath(q, pen(YEL, a))
    c.restore()


def lampc(c, x, y, col_, on, n, r=46):
    if on > 0: [c.drawLine(x + np.cos(a) * (r + 18), y + np.sin(a) * (r + 18), x + np.cos(a) * (r + 18 + 46 * on), y + np.sin(a) * (r + 18 + 46 * on), pen(col_, 255, 11)) for a in np.arange(9) * np.pi / 8 + np.pi]
    c.drawRect(skia.Rect(x - 20, y + r - 14, x + 20, y + r + 26), pen(INK_)); c.drawCircle(x, y, r, pen(col_ if on > 0 else '#cdbb92')); c.drawCircle(x, y, r, pen(INK_, 255, 8)); text(c, str(n), x, y + 21, font('Righteous.ttf', 60), INK_, .5)


def cabin(c, x, y, s=1., l1=0., l2=0., door=0., two=True, col_=TEA):
    c.save(); c.translate(x, y); c.scale(s, s); c.drawRoundRect(skia.Rect(-190, -330, 190, 270), 150, 60, pen(col_)); c.drawRoundRect(skia.Rect(-140, -230, 140, 250), 20, 20, pen(PAP)); c.drawRoundRect(skia.Rect(-215, 250, 215, 290), 14, 14, pen(INK_))
    lampc(c, -84 if two else 0, -400, '#fff2b8' if 0 else YEL, l1, 1); two and lampc(c, 84, -400, RED, l2, 2); c.restore()


def draw(t):
    """One picture of the film at t seconds, as an array."""
    s0 = T['shots']['how'][0]; a = [tuple(x - s0 for x in T['lines'][f'how{i}'][:2]) for i in range(1, 6)]; t = on2(t); s = skia.Surface(W, H); c = s.getCanvas(); c.clear(ck(BG)); r = np.random.default_rng(int(t * 12)); jx, jy = r.uniform(-2.2, 2.2, 2); c.translate(jx, jy); J, R = 'Jost.ttf', 'Righteous.ttf'
    def rays(cx, cy, h): c.save(); c.translate(cx, cy); c.rotate(t * 5); [c.drawPath(P, pen(h)) for P in [_wedge(i) for i in range(14)]]; c.restore()
    if t < a[0][0] - .15:                                           # the title
        rays(960, 560, '#f1cf8c'); u = back(t, .15, .7); c.save(); c.translate(960, 470); c.scale(u, u); text(c, 'HOW IT WORKS', 0, 0, font(R, 190), RED, .5); c.restore(); u = ease(t, .6, 1.0); text(c, 'A film by Elsewhere for our passengers', 960, 620, font(J, 62, 600), INK_, .5) if u > .1 else None
        for i in range(9): c.drawCircle(960 + (i - 4) * 90, 730, 16 * back(t, .5 + i * .05, .8 + i * .05), pen([TEA, RED, YEL][i % 3]))
    elif t < a[1][0] - .25:                                          # far too heavy
        k = a[0]; rays(1330, 470, '#f1cf8c'); drop = ease(t, k[0] + 1.6, k[0] + 2.0); bob = np.sin(t * 7) * 6
        text(c, 'WE NEVER SEND', 480, 380, font(R, 112), INK_, .5); u = back(t, k[0] + .9, k[0] + 1.2) if t > k[0] + .9 else 0; c.save(); c.translate(480, 620); c.scale(u, u); text(c, 'YOU', 0, 0, font(R, 220), RED, .5); c.restore()
        c.drawRoundRect(skia.Rect(1130, 700, 1530, 780), 18, 18, pen(TEA)); c.drawRoundRect(skia.Rect(1080, 660 + 26 * drop, 1580, 700 + 26 * drop), 14, 14, pen(INK_)); c.drawCircle(1330, 745, 28, pen(PAP)); an = -2.6 + 2.0 * drop + .06 * np.sin(t * 20) * drop; c.drawLine(1330, 745, 1330 + np.cos(an) * 24, 745 + np.sin(an) * 24, pen(RED, 255, 6)); man(c, 1330, 470 + 26 * drop + bob * .3, 1.0, arms=.2 + .1 * np.sin(t * 6)); 
        if drop > .5: text(c, '80 KG!', 1720, 560, font(R, 92), RED, .5)
    elif t < a[2][0] - .35:                                          # lamp one reads
        k = a[1]; on = ease(t, k[0], k[0] + .25); y = 300 + 420 * ((t - k[0]) * .55 % 1); cabin(c, 560, 570, 1.05, l1=on * (.7 + .3 * np.sin(t * 14)), two=True); man(c, 560, 560, .92, face='smile')
        if on > .5: c.save(); c.clipRect(skia.Rect(415, 330, 705, 830)); c.drawRect(skia.Rect(400, y, 720, y + 26), pen(YEL, 210)); c.restore()
        L_ = ['EYES, BROWN: 2', 'BOW TIE: 1', 'BIRTHDAY SONG: 1', 'LEFT KNEE, SORE: 1', 'LOVE, FOR DAUGHTER: ALL', 'EYEBROWS: 2']; n = int(np.clip((t - k[0] - .2) / (k[1] - k[0] - .3) * 6, 0, 6)); c.drawRect(skia.Rect(1010, 190, 1748, 260 + 96 * max(n, 1)), pen(PAP)); [c.drawCircle(1026 + i * 32, 260 + 96 * max(n, 1), 16, pen(PAP)) for i in range(23)]
        text(c, 'YOU, IN FULL', 1379, 252, font(R, 52), RED, .5); [text(c, q, 1050, 334 + i * 90, font(J, 46, 600), INK_) for i, q in enumerate(L_[:n])]
    elif t < a[3][0] - .45:                                          # the list goes over, and they make you again
        k = a[2]; mid = k[0] + (k[1] - k[0]) * .42; u = ease(t, k[0], mid); c.drawCircle(1500, 330, 250, pen('#f1cf8c')); cabin(c, 420, 590, .80, l1=0); man(c, 420, 582, .70); cabin(c, 1500, 590, .80, col_=RED, two=False, l1=1. if t > mid else 0)
        if u < 1:
            q = 420 + 1080 * u; y = 500 - 330 * np.sin(np.pi * u); c.save(); c.translate(q, y); c.rotate(-30 + 60 * u); c.drawRect(skia.Rect(-60, -80, 60, 80), pen(PAP)); [c.drawLine(-42, -56 + i * 24, 42 - 14 * (i % 2), -56 + i * 24, pen(INK_, 255, 6)) for i in range(5)]; c.restore()
        for i in range(12): x = 520 + i * 80; c.drawCircle(x, 500 - 330 * np.sin(np.pi * (x - 420) / 1080), 6, pen(INK_, 130))
        b = ease(t, mid, mid + .6)
        if b > 0: c.save(); c.clipRect(skia.Rect(1300, 860 - 560 * b, 1700, 900)); man(c, 1500, 582, .70, arms=ease(t, mid + .6, mid + .8)); c.restore()
        if t > k[1] - .75: u = back(t, k[1] - .75, k[1] - .45); c.save(); c.translate(1690, 330); c.rotate(12); c.scale(u, u); c.drawCircle(0, 0, 128, pen(YEL)); text(c, 'FRESH!', 0, 22, font(R, 66), INK_, .5); c.restore()
    elif t < a[4][0] - .30:                                          # lamp two
        k = a[3]; z = k[1] + .35; on = ease(t, k[0] + .7, k[0] + .8) * (1 - ease(t, z + .5, z + .7)); cabin(c, 960, 590, 1.05, l2=on * (.8 + .2 * np.sin(t * 20))); g = lin(t, z, z + .25)
        if g < 1: man(c, 960, 580, .92 * (1 - .9 * g), a=int(255 * (1 - g * .3)), wob=g * 140, face='smile' if t < z - .2 else 'flat')
        if t >= z: 
            v = min((t - z) * 1.5, 1.); [c.drawCircle(960 + np.cos(q) * 150 * sm(v), 570 + np.sin(q) * 120 * sm(v), 26 * (1 - v) + .1, pen('#cdbb92')) for q in np.arange(8) * np.pi / 4]
            f = min((t - z) ** 2 * 2.6, 1); by = 520 + 300 * f; c.save(); c.translate(960, by); c.rotate(20 * (1 - f)); q = skia.Path(); q.addPoly([skia.Point(*p) for p in ((-34, -20), (0, -4), (34, -20), (34, 20), (0, 4), (-34, 20))], True); c.drawPath(q, pen(YEL)); c.restore()
    else:                                                            # nobody has ever complained
        k = a[4]; rays(960, 480, '#f1cf8c'); u = back(t, k[0] - .3, k[0] + .1); c.save(); c.translate(960, 400); c.scale(u, u); c.drawCircle(0, 0, 250, pen(YEL)); c.drawCircle(0, 0, 250, pen(INK_, 255, 14)); [c.drawOval(skia.Rect(q * 86 - 20, -90, q * 86 + 20, -10), pen(INK_)) for q in (-1, 1)]; c.drawArc(skia.Rect(-140, -110, 140, 150), 20, 140, False, pen(INK_, 255, 22)); c.restore()
        t2 = k[0] + (k[1] - k[0]) * .45; text(c, '1/3 of a second', 960, 760, font(R, 84), TEA, .5) if t < t2 else text(c, 'NOBODY HAS EVER COMPLAINED', 960, 760, font(R, 84), RED, .5)
    im = s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3].astype('f4'); im = np.stack([np.roll(im[..., 0], (1, -3), (0, 1)), im[..., 1], np.roll(im[..., 2], (-1, 2), (0, 1))], -1)      # out of register
    n = np.random.default_rng(int(t * 12) + 5); g = n.normal(0, 1, (H // 2, W // 2)).repeat(2, 0).repeat(2, 1)[..., None] * 3. * GRAIN; im = im * (1 - .10 * _vig()) + g
    for _ in range(3): x = n.integers(30, W - 30); im[:, x:x + 2] = im[:, x:x + 2] * .93 + 14
    return np.clip(im * (1 + .015 * np.sin(t * 31)), 0, 255).astype('u1')


def _wedge(i): p = skia.Path(); p.moveTo(0, 0); a, b = i * 2 * np.pi / 14, (i + .5) * 2 * np.pi / 14; p.lineTo(1500 * np.cos(a), 1500 * np.sin(a)); p.lineTo(1500 * np.cos(b), 1500 * np.sin(b)); p.close(); return p
_v = None
def _vig():
    global _v
    if _v is None: y, x = np.mgrid[0:H, 0:W]; _v = (((x / W - .5) ** 2 + (y / H - .5) ** 2) * 4 ** 1.2)[..., None].astype('f4')
    return _v
