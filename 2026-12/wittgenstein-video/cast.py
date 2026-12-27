"""The players and the props. People stand with their feet at (0, 0) and are about 500 units tall."""
import math
import ink as I
from ink import at, line, shape, limb, dot, ell, box, arc, lerp, ease, clamp, mix, noise, rnd, text, glow

SKIN = '#e8b98f'
LOOKS = {
    'w': dict(coat='#8a6a44', leg='#4d4a4a', hair='#4a2f1d', shirt='#efe6d2', tie=None, curl=True),
    'russell': dict(coat='#3b4352', leg='#2f3542', hair='#f1ece0', shirt='#f7f1e2', tie='#8d2f2a', pipe=True, nose=1.25, chin=-6),
    'popper': dict(coat='#4b6b62', leg='#33433f', hair='#5c4a3c', shirt='#f2ead8', tie='#c79a3a', bald=True, ear=1.7, wide=1.05),
    'moore': dict(coat='#6b4a4f', leg='#46363a', hair='#cfc7b8', shirt='#f3ecdb', tie='#36506b', pipe=True, wide=1.3, fat=1.2),
    'keynes': dict(coat='#2f3b4e', leg='#28303f', hair='#3a2a20', shirt='#f5eedd', tie='#a33a2c', tache=True, hat=True, wide=1.05),
    'sraffa': dict(coat='#7b3b32', leg='#40302c', hair='#241a16', shirt='#f5eedd', tie='#2f4c56', tache=True, spec=True),
    'sister': dict(coat='#8c4a5e', leg='#8c4a5e', hair='#3a2620', shirt='#f5eedd', tie=None, skirt=True, bun=True, nose=.8),
    'builder': dict(coat='#d18a34', leg='#3d566e', hair='#2a211c', shirt='#c9553a', tie=None, cap=True, wide=1.1),
    'mate': dict(coat='#5c8a86', leg='#5b4a3a', hair='#a5632c', shirt='#f0e3c6', tie=None, cap=True),
}
CROWD = ['#6d5140', '#4a5a5c', '#7a4338', '#59603f', '#70604e', '#3e4658', '#81623a', '#5a4454']
def crowd(i):
    """Somebody in the audience, always the same somebody for the same number."""
    return dict(coat=CROWD[i % 8], leg='#3a3230', hair=['#2f211a', '#6a4526', '#b9ad98', '#8a5a2c', '#403835'][int(rnd(i, 3) * 5)], shirt='#efe6d2',
                tie=['#a5402f', '#3f5f6b', '#b88b35', None][int(rnd(i, 4) * 4)], nose=.8 + rnd(i, 5) * .7, wide=.92 + rnd(i, 6) * .25, spec=rnd(i, 7) > .66, tache=rnd(i, 8) > .78, bald=rnd(i, 9) > .75, ear=.8 + rnd(i, 10) * .7)


