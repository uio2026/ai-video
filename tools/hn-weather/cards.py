"""The studio graphics of the series: forecast cards, stamps, dates, charts and small props, all drawn by Skia.

Every card takes k from 0 (hidden) to 1 (in place); times are turned into k by the scenes. Nothing goes below y = 880,
where the captions are.
"""
import math
from contextlib import contextmanager
from look import *
from map import icon
MUTED, PAPER, INK, GREEN = '#9fb6d3', '#f7efdc', '#14233f', '#2f9e6e'


@contextmanager
def panel(c, x, y, w, h, k, strip=None, colour=NAVY, alpha=.95):
    """A plate that slides up into place; yields the canvas with its corner at 0, 0."""
    c.save(); c.translate(x, y + 46 * (1 - ease(k))); r = skia.Rect.MakeWH(w, h); c.saveLayerAlpha(skia.Rect.MakeLTRB(-60, -60, w + 60, h + 70), round(255 * ramp(k, 0, .6)))
    c.drawRect(r.makeOffset(5, 11), shadow(13, .45)); c.drawRect(r, fill(colour, alpha))
    if strip: c.drawRect(skia.Rect.MakeWH(w, 9), fill(strip))
    try: yield c
    finally: c.restore(); c.restore()
def pair(c, en, zh, x, y, size, h1=CREAM, h2=GOLD, weight=800, align=0., fit=None):
    """English with Chinese under it; y is the English baseline."""
    text(c, en, x, y, size, fill(h1), weight, align, fit); text(c, zh, x, y + size * 1.08, size * .80, fill(h2), 700, align, fit)
def band(c, y, h, k, alpha=.80):
    """A dark strip across the picture that keeps large words readable over the map; it fades out at both ends."""
    if k > 0: p = fill(NAVY); p.setShader(skia.GradientShader.MakeLinear([skia.Point(0, 0), skia.Point(W, 0)], [col(NAVY, a * alpha * k) for a in (0, 1, 1, 0)], [0, .26, .74, 1])); c.drawRect(skia.Rect.MakeXYWH(0, y, W, h), p)
def stamp(c, x, y, en, zh, k, colour=RED, size=84, rot=-9):
    """A rubber stamp that lands hard."""
    if k <= 0: return
    q = 1 + 1.1 * (1 - ramp(k, 0, .35)) ** 2; a = ramp(k, 0, .2); w = max(width(en, size, 900), width(zh, size * .62, 900)) + size * .7; h = size * 1.95
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(q, q); r = skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h); c.drawRect(r, fill(PAPER, .92 * a)); c.drawRect(r.makeInset(7, 7), pen(colour, 8, a))
    text(c, en, 0, size * .06, size, fill(colour, a), 900, .5); text(c, zh, 0, size * .74, size * .60, fill(colour, a), 900, .5); c.restore()
def forecast(c, x, y, place, place_zh, kind, en, zh, k, wrong=0., w=560, at=.60):
    """The card that opens a section; wrong stamps it."""
    if k <= 0: return
    with panel(c, x, y, w, 214, k, GOLD):
        text(c, 'FORECAST  ' + place.upper(), 26, 52, 25, fill(GOLD), 800, 0, w - 150); text(c, '预报 · ' + place_zh, 26, 84, 22, fill(MUTED), 700); icon(c, kind, w - 64, 58, 42); pair(c, en, zh, 26, 146, 40, fit=w - 52)
    stamp(c, x + w * at, y + 128, 'WRONG', '错', wrong)
def date(c, x, y, day, k, month='NOVEMBER', zh='11月'):
    """A page from a calendar that drops into place."""
    if k <= 0: return
    c.save(); c.translate(x, y - 60 * (1 - spring(k, 0, .8))); c.rotate(-3 + 9 * (1 - ramp(k, 0, .5))); a = ramp(k, 0, .15); r = skia.Rect.MakeXYWH(-88, -98, 176, 196); c.drawRect(r.makeOffset(5, 10), shadow(11, .45 * a)); c.drawRect(r, fill(PAPER, a)); c.drawRect(skia.Rect.MakeXYWH(-88, -98, 176, 46), fill(RED, a))
    text(c, month, 0, -66, 24, fill(CREAM, a), 900, .5, 160); text(c, str(day), 0, 48, 108, fill(INK, a), 900, .5); text(c, zh, 0, 84, 26, fill('#6b6250', a), 700, .5); c.restore()
def chip(c, x, y, en, zh, k, colour=SEA, size=36, align=.5):
    """A short bilingual tag."""
    if k <= 0: return
    w = max(width(en, size, 800), width(zh, size * .78, 700)) + 52; h = size * 2.42; q = spring(k, 0, .9); c.save(); c.translate(x - w * align + w / 2, y); c.scale(q, q); r = skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h); c.drawRect(r.makeOffset(4, 8), shadow(9, .42)); c.drawRect(r, fill(colour)); text(c, en, 0, -size * .06, size, fill(CREAM), 800, .5); text(c, zh, 0, size * .90, size * .76, fill('#ffe2a0'), 700, .5); c.restore()
def tick(c, x, y, s, k, colour=GREEN):
    if k <= 0: return
    c.drawCircle(x, y, s * spring(k, 0, .8), fill(colour)); a = ramp(k, .25, .7); p = skia.Path(); p.moveTo(x - s * .45, y + s * .02); p.lineTo(x - s * .1, y + s * .38); a > .4 and p.lineTo(x - s * .1 + s * .6 * (a - .4) / .6, y + s * .38 - s * .78 * (a - .4) / .6); c.drawPath(p, pen(CREAM, s * .22))
