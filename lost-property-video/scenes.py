"""The storyboard. One bar of the waltz is 1.8 seconds, and every shot is a whole number of bars."""
from world import *
BAR = 1.8; SHOTS = [('train', 0), ('shelf', 10.8), ('window', 18.), ('title', 25.2), ('tumble', 34.2), ('cat', 45.), ('flight', 59.4), ('canal', 70.2), ('home', 82.8), ('door', 90.), ('walk', 104.4), ('again', 113.4), ('credit', 124.2), ('end', 133.2)]
AT = dict(SHOTS); TOTAL = AT['end']; hop = lambda u: max(math.sin(math.pi * min(max(u, 0), 1)), 0); pi = math.pi
def settle(t, t0, w=11., k=3.5): return 0. if t < t0 else math.exp(-k * (t - t0)) * math.sin(w * (t - t0))
# ---- the wind, as the umbrella feels it: from below, from the side, and from where
POP, BACK, OPENS = 41.4, 43.35, 23.5
def wind(t):
    g = 34 * math.sin(t * 1.7) + 26 * math.sin(t * 4.3 + 1); up, side = 0., 0.
    if 23.4 < t < 34.2: up, side = 30 + g * .5, 40 + g
    if 34.2 < t < 40.6: up, side = 20 + g * .3, 45 + g
    if 40.6 < t < POP: up = 120 * (t - 40.6)
    if POP < t < POP + .35: up = 420
    if POP + .35 < t < BACK: up, side = -10 * math.sin(t * 9), 12
    if BACK < t < BACK + .3: up = -520
    if 44 < t < 50.4: up, side = 20 + g * .4, 30 + g
    if 50.4 < t < 56: up, side = -12, 8 + 5 * math.sin(t * 13)
    if 56 < t < 70.2: up, side = 45 + g * .6, 40 + g
    if 70.2 < t < 82.8: up, side = 10, 14 + 9 * math.sin(t * 3.1)
    if 82.8 < t < 88.4: up, side = 10 * math.sin(t * 6), 24
    if 102 < t < 113: up, side = -10, 16 + 6 * math.sin(t * 8)
    return up, side, t * .7
def opening(t):
    if t < OPENS or t >= 113.4: return 0.
    if 88.4 < t < 92.6: return 1.
    if 92.6 <= t < 95.4: return 1.04
    if 95.4 <= t < 99.4: return .80
    return 1.
_s = None
def ribs(t):
    global _s
    if _s is None:
        f = HERE / 'build/springs.npy'
        if not f.exists(): f.parent.mkdir(exist_ok=True); np.save(f, springs(TOTAL + 1, opening, wind))
        _s = np.load(f)
    x = min(max(t * 60, 0), len(_s) - 2); i = int(x); return lerp(_s[i], _s[i + 1], x - i)
down = lambda dx=0., dz=0.: V(-dx, -1, -dz)                                             # standing on its tip; dx, dz: where the handle leans

