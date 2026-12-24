"""What each shot shows: python film.py ... draws them. The record moves with the hello, so the hello stays in sight and the film's sound runs past in the grooves."""
import functools
import cv2
from cues import *
from gpu import GPU, look
RW, RH = 1920, 1080; R0 = 900.; LIGHT = 299792.458; W_ = None
T = timeline()['by']; h = T['hook']; GONE = h.start + h.e(0) + .02; MOON = GONE + 1.28
DAY, SUN = 86400., 147.1e6                                                          # km from the Earth to the Sun around Christmas
class View:
    """Everything the shaders need for one frame."""
    def __init__(v, t):
        v.t = t; v.cam = None; v.what = 0; v.size = (24., 13.5); v.at = (0., 0.); v.Q = [0.] * 16; v.Q[13] = .22; v.ink = None; v.top = 3.4; v.v = 5.; v.run = t * 5.; v.ampl = .20; v.depth = .52; v.halfw = .33; v.T = t; v.label = None; v.turn = 0.
        v.lamp((-.55, .38, -.75), 7.5); v.fill = (.16, .17, .24); v.over = .55; v.amb = (.026, .019, .013); v.frost = .075; v.field = 1.; v.soft = (-.50, .52, .68); v.spark = (0., -.12, 3.); v.glow = 1.; v.trail = .28; v.haze = .012; v.lens = dict(focus=30., aper=0., expo=1.15, vign=.75, bloom=1.); v.hud = 1.; v.sub = 3
    def lamp(v, d, k, w=.20, c=(1., .87, .66)): d = np.array(d, 'f8'); v.key = d / np.linalg.norm(d), np.array(c) * k, w
    def medal(v, D=33., tilt=.52, x=0., z=0., yaw=0., fov=38., roll=0.): v.ampl = .10; v.v = 9.; v.field = .40; v.lens.update(sat=1.08); e = np.array((x + D * math.sin(tilt) * math.sin(yaw), D * math.cos(tilt), z + D * math.sin(tilt) * math.cos(yaw))); v.cam = look(e, (x, 0, z), fov, roll=roll); v.lens.update(focus=D, aper=.0)
    def canyon(v, x=-3., y=.42, z=.0, ahead=6., ty=-.05, tz=0., fov=52., roll=0.): v.cam = look((x, y, z), (x + ahead, ty, tz), fov, roll=roll); v.lens.update(focus=4.2, aper=.008, sat=1.12); v.amb = tuple(x * .7 for x in v.amb); v.fill = (.10, .10, .14); v.soft = (.2, 1., -.5); v.over = .10; v.top = max(v.top if v.what else .02, .02)
def mix3(a, b, u): return tuple(lerp(p, q, u) for p, q in zip(a, b))
# ------------------------------------------------------------------ ink: flat things that are raised or cut into the metal
class Ink:
    """x and y in the units of the relief, 0, 0 in the middle, y downwards."""
    def __init__(s, size, soft=1.1): s.a, s.sf = surface(RW, RH); s.c = s.sf.getCanvas(); k = RW / size[0]; s.c.translate(RW / 2, RH / 2); s.c.scale(k, k); s.soft = soft; s.k = k
    def paint(s, col, w=0.): p = skia.Paint(AntiAlias=True, Color=skia.Color(*{'up': (255, 0, 255), 'cut': (0, 255, 255), 'flat': (0, 0, 255), 'half': (120, 0, 255), 'none': (0, 0, 0)}[col])); p.setBlendMode(skia.BlendMode.kSrcOver); w and (p.setStyle(skia.Paint.kStroke_Style), p.setStrokeWidth(w), p.setStrokeCap(skia.Paint.kRound_Cap), p.setStrokeJoin(skia.Paint.kRound_Join)); return p
    def line(s, pts, w=.06, col='up', close=False):
        q = skia.Path(); q.moveTo(*pts[0]); [q.lineTo(*p) for p in pts[1:]]; close and q.close(); s.c.drawPath(q, s.paint(col, w))
    def area(s, pts, col='up'): q = skia.Path(); q.moveTo(*pts[0]); [q.lineTo(*p) for p in pts[1:]]; q.close(); s.c.drawPath(q, s.paint(col))
    def ring(s, x, y, r, w=.06, col='up'): s.c.drawCircle(x, y, r, s.paint(col, w))
    def dome(s, x, y, r): p = s.paint('up'); st = [math.sqrt(1 - q * q) * .85 + .15 for q in np.linspace(0, 1, 12)]; p.setShader(skia.GradientShader.MakeRadial(skia.Point(x, y), r, [skia.Color(int(255 * a), 0, 255) for a in st], list(np.linspace(0, 1, 12)))); s.c.drawCircle(x, y, r, p)
    def disc(s, x, y, r, col='up'): s.c.drawCircle(x, y, r, s.paint(col))
    def rect(s, x, y, w, h, col='up', r=.0, line=0.): s.c.drawRoundRect(skia.Rect.MakeXYWH(x, y, w, h), r, r, s.paint(col, line))
    def text(s, tx, x, y, size, col='up', f='Jost', wt=600, align=.5, track=0.): p = s.paint(col); fo = font(f, size * 40, wt); s.c.save(); s.c.translate(x, y); s.c.scale(1 / 40, 1 / 40); text(s.c, tx, 0, 0, fo, p.getColor(), align, track=track * 40); s.c.restore()
    def craft(s, x, y, k, a=0., col='up'):
        """Voyager as a small sign: the dish seen from the side, the arm, the generators."""
        c = s.c; c.save(); c.translate(x, y); c.rotate(math.degrees(a)); c.scale(k, k); q = skia.Path(); q.moveTo(-.10, -.95); q.quadTo(.62, 0, -.10, .95); q.quadTo(.36, 0, -.10, -.95); c.drawPath(q, s.paint(col)); s.rect(.36, -.34, .34, .68, col, .05); s.line([(-.12, -.8), (-.62, 0), (-.12, .8)], .05, col); s.disc(-.62, 0, .10, col); s.line([(.55, .3), (.75, 2.9)], .055, col); s.line([(.55, -.3), (.72, -1.0)], .07, col); s.line([(.74, -1.05), (.92, -1.85)], .24, col); s.line([(.7, 0), (1.5, -.12)], .06, col); s.disc(1.6, -.13, .15, col); c.restore()
    def done(s): s.sf.flushAndSubmit(); return cv2.GaussianBlur(s.a[..., :3].astype('f4') / 255, (0, 0), s.soft)
