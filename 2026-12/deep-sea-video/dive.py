"""One dive without a cut: where the camera is, how deep that is, and who comes by."""
from scipy.interpolate import PchipInterpolator
from beasts import *
S_ = {s.id: s for s in timeline()['S']}; c = lambda k, *a: S_[k].start + S_[k].c(*a); w = lambda k, l, x, n=0: S_[k].start + S_[k].w(l, x, n); e = lambda k, l: S_[k].start + S_[k].e(l); b0 = lambda k: S_[k].start
FL, BOT, EDGE = -66., -112., 29.; UP = c('up', 0) + .7; TOP = UP + 8.6
path = lambda K: PchipInterpolator(*map(np.array, zip(*K)))
_y = path([(0, .28), (c('duck', 2) - .5, .26), (e('duck', 2) + .3, .02), (b0('title') + 1.6, -1.6), (b0('title') + 3.4, -2.6), (b0('sun') + 1, -4.4), (c('sun', 1), -8), (b0('dusk'), -15), (c('dusk', 1), -18.5), (c('dusk', 2), -23), (b0('dark'), -31), (c('dark', 1), -35), (c('dark', 3), -40), (c('dark', 4) - .6, -40.9), (e('dark', 4) + .1, -41.1), (c('dark', 5) + 1, -43), (b0('snow') - .5, -46), (c('snow', 1), -53), (b0('floor') - .4, -63.9), (c('floor', 0, 1), FL + 1.5), (e('trench', 0) - 1.0, FL + 1.7), (e('trench', 0) + .6, FL - 1.5), (c('trench', 1) + .4, -88.5), (c('trench', 4), -91), (e('trench', 4), -94), (b0('bottom') + .3, BOT + 2.3), (b0('bottom') + 3., BOT + 1.55), (UP - .3, BOT + 1.5), (UP + .8, BOT + 5), (TOP - 1.2, -7.5), (TOP, -.75), (TOP + 1.2, .20), (TOP + 9, .26), (999, .26)])
_x = path([(0, 0), (b0('floor') - 1, 0), (c('floor', 0, 1), 3), (c('floor', 1), 9), (e('floor', 2), 21), (c('trench', 0, 1), 28.5), (e('trench', 0) + .6, 34.5), (c('trench', 1), 36), (UP + 3, 36), (TOP - .6, 0), (999, 0)])
_d = path([(0, 0), (e('duck', 2) + .3, 0), (b0('title') + 3.4, 4), (c('sun', 0) + .3, 10), (c('sun', 0, 1), 22), (c('sun', 1), 45), (c('sun', 2), 105), (b0('dusk'), 200), (c('dusk', 1), 300), (c('dusk', 2), 450), (c('dusk', 3), 640), (b0('dark'), 970), (c('dark', 0) + 1.3, 1000), (c('dark', 1), 1120), (c('dark', 3), 1500), (c('dark', 5), 1900), (b0('snow') - .2, 2850), (c('snow', 0) + 1.6, 3000), (c('snow', 1), 3300), (b0('floor'), 3900), (c('floor', 0) + 1.2, 4010), (c('trench', 0, 1), 4020), (e('trench', 0) + .6, 4400), (c('trench', 1) + 2.0, 8300), (c('trench', 2), 8336), (c('trench', 4), 8340), (e('trench', 4), 8700), (b0('bottom') + 1.2, 10890), (b0('bottom') + 3., 10898), (UP - .3, 10898), (UP + .8, 10300), (TOP - 1.2, 60), (TOP, 1), (TOP + .5, 0), (999, 0)])
_p = path([(0, .0), (b0('title'), .02), (b0('title') + 2.6, .30), (b0('sun') + 1.5, .05), (c('dusk', 0), -.04), (c('dusk', 2) + 1, .16), (b0('dark'), .0), (b0('floor') - 1.5, -.10), (c('floor', 0, 1), -.13), (c('trench', 0, 1), -.10), (e('trench', 0) + .5, -.34), (c('trench', 1), -.06), (c('trench', 4), -.03), (b0('bottom') + .5, -.14), (UP - .4, -.10), (UP + 1.2, .34), (TOP - 1.4, .30), (TOP + .6, .0), (999, 0)])
_yaw = path([(0, 0), (e('trench', 0), 0), (c('trench', 1), -.16), (c('trench', 4), -.12), (b0('bottom') + 1, 0), (999, 0)])
_lamp = path([(0, 0), (b0('snow') - .3, 0), (b0('snow') + 1.2, .9), (b0('floor') + 2, 1.25), (b0('bottom') + 2, 1.15), (UP + .6, 1.), (TOP - 3.2, 1.), (TOP - 1.8, 0), (999, 0)])
cam = lambda t: A(float(_x(t)), float(_y(t)) + .03 * sin(t * .8), 0.)
depth = lambda t: float(_d(t))
def near(t, dx, dy, dz): return cam(t) + A(dx, dy, dz)
def ground(st):
    """Mud, the edge, the wall of the trench and its floor: one sheet of points, crumpled."""
    if 'g' in st.land: return
    s = np.concatenate([np.linspace(-22, EDGE - 1, 210), EDGE - 1 + np.linspace(.02, 1, 26) * 3]); g = r_(20); P = [(x, FL) for x in np.linspace(-22, EDGE, 210)] + [(EDGE + 2.4 * sin(a), FL - 2.4 * (1 - cos(a))) for a in np.linspace(.05, pi / 2, 24)] + [(EDGE + 2.4 + .0025 * i, y) for i, y in enumerate(np.linspace(FL - 2.6, BOT + 2.5, 330))]; x1, y1 = P[-1]; P += [(x1 + 2.5 * (1 - cos(a)), y1 - 2.5 * sin(a)) for a in np.linspace(.05, pi / 2, 16)] + [(x, BOT) for x in np.linspace(x1 + 2.7, 70, 150)]; P = np.array(P); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); Nn = np.stack([-T[:, 1], T[:, 0]], 1); z = np.linspace(-26, 5, 190); n, m = len(P), len(z)
    f = np.zeros((n, m)); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    for k, a in ((.35, .55), (.8, .30), (1.9, .13), (4.1, .05)): ph = g.random(4) * 9; f += a * np.sin(L[:, None] * k + ph[0] + 1.3 * np.sin(z[None] * k * .7 + ph[1])) * np.cos(z[None] * k * 1.1 + ph[2] + .8 * np.sin(L[:, None] * k * .6 + ph[3]))
    wall = np.clip(np.abs(T[:, 1]) * 1.2, .14, 1)[:, None]; f = f * wall * 1.25; X = np.stack([P[:, 0, None] + Nn[:, 0, None] * f, P[:, 1, None] + Nn[:, 1, None] * f, np.repeat(z[None], n, 0)], 2); du, dv = np.gradient(X, axis=0), np.gradient(X, axis=1); N = np.cross(dv, du); N /= np.linalg.norm(N, axis=2, keepdims=True); N *= np.sign((N[..., 0] * Nn[:, 0, None] + N[..., 1] * Nn[:, 1, None]))[..., None]; mud = rgb('a08c74') * .9; rock = rgb('8a8078'); C = mud + (rock - mud) * np.clip(wall * 1.3 - .25, 0, 1)[..., None]; C = np.broadcast_to(C, X.shape); i = np.arange((n - 1) * m).reshape(n - 1, m)[:, :-1].ravel(); st.terrain('g', np.concatenate([X, N, C, 0 * X], 2).reshape(-1, 12), np.stack([i, i + 1, i + m, i + 1, i + m + 1, i + m], 1))
