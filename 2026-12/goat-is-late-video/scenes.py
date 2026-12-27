"""The film, one function for each shot. A scene gets a View and the time in seconds and says where everything is."""
import math
import skia
from paper import *
from timing import *
from zodiac import *
from lattice import pane, GAP, STEP
from window import View, W, H

# ---------- who stands where ----------
HOME = {n: (*pane(i), -1 if i in (10, 11, 0, 1, 2) else 1) for i, n in enumerate(RING)}; K = .92
LIFT = dict(rat=8, ox=10, tiger=6, rabbit=10, dragon=4, snake=0, monkey=12, rooster=8, dog=10, pig=4, horse=22); HX, HY = HOME['horse'][0] + 22, HOME['horse'][1] + 24; GX, GY, GK = GAP
def since(t):
    """Seconds since the last stroke, and which one it was."""
    n = stroke(t); return (t - STROKES[n - 1], n) if n else (99., 0)
def jolt(t): d, n = since(t); return math.exp(-d / .16) if d < 1.5 else 0.
def panes(v, t, upto=99):
    """The clock: every stroke lights the pane of the next animal."""
    v.lit = [0.] * 12
    for k, s in enumerate(STROKES):
        if s <= t and k < upto: v.lit[RING.index(WHO[k])] = min((t - s) / .05, 1) * (.74 + .9 * math.exp(-(t - s) / .28)) * (1 + .03 * osc(t, 1.3, k * .37))
FLAME = [(0, 1.), (26, 1.), (26.6, .86), (30, .84), (30.6, .74), (35.6, .66), (41.5, .58), (45.2, .56), (46., .95), (46.4, .95), (46.9, .42), (48, .46), (54.5, .42), (60.5, .37), (77, .33), (86.6, .28), (93.5, .24), (97.5, .19), (103, .15), (108, .10), (111.6, .06), (112.6, 0.), (114, 0.)]
def flame(t): return keys(t, *FLAME) * (1 + .05 * osc(t, 3.1) + .04 * osc(t, 7.7, .3) + .16 * (1 - min(keys(t, *FLAME) * 2, 1)) * osc(t, 5.3, .6))
def blink(name, t):
    """Now and then an eye shuts for a moment."""
    i = RING.index(name); u = (t + i * 1.37) % 3.7; return 1. if u < .10 else 0.
def gaze(x, y, flip, tx, ty): d = math.hypot(tx - x, ty - y) + 1e-6; return ((tx - x) / d * flip, (ty - y) / d)
def put(b, name, x, y, /, flip=1, k=K, h=12., a=0., kx=1., r=280, alone=False, **pose):
    """One animal on its own sheet; flip -1 faces right, kx folds it along its middle."""
    with b.figure(h, x, y, a, k * flip * kx, k, r, alone): CAST[name](b, **pose)
SIGN = dict(rat=lambda u: dict(paw=-9 * abs(math.sin(u * 9)) * math.exp(-u * 1.8), tail=math.sin(u * 7) * math.exp(-u * 2)), ox=lambda u: dict(head=.30 * math.sin(u * 8) * math.exp(-u * 2.2), tail=.5 * math.sin(u * 7) * math.exp(-u * 1.5)), tiger=lambda u: dict(mouth=max(math.sin(min(u * 4.2, math.pi)), 0), head=.12 * math.sin(u * 9) * math.exp(-u * 2)), rabbit=lambda u: dict(ear=.5 * math.sin(u * 10) * math.exp(-u * 2.2)), dragon=lambda u: dict(wave=2.4 * math.sin(u * 7) * math.exp(-u * 1.3), jaw=-.35 * max(math.sin(min(u * 5, math.pi)), 0), beard=math.sin(u * 8) * math.exp(-u * 1.5)), snake=lambda u: dict(tongue=max(math.sin(min(u * 6, math.pi * 2)), 0), sway=1.6 * math.sin(u * 5) * math.exp(-u * 1.2)), horse=lambda u: dict(neck=-.16 * max(math.sin(min(u * 4, math.pi)), 0), mane=.3 * math.sin(u * 9) * math.exp(-u * 2)), monkey=lambda u: dict(mouth=max(math.sin(min(u * 5, math.pi)), 0), tail=2 * math.sin(u * 6) * math.exp(-u * 1.4)), rooster=lambda u: dict(mouth=max(math.sin(min(u * 4, math.pi)), 0), neck=-.12 * max(math.sin(min(u * 4, math.pi)), 0), wing=-.3 * abs(math.sin(u * 10)) * math.exp(-u * 2)), dog=lambda u: dict(jaw=-.42 * max(math.sin(min(u * 9, math.pi * 3)), 0), tail=.5 * math.sin(u * 14) * math.exp(-u * 1.2)), pig=lambda u: dict(ear=.4 * math.sin(u * 9) * math.exp(-u * 2), head=.12 * math.sin(u * 8) * math.exp(-u * 2)))
def ring(v, b, t, skip=(), look=None, act=None, hop=None, over=None, calm=1.):
    """The calendar as it hangs there: everybody breathes, blinks and looks somewhere. act: name -> seconds since its cue."""
    j = jolt(t)
    for i, n in enumerate(RING):
        if n in ('goat', 'horse') or n in skip: continue
        x, y, f = HOME[n]; p = {}
        if act and n in act and act[n] >= 0: p |= SIGN[n](act[n])
        z = look(n) if callable(look) else look; p['look'] = gaze(x, y, f, *z) if z else (-.2, .1 * osc(t, .13, i * .3)); p['lid'] = max(blink(n, t), .05)
        if over and n in over: p |= over[n]
        up = -(abs(hop(n)) if hop else 0) - 9 * j * rnd(i, stroke(t)); put(b, n, x, y + LIFT[n] + up, f, h=12 + 13 * j + (abs(hop(n)) * .8 if hop else 0), a=.05 * j * (rnd(i, stroke(t) + 5) - .5) * 2 + .006 * osc(t, .21, i * .17), kx=1 + .010 * calm * osc(t, .33, i * .21), alone=True, **p)
def horse_with(v, b, t, x, y, pose=None, flip=1, k=K, h=14., a=0., swing=0., top=None, bite=0, hold=True, power=None):
    """The Horse, with the lantern of the year hanging from its mouth."""
    p = dict(pose or {}); put(b, 'horse', x, y, flip, k, h, a, 1, 300, **p)
    if not hold: return
    mx, my = horse_mouth(p); mx, my = rot(mx * k * flip, my * k, a); hang(v, top or b, t, x + mx, y + my, swing, k, h + 10, bite, power)
def hang(v, b, t, x, y, swing=0., k=K, h=24., bite=0, power=None):
    s = swing + .035 * osc(t, .55); I = flame(t) if power is None else power
    with b.figure(h, x, y, s, k, None, 170): lantern(b, bite, -s * 3 + .2 * osc(t, .7, .2))
    lx, ly = rot(0, LANTERN * k, s); v.lamp = (x + lx, y + ly, h + 8, I)
def crumbs(b, x, y, t, t0, n=9, seed=0, k=1., push=0.):
    """What falls when somebody bites into paper."""
    u = t - t0
    if not 0 <= u < 1.4: return
    for i in range(n):
        a = rnd(i, seed) * math.tau; s = 60 + 150 * rnd(i, seed + 1); X = x + (math.cos(a) * s + push) * u * k; Y = y + (math.sin(a) * s * .6 - 70) * u * k + 460 * u * u * k; q = (3 + 6 * rnd(i, seed + 2)) * k; w = abs(math.cos(u * (9 + 9 * rnd(i, seed + 3)) + a))
        with b.figure(18 + 26 * u, X, Y, u * 7 * (rnd(i, seed + 4) - .5) * 2, max(w, .15), 1, 20): b.part(poly([(-q, -q * .5), (q * .8, -q * .8), (q * .5, q * .9), (-q * .6, q * .6)]))
def eat(b, x, y, k, h, draw, r, n, a=0., side=1, seed=1):
    """A decoration of radius r after n bites from the right (side 1) or the left."""
    if n >= 3: return
    with b.figure(h, x, y, a, k, None, r * 2.2):
        draw(b)
        for i in range(n): b.cut(bites(side * (r * 1.02 - i * r * .62), r * (.10 - .28 * (i % 2)), r * .74, 0 if side < 0 else math.pi, 5, seed + i)); i == 1 and b.cut(circ(side * r * .86, 0, r * .62, r * 1.3))
def chew(t, f=3.2): return dict(jaw=-.15 * abs(math.sin(t * math.pi * f)), beard=.16 * math.sin(t * math.tau * f * .5))
def walk(ph, base=GOAT, stride=70, lift=20, gait='walk'): return [(x + dx, y + dy) for (x, y), (dx, dy) in zip(base['feet'], feet(ph, stride, lift, gait))]
HB = dict(feet=((66, 122), (92, 122), (-78, 122), (-46, 122)))
def gallop(ph, k=1.):
    """The Horse at full speed: two phases in which it gathers itself and stretches."""
    f = walk(ph, HB, 176 * k, 58 * k, 'gallop'); s = math.sin(math.tau * (ph + .08)); return dict(feet=f, y=-15 - 13 * math.sin(math.tau * (ph + .30)), tilt=.085 * s, neck=-.15 - .10 * s, head=.16 + .06 * s, tail=-.65 - .12 * s, mane=-.45 + .25 * s, look=(-.8, 0))

