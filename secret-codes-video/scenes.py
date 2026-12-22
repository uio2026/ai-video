"""One function for each shot: it gets the shot and the time inside it, and returns a set and a camera.
The whole stage moves on twos, fifteen times a second."""
from toybox import *
import codes as Q
SH = {s.id: s for s in timeline()['S']}; RIDE = .9
A0, B0, E0 = V(-1.02, 0, -.05), V(1.02, 0, -.05), V(.40, -.02, -.66)
hop = lambda u, h=.10: h * math.sin(math.pi * min(max(u, 0), 1)); blink = lambda t, k=0: 1. if (t * 1. + k * 1.37) % 3.7 < .13 else 0.
rnd = lambda *a: np.random.default_rng([int(x) % 99991 for x in a])
def bump(t, at, d=.35, h=.10): return hop((t - at) / d, h) if at < t < at + d else 0.
def talk(t, a, b): return .012 * abs(math.sin(t * 13)) if a < t < b else 0.
def stage(t, lampz=-.40, seats=True, lit=True): s = Set(); compartment(s, t, seats); lamp(s, (0, 0, lampz)) if lit else None; return s
def out(s, t, c, **k): d = dict(set=s, cam=c, ride=RIDE * (T0['t'] + t), T=t, focus=k.pop('focus', None) or float(np.linalg.norm(c['cam'] - V(0, .3, 0)))); d.update(k); return d
T0 = dict(t=0.)
def mixp(*c): return np.exp(np.mean([np.log(np.maximum(C[x] if isinstance(x, str) else x, .004)) for x in c], 0))      # paints take light away, so they are averaged in logarithms
def note(key, lines, w=700, h=500, bg=(240, 230, 207), rule=False):
    """A printed card. lines: (text, font, size, x, y, colour, anchor)"""
    def f(d, W_, H_):
        d.rectangle((0, 0, W_, H_), fill=bg)
        if rule: [d.line((40, y, W_ - 40, y), fill=(150, 170, 200), width=2) for y in range(110, H_ - 20, 62)]
        for tx, fn, z, x, y, c, an in lines: d.text((x, y), tx, font=font(fn, z), fill=c, anchor=an)
    return print_(('n', key), w, h, f)
INK, RED, GREEN, GREY, BLUE = (46, 32, 24), (176, 44, 30), (30, 92, 64), (120, 110, 98), (40, 70, 140)
def nosy(s, i, pos, up, look, t):
    """The other passengers: assorted luggage that rises behind the table."""
    c = ('blue', 'orange', 'leaf', 'cream', 'coral', 'steel')[i]; x, y, z = pos; y = lerp(-1.2, y, up)
    with s.at((x, y, z), ry(.12 * math.sin(i * 2.1))):
        if i % 3 == 0: s.add('box', (0, .22, 0), (.20, .22, .12), c, r=.05, mat='leather'); eyes(s, (0, .32, .115), look, blink=blink(t, i)); s.add('arch', (0, .45, 0), (.05, .02, .012), 'dark')
        elif i % 3 == 1: s.add('cone', (0, .20, 0), (.17, .20, .13), c, r=.05, mat='gloss', rough=.3); eyes(s, (0, .27, .14), look, blink=blink(t, i), gap=.07); s.add('ball', (0, .43, 0), (.04, .04, .04), 'dark'); s.rod((.13, .16, 0), (.27, .30, 0), .024, c)      # a teapot, more or less
        else: s.add('ball', (0, .24, 0), (.19, .22, .15), c, mat='cloth'); eyes(s, (0, .30, .135), look, blink=blink(t, i)); s.add('cone', (0, .47, 0), (.05, .03, .10), c, mat='cloth', r=.01)
def phone(s, pos, rot, k=1., on=1.):
    pg = print_(('phone', on > .5), 400, 700, lambda d, w, h: (d.rectangle((0, 0, w, h), fill=(24, 40, 66) if on > .5 else (10, 12, 16)), on > .5 and (d.arc((140, 210, 260, 350), 180, 360, fill=(255, 226, 150), width=22), d.rounded_rectangle((110, 285, 290, 430), 20, fill=(255, 226, 150)), d.text((200, 520), '19:52', font=font('slab', 60), fill=(220, 230, 245), anchor='mm'))))
    with s.at(pos, rot, k): s.add('box', (0, 0, 0), (.115, .205, .014), 'black', r=.012, mat='gloss', rough=.1); s.card((0, 0, .012), .104, .190, pg, color='black', d=.005)
def hook(s_, t):
    s = stage(t); a, b = ss(.2, 1.1, t), ss(.7, 1.6, t); near_ = ss(s_.c(0, 1) - .2, s_.c(0, 1) + .8, t); up = [ss(s_.c(1) + .22 * i, s_.c(1) + .22 * i + .4, t) for i in range(6)]; stare = s_.c(2) - .1 < t < s_.c(3) - .3; ph = ss(s_.c(3, 1) - .5, s_.c(3, 1) + .1, t)
    ap = V(lerp(-2.1, -1.02, a) + .22 * near_, 0, -.05); bp = V(lerp(2.1, 1.02, b) - .22 * near_, 0, -.05); sh = .02 * math.sin(t * 17) * near_ * (s_.c(0, 1) < t < s_.c(1))
    alice(s, ap, .62, (.7, 0) if t < s_.c(1, 1) else (.2, .3), blink(t), hop=bump(t % .36, 0, .36, .07) * (0 < a < 1), lean=-.10 * near_ + sh); bob(s, bp, -.62, (-.7, 0) if t < s_.c(1, 1) else (-.2, .3), blink(t, 2), hop=bump(t % .36, 0, .36, .07) * (0 < b < 1), lean=.10 * near_ - sh)
    look = lambda i: ((-.9, 0) if (int(t * 1.6) + i) % 2 else (.9, 0)) if stare else (0, -.5)
    for i, x in enumerate((-1.52, -.92, -.48, .50, .95, 1.50)): i != 3 and nosy(s, i, (x, .05 + .05 * (i % 2), -.86), up[i], look(i), t)
    eve(s, V(.44, lerp(-1.7, -.02, up[3]), -.72), -.1, look(3), blink(t, 5), horn=.5 + .5 * math.sin(t * 1.1)); ph > 0 and phone(s, (0, lerp(-.35, .27, ph), .34), rx(-.12), 1.05)
    c = cam((lerp(-.25, 0, ss(0, 5, t)), lerp(.52, .66, ss(4, 8, t)), float(keys(t, (0, 2.5), (s_.c(1), 2.55), (s_.c(1) + 1.8, 3.75), (s_.c(3), 3.6), (s_.c(3, 1) + .6, 2.6)))), (0, lerp(.36, .42, ss(4, 8, t)), 0), 32); return out(s, t, c, focus=None if ph < .5 else 2.3)
def ticket(t, punch): 
    def f(d, w, h):
        d.rectangle((0, 0, w, h), fill=(243, 226, 186)); d.rectangle((24, 24, w - 24, h - 24), outline=(150, 40, 30), width=7); d.rectangle((38, 38, w - 38, h - 38), outline=(150, 40, 30), width=2); d.text((w / 2, 100), 'NIGHT TRAIN  ·  CARRIAGE 19  ·  SEAT 13', font=font('slab', 36), fill=(120, 84, 60), anchor='mm'); d.text((w / 2, 235), 'Everyone', font=font('deco', 172), fill=(150, 40, 30), anchor='mm'); d.text((w / 2, 392), 'Is Listening', font=font('deco', 172), fill=(150, 40, 30), anchor='mm'); d.text((w / 2, 560), '隔 墙 有 耳', font=font('zh', 104), fill=(40, 34, 30), anchor='mm'); punch and d.ellipse((w - 170, 72, w - 110, 132), fill=(60, 34, 22))
    return print_(('ticket', punch), 1200, 660, f)