_sn = r_(1).random((9000, 3)); _sk = r_(2).random(9000)
def snow(S, t, n, size, g, col, fall=.05):
    B = A(22, 14, 18); q = _sn[:n] * B + np.stack([.25 * np.sin(t * .3 + _sk[:n] * 40), -t * (fall + .05 * _sk[:n]), .2 * np.cos(t * .23 + _sk[:n] * 30)], 1); o = S.cam + A(-11, -7, -17.5); P = (q - o) % B + o; S.at((0, 0, 0)); S.dots(P, col, size * (.5 + _sk[:n] ** 3 * 1.8), g * (.35 + .65 * _sk[:n]))
g0 = r_(44); SH = g0.normal(0, 1, (260, 3)); MG = g0.random((900, 4)); FLA = g0.random((60, 5))
def vis(S, p, r=9.): d = np.asarray(p) - S.cam; return abs(d[1]) < r and abs(d[0]) < r * 1.6
def sea(t, stage):
    C = cam(t); D = depth(t); S = Sea(C, (float(_yaw(t)), float(_p(t))), D); S.T = t; S.lamp = float(_lamp(t)); S.level = float(np.clip(-C[1] * (.34 if C[1] > 0 else 1.1), -3, 9)) if t < b0('sun') or t > TOP - 1.2 else 9.; S.sun = sunlight(D) * (1 - ss(930, 1010, D)); ground(stage); y = C[1]
    # the duck, whose world is flat
    if y > -14: S.at((.35 if t < b0('up') else .15, -.10 + .04 * sin(t * 1.7), -4.4), .95, rot(-.55 + .10 * sin(t * .5), .05 * sin(t * 1.9), .05 * sin(t * 1.4))); duck(S, t)
    # a balloon that is squeezed as real air would be
    if 12.2 < t < b0('dusk') + 3: r = .46 * (10 / (D + 10)) ** (1 / 3); p = C + A(-2.7 + .1 * sin(t), .75 + .06 * sin(t * 1.3), -5.6) + A(0, 2.4, 0) * (1 - ss(12.6, 15., t)) + A(-2.5, 3., 0) * ss(b0('dusk') - .5, b0('dusk') + 3, t); S.at(p); S.ball((0, 0, 0), (r, r * 1.14, r), rgb('ffd23a'), n=16, m=24); S.ball((0, -r * 1.17, 0), (r * .12, r * .10, r * .12), rgb('ffd23a')); v = U(12); S.tube(np.stack([.06 * np.sin(v * 5 + t), -r * 1.2 - 2.2 * v, 0 * v], 1), .008, alb=(.8, .8, .8), m=5)
    if 11.5 < t < 24:       # what the splash took down with it
        k = t - e('duck', 2) - .2; q = SH[:200]; a = np.clip(k * 2, 0, 1) * np.exp(-max(k, 0) * .22); P = A(0, -1.4, -3.4) + q * A(1.7, .7, 1.) + np.stack([.1 * np.sin(t * 5 + q[:, 0] * 9), (k * (.35 + .4 * np.abs(q[:, 1]))) - .6, 0 * k * q[:, 0]], 1); k > 0 and (S.at((0, 0, 0)), S.dots(P[P[:, 1] < -.1], (.7, .95, 1.), .035, .8 * a))
    if y > -24:             # the red fish
        t0, t1 = b0('sun') - 2.8, e('sun', 0) + 2.5; u = np.clip((t - t0) / (t1 - t0), 0, 1); p = C + A(lerp(4.6, .9, ss(0, .22, u)) - 7.5 * ss(.80, 1, u), .15 + .16 * sin(t * .9), -4.0)
        if t0 < t < t1: S.at(p, 1.9, rot(pi + .35 - .1 * sin(t))); fish(S, t, .19, .085, belly='ff6a3c', back='d01408', sp=8)
        q0 = c('sun', 1, 1); T = t - q0; ce = near(c('sun', 2), .4, -.2, -8.5); K = len(SH)
        if -5 < T < 26 or t > TOP - 2.2: a = np.arctan2(SH[:, 2], SH[:, 0]) + t * (.55 + .1 * SH[:, 1]); R = 2.6 + .55 * np.abs(SH[:, 0]) + .5 * np.sin(t * .4); P = ce + np.stack([R * np.cos(a) * 1.35, SH[:, 1] * 1.05 + .3 * np.sin(a * 2 + t), R * np.sin(a)], 1); shoal(S, P, a * -1 - pi / 2 - .0, .50 + .10 * SH[:, 2], SH[:, 0] * 5, t, rgb('cfe0e6'))
        p = near(e('sun', 2), -2.6, -.9, -5.5); vis(S, p) and (S.at(p), jelly(S, .75, t, rgb('d8a8e8') * .8, glass=.9, seed=3))
    if -36 < y < -10:       # the twilight
        for i, (dx, dy, dz, k, yw) in enumerate(((-.2, -.1, -3.2, 1.35, -.35), (2.0, .7, -5, 1.1, -.5), (-2.4, .9, -5.6, 1.1, .3), (1.6, -1.1, -6, 1.2, -.2), (-1.9, -1.0, -7, 1.1, .1))): p = near(c('dusk', 1) + .6, dx, dy, dz) + A(.22 * (t - c('dusk', 1)) * (1 if i % 2 == 0 else .7), .06 * sin(t + i), 0); vis(S, p) and (S.at(p, k, rot(yw, .04 * sin(t * .8 + i))), hatchet(S, t + i, ss(w('dusk', 1, 'lamps') - .4, w('dusk', 1, 'lamps') + .8, t) * 1. + .12)); S.light(p + A(0, .4, 1.4), rgb('b8dcff') * .75) if vis(S, p) else 0
        t2 = w('dusk', 1, 'glass'); p = near(t2, 1.2, -1.3, -3.6) + A(-.35 * (t - t2), .30 * (t - t2) * .5, 0); vis(S, p) and (S.at(p, 1.5, rot(pi - .4, .15)), glasssquid(S, t))
        T = t - c('dusk', 2) + 1.5
        if T > 0: o = near(c('dusk', 2) + 4, 0, 0, 0); K = MG; P = o + np.stack([(K[:, 0] - .5) * 24, (K[:, 1] - .5) * 16 - 17 + T * (1.35 + .6 * K[:, 3]), -3.4 - K[:, 2] * 14], 1); sel = np.abs(P[:, 1] - y) < 9; P = P[sel]; q = K[sel]; shoal(S, P, (q[:, 0] > .5) * pi + .5 * np.sin(q[:, 1] * 30 + t * .3), .36 + .26 * q[:, 3], q[:, 2] * 30, t, rgb('8fb4c4') * .8); S.at((0, 0, 0)); S.dots(np.concatenate([P + A(.05, -.05, 0), P + A(-.04, -.05, 0)]), rgb('66c4ff'), .030, 1.5 * (.4 + .6 * np.tile(np.sin(t * 2 + q[:, 2] * 50) ** 2, 2)))
        for k in range(5):  # sonar
            v = t - w('dusk', 3, 'sonar') + .3 - k * 1.25
            if 0 < v < 2.6: r = v * 7; a = np.linspace(-1.05, 1.05, 420); S.at((0, 0, 0)); S.dots(C + np.stack([r * np.sin(a), 6.2 - r * np.cos(a), np.full(420, -9.)], 1), rgb('b8ffd8'), .030, .55 * (1 - v / 2.6))
    if -56 < y < -30: night(S, t, C, y)
    if y < -44 and y > -70:
        k0 = c('snow', 0) + .2; p = C + A(1.5 - .22 * (t - k0), -.1 + .16 * sin(t * 3.0 - 1.2) - 3.4 * (1 - ss(k0, k0 + 2.2, t)) + 4. * ss(k0 + 6.2, k0 + 8.8, t), -3.6); k0 < t < k0 + 9 and (S.at(p, 1.55, rot(pi + .75 + .2 * sin(t * .5))), dumbo(S, t))
        p = near(c('snow', 1) + 1.8, -2.9, -1., -6.5); vis(S, p) and (S.at(p), jelly(S, .9, t, rgb('ff6a5a') * .8, glass=.9, seed=7, tent=14))
    if D > 5: k = ss(5, 60, D); lit = S.lamp; sn = ss(b0('snow') - 1, b0('snow') + 1.5, t); snow(S, t, int(1500 + 2600 * sn), .012 + .007 * sn, (.10 + 1. * float(S.sun[2])) * k * (1 - sn) * .6 + lit * .46 * (sn if t < UP else 1) * (1 - .45 * ss(b0('floor') - 2, b0('floor') + 2, t) * (t < UP)), rgb('cfe4ee'), .05 + .28 * sn)
    if t > UP: ascent(S, t, C)
    if y < FL + 9 and t < UP + 3: abyss_floor(S, t, C)
    if y < FL + 4 and C[0] > 26: trench(S, t, C, y)
    S.ground = ['g'] if y < FL + 16 else []; S.fog = .035 if y > FL + 6 else .055
    return S
