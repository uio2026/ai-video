"""The storyboard. Thirteen shots; one bar of the music is three seconds."""
from world import *
SHOTS = [('dawn', 0), ('wake', 9), ('count', 18), ('title', 33), ('petal', 40.5), ('down', 49.5), ('flower', 57), ('rain', 67.5), ('missing', 79.5), ('found', 88.5), ('night', 96), ('mist', 102), ('again', 115.5), ('credit', 126), ('end', 135)]
AT = dict(SHOTS); TOTAL = AT['end']; FL = (-.55, -.10); hop = lambda u: max(math.sin(math.pi * min(max(u, 0), 1)), 0)
def spring(u, k=5., w=9.): return 0. if u <= 0 else 1 - math.exp(-k * u) * math.cos(w * u)
def G(x, z, pl=0): return ground(x, z, pl)
def stand(i, x, z, up=0.): return V(x, G(x, z) + 1.35 + SIZES[i] * .62 + up, z)
def rng(*a): return np.random.default_rng(list(a))
RISE = [(0, 12.0), (3, 12.75), (1, 13.5), (5, 14.0), (2, 14.5), (4, 15.0), (6, 16.5)]      # who wakes when
SLEEP = {0: (-4.6, 1.3), 1: (-1.6, 2.0), 2: (1.6, 1.5), 3: (-3.1, -.9), 4: (4.4, .5), 5: (3.6, 2.5), 6: (.35, .25)}
def sleeper(i, t, T):
    x, z = SLEEP[i]; w = dict(RISE)[i]; u = spring((t - w) * 1.1); lying = V(x, G(x, z) + SIZES[i] * .24, z); p = lerp(lying, stand(i, x, z), u); br = .03 * math.sin(t * 1.6 + i)
    if i == SMALL: p[1] += .9 * hop((t - w) / .9)
    return cloud(i, p, T, squash=lerp(.52 + br, 0, u), turn=i * .9, wob=.3 + .7 * min(max(u, 0), 1), bell=u > .35, sway=math.exp(-max(t - w, 0)) * math.sin((t - w) * 11) * .5)

def dawn(t):
    u = t / 9; x = lerp(-8.9, -6., ss(.5, 9.0, t)); q = light('predawn', 'morning', ss(1.5, 9, t)) | cam((lerp(-2.4, -2.9, u), 1.5, -11.5), (lerp(-2.4, -2.9, u), 1.45, 0), 34)
    q |= herder((x, -.1), 0, walk=t * 5.2, lean=.10, pitch=-.05) | dict(T=t, clouds=[sleeper(i, t, t) for i in SLEEP], fade=ss(0, 1.6, t)); return q
TAPS = (10.5, 11.25, 12.)
def wake(t):
    lift = max(hop((t - c + .42) / .42) for c in TAPS); hx, hz = -6.0, -.2; b = V(hx + .55, G(hx + .55, hz - .1) + .34 * lift, hz - .1); look = keys(t, (12, 0), (12.6, -.25), (15.6, -.1), (16.4, .15), (17, .0))
    q = light('morning') | cam((lerp(-2.6, -1.2, (t - 9) / 9), 1.9, -10.2), (lerp(-2.2, -.9, ss(12, 17, t)), 1.7, 0), 38) | herder((hx, hz), .12, yaw=float(look), pitch=float(keys(t, (12, 0), (13, -.18), (17, -.1))), crook='stand', base=b, tip=b + V(.05, 1.72, 0))
    q['crook0'][3] = 0.; return q | dict(T=t, clouds=[sleeper(i, t, t) for i in SLEEP])