# ---- 1, 11: the last train
TRAINL = lambda k=1.: lamps(((-1.7, 2.12, .1), 1.0 * k, WHITE), ((1., 2.12, .1), 1.0 * k, WHITE), ((-3.6, 2.1, .1), .8 * k, WHITE), ((2.4, 1.4, 1.9), .55 * k, WARM))
def train(t, day=False):
    if day: stop, op, up, go, out, cl = -9, .2, 1.6, 2.0, 3.6, 4.7                       # the second time everything goes quicker
    else: stop, op, up, go, out, cl = 3.9, 4.6, 5.0, 5.5, 7.4, 8.6
    v = 1 - ss(stop - 2.2, stop, t) if not day else 0.; leave = ss(cl + .6, cl + 3.5, t); m1z = float((t * 2.2 if t < stop - 2.2 else (stop - 2.2) * 2.2 + 2.2 * (min(t, stop) - stop + 2.2) * (1 - (min(t, stop) - stop + 2.2) / 4.4)) if not day else 0) + 3. * max(t - cl - .6, 0) ** 2 * .35
    door = ss(op, op + .55, t) * (1 - ss(cl, cl + .5, t)); rock = (v + leave) * .006; q = dict(place=0, T=t, rain=1. - .9 * day, fall=0, wet=.25, dawn=.9 * day, m1=V(door, .10 * math.sin(t * 2.2) * (v + leave) + .22 * settle(t, stop, 5, 1.2) + .0, m1z, ss(stop - 1.3, stop, t) * (1 - ss(cl + .8, cl + 1.9, t)))) | TRAINL(1. - .25 * day)
    k = ss(up, up + .45, t); x = lerp(-.12, .55, ss(go, go + .5, t) * .0 + ss(go, out, t) * 1.0) if t < go else float(keys(t, (go, -.12), (out, 2.42))); z = float(keys(t, (up, .98), (up + .5, .52), (out, .45), (out + .95, 2.7))); head = float(keys(t, (up, -pi / 2), (up + .3, -pi / 2), (go + .1, 0.), (out - .25, 0.), (out + .15, pi / 2)))
    nod = .0 if t > stop else .10 + .05 * math.sin(t * 1.5); moving = go < t < out + 1.; dt_ = t - go
    if t < out + 1.0: q |= person((x, 0, z), head, walk=dt_ * (6.4 if not day else 7.6) if moving else 0., lean=(-nod if t < stop else .12 * hop((t - up) / .5)), sit=1 - k, yaw=float(keys(t, (stop - .1, .35), (stop + .15, -.5), (up, -.2), (up + .3, 0))))
    # the umbrella: it stands, it looks after the coat, and then it lies down
    f = cl + .75; look = .16 * ss(out - .9, out - .2, t) + .16 * ss(out + .3, cl, t); fall = 0. if t < f else min(((t - f) / .62) ** 2, 1.); a = look + fall * (pi / 2 - .30 - look); b = .06 * abs(settle(t, f + .62, 17, 7)) if t > f + .62 else 0.; a -= b; sway = .02 * math.sin(t * 2.2) * v + .05 * settle(t, stop, 6, 2)
    tip = V(.40 + .0 * fall, .015 + .02 * fall, .60); q |= brolly(tip, down(math.tan(min(a, 1.45)) + sway, .30 * (1 - .4 * fall)), np.r_[0., np.ones(8)])
    return q | dict(fade=ss(0, 1.2, t) if not day else 1.), rock
def train1(t): q, r = train(t); u = ss(0, 10.8, t); return q | cam((lerp(-.2, .35, u) + r * math.sin(t * 9), 1.18 + r * math.sin(t * 13), lerp(-2.7, -2.25, u)), (lerp(.05, .75, ss(4.5, 9., t)), .94, 1.), 44)
def again(t):
    s = t - AT['again']; q, r = train(s, True); u = ss(0, 10.8, s); look = float(keys(s, (1.6, .1), (2., -.75), (4.2, 1.1), (5.6, 1.1), (5.9, 1.65), (7.1, 1.65), (7.5, 0.), (10.8, 0)))
    q |= kitty((.93, .465, .92), -pi / 2, look=-look, up=float(keys(s, (5.6, 0), (5.9, -.10), (7.1, -.1), (7.5, .02))), tail=.5 + .4 * math.sin(s * 2.4), ears=.0)
    return q | dict(T=t) | cam((lerp(.15, .75, u), lerp(1.12, .92, u), lerp(-2.5, -1.35, u)), (lerp(.35, .78, u), lerp(.92, .70, u), 1.), 42)