# ---------- 0:00 roll call ----------
def roll(v, t):
    P = [(.0, *pane(0)), (1.5, *pane(0))] + [(ROLL[n] , *pane(i)) for i, n in enumerate(RING[:7])][1:] + [(8.3, *pane(6)), (9.4, GX + 10, GY - 6), (12.1, GX + 4, GY - 6), (14., GX - 110, GY + 44)]
    i = max(k for k, q in enumerate(P) if q[0] <= t + 1e-6); a = P[i]; c = P[min(i + 1, len(P) - 1)]; u = min((t - a[0]) / max(c[0] - a[0], 1e-6), 1); u = lerp(u, u * u * (3 - 2 * u), .72); x, y = lerp(a[1], c[1], u), lerp(a[2], c[2], u); d = c[1] - a[1], c[2] - a[2]; m = math.sin(math.pi * u)
    w = keys(t, (0, 470), (1.6, 640), (7.4, 700), (9.4, 660), (14, 500)); v.cam(x, y - 4, w, .10 * m * (1 if d[0] > 0 else -1 if d[0] < 0 else 0) + .05, -.04 - .05 * m * (1 if d[1] > 0 else 0)); b = v.sheet(0); near = lambda n: abs(HOME[n][0] - x) < w * .8 and abs(HOME[n][1] - y) < w * .6
    act = {n: t - s for n, s in ROLL.items()}; ring(v, b, t, [n for n in RING if n != 'goat' and not near(n)], None, act, lambda n: 15 * max(math.sin(min(max(t - ROLL.get(n, 99), 0) * 7, math.pi)), 0))
    if near('horse'):
        u = t - ROLL['horse']; p = SIGN['horse'](max(u, 0)); z = ss(8.5, 9.0, t); p |= dict(neck=p['neck'] - .10 * z, look=(lerp(-.2, -1, z), .1 * z), lid=lerp(.05, -.25, z), ear=0); horse_with(v, b, t, HX, HY - 12 * max(math.sin(min(max(u, 0) * 7, math.pi)), 0), p, swing=.12 * math.sin((t - 7.5) * 6) * math.exp(-max(t - 7.5, 0) * .9) if t > 7.5 else 0, top=v.sheet(1))
    v.fade = ss(.55, 1.45, t)

# ---------- 0:14 the title, and who eats it ----------
TX, TY, TS, CS, CY = 0, -34, 80, 128, 122
def fat(q, w):
    """The same letter in heavier strokes, as scissors need them."""
    k = id(q), w
    if k not in _fat: r = skia.Path(); skia.Paint(Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeJoin=skia.Paint.kRound_Join).getFillPath(q, r); _fat[k] = join(q, r)
    return _fat[k]
_fat = {}
def title(v, b, t, a=None):
    """The Goat Is Late, until somebody eats 'Is L' and 晚. What is left also makes sense."""
    _, G, L = glyphs('The Goat Is Late', TS, 'Chango', 5); at = {0: 0, 1: 0, 2: 0, 4: .25, 5: .25, 6: .25, 7: .25, 9: .5, 10: .5, 12: .75, 13: .75, 14: .75, 15: .75}; gone = {9: TITLE_BITES[0], 10: TITLE_BITES[1], 12: TITLE_BITES[2]}
    for i, q in enumerate(G):
        if i not in at: continue
        u = t - TITLE - at[i]; r = q.getBounds()
        if u <= 0: continue
        cx = r.centerX(); n = 0
        if i in gone: n = 0 if t < gone[i] else 1 if t < gone[i] + .28 else 3
        if n == 3: continue
        s = min(back(0, .30, u, 2.4), 1.25)
        with b.figure(8 + 30 * (1 - min(u / .3, 1)), TX + cx, TY, 0, max(s, .02), 1, 220):
            p = skia.Path(); q.offset(-cx, 0, p); b.part(p); R = p.getBounds()
            if n == 1: b.cut(bites(R.right() * .5, R.top() + 15, 26, 2.2, 4, i), bites(R.left() * .4, R.bottom() - 8, 17, -1., 4, i + 3))
    _, G, L = glyphs('羊来晚了', CS, 'MaShanZheng', 30)
    for i, q in enumerate(G):
        q = fat(q, 5); u = t - TITLE - 1.0 - .125 * i; r = q.getBounds()
        if u <= 0: continue
        n = 0 if i != 2 or t < TITLE_BITES[3] else 1 if t < TITLE_BITES[4] else 3
        if n == 3: continue
        with b.figure(8 + 30 * (1 - min(u / .3, 1)), TX + r.centerX(), CY, 0, max(min(back(0, .30, u, 2.4), 1.25), .02), 1, 160):
            p = skia.Path(); q.offset(-r.centerX(), 0, p); b.part(p); n == 1 and b.cut(bites(-34, -72, 46, .4, 5, 2))
IS_X, WAN_X = 96, 62
def title_scene(v, t):
    w = keys(t, (14, 2140), (16.5, 2080), (19.3, 2060), (20.0, 1290), (22.8, 1240), (24.4, 1320), (26, 1420)); z = ss(19.3, 20.0, t); v.cam(lerp(0, 20, z), lerp(0, 14, z), w, .03 * math.sin((t - 14) * .35), -.02); b = v.sheet(0); f = ss(14.1, 14.7, t); g = (GX, GY)
    rat = {}
    if 20 < t < 26: rat = dict(rat=dict(look=(-.2, 1.) if t < 21.5 or 22.2 < t < 24.6 else (0, 0), lid=-.45 if t < 21.5 else blink('rat', t + 1.2) or (.05 if t < 24.6 else .5), head=.10 if t < 21.5 else 0))
    ring(v, b, t, look=lambda n: (lerp(HOME[n][0] - 200 * HOME[n][2], g[0], f), lerp(HOME[n][1], g[1], f)), over=rat); title(v, b, t)
    p = dict(neck=-.12 * f - .06 * osc(t, .4), look=(-1, .1), lid=-.2 * f + blink('horse', t), mane=.08 * osc(t, .5)); a = v.sheet(1); horse_with(v, b, t, HX, HY, p, swing=.05 * osc(t, .6), top=a)
    if 19.0 < t < 24.6:      # the culprit
        k = .76; gx = keys(t, (19., -830), (19.8, -62), (20.2, -52), (20.4, -6), (20.62, 0), (20.85, 88), (21.1, 92), (21.8, -106), (22.1, -96), (22.6, -78), (23.0, -100), (24.4, -960)); mv = 1 if t < 19.9 or t > 23.0 else 0; back_ = t > 23.0; down = keys(t, (21.3, 0), (21.8, 1), (22.7, 1), (23, 0)); bt = [x for x in TITLE_BITES if x <= t]; snap = hit(t, bt[-1], .10) if bt else 0; pre = max((ss(x - .16, x - .02, t) for x in TITLE_BITES if x > t), default=0) if t < 22.5 else 0
        pose = dict(neck=lerp(.30, -.12, down) - .08 * pre, head=lerp(-.26, .06, down), lid=.12, tail=.25 * osc(t, 2.4), ear=.2 * osc(t, 1.1)) | (chew(t) if 21.15 < t < 21.9 or t > 22.6 else dict(jaw=-.42 * pre * (1 - snap)))
        if mv: pose |= dict(feet=walk((t * (2.0)) % 1, stride=88, lift=26, gait='trot'), y=-5 * abs(math.sin(t * math.tau * 2)), neck=.05, head=0)
        put(a, 'goat', gx, 170 - 112 * k, 1 if back_ else -1, k, 26, eaten=eaten(t), **pose)
    for i, (x, y) in enumerate(((99, -60), (150, -56), (250, -60), (46, 50), (70, 80))): crumbs(v.sheet(2), x, y, t, TITLE_BITES[i], 8, i * 7, .9)
    panes(v, t)

