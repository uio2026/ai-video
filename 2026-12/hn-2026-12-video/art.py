"""The chocolates: every piece is an outline, what is pressed into it, and how thick it is. Units are tenths of the shorter side of a door, y upwards."""
import math
from look import *
WHITE_ = fill()
def rr(c, x, y, w, h, r=.2, p=None): c.drawRoundRect(skia.Rect.MakeXYWH(x, y, w, h), r, r, p or WHITE_)
def circ(c, x, y, r, p=None): c.drawCircle(x, y, r, p or WHITE_)
def line(c, *P, w=.3):
    q = skia.Path(); q.moveTo(*P[0]); [q.lineTo(*a) for a in P[1:]]; c.drawPath(q, pen(w))
def poly(c, *P, p=None):
    q = skia.Path(); q.moveTo(*P[0]); [q.lineTo(*a) for a in P[1:]]; q.close(); c.drawPath(q, p or WHITE_)
def curve(c, start, *C, p=None, close=True):
    q = skia.Path(); q.moveTo(*start); [q.cubicTo(*a) if len(a) == 6 else q.quadTo(*a) if len(a) == 4 else q.lineTo(*a) for a in C]; q.close() if close else None; c.drawPath(q, p or WHITE_)
def tx(c, s, x, y, size, wght=900, align=.5, p=None): c.save(); c.translate(x, y); c.scale(1, -1); write(c, s, 0, size * .355, size, p or WHITE_, wght, align); c.restore()
def do(*f): return lambda c: [g(c) for g in f]

# ---- keys and locks
def _key(c): circ(c, -1.6, 0, .95, pen(.55)); line(c, (-.6, 0), (2.4, 0), w=.55); line(c, (1.55, 0), (1.55, -.85), w=.45); line(c, (2.3, 0), (2.3, -.7), w=.45)
mould('key', 6., 3.2, _key, .55, .26)
def _lock(c): rr(c, -2.1, -2.7, 4.2, 3.5, .6); q = skia.Path(); q.moveTo(-1.35, .4); q.lineTo(-1.35, 1.2); q.arcTo(skia.Rect.MakeXYWH(-1.35, -.15, 2.7, 2.7), 180, -180, False); q.lineTo(1.35, .4); c.drawPath(q, pen(.62))
def ec(c, k=1., w=.15):
    """The curve y² = x³ − 3x + 3."""
    X = np.linspace(-2.1038, 2.1, 120); Y = np.sqrt(np.maximum(X ** 3 - 3 * X + 3, 0)); P = [(x * .55 * k, -y * .42 * k) for x, y in zip(X[::-1], Y[::-1])] + [(x * .55 * k, y * .42 * k) for x, y in zip(X, Y)]; line(c, *P, w=w)
def _eck(c): c.save(); c.translate(.1, -.95); ec(c, 1.05); c.restore()
mould('lock', 5., 6.6, _lock, 1.15, .5, cut=_eck, deep=.2)
ZIG = [(-.15, 4), (.25, 1.), (-.45, .1), (.4, -.8), (-.3, -1.7), (.2, -4)]
def half(s): return lambda c: (c.save(), c.clipPath(_side(s), True), _lock(c), c.restore())
def _side(s): q = skia.Path(); q.moveTo(*ZIG[0]); [q.lineTo(*a) for a in ZIG[1:]]; q.lineTo(s * 6, -4); q.lineTo(s * 6, 4); q.close(); return q
mould('lockL', 5., 6.6, half(-1), 1.15, .42, cut=_eck, deep=.2); mould('lockR', 5., 6.6, half(1), 1.15, .42, cut=_eck, deep=.2)
def _lat(c): [circ(c, x * .62 + (y % 2) * .31 - .31, -.95 + (y - 1.5) * .54, .13) for x in range(-2, 4) for y in range(4) if abs(x * .62 + (y % 2) * .31 - .31) < 1.6]
mould('lock2', 5., 6.6, _lock, 1.15, .5, cut=_lat, deep=.2)
mould('mail', 4., 3., lambda c: rr(c, -1.8, -1.25, 3.6, 2.5, .25), .6, .25, cut=lambda c: line(c, (-1.7, 1.1), (0, -.15), (1.7, 1.1), w=.14))
def _phone(c): rr(c, -1.05, -2.0, 2.1, 4.0, .42)
mould('phone', 2.6, 4.6, _phone, .5, .22, cut=lambda c: (rr(c, -.82, -1.55, 1.64, 3.0, .15, pen(.10)), circ(c, 0, -1.76, .11)))
def _clear(): p = fill(); p.setBlendMode(skia.BlendMode.kClear); return p
mould('phonehole', 2.6, 4.6, lambda c: (_phone(c), circ(c, .2, .35, .55, _clear())), .5, .22)
mould('chat', 4., 3.4, lambda c: (rr(c, -1.8, -.8, 3.6, 2.2, .7), poly(c, (-1.0, -.6), (-.1, -.6), (-1.3, -1.5))), .6, .28)
mould('card', 4., 2.8, lambda c: rr(c, -1.8, -1.15, 3.6, 2.3, .28), .45, .2, cut=lambda c: (c.drawRect(skia.Rect.MakeXYWH(-1.7, .35, 3.4, .42), WHITE_), rr(c, -1.4, -.7, .9, .3, .08)))