def ascent(S, t, C):
    """Everybody again, in the other order, and in eight seconds."""
    L = ((1.25, 1.3, -3.6, lambda: snailfish(S, t), 1.4, pi + .7), (1.55, -2.0, -4.6, lambda: snailfish(S, t + 2), 1.3, .4), (2.1, -1.5, -4., lambda: seapig(S, t), 1.2, .3), (2.5, 1.9, -5.2, lambda: seapig(S, t, 2), 1.2, pi + .4), (3.0, .9, -3.8, lambda: dumbo(S, t), 1.6, pi + .7), (3.5, -2.3, -5.6, lambda: jelly(S, 1., t, rgb('ff6a5a') * .8, tent=14, seed=7), 1., 0), (4.05, 0, -7.6, lambda: whale(S, t), .95, .25), (4.6, 1.6, -4.0, lambda: angler(S, t, .3), 1.6, pi + .5), (5.0, -2.2, -5.2, lambda: jelly(S, .9, t, rgb('4a90ff'), rgb('58b4ff'), ring=1.2, tent=12), 1., 0), (5.3, 2.4, -5.0, lambda: comb(S, .7, t), 1., 0), (5.55, -.6, -4.4, lambda: glasssquid(S, t), 1.8, pi - .3), (5.95, .9, -4.2, lambda: hatchet(S, t), 1.5, -.4), (6.1, -1.7, -5., lambda: hatchet(S, t + 1), 1.5, .3))
    for dt, dx, dz, f, k, yw in L:
        p = near(UP + dt, dx, .3, dz)
        if vis(S, p, 6): S.at(p, k, rot(yw)); f()
    if t < TOP - 1.6 and t > UP + 1.5: q = MG; B = A(16, 12, 12); o = C + A(-8, -6, -14); P = (q[:300, :3] * B * 3 - o) % B + o; S.at((0, 0, 0)); S.dots(P, np.where(q[:300, 3:] > .5, rgb('5cc8ff'), rgb('6affd0')), .05, .8 * ss(TOP - 1.6, TOP - 2.6, t) * ss(UP + 1.5, UP + 2.5, t))
