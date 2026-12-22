"""The world is one strip, 24,000 units long, and its ends meet. The kitchen and the brother's room share a wall."""
from gouache import *
P = 24000; G = 470      # the ground
r_ = lambda *a: np.random.default_rng([abs(int(v)) % 99991 for v in a])
def eyes(b, x, y, k=1., look=(0, 0), blink=False, gap=13):
    for sd in (-1, 1):
        if blink: b.line([(x + sd * gap * k - 7 * k, y), (x + sd * gap * k + 7 * k, y)], 'ink', 3.5 * k)
        else: b.oval(x + sd * gap * k, y, 10 * k, 12 * k, 'white'); b.oval(x + (sd * gap + look[0] * 4.5) * k, y + look[1] * 5 * k, 5 * k, 6 * k, 'ink')
PC = {1: 'yellow', 2: 'pink', 3: 'mint', 4: 'orange'}
def packet(b, n, x, y, t, k=1., run=1., look=(.8, 0), rot=0., legs=True, sad=0.):
    """An envelope with a number, eyes and somewhere to go."""
    ph = t * 13 + n * 1.7; y -= abs(math.sin(ph)) * 9 * run * k; b.c.save(); b.c.translate(x, y); b.c.scale(k, k); b.c.rotate(math.degrees(rot + .06 * math.sin(ph) * run))
    if legs: [b.line([(sd * 20, 22), (sd * 20 + 15 * math.sin(ph + (sd > 0) * math.pi) * run, 40), (sd * 20 + 21 * math.sin(ph + (sd > 0) * math.pi) * run + 7, 46)], 'ink', 5) for sd in (-1, 1)]
    b.box(-56, -38, 112, 66, PC.get(n, 'cream'), 7); b.line([(-54, -35), (0, 4), (54, -35)], 'ink', 3.5, .55); b.box(-56, -38, 112, 66, 'ink', 7, .75, line=3.5); eyes(b, 0, -6, .95, look, (t + n * .9) % 3.3 < .12); b.box(28, 4, 24, 20, 'white', 3); b.text(str(n), 40, 21, 21, 'red'); sad and b.line([(-9, 16), (0, 12), (9, 16)], 'ink', 3); b.c.restore()
def person(b, x, y, t, who='mia', phone=0., look=(0, 0), sit=False, talk=0., k=1.):
    """Mia has a bun and a yellow jumper; her brother has headphones and no hurry."""
    c, hair, leg = ('yellow', 'dark', 'navy') if who == 'mia' else ('teal', 'brown', 'plum'); b.c.save(); b.c.translate(x, y); b.c.scale(k, k); br = 2 * math.sin(t * 2)
    if sit: b.line([(-10, -70), (58, -66), (60, 0)], leg, 30); b.line([(60, 0), (84, 0)], 'ink', 13)
    else: [b.line([(sd * 17, -84), (sd * 19, 0), (sd * 19 + 16, 0)], leg, 25) for sd in (-1, 1)]
    b.box(-42, -190 + br, 84, 124, c, 30); b.oval(0, -236 + br, 41, 45, 'skin'); (b.oval(0, -264 + br, 43, 26, hair), b.oval(-12, -304 + br, 21, 20, hair), b.oval(-35, -240 + br, 9, 26, hair)) if who == 'mia' else (b.oval(0, -268 + br, 44, 22, hair), b.line([(-41, -240 + br), (-30, -284 + br), (30, -284 + br), (41, -240 + br)], 'ink', 8), b.oval(-41, -234 + br, 10, 17, 'red'), b.oval(41, -234 + br, 10, 17, 'red')); eyes(b, 6, -238 + br, .72, look, t % 4.1 < .13); b.oval(8, -212 + br, 8, 2 + 7 * talk * abs(math.sin(t * 12)), 'brick'); hx, hy = 62, lerp(-110, -168, phone); b.line([(30, -160 + br), (54, -118), (hx, hy)], c, 22); b.oval(hx, hy, 11, 11, 'skin')
    if phone > .02: b.box(hx - 4, hy - 46, 32, 56, 'ink', 6); b.box(hx, hy - 41, 24, 44, 'lamp', 3)
    b.c.restore()
def router(b, x, y, t, k=1., look=(0, 0), arm=0., col='blue', say=None, sleep=False):
    """A box with two aerials and a job."""
    b.c.save(); b.c.translate(x, y); b.c.scale(k, k); [b.line([(sd * 38, -78), (sd * 52, -140)], 'ink', 7) for sd in (-1, 1)]; [b.oval(sd * 52, -142, 8, 8, 'red') for sd in (-1, 1)]; b.box(-70, -88, 140, 88, col, 14); [b.oval(-46 + 18 * i, -16, 5, 5, 'lamp' if int(t * 5 + i * 1.7) % 3 else 'dark') for i in range(6)]; eyes(b, 0, -56, 1.25, look, sleep or (t + x * .01) % 3.7 < .12); a = arm; b.line([(66, -44), (100, -44 - 40 * a), (140, -44 - 66 * a)], 'ink', 8); b.oval(144, -44 - 68 * a, 11, 11, 'cream')
    if say: L = max(26 * len(say[0]) * .62, 200); b.box(-L / 2, -262, L, 92, 'white', 22); b.poly([(-14, -174), (22, -174), (4, -146)], 'white'); b.text(say[0], 0, -218, 34); b.text(say[1], 0, -184, 27, 'brick', 'zh')
    b.c.restore()