# ---- printed slabs: small doors, tags, papers
def slab(key, w, h, colour, draw=None, high=.35, r=.12):
    def ink(c): c.clear(skia.Color(*hexc(colour))); draw and draw(c)
    return mould(key, w + .1, h + .1, lambda c: rr(c, -w / 2, -h / 2, w, h, r), high, .06, ink=ink, flat=True)
K_ = lambda h: fill(h)
def label(s, y, size, col, wght=800): return lambda c: tx(c, s, 0, y, size, wght, .5, K_(col))
slab('d1', 8.2, 10.4, '#f9a6c3', do(label('Claude', 3.9, 1.5, '#7d1f42')), .5); slab('d2', 6.2, 7.6, '#fbc3d6', do(label('Anthropic', 2.7, 1.05, '#7d1f42')), .4)
def _pi(c): tx(c, '∑', 0, .2, 2.6, 700, .5, K_('#7d1f42'))
def _tree(c): p = pen(.16, '#7d1f42'); [c.drawLine(*a, p) for a in ((0, 1.2, 0, .5), (-1, .5, 1, .5), (-1, .5, -1, -.1), (1, .5, 1, -.1), (-1.5, -.1, -.5, -.1), (.5, -.1, 1.5, -.1))]; [circ(c, x, y, .30, K_('#7d1f42')) for x, y in ((0, 1.35), (-1, -.15), (1, -.15))]; [circ(c, x, -.85, .24, K_('#7d1f42')) for x in (-1.5, -.5, .5, 1.5)]; [c.drawLine(x, -.1, x, -.8, p) for x in (-1.5, -.5, .5, 1.5)]
def _site(c): p = pen(.16, '#7d1f42'); rr(c, -1.45, -1.0, 2.9, 2.2, .2, p); c.drawLine(-1.4, .65, 1.4, .65, p); [circ(c, -1.1 + .4 * i, .92, .10, K_('#7d1f42')) for i in range(3)]
for k, f in (('knock1', _pi), ('knock2', _tree), ('knock3', _site)): slab(k, 3.9, 4.6, '#fbc3d6', f, .45)
def tag(key, s, w=None, col='#fffaf0', ink='#3a1b10', size=.72, zh=None): return slab(key, w or width(s, size, 700) + .8, size * (1.75 if not zh else 2.9), col, do(lambda c: tx(c, s, 0, 0 if not zh else size * .55, size, 700, .5, K_(ink)), *([lambda c: tx(c, zh, 0, -size * .62, size * .8, 600, .5, K_(ink))] if zh else [])), .16)
slab('paper', 3.0, 3.8, '#fffaf0', lambda c: [c.drawLine(-1.05, 1.2 - .42 * i, 1.05 - (.7 if i % 3 == 2 else .25 * (i % 2)), 1.2 - .42 * i, pen(.10, '#8a6a5a')) for i in range(7)], .10)
def _tick(x, y): q = skia.Path(); q.moveTo(x - .4, y); q.lineTo(x - .1, y - .35); q.lineTo(x + .5, y + .4); return q
slab('licence', 5.6, 6.4, '#fffaf0', do(lambda c: tx(c, 'Licence', 0, 2.3, .95, 800, .5, K_('#3a1b10')), lambda c: tx(c, 'Everyone', -2.3, .55, .70, 600, 0, K_('#3a1b10')), lambda c: tx(c, 'Claude', -2.3, -1.2, .70, 600, 0, K_('#3a1b10')), lambda c: c.drawPath(_tick(1.9, .6), pen(.24, '#2f9a72')), lambda c: [c.drawLine(1.6, -1.55, 2.3, -.85, pen(.24, '#df323c')), c.drawLine(1.6, -.85, 2.3, -1.55, pen(.24, '#df323c'))]), .12)
slab('idcard', 4.4, 3.0, '#dff2ff', do(lambda c: circ(c, -1.25, .35, .42, K_('#3f86c4')), lambda c: c.drawArc(skia.Rect.MakeXYWH(-1.95, -1.65, 1.4, 1.7), 0, 180, True, K_('#3f86c4')), lambda c: tx(c, 'ID', 1., .55, 1.1, 900, .5, K_('#1d3f66')), lambda c: [c.drawLine(.1, -.45 - .4 * i, 1.8, -.45 - .4 * i, pen(.12, '#7fa6c6')) for i in range(2)]), .2)