def title(s_, t):
    s = stage(t, lit=False); u = ss(0, .7, t); hit = 2.2; k = t > hit; sq = .03 * math.exp(-max(t - hit, 0) * 9) * k; s.card((0, lerp(1.6, .50, u) - sq, .05), .80, .44, ticket(t, k), rx(-.08) @ rz(lerp(.2, -.02, u) + sq), d=.010); v = ss(1.5, 2.1, t) * (1 - ss(2.5, 3.0, t))
    if v > 0: x = lerp(1.5, .69, v); g = .10 * (1 - ss(2.05, 2.2, t) + ss(2.3, 2.45, t)); s.rod((x, .87 + g, .10), (x + .55, .95 + g, .16), .03, 'steel', mat='metal', rough=.25); s.rod((x, .76, .10), (x + .55, .68, .16), .03, 'steel', mat='metal', rough=.25); s.add('ball', (x + .30, .82, .13), (.05, .06, .05), 'steel', mat='metal', rough=.25)
    e = ss(2.8, 3.6, t); e > 0 and eve(s, V(lerp(2.0, 1.12, e), -.05, -.25), -.55, (-.9, .1), blink(t), horn=2.4); return out(s, t, cam((-.08 + .03 * t, .60, 2.75), (.03, .44, 0), 30), focus=2.7)
def notebook(s, pos, rot=None, k=1., lines=5, w=0., n=0):
    """An open pad of paper; lines are already written, the last one up to w."""
    def f(d, W_, H_):
        d.rectangle((0, 0, W_, H_), fill=(246, 240, 224)); [d.line((30, 90 + i * 62, W_ - 30, 90 + i * 62), fill=(170, 188, 214), width=3) for i in range(9)]; r = rnd(n + 3)
        for i in range(lines): m = int((14 if i < lines - 1 else 14 * w)); x = 44.; y = 84 + i * 62; q = [(x + j * 6.2, y - 14 + 12 * math.sin(j * 1.9 + i) * r.uniform(.3, 1) ) for j in range(m * 6)]; len(q) > 2 and d.line(q, fill=(36, 48, 96), width=5)
    pg = print_(('nb', lines, int(w * 6), n), 620, 640, f)
    with s.at(pos, rot, k): s.add('box', (0, 0, -.012), (.150, .165, .014), 'black', r=.01, mat='leather'); s.card((0, 0, .004), .140, .152, pg, d=.006); [s.add('ring', (x, .158, .002), (.012, 0, .0035), 'steel', rz(math.pi / 2), mat='metal') for x in np.linspace(-.11, .11, 7)]
def writing(s, t, pos=(-.02, .30, .27), rate=1., n=0, face=.0):
    """Eve's pad and pencil, in her own frame."""
    l = 3 + int(t * rate) % 6; w = (t * rate) % 1; notebook(s, pos, rx(-.45), .9, l, w, n + int(t * rate / 6)); q = V(*pos) + V(-.10 + .2 * w, .10 - .05 * (l - 1) * .9 + .008 * math.sin(t * 40), .035); s.rod(q, q + V(.09, .14, .06), .011, 'yellow'); s.rod(q - V(.005, .008, .003), q, .006, 'black'); return q + V(.05, .07, .04)
def evewrites(s, pos, yaw, t, look=(0, -.6), k=1., horn=0., busy=True, lean=0., hop_=0.):
    with s.at(np.array(pos) + V(0, hop_, 0), ry(yaw) @ rz(lean), k): h = writing(s, t if busy else 2.6)
    eve(s, np.array(pos) + V(0, hop_, 0), yaw, look, blink(t, 3), hands=((-.13, .22, .27), h), horn=horn, k=k, lean=lean)
def cup(s, pos, k=1.): 
    with s.at(pos, None, k): s.add('cone', (0, .02, 0), (.07, .02, .05), 'walnut', r=.006, mat='wood'); s.rod((0, .03, 0), (0, .10, 0), .012, 'gold', mat='metal', rough=.2); s.add('cone', (0, .17, 0), (.045, .06, .085), 'gold', r=.012, mat='metal', rough=.2); [s.add('arch', (sd * .085, .175, 0), (.028, .012, .008), 'gold', rz(-sd * math.pi / 2), mat='metal', rough=.2) for sd in (-1, 1)]
def eve_(s_, t):
    s = stage(t, lit=False); w = s_.c(1) - .2; horn = float(keys(t, (0, -.6), (.8, .9), (1.6, .9), (2.4, -.4), (3.2, .6))); evewrites(s, (0, 0, -.12), .1 * math.sin(t * .7), t * 1.3, (.8 * math.sin(t * 1.7), .2) if t < s_.c(0, 2 - 1) else (0, -.6) if t < w else (0, .05), 1.15, horn, busy=t < w + .5)
    for i in range(5): u = ss(w + .22 * i, w + .22 * i + .35, t); u > 0 and cup(s, ((-.95, -.62, .62, .95, 1.22)[i], lerp(1.4, 0, u) , (.05, .22, .22, .05, .25)[i]), (1., 1.25, 1.1, 1.4, 1.)[i])
    return out(s, t, cam((lerp(-.3, .2, t / s_.dur), .55, lerp(2.35, 2.75, ss(w - .3, w + 1, t))), (0, .43, 0), 32), focus=2.4)
MSG = 'MEET AT NINE'
def row(s, tx, x0, y, z, k=.075, gap=.158, turn=None, **kw):
    for i, ch in enumerate(tx): ch != ' ' and block(s, (x0 + i * gap, y, z), ch, k, None if turn is None else turn(i), **kw)
def caesar(s_, t):
    s = stage(t, lit=False); c1, c2, c3 = s_.c(1), s_.c(2) - .3, s_.c(3) - .25; x0 = -.158 * 5.5
    if t < c2:
        go = s_.c(0) + 1.2; k = np.zeros(12)
        def turn(i): u = min(max((t - go - .11 * i) / .3, 0), 1); return rx(-math.pi / 2 * (u if u < .5 else u - 1))
        done = c1 + 2.6; n = int(max(t - c1 - .3, 0) / .09) if t < done else 26
        for i, ch in enumerate(MSG):
            if ch == ' ': continue
            u = (t - go - .11 * i) / .3; L = ch if u < .5 else Q.shift(ch, 3 if t < c1 + .3 else (3 - min(n, 25)) if n < 26 else 0); y = .08 + (bump(t, done + .05 * i, .3, .08) if t > done else 0); block(s, (x0 + i * .158, y, .20), L, .075, turn(i) if t < c1 else None, fill=(214, 238, 200) if t > done else None)
        t > c1 - .3 and evewrites(s, (0, 0, -.50), 0, t * 2, (.3 * math.sin(t * 9), -.5) if t < done else (0, .1), 1., .4, busy=t < done); sp = ss(done + .7, done + 1.5, t)
        t < c1 - .3 and (alice(s, A0 + V(-.05, 0, -.3), .45, (.5, -.4), blink(t)), bob(s, B0 + V(.05, 0, -.3), -.45, (-.5, -.4), blink(t, 1)))
        if sp > 0:
            with s.at((lerp(2., .98, sp), 0, .12)): s.add('tin', (0, .06, 0), (.19, .06, .09), 'white', r=.02, mat='gloss', rough=.2); s.add('cone', (0, .085, 0), (.165, .008, .165), 'coral', r=.003, mat='wet'); s.add('cone', (0, .004, 0), (.25, .008, .25), 'white', r=.006, mat='gloss'); [s.add('ball', (.05 * math.sin(i * 2.4 + t), .20 + ((t * .16 + i * .09) % .27), .03 * math.cos(i * 3)), (.022, .03, .022), 'white') for i in range(3)]
        return out(s, t, cam((0, .50, lerp(2.5, 2.9, ss(c1 - .5, c1 + 1, t))), (0, .27, 0), 32), focus=2.4)
    sh = ss(c2 + .4, c2 + 2.4, t); r = rnd(5); perm = r.permutation(26); q = min((t - c2 - .4) / 2.2, 1); pos = lambda i: V((i % 13 - 6) * .165, .08 + (.0), .34 if i >= 13 else .10)
    for i in range(26): a, b = pos(i), pos(int(perm[i])); u = ss(.10 + .015 * (i % 7), .75 + .02 * (i % 11), q); p = lerp(a, b, u) + V(0, .55 * math.sin(math.pi * u) * (.5 + .5 * ((i * 7) % 5) / 4), 0); block(s, p, Q.AZ[i], .068, rz(u * 2 * math.pi * (1 if i % 2 else -1)))
    n = ss(s_.c(2, 1), s_.c(2, 1) + .6, t); n > 0 and s.card((0, lerp(1.7, .78, n), -.35), 1.02, .13, note('26!', [('403,291,461,126,605,635,584,000,000', 'mono', 58, 700, 88, INK, 'mm')], 1400, 180)); ev = ss(c3 - .3, c3 + .3, t); shake = .14 * math.sin(t * 9) * (c3 + .2 < t < s_.c(3, 1) - .1)
    if ev > 0: eve(s, (lerp(1.9, 1.12, ev), 0, -.18), -.5 + shake, (-.6, -.5) if t < s_.c(3, 1) else (-.7 + .5 * math.sin(t * 3), -.7), blink(t), hands=(None, (-.36, .30 + .05 * math.sin(t * 12) * (t > s_.c(3, 1)), .30)), horn=.8)
    return out(s, t, cam((0, .72, 2.85), (0, .37, 0), 32), focus=2.7)
