"""The cast, each drawn facing left, which is west. The origin is between the feet; a grown figure is about 400 high."""
from press import *
pi = math.pi; sin, cos = math.sin, math.cos
def curl(b, x, y, r, flip=1, w=4): b.ink([(x + flip * r * (1 - i / 16) * cos(i * .55 + 2.6), y + r * (1 - i / 16) * sin(i * .55 + 2.6)) for i in range(15)], w)
def cloud(b, x, y, k=1., col=None, tail=1, w=4.5):
    """An auspicious cloud: a cluster of curls with a tail."""
    with b.at(x, y, k * (1 if tail > 0 else -1), k):
        b.shape([(-150, 14), (-160, -24), (-118, -46), (-84, -34), (-66, -84), (-8, -96), (34, -66), (52, -40), (98, -58), (140, -30), (150, 0), (240, 4), (330, 26), (230, 34), (120, 40), (0, 42), (-100, 40)], col, w); curl(b, -112, -6, 26, 1, w * .8); curl(b, -20, -42, 40, 1, w * .8); curl(b, 92, -14, 28, -1, w * .8); b.ink([(150, 14), (220, 16), (290, 25)], w * .7)
def hill(b, x, y, w_, h_, col='green', seed=0, lines=True):
    R = np.random.default_rng(seed + 3); n = 5; P = [(x - w_ / 2, y + 40), (x - w_ * .42, y - h_ * .25)]; P += [(x + w_ * (i / n - .5) * .72, y - h_ * (.55 + .45 * sin(pi * (i + .5) / n)) * R.uniform(.86, 1.1)) for i in range(n)]; P += [(x + w_ * .42, y - h_ * .22), (x + w_ / 2, y + 40)]; b.shape(P, col, 5)
    if lines: [b.ink([(px, py + 26), (px - 14, py + 26 + h_ * .16), (px + 6, py + 26 + h_ * .34)], 3.2) for px, py in P[2:-2]]
def flame(b, x, y, k=1., t=0., col='red', seed=0):
    u = sin(t * 9 + seed * 1.9) * 9; q = sin(t * 7 + seed) * 7
    with b.at(x, y, k): b.shape([(-46, 0), (-58, -44), (-26, -72 + q), (-34, -118 + u), (-6 + u, -170 - q), (10, -112), (30 - u, -138 + u), (40, -70), (54, -38), (44, 0)], col, 4); b.shape([(-20, 0), (-24, -30), (-4 + u * .4, -78 + q), (14, -44), (22, 0)], 'yellow', 3)
def waves(b, y, t=0., rows=4, col='blue', x0=0, x1=1920, r=64):
    """Water, drawn as scales, the way old prints do it."""
    b.tint([(x0, y), (x1, y), (x1, 940), (x0, 940)], col, False)
    for j in range(rows):
        for i in range(int((x1 - x0) / (2 * r)) + 2):
            cx = x0 + i * 2 * r + (r if j % 2 else 0) - r + 9 * sin(t * 1.4 + j + i * .3); cy = y + 26 + j * r * .62 + 5 * sin(t * 2 + i * .8 + j); q = [(cx + r * cos(a), cy - r * .8 * sin(a)) for a in np.linspace(0, pi, 11)]; b.shape(q + [(cx - r, cy + 30), (cx + r, cy + 30)], col if (i + j) % 3 else None, 3.4, False); b.ink([(cx + r * .62 * cos(a), cy - r * .48 * sin(a)) for a in np.linspace(.1, pi - .1, 8)], 2.8)
def arm(b, S, Hd, col, bend=20, wide=30, skin=None):
    """A sleeve from the shoulder to the hand."""
    (a, c), (x, y) = S, Hd; dx, dy = x - a, y - c; L = max(math.hypot(dx, dy), 1); nx, ny = -dy / L, dx / L; m = ((a + x) / 2 + nx * bend, (c + y) / 2 + ny * bend); b.oval(x + dx / L * 12, y + dy / L * 12, 13, 13, skin, 4)
    b.shape([(a + nx * 20, c + ny * 20), (m[0] + nx * 24, m[1] + ny * 24), (x + nx * wide, y + ny * wide), (x - nx * wide * .7, y - ny * wide * .7), (m[0] - nx * 18, m[1] - ny * 18), (a - nx * 20, c - ny * 20)], col, 4.5); b.ink([(x + nx * wide * .8 - dx / L * 9, y + ny * wide * .8 - dy / L * 9), (x - nx * wide * .5 - dx / L * 9, y - ny * wide * .5 - dy / L * 9)], 3)
def legs(b, ph, col='blue', boot='yellow', k=1., stand=False):
    for s in (1, -1):
        q = sin(ph + (0 if s > 0 else pi)); l = max(cos(ph + (0 if s > 0 else pi)), 0); x, y = (-20 * s if stand else -34 * q * k), (0 if stand else -20 * l * k); b.shape([(-24 + 10 * s, -128), (24 + 10 * s, -128), (x + 24, y - 34), (x - 22, y - 34)], col, 4.5); b.shape([(x + 24, y - 44), (x - 22, y - 44), (x - 30, y - 16), (x - 54, y - 6), (x - 54, y + 4), (x + 24, y + 4)], boot, 4.5)
