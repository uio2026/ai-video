"""One function for each shot: scene(s, t) puts everything in its place for one moment and says where the camera stands."""
from machine import *
from notes import *
from script import Q, START
pi = math.pi; sin, cos = math.sin, math.cos; hop = lambda u: max(sin(pi * min(max(u, 0), 1)), 0); VOICE = ('red', 'gold', 'blue'); SIX = ('red', 'gold', 'green', 'violet', 'blue', 'pearl')
def table(S, x=0., z=0.): S.add('box', (x, -.05, z), (60, .05, 24), 'walnut', I3, .02, mat='table', rough=.3)
def king(S, p, lean=0., turn=0., k=1., old=False, nod=0.):
    p = np.asarray(p, 'f8'); R = ry(turn) @ rz(lean) @ rx(nod); c = 'grey' if old else 'ivory'; q = lambda *a: p + R @ (V(*a) * k); S.add('king', p, (k, k, k), lerp(C['ivory'], C['grey'], .45) if old else 'ivory', R, mat='lacquer', rough=.22); S.box(q(0, 1.60, 0), (.025 * k, .13 * k, .025 * k), 'brass', R, mat='metal', rough=.25); S.box(q(0, 1.64, 0), (.08 * k, .025 * k, .025 * k), 'brass', R, mat='metal', rough=.25); S.add('cyl', q(0, 1.40, 0), (.285 * k, .022 * k, .285 * k), 'brass', R, mat='metal', rough=.3); return q
def bach(S, p, lean=0., turn=0., k=1., look=(0, 0), coat='coat', wig=True, nod=0., blink=0.):
    """A turned wooden doll in a wig. It faces +z; turn swings it round."""
    p = np.asarray(p, 'f8'); R = ry(turn) @ rz(lean) @ rx(nod); q = lambda *a: p + R @ (V(*a) * k); S.add('peg', p, (1.1 * k,) * 3, coat, R, mat='lacquer', rough=.38); S.ball(q(0, 1.22, 0), .22 * k, 'skin', R, mat='lacquer', rough=.45)
    for s in (-1, 1): S.add('box', q(s * .075 + look[0] * .02, 1.25 + look[1] * .02, .205), (.020 * k, .024 * k * (1 - .8 * blink), .012 * k), 'black', R, .012 * k, mat='lacquer', rough=.2); wig and S.box(q(s * .075, 1.31, .20), (.038 * k, .008 * k, .01 * k), 'wig', R @ rz(-.12 * s), .006, mat='cloth')
    S.ball(q(0, 1.195, .225), .034 * k, lerp(C['skin'], C['rose'], .4), mat='lacquer', rough=.5); S.box(q(0, 1.10, .200), (.035 * k, .006 * k, .008 * k), 'wine', R, .004)
    if wig:
        for i in range(26): a = i * 2.39996; h = i / 26; r = math.sqrt(1 - (1 - h * 1.05) ** 2) if h < .95 else 1.; x, y, z = r * .215 * cos(a), .24 * (1 - h * 1.05), r * .215 * sin(a); (z > .09 and y < .13) or S.ball(q(x, 1.24 + y, z - .02), .082 * k, 'wig', mat='cloth')
        for s in (-1, 1): [S.box(q(s * (.215 + .012 * j), 1.16 - .085 * j, -.015), (.060 * k, .036 * k, .070 * k), 'wig', R, .034 * k, mat='cloth') for j in range(3)]
        S.box(q(0, 1.00, .13), (.055 * k, .06 * k, .04 * k), 'ivory', R, .03, mat='cloth')
    else: S.add('cyl', q(0, 1.43, 0), (.12 * k, .03 * k, .12 * k), coat, R, mat='cloth')
    return q
def walk(t, v=1., k=.09): return k * abs(sin(t * 7 * v)), .06 * sin(t * 7 * v)
def piano(S, p, turn=0., lid=.6, k=1.):
    p = np.asarray(p, 'f8'); R = ry(turn); q = lambda *a: p + R @ (V(*a) * k); S.box(q(0, .62, 0), (.62 * k, .11 * k, .95 * k), 'wine', R, .05, mat='lacquer', rough=.18); S.box(q(0, .60, 1.02), (.60 * k, .035 * k, .14 * k), 'walnut', R, .01, mat='lacquer', rough=.3); [S.box(q(-.54 + .072 * i, .645, 1.04), (.032 * k, .016 * k, .115 * k), 'black', R, .006, mat='lacquer', rough=.25) for i in range(16)]; [S.box(q(-.504 + .072 * i, .665, .99), (.017 * k, .016 * k, .065 * k), 'ivory', R, .006, mat='lacquer', rough=.25) for i in range(15) if i % 7 not in (2, 6)]
    A = R @ rz(lid); S.box(q(-.60 + .60 * cos(lid), .74 + .60 * sin(lid), 0), (.62 * k, .018 * k, .93 * k), 'wine', A, .012, mat='lacquer', rough=.18); S.rod(q(.30, .72, .5), q(-.60 + 1.08 * cos(lid), .73 + 1.08 * sin(lid), .5), .012 * k, 'brass', mat='metal'); [S.cyl(q(x, .26, z), .035 * k, .26 * k, 'brass', mat='metal', rough=.3) for x, z in ((-.5, -.75), (.5, -.75), (-.5, .8), (.5, .8))]
