"""What happens behind each door. A scene is a function (shot, seconds) that returns the pieces in the tray; CAM holds the camera, NOTE what is printed inside the open door."""
from art import *
R_ = {d[0]: rects()[d[0]] for d in DOORS}
HFOV = 2 * math.atan(math.tan(math.radians(15)) * 16 / 9)
def V(door, x, y, span, ox=.05, oy=.03): r, u = R_[door], unit(door); return (r[0] + x * u, r[1] + y * u, span * u, ox, oy)
WIDE, TITLE_ = (0., 0., 74., .02, .02), (0., .2, 106., .0, .0)
DOOR = dict(hook='locks', title='locks', cal='locks', locks='locks', claude='claude', no='claude', horse='claude', open='open', labs='labs', party='labs', maths='science', broken='breakins', eye='watch', library='web', fee='web', cuba='world', people='people', bye='farewell', made='made', help='last', end='last')
LAST = {d: i for i, d in DOOR.items()}
wob = lambda u, a, n=3, f=26., g=.05: g * math.sin((u - a) * f) * math.exp(-(u - a) * 6) if 0 < u - a < 1.2 else 0.
def knocks(u, *A): return sum(max(0., 1 - abs(u - a - .05) / .05) * .10 for a in A)
def hinge(m, x, y, w, a, **k):
    """A small door in the tray that turns on its left edge; a up to 80 degrees."""
    c = math.cos(a); return item(m, x + c * w / 2, y, sx=max(c, .05), tilt=(min(math.sin(a) * w, 1.5) / max(c * w, .3), 0.), z=.05 + min(math.sin(a) * w, 1.5) / 2, **k)

# ---------------------------------------------------------------- one: the locks
def broken_lock(x, y, k, s=1., **o): """k from 0 (whole) to 1 (in two pieces)"""; q = k; return [item('lockL', x - .95 * q * s, y - .25 * q * s, s, r=.22 * q, **o), item('lockR', x + .95 * q * s, y - .5 * q * s, s, r=-.30 * q, **o)] if k > 0 else [item('lock', x, y, s, **o)]
def hook(s, u): t = s.w(1, 'Now') + .22 if len(s.lines) > 1 else 9; return broken_lock(5, 10.2, .30 * pop(u, t, .25) if u > t else 0, 1.25)
def title(s, u): return broken_lock(5, 10.2, .30, 1.25)
SMALL = (('mail', 2.5, 10.4, .74), ('phone', 7.5, 9.9, .62), ('chat', 2.5, 7.8, .70), ('card', 7.4, 7.5, .70))
def locks(s, u):
    crack = s.w(2, 'broken'); whole = ease(.4, 1.6, u); k = .30 * (1 - whole) if u < crack else .30 + .9 * pop(u, crack, .5) if u >= crack else 0.; new = s.w(3, 'new'); gone = ease(new - .5, new + .5, u); L = []
    if u < crack: k = .30 * (1 - whole); k = 0. if k < .004 else k
    L += [dict(q, y=q['y'] - 12 * gone * gone) for q in broken_lock(5, 14.4, k, 1.0)] if gone < 1 else []
    if u > new: y = lerp(22, 14.4, pop(u, new, .6)); L.append(item('lock2', 5, y, 1.0, col=WHITE))
    for i, (m, x, y, z) in enumerate(SMALL):
        a = s.c(0, 1) + .25 * i; p = pop(u, a); L.append(item(m, x, y, z * p, col=MILK)); q = pop(u, s.c(0, 2) + .18 * i, .3)
        if q > 0:
            w = pop(u, new + .5 + .2 * i, .35); L += [item('lock', x + 1.0, y - .55, .30 * q, z=.5)] if u < crack + .15 * i else [dict(b, z=.5) for b in broken_lock(x + 1.0, y - .55, 1., .30)] if w <= 0 else [item('lock2', x + 1.0, y - .55, .30 * w, z=.5, col=WHITE)]
    a = s.w(1, 'how') - .3; q = pop(u, a, .35) * (1 - ease(crack - .5, crack, u)); L.append(item('ask', 8.5, 14.6, 1.0 * q, r=-.15, col=MILK))
    a = s.c(4, 0); up = ease(s.w(4, 'stop'), s.w(4, 'stop') + 1.6, u); q = pop(u, a - .2); L.append(item('key', 5, lerp(11.6, 26, up), 1.05 * q, z=.9, r=-.1 + .5 * up, col=GOLD, mat=FOIL)); return L

# ---------------------------------------------------------------- two: Claude
TOK = 'the', 'cat'
def claude(s, u):
    L = []; a1, a2 = 1.35 * ease(s.c(1, 1) - .15, s.c(1, 1) + .7, u), 1.35 * ease(s.c(1, 2) - .1, s.c(1, 2) + .7, u); off = ease(s.c(2, 0) - .8, s.c(2, 0) + .1, u)
    if off < 1: L += [item('key', 5.1, 5.8 + 9 * off * off, 1.05, r=.15, col=GOLD, mat=FOIL, hm=.55 + .45 * (a2 > .5)), dict(hinge('d2', 1.9, 6.0, 6.2, a2), y=6.0 + 14 * off * off), dict(hinge('d1', .9, 6.2, 8.2, a1, ), y=6.2 + 14 * off * off, z=hinge('d1', .9, 6.2, 8.2, a1)['z'] + .45)]
    t = s.w(2, 'building') if False else s.c(2, 0); [L.append(item(f'tok {ch}', 2.3 + 2.7 * i, 8.6 - 2.8 * r_, 1.12 * pop(u, t + .5 + .16 * (i + 3 * r_)), r=.05 * math.sin(i * 5 + r_), col=(DARK, MILK, WHITE)[(i + r_) % 3])) for r_, w in enumerate(TOK) for i, ch in enumerate(w)]
    b = s.w(2, 'refuse'); [L.append(item('bar', 1.3 + 1.85 * i, lerp(19., 6.4, clamp((u - b - .09 * i) / .32) ** 2) + wob(u, b + .09 * i + .32, g=.25), 1.12, z=.95, col=DARK)) for i in range(5) if u > b]
    f = s.w(3, 'ideas') if len(s.lines) > 3 else 99
    for i in range(34):
        q = u - f - .07 * i
        if q > 0: x0, y0 = 1.6 + (i * 2.39) % 7, 5 + (i * 1.7) % 4; ang = .6 + (i * .77) % 1.9; d = 1.6 * q + 1.5 * q * q; L.append(item('sprinkle', x0 + math.cos(ang) * d, y0 + math.sin(ang) * d, 1.3, r=i + q * 3, z=1.5, col=((.95, .55, .10), (.95, .85, .3), (.35, .75, .95), (.98, .98, .95))[i % 4]))
    return L