def ribbon(b, P, col, t, w=16, amp=12):
    n = 9; q = np.array([(np.interp(u, np.linspace(0, 1, len(P)), [p[0] for p in P]), np.interp(u, np.linspace(0, 1, len(P)), [p[1] for p in P]) + amp * u * sin(t * 6 - u * 7)) for u in np.linspace(0, 1, n)]); d = np.gradient(q, axis=0); nn = np.stack([-d[:, 1], d[:, 0]], 1) / np.maximum(np.linalg.norm(d, axis=1), 1)[:, None] * w * np.linspace(.6, 1, n)[:, None]; b.shape([*map(tuple, q + nn), *map(tuple, (q - nn)[::-1])], col, 3.6)
def eyes(b, x, y, d=20, look=(-4, 0), r=7, white=11, lid=0.):
    for s in (-1, 1):
        if lid > .9: b.ink([(x + s * d - 10, y), (x + s * d, y + 5), (x + s * d + 10, y)], 4); continue
        white and b.oval(x + s * d, y, white, white * .86, None, 3); b.oval(x + s * d + look[0], y + look[1], r, r, solid=True)
def mouth(b, x, y, open_=0., w=16, smile=1., col='red'): b.oval(x, y + 3, w * .72, 3 + 13 * open_, col, 3.4) if open_ > .05 else b.ink([(x - w, y - 4 * smile), (x, y + 6 * smile), (x + w, y - 4 * smile)], 4)
def monkey(b, x, y, k=1., t=0., walk=None, face=-1, staff='hold', look=(-4, 0), talk=0., band=True, crown=False, arms=None, squeeze=0., lid=0., brow=0., rot=0., robe='yellow', body=True, smile=1., hat=False):
    with b.at(x, y, k * -face, k, rot):
        if body:
            tail = [(36, -160), (90, -150 + 8 * sin(t * 3)), (120, -200), (104, -250 + 10 * sin(t * 3.3)), (134, -276)]; b.ink(tail, 15); b.shape([(30, -160), (60, -150), (60, -140), (30, -146)], 'yellow', 0)
            if crown: ribbon(b, [(10, -238), (110, -270), (190, -250)], 'red', t)
            else: ribbon(b, [(16, -236), (90, -226), (150, -236)], 'red', t, 12, 10)
            legs(b, walk or 0., 'red', 'blue', 1., walk is None)
            A = arms or [((-26, -222), (-86, -178)), ((30, -222), (66, -168))]; arm(b, *A[1], robe, -16, 24, 'yellow')
            if staff == 'hold': hx, hy = A[1][1]; b.shape([(hx + 40 - 6, hy - 210), (hx + 40 + 6, hy - 208), (hx - 22, hy + 128), (hx - 34, hy + 126)], 'red', 4, False); [b.shape([(hx + 40 - 9 - 62 * u, hy - 212 + 338 * u), (hx + 40 + 9 - 62 * u, hy - 210 + 338 * u), (hx + 34 + 9 - 62 * u, hy - 178 + 330 * u), (hx + 34 - 9 - 62 * u, hy - 180 + 330 * u)], 'yellow', 3.4, False) for u in (0, .93)]
            b.shape([(-42, -246), (42, -246), (52, -170), (66, -92), (0, -78), (-66, -92), (-52, -170)], robe, 5); b.shape([(-54, -150), (54, -150), (72, -84), (30, -92), (0, -76), (-34, -92), (-72, -84)], 'yellow', 4.5, False); [b.ink([(q, -138), (q + 8, -122), (q + 2, -106)], 5) for q in (-44, -20, 6, 30, 48)]; b.rect(-52, -168, 104, 20, 'red', 4); b.ink([(-34, -244), (6, -196), (4, -170)], 4); arm(b, *A[0], robe, 16, 24, 'yellow')
        with b.at(0, -300, 1. - .32 * squeeze, 1. + .2 * squeeze):
            for s in (-1, 1): b.oval(s * 64, -2, 17, 20, 'pink', 4.5)
            if crown: [ribbon(b, [(s * 12, -62), (s * 40 + 10, -150), (s * 110 + 40, -196 + 12 * sin(t * 2 + s)), (s * 170 + 60, -150)], 'red' if s > 0 else 'green', t, 6, 16) for s in (-1, 1)]
            b.shape([(62 * cos(a) * (1.06 if i % 2 else .95), 62 * sin(a) * (1.10 if i % 2 else .98)) for i, a in enumerate(np.linspace(0, 2 * pi, 26, endpoint=False))], 'yellow', 4.5)
            b.shape([(0, -30), (-22, -42), (-48, -26), (-48, 6), (-26, 30), (-20, 52), (0, 58), (20, 52), (26, 30), (48, 6), (48, -26), (22, -42)], 'red', 4); b.shape([(-24, 22), (24, 22), (28, 40), (0, 54), (-28, 40)], None, 3.4)
            eyes(b, 0, -8, 23, look, 7, 14, lid); [b.ink([(s * 40, -34 - 6 * brow), (s * 24, -32 + 5 * brow), (s * 8, -24 + 10 * brow)], 6) for s in (-1, 1)]; b.ink([(-5, 14), (0, 18), (5, 14)], 4); mouth(b, 0, 38, talk, 15, smile)
            if band and not squeeze: b.shape([(-62, -34), (0, -50), (62, -34), (60, -46), (0, -64), (-60, -46)], 'yellow', 4)
            if squeeze: b.shape([(-60, -30), (0, -40), (60, -30), (58, -50), (0, -62), (-58, -50)], 'yellow', 5); [b.ink([(s * 74, -46), (s * 96, -62)], 5) for s in (-1, 1)]; b.ink([(0, -78), (0, -104)], 5)
            if crown: b.shape([(-44, -48), (-34, -84), (0, -108), (34, -84), (44, -48)], 'yellow', 4.5); b.oval(0, -74, 11, 11, 'red', 4)
            if hat: b.shape([(-54, -44), (54, -44), (46, -92), (-46, -92)], 'blue', 4.5, False); [b.shape([(s * 50, -72), (s * 122, -88 + 6 * sin(t * 9)), (s * 122, -66 + 6 * sin(t * 9)), (s * 50, -56)], 'blue', 4) for s in (-1, 1)]; b.oval(0, -68, 10, 10, 'red', 3)