def drawn(f):
    """Ink that doesn't change is drawn once."""
    return functools.lru_cache(4)(f)
@drawn
def sandwich():
    """Fifty plates of seventy kilobytes, and together they show lunch."""
    a, sf = surface(1100, 500); c = sf.getCanvas(); c.clear(skia.Color(38, 38, 38)); P = lambda v, w=0: skia.Paint(AntiAlias=True, Color=skia.Color(v, v, v), Style=skia.Paint.kStroke_Style if w else skia.Paint.kFill_Style, StrokeWidth=w)
    def layer(y, hh, v, wob=0., n=9, x0=230, x1=870): q = skia.Path(); q.moveTo(x0, y); [q.lineTo(x0 + (x1 - x0) * i / 60, y - wob * abs(math.sin(i / 60 * math.pi * n))) for i in range(61)]; [q.lineTo(x1 - (x1 - x0) * i / 60, y + hh + wob * abs(math.sin(i / 60 * math.pi * n + .7))) for i in range(61)]; q.close(); c.drawPath(q, P(v))
    c.drawOval(skia.Rect.MakeXYWH(110, 395, 880, 70), P(120)); q = skia.Path(); q.moveTo(225, 205); q.cubicTo(230, 60, 870, 60, 875, 205); q.close(); c.drawPath(q, P(235)); layer(212, 26, 95, 14, 11); layer(244, 22, 215, 4, 5); layer(272, 30, 130, 5, 7); layer(306, 18, 245, 10, 6); layer(330, 74, 225, 0, 1); [c.drawOval(skia.Rect.MakeXYWH(x, y, 26, 11), P(150)) for x, y in ((330, 130), (420, 104), (520, 96), (610, 112), (700, 128), (470, 150), (580, 156), (770, 165), (300, 172))]
    c.drawLine(550, 20, 550, 210, P(70, 9)); c.drawCircle(550, 24, 19, P(250)); sf.flushAndSubmit(); im = cv2.GaussianBlur(a[..., 0], (0, 0), 2.5).astype('f4') / 255; o = np.zeros((RH, RW, 3), 'f4'); y, x = np.mgrid[0:RH, 0:RW].astype('f4'); g = 6.0; k = np.clip(y / RH * 500, 0, 499).astype(int), np.clip(x / RW * 1100, 0, 1099).astype(int); u, v = (x % g) - g / 2 + .5, (y % g) - g / 2 + .5; r = np.hypot(u, v); lv = im[k]; o[..., 0] = np.clip((np.maximum(lv - .13, 0) * 4.0 - r) / 1.2, 0, 1); o[..., 2] = 1; pw, ph = RW / 10, RH / 5; e = np.minimum(np.minimum(x % pw, pw - x % pw), np.minimum(y % ph, ph - y % ph)); o *= np.clip((e - 4) / 2, 0, 1)[..., None]; return cv2.GaussianBlur(o, (0, 0), .8)
@drawn
def cover():
    """The instructions on the cover, drawn again and simplified: how to play it, how fast, where we live, and hydrogen as a ruler."""
    i = Ink((24, 13.5)); i.disc(0, 0, 6.35, 'flat'); i.ring(0, 0, 6.35, .12); R = np.random.default_rng(2)
    i.ring(-3.0, -2.75, 1.75, .06); i.ring(-3.0, -2.75, .62, .05); i.disc(-3.0, -2.75, .08); [i.ring(-3.0, -2.75, r, .018, 'half') for r in np.arange(.8, 1.7, .11)]; i.line([(-4.9, -4.35), (-3.5, -4.35), (-3.5, -4.08)], .10); i.line([(-3.5, -4.2), (-3.3, -3.9)], .06)
    for k in range(26): a = -math.pi * .1 - k * .085; tick_ = .16 if (k * 7) % 3 else .32; i.line([(-3 + math.cos(a) * 1.95, -2.75 + math.sin(a) * 1.95), (-3 + math.cos(a) * (1.95 + tick_), -2.75 + math.sin(a) * (1.95 + tick_))], .035)
    i.rect(-4.75, -.55, 3.5, .52, line=.05); i.line([(-3.95, -.62), (-3.95, -1.0)], .06); i.rect(.7, -4.35, 3.1, 1.15, line=.05); [i.line([(.9 + .34 * k, -3.75), (.98 + .34 * k, -4.15 + .5 * (k % 2)), (1.07 + .34 * k, -3.5 - .3 * (k % 3)), (1.16 + .34 * k, -3.75)], .035) for k in range(8)]
    i.rect(.9, -2.6, 2.7, 1.35, line=.05); [i.line([(1.1 + .3 * k, -2.45), (1.1 + .3 * k, -1.4)], .03, 'half') for k in range(9)]; i.rect(.9, -.85, 2.7, 1.35, line=.05); i.ring(2.25, -.18, .48, .06)
    for k in range(15): a = [.0, .35, .62, .95, 1.22, 1.75, 2.2, 2.5, 2.95, 3.35, 3.9, 4.4, 4.95, 5.45, 5.9][k]; r = R.uniform(1.1, 2.75) if k else 3.6; x, y = math.cos(a), math.sin(a) * .82; i.line([(-1.9, 2.9), (-1.9 + x * r, 2.9 + y * r)], .035); [i.line([(-1.9 + x * r * q - y * .09, 2.9 + y * r * q + x * .09), (-1.9 + x * r * q + y * .09, 2.9 + y * r * q - x * .09)], .03) for q in np.linspace(.45, .95, 9)[R.random(9) < .75]]
    [(i.ring(x, 3.5, .52, .05), i.disc(x, 3.5, .07), i.line([(x, 2.98), (x, 2.72)], .05), i.disc(x, 2.68, .07)) for x in (2.55, 4.05)]; i.line([(3.07, 3.5), (3.53, 3.5)], .05); i.line([(3.3, 3.62), (3.3, 3.85)], .05); return i.done()