def night(S, t, C, y):
    k = c('dark', 1); on = ss(k - .1, k + .5, t)
    if on > 0:
        for i, q in enumerate(FLA):     # sparks: whatever bumps into something, shines
            T = (t - k + q[3] * 1.5) % (2.2 + 3 * q[4]); P = C * 0 + near(k + 5, 0, 0, 0) + A((q[0] - .5) * 15, (q[1] - .5) * 13, -4 - q[2] * 11); f = math.exp(-T * 2.2) * min(T * 14, 1) * on
            if f > .02 and vis(S, P, 6): z = r_(i, 31).normal(0, 1, (26, 3)); S.at(P); S.dots(z * (.10 + .22 * T), (rgb('5cc8ff'), rgb('6affd0'), rgb('8a9cff'))[i % 3], .030, 1.1 * f)
        o = near(k + 1.0, 0, 0, 0); al = ss(w('dark', 2, 'leave') - .4, w('dark', 2, 'leave') + .1, t) * (1 - ss(e('dark', 2) + 1.0, e('dark', 2) + 2.2, t)); S.at(o + A(2.7, .1, -5.6) + A(-.05, .10, 0) * (t - k)); jelly(S, .85, t, rgb('4a90ff') * on, rgb('58b4ff'), ring=(.12 + 1.5 * al) * on, tent=12, seed=1); S.at(o + A(-3.4, .7, -5.8) + A(.10, .03, 0) * (t - k), 1., rot(0, 0, .2)); comb(S, .62, t); S.at(o + A(.5, 2.2, -11.) + A(-.28, 0, 0) * (t - k), 1., rot(.15)); siphon(S, t); S.at(o + A(-1.2, -2.6, -7.5) + A(.04, .05, 0) * (t - k)); jelly(S, .55, t + 2, rgb('ff70c8') * .8 * on, rgb('ff9ae0'), ring=.10 * on, seed=5)
        f0 = w('dark', 2, 'friend') - .2; m = near(f0, 0, 0, 0)
        for i, (dx, s) in enumerate(((-1.5, 1), (1.5, -1))):       # two who have been looking for each other
            u = ss(f0 - .8, f0 + 2.4, t); bl = max(sin((t - f0) * 5.2 + i * pi), 0) ** 4 * ss(f0 - .6, f0, t) * (1 - ss(f0 + 3.4, f0 + 4.6, t)); p = m + A(dx * (1.9 - 1.35 * u), -.35 + .12 * sin(t * 1.4 + i), -3.2)
            if t > f0 - 1 and t < f0 + 6 and bl >= 0: S.at(p, .62, rot(0 if s > 0 else pi)); fish(S, t + i, .15, .07, belly='8898a0', back='30404c', sp=6); S.dots(np.stack([np.linspace(.35, -.35, 9), np.full(9, -.10), np.full(9, .05)], 1), rgb('7cffc8') if i else rgb('ffc87c'), .035, 2.4 * bl + .12); S.light((0, -.1, .3), (rgb('7cffc8') if i else rgb('ffc87c')) * .5 * bl)
        l0 = w('dark', 2, 'leave') - .1
        if l0 - 1.5 < t < l0 + 5: p = near(l0, -.9, .55, -3.0); v = t - l0; S.at(p + A(-1.6, .4, 0) * max(v, 0) * .8 * (v > 0), .55, rot(pi if v > 0 else pi, .1)); shrimp(S, t * (2 if v > 0 else 1)); z = r_(77).normal(0, 1, (900, 3)); S.at(p + A(.35, 0, 0)); v > 0 and S.dots(z * (.05 + .30 * (1 - math.exp(-v * 2.4))) * A(1.5, 1, 1), rgb('4ad8ff'), .030, .20 * math.exp(-v * .75) * min(v * 9, 1)); v > 0 and S.light((0, 0, 0), rgb('4ad8ff') * 1.6 * math.exp(-v * .9))
    a0 = c('dark', 3) - 1.4; sn = c('dark', 4) - .55; p = near(sn, -.55, -.15, -2.75) + A(0, .035, 0) * (t - sn)
    if t > a0 and vis(S, p): 
        v = t - sn; jaw = 1.05 * ss(-.9, -.12, v) * (1 - ss(-.02, .07, v)) + .16 * (v > .07) * abs(sin(v * 9)) * math.exp(-max(v, 0) * 2.2); lure = ss(a0, a0 + .8, t) * (1 - ss(-.02, .03, v) * (1 - ss(w('dark', 4, 'once') - sn - .1, w('dark', 4, 'once') - sn + .25, v))) * (.86 + .14 * sin(t * 7)); face = ss(a0 + 1.5, sn - .9, t); S.at(p + A(0, .03 * sin(t), 0), 1.45, rot(-.42, .02 * sin(t * .8))); 
        angler(S, t, jaw, max(lure, 0)); S.light((1.25, .30, 1.1), rgb('8fe4ff') * (.10 + .8 * face) * lure)
        if v < .03: q = ss(a0 + .8, sn - .25, t); x = lerp(2.9, .86 * 1.45 + .12, q ** .8) - .62 * ss(-.20, .0, v); S.at(p + A(x * .93, lerp(.95, .40, q) - .32 * ss(-.2, 0, v), x * .40 + .10), .34, rot(pi - .42, .22 * sin(t * 3) * (1 - q))); fish(S, t * 1.4, .18, .09, belly='c8d8e0', back='688898')
    z0 = c('dark', 5) - .6; T = t - z0
    if T > 0 and t < b0('snow') + 6:
        o = near(z0 + 3.4, 0, 0, 0); X = 15 - 3.5 * T; S.at(o + A(X, .5 + .4 * sin(T * .4), -8.4), .98, rot(pi + .10, .03)); whale(S, t); S.at(o + A(X - 8.4 - .4 * T, .2, -7.4), 1.3, rot(pi, .1)); squid(S, t)
        for i in range(5): S.at((0, 0, 0)); S.light(o + A(X - 5 + 2.4 * i, 1.9 - .2 * i, -6.6), rgb('6fb0e8') * 1.5 * hop(T / 8.))
        q = r_(88).normal(0, 1, (420, 3)); tr = X - 5.2 + np.abs(q[:, 0]) * 5; S.dots(o + np.stack([tr, .5 + q[:, 1] * 1.05, -8.4 + 1.4 + .3 * q[:, 2]], 1), rgb('58c0ff'), .024, .5 * np.abs(np.sin(q[:, 2] * 20 + t * 6)) * hop(T / 8.))