def pig(b, x, y, k=1., t=0., walk=None, face=-1, talk=0., look=(-3, 0), arms=None, rake=True, load=False, lid=0., rot=0., belly=1., robe='blue', bow=0., smile=1.):
    with b.at(x, y, k * -face, k, rot):
        legs(b, walk or 0., 'blue', 'yellow', 1., walk is None); A = arms or [((-40, -216), (-92, -168)), ((44, -216), (70, -160))]
        if rake: hx, hy = A[1][1]; b.shape([(hx + 44, hy - 200), (hx + 56, hy - 198), (hx - 6, hy + 120), (hx - 18, hy + 118)], 'yellow', 4, False); b.shape([(hx - 6, hy - 206), (hx + 116, hy - 184), (hx + 112, hy - 166), (hx - 10, hy - 188)], 'yellow', 4, False); [b.ink([(hx + q, hy - 190 + q * .18), (hx + q - 6, hy - 160 + q * .18)], 5) for q in range(0, 112, 13)]
        arm(b, *A[1], robe, -16, 26, 'pink'); 
        with b.at(0, 0, 1, 1, bow):
            b.shape([(-52, -250), (52, -250), (80, -170), (88, -100), (0, -72), (-92, -100), (-86, -170)], robe, 5); b.shape([(-34, -226), (10, -226), (34, -160), (14, -112), (-38, -108), (-62, -152)], 'pink', 4.5); b.oval(-20, -140, 4, 4, solid=True); b.ink([(-44, -190), (-20, -180), (4, -190)], 4); b.shape([(-90, -110), (88, -112), (86, -92), (-88, -90)], 'red', 4, False); arm(b, *A[0], robe, 16, 26, 'pink')
            with b.at(-6, -300):
                [b.shape([(s * 40, -36), (s * 84, -58), (s * 116, -14 + 7 * sin(t * 7 + s)), (s * 100, 34 + 9 * sin(t * 7 + s)), (s * 66, 14), (s * 48, 0)], 'blue', 5) for s in (-1, 1)]; b.shape([(0, -62), (-46, -50), (-62, -6), (-50, 40), (0, 60), (50, 40), (62, -6), (46, -50)], 'pink', 5); b.shape([(-52, -34), (52, -34), (40, -78), (0, -92), (-40, -78)], 'blue', 4.5); b.rect(-50, -46, 100, 14, 'yellow', 4)
                eyes(b, -2, -12, 22, look, 6, 10, lid); b.oval(-6, 20, 27, 20, 'pink', 4.5); [b.oval(-6 + s * 10, 20, 5, 7, solid=True) for s in (-1, 1)]; mouth(b, -4, 48, talk, 20, smile); [b.ink([(s * 34, -36), (s * 14, -30)], 5) for s in (-1, 1)]
        if load: b.shape([(-150, -252), (150, -262), (150, -252), (-150, -242)], 'yellow', 4, False); [(b.ink([(q, -250), (q - 34, -170)], 3), b.ink([(q, -250), (q + 34, -170)], 3), b.rect(q - 44, -176, 88, 76, 'red', 4.5, 8), b.ink([(q - 44, -140), (q + 44, -140)], 4)) for q in (-150, 150)]