# ---------- 0:26 the clock begins ----------
def shake(t, a=1.): d, _ = since(t); q = 7 * a * math.exp(-d / .14); return q * math.sin(d * 71), q * math.cos(d * 57)
def strike(v, t):
    b = v.sheet(0); a = v.sheet(1); panes(v, t); sx, sy = shake(t)
    if t < 27.9:
        x, y, f = HOME['monkey']; v.cam(x + 10 + sx, y - 6 + sy, keys(t, (26, 660), (27.9, 600)), .08, -.05); u = t - 26; e = max(1 - u / 1.1, 0)
        ring(v, b, t, ['dragon', 'snake', 'tiger', 'rabbit', 'ox', 'rat', 'pig', 'dog'], (GX, GY), over=dict(monkey=dict(mouth=1.2 * ss(0, .1, u) * (1 - ss(.5, .9, u)), look=(1, .2) if u > 1. else (0, 0), lid=0, head=-.12 * e, tail=3 * math.sin(u * 14) * e, arm=(-62 + 26 * e, 44 - 60 * e), far=(-74 + 14 * e, 20 - 50 * e)))); v.lamp = (HX - 130, HY - 10, 30, flame(t))
    elif t < 30:
        z = ss(28.2, 28.8, t) * (1 - ss(29.5, 29.9, t)); v.cam(-150, 338, 820, -.10, -.04); ring(v, b, t, [n for n in RING if n != 'monkey' and n != 'snake'], (GX, GY)); p = dict(neck=-.34 * z, head=.30 * z, look=(-1, .2) if t < 29.45 else (.2, 0), lid=-.3 * z + blink('horse', t), ear=0); horse_with(v, b, t, HX - 44 * z, HY, p, swing=.22 * z * math.sin((t - 28.2) * 7) * math.exp(-(t - 28.2) * .8) if t > 28.2 else 0, top=a)
    else:
        x, y, f = HOME['rooster']; u = t - 30; v.cam(x + 26 + sx, y - 2 + sy, keys(t, (30, 640), (32, 600), (34, 520)), -.07, -.04); crow = max(math.sin(min(max(u - .15, 0) * 3.2, math.pi)), 0); turn = ss(1.7, 2.0, u); sh = ss(2.45, 2.6, u)
        rp = dict(look=(1, .3) if turn > .5 else (-.2, 0), mouth=max(crow, sh * (.7 + .3 * math.sin(u * 40))), lid=-.6 * sh + (1 if 2.2 < u < 2.32 else 0), neck=-.18 * crow + .10 * sh, wing=-.5 * sh * abs(math.sin(u * 22)), tail=.10 * sh * math.sin(u * 30))
        ring(v, b, t, ['rooster', 'dragon', 'snake', 'tiger', 'rabbit', 'ox', 'rat', 'pig'], (GX, GY)); 
        if turn < .5: put(b, 'rooster', x, y + 8 - 8 * jolt(t), 1, K, 12, 0, 1 - turn * 1.9, **rp)
        else:      # its head turns round on its shoulders; the paper folds over
            put(b, 'rooster', x, y + 8, 1, K, 12, 0, max(1.9 * turn - .9, .05), **(rp | dict(head_flip=1)))
        for i in range(3): sh and crumbs(v.sheet(2), x + 118, y - 96 + 30 * i, t, 32.5 + .1 * i, 5, i, .7)
        v.lamp = (HX - 130, HY - 10, 30, flame(t))

# ---------- 0:34 everybody tries ----------
def no(t, t0): u = t - t0; return .55 * math.sin(u * 13) * math.exp(-u * 2.6) if u > 0 else 0.
LONG = [(-440, 296), (-392, 330), (-392, 404), (-330, 452), (-250, 420), (-232, 330), (-180, 262), (-90, 250), (-40, 330), (0, 430), (90, 462), (170, 410), (190, 300), (250, 236), (330, 280), (380, 420), (460, 470), (600, 440), (760, 420), (1100, 400)]
def standins(v, t):
    b = v.sheet(0); a = v.sheet(1); c = v.sheet(2); panes(v, t); sx, sy = shake(t, .5); z = ss(43.4, 45.6, t) * (1 - ss(46.6, 47.4, t)); v.cam(lerp(-176, -250, z) + sx, lerp(352, 345, z) + sy, lerp(860, 640, z), .05 * math.sin(t * .4), -.04); ring(v, b, t, [n for n in RING if n not in ('monkey', 'snake')], (GX, GY)); p = dict(look=(-1, 0), lid=blink('horse', t), neck=0., head=0.); sw = 0.; hx = HX; crowd = 0
    def offer(t0, t1): return ss(t0, t0 + .35, t) * (1 - ss(t1 - .3, t1, t))
    o = max(offer(34.9, 36.9), offer(39.4, 42.4), offer(44.4, 47.3)); p |= dict(neck=-.30 * o, head=.26 * o); hx -= 34 * o
    if t < 37.4:
        u = back(34.25, 34.6, t, 2.2) if t < 36.7 else 1 - ss(36.7, 36.95, t); proud = ss(34.6, 34.9, t) * (1 - ss(36.1, 36.4, t))
        if t > 34.25 and u > .02: put(a, 'ox', GX + 8, GY + 2, 1, .90, 22, 0, max(u, .03), look=(.9, -.1) if t > 34.9 else (0, 0), lid=.05 + .5 * ss(36.2, 36.5, t), head=-.10 * proud + .16 * ss(36.2, 36.5, t), tail=.3 * osc(t, 1.4))
        sw = no(t, 35.7); p['lid'] = max(p['lid'], .45 * ss(36.0, 36.3, t))
    elif t < 43.2:      # horns, a beard, and no end
        g = ss(37.5, 39.0, t); out = ss(42.4, 43.1, t); n = 230; P = [(x, y + 5 * math.sin(t * 2.4 + i * .9)) for i, (x, y) in enumerate(LONG)]; X, _ = curve(P, 60); dx = (1 - g) * 900
        s = lerp(0, 1, ss(37.5, 41.6, t)); Q = [(-440 + (1 - g) * 1500 + out * 1900, 296 - 30 * math.sin(g * math.pi))] + [(x + (1 - ss(.0 + i * .035, .30 + i * .035, s)) * (1300 - x) + out * 1900, y) for i, (x, y) in enumerate(P[1:], 1)]
        with a.figure(34, 0, 0, 0, 1, None, 2600): dragon(a, P=Q, n=n, w=(30, 40, 46, 48, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 48, 46, 44, 40, 30, 20), feet_at=((22, -1), (60, -1), (105, -1), (150, -1), (30, -1), (112, -1)), look=(1, .1) if 39.6 < t < 42 else (0, 0), lid=.3 * ss(39.4, 39.6, t), head=.10 * osc(t, .8) - .12 * ss(39.4, 39.8, t), jaw=-.2 * abs(math.sin(t * 5)) * ss(39.6, 39.8, t) * (1 - ss(41, 41.2, t)), beard=1.6 * math.sin(t * 6))
        sw = no(t, 41.3); crowd = ss(39.5, 41.4, t) * (1 - out); hx += 16 * crowd; p |= dict(lid=max(p['lid'], .35 * crowd), look=(-.6, -.8) if crowd > .4 else p['look']); p['neck'] -= .12 * crowd
    else:
        u = back(43.4, 43.75, t, 2.4) if t < 49.2 else 1 - ss(49.2, 49.45, t); fall = max(t - 46.3, 0); fy = 0 if fall <= 0 else min(520 * max(fall - .35, 0) ** 2, 62); off = ss(47.5, 47.52, t); lean = ss(44.6, 45.4, t) * (1 - ss(46.5, 46.9, t)); ba = .10 * osc(t, 1.1) if fall <= 0 else -.5 * math.sin(min(fall * 7, 3)) * math.exp(-fall)
        if t > 43.4 and u > .02: put(a, 'pig', GX + 6, GY + 14 - 7 * jolt(t), 1, .90, 22, 0, max(u, .03), look=(1, 0) if 44.6 < t < 46.5 or t > 47.8 else (-.4, .8 * ss(46.6, 46.8, t)), lid=-.3 * ss(46.6, 46.8, t) * (1 - ss(48, 48.3, t)) + .5 * lean * (t < 46.2), beard=1. if t < 47.1 else 0, beard_a=ba, beard_y=fy, horns=1. - off, head=-.10 * lean + .10 * ss(48., 48.4, t), ear=.2 * osc(t, 1.7), tail=0)
        sw = .10 * lean * math.sin(t * 3) + (no(t, 46.9) if t > 46.9 else 0); p |= dict(lid=max(p['lid'], ss(47.9, 48.0, t) * (1 - ss(48.7, 48.8, t)) * .95), neck=p['neck'] - .10 * lean); crumbs(c, GX - 92, GY + 96, t, 46.95, 8, 4, .8); crumbs(c, GX - 70, GY - 90, t, 47.5, 10, 6, .8)
        if t > 48.8: r = ss(48.8, 49.3, t); e = max(t - 49.45, 0); hx -= 2600 * e * e; p |= dict(look=(-1, 0), lid=.3, neck=.10 * r * (1 - ss(49.4, 49.5, t)), brow=.8, tail=-.4 * r); p |= dict(feet=[(66 + 18 * r, 122), (92 + 18 * r, 122), (-78 + 30 * r, 122 - 50 * abs(math.sin(t * 9)) * r), (-46, 122)]) if t < 49.45 else gallop((t * 2.6) % 1)
    horse_with(v, b if t < 49.45 else a, t, hx, HY, p, swing=sw, top=c, h=14 + 18 * ss(49.4, 49.5, t))