SCALE = [2, 0, 5, 3, 1, 4]      # the big flock from the lowest bell to the highest
ROW = [6] + SCALE; ROWX = {c: -6. + 2.05 * k for k, c in enumerate(ROW)}; COUNT = [19.5 + .75 * k for k in range(8)]; EXTRA = 8.2
def count(t):
    cl = []; hats = ss(27.0, 28.5, t); hx = float(keys(t, (18.6, -7.3), (24.75, 6.2), (26.2, 6.2), (29.4, 2.2), (31, 2.2))); hz = -1.75; ps = {}
    for i in ROW:
        off = 11.5 * ss(29.3, 32.4, t) ** 1.3 if i != SMALL else 0; x = ROWX[i] + off; p = stand(i, x, .7); sq = 0.
        if i == SMALL:
            u = ss(20.75, 23.9, t); x = lerp(x, EXTRA, u); p = stand(i, x, .7 + 1.5 * hop(u) * (u < 1)) + V(0, 1.5 * hop(u), 0); p = lerp(p, V(hx - .02, G(hx, hz) + 1.86, hz), hats) + V(0, .9 * hop(hats), 0); sq = .32 * ss(28.3, 28.7, t)
        c = [COUNT[k] for k, j in enumerate(ROW) if j == i] + ([COUNT[7]] if i == SMALL else []); d = min([t - a for a in c if t >= a] or [9]); p[1] += .16 * math.exp(-d * 4) * math.sin(d * 13); cl.append(cloud(i, p, t, squash=sq, turn=i * .7, lean=float(keys(t, (24.7, 0), (25.2, -.28), (26.4, -.28), (27.2, .0))) if i == SMALL else 0, sway=math.exp(-d * 2) * math.sin(d * 14) * .5, bell=not (i == SMALL and hats > .7)))
        ps[i] = p
    moving = 1 - ss(24.5, 24.9, t) + ss(26.4, 26.7, t) * (1 - ss(29.1, 29.5, t)); q = light('morning') | cam((lerp(-1.2, 2.2, ss(18, 27, t)), lerp(2.15, 2.0, ss(28.8, 31, t)), lerp(-12.6, -7.0, ss(28.6, 31.4, t))), (lerp(-.8, 2.2, ss(18, 27, t)), 1.75, 0), 36)
    if t < 26: 
        k = min(max(int((t - COUNT[0] + .5) / .75), 0), 7); tx = lerp(-6., -6 + 2.05 * 7, min(max((t - COUNT[0]) / 5.25, 0), 1)); peck = max(hop((t - c + .22) / .44) for c in COUNT); hand = V(hx + .2, 1.1 + G(hx, hz), hz + .2); aim = V(tx, 2.0 + .22 * peck, .4) - hand; h = herder((hx, hz), .35 if t < 24.6 else .5, walk=t * 5.4, crook='point', tip=hand - aim * 0 + aim / np.linalg.norm(aim) * 1.25, yaw=float(keys(t, (24.8, -.5), (25.2, .0), (25.5, 2.4), (25.9, 2.4), (26.2, 0))), pitch=-.12)
        h['crook0'][:3] = hand - aim / np.linalg.norm(aim) * .45
    else: h = herder((hx, hz), float(keys(t, (26, .5), (26.5, math.pi), (29.2, math.pi), (29.9, 4.6))), walk=t * 6.2 if moving > .5 else 0, yaw=0, pitch=float(keys(t, (30.2, 0), (30.8, .10), (31.8, -.25))))
    return q | h | dict(T=t, clouds=cl)
def flock(t, x0, v=1.05, gap=2.15, skip=(), z=.5):
    cl = []
    for k, i in enumerate([5, 0, 3, 1, 4, 2]):
        if i in skip: continue
        x = x0 - k * gap + v * t; zz = z + (.8 if k % 2 else -.55); p = stand(i, x, zz) + V(0, .16 * math.sin(t * 2.1 + k * 1.3), 0); cl.append(cloud(i, p, t + k, turn=i, lean=.10, squash=.05 * math.sin(t * 4.2 + k * 2.6), sway=.35 * math.sin(t * 4.2 + k)))
    return cl
def title(t):
    s = t - AT['title']; x = -9 + 1.05 * s; cl = flock(s, x - 1.05 * s - 1.6) + [cloud(SMALL, stand(SMALL, x - 14.4 + .9 * hop((s * 1.2) % 1), .2, .5 * hop((s * 1.2) % 1)), t, sway=.5 * math.sin(s * 7))]
    return light('morning', 'day', ss(33, 41, t) * .6) | cam((lerp(-9.5, -5., s / 7.5), 5.6, -19), (lerp(-9.5, -5., s / 7.5), 4.7, 0), 33) | herder((x + 1.2, .1), 0, walk=s * 5.2, lean=.06) | dict(T=t, clouds=cl)