def sandy(b, x, y, k=1., t=0., walk=None, face=-1, talk=0., look=(-3, 0), arms=None, spade=True, lid=0., rot=0., load=False, smile=0.):
    with b.at(x, y, k * -face, k, rot):
        legs(b, walk or 0., 'red', 'blue', 1., walk is None); A = arms or [((-36, -222), (-84, -176)), ((38, -222), (64, -164))]
        if spade: hx, hy = A[1][1]; b.shape([(hx + 34, hy - 190), (hx + 46, hy - 188), (hx - 2, hy + 130), (hx - 14, hy + 128)], 'red', 4, False); b.shape([(hx + 4, hy - 236), (hx + 14, hy - 196), (hx + 44, hy - 184), (hx + 76, hy - 192), (hx + 94, hy - 228), (hx + 70, hy - 208), (hx + 42, hy - 204), (hx + 20, hy - 212)], None, 4)
        arm(b, *A[1], 'green', -16, 26, 'blue'); b.shape([(-48, -248), (48, -248), (62, -170), (78, -84), (0, -70), (-78, -84), (-62, -170)], 'green', 5); b.rect(-62, -164, 124, 18, 'yellow', 4); b.ink([(-20, -146), (-26, -80)], 4); b.ink([(20, -146), (24, -80)], 4); [(b.oval(q * 17, -206 + 14 * cos(q * .62), 12, 12, None, 3.6), b.oval(q * 17 - 4, -208 + 14 * cos(q * .62), 2.4, 3, solid=True), b.oval(q * 17 + 4, -208 + 14 * cos(q * .62), 2.4, 3, solid=True)) for q in (-3, -2, -1, 0, 1, 2, 3)]; arm(b, *A[0], 'green', 16, 26, 'blue')
        with b.at(0, -300):
            b.shape([(72 * cos(a) * (1.12 if i % 2 else .9), 66 * sin(a) * (1.1 if i % 2 else .9)) for i, a in enumerate(np.linspace(0, 2 * pi, 24, endpoint=False))], 'red', 4.5); b.shape([(0, -58), (-44, -46), (-54, -4), (-44, 40), (0, 56), (44, 40), (54, -4), (44, -46)], 'blue', 5); b.shape([(-56, -32), (0, -46), (56, -32), (54, -46), (0, -62), (-54, -46)], 'yellow', 4)
            eyes(b, 0, -10, 21, look, 6, 11, lid); [b.ink([(s * 36, -32), (s * 12, -26)], 7) for s in (-1, 1)]; b.shape([(-10, 2), (10, 2), (15, 18), (-15, 18)], 'blue', 4); b.shape([(-34, 28), (0, 22), (34, 28), (26, 66), (8, 52), (0, 74), (-8, 52), (-26, 66)], 'red', 4); mouth(b, 0, 36, talk, 13, smile, 'yellow')
def monkhead(b, talk=0., look=(-3, 0), lid=0., smile=.6, crown=True, sweat=0., t=0.):
    [b.oval(s * 56, 4, 11, 18, None, 4.5) for s in (-1, 1)]; b.shape([(0, -58), (-44, -48), (-56, -4), (-46, 40), (0, 62), (46, 40), (56, -4), (44, -48)], None, 5); [b.oval(s * 32, 20, 13, 10, 'pink', 0) for s in (-1, 1)]
    eyes(b, 0, -4, 21, look, 6, 0 if lid < .5 else 10, lid); [b.ink([(s * 32, -26 - 3 * sweat), (s * 20, -31 + 0 * sweat), (s * 9, -25 - 7 * sweat)], 4) for s in (-1, 1)]; b.ink([(-3, 8), (-6, 18), (3, 19)], 3.4); mouth(b, 0, 36, talk, 10, smile)
    if crown: b.shape([(-58, -32), (58, -32), (54, -50), (-54, -50)], 'yellow', 4, False); [b.shape([(q - 13, -48), (q - 16, -78), (q, -100 - (8 if q == 0 else 0)), (q + 16, -78), (q + 13, -48)], 'red' if i % 2 == 0 else 'yellow', 4) for i, q in enumerate((-44, -22, 0, 22, 44))]
    else: [b.oval(q, -40, 2.6, 2.6, solid=True) for q in (-14, 0, 14)]
    if sweat: [b.shape([(s * 74, -40 + 14 * sin(t * 6 + s)), (s * 82, -22 + 14 * sin(t * 6 + s)), (s * 74, -12 + 14 * sin(t * 6 + s)), (s * 66, -22 + 14 * sin(t * 6 + s))], 'blue', 3) for s in (-1, 1)]
def tang(b, x, y, k=1., t=0., walk=None, face=-1, talk=0., look=(-3, 0), sit=False, arms=None, lid=0., staff=True, crown=True, smile=.6, sweat=0., rot=0.):
    with b.at(x, y, k * -face, k, rot):
        A = arms or [((-30, -222), (-66, -190)), ((32, -222), (52, -176))]
        if not sit: legs(b, walk or 0., 'yellow', 'blue', .7, walk is None)
        if staff: hx, hy = A[1][1]; b.shape([(hx + 22, hy - 170), (hx + 32, hy - 169), (hx + 12, hy + 170), (hx + 2, hy + 169)], 'yellow', 4, False); b.ink([(hx + 28 + 26 * cos(a), hy - 196 + 28 * sin(a)) for a in np.linspace(0, 6.3, 14)], 6); [b.ink([(hx + 28 + s * 26 + 10 * cos(a), hy - 186 + 10 * sin(a) + 3 * sin(t * 9)) for a in np.linspace(0, 6.3, 9)], 3) for s in (-1, 1)]
        arm(b, *A[1], 'red', -14, 28); hem = -20 if not sit else -96; b.shape([(-40, -246), (40, -246), (58, -160), (74, hem), (0, hem + 14), (-74, hem), (-58, -160)], 'red', 5)
        for q in (-190, -140, -90, -44): q < hem - 14 and b.ink([(-50 - (q + 190) * .15, q), (0, q + 8), (50 + (q + 190) * .15, q)], 3)
        [b.ink([(q * .75, -236), (q, -150), (q * 1.25, hem - 4)], 3) for q in (-28, 0, 28)]; b.shape([(-34, -246), (0, -196), (34, -246), (16, -250), (0, -226), (-16, -250)], None, 4, False); arm(b, *A[0], 'red', 14, 28)
        with b.at(0, -298): monkhead(b, talk, look, lid, smile, crown, sweat, t)