def moustache(s, pos, k=1.): [s.add('ball', V(*pos) + V(sd * .035 * k, 0, 0), (.045 * k, .016 * k, .014 * k), 'black', rz(-sd * .35), mat='cloth') for sd in (-1, 1)]
def count(s_, t):
    s = stage(t, lit=False); c1, c2 = s_.c(1) - .3, s_.c(2) - .25
    if t < c1:
        txt = Q.CIPHER.split(); L, l = [], ''
        for w in txt:
            if len(l) + len(w) > 30: L.append(l); l = ''
            l += w + ' '
        pg = note('kindi', [('AL-KINDI  ·  BAGHDAD, 9TH CENTURY', 'slab', 40, 600, 62, RED, 'mm')] + [(L[i], 'mono', 52, 70, 150 + 66 * i, INK, 'lm') for i in range(8)], 1200, 700); s.card((-.34, .50, -.05), .78, .45, pg, rx(-.10) @ ry(.12)); hi = RANK = Q.RANK[0]
        evewrites(s, (.98, 0, -.02), -.45, t * 1.4, (-.8, .5 * math.sin(t * 2)), 1.05, 2.3); return out(s, t, cam((.05, .56, 2.6), (.08, .44, 0), 32), focus=2.5)
    g = lambda k, t0: ss(t0 + .03 * k, t0 + .03 * k + .5, t); top = Q.FREQ[Q.RANK[0]]
    if t < c2:
        z = ss(s_.c(1, 2) - .3, s_.c(1, 2) + .7, t)
        for k, ch in enumerate(Q.AZ): f = Q.FREQ.get(ch, 0) / top; hh = .30 * f * g(k, c1 + .1); x = (k - 12.5) * .104; hot = ch == Q.RANK[0] and t > s_.c(1, 1); (hh > .004 and s.add('box', (x, .115 + hh, .05), (.045, max(hh, .004), .045), 'coral' if hot else 'brass', r=.006, rough=.4)); block(s, (x, .056 + (.04 * abs(math.sin(t * 7)) * hot * (1 - z)), .06), ch, .047, fill=(255, 214, 190) if hot else None)
        if z > 0:
            x = (Q.AZ.index(Q.RANK[0]) - 12.5) * .104; p = V(lerp(x, 0, z), lerp(.056, .34, z), lerp(.06, .95, z)); e = t > s_.c(1, 2) + 1.5; block(s, p, 'E' if e else Q.RANK[0], .16 * z + .052 * (1 - z), ry(math.pi * 2 * ss(s_.c(1, 2) + 1.2, s_.c(1, 2) + 1.7, t))); e and t > s_.c(1, 2) + 1.7 and (moustache(s, p + V(0, -.045, .165), 1.5), eyes(s, p + V(0, .185, .03), (.7 * math.sin(t * 5), 0), .8))
        return out(s, t, cam((0, .55, 2.95), (0, .36, 0), 32), focus=lerp(2.9, 2.0, z))
    m = ss(c2 + 1.6, c2 + 3.4, t)      # sorted by how busy they are: the same staircase, whatever the faces
    for k, ch in enumerate(Q.RANK): f = Q.FREQ[ch] / top; x0 = (Q.AZ.index(ch) - 12.5) * .104; x = lerp(x0, (k - (len(Q.RANK) - 1) / 2) * .106, m); y = .10 * math.sin(math.pi * m) * (k % 3); s.add('box', (x, .115 + .30 * f + y, .05), (.045, max(.30 * f, .004), .045), 'brass', r=.006, rough=.4); u = min(max((t - s_.c(2, 1) - .3 - .04 * k) / .3, 0), 1); block(s, (x, .056 + y, .06), ch if u < .5 else Q.BACK[ch], .047, rx(-math.pi / 2 * (u if u < .5 else u - 1)), fill=(214, 238, 200) if u >= .5 else None)
    return out(s, t, cam((.05, .55, 2.9), (0, .34, 0), 32), focus=2.8)
def pad(s_, t):
    s = stage(t, lit=False); c1, c2, c3 = s_.c(1) - .2, s_.c(2) - .2, s_.c(3) - .1; M = 'SOCKSATNINE'; K = [17, 4, 22, 9, 1, 25, 13, 6, 19, 11, 2]; x0 = -.158 * 5; r = rnd(9)
    if t < c2:
        if t < c1: padlock(s, (0, .30 + bump(t, .3, .4, .12), .05), 2.6); [s.add('box', (sd * (.62 + .10 * math.exp(-((t * 1.5) % 1) * 5)), .32, .05), (.22, .05, .05), 'steel', rz(sd * .2), r=.02, mat='metal') for sd in (-1, 1)]; evewrites(s, (1.22, 0, -.35), -.5, 2., (-.7, .1), 1., 2.4, False)
        else:
            row(s, M, x0, .43 + .08, .02); 
            for i in range(11): u = ss(c1 + .25 + .1 * i, c1 + .55 + .1 * i, t); v = min(max((t - c1 - 1.9 - .08 * i) / .3, 0), 1); u > 0 and block(s, (x0 + i * .158, .30 + (1 - u) * .8, .06), str(K[i]), .062, color='steel', ink='#20304a'); v > 0 and block(s, (x0 + i * .158, .085, .12), Q.shift(M[i], K[i]), .070, rx(-(1 - v) * math.pi / 2), fill=(255, 226, 170))
            w = s_.c(1, 1); f = ss(w + .5, w + 1.9, t)
            if t > w: s.add('box', (1.24, .10, .15), (.20, .10, .16), 'dark', r=.03); [s.card((1.24 + .1 * math.sin(j * 2.2), lerp(1.3, .1, min(max(f * 1.6 - .2 * j, 0), 1)), .15), .10, .13, note('num%d' % j, [(' '.join(str(rnd(j, q).integers(10, 99)) for q in range(q0 * 4, q0 * 4 + 4)), 'mono', 64, 250, 90 + 100 * q0, INK, 'mm') for q0 in range(5)], 500, 600), rz(.6 * math.sin(j + f * 4)) @ rx(f * 3 + j)) for j in range(4) if f * 1.6 - .2 * j < .98]
        return out(s, t, cam((.05, .52, 2.75), (.06, .34, 0), 32), focus=2.65)
    ln = lerp(.1, .92, ss(c2 + .9, c2 + 2.6, t)); l2 = lerp(.1, .92, ss(c2 + 1.6, c2 + 3.2, t)); alice(s, A0 + V(-.22, 0, -.05), .5, (.9, .1) if t < c3 + .2 else (0, 0) if t > c3 + 2.4 else (.9, .3), blink(t), hands=(None, (.34, .33, .22))); bob(s, B0 + V(.22, 0, -.05), -.5, (-.9, .1) if t < c3 + .2 else (0, 0) if t > c3 + 2.4 else (-.9, .3), blink(t, 1))
    msg = note('msg', [('THE MESSAGE  信', 'slab', 60, 40, 60, RED, 'lm')], 1500, 120); kk = note('keyl', [('THE KEY  钥匙', 'slab', 60, 40, 60, BLUE, 'lm')], 1500, 120)
    def ribbon(y, l, tx, col, nm): s.card((0, y, .10), l, .085, print_((nm, int(l * 60)), 1500, 140, lambda d, w, h: (d.rectangle((0, 0, w, h), fill=(244, 236, 214)), d.text((w / 2, h / 2), tx, font=font('zh', 74 / max(l, .3) * .92 if False else 70), fill=col, anchor='mm')))); [s.rod((sd * l, y - .12, .10), (sd * l, y + .12, .10), .028, 'walnut', mat='wood') for sd in (-1, 1)]
    ribbon(.62, ln, 'THE MESSAGE  ·  信', RED, 'm'); t > c2 + 1.5 and ribbon(.32, l2, 'THE KEY  ·  钥匙', BLUE, 'k'); return out(s, t, cam((0, .55, 2.95), (0, .40, 0), 32), focus=2.8)
