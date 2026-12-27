"""The banknote round the picture: tinted paper, borders and rosettes drawn as one endless curve, lettering and stamps."""
import math
from functools import lru_cache
import numpy as np, skia, cv2
import engrave as E
from engrave import W, H, NX, NY, NW, NH, clamp, lerp, ease, ramp, font, tw
RED = (176, 40, 34)
# paper, ink, the pale ink of the pattern under everything, the issuer
THEME = dict(
 sea=((236, 230, 208), (20, 48, 92), (196, 212, 212), 'BANK OF THE SEA BED', '海底银行'), yap=((238, 230, 204), (16, 68, 92), (200, 216, 200), 'THE ISLAND OF YAP', '雅浦岛'), barter=((238, 228, 204), (92, 58, 22), (224, 206, 170), 'THE NEIGHBOURHOOD', '街坊邻居'),
 clay=((240, 224, 202), (126, 48, 24), (232, 200, 172), 'URUK', '乌鲁克'), coin=((240, 232, 200), (98, 74, 8), (228, 212, 156), 'LYDIA', '吕底亚'), tally=((236, 226, 206), (74, 44, 24), (218, 202, 176), 'THE EXCHEQUER', '英国财政署'),
 paper=((240, 230, 220), (92, 28, 78), (226, 204, 214), 'SICHUAN', '四川'), bank=((236, 232, 220), (30, 32, 38), (210, 208, 198), 'LONDON', '伦敦'), hungary=((230, 230, 224), (62, 66, 74), (206, 208, 204), 'BUDAPEST', '布达佩斯'),
 gold=((234, 236, 214), (12, 74, 48), (202, 218, 190), 'NEW YORK', '纽约'), nixon=((234, 236, 216), (22, 66, 58), (200, 216, 196), 'WASHINGTON', '华盛顿'), now=((236, 232, 226), (62, 40, 122), (214, 206, 228), 'WHEREVER YOU ARE', '你所在的地方'), all=((240, 234, 214), (40, 44, 70), (218, 212, 196), 'EVERYBODY', '每一个人'))


def P(col, a=1., w=0., blur=0.): p = skia.Paint(AntiAlias=True, Color=skia.Color(*map(int, col), int(255 * clamp(a)))); (p.setStyle(skia.Paint.kStroke_Style), p.setStrokeWidth(w), p.setStrokeCap(skia.Paint.kRound_Cap), p.setStrokeJoin(skia.Paint.kRound_Join)) if w else None; p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur)) if blur else None; return p
def curve(x, y, close=False): b = skia.Path(); b.addPoly([skia.Point(float(a), float(c)) for a, c in zip(x, y)], close); return b
def rosette(c, x, y, r, col, a=1., w=1.1, turn=0., n=(24, 7, 3), k=1.):
    """A guilloche: rings of waves that run through each other. k below 1 draws only part of the curve."""
    q = np.linspace(0, 2 * math.pi * k, 720)
    for i in range(n[2] * 2): ph = math.pi * i / n[2]; R = r * (.72 + .15 * np.cos(n[0] * q + ph + turn) + .11 * np.cos(n[1] * q + ph * 2 - turn * .6)); c.drawPath(curve(x + R * np.cos(q), y + R * np.sin(q)), P(col, a, w))
    for i in range(3): R = r * (.30 + .10 * np.cos(n[1] * 2 * q + i * 2.1 - turn)); c.drawPath(curve(x + R * np.cos(q), y + R * np.sin(q)), P(col, a, w))
def braid(c, x0, y0, x1, y1, amp, col, phase, n=5, per=54., w=1.1):
    L = math.hypot(x1 - x0, y1 - y0); m = max(2, round(L / per)); q = np.linspace(0, 1, int(L / 5)); dx, dy = (x1 - x0) / L, (y1 - y0) / L
    for i in range(n): d = amp * np.sin(2 * math.pi * (m * q + i / n) + phase) * (.75 + .25 * np.cos(2 * math.pi * m * q / 3 + phase)); c.drawPath(curve(x0 + (x1 - x0) * q - dy * d, y0 + (y1 - y0) * q + dx * d), P(col, 1, w))