def horse(b, x, y, k=1., t=0., walk=None, rider=None, face=-1, ghost=0., look=-1, saddle=True):
    """The white horse. ghost shows what it really is."""
    with b.at(x, y, k * -face, k):
        ph = walk or 0.
        for i, (px, q) in enumerate(((-86, 0), (92, pi), (-62, pi), (116, 0))): s, l = (sin(ph + q) * 30, max(cos(ph + q), 0) * 22) if walk is not None else (0, 0); b.shape([(px - 20, -150), (px + 18, -150), (px + 12 - s * .5, -80 - l * .4), (px + 12 - s, -14 - l), (px - 12 - s, -14 - l), (px - 14 - s * .5, -80 - l * .4)], None, 4.5); b.shape([(px - 14 - s, -20 - l), (px + 14 - s, -20 - l), (px + 16 - s, 2 - l), (px - 20 - s, 2 - l)], 'blue', 4, False)
        ribbon(b, [(136, -206), (178, -180), (196, -90)], 'blue', t, 18, 16); b.shape([(-126, -190), (-90, -226), (0, -216), (90, -228), (142, -204), (146, -150), (90, -122), (0, -112), (-90, -124), (-130, -152)], None, 5)
        b.shape([(-76, -206), (-104, -160), (-136, -176), (-164, -272), (-150, -316), (-118, -300)], None, 5); b.shape([(-152, -330), (-120, -300), (-126, -270), (-190, -232), (-218, -240), (-216, -262), (-170, -308)], None, 5); b.oval(-164, -286, 5, 6, solid=True); b.ink([(-214, -250), (-198, -246)], 4); b.shape([(-140, -328), (-128, -356), (-120, -322)], None, 4, False); [b.shape([(-128 + i * 13, -318 + i * 24), (-92 + i * 12, -312 + i * 23 + 4 * sin(t * 6 + i)), (-104 + i * 12, -286 + i * 22)], 'blue', 4) for i in range(5)]; b.ink([(-204, -236), (-160, -262), (-134, -318)], 4); b.ink([(-196, -240), (-90, -220), (-20, -220)], 3.4)
        if ghost > .02:
            u = ghost; P = [(-150 + 330 * v, -250 - 130 * sin(v * 5.2 + t * 1.6) * u - 40) for v in np.linspace(0, 1, 16)]; Q = np.array(P); d = np.gradient(Q, axis=0); n_ = np.stack([-d[:, 1], d[:, 0]], 1) / np.linalg.norm(d, axis=1)[:, None] * (np.linspace(30, 7, 16)[:, None]); b.shape([*map(tuple, Q + n_), *map(tuple, (Q - n_)[::-1])], 'green', 4.5); [b.ink([tuple(Q[i] + n_[i] * .9), tuple(Q[i] + (6, 3)), tuple(Q[i] - n_[i] * .9)], 3) for i in range(1, 15)]
            hx, hy = P[0]; b.shape([(hx + 34, hy - 34), (hx - 20, hy - 44), (hx - 90, hy - 12), (hx - 96, hy + 12), (hx - 40, hy + 18), (hx + 20, hy + 40)], 'green', 5); b.oval(hx - 16, hy - 18, 11, 10, None, 4); b.oval(hx - 18, hy - 18, 5, 5, solid=True); [b.ink([(hx + 10 + s * 12, hy - 36), (hx + 40 + s * 14, hy - 86), (hx + 72 + s * 14, hy - 84)], 6) for s in (0, 1)]; b.ink([(hx - 88, hy), (hx - 130, hy + 10 + 8 * sin(t * 3)), (hx - 160, hy - 10)], 4)
        if saddle: b.shape([(-52, -226), (48, -228), (62, -160), (48, -134), (-46, -132), (-62, -160)], 'red', 4.5); b.shape([(-40, -214), (36, -216), (46, -164), (-46, -160)], 'yellow', 3.4)
        if rider: rider(b, t)