# ---------- the other windows ----------
WX = lambda n: -STEP * n
def decor(b, n, t):
    """What hangs there, or what is left of it."""
    X = WX(n)
    if n == 1: carp(b, X - 20, -40, 1.45, .10 * osc(t, .4), True); lotus(b, X + 655, -90, 1.5); lotus(b, X - 660, -90, 1.5); [cloud(b, X + s * 640, 470, .55, s) for s in (-1, 1)]; [flower(b, X + s * 640, 320, 52, s) for s in (-1, 1)]; [flower(b, X + u, -480, 34, 1) for u in (-600, -200, 200, 600)]
    if n == 2: sprig(b, X - 380, 160, 2.1, -.10); bird(b, X - 60, -96, 1.35, 1, True); bird(b, X + 420, -210, 1.2, -1); sprig(b, X + 700, -20, 1.6, math.pi - .4, 2); cloud(b, X - 620, -300, 1.3); cloud(b, X + 560, 330, 1.4, -1); flower(b, X - 760, 210, 70, 2); flower(b, X + 90, 380, 62, 3)
    if n == 3: [flower(b, X + u, s * 460, 40, i) for i, u in enumerate((-620, -375, -125, 125, 375, 620)) for s in (-1, 1)]; [cloud(b, X + s * 850, u, .55, s) for s in (-1, 1) for u in (-285, -95, 95, 285)]; cloud(b, X + 560, -250, 1.5, -1); cloud(b, X - 560, -260, 1.5); cloud(b, X - 60, -300, 1.2)
def flower(b, x, y, r, seed=0): b.part(join(*[circ(x + r * .62 * math.cos(q * math.tau / 6 + seed), y + r * .62 * math.sin(q * math.tau / 6 + seed), r * .48) for q in range(6)])); b.cut(blossom(x, y, r * .88, 6, seed, .22), *[moon(x + r * .82 * math.cos(q * math.tau / 6 + seed), y + r * .82 * math.sin(q * math.tau / 6 + seed), r * .16, q * math.tau / 6 + seed, .5) for q in range(6)]); b.part(circ(x, y, r * .10))
GROUND = 368; FK = 1.08      # the Goat's table: the big pane of the third window, and its size there
FOOD = dict(butterfly=(-6560, 118, 78, (66., 66.7, 67.3)), fish=(-6800, 128, 86, (70.2, 70.7, 71.2)), firework=(-7010, 96, 84, (74., 74.5, 75.)), fu=(-7150, 118, 92, (81., 82.6, 83.2)))
DRAW = dict(butterfly=lambda b, r, t: (b.part(butterfly(0, 0, r, 1 + .05 * osc(t, .8), -.12)), b.cut(*[circ(s * r * .62, -r * .42, r * .13) for s in (-1, 1)], *[moon(s * r * .52, r * .42, r * .15, 0 if s > 0 else math.pi) for s in (-1, 1)], *[drop(s * r * .20, -r * .16, r * .42, r * .13, -.75 if s > 0 else math.pi + .75) for s in (-1, 1)])), fish=lambda b, r, t: (b.part(fish(0, 0, r, .08 * osc(t, .7), .06)), b.cut(*fish_cuts(0, 0, r, .06))), firework=lambda b, r, t: b.part(spark(0, 0, r, .1 + .05 * osc(t, .5))), fu=lambda b, r, t: (b.part(fu_sheet(0, 0, r)), b.cut(fu_glyph(0, 0, r * .60)), b.slit(fu_sheet(0, 0, r * .86), w=3.2)))
def food(b, t, seed=0):
    for i, (k, (x, y, r, bt)) in enumerate(FOOD.items()): n = sum(q <= t for q in bt); eat(b, x, y, 1, 12, lambda b: DRAW[k](b, r, t), r, n, 0, 1, 3 * i)
def at_table(t):
    """Where the Goat stands, so that the next thing is in front of its mouth."""
    S = {k: x + r + 206 for k, (x, _, r, _) in FOOD.items()}; return keys(t, (64, S['butterfly'] + 10), (65.9, S['butterfly']), (66.8, S['butterfly'] - 46), (67.5, S['butterfly'] - 70), (68.9, S['butterfly'] - 70), (70.0, S['fish']), (70.7, S['fish'] - 50), (71.3, S['fish'] - 80), (72.6, S['fish'] - 80), (73.8, S['firework']), (74.5, S['firework'] - 46), (75.1, S['firework'] - 74), (78.6, S['firework'] - 74), (80.4, S['fu'] - 26), (80.9, S['fu'] - 40), (90, S['fu'] - 40))
def gulp(t): return {k: min(back(EATEN[k], EATEN[k] + .28, t, 3.2), 1.3) if EATEN[k] <= t else 0 for k in EATEN}
def table_pose(t):
    p = dict(lid=.18, tail=.12 * osc(t, .9), ear=.12 * osc(t, .7, .3)); mv = max(ss(a, a + .15, t) * (1 - ss(b_ - .15, b_, t)) for a, b_ in ((68.9, 70.), (72.6, 73.8), (78.6, 80.4))); bt = [q for f in FOOD.values() for q in f[3]]; pre = max(ss(q - .20, q - .03, t) * (t < q) for q in bt); post = max((hit(t, q, .12) for q in bt if q <= t), default=0); mouthful = any(f[3][0] <= t < EATEN[k] for k, f in FOOD.items())
    p |= dict(neck=-.10 - .16 * pre, head=.10 - .16 * pre, jaw=-.48 * pre * (1 - post));
    if mouthful and pre < .05: p |= chew(t)
    if mv > .01: p |= dict(feet=walk((t * 1.5) % 1, stride=84 * mv, lift=22 * mv), neck=-.02, head=.04)
    for k in ('butterfly', 'fish', 'firework'):
        u = t - EATEN[k]
        if 0 < u < 1.3: s = ss(.15, .4, u) * (1 - ss(1.0, 1.3, u)); p |= dict(neck=.50 * s, head=-.10 * s, look=(1, .6), lid=lerp(.18, -.35, s if u < .7 else 0), tail=.55 * math.sin(u * 26) * s, ear=-.35 * s)
        if 0 < u < .4: p['y'] = -14 * math.sin(u / .4 * math.pi)
    return p
def eater(v, t):
    b = v.sheet(0); a = v.sheet(1); X = WX(3); gx = at_table(t); gy = GROUND - 112 * FK; f = ss(67.15, 67.45, t) * (1 - ss(68.7, 69.2, t)); wide = lerp(keys(t, (64, 1000), (66, 900), (70, 940), (76, 960), (80, 1100)), 470, f)
    v.cam(lerp(gx - 130, gx - 10, f), lerp(120, gy - 6, f), wide, lerp(.09 * math.sin(t * .3), .10, f), -.04); decor(b, 3, t); food(b, t); p = table_pose(t)
    if 76.95 < t < 78.6: s = ss(77, 77.15, t) * (1 - ss(78.2, 78.5, t)); p |= dict(look=(0, -1), lid=-.3 * s, neck=.12 * s, head=.05, jaw=0, ear=-.5 * s) if t < 77.9 else chew(t)
    hic = max(math.sin(min(max(t - 75.95, 0) * 9, math.pi)), 0) + max(math.sin(min(max(t - 76.4, 0) * 9, math.pi)), 0); p['y'] = p.get('y', 0) - 16 * hic
    put(a, 'goat', gx, gy, 1, FK, 26, eaten=gulp(t), **p)
    for i, (k, (x, y, r, bt)) in enumerate(FOOD.items()): [crumbs(v.sheet(2), x + r * (.7 - .5 * j), y, t, q, 9, i * 9 + j) for j, q in enumerate(bt)]
    mx, my = goat_mouth(p)
    for q in (76.0, 76.45):      # hiccups, after a firework
        u = t - q
        if 0 < u < .7:
            for j in range(9): an = math.pi + (j - 4) * .22; d = 40 + 330 * u * (1 - .4 * u) * (.7 + .5 * rnd(j, 3)); w = 9 * (1 - u / .7); a.part(drop(gx + mx * FK + d * math.cos(an), gy + my * FK + d * math.sin(an) + 90 * u * u, 26 * (1 - u), w, an))
    outside_glow(v, t); 
def outside_glow(v, t):
    """Away from the calendar the strokes are seen as light that comes and goes."""
    d, n = since(t); v.room = 1 + .9 * math.exp(-d / .35) * (n > 0)

# ---------- 0:50 the search ----------
RUN = [(50., -1150.), (55.5, -4350.), (57.5, -4350.), (62.1, -7600.), (64., -8900.)]
def runx(t):
    for (a, x), (b_, y) in zip(RUN, RUN[1:]):
        if t <= b_: return lerp(x, y, (t - a) / (b_ - a))
    return RUN[-1][1]
def runner(v, b, top, t, x, flip=1, load=False, pace=2.35):
    ph = (t * pace) % 1; p = gallop(ph); j = 30 * math.sin(math.tau * (t * .5)); y = 205 + j * .5; s = .30 * flip + .16 * math.sin(math.tau * ph + 1.); horse_with(v, b, t, x, y, p, flip, 1.02, 42, 0, swing=s, top=top)
    if load:      # the Goat lies across its back and flies like a flag
        rider(top, t, x, y, p, ph, flip, 1., load == 2)