# ---- Claude's door
mould('no', 5.4, 2.8, lambda c: tx(c, 'NO', 0, 0, 2.9), .9, .2); mould('yes', 5.4, 2.2, lambda c: tx(c, 'YES', 0, 0, 2.2), .8, .18)
for ch in 'abcthe': mould(f'tok {ch}', 2.3, 2.3, lambda c: rr(c, -1, -1, 2, 2, .3), .9, .25, cut=lambda c, ch=ch: tx(c, ch, 0, .15 if ch in 'ace' else 0, 1.7, 800), deep=.22)
mould('bar', .9, 11., lambda c: rr(c, -.28, -5.2, .56, 10.4, .28), .8, .28)
mould('ladder', 3.6, 11.4, lambda c: ([line(c, (x, -5.3), (x, 5.3), w=.5) for x in (-1.2, 1.2)], [line(c, (-1.2, y), (1.2, y), w=.42) for y in np.arange(-4.6, 5, 1.15)]), .7, .25)
def _horse(c):
    curve(c, (-3.1, -2.7), (-3.1, .2), (-3.15, .9, -2.7, 1.25, -2.1, 1.25), (.9, 1.15), (1.35, 2.3), (1.55, 3.3, 2.2, 3.75, 2.75, 3.75), (3.0, 4.45), (3.3, 3.7), (3.85, 3.35, 4.45, 2.6, 4.6, 2.05), (4.65, 1.6, 4.2, 1.35, 3.8, 1.5), (3.1, 1.8), (2.85, .9), (2.8, .2), (2.8, -2.7), (1.7, -2.7), (1.6, -1.1), (1.1, -1.45), (-1.2, -1.45), (-1.9, -1.0), (-2.0, -2.7))
    curve(c, (-3.0, .9), (-4.2, 1.1, -4.3, -.3, -4.0, -1.0), (-3.7, -.4, -3.4, -.1, -3.0, -.2)); rr(c, -3.9, -3.25, 7.6, .7, .25); [circ(c, x, -3.55, .72) for x in (-2.7, 2.5)]
def _hcut(c): circ(c, 3.3, 2.85, .17); [circ(c, x, -3.55, .22) for x in (-2.7, 2.5)]; line(c, (1.05, 1.0), (1.75, 2.6), (2.35, 3.45), w=.12); line(c, (4.0, 1.75), (4.3, 1.95), w=.10); rr(c, -1.65, -1.15, 2.1, 2.1, .1, pen(.10))
mould('horse', 10., 9.4, _horse, 1.3, .55, cut=_hcut, deep=.22); slab('hatch', 1.9, 1.9, '#5a2f1b', None, .10); mould('hole', 2.2, 2.2, lambda c: rr(c, -.95, -.95, 1.9, 1.9, .08), .55, .05, flat=True)
mould('eyeball', 1.8, 1.8, lambda c: circ(c, 0, 0, .78), .7, .7); mould('pupil', .9, .9, lambda c: circ(c, 0, 0, .36), .25, .3)

# ---- open models
def bar3(key, s, zh=None):
    def cut(c): tx(c, s, 0, .0, 1.05, 800); rr(c, -4.05, -.92, 8.1, 1.84, .2, pen(.10))
    return mould(key, 9.2, 2.7, lambda c: rr(c, -4.4, -1.2, 8.8, 2.4, .3), .8, .28, cut=cut, deep=.2)
bar3('ergo', 'Amazon Ergo'); bar3('deep', 'DeepSeek V4.1'); bar3('mist', 'Mistral 5')
mould('laptop', 8.4, 6.2, lambda c: (rr(c, -3.1, -1.5, 6.2, 4.3, .35), poly(c, (-3.5, -1.5), (3.5, -1.5), (4.0, -2.6), (-4.0, -2.6))), .55, .22, cut=lambda c: (rr(c, -2.75, -1.1, 5.5, 3.55, .15, pen(.10)), line(c, (-.8, -2.3), (.8, -2.3), w=.12)))
def _dome(c): rr(c, -4., -3.2, 8., .8, .1); rr(c, -3.4, -2.6, 6.8, 2.2, .1); rr(c, -1.6, -.6, 3.2, 1.2, .1); c.drawArc(skia.Rect.MakeXYWH(-1.5, -1.0, 3., 3.4), 0, 180, True, WHITE_); rr(c, -.32, 2.2, .64, .7, .1); line(c, (0, 2.8), (0, 3.5), w=.2)
mould('capitol', 8.8, 7.4, _dome, .8, .25, cut=lambda c: ([line(c, (x, -2.2), (x, -.8), w=.14) for x in np.arange(-3., 3.2, .6)], [line(c, (x, .75), (x * .5, 2.1), w=.08) for x in (-1., -.5, 0, .5, 1.)], line(c, (-1.4, .1), (1.4, .1), w=.10)), deep=.18)
mould('book', 4.6, 5.6, lambda c: rr(c, -2., -2.5, 4., 5., .25), .8, .25, cut=lambda c: (line(c, (-1.45, -2.4), (-1.45, 2.4), w=.10), tx(c, 'Ж', .3, .7, 1.7, 800), line(c, (-.7, -1.3), (1.3, -1.3), w=.12)), deep=.2)
def _oven(c): rr(c, -2.9, -2.9, 5.8, 5.8, .5)
mould('oven', 6.4, 6.4, _oven, .95, .3, cut=lambda c: (rr(c, -2.2, -2.1, 4.4, 3.1, .3, pen(.14)), [circ(c, x, 2.05, .30, pen(.12)) for x in (-1.8, -.6, .6, 1.8)], line(c, (-1.7, .55), (1.7, .55), w=.16)), deep=.2)
mould('chip', 3.4, 3.4, lambda c: (rr(c, -1.1, -1.1, 2.2, 2.2, .2), [line(c, (x, -1.45), (x, 1.45), w=.18) for x in (-.7, 0, .7)], [line(c, (-1.45, x), (1.45, x), w=.18) for x in (-.7, 0, .7)]), .5, .18, cut=lambda c: rr(c, -.6, -.6, 1.2, 1.2, .1, pen(.10)))