def rider(talk=0., **kw): return lambda b, t: (tang(b, -4, -128, .92, t, sit=True, talk=talk, **kw), b.shape([(-28, -150), (30, -150), (18, -104), (-20, -70), (-46, -66), (-34, -100)], 'red', 4.5), b.shape([(-18, -78), (-48, -72), (-66, -62), (-62, -52), (-22, -56)], 'blue', 4))
def party(b, x, y, t, k=.74, ph=None, gap=1., talk={}, order='mtps', look={}):
    """Four travellers and a horse, on the way west."""
    ph = t * 5.4 if ph is None else ph; bob = lambda q: -4 * abs(sin(ph + q)); X = dict(m=-470, t=-110, p=240, s=520)
    for c in reversed(order):
        q = x + X[c] * k / .74 * gap
        if c == 'm': monkey(b, q, y + bob(0), k, t, ph, talk=talk.get('m', 0), look=look.get('m', (-4, 0)))
        if c == 't': horse(b, q, y + bob(.8), k * 1.08, t, ph * .9, rider(talk.get('t', 0), look=look.get('t', (-3, 0)), staff=False))
        if c == 'p': pig(b, q, y + bob(1.6), k, t, ph + 1.2, talk=talk.get('p', 0), look=look.get('p', (-3, 0)))
        if c == 's': sandy(b, q, y + bob(2.4), k, t, ph + 2.2, talk=talk.get('s', 0), spade=False); [(b.ink([(q + s * 92 * k, y - 262 * k), (q + s * 92 * k - 26 * k, y - 176 * k)], 3), b.ink([(q + s * 92 * k, y - 262 * k), (q + s * 92 * k + 26 * k, y - 176 * k)], 3), b.rect(q + s * 92 * k - 34 * k, y - 180 * k, 68 * k, 62 * k, 'red', 4, 6)) for s in (-1, 1)]; b.shape([(q - 110 * k, y - 268 * k), (q + 110 * k, y - 268 * k), (q + 110 * k, y - 256 * k), (q - 110 * k, y - 256 * k)], 'yellow', 4, False)
def buddha(b, x, y, k=1., t=0., talk=0., smile=1., hand=True, lid=.95):
    with b.at(x, y, k):
        b.oval(0, -300, 190, 190, 'yellow', 5); b.oval(0, -300, 160, 160, 'red', 4); [b.shape([(150 * cos(a - .07), -300 + 150 * sin(a - .07)), (188 * cos(a), -300 + 188 * sin(a)), (150 * cos(a + .07), -300 + 150 * sin(a + .07))], 'yellow', 3, False) for a in np.linspace(0, 6.28, 20, endpoint=False)]
        b.shape([(-90, -190), (90, -190), (190, -110), (240, 60), (-240, 60), (-190, -110)], 'red', 6); b.shape([(-60, -194), (60, -194), (40, -90), (0, -40), (-40, -90)], 'yellow', 5); [b.ink([(s * 90, -180), (s * 120, -80), (s * 90, 50)], 4) for s in (-1, 1)]
        [b.shape([(s * 82, -330), (s * 100, -300), (s * 96, -240), (s * 80, -230)], 'yellow', 5) for s in (-1, 1)]; b.shape([(0, -400), (-70, -384), (-92, -310), (-74, -230), (0, -196), (74, -230), (92, -310), (70, -384)], 'yellow', 6); b.shape([(-90, -330), (-60, -368), (0, -376), (60, -368), (90, -330), (92, -390), (50, -430), (30, -470), (-30, -470), (-50, -430), (-92, -390)], 'blue', 5); [curl(b, -66 + 22 * i + (11 if j % 2 else 0), -384 - 24 * j, 9, 1, 3) for j in range(3) for i in range(7 - 2 * j)]
        eyes(b, 0, -308, 34, (0, 2), 6, 13, lid); [b.ink([(s * 62, -336), (s * 34, -348), (s * 12, -330)], 5) for s in (-1, 1)]; b.oval(0, -350, 6, 6, 'red', 3); b.ink([(-6, -300), (-12, -272), (10, -270)], 4); mouth(b, 0, -238, talk, 22, smile)
        if hand: b.shape([(-150, -40), (-120, -80), (-96, -120), (-80, -118), (-88, -76), (-60, -86), (-46, -60), (-70, -20), (-130, 0)], 'yellow', 5)
def guanyin(b, x, y, k=1., t=0., talk=0., book=True, look=(0, 6), lid=0.):
    with b.at(x, y, k):
        b.oval(0, -330, 128, 128, 'yellow', 5); [b.shape([(q - 52, 0), (q - 40, -46), (q, -70), (q + 40, -46), (q + 52, 0), (q, 24)], 'pink', 4.5) for q in (-150, 150, -78, 78, 0)]
        ribbon(b, [(70, -210), (170, -160), (200, -40)], 'green', t, 12, 14); ribbon(b, [(-70, -210), (-170, -160), (-200, -40)], 'green', t, 12, 14); b.shape([(-52, -246), (52, -246), (96, -130), (150, -40), (0, -20), (-150, -40), (-96, -130)], None, 5); [b.ink([(q, -200), (q * 1.6, -110), (q * 2.4, -40)], 3.4) for q in (-40, -16, 16, 40)]; b.shape([(-40, -248), (0, -170), (40, -248)], 'red', 4, False); b.oval(0, -168, 9, 9, 'yellow', 3)
        b.shape([(-60, -270), (-70, -340), (-50, -410), (0, -440), (50, -410), (70, -340), (60, -270)], 'blue', 5); b.shape([(0, -388), (-38, -376), (-48, -334), (-36, -288), (0, -270), (36, -288), (48, -334), (38, -376)], None, 5); [b.oval(s * 26, -312, 11, 8, 'pink', 0) for s in (-1, 1)]; eyes(b, 0, -334, 18, look, 5, 0, lid); [b.ink([(s * 28, -350), (s * 16, -356), (s * 7, -350)], 3.6) for s in (-1, 1)]; b.ink([(-2, -324), (-5, -314), (3, -313)], 3); mouth(b, 0, -298, talk, 8, .8); b.oval(0, -366, 4, 4, 'red', 2.6); b.shape([(-30, -396), (-20, -440), (0, -462), (20, -440), (30, -396)], 'yellow', 4)
        if book: b.shape([(-96, -196), (0, -180), (96, -196), (96, -110), (0, -92), (-96, -110)], None, 5, False); b.ink([(0, -180), (0, -92)], 4); [b.ink([(s * 20, -168 + 14 * i - 3), (s * 82, -176 + 14 * i - 3)], 3) for i in range(5) for s in (-1, 1)]; [b.oval(s * 98, -150, 13, 13, None, 4) for s in (-1, 1)]