def words_on(size, items, soft=1.1):
    i = Ink(size, soft); [i.text(*a, **k) for a, k in items]; return i.done()
@drawn
def folder():
    """The old papers, typed in 1981."""
    i = Ink((24, 13.5), 1.0); c = i.c; R = np.random.default_rng(4)
    for x, y, a in ((-1.2, .3, -7), (.5, -.1, 4), (0, 0, -2)):
        c.save(); c.translate(x, y); c.rotate(a); i.rect(-4.3, -6.0, 8.6, 12., 'none', .05); i.rect(-4.3, -6.0, 8.6, 12., 'flat', .05); i.rect(-4.3, -6.0, 8.6, 12., 'up', .05, .07); c.restore()
    c.save(); c.rotate(-2); i.text('1981', -3.6, -4.35, 1.15, 'up', wt=700, align=0.); i.text('VOYAGER 1', 3.6, -4.75, .42, 'up', wt=600, align=1., track=.05); i.text('NO DATA · CARRIER ONLY', 3.6, -4.2, .30, 'up', wt=500, align=1.); i.line([(-3.6, -3.75), (3.6, -3.75)], .05)
    for k in range(17):
        x = -3.6; y = -3.1 + k * .5
        while x < 3.4 - R.random() * 2.2 * (k % 5 == 4): w = R.uniform(.25, .95); i.rect(x, y, min(w, 3.6 - x), .13, 'up', .05); x += w + .16
    i.ring(-1.0, 1.55, 1.0, .07, 'cut'); c.restore(); i.ring(3.0, -5.6, .16, .07); return i.done()
def label(lines):
    """The middle of the record, struck in relief."""
    a, sf = surface(2048, 2048); c = sf.getCanvas()
    for tx, y, size, f, wt, tr in lines: text(c, tx, 1024, y, font(f, size, wt), skia.Color(255, 255, 255), track=tr)
    p = skia.Paint(AntiAlias=True, Color=skia.Color(255, 255, 255), Style=skia.Paint.kStroke_Style, StrokeWidth=5); c.drawCircle(1024, 1024, 905, p); p.setStrokeWidth(2.5); c.drawCircle(1024, 1024, 880, p); sf.flushAndSubmit(); b = a[..., 0].astype('f4') / 255; return cv2.GaussianBlur(b, (0, 0), 2.2) * .6 + cv2.GaussianBlur(b, (0, 0), 5) * .4
TITLE_ = [('ONE LIGHT-DAY', 800, 184, 'Jost', 700, 10), ('一光日', 1500, 300, 'NotoSerifSC', 800, 50)]
CREDIT = [('CREATED BY', 590, 84, 'Jost', 600, 18), ('UIO & CLAUDE', 780, 190, 'Jost', 700, 10), ('由 Uio 和 Claude 制作', 1340, 118, 'NotoSerifSC', 700, 4), ('THANKS FOR WATCHING', 1510, 78, 'Jost', 600, 10), ('谢谢观看', 1640, 86, 'NotoSerifSC', 700, 16)]
# ------------------------------------------------------------------ the shots
def solid(v, what, k, x=0., y=0., press=.30, a=0., b=0., c=0., z0=1.6): v.what = what; Q = v.Q; Q[0], Q[1], Q[2], Q[3], Q[6], Q[7], Q[8], Q[9] = k, x, y, press, a, b, c, z0
CANYON = dict(d=(.70, .30, -.60), k=3.2, w=.105)
def sun(v, on=1.): v.lamp(CANYON['d'], CANYON['k'] * on, CANYON['w'])
def hook(s, u, v):
    on = ss(.5, 3.2, u); g = v.t - GONE; fly = ss(.05, .5, g) * (1 - ss(1.75, 3.0, g)); far = 1 - math.exp(-max(g, 0) * 3.) if g > 0 else 0; v.v = lerp(5., 14., fly); v.run = v.t * 5 + 55 * (max(g, 0) if g < 2 else 2 + (1 - math.exp(-(g - 2) * 2)) / 2) * (g > 0); sun(v, on); v.amb = tuple(x * on for x in v.amb)
    if g > 0 and g < 2.4: v.what = 1; v.size = (24., 13.5); v.at = ((1.28 - g) * 62. - 1., -5.4); v.Q[:4] = [0, 0, 5.2, .5]; v.top = 4.2
    y = lerp(.30, 1.35, ss(.2, 1.1, g)) if g > 0 else lerp(.62, .30, ss(.5, 3., u)); y = lerp(y, .55, ss(2.2, 4., g)); v.canyon(-2.6, y, .05 + .25 * fly, 6., lerp(-.10, .1, fly), -.5 * fly, 55, .02 * math.sin(u * .7)); v.spark = (lerp(-1.0, 7.5, far) + 14 * fly * ss(.05, .5, g) * (1 - ss(1.0, 2.5, g)), -.14, 0.); v.glow = ss(0, .12, g) * (1 + 2.5 * math.exp(-max(g, 0) * 5)); v.hud = ss(.0, .5, g); v.trail = .28 + .8 * fly