def chest(s, pos, tag, k=1., color='blue', open_=0., lock=True, rot=None):
    with s.at(pos, rot, k): s.add('box', (0, .15, 0), (.25, .15, .17), color, r=.02, mat='wood', rough=.5); s.add('box', (0, .335, -.0), (.258, .045, .178), color, rx(-open_), r=.03, mat='wood', rough=.5); [s.add('box', (x, .17, 0), (.018, .175, .178), 'brass', r=.006, mat='metal') for x in (-.17, .17)]; lock and padlock(s, (0, .235, .185), .75); s.card((0, .085, .172), .115, .042, note(tag, [(tag, 'slab', 62, 300, 60, INK, 'mm')], 600, 120), d=.006)
def problem(s_, t):
    s = stage(t, lit=False); c1 = s_.c(1) - .2
    if t < c1: j = .02 * math.sin(t * 22); a = (int(t * 1.1) % 2); chest(s, (-.42, 0, .05), 'key 2 inside', 1.25, 'blue', rot=rz(j * (a == 0))); chest(s, (.42, 0, .05), 'key 1 inside', 1.25, 'coral', rot=rz(j * (a == 1))); alice(s, A0 + V(-.12, 0, -.2), .5, ((.5, -.3), (.9, -.2))[a], blink(t)); bob(s, B0 + V(.12, 0, -.2), -.5, ((-.9, -.2), (-.5, -.3))[a], blink(t, 1)); return out(s, t, cam((0, .55, 2.85), (0, .32, 0), 32), focus=2.7)
    c2 = s_.c(1, 1) - .1; b = s_.w(1, 'Banks') - .1
    u = [ss(c1 + .1, c1 + .5, t) * (1 - ss(c2 - .2, c2 + .15, t)), ss(b, b + .4, t) * (1 - ss(c2 - .2, c2 + .15, t)), ss(c2, c2 + .5, t)]
    if u[0] > 0:
        with s.at((-.55, lerp(1.6, 0, u[0]), .05)): s.add('box', (0, .16, 0), (.24, .16, .18), 'wine', r=.05, mat='cloth'); s.add('cone', (0, .42, 0), (.13, .055, .15), 'gold', r=.01, mat='metal', rough=.2); [s.add('cone', (.135 * math.cos(a), .52, .135 * math.sin(a)), (.03, .055, .004), 'gold', r=.002, mat='metal', rough=.2) for a in np.linspace(0, 2 * math.pi, 9)[:-1]]; [s.add('ball', (.135 * math.cos(a), .585, .135 * math.sin(a)), (.018, .018, .018), 'coral', mat='gloss') for a in np.linspace(0, 2 * math.pi, 9)[:-1]]
    if u[1] > 0:
        with s.at((.50, lerp(1.6, 0, u[1]), .05), ry(-.2)): s.add('box', (0, .24, 0), (.36, .24, .09), 'black', r=.03, mat='leather', rough=.4); s.add('arch', (0, .50, 0), (.08, .02, .018), 'black', mat='leather'); [s.add('box', (x, .40, .09), (.04, .025, .012), 'steel', r=.005, mat='metal') for x in (-.2, .2)]; s.add('ring', (.02, .62, .0), (.07, 0, .014), 'steel', rx(math.pi / 2), mat='metal'); s.add('ring', (.02, .74, 0), (.07, 0, .014), 'steel', ry(1.57) @ rx(math.pi / 2), mat='metal')
    if u[2] > 0:
        socks(s, (0, lerp(-1.4, .10, u[2]), .35), t, 1.25)
        eve(s, (1.05, 0, -.3), -.45, (-.8, 0), blink(t), horn=2.3); bob(s, (-1.05, 0, -.3), .45, (.8, 0), blink(t, 1))
    return out(s, t, cam((0, .55, 2.7), (0, .35, 0), 32), focus=2.5)
# ---- the paint
SA, SB = C['red'] * 1.05, C['blue'] * 1.15; Y = C['yellow']; MA, MB = mixp(Y, SA), mixp(Y, SB); END = mixp(Y, SA, SB)
def pour(s, frm, to, paint, u, side):
    """A small tin tips over a big one while u goes from 0 to 1."""
    if not 0 < u < 1: return
    a = ss(0, .22, u) * (1 - ss(.8, 1, u)); tip = 1.95 * ss(.18, .36, u) * (1 - ss(.70, .84, u)); p = lerp(np.array(frm), np.array(to) + V(side * .23, .50, 0), a); tin(s, p, None if tip > .3 else paint, .5, .62, lid='dark', tip=side * tip)
    if .36 < u < .72: s.rod(np.array(to) + V(side * .035, .20, 0), p + V(-side * .16, .03, 0), .018, paint, mat='wet')