KN = (('knock1', 2.7, 9.3), ('knock2', 7.3, 9.3), ('knock3', 5.0, 4.4))
def no(s, u):
    L = []; hit = (s.w(2, 'No', 0), s.w(2, 'No', 1), s.w(3, 'No', 0)); ask = (s.c(2, 0), s.c(2, 1), s.c(3, 0)); yes = s.w(3, 'yes'); off = ease(s.c(4, 0) - .9, s.c(4, 0) - .1, u)
    for i, (m, x, y) in enumerate(KN):
        p = pop(u, .25 + .15 * i); sh = wob(u, ask[i], f=40, g=.10) + wob(u, ask[i] + .45, f=40, g=.10); y2 = y + 14 * off * off; a = 1.3 * ease(yes - .1, yes + .5, u) if i == 2 else 0.
        L.append(dict(hinge(m, x - 1.95, y2, 3.9, a), x=x - 1.95 + math.cos(a) * 1.95 + sh, sx=math.cos(a) * p, sy=p)); j = s.w(0, ('biology', 'hacking', 'cryptography')[i]); q = pop(u, j, .3)
        if i < 2 or u < yes: L.append(item('lock', x + 1.35 + sh, y2 - 1.65, .30 * q, z=.55))
        if u > hit[i] and not (i == 2 and u > yes): k = clamp((u - hit[i]) / .14); L.append(item('no', x, y2 - .2, lerp(2.2, .80, k), z=.5, r=(-.10, .08, -.06)[i], col=DARK, hm=k))
    if u > s.w(3, 'ID'): k = ease(s.w(3, 'ID') - .1, s.w(3, 'ID') + .6, u); L.append(item('idcard', lerp(14, 8.7, k), 4.0 + 14 * off * off, .72, z=1.0, r=.12))
    if u > yes: L.append(item('yes', 5.0, 4.2 + 14 * off * off, .72 * pop(u, yes, .3), z=.6, col=WHITE))
    a = s.c(4, 0) - .1
    if u > a:
        k = ease(a, a + .8, u); lo = ease(s.c(4, 1), s.c(4, 1) + 1.4, u); L += [item('lock', 2.4 + 2.6 * i, lerp(17, 7.6, k) + .0, .62, r=.0 + .35 * lo * (-1) ** i * abs(math.sin(u * 2.2 + i)), col=(DARK, MILK, DARK)[i]) for i in range(3)]
    b = s.c(4, 2); q = pop(u, b, .5); L.append(item('key', 5., 3.6, .95 * q * (1 - ease(s.c(5, 0) - .6, s.c(5, 0) - .1, u)), r=.1, col=GOLD, mat=FOIL)); l = s.c(5, 0)
    if u > l - .4: up = ease(s.w(5, 'pulling') - .1, s.w(5, 'pulling') + 2.0, u); L = [dict(x, x=x['x'] - 1.4 * ease(l - .4, l + .3, u)) for x in L]; L.append(item('ladder', 8.2, lerp(-6, 5.4, ease(l - .4, l + .3, u)) + 15 * up, 1.0, z=.5, col=MILK))
    return L
def horse(s, u):
    x, y, k = 5.1, 7.0, .95; L = [item('horse', lerp(18, x, ease(.1, 1.2, u)), y, k)]; hx, hy = x - .60 * k, y - .10 * k; o = ease(s.w(0, 'hidden') - .1, s.w(0, 'hidden') + .8, u) * (1 - ease(s.c(4, 1), s.c(4, 1) + .5, u)); look_ = s.c(0, 2)
    if u > 1.2: L.append(item('hole', hx, hy, k, col=(.008, .004, .003), mat=PAPER, z=.75)); g = pop(u, look_ - .3, .4) * (o > .5); [L.extend((item('eyeball', hx + d * .42 * k, hy + .05, .48 * k * g, z=1.05, hm=.5, col=(.85, .83, .78)), item('pupil', hx + d * .42 * k + .11 * math.sin(u * 2.6), hy + .05 + .05 * math.sin(u * 1.7), .55 * k * g, z=1.36, col=(.01, .008, .008)))) for d in (-1, 1)]; a = 1.38 * o; L.append(dict(hinge('hatch', hx - .95 * k, hy, 1.9 * k, a, s=k), z=1.33 + .4 * math.sin(a)))
    for i, (m, w, X, Y) in enumerate((('tg_test', s.w(1, 'test'), 5.0, 1.9), ('tg_ser', s.w(2, 'details'), 2.7, 10.7), ('tg_set', s.w(2, 'details') + .3, 8.0, 10.7), ('tg_vpn', s.w(2, 'details') + .6, 7.3, 3.4))): q = pop(u, w, .35) * (1 - ease(s.w(2, 'deleted') + .15 * i, s.w(2, 'deleted') + .5 + .15 * i, u)); L.append(item(m, X, Y, q, z=1.4, r=(-.02, .06, -.05, .04)[i]))
    a = s.w(3, 'licence') - .3
    if u > a: k2 = ease(a, a + .7, u) * (1 - ease(s.c(4, 0) - .2, s.c(4, 0) + .5, u)); L.append(item('licence', lerp(16, 6.2, k2), 6.2, .98, z=1.6, r=-.06))
    return L