def skeleton(b, x, y, k=1., t=0., hat=None, lie=0.):
    with b.at(x, y, k, k, lie * pi / 2):
        b.ink([(0, -230), (3, -110)], 9); [b.ink([(-34 + i * 3, -214 + i * 24), (0, -222 + i * 24), (34 - i * 3, -214 + i * 24)], 7) for i in range(4)]; [(b.ink([(0, -110), (s * 26, -56), (s * 22, 0)], 8), b.ink([(s * 34, -214), (s * 62, -160 + 8 * sin(t * 6 + s)), (s * 46, -110 + 14 * sin(t * 6 + s))], 7)) for s in (-1, 1)]
        b.shape([(0, -330), (-42, -318), (-50, -280), (-34, -254), (-24, -236), (24, -236), (34, -254), (50, -280), (42, -318)], None, 5); [b.oval(s * 19, -284, 13, 14, solid=True) for s in (-1, 1)]; b.shape([(0, -268), (-7, -256), (7, -256)], None, 3); [b.ink([(q, -250), (q, -238)], 3) for q in (-15, -5, 5, 15)]; hat and hat(b)
def lady(b, x, y, k=1., t=0., robe='pink', hair='blue', talk=0., look=(-3, 0), old=False, beard=False, basket=False, stick=False, face=-1, arms=None, sash='green', smile=1.):
    with b.at(x, y, k * -face, k):
        A = arms or [((-30, -220), (-70, -170)), ((30, -220), (58, -166))]
        if stick: hx, hy = A[0][1]; b.shape([(hx - 14, hy - 40), (hx - 4, hy - 44), (hx + 2, hy + 172), (hx - 8, hy + 172)], 'yellow', 4, False)
        arm(b, *A[1], robe, -14, 30); b.shape([(-38, -246), (38, -246), (52, -168), (92, -10), (0, 6), (-92, -10), (-52, -168)], robe, 5); b.shape([(-52, -180), (52, -180), (56, -158), (-56, -158)], sash, 4); ribbon(b, [(-10, -164), (-20, -100), (-8, -40)], sash, t, 9, 8); [b.ink([(q, -150), (q * 1.7, -14)], 3) for q in (-30, 0, 30)]; b.shape([(-24, -248), (0, -206), (24, -248)], None, 4, False); arm(b, *A[0], robe, 14, 30)
        if basket: hx, hy = A[0][1]; b.shape([(hx - 52, hy + 22), (hx + 34, hy + 22), (hx + 22, hy + 66), (hx - 40, hy + 66)], 'yellow', 4.5, False); b.ink([(hx - 48, hy + 22), (hx - 10, hy - 22), (hx + 30, hy + 22)], 5); [b.oval(hx - 30 + 20 * i, hy + 16, 14, 12, None, 4) for i in range(3)]
        with b.at(0, -296):
            if beard: b.shape([(0, -56), (-42, -46), (-52, -4), (-40, 38), (0, 54), (40, 38), (52, -4), (42, -46)], None, 5); b.oval(0, -66, 20, 16, None, 4.5); b.shape([(-36, 26), (36, 26), (24, 96), (0, 120), (-24, 96)], None, 4)
            else: b.shape([(-56, 30), (-68, -20), (-48, -66), (0, -80), (48, -66), (68, -20), (56, 30)], hair, 5); [b.oval(q, -84, 24, 22, hair, 4.5) for q in ((0,) if old else (-34, 34))]; b.shape([(0, -46), (-40, -36), (-46, 0), (-34, 38), (0, 54), (34, 38), (46, 0), (40, -36)], None, 5)
            eyes(b, 0, -2, 18, look, 5, 0); [b.ink([(s * 28, -20), (s * 16, -25), (s * 7, -19)], 3.6) for s in (-1, 1)]; not old and not beard and [b.oval(s * 27, 16, 11, 8, 'pink', 0) for s in (-1, 1)]; old and [b.ink([(s * 30, 8), (s * 22, 18), (s * 26, 28)], 3) for s in (-1, 1)]; mouth(b, 0, 30, talk, 9, smile); not old and not beard and b.oval(-40, -50, 9, 9, 'red', 3)