def paint(s_, t):
    c = lambda *a: s_.c(*a); s = stage(t, lit=False); hide = c(1) + .2; p1 = c(2) - .1; sw = c(2, 1) - .1; p2 = c(3) + .1; same = c(4) - .2; last = c(5) - .3
    if t < last:
        u1 = (t - p1) / 2.0; x = ss(sw, sw + 1.3, t); u2 = (t - p2) / 2.4; lift = .16 * math.sin(math.pi * x); ga = ss(.4, .7, u1) if u1 < 1 else 1.; gb = ga; za = .16 + .20 * math.sin(math.pi * x); zb = .16 - .16 * math.sin(math.pi * x); g2 = ss(.4, .7, u2)
        ca = lerp(Y, MA, ga) if g2 <= 0 else lerp(MA, END, g2); cb = lerp(Y, MB, gb) if g2 <= 0 else lerp(MB, END, g2); lev = .5 + .16 * ga + .16 * g2; show = ss(c(0, 1) + .9, c(0, 1) + 1.3, t); meet = ss(same, same + .8, t)
        xa = lerp(lerp(-.40, .40, x), .15, meet); xb = lerp(lerp(.40, -.40, x), -.15, meet); stir = lambda u: t * 9 if .7 < u < 1.25 else None; tip_ = .5 * ss(same + .5, same + 1.2, t)
        if show > 0: jar(s, (xa, lerp(1.5, 0, show) + lift, za), ca, lev, 1.25, stir(u1) or stir(u2)); jar(s, (xb, lerp(1.5, 0, show) + lift * .5, zb), cb, lev, 1.25, stir(u1) or stir(u2))
        pick_ = ss(hide, hide + .5, t); fa, fb = V(-.70, lerp(-.5, .0, pick_), .30), V(.70, lerp(-.5, .0, pick_), .30)
        if t > hide:
            for f, P_, sd, tg in ((fa, SA, -1, -.40), (fb, SB, 1, .40)):
                busy = 0 < u1 < 1 or 0 < u2 < 1; busy or tin(s, f, P_, .5, .62, lid='dark'); (not busy) and s.card(f + V(0, .19, .12), .085, .10, note('q', [('?', 'slab', 170, 150, 170, RED, 'mm')], 300, 340), rx(-.1)); pour(s, f, (tg, 0, .16), P_, u1, sd); pour(s, f, (tg, 0, .16), P_, u2, sd)
        hi = lambda t0: talk(t, t0, t0 + 1.2); alice(s, A0 + V(-.10, 0, -.10), .5, (.8, -.4) if t > c(0, 1) + 1 else (.8, .1), blink(t), hop=talk(t, c(0, 1), c(0, 1) + 2.4), lean=.06 * math.sin(t * 9) * (0 < u1 < 1)); bob(s, B0 + V(.12, 0, -.10), -.5, (-.8, -.4) if t > c(0, 1) + 1 else (-.8, .1), blink(t, 1), hop=talk(t, c(0, 1) + .5, c(0, 1) + 2.4))
        evewrites(s, (.02 if t < same else .52, 0, -.86), 0, t * 1.6, (.8 * (2 * x - 1) if 0 < x < 1 else 0, -.6), 1.0, .5 * math.sin(t * 1.3)); top = meet
        return out(s, t, cam((0, lerp(.95, 1.10, top), float(keys(t, (0, 2.8), (c(0, 1), 2.9), (same, 2.75), (same + 1.2, 1.75)))), (0, lerp(.30, .16, top), .05), 32), focus=float(keys(t, (same, 2.65), (same + 1, 1.85))))
    k = t - last; [jar(s, ((i - 1) * .36 - .42, 0, .16), q, .7, 1.15, stir=(-t * 7 if i == 1 and c(5, 1) < t < c(5, 2) else 1.2) if i == 1 else None) for i, q in enumerate((MA, Y, MB))]; up = ss(c(5, 2) - .2, c(5, 2) + .5, t); [s.card(((i - 1) * .36 - .42, .02, .36), .12, .035, note(n, [(n, 'zh', 54, 300, 42, INK, 'mm')], 600, 90), rx(-.5)) for i, n in enumerate(('hers  她的', 'yellow  黄', 'his  他的'))]
    if up > 0: eve(s, (.72, 0, -.1), -.35, (0, .0) if t > c(5, 2) + 1.2 else (-.6, -.3), blink(t), hands=((-.14, .32, .26), (.10, .34, .27)), horn=1.6, k=1.1); notebook(s, (.74, lerp(.1, .34, up), .24), ry(-.25) @ rx(-.1), 1.1, 6, 1.)
    else: eve(s, (.72, 0, -.1), -.35, (-.8, -.7), blink(t), hands=((-.60, .42, .25), None), horn=1.6, k=1.1, lean=.05 * math.sin(t * 7) * (t > c(5, 1)))
    return out(s, t, cam((.05, .70, 2.4), (.05, .32, 0), 32), focus=2.25)
# ---- the clock with nineteen hours
def face(n=19):
    def f(d, w, h):
        d.ellipse((4, 4, w - 4, h - 4), fill=(246, 238, 218)); d.ellipse((22, 22, w - 22, h - 22), outline=(60, 44, 34), width=8)
        for i in range(n): a = 2 * math.pi * i / n; X, Y_ = w / 2 + math.sin(a) * w * .385, h / 2 - math.cos(a) * h * .385; d.text((X, Y_), str(i if i else n), font=font('slab', 72), fill=(46, 32, 24), anchor='mm'); x2, y2 = math.sin(a), -math.cos(a); d.line((w / 2 + x2 * w * .455, h / 2 + y2 * h * .455, w / 2 + x2 * w * .47, h / 2 + y2 * h * .47), fill=(60, 44, 34), width=9)
    return print_(('face', n), 1000, 1000, f)
def clockface(s, pos, R, hands=()):
    with s.at(pos): s.add('cone', (0, 0, -.05), (R * 1.07, .045, R * 1.07), 'brass', rx(math.pi / 2), r=.03, mat='metal', rough=.3); s.add('cone', (0, 0, -.008), (R * .995, .012, R * .995), C['paper'], rx(math.pi / 2), r=.004); s.add('box', (0, 0, .004), (R * .985, R * .985, .004), 'paper', r=.002, mat='print', page=s.page(face())) if False else s.card((0, 0, .006), R * .70, R * .70, crop(), d=.003, color='paper'); marks(s, R)
    with s.at(pos):
        for n, c, L in hands: a = 2 * math.pi * n / 19; d = V(math.sin(a), math.cos(a), 0); s.rod(V(0, 0, .035), d * R * L + V(0, 0, .035), .020, c, rough=.35); s.add('ball', d * R * L + V(0, 0, .035), (.036, .036, .030), c, rough=.35)
        s.add('ball', (0, 0, .035), (.045, .045, .04), 'brass', mat='metal', rough=.25)
def crop(): return print_('mid', 700, 700, lambda d, w, h: (d.rectangle((0, 0, w, h), fill=(240, 230, 207)), d.text((w / 2, h * .66), 'NINETEEN', font=font('deco', 74), fill=(176, 44, 30), anchor='mm'), d.text((w / 2, h * .76), '十 九 时 钟', font=font('zh', 46), fill=(120, 100, 84), anchor='mm')))
def marks(s, R):
    for i in range(19): a = 2 * math.pi * i / 19; s.card((math.sin(a) * R * .84, math.cos(a) * R * .84, .008), R * .105, R * .105, print_(('h', i), 200, 200, lambda d, w, h, i=i: (d.rectangle((0, 0, w, h), fill=(240, 230, 207)), d.text((w / 2, h / 2), str(i or 19), font=font('slab', 118), fill=(46, 32, 24), anchor='mm'))), d=.003)
def steps(W_, t, a, b):
    """Which stop of a walk the hand is at, moving quickly and waiting between moves."""
    n = len(W_) - 1; u = min(max((t - a) / (b - a), 0), 1) * n; k = min(int(u), n); v = ss(.55, 1., u - k) if k < n else 0; p, q = W_[k], W_[min(k + 1, n)]; q = q if q > p else q + 19; return p + (q - p) * v, k