def title(s, u, v):
    a = ss(-.2, 2.1, u); b = ss(s.dur - 1.3, s.dur + .15, u); k = a * (1 - b); y = math.exp(lerp(math.log(1.2), math.log(1180.), k)); v.top = .02; g_ = math.exp(-((math.log(y) - 5.3) / 1.0) ** 2); tz = lerp(0., -R0, ss(.35, 1., k)); e = np.array((lerp(-2.6, 60 * math.sin(u * .3), k), y, tz + lerp(.1, 380., k ** 2))); to = np.array((lerp(3., 0., k), 0., tz)); v.cam = look(e, to, lerp(55, 50, k)); az = -.9 + u * .62; v.lamp((math.sin(az), .42, -math.cos(az)), lerp(3.0, 5.0, k), .24); v.over = lerp(.10, .34, k); v.lens.update(sat=1.1); v.soft = (.3, 1., .2); v.amb = (.036, .028, .020); v.label = 'title'; v.lens.update(aper=0., bloom=1.2); v.haze = .012 * (1 - ss(.2, .5, k)); v.spark = (6., -.14 + 6 * k, 0.); v.glow = 1 - .55 * k; v.trail = lerp(.28, 14., k); v.lens['expo'] = 1.15 * (1 - .30 * g_)
def ship(s, u, v):
    L = [s.c(i) - .25 for i in range(len(s.lines))]; dr = u * .01
    if u < L[1]:
        q = u - s.w(0, 'busy') + .7; solid(v, 3, 2.05, -1.6, 4.4, .42, -.10, 0., 0., 1.8); v.Q[4], v.Q[5] = .95 - .25 * ss(0, 1.6, q), .55 + .25 * math.sin(u * .4) + 2.1 * ss(0, 1.8, q); v.Q[11] = 0.; v.Q[12] = 4.35; v.medal(31 - u * .5, .50, 0, .4, -.06 + dr); v.lamp((-.7, .36, -.5), 8.); v.spark = (-9 + u * 1.1, -.12, 6.); v.top = 4.
    elif u < L[2]: q = u - L[1]; solid(v, 2, 2.05, -1.0, .2, .46, -.86 - .03 * q, .55 - .12 * q, .10, 1.3); v.medal(31 - q * .5, .46, .4, 0, .08 - .03 * q); v.lamp((-.75, .36, -.45), 8.); v.spark = (-9 + q * 2.2, -.12, 5.)
    elif u < L[3]:
        q = u - L[2]; b = ss(0, 1., u - s.c(2, 1) + .1); v.ink = sandwich(); v.Q[13] = lerp(.10, .035, b); v.Q[14] = .13; v.size = (28., 15.75); D = math.exp(lerp(math.log(4.6), math.log(41.), b)) - .3 * max(q - 5, 0); v.medal(D, .42, lerp(-1.4, 0, b), lerp(-1.6, 1.3, b), .05); v.lamp((-.75, .42, -.5), 7.5, .26); v.spark = (-9 + q * 2., -.12, 7.); v.top = .6; v.over = .4
    else:
        q = u - L[3]; b = ss(0, 1.1, u - L[4]); v.ink = cover(); v.Q[13] = .085; v.Q[14] = .13; v.medal(lerp(30.5, 15., b) - .25 * q, lerp(.48, .40, b), lerp(0, -1.6, b), lerp(0, -1.9, b), .10 - .02 * q); az = -.9 + .10 * q; v.lamp((math.sin(az), .42, -math.cos(az)), 8., .24); v.spark = (-10 + q * 2.6, -.12, 5.); v.top = .6; v.over = .35
def planets(s, u, v):
    a, b = s.c(1) - .3, s.c(2) - .3; v.top = 4.2
    if u < a:
        e = u - s.w(0, 'volcano') + .3; k = ss(-.4, 1.2, e); v.what = 5; Q = v.Q; Q[0], Q[1], Q[2], Q[3], Q[4], Q[5], Q[6], Q[7], Q[8] = -4.2, .2, 6.4, .4 + u * .05, 6.6, -1.6, 1.9, -.95, 1.35 * out(clamp(e / 2.2), 2) * (.93 + .07 * math.sin(u * 3)) if e > 0 else 0.; v.medal(lerp(32 - u * .4, 15.5, k), lerp(.5, .42, k), lerp(0, 6.3, k), lerp(0, -1.7, k), -.05); v.lamp((-.78, .34, -.42), 8.); v.spark = (-10 + u * 2.2, -.12, 5.)
    elif u < b:
        q = u - a; k = ss(0, 1., u - s.w(1, 'threw') + .15); v.what = 6; Q = v.Q; Q[0], Q[1], Q[2], Q[4], Q[5], Q[6] = 1.6, 1.0, 3.1, -5.2, 2.5, .72; P = [(-13 + 7.2 * x, 5.2 - 1.6 * x ** 1.5) for x in np.linspace(0, 1, 30)]; P += [(-5.8 + 1.8 * math.sin(x * 1.5) + 2.6 * x, 3.6 - 11.5 * x ** 1.25) for x in np.linspace(0, 1, 40)[1:]]; w = ss(.3, s.w(1, 'threw') - a, q) * .43 + .57 * k; n = max(2, int(len(P) * w)); i = Ink(v.size); i.line(P[:n], .09); d = np.subtract(P[n - 1], P[n - 2]); i.craft(*P[n - 1], .42, math.atan2(d[1], d[0]) + math.pi); v.ink = i.done(); v.Q[13] = .20; v.medal(32.5 - .35 * q, .5, 0, 0, .06 - .015 * q); v.lamp((-.75, .36, -.45), 8.); v.spark = (-10 + q * 2.0, -.12, 6.)
    else: q = u - b; k = 1.5 * math.exp(-q * .22); solid(v, 2, k, 2. + 1.4 * q, 1.2 - .75 * q, .46, 1.25, .5 + .08 * q, -.5, 1.5); v.medal(31., .52, 0, 0, 0); v.lamp((-.6, .30, -.65), 7. - .5 * q); v.spark = (-8 + q * 2.4, -.12, 5.)