# ---- 2, 3, 12: the shelf of lost things
OTH = [(-.72, 46), (-1.12, 54), (-1.52, 56), (-1.92, 41)]
def shelf_(t, leans, win=0., fl=0., tags=(), k=1.):
    return dict(place=1, T=t, fall=0, wet=0., flash=fl, m1=V(win, 0, 0, 0), oth=np.array([(x, l, c, 1.) for (x, c), l in zip(OTH, leans)] + [(0, 0, 0, 0)]), tagp=np.array(list(tags) + [(0, 0, 0, -9.)] * (4 - len(tags)))) | lamps(((-.5, 2.35, -.9), 3.0 * k, WARM), ((2.15, 1.1, .6), .22 + fl * .5, (.5, .62, 1.)), ((-2.6, .9, -.5), .28 * k, WARM))
SUDDEN = (16.7, 18.2, 21.6, 21.62, 21.8, 24.1, 25.9, 31.4, 34.6, 61.3)                    # lightning, and a window that bursts open: the only jumps inside a shot
def bolt(t, *T): return float(sum((t >= a) * min((t - a) / .07 + .3, 1) * math.exp(-(t - a) * 4.5) for a in T))        # one pulse for each stroke, never a flicker
def shelf(t):
    s = t - 10.8; y = max(.55 * (1 - (s / .32) ** 2), 0) if s < .32 else .10 * hop((s - .32) / .26); l = [.05 + .04 * math.sin(i * 7) for i in range(4)]
    for i in range(4): a = 2.3 + .3 * i; l[i] += -.20 * ss(a, a + .25, s) * (1 - ss(4.75, 4.9, s)) + .04 * settle(s, .32, 24, 5)      # they lean in, and are caught at it
    lean = -.03 + .10 * settle(s, .58, 12, 3) - .24 * ss(4.4, 4.65, s) * (1 - ss(5.6, 5.9, s)) + .20 * ss(5.9, 6.3, s); x = -.22
    h = V(x + lean * .62, .03 + y, .5); tg = [(h[0] - .012, .33 + y + .9 * max(1.05 - s, 0) ** 2, .385, .9 * settle(s, 1.05, 8, 1.6) + lean)] if s > .55 else []
    fl = bolt(t, 16.7); return shelf_(t, l, 0., fl, tg) | brolly((x, .03 + y, .46), down(lean, .16), np.r_[0., np.ones(8)]) | cam((lerp(-.75, -.55, ss(0, 7, s)), .62, lerp(-1.9, -1.55, ss(0, 7, s))), (lerp(-.80, -.45, ss(4.8, 7, s)), .56, 1.), 38)
HOPS = [(18.82, -.22, .12), (19.42, .12, .48), (20.02, .48, .84), (20.62, .84, 1.18)]
def window(t):
    s = t - 18.; x, y, z, lean = -.22, .03, .46, .10
    for a, x0, x1 in HOPS:
        if t > a: u = min((t - a) / .38, 1); x = lerp(x0, x1, ss(0, 1, u)); y = .03 + .13 * hop(u); lean = .10 + .16 * hop(u) - .10 * hop((t - a - .38) / .2)
    j = ss(22.35, 22.85, t); x = lerp(x, 2.15, j); y = lerp(y, .20, j) + .30 * hop(j); z = lerp(z, .74, j); lean = lerp(lean, 0, j); burst = 0 if t < 21.6 else 1.95 * (1 - math.exp(-(t - 21.6) * 7) * math.cos((t - 21.6) * 9)); rattle = .03 * abs(math.sin(t * 38)) * ss(20.4, 21.4, t) * (t < 21.6)
    fl = bolt(t, 18.2, 21.62, 24.1); gust = ss(21.6, 22., t); l = [.05 - .30 * ss(18.6 + .12 * i, 19. + .12 * i, t) - .06 * gust * (1 + math.sin(t * 17 + i * 2)) + .0 * i for i in range(4)]
    out = max(t - 23.55, 0); ax = lerp(down(lean, .16), V(.02, .18, 1.), ss(23.1, 23.5, t)); turn = ss(23.1, 23.5, t); tip = V(x, y + .72 * turn + .0, z + .25 * turn) + V(.0, .06 * out + .22 * out ** 2, .9 * out ** 2 * 1.6)
    st = ribs(t); tg = [(x - .012 + .10 * gust, .33 + y - .03 + .55 * turn, z - .12 + min(out, .4), lean + (.9 + .3 * math.sin(t * 21)) * gust * (t < 25))] if t < 23.9 else []
    return shelf_(t, l, burst + rattle, fl + .10 * gust, tg) | brolly(tip, ax, st, .6 * out) | cam((lerp(-.10, .62, ss(18.4, 22.5, t)) + .012 * gust * math.sin(t * 31), .78, lerp(-3.1, -2.75, ss(18, 25, t))), (lerp(.05, .92, ss(18.4, 22.5, t)), .72, 1.), 42)