def head(L, talk=0., look_=0., brow=0., eyes=1., mood=0., seed=0):
    """A head facing right, centred on (0, 0). brow > 0 is a frown; mood > 0 is a smile."""
    n, w = L.get('nose', 1.), L.get('wide', 1.); ch = L.get('chin', 0)
    face = [(-42 * w, -14), (-38 * w, -50), (-4, -70), (32, -56), (39, -32), (42, -18), (42 + 24 * n, 4), (43, 13), (43, 24), (40 + ch * .4, 42), (24 + ch, 62), (-4, 60), (-30 * w, 34)]
    if L.get('bun'): shape(ell(-50, -34, 24), L['hair'], 4, seed=seed)
    shape(face, SKIN, 4, seed=seed)
    h = L['hair']
    if L.get('bald'): shape([(-42 * w, -6), (-46 * w, -40), (-30, -58), (-20, -36), (-22, -8), (-32, 8)], h, 3, seed=seed + 1)
    elif L.get('curl'):
        shape([(-44, 4), (-54, -26), (-50, -58), (-30, -84), (-4, -92), (18, -100), (40, -88), (47, -68), (36, -56), (20, -60), (4, -52), (-12, -46), (-20, -26), (-26, -2)], h, 4, seed=seed + 1)
        for i in range(3): line(arc(-26 + i * 22, -66 - i * 6, 10, 3.4, 6.1, 5), 2.5, 'line', .7, seed=seed + i)
        line([(26, 18), (18, 30), (20, 42)], 2.5, 'line', .55, seed=seed + 3)      # the hollow cheek
    elif L is LOOKS['russell']:
        shape([(-40, 12), (-58, -18), (-56, -62), (-26, -92), (12, -94), (34, -74), (32, -56), (4, -58), (-14, -40), (-20, -8)], h, 4, seed=seed + 1)
    else: shape([(-42 * w, 4), (-50 * w, -30), (-36, -70), (0, -84), (34, -70), (37, -52), (10, -54), (-14, -38), (-22, -4)], h, 4, seed=seed + 1)
    e = L.get('ear', 1.); shape(ell(-16, 2, 9 * e, 14 * e, 9), SKIN, 3, seed=seed + 4)
    ex = 22 + look_ * 5
    if eyes > .3: dot(ex, -16, 4.6)
    else: line([(ex - 7, -15), (ex, -13), (ex + 7, -15)], 3)
    line([(ex - 13, -32 + brow * -5), (ex + 12, -32 + brow * 9)], 5 if L is not LOOKS['sister'] else 3, 'line', seed=seed + 5)
    if L.get('spec'): line(ell(ex, -15, 13), 2.6, closed=True); line([(ex - 13, -16), (-14, -8)], 2.4)
    if L.get('tache'): shape([(18, 20), (34, 13), (48, 20), (46, 27), (32, 24), (20, 29)], h, 2, seed=seed + 6)
    if talk > .08: shape(ell(33, 34, 7, 3 + 8 * talk, 9), '#5a1d18', 3)
    else: line([(20, 36 - mood * 4), (30, 37 + mood * 2), (41, 35 - mood * 3)], 3.4, seed=seed + 7)
    if L.get('pipe'):
        line([(38, 36), (66, 46)], 5); shape([(60, 32), (80, 32), (78, 56), (64, 56)], '#4a2a1a', 3)
    if L.get('hat'): shape([(-58, -46), (-44, -54), (-42, -98), (-4, -92), (34, -100), (38, -56), (58, -48), (30, -42), (-34, -42)], '#262c38', 4, seed=seed + 8)
    if L.get('cap'): shape([(-46, -40), (-42, -78), (0, -90), (36, -72), (66, -46), (36, -44)], '#6b5a48', 4, seed=seed + 8)


def _ik(s, h, l1, l2, bend):
    dx, dy = h[0] - s[0], h[1] - s[1]; d = max(1e-3, math.hypot(dx, dy)); m = min(d, l1 + l2 - 1); k = m / d; hx, hy = s[0] + dx * k, s[1] + dy * k
    a = math.acos(clamp((l1 * l1 + m * m - l2 * l2) / (2 * l1 * m), -1, 1)) * bend; b = math.atan2(dy, dx)
    return (s[0] + l1 * math.cos(b + a), s[1] + l1 * math.sin(b + a)), (hx, hy)