# ---- the other laboratories
ELEMENTS = dict(H=1, He=2, C=6, Ne=10, Ti=22)
for e, z_ in ELEMENTS.items(): mould(f'el {e}', 3.1, 3.1, lambda c: rr(c, -1.4, -1.4, 2.8, 2.8, .25), .8, .25, cut=lambda c, e=e, z_=z_: (tx(c, e, 0, -.15, 1.55, 800), tx(c, str(z_), -1.05, .98, .55, 600, 0)), deep=.2)
mould('el', 3.1, 3.1, lambda c: rr(c, -1.4, -1.4, 2.8, 2.8, .25), .8, .25)
mould('cursor', 2.6, 3.4, lambda c: poly(c, (-.8, 1.4), (-.8, -.95), (-.25, -.45), (.15, -1.4), (.6, -1.2), (.2, -.28), (.95, -.25)), .6, .22)
def _win(c): rr(c, -2., -1.4, 4., 2.8, .25)
mould('window', 4.4, 3.2, _win, .4, .16, cut=lambda c: (line(c, (-1.9, .85), (1.9, .85), w=.10), [circ(c, -1.6 + .35 * i, 1.12, .09) for i in range(3)]))
mould('praline', 2., 2., lambda c: circ(c, 0, 0, .85), .95, .85, cut=lambda c: [c.drawArc(skia.Rect.MakeLTRB(-r_, -r_, r_, r_), a, 250, False, pen(.09)) for r_, a in ((.55, 0), (.30, 160))], deep=.10)
mould('praline2', 2., 2., lambda c: rr(c, -.75, -.75, 1.5, 1.5, .35), .9, .5, cut=lambda c: [line(c, (-.6, y - .3), (.6, y + .3), w=.08) for y in (-.35, 0, .35)], deep=.10)
mould('small', 1.2, 1.2, lambda c: circ(c, 0, 0, .5), .7, .5)
mould('drop', .7, .7, lambda c: circ(c, 0, 0, .27), .3, .27); mould('sprinkle', .9, .3, lambda c: line(c, (-.28, 0), (.28, 0), w=.18), .2, .09)
def _note(c): circ(c, -.45, -.8, .42); line(c, (-.10, -.8), (-.10, 1.0), w=.2); curve(c, (-.2, 1.1), (.5, .8, .9, .5, .7, -.1), (.6, .3, .2, .5, -.2, .6))
mould('note', 2.2, 2.6, _note, .5, .2)
mould('bow', 1.4, .8, lambda c: (poly(c, (-.55, .28), (0, 0), (-.55, -.28)), poly(c, (.55, .28), (0, 0), (.55, -.28)), circ(c, 0, 0, .14)), .3, .1); mould('veil', 2.2, 2.4, lambda c: curve(c, (-.9, -1.), (-1.0, .4, -.6, .95, 0, .95), (.6, .95, 1.0, .4, .9, -1.), (.3, -.7, -.3, -.7, -.9, -1.)), .28, .12)
mould('tophat', 2., 1.6, lambda c: (rr(c, -.85, -.6, 1.7, .26, .1), rr(c, -.5, -.5, 1., 1.15, .1)), .35, .12, cut=lambda c: rr(c, -.5, -.32, 1., .2, .02), deep=.08)
def _cam(c): rr(c, -1.4, -.75, 2.3, 1.5, .25); poly(c, (.8, 0), (1.6, .7), (1.6, -.7)); rr(c, -.6, -1.6, .5, 1., .1)
mould('camera', 3.6, 3.6, _cam, .6, .22, cut=lambda c: circ(c, -.5, 0, .35, pen(.10)))