# ---- 4, 7: over the roofs
def moon(cx, cy, cz, k=1.): return lamps(((cx, cy, cz), 60 * k, (.42, .50, .72)))
def title(t):
    s = t - 25.2; p = glide(s, (0, (1.1, 20.2, 3.5)), (1.8, (.4, 23.2, 2.6)), (4.2, (-1.35, 24.0, 2.2)), (6.6, (-1.7, 23.5, 2.6)), (9., (-3.6, 25.4, 7.5))); q = V(0, 0, 2.2 * s); ax = V(.35 * math.sin(s * 1.3) + .15, 1, .30 + .25 * math.sin(s * .9 + 1)); c = V(0, 24.1, -2.4) + q
    return dict(place=2, T=t, flash=.42 * bolt(t, 25.9, 31.4), near=1.0, slant=(.30, .5)) | moon(*(q + V(6., 34, 34)), 2.) | lamps((q + V(3, 33, 30), 90., (.42, .50, .72)), (q + V(-1.2, 25.6, .2), .9, (.8, .85, 1.))) | cam(c, q + V(-.10, 22.7 + .3 * ss(0, 9, s), 4), 42, .03 * math.sin(s * .8)) | brolly(p + q, ax, ribs(t), s * 1.3) | dict(fade=1.)
def flight(t):
    s = t - 59.4; q = V(1.2 * s, 0, 2.0 * s); p = V(-.1, 23.9, .5) + q + V(.18 * math.sin(s * 1.1), .22 * math.sin(s * 1.7) - 1.1 * (1 - ss(0, 1.3, s)) - 1.4 * ss(9.2, 10.8, s) ** 2, 0); sw = .34 * math.sin(s * 1.9) * (1 - .35 * ss(3, 7, s)); ax = unit(V(.22 + .5 * sw, 1, .10)); hk = p - ax * .83; a = lerp(-.95, 1.15, ss(0, 10.8, s)); r = 3.0
    c = p * V(1, 0, 1) + V(math.sin(a) * r, 23.45, -math.cos(a) * r); body = hk + V(-.02, -.12, 0)
    return dict(place=2, T=t, near=1.1, slant=(.26, .45), rain=.85, flash=.42 * bolt(t, 61.3)) | lamps((p + V(8 * math.sin(a * .3), 9, 26), 80., (.42, .50, .72)), (c + V(.4, 1.2, 0), 3.4, (.95, .88, .80)), (p + V(0, -3, 3), 2., (1., .5, .2))) | cam(c, p + V(0, -.62, 0), 38, .04 * math.sin(s)) | brolly(p, ax, ribs(t), s * .4) | kitty(body, .5 + .5 * math.sin(s * .6) - 1.4, look=float(keys(s, (0, 0), (2.4, 0), (3.2, .8), (5, .8), (5.8, -.7), (7.6, -.7), (8.6, 0))), up=float(keys(s, (0, .5), (2.2, .4), (3., -.35), (7.6, -.3), (8.6, .1))), tail=sw * 2.2 + .35 * math.sin(t * 9) * (1 - ss(1.5, 3.5, s)), ears=.7 * (1 - ss(2, 4, s)), paw=(.02, .125, 0))