def abyss_floor(S, t, C):
    for i, (x, z, k, yw) in enumerate(((3.2, -4.0, .95, -.3), (5.2, -5.6, .9, .2), (1.0, -6.8, 1., -.5), (7.4, -4.6, .8, -.1), (4.4, -8.6, 1.05, .4), (8.8, -7.6, .9, -.2), (-1.6, -5.2, .9, .1))): S.at((x + .05 * (t - b0('floor')), FL - .02, z), k, rot(yw)); seapig(S, t, i)
    if C[0] > 3 and C[0] < 34:
        S.at((16.5, FL - .05, -6.6), .98, rot(.22)); skeleton(S, t); [(S.at((x + .14 * sin(t * .5 + i * 2), FL + .03, z), .9, rot(yw)), crab(S, t + i)) for i, (x, z, yw) in enumerate(((13.6, -4.2, .8), (18.2, -4.6, -.6), (20.2, -5.2, 2.2), (15.4, -3.7, .2)))]
        for i in range(4): a = t * .35 + i * 1.7; S.at((16.3 + 3.2 * cos(a), FL + 1.3 + .4 * sin(a * 1.4), -6.4 + 1.6 * sin(a)), .85, rot(-a - pi / 2)); fish(S, t + i, .085, .06, belly='a89a90', back='564a48', tail=.10, amp=.13, sp=4, fins=False)