# ---- mathematics
def hexa(r): return [(r * math.cos(math.radians(60 * k + 30)), r * math.sin(math.radians(60 * k + 30))) for k in range(6)]
HEX = ['S³', 'P=NP', '∇u', 'ζ(s)', 'E(Q)', 'YM', 'Hdg']
def _hex(c): poly(c, *hexa(1.55), p=(lambda p: (p.setStyle(skia.Paint.kStrokeAndFill_Style), p.setStrokeWidth(.3), p.setStrokeJoin(skia.Paint.kRound_Join), p)[-1])(fill()))
def _bite(c, a): [circ(c, 1.75 * math.cos(a + d), 1.75 * math.sin(a + d), r_, _clear()) for d, r_ in ((-.42, .52), (0, .62), (.42, .55))]
mould('hexhole', 3.6, 3.6, _hex, .55, .25)
for k, s in enumerate(HEX):
    f = 1.25 if len(s) < 3 else .95 if len(s) == 4 else 1.0; cut = lambda c, s=s, f=f: tx(c, s, 0, 0, f, 800)
    mould(f'hex{k}', 3.6, 3.6, _hex, .9, .3, cut=cut, deep=.30)
    for n in (1,): mould(f'bit{k}', 3.6, 3.6, lambda c, k=k: (c.saveLayer(), _hex(c), _bite(c, (.6, 2.2, 4.4, .2, 1.1, 5.2, 3.)[k]), c.restore()), .9, .22, cut=cut, deep=.30)
tag('price', '$1,000,000', size=.62); tag('t41', '41', size=1.4)
mould('tick', 2.4, 2.2, lambda c: line(c, (-.75, .0), (-.2, -.6), (.8, .65), w=.42), .5, .2); mould('ask', 1.8, 2.8, lambda c: tx(c, '?', 0, 0, 2.6), .7, .2)

# ---- break-ins
mould('bag', 4.6, 5.6, lambda c: (poly(c, (-1.8, -2.4), (1.8, -2.4), (2.0, 1.7), (-2.0, 1.7)), c.drawArc(skia.Rect.MakeXYWH(-.9, .9, 1.8, 2.2), 0, 180, False, pen(.32))), .9, .3, cut=lambda c: (line(c, (-1.9, 1.05), (1.9, 1.05), w=.10), circ(c, 0, -.7, .75, pen(.12)), line(c, (-.35, -.7), (.35, -.7), w=.12)), deep=.2)
def _cloud(c): circ(c, -1.5, -.4, 1.1); circ(c, -.2, .45, 1.45); circ(c, 1.5, -.1, 1.2); rr(c, -2.2, -1.5, 4.4, 1.5, .7)
mould('cloud', 6., 4.4, _cloud, .95, .5, cut=lambda c: (circ(c, 0, .1, .34), poly(c, (-.12, 0), (.12, 0), (.28, -1.0), (-.28, -1.0))), deep=.35)
mould('pane', 2.3, 2.7, lambda c: rr(c, -.95, -1.15, 1.9, 2.3, .12), .5, .14, cut=lambda c: (rr(c, -.72, -.92, 1.44, 1.84, .05, pen(.08)), line(c, (0, -.9), (0, .9), w=.08), line(c, (-.7, 0), (.7, 0), w=.08)), deep=.16)
mould('panehole', 2.3, 2.7, lambda c: rr(c, -.75, -.95, 1.5, 1.9, .06), .7, .06, flat=True)
def _penguin(c): circ(c, 0, -.6, 1.55); circ(c, 0, 1.25, .95); poly(c, (-1.9, -2.2), (-.2, -2.3), (-.4, -1.4)); poly(c, (1.9, -2.2), (.2, -2.3), (.4, -1.4))
mould('server', 4.4, 5.0, lambda c: rr(c, -1.9, -2.2, 3.8, 4.4, .25), .8, .25, cut=lambda c: ([line(c, (-1.8, y), (1.8, y), w=.10) for y in (-.75, .75)], [circ(c, 1.3, y, .16) for y in (-1.5, 0, 1.5)], [line(c, (-1.4, y), (.4, y), w=.16) for y in (-1.5, 0, 1.5)]), deep=.18)
for k in range(3): mould(f'key{k}', 6., 3.2, lambda c, k=k: (([circ(c, -1.6, 0, .95, pen(.55))], [rr(c, -2.6, -.9, 1.9, 1.8, .3, pen(.5))], [poly(c, (-2.7, 0), (-1.6, 1.05), (-.5, 0), (-1.6, -1.05), p=pen(.5))])[k], line(c, (-.6, 0), (2.4, 0), w=.55), [line(c, (x, 0), (x, -h), w=.4) for x, h in (((1.5, .8), (2.3, .6)), ((1.1, .6), (1.8, .9), (2.4, .6)), ((1.6, .9), (2.3, .9)))[k]]), .55, .26)