def petal(t):
    s = t - AT['petal']; w = ss(43.4, 44.6, t); x = lerp(-5.2, -.4, ss(40, 43.8, t)); pt = keys(t, (41.6, V(4.6, 3.6, -1.)), (43.6, V(1.1, 2.7, -.4)), (45.2, V(1.3, 2.4, .2)), (47, V(2.6, 2.1, 4.2)), (49.5, V(4.2, .4, 9.))) + V(.12 * math.sin(t * 4), .16 * math.sin(t * 3.1), 0)
    p = stand(SMALL, x, .1, .4 * hop((s * 1.25) % 1) * (1 - w)); f = ss(45.9, 49.2, t); go = pt + V(-.75, .3, -.7); p = lerp(p, go, f); ln = float(keys(t, (43.4, .1), (44.2, -.25), (44.9, .30), (45.8, .30), (46.6, .12)))
    return light('day', None) | cam((-.4, 2.5, -8.6), (keys(t, (40, .2), (45, .6), (49, 1.6)), keys(t, (45, 1.9), (49, .9)), 0), 38) | dict(T=t, petal=V(*pt, 1.), clouds=flock(s, 9.4, 1.3) + [cloud(SMALL, p, t, lean=ln, turn=.6, sway=.4 * math.sin(t * 5) * (1 - w) + .1 * math.sin(t * 3))])
def down(t):
    u = ss(49.2, 57.4, t); p = lerp(V(-13, 9.5, 16), V(-2.4, 1.5, 1.4), u) + V(0, .3 * math.sin(t * 1.7), 0); pt = p + V(1.2, -.35, -.6) + V(.2 * math.sin(t * 3), .2 * math.sin(t * 2.3), 0)
    return light('dry') | cam((3.4, 1.15, -9.8), (lerp(-1.4, -.7, u), lerp(2.6, .95, u), 0), 38) | dict(place=1, T=t, petal=V(*pt, 1.), clouds=[cloud(SMALL, p, t, lean=.18 * (1 - u), sway=.3 * math.sin(t * 2.4))], flowers=[(FL[0], G(*FL, 1), FL[1], .9, 1., .12, .4)])
def flower(t):
    dr = 1 - .22 * spring((t - 65.25) * 1.3, 3, 8) if t > 65.25 else 1 + .02 * math.sin(t * 2); px = float(keys(t, (57, -2.3), (58.6, -1.6), (60.2, .55), (61.2, .55), (62.4, -.55))); pz = float(keys(t, (58.6, .4), (59.4, .9), (60.2, .2), (62.4, -.1)))
    y = float(keys(t, (57, 1.35), (59, 1.15), (59.7, 1.6), (60.4, 1.0), (61.4, 1.0), (62.4, 1.85), (63.2, 1.75), (64.0, 2.05), (64.6, 1.75), (65.0, 1.62), (65.4, 1.85))); ln = float(keys(t, (58.6, .1), (59, .42), (59.5, 0), (60.4, -.45), (61.2, -.45), (61.8, 0), (63.2, 0), (63.7, .4), (64.2, .0)))
    a = (t - 64.95) / .30; fy = lerp(1.25, .52, a * a); dp = [(V(FL[0] - .30, fy + .10, FL[1]), V(FL[0] - .30, fy, FL[1]))] if 0 <= a <= 1 else []
    return light('dry') | cam((lerp(-1.5, -.9, ss(57, 67, t)), 1.05, -4.5), (-.55, 1.2, 0), 37) | dict(place=1, T=t, drops=dp, dropA=1., clouds=[cloud(SMALL, (px, y + .35, pz), t, lean=ln, squash=float(keys(t, (64.2, 0), (64.7, -.12), (65.0, .22), (65.6, 0))), sway=ln * .8)], flowers=[(FL[0], G(*FL, 1), FL[1], .9, dr, .12 + .1 * (t > 65.25), .4)])