def leaf(b, x, y, k=1., rot=0., col='green'):
    """The plantain-leaf fan."""
    with b.at(x, y, k, k, rot): b.shape([(-8, 0), (8, 0), (6, -60), (-6, -60)], 'red', 4, False); b.shape([(0, -46), (-40, -80), (-62, -160), (-44, -240), (0, -300), (44, -240), (62, -160), (40, -80)], col, 5); b.ink([(0, -50), (0, -290)], 4); [b.ink([(0, -90 - 36 * i), (s * (46 - 4 * abs(i - 2)), -120 - 36 * i)], 3) for i in range(5) for s in (-1, 1)]
def bull(b, x, y, k=1., t=0., talk=0., look=(-3, 0), arms=None, face=-1, head=True):
    with b.at(x, y, k * -face, k):
        legs(b, 0, 'red', 'blue', 1.2, True); A = arms or [((-52, -230), (-104, -170)), ((54, -230), (96, -160))]; arm(b, *A[1], 'blue', -18, 32, 'red'); b.shape([(-70, -262), (70, -262), (92, -170), (88, -84), (0, -66), (-88, -84), (-92, -170)], 'blue', 6); [b.ink([(q - 14 + (14 if j % 2 else 0), -236 + 24 * j), (q + (14 if j % 2 else 0), -222 + 24 * j), (q + 14 + (14 if j % 2 else 0), -236 + 24 * j)], 3) for j in range(5) for q in range(-56, 57, 28)]; b.rect(-92, -140, 184, 24, 'yellow', 4.5); arm(b, *A[0], 'blue', 18, 32, 'red')
        if head: bullhead(b, 0, -314, talk, look)
def bullhead(b, x, y, talk=0., look=(-3, 0)):
    with b.at(x, y): [b.shape([(s * 40, -50), (s * 96, -60), (s * 124, -120), (s * 108, -128), (s * 84, -88), (s * 40, -78)], 'yellow', 5) for s in (-1, 1)]; [b.shape([(s * 54, -34), (s * 96, -34), (s * 88, -10), (s * 56, -12)], 'red', 4.5) for s in (-1, 1)]; b.shape([(0, -78), (-56, -62), (-62, -10), (-40, 44), (0, 62), (40, 44), (62, -10), (56, -62)], 'red', 6); eyes(b, 0, -20, 26, look, 7, 13); [b.ink([(s * 46, -46), (s * 14, -34)], 8) for s in (-1, 1)]; b.oval(0, 30, 38, 26, 'pink', 5); [b.oval(s * 15, 26, 6, 7, solid=True) for s in (-1, 1)]; b.ink([(-10, 40), (-14, 60), (0, 68), (14, 60), (10, 40)], 5); mouth(b, 0, 48, talk, 18, -1.)
def general(b, x, y, k=1., t=0., col='red', i=0):
    with b.at(x, y, k): b.shape([(-60, 80), (-50, 0), (50, 0), (60, 80)], col, 4.5, False); b.shape([(0, -58), (-40, -44), (-44, 0), (0, 34), (44, 0), (40, -44)], None, 4.5); b.shape([(-54, -10), (-50, -56), (0, -86), (50, -56), (54, -10), (38, -30), (-38, -30)], 'yellow', 4.5); b.shape([(-8, -84), (8, -84), (14, -130 + 6 * sin(t * 8 + i)), (0, -140), (-12, -120)], 'red', 4); eyes(b, 0, -12, 15, (-2, 0), 5, 0); b.ink([(-14, 14), (0, 8), (14, 14)], 4); b.ink([(66, 90), (66, -150)], 6); b.shape([(66, -190), (78, -158), (66, -140), (54, -158)], None, 4, False)
def turtle(b, x, y, k=1., t=0., talk=0., look=(-4, 0), lid=0., sad=0.):
    with b.at(x, y, k):
        b.shape([(-290, -30), (-250, -120), (-120, -190), (60, -200), (220, -140), (290, -40), (250, 20), (-240, 20)], 'green', 6); [b.ink([(cx + 44 * cos(a), cy + 32 * sin(a)) for a in np.linspace(0, 2 * pi, 7)], 4, False) for cx, cy in ((-150, -90), (-60, -120), (40, -124), (136, -96), (-104, -44), (-4, -64), (92, -54), (190, -40))]; b.shape([(-296, -20), (292, -20), (264, 26), (-262, 26)], 'yellow', 5)
        hx, hy = -366, -96 + 6 * sin(t * 1.6) + 30 * sad; b.shape([(-270, -10), (-262, -70), (hx + 40, hy - 10), (hx + 20, hy + 50)], None, 5); b.shape([(hx + 70, hy - 40), (hx + 10, hy - 66), (hx - 56, hy - 40), (hx - 74, hy + 6), (hx - 40, hy + 40), (hx + 40, hy + 40), (hx + 78, hy + 10)], None, 5); eyes(b, hx - 10, hy - 14, 24, look, 7, 13, lid); [b.ink([(hx - 10 + s * 38, hy - 42 + 6 * sad), (hx - 10 + s * 14, hy - 40 - 6 * sad)], 5) for s in (-1, 1)]; mouth(b, hx - 26, hy + 20, talk, 20, 1 - 2 * sad); [b.ink([(hx + 10 + 14 * i, hy + 36), (hx + 6 + 14 * i, hy + 66)], 3) for i in (-2, -1, 0)]