def case(S, p, turn=0., k=1.): p = np.asarray(p, 'f8'); R = ry(turn); q = lambda *a: p + R @ (V(*a) * k); S.box(q(0, .24, 0), (.30 * k, .22 * k, .11 * k), 'maple', R, .05, mat='cloth'); [S.box(q(s * .16, .24, 0), (.025 * k, .225 * k, .116 * k), 'walnut', R, .01, mat='cloth') for s in (-1, 1)]; [S.rod(q(-.08 + .04 * i, .47 + .04 * sin(pi * i / 4), 0), q(-.04 + .04 * i, .47 + .04 * sin(pi * (i + 1) / 4), 0), .014 * k, 'walnut') for i in range(4)]
def plate(S, p, zh, en, w=1.5, turn=0., k=1., key=None):
    """A small brass sign on the table."""
    def fn(d, W_, H_): d.rounded_rectangle((8, 8, W_ - 8, H_ - 8), 30, fill=(214, 170, 82, 255), outline=(120, 84, 30, 255), width=8); f = font('cap', 118); L = f.getlength(en); f = font('cap', 118 * min(1, (W_ - 90) / L)); d.text((W_ / 2, H_ * .50), en, font=f, fill=(58, 34, 12, 255), anchor='ms'); d.text((W_ / 2, H_ * .84), zh, font=font('zh', 84), fill=(58, 34, 12, 255), anchor='ms')
    im = print_(('plate', en, zh, w), int(620 * w), 330, fn); R = ry(turn) @ rx(-.25); S.card(p, w * k, .80 * k * .62, im, R, .02, 'brass')