# ---- 5, 6, 9, 10: the street
def street(k=1., day=0., fill=None): return lamps(((-6.1, 2.6, .5), 1.5 * k, WHITE), ((-.5, 3.02, .55), 2.4 * k, WHITE), ((-8.5, 3.02, .55), 2.0 * k, WHITE), ((-9.6, 3.5, 2.), 1.2 * k, CYAN), ((-2.6, 3.8, 2.), 1.4 * k, ROSE), ((3.1, 3.5, 2.), 1.1 * k, GREEN), fill or ((0, 1.4, 2.1), 1.0 * k, WARM), ((7.5, 3.02, .55), 2.4 * k, WHITE))
EL = math.atan2(.51, .515)                                                              # an open umbrella rolls round its own handle, like a cone
def tumble(t):
    s = t - 34.2; H = V(.4, .0, -.9); f0 = 2.4; ph = -2.4 + 6.9 * (1 - math.exp(-max(t - 36.6, 0) * .62)) * 1.12; roll = V(math.cos(ph) * math.cos(EL), math.sin(EL), math.sin(ph) * math.cos(EL)); land = H + roll * .80 + V(0, .015, 0); spin = -1.42 * ph; e = ss(0, 1, (t - 34.2) / f0)
    if t < 36.6: p = V(-2.5 * (1 - e) , 2.3 * (1 - e) ** 1.3 + .16 * hop(s / f0 * 2 - 1), 0) * (1, 1, 1) + land; ax = lerp(V(-.5 + .3 * math.sin(s * 3), 1, .1), roll, ss(.45, 1, s / f0)); spin -= (1 - e) * 5
    elif t < 40.5: p, ax = land, roll
    else:
        u = ss(40.5, 41.4, t); stand = H + V(-.1, .86, .15); p = lerp(land, stand, u) + V(0, .95 * hop(u), 0); wob = settle(t, 41.5, 9, 1.4) * .22; ax = lerp(roll, V(.0 + wob, 1, .04), ss(40.5, 41.1, t))
        g = max(t - 43.45, 0); p = p + V(6.5 * g ** 2 * 1.4, 2.4 * g ** 1.5 + .12 * hop((t - 43.2) / .3), .0); ax = ax + V(.9 * min(g * 2, 1), 0, 0); spin -= g * 6
    rp = [(H[0] + .4 * math.cos(i * 2.1), H[2] + .4 * math.sin(i * 2.1), 1.7 * (t - a), 1.1 * max(1 - (t - a) / 1.1, 0) * (t > a)) for i, a in enumerate((36.6, 37.8, 39., 41.42, 43.35))]
    return dict(place=3, T=t, near=1.2, slant=(.22, .3), rip=np.array(rp + [(0, 0, 0, 0)]), flash=.6 * bolt(t, 34.6)) | street() | cam((lerp(.9, .35, ss(34.2, 45, t)), .50, lerp(-4.3, -3.75, ss(34.2, 42, t))), (lerp(.1, .3, ss(34.2, 38, t)), lerp(1.0, .72, ss(35, 38, t)), .3), 44) | brolly(p, ax, ribs(t), spin)