def clock(s_, t):
    c = s_.c; T1, T2, T3, T4, T5, T6 = c(1), c(2) - .2, c(3) - .2, c(4) - .1, c(5) - .1, c(6) - .2; s = stage(t, lit=False)
    big_ = ss(c(6, 2) - .3, c(6, 2) + .5, t); H_, eq, eqb = [], '', ''; seq = lambda W_, k: ' → '.join(map(str, W_[:k + 1]))
    if t < T2: p, k = steps(Q.OUT_A[:7], t, c(1, 1) + .2, T2 - .3); H_ = [(p, 'coral', .62)]; eq = seq(Q.OUT_A[:7], k) if t > c(1, 1) else ''
    elif t < T3: p, k = steps(Q.OUT_A, t, T2 + .3, c(2, 1) - .3); q, j = steps(Q.OUT_B, t, c(2, 1), c(2, 2) - .1); H_ = [(p, 'red', .62)] + ([(q, 'green', .48)] if t > c(2, 1) - .1 else []); eq = seq(Q.OUT_A, k); eqb = seq(Q.OUT_B, j) if t > c(2, 1) - .1 else ''
    elif t < T6: p, k = steps(Q.END_A, t, T3 + 1.6, T4 - .2); q, j = steps(Q.END_B, t, T4 + .5, T5 - .1); H_ = [(p, 'red', .62)] + ([(q, 'green', .48)] if t > T4 else []); eq = seq(Q.END_A, k); eqb = seq(Q.END_B, j) if t > T4 else ''
    else: p = 14 * 0 + (int((t - T6) * 9) * 2 ** 1) % 19; H_ = [(p, 'tan', .62)]
    R = .56; big_ < 1 and clockface(s, (0, .74 - 2.0 * big_, -.32), R, H_)
    if big_ > 0:
        n = str(Q.big()); L = [n[i:i + 44] for i in range(0, len(n), 44)]; s.card((0, lerp(2.2, .62, big_), -.10), .98, .52, note('big', [('a real clock has this many hours  ·  真正的钟，小时数是', 'zh', 40, 750, 46, RED, 'mm')] + [(l, 'mono', 54, 750, 104 + 48 * i, INK, 'mm') for i, l in enumerate(L)], 1500, 800), rx(-.05))
    for tx, y, col, nm in ((eq, .085, RED, 'a'), (eqb, .245, GREEN, 'b')):
        if tx and big_ == 0: s.card((0, y if eqb else .13, .42), .98 if len(tx) > 26 else .72, .066, note((nm, tx), [(tx, 'zh', 66 if len(tx) < 40 else 58, 750, 46, col, 'mm')], 1500, 100), rx(-.12))
    joy = t > T5 and t < T6; sa = 'shout' if c(2, 2) < t < T3 else ''; j1 = bump((t - T5) % .5, 0, .5, .12) * joy + talk(t, c(2, 2), T3 - .3); j2 = bump((t - T5 - .25) % .5, 0, .5, .12) * joy + talk(t, c(2, 2) + .4, T3 - .3)
    alice(s, (-1.13, 0, .0), .45, (.7, .5), blink(t), hop=j1); eves = t > T6
    if not eves: bob(s, (1.13, 0, .0), -.45, (-.7, .5), blink(t, 1), hop=j2)
    else: evewrites(s, (1.12, 0, .05), -.5, t * 2.5, (-.7, .6 if big_ < .5 else .3), 1.0, 2.2, True)
    for sd, n, on, col in ((-1, 14, c(2, 2) < t, 'a'), (1, 15, c(2, 2) + .5 < t, 'b')):
        if on and t < T5: u = ss(c(2, 2), c(2, 2) + .4, t); s.card((sd * 1.13, .98, -.05), .13 * u + .001, .10 * u + .001, note(('out', n), [(str(n), 'slab', 180, 200, 150, RED if sd < 0 else GREEN, 'mm')], 400, 300), rz(-sd * .08))
        if joy: s.card((sd * 1.13, 1.0, -.05), .16, .13, note(('sec', sd), [('13', 'slab', 200, 200, 150, INK, 'mm')], 400, 300, bg=(255, 224, 130)), rz(-sd * .08 + .05 * math.sin(t * 6)))
    return out(s, t, cam((0, .60, float(keys(t, (0, 2.6), (T1, 2.75), (T2, 2.95)))), (0, .52, 0), 32), focus=2.75)
def history(s_, t):
    s = stage(t, lit=False); c1, c2 = s_.c(1) - .2, s_.c(2) - .1
    if t < c1:
        def f(d, w, h): d.rectangle((0, 0, w, h), fill=(238, 232, 216)); d.text((w / 2, 74), 'The Open Secret', font=font('deco', 92), fill=INK, anchor='mm'); d.line((40, 130, w - 40, 130), fill=INK, width=5); d.text((w / 2, 168), 'NOVEMBER 1976', font=font('slab', 34), fill=GREY, anchor='mm'); d.text((w / 2, 282), 'STRANGERS CAN', font=font('slab', 104), fill=INK, anchor='mm'); d.text((w / 2, 392), 'SHARE A SECRET', font=font('slab', 104), fill=INK, anchor='mm'); d.text((w / 2, 484), '陌生人也能共有秘密', font=font('zh', 60), fill=INK, anchor='mm'); [d.text((w * (.2 + .3 * i), 590), n, font=font('slab', 46), fill=RED, anchor='mm') for i, n in enumerate(('W. Diffie', 'M. Hellman', 'R. Merkle'))]; [d.line((60 + 320 * k, 650 + 26 * j, 320 + 320 * k, 650 + 26 * j), fill=(170, 160, 146), width=7) for k in range(3) for j in range(6)]
        u = ss(0, .9, t); s.card((0, lerp(1.8, .56, u), .05), .56, .52, print_('news', 1000, 860, f), rz((1 - u) * 5 * math.pi - .03) @ rx(-.06)); sen = t > s_.c(0, 2); alice(s, A0, .5, (.8, .2), blink(t), hop=bump(t % .45, 0, .45, .12) * sen); bob(s, B0, -.5, (-.8, .2), blink(t, 1), hop=bump((t + .2) % .45, 0, .45, .12) * sen); return out(s, t, cam((0, .56, 2.75), (0, .48, 0), 32), focus=2.65)
    yr = lerp(1973, 1997, ss(s_.c(2, 1) - .2, s_.e(2) - .4, t)); op = ss(s_.e(2) - .3, s_.e(2) + .4, t)
    def env_(d, w, h): d.rectangle((0, 0, w, h), fill=(206, 170, 112)); d.line((0, 0, w / 2, h * .42, w, 0), fill=(150, 116, 70), width=6); d.text((w / 2, h * .62), 'J. Ellis   C. Cocks   M. Williamson', font=font('mono', 44), fill=INK, anchor='mm'); d.rectangle((w * .24, h * .74, w * .76, h * .93), outline=RED, width=8); d.text((w / 2, h * .835), 'TOP SECRET  绝密', font=font('zh', 60), fill=RED, anchor='mm')
    s.add('box', (0, .30, -.18), (.92, .30, .24), 'grey', r=.02, mat='metal', rough=.45); [(s.add('box', (x, .30, .07 + (.22 * op if i == 1 else 0)), (.27, .25, .02), 'steel', r=.01, mat='metal', rough=.4), s.add('box', (x, .34, .10 + (.22 * op if i == 1 else 0)), (.08, .015, .015), 'dark', r=.005)) for i, x in enumerate((-.60, 0, .60))]
    s.card((0, lerp(.92, 1.0, op) if t < c2 else .93 + .10 * op, -.05), .46, .27, print_('envl', 1000, 600, env_), rx(-.08)); s.card((1.13, .22, .30), .20, .17, note(('yr', int(yr)), [(str(int(yr)), 'slab', 150, 250, 200, INK, 'mm'), ('YEAR 年', 'zh', 44, 250, 70, RED, 'mm')], 500, 340), rx(-.12)); padlock(s, (0, .20, .13 + .22 * op), .9, op)
    eve(s, (-1.18, 0, .06), .55, (.8, .3), blink(t), horn=-.75, lean=-.12 - .03 * math.sin(t * 2)); return out(s, t, cam((0, .58, 2.85), (0, .52, 0), 32), focus=2.7)