_T = {}
def tracks(k):
    if k not in _T:
        if k == 'hook': _T[k] = [Track(THEME, Q['hook'], 'gold', 0., 1.05, 60, .95)]
        if k == 'rules': _T[k] = [Track([n for n in v if n[0] < 124], Q['rules'], c, z, 1.15, 60, 1.05) for v, c, z in zip(fugue3(), VOICE, (0., .36, -.36))]
        if k == 'follow': _T[k] = [Track(up([n for n in v if 88 <= n[0] < 120], 0, -88), Q['follow'], c, z, 1.15, 60, 1.05) for v, c, z in zip(fugue3(), VOICE, (0., .36, -.36))]
        if k == 'crab': _T[k] = [Track(CRAB, Q['crab'], 'pearl', 0., .42, 60, 1.10, tint=.6), Track(back(CRAB, 72), Q['crab'], 'blue', 0., .42, 60, 1.10, flip=72 * Q['crab'])]
        if k == 'six': _T[k] = [Track([n for n in v if n[0] < 238], Q['six'], c, z, 1.0, 60, 2.15) for v, c, z in zip(fugue6(), SIX, (0., .34, -.34, .68, -.68, 1.02))]
        if k == 'stairs':
            per = 32 * Q['stairs']
            def place(R_):
                def f(t, y): a = -t / per * 2 * pi; return V(R_ * cos(a), y + t / per * CLIMB, R_ * sin(a)), ry(-a - pi / 2)
                return f
            _T[k] = [Track(v, Q['stairs'], c, 0., 2 * pi * R_ / per, 60, 1.22, place(R_), semi=.052, foot=lambda m: step_y(m)) for v, c, R_ in zip([[(a, d, p - 2 * int(a // 32)) for a, d, p in v] for v in rise(7)], VOICE, (1.55, 1.92, 2.29))]
        if k == 'hum': _T[k] = [Track([n for n in THEME if n[0] < 16], .34, 'gold', 0., .52, 60, .30, tint=.8)]
    return _T[k]
CLIMB = 2.3
step_y = lambda m: math.floor(m / Q['stairs'] + .001) / 32 * CLIMB + .12      # one stair for each quarter note
def view(eye, at, focus=None, **k): return dict(eye=V(*eye), at=V(*at), focus=V(*(focus if focus is not None else at)), **k)
def follow_(p, off, ahead=(.7, -.1, 0), **k): p = np.asarray(p, 'f8'); return dict(eye=V(p[0], 0, 0) + V(*off), at=V(p[0] + ahead[0], 1.25 + ahead[1], ahead[2]), focus=p, centre=V(p[0] + .8, 1., 0), radius=k.pop('radius', 5.2), **k)
def hook(s, t):
    S = Set(); m = t - START['hook']; T = tracks('hook')[0]; sp = T.speed
    if m < -.55:
        table(S); king(S, (-1.25, 0, 0), turn=.3, lean=-.05 * ss(3.4, 4.2, t)); bach(S, (1.25, 0, 0), turn=-.45, look=(-1, -1 if t > 3.6 else 0), nod=.10 * ss(3.4, 4.4, t)); x = float(keys(t, (3.4, -.78), (5.2, .74))); S.ball((x, BALL, .30), BALL, 'gold', rz(-x / BALL)); return S, view((lerp(-.5, .15, t / 7), 1.55, lerp(5.4, 4.6, t / 7)), (0, .80, 0), (.0, .7, .2), fov=31, lens=.05, radius=3., fade=ss(0, .7, t))
    if t < s.c(1) - .35: T.block(S, m, show=(5, 9)); p = T.marble(S, m); table(S, p[0]); return S, follow_((m * sp, p[1], 0), (-1.9 + .9 * ss(0, 14, m), 2.7 - .7 * ss(0, 14, m), 3.7), fov=35, lens=.045)
    u = t - s.c(1) + .35; f = lambda q: T.on[q] * sp; k = 1 if t < s.w(1, 'Then') - .1 else 2 if t < s.c(1, 1) else 3; b = [T.bars.copy()]; g = np.zeros(len(T.n)); g[{1: slice(0, 4), 2: slice(4, 5), 3: slice(5, 13)}[k]] = .9; b[0][:, 21] = g if t < s.e(1) + .3 else 0; S.block('box', b[0]); S.block('cyl', T.pins); table(S, 6)
    if t < s.c(2) - .3:
        L0, L1 = {1: (0, 3.2), 2: (3.2, 4.4), 3: (4.4, 10.2)}[k]; a0 = {1: s.c(1), 2: s.w(1, 'Then'), 3: s.c(1, 1)}[k]; d = {1: s.w(1, 'Then') - s.c(1), 2: s.c(1, 1) - s.w(1, 'Then'), 3: s.e(1) - s.c(1, 1)}[k]; r = min(max((t - a0) / d, 0), 1); tt_ = lerp(L0, L1, r) if k != 2 else lerp(3.0, 3.75, r); p = T.marble(S, tt_ + (0 if k != 1 else 0)); cx = float(keys(t, (s.c(1), 1.8), (s.w(1, 'Then') + .5, 3.6), (s.c(1, 1) + .4, 5.4), (s.e(1), 8.8))); return S, view((cx - .3, 1.9, 4.4), (cx, 1.15, 0), p, fov=36, lens=.04, centre=V(cx, 1, 0), radius=5.)
    S = Set(); table(S); king(S, (-.35, 0, -.3), turn=.2, k=1.0); S.ball((.55, BALL * 1.4, .5), BALL * 1.4, 'gold', rz(t * .3)); [S.rod((.55 + .34 * cos(a), 0, .5 + .34 * sin(a)), (.55 + .34 * cos(a), .52, .5 + .34 * sin(a)), .013, 'brass', mat='metal', rough=.25) for a in np.linspace(0, 2 * pi, 14, endpoint=False)]; h = .52 + 1.2 * (1 - ss(s.c(2) + .1, s.c(2) + .5, t)) * 0; S.add('cone', (.55, .50, .5), (.36, .30, .36), 'brass', mat='metal', rough=.25) if t > s.w(2, 'trap') - .1 else None; return S, view((.5, 1.35, 4.3), (.15, .52, 0), (.4, .4, .5), fov=30, lens=.05, radius=2.6)
def title(s, t):
    def fn(d, W_, H_): d.text((W_ / 2, H_ * .44), "The King's", font=font('cap', 250), fill=(255, 226, 150, 255), anchor='ms'); d.text((W_ / 2, H_ * .72), 'Unfair Tune', font=font('cap', 250), fill=(255, 226, 150, 255), anchor='ms'); d.text((W_ / 2, H_ * .93), '国王的难题', font=font('zh', 130), fill=(255, 214, 128, 255), anchor='ms')
    S = Set(); table(S); im = print_('title', 2000, 1000, fn); S.box((0, 1.55, -.9), (2.9, 1.45, .06), 'felt', r=.05, mat='cloth'); S.card((0, 1.55, -.835), 5.2, 2.6, im, d=.004, color='felt'); [S.box((0, 1.55 + q * 1.45, -.87), (2.96, .05, .10), 'brass', r=.03, mat='metal', rough=.3) for q in (-1, 1)]; [S.box((q * 2.92, 1.55, -.87), (.05, 1.49, .10), 'brass', r=.03, mat='metal', rough=.3) for q in (-1, 1)]
    for i, c in enumerate(SIX): u = t * 1.5 - .35 * i; x = -3.6 + 1.7 * u - .0; x = min(x, 2.3 - .62 * i) if u > 0 else -9; S.ball((x, BALL * 1.5, .55 + .25 * (i % 2)), BALL * 1.5, c, rz(-x / BALL / 1.5))
    return S, view((lerp(-.7, .5, t / 5), 1.55, lerp(6.6, 6.0, t / 5)), (0, 1.35, -.6), (0, 1.5, -.8), fov=35, lens=.04, centre=V(0, .8, 0), radius=4.2)
def visit(s, t):
    S = Set(); table(S); c = [s.c(i) for i in range(4)]
    if t < c[1] - .1: x = lerp(3.4, .25, ss(0, 4.2, t)); b, l = walk(t) if t < 4.2 else (0, 0); w = s.c(0, 1); bach(S, (x, b, .1), lean=l, turn=-.35 if t < w else .1, look=(0, -1) if t > w + 1 else (0, 0), nod=.12 * hop((t - w - .8) / 1.6)); case(S, (x + .62, b * .6, .15), .3); king(S, (-1.7, 0, -.5), turn=.4); return S, view((-.2, 1.5, 4.7), (.0, .78, 0), (x, .9, .1), fov=33, lens=.05, radius=3.2)
    if t < c[2] - .1:
        v = t - c[1]; g = s.w(1, 'pianos'); u = max(t - g, 0) * 1.05; 
        if t < g - .15: king(S, (-.5, 0, 0), turn=.2); S.rod((.35, .10, .75), (1.75, .10, .45), .042, 'maple', mat='lacquer', rough=.25); [S.ball((lerp(.35, 1.75, f), .148, lerp(.75, .45, f)), .020, 'black', mat='lacquer') for f in (.12, .42, .52, .62, .72, .82)]; [S.cyl((lerp(.35, 1.75, f), .10, lerp(.75, .45, f)), .05, .03, 'ivory', rz(pi / 2) @ rx(0) @ ry(.0), mat='lacquer') for f in (.25, .55)]; return S, view((.5, 1.4, 4.3), (.4, .72, 0), (.4, .6, .4), fov=32, lens=.05, radius=3.)
        [piano(S, (1.75 * i, 0, -.7), .25 * (-1) ** i, .65) for i in range(-1, 6)]; x = -1. + 1.55 * u; b, l = walk(t); king(S, (x + .75, b, .85), lean=-l, turn=.5, k=.72); bach(S, (x - .15, abs(.09 * sin(t * 7 + 1)), .95), lean=l, turn=.4, k=.72, look=(1, 0)); return S, view((x + .5, 1.65, 5.1), (x + .5, .72, 0), (x + .3, .7, .9), fov=35, lens=.05, centre=V(x + .5, .6, 0), radius=3.8)
    k = t - c[3]; roll = ss(s.w(3, 'gave') - .1, s.w(3, 'gave') + 1.1, t); king(S, (-1.05, 0, 0), turn=.45, lean=-.10 * hop((t - s.w(3, 'gave') + .3) / .9)); bach(S, (1.05, .06 * abs(sin(t * 9)) * (c[2] < t < s.e(2)), 0), turn=-.55, look=(-1, -1 if k > 0 else 0), lean=.04 * sin(t * 3)); t > c[3] - .2 and S.ball((lerp(-.60, .62, roll), BALL, .40), BALL, 'gold', rz(-roll * 14)); return S, view((lerp(.4, -.1, ss(c[2], c[3] + 2, t)), 1.45, 4.3), (0, .82, 0), (.4, .8, .2), fov=30, lens=.05, radius=2.8)
def rules(s, t):
    S = Set(); m = t - START['rules']; T = tracks('rules')
    if m < -.5: table(S); [bach(S, (x, .07 * abs(sin(t * 6 + i * 2.1)) * (int(t * 1.5) % 3 == i or t > s.c(0, 1)), z), turn=a, k=.9, coat=c, wig=False, look=(d, 0)) for i, (x, z, a, c, d) in enumerate(((-1.1, .1, .5, 'red', 1), (0, -.55, 0, 'gold', 0), (1.1, .1, -.5, 'blue', -1)))]; return S, view((0, 1.6, 4.7), (0, .68, 0), (0, .9, -.1), fov=30, lens=.05, radius=2.8)
    wide = ss(33, 38, m); x = m * T[0].speed; table(S, x); [(q.block(S, m, show=(6, 11)), q.marble(S, m)) for q in T]; y = float(keys(m, (0, 1.95), (13, 1.95), (16, 1.6), (34, 1.55), (37, 1.15))); return S, dict(eye=V(x - 2.0 - .4 * wide, 3.1 + .3 * wide, 4.2 + .9 * wide), at=V(x + .9, y, 0), focus=V(x, T[0].at(m)[1] if m < 14 else 1.5, 0), centre=V(x + 1., 1., 0), radius=5.8, fov=36, lens=.04)
def follow_starts(s): return s.e(0) + .45, s.e(1) + .45
def follow(s, t):
    S = Set(); a, b = follow_starts(s); T = tracks('follow'); L = 32 * Q['follow']; who, m = (0, t - a) if t < b - .9 else (2, t - b)
    if t < a - .5 or a + L + .2 < t < b - .5 or t > b + L + .2:
        table(S); pick = 0 if t < a else 2 if t < b else -1; g = ss(s.w(0, 'red') - .3, s.w(0, 'red') + .3, t) if pick == 0 else ss(s.w(1, 'blue') - .3, s.w(1, 'blue') + .3, t) if pick == 2 else 0
        for i, c in enumerate(VOICE): z = .1 + .55 * g * (i == pick); S.ball((-.62 + .62 * i, .20 + .05 * abs(sin(t * 5 + i)) * (pick == -1), z), .20, c, ry(t * .5 + i) @ rx(z))
        return S, view((0, 1.05, 2.9), (0, .26, 0), (-.62 + .62 * max(pick, 0), .2, .3 if pick >= 0 else 0), fov=30, lens=.05, radius=1.8)
    x = m * T[0].speed; table(S, x)
    for i, q in enumerate(T): on = i == who; q.block(S, m, 1. if on else .0, show=(6, 11), dim=0 if on else .78); q.marble(S, m, None if on else 'dark')
    p = T[who].at(m); return S, dict(eye=V(x - 1.7, 2.9, 4.4), at=V(x + .8, 1.25, 0), focus=p, centre=V(x + 1., 1., 0), radius=5.4, fov=33, lens=.05)
def ask(s, t):
    S = Set(); table(S); c = [s.c(i) for i in range(4)]
    if t < c[2] - .1:
        x6 = s.c(0, 1); king(S, (-1.35, .05 * abs(sin(t * 8)) * (t < x6), 0), turn=.4, lean=-.06 * hop((t - x6) / .6)); bach(S, (1.35, 0, 0), turn=-.45, look=(-1, -1) if t > x6 + .4 else (-1, 0), nod=.16 * ss(c[1], c[1] + .5, t), lean=.10 * ss(c[1] + .6, c[1] + 1.2, t), blink=float(c[1] + 1.4 < t < c[1] + 1.55))
        for i, q in enumerate(SIX): u = max(t - x6 + .1 - .12 * i, 0); y = BALL * 1.3 + abs(cos(min(u * 6, 7.85))) * 1.3 * math.exp(-u * 2.6) if u > 0 else 9; S.ball((-.62 + .25 * i, y, .55), BALL * 1.3, q, rz(i))
        return S, view((0, 1.5, 4.8), (0, .78, 0), (.3, .7, .3), fov=31, lens=.05, radius=3.)
    if t < c[3] - .1:
        v = t - c[2]; ow = s.c(2, 1); piano(S, (0, 0, -.3), .0, .8, 1.15); bach(S, (0, .03 * abs(sin(t * 11)), 1.55), turn=pi - .35 * ss(ow, ow + .4, t) * 0, k=.95) if t < s.w(2, 'Except') else bach(S, (0, 0, 1.55), turn=pi + (pi - .3) * ss(s.w(2, 'Except'), s.w(2, 'Except') + .5, t), k=.95, look=(0, -1)); [S.ball((-.5 + .2 * i, 1.55 + .32 * abs(sin(t * 5 + i * 1.3)), -.3 + .2 * sin(i * 2)), BALL, 'green', rz(t * 4 + i)) for i in range(6) if t > s.w(2, 'played') + .1 * i]
        [(king(S, (x, j, z), turn=a, k=.8) if i == 0 else bach(S, (x, j, z), turn=a, k=.75, coat=co, wig=i % 2 == 0)) for i, (x, z, a, co) in enumerate(((-1.6, .6, .7, None), (-2.2, -.2, .8, 'green'), (1.6, .6, -.7, 'wine'), (2.2, -.2, -.8, 'gold'))) for j in (.10 * abs(sin(t * 9 + i)) * (t > ow and t < s.w(2, 'Except')),)]; return S, view((0, 2.0, 5.4), (0, .85, 0), (0, 1., 1.), fov=34, lens=.05, radius=3.6)
    v = t - c[3]; g = s.c(3, 1); x = -.4 + 2.6 * ss(g, g + 3.2, t); b, l = walk(t) if t > g else (0, 0); bach(S, (x, b, .1), lean=l, turn=.6 if t > g else -.2, look=(0, -1) if t < g else (1, 0), nod=.1); case(S, (x - .62, b * .6, .2), -.3); S.ball((x - 1.15 + .05 * sin(t * 3), BALL, .55), BALL, 'gold', rz(-x / BALL)); return S, view((.5, 1.4, 4.6), (.5, .72, 0), (x, .8, .2), fov=32, lens=.05, radius=3.2)
def parcel(s, t):
    S = Set(); table(S); c = s.c(1); o = ss(s.c(0, 1) - .3, s.c(0, 1) + .5, t)
    def fn(d, W_, H_): d.text((W_ / 2, H_ * .42), 'Musicalisches', font=font('script', 118), fill=(30, 14, 6, 255), anchor='ms', stroke_width=3, stroke_fill=(30, 14, 6, 255)); d.text((W_ / 2, H_ * .70), 'Opfer', font=font('script', 150), fill=(30, 14, 6, 255), anchor='ms', stroke_width=3, stroke_fill=(30, 14, 6, 255)); d.line((W_ * .2, H_ * .82, W_ * .8, H_ * .82), fill=(48, 28, 16, 255), width=6)
    im = print_('opfer', 1000, 700, fn)
    if t < c - .1:
        S.box((0, .32, 0), (.85, .32, .60), 'paper', r=.03, mat='cloth'); A = rx(-1.9 * o); S.box((0, .68 + .58 * sin(1.9 * o) * 1., -.60 + .60 * cos(1.9 * o)), (.88, .035, .62), 'paper', A, .02, mat='cloth'); o < .05 and (S.box((0, .72, 0), (.06, .012, .63), 'wine', r=.008, mat='cloth'), S.box((0, .72, 0), (.89, .012, .06), 'wine', r=.008, mat='cloth'), S.cyl((0, .735, 0), .13, .022, 'wax', mat='lacquer', rough=.3)); S.card((1.55, .42, .35), 1.15, .80, im, ry(-.45) @ rx(-.18), .012)
        for i, q in enumerate(SIX): u = max(t - s.c(0, 1) - .1 - .14 * i, 0); a = i * 1.05; r = .95 * min(u * 1.3, 1) + .25; y = max(.70 + 2.6 * u - 4.4 * u * u, BALL); o > .3 and u > 0 and S.ball((r * cos(a) * 1.3 - .1, y, .9 + r * sin(a) * .5), BALL, q, rz(u * 9))
        return S, view((.5, 1.9, 4.4), (.35, .50, 0), (.2, .6, .4), fov=32, lens=.05, radius=3.)
    def lock(d, W_, H_): d.rounded_rectangle((10, 10, W_ - 10, H_ - 10), 60, fill=(214, 170, 82, 255), outline=(120, 84, 30, 255), width=10); d.ellipse((W_ * .5 - 70, H_ * .28, W_ * .5 + 70, H_ * .28 + 140), fill=(40, 22, 8, 255)); d.polygon([(W_ * .5 - 34, H_ * .45), (W_ * .5 + 34, H_ * .45), (W_ * .5 + 66, H_ * .78), (W_ * .5 - 66, H_ * .78)], fill=(40, 22, 8, 255))
    L = print_('lock', 500, 500, lock)
    for i in range(3): x = -1.35 + 1.35 * i; S.box((x, .42, 0), (.46, .40, .34), ('red', 'gold', 'blue')[i], r=.05, mat='lacquer', rough=.25); S.card((x, .42, .345), .50, .50, L, d=.02, color='brass'); S.ball((x + .1 * sin(t * 2 + i), BALL * 1.2, .85), BALL * 1.2, ('red', 'gold', 'blue')[i], rz(t + i))
    return S, view((lerp(-.6, .5, (t - c) / 4), 1.5, 4.4), (0, .45, 0), (0, .45, .35), fov=32, lens=.05, radius=3.)
def crab(s, t):
    S = Set(); m = t - START['crab']; A, B = tracks('crab'); L = A.len; mid = L * A.speed / 2; table(S, mid); b = A.bars.copy(); g = np.zeros(len(A.n))
    for T, q in ((A, m), (B, m)):
        if 0 <= q < L: i = int(np.clip(np.searchsorted(T.on, q, side='right') - 1, 0, len(g) - 1)); u = q - T.on[i]; k = i if T is A else len(g) - 1 - i; g[k] = max(g[k], math.exp(-u * 2) * .9 + .2)
    b[:, 21] = g; S.block('box', b); S.block('cyl', A.pins)
    for T, c, x0 in ((A, 'red', -.35), (B, 'blue', L * A.speed + .35)):
        if m < -.45: S.ball((x0, .35 + BALL + .05 * abs(sin(t * 4)) * (t > s.w(0, 'One' if c == 'red' else 'other')), 0), BALL, c, rz(0)); S.cyl((x0, .17, 0), .13, .17, 'brass', mat='metal', rough=.3)
        elif m < L + .12: S.cyl((x0, .17, 0), .13, .17, 'brass', mat='metal', rough=.3); T.marble(S, max(m, -.45), c)
        else: S.cyl((x0, .17, 0), .13, .17, 'brass', mat='metal', rough=.3); S.ball((L * A.speed + .35 if c == 'red' else -.35, .35 + BALL, 0), BALL, c)
    near = hop((m - L / 2 + 3.2) / 6.4); dx = float(keys(t, (0, -3.6), (3.2, -3.6), (6.6, 3.6), (9.2, 0))) if m < 0 else 0; z = float(keys(t, (0, 4.6), (6.8, 4.6), (9.4, 10.4))) if m < 0 else lerp(10.4, 4.8, near ** .8); a = .10 * sin(m * .12); return S, dict(eye=V(mid + dx + z * sin(a), 1.75 + .06 * z, z * cos(a)), at=V(mid + dx, lerp(1.05, 1.25, near), 0), focus=V(mid + dx, 1.3, 0), centre=V(mid + dx * .5, 1., 0), radius=7., fov=36, lens=.05, soft=.12)
def tower(t):
    m = t - START['stairs']; per = 32 * Q['stairs']
    if m < per + 3.6: return m
    u = m - per - 3.6; return per + 3.6 + u + 1.05 * u * u
def stairs(s, t):
    S = Set(); T = tracks('stairs'); per = 32 * Q['stairs']; m = min(tower(t), per * 6.9); table(S); h = max(m, 0) / per * CLIMB; S.cyl((0, 9., 0), .20, 9., 'brass', mat='metal', rough=.3); q0 = int(max(m, 0) / Q['stairs']); lo, hi = max(q0 - 44, 0), q0 + (15 if m > 0 else 30)
    for k in range(lo, hi): a = -(k + .5) / 32 * 2 * pi; y = k / 32 * CLIMB + .06; S.box((1.36 * cos(a), y, 1.36 * sin(a)), (1.18, .05, .235), lerp(C['maple'], C['walnut'], .25 + .35 * (k % 2)), ry(-a), .02, mat='lacquer', rough=.35)
    for q in T:
        b = q.bars.copy(); u = m - q.on; b[:, 21] = np.where((u >= 0) & (m < q.off + .5), np.exp(-np.maximum(u, 0) * 2.2) * .9 + .2, 0); k = (q.on >= lo * Q['stairs']) & (q.on < hi * Q['stairs'] - .1); S.block('box', b[k]); S.block('cyl', q.pins[k]); q.marble(S, max(m, -1.))
    a = -m / per * 2 * pi if m > 0 else 0.; m1 = per + 3.6; ca = a + .25 if m < m1 else -m1 / per * 2 * pi + .25 - .16 * (t - START['stairs'] - m1); ca += .5 * (1 - ss(0, START['stairs'] + 1.5, t))
    for i, n in enumerate(('C', 'D', 'E', 'F♯', 'G♯', 'B♭', 'C')):
        if CLIMB * i > h + 1. or CLIMB * i < h - 5: continue
        def fn(d, W_, H_, n=n): d.ellipse((10, 10, W_ - 10, H_ - 10), fill=(226, 184, 96, 255), outline=(120, 84, 30, 255), width=14); d.text((W_ / 2 - (60 if len(n) > 1 else 0), H_ * .69), n[0], font=font('cap', 310), fill=(40, 20, 6, 255), anchor='ms'); len(n) > 1 and d.text((W_ / 2 + 105, H_ * .52), n[1], font=ImageFont.truetype(str(HERE / 'build/fonts/NotoSerifSC.ttf'), 200), fill=(40, 20, 6, 255), anchor='ms')
        S.rod((2.86, CLIMB * i + .02, .1), (2.86, CLIMB * i + .62, .1), .018, 'brass', mat='metal', rough=.3) if i else S.rod((2.86, 0, .1), (2.86, .62, .1), .018, 'brass', mat='metal', rough=.3); S.card((2.86, CLIMB * i + .88, .1), .56, .56, print_(('key', i), 500, 500, fn), ry(pi / 2), .02, 'brass'); i and S.rod((2.45, CLIMB * i + .06, .1), (2.86, CLIMB * i + .06, .1), .03, 'brass', mat='metal', rough=.3)
    far = ss(START['stairs'] + m1, s.dur, t); r_ = lerp(5.6, 8.6, far); return S, dict(eye=V(r_ * cos(ca), h + 2.5, r_ * sin(ca)), at=V(.5 * cos(ca), h + .85 - 1. * far, .5 * sin(ca)), focus=V(2. * cos(ca), h + 1., 2. * sin(ca)), centre=V(0, h + .8, 0), radius=4.6, fov=38, lens=.05, fog=.03)
def six(s, t):
    S = Set(); m = t - START['six']; T = tracks('six')
    if m < -.5: table(S); king(S, (-1.0, 0, -.2), turn=.35, k=1.05); g = ss(.5, 1.6, t); [S.ball((.1 + .27 * i, BALL * 1.3 + .02, .45 + .08 * (i % 2)), BALL * 1.3 * ss(s.c(0, 1) - .1 + .1 * i, s.c(0, 1) + .15 + .1 * i, t), c, rz(i)) for i, c in enumerate(SIX)]; S.ball((.4, 1.2 + .05 * sin(t * 2), .0), .16, 'gold', ry(t)); return S, view((.1, 1.4, 4.4), (0, .8, 0), (.2, .8, .2), fov=31, lens=.05, radius=2.8, expo=1.)
    x = m * T[0].speed; table(S, x); w = float(keys(m, (0, 0), (14, .25), (34, .55), (66, 1.)))
    for q in T:
        if m > q.on[0] - 12: q.block(S, m, show=(7, 13)); m > q.on[0] - 1.1 and q.marble(S, m)
    sw = .5 * sin(m * .07); return S, dict(eye=V(x - 2.4 + 1.2 * sw, 3.2 + 1.2 * w, 4.6 + 2.4 * w), at=V(x + 1.1 + .5 * w, lerp(2.1, 1.75, w), .15), focus=V(x, 2., .2), centre=V(x + 1.4, 1.2, 0), radius=7.2, fov=37, lens=.045, fog=.03, fade=1 - ss(s.dur - 1.6, s.dur - .1, t))
def rain(S, t, n, seed=0, z0=1.2):
    """Marbles pour in, bounce and roll away."""
    R = np.random.default_rng(seed); X, Z, T0, vx, c = R.uniform(-2.6, 2.6, n), R.uniform(-1.6, z0, n), R.uniform(0, 1, n) ** 1.3 * 3.2, R.uniform(-.25, .25, n), R.integers(0, 6, n)
    for i in range(n):
        u = t - T0[i]
        if u < 0: continue
        y, h, v0 = 0, 3.2 + R.random(), 0; tf = math.sqrt(2 * h / 7.)
        if u < tf: y = h - 3.5 * u * u
        else:
            w = u - tf; v0 = 7 * tf * .42
            while v0 > .25 and w > 2 * v0 / 7: w -= 2 * v0 / 7; v0 *= .45
            y = max(v0 * w - 3.5 * w * w, 0) if v0 > .25 else 0
        x = X[i] + vx[i] * u; S.ball((x, y + BALL, Z[i]), BALL, SIX[c[i]], rz(-x / BALL) @ rx(i))
def answer(s, t):
    S = Set(); table(S); c = [s.c(i) for i in range(6)]; E = V(-1.15, 0, 0)
    if t < c[1] - .1: king(S, (0, 0, -.2), turn=.1, lean=0); S.box((1.15, .12, .45), (.42, .11, .30), 'paper', ry(-.3), .02, mat='cloth'); S.box((1.15, .235, .45), (.43, .008, .05), 'wine', ry(-.3), .006, mat='cloth'); return S, view((lerp(.4, 0, t / 5), 1.4, 4.4), (.25, .74, 0), (0, .9, 0), fov=30, lens=.05, radius=2.6, fade=ss(0, .8, t))
    x = lerp(3.2, 1.15, ss(c[1] - .1, c[1] + 2.0, t)); b, l = walk(t) if t < c[1] + 2 else (0, 0); S.add('bishop', (x, b, 0), (1, 1, 1), 'walnut', ry(-.4) @ rz(l), mat='lacquer', rough=.25); S.ball((x, 1.46 + b, 0), .05, 'brass', mat='metal'); king(S, E, turn=.4, old=True, lean=.05 - .05 * sin(t * 2.2) * (c[2] < t < c[3]), nod=.05)
    if t > s.c(1, 1) + .2 and t < c[2]: q = ss(s.c(1, 1) + .2, s.c(1, 1) + .8, t); bach(S, (.05, 0, -1.3), k=.95 * q, look=(0, 0))
    if c[2] + 1.55 < t < c[3] - .05:
        T = tracks('hum')[0]; m = t - c[2] - 1.75; o = T.bars.copy(); u = m - T.on; o[:, 21] = np.where((u >= 0) & (m < T.off + .5), np.exp(-np.maximum(u, 0) * 2.2) * .9 + .2, 0); o[:, 0] += -.55; o[:, 1] += 1.05; o[:, 2] += -.35; o[:, 12:16] *= 1; S.block('box', o); p = T.at(m) + V(-.55, 1.05, -.35); S.ball(p, BALL * .8, 'gold', rz(-m * 6))
    if t >= c[3] and t < c[5]:
        n = 0 if t < s.c(3, 1) else 4 if t < s.w(3, 'five') - .2 else 5 if t < s.w(3, 'eight') - .2 else 8; n = 3 if t > c[4] + .15 else n; cols = ('red', 'gold', 'blue', 'green', 'violet', 'pearl', 'red', 'gold'); at0 = {4: s.c(3, 1), 5: s.w(3, 'five') - .2, 8: s.w(3, 'eight') - .2, 3: 0, 0: 0}[n]
        for i in range(8): old = {4: 0, 5: 4, 8: 5}.get(n, 9); y = .9 * hop((t - at0) / .5) * (i >= old); i < n and S.ball((.02 - .23 * (n - 1) / 2 + .23 * i, .8 + y * .5 + .03 * sin(t * 3 + i), -.1), BALL, cols[i], rz(i + t * .0)); u = t - c[4] - .15; n == 3 and 3 <= i and u < 1.2 and S.ball((-.78 + .23 * i, max(.8 - 3.4 * u * u, BALL), -.1 + 1.2 * max(u - .4, 0)), BALL, cols[i], rz(u * 14))
    if t >= c[5]: rain(S, t - s.c(5, 1) + .2, 150, 3); [S.ball((-.21 + .23 * i, .8 + .03 * sin(t * 3 + i), -.1), BALL, q) for i, q in enumerate(VOICE)]
    return S, view((lerp(.5, 0, ss(c[1], c[3], t)), 1.65, lerp(5.0, 4.7, ss(c[1], c[3], t))), (0, .85, 0), (0, .8, .1), fov=33, lens=.05, radius=3.4)
def credit(s, t):
    S = Set(); table(S); rain(S, t + 3.4 + .8, 150, 3)
    def fn(d, W_, H_): d.text((W_ / 2, H_ * .62), 'Uio  ·  Claude', font=font('cap', 190), fill=(255, 226, 150, 255), anchor='ms')
    S.box((0, 1.25, -1.9), (1.9, .55, .05), 'felt', r=.05, mat='cloth'); S.card((0, 1.25, -1.845), 3.5, 1.0, print_('credit', 1750, 500, fn), d=.004, color='felt'); [S.box((0, 1.25 + q * .55, -1.88), (1.94, .035, .08), 'brass', r=.02, mat='metal', rough=.3) for q in (-1, 1)]; king(S, (-2.3, 0, -1.0), turn=.4, k=.9); bach(S, (2.3, 0, -1.0), turn=-.4, k=.9, blink=float(3. < t < 3.15)); return S, view((0, 1.7, lerp(5.6, 6.0, t / 8)), (0, .75, -.6), (0, 1.1, -1.4), fov=34, lens=.04, radius=4., fade=1 - ss(s.dur - 1.3, s.dur - .15, t))
SCENES = dict(hook=hook, title=title, visit=visit, rules=rules, follow=follow, ask=ask, parcel=parcel, crab=crab, stairs=stairs, six=six, answer=answer, credit=credit)

def overlay(im, s, t):
    """The word that is hidden in Bach's Latin sentence: its first letters light up one by one."""
    if s.id != 'six' or not s.c(5) + .9 < t < s.e(5) + .3: return im
    a = ss(s.c(5) + .9, s.c(5) + 1.3, t) * (1 - ss(s.e(5) - .1, s.e(5) + .3, t)); h, w = im.shape[:2]; z = h / 1080; words = 'Regis Iussu Cantio Et Reliqua Canonica Arte Resoluta'.split(); f = font('cap', 53 * z); gap = 20 * z; T0 = [s.w(5, q) for q in words]; L = [f.getlength(q) for q in words]; o = Image.new('RGBA', (w, h)); d = ImageDraw.Draw(o); x = (w - sum(L) - gap * 7) / 2; X = []
    for q, l, t0 in zip(words, L, T0): on = ss(t0 - .1, t0 + .15, t); X.append(x); c = tuple(int(v) for v in lerp(np.array((225, 218, 200)), np.array((255, 196, 60)), on)); d.text((x, 130 * z), q[0], font=f, fill=(*c, 255), anchor='ls'); d.text((x + f.getlength(q[0]), 130 * z), q[1:], font=f, fill=(225, 218, 200, int(255 - 120 * on)), anchor='ls'); x += l + gap
    f2 = font('cap', 104 * z); W2 = sum(f2.getlength(q[0]) + 14 * z for q in words); x = (w - W2) / 2
    for q, t0 in zip(words, T0): on = ss(t0, t0 + .3, t); d.text((x, 262 * z), q[0], font=f2, fill=(255, 196, 60, int(255 * on)), anchor='ls'); x += f2.getlength(q[0]) + 14 * z
    o = np.asarray(o).astype('f4'); m = o[..., 3:] / 255 * a; g = cv2.GaussianBlur(m[..., 0], (0, 0), 16 * z)[..., None]; x_ = im[..., :3].astype('f4') * (1 - np.clip(g * 1.6, 0, .6)); im = im.copy(); im[..., :3] = np.clip(x_ + (o[..., :3] - x_) * m + .5, 0, 255); return im
