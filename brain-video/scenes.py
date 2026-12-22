"""One function for each shot: it gets the shot and the time inside it, and returns a stage or a flat test picture."""
from toybox import *
import tests as X
T0 = dict(t=0.); LAMP = (0, 1.74, .30)
rnd = lambda *a: np.random.default_rng([abs(int(x)) % 99991 for x in a])
def ticking(t, rate=1.6, seed=0):
    """How freshly each of the eight pipes has ticked; the sound uses the same times."""
    o = []
    for i in range(8):
        k = 0.
        for q in range(int(t * rate) - 2, int(t * rate) + 1):
            if q < 0: continue
            at = (q + rnd(q, i, seed).random()) / rate; g = t - at
            if rnd(q, i, seed, 7).random() < .55 and 0 <= g < .5: k = max(k, 1 - g / .5)
        o.append(k)
    return o
def chalk(key, fn, w=900, h=600): return print_(('chalk', key), w, h, fn)
WH, GR = (232, 230, 222), (150, 148, 142)
def dog(d, x, y, k, w=9, c=WH, wolf=0.):
    """A dog in chalk; wolf makes it larger than it was."""
    q = lambda *p: [(x + a * k, y + b * k) for a, b in p]; j = 'curve'; d.line(q((-120, 60), (-110, -10), (-60, -34), (40, -34), (76, -60)), fill=c, width=w, joint=j); d.line(q((-104, 60), (-92, 24), (40, 26), (52, 62)), fill=c, width=w, joint=j); d.line(q((76, -60), (70, -96), (92, -118 - 34 * wolf), (108, -92), (140, -88)), fill=c, width=w, joint=j); d.line(q((140, -88), (172 + 26 * wolf, -66), (166 + 26 * wolf, -44), (112, -34), (86, 0), (74, 60)), fill=c, width=w, joint=j); d.ellipse((*q((118, -80))[0], *q((130, -68))[0]), fill=c); t = 34 * (1 - wolf); d.line(q((-112, -8), (-146, -30 - t), (-150, -60 - t)), fill=c, width=w, joint=j)
    if wolf > .4: [d.polygon(q((126 + 13 * i, -46), (132 + 13 * i, -28), (138 + 13 * i, -47)), fill=c) for i in range(4)]; d.line(q((112, -88), (134, -80)), fill=c, width=w)
def words(*L):      # (text, font, size, x, y, colour)
    def f(d, w, h): [d.text((x, y), tx, font=font(fn, z), fill=c, anchor='mm') for tx, fn, z, x, y, c in L]
    return f
def both(*F):
    def f(d, w, h): [g(d, w, h) for g in F]
    return f
def paper_(key, lines, w=700, h=900, bg=(236, 232, 220)):
    def f(d, W_, H_): d.rectangle((0, 0, W_, H_), fill=bg); [d.text((x, y), tx, font=font(fn, z), fill=c, anchor=an) for tx, fn, z, x, y, c, an in lines]
    return print_(('p', key), w, h, f)
INK = (24, 22, 20)
def out(s, t, c, focus, **k): return dict(set=s, cam=c, T=t, focus=focus, lamp=k.pop('lamp', LAMP), **k)
HANDS = ((-.40, .16, .42), (.40, .16, .42))
def hook(s_, t):
    s = Set(); a = ss(s_.c(1) - .3, s_.c(1) + 1.2, t); p = s_.c(2) - .2; f = s_.c(3) - .2; tk = ticking(t, 2.2, 1) if t > 1. else (); office(s, t, tk, chalk('blank', lambda d, w, h: None), swing=.5)
    tn = .22 * math.sin(t * 2.1) * (p < t < f); detective(s, (0, -.1, -.42), .5 * math.sin(t * .8) * (p < t < f), t, HANDS if t < f else ((-.40, .16, .42), (.10, .52, .48)), tilt=tn, nod=-.1 * (t > f))
    if t > f + .1: s.card((.13, .62, .16), .36, .205, still(), rx(-.12), d=.006, color='black')      # what it is looking at: this very room
    c = cam((lerp(.5, 0, ss(0, 8, t)), lerp(.75, .62, ss(0, 8, t)), float(keys(t, (0, 2.0), (s_.c(1, 1), 4.0), (f - .4, 3.6), (f + .9, 2.0)))), (0, lerp(.52, .58, ss(f, f + 1, t)), 0), 34); L_ = np.array((3.6, 3.4, 3.1)) * a; return out(s, t, c, 3.6 if t < f else 1.95, lampC=tuple(L_), amb=tuple(np.array((.06, .06, .066)) * a), smoke=.035 * a)