def locks(s_, t):
    s = stage(t, lit=False); c = s_.c; c1, c2, c3 = c(1) - .2, c(2) - .2, c(3) - .1
    if t < c1:
        n = 9
        for i in range(n): u = ss(c(0, 1) - .2 + .12 * i, c(0, 1) + .4 + .12 * i, t); tx = V(-1.2 + 2.4 * i / (n - 1), .0, .46 - .16 * (i % 2)); p = lerp(V(-.75, .28, .1), tx, u) + V(0, .5 * math.sin(math.pi * u), 0); snap = i in (2, 5, 7) and t > c(0, 2) + .3 * (i % 3); u > 0 and padlock(s, p + V(0, .068, 0), .95, 0. if snap else 1., rot=ry(.2 * math.sin(i * 3)))
        alice(s, (-1.02, 0, -.25), .4, (.5, -.3), blink(t), hands=(None, (.36, .52, .24)) if t > c(0, 3 if len(s_.lines[0]['caps']) > 3 else 2) else None); t > c(0, 2) + 1.4 and key(s, (-.68, .52 + .02 * math.sin(t * 5), .06), 1.3); [nosy(s, i, (x, -.02, -.84), 1., (0, -.8), t) for i, x in ((1, -.35), (2, .55), (4, 1.45))]; bob(s, (1.0, 0, -.28), -.4, (-.4, -.5), blink(t, 1)); eve(s, (.12, 0, -.80), 0, (0, -.8), blink(t, 2)); return out(s, t, cam((0, .66, 2.95), (0, .32, 0), 32), focus=2.65)
    if t < c2:
        v = c(1, 1) + .2; bk = c(1, 1) + 1.4; un = ss(bk + .2, bk + .7, t); j = .05 * math.sin(t * 24) * (t > bk + .3); lab = lambda n: note(('L', n), [(n, 'slab', 210, 300, 130, INK, 'mm')], 600, 260, bg=(236, 196, 110)); [block(s, (x, .16 + .0 * un, .1), ch, .15) for x, ch in ((-1.0, '7'), (-.46, '3'))]; [s.add('box', (-.73, .16, .1), (.075, .016, .016), 'cream', rz(a), r=.006) for a in (.78, -.78)]; [s.add('box', (-.16, .16 + y, .1), (.075, .016, .016), 'cream', r=.006) for y in (-.04, .04)]; padlock(s, (.40, .26, .1), 2.5, 0., face=lab('21'), rot=rz(j)); s.add('box', (1.02, .30, .05), (.10, .03, .03), 'coral', rz(.78), r=.01); evewrites(s, (1.15, 0, -.35), -.5, 2., (-.8, 0), 1., 2.2, False); return out(s, t, cam((0, .5, 2.7), (.05, .32, 0), 32), focus=2.6)
    lab = note(('L', '8051'), [('8,051', 'slab', 190, 300, 130, INK, 'mm')], 600, 260, bg=(236, 196, 110)); sol = ss(c3, c3 + .5, t); th = t < c3; padlock(s, (0, .40 + .02 * math.sin(t * 2), -.05), 3.3, ss(c3 + .3, c3 + .8, t), face=lab)
    alice(s, A0 + V(-.05, 0, -.1), .45, (.4 * math.sin(t * 1.9), .9) if th else (.7, 0), blink(t), hop=0 if th else bump((t - c3) % .5, 0, .5, .08) * (t < c3 + 1.6), hands=(None, (.12, .22, .20)) if th else None); bob(s, B0 + V(.05, 0, -.1), -.45, (-.5 * math.sin(t * 1.4), .9) if th else (-.7, 0), blink(t, 1), lean=.05 * math.sin(t * 1.4) * th); sol > 0 and [block(s, (sd * .52 + dx, .12 + .9 * (1 - sol), .42), ch, .085, fill=(214, 238, 200)) for sd, n in ((-1, '83'), (1, '97')) for dx, ch in ((-.09, n[0]), (.09, n[1]))]
    if th and t > c(2) + 1.4: u = min((t - c(2) - 1.4) / 4.2, 1); a = u * 2 * math.pi; s.add('cone', (.0, 1.17, -.3), (.12, .015, .12), 'cream', rx(math.pi / 2), r=.005); s.rod((0, 1.17, -.27), (.09 * math.sin(a), 1.17 + .09 * math.cos(a), -.27), .010, 'red')
    return out(s, t, cam((0, .60, 2.75), (0, .47, 0), 32), focus=2.7)
def who(s_, t):
    s = stage(t, lit=t < s_.c(2) - .2, lampz=-.42); c1, c2 = s_.c(1) - .1, s_.c(2) - .2
    if t < c2:
        down = ss(c1, c1 + .35, t); alice(s, A0, .55, (.9, .1) if t < s_.c(0, 2) else (0, 0) if t < c1 else (.9, .2), blink(t), hop=bump(t, c1 + .4, .4, .16))
        eve(s, B0 + V(-.05, 0, 0), -.55, (-.9, .1) if t < c1 + 1.2 else (0, 0), blink(t, 1), hat=False, coat='green', horn=2.0, hands=((-.22, .32, .24), (.10, .30, .28))); 
        with s.at(B0 + V(-.05, 0, 0), ry(-.55)): s.add('cone', (0, .73, 0), (.120, .095, .102), 'cream', r=.02, rough=.35); s.add('arch', (.125, .735, 0), (.05, .02, .014), 'cream', rz(-math.pi / 2)); moustache(s, (0, .505, .125), .9)
        pg = note('paper', [('EVENING NEWS', 'deco', 74, 400, 70, INK, 'mm')] + [('―' * 13, 'slab', 44, 400, 150 + 52 * i, GREY, 'mm') for i in range(8)], 800, 600); s.card(V(.80, lerp(.50, -.55, down), .28), .40, .36, pg, ry(-.45) @ rx(-.1 - down)); return out(s, t, cam((0, .55, lerp(2.75, 2.45, down)), (lerp(0, .25, down), .42, 0), 32), focus=2.55)
    v = s_.c(2, 1); br = s_.c(2, 2) - .2
    if t < br:
        h = float(keys(t, (v - .1, .95), (v + .35, .36), (v + .7, .36), (v + 1.2, .9))); s.card((0, .012, .30), .52, .30, note('letter', [('I am Bob.', 'hand', 120, 330, 170, BLUE, 'mm'), ('我是鲍勃。', 'zh', 60, 330, 290, BLUE, 'mm')], 1000, 560), rx(-math.pi / 2), d=.008)
        if t > v + .4: s.add('cone', (.26, .026, .30), (.115, .012, .115), 'red', r=.01, mat='gloss', rough=.25); s.card((.26, .041, .30), .062, .062, note('B', [('B', 'deco', 260, 150, 160, (250, 220, 200), 'mm')], 300, 300, bg=(150, 40, 30)), rx(-math.pi / 2), color='red', d=.003)
        s.rod((.26, h - .28, .30), (.26, h - .05, .30), .045, 'walnut', mat='wood'); s.add('cone', (.26, h - .30, .30), (.10, .02, .10), 'brass', r=.008, mat='metal'); s.add('ball', (.26, h, .30), (.07, .07, .07), 'walnut', mat='wood'); bob(s, (.55, 0, -.30), -.25, (-.3, -.8), blink(t)); alice(s, (-.70, 0, -.25), .35, (.4, -.7), blink(t, 1)); return out(s, t, cam((0, 1.05, 2.35), (0, .28, .05), 32), focus=2.2)
    def bar(d, w, h): d.rounded_rectangle((0, 0, w, h), 40, fill=(250, 250, 250)); d.arc((74, 44, 126, 104), 180, 360, fill=(60, 60, 60), width=10); d.rounded_rectangle((62, 76, 138, 136), 10, fill=(60, 60, 60)); d.text((180, h / 2), 'https://socks.example', font=font('slab', 74), fill=(50, 50, 50), anchor='lm')
    s.card((0, .72, -.05), 1.0, .125, print_('bar', 1440, 180, bar), rx(-.05), color='white'); g = ss(br + 1.6, br + 2.1, t); s.add('ring', (-.86, .72, .0), (.15 * g + .01, 0, .012), 'red', rx(math.pi / 2)); socks(s, (0, .06, .25), t, 1.1); alice(s, (-1.0, 0, -.2), .45, (.4, .6), blink(t)); bob(s, (1.0, 0, -.2), -.45, (-.4, .6), blink(t, 1)); return out(s, t, cam((0, .56, 2.75), (0, .45, 0), 32), focus=2.65)
def machine(s, pos, k, t):
    """A quantum computer hangs like a chandelier."""
    with s.at(pos, ry(.2 * t), k):
        for i, (y, r) in enumerate(((0, .42), (-.22, .36), (-.42, .29), (-.60, .22), (-.76, .15))): s.add('cone', (0, y, 0), (r, .016, r), 'gold', r=.006, mat='metal', rough=.2); [s.rod((r * .8 * math.cos(a), y, r * .8 * math.sin(a)), (r * .72 * math.cos(a), y - (.2, .2, .18, .16, .1)[i], r * .72 * math.sin(a)), .010, 'brass', mat='metal', rough=.2) for a in np.linspace(0, 2 * math.pi, 7)[:-1]]
        s.add('cone', (0, -.94, 0), (.07, .09, .09), 'steel', r=.01, mat='metal', rough=.2); s.rod((0, .02, 0), (0, .8, 0), .03, 'steel', mat='metal')