GONE, FALL = 76.2, 76.85
def rain(t):
    u = ss(68.4, 76.2, t); amt = ss(67.9, 69, t) * (1 - ss(75.4, 76.3, t)); size = lerp(.52, .16, u ** 1.3); y = 2.15 - .35 * u; pud = ss(70, 78, t); q = light('dry', 'rain', ss(67.5, 69.5, t) * (1 - .8 * ss(76, 79, t))); fr = int(t * FPS); dp = []; rp = []
    for k in range(int(80 * amt)):
        r = rng(k, 5); per = .42 + .1 * r.random(); a = ((t + r.random() * per) % per) / per; n = int((t + r.random()) / per); r = rng(k, n); X = FL[0] + .35 + r.normal(0, .42) * (1 - .4 * u); Z = FL[1] + .1 + r.normal(0, .34); top = y - .25; yy = lerp(top, .0, a * a * .6 + a * .4); dp.append((V(X, yy + .13, Z), V(X, yy, Z)))
    for k in range(6):
        per = .7; n = math.floor(t / per + k / 6); a = (t / per + k / 6) - n; r = rng(k, n, 9); rp.append((.75 + r.normal(0, .4), .3 + r.normal(0, .25), a * .5, (1 - a) * amt * (pud > .15)))
    if t > FALL: rp[0] = (.42, -.35, (t - FALL) * .5, max(1.6 - (t - FALL), 0))
    bell_at = V(FL[0] + .35 + .62, 0, -.35); by = float(keys(t, (67.5, y - .62 * .52 - .12), (GONE - .3, 1.32))) if t < GONE - .3 else max(1.32 - 4.9 * (t - GONE + .3) ** 2, G(.42, -.35, 1) + .125); bx = lerp(FL[0] + .35, .42, ss(74.5, GONE, t)); tilt = 0
    dens = float(keys(t, (72, 1.), (75.6, .45), (GONE, 0.))); cl = [cloud(SMALL, (lerp(FL[0], FL[0] + .35, ss(67.5, 68.5, t)), y, .0), t, size=size, dens=dens, bell=False, squash=.06 * math.sin(t * 9) * amt)] if dens > 0 else []
    return q | cam((lerp(-1.1, -.55, ss(67, 79, t)), 1.15, lerp(-4.5, -3.7, ss(70, 79, t))), (-.2, lerp(1.2, .68, ss(70, 78, t)), 0), 38) | dict(place=1, T=t, puddle=pud, hang=0., clouds=cl, bells=[(bx, by, lerp(0, -.35, ss(74.5, GONE, t)), .85)], drops=dp, dropA=.95, ripples=rp, green=.0 + .22 * ss(73, 79, t), flowers=[(FL[0], G(*FL, 1), FL[1], .9, float(keys(t, (69, .8), (71, .85), (77.8, 0))), float(keys(t, (72, .2), (78.6, 1.))), .4)])
SIX = SCALE; SIXX = {c: -6 + 2.05 * k for k, c in enumerate(SIX)}; MISS = [80.25 + .5 * k for k in range(6)]
def missing(t):
    hx = float(keys(t, (79.5, -7.0), (83.6, 5.4), (86.2, 5.4), (88.6, -.5))); hz = -1.75; cl = []; tx = -6 + 2.05 * min(max((t - MISS[0]) / .5, 0), 6)
    for k, i in enumerate(SIX): d = t - MISS[k]; d = d if d >= 0 else 9; p = stand(i, SIXX[i], .7) + V(0, .14 * math.exp(-d * 4) * math.sin(d * 13), 0); cl.append(cloud(i, p, t, turn=i * .7, squash=.12 * ss(84.6, 86, t), lean=-.22 * ss(86.4, 87.6, t), sway=math.exp(-d * 2) * math.sin(d * 14) * .5))
    q = light('dusk') | cam((lerp(-.4, 1.4, ss(79, 85, t)), 2.1, -12.6), (lerp(0, 1.6, ss(79, 85, t)), 1.75, 0), 36)
    if t < 84.9: hand = V(hx + .2, 1.1 + G(hx, hz), hz + .2); aim = V(tx, 2.0 - 1.3 * ss(83.9, 84.8, t), .4) - hand; aim /= np.linalg.norm(aim); h = herder((hx, hz), .35, walk=t * 7.5 * (t < 83.5), crook='point', tip=hand + aim * 1.25, pitch=-.1); h['crook0'][:3] = hand - aim * .45
    else: h = herder((hx, hz), float(keys(t, (85.6, .35), (86.3, math.pi))), walk=t * 9 * (t > 86.2), yaw=float(keys(t, (84.9, 0), (85.3, .9), (85.7, 0))), lean=.18 * ss(86.2, 86.8, t))
    return q | h | dict(T=t, clouds=cl)