def person(x, y, k=1., who='w', f=1, hands=((52, -196), (-14, -186)), walk=None, lean=0., sit=False, held=None, tilt=0., a=1., seed=0, bends=(1, 1), bob=True, **face):
    """hands: (far, near) targets in local units, already facing right. held(x, y) is drawn in the near hand."""
    L = LOOKS[who] if isinstance(who, str) else who
    fat = L.get('fat', 1.); seed = seed * 40 + 100
    b = math.sin(I.now * 1.7 + seed) * 2 if bob else 0
    with at(x, y, k, 0, f, a):
        hip = -210; up = 0
        if walk is not None: up = abs(math.sin(walk)) * -10
        # legs
        if L.get('skirt'): shape([(-34, hip - 20 + up), (30, hip - 20 + up), (70, -8), (-66, -8)], L['coat'], 4, seed=seed); 
        elif sit:
            for j, s in enumerate((-1, 1)): limb([(s * 14, hip + 60), (78 + s * 8, hip + 62), (84 + s * 12, -8)], 30, L['leg'], seed=seed + j); shape([(66 + s * 12, -16), (104 + s * 12, -16), (124 + s * 12, 0), (66 + s * 12, 0)], '#2b211d', 3)
        else:
            for j, s in enumerate((-1, 1)):
                sw = math.sin(walk + (math.pi if j else 0)) if walk is not None else 0; lift = max(0, math.cos(walk + (math.pi if j else 0))) * 26 if walk is not None else 0
                fx = s * 24 + sw * 62; kx = s * 17 + sw * 26 + lift * .7
                limb([(s * 15, hip + up), (kx, hip / 2 + up * .5 - lift * .3), (fx, -14 - lift)], 30, L['leg'], seed=seed + j)
                shape([(fx - 16, -22 - lift), (fx + 16, -22 - lift), (fx + 40, -2 - lift), (fx - 16, -1 - lift)], '#2b211d', 3, seed=seed + j)
        dy = (60 if sit else 0) + up
        with at(0, hip + dy, r=lean, px=0, py=hip):
            sh = (6, -372 + b)
            far, near = hands
            e, h = _ik((sh[0] + 24, sh[1] + 30), far, 96, 100, bends[0]); limb([(sh[0] + 24, sh[1] + 30), e, h], 27, L['coat'], seed=seed + 6); shape(ell(h[0], h[1], 14, n=8), SKIN, 3, seed=seed + 7)
            limb([(0, -350 + b), (2, -392 + b)], 26, SKIN)
            shape([(-44 * fat, hip + 18), (-50 * fat, -290 + b), (-46, -356 + b), (-10, -376 + b), (22, -374 + b), (48, -350 + b), (52 * fat, -290 + b), (50 * fat, hip + 18)], L['coat'], 4, seed=seed + 8)
            shape([(-2, -378 + b), (30, -374 + b), (24, -318 + b), (18, -290 + b), (6, -326 + b)], L['shirt'], 3, smooth=False, seed=seed + 9)
            if L['tie']: shape([(12, -366 + b), (22, -364 + b), (22, -312 + b), (16, -296 + b), (10, -314 + b)], L['tie'], 2.5, smooth=False, seed=seed + 10)
            else: line([(-4, -378 + b), (8, -344 + b), (32, -376 + b)], 3, seed=seed + 10)
            line([(18, -290 + b), (20, hip + 14)], 3, seed=seed + 11)
            with at(8, -432 + b, 1, tilt): head(L, seed=seed + 12, **face)
            e, h = _ik((sh[0] - 20, sh[1] + 36), near, 96, 100, bends[1])
            if held: held(h[0], h[1])
            limb([(sh[0] - 20, sh[1] + 36), e, h], 28, L['coat'], seed=seed + 20); shape(ell(h[0], h[1], 15, n=8), SKIN, 3, seed=seed + 21)


def back_of_head(x, y, k, i, turn=0.):
    L = crowd(i)
    with at(x, y, k):
        shape([(-120, 190), (-112, 90), (-60, 58), (0, 50), (60, 58), (112, 90), (120, 190)], L['coat'], 4, seed=i * 7)
        limb([(0, 40), (0, 66)], 40, SKIN)
        for s in (-1, 1): shape(ell(s * 53, 4, 10, 15, 8), SKIN, 3, seed=i * 7 + 1)
        if L['bald']: shape(ell(0, 0, 53, 62), SKIN, 4, seed=i * 7 + 2); shape([(-52, -6), (-30, 14), (30, 14), (52, -6), (46, 40), (0, 56), (-46, 40)], L['hair'], 3, seed=i)
        else: shape([(-54, 6), (-54, -36), (-28, -68), (6, -72), (38, -60), (56, -30), (53, 14), (34, 48), (0, 54), (-34, 46)], L['hair'], 4, seed=i * 7 + 2)