def quantum(s_, t):
    s = stage(t, lit=False); c1, c2, c3 = s_.c(1) - .2, s_.c(2) - .2, s_.c(3) - .15; d = ss(.1, 1.8, t)
    if t < c2:
        e = ss(c1, c1 + .5, t); n = 11 if t > c1 else 0; machine(s, (-.25 * e, lerp(2.3, 1.52, d), -.35), .95, t); g = t > s_.c(0, 1) and t < c1
        if e < .5: alice(s, A0, .5, (.6, .8), blink(t), lean=.06 * math.sin(t * 21) * (d < 1)); bob(s, B0, -.5, (-.6, .8), blink(t, 1), lean=-.06 * math.sin(t * 21) * (d < 1)); g and s.card((0, .30, .30), .42, .12, note('small', [('not big enough yet', 'slab', 66, 400, 70, INK, 'mm'), ('还不够大', 'zh', 58, 400, 160, RED, 'mm')], 800, 230), rx(-.12))
        else: [s.add('box', (.62 + .012 * math.sin(i * 5), .035 + i * .060, .12), (.17, .027, .13), ('blue', 'wine', 'pine', 'tan')[i % 4], ry(.25 * math.sin(i * 2.7)), r=.008, mat='leather') for i in range(min(int((t - c1 - .2) / .10), 11))]; eve(s, (1.12, 0, -.05), -.55, (-.6, .5) if (t * .7) % 2 < 1.2 else (-.5, .9), blink(t), horn=2.2, hands=((-.38, .44, .24), None)); alice(s, A0, .5, (.9, .1), blink(t))
        return out(s, t, cam((0, .66, 3.0), (0, .56, 0), 32), focus=2.9)
    if t < c3 + .1 or True:
        for i in range(5):
            u = min(max((t - c2 - .5 - .32 * i) / .5, 0), 1); x = -.80 + .40 * i; a = u < .5; y = .068 * 2 + .10 * math.sin(math.pi * u); rot = ry(math.pi * 2 * u)
            if a: padlock(s, (x, y, .22), 1.5, rot=rot)
            else: s.add('arch', (x, y + .20, .22), (.105, .06, .028), 'steel', rot, mat='metal', rough=.2); s.add('box', (x, y + .02, .22), (.15, .14, .08), 'blue', rot, r=.05, mat='gloss', rough=.18); [s.add('ball', V(x, y + .02, .22) + rot @ V(.065 * (p % 3 - 1), .06 * (p // 3 - 1), .082), (.012, .012, .008), 'gold', mat='metal') for p in range(9)]
        y4 = ss(s_.c(2, 1), s_.c(2, 1) + .4, t); y4 > 0 and s.card((0, lerp(1.8, .92, y4), -.25), .30, .15, note('2024', [('2024', 'slab', 190, 300, 150, RED, 'mm')], 600, 300), rx(-.05)); st = t > c3; lk = (0, .0) if st else (0, -.5); alice(s, (-1.18, 0, -.25), .5 if not st else .15, (.6, -.4) if not st else (.1 + .6 * (1.0 < t - c3 < 1.7), 0), blink(t)); bob(s, (1.18, 0, -.25), -.5 if not st else -.15, (-.6, -.4) if not st else (-.1 - .6 * (1.0 < t - c3 < 1.7), 0), blink(t, 1)); eve(s, (.46, 0, -.75), -.05, lk, blink(t, 2), horn=.6); return out(s, t, cam((0, .60, lerp(2.95, 2.7, ss(c3, c3 + 2, t))), (0, .40, 0), 32), focus=2.8)
def end(s_, t):
    c1, c2 = s_.c(1) - .2, s_.c(2) - .2; s = stage(t, lit=False); go = ss(s_.c(0, 1) + .8, c1 + .4, t); n = 11
    if go < 1: j = bump(t % .4, 0, .4, .09) * (go > 0); alice(s, lerp(A0 + V(.25, 0, 0), V(-2.3, 0, .1), go), .55 - 1.6 * (go > .02), (.8, 0), blink(t), hop=j); bob(s, lerp(B0 - V(.35, 0, 0), V(-1.7, 0, .15), go), -.55 - .8 * (go > .02), (-.8, 0), blink(t, 1), hop=j); bx = lerp(V(-.02, 0, .15), V(-2.0, .2, .3), go); s.add('box', bx + V(0, .10, 0), (.13, .10, .10), 'gold', r=.02, mat='metal', rough=.25); s.add('box', bx + V(0, .10, 0), (.136, .012, .106), 'wine', r=.004); s.add('box', bx + V(0, .10, 0), (.012, .106, .106), 'wine', r=.004)
    [s.add('box', (.40 + .014 * math.sin(i * 5), .038 + i * .064, .06), (.19, .029, .145), ('blue', 'wine', 'pine', 'tan')[i % 4], ry(.22 * math.sin(i * 2.7)), r=.008, mat='leather') for i in range(n)] if t > c1 - .6 else None
    dr = ss(c2 + .8, c2 + 2.6, t); eve(s, (.98, 0, -.08), -.40 + .30 * ss(c2, c2 + .5, t), (-.9, -.1) if t < c1 else (-.5, -.4) if t < c2 else (0, -.05 - .4 * dr), blink(t), horn=2.0 - .5 * dr, hop=bump(t, c2 + .1, .4, .05), hands=((-.40, .52, .24), None) if t > c1 else None, lean=-.05 * dr)
    spd = 1 - ss(0, 3.2, t); r = s_.start * RIDE + RIDE * (min(t, 3.2) - min(t, 3.2) ** 2 / 6.4) if t < 3.2 else s_.start * RIDE + RIDE * 1.6; q = out(s, t, cam((lerp(0, .45, ss(c1, c2, t)), .56, float(keys(t, (0, 2.8), (c1, 2.75), (c2, 2.3), (s_.dur, 2.05)))), (lerp(0, .62, ss(c1, c2, t)), .42, 0), 32), focus=2.4); q['ride'] = r; q['winC'] = V(.22, .30, .55) + V(.65, .45, .15) * ss(1.5, 3.4, t); return q
def credit(s_, t):
    s = stage(t, lit=False); L = ('This video was created', 'by Uio and Claude.', '', 'Thanks for watching!'); n = int(max(t - .6, 0) * 17); shown = []
    for l in L: shown.append(l[:max(n, 0)]); n -= len(l)
    pg = note(('cr', tuple(shown)), [(l, 'hand', 116, 90, 190 + 128 * i, BLUE, 'lm') for i, l in enumerate(shown)], 1080, 760); s.card((-.16, .50, .10), .66, .46, pg, rx(-.12) @ rz(.02)); s.add('box', (-.16, .50, .075), (.70, .50, .02), 'black', rx(-.12) @ rz(.02), r=.02, mat='leather'); [s.add('ring', (-.16 + x, .965, .05), (.035, 0, .009), 'steel', rz(math.pi / 2), mat='metal') for x in np.linspace(-.56, .56, 10)]
    eve(s, (.98, 0, -.02), -.45, (-.8, .3) if t < 5 else (0, .05), blink(t), horn=2.0, hands=((-.28, .48 + .02 * math.sin(t * 25) * (t < 4.6), .30), None)); return out(s, t, cam((.08, .56, 2.55), (.08, .47, 0), 32), focus=2.4)
SCENES = dict(hook=hook, title=title, eve=eve_, caesar=caesar, count=count, pad=pad, problem=problem, paint=paint, clock=clock, history=history, locks=locks, who=who, quantum=quantum, end=end, credit=credit)