_still = {}
def still():
    """The picture inside the picture inside the picture; photo.py draws it beforehand."""
    if 'i' not in _still: _still['i'] = np.asarray(Image.open(HERE / 'build/still.png').convert('RGBA').resize((1024, 1024), Image.LANCZOS))
    return _still['i']
def make_still():
    im = np.zeros((1024, 1024, 4), 'u1'); st = Stage(1024, 1024, 4)
    for _ in range(4): s = Set(); office(s, 1., (1, 0, .5, 0, .7, 0, .3), chalk('blank', lambda d, w, h: None)); detective(s, (0, -.1, -.42), 0, 1., ((-.40, .16, .42), (.10, .52, .48)), nod=-.1); s.card((.13, .62, .16), .36, .205, im, rx(-.12), d=.006, color='black'); q = out(s, 1., cam((0, .62, 2.3), (0, .55, 0), 34), 2.2); q['cam']['right'] = q['cam']['right'] * 16 / 9; im = st.draw(q)
    Image.fromarray(im[..., :3]).save(HERE / 'build/still.png')
def title(s_, t):
    s = Set(); office(s, t, ticking(t, 1.6, 2), None, desk=False, lamp_=False)
    def f(d, w, h): d.rectangle((0, 0, w, h), fill=(16, 15, 15)); d.rectangle((26, 26, w - 26, h - 26), outline=(214, 210, 198), width=5); d.text((w / 2, 165), 'The Room', font=font('noir', 150), fill=(236, 232, 220), anchor='mm'); d.text((w / 2, 345), 'with No Windows', font=font('noir', 150), fill=(236, 232, 220), anchor='mm'); d.text((w / 2, 545), '没 有 窗 的 房 间', font=font('zh', 92), fill=(196, 192, 180), anchor='mm')
    s.card((0, .78, -.35), 1.40, .56, print_('title', 1780, 700, f), None, d=.02, color='black'); x = float(keys(t, (0, -2.6), (1.6, -.3), (2.6, .15), (5, .0))); return out(s, t, cam((0, .74, 3.5), (0, .76, 0), 34), 3.8, lamp=(x, 1.35, .75), smoke=.05, lampC=(4.2, 4.0, 3.7))
def office_(s_, t):
    s = Set(); c = s_.c; d1, h1, cert = c(2) - .2, c(2, 1) - .1, c(3, 1) - .1; say_ = d1 < t < s_.e(2)
    bd = 'blank' if t < d1 else 'dog' if t < h1 else 'dogheart'; pg = chalk(bd, {'blank': lambda d, w, h: None, 'dog': lambda d, w, h: dog(d, 440, 330, 2.0, 13), 'dogheart': both(lambda d, w, h: dog(d, 400, 350, 1.8, 13), lambda d, w, h: d.text((770, 190), '♥', font=font('zh', 200), fill=WH, anchor='mm'))}[bd]); tk = ticking(t, 2.4, 3); office(s, t, tk, pg, swing=.4)
    if t < d1: i = int(t * .7) % 2; h = ((-.72, .44, .30), (.40, .16, .42)) if i else ((-.40, .16, .42), (.74, .46, .30)); y = (-.45, .45)[i ^ 1]
    else: h = ((-.40, .16, .42), (.42, .80 + .02 * math.sin(t * 12) * say_, .10)); y = .15
    detective(s, (0, -.1, -.42), y if t < d1 else .1, t, h, tilt=(.16 if t < d1 else .05) * (1 if (int(t * .7) % 2) else -1) + .04 * math.sin(t * 11) * say_, nod=-.12 * (t > cert)); s.add('box', (-.85, .02, .12), (.16, .02, .12), 'cream', ry(.3), r=.004); s.add('box', (-.83, .055, .11), (.15, .015, .11), 'cream', ry(.1), r=.004)
    return out(s, t, cam((float(keys(t, (0, -.5), (d1, .35), (s_.dur, 0))), .64, float(keys(t, (0, 3.7), (d1, 3.5), (cert, 3.3), (s_.dur, 2.7)))), (0, float(keys(t, (0, .56), (d1, .78), (cert, .7))), 0), 34), 3.4)