def cat(t):
    s = t - 45.; top = V(-5.97, 1.475, 1.92); land = ss(48.4, 50.3, t); lift = ss(56.3, 57.2, t) * .16 + ss(57.2, 57.9, t) * .22; go = max(t - 58.05, 0); p = top + V(1.5 * (1 - land) * math.cos(t * 1.7), 2.6 * (1 - land) ** 1.3, -.3 * (1 - land)) + V(0, lift + .03 * math.sin(t * 9) * ss(56, 56.6, t), 0) + V(-.5 * go ** 2, 2.6 * go ** 1.8, -.25 * go); ax = unit(V(.10 * (1 - land) * math.sin(t * 2.6) * 3 + .06 + .10 * math.sin(t * 5) * ss(56, 57, t), 1, -.10))
    st = ribs(t); q = dict(place=3, T=t, near=1.0, slant=(.16, .25), rain=1.) | street(1., 0., ((-5.3, .95, -.4), .55, (1., .86, .70))) | brolly(p, ax, st, .3 + 2 * (1 - land)) | cam((lerp(-5.35, -5.62, ss(45, 55, t)), lerp(1.02, .98, ss(45, 55, t)), lerp(-1.35, -.55, ss(45.5, 54, t)) - .5 * ss(56.4, 58.4, t)), (-5.98, lerp(.98, .95, ss(45, 55, t)) + .55 * ss(57.6, 59.2, t), 2.), 36)
    shake = math.sin(t * 34) * .5 * hop((t - 46.6) / .8); dry = ss(50.4, 51.2, t)
    if t < 57.85: q |= kitty((-6., .61 + .10 * hop((t - 57.6) / .5), 2.03), -1.35 + shake * .35, look=shake + float(keys(t, (45, -.5), (46.4, 0), (47.6, .3), (50.3, .1), (50.7, 0), (52.8, 0), (53.4, -.6), (54.6, -.6), (55.2, .0))), up=float(keys(t, (46, -.30), (48.2, -.30), (48.9, .45), (50.5, .55), (52.4, .5), (53., 0), (55.9, .0), (56.3, .5), (57.8, .65))), tail=.1 + .5 * dry * (.5 + .5 * math.sin(t * 2.5)), ears=1 - dry + .5 * ss(56.2, 56.6, t))
    else: hk = p - ax * .83; q |= kitty(hk + V(-.02, -.12, 0), -1.35, look=0, up=.55, tail=.8 * math.sin(t * 10), ears=.6, paw=(.02, .125, 0))
    return q
HOMEHOPS = [82.8 + .6 * k for k in range(10)]
def under(t, x):                                                                        # the umbrella as a tent, with somebody in it
    return V(x, 0, 1.72)
def home(t):
    n = min(int((t - 82.8) / .6), 8); u = min(((t - 82.8) / .6 - n) / .75, 1) if n < 8 else 1.; x0 = 6.9 + .55 * n; x = lerp(x0, x0 + .55, ss(0, 1, u)) if n < 8 else 6.9 + .55 * 8; up = .11 * hop(u) * (n < 8); sit = ss(88., 88.5, t); x += .22 * sit; stop = 1 - ss(88.6, 89.4, t); low = lerp(.80, .66, sit)
    p = V(x, .13 + low + up, 1.70); return dict(place=3, T=t, near=1.2, slant=(.05, .1), rain=stop * .8, dawn=.62 + .12 * ss(82.8, 90, t), expo=1.38) | street(.35, 0., ((12., 2.35, 1.9), .9, WARM)) | brolly(p, V(.13 * hop(u) * (n < 8), 1, -.07), ribs(t), .2 * n) | kitty((x + .02, .13 + up, 1.78), -.15 - 1.2 * sit, look=0, up=.05, tail=.2) | cam((lerp(8.2, 10.9, ss(82.8, 89, t)), .62, -2.1), (lerp(8.0, 11.5, ss(82.8, 88.6, t)), .78, 2.), 40)