PERCH = ((30, 112), (48, 112), (-34, 112), (-16, 112))
def rider(top, t, x, y, p, ph, flip, r=1., chewing=False):
    """A goat stands on anything: here on the back of a horse at full gallop."""
    f = math.sin(math.tau * ph + .6) * r; put(top, 'goat', x - 6 * flip, y - 131 + p['y'] * 1.02 - 9 * max(f, 0), -flip, .80, 66, -flip * .05 * f, 1, 300, eaten=gulp(t), **dict(feet=PERCH, beard=(.8 + .5 * f) * r, ear=(-.5 - .3 * f) * r, tail=.5 * f, lid=.32 + blink('goat', t), neck=.06 * f, head=.05 * f, look=(-.2, 0)) | (chew(t) | dict(beard=.8 + .5 * f) if chewing else {}))
def insert(v, t, w=2080, hopf=1.6):
    """Back at the calendar, everybody waits."""
    b = v.sheet(0); panes(v, t); sx, sy = shake(t); v.cam(sx, sy, w, 0, -.02); ring(v, b, t, look=lambda n: (-1500, 100), hop=lambda n: 16 * abs(math.sin(math.pi * (t * hopf + RING.index(n) * .31)))); title(v, b, t)
def gallop_scene(v, t):
    if 55.5 <= t < 57.5: insert(v, t); return
    b, a, c = v.sheet(0), v.sheet(1), v.sheet(2); x = runx(t); lead = -170; cx = x + lead; w = 1240
    if t >= 57.5: S = at_table(64) - 40; q = ss(61.2, 62.0, t); cx = max(cx, S) if t > 61 else cx; w = lerp(1240, 1000, ss(61.6, 64, t)); cx = lerp(cx, at_table(64) - 130, ss(61.8, 64, t))
    v.cam(cx, 70, w, -.10 if t < 55.5 else -.10 * (1 - ss(61, 62.5, t)), -.05); v.aper = .012
    for n in (1, 2, 3):
        if abs(WX(n) - cx) < 960 + w * .62: decor(b, n, t)
    if cx > -1500: panes(v, t); ring(v, b, t, [n for n in RING if n not in ('monkey', 'rooster', 'dog')], (x, 100))
    if cx < -5300:
        food(b, t); gx = at_table(64); p = dict(lid=.18 if t > 62.9 else -.15, look=(1, 0) if t < 61.9 else (-1, 0) if t < 62.9 else (-.2, 0), neck=-.10, head=.10, jaw=-.34) if t < 63.2 else dict(neck=-.1, head=.1) | chew(t); put(a, 'goat', gx, GROUND - 112 * FK, 1, FK, 14, eaten=gulp(t), **p)
        t > 63.2 and crumbs(c, gx - 190, 100, t, 63.25, 5, 3, .6)
    if x > cx - w: runner(v, c, c, t, x)
    outside_glow(v, t)

# ---------- 1:20 caught ----------
def found(v, t):
    b, a, c = v.sheet(0), v.sheet(1), v.sheet(2); gx = at_table(90); gy = GROUND - 112 * FK; hx = keys(t, (80.4, -8500), (81.15, -7420), (81.4, -7470)); hy = GROUND - 122 * 1.02 - 14; z = ss(81.6, 82.4, t) * (1 - ss(83.9, 84.4, t)); q = ss(84.2, 84.7, t) * (1 - ss(85.7, 86.0, t))
    v.cam(lerp(lerp(-7120, -7110, z), gx - 6, q), lerp(lerp(80, 104, z), gy - 4, q), lerp(lerp(1240, 760, z), 520, q), .06 * math.sin((t - 80) * .5), -.04); decor(b, 3, t); outside_glow(v, t); j = jolt(t)
    p = table_pose(t) if t < 81.0 else dict(neck=-.10, head=.10, tail=0)
    if 81.0 <= t < 83.5: s = ss(82.5, 83.35, t); p |= dict(jaw=-.20 + .10 * s, look=(-1, -.1), lid=-.35, ear=-.3 + .3 * s, brow=-.6)
    if 83.5 <= t < 86: u = t - 83.5; p |= dict(look=(-.8, 0) if u < 1.3 else (.9, .5), lid=lerp(-.3, .3, ss(.5, .9, u)), y=-12 * math.sin(min(u / .35, 1) * math.pi), tail=.4 * math.sin(u * 20) * math.exp(-u), jaw=-.10 * abs(math.sin(u * 18)) * (u < .6))
    if 86 <= t < 87.4: p |= dict(look=(0, -1), lid=-.4, ear=-.5, jaw=0)
    x, y, r, bt = FOOD['fu']
    if t < 81.0: eat(b, x, y, 1, 12, lambda b: DRAW['fu'](b, r, t), r, sum(m <= t for m in bt))
    elif t < 83.45:      # the last piece hangs out of its mouth, and then it doesn't
        s = ss(82.5, 83.4, t); mx, my = goat_mouth(p); X = gx + mx * FK - 40 + 104 * s; Y = gy + my * FK + 14
        c.c.save(); c.c.clipRect(skia.Rect.MakeLTRB(-9000, -900, gx + mx * FK + 10, 900)); eat(c, X, Y, .74 - .10 * s, 34, lambda b: DRAW['fu'](b, r, t), r, 1, .10 + .06 * math.sin(t * 26) * (0 < s < 1), 1, 5); c.c.restore()
    for i, m in enumerate(bt[:1]): crumbs(c, x + 40, y, t, m, 8, i)
    ph = (t * 2.35) % 1; run = t < 81.1
    if t < 87.3:
        hp = gallop(ph) if run else dict(HB) | dict(neck=lerp(-.12, .06, ss(81.2, 81.6, t)), look=(-1, 0) if t < 84.2 else (-1, .6) if t < 85.8 else (0, -.8), lid=(-.35 if t > 84.2 else .05) + blink('horse', t), head=.10 if t > 84.4 else 0, tilt=.10 * hit(t, 81.15, .2), mane=.3 * math.sin(t * 9) * hit(t, 81.15, .5), y=-10 * j)
        if t > 86.5: s = ss(86.5, 86.9, t); hp |= dict(neck=-.42 * s, head=.2 * s, look=(-1, .3), brow=.6)
        X = hx + 150 * ss(86.5, 87.1, t); put(a, 'goat', gx, gy - 10 * j, 1, FK, 26 + 12 * j, eaten=gulp(t), **p); horse_with(v, a, t, X, hy, hp, -1, 1.02, 30, 0, swing=(-.35 * math.sin((t - 81.15) * 7) * math.exp(-(t - 81.15) * 1.1) if t > 81.15 else -.3), top=c)
    elif t < 88.5:      # up it goes
        u = (t - 87.3) / 1.2; X = lerp(hx + 150, -7090, ss(0, 1, u)); hp = dict(HB) | dict(neck=lerp(-.42, .16, ss(0, .4, u)), look=(-.3, -1), lid=0, tilt=-.05 * math.sin(u * math.pi)); gX = lerp(gx, X + 6, u); gY = lerp(gy, hy - 131, u) - 330 * math.sin(u * math.pi) ** .9 * (1 - .25 * u); put(c, 'goat', gX, gY, 1, lerp(FK, .80, u), 60, -math.tau * ss(0, 1, u), 1, 330, eaten=gulp(t), lid=-.5, look=(0, 0), ear=-.6, beard=1.2 * math.sin(u * 9), feet=[(110, 90), (130, 70), (-90, 96), (-60, 104)] if u < .8 else PERCH, neck=.1); horse_with(v, a, t, X, hy + 10 * hit(t, 88.42, .1), hp, -1, 1.02, 30, 0, swing=-.3 * math.sin(u * 6), top=c)
    else: e = t - 88.5; r_ = ss(0, .35, e); X = -7090 + 1500 * max(e - .3, 0) ** 1.6; runner_at(v, a, c, t, X, hy, r_)
def runner_at(v, a, c, t, X, hy, r):
    ph = (t * 2.5) % 1; p = {k: (lerp(HB.get(k, HORSE[k]), q, r) if isinstance(q, float) else q) for k, q in gallop(ph, r).items()}; horse_with(v, a, t, X, hy, p, -1, 1.02, 34, 0, swing=-.3 * r, top=c); rider(c, t, X, hy, p, ph, -1, r, r < .5)