def eye(s_, t):
    c = s_.c; a1, n1, g1 = c(1) - .25, c(1, 1) - .2, c(2) - .25
    if t < a1:      # a large eye on a stand; light goes in, beads come out
        s = Set(); office(s, t, (), None, desk=True)
        with s.at((-.45, .52, .05)): s.add('ball', (0, 0, 0), (.40, .40, .40), 'white', mat='gloss', rough=.2); s.add('ball', (-.235, 0, .245), (.17, .17, .17), 'grey', mat='gloss', rough=.1); s.add('ball', (-.30, 0, .315), (.085, .085, .085), 'black', mat='gloss', rough=.05); s.add('cone', (0, -.47, 0), (.18, .04, .13), 'walnut', r=.01, mat='wood')
        u = min(max(t - .5, 0) / 1.2, 1); [s.rod((-1.9, .92 - .20 * i, 1.55 - .02 * i), (lerp(-1.9, -.84, u), lerp(.92 - .20 * i, .55 - .05 * i, u), lerp(1.55, .40, u)), .010, 'white', mat='glow') for i in range(5)] if t < c(0, 1) + 6 else None
        s.rod((-.08, .52, -.02), (1.9, .52, -.25), .050, 'steel', mat='metal', rough=.35); [s.add('ring', (x, .52, -.02 - .117 * (x + .08)), (.053, 0, .016), 'brass', rz(math.pi / 2), mat='metal') for x in (.05, .55, 1.05, 1.55)]
        if t > c(0, 1) - .3: [s.add('ball', (x, .66, -.02 - .117 * (x + .08)), (.032, .032, .032), 'white', mat='glow') for j in range(14) for x in [((j * .17 + .05 * rnd(j).random() + t * .9) % 2.1) - .05]]
        return out(s, t, cam((-.1, .66, 3.1), (0, .46, 0), 34), 3.1, lamp=(-.2, 1.8, .9))
    if t < g1:      # a small theatre with nobody in it
        s = Set(); s.add('box', (0, -.05, 0), (3., .05, 3.), 'dark', mat='wood'); s.add('box', (0, 1.1, -1.4), (1.25, .72, .04), 'white', r=.02, rough=.9); [s.add('box', (sd * 1.55, 1.2, -1.3), (.24, 1.3, .08), 'wine', r=.06, mat='cloth') for sd in (-1, 1)]; [(s.add('box', (x + .25 * (r_ % 2), .20 + .0 * r_, .1 + .55 * r_), (.19, .05, .17), 'wine', r=.04, mat='leather'), s.add('box', (x + .25 * (r_ % 2), .46, .26 + .55 * r_), (.19, .24, .05), 'wine', r=.05, mat='leather')) for r_ in range(3) for x in (-1.25, -.75, -.25, .25, .75, 1.25)]; k = ss(n1 + .1, n1 + .5, t)
        if k > 0: [s.rod((-1.0 * k * sg, 1.1 - .62 * k, -1.3), (1.0 * k * sg, 1.1 + .62 * k, -1.3), .05, 'black') for sg in (-1, 1)]
        return out(s, t, cam((lerp(-.5, .3, ss(a1, g1, t)), 1.15, 3.6), (0, .82, 0), 36), 4.2, lamp=(0, 1.9, .4), lampC=(2.6, 2.5, 2.3))
    s = Set(); u = t - g1; k = min(int(u / .75), 4); G = ('A CAT?', 'A HAT?', 'A DOG?', 'RAIN?', 'A DOG.')[k]; office(s, t, ticking(t, 2.4, 4), chalk(G, words((G, 'type', 190, 450, 300, WH)))); detective(s, (0, -.1, -.42), .15 * math.sin(u * 3), t, ((-.40, .16, .42), (.42, .74 + .03 * math.sin(u * 14), .10)), tilt=.06 * math.sin(u * 5)); return out(s, t, cam((0, .66, 3.3), (0, .72, 0), 34), 3.3)