def door(t):
    x = 11.52; tent = V(x, .13 + .66, 1.70); perk = .07 * ss(92.4, 92.7, t) * (1 - ss(95.2, 96.2, t)) - .07 * ss(95.5, 96.6, t); o = 1.7 * ss(90.7, 91.6, t); rain = .0 if t < 101.6 else ss(101.6, 103.4, t) * .8
    px = float(keys(t, (91.4, 12.), (94.0, 12.0), (96.2, 9.15), (99.6, 9.15), (101., 10.85))); pz = float(keys(t, (91.3, 2.95), (92.2, 2.25), (93.7, 2.25), (94.6, 1.25), (96.2, .95), (99.6, .95), (101., 1.30))); py = .25 * (1 - ss(94.0, 94.35, t)) if t > 91 else .25; py = max(py, 0) + .13 * (t > 94.1) * 1.
    hd = float(keys(t, (92.2, -pi / 2), (93.8, -pi / 2), (94.3, -pi * .86), (96, -pi), (99., -pi), (99.5, 0.12), (101.4, .35))); w = 0. if t < 91.4 or 92.2 < t < 93.9 or 96.2 < t < 99.6 or t > 101. else t * 6.6; yaw = float(keys(t, (92.2, 0), (92.5, .4), (93.2, -.35), (93.7, 0), (98.3, 0), (98.6, -.5), (99.2, 0)))
    lift = ss(101.4, 102.2, t); hand = None; F = V(math.cos(hd), 0, math.sin(hd))
    if 92.3 < t < 93.8: k = ss(92.3, 92.6, t) * (1 - ss(93.4, 93.8, t)); hand = V(px + .20, py + lerp(.75, 1.02, k), pz - lerp(.05, .42, k))
    top = lerp(tent, V(px + .30 + .18 * ss(102.4, 103.2, t), 1.85, pz + .02 + .15 * ss(102.4, 103.2, t)), lift) + V(0, perk, 0); ax = lerp(V(.0 - .22 * ss(95.5, 96.8, t) * (1 - ss(99, 99.4, t)), 1, -.07), V(.05, 1, .0), lift)
    if t > 101.2: hk = top - unit(ax) * .74; hand = lerp(V(px + .3, .65, pz + .15), hk, 1)
    q = dict(place=3, T=t, near=1.2, slant=(.05, .1), rain=rain, wet=1., dawn=.80, expo=1.42, m1=V(o, 0, 0, 0)) | street(.30, 0., ((12., 2.35, 1.9), .9, WARM)) | brolly(top, ax, ribs(t), 1.6 + .5 * lift) | person((px, py, pz), hd, walk=w, yaw=yaw, lean=.10 * hop((t - 101.) / 1.0), hand=hand) | kitty((x + .02, .13, 1.78), -1.35, look=float(keys(t, (101.6, 0), (102.3, .55))), up=.35 * lift, tail=.3 + .5 * lift * math.sin(t * 3), ears=0)
    drops = [(97.8, (9.13, 1.62 + .13, .95)), (98.55, (9.22, 1.6 + .13, .90)), (100.6, (11.52, .82, 1.70))]; q['beads'] = [(a, V(*p) + V(0, 4.9 * (a - t) * (1 + (a - t)), 0)) for a, p in drops if a - .45 < t < a]
    return q | cam((lerp(11.3, 10.75, ss(90, 97, t)), .98, lerp(-3.4, -3.0, ss(90, 103, t))), (lerp(11.3, 10.6, ss(93.8, 97, t)) + .35 * ss(99.6, 102, t), .92, 2.), 40)
def walk(t):
    s = t - 104.4; x = 13. + 1.05 * s; p = V(x, 0, -.55); b = .04 * abs(math.sin(s * 5.6)); hk = p + V(.24, 1.20 + b, .16); ax = unit(V(.05, 1, -.09)); look = float(keys(s, (0, 0), (3, 0), (3.5, 2.7), (5.4, 2.7), (5.9, 0)))
    return dict(place=3, T=t, near=1.3, slant=(.04, .1), rain=.8, dawn=.60, expo=1.12) | lamps(((15.5, 3.02, .55), 1.0, WARM), ((23.5, 3.02, .55), 1.0, WARM), ((19.1, 3.5, 2.), .5, GREEN), ((13.4, 3.8, 2.), .6, ROSE)) | person(p, 0., walk=s * 5.6, hand=hk) | brolly(hk + ax * .74, ax, ribs(t), .4) | kitty(p + V(-.03, 1.18 + b, -.18), 0., look=look, up=.05, tail=.5 + .4 * math.sin(s * 2), ears=0) | cam((x - lerp(2.2, 5.2, ss(0, 9, s)), lerp(1.25, 1.0, ss(0, 9, s)), -1.35), (x + .4, lerp(1.25, 1.2, ss(0, 9, s)), -.4), 40)