def bar(c, x, y, w, h, share, k, colour, en, zh, value):
    """A lying bar with its words above it and its value at the end."""
    text(c, en, x, y - 40, 27, fill(CREAM), 700, 0, w); text(c, zh, x, y - 11, 22, fill(GOLD), 700, 0, w); c.drawRect(skia.Rect.MakeXYWH(x, y, w, h), fill('#ffffff', .10)); q = w * share * ease(k); c.drawRect(skia.Rect.MakeXYWH(x, y, q, h), fill(colour))
    if k > .5: text(c, value, x + q + 14 if q < w * .72 else x + q - 14, y + h * .74, h * .74, fill(CREAM), 900, 0 if q < w * .72 else 1)
def bug(c, region, zh, a, month='NOV 2026'):
    """The channel's sign in the corner."""
    if a <= 0: return
    p = lambda h, k=1.: fill(h, a * k); c.drawRect(skia.Rect.MakeXYWH(48, 40, 8, 62), p(GOLD)); text(c, 'THE HACKER NEWS WEATHER', 70, 66, 23, p(CREAM), 900); text(c, '黑客新闻天气预报', 70, 98, 22, p(CREAM, .85), 700); s = f'{month}  ·  {region}'; text(c, s, W - 50, 66, 23, p(CREAM), 800, 1); text(c, zh, W - 50, 98, 22, p(GOLD), 700, 1)


# ---- props
def plane(c, x, y, s, turn=0., bank=0., shade='#c9d3e2'):
    """A paper airplane seen from above and behind, flying to the right."""
    c.save(); c.translate(x, y); c.rotate(turn); c.scale(s, s); b = .16 * bank
    for pts, h in ((((1, 0), (-.8, -.62 + b), (-.55, -.06)), '#ffffff'), (((1, 0), (-.8, .50 + b), (-.55, .06)), '#eef3fa'), (((1, 0), (-.55, -.06), (-.72, .20), (-.55, .06)), shade)):
        p = skia.Path(); [p.lineTo(*q) if i else p.moveTo(*q) for i, q in enumerate(pts)]; p.close(); c.drawPath(p, fill(h))
    c.restore()
def envelope(c, x, y, s, turn=0.):
    c.save(); c.translate(x, y); c.rotate(turn); r = skia.Rect.MakeXYWH(-s, -s * .66, 2 * s, 1.32 * s); c.drawRect(r.makeOffset(3, 8), shadow(8, .4)); c.drawRect(r, fill(PAPER)); p = skia.Path(); p.moveTo(-s, -s * .66); p.lineTo(0, s * .14); p.lineTo(s, -s * .66); c.drawPath(p, pen('#b9ab8c', s * .07)); c.drawCircle(s * .66, s * .32, s * .17, fill(RED)); c.restore()
def star(c, x, y, r, colour, turn=0.):
    """The asterisk that nobody could log in with."""
    c.save(); c.translate(x, y); c.rotate(turn)
    for i in range(6): c.rotate(60); c.drawLine(0, 0, 0, -r, pen(colour, r * .36))
    c.restore()
def umbrella(c, x, y, s, k, colour=RED):
    """Opens as k goes from 0 to 1."""
    if k <= 0: return
    q = spring(k, 0, .8); w = s * mix(.18, 1, q); c.save(); c.translate(x, y); c.drawLine(0, -s * .55, 0, s * .75, pen(PAPER, s * .055)); p = skia.Path(); p.moveTo(0, s * .75); p.arcTo(skia.Rect.MakeXYWH(-s * .26, s * .62, s * .26, s * .26), 0, 180, False); c.drawPath(p, pen(PAPER, s * .055)); p = skia.Path(); p.moveTo(-w, 0); p.cubicTo(-w * .92, -s * .95, w * .92, -s * .95, w, 0)
    for i in range(4): a = w - i * w * .5; p.quadTo(a - w * .25, -s * .15, a - w * .5, 0)
    p.close(); c.drawPath(p, fill(colour)); [c.drawLine(0, -s * .70, w * d, -s * .06, pen('#a3222c', s * .02)) for d in (-.5, 0, .5)]; c.restore()
def roulette(c, x, y, r, turn, names):
    n = len(names); c.drawCircle(x + 6, y + 14, r * 1.06, shadow(16, .5)); c.drawCircle(x, y, r * 1.06, fill('#6b3d1f')); box = skia.Rect.MakeLTRB(x - r, y - r, x + r, y + r)
    for i, s in enumerate(names):
        a = turn + i * 360 / n; c.drawArc(box, a - 180 / n - 90, 360 / n, True, fill((RED, '#1d2433', GREEN)[i % 3 if n % 2 else i % 2])); c.save(); c.translate(x, y); c.rotate(a); text(c, s, 0, -r * .74, r * .135, fill(CREAM), 800, .5); c.restore()
    c.drawCircle(x, y, r * .30, fill('#c99a4a')); c.drawCircle(x, y, r * .20, fill('#6b3d1f'))
    b = math.radians(-turn * 2.3 - 60); c.drawCircle(x + math.cos(b) * r * .52, y + math.sin(b) * r * .52, r * .045, fill('#ffffff'))