# ---------- the running jokes ----------
def fly(x, y, k=1., r=0., on=True, a=1., walk=0.):
    """The fly. on: wings beating."""
    with at(x, y, k, r, a=a):
        for s in (-1, 1):
            for j in range(3):
                g = math.sin(I.now * 17 + j + s) * 2 if walk else 0
                line([(6 - j * 8, s * 5), (12 - j * 11 + g, s * 15), (17 - j * 15 + g, s * 21)], 2, amp=0)
        wa = .95 + .5 * math.sin(I.now * 95) if on else .28
        for s in (-1, 1):
            if on:
                for d in (-.5, .3): shape(ell(-8 - 14 * math.cos(wa + d), s * (6 + 15 * math.sin(abs(wa + d))), 19, 8, 9, -s * (wa + d)), '#e9eef0', 1.4, a=.34, amp=0, off=False)
            shape(ell(-16, s * 8, 20, 8, 9, -s * wa * .8), '#dfe7ea', 1.8, a=.75 if not on else .4, amp=0, off=False)
        shape(ell(-9, 0, 15, 9.5, 10), '#33404a', 2.6, amp=.4); shape(ell(8, 0, 8.5, 8.5, 9), '#48555e', 2.6, amp=.3)
        for s in (-1, 1): shape(ell(14, s * 5, 5.2, 4.6, 8), '#d8452c', 1.6, amp=0, raw=True)
def poker(x, y, r=0., k=1., heat=0., a=1.):
    """Held at the handle, pointing along +x; 300 long."""
    with at(x, y, k, r, a=a):
        line([(0, 0), (292, 0)], 15, 'line', amp=0); line([(0, 0), (292, 0)], 8, '#8d8f92', amp=0)
        line([(268, 0), (276, 24), (262, 34)], 13, 'line', amp=0); line([(268, 0), (276, 24), (262, 34)], 6, '#8d8f92', amp=0)
        if heat > 0:
            line([(150, 0), (292, 0)], 9, '#ff5a1e', heat, amp=0, raw=True); line([(215, 0), (292, 0)], 6, '#ffd27a', heat, amp=0, raw=True); glow(255, 5, 120, '#ff6a20', .7 * heat)
        shape(ell(-22, 0, 28, 11, 10), '#b98a3c', 3.4, amp=.4)
RH = [(-290, -205), (-215, -272), (-70, -262), (50, -292), (140, -272), (205, -262), (258, -238), (300, -188), (345, -168), (366, -128), (342, -96), (282, -88), (222, -104), (172, -92), (138, -74), (142, -4), (72, -4), (62, -70), (-50, -56), (-132, -70), (-140, -4), (-214, -4), (-226, -74), (-286, -118)]
HI = [(-300, -190), (-230, -262), (-80, -276), (50, -272), (140, -262), (195, -262), (248, -252), (300, -232), (372, -226), (402, -160), (384, -92), (300, -74), (226, -84), (172, -78), (132, -48), (136, -4), (62, -4), (52, -40), (-50, -24), (-138, -44), (-146, -4), (-222, -4), (-232, -56), (-296, -108)]
def rhino(x, y, k=1., f=1, hippo=0., a=1., walk=None, outline_only=False, w=6, blink=False, dash=None):
    h = hippo; p = mix(RH, HI, h)
    if walk is not None:
        s = math.sin(walk) * 22
        for i in (15, 16): p[i] = (p[i][0] + s, p[i][1] - max(0, math.cos(walk)) * 12)
        for i in (20, 21): p[i] = (p[i][0] - s, p[i][1] - max(0, -math.cos(walk)) * 12)
    with at(x, y - (abs(math.sin(walk)) * 8 if walk is not None else 0), k, 0, f, a):
        fl = None if outline_only else '#8f8a94'
        if not outline_only:
            for (u, v) in ((95, 1), (-172, 1)): limb([(u + 30, -100), (u + 34, -14)], 58, '#726d78', 5)
            line([(-288, -190), (-316, -150), (-312, -112)], 9)
        horn = 1 - h
        if horn > .05:
            shape([(322, -172), (332 + 30 * horn, -172 - 118 * horn), (352, -158)], None if outline_only else '#dccba6', w * .8, smooth=False, seed=3)
            shape([(276, -214), (286 + 10 * horn, -214 - 46 * horn), (304, -186)], None if outline_only else '#dccba6', w * .8, smooth=False, seed=4)
        if dash: line(p + [p[0]], w, dash=dash, amp=0)
        else: shape(p, fl, w, seed=5)
        e = lerp(1, .6, h)
        shape([(168, -268), (160 - 4 * e, -268 - 56 * e), (184, -270 - 36 * e), (196, -262)], None if outline_only else '#8f8a94', w * .8, seed=6)
        if h > .3: line(arc(376, -212, 13, 3.4, 6.2, 5), 4, a=h)
        if not outline_only:
            line([(118, -262), (92, -190), (104, -112)], 4, a=.6); line([(-160, -262), (-190, -180), (-170, -92)], 4, a=.6)
            line([(300, -112), (330, -114), (352, -124)], 4)
        ex, ey = lerp(262, 268, h), lerp(-190, -222, h)
        if blink: line([(ex - 9, ey), (ex + 9, ey + 1)], 4)
        else: dot(ex, ey, 6.5)
        line([(ex - 14, ey - 16), (ex + 10, ey - 13)], 4)
