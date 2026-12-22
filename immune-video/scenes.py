"""One function for each shot: fn(shot, u) draws the picture u seconds into the shot."""
import math
import poster as P, cells as C
from poster import W, H, at, blend, box, bump, cam, clamp, clip, disc, dot, ease, ell, ground, hit, inn, jelly, lerp, line, noise, out, pop, ramp, rays, rect, rnd, shadow, shape, star, text
SCENES = {}
def scene(f): SCENES[f.__name__.rstrip('_')] = f; return f


def counter_room(u, number, open_=1.):
    ground('sea', 'deep', .9, (W * .5, H * .25), (W * .5, H * 1.25)); rect(0, 0, W, 610, blend('teal', 'sea', .45), shade='sea', frm=(0, 120), to=(0, 640))
    for i in range(7): x = -40 + i * 320; rect(x, 60, 26, 550, 'sea', .55)
    rect(0, 610, W, 14, 'deep'); rect(0, 624, W, 456, blend('sand', 'amber', .35), shade='brick', sa=.75, frm=(0, 700), to=(0, 1120))
    for i in range(-3, 13): line([(W / 2 + (i - 4.5) * 190, 624), (W / 2 + (i - 4.5) * 420, H)], 3, 'brick', .35, smooth=False)
    rect(1290, 84, 520, 150, 'black', .3); rect(1280, 74, 520, 150, 'navy', r=6); text('LYMPH NODE · ENQUIRIES', 1540, 138, 50, 'cream'); text('淋巴结问询处', 1540, 194, 42, 'mustard', f='zhead')
    rect(120, 84, 330, 176, 'deep', r=8); rect(134, 98, 302, 88, 'black'); text(f'{int(number):07,}'.replace(',', ' '), 285, 172, 80, 'coral'); text('NOW ASKING  正在询问', 285, 230, 27, 'sand', f='zh')
def counter_desk():
    rect(1160, 560, 800, 60, 'amber', shade='brick'); rect(1190, 620, 740, 470, 'brick', shade='wine', frm=(1190, 620), to=(1300, 1000)); [rect(1230 + i * 180, 660, 140, 240, 'wine', .5) for i in range(4)]
def clock(x, y, r, turn):
    dot(x + 5, y + 7, r + 8, 'black', .35); dot(x, y, r + 8, 'deep'); dot(x, y, r, 'paper')
    for i in range(12): q = i * math.tau / 12; line([(x + r * .82 * math.cos(q), y + r * .82 * math.sin(q)), (x + r * .93 * math.cos(q), y + r * .93 * math.sin(q))], 5, 'navy', smooth=False)
    for L, w, q in ((.5, 9, turn / 12), (.76, 6, turn)): q -= math.pi / 2; line([(x, y), (x + r * L * math.cos(q), y + r * L * math.sin(q))], w, 'navy', smooth=False)
    dot(x, y, 8, 'coral')


@scene
def counter(s, u):
    """The courier asks, and asks, and asks."""
    ask = s.line(3)[0]; no = [s.line(i)[0] for i in (4, 5, 6, 7)]; fast = s.line(8)[0]; yes = s.line(9)[0]
    # the queue: who stands at the counter, counted in steps
    pos = 0.
    for i, t in enumerate(no): pos += ease(u, t + .28, t + .62)
    run = ramp(u, fast - .1, yes - 1.0); pos += 26 * (run * run * (3 - 2 * run)); last = 30; num = 1 + pos + 12470 * run ** 2
    counter_room(u, num); clock(560, 170, 78, u * .25 + 40 * run ** 2 * math.tau * .5)
    k = ease(u, yes - .15, yes + .4)
    with cam(1 + .10 * k, W / 2 - 60 * k, H / 2 + 20 * k):
        for j in range(int(pos) + 9, int(pos) - 3, -1):
            d = j - pos; x = 980 - d * 215; y = 700 + 14 * abs(math.sin(pos * math.pi)) * (d < 8)
            if d < -.02: x = 980 + d * 60; y = 700 - d * 620       # turned away: down through the floor hatch, politely
            if d < -1.2 or x < -160: continue
            good = j == last; kind = 'star' if good else C.KEYS[(j * 5 + 3) % 8]; here = abs(d) < .3
            at_desk = here and u > ask; nod = 0
            for i, t in enumerate(no):
                if i == j: nod = 10 * math.sin((u - t) * 22) * bump(u, t - .05, t + .5, .1)
            jump = -70 * abs(math.sin((u - yes) * 6)) * math.exp(-(u - yes) * 1.6) if good and u > yes else 0
            with at(x + nod, y + jump, .96):
                shadow(0, 100 - jump, 78); C.tcell(kind, 'happy' if good and u > yes else 'tired' if (j * 7) % 3 == 0 else 'ok', (.9 if here else .5, -.2), j, talk=.9 * bump(u, no[j], no[j] + .3, .08) if j < 4 else .9 * bump(u, yes, yes + .45, .1) if good else 0, glow=k if good else 0, arm=k if good else 0)
        lift = ease(u, ask - .3, ask)
        with at(1500, 452 + 4 * math.sin(u * 2), 1.18, f=-1): C.dendritic('tired' if .5 < run < 1 else 'happy' if u > yes + .2 else 'ok', (.8, .2), badge=1 - lift, hold=lift, talk=.7 * bump(u, ask, ask + .9, .1) * abs(math.sin(u * 14)))
        counter_desk(); C.paperstack(1820, 560, 8 + int(22 * run), seed=4)
    # what the shapes mean, while the voice explains them
    a = s.line(0)[0]; h = s.cue('shape') if u > 0 else 0
    C.badge('T CELL', 'T细胞', 330, 420, out(u, s.cue('t') - .1, s.cue('t') + .25) * (1 - ease(u, ask - .6, ask - .3)), 'brick')
    f = bump(u, s.line(1)[0] - .1, s.line(2)[0] - .1, .3)
    if f > 0:
        spin = u * 9
        for i, kd in enumerate(C.KEYS): q = i * math.tau / 8 + spin * .12; C.key(kd, 980 + 205 * math.cos(q), 300 + 62 * math.sin(q), 24, 'cream', f)
    m = bump(u, s.line(2)[0], ask - .3, .3)
    if m > 0:                                             # one in a million, as dots
        with at(1000, 300, .92, a=m):
            rect(-330, -170, 660, 300, 'deep', .92, r=8)
            for i in range(40):
                for j in range(17): dot(-312 + i * 16, -152 + j * 16.6, 4.6, 'mustard' if (i, j) == (27, 9) else 'sky', 1. if (i, j) == (27, 9) else .55)


import scenes_a  # noqa: E402  (each file adds its shots to SCENES)
for _m in ('scenes_b', 'scenes_c'):
    try: __import__(_m)
    except ModuleNotFoundError as e:
        if e.name != _m: raise
