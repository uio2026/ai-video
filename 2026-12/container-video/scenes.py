"""What happens in the box, one function for each shot. Each returns the arguments of look.box for a moment of its shot. The camera doesn't move until the last one."""
from look import *

OPEN = 1.62
def swing(t, a, d=1.15, bounce=.05):
    """A heavy door that starts slowly, falls open and knocks against the next box."""
    x = clamp((t - a) / d); y = x * x * (3 - 2 * x); y = y ** 1.35; e = t - a - d; return OPEN * (y + (0 if e <= 0 else -bounce * math.exp(-e * 5) * abs(math.sin(e * 9))))
def shutting(s, t, d=1.0, lag=.18):
    """Both leaves come to; the second one lands exactly at the end of the shot."""
    f = lambda e, dd: 1 - clamp((t - e + dd) / dd) ** 2.1; return f(s.dur - lag, d), f(s.dur, d)
def wind(t, k=1.):
    """Two heavy doors in a light wind."""
    return .035 * k * (math.sin(t * .62) + .6 * math.sin(t * 1.07 + 1)) , .035 * k * (math.sin(t * .55 + 2) + .6 * math.sin(t * .97))
def passing(L, t, k=.12):
    """The Sun creeps on, and thin clouds go by."""
    x, y, z = L['sund']; a = .007 * (t - 8); c = 1 - k * (.5 + .5 * math.sin(t * .55 + 1.)); return {**L, 'sund': (x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a), z), 'sunc': tuple(v * c for v in L['sunc'])}
def doors(s, t, a=.35, how='left', d=1.0, slow=1.0):
    l, r = {'left': (a, a + .28), 'right': (a + .30, a), 'both': (a, a + .03), 'late': (a, a + 1.0)}[how]; c = shutting(s, t, d); return min(swing(t, l, 1.15 * slow) , OPEN * c[0]), min(swing(t, r, 1.15 * slow), OPEN * c[1])
handle = lambda t, a: .95 * ss(a - .30, a, t)
CODE = (('BORU 195604 2', .590, 2.03, .150, 'B', .47), ('22G1', .590, 1.89, .110, 'B', 0))      # an invented number: the letters are nobody's
def code(): return dict(text=stencil(CODE, 2.5), high=2.5, at_=(0., 0.), reach=(-.2, .045), ink=.92)

def cold(s, t):
    a = s.e(0) + .9; c = shutting(s, t); d = (min(swing(t, a, 1.7), OPEN * c[0]), min(swing(t, a + .35, 1.6), OPEN * c[1])); w = wind(t); o = ss(a + 2., a + 4., t) * (1 - ss(s.dur - 2.2, s.dur - 1.2, t)); d = (d[0] + w[0] * o - .05 * o, d[1] + w[1] * o - .05 * o); return dict(name='cold', doors=d, light=passing(DAY, t), turnbar=handle(t, a), fade=ss(.1, 1.2, t), **code())
def title(s, t):
    T = (('THE MOST', -.60, 1.72, .46, 'S', 1.02), ('BORING', .60, 1.72, .46, 'S', 1.02), ('BOX IN', -.60, 1.16, .46, 'S', 1.02), ('THE WORLD', .60, 1.16, .46, 'S', 1.02), ('世界上最', -.60, .70, .25, 'Z', 1.0), ('无聊的箱子', .60, .70, .25, 'Z', 1.02)); n = clamp((t - .7) / .42); k = int(min(max((t - .7) / .5, 0), 6))
    j = lambda q: .010 * math.exp(-q * 9) * math.sin(q * 60) if q > 0 else 0.
    return dict(name='cold', doors=(0., 0.), text=stencil(T[:k], 2.5) if k else None, high=2.5, reach=(-.2, .045), ink=.95)
def hold(s, t):
    g = keys(t, (.3, .30), (s.c(1), .80), (s.c(2) + 1.0, .97), (s.c(3) - .3, .97)); act = g if t < s.c(3) - .5 else 1.; q = s.w(1, 'hundred') - .5; w = s.c(3) + .1; z = s.w(3, 'missing') + .25; x = {}
    if q < t < s.c(2) + .6: x = dict(text=stencil((('194', -.53, .06, .74, 'S', .98), ('582', .53, .06, .74, 'S', .98))[:1 + (t > s.c(1, 1) - .1)], 1.0), high=1.0, at_=(-.02, .50), reach=(.3, 6.2), throwx=1.6, ink=.95 * ss(q, q + .12, t) * (1 - ss(s.c(2) + .2, s.c(2) + .6, t)))
    elif w < t < z: x = dict(text=stencil((('WHISKY', .665, .0, .17, 'S', .40),), .5), high=.5, at_=(-.03, .52), reach=(.3, 1.6), ink=.95 * ss(w, w + .12, t))
    return dict(name='hold', light=passing(LOW, t, .08), doors=doors(s, t, how='right'), turnbar=handle(t, .35), act=(act, float(t > z), .5 + .5 * math.sin(t * .9)), expo=.95, **x)
def lorry(s, t): a = s.c(1, 1) + .1; return dict(name='lorry', light=passing(HIGH, t, .08), doors=doors(s, t, how='both'), turnbar=handle(t, .35), act=(ss(a, a + 2.8, t), 0., 0.), expo=.88)
def ideal(s, t):
    q, r = s.w(1, 'five') - .2, s.c(1, 1) + .5; n = keys(t, (1.4, 0.), (s.c(0, 1) + 1.6, 1.)); x = {}
    if t > r: x = dict(text=stencil((('16¢', 0., .0, .80, 'S', 0),), .9), high=.9, at_=(-.05, 1.42), reach=(2.6, 2.8), inkc=(1.5, 1.5, 1.4), ink=.95 * ss(r, r + .12, t))
    elif t > q: x = dict(text=stencil((('$5.83', 0., .0, .80, 'S', 0),), .9), high=.9, at_=(-.05, 1.42), reach=(2.6, 2.8), inkc=(1.5, 1.5, 1.4), ink=.95 * ss(q, q + .12, t) * (1 - ss(r - .35, r - .1, t)))
    return dict(name='ideal', light=passing(DAY, t, .08), doors=doors(s, t, how='left', d=1.2), turnbar=handle(t, .35), act=(n, 0., 0.), expo=1.05, **x)