# ---- 8: the canal
def canal(t):
    s = t - 70.2; x = 1.0 + 1.02 * s - .0 * s; z = .55 + .12 * math.sin(s * .7); bob = .018 * math.sin(s * 2.3); spl = .22 * settle(s, 0, 7, 2.2); a = lerp(-.55, .62, ss(1, 12, s)); r = float(keys(s, (0, 3.0), (3.5, 2.75), (6, 2.55), (9.6, 2.55), (12.6, 3.3))); y0 = -.125 + bob - spl
    rp = [(1.0, .55, 1.6 * s, 2.2 * max(1 - s / 2.4, 0))] + [(1.0 + 1.02 * k, .55, .9 * (s - k), .55 * max(1 - (s - k) / 2.2, 0) * (s > k)) for k in (math.floor(s) - np.arange(5)) if k >= 0]; rp = (rp + [(0, 0, 0, 0)] * 6)[:6]; L = [((k, 3.1, 4.6), 1.5, WARM) for k in np.arange(5) * 5. + 5. * math.floor((x - 7) / 5) + 3.]
    ax = V(.05 * math.sin(s * 1.3), -1, .04 * math.sin(s * 1.9)); return dict(place=4, T=t, near=1.3, slant=(.05, .1), rain=lerp(.8, .22, ss(3, 12, s)), dawn=.30 * ss(4, 12.6, s), rip=np.array(rp)) | lamps(*L, ((x - 1.2, 1.6, -1.2), .8, (.75, .82, 1.))) | brolly((x, y0, z), ax, ribs(t), .25 * s) | kitty((x + .05, y0 + .135, z - .03), .2 - .3 * s / 12, look=float(keys(s, (0, 0), (1.6, .9), (3.4, .9), (4.4, -.6), (6.4, -.6), (7.4, .2))), up=float(keys(s, (0, 0), (5.6, 0), (6.6, .5), (8.6, .5), (9.4, .05))), tail=.5 + .4 * math.sin(s * 1.9), ears=.6 * (1 - ss(.4, 2, s))) | cam((x + math.sin(a) * r, lerp(.85, .60, ss(0, 8, s)), z - math.cos(a) * r), (x + .25, .34, z), 38)
def credit(t):
    s = t - 124.2; l = [.05 - .26 * ss(1.6 + .25 * i, 1.9 + .25 * i, s) * (1 - ss(6.8, 7.1, s)) for i in range(4)]; lean = -.05 - .10 * ss(3.4, 3.8, s) + .03 * settle(s, .1, 9, 2); x = -.05
    tg = [(.545, .10, .385, .05)] + [(x + lean * .62 + d, .33 - e, .385 - .012 * k, lean + .5 * settle(s, .1, 7, 1.3) * (1 - .2 * k) + (k - 1) * .20) for k, (d, e) in enumerate(((-.012, 0), (.02, .02), (-.03, .035)))]
    return shelf_(t, l, 0., 0., tg) | brolly((x, .03, .46), down(lean, .16), np.r_[0., np.ones(8)]) | kitty((.58, 0., .50), -1.5, look=float(keys(s, (1.6, 0), (2.1, .95), (4.6, .95), (5.1, 0), (6.7, 0), (7., .9))), up=.02, tail=.4 + .4 * math.sin(s * 2)) | dict(fade=1 - ss(8.1, 8.95, s)) | cam((-.35, .42, lerp(-2.75, -2.55, s / 9)), (-.35, .26, 1.), 38)
SCENE = dict(train=train1, shelf=shelf, window=window, title=title, tumble=tumble, cat=cat, flight=flight, canal=canal, home=home, door=door, walk=walk, again=again, credit=credit)
def shot(t): return [n for n, a in SHOTS[:-1] if t >= a - 1e-6][-1]
def scene(t): return SCENE[shot(t)]