def cat(s, pos, t, yaw=0., look=(0, 0), awake=1.):
    with s.at(pos, ry(yaw)):
        s.add('ball', (0, .20, 0), (.20, .22, .17), 'grey', mat='cloth'); s.add('ball', (0, .50, .04), (.17, .15, .15), 'grey', mat='cloth'); [s.add('cone', (sd * .10, .655, .02), (.055, .06, .008), 'grey', rz(-sd * .18), r=.006, mat='cloth') for sd in (-1, 1)]; eyes(s, (0, .53, .165), look, gap=.066, r=.046, blink=1 - awake); s.add('ball', (0, .468, .188), (.018, .012, .012), 'black'); [s.rod((sd * .03, .455, .18), (sd * .24, .47 + .03 * j, .16), .003, 'white') for sd in (-1, 1) for j in (-1, 0, 1)]; q = .10 * math.sin(t * 2); s.rod((.16, .06, -.06), (.42, .10 + q, -.04), .03, 'grey', mat='cloth'); s.rod((.42, .10 + q, -.04), (.50, .30 + q, -.02), .028, 'grey', mat='cloth'); [s.add('ball', (sd * .08, .03, .14), (.05, .035, .06), 'white', mat='cloth') for sd in (-1, 1)]
def speaker(s, pos, yaw, loud, t):
    with s.at(np.array(pos) + V(.010 * loud * math.sin(t * 90), .008 * loud * math.sin(t * 71), 0), ry(yaw)): s.add('box', (0, .34, 0), (.27, .34, .18), 'walnut', r=.02, mat='wood'); s.add('cone', (0, .36, .185), (.21, .012, .21), 'black', rx(math.pi / 2), r=.004); s.add('cone', (0, .36, .20 + .03 * loud * abs(math.sin(t * 60))), (.17, .03, .06), 'cream', rx(math.pi / 2), r=.006, rough=.8); [s.add('ring', (0, .36, .30 + .5 * ((t * 3 + j / 3) % 1)), (.18 + .24 * ((t * 3 + j / 3) % 1), 0, .009 * loud * (1 - (t * 3 + j / 3) % 1) + .0005), 'white', rx(math.pi / 2), mat='glow') for j in range(3) if loud > .1]