def trench(S, t, C, y):
    for i, (dt, dx, dy, dz) in enumerate(((.2, 1.6, .2, -4.5), (.9, -.9, .9, -5), (2.0, 2.4, -1, -6), (3.4, .4, 1.3, -6.5), (12.0, 2.8, -.8, -5))): p = near(e('trench', 0) + .5 + dt, dx, dy, dz); vis(S, p, 7) and (S.at(p + A(.3 * sin(t * 1.1 + i), .2 * cos(t * .9 + i), 0), .75, rot(t * .5 + i)), amphipod(S, t + i))
    h = c('trench', 1) + .3; end = c('trench', 4) + 1.2
    if t > h - 3 and t < end + 5:       # the last fish comes to have a look
        u = ss(h - .5, h + 4.2, t); v = ss(end, end + 4, t); r = near(max(t, h), 0, 0, 0); p = A(r[0], lerp(r[1], _y(end), v), 0) + A(lerp(4.2, .55, u) + .14 * sin(t * .7) + 1.2 * v, lerp(-.9, .06, u) + .10 * sin(t * .9), lerp(-6.5, -2.5, u) - 1.5 * v); yw = lerp(pi + .1, pi + .95 + .20 * sin(t * .45), u); S.at(p, 1.42, rot(yw, .05 * sin(t * .8))); snailfish(S, t)
        p2 = near(h + 6, -2.0, .5, -5.4); S.at(p2 + A(.10 * (t - h - 6), .1 * sin(t), 0), 1.0, rot(.2)); snailfish(S, t + 2); p2 = near(h + 9, 3.2, -1.1, -6.4); S.at(p2 + A(-.12 * (t - h - 9), .1 * sin(t + 1), 0), 1.1, rot(pi - .2)); snailfish(S, t + 5)
    if y < BOT + 14:
        a = ss(c('bottom', 1) - .3, c('bottom', 1) + 1.6, t) * (1 - ss(e('bottom', 2) - 1.6, e('bottom', 2) + .4, t)); q = c('bottom', 1); a > .01 and (S.at((36.1, BOT + 1.05 + 2.2 * (1 - ss(q - .3, q + 3.5, t)), -6.6), .88, rot(-.30)), trieste(S, t, a * (.85 + .15 * sin(t * 9) * sin(t * 2.3))))
        k = c('bottom', 3); u = ss(k - 1.6, k + 2.0, t); p = A(lerp(39.6, 36.35, u), BOT + .62 + .12 * sin(t * .7) * (1 - .3 * u) + .5 * (1 - u), lerp(-5.4, -2.9, u)); t > k - 2 and (S.at(p, 1.02, rot(.35 + .5 * (1 - u) + .06 * sin(t * .5), .05 * sin(t * .6), .10 * sin(t * .43))), bag(S, t), S.at(p + A(-.72 + .3 * ss(k + 1.5, k + 3.5, t), -.36, .35), .34, rot(.2)), amphipod(S, t))
        for i in range(6): a = t * (.3 + .05 * i) + i * 1.1; S.at((36 + 2.6 * cos(a) + (i - 3) * .5, BOT + .55 + .4 * sin(a * 1.7) + .1 * i, -5 + 1.4 * sin(a)), .42, rot(-a)); amphipod(S, t + i)