def bottle(x, y, k=1., a=1., front=True, back=True):
    """A fly-bottle: glass, on feet, open underneath. Origin at the middle of the base; 640 tall."""
    O = [(-70, -40), (-190, -28), (-238, -90), (-240, -240), (-200, -380), (-110, -470), (-52, -520), (-44, -590), (44, -590), (52, -520), (110, -470), (200, -380), (240, -240), (238, -90), (190, -28), (70, -40)]
    glass = '#cfe3e0' if I.world == 'paper' else '#bcd2d6'
    with at(x, y, k, a=a):
        if back:
            shape(O + [(62, -150), (-62, -150)], glass, 0, a=.26, amp=0, off=False)
            for u in (-170, 170): shape(ell(u, -8, 20, 22, 9), glass, 3.5, amp=0, off=False)
        if front:
            line(O, 6, amp=.5, seed=2)
            line([(-70, -40), (-78, -90), (-62, -150)], 5, amp=.4); line([(70, -40), (78, -90), (62, -150)], 5, amp=.4)
            line(ell(0, -150, 62, 12, 14), 3.5, closed=True, amp=0, a=.7)
            shape([(-34, -588), (-46, -626), (-22, -668), (22, -668), (46, -626), (34, -588)], '#b98a3c', 4.5, amp=.5)
            hi = '#ffffff'
            line([(-205, -130), (-208, -250), (-176, -360), (-120, -430)], 11, hi, .55, raw=True, amp=0); line([(-178, -110), (-180, -200)], 6, hi, .4, raw=True, amp=0); line([(204, -150), (206, -230)], 7, hi, .35, raw=True, amp=0)


# ---------- furniture ----------
def fire(x, y, w, k=1.):
    """Flames on the hearth, base centre at (x, y)."""
    n = I.now; glow(x, y - 50, 330 * k, '#ff7a22', .5 + .09 * noise(n * 7))
    for j, (cl, s) in enumerate((('#e2481c', 1.), ('#ff8a26', .72), ('#ffd06a', .42))):
        pts = [(x - w / 2 * s, y)]
        for i in range(9):
            u = i / 8; hgt = math.sin(u * math.pi) ** .7 * (70 + 60 * (i % 2)) * s * k * (1 + .3 * noise(n * 6 + i * 3.1, j)); pts.append((x + (u - .5) * w * s + 9 * noise(n * 5 + i, j + 5), y - hgt))
        pts.append((x + w / 2 * s, y)); shape(pts, cl, 0, raw=True, amp=0, off=False)
    for i in range(7):
        t = (n * .45 + rnd(i, 61)) % 1; dot(x + (rnd(i, 62) - .5) * w + 24 * noise(n + i, i), y - 60 - t * 230 * k, 2.6, '#ffb45a', (1 - t) * .9, raw=True)