def edge(s_, t):
    c = s_.c; e, w, b = c(1) - .1, c(2) - .2, c(3) - .25
    if t < b:
        s = Set(); office(s, t, (), None, lamp_=True); go = c(1) + 1.0
        if t < e: x, y = [(200, 160), (620, 300), (420, 420), (300, 260), (560, 160)][int(max(t, 0) / 1.5) % 5]; pg = chalk(('dot', x), lambda d, w, h: d.ellipse((x - 34, y - 34, x + 34, y + 34), fill=WH), 800, 600); loud = 0.
        else:
            u = float(keys(t, (go - .4, 0), (go + 1.4, 1), (w, 1.), (w + .6, .2), (w + 2.4, .95), (b, .5))); a = round(u * 40) / 40; ang = .62 if t < w + .2 else .62 + .9 * math.sin((t - w) * 1.3); ang = round(ang * 20) / 20; pg = chalk(('edge', a, ang), lambda d, w, h: d.line([(w * a - 700 * math.sin(ang), h / 2 - 700 * math.cos(ang)), (w * a + 700 * math.sin(ang), h / 2 + 700 * math.cos(ang))], fill=WH, width=16), 800, 600); loud = max(1 - abs(ang - .62) / .16, 0) * (t > go) * (.35 + .65 * (abs(math.sin(t * 3)) > .1))
        s.card((-.30, .80, -.62), .56, .42, pg, ry(.18), d=.02, color='black'); s.rod((-.70, 0, -.62), (-.70, .5, -.62), .02, 'steel', mat='metal'); s.rod((.10, 0, -.66), (.10, .5, -.66), .02, 'steel', mat='metal'); cat(s, (-.55, 0, .20), t, math.pi * .86, (0, .2)); speaker(s, (.86, 0, -.05), -.35, loud, t); s.rod((-.42, .50, .14), (.15, .64, .10), .006, 'black'); s.rod((.15, .64, .10), (.70, .55, -.05), .006, 'black')
        return out(s, t, cam((.2, .72, 3.0), (.12, .48, 0), 34), 3.0, lamp=(0, 1.85, .6))
    s = Set(); s.add('box', (0, -.05, 0), (3., .05, 2.), 'desk', mat='wood'); s.add('box', (0, .8, -1.5), (4.5, 2.6, .10), 'bone', mat='bone'); u = t - b; hit = int(u / .42) % 24; r = rnd(8); perm = r.permutation(24)
    for i in range(24): a = i * math.pi / 24; on = perm[hit] == i or (u > 3.4 and i in (4, 9, 13, 20)); x, z = (i % 8 - 3.5) * .33, .45 - (i // 8) * .42; y = .16 + .22 * (i // 8) + (.09 if on else 0); s.card((x, y, z), .135, .135, chalk(('w', i, on), lambda d, w, h, a=a, on=on: (d.rectangle((0, 0, w, h), fill=(236, 232, 222) if on else (70, 68, 64)), d.line([(w / 2 - 105 * math.cos(a), h / 2 - 105 * math.sin(a)), (w / 2 + 105 * math.cos(a), h / 2 + 105 * math.sin(a))], fill=(16, 15, 14) if on else (170, 168, 160), width=24)), 300, 300), rx(-.12), d=.03, color='dark')
    return out(s, t, cam((0, .95, 3.0), (0, .42, 0), 32), 3.0, lamp=(0, 1.9, 1.0))
def flat(a, **k): return dict(flat=a, **k)
def hole(s_, t):
    c = s_.c; a, m = c(1) - .8, c(3) - .3
    if t < a: s = Set(); office(s, t, ticking(t, 2, 5), chalk('blank', lambda d, w, h: None)); detective(s, (0, -.1, -.42), 0, t, HANDS, tilt=.12 * math.sin(t * 2)); return out(s, t, cam((0, .6, lerp(2.6, 1.7, ss(0, a, t))), (0, .58, 0), 34), 2.)
    if t < m: return flat(X.hole(t), id='hole')
    n = c(3, 1) - .1; p = c(4) - .25
    if t < p:      # nine moons in a gap in the sky
        s = Set(); s.add('box', (0, 1., -2.), (5, 3, .1), 'black', rough=1.); k = ss(n, n + .5, t); r = rnd(3); [s.add('ball', (r.uniform(-2.4, 2.4), r.uniform(-.3, 2.2), -1.85), (.008 + .008 * r.random(),) * 3, 'white', mat='glow') for _ in range(60)]; s.add('ring', (0, .92, -1.7), (.62, 0, .02), 'grey', rx(math.pi / 2)); s.add('cone', (0, .92, -1.78), (.61, .02, .61), 'black', rx(math.pi / 2), r=.004, rough=1.); q = [(0, 0)] + [(.40 * math.cos(x), .40 * math.sin(x)) for x in np.linspace(0, 2 * math.pi, 9)[:-1]]; [s.add('ball', (x, .92 + y, -1.62 + .8 * (1 - ss(n + .12 * i, n + .12 * i + .3, t))), (.135, .135, .05), 'cream', mat='bone', rough=.9) for i, (x, y) in enumerate(q) if t > n + .12 * i]; return out(s, t, cam((0, .92, 2.6), (0, .86, 0), 34), 4.3, lamp=(-.9, 1.7, .6), lampC=(5, 4.8, 4.5), smoke=.01)
    s = Set(); k = ss(c(4, 2) - .1, c(4, 2) + 1.8, t); s.add('box', (0, .9, -.8), (3., 1.6, .05), 'grey', rough=.9); w_ = print_('wall', 512, 512, lambda d, w, h: (d.rectangle((0, 0, w, h), fill=(150, 146, 138)), [d.rectangle((x, 0, x + 32, h), fill=(110, 107, 100)) for x in range(0, 512, 64)], [d.ellipse((x + 40, y + 10, x + 56, y + 26), fill=(70, 68, 64)) for x in range(0, 512, 64) for y in range(0, 512, 64)])); [s.card((x, 1.0, -.74), .60, .80, w_, d=.004, color='grey') for x in (-1.2, 0, 1.2)]; s.add('ball', (.42, 1.02, -.74), (.24, .24, .012), 'black', rough=1.); [s.card((lerp(1.9, .42, k), lerp(1.3, 1.02, k), -.705), .30, .30, w_, rz(.5 * (1 - k)), d=.006, color='grey')] if k > 0 else None; hx = lerp(1.9, .42, k) + .1; detective(s, (lerp(.9, .72, k) - 1.35, .10, -.05), .75, t, ((-.2, .2, .4), (.62, .58 + .02 * math.sin(t * 8), .30)) if k > .02 else ((-.2, .2, .3), (.2, .2, .3)), tilt=.1); s.add('box', (0, -.05, 0), (3., .05, 1.), 'desk', mat='wood'); return out(s, t, cam((.1, .75, 2.7), (.05, .72, 0), 34), 2.9, lamp=(.3, 1.9, .9))
def shadow(s_, t): c = s_.c; k = ss(c(2) + .15, c(2) + 1.1, t) * (1 - ss(c(3, 1) - .2, c(3, 1) + .5, t)); return flat(X.shadow(t, round(k * 60) / 60), id='shadow')
def teacup(s, level, stream, t):
    s.add('cone', (0, .02, 0), (.42, .02, .34), 'white', r=.01, mat='gloss', rough=.15); s.add('tin', (0, .24, 0), (.24, .20, .36), 'white', r=.012, mat='gloss', rough=.12); s.add('arch', (.27, .25, 0), (.10, .03, .025), 'white', rz(-math.pi / 2), mat='gloss'); s.add('cone', (0, .10 + .30 * level, 0), (.225, .008, .225), 'dark', r=.002, mat='wet')
    with s.at((-.62, .98, 0), rz(-.75)): s.add('ball', (0, 0, 0), (.26, .23, .24), 'white', mat='gloss', rough=.15); s.rod((.18, .02, 0), (.40, .20, 0), .045, 'white', mat='gloss'); s.add('arch', (-.27, 0, 0), (.13, .02, .025), 'white', rz(math.pi / 2), mat='gloss'); s.add('cone', (0, .22, 0), (.10, .02, .07), 'white', r=.01, mat='gloss'); s.add('ball', (0, .27, 0), (.035, .035, .035), 'white', mat='gloss')
    if stream: s.rod((-.16, .84, 0), (-.03, .64, 0), .026, 'dark', mat='wet'); s.rod((-.03, .64, 0), (-.01, .10 + .30 * level, 0), .022, 'dark', mat='wet')
def motion(s_, t):
    c = s_.c; b = c(2) - .25
    if t < b: return flat(X.motion(t if t < c(1) + 5.2 else c(1) + 5.2), id='motion')
    s = Set(); office(s, t, (), None); l3 = c(2, 2) - .3; u = (t - b); hold = 1.7; k = int(max(t - l3 + 1.6, 0) / hold); L = min(.04 + .27 * k, 1.12); teacup(s, min(L, 1.0), t > l3 - 1.4, t)
    if L > 1: s.add('cone', (.02, .045, .02), (.52, .008, .50), 'dark', r=.004, mat='wet'); s.rod((.19, .42, .15), (.24, .06, .20), .02, 'dark', mat='wet')
    return out(s, t, cam((.0, .75, 2.5), (-.05, .46, 0), 34), 2.5, lamp=(.2, 1.9, .7))
def guess(s_, t):
    c = s_.c; b, j = c(1) - .25, c(2) - .2
    if t < j:
        s = Set(); u = t; q = [('RAIN', 'RAIN'), ('BUS', 'BUS'), ('AUNT', 'ANT'), ('LUNCH', 'LUNCH')]; k = int(t / 2.4) % 4; v = (t % 2.4); g, r_ = q[k]; tk = ticking(t, 2, 6) if v > 1.2 else (); office(s, t, tk, chalk(('g', g, v > 1.3, r_), both(words((g + '.', 'type', 170, 450, 210, WH)), (words((('✓' if g == r_ else 'NO: ' + r_), 'zh' if g == r_ else 'type', 150 if g == r_ else 110, 450, 440, WH)) if v > 1.3 else (lambda d, w, h: None))))); detective(s, (0, -.1, -.42), 0, t, ((-.40, .16, .42), (.42, .80, .10)) if v < 1.2 else HANDS, tilt=.05 * math.sin(t * 6)); return out(s, t, cam((0, .66, 3.3), (0, .74, 0), 34), 3.3)
    s = Set(); lit = ss(s_.e(2) - .4, s_.e(2) - .1, t); s.add('box', (0, -.05, 0), (3., .05, 2.), 'desk', mat='wood'); s.add('box', (0, .9, -1.0), (3.5, 1.7, .06), 'bone', mat='bone'); s.add('box', (.35, .95, -.92), (.52, 1.0, .04), 'walnut', r=.02, mat='wood'); s.add('ball', (-.08, .85, -.84), (.04, .04, .04), 'brass', mat='metal')
    with s.at((.35, .0, -.80)): s.add('box', (0, 1.60, 0), (.10, .02, .04), 'steel', mat='metal'); s.add('cone', (0, .95, .06), (.26, .52, .12), 'coat', r=.06, mat='cloth'); [s.rod((sd * .16, 1.38, .06), (sd * .30, .74, .10), .062, 'coat', mat='cloth') for sd in (-1, 1)]; [s.add('box', (sd * .07, 1.36, .14), (.05, .10, .015), 'coat', rz(sd * .4), mat='cloth') for sd in (-1, 1)]
    with s.at((.35, 1.66, -.70), rx(.15)): hat(s, k=.95)
    detective(s, (-1.05 + .10 * bool(t < s_.c(2, 1) + 1.6), .0 + .16 * hop(t - s_.c(2, 1) - .7), .25), 1.0 if lit < .5 else 1.1, t, ((-.1, .5, .35), (.2, .62, .35)) if t > s_.c(2, 1) + .6 and lit < .5 else ((-.2, .2, .3), (.2, .2, .3)), lean=.12 * (t > s_.c(2, 1) + .6) * (1 - lit)); return out(s, t, cam((-.25, .85, 3.3), (-.25, .78, 0), 34), 3.5, lamp=(float(lerp(-1.9, -.2, lit)), float(lerp(1.0, 1.9, lit)), .9), lampC=tuple(np.array((3.4, 3.2, 3.)) * lerp(.55, 1.25, lit)))
hop = lambda u: math.sin(math.pi * min(max(u / .4, 0), 1))
def file(s_, t):
    c = s_.c; b = c(1) - .2; V_ = [('There was a dog.', '有一条狗。', 0., 1.), ('There was a brown dog.', '有一条棕色的狗。', .15, 1.25), ('There was a big dog.', '有一条大狗。', .45, 1.6), ('It was a wolf.', '那是一匹狼。', 1., 2.05)]; k = 0 if t < c(0, 1) - .3 else min(int((t - c(0, 1) + .3) / ((s_.dur - .4 - c(0, 1)) / 4)), 3); en, zh, wo, sc = V_[k]; s = Set(); office(s, t, (), None)
    def pg(d, w, h): d.rectangle((0, 0, w, h), fill=(236, 232, 220)); d.text((60, 90), f'CASE 0417    REPORT, COPY {k + 1}', font=font('type', 34), fill=INK, anchor='lm'); d.text((60, 190), en, font=font('type', 60), fill=INK, anchor='lm'); d.text((60, 270), zh, font=font('zh', 50), fill=INK, anchor='lm'); dog(d, 330, 560, 1.0 * sc, 9, (30, 28, 26), wo)
    v = (t - (c(0, 1) - .3)) % ((s_.dur - .4 - c(0, 1)) / 4) if t > c(0, 1) - .3 else 1.; typewriter(s, (0, 0, .05), None, 1.75, print_(('rep', k), 760, 860, pg), ss(0, .35, v) if k else 1., int(t * 11) % 27 if v < .9 or t < c(0, 1) else -1, .06 * math.sin(t * 5) * (v < .9)); detective(s, (0, -.05, -1.05), 0, t, None); s.add('box', (-1.1, .10, -.1), (.22, .10, .16), 'cream', ry(.2), r=.004); return out(s, t, cam((0, 1.05, 2.6), (0, .72, 0), 34), 2.5, lamp=(.3, 2.0, 1.1))
def colour(s_, t):
    c = s_.c; now, done = c(4) - .05, c(5, 0); inv, gray, _ = X.pictures(); a = c(0) + .4
    if t < a: s = Set(); office(s, t, (), chalk('blank', lambda d, w, h: None)); detective(s, (0, -.1, -.42), 0, t, HANDS); return out(s, t, cam((0, .66, 3.3), (0, .74, 0), 34), 3.3)
    if t < now: return flat(X.spot(inv.copy()), id='inv', mono=False)
    return flat(X.spot(gray.copy()) if t < c(5) + 1.2 else gray, id='gray', mono=False)
def inside(s_, t):
    c = s_.c; b = c(1) - .3
    if t < b:
        s = Set(); office(s, t, ticking(t, 2, 8), chalk('cd', lambda d, w, h: (dog(d, 440, 330, 2.0, 13), d.text((800, 120), '✓', font=font('zh', 130), fill=WH, anchor='mm')))); w = c(0, 2) - .1; x = float(keys(t, (w, -.2), (w + 1.3, .72))) if t > w else 0.; bang = w + 1.35; sh = math.exp(-max(t - bang, 0) * 4) * (t > bang)
        if t < w: detective(s, (0, -.1, -.42), 0, t, HANDS)
        else: detective(s, (x - 1.0 - .15 * sh, -.02 + .05 * abs(math.sin(t * 9)) * (t < bang), .95), 1.45, t, ((-.1, .3, .3), (.1, .3, .3)), lean=-.2 * sh); s.add('box', (.45, .02, .35), (.2, .02, .14), 'cream', ry(.3 + sh), r=.004)
        return out(s, t, cam((.02 * sh * math.sin(t * 60), .66, 3.5), (0, .62, 0), 36), 3.4)
    s = Set(); op = c(2) - .2; z = ss(b, op + .6, t); office(s, t, ticking(t, 1.2, 9), chalk('blank', lambda d, w, h: None), walls=z < .97); detective(s, (0, -.1, -.42), 0, t, HANDS, tilt=.10 * math.sin(t * .9), nod=.12)
    if t > op: s.card((0, .16, .36), .42, .10, paper_('open', [('CASE OPEN  未结案', 'zh', 92, 500, 118, INK, 'mm')], 1000, 240), rx(-.5), d=.006)
    return out(s, t, cam((0, .66, lerp(3.2, 6.5, ss(b, op, t)) - 3.4 * ss(op, op + 2.4, t)), (0, .60, 0), 34), 3.4 if t < op else 3.0, lampC=tuple(np.array((3.6, 3.4, 3.1)) * lerp(1, .7, z)), fogd=.5 * z)
def end(s_, t):
    c = s_.c; s = Set(); q = t > c(1)
    def bd(d, w, h):
        P = [(120, 110), (330, 90), (610, 120), (790, 170), (150, 330), (770, 420), (200, 510), (480, 530), (690, 540)]; [d.line([a, (450, 310)], fill=(200, 198, 190), width=5) for a in P]; [(d.rectangle((x - 58, y - 40, x + 58, y + 40), fill=(214, 210, 198)), d.text((x, y), g, font=font('type', 34), fill=INK, anchor='mm')) for (x, y), g in zip(P, ('DOG', 'BUS', 'RAIN', 'AUNT', 'HAT', 'MOON', 'TEA', 'WOLF', 'SOCKS'))]; d.ellipse((330, 200, 570, 420), fill=(236, 232, 220)); d.text((450, 312), 'YOU', font=font('type', 96), fill=INK, anchor='mm')
    office(s, t, ticking(t, 1.6, 10) if t < c(1) + 1.6 else (), print_('theory', 900, 600, bd)); detective(s, (0, -.1, -.42), .1, t, ((-.40, .16, .42), (.42, .82, .08)) if not q else ((-.16, .22, .46), (.16, .22, .46)), tilt=.0, nod=-.10 * q); return out(s, t, cam((0, .66, lerp(3.5, 2.2, ss(0, s_.dur, t))), (0, lerp(.74, .66, ss(0, s_.dur, t)), 0), 34), float(lerp(3.5, 2.4, ss(0, s_.dur, t))))
def credit(s_, t):
    s = Set(); office(s, t, (), None); L = ('This video was created', 'by Uio and Claude.', '', 'Thanks for watching!'); n = int(max(t - .5, 0) * 15); N0 = n; o = []
    for l in L: o.append(l[:max(n, 0)]); n -= len(l)
    tot = sum(map(len, L)); pg = paper_(('cr', tuple(o)), [(l, 'type', 62, 60, 330 + 92 * i, INK, 'lm') for i, l in enumerate(o)], 900, 860); typewriter(s, (0, 0, .05), None, 1.75, pg, 1., N0 * 7 % 27 if N0 < tot else -1, .10 - .2 * ((N0 % 22) / 22) if N0 < tot else 0); detective(s, (0, -.05, -1.05), 0, t, None, tilt=.05 * math.sin(t)); return out(s, t, cam((0, 1.02, 2.45), (0, .74, 0), 34), 2.4, lamp=(.3, 2.0, 1.1))
SCENES = dict(hook=hook, title=title, office=office_, eye=eye, edge=edge, hole=hole, shadow=shadow, motion=motion, guess=guess, file=file, colour=colour, inside=inside, end=end, credit=credit)