tag('tg_test', 'a test against fraud', zh='反欺诈测试', size=.62); tag('tg_ser', 'serial numbers', zh='序列号', size=.56); tag('tg_set', 'settings', zh='设置', size=.56); tag('tg_vpn', 'VPN: yes or no', zh='是否用VPN', size=.56)

# ---------------------------------------------------------------- three: open models
tag('tg_11', '11 months', zh='11个月', size=.95); tag('tg_who', 'And you are…?', zh='请问您是？', size=.72)
def open_(s, u):
    L = []; w0 = s.c(2, 0) - .3; W1 = (s.w(1, 'Amazon'), s.w(1, 'DeepSeek'), s.w(1, 'Mistral')); lap = s.w(2, 'laptop') - .9; wash = s.c(3, 1) - .5
    for i in range(16):
        q = pop(u, .9 + .06 * i, .35) * (1 - ease(W1[0] - .35, W1[0] - .02, u)); L.append(item(('praline', 'praline2')[i % 2], 1.5 + 2.55 * (i % 4), 8.4 - 2.3 * (i // 4), 1.05 * q, r=i, col=(DARK, MILK, WHITE, RUBY)[(i * 3 + i // 4) % 4]))
    sh = ease(lap - .2, lap + .8, u); off = ease(wash - .7, wash, u)
    for i, (m, a) in enumerate(zip(('ergo', 'deep', 'mist'), W1)): L.append(item(m, 5.35, lerp(8.3 - 2.65 * i, 7.1 - .92 * i, sh) - 14 * off * off, lerp(1.08, .52, sh) * pop(u, a, .4), z=.5 * sh, col=(DARK, MILK, WHITE)[i]))
    if u > lap: L.append(item('laptop', 5.35, lerp(-6, 5.7, ease(lap, lap + .8, u)) - 14 * off * off, 1.15, col=MILK)); L.append(item('tg_11', 5.35, 2.75 - 9 * off, pop(u, s.w(2, 'eleven'), .35), z=.75))
    nv = s.w(6, 'Nvidia') - .5; o2 = ease(nv - .5, nv + .2, u); bk = s.c(5, 1)
    if u > wash: L.append(item('capitol', lerp(5.35, 3.4, ease(s.c(4, 0) - .3, s.c(4, 0) + .5, u)), lerp(-6, 6.4, ease(wash, wash + .8, u)) - 16 * o2 * o2, lerp(1.1, .72, ease(s.c(4, 0) - .3, s.c(4, 0) + .5, u)), col=WHITE))
    c = s.w(4, 'check') - .2; q = 1 - o2
    if u > c: L.append(item('tg_who', 3.4, 3.2, pop(u, c, .35) * q, z=.6))
    d = s.w(4, 'download') - .2; sw = ease(bk - .5, bk + .2, u)
    if u > d: L += [item('deep', lerp(18, 7.4, ease(d, d + .7, u)) + 12 * sw, 7.3, .60, col=MILK), item('lock', 8.9 + 12 * sw, 6.5, .42 * pop(u, s.w(4, 'Chinese'), .3), z=.6)]
    if u > bk - .5: L.append(item('book', lerp(18, 8.0, sw), 6.6 - 16 * o2 * o2, .92, col=RUBY)); L.append(item('idcard', 8.0, lerp(-5, 5.4, ease(s.w(5, 'papers') - .2, s.w(5, 'papers') + .5, u)) - 16 * o2 * o2, .66, z=1., r=-.08))
    if u > nv: L += [item('oven', lerp(-7, 5.35, ease(nv, nv + .7, u)), 5.9, 1.18, col=MILK), item('chip', lerp(-7, 5.35, ease(nv, nv + .7, u)), 5.35, .85, z=.9, col=DARK)]; b = s.w(6, 'bake') - .3; [L.append(item('praline2', 5.35 + (2.6 + 2.2 * (i % 2)) * (-1) ** (i // 2) * ease(b + .15 * i, b + .9 + .15 * i, u), 3.4 - .4 * (i % 3), 1.0 * pop(u, b + .15 * i, .3), z=.3, col=(WHITE, RUBY, DARK, MILK)[i % 4])) for i in range(4)]
    return L

# ---------------------------------------------------------------- four: the other laboratories
GRID = [(e, i, r_) for r_, row in enumerate((('H', '', '', 'He'), ('', 'C', 'Ne', ''), ('Ti', '', '', ''))) for i, e in enumerate(row)]
def labs(s, u):
    L = []; g = s.w(0, 'GPT63') - .1; sk = s.w(0, 'Skydive') - .1; a = s.c(1, 0) - .4; off = ease(a - .3, a + .4, u)
    if off < 1:
        L.append(item(letters('GPT-6.3', 1.7), 5.15, lerp(5.2, 8.2, ease(sk - .3, sk + .4, u)) + 9 * off, pop(u, g, .45)))
        P = ((2.6, 4.9), (6.9, 5.6), (5.0, 2.9), (8.6, 3.2)); T_ = [sk + .5 + .8 * i for i in range(4)]; [L.append(item('window', x, y - 9 * off, .95 * pop(u, t, .3), z=.12 * i, col=(MILK, WHITE, DARK, RUBY)[i])) for i, ((x, y), t) in enumerate(zip(P, T_))]
        if u > sk: pos = keys(u, (sk, (9.5, 9.0)), *((t, (x + .8, y - .5)) for (x, y), t in zip(P, T_))); L.append(item('cursor', pos[0], pos[1] - 9 * off, .85 - .12 * sum(max(0., 1 - abs(u - t) / .1) for t in T_), z=.8, col=WHITE))
    run = s.w(1, 'run') - .1; th = s.c(2, 1) - .1
    if u > a:
        for n, (e, i, r_) in enumerate(GRID):
            p = pop(u, a + .05 * n, .35); up = {'He': 'Helium', 'Ti': 'Titanium'}.get(e); z = .55 * bump(u, s.w(1, up) - .1, s.w(1, up) + .9, .2) if up else 0.; q = 1. if e else 1 - ease(run + .1 * (n % 5), run + .5 + .1 * (n % 5), u); L.append(item(f'el {e}' if e else 'el', 1.35 + 2.55 * i, 8.0 - 2.55 * r_, .84 * p * q * (1 + .12 * z), z=z, col=(DARK, MILK)[(i + r_) % 2]))
        for e, x, y in (('H', 1.35, 8.0), ('C', 3.9, 5.45)):
            if u > th: k = ease(th + (e == 'C') * .5, th + 2.2 + (e == 'C') * .5, u); L.append(item(f'el {e}', x - (x + 3) * k * k, y - .5 * k, .84, z=.75 * min(1, k * 6), r=.25 * k, col=WHITE))
    return L
slab('poem', 2.0, 2.5, '#fffaf0', lambda c: [c.drawLine(-.7, .85 - .32 * i, (.7, .3, .55, .1, .65)[i], .85 - .32 * i, pen(.10, '#8a6a5a')) for i in range(5)], .10)
def party(s, u):
    L = []; po = s.w(1, 'poetry') - .3; so = s.w(2, 'songs') - .2; da = s.w(2, 'daughter') - .2; we = s.c(3, 0) - .2; st = s.w(5, 'stopped'); live_ = min(u, st); k = ease(we, we + 1.1, live_); G = ease(da - .8, da, live_) * (1 - k); d0 = s.w(1, 'dozens') - .3; work = 1 - ease(po - .3, po + .3, live_)
    L.append(item('chip', 5.15, 8.3, 1.05 * pop(u, d0 - .3) * (1 - ease(we - .4, we + .2, live_)), z=.0)); fl = s.w(0, 'locked') + .3; L += [item('lock', 5.15, lerp(5.6, -8, clamp((u - fl) / .9) ** 2), 1.15 * pop(u, .2, .4), r=.9 * clamp((u - fl) / .9) + wob(u, fl - .5, g=.15))] if u < fl + 1 else []
    for i in range(24):
        c_, r_ = i % 8, i // 8; x0, y0 = 1.25 + 1.12 * c_, 6.0 - 1.35 * r_; beat = abs(math.sin(live_ * 7 + (c_ + r_) * .0)) * .10 * work + abs(math.sin(live_ * 3.1 + i * 1.7)) * .16 * (1 - work); a = 2 * math.pi * i / 24; gx, gy = 5.15 + 3.5 * math.cos(a), 5.2 + 2.9 * math.sin(a); side = -1 if i % 2 else 1; wx, wy = 5.15 + side * (1.6 + 1.15 * (i // 2 % 3)), 7.3 - 1.45 * (i // 6)
        if i < 2: wx, wy = 5.15 + side * .72, 8.7
        x = lerp(lerp(x0, gx, G), wx, k); y = lerp(lerp(y0, gy, G), wy, k); L.append(item(('praline', 'praline2')[i % 3 == 1], x, y + beat, .62 * pop(u, d0 + .04 * i, .3), r=.25 * math.sin(live_ * 3 + i) * (1 - work), col=(DARK, MILK, DARK, RUBY)[i % 4]))
        if i < 2 and k > .6: q = pop(live_, we + 1.0, .4); L.append(item('bow', wx, wy + beat - .55, .75 * q, z=.75, col=(.9, .2, .25)) if i else item('tophat', wx, wy + beat + .62, .80 * q, z=.62, hm=1.2, col=(.02, .02, .025)))
    for i in range(7):
        q = pop(live_, po + .22 * i, .4) * (1 - ease(da - .9, da - .3, live_)); L.append(item('poem', 1.3 + 1.3 * i, 7.9 - 1.3 * (i % 2) + .15 * math.sin(live_ * 2 + i), .62 * q, z=.9, r=.18 * math.sin(i * 2.1)))
        q = pop(live_, so + .18 * i, .3) * (1 - ease(da - .6, da, live_)); L.append(item('note', 1.0 + 1.4 * i, 2.7 + .8 * (i % 2) + .3 * math.sin(live_ * 4 + i), .72 * q, z=.95, col=WHITE))
    q = pop(live_, da, .5); L.append(item('small', lerp(5.15, 5.15, k), lerp(5.2, 7.15, k) + .10 * abs(math.sin(live_ * 5)), 1.0 * q, z=.05, col=WHITE))
    if live_ > we + .8:
        for i in range(70): q = live_ - we - .8 - .045 * i; y = 11.5 - q * (2.0 + (i * .37) % 1.2); y = max(y, .5 + (i * 1.37) % 8.4); L.append(item('sprinkle', .5 + (i * 3.77) % 9.3 + .2 * math.sin(q * 3), y, 1.0, z=.9 if y > 9 else .55, r=i + q * 2 * (y > .6 + (i * 1.37) % 8.4), col=((.95, .30, .35), (.35, .70, .95), (.98, .98, .95), (.45, .80, .45))[i % 4])) if q > 0 else None
    c = s.w(5, 'monitoring') - .5; L.append(item('camera', lerp(-3, 2.0, ease(c, c + .7, u)), 1.9 + .7, .95, z=1.0, r=lerp(0, -1.9, ease(c + .7, c + 1.2, u)), col=MILK)) if u > c else None
    return L

# ---------------------------------------------------------------- five: mathematics
HP = [(5., 7.4)] + [(5 + 3.02 * math.cos(math.radians(60 * k + 60)), 7.4 + 3.02 * math.sin(math.radians(60 * k + 60))) for k in range(6)]
ORDER = {0: 0, 2: 1, 3: 2, 4: 3}                          # which hexagon is solved, and which three are claimed
def maths(s, u):
    L = [item('hexhole', *HP[0], .90 * (u > 2.2), carve=True)]; one = s.w(1, 'solved') - .1; b = [s.w(1, 'three') + .1, s.w(1, 'more') + .35, s.w(1, 'claimed') + .3]; tg = s.w(0, 'million') - .2; ab = s.c(2, 0) - .4; back = s.c(4, 0) - .3; away = ease(ab, ab + .7, u) * (1 - ease(s.c(3, 0) - .6, s.c(3, 0) + .1, u))
    for k, (x, y) in enumerate(HP):
        p = pop(u, 1.3 + .12 * k, .4); col = (WHITE, DARK, DARK, MILK, DARK, MILK, RUBY)[k]; bit = b[(2, 3, 4).index(k)] if k in (2, 3, 4) else 99; y2 = y - 0 * away
        if k == 0: e = ease(one, one + .7, u); L.append(item('hex0', x, y + 6 * e * e, .90 * p * (1 - .3 * e), z=1.0 * e, col=col)) if e < 1 else None
        else: L.append(item(f'bit{k}' if u > bit else f'hex{k}', x, y2, .90 * p * (1 - .06 * bump(u, bit - .08, bit + .25, .1)), col=col))
        q = pop(u, tg + .08 * k, .3) * (1 - ease(s.c(1, 0) - .6, s.c(1, 0) - .1, u)) + (pop(u, back + .15 * k, .3) if k else 0); L.append(item('price', x, y - 1.0, .56 * q, z=.95, r=.06 * (-1) ** k))
    if u > ab: q = 1 - ease(s.c(3, 0) - .6, s.c(3, 0) + .1, u); L += [item('t41', lerp(-3, 5., ease(s.w(2, 'fortyone') - .5, s.w(2, 'fortyone') + .1, u)), 10.2, 1.0 * q, z=1.3, r=-.05), item(letters('abc', 2.6), 5.0, 5.6, pop(u, s.w(2, 'abc') - .1, .45) * q, z=1.05, col=WHITE)]
    for j, k in enumerate((2, 3, 4)): t = s.w(3, 'yes') - .5 + .18 * j; q = pop(u, t, .3) * (1 - ease(back - .3, back + .2, u)); L.append(item('tick', *HP[k], .95 * q * (1 - ease(s.c(3, 1) - .1, s.c(3, 1) + .3, u)), z=1.0, col=(.20, .62, .35))); L.append(item('ask', *HP[k], .78 * pop(u, s.c(3, 1) + .3 + .15 * j, .3) * (1 - ease(back - .3, back + .2, u)), z=1.0, col=WHITE))
    return L

# ---------------------------------------------------------------- six: break-ins
tag('tg_274', '274,000,000 e-mails', zh='2.74亿个邮箱', size=.72); tag('tg_26', '26 years', zh='26年', size=.85); tag('tg_jul', 'since July?', zh='七月就说过？', size=.62)
def broken(s, u):
    L = [item('sprinkle', .6 + (i * 3.1) % 8.8, 1 + (i * 2.23) % 12.6, .7 + .5 * (i % 3 == 0), r=i * 1.3, col=(DARK, MILK)[i % 2]) for i in range(26)]; a, b, c, d, e = s.c(1, 0) - .4, s.c(2, 0) - .4, s.c(3, 0) - .4, s.c(4, 0) - .4, s.c(5, 0) - .4; o = lambda t: ease(t - .3, t + .4, u)
    if u < a: L += [dict(x, hm=x['hm']) for x in broken_lock(5, 8.6, 1.1, 1.0)]
    if a - .3 < u < b + .5:
        L.append(item('bag', lerp(-5, 4.0, ease(a, a + .7, u)) - 12 * o(b), 9.2, 1.0, r=.06, col=MILK)); f = s.w(1, 'robbed') - .1
        for i in range(120):
            q = u - f - .028 * i
            if q > 0: dx, dy = .5 + 5.4 * ((i * .618) % 1), -3.2 - 3.6 * ((i * .377) % 1); k = 1 - math.exp(-q * 2.2); L.append(item('drop', 4.0 + (1.2 + dx * .75) * k - 12 * o(b), 9.0 + (dy + .6 * math.sin(i)) * k, .95, z=.0, col=(DARK, WHITE, MILK, RUBY)[i % 4]))
        L.append(item('tg_274', 5.0 - 12 * o(b), 12.4, pop(u, s.w(1, '274') - .1, .35), z=.7))
    if b - .3 < u < c + .5: x = lerp(16, 5, ease(b, b + .7, u)) - 12 * o(c); sh = ease(s.w(2, 'shut') - .1, s.w(2, 'shut') + .25, u); L.append(item('cloud', x, 8.8, 1.45, col=WHITE)); [L.append(item('small', x - 6 + (6.0 + (j - 1) * .75) * ease(s.w(2, 'intruders') - .5 + .15 * j, s.w(2, 'intruders') + .7 + .15 * j, u), 8.3 + .5 * (j % 2), .55, z=.95, col=(.01, .01, .012))) for j in range(3)]; [L.append(item('bar', x - 3.2 + 1.6 * j, lerp(22, 8.6, sh), .92, z=1.1)) for j in range(5) if sh > 0]
    if c - .3 < u < d + .5: L += [item('phonehole', lerp(16, 2.9, ease(c, c + .7, u)) - 12 * o(d), 8.9, 1.25, col=DARK), item('tg_jul', 2.9 - 12 * o(d), 5.2, pop(u, s.w(3, 'July') - .1, .35), z=.6, r=.05)]; t = s.w(3, 'Linux') - .5; L += [item('server', lerp(18, 7.2, ease(t, t + .7, u)) - 14 * o(d), 8.9, 1.05, col=MILK), item('hole', 6.7 - 14 * o(d), 9.6, .72 * pop(u, s.w(3, 'hole', 1), .3), z=.62, col=(.008, .004, .003), mat=PAPER), item('tg_26', 7.2 - 14 * o(d), 5.3, pop(u, s.w(3, 'twentysix') - .1, .35), z=.6, r=-.04)]
    if d - .3 < u < e + .5:
        t0, t1 = s.w(4, 'every'), s.e(4) - .1
        for i in range(16):
            x, y = 1.4 + 2.4 * (i % 4), 12.2 - 2.75 * (i // 4); t = lerp(t0, t1, i / 15); L.append(item('pane', x, y - 0 * o(e), .92 * pop(u, d + .04 * i, .3) * (1 - o(e)), z=-.12 * bump(u, t - .1, t + .12, .08), col=(WHITE, MILK)[(i + i // 4) % 2]))
            if i == 13 and u > t: L.append(item('panehole', x, y, .92 * pop(u, t, .25) * (1 - o(e)), z=.05, col=(.008, .004, .003), mat=PAPER))
        t = clamp((u - t0) / (t1 - t0)) * 13; i = min(int(t), 12); f = t - i; xy = lambda i: (1.4 + 2.4 * (i % 4), 12.2 - 2.75 * (i // 4)); p, q = xy(i), xy(i + 1); k = ease(0, 1, f); L.append(item('cursor', lerp(p[0], q[0], k) + .5, lerp(p[1], q[1], k) - .7, .8 * (u > t0 - .3) * (1 - o(e)), z=.95, col=DARK))
    if u > e: [L.append(item(m, lerp(-6 if i % 2 else 16, 5, ease(e + .12 * i, e + .8 + .12 * i, u)), 12.0 - 2.5 * i, 1.15, r=.05 * (-1) ** i, col=(DARK, WHITE, MILK, RUBY)[i])) for i, m in enumerate(('key0', 'key1', 'key2', 'key'))]
    return L

# ---------------------------------------------------------------- seven: watching
tag('tg_hold', 'Please hold.', zh='请稍候。', size=.85)
def eye(s, u):
    L = []; a, b, c, d = s.c(1, 0) - .4, s.c(2, 1) - .4, s.c(3, 0) - .4, s.c(4, 0) - .4; o = lambda t: ease(t - .3, t + .4, u)
    if u < a + .5:
        q = pop(u, .7, .5) * (1 - o(a)); w = s.c(0, 1); dx, dy = (.75 * math.sin(u * 1.9), .3 * math.sin(u * 1.3)) if u < w else (.75 * math.sin(w * 1.9) * (1 - ease(w, w + .4, u)), 0.); L += [item('ring', 5, 8.2, 1.15 * q, col=GOLD, mat=FOIL), item('ball', 5, 8.2, 1.12 * q, col=(.86, .84, .80)), item('iris', 5 + dx, 8.2 + dy, 1.05 * q, z=.80, col=(.10, .32, .30)), item('pup', 5 + dx * 1.12, 8.2 + dy * 1.1, 1.05 * q * (1 + .25 * ease(w, w + .5, u)), z=1.02, col=(.008, .008, .008))]
    if a - .3 < u < c + .4:
        k = o(b); m = s.w(1, 'six') - .5; [L.append(item('month', 1.9 + 3.1 * (i % 3), 6.9 - 2.9 * (i // 3), 1.15 * pop(u, m + .16 * i, .3) * (1 - o(b)), col=(DARK, MILK)[i % 2])) for i in range(6)]; [L.append(item('chat', 2.6 + 4.6 * i, 11.0 - .7 * i, 1.0 * pop(u, a + .3 * i, .4) * (1 - o(b)), sx=1 if i == 0 else -1, col=(WHITE, RUBY)[i])) for i in range(2)]
        if u > b: v = s.w(2, 'packing') + .5; L.append(item('case', lerp(17, 5, ease(b, b + .7, u)) - 14 * ease(v, v + 1.3, u), 8.0 + .12 * abs(math.sin(u * 9)) * (u > v), 1.5, r=.05 * math.sin(u * 9) * (u > v), col=MILK))
    if c - .3 < u < d + .5: v = s.w(3, 'glasses') + .3; L.append(item('specs', 5, lerp(18, 8.6, ease(c, c + .8, u)), 1.0 * (1 - o(d)), col=DARK)); L.append(item('lens', 8.05, 9.45, 1.1 * pop(u, s.w(3, 'camera') - .1, .3) * (1 - o(d)), z=.45, col=(.02, .02, .03))); L.append(item('small', 1.95, 9.45, .32 * (math.sin(u * 7) > 0) * (u > s.w(3, 'camera')) * (1 - o(d)), z=.5, col=(1.6, .08, .05))); [L.append(item('bar', 1.3 + 1.85 * i, lerp(22, 8.0, clamp((u - v - .06 * i) / .3) ** 2), 1.0 * (1 - o(d)), z=1.0, col=MILK)) for i in range(5) if u > v]
    if u > d: r_ = s.w(4, 'speak') - .3; q = bump(u, r_, r_ + 1.5, .1); L += [item('phone1', 5 + .10 * math.sin(u * 55) * q, 9.4, 1.35 * pop(u, d, .5), r=.05 * math.sin(u * 48) * q, col=RUBY), item('tg_hold', 5, 5.4, pop(u, s.c(4, 2) + .2, .35), z=.4)]
    return L

# ---------------------------------------------------------------- eight: the web
SPINES = []
for r_, y in enumerate((11.7, 7.4, 3.1)):
    x = .75
    for j in range(7): k = (j * 3 + r_ * 5) % 8; w, h_ = BOOKS[k]; f = 1.02; SPINES.append((k, x + w * f / 2, y - 1.75 + h_ * f / 2, f, (j + r_ * 2) % 4)); x += w * f + .16
def library(s, u):
    L = [item('shelf', 5, y - 1.95, 1.0, col=MILK) for y in (11.7, 7.4, 3.1)]; t = s.w(2, 'locked') - .2; f = s.w(3, 'copied') - .3
    for n, (k, x, y, z, c) in enumerate(SPINES):
        e = ease(t + .07 * n, t + .45 + .07 * n, u); L.append(item(f'gap{k}', x, y, z, carve=True, hm=.8)); L.append(item(f'spine{k}', x, y, z * pop(u, .7 + .03 * n, .35), z=-1.15 * e, hm=1 - .4 * e, col=(DARK, MILK, RUBY, WHITE)[c])) if e < 1 else None
    for i in range(96):
        a = f + .035 * i; k = i % 8
        if u > a: L.append(item(f'spine{k}', .55 + .81 * (i % 12) + .05 * math.sin(i * 9), 14.4 - 1.86 * (i // 12), .42 * pop(u, a, .3), z=.05, r=.10 * math.sin(i * 4.7), col=(DARK, WHITE, MILK, RUBY)[(i * 7 + i // 12) % 4]))
    return L
def fee(s, u):
    g = s.w(0, 'gave') - .2; kp = s.w(0, 'kept') - .1; bk = s.w(1, 'back') - .4; y = keys(u, (g, 19.), (g + .8, 12.9), (kp - .5, 12.9), (kp + .5, 8.6), (bk, 8.6), (bk + 1.0, 4.6)); done = u > bk + .7; x = keys(u, (kp - .6, 5.), (kp, 6.9), (kp + .5, 6.9), (bk, 6.9), (bk + .5, 8.2), (bk + 1., 6.9))
    return [item('slot' if kp + .45 < u < bk + .1 else 'slot0', 5, 8.6, 1.05 * pop(u, .25, .4)), item('map2' if done else 'map', 5, 4.6, 1.05 * pop(u, .35, .4) * (1 + .05 * bump(u, bk + .7, bk + 1.1, .1))), item('coin', x, y, .92, z=.45, r=-(y - 12.9) * .35, col=GOLD, mat=FOIL)]

def cuba(s, u): return []
# ---------------------------------------------------------------- ten: people
def people(s, u):
    L = []; g, z, x_, b = s.w(0, 'gyurareru') - .1, s.c(1, 0) - .3, s.c(2, 0) - .4, s.c(3, 0) - .3; o = lambda t: ease(t - .3, t + .4, u)
    if u < x_ + .4:
        [L.append(item(letters(ch, 1.42, 900, .5, .16), 1.25 + 1.88 * i, lerp(9.4, 12.2, ease(z, z + .6, u)), pop(u, g + .13 * i, .35) * (1 - o(x_)), col=WHITE)) for i, ch in enumerate('ギュられる')]; w = s.c(1, 1) - .1; [L.append(item(letters(ch, 2.0, 900, .6, .2), 2.3 + 2.7 * i, 8.6 - .5 * ease(w, w + 2.5, u) * (i + 1) * .5, pop(u, w + .15 * i, .35) * (1 - o(x_)), r=-.10 * ease(w + .5, w + 2.5, u) * (i + 1) * .7, col=MILK)) for i, ch in enumerate('〜疲れ')]
        n0 = 1 - ease(g - .5, g, u); [L.append(item(('praline', 'praline2')[i % 2], 1.7 + 2.2 * (i % 4), 11.4 - 2.2 * (i // 4), 1.0 * pop(u, .9 + .05 * i, .35) * n0, col=(DARK, MILK, WHITE, RUBY)[(i + i // 4) % 4])) for i in range(12)]
    if x_ - .3 < u < b + .5: m = s.w(2, 'exhausted') - .1; k = ease(m, m + 3.2, u); q = pop(u, x_, .5) * (1 - o(b)); L.append(item('santa', 5, lerp(9.6, 6.6, k), 1.0 * q, sx=1 + .35 * k, sy=1 - .72 * k, hm=1 - .62 * k, r=.10 * math.sin(k * 3), col=MILK)) if k < .995 else None; L.append(item('puddle', 5, 5.9, 1.12 * ease(.15, 1, k) * q, sy=.6 + .5 * k, hm=.8 + .8 * k, col=MILK))
    if u > b:
        for i in range(84): t = b + .055 * i; L.append(item(('praline', 'praline2', 'praline', 'star', 'praline2', 'heart')[(i * 5) % 6], .95 + 1.35 * (i % 7) + .1 * math.sin(i * 7), 15.8 - 1.32 * (i // 7), .72 * pop(u, t, .3), r=.3 * math.sin(i * 3), col=(DARK, MILK, WHITE, RUBY)[(i * 3 + i // 7) % 4]))
    return L
# ---------------------------------------------------------------- eleven: only hollows
HOLLOW = (('m_time', 3.0, 1.0), ('m_specs', 8.0, .84), ('m_pen', 12.4, 1.02), ('m_guitar', 16.2, .94), ('m_micro', 20.9, .82), ('m_hat', 26.0, .66))
def bye(s, u): return [item(m, x, 5.4, k, carve=True, hm=1.15) for m, x, k in HOLLOW]
# ---------------------------------------------------------------- twelve: made
AROUND = (('gear', .95, 9.1, .62), ('star', 5.45, 9.35, .5), ('plane', 10.0, 9.2, .5), ('heart', .9, .8, .55), ('gear', 10.1, .9, .55), ('star', 5.4, .75, .5), ('praline', .85, 5.0, .6), ('praline2', 10.1, 5.05, .6), ('plane', 5.45, 5.0, .42), ('note', 3.3, .8, .45), ('praline', 7.8, .75, .55), ('heart', 7.7, 9.3, .42))
def made(s, u):
    a = 1.35; L = [item(m, x, y, k * pop(u, a + .05 * i, .4), r=.2 * math.sin(i * 2), col=(DARK, MILK, WHITE, RUBY)[i % 4]) for i, (m, x, y, k) in enumerate(AROUND)]; r = s.c(1, 0); ct = s.w(1, 'caught') - .2; q = pop(u, a + .3, .4); L.append(item('tower', 2.9, 7.3, .43 * q, col=MILK)); b1, b2 = ct, ct + .9
    L += [item('boost', 4.15, lerp(14., 7.0, 1 - (1 - clamp((u - b1 + 1.3) / 1.3)) ** 2), .60, col=DARK), item('ship', 1.65, lerp(14., 7.3, 1 - (1 - clamp((u - b2 + 1.3) / 1.3)) ** 2), .62, col=WHITE)] if u > r - .5 else [item('boost', 4.15, 7.0, .60 * q, col=DARK), item('ship', 1.65, 7.3, .62 * q, col=WHITE)] if False else []
    L += [item('arm', 3.75, 8.15, .42 * q, z=.55, col=RUBY), item('arm', 2.05, 8.15, .42 * q, z=.55, col=RUBY)]; w = s.c(2, 0); L.append(item('bug', 8.0, 7.2 + .06 * math.sin(u * 9) * (u > w), .82 * pop(u, a + .4, .4), r=.06 * math.sin(u * 3), col=(.50, .035, .035))); L.append(item('net', 8.0, 2.8, .78 * pop(u, a + .5, .4), r=.12 * math.sin(u * .8), col=WHITE)); p = pop(u, a + .6, .4); t = .05 * math.sin(max(0, u - s.c(4, 0)) * 2.2); L += [item('owl', 2.9 + t, 2.75, .74 * p, r=t, col=MILK), item('towel', 2.9 + t, 2.20, .79 * p, r=t, col=(.80, .87, .95), mat=PAPER)]; return L
# ---------------------------------------------------------------- the small door
def help_(s, u):
    L = []; a, t0, j, d = s.c(1, 0), s.w(1, 'asked'), s.w(1, 'job') - .1, s.w(1, 'doctor') - .1; got, nine = s.w(2, 'job') - .3, s.w(2, 'nine') - .6; tr = s.w(3, 'train') - .3; x, y = 5., 9.6; k = ease(got, got + .8, u); L.append(item('praline', x, y + .15 * abs(math.sin(u * 3)) * (u > tr), 1.7, col=MILK)); away = ease(s.c(2, 0) - .5, s.c(2, 0) + .4, u)
    for i in range(6): an = math.radians(200 + 28 * i); q = pop(u, t0 + .15 * i, .4) * (1 - away); L.append(item(('praline2', 'praline')[i % 2], x + 3.7 * math.cos(an), y + .8 + 3.9 * math.sin(an) * .9, 1.15 * q, col=(DARK, WHITE, RUBY)[i % 3]))
    L.append(item('job', lerp(2.7, 7.6, k), lerp(13.0, 9.6, k), 1.05 * pop(u, j, .35), col=DARK)); n = s.e(2); c = ease(n - .2, n + .7, u); L.append(item('cross', lerp(7.3, 2.4, c), lerp(13.0, 9.6, c), 1.05 * pop(u, d, .35), col=RUBY)); f = ease(tr - .5, tr + .1, u); [L.append(item('month', 1.7 + 1.65 * (i % 5), 15.9 - 1.8 * (i // 5), .68 * pop(u, nine + .11 * i, .25) * (1 - f), col=(WHITE, MILK)[i % 2])) for i in range(9)]; [L.append(item('small', 2.0 + 1.5 * i, 6.2 + .15 * abs(math.sin(u * 4 + i)), 1.15 * pop(u, tr + .2 * i, .35), col=WHITE)) for i in range(5)]; q = pop(u, s.c(4, 0), .4); L.append(item('key', 5, 14.6, 1.0 * q, r=.1, col=GOLD, mat=FOIL)); return L
SCENES = dict(hook=hook, title=title, cal=title, locks=locks, claude=claude, no=no, horse=horse, open=open_, labs=labs, party=party, maths=maths, broken=broken, eye=eye, library=library, fee=fee, cuba=cuba, people=people, bye=bye, made=made, help=help_, end=help_)
def end_items(): s = timeline()['by']['help']; return help_(s, s.dur)
SCENES['end'] = lambda s, u: end_items()