HILL = dict(place=1, puddle=1., hang=0., green=.22); BLOOM = [(FL[0], G(*FL, 1), FL[1], .9, 0., 1., .4)]; SEAT = (1.95, 1.75); GB = (.42, G(.42, -.35, 1) + .125, -.35, .85); STK = V(2.75, G(2.75, 1.5, 1), 1.5)
def found(t):
    x, z = keys(t, (88.5, V(8.5, 4.2)), (93.6, V(2.35, 1.65))); h = herder((float(x), float(z)), float(keys(t, (88.5, math.pi + .42), (94, math.pi + .9))), 1, walk=t * 7 * (t < 93.3), lean=.10 * (t < 93.3), pitch=float(keys(t, (93.4, 0), (94.2, .42))), yaw=0)
    return light('dusk', 'night', .45 * ss(90, 96, t)) | cam((lerp(-1.6, -1.3, ss(88, 96, t)), 1.05, -4.6), (lerp(1.0, .75, ss(88, 96, t)), .8, .3), 38) | HILL | h | dict(T=t, flowers=BLOOM, bells=[GB])
def seat(pitch, yaw=0.): return herder(SEAT, math.pi + 1.05, 1, sit=1., pitch=pitch, yaw=yaw, crook='stand', base=STK, tip=STK + V(-.05, 1.72, -.05))
HOOK = V(2.70, 1.41, 1.45) + V(0, G(2.75, 1.5, 1), -.26)      # where the bell hangs
def night(t):
    u = ss(95, 103, t); return light('dusk', 'night', lerp(.8, 1, ss(96, 98.5, t))) | cam((lerp(-1.3, -1.7, u), lerp(1.0, 1.5, u), lerp(-4.6, -6.4, u)), (.9, lerp(.75, 1.25, u), .3), 40) | HILL | seat(.38 + .03 * math.sin(t * 1.4)) | dict(T=t, flowers=BLOOM, bells=[(*HOOK, .85)], expo=1.25)
def mist(t):
    s = t - 102; g = ss(104.4, 109.5, t); y = lerp(.12, 1.95, ss(105, 110, t)); x = float(keys(t, (105, .95), (110, 1.35), (111, 2.35), (111.8, 2.1), (114, 1.55))); z = float(keys(t, (105, .3), (110, .1), (111, .95), (113, .55))); got = t > 111.15; d = max(t - 111.05, 0); size = lerp(.10, .46, g)
    wisps = [cloud(7 + k, (.9 + (.5 if k else -.35), .12 + .35 * ss(103 + k, 107, t), .35 - .2 * k), t * 1.6, size=.16 * ss(102.8 + k * .5, 104.5, t) * (1 - ss(106, 108.4, t)) + .01, dens=.40 * ss(102.8, 104, t) * (1 - ss(106, 108.2, t)), bell=False, squash=.45) for k in range(2)]
    c = cloud(SMALL, (x, y + .06 * math.sin(t * 2.2), z), t, size=size, dens=.25 + .75 * g, squash=float(keys(t, (105, .55), (109, 0), (110.7, 0), (111.05, .2), (111.6, 0))), lean=float(keys(t, (110, 0), (110.7, -.25), (111.6, 0), (112.6, 0), (113.2, .32), (113.8, 0))), bell=got, sway=math.exp(-d * 1.4) * math.sin(d * 12) * .6)
    return light('night', 'morning', ss(102, 107.5, t)) | cam((lerp(-1.7, -1.0, ss(102, 115, t)), 1.45, lerp(-6.0, -4.9, ss(102, 115, t))), (1.05, lerp(1.0, 1.2, ss(102, 110, t)), .3), 40) | HILL | seat(float(keys(t, (111.15, .40), (111.7, -.22), (115, -.30))), float(keys(t, (111.2, 0), (111.8, -.35), (113, .1)))) | dict(T=t, puddle=lerp(1., .55, ss(104, 111, t)), clouds=[c] * (t > 104.4) + wisps * (t < 108.4), green=.22 + .2 * ss(104, 112, t), flowers=BLOOM, bells=[] if got else [(*HOOK, .85)], expo=lerp(1.25, 1., ss(102, 106, t)))