def dot(s, u, v):
    a = s.w(1, 'off') - .02; off = float(u > a); k = ss(0, 1.5, u - s.c(0, 1) + .3); v.what = 7; v.size = (36., 20.25); v.Q[0], v.Q[1], v.Q[2], v.Q[3] = 3.4, -.9, .055, 1.0; D = math.exp(lerp(math.log(33.), math.log(7.5), k)) - .15 * max(u - s.c(0, 1), 0); v.medal(D, lerp(.45, .30, k), lerp(0, 2.5, k), lerp(0, -.7, k), .03 * u / 10); v.lamp((-.82, .30, .30), 5.2 * (1 - off), .3); v.amb = tuple(x * (1 - .93 * off) for x in v.amb); v.over = .16 * (1 - off); v.fill = tuple(x * (1 - off) for x in v.fill); v.top = 1.; v.Q[3] = 1. - off; v.spark = (-10 + u * 1.7, -.12, 6.); v.glow = lerp(1, 1 - k * .8, 1 - off); w = u - a
    if off: v.what = 0; v.canyon(-4.4 + .1 * w, .9, .5, 6., -.05, 0., 50); v.spark = (2.2 + .9 * w, -.12, 0.); v.glow = 1.3
def edge(s, u, v):
    k = ss(0, 1., u - s.w(0, 'Voyager') + .4); o = ss(0, 1.2, u - s.c(1, 2) + .5); v.what = 8; v.size = (36., 20.25); Q = v.Q; Q[0], Q[1], Q[2], Q[3], Q[4], Q[5] = -9.5, 1.2, 12.5, .8, 1.5, 6.8; lo, hi = s.w(1, 'inside'), s.c(1, 2); Q[6] = .25 + 1.2 * math.exp(-max(u - lo, 0) * .9) * float(u > lo) ; Q[7] = .35 + 1.5 * math.exp(-max(u - hi, 0) * .5) * float(u > hi); x = lerp(-1.5, 6.4, ss(1.5, s.w(0, 'side') + .3, u)); i = Ink(v.size); i.craft(x, -2.6 - .12 * x, .62, math.pi - .12); v.ink = i.done(); v.Q[13] = .22; v.medal(lerp(33, 19, max(k * .0, ss(0, 1.5, u - s.c(1, 1) + .2))), .46, lerp(0, 4.6, ss(0, 1.5, u - s.c(1, 1) + .2)), lerp(0, -1.6, ss(0, 1.5, u - s.c(1, 1) + .2)), -.04 + .006 * u); v.lamp((-.8, .32, -.30), 6.5); v.spark = (-10 + u * 1.2, -.12, 6.4); v.top = 1.6; v.T = v.t
