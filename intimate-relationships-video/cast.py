"""Who and what appears: people made of rounded parts, the bench they are building, the screw that is always left over."""
import math
import numpy as np
from leaflet import *

# hair as balls on a head of radius 1: x to the person's left, y up, z forward, radius
HAIR = {
    'curly': [(math.sin(a) * r, y, math.cos(a) * r - .22, q) for y, r, q, n in ((.98, .32, .40, 4), (.66, .78, .40, 8), (.25, .98, .36, 9)) for a in [PI * (.30 + 1.40 * i / (n - 1)) if y < .9 else 2 * PI * i / n for i in range(n)]] + [(math.sin(a) * .62, .80, math.cos(a) * .62, .34) for a in (-.7, 0, .7)],
    'short': [(0, .30, -.34, 1.03), (.34, .82, .28, .36), (-.10, .92, .30, .38), (-.45, .74, .26, .34)],
    'side': [(0, .28, -.34, 1.04), (-.42, .84, .34, .40), (.02, .98, .34, .42), (.42, .86, .24, .38), (-.72, .52, .28, .30)],
    'bob': [(0, .24, -.36, 1.10), (.70, -.18, -.10, .55), (-.70, -.18, -.10, .55), (0, -.10, -.45, .85), (.44, .78, .30, .40), (-.44, .78, .30, .40), (0, .88, .34, .42)],
    'long': [(0, .26, -.36, 1.07), (.72, -.25, -.20, .50), (-.72, -.25, -.20, .50), (.70, -.85, -.25, .45), (-.70, -.85, -.25, .45), (0, -.6, -.55, .75), (0, -1.15, -.55, .62), (.42, .84, .24, .40), (-.42, .84, .24, .40)],
    'bun': [(0, .28, -.34, 1.04), (.38, .82, .28, .38), (-.38, .82, .28, .38), (0, 1.32, -.30, .46)],
    'mohawk': [(0, 1.05 - .55 * (i / 6) ** 2, .55 - .28 * i, .30) for i in range(7)],
    'tail': [(0, .28, -.34, 1.04), (.36, .84, .28, .38), (-.36, .84, .28, .38), (0, .50, -1.20, .38), (0, .12, -1.42, .34), (0, -.30, -1.45, .27)],
    'afro': [(0, .62, -.50, 1.22), (.70, .50, -.40, .84), (-.70, .50, -.40, .84), (0, 1.12, -.12, .84)],
    'rim': [(math.sin(a) * .93, .02, math.cos(a) * .93, .28) for a in [PI * (.42 + 1.16 * i / 8) for i in range(9)]],
    'none': []}
SKIN = {'a': (1., .985, .96), 'b': (.90, .82, .74), 'c': (.70, .58, .49), 'd': (.97, .92, .85)}
WHO = {  # hair, its colour, skin, top, legs, height, girth, extras
    'A': dict(hair='curly', skin='c', top=GREY, legs=DARK, k=.92, g=1.06),
    'B': dict(hair='side', skin='d', top=WHITE, legs=MID, k=1.05, g=.94, glasses=True),
    'old1': dict(hair='bun', hc=(.86, .86, .87), skin='a', top=MID, legs=GREY, k=.84, skirt=True), 'old2': dict(hair='rim', hc=(.86, .86, .87), skin='b', top=WHITE, legs=DARK, k=.88, g=1.15, beard=(.86, .86, .87)),
    'm1': dict(hair='short', skin='c', top=WHITE, legs=DARK, k=1.02, beard=INK), 'm2': dict(hair='mohawk', skin='a', top=DARK, legs=MID, k=1.0),
    'w1': dict(hair='long', skin='d', top=WHITE, legs=DARK, k=.92, skirt=True), 'w2': dict(hair='afro', skin='c', top=MID, legs=DARK, k=.98),
    'h1': dict(hair='none', scarf=GREY, skin='b', top=GREY, legs=GREY, k=.92, skirt=True), 't1': dict(hair='tail', skin='a', top=GREY, legs=WHITE, k=.95), 'x1': dict(hair='bob', skin='b', top=WHITE, legs=GREY, k=.90), 'n1': dict(hair='none', skin='c', top=GREY, legs=DARK, k=1.0, g=1.12, glasses=True)}