def fireplace(x, y, k=1., lit=1.):
    with at(x, y, k):
        shape(box(-250, -400, 500, 400), '#8a7768', 5, smooth=False, seed=1); shape(box(-285, -440, 570, 46), '#b09a84', 5, smooth=False, seed=2)
        for i in range(4): line([(-250, -300 + i * 90), (-160, -302 + i * 90)], 3, a=.5); line([(160, -300 + i * 90), (250, -302 + i * 90)], 3, a=.5)
        shape([(-160, 0), (-160, -240), (-110, -300), (0, -316), (110, -300), (160, -240), (160, 0)], '#160b08', 5, seed=3, raw=True)
        if lit > 0:
            with at(0, 0, 1, a=lit) if lit < 1 else at(): fire(0, -22, 200, 1.)
        for i in range(5): line([(-100 + i * 50, 0), (-100 + i * 50, -44)], 7, amp=0)
        line([(-125, -34), (125, -34)], 7, amp=0)
def chair(x, y, k=1., f=1, fill='#7a3f2c'):
    with at(x, y, k, f=f):
        for u in (-62, 62): line([(u, -20), (u * 1.05, 0)], 12)
        shape([(-92, -20), (-100, -160), (-92, -300), (-50, -330), (-14, -300), (-22, -150), (88, -146), (94, -20)], fill, 5, seed=11)
        shape([(-40, -190), (74, -190), (96, -170), (90, -20), (60, -20), (62, -150), (-40, -152)], fill, 5, seed=12)
def door(x, y, k=1., openk=0., fill='#6a4630', beyond='#0c0807'):
    """A door 220 by 440, hinged on the left; openk 0..1."""
    with at(x, y, k):
        shape(box(-128, -456, 256, 456), '#a78b6e', 5, smooth=False); shape(box(-110, -440, 220, 440), beyond, 4, smooth=False, raw=True)
        w = 220 * math.cos(openk * 1.35); s = 34 * math.sin(openk * 1.35)
        shape([(-110, -440), (-110 + w, -440 - s), (-110 + w, s), (-110, 0)], fill, 5, smooth=False)
        for v in (-400, -190): shape([(-110 + w * .16, v), (-110 + w * .84, v - s * .5), (-110 + w * .84, v + 150 + s * .4), (-110 + w * .16, v + 150)], None, 3, smooth=False)
        dot(-110 + w * .88, -218, 9, '#d8b15a')
def window(x, y, w, h, sky='#22324a', moon=True):
    shape(box(x, y, w, h), sky, 0, smooth=False, raw=True)
    if moon: dot(x + w * .68, y + h * .28, 26, '#f3e7c2', raw=True); glow(x + w * .68, y + h * .28, 150, '#cfd8e8', .25)
    shape(box(x, y, w, h), None, 8, smooth=False); line([(x + w / 2, y), (x + w / 2, y + h)], 6); line([(x, y + h / 2), (x + w, y + h / 2)], 6)
def curtain(x, y, w, h, fill='#7d2f2a', bulge=0., seed=0):
    n = 9; top = [(x + w * i / n, y) for i in range(n + 1)]; bot = [(x + w * i / n + bulge * math.sin(i / n * math.pi) * 6, y + h - (10 if i % 2 else 0)) for i in range(n, -1, -1)]
    side = [(x + w + bulge * 26, y + h * .6)] if bulge else []
    shape(top + side + bot + ([(x - bulge * 20, y + h * .6)] if bulge else []), fill, 5, smooth=False, seed=seed + 31)
    for i in range(1, n): line([(x + w * i / n, y + 8), (x + w * i / n + math.sin(i * 2) * 6 + bulge * math.sin(i / n * math.pi) * 14 * (1 if i > 4 else -1), y + h * .6), (x + w * i / n, y + h - 14)], 3, a=.55, seed=seed + i)
def desk(x, y, w=420, k=1., fill='#7a5638'):
    with at(x, y, k):
        for u in (-w / 2 + 24, w / 2 - 24): shape(box(u - 12, -180, 24, 180), fill, 4, smooth=False)
        shape(box(-w / 2, -204, w, 30), fill, 5, smooth=False); shape(box(-w / 2 + 40, -174, w - 80, 34), fill, 4, smooth=False)