def line(s, u, v):
    a, b = s.c(1) - .3, s.c(2) - .3; x0 = 3.0
    if a <= u < b:
        q = u - a; go = max(u - s.c(1, 1) + .1, 0); v.what = 9; far = .42 * go ** 2.35; v.Q[0], v.Q[1], v.Q[2] = -1.4 + far, 1.0, 0.; i = Ink(v.size); m = -1.6 - far
        if far < 14: i.rect(-6.6 - far, -4.6, 2.9, 6.0, 'flat', .05); i.rect(-6.6 - far, -4.6, 2.9, 6.0, 'up', .05, .16); [i.rect(-6.2 - far + 1.15 * (k % 2), -4.1 + 2.6 * (k // 2), .92, 2.1, 'half', .04) for k in range(4)]; i.disc(-4.15 - far, -1.4, .15); i.line([(-7.4 - far, 1.55), (-2.9 - far, 1.55)], .2)
        m_ = Ink(v.size); m_.dome(.95 - far, -1.75, .80); [m_.c.drawCircle(.95 - far + x, -1.75 + y, r, skia.Paint(AntiAlias=True, Color=skia.Color(0, 0, 0, 13))) for x, y, r in ((-.25, -.2, .19), (.2, .1, .24), (-.1, .42, .13), (.32, -.36, .12), (-.5, .15, .10), (.05, -.45, .09), (.5, .3, .10), (-.3, .1, .08))]; v.ink = i.done() * np.array((.30, 1, 1), 'f4') + m_.done(); v.Q[13] = .55; k = ss(0, 3.5, go); v.medal(lerp(24, 15., k), lerp(.55, 1.24, k), lerp(-1.0, 3., k), lerp(-.6, .4, k), lerp(0, -1.15, k)); v.lamp((-.6, .30, -.70), 7.); v.spark = (-9 + q * 1.8, -.12, 5.); v.top = 1.; v.lens['aper'] = .012 * k; v.run = v.t * 5 + far
    else:
        q = u if u < a else u - b; heal = ss(0, 1.3, u - s.c(2) + .1); pr = 1 - heal; i = Ink(v.size, 1.3)
        if pr > 0: i.line([(x0, -7), (x0, 7)], .14); i.text('ONE LIGHT-DAY', x0 + .5, -3.9, .92, wt=700, align=0., track=.05); i.text('一光日', x0 + .5, -2.35, 1.2, 'up', 'NotoSerifSC', 800, 0., .1)
        im = i.done() * pr; j = Ink(v.size); x = lerp(-8.5, x0 + .1, clamp(u / (s.w(0, 'line') + .1))) if u < a else x0 + 2.2 + .55 * q; x = x if u > a else x + max(u - s.w(0, 'line') - .1, 0) * .55; j.craft(x, .8, .85, math.pi - .02); v.ink = im + j.done(); v.ink[..., 2] = np.minimum(v.ink[..., 2], 1); v.Q[13] = .17; v.what = 0; v.medal(32 - .3 * q, .48, .6, -.4, .06 - .008 * u); v.lamp((-.72, .32, -.52), 7.5 if u < a else 7.); v.spark = (-10 + (u % 20) * 1.2, -.12, 6.); v.top = 1.
def tone(s, u, v):
    a, b = s.c(2) - .3, s.c(3) - .3; v.ampl = .24
    if u < a: v.v = 5.; v.canyon(-3.2, .34 + .10 * math.sin(u * .25), .06, 6., -.06, 0., 50, .02 * math.sin(u * .5)); v.spark = (6.2 + 1.2 * math.sin(u * .3), -.12, 0.); sun(v); v.glow = 1.
    elif u < b:
        q = u - a; solid(v, 10, 1.9, -2.2, -.9, .5, 1.15, .18, .30, 1.0); i = Ink(v.size, 1.3); P = [(1.55 + .062 * j + .34 * math.sin(j * .55 - q * .0) , 2.35 + .034 * j * (1 + .010 * j) + .62 * math.cos(j * .55)) for j in range(190)]; i.line(P, .24); v.ink = i.done(); v.Q[13] = .26; v.medal(29 - .5 * q, .5, .5, .6, -.05 + .012 * q); v.lamp((-.7, .34, -.5), 7.5); v.spark = (-10 + q * 2., -.12, -6.); v.top = 4.
    else: q = u - b; k = ss(0, 3.2, q); solid(v, 2, 2.15, 0, 0, .46, lerp(-.35, -1.50, k), lerp(1.1, .35, k), lerp(-.25, .0, k), 1.4); v.medal(31 - .5 * q, lerp(.55, .22, k), 0, 0, .05); v.lamp((-.75, .36, -.45), 7.); v.spark = (-9 + q * 2.2, -.12, 5.); v.top = 4.
def repair(s, u, v):
    a, b, c = s.c(1) - .3, s.c(2) - .3, s.c(2, 1) + 1.0
    if u < a:
        q = max(u - s.c(0, 1) + .2, 0); az = -.9 + 2 * math.pi * (ss(0, 2.6, q) + ss(0, 2.4, q - 2.75)); el = .36 - .10 * math.cos(az + .9) ; solid(v, 3, 2.05, -1.6, 4.4, .42, -.10, 0., 0., 1.8); v.Q[4], v.Q[5] = .55, .3 + u * .02; v.Q[12] = 4.35; v.medal(31 - u * .25, .50, 0, .4, .05); nite = .5 + .5 * math.cos(az + .9); v.lamp((math.sin(az) * .8, el, -math.cos(az) * .8), 2.5 + 5.5 * nite, .22, mix3((.55, .68, 1.), (1., .87, .66), nite)); v.Q[10] = .8 * (1 - nite); v.spark = (-9 + u * 1.0, -.12, 6.); v.top = 4.
    elif u < b: q = u - a; k = ss(0, 2.2, u - s.c(1, 2) + .4); v.ink = folder(); v.Q[13] = .075; v.medal(lerp(24 - .3 * q, 12.5, k), .42, lerp(-.6, -.6, k), lerp(-1.9, 1.0, k), .10 - .012 * q); az = -.9 + .05 * q; v.lamp((math.sin(az), .40, -math.cos(az)), 7.5, .25); v.spark = (-10 + q * 1.8, -.12, 6.); v.top = .6; v.over = .35
    elif u < c: q = u - b; v.what = 12; v.Q[0], v.Q[1], v.Q[2], v.Q[3] = .92, -9.66, -3.5, ss(0, 1., (u - s.c(2, 1) + .7) / 2.0); v.medal(30 - .3 * q, .5, 0, 0, -.06 + .01 * q); v.lamp((-.75, .36, -.45), 7.); v.spark = (-10 + q * 2.4, -.12, 5.6); v.top = 1.
    else:
        q = u - c; e0, e1, e2 = s.c(2, 2) - .1 - c, s.w(2, 'came') - c, s.c(2, 2) + 1.9 - c; solid(v, 3, 2.9, -7.4, 5.2, .42, -.10, 0., 0., 1.8); v.Q[4], v.Q[5] = .55, .3; v.Q[12] = 5.15; w1, w2 = s.w(2, 'waited') - c, s.w(2, 'waited', 1) - c; on = 1 - ss(-.05, .05, q - .05) + ss(-.05, .05, q - e1) * (1 - ss(-.05, .05, q - w2 - .9)); v.Q[10] = 1.1 * on; v.medal(24 - .3 * q, .48, 1.4, 1.2, .04); v.lamp((.7, .26, -.6), 2.0, .24, (.55, .68, 1.)); v.spark = (-8 + q * 1.6, -.12, 7.); v.top = 5.; v.over = .10
def speaks(s, u, v):
    a = s.c(1) - .3; b = s.c(1, 2) - .25; w = s.w(0, 'talk')
    if u < a: v.v = 5.; r = ss(1.2, 3.2, u - w); v.ampl = .24; v.canyon(-3.4 - r * .8, lerp(.34, 1.7, r), .06 + .5 * r, 6., -.06, 0., 50); v.spark = (5.8, -.12, 0.); sun(v, lerp(.8, 1.4, ss(0, 1.5, u - w)))
    elif u < b: q = u - a; solid(v, 2, 2.1, -.6, .4, .46, 1.05, .9 + .12 * q, -.15, 1.5); v.medal(31 - .5 * q, .46, .3, 0, -.05 + .02 * q); v.lamp((-.75, .38, -.45), 8.5); v.spark = (-9 + q * 2.2, -.12, 5.2)
    else: q = u - b; v.what = 8; v.size = (36., 20.25); Q = v.Q; Q[0], Q[1], Q[2], Q[3], Q[4], Q[5], Q[6], Q[7] = -9.5, 1.2, 12.5, .8, 1.5, 6.8, .4, .9; i = Ink(v.size); i.craft(6.2 + .25 * q, -3.4 - .06 * q, .62, math.pi - .2); i.craft(5.4 + .22 * q, 3.9 + .10 * q, .50, math.pi + .42); v.ink = i.done(); v.Q[13] = .22; v.medal(31 - .5 * q, .48, .8, 0, .03); v.lamp((-.8, .32, -.30), 7.); v.spark = (-9 + q * 2., -.12, 6.4); v.top = 1.6
def care(s, u, v):
    a = s.c(1) - .3
    if u < a:
        off = [s.c(0, 1) + .75 + .62 * i for i in range(7)]; order = (5, 1, 7, 3, 0, 6, 2); lit = [1.] * 8; lit[4] = 0.
        for k, t_ in zip(order, off): lit[k] = 1 - ss(0, .22, u - t_)
        v.what = 13; v.Q[0], v.Q[1] = 2.2, -.9; v.Q[2:10] = lit; v.Q[13] = 0; n = sum(lit) / 8; v.medal(30.5 - .22 * u, .54, 0, .2, .04 - .006 * u); v.lamp((-.72, .32, -.52), lerp(2.2, 6., n)); v.spark = (-10 + u * 1.7, -.12, 6.); v.top = 2.
    else:
        q = u - a; d = s.w(1, 'fridge') - .35; shut = s.c(1, 2) - .5; o = ss(0, 1., (u - d) / .8) * (1 - ss(0, 1., (u - shut) / .30)); e = u - shut - .35
        if e < 0: solid(v, 14, 2.15, .3, -.35, .40, -.10, -.32, 0., 1.6); v.Q[4] = o; v.Q[10] = 1.5 * ss(.05, .2, o); v.medal(30.5 - .3 * q, .46, 0, 0, -.04 + .01 * q); v.lamp((-.75, .36, -.45), lerp(6., 1.0, o), .2); v.over = lerp(.22, .08, o); v.spark = (-10 + q * 1.4, -.12, -6.3); v.top = 4.5
        else: solid(v, 2, .95 * math.exp(-e * .10), 1.5 + 1.0 * e, .9 - .42 * e, .46, 1.2, .5 + .06 * e, -.5, 1.5); v.medal(26., .5, 1.5, 0, 0); v.lamp((-.62, .26, -.68), 3.2 * ss(0, 1.2, e)); v.spark = (-7 + e * 1.6, -.12, 5.); v.over = .10
def hello(s, u, v):
    a, b = s.c(0, 2) - .3, s.c(1) - .3; km = max(v.t - GONE, 0) * LIGHT
    if u < a: v.v = 9.; v.run = v.t * 14; v.canyon(-3.4, .5 + .1 * math.sin(u * .5), .1, 6., -.02, 0., 54, .03 * math.sin(u * .6)); v.spark = (3.2 + .3 * math.sin(u), -.12, 0.); v.glow = 1.4; v.trail = .5; sun(v)
    elif u < b: q = u - a; v.what = 15; xe, xs = -10.2, 9.6; Q = v.Q; Q[0], Q[1], Q[2], Q[3], Q[4], Q[5], Q[6] = xe, 0., .34, xs, 3.6, 1., 1.2; x = lerp(xe, xs, km / SUN); v.medal(32 - .25 * q, .46, 0, .2, .04 - .01 * q); v.lamp((-.72, .34, -.52), 6.); v.spark = (x, .16, 0.); v.glow = 1.5; v.trail = .34; v.top = 2.6; v.ampl = .10
    else: q = u - b; w = u - s.w(2, 'light') + .15; on = ss(0, .25, w); k = ss(0, 6., q); solid(v, 3, 2.0, -3.6, 4.6, .42, -.10, 0., 0., 1.8); v.Q[4], v.Q[5] = .62, .30 + .02 * q; v.Q[12] = 4.55; v.Q[10] = 1.2 * on; v.medal(lerp(26, 30, ss(0, 9, q)), .48, .4, .8, .05 - .01 * q); v.lamp((-.75 + .25 * q / 9, lerp(.34, .20, k), -.6), lerp(6., 1.7, k), .22, mix3((1., .87, .66), (.62, .72, 1.), k)); v.spark = (-10 + q * 1.5, -.12, 7.); v.top = 4.6; v.over = lerp(.22, .10, k)
def credit(s, u, v):
    k = ss(0, 1.6, u); y = math.exp(lerp(math.log(16.), math.log(1240.), k)); v.top = .02; tz = lerp(0., -R0, ss(.3, 1., k)); v.cam = look((30 * math.sin(u * .2), y, tz + lerp(12., 420., k * k)), (0, 0, tz), 50); dim = 1 - ss(s.dur - 3.0, s.dur - 1.0, u); az = -.9 + u * .45; v.lamp((math.sin(az), .42, -math.cos(az)), 5.5 * dim, .24); v.over = .40 * dim; v.soft = (.3, 1., .2); v.amb = tuple(x * dim for x in (.036, .028, .020)); v.fill = tuple(x * dim for x in v.fill); v.label = 'credit'; v.spark = (0., 5. * k, 0.); v.haze = .012 * (1 - ss(.2, .5, k)); v.trail = 14. * k; a = .9 + .30 * u; v.spark = (352 * math.sin(a) * k, -.1 + 6 * k, (352 * math.cos(a) - R0) * k); v.glow = .6 + .5 * (1 - dim); v.trail = 0. if k > .1 else .28; v.hud = 1 - ss(s.dur - .5, s.dur - .05, u)
SCENES = dict(hook=hook, title=title, ship=ship, planets=planets, dot=dot, edge=edge, line=line, tone=tone, repair=repair, speaks=speaks, care=care, hello=hello, credit=credit)
# ------------------------------------------------------------------ putting it together
class Stage(GPU):
    def __init__(s, w, h):
        super().__init__(w, h); s.rh = s.target(RW, RH, 4, 'f4', True); s.rn = s.target(RW, RH, 4, 'f2'); s.ink = s.tex(RW, RH, 3, 'f4'); s.inked = None; s.blank = s.tex(4, 4, 3, 'f4', data=np.zeros((4, 4, 3), 'f4')); g = np.load(HERE / 'build/groove.npy'); s.nW = len(g); s.g.buffer(g.tobytes()).bind_to_storage_buffer(3); s.labels = {k: s.tex(2048, 2048, 1, 'f4', True, label(x)) for k, x in (('title', TITLE_), ('credit', CREDIT))}
    def view(s, v, n=None):
        on = v.what > 0 or v.ink is not None
        if on:
            if v.ink is not None and s.inked != id(v.ink): s.ink.write(np.ascontiguousarray(v.ink, 'f4').tobytes()); s.inked = id(v.ink); s.keep = v.ink
            s.run('relief', s.rh[1], (s.ink if v.ink is not None else s.blank,), what=v.what, size=v.size, T=v.T, Q=v.Q); s.rh[0].build_mipmaps(); s.run('slope', s.rn[1], (s.rh[0],), size=v.size)
        d, c, w = v.key; f = np.array((.6, .45, .65)); f /= np.linalg.norm(f); o_ = np.array(v.soft); o_ /= np.linalg.norm(o_); L = dict(Ld=np.ravel([d, f, o_]), Lc=np.ravel([c, v.fill, np.array((1., .88, .68)) * v.over]), Lw=[w, .5, .40], frost=v.frost, field=v.field); lab = s.labels[v.label or 'title']; n = n or v.sub; x0, z0 = v.at[0] - v.size[0] / 2, v.at[1] - v.size[1] / 2; k = [0]
        def draw(fbo, jit): sh = (k[0] / n - .5) * .5 / FPS; k[0] += 1; s.run('gold', fbo, (s.rh[0], s.rn[0], lab), jit=jit, res=(s.w, s.h), rect=(x0, z0, *v.size), now=v.t + sh, v=v.v, R0=R0, depth=v.depth, halfw=v.halfw, ampl=v.ampl, run=v.run + sh * v.v, nW=s.nW, relief=int(on), amb=v.amb, spark=v.spark, sparkC=tuple(x * v.glow for x in (.42, .68, 1.25)), trail=v.trail, haze=v.haze, labelTurn=v.turn, top=max(v.top, .02), **L, **v.cam)
        s.shoot(draw, n); return s.develop(round(v.t * FPS), **v.lens)
_st = {}
def stage(w, h):
    if (w, h) not in _st: _st[w, h] = Stage(w, h)
    return _st[w, h]
def hud(im, t, k):
    """How long the hello has been on its way, and how far it has come."""
    if k <= 0 or t < GONE: return im
    e = t - GONE; z = im.shape[0] / 1080; a, sf = surface(int(760 * z), int(84 * z)); c = sf.getCanvas(); c.scale(z, z); f = font('Jost', 27, 500); sh = skia.Paint(AntiAlias=True, Color=skia.Color(0, 0, 0, 150)); sh.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 16)); c.drawRoundRect(skia.Rect.MakeXYWH(14, 24, 500, 36), 18, 18, sh); col = skia.Color(214, 228, 255); p = skia.Paint(AntiAlias=True, Color=skia.Color(120, 175, 255)); p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 5)); c.drawCircle(22, 42, 8, p); c.drawCircle(22, 42, 4, skia.Paint(AntiAlias=True, Color=skia.Color(235, 243, 255)))
    def fixed(tx, x): return [text(c, ch, x + 15.5 * i + 7.7, 51, f, col) for i, ch in enumerate(tx)]
    text(c, 'HELLO', 44, 51, f, col, 0., track=3); fixed(f'{int(e // 60)}:{e % 60:04.1f}', 170); fixed(f'{int(e * LIGHT):>10,}'.replace(',', ' ').rjust(11), 262); text(c, 'km', 262 + 15.5 * 11 + 12, 51, f, col, 0.); sf.flushAndSubmit(); h_, w_ = a.shape[:2]; y0, x0 = int(34 * z), int(44 * z); q = im[y0:y0 + h_, x0:x0 + w_].astype('f4'); im[y0:y0 + h_, x0:x0 + w_] = np.clip(q * (1 - a[..., 3:] / 255. * k * .9) + a[..., :3] * k * .9, 0, 255); return im
def picture(t, w=W, h=H):
    s = at(t); v = View(t); SCENES[s.id](s, t - s.start, v); return hud(stage(w, h).view(v), t, v.hud)
