"""One function for each shot. There is only one plate and one slime: a shot is a place on it and a moment, and the film never goes back."""
from look import *
def cam(x, y, wide, tilt=34., turn=0., fov=30.):
    """Looking down on a part of the plate that is so many centimetres wide; tilt from straight above, turn round the place."""
    d = wide / 2 / (math.tan(math.radians(fov) / 2) * W / H); a, b = math.radians(tilt), math.radians(turn); return dict(eye=(x + d * math.sin(a) * math.sin(b), y - d * math.sin(a) * math.cos(b), d * math.cos(a)), to=(x, y, 0.), fov=fov)
def fly(t, *K):
    """From camera to camera: (time, (x, y, wide, tilt, turn)). The width changes evenly to the eye, and the camera breathes a little."""
    q = keys(t, *[(a, (v[0], v[1], math.log(v[2]), v[3], v[4])) for a, v in K]); w = math.exp(q[2]); return cam(q[0] + .003 * w * math.sin(t * .37), q[1] + .003 * w * math.sin(t * .29 + 1), w, q[3], q[4])
def wound(): return grown()['cut']
def cold(s, t): return dict(**fly(t, (0, (2.65, -.18, 2.7, 52, -18)), (s.c(1), (2.75, -.40, 4.6, 48, -8)), (s.dur, (3.7, -.62, 8.6, 40, 8))), aper=9)
def title(s, t): return dict(**fly(t, (0, (8.2, -.5, 11.6, 22, 0)), (s.dur, (8.7, -.5, 10.6, 18, 0))), aper=3)
def what(s, t): return dict(**fly(t, (0, (10.6, -.3, 7.6, 52, 22)), (s.c(1) - .8, (11.6, -.3, 6.4, 55, 10)), (s.c(1) + 2.2, (9.0, -.9, 20.5, 42, 0)), (s.c(2) - .4, (9.2, -.8, 19, 40, -4)), (s.c(2) + 2.4, (3.3, -.4, 7.0, 50, -24)), (s.c(3) - .5, (3.6, -.5, 6.2, 52, -10)), (s.c(3) + 3., (11.0, .4, 17, 60, -52)), (s.dur, (13.0, .4, 15, 60, -44))), aper=7)
def maze(s, t): return dict(**fly(t, (0, (14.6, -.3, 8.0, 57, -36)), (s.c(1) - .4, (15.4, -.2, 8.4, 54, -24)), (s.c(1) + 3.2, (18.6, -1.2, 19.5, 34, -6)), (s.c(2), (18.6, -1.2, 18.8, 32, 0)), (s.c(4), (18.7, -1.3, 18.2, 30, 5)), (s.c(5), (18.6, -1.2, 17.4, 32, 8)), (s.c(5) + 2., (19.6, -2.6, 9.0, 50, 22)), (s.dur, (20.4, -2.2, 8.4, 52, 30))), aper=5)
def how(s, t): return dict(**fly(t, (0, (23.2, .0, 5.2, 46, -14)), (s.c(0, 1), (23.0, .15, 2.3, 50, -20)), (s.c(2) - .5, (23.25, .1, 2.1, 52, -8)), (s.c(2) + 2., (26.0, -.35, 7.4, 34, 0)), (s.c(4), (25.9, -.30, 6.8, 32, 4)), (s.dur, (26.0, -.25, 7.6, 28, 8))), aper=8)
def tokyo(s, t): return dict(**fly(t, (0, (39.2, -.4, 29, 34, -6)), (s.c(1) - .6, (38.8, .2, 26, 36, -2)), (s.c(1) + 1.6, (35.4, 3.4, 12.5, 58, 26)), (s.c(2) - .2, (37.6, 1.0, 13.5, 54, 14)), (s.c(2) + 1.6, (40.2, -.9, 11, 44, 4)), (s.c(2, 1) + 2.8, (39.7, .1, 25, 32, 0)), (s.dur, (39.6, -.1, 25.5, 28, 3))), aper=5)
def rail(s, t):
    a = s.c(0) - .1; st = [ss(x, x + .5, t) for x in (s.c(1) - .3, s.c(1) + .4, s.c(1, 1), s.c(2) + .3)]; off = s.c(4) - .05; r = ss(a, a + .4, t) * lerp(1, .42, ss(s.c(1) - .6, s.c(1) + .4, t)) * (1 - ss(off, off + .15, t))
    return dict(rail=r, reveal=.4 + 13.5 * ss(a, a + 3.6, t), strips=st, **fly(t, (0, (39.6, -.1, 25.5, 28, 3)), (s.c(1) - .8, (39.6, .0, 25, 26, 0)), (s.c(1) + 1.2, (37.0, .9, 26.5, 22, 0)), (s.c(3) - .4, (37.0, .9, 25.5, 22, 0)), (s.c(3, 1), (39.9, -.2, 14, 40, 10)), (s.dur, (40.0, -.3, 11.5, 44, 14))), aper=4)