# ---------- 1:30 home ----------
HOMEWARD = [(90., -5900.), (93., -3650.), (94.5, -3300.), (97., -1500.)]
def home(v, t):
    if 93. <= t < 94.5: insert(v, t, 1990, 2.0); return
    b, a, c = v.sheet(0), v.sheet(1), v.sheet(2)
    if t < 97:
        i = 0 if t < 93 else 2; (t0, x0), (t1, x1) = HOMEWARD[i:i + 2]; x = lerp(x0, x1, (t - t0) / (t1 - t0)); cx = x + 150; v.cam(cx, 60, 1240, .11, -.05)
        for n in (1, 2, 3):
            if abs(WX(n) - cx) < 960 + 780: decor(b, n, t)
        if cx > -1800: panes(v, t); ring(v, b, t, [n for n in RING if n not in ('monkey', 'rooster', 'dog')], (x, 100))
        runner(v, a, c, t, x, -1, 2 if t > 94.5 else 1, 2.5); outside_glow(v, t); return
    panes(v, t); u = (t - 97) / 1.5; sx, sy = shake(t); z = ss(98.2, 99.4, t); v.cam(lerp(-560, -230, z) + sx, lerp(250, 340, z) + sy, lerp(1240, 900, z), .06 * (1 - z), -.04); ring(v, b, t, [n for n in RING if n in ('tiger', 'rabbit', 'dragon', 'ox')], (lerp(-1500, 0, min(u, 1)), 300), hop=lambda n: 14 * abs(math.sin(math.pi * (t * 2 + RING.index(n) * .31))) * (1 - z))
    title(v, b, t); land = 98.5
    if t < land:      # one leap over the Monkey, and both let go
        X = lerp(-1500, HX, u); Y = lerp(300, HY, u) - 70 * math.sin(math.pi * min(u, 1)); f = gallop(.62); horse_with(v, a, t, X, Y, f, -1, .96, 60, .10 * math.cos(u * math.pi), swing=-.4 * math.cos(u * math.pi), top=c); g = max((t - 97.8) / .7, 0)
        gX = lerp(X, GX, ss(0, 1, g)) if g else X; gY = lerp(Y - 140, GY, g) - 60 * math.sin(math.pi * min(g, 1)); put(c, 'goat', gX, gY, 1, lerp(.80, GK, g), 64, math.tau * ss(0, 1, g) if g else -.05, 1, 320, eaten=gulp(t), feet=PERCH if g < .1 else [(112, 84), (130, 70), (-58, 92), (-30, 96)], lid=-.3 if g else .3, look=(0, 0), ear=-.5, beard=.8)
    else:
        e = t - land; w = math.exp(-e / .22) * math.cos(e * 20); fx = ss(98.75, 99.0, t); put(a, 'goat', GX + 14, GY - 4 + 16 * w * .5, 1, GK, 26, .13 + .10 * w, 1, eaten=gulp(t), lid=.1, look=(-.2, 0), tail=.4 * w, ear=.4 * w)
        horse_with(v, b, t, HX, HY + 10 * w, dict(neck=.10 * w, look=(-1, 0), lid=blink('horse', t), mane=.5 * w), swing=.35 * w, top=c, h=16) if fx > .5 else put(a, 'horse', HX, HY + 8 * w, -1 if fx < .5 else 1, K, 20, 0, max(abs(1 - 2 * fx), .04), 300)

# ---------- 1:40 the hand-over ----------
def hand(v, t):
    b, a, c = v.sheet(0), v.sheet(1), v.sheet(2); panes(v, t); g = dict(eaten=gulp(t), lid=.15 + blink('goat', t + .4), look=(-.2, 0)); fit = ss(101.0, 101.5, t); wig = .06 * math.sin((t - 100.2) * 14) * (1 - fit) * ss(100.2, 100.4, t); ga = .13 * (1 - fit) + wig; gx = lerp(GX + 14, GX, fit); hp = dict(look=(-1, .1), lid=blink('horse', t), neck=0.); sw = 0.
    hush = ss(111.8, 113.0, t); v.room = 1 - .50 * hush; v.bgGain = .42 * (1 - .35 * hush); v.lit = [q * (1 - .72 * hush) for q in v.lit]
    if 102.5 <= t < 105.0: v.cam(0, 0, keys(t, (102.5, 2060), (105, 1960)), 0, -.02); ring(v, b, t, look=(GX, GY)); title(v, b, t); g |= dict(look=(0, 0) if t < 104 else (-1, -.6), lid=.2 if t < 103.4 else blink('goat', t))
    elif 105.0 <= t < 107.0:      # one of them knows that pattern
        x, y, f = HOME['rooster']; u = t - 105; z = ss(1.05, 1.35, u); v.cam(lerp(x + 40, GX + 10, z), lerp(y, GY - 10, z), lerp(560, 430, z), -.05, -.04); stare = 1 if u > .75 else 0; ring(v, b, t, [n for n in RING if n not in ('rooster', 'monkey', 'pig', 'dog')], (GX, GY), over=dict(rooster=dict(head_flip=1 if u < .8 else 0, look=(1, .2) if u < .8 else (.9, .8), lid=0 if u < .8 else -.5, neck=.0, wing=-.25 * stare * abs(math.sin(u * 20)), mouth=.7 * stare * (u < 1.3)))); title(v, b, t); g |= dict(look=(-.9, -.8) if u > 1.45 else (0, 0), lid=-.2 if u > 1.45 else .2, tail=.3 * osc(t, 3) * z)
    else:
        near = ss(107, 111.5, t); v.cam(lerp(-200, -340, near), lerp(345, 336, near), lerp(860, 690, near) if t >= 105 else lerp(900, 850, ss(100, 102.5, t)), lerp(0, -.08, near), -.04); ring(v, b, t, [n for n in RING if n not in ('monkey', 'snake', 'rooster')], (GX, GY) if t < 113 else (HX, HY)); title(v, b, t)
    if t < 107: horse_with(v, b, t, HX, HY, hp | (dict(look=(-1, .3), lid=-.2) if 101.5 < t else {}), swing=sw, top=c, h=16); put(a, 'goat', gx, GY, 1, GK, lerp(26, 13, fit), ga, 1, **g); return
    # at last: the string goes from one mouth to the other
    look_l = ss(107.3, 107.6, t) * (1 - ss(108.0, 108.2, t)); ext = ss(108.4, 109.4, t) * (1 - ss(110.8, 111.5, t)); fear = ss(109.5, 109.8, t) * (1 - ss(110.6, 111.0, t)); has = t >= 110.7; hx = HX - 42 * ext
    hp |= dict(neck=-.30 * ext + .16 * look_l, head=.24 * ext + .1 * look_l, look=(-1, 1) if look_l > .4 else (-1, 0), lid=-.45 * fear if fear > .05 else hp['lid'], brow=-.5 if fear > .05 else None, ear=0); turn = ss(107.9, 108.5, t); sniff = .06 * math.sin((t - 109.2) * 22) * ss(109.1, 109.3, t) * (1 - ss(109.6, 109.8, t)); op = ss(109.8, 110.3, t) * (1 - ss(110.55, 110.7, t))
    # the Goat turns round to face the Horse and turns back with the lantern
    fl = 1 - 2 * ss(107.9, 108.3, t) + 2 * ss(111.0, 111.4, t); f = -1 if fl < 0 else 1; kx = max(abs(fl), .04); g |= dict(neck=-.12 * ext + sniff + .05 * op, head=.14 * ext, jaw=-.55 * op, look=(-.8, .5) if turn > .5 and not has else (-.3, .2), ear=.2 * osc(t, 1.2) + .3 * sniff, lid=.12); put(a, 'goat', GX, GY, f, GK, 14, 0, kx, **g)
    horse_with(v, b, t, hx, HY, hp, swing=sw, top=c, h=16, hold=not has)
    if has: gp = {k: q for k, q in g.items() if k != 'eaten'}; mx, my = goat_mouth(gp); hang(v, c, t, GX + mx * GK * f * kx + 4, GY + my * GK + 4, .25 * math.sin((t - 110.7) * 6) * math.exp(-(t - 110.7) * 1.2), .80, 30)
    if t > 112.3: v.lampC = tuple(lerp(p, q, ss(112.3, 113, t)) for p, q in zip((1., .52, .17), (.9, .2, .04)))