LAST = SCALE + [6]; LASTX = {c: -6.6 + 1.98 * k for k, c in enumerate(LAST)}; LCOUNT = [116.25 + .5 * k for k in range(7)]; ODD = 121.5
def again(t):
    hx = float(keys(t, (115.5, -7.4), (119.6, 6.3))); hz = -1.75; cl = []; tx = -6.6 + 1.98 * min(max((t - LCOUNT[0]) / .5, 0), 6); up = spring((t - ODD) * 1.2, 5, 10)
    for k, i in enumerate(LAST): d = t - LCOUNT[k]; d = d if d >= 0 else 9; p = stand(i, LASTX[i], .7) + V(0, .16 * math.exp(-d * 4) * math.sin(d * 13), 0); cl.append(cloud(i, p, t, turn=i * .7, sway=math.exp(-d * 2) * math.sin(d * 14) * .5))
    q = light('morning') | cam((lerp(-.4, 4.6, ss(116, 121, t)), lerp(2.15, 1.9, ss(119.5, 122, t)), lerp(-12.6, -7.6, ss(119.3, 122.4, t))), (lerp(-.2, 4.9, ss(116, 121, t)), lerp(1.75, 1.55, ss(119, 122, t)), 0), 36); gy = G(hx, hz)
    if t < 120.3: hand = V(hx + .2, 1.1 + gy, hz + .2); aim = V(tx, 2.0, .4) - hand; aim /= np.linalg.norm(aim); h = herder((hx, hz), .35, walk=t * 7.5 * (t < 119.5), crook='point', tip=hand + aim * 1.25, pitch=-.1); h['crook0'][:3] = hand - aim * .45
    else: h = herder((hx, hz), float(keys(t, (120.3, .35), (121, 4.45))), yaw=float(keys(t, (121.9, 0), (122.3, .9), (122.9, .9), (123.3, -.9), (124, -.9), (124.5, 0))), pitch=float(keys(t, (124.4, 0), (124.9, -.12))))
    if t > ODD: cl.append(cloud(7, (hx + .05, gy + 1.28 + .74 * up, hz + .22 - .2 * up), t, size=.05 + .25 * min(up, 1.2), bell=False, lean=float(keys(t, (122.3, 0), (122.7, .3), (123.4, -.3), (124.4, 0)))))
    return q | h | dict(T=t, clouds=cl)
MEADOW = []
_r = np.random.default_rng(8)
while len(MEADOW) < 23:
    x, z = _r.uniform(-5.5, 6), _r.uniform(-1.6, 9)
    if math.hypot((x - 1.05) * .8, (z - .35) * 1.25) > 1.5 and all(math.hypot(x - m[0], z - m[2]) > .8 for m in MEADOW) and math.hypot(x - FL[0], z - FL[1]) > .7: MEADOW.append((x, G(x, z, 1), z, _r.uniform(.6, .95), _r.uniform(0, .15), _r.uniform(.8, 1), _r.uniform(0, 6)))
def credit(t):
    s = t - 126; fl = [BLOOM[0]] + [(*m[:4], lerp(.8, m[4], ss(k * .10, 1.6 + k * .10, s)), m[5] * ss(k * .10, 1.8 + k * .10, s), m[6]) for k, m in enumerate(MEADOW)]
    fk = [cloud(i, V(-9 + k * 2.6 + s * .55, 5.0 + .5 * math.sin(k * 2.2) + .12 * math.sin(t * 1.4 + k), 13 + (k % 2) * 2), t, turn=i, sway=.2 * math.sin(t * 2 + k)) for k, i in enumerate([6, 4, 1, 3, 0, 5, 2])]
    return light('day') | dict(sun=light('dry')['sun']) | cam((-.6, lerp(1.0, 1.7, ss(126, 134, t)), lerp(-4.6, -7.6, ss(126, 134, t))), (.2, lerp(.9, 2.1, ss(126, 134, t)), 1.5), 42) | dict(place=1, T=t, puddle=.55, green=lerp(.45, 1., ss(126, 129, t)), flowers=fl, clouds=fk, fade=1 - ss(133.2, 134.8, t))
FN = dict(dawn=dawn, wake=wake, count=count, title=title, petal=petal, down=down, flower=flower, rain=rain, missing=missing, found=found, night=night, mist=mist, again=again, credit=credit)
def scene(t): n = [k for k, a in SHOTS[:-1] if t >= a - 1e-6][-1] if t > 0 else 'dawn'; return FN[n]