# ---------------------------------------------------------------- what is written on the picture
def T(cv, tx, x, y, z, f, c_, an='l'): ft = skia.Font(tface(*f), z); L = ft.measureText(tx); cv.drawString(tx, x - {'l': 0, 'm': L / 2, 'r': L}[an], y, ft, skia.Paint(AntiAlias=True, Color=skia.Color(*c_)))
def hud(im, t):
    D = depth(t); a = ss(b0('title') + 1.2, b0('title') + 2.2, t) * (1 - ss(TOP + 1.4, TOP + 2.4, t)); m = f'{round(D):,}'.replace(',', ' '); bright = ss(300, 0, D)
    def f(cv):
        al = int(235 * a); T(cv, m, 1770, 150, 124, ('SairaThin', None), (255, 255, 255, al), 'r'); T(cv, 'm', 1782, 150, 46, ('Saira', None), (255, 255, 255, al)); n = f'{round(1 + D / 9.95):,}'.replace(',', ' '); T(cv, n + ' atm', 1770, 200, 34, ('Saira', None), (190, 225, 240, al), 'r'); p = skia.Paint(AntiAlias=True, Color=skia.Color(255, 255, 255, int(120 * a)), StrokeWidth=2)
        step = 10 if D < 180 else 100; k0 = math.floor(D / step) - 5
        for k in range(k0, k0 + 12):
            y = 420 + (k * step - D) / step * 62
            if k >= 0 and 236 < y < 700: q = 1 - abs(y - 420) / 290; p.setColor(skia.Color(255, 255, 255, int(150 * a * max(q, 0)))); L = 34 if k % 5 == 0 else 18; cv.drawLine(1870 - L, y, 1870, y, p); k % 5 == 0 and T(cv, f'{k * step:,}'.replace(',', ' '), 1826, y + 8, 24, ('Saira', None), (255, 255, 255, int(170 * a * max(q, 0))), 'r')
        p.setColor(skia.Color(255, 210, 58, al)); cv.drawLine(1822, 420, 1878, 420, p)
    a > .01 and paint(im, f, (1380, 20, 1910, 720)); q = ss(b0('title') + 1.5, b0('title') + 2.5, t) * (1 - ss(S_['title'].end - .7, S_['title'].end - .1, t))
    if q > .01: paint(im, lambda cv: (T(cv, 'Eleven Kilometres Down', 960, 590, 138, ('SairaThin', None), (255, 255, 255, int(255 * q)), 'm'), T(cv, '一万一千米', 960, 690, 62, ('NotoSansSC', 200), (225, 246, 250, int(255 * q)), 'm')), (100, 440, 1800, 730))
    q = ss(c('credit', 0) - .2, c('credit', 0) + .5, t)
    if q > .01: paint(im, lambda cv: T(cv, 'Uio  ·  Claude', 560, 330, 104, ('SairaThin', None), (16, 74, 100, int(255 * q)), 'm'), (200, 190, 920, 380))
    return im