# ---------- 1:54 light ----------
OUT = 116.5      # the camera is through the glass
FIN = dict(goat=(10, 190, 1.45), ox=(-445, -100, .70), rat=(-205, -168, .50), pig=(300, -168, .56), dog=(478, -104, .64), rooster=(600, 62, .80), monkey=(690, 292, .80), horse=(440, 330, .84), tiger=(-660, 6, .72), rabbit=(-700, 206, .76), dragon=(-590, 400, .72), snake=(-335, 372, .58))
ENTER = dict(horse=122.5, monkey=123., rooster=123.5, dog=124., pig=124.5, rat=125., ox=125.5, tiger=126., rabbit=126.5, dragon=127., snake=127.5); PLUME = (126.0, 128.0)
GOLD = [(-24, 31, 78), (18, 36, 82), (-6, 41, 80), (30, 30, 78), (-34, 36, 84), (6, 33, 76), (-16, 38, 80), (24, 40, 82), (-2, 30, 78), (36, 38, 84)]; HUE = [(1.7, .62, .16), (1.5, .16, .12), (.35, 1.0, .75), (1.6, 1.1, .5), (.55, .55, 1.5)]
FIRE = [128., 129., 130., 131., 132., 133., 133.5, 134., 134.5, 135.]
def light_scene(v, t):
    if t >= OUT: hill_view(v, t); return
    u = t - 114; b, a, c = v.sheet(0), v.sheet(1), v.sheet(2); panes(v, t); v.flare = ss(0, .05, u) * (.44 + 1.0 * math.exp(-u / .25)); z = ss(.45, 2.5, u) ** 1.7; X, Y = GX - 58 * GK, GY - 18 * GK; m = min(z * 2.6, 1); sx, sy = (q * (1 - m) for q in shake(t, 1.6)); w = 690 * (.034 ** z); cx, cy = lerp(-340, X, m) + sx, lerp(336, Y, m) + sy; v.cam(cx, cy, w, -.08 * (1 - m), -.04 * (1 - m)); v.expo = 1.05
    ring(v, b, t, [n for n in RING if n not in ('monkey', 'snake', 'rooster')], (GX, GY), hop=lambda n: 10 * math.exp(-u * 2)); put(b, 'horse', HX, HY - 8 * jolt(t), 1, K, 16, 0, 1, 300, look=(-1, 0), lid=-.5, mane=-.5 * math.exp(-u)); g = dict(neck=.10 * ss(0, .2, u), head=-.05, lid=lerp(-.4, .3, ss(.4, .9, u)), ear=-.4 * math.exp(-u * 2)); put(a, 'goat', GX, GY, 1, GK, 14, 0, 1, eaten=gulp(t), **g); mx, my = goat_mouth(g); hang(v, c, t, GX + mx * GK + 4, GY + my * GK + 4, .3 * math.sin(u * 9) * math.exp(-u * 1.4), .80, 30, 0, 2.6 * ss(0, .06, u) * (1 + 1.5 * math.exp(-u / .2))); v.lampC = (1., .58, .22); st = v.st
    D = 2050 * w / 1920; q = D / (D - 15.5)
    if u > .08: v.over = lambda im, t_: portal(st, im, t_, (X - cx) / w * q, (Y - cy) / w * q, GK / w * q, ss(.08, .45, u))
def portal(st, im, t, x, y, k, a):
    """The holes are windows of their own: through them one sees the night, and the camera goes out by the butterfly."""
    import cv2, numpy as np
    h, w = im.shape[:2]; o = st.draw(hill_view, t, -2); m = np.zeros((h, w, 4), 'u1'); sf = skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(w, h, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType), m); c = sf.getCanvas(); c.translate(w * (.5 + x), h * .5 + w * y); c.scale(w * k, w * k); c.translate(58, 18); P = skia.Paint(AntiAlias=True, Color=0xffffffff); [c.drawPath(q(), P) for q in HOLES.values()]; sf.flushAndSubmit()
    q = m[..., 3].astype('f4') / 255; rim = np.clip(cv2.GaussianBlur(q, (0, 0), 9 * h / 1080) - .15, 0, 1) * (1 - q) + q * (1 - cv2.GaussianBlur(q, (0, 0), 14 * h / 1080)) * .9; q = q[..., None] * a; r = im.astype('f4') * (1 - q) + o.astype('f4') * q; return np.uint8(np.clip(r + rim[..., None] * np.array([255, 178, 84], 'f4') * .75 * a, 0, 255))
def hill_view(v, t):
    u = max(t - OUT, 0); eye = keys(t, (OUT, (0., 2.1, .3)), (121., (.1, 2.7, -.6)), (128., (-1.7, 5.6, -6.6)), (132.5, (1.3, 7.6, -9.2)), (137.5, (2.0, 7.6, -9.4))); L = keys(t, (OUT, (-1.2, -1.0, 20.)), (120.5, (-.2, .8, 20.)), (128., (0., .4, 18.)), (132.5, (0., .1, 17.5)), (136.5, (0., 7.4, 40.))); v.eye(eye, L, keys(t, (OUT, 56), (121, 64), (128, 72), (132.5, 74), (137, 76)))
    beat = lambda n, s=0.: abs(math.sin(math.pi * (t * 2 + s))) * ss(127.8, 128.8, t)
    b = v.beam(keys(t, (121., 1344), (122.4, 1920))); g = Backing(v.glowing(), (1., .47, .085)); x, y, k = FIN['goat']; grown = ss(119.6, 122.2, t); v.glow = 1.12 * (1 + 1.4 * math.exp(-u / .5)) * (1 + .03 * osc(t, 2.3)); v.proj = 1.2; v.through = tuple(q * grown for q in (.74, .006, .002)); gp = dict(eaten=(), neck=.06 * osc(t, .5), head=-.06 * osc(t, .5), lid=.2, ear=.2 * osc(t, 1.), tail=.35 * osc(t, 2.), y=-10 * beat('goat')) | (chew(t) if t > 131 else {})
    pl = ss(*PLUME, t); rx, ry, rk = FIN['rooster']
    for B in (b, g):
        for n, t0 in ENTER.items():
            if t < t0: continue
            X, Y, q = FIN[n]; s = min(back(t0, t0 + .4, t, 2.), 1.2); i = RING.index(n); pose = SIGN[n]((t - t0) % 2.) if n != 'horse' else dict(neck=.10 * osc(t, 1., .2), mane=.2 * osc(t, 1.)); pose |= dict(look=gaze(X, Y, 1, x, y), lid=blink(n, t))
            if n == 'rooster': pose |= dict(bitten=True, tail=.05 * osc(t, 1.) * pl) | (dict(mouth=1., neck=-.18) if 128.1 < t < 129.4 else {})
            with B.figure(0, X, Y - 12 * beat(n, i * .5) * q, .03 * osc(t, 1., i * .5) * ss(127.8, 128.8, t), q * max(s, .02), q): CAST[n](B, **pose)
        if grown > .01:
            if B is g: a0 = B.ink; B.ink = skia.Paint(a0); B.ink.setAlphaf(grown)
            with B.figure(0, x, y, 0, k, None, 300): goat(B, **gp)
            if B is g: B.ink = a0
    # everything it ate, made of light: cut out of the paper, laid into the gold, and by and by alive
    place = lambda p, s=1.: _place(p, x, y + (gp['y'] * k if grown > .5 else 0), k * s, 0); away = dict(butterfly=120.4, fish=121.2, firework=120.6, tail=127.); live = lambda n: t > away[n]; Q = [place(HOLES['wan']())]; Q += [place(HOLES[n]()) for n in away if live(n)]; hx = lambda n: ss(away[n], away[n] + .6, t)
    fly = ss(118.6, 123.5, t); fl = 1 if t < 118.4 else .30 + .70 * abs(math.cos((t - 118.4) * 5.2)); w1 = (t - 118.6) * .8
    bx, by = lerp(x - 58 * k, 112 + 66 * math.sin(w1), fly), lerp(y - 18 * k, -98 + 20 * math.sin(w1 * 1.7), fly); Q.append(butterfly(bx, by, 36 * k * (1 + .12 * fly), fl, -.12 + .30 * math.sin(w1 + 1.) * fly))
    sw = ss(119.0, 124.5, t); an = (t - 119.) * .62; fx, fy = lerp(x - 8 * k, -352 + 56 * math.cos(an), sw), lerp(y + 44 * k, 110 + 74 * math.sin(an), sw); Q.append(fish(fx, fy, 33 * k * (1 + .10 * sw), .35 * math.sin(t * 7) * ss(118.8, 119.4, t), .06 + .30 * math.sin(an + .6) * sw))
    br = ss(118.2, 119., t); up_ = ss(118.6, 123., t); Q.append(spark(lerp(x + 10 * k, 262, up_), lerp(y - 20 * k, 8, up_), 34 * k * (1 + .55 * up_ + .10 * br * math.sin(t * 6)), .1 + .5 * u * br, burst=.6 * br * abs(math.sin(t * 1.57))))
    up = ss(119.4, 121.4, t); Q.append(fu_glyph(x + 60 * k, y + 36 * k + (gp['y'] * k if grown > .5 else 0), 44 * k * (1 + .12 * up), math.pi * (1 - up)))      # it was upside down, and now it has arrived
    TA = (rx + 78 * rk, ry - 22 * rk)
    if pl < 1: Q.append(plume(lerp(x + 54 * k, TA[0], pl), lerp(y + 2 * k, TA[1], pl) - 110 * math.sin(math.pi * pl), lerp(54 * k, 150 * rk, pl), lerp(-.86, -.86, pl) - .8 * math.sin(math.pi * pl), 1 + .25 * osc(t, .9) * (1 - pl)))
    else: e = min((t - PLUME[1]) / .6, 1); Q += [glory(TA[0] - 14 * rk, TA[1] - 12 * beat('rooster', 4.5) * rk, 178 * rk * (.8 + .2 * e + .24 * math.sin(math.pi * e)), -.80 + .05 * osc(t, 1.), .35 + .65 * back(0, 1, e, 2.2) + .08 * osc(t, 1.))]
    for q in Q: b.cut(q); g.part(q)
    v.fw = [(*GOLD[i], f, HUE[i % 5]) for i, f in enumerate(FIRE) if -1.2 < t - f < 3.3]; v.expo = 1.12; v.fade = 1 - ss(136.6, 138., t); v.fadeC = (.97, .90, .86)