def cloud(b, x, y, k=1.): [b.oval(x + dx * k, y + dy * k, rr * k * 1.2, rr * k * .8, 'white', .92) for dx, dy, rr in ((-60, 10, 40), (0, -8, 58), (62, 8, 44), (20, 18, 50))]
def fish(b, x, y, t, k=1., c='orange', flip=False, look=(0, 0), bored=0.):
    b.c.save(); b.c.translate(x, y); b.c.scale(-k if flip else k, k); w = 9 * math.sin(t * 7 + x * .01); b.poly([(-48, 0), (-86, -26 + w), (-78, 0), (-86, 26 + w)], c); b.oval(0, 0, 58, 32, c); b.poly([(-10, -28), (14, -50), (24, -26)], c); b.oval(28, -6, 13, 13, 'white'); b.oval(30 + look[0] * 5, -5 + look[1] * 5, 6, 7, 'ink'); bored and b.box(14, -21, 29, 11, c, 2); b.line([(44, 13), (34, 14 + 4 * bored)], 'ink', 3.5); b.c.restore()
def ground(b, a, z):
    """Sky, soil and everything that doesn't move. x runs on past the seam, so both sides of it can be painted."""
    b.box(a - 50, -400, z - a + 100, 1600, 'sky', 0)
    for i in range(int(a // 700) - 1, int(z // 700) + 2): q = r_(i % 34, 5); cloud(b, i * 700 + 300 * q.random(), 90 + 110 * q.random(), .55 + .5 * q.random())
def sea_floor(x): u = (x - 7000) / 6000; return 492 + 408 * (ss(0, .18, u) - ss(.84, 1., u)) + 16 * math.sin(x * .004) + 9 * math.sin(x * .011)
def cable(x):
    """The road that the envelopes take: its height at every place."""
    x %= P
    if x < 1700: return 640
    if x < 1980: return lerp(640, 700, ss(1700, 1980, x))
    if x < 6600: return 700 + 8 * math.sin(x * .006)
    if x < 7100: return lerp(700, sea_floor(7100) - 6, ss(6600, 7100, x))
    if x < 13000: return sea_floor(x) - 6
    if x < 13500: return lerp(sea_floor(13000) - 6, 700, ss(13000, 13500, x))
    if x < 23700: return 700 + 8 * math.sin(x * .006)
    return lerp(700, 640, ss(23700, 24000, x))
def land(b, a, z, x0, x1, c='green', under='soil', under2='soil2'):
    x0, x1 = max(x0, a - 40), min(x1, z + 40)
    if x1 <= x0: return
    X = np.arange(x0, x1 + 39, 40); b.poly([*((x, G + 4 * math.sin(x * .01)) for x in X), (X[-1], 1200), (X[0], 1200)], under); b.poly([*((x, 860 + 24 * math.sin(x * .0045) + 10 * math.sin(x * .013)) for x in X), (X[-1], 1200), (X[0], 1200)], under2); b.poly([*((x, G + 4 * math.sin(x * .01)) for x in X), *((x, G + 26 + 5 * math.sin(x * .03)) for x in X[::-1])], c)
    for i in range(int(x0 // 130), int(x1 // 130) + 1): q = r_(i, 9); x0 < i * 130 < x1 and b.oval(i * 130 + 90 * q.random(), 540 + 420 * q.random(), 9 + 17 * q.random(), 7 + 9 * q.random(), 'stone', .55)
def pipe(b, a, z, x0, x1, c='stone', w=88):
    x0, x1 = max(x0, a - 60), min(x1, z + 60)
    if x1 > x0: X = np.arange(x0, x1 + 29, 30); Q = [(x, cable(x) + 12) for x in X]; b.line(Q, 'ink', w + 10, .8); b.line(Q, 'dark', w); b.line([(x, y + w * .30) for x, y in Q], c, 14, .7)
def house(b, x, w, h, c, roof='brick', seed=0, lit=.4):
    q = r_(seed, 3); b.box(x, G - h, w, h + 6, c, 4); b.poly([(x - 18, G - h + 4), (x + w / 2, G - h - 70 - 40 * q.random()), (x + w + 18, G - h + 4)], roof) if h < 260 else b.box(x - 10, G - h - 18, w + 20, 24, roof, 4); n, m = max(int(w // 70), 1), max(int(h // 86), 1); [b.box(x + (i + .5) * w / n - 18, G - h + 26 + j * 84, 36, 48, 'lamp' if q.random() < lit else 'navy', 4) for i in range(n) for j in range(m)]
def wrap(a, z, x0, x1):
    """The places where a part of the strip has to be painted, before and after the seam."""
    return [k * P for k in (-1, 0, 1) if x1 + k * P > a and x0 + k * P < z]