def bubble(x, y, s, size=46, tail=(0, 80), a=1., fill='#fffaf0', color='#2a211c', f='serif', k=1.):
    if a <= 0 or k <= .02: return
    w = I.tw(s, size, f) / 2 + 40; h = size * .95
    with at(x, y, k, a=a):
        shape([(-w * .16, h * .5), (tail[0], tail[1]), (w * .12, h * .6)], fill, 4, smooth=False, raw=True, off=False)
        shape(ell(0, 0, w * 1.08, h, 16), fill, 4, raw=True, off=False, seed=len(s))
        shape([(-w * .15, h * .3), (tail[0] * .8, tail[1] * .8), (w * .11, h * .3)], fill, 0, smooth=False, raw=True, off=False)
        text(s, 0, size * .33, size, color, f=f, raw=True)
def beetle(x, y, k=1., r=0., a=1., fill='#2f7f6b'):
    with at(x, y, k, r, a=a):
        for s in (-1, 1):
            for j in range(3): g = math.sin(I.now * 9 + j * 2 + s) * 5; line([(20 - j * 26, s * 30), (28 - j * 34 + g, s * 58), (44 - j * 46 + g, s * 72)], 5)
            line([(62, s * 10), (90, s * 22), (104, s * 14)], 3.5)
        shape(ell(-12, 0, 62, 44, 14), fill, 5); shape(ell(48, 0, 24, 30, 10), '#24524a', 5); line([(26, 0), (-74, 0)], 4)
        for (u, v) in ((-30, 20), (-30, -20), (4, 22), (4, -22)): dot(u, v, 6, '#f0c14b')
DR = [(-318, -78), (-200, -112), (-100, -104), (-30, -138), (64, -150), (150, -112), (188, -46), (176, -8), (190, 18), (158, 74), (120, 128), (128, 236), (-70, 236), (-62, 140), (-104, 74), (-118, 22), (-200, 26), (-318, 34), (-344, 14), (-316, -8), (-228, -22), (-150, -30), (-230, -40), (-322, -46), (-340, -62)]
def duck_rabbit(x, y, k=1., prog=1., fill='#f3d9a4', w=8, a=1.):
    with at(x, y, k, a=a):
        if prog >= 1: shape(DR, fill, w, seed=8)
        else: line(DR + [DR[0]], w, prog=prog, seed=8)
        if prog > .8:
            dot(58, -58, 13); line([(120, 0), (150, 8), (176, -4)], w * .6); line([(40, 150), (60, 180), (54, 214)], w * .5, a=.6); line([(-20, 160), (-8, 190), (-18, 220)], w * .5, a=.6)
def tool(kind, x, y, k=1., r=0., a=1.):
    with at(x, y, k, r, a=a):
        if kind == 'hammer': shape(box(-13, -60, 26, 230), '#b9854a', 5, smooth=False); shape([(-66, -104), (40, -104), (74, -84), (40, -58), (-66, -58)], '#7b858b', 5, smooth=False)
        if kind == 'saw':
            t = [(-150 + i * 15, 38 + (12 if i % 2 else 0)) for i in range(18)]; shape([(-150, -6), (110, -34)] + t[::-1], '#aab4b8', 4.5, smooth=False); shape([(104, -42), (176, -44), (188, 40), (106, 48)], '#a5532e', 5); shape(ell(146, 2, 18, 22, 10), 'bg', 4)
        if kind == 'glue':
            shape([(-70, -40), (70, -40), (60, 90), (-60, 90)], '#d1a43a', 5, smooth=False); shape(ell(0, -40, 72, 18, 14), '#f4e6bd', 5); line([(20, -36), (64, -160)], 12); line([(20, -36), (64, -160)], 6, '#a5532e'); shape([(-52, -34), (-34, -34), (-34, 16), (-43, 34), (-52, 16)], '#f4e6bd', 4)
        if kind == 'ruler':
            shape(box(-170, -20, 340, 40), '#e8c05a', 5, smooth=False); [line([(-150 + i * 20, -20), (-150 + i * 20, -2 if i % 5 else 8)], 3, amp=0) for i in range(16)]
        if kind == 'screws':
            for i in range(3): line([(-40 + i * 40, -20), (-40 + i * 40, 60)], 9); line([(-56 + i * 40, -24), (-24 + i * 40, -24)], 11)