def person(S, who, x=0., z=0., yaw=0., y=0., L=None, R=None, legs=None, sit=0., lean=0., tilt=0., look=0., nod=0., roll=0., eyes=(0, 0), blink=0., mouth='smile', brow=0., t=0., k=1., big=0., walk=None, at=O, bend=(.15, -.8), spin=0., feet=None):
    """One figure. L and R are where the hands are: x to the person's left, y up from the floor, z forward, in units of a person 2.7 high.
    look, nod, roll turn the head; eyes shift the pupils (big=1 gives eyes with whites); walk is a phase; sit lowers the hips by that much."""
    w = WHO[who]; q = w['k'] * k; g = w.get('g', 1.); S.group(); B = at.at(x, y, z, yaw + (S.turn if not sit and at is O else 0), k=q); br = .012 * math.sin(t * 2.1 + x * 3); hip = 1.02 - sit; T = B.at(0, hip, 0, 0, lean, tilt); sk = SKIN[w['skin']]; add = dict(part=None)
    if walk is not None: sw = math.sin(walk); hip += .05 * abs(math.cos(walk)); T = B.at(0, hip, 0, 0, lean + .05, tilt + .03 * sw)
    # legs
    for i, s in ((0, 1), (1, -1)):
        f = np.array(feet[i], 'f8') if feet else np.array([s * .19, .10, .55 * (sit > .3)], 'f8')
        if walk is not None: a = math.sin(walk + (0 if s > 0 else PI)); f = np.array([s * .16, .10 + .20 * max(0, math.cos(walk + (0 if s > 0 else PI))), .42 * a])
        pts, end = limb((s * .19, hip - .05, 0), f, .98, (s * .06, .25 if sit > .3 else 0, 1.), 9); S.hose(pts, .125 * g, w['legs'], B); S.ball(end[0], end[1] - .02, end[2] + .09, (.125, .10, .21), INK, B, plain=True)
    # trunk
    if w.get('skirt'): S.lathe(((0, -.40), (.44 * g, -.42), (.27 * g, .12), (0, .12)), 0, 0, .02 if sit < .3 else .16, w['legs'], T, R=rot(0, -.9 if sit > .3 else 0))
    S.ball(0, .02, 0, (.27 * g, .20, .25 * g), w['legs'], T); S.hose([(0, -.06 + 1.06 * i / 8, 0) for i in range(9)], [g * r for r in (.335, .335, .335, .335, .33, .32, .30, .265, .19)], w['top'], T, flat=True)
    N = T.at(0, 1.02 + br, .01, look, nod, roll); S.hose([(0, 0, 0), (0, .16, 0)], .10, sk, N); D = N.at(0, .50, .02, k=.44)
    # arms, whose hands are given from the floor
    Bi = np.linalg.inv(T.R)
    for s, h in ((1, L), (-1, R)):
        sh = np.array([s * .31 * g, .86 + br, 0]); hd = np.array([s * .44, .72 + .02 * math.sin(t * 2 + s), .10]) if h is None else np.array(h, 'f8')
        if walk is not None and h is None: hd = np.array([s * .42, .80, -.38 * math.sin(walk + (0 if s > 0 else PI))])
        hl = Bi @ (B(*hd) - T.o); pts, end = limb(sh, hl, 1.02, (s * bend[0], bend[1], -.35), 10); S.hose(pts[:8], .098, w['top'], T); S.hose(pts[7:], .072, sk, T); S.ball(*end, .108, sk, T)
    # head
    p = S.n + 5000; S.ball(0, 0, 0, (.95, 1.04, .95), sk, D); S.ball(0, -.06, .98, (.13, .12, .13), sk, D); [S.ball(s * .95, -.02, -.05, (.14, .20, .17), sk, D) for s in (1, -1)] if not w.get('scarf') else None
    def skin(ax, ay, r=1.): return .95 * r * math.sin(ax) * math.cos(ay), 1.04 * r * math.sin(ay), .95 * r * math.cos(ax) * math.cos(ay)
    ex, ey = eyes; op = max(.12, 1 - blink)
    if (t * .37 + rnd(x, z, len(who)) * 7) % 3.1 < .09: op = .12
    for s in (1, -1):
        if big: S.ball(*skin(s * .36, .16, .90), (.235, .26 * op, .16), (1, 1, 1), D); S.ball(*skin(s * .36 + ex * .17, .16 + ey * .20, 1.045), (.095, .115 * op, .05), INK, D, plain=True)
        else: S.ball(*skin(s * .33 + ex * .14, .10 + ey * .13, .985), (.085, .125 * op, .05), INK, D, plain=True)
        b = brow if not isinstance(brow, tuple) else brow[(1 - s) // 2]; S.hose([skin(s * (.20 + .13 * j) + ex * .05, .44 + .12 * big + .10 * max(b, 0) + (1 - j) * (.05 + (.10 if b < 0 or mouth in ('sad', 'flat', 'wave') else .02) * b) + .03 * (j == 1), 1.01) for j in range(3)], .034, INK, D, plain=True)
        if w.get('glasses') and not big: S.hose([skin(s * .33 + .24 * math.cos(a), .10 + .26 * math.sin(a), 1.10) for a in np.linspace(0, 2 * PI, 17)], .022, INK, D, plain=True)
    if w.get('glasses') and not big: S.hose([skin(a, .13, 1.12) for a in (-.09, 0, .09)], .022, INK, D, plain=True)
    M = {'smile': ((-.24, -.36), (-.12, -.45), (0, -.48), (.12, -.45), (.24, -.36)), 'grin': ((-.34, -.30), (-.18, -.47), (0, -.53), (.18, -.47), (.34, -.30)), 'flat': ((-.18, -.42), (0, -.42), (.18, -.42)), 'sad': ((-.22, -.50), (-.1, -.43), (0, -.41), (.1, -.43), (.22, -.50)), 'wry': ((-.20, -.44), (-.05, -.45), (.10, -.42), (.24, -.33)), 'wave': ((-.24, -.42), (-.12, -.37), (0, -.43), (.12, -.48), (.24, -.42))}
    if mouth == 'o': S.ball(*skin(0, -.45, .97), (.11, .13, .06), INK, D, plain=True)
    elif mouth == 'open' or mouth == 'talk': v = 1. if mouth == 'open' else .35 + .65 * abs(math.sin(t * 9.) * math.sin(t * 5.3 + 1)); S.ball(*skin(0, -.45, .95), (.20, .17 * v, .08), INK, D, plain=True)
    else: S.hose([skin(a, b, 1.) for a, b in M[mouth]], .034, INK, D, plain=True)
    if w.get('beard'): S.hose([skin(a, b, .93) for a, b in ((-1.15, -.18), (-.8, -.55), (-.35, -.85), (0, -.92), (.35, -.85), (.8, -.55), (1.15, -.18))], (.16, .22, .27, .30, .27, .22, .16), w['beard'], D, plain=w['beard'] is INK)
    if w.get('scarf'): c = w['scarf']; S.ball(0, .10, -.16, (1.10, 1.14, 1.04), c, D); S.hose([(math.sin(a) * .93, -.05 + 1.02 * math.cos(a), .42) for a in np.linspace(0, 2 * PI, 25)], .17, c, D); S.ball(0, -1.0, 0, (.82, .42, .72), c, D)
    hc = w.get('hc', INK); pn = S.n + 9000
    for a, b, c, r in HAIR[w['hair']]: S.ball(a, b, c, r, hc, D, part=pn, plain=hc is INK, soft_=0) if 0 else S.add(m_ball(), 0, (r, r, r), D, hc, (a, b, c), part=pn, soft=True, plain=hc is INK)
    return D
def hand(x, y, z): return x, y, z


SCREW = ((0, 0), (.10, .04), (.13, .10), (.13, .92)) ; SHAFT = [(0, -1.42), (.05, -1.36)]
for _i in range(9): SHAFT += [(.17, -1.26 + .135 * _i), (.115, -1.20 + .135 * _i)]
SHAFT += [(.125, .02), (.36, .06), (.40, .14), (.36, .25), (.22, .33), (0, .35)]; SHAFT = tuple(SHAFT)
def screw(S, at, k=1., a=1.):
    """The one left over: it hangs head up, its head at the origin."""
    S.group(); q = at.at(k=k); S.lathe(SHAFT, 0, 0, 0, RED, q, a=a); S.box(0, .335, 0, .19, .03, .045, INK, q, plain=True, a=a); S.box(0, .335, 0, .045, .03, .19, INK, q, plain=True, a=a)
def leftover(S, u, t0, x, z, k=.42, h=3.2):
    """A screw drops out of nowhere, bounces, and rolls over on its side. Returns where it is."""
    if u < t0: return None
    y = fall(u, t0, h, 15, .42); w = ease(u, t0 + .1, t0 + .95); at = At(x + .5 * w, y + .17 * k + .6 * k * (1 - w), z + .1 * w, .9 + 3.2 * w, 0, (1.5 - 6.28 * (1 - w)) if u < t0 + .95 else 1.5 + .10 * math.sin((u - t0) * 5) * math.exp(-(u - t0) * 1.2)); screw(S, at, k); return at.o


# the bench: name, centre, half sizes, tone; it is as wide as two people
BENCH = [('left', (-1.25, .55, 0), (.07, .55, .46), WHITE), ('right', (1.25, .55, 0), (.07, .55, .46), WHITE), ('rail', (0, .62, -.10), (1.18, .11, .05), GREY), ('seat', (0, .98, .05), (1.42, .06, .56), PALE), ('back1', (0, 1.42, -.50), (1.42, .13, .05), WHITE), ('back2', (0, 1.85, -.56), (1.42, .13, .05), WHITE), ('post1', (-1.0, 1.42, -.57), (.06, .58, .04), GREY), ('post2', (1.0, 1.42, -.57), (.06, .58, .04), GREY)]
AWAY = dict(left=(-1.6, 0, .2), right=(1.6, 0, .2), rail=(0, -.05, 1.5), seat=(0, 1.35, .6), back1=(0, .9, -1.1), back2=(0, 1.35, -1.3), post1=(-.5, 1.0, -.6), post2=(.5, 1.0, -.6))
ORDER = ['left', 'right', 'rail', 'seat', 'post1', 'post2', 'back1', 'back2']
def bench(S, at=O, k=lambda n: 1., wob=0., a=1., one=True, only=None):
    """k(part name): 0 far apart as in an exploded view, 1 in its place. wob rocks it on its short leg."""
    if one: S.group()
    B = at.at(1.25 if wob < 0 else -1.25, 0, 0, 0, 0, wob).at(-1.25 if wob < 0 else 1.25)
    for n, c, h, col in BENCH:
        if only and n not in only: continue
        if not one: S.group()
        e = 1 - k(n); d = AWAY[n]; S.box(*(p + q * e for p, q in zip(c, d)), *h, col, B, a=a)
    return B


def book(S, at, w=.8, h=1.1, d=.2, op=0., col=RED, pages=WHITE):
    """A closed book standing up, its spine to its left. op opens the cover."""
    S.group(); S.box(0, h, 0, w - .04, h - .05, d - .04, pages, at); S.box(-w, h, 0, .03, h, d, col, at); S.box(0, h, -d, w, h, .025, col, at); c = at.at(-w, h, d, -op * 2.6); S.box(w, 0, 0, w, h, .025, col, c); return c.at(w, 0, .027)
def carton(S, at, hx, hy, hz, flaps=0., col=CARD):
    """A cardboard box without a top; flaps: 0 shut, 1 thrown open."""
    S.group(); t = .03; S.box(-hx, hy, 0, t, hy, hz, col, at); S.box(hx, hy, 0, t, hy, hz, col, at); S.box(0, hy, -hz, hx, hy, t, col, at); S.box(0, hy, hz, hx, hy, t, col, at); S.box(0, t, 0, hx, t, hz, col, at)
    for s in (1, -1): S.box(-s * hx / 2, 0, 0, hx / 2, t * .8, hz, col, At(R=at.R @ rot(0, 0, -s * flaps * 2.2), o=at(s * hx, 2 * hy, 0)))
def heart(S, at, k=1., th=.16, col=RED, a=1.): S.group(); S.slab(HEART, 0, 0, 0, k, th, col, at, a=a)
def table(S, at, hx=1., y=1., hz=.6, col=WHITE): S.group(); S.box(0, y - .05, 0, hx, .05, hz, col, at); [S.box(a * (hx - .1), (y - .1) / 2, b * (hz - .1), .05, (y - .1) / 2, .05, col, at) for a in (1, -1) for b in (1, -1)]
def chair(S, at, col=PALE): S.group(); S.box(0, .60, 0, .40, .05, .38, col, at); [S.box(a * .34, .28, b * .32, .04, .28, .04, col, at) for a in (1, -1) for b in (1, -1)]; [S.box(a * .34, 1.05, -.34, .04, .45, .04, col, at) for a in (1, -1)]; S.box(0, 1.32, -.34, .38, .16, .035, col, at)
SIT = dict(sit=.28, feet=((.17, .10, .62), (-.17, .10, .62)))
def lamp_(S, at): S.group(); S.cyl(0, .04, 0, .28, .04, DARK, at); S.cyl(0, 1.2, 0, .03, 1.2, DARK, at); S.lathe(((.42, 0), (.20, .45)), 0, 2.2, 0, PALE, at)