def corner(s, t):
    b = s.c(1, 1); g = s.w(1, 'quarter'); return dict(name='corner', light=passing(LOW, t, .08), doors=doors(s, t, a=.35, how='late'), turnbar=handle(t, .35), act=(ss(b - .5, b + .5, t), ss(b + .2, b + 1.3, t), ss(g - .15, g + .55, t)), expo=.92)
def length(s, t):
    a35, a24, a20, a40 = s.w(1, 'thirtyfive') - .5, s.w(1, 'twentyfour') - .5, s.w(1, 'twenty', 0) - .5, s.w(1, 'forty') - .5; act = .5 * ss(a35, a35 + .7, t) + .5 * ss(a24, a24 + .7, t); act2 = .5 * ss(a20, a20 + .7, t) + .5 * ss(a40, a40 + .7, t); R = [('35', (1.12 - 35 * .028), .385, a35), ('24', (1.12 - 24 * .028), .855, a24), ('20', (1.12 - 10 * .056), 1.325, a20), ('20', -(1.12 - 10 * .056), 1.325, a20), ('40', 0., 1.795, a40)]
    key = tuple((n, -y, z - .10, .25, 'S', 0) for n, y, z, q in R if t > q + .7); e = s.dur - 2.0; out = -1.415 * ss(s.c(2) + .2, s.c(2) + 2.2, t); x = {}
    k = lambda u: keys(u, (0., OPEN), (.42, .40), (.62, .62), (.80, .40), (1.0, .72), (1.28, .36), (2.0, 0.)); d0 = doors(s, t, how='left'); d = d0 if t < e else (k(t - e), k(t - e - .03 if t < s.dur - .1 else 2.0)); out += 1.415 * ss(e + 1.2, e + 1.85, t) if t > e else 0.
    if key and t < s.c(2) + .2: x = dict(text=stencil(key, 2.5), high=2.5, reach=(-.6, 1.5), ink=.9)
    return dict(name='length', light=passing(LOW, t, .08), doors=d, turnbar=handle(t, .35), act=(act, act2, out), expo=.92, **x)
def docks(s, t):
    a = s.w(1, 'disappeared') - .6; d = doors(s, t, a=.6, how='left', d=1.9, slow=1.7); w = wind(t, .8); o = ss(4., 6., t) * (1 - ss(s.dur - 3.6, s.dur - 2.4, t)); return dict(name='docks', doors=(d[0] + (w[0] - .04) * o, d[1] + (w[1] - .04) * o), turnbar=handle(t, .6), act=(ss(a, a + 5.4, t) * 1.02 if t > a else 0., 0., 0.), expo=2.3)
def ports(s, t):
    b, g = s.w(1, 'trade') - .4, s.w(1, 'gave') - .2; q = s.w(1, 'seven') - .2; x = dict(text=stencil((('+700%', -.58, .03, .50, 'B', 0),), .7), high=.7, at_=(.04, 1.30), reach=(2.6, 2.8), inkc=(1.5, 1.5, 1.4), ink=.95 * ss(q, q + .12, t)) if t > q else {}
    return dict(name='ports', light=passing(DAY, t, .08), doors=doors(s, t, how='right'), turnbar=handle(t, .35), act=(ss(b, b + .7, t), clamp((t - g) / max(s.c(1, 2) - g - .8, 1.)), 0.), expo=.95, **x)
def shop(s, t): return dict(name='shop', light=passing(HIGH, t, .08), doors=doors(s, t, how='both', d=.9), turnbar=handle(t, .35), expo=.90)
def shut(s, t):
    a = s.e(0) + .5; u = t - a; r = 0. if u < 0 or u > 2.1 else abs(math.sin(u * 13)) * (1 if (u % .95) < .55 else 0); return dict(name='shut', light=passing(HIGH, t, .2), doors=(.016 * r, .012 * r), turnbar=.16 * r, expo=.80, down=.60, **{**code(), 'inkc': (.10, .10, .11)})
def end(s, t):
    a, b, c, z = s.c(0, 1) + 1.0, s.c(1), s.c(3), s.dur; u = keys(t, (a, 0.), (b + 1.2, .30), (s.c(2, 1), .62), (z, 1.)); D = 2.62 * math.exp(u * 4.55); v = ss(.12, .75, u); eye = (-D, -.32 * D * v, 1.30 + .13 * D * v); look = (0., 0., 1.27 - 4. * ss(.5, 1., u)); w = u > 0
    e = (0., -1.2 * 0, 0.); return dict(name='end', doors=(0., 0.), eye=eye, look=look, fov=lerp(FOV, 40., ss(.1, .7, u)), wide=1. if w else 0., colour=ss(.0, .16, u), seaz=-20. if w else 0., down=.66, expo=.80, fade=1 - ss(z - 1.9, z - .3, t), **code())
SC = dict(cold=cold, title=title, hold=hold, lorry=lorry, ideal=ideal, corner=corner, length=length, docks=docks, ports=ports, shop=shop, shut=shut, end=end)
def picture(t, spp=4): s = at(t); return caption(box(**SC[s.id](s, t - s.start), time=t, spp=spp), t)