def car(x, y, k=1., f=1, fill='#c8452e', a=1., lines=False):
    with at(x, y, k, f=f, a=a):
        fl = None if lines else fill
        for u in (-78, 80): shape(ell(u, -30, 32), None if lines else '#d9d2c0', 6); [line([(u, -30), (u + 28 * math.cos(q * 1.047), -30 + 28 * math.sin(q * 1.047))], 2.5, amp=0) for q in range(6)]; dot(u, -30, 6)
        shape([(-126, -44), (-126, -146), (6, -146), (22, -92), (106, -86), (112, -44)], fl, 5, smooth=False, seed=2); shape([(-112, -134), (-60, -134), (-60, -94), (-112, -94)], None if lines else '#f4ecd8', 4, smooth=False); shape([(-46, -134), (-4, -134), (6, -94), (-46, -94)], None if lines else '#f4ecd8', 4, smooth=False)
        for u in (-78, 80): line(arc(u, -34, 44, 3.5, 6.1, 7), 7)
        line([(-40, -40), (42, -40)], 6); dot(116, -72, 9, '#e8c05a')
def doll(x, y, k=1., r=0., a=1., fill='#3f7f8c', lines=False):
    with at(x, y, k, r, a=a):
        fl = None if lines else fill
        shape([(-16, -60), (16, -60), (22, 0), (4, 0), (0, -26), (-4, 0), (-22, 0)], fl, 4, smooth=False); shape([(-24, -120), (24, -120), (20, -56), (-20, -56)], fl, 4, smooth=False)
        line([(-22, -114), (-44, -76)], 9); line([(22, -114), (44, -76)], 9); shape(ell(0, -142, 21), None if lines else SKIN, 4)
def ladder(x0, y0, x1, y1, n=8, w=70, prog=1., labels=None, wood='#c79a5b', a=1., size=30):
    L = math.hypot(x1 - x0, y1 - y0); r = math.atan2(y1 - y0, x1 - x0)
    with at(x0, y0, 1, r, a=a):
        for i in range(n):
            u = L * (i + .7) / (n + .4)
            if u < L * prog:
                line([(u, -w / 2), (u, w / 2)], 15); line([(u, -w / 2), (u, w / 2)], 8, wood)
                if labels and i < len(labels):
                    with at(u, w / 2 + 34, 1, -r): text(labels[i], 0, 10, size, 'text')
        for s in (-1, 1): line([(0, s * w / 2), (L * prog, s * w / 2)], 17); line([(0, s * w / 2), (L * prog, s * w / 2)], 9, wood)
def piano(x, y, k=1., a=1.):
    with at(x, y, k, a=a):
        for u in (-120, 20, 130): line([(u, -70), (u, 0)], 9)
        shape([(-160, -110), (150, -110), (160, -70), (-160, -70)], '#2a2a2e', 4, smooth=False); shape([(-120, -110), (-150, -250), (-40, -262), (60, -220), (140, -200), (150, -110)], '#2a2a2e', 4); line([(-60, -112), (20, -214)], 5)
        shape(box(-168, -112, 60, 14), '#f4f1e6', 3, smooth=False)
def book(x, y, w, h, fill, title, k=1., r=0., a=1., size=40, sub=None, tc='#f3e8cf'):
    with at(x, y, k, r, a=a):
        shape(box(-w / 2 + 12, -h / 2 + 12, w, h), '#efe6d2', 4, smooth=False); shape(box(-w / 2, -h / 2, w, h), fill, 5, smooth=False); line([(-w / 2 + 26, -h / 2), (-w / 2 + 26, h / 2)], 3, a=.6)
        for i, s in enumerate(title.split('\n')): text(s, 12, -h * .22 + i * size * 1.2, size, tc, raw=True)
        if sub: text(sub, 12, h * .34, size * .6, tc, .85, raw=True)