def not_(s, t):
    d = ss(s.c(3) - .6, s.c(3, 1) + .6, t); c, f = TOWN['Chiba'], TOWN['Mobara']; return dict(dusk=d, lampc=tuple(v * lerp(1, .58, d) for v in LAMPC), amb=tuple(v * lerp(1, .62, d) for v in AMB), **fly(t, (0, (44.4, .2, 10, 57, 34)), (s.c(1), (42.8, -.3, 8.0, 58, 14)), (s.c(1) + 1.6, (c[0] + .5, c[1] - .4, 5.2, 52, 0)), (s.c(1, 1) - .1, (f[0] - .1, f[1] - .12, 2.5, 50, -8)), (s.c(2) - .6, (f[0] - .1, f[1] - .12, 2.2, 50, -14)), (s.c(2, 1) + .6, (41.0, -.4, 9, 36, -6)), (s.c(3) - .2, (39.7, .0, 26, 16, 0)), (s.dur, (39.7, .0, 28.5, 12, 0))), aper=6)
def blade(t):
    """A scalpel comes in along the plate, crosses the tube, and goes."""
    a, x = food()['cut'], wound(); g = math.radians(112); u = keys(t, (a - 1.1, 3.6), (a - .25, .55), (a + .12, -.35), (a + .5, -.2), (a + 1.3, 4.2)); dx, dy = -math.cos(g), -math.sin(g)
    return None if not a - 1.1 < t < a + 1.3 else (x[0] + dx * (u + 1.9), x[1] + dy * (u + 1.9), g)
def cut(s, t):
    x, y, _ = wound(); b = s.c(4); T_ = s.start + t; return dict(blade=blade(T_), **fly(t, (0, (x, y - .1, 6.4, 40, -8)), (s.c(1) + .6, (x, y - .1, 5.4, 42, -4)), (s.c(2) + .4, (x, y - .1, 6.2, 40, 0)), (s.c(2, 1), (x, y - .2, 11, 36, 4)), (s.c(3), (39.8, -.3, 25.5, 27, 0)), (b - .4, (39.8, -.3, 24.5, 26, 0)), (b + 1.8, (x, y - .3, 10.5, 36, 4)), (s.c(6) - .8, (x, y - .3, 10, 36, 6)), (s.c(6) + 3.0, (23.4, -1.0, 45, 49, -37)), (s.dur, (23.2, -1.0, 46.5, 47, -35))), aper=5, fade=1 - ss(s.dur - 1.2, s.dur - .1, t))
SCENES = {'cold': cold, 'title': title, 'what': what, 'maze': maze, 'how': how, 'tokyo': tokyo, 'rail': rail, 'not': not_, 'cut': cut}
def picture(t, size=(W, H), caps=True):
    s = at(t); im = shoot(t, **{'down': .62, **SCENES[s.id](s, t - s.start)}, size=size); return caption(im, t) if caps and size == (W, H) else im