# ---- watching
mould('ring', 7.4, 7.4, lambda c: circ(c, 0, 0, 2.95, pen(1.1)), 1.0, .5); mould('ball', 5.2, 5.2, lambda c: circ(c, 0, 0, 2.4), .9, 2.2); mould('iris', 2.8, 2.8, lambda c: circ(c, 0, 0, 1.2), .30, .4); mould('pup', 1.5, 1.5, lambda c: circ(c, 0, 0, .58), .25, .3)
def _specs(c): [rr(c, x - 1.55, -1.1, 3.1, 2.3, .8, pen(.5)) for x in (-1.95, 1.95)]; line(c, (-.5, .45), (.5, .45), w=.45); [line(c, (s * 3.5, .7), (s * 4.1, .9), w=.5) for s in (-1, 1)]
mould('specs', 9.4, 4., _specs, .7, .25); mould('lens', .9, .9, lambda c: circ(c, 0, 0, .32), .45, .25)
mould('month', 2.2, 2.4, lambda c: rr(c, -.95, -1.05, 1.9, 2.1, .2), .55, .2, cut=lambda c: (line(c, (-.85, .55), (.85, .55), w=.12), [circ(c, -.5 + .5 * (i % 3), .12 - .42 * (i // 3), .11) for i in range(6)]), deep=.16)
mould('case', 5., 4.4, lambda c: (rr(c, -2.1, -1.7, 4.2, 2.9, .35), rr(c, -.8, 1.0, 1.6, .9, .25, pen(.34))), .9, .3, cut=lambda c: [line(c, (x, -1.6), (x, 1.1), w=.12) for x in (-1.2, 1.2)], deep=.18)
def _tel(c): q = skia.Path(); q.addArc(skia.Rect.MakeXYWH(-2.4, -3.6, 4.8, 5.2), 40, 100); c.drawPath(q, pen(.95)); [(c.save(), c.translate(s * 1.95, .35), c.rotate(-s * 32), rr(c, -.75, -.85, 1.5, 1.3, .35), c.restore()) for s in (-1, 1)]
mould('phone1', 6.4, 4., _tel, .95, .38)

# ---- the web
BOOKS = [(.95, 3.7), (1.2, 3.3), (.8, 3.9), (1.1, 3.5), (.9, 3.2), (1.25, 3.8), (1.0, 3.4), (.85, 3.6)]
for k, (w_, h_) in enumerate(BOOKS): mould(f'spine{k}', w_ + .3, h_ + .3, lambda c, w_=w_, h_=h_: rr(c, -w_ / 2, -h_ / 2, w_, h_, .12), .8, .22, cut=lambda c, w_=w_, h_=h_, k=k: ([line(c, (-w_ / 2, y), (w_ / 2, y), w=.09) for y in (h_ * .32, h_ * .24, -h_ * .34)], line(c, (0, h_ * .12), (0, -h_ * .2), w=.12)), deep=.16); mould(f'gap{k}', w_ + .3, h_ + .3, lambda c, w_=w_, h_=h_: rr(c, -w_ / 2, -h_ / 2, w_, h_, .10), .6, .18)
mould('shelf', 9.6, .7, lambda c: rr(c, -4.6, -.2, 9.2, .4, .1), 1., .12)
mould('coin', 5.2, 5.2, lambda c: circ(c, 0, 0, 2.35), .6, .3, cut=lambda c: (circ(c, 0, 0, 1.95, pen(.10)), tx(c, '$1000', 0, 0, 1.15, 900)), deep=.2)
slab('slot', 8.6, 3.4, '#ffffff', do(lambda c: tx(c, 'Fee', -3.7, .75, .95, 800, 0, K_('#1d3f66')), lambda c: tx(c, '手续费', -3.7, -.55, .8, 600, 0, K_('#1d3f66')), lambda c: tx(c, '$1000', 3.75, 0, 1.38, 900, 1., K_('#df323c'))), .2)
slab('slot0', 8.6, 3.4, '#ffffff', do(lambda c: tx(c, 'Fee', -3.7, .75, .95, 800, 0, K_('#1d3f66')), lambda c: tx(c, '手续费', -3.7, -.55, .8, 600, 0, K_('#1d3f66')), lambda c: tx(c, '$0', 3.75, 0, 1.38, 900, 1., K_('#8a94a6'))), .2)
slab('map', 8.6, 3.4, '#ffffff', do(lambda c: tx(c, 'Free map', -3.7, .75, .95, 800, 0, K_('#1d3f66')), lambda c: tx(c, '免费地图', -3.7, -.55, .8, 600, 0, K_('#1d3f66')), lambda c: tx(c, '$0', 3.75, 0, 1.38, 900, 1., K_('#2f9a72'))), .2)
slab('map2', 8.6, 3.4, '#ffffff', do(lambda c: tx(c, 'Free map', -3.7, .75, .95, 800, 0, K_('#1d3f66')), lambda c: tx(c, '免费地图', -3.7, -.55, .8, 600, 0, K_('#1d3f66')), lambda c: tx(c, '$1000', 3.75, 0, 1.38, 900, 1., K_('#2f9a72'))), .2)

# ---- people
def _santa(c): circ(c, 0, -2.0, 1.95); circ(c, 0, .75, 1.35); curve(c, (-1.35, 1.2), (-1.0, 2.6, -.2, 3.6, 1.2, 3.5), (.9, 2.8, 1.3, 1.9, 1.35, 1.2)); circ(c, 1.35, 3.4, .42); rr(c, -1.55, 1.0, 3.1, .55, .25); [circ(c, s * 1.95, -1.6, .55) for s in (-1, 1)]; [rr(c, s * .85 - .65, -4.3, 1.3, .7, .3) for s in (-1, 1)]
def _scut(c): [circ(c, s * .45, .62, .13) for s in (-1, 1)]; curve(c, (-1.0, .25), (-.9, -.9, .9, -.9, 1.0, .25), (.5, .0, -.5, .0, -1.0, .25), p=pen(.10)); rr(c, -1.8, -2.35, 3.6, .5, .1, pen(.10)); rr(c, -.4, -2.4, .8, .6, .08); line(c, (-1.5, 1.27), (1.5, 1.27), w=.08)
mould('santa', 6., 9.6, _santa, 1.3, .6, cut=_scut, deep=.2)
def _puddle(c): curve(c, (-3.6, -.2), (-3.8, .9, -2.2, .9, -1.5, .8), (-.9, 1.6, .9, 1.6, 1.4, .9), (2.4, 1.1, 3.9, .7, 3.6, -.2), (3.5, -1.2, 1.9, -.9, 1.1, -1.15), (.2, -1.5, -1.2, -1.4, -1.8, -1.0), (-2.6, -1.2, -3.5, -1.0, -3.6, -.2))
mould('puddle', 8.6, 4., _puddle, .34, .5)

# ---- farewells: only the hollow is used
def _glass(c): poly(c, (-1.7, 2.6), (1.7, 2.6), (.25, 0), (1.7, -2.6), (-1.7, -2.6), (-.25, 0)); [rr(c, -2.0, s * 2.6 - .25, 4.0, .5, .2) for s in (-1, 1)]
mould('m_time', 5., 7., _glass, 1.0, .5); mould('m_specs', 6.4, 3.6, lambda c: ([rr(c, x - 1.25, -1.0, 2.5, 2.0, .5, pen(.55)) for x in (-1.55, 1.55)], line(c, (-.35, .35), (.35, .35), w=.5)), .8, .25)
def _pen(c): poly(c, (0, -3.1), (.95, -1.0), (.7, .3), (-.7, .3), (-.95, -1.0)); rr(c, -.72, .1, 1.44, 3.0, .3)
mould('m_pen', 3.4, 7., _pen, .9, .35, cut=lambda c: (line(c, (0, -2.9), (0, -1.1), w=.10), circ(c, 0, -.9, .2)), deep=.3)
def _guitar(c): circ(c, 0, -2.0, 1.5); circ(c, 0, -.35, 1.12); rr(c, -.28, .2, .56, 3.3, .1); rr(c, -.48, 3.1, .96, .9, .2)
mould('m_guitar', 4., 9., _guitar, 1., .45)
def _micro(c): poly(c, (-2.9, -1.7), (2.9, -1.7), (2.55, 1.6), (-2.55, 1.6))
mould('m_micro', 7., 4.4, _micro, .9, .3, cut=lambda c: [rr(c, -2.05 + .42 * i + .08 * (r_ % 2), -1.2 + .5 * r_, .3, .34, .05) for i in range(10) for r_ in range(4)], deep=.35)
def _hat(c): curve(c, (-3.6, -.6), (-2.6, -1.7, 2.6, -1.7, 3.6, -.6), (4.1, .1, 3.0, .0, 2.0, -.35), (1.8, .6, 1.6, 2.0, 1.1, 2.0), (.6, 2.1, .3, 1.6, 0, 1.6), (-.3, 1.6, -.6, 2.1, -1.1, 2.0), (-1.6, 2.0, -1.8, .6, -2.0, -.35), (-3.0, .0, -4.1, .1, -3.6, -.6))
mould('m_hat', 8.6, 4.8, _hat, 1., .5)

# ---- made
def _ship(c): curve(c, (-.62, -1.7), (-.62, .8), (-.6, 1.8, -.2, 2.4, 0, 2.6), (.2, 2.4, .6, 1.8, .62, .8), (.62, -1.7)); poly(c, (-.6, -1.7), (-1.15, -1.7), (-.6, -.5)); poly(c, (.6, -1.7), (1.15, -1.7), (.6, -.5)); poly(c, (-.6, 1.3), (-.95, .7), (-.6, .7)); poly(c, (.6, 1.3), (.95, .7), (.6, .7))
def _boost(c): rr(c, -.62, -2.5, 1.24, 5.0, .12); poly(c, (-.6, -2.4), (-1.0, -2.4), (-.6, -1.3)); poly(c, (.6, -2.4), (1.0, -2.4), (.6, -1.3)); [rr(c, s * .85 - .25, 1.7, .5, .25, .05) for s in (-1, 1)]
mould('ship', 2.6, 4.9, _ship, .75, .4); mould('boost', 2.4, 5.4, _boost, .75, .4, cut=lambda c: [line(c, (-.6, y), (.6, y), w=.07) for y in (2.05, -1.2)])
mould('tower', 2.4, 10., lambda c: ([line(c, (x, -4.7), (x, 4.7), w=.34) for x in (-.7, .7)], [line(c, (-.7, y), (.7, y + 1.1), w=.18) for y in np.arange(-4.6, 3.9, 1.1)]), .7, .15); mould('arm', 3.8, .8, lambda c: rr(c, -1.7, -.2, 3.4, .4, .15), .9, .15)
def _bug(c): circ(c, 0, -.2, 1.45); c.drawArc(skia.Rect.MakeXYWH(-.8, .55, 1.6, 1.4), 0, 180, True, WHITE_); [line(c, (s * .3, 1.7), (s * .75, 2.3), w=.16) for s in (-1, 1)]; [line(c, (s * 1.2, y), (s * 1.95, y + d), w=.2) for s in (-1, 1) for y, d in ((.4, .35), (-.3, 0), (-1.0, -.35))]
mould('bug', 4.6, 5., _bug, 1.1, .9, cut=lambda c: (line(c, (0, -1.6), (0, .95), w=.12), line(c, (-1.05, .85), (1.05, .85), w=.12), [circ(c, s * x, y, .26) for s in (-1, 1) for x, y in ((.65, .25), (.8, -.65), (.4, -1.15))]), deep=.2)
def _net(c, P=((0, 1.6), (1.6, .7), (1.4, -1.1), (0, -1.8), (-1.5, -.9), (-1.5, .9), (0, 0))): [line(c, P[a], P[b], w=.18) for a, b in ((0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 0), (6, 0), (6, 2), (6, 4), (1, 3), (5, 6))]; [circ(c, x, y, .42) for x, y in P]
mould('net', 4.6, 4.8, _net, .6, .3)
def _owl(c): curve(c, (-1.35, .3), (-1.5, 1.6, -1.35, 2.0, -1.25, 2.4), (-.8, 2.0, .8, 2.0, 1.25, 2.4), (1.35, 2.0, 1.5, 1.6, 1.35, .3), (1.2, -.6, -1.2, -.6, -1.35, .3))
mould('owl', 3.6, 5.2, _owl, 1.15, .7, cut=lambda c: ([circ(c, s * .55, 1.15, .46, pen(.10)) for s in (-1, 1)], [circ(c, s * .55, 1.15, .17) for s in (-1, 1)], poly(c, (-.16, .85), (.16, .85), (0, .5))), deep=.2)
mould('towel', 4.4, 4.2, lambda c: curve(c, (-1.6, .9), (-1.9, -.4, -1.6, -1.6, -.9, -1.8), (-.3, -1.95, .3, -1.95, .9, -1.8), (1.6, -1.6, 1.9, -.4, 1.6, .9), (.9, .3, .3, .1, 0, -.15), (-.3, .1, -.9, .3, -1.6, .9)), 1.35, .6, cut=lambda c: (line(c, (0, -.1), (-.7, -1.7), w=.10), [line(c, (s * 1.65, .35 - .3 * k), (s * .4, -.35 - .33 * k), w=.05) for s in (-1, 1) for k in range(3)]), deep=.12)
mould('plane', 3.6, 3., lambda c: poly(c, (-1.5, .1), (1.5, 1.1), (.4, -1.2), (.05, -.2)), .5, .16, cut=lambda c: line(c, (.05, -.2), (1.4, 1.0), w=.08)); mould('star', 2.4, 2.4, lambda c: poly(c, *[((1.05 if k % 2 == 0 else .48) * math.sin(math.pi * k / 5), (1.05 if k % 2 == 0 else .48) * math.cos(math.pi * k / 5)) for k in range(10)]), .7, .3)
def _gear(c): circ(c, 0, 0, .85); [(c.save(), c.rotate(45 * k), rr(c, -.24, .6, .48, .6, .08), c.restore()) for k in range(8)]
mould('gear', 2.8, 2.8, _gear, .7, .25, cut=lambda c: circ(c, 0, 0, .34), deep=.5); mould('heart', 2.6, 2.4, lambda c: curve(c, (0, -1.0), (-1.9, .3, -1.0, 1.4, 0, .5), (1.0, 1.4, 1.9, .3, 0, -1.0)), .8, .4)
mould('job', 2.8, 2.4, lambda c: (rr(c, -1.1, -.95, 2.2, 1.6, .2), rr(c, -.4, .5, .8, .5, .12, pen(.2))), .7, .22, cut=lambda c: line(c, (-1.0, -.1), (1.0, -.1), w=.10)); mould('cross', 2.2, 2.2, lambda c: (rr(c, -.3, -.9, .6, 1.8, .12), rr(c, -.9, -.3, 1.8, .6, .12)), .7, .2)