@lru_cache(None)
def under(theme):
    """The paper with the pale pattern that is printed first."""
    pap, _, pale, *_ = THEME[theme]; y, x = np.mgrid[0:H, 0:W].astype('f4'); u, v = (x - W / 2) / 540, (y - NY - NH / 2) / 540; r, t = np.hypot(u, v), np.arctan2(v, u); f = 120 * r + 5 * np.sin(8 * t + 4 * r) + 2 * np.sin(24 * t - 9 * r); d = np.abs((f / math.pi) % 1 - .5) * 2; k = np.clip((d - .60) * 3, 0, 1) * np.clip((NY + NH + 58 - y) / 60, 0, 1) * .6
    im = np.zeros((H, W, 4), np.uint8); g = cv2.GaussianBlur(np.random.default_rng(7).normal(0, 1, (H, W)).astype('f4'), (0, 0), 1.3) * 3.2
    for i in range(3): im[..., 2 - i] = np.clip(pap[i] * (1 - k) + pale[i] * k + g, 0, 255)
    im[..., 3] = 255; return im


class Note:
    """One frame of the film."""
    def __init__(s, theme, t, value='', small='', frame=True, k=1.):
        Note.last = s; s.theme, s.t, s.k = theme, t, k; s.pap, s.ink, s.pale, s.issuer, s.issuer_zh = THEME[theme]; s.im = under(theme).copy(); s.sf = skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(W, H, skia.kBGRA_8888_ColorType, skia.kPremul_AlphaType), s.im, W * 4); s.c = s.sf.getCanvas(); s.value, s.small, s.framed = value, small, frame
    def print(s, cov, a=1., box=None):
        """Lay the engraved picture on the paper. a below 1 gives it less ink."""
        x, y, h, w = (box or (NX, NY)) + cov.shape[:2]; q = s.im[y:y + h, x:x + w]; c = cov if a >= .999 else cv2.multiply(cov, np.ones(4), scale=a)
        A, B = cv2.merge([c[..., 0]] * 3), cv2.merge([c[..., 1]] * 3); d = q[..., :3]
        for m, col in ((A, s.ink), (B, RED)): d = cv2.add(cv2.multiply(d, cv2.bitwise_not(m), scale=1 / 255), cv2.multiply(m, (col[2], col[1], col[0], 0), scale=1 / 255))
        q[..., :3] = d
    def text(s, t, x, y, size, a=1., f='head', col=None, align=.5, sp=0., halo=1., stroke=None):
        if a <= .004 or not t: return
        fo = font(f, size); x -= tw(t, size, f, sp) * align; q = [(t, x)] if not sp else []
        if sp:
            for ch in t: q.append((ch, x)); x += fo.measureText(ch) + sp
        if halo: [s.c.drawString(ch, u, y, fo, P(s.pap, a * halo, w=max(7, size * .24))) for ch, u in q]
        for ch, u in q: s.c.drawString(ch, u, y, fo, P(col or s.ink, a))
    def two(s, en, zh, x, y, size, a=1., f='head', col=None, align=.5, sp=0., gap=1.02, zk=.56): s.text(en, x, y, size, a, f, col, align, sp); s.text(zh, x, y + size * gap * .82, size * zk, a, 'zh', col, align)
    def tag(s, en, zh, x, y, size=44, a=1., col=None, tail=None):
        """A small label on a card, with a string to what it belongs to."""
        if a <= .004: return
        w = max(tw(en, size), tw(zh, size * .62, 'zh')) + 56; h = size * 2.05; col = col or s.ink
        if tail: s.c.drawLine(x, y, *tail, P(s.pap, a, 7)); s.c.drawLine(x, y, *tail, P(col, a, 2.4)); s.c.drawCircle(*tail, 6, P(col, a))
        r = skia.Rect.MakeXYWH(x - w / 2, y - h / 2, w, h); s.c.drawRoundRect(r, 12, 12, P(s.pap, a)); s.c.drawRoundRect(r, 12, 12, P(col, a, 3)); r.inset(7, 7); s.c.drawRoundRect(r, 7, 7, P(col, a, 1)); s.text(en, x, y + size * .02, size, a, col=col, halo=0); s.text(zh, x, y + size * .74, size * .62, a, 'zh', col=col, halo=0)
    def stamp(s, en, zh, x, y, size, k, deg=-8, col=RED):
        """A rubber stamp: k runs from 0 to 1 as it comes down."""
        if k <= 0: return
        z = 1 + 1.2 * (1 - ease(k)) ** 2; s.c.save(); s.c.translate(x, y); s.c.rotate(deg); s.c.scale(z, z); w = max(tw(en, size, 'num', 3), tw(zh, size * .55, 'zh')) + 70; r = skia.Rect.MakeXYWH(-w / 2, -size * 1.02, w, size * 2.05); a = ease(k) * .92
        s.c.drawRoundRect(r, 14, 14, P(s.pap, a * .86)); s.c.drawRoundRect(r, 14, 14, P(col, a, 7)); s.text(en, 0, size * .06, size, a, 'num', col, sp=3, halo=0); s.text(zh, 0, size * .74, size * .55, a, 'zh', col, halo=0); s.c.restore()
    def line(s, x0, y0, x1, y1, w=3., a=1., col=None, k=1.): s.c.drawLine(x0, y0, lerp(x0, x1, k), lerp(y0, y1, k), P(col or s.ink, a, w)) if a > .004 and k > 0 else None
    def arc(s, p, q, bend, w=3., a=1., col=None, k=1.):
        """A bent line from p to q, drawn as far as k."""
        if a <= .004 or k <= 0: return
        u = np.linspace(0, k, 40); m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2 - bend); s.c.save(); s.c.clipRect(skia.Rect.MakeLTRB(NX + 6, NY + 6, NX + NW - 6, NY + NH - 6)); x, y = [(1 - u) ** 2 * p[i] + 2 * u * (1 - u) * m[i] + u * u * q[i] for i in (0, 1)]; s.c.drawPath(curve(x, y), P(s.pap, a, w + 5)); s.c.drawPath(curve(x, y), P(col or s.ink, a, w)); s.c.restore()
    def finish(s):
        """The border goes on last: braids, corner rosettes with the value, the issuer and the running number."""
        if not s.framed: return s.im
        c, t = s.c, s.t; X0, Y0, X1, Y1 = 50, 26, W - 50, NY + NH + 30; ix0, iy0, ix1, iy1 = NX, NY, NX + NW, NY + NH
        for r in ((X0, Y0, X1, iy0), (X0, iy1, X1, Y1), (X0, iy0, ix0, iy1), (ix1, iy0, X1, iy1)): c.drawRect(skia.Rect.MakeLTRB(*r), P(s.pap))
        ph = t * .5
        for y in ((Y0 + iy0) / 2, (Y1 + iy1) / 2): braid(c, X0 + 6, y, X1 - 6, y, 12, s.ink, ph)
        for x in ((X0 + ix0) / 2, (X1 + ix1) / 2): braid(c, x, Y0 + 6, x, Y1 - 6, 15, s.ink, -ph)
        for (a, b, d, e), w in (((X0, Y0, X1, Y1), 4.), ((X0 + 7, Y0 + 7, X1 - 7, Y1 - 7), 1.2), ((ix0, iy0, ix1, iy1), 3.), ((ix0 + 6, iy0 + 6, ix1 - 6, iy1 - 6), 1.)): c.drawRect(skia.Rect.MakeLTRB(a, b, d, e), P(s.ink, 1, w))
        if s.value:
            z = 58 if len(s.value) < 3 else 46 if len(s.value) < 5 else 36
            for x, y in ((X0 + 74, Y0 + 72), (X1 - 74, Y1 - 72)): c.drawCircle(x, y, 82, P(s.pap)); rosette(c, x, y, 86, s.ink, .9, 1., t * .4); c.drawCircle(x, y, 47, P(s.pap)); c.drawCircle(x, y, 47, P(s.ink, 1, 2)); s.text(s.value, x, y + z * .34 - (8 if s.small else 0), min(z, z * 84 / tw(s.value, z, 'num')), 1, 'num', halo=0); s.text(s.small, x, y + 31, 17, 1, 'body', halo=0)
        w = tw(s.issuer, 34, 'sc', 5) + tw(s.issuer_zh, 27, 'zh') + 96; c.drawRect(skia.Rect.MakeXYWH(W / 2 - w / 2, 18, w, 60), P(s.pap)); c.drawRect(skia.Rect.MakeXYWH(W / 2 - w / 2, 18, w, 60), P(s.ink, 1, 2.6)); s.text(s.issuer, W / 2 - w / 2 + 34, 60, 34, 1, 'sc', align=0, sp=5, halo=0); s.text(s.issuer_zh, W / 2 + w / 2 - 30, 58, 27, 1, 'zh', align=1, halo=0)
        n = f'N° {round(t * E.FPS):07d}'
        for x, y, al in ((X1 - 34, 60, 1), (X0 + 34, Y1 - 11, 0))[W < 1200:]: w = tw(n, 27, 'mono'); c.drawRect(skia.Rect.MakeXYWH(x - w * al - 12, y - 26, w + 24, 36), P(s.pap)); s.text(n, x, y, 27, 1, 'mono', RED, al, halo=0)
        return s.im