def _place(p, x, y, k, a): m = skia.Matrix(); m.setScale(k, k); m.postRotate(math.degrees(a)); m.postTranslate(x, y); o = skia.Path(); p.transform(m, o); return o

# ---------- 2:18 the morning after ----------
KNOCK = [146.5, 147., 147.5, 148.5, 149., 149.5]; CREDIT = 151.; LAST = [153.75, 154.25, 154.5, 155.]
def hammer(b): b.part(ribbon([(0, 10), (-4, -46)], (9, 8), 8)); b.part(box(-32, -66, 52, 26, 5), 3); b.cut(box(-24, -60, 6, 14, 1), box(8, -60, 5, 14, 1))
def nail(b, x, y, d): b.part(circ(x, y, 8.5)); b.cut(moon(x - 1, y, 4.4, math.pi, .5)); d < 1 and b.part(ribbon([(x, y), (x + 12 * (1 - d), y - 26 * (1 - d))], (6, 6), 6))
def morning(v, t):
    b, a, c = v.sheet(0), v.sheet(1), v.sheet(2); v.day = 1.; v.room = .85; v.bgGain = .62; v.flakes = 0; v.lamps = 0; v.expo = 1.05; v.lit = [0.] * 12; v.lit[7] = .10; v.fade = ss(138., 138.9, t); v.fadeC = (.97, .90, .86); g = dict(eaten=gulp(t), lid=.42 + blink('goat', t), look=(-.2, 0)); hp = dict(look=(-.2, 0), lid=.55, neck=.10 + .02 * osc(t, .25), head=.08); bite = 0 if t < 143.0 else 1; sleepy = lambda n: dict(lid=1. if n in ('pig', 'tiger', 'rabbit', 'dog') else .5)
    if t < 141.5: v.cam(0, 0, keys(t, (138, 2120), (141.5, 1980)), .02, -.02); ring(v, b, t, over={n: sleepy(n) for n in RING if n not in ('goat', 'horse')}); title(v, b, t)
    elif t < 146: z = ss(141.5, 146, t); v.cam(-345, 338, lerp(760, 680, z), .07, -.04); ring(v, b, t, [n for n in RING if n not in ('monkey', 'snake', 'rooster')], None); title(v, b, t)
    elif t < 150.4:
        x, y, f = HOME['monkey']; v.cam(x + 6, y - 2, keys(t, (146, 600), (150.4, 560)), .06, -.04); ring(v, b, t, ['monkey', 'dragon', 'snake', 'tiger', 'rabbit', 'ox', 'rat', 'pig', 'dog'], None); title(v, b, t)
    else: v.cam(0, 8, keys(t, (150.4, 1380), (153.4, 1290)), 0, -.02); ring(v, b, t)
    # the Goat, the lantern, and what became of it
    if t > 142.2: u = t - 142.2; q = ss(142.2, 142.6, t) * (1 - ss(143., 143.1, t)); g |= dict(head=.22 * q, neck=-.10 * q, jaw=-.5 * q * (t < 143.), look=(-1, .6) if t < 143.6 else (-.1, 0), lid=.1) if t < 143.1 else (chew(t) if t < 145.0 else {}) | dict(look=(-1, 0) if t < 144.4 else (.9, -.1), lid=.15 + blink('goat', t + .5))
    if t > 143.6 and t < 146: hp |= dict(lid=-.1 if t < 144.6 else .95, look=(-1, .1), neck=0, head=.16 * ss(144.6, 145, t))
    put(b, 'horse', HX, HY, 1, K, 14, 0, 1, 300, **hp); gp = {k: q for k, q in g.items() if k != 'eaten'}; put(a, 'goat', GX, GY, 1, GK, 14, 0, 1, **g); mx, my = goat_mouth(gp); toss = -2.5 * ss(142.45, 142.95, t) * (1 - ss(143.0, 143.35, t)); hang(v, c, t, GX + mx * GK + 2, GY + my * GK + 4, .05 * osc(t, .4) + toss + (.55 * math.sin((t - 143.3) * 8) * math.exp(-(t - 143.3) * 1.5) if t > 143.3 else 0), .74, 30, bite, .55 * (1 + .04 * osc(t, 3.)))
    if t > 143: crumbs(c, GX - 190, GY - 90, t, 143., 10, 2, .8)
    if 146 <= t < 150.4:
        x, y, f = HOME['monkey']; kn = [q for q in KNOCK if q <= t]; nx = [q for q in KNOCK if q > t]; up = ss(nx[0] - .30, nx[0] - .10, t) * (1 - ss(nx[0] - .09, nx[0], t)) if nx else 0; go = ss(147.62, 148.08, t); second = t > 148.08; N = [(-112, -58), (-128, 34)]; tgt = lerp(N[0][0], N[1][0], go), lerp(N[0][1], N[1][1], go); done = lambda i: sum(q <= t for q in KNOCK[i * 3:i * 3 + 3]) / 3
        peach_on(sub(b, x, y), -116, -12, 44); b.c.restore(); [nail(sub(b, x, y, 20), *N[i], done(i)) or b.c.restore() for i in (0, 1) if i == 0 or second]; ha = .1 - 1.0 * up + .25 * (hit(t, kn[-1], .08) if kn else 0); hx, hy = tgt[0] + 38, tgt[1] + 46 - 34 * up; rest = ss(149.7, 150., t); hx, hy = lerp(hx, -60, rest), lerp(hy, 40, rest)
        put(a, 'monkey', x + 44, y + 12 - 3 * (hit(t, kn[-1], .06) if kn else 0), 1, K, 20, 0, 1, arm=((hx - 44) / K, (hy - 12) / K), far=(-96, 16), tool=hammer, tool_a=ha, look=(.9, 0) if 147.7 < t < 148.2 or t > 149.75 else (-.6, .2 if second else -.3), lid=.35 if 147.7 < t < 148.2 or t > 149.75 else .05, mouth=0, tail=.6 * osc(t, .8))
    if t >= 150.4: credit(v, c, t)
    n = sum(q <= t for q in LAST)
    if n: v.over = lambda im, t_: devour(im, t_)
def sub(b, x, y, h=12): b.c.save(); b.c.translate(x, y); b.c.scale(K, K); b.h = h; return b
def credit(v, b, t):
    for i, (tx, y, s) in enumerate((('This video was created by Uio and Claude.', -4, 32), ('Thanks for watching!', 62, 32))):
        _, G, L = glyphs(tx, s, 'Chango', 1.5)
        for j, q in enumerate(G):
            u = t - CREDIT - .5 * i - j * .012; r = q.getBounds()
            if u <= 0 or r.width() < .5: continue
            with b.figure(8 + 26 * (1 - min(u / .3, 1)), r.centerX(), y, 0, max(min(back(0, .3, u, 2.2), 1.2), .02), 1, 60): p = skia.Path(); q.offset(-r.centerX(), 0, p); b.part(p)
def devour(im, t):
    """The last bites are taken out of the picture."""
    import cv2, numpy as np
    h, w = im.shape[:2]; m = np.zeros((h, w), 'u1'); C = [(1.0, .30, .50), (.66, .86, .56), (.52, .18, .62), (.25, .55, 1.75)]
    for i, q in enumerate(LAST):
        if t < q: continue
        x, y, r = C[i]; r *= h; X, Y = x * w, y * h; cv2.circle(m, (int(X), int(Y)), int(r * .90), 255, -1, cv2.LINE_AA)
        for k in range(26): a = k * math.tau / 26 + i; cv2.circle(m, (int(X + r * .90 * math.cos(a)), int(Y + r * .90 * math.sin(a))), int(r * (.125 + .02 * rnd(k, i))), 255, -1, cv2.LINE_AA)
    k = m[..., None].astype('f4') / 255; e = cv2.GaussianBlur(m, (0, 0), 5 * h / 1080)[..., None].astype('f4') / 255; o = im.astype('f4') * (1 - .55 * e); rim = np.clip(cv2.dilate(m, np.ones((5, 5), 'u1')).astype('f4') - m, 0, 255)[..., None] / 255; o = o + (np.array([236, 226, 216], 'f4') - o) * rim * .85; return np.uint8(np.clip(o * (1 - k) + np.array([9, 7, 10], 'f4') * k, 0, 255))
SCENES = dict(roll=roll, title=title_scene, strike=strike, standins=standins, gallop=gallop_scene, eater=eater, found=found, home=home, hand=hand, light=light_scene, morning=morning)
FAST = {'gallop': 5, 'home': 5, 'found': 3}
def scene(v, t): return SCENES[shot(min(max(t, 0), END - 1e-3))](v, t)
