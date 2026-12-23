"""Every shot: camera, light and acting. Each function gets the stage, seconds since the cut, the length, and the global time."""
import numpy as np
from shapes import *
from engine import Engine, Stage, look, persp, norm
from cast import *
import sets as st
from sets import *
from acting import *
from timeline import T, cues

PI = np.pi


class World:
    def __init__(s, E):
        s.E = E; s.E2 = Engine(1200, 900, 2, share=E); s.hall = Hall(E); s.otis, s.maud, s.mina, s.lob = otis(), maud(E), mina(), lobster(); s.x = extras(); s.moon = MoonRoom(E, s.hall); s.staff = StaffRoom(E, s.hall); s.beach = Beach(E, s.hall); s.ferry = Ferry(E, s.hall, s.moon)
        s.gift = present(); s.slice = slice_mesh(); s.dish = dish(); s.fork = fork(); s.bass = bass(); s.trumpet = trumpet(); s.skis = skis(); s.mug = {c: mug(c) for c in ('#fff8ec', '#39b6b0', '#f0ae35', '#e8437f')}; s.rabbit = rabbit(); s.flowers = flowers(); s.suitcase = suitcase(); s.flops = flops(); s.barefoot = barefoot(); s.q = quad(1, 1); s.pen_ = merge(cyl(.006, .13, '#3a3550', 1., n=10, k=GLOSS), move(cyl(.006, .02, BRASS, 1.3, n=10, r2=.001), tr(0, .13, 0)))
        s.bookhalf = {q: merge(move(box(.30, .015, .25, .004, PLUM), tr(q * .15, 0, 0)), move(paint(box(.28, .05, .23, .012, '#fff3df'), id=1.4), tr(q * .145, .015, 0)), [move(box(.21, .0015, .006, 0, '#8d8291', 1.4), tr(q * .145, .0652, -.085 + i * .022)) for i in range(8)]) for q in (-1, 1)}
        s.t_sun = E.picture(sign('SUNDAY', 400, 300, ('Righteous.ttf', 88), INK, '#fff3df', rim=CORAL)); s.t_gone = E.picture(sign('MAUD: AT THE SEASIDE\nOTIS: ON THE MOON\nBACK IN A WEEK', 1000, 545, ('Righteous.ttf', 78), INK, '#fff3df', rim=CORAL)); s.pencil = cyl(.008, .20, '#f2b632', n=8)
        w = ring_wall(9, 0, 5, [(0, 1.25, 1.12)], .22, '#2f2747'); a = np.linspace(0, 2 * PI, 61); s.dockw = merge(w, tube([(np.cos(t) * 1.12, 1.25 + np.sin(t) * 1.12, .12) for t in a], .06, 10, BRASS, 2., caps=False)); th = np.linspace(-PI / 2, PI / 2, 25); s.dockp = move(plate([(np.cos(t) * 1.14, 1.25 + np.sin(t) * 1.14) for t in th], .06, '#5a4c7d', 3.), tr(-.44, 0, 0)); s.dockf = box(9, .02, 9, 0, '#3d3357'); s.dockf['P'][:, 2] += 7.8
        k = Kit(); k.add(box(6, 4, .1, 0, '#2f2747'), tr(0, 0, 7.6)); [k.add(tube([(x, 0, 7.5), (x, 2.4, 7.5), (x * .7, 3.0, 7.2)], .06, 8, '#4a3d6b')) for x in (-1.9, 1.9)]; [k.add(tube([(np.cos(t) * r, 1.4 + np.sin(t) * r, 7.5) for t in a], .05, 8, '#5a4c7d', caps=False)) for r in (.8, 1.25)]; s.dockb = k.done()
        s.cuffm = move(sleeve(OT['coat'], cuff=OT['cuff']), tr(0, -.45, 0) @ sc(1.15, .48, 1.15))
        s.sheet = {'form': E.picture(form()), 'cross': E.picture(crossword()), 'back': E.picture(sign('BACK IN\nA WEEK', 520, 300, ('Righteous.ttf', 100), INK, '#fff3df', rim=CORAL)), 'pc': s.hall.t_pc, 'pcb': s.hall.t_pcb, 'pc2': s.hall.t_pc2}


W = None
SHOT = {}
def shot(f): SHOT[f.__name__.rstrip('_')] = f; return f
def L(i, t0): a, b, _ = T['lines'][i]; return a - t0, b - t0          # a line's start and end inside its shot


def hold_gift(q, p, S, M=None, y=1.02, z=.34, tilt=0., x=0.):
    """Both hands under the present."""
    q.hr = (x - .17, y - .02, z + .02); q.hl = (x + .17, y - .02, z + .02); q.pr = q.pl = 'flat'; q.dr = (.10, .25, 1); q.dl = (-.10, .25, 1); q.nr = (1, 0, 0); q.nl = (-1, 0, 0); q.er = (-.8, -.6, -.2); q.el = (.8, -.6, -.2)
    r = p.draw(S, q, M); S.put(W.gift, r['M'] @ tr(x, y - .11, z + .05) @ rot('x', tilt)); return r


def at_counter(who='otis', **k): return Pose(x=3.95, z=.20, yaw=0., **k) if who == 'otis' else Pose(x=4.05, z=1.98, yaw=PI, wear=('hat', 'pencil'), **k)
def lean_hands(q, x=.20, y=1.17, z=.40, p='flat'): q.hr = (-x, y, z); q.hl = (x, y, z); q.pr = q.pl = p; q.dr = (.35, -.05, 1); q.dl = (-.35, -.05, 1); q.nr = (0, -1, 0); q.nl = (0, -1, 0); q.er = (-1, -.3, -.3); q.el = (1, -.3, -.3); return q
def maud_desk(q, **k): return lean_hands(q, .17, 1.27, .33, 'relax').set(**k)          # Maud is drawn at nine tenths
def fill(S, p, c=(.50, .46, .52), r=5.): S.lamp(p, np.array(c) * 1.3, r * 1.1)
def paper(S, tex, x, z, w=.30, h=.436, a=0., y=1.139, M=None): S.put(W.q, (np.eye(4) if M is None else M) @ tr(x, y, z) @ rot('y', a) @ rot('x', -PI / 2) @ sc(w, h, 1), tex=W.sheet[tex], cast=False)
def gifton(S, x=3.42, z=.88, a=.3): S.put(W.gift, tr(x, 1.13, z) @ rot('y', a))


def party(t, G, S=None, mode='arrive', dark=0.):
    """What the monitor shows: the Moon, drawn first on a smaller stage. Returns its texture."""
    s = Stage(G); m = W.moon; m.light(s); tt = on2(t)
    if mode == 'arrive':
        s.cam((1.7, 1.55, 3.7), (-.75, 1.30, -.7), 40); fl = max(0, 1 - t / .5) if t >= 0 else 0; m.put(s, booth=True, door=ease(t, .35, .85), flash=fl, chairs=False)
        if t > .3:
            j = ease(tt, .9, 1.5); q = Pose(x=-1.95 + .75 * j, z=-.75 + .75 * j, yaw=.62 + .3 * j, face=face(tt, (0, 'happy'), (1.0, 'beam')), y=.16 * np.sin(PI * lin(tt, .9, 1.6))); u = ease(tt, .95, 1.4); hug = ease(tt, 2.9, 3.5)
            q.hr = lerp((-.25, .82, .2), lerp((-.60, 1.35, .32), (-.20, 1.10, .42), hug), u); q.hl = lerp((.25, .82, .2), lerp((.60, 1.35, .32), (.20, 1.0, .42), hug), u); q.pr = q.pl = 'open'; q.nr = q.nl = (0, .2, 1); q.mouth = (.8, .5, 0) if 1.0 < tt < 2.1 else None; W.otis.draw(s, q)
            g = ease(tt, 1.2, 3.2); y = .62 * np.sin(PI * min(g, .82)) + .18 * g; p = lerp((1.35, y, .55), (-.86, y, .16), g); n = Pose(x=p[0], z=p[2], y=p[1], yaw=-1.3, face='beam', lean=.35 * np.sin(PI * g), wear=('paper',), hr=(-.34, .82 + .2 * g, .20), hl=(.34, .82 + .2 * g, .20), pr='open', pl='open', fr=(-.06, .05 * g, -.22 * g), fl=(.06, .05 * g, -.12 * g), ar=.7 * g, al=.5 * g)
            if g >= 1: n.y += .02 * np.sin(tt * 2)
            W.mina.draw(s, n)
        else: W.mina.draw(s, Pose(x=1.35, z=.55, yaw=-1.0, face='happy', wear=('paper',)))
    else:
        s.cam((.1, 1.55, 3.3 + .5), (0, 1.42, -.6), 40); lit = 1. if t < mode[1] else max(0., 1 - (t - mode[1]) / .18); m.put(s, lit=lit); b = ease(tt, mode[1] - 1.1, mode[1] - .35); bl = mode[1] - .25 < tt < mode[1] + .35
        n = Pose(x=.98, z=-.15, y=.36 + .10 * b, yaw=-1.75, face='happy' if not bl else 'calm', wear=('paper',), head=(0, -.12 * b, 0), lean=-.08 * b, hr=(-.10, .40, .12), hl=(.10, .40, .12)); n.mouth = (.35, 0, 1.) if bl else ((.5 + .4 * np.sin(tt * 9), .2, .3) if t < mode[1] - 1.2 else None)
        if tt > mode[1] + .4: n.face = 'beam'; n.y += .16 * abs(np.sin((tt - mode[1]) * 2.4)); n.hr = (-.30, .95, .1); n.hl = (.30, .95, .1); n.pr = n.pl = 'open'
        W.mina.draw(s, n); q = Pose(x=-1.02, z=-.15, yaw=1.35, face='happy' if tt < mode[1] + .4 else 'beam', wear=('paper',), head=(0, .02 * np.sin(tt * 5), .06 * np.sin(tt * 2.6))); c = .5 + .5 * np.sin(tt * (5.2 if tt < mode[1] else 14)); q.hr = (-.10, 1.02, .36 + .0 * c); q.hl = (.10 + .10 * c, 1.04, .38); q.pr = q.pl = 'flat'; q.dr = (.2, .8, .6); q.dl = (-.2, .8, .6); q.nr = (1, 0, 0); q.nl = (-1, 0, 0); q.mouth = (.4 + .4 * np.sin(tt * 9 + 1), .3, .2) if t < mode[1] - 1.2 else None; W.otis.draw(s, q)
    s.shade = (1 - .45 * dark,) * 3; W.E2.render(s, read=False); return W.E2.out


# ==================================================================== 1 the hall
@shot
def open_(S, t, d, G):
    u = ease(t, .4, d - .6); S.cam(lerp((0, 3.4, 5.6), (.2, 1.75, 7.6), u), lerp((-.9, 9.0, -6), (.15, 3.05, -4), u), 30 + 26 * u); h = W.hall; h.light(S); q = on2(t); w = np.sin(q * 3.1) * .03
    h.put(S, ladder=tr(.42, 0, -3.18) @ rot('y', PI + .25), lamps={7: ('off', 'off')}); W.otis.draw(S, alive('otis', sit(-2.15, .62, .35), G)); W.maud.draw(S, Pose(x=.36, z=-3.42, y=1.20, yaw=PI + .1, wear=('hat', 'pencil'), hr=(-.12 + w, 1.86, .26), hl=(.10, 1.80, .30), pr='hold', pl='hold', head=(0, -.25, w)))


def sit(x, z, yaw=0., y=0., **k): return Pose(x=x, z=z, y=y, yaw=yaw, hip=-.30, sit=True, fr=(-.11, 0, .40), fl=(.11, 0, .40), hr=(-.17, .70, .34), hl=(.17, .70, .34), pr='relax', pl='relax', er=(-.9, .1, -.4), el=(.9, .1, -.4), **k)


@shot
def bench(S, t, d, G):
    a = lambda i: L(i, G - t); S.cam(lerp((-1.02, 1.32, 3.75), (-1.06, 1.30, 3.50), t / d), (-1.18, 1.14, -1.2), 37); h = W.hall; h.light(S, at=(-1, 1, 0), size=16); fill(S, (-1.6, 1.9, 2.9), (.86, .78, .74), 4.2); q = on2(t); p1, p2, p3, r = a('prac1'), a('prac2'), a('prac3'), a('ready'); up = ease(q, r[0] + .35, r[0] + .85); dr = back(t, p2[0] + .55, p2[0] + 1.1) if t > p2[0] + .55 else 0.
    down = r[0] - 1.9; lad = tr(.62, 0, -3.18) @ rot('y', PI + .25) if t < down else None; h.put(S, plantk=dict(droop=(9, dr), sway=1.), ladder=lad, lamps={7: ('off', 'off' if t < p1[1] + .3 else 'none')}); w = np.sin(q * 7) * .035
    if t < down: y = 1.20 * (1 - ease(q, down - 1.4, down - .2)); W.maud.draw(S, Pose(x=.56, z=-3.42, y=y, yaw=PI + .1, wear=('hat', 'pencil'), hr=(-.12 + w, 1.86 if y > 1.1 else 1.3, .26), hl=(.10, 1.80 if y > 1.1 else 1.2, .30), pr='hold', pl='hold', head=(0, -.25 if y > 1.1 else 0, 0)))
    else:
        p, dist, go = path(q, down, (.9, -3.0), 1.25, (4.6, -1.6)); m = Pose(x=p[0], z=p[1], yaw=1.25, wear=('hat', 'pencil')); step(m, dist, .62); r_ = W.maud.draw(S, m); S.put(h.ladder, tr(p[0], .52, p[1] + .30) @ rot('y', 1.25) @ rot('x', -1.45) @ tr(0, -.75, 0))
    o = sit(-2.0, .62, key(q, (0, .45), (p1[0] - .6, .75), (p3[0] - .1, .75), (r[0] + .25, .1)), face=face(q, (0, 'soft'), (p1[0] - .3, 'sheep'), (p2[0] - .2, 'beam'), (p2[1] + .35, 'shock'), (p3[0] - .1, 'sheep'), (r[0] + .15, 'awe'), (r[0] + .6, 'happy')), look=key(q, (0, (.3, .1)), (p1[0] - .6, (.45, .35)), (p2[1] + .3, (.6, .5)), (p3[0], (.3, -.1)), (r[0] + .2, (-.3, .6))))
    sh = ease(q, p2[0] - .1, p2[0] + .15) * (1 - ease(q, p2[1] + .15, p2[1] + .5)); o.hl = lerp((.17, .70, .34), (.55, 1.35, .30), sh); o.hr = lerp((-.17, .70, .34), (-.50, 1.30, .32), sh); o.pl = o.pr = 'open' if sh > .4 else 'relax'; o.nl = o.nr = (0, .2, 1) if sh > .4 else None; o.lean = .06 - .16 * sh; o.head = (.12, -.10 * sh + .10 * (t > p3[0] - .1) * (t < p3[1] + .3), .06)
    if up > 0: o.hip = -.30 * (1 - up); o.z = .62 + .30 * up; o.fr = lerp((-.11, 0, .40), (-.10, 0, 0), up); o.fl = lerp((.11, 0, .40), (.10, 0, 0), up); o.lean = .22 * np.sin(PI * up)
    alive('otis', o, G, ('prac1', 'prac2', 'prac3')); g = ease(q, r[0] + .7, r[0] + 1.05)
    if up < .5: W.otis.draw(S, o); S.put(W.gift, tr(-2.78, .52, .52) @ rot('y', .3))
    else: hold_gift(o, W.otis, S, y=.92 + .1 * g)


@shot
def walk(S, t, d, G):
    p, dist, go = path(on2(t), -.8, (-1.2, 1.2), 1.35, (0, -3.35)); S.cam((.75 - .1 * t, .95, 2.4 - .55 * t), (.15, 1.50, -4.6), 40); h = W.hall; h.light(S, at=(0, 1, -1), size=16); h.put(S, door={7: ease(t, 1.2, 2.0)}, lamps={7: ('off', 'none')}); o = Pose(x=p[0], z=p[1], yaw=toward((-1.2, 1.2), (0, -3.35))); step(o, dist, .95, carry=True); hold_gift(o, W.otis, S); fill(S, (.6, 2.0, 1.2), (.40, .36, .40), 4.)


@shot
def booth(S, t, d, G):
    a = lambda i: L(i, G - t); w, m, l = a('where'), a('moon'), a('lovely'); q = on2(t); S.cam(lerp((.38, 1.62, -1.55), (.22, 1.60, -2.0), ease(t, 0, d)), (0, 1.52, -4.55), 34); h = W.hall; h.light(S, at=(0, 1.5, -3), size=10); glow = sum((.35 + .5 * (lips(i, G) or (0,))[0]) * (x[0] <= t < x[1]) for i, x in (('where', w), ('lovely', l))); shut = 1 - ease(t, l[1] + .1, l[1] + .75)
    h.put(S, door={7: shut}, lamps={7: ('off', 'none')}, flash={7: .10 * glow}, near=False); fill(S, (.5, 1.9, -2.2), (.55, .50, .50), 3.4); o = Pose(x=0, z=-4.50, y=.13, face=face(q, (0, 'soft'), (m[0] - .2, 'calm'), (m[0] + 1.3, 'happy'), (l[1], 'sheep')), look=key(q, (0, (0, .7)), (m[0], (.1, .55)), (l[1] - .2, (0, .2))), head=(.05 * np.sin(q * 1.3), -.12 * (1 - ease(q, l[1] - .3, l[1])), .03 * np.sin(q)))
    alive('otis', o, G, ('moon',)); hold_gift(o, W.otis, S, y=1.0)


@shot
def watch(S, t, d, G):
    """Maud looks up. He is practising again, behind glass."""
    q = on2(t); S.cam(lerp((6.05, 1.70, 3.75), (5.85, 1.68, 3.5), t / d), (1.75, 1.36, -2.2), 32); h = W.hall; h.light(S, at=(3, 1, 0), size=16); h.put(S, door={7: 0.}, lamps={7: ('off', 'none')}, crty=.25); up = ease(q, .7, 1.1)
    W.maud.draw(S, alive('maud', maud_desk(at_counter('maud'), face='dry', look=(0, -.5 + .7 * up), head=(.30 * up, .30 * (1 - up), 0)), G)); s = .5 - .5 * np.cos(q * 3.4); s = sm(s); o = Pose(x=0, z=-4.50, y=.13, yaw=.35, face='beam' if s > .5 else 'sheep', hl=lerp((.24, .85, .25), (.42, 1.30, .28), s), pl='open', nl=(0, .2, 1)); o.mouth = (.7 * s, .3, 0) if s > .4 else None; o.hr = (-.14, .98, .34); W.otis.draw(S, o); S.put(W.gift, tr(0, .13, -4.5) @ rot('y', .35) @ tr(-.12, .92, .40)); paper(S, 'cross', 4.1, 1.42, .30, .205, .05)


@shot
def flash(S, t, d, G):
    a = L('arr1', G - t); f = 1.55; S.cam((.10, 3.42, -2.5), (0, 2.96, -4.5), 24); h = W.hall; h.light(S, at=(0, 2, -4), size=8); on = ease(t, .5, .9); fl = np.exp(-max(t - f, 0) * 3.2) * (t >= f); tink = 2.05 < t < 2.12 or 2.22 < t < 2.26
    h.put(S, door={7: 0}, lamps={7: ('on' if t > .5 and (t < .62 or t > .72) else 'off', 'none')}, flash={7: fl * 1.2}, near=False, name=False); S.bloom = .55; S.fade = min(.96, fl * 1.15); S.fadec = (1, .97, .90)
    if tink: S.air(h.cone, S.facing((.24, 3.00, -4.5), .34), (1., .75, .5), 1.2, 3, (3., t * 9)); S.lamp((.24, 3.05, -4.3), (1.2, .7, .4), 1.)
    S.shake = (0, .006 * fl * np.sin(t * 90)); fill(S, (.4, 3.2, -2.5), (.5, .46, .50), 3.2)


@shot
def burst(S, t, d, G):
    b = L('birthd', G - t); q = on2(t); op = back(t, .05, .30, .8) if t > .05 else 0; S.cam((.55, 1.05, -1.15), (0, 1.42, -4.3), 40); h = W.hall; h.light(S, at=(0, 1, -3), size=10); h.put(S, door={7: op}, lamps={7: ('off', 'none')}, near=False); fill(S, (.8, 1.8, -1.6), (.60, .54, .54), 4.)
    j = ease(q, .18, .52); stop = q > b[0] + .55; u = back(q, .22, .50) if q > .22 else 0; o = Pose(x=0, z=-4.50 + 1.25 * j, y=.13 * (1 - ease(q, .35, .5)) + .22 * np.sin(PI * lin(q, .2, .52)), face=face(q, (0, 'happy'), (.2, 'beam'), (b[0] + .62, 'puzzled'), d=.16), hr=lerp((-.2, .95, .3), (-.66, 1.42, .30), u), hl=lerp((.2, .95, .3), (.62, 1.46, .26), u), pl='open', pr='open', nl=(0, .1, 1), nr=(0, .3, 1), dr=(-.5, .5, .5), fr=(-.12, 0, .16 * u), fl=(.14, 0, -.10 * u), lean=-.10 * u, look=(0, 0) if not stop else key(q, (b[0] + .6, (0, 0)), (b[0] + .9, (.8, 0)), (b[0] + 1.3, (.8, 0)), (b[0] + 1.6, (-.8, 0))))
    alive('otis', o, G, ('birthd',), nod=.3); r = W.otis.draw(S, o); S.put(W.gift, tr(*(r['M'] @ [*(o.hr + [0, .10, .06]), 1])[:3]) @ rot('z', .1))


@shot
def same(S, t, d, G):
    a = L('isnt', G - t); n = L('nosir', G - t); q = on2(t); S.cam(lerp((-.40, 1.72, -5.72), (-.34, 1.70, -5.5), t / d), (.80, 1.22, 1.), 44); h = W.hall; h.light(S, at=(2, 1, 0), size=20); h.put(S, plantk=dict(droop=(9, 1.)), booths=False, crty=-.1); dn = ease(q, 1.0, 1.9)
    o = Pose(x=.05, z=-3.2, yaw=key(q, (0, .15), (1.5, .15), (2.0, .75)), hr=lerp((-.62, 1.38, .30), (-.24, 1.02, .30), dn), hl=lerp((.60, 1.42, .26), (.30, .80, .12), dn), pr='flat', pl='relax' if dn > .7 else 'open', nr=(.3, .8, .2), face='puzzled', dr=(-.2, .1, 1)); alive('otis', o, G, ('isnt',)); r = W.otis.draw(S, o); S.put(W.gift, tr(*(r['M'] @ [*(np.array(o.hr) + [.03, .03, .12]), 1])[:3]) @ rot('y', o.yaw)); W.maud.draw(S, alive('maud', maud_desk(at_counter('maud'), face='dry', look=(0, -.55), head=(0, .24, 0)), G, ('nosir',), nod=.4)); paper(S, 'cross', 4.1, 1.42, .30, .205, .05)


@shot
def window(S, t, d, G):
    q = on2(t); u = ease(t, .4, 1.8); S.cam((.8, .95, .9), lerp((.05, 1.70, -3.2), (-.10, 2.65, -4.6), u), 42); h = W.hall; h.light(S, at=(0, 1, -2), size=12); h.put(S, moon=((-9.5, 53, -90), 11.5), lamps={7: ('off', 'none')}, door={7: 1}, near=False); tn = ease(q, .2, .8); o = Pose(x=.05, z=-2.7, yaw=.6 + (PI - .75) * tn, head=(0, -.42 * tn, 0), face='puzzled', hr=(-.24, .98, .30), pr='flat', dr=(-.2, .1, 1), nr=(.3, .8, .2)); alive('otis', o, G); r = W.otis.draw(S, o); S.put(W.gift, r['M'] @ tr(-.12, .93, .40)); fill(S, (1.0, 2.2, .2), (.34, .32, .38), 4.)


def two(S, t, d, k=0.):
    """The counter from the side: Maud left, Otis right, the hall behind them."""
    S.cam((7.35 - k, 1.62, .55), (3.6, 1.28, 1.05), 33)
    h = W.hall; h.light(S, at=(4, 1, 1), size=13); fill(S, (6.3, 2.0, .2), (.40, .37, .42), 4.5)


@shot
def counter(S, t, d, G):
    s, y = L('said', G - t), L('youhave', G - t); q = on2(t); two(S, t, d, .25 * t / d); p, dist, go = path(q, -.6, (2.0, -.9), 1.5, (3.95, .20)); o = Pose(x=p[0], z=p[1], yaw=key(q, (.6, 1.05), (1.1, 0.)), face=face(q, (0, 'puzzled'), (y[0] + 1.1, 'shock')), look=(0, -.1))
    if go: step(o, dist, .9, carry=True)
    tw = ease(t, y[0] + .55, y[0] + 1.25); W.hall.put(S, crty=2.75 * tw, crt=party(-1, G) if tw > .3 else None); alive('otis', o, G, ('said',)); hold_gift(o, W.otis, S, y=1.27 if not go else 1.05, z=.30)
    m = maud_desk(at_counter('maud'), face=face(q, (0, 'dry'), (y[0] - .2, 'dryup')), look=(0, -.4) if q < s[1] else (0, .1), head=(0, .2 * (1 - ease(q, s[1], s[1] + .3)), 0)); r_ = ease(q, y[0] + .25, y[0] + .55) * (1 - ease(q, y[0] + 1.3, y[0] + 1.6)); m.hl = lerp(m.hl, (.78, 1.55, .62), r_); m.pl = 'flat'; alive('maud', m, G, ('youhave',)); W.maud.draw(S, m); paper(S, 'cross', 4.1, 1.42, .30, .205, .05)


def crt_view(S, t, tex, zoom=0., shift=(0, 0)):
    """Close on the monitor, which fills the picture."""
    X = tr(3.05, 1.52, 1.20) @ rot('y', PI); h = W.hall; h.light(S, at=(3, 1, 1), size=8); S.cam((3.05 + shift[0], 1.55, 1.20 - 1.02 + .12 * zoom), (3.05, 1.53, 1.2), 31); h.put(S, crty=PI, crt=tex, only=[], desk=False, chair=False); S.crt = .8


@shot
def crt1(S, t, d, G): crt_view(S, t, party(t - .25, G), t / d)


@shot
def me(S, t, d, G):
    a, b, c = L('thatsme', G - t), L('yessir', G - t), L('whoami', G - t); q = on2(t); h = W.hall
    if b[0] - .25 < t < b[1] + .45:
        S.cam((4.85, 1.62, -.75), (4.02, 1.40, 1.95), 27); h.light(S, at=(4, 1, 1.5), size=10); fill(S, (4.6, 1.9, .3), (.42, .38, .38), 3.); h.put(S, crty=2.75); m = maud_desk(at_counter('maud'), face='dry', look=(0, .15)); alive('maud', m, G, ('yessir',)); W.maud.draw(S, m); W.otis.draw(S, Pose(x=3.95, z=.20, face='shock')); return
    S.cam(lerp((3.10, 1.50, 1.62), (3.14, 1.50, 1.50), t / d), (3.92, 1.50, .20), 30); h.light(S, at=(4, 1.4, .3), size=8, moon=.55, warm=.6); S.lamp((3.10, 1.5, 1.05), np.array([.80, .55, .85]) * (1 + .10 * np.sin(q * 7) + .06 * np.sin(q * 17)), 2.6); h.put(S, crty=2.75, mon=False); o = Pose(x=3.95, z=.20, yaw=-.35, face=face(q, (0, 'awe'), (c[0] - .5, 'afraid')), look=key(q, (0, (-.15, .0)), (a[1] + .2, (-.15, 0)), (c[0] - .5, (.55, .05))), head=(0, .04, 0), lean=.05); alive('otis', o, G, ('thatsme', 'whoami')); W.otis.draw(S, o); gifton(S)


@shot
def book(S, t, d, G):
    a = L('receipt', G - t); q = on2(t); S.cam(lerp((4.55, 1.58, .10), (4.40, 1.52, .50), ease(t, 1, a[0])), (4.10, 1.36, 1.95), 32); h = W.hall; h.light(S, at=(4, 1, 1.5), size=10); fill(S, (4.7, 1.9, .3), (.42, .38, .38), 3.); h.put(S, crty=2.75, desk=False); op = ease(q, .35, .8); S.put(h.lamp, COUNTER @ tr(-1.46, 1.09, .30) @ rot('y', .4))
    B = tr(4.10, 1.13, 1.16); P_ = '#fff3df'
    if op < .02: S.put(h.book, B @ rot('y', PI))
    else:
        for s in (-1, 1): S.put(W.bookhalf[s], B @ rot('z', -s * .06 * op)); 
    ln = lin(q, 1.3, a[0] - .45); row = np.floor(ln * 9) / 9; f = np.array([.05 + .11 * ((ln * 9) % 1), 1.42 - 0 * row, .72 + .16 * row]); m = maud_desk(at_counter('maud'), face=face(q, (0, 'dry'), (a[0] - .5, 'dryup')), look=key(q, (0, (0, -.6)), (a[0] - .25, (0, -.6)), (a[0] - .02, (0, .2))), head=(0, key(q, (0, .30), (a[0] - .25, .30), (a[0], .04)), 0)); m.hr = f if q > 1.2 else lerp((-.1, 1.5, .55), f, ease(q, .8, 1.2)); m.pr = 'point'; m.dr = (.15, -.55, 1); m.nr = (0, -1, -.3); alive('maud', m, G, ('receipt',), nod=.4); W.maud.draw(S, m)


# ==================================================================== 3 the form
@shot
def gone(S, t, d, G):
    q = on2(t); S.cam((4.42, 1.52, .42), (4.06, 1.40, 1.98), 27); h = W.hall; h.light(S, at=(4, 1, 1.5), size=10); fill(S, (4.7, 1.9, .3), (.42, .38, .38), 3.); h.put(S, crty=2.75, plantk={}); m = maud_desk(at_counter('maud'), face='dry', look=(0, .12)); alive('maud', m, G, ('gone',), nod=.5); W.maud.draw(S, m)


def face_otis(S, t, d, G, cam=((4.62, 1.56, 1.55), (3.92, 1.50, .20)), fov=27, k=.12):
    S.cam(lerp(cam[0], np.array(cam[0]) + (np.array(cam[1]) - cam[0]) * k, t / d), cam[1], fov); h = W.hall; h.light(S, at=(4, 1.4, .3), size=9); fill(S, (4.7, 1.8, 1.7), (.36, .36, .42), 3.2)


@shot
def tidies(S, t, d, G):
    a = L('tidies', G - t); q = on2(t); face_otis(S, t, d, G); W.hall.put(S, crty=2.75); o = Pose(x=3.95, z=.20, yaw=.20, face=face(q, (0, 'puzzled'), (a[0] - .1, 'awe'), (a[1] + .1, 'afraid')), look=key(q, (0, (.1, .05)), (a[1] + .1, (.1, .05)), (a[1] + .35, (0, -.5)))); alive('otis', o, G, ('tidies',)); W.otis.draw(S, o); gifton(S)


@shot
def terms(S, t, d, G):
    a = L('terms', G - t); q = on2(t); S.cam((4.78, 1.62, -.62), (4.30, 1.30, 1.95), 30); h = W.hall; h.light(S, at=(4, 1, 1.5), size=10); fill(S, (4.8, 1.9, .3), (.42, .38, .38), 3.); h.put(S, crty=2.75); pat = ease(q, a[0] + .2, a[0] + .5); tap = .05 * abs(np.sin(q * 6)) * (a[0] + .5 < q < a[1] - 1.); m = maud_desk(at_counter('maud'), face=face(q, (0, 'dry'), (a[1] - 1.3, 'dryup')), look=(.1, .1)); m.hr = lerp(m.hr, (-.62, 1.46 + tap, .62), pat); m.pr = 'flat'; alive('maud', m, G, ('terms',)); W.maud.draw(S, m); W.otis.draw(S, Pose(x=3.88, z=.16, face='afraid', yaw=.05))


@shot
def sign_(S, t, d, G):
    a = L('sign', G - t); q = on2(t); u = ease(q, .35, .95); v = ease(q, 1.0, 1.35); S.cam(lerp((4.08, 1.98, .24), (4.06, 1.92, .30), t / d), (4.03, 1.12, .98), 34); h = W.hall; h.light(S, at=(4, 1, 1), size=6); fill(S, (4.4, 2.0, .3), (.40, .36, .36), 2.4); h.put(S, crty=2.75, desk=False); z = 1.62 - .68 * u; paper(S, 'form', 4.05, z, a=PI + .04)
    m = maud_desk(at_counter('maud'), face='dry'); back_ = ease(q, 1.7, 2.1); m.hr = lerp((-.02, 1.27, (1.98 - z) / .9 + .16), (-.17, 1.27, .33), back_); m.hl = (.17, 1.27, .33); m.pr = 'flat'; W.maud.draw(S, m); S.put(W.pen_, tr(*lerp((4.34, 1.15, 1.45), (4.27, 1.148, .92), v)) @ rot('y', .5 + 5 * v) @ rot('x', PI / 2)); W.otis.draw(S, Pose(x=3.95, z=.12, face='afraid', hide=('head',), hr=(-.30, 1.15, .50), hl=(.32, 1.15, .50), pr='flat', pl='flat', nr=(0, -1, 0), nl=(0, -1, 0), dr=(.3, 0, 1), dl=(-.3, 0, 1)))


@shot
def again(S, t, d, G):
    a = {k: L(k, G - t) for k in ('again', 'icould', 'home', 'tooth')}; q = on2(t); c1, c2 = a['tooth'][0] - .20, cues('tooth')[1][0] - (G - t) - .10
    if t < c1: two(S, t, d, .5 * ease(t, a['home'][0], d)); W.hall.put(S, crty=2.75, crt=party(9., G))
    elif t < c2: S.cam((4.70, 1.54, .28), (4.02, 1.38, 1.98), 29); W.hall.light(S, at=(4, 1, 1.5), size=10); fill(S, (4.7, 1.9, .3), (.42, .38, .38), 3.); W.hall.put(S, crty=2.75)
    else: face_otis(S, t - c2, d - c2, G); W.hall.put(S, crty=2.75)
    two_ = ease(q, a['icould'][1] - 1.5, a['icould'][1] - 1.1); paper(S, 'form', 4.05, .94, a=PI + .04)
    if two_ > 0: paper(S, 'form', 4.06, .96 + .55 * (1 - two_), a=PI - .05, y=1.142)
    ac, sl = a['again'], ease(q, a['tooth'][0] + .4, a['tooth'][1]); o = lean_hands(at_counter('otis'), .30, 1.17, .42); o.face = face(q, (0, 'afraid'), (.2, 'awe'), (a['icould'][1] - 1.0, 'puzzled'), (a['home'][0] - .3, 'stern'), (a['tooth'][0] + .9, 'sad')); o.look = (0, 0) if q < a['tooth'][1] else (0, -.4); o.lean = .10 * ease(q, ac[0] - .2, ac[0]) - .02 * sl; o.squash = 1 - .035 * sl; o.head = (0, .14 * sl, 0); pt = ease(q, ac[0], ac[0] + .2) * (1 - ease(q, ac[1] + .4, ac[1] + .8)); o.hl = lerp(o.hl, (.28, 1.32, .10), pt); o.pl = 'point' if pt > .5 else 'flat'; o.dl = lerp((-.35, -.05, 1), (.25, .5, -1), pt); alive('otis', o, G, ('again', 'home')); W.otis.draw(S, o); gifton(S, 3.40, .92, .3)
    th = a['tooth'][0]; n = int(np.clip(1 + (q - th) / 1.15, 1, 3)) if q > th else 1; m = maud_desk(at_counter('maud'), face=face(q, (0, 'dry'), (a['icould'][1] - 1.4, 'dryup'), (a['home'][0], 'dry'), (th, 'dryup')), look=(0, .05)); cnt = ease(q, th - .3, th) * (1 - ease(q, a['tooth'][1] - 1.1, a['tooth'][1] - .7)); m.hr = lerp(m.hr if two_ in (0., 1.) else (-.02, 1.27, .95), (-.40, 1.40 + .02 * n, .30), cnt); m.pr = ('point', 'point', 'two', 'three')[n] if cnt > .5 else 'relax'; m.dr = (-.12, 1, .10) if cnt > .5 else m.dr; m.nr = (.25, 0, 1) if cnt > .5 else m.nr; alive('maud', m, G, ('icould', 'tooth')); W.maud.draw(S, m)


@shot
def crt2(S, t, d, G): crt_view(S, t, party(t, G, mode=('cake', d + 2.9)), .5 + .5 * t / d)


@shot
def blow(S, t, d, G):
    """She blows, up there. He blows too."""
    q = on2(t); f = 2.9
    if t < 1.55 or t > f + .1 and t < f + .95: crt_view(S, t, party(t, G, mode=('cake', f)), 1.); return
    face_otis(S, t, d, G, ((3.12, 1.50, 1.60), (3.93, 1.52, .20)), 24, .10); out = 1 - ease(t, f, f + .25); W.hall.put(S, crty=2.75, mon=False); W.hall_dim = 1; S.lamp((3.15, 1.5, 1.05), np.array([.88, .66, .68]) * (.35 + .75 * out) * (1 + .12 * np.sin(q * 11)), 2.4); b = ease(q, 1.9, 2.4); w = f - .35 < q < f + .3; o = Pose(x=3.95, z=.20, yaw=-.42, face='tender', look=(-.1, 0), head=(0, -.10 * b + .12 * w, 0)); o.mouth = (.30, 0, 1.) if w else ((.12, 0, .8) if 1.9 < q < f else None); alive('otis', o, G); W.otis.draw(S, o); gifton(S)


@shot
def wish(S, t, d, G):
    a, b = L('wish', G - t), L('nosound', G - t); q = on2(t)
    if b[0] - .3 < t: S.cam((4.42, 1.50, .55), (4.06, 1.40, 1.98), 25); h = W.hall; h.light(S, at=(4, 1, 1.5), size=10); fill(S, (4.7, 1.9, .3), (.42, .38, .38), 3.); h.put(S, crty=2.75); m = maud_desk(at_counter('maud'), face=face(q, (0, 'dryup'), (b[1] + .1, 'soft')), look=key(q, (0, (0, .1)), (b[1] + .2, (0, .1)), (b[1] + .45, (.1, -.5)))); alive('maud', m, G, ('nosound',), nod=.6); W.maud.draw(S, m); return
    face_otis(S, t, d, G, ((3.12, 1.50, 1.60), (3.93, 1.52, .20)), 24, .06); W.hall.put(S, crty=2.75, mon=False); S.lamp((3.15, 1.5, 1.05), np.array([.88, .66, .68]) * .4, 2.4); o = Pose(x=3.95, z=.20, yaw=-.42 + .25 * ease(q, a[1], a[1] + .4), face='tender', look=key(q, (0, (-.1, 0)), (a[1], (-.1, 0)), (a[1] + .3, (.4, .05)))); alive('otis', o, G, ('wish',)); W.otis.draw(S, o); gifton(S)


@shot
def read(S, t, d, G):
    """He reads it. All of it. The Moon has time to cross the window."""
    n = min(int(t / d * 3), 2); u = (t / d * 3) % 1; q = on2(t); S.cam((.35, 1.55, 6.9), (.45, 2.85, -4), 50); h = W.hall; h.light(S, at=(0, 1, 0), size=20, key=((.40, -.62, .70), (.05, -.62, .74), (-.38, -.62, .70))[n]); h.put(S, crty=2.75, moon=(((-24, 47, -90), 7.5), ((-3, 57, -90), 7.5), ((19, 47, -90), 7.5))[n]); fill(S, (-1.6, 1.9, 3.0), (.72, .66, .66), 4.6)
    o = (sit(-2.0, .62, .15), Pose(x=-.30, z=.75, yaw=-.85), sit(-2.6, .62, -.10))[n]; o.face = ('stern', 'puzzled', 'awe')[n]; o.look = (0, -.6); o.head = ((0, .24, 0), (0, .20, .08), (0, .30, -.10))[n]; y = (.84, 1.10, .80)[n]; o.hr = (-.15, y - .13, .40); o.hl = (.15, y - .13, .40); o.pr = o.pl = 'hold'; o.nr = o.nl = (0, .6, 1); o.dr = (.3, .7, .5); o.dl = (-.3, .7, .5); alive('otis', o, G + n * 9); r = W.otis.draw(S, o); Z = r['M'] @ tr(0, y, .46) @ rot('x', -.45); S.put(W.q, Z @ sc(.30, .436, 1), tint='#fffaf0'); S.put(W.q, Z @ tr(0, 0, -.004) @ rot('y', PI) @ sc(.30, .436, 1), tex=W.sheet['form'])
    if n != 1: S.put(W.gift, tr((-2.78, 0, -1.72)[n], .52, .52) @ rot('y', .3))
    else: S.put(W.gift, tr(-2.3, .52, .52) @ rot('y', .3))
    m = maud_desk(at_counter('maud'), face='dry', look=(0, -.55), head=((0, .24, 0), (0, .24, 0), (.75, 0, 0))[n]); alive('maud', m, G + n * 5); W.maud.draw(S, m); e = .16; S.fade = .9 * max(0, 1 - u / e if n else 0, 1 - (1 - u) / e if n < 2 else 0); S.fadec = (.02, .03, .08)


@shot
def nosign(S, t, d, G):
    a, b = L('sign2', G - t), L('once', G - t); q = on2(t); two(S, t, d, .7); W.hall.put(S, crty=2.75); dn = ease(q, .1, .55); paper(S, 'form', 4.05, .94, a=PI + .04) if dn > .9 else None; o = lean_hands(at_counter('otis'), .22, 1.17, .42); o.hr = lerp((-.15, 1.35, .36), o.hr, dn); o.hl = lerp((.15, 1.35, .36), o.hl, dn); o.face = face(q, (0, 'stern'), (a[0] - .2, 'puzzled'), (b[1], 'calm')); o.look = key(q, (0, (0, -.5)), (a[0] - .3, (0, -.5)), (a[0], (0, .05))); alive('otis', o, G, ('sign2',)); r = W.otis.draw(S, o); gifton(S, 3.40, .92, .3)
    if dn <= .9: S.put(W.q, r['M'] @ tr(0, lerp(1.45, 1.16, dn), .52) @ rot('x', -.5 - 1.0 * dn) @ sc(.30, .436, 1), tint='#fffaf0')
    m = maud_desk(at_counter('maud'), face=face(q, (0, 'dryup'), (b[1] + .1, 'soft')), look=(0, .05)); alive('maud', m, G, ('once',)); tk = ease(q, b[1] + .35, b[1] + .8); m.hr = lerp(m.hr, (-.02, 1.28, .95), tk); W.maud.draw(S, m)


# ==================================================================== 4 the staff
@shot
def flip(S, t, d, G):
    """Out from behind the counter, for the first time: a uniform jacket, a beach skirt, and flip-flops."""
    q = on2(t); v = .95; p, dist, go = path(q, .15, (4.35, 1.98), v, (6.95, 1.55)); y = ease(t, 2.6, 3.9); S.cam(lerp((6.6, .22, -.95), (6.75, 1.15, -1.75), y), lerp((6.05, .24, 1.7), (6.55, .92, 1.6), y), lerp(30, 36, y)); h = W.hall; h.light(S, at=(6, .6, 1), size=9); fill(S, (6.8, 1.6, -.7), (.62, .57, .56), 4.5); h.put(S, crty=2.75); m = Pose(x=p[0], z=p[1], yaw=1.42 + .5 * ease(q, 3.4, 3.8) * 0, wear=('hat', 'pencil'), face='dry'); step(m, dist, .60, lift=.13); m.head = (.15, 0, 0); alive('maud', m, G); W.maud.draw(S, m)


@shot
def lean(S, t, d, G):
    a = L('seaside', G - t); q = on2(t); S.cam(lerp((6.55, 1.45, 3.55), (6.45, 1.42, 3.35), t / d), (4.95, 1.18, .55), 36); h = W.hall; h.light(S, at=(5, 1, 1), size=11); fill(S, (6.3, 1.9, 2.8), (.55, .50, .50), 4.5); h.put(S, crty=2.75); u = back(q, .1, .5) if q > .1 else 0; o = Pose(x=4.55, z=.42, yaw=.95, lean=.42 * u, face=face(q, (0, 'puzzled'), (.45, 'awe'), (a[1], 'soft')), look=key(q, (0, (.3, -.6)), (a[0] + .3, (.3, -.6)), (a[0] + .6, (.3, .2))), head=(.1, .1 - .2 * u, 0), hl=(.30, 1.14, .52), hr=(-.10, 1.14, .55), pl='flat', pr='flat', nl=(0, -1, 0), nr=(0, -1, 0)); alive('otis', o, G); W.otis.draw(S, o)
    m = Pose(x=6.62, z=1.52, yaw=2.65, wear=('hat', 'pencil'), face=face(q, (0, 'dry'), (a[0] + .1, 'soft')), look=key(q, (0, (-.3, 0)), (a[0] - .1, (-.3, 0)), (a[0] + .2, (.5, .25))), hr=(-.2, .78, .16), hl=(.2, .78, .16), er=(-1, 0, -.6), el=(1, 0, -.6)); alive('maud', m, G, ('seaside',)); W.maud.draw(S, m)


def walkers(S, G, m, o, ls=(), lo=()): alive('maud', m, G, ls); alive('otis', o, G, lo); return W.maud.draw(S, m), W.otis.draw(S, o)
CB = (STAFF[0] - 1.75, 1.6, 7.9)


@shot
def card_(S, t, d, G):
    a = L('thirty', G - t); q = on2(t); S.cam(lerp((6.75, 1.52, 4.55), (6.75, 1.52, 4.75), t / d), (6.80, 1.42, 7.75), 34); h = W.hall; h.light(S, at=(6.8, 1, 6.6), size=9, key=(.12, -.62, .74)); fill(S, (5.6, 2.1, 5.5), (.55, .50, .50), 4.); h.put(S, booths=False, near=False); p, dist, go = path(q, -1.2, (8.1, 5.6), 1.0, (7.72, 6.95)); m = Pose(x=p[0], z=p[1], yaw=key(q, (.2, -.6), (.7, -.95)), wear=('hat', 'pencil'), face=face(q, (0, 'dry'), (a[0] + 1.4, 'soft')), look=(.0, .25), hr=(-.2, .8, .2), hl=(.2, .8, .2)); o = Pose(x=5.88, z=6.85, yaw=key(q, (a[0], .75), (a[0] + .4, 1.15), (a[1], 1.15), (a[1] + .4, .75)), face=face(q, (0, 'calm'), (a[1] - .8, 'awe')), look=(.15, .10), hr=(-.17, .92, .32), hl=(.17, .92, .32)); (step(m, dist, .6) if go else None); walkers(S, G, m, o, ('thirty',)); S.put(W.gift, tr(o.x, 0, o.z) @ rot('y', o.yaw) @ tr(0, .82, .40))


@shot
def back_(S, t, d, G):
    """The postcard, and what is on the back of it."""
    a = L('polite', G - t); u = ease(on2(t), 1.1, 1.65); S.cam((0, 0, 1.18 - .05 * t / d), (0, 0, 0), 34); S.fogc = tuple(rgb('#3a2a35')); S.put(quad(6, 4, '#c98f58', k=MATTE), tr(0, 0, -.35)); S.sun((-.3, -.7, -.7), (.62, .60, .54), at=(0, 0, 0), size=2.4, depth=6); S.sky = (.60, .55, .62); S.ground = (.45, .38, .46); S.near = 1.; S.hatch = .4; w = .60; f = u * PI; X = tr(0, .02 + .03 * np.sin(f), .10 * np.sin(f)) @ rot('z', .03 * np.sin(t)) @ rot('y', f); c = W.q; S.put(c, X @ tr(0, 0, .001) @ sc(w, w / 1.5, 1), tex=W.sheet['pc']); S.put(c, X @ tr(0, 0, -.001) @ rot('y', PI) @ sc(w, w / 1.5, 1), tex=W.sheet['pcb']); r = X @ tr(-.285 if u < .5 else -.285, -.13, 0)
    for s, nm in ((-1, 'l'), (1, 'r')): S.put(W.otis.hands['hold'], tr(s * (.36 - .10 * abs(np.cos(f)) * 0), -.23, .015) @ rot('z', s * .75) @ sc(-s * 1.15, 1.15, 1.15) @ rot('y', PI)); S.put(W.cuffm, tr(s * .368, -.238, .004) @ rot('z', s * .75))


@shot
def door(S, t, d, G):
    q = on2(t); op = ease(t, 1.5, 2.5) * 1.75; S.cam((6.55, 1.50, 3.9), (8.35, 1.30, 7.8), 34); h = W.hall; h.light(S, at=(8, 1, 6.6), size=9, key=(.12, -.62, .74)); fill(S, (7.2, 2.1, 5.2), (.50, .46, .48), 4.); h.put(S, booths=False, near=False, staff=op); g = op / 1.75; S.put(W.q, tr(8.6, 1.19, 7.805) @ rot('y', PI) @ sc(1.3, 2.4, 1), tint='#ffcf87', glow=.6 * g + .01); S.lamp((8.6, 1.4, 7.4), np.array([1.4, .95, .5]) * g, 3.6); S.air(W.hall.cone, tr(8.6, .012, 6.6) @ rot('x', -PI / 2) @ sc(1.3, 2.6, 1), (1., .75, .42), .55 * g, 5)
    p, dist, go = path(q, -.3, (7.4, 6.4), .95, (8.72, 7.15)); r = ease(q, .95, 1.4) * (1 - ease(q, 2.4, 2.8)); m = Pose(x=p[0], z=p[1], yaw=key(q, (.3, .9), (1.0, .15)), wear=('hat', 'pencil'), face='dry'); (step(m, dist, .6) if go else None); m.hl = lerp((.29, .78, .06), (.30, 1.22, .50), r) if not go else m.hl; m.pl = 'flat'; m.head = (0, 0, 0) if q < 2.6 else (-.5 * ease(q, 2.6, 2.9), 0, 0); o = Pose(x=7.35, z=6.3, yaw=.55, face=face(q, (0, 'calm'), (1.9, 'awe')), look=(.2, 0)); walkers(S, G, m, o); S.put(W.gift, tr(o.x, 0, o.z) @ rot('y', o.yaw) @ tr(0, .84, .42))


HOME = dict(bride=(-2.35, -.55, .45), skier=(.35, -1.75, -.15), diver=(-3.35, -1.45, .45), bass=(3.15, -1.85, -.35), trumpet=(2.55, -.55, -.75), lobster=(-.95, -.95, .12))
WEAR = dict(bride=('veil', 'over'), skier=('cap', 'goggles', 'over'), diver=('mask', 'over'), bass=('over',), trumpet=('over',), lobster=('over',), magician=('tophat', 'over'), sauna=('towel', 'over'), groom=('over',))


def crew(S, G, at=None, head=0., eyes=0., only=None, faces={}, say=(), ls=(), skip=(), extra={}):
    """The staff in their room. at: where they look, as (x, z); head: how far they have turned to it."""
    for i, (n, (x, z, yw)) in enumerate(HOME.items()):
        if (only and n not in only) or n in skip: continue
        e_ = extra.get(n, {}); x, z, yw = e_.get('x', x), e_.get('z', z), e_.get('yaw', yw)
        p = W.lob if n == 'lobster' else W.x[n]; q = Pose(x=x, z=z, yaw=yw, face=faces.get(n, 'dry' if n in ('lobster', 'diver') else 'calm'), wear=WEAR[n], hr=(-.25, .80, .12), hl=(.25, .80, .12))
        if at is not None: w = toward((x, z), at) - yw; w = (w + PI) % (2 * PI) - PI; q.head = (np.clip(w * .75, -.95, .95) * head, 0, 0); q.look = (float(np.clip(w * .8, -.7, .7)) * max(head, eyes), 0)
        if n == 'bass': q.hl = (.30, 1.42, .28); q.pl = 'fist'; q.hr = (-.05, .95, .42); S.put(W.bass, tr(x + .22 * np.cos(yw) + .36 * np.sin(yw), 0, z + .36 * np.cos(yw)) @ rot('y', yw) @ rot('x', -.06))
        if n == 'trumpet': q.hr = (-.10, 1.02, .30); q.hl = (.10, .98, .30); q.pr = q.pl = 'hold'
        if n == 'skier': q.hl = (.33, 1.05, .24); q.pl = 'fist'; S.put(W.skis, tr(x, 0, z) @ rot('y', yw) @ tr(.36, 0, .26))
        if n == 'diver': q.hr = (-.12, 1.02, .34); q.pr = 'hold'
        if n == 'lobster': q.sit = False; q.hr = (-.20, .86, .42); q.hl = (.20, .86, .42)
        for k, v in extra.get(n, {}).items(): setattr(q, k, v)
        alive(n, q, G, say if n in ('skier', 'diver', 'bride') else ls if n == 'lobster' else ()); r = p.draw(S, q)
        if n == 'trumpet' and 'play' not in q.__dict__: S.put(W.trumpet, r['hr'] @ tr(0, .06, .03) @ rot('x', 1.1))
        if n == 'diver': S.put(W.mug['#39b6b0'], tr(*(r['hr'] @ [0, .05, .035, 1])[:3]) @ tr(0, -.04, 0))


@shot
def staff_(S, t, d, G):
    a, b = L('evening', G - t), L('getstaff', G - t); q = on2(t); S.cam(lerp((.10, 1.66, 5.0), (.05, 1.60, 4.45), ease(t, 0, d)), (.28, 1.13, -1), 46); R = W.staff; R.light(S); R.put(S, swing=.02); h = ease(q, .35, .75) - .0
    crew(S, G, at=(1.7, 2.6), head=h, say=('evening',), faces=dict(bride='soft')); o = Pose(x=1.42, z=1.75, yaw=PI + .35, face='shock'); m = Pose(x=2.18, z=1.55, yaw=PI + .75, wear=('hat', 'pencil'), face='dry', head=(-.5 * ease(q, b[0] - .3, b[0]), 0, 0)); alive('maud', m, G, ('getstaff',)); W.maud.draw(S, m); alive('otis', o, G); W.otis.draw(S, o)


@shot
def lob(S, t, d, G):
    a = L('fancy', G - t); q = on2(t); S.cam(lerp((-.70, 1.55, 1.75), (-.80, 1.58, 1.15), ease(t, 0, d - .5)), (-.95, 1.52, -.95), 32); R = W.staff; R.light(S); R.put(S, swing=.02); fill(S, (-.2, 1.8, 1.2), (.34, .32, .36), 3.)
    crew(S, G, ls=('fancy',), only=('lobster', 'bride', 'diver', 'skier'), at=(1.5, 1.7), head=0., extra=dict(lobster=dict(look=key(q, (0, (.45, 0)), (a[0] - .5, (.45, 0)), (a[0] - .2, (.1, -.2)), (a[1] - .9, (.1, -.2)), (a[1] - .6, (.4, .05))), head=(.16, .04 * np.sin(q * .9), .04), face=face(q, (0, 'dry'), (a[1], 'sad')), wag=np.sin(q * 1.1)))); S.put(W.mug['#f0ae35'], tr(-.62, .79, -.05))


@shot
def lamps(S, t, d, G):
    a = L('lamps', G - t); q = on2(t); R = W.staff; R.light(S); R.put(S, swing=.02); turn = ease(q, a[1] + .75, a[1] + 1.15)
    if t < a[1] + .55: S.cam((-.10, 1.62, .35), (1.42, 1.48, 1.72), 32); fill(S, (.4, 1.9, .2), (.55, .50, .50), 3.); S.put(quad(9, 3.4, '#e6bd88'), tr(0, 1.7, 3.45) @ rot('y', PI)); o = Pose(x=1.45, z=1.75, yaw=PI + .75, face=face(q, (0, 'awe'), (a[0] - .2, 'puzzled')), look=key(q, (0, (-.5, 0)), (.6, (.5, .1)), (a[0], (0, 0)))); alive('otis', o, G, ('lamps',)); W.otis.draw(S, o); m = Pose(x=2.4, z=2.0, yaw=PI + .9, wear=('hat', 'pencil'), face='dry', look=(.2, 0)); alive('maud', m, G); W.maud.draw(S, m); return
    S.cam((.05, 1.60, 4.45), (.28, 1.13, -1), 46); crew(S, G, at=(2.18, 1.55), head=turn, eyes=1., faces=dict(bride='calm')); W.otis.draw(S, alive('otis', Pose(x=1.42, z=1.75, yaw=PI + .35, face='puzzled', head=(-.7 * turn, 0, 0)), G)); W.maud.draw(S, alive('maud', Pose(x=2.18, z=1.55, yaw=PI + .75, wear=('hat', 'pencil'), face='dry'), G))


@shot
def million(S, t, d, G):
    a = L('million', G - t); q = on2(t); S.cam(lerp((-.30, 1.50, .55), (.15, 1.48, .10), ease(t, 0, d)), (1.62, 1.18, -2.1), 36); R = W.staff; R.light(S); pull = ease(t, a[0] - .75, a[0] - .1); R.put(S, swing=.02, pull=pull, warm=.5); fill(S, (.6, 1.8, -.3), (.42, .40, .42), 3.); p, dist, go = path(q, -.4, (2.6, -.6), 1.1, (2.02, -1.75)); m = Pose(x=p[0], z=p[1], yaw=key(q, (.8, PI + .55), (1.2, PI + .75), (a[0] + .1, PI + .75), (a[0] + .6, -.95)), wear=('hat', 'pencil'), face=face(q, (0, 'dry'), (a[0] + 1.0, 'soft'), (a[1] - 1.2, 'tender')), look=(.05, .05)); step(m, dist, .6) if go else None
    r = ease(q, .95, 1.25) * (1 - ease(q, a[0] + .1, a[0] + .5)); m.hr = lerp((-.25, .78, .10), (.05, .84, .52), r); alive('maud', m, G, ('million',)); W.maud.draw(S, m)


@shot
def drawer(S, t, d, G):
    u = ease(t, .1, d); S.cam(lerp((1.98, 1.32, -1.72), (1.78, 1.24, -1.80), u), lerp((1.62, .84, -2.32), (1.63, .84, -2.26), u), 32); R = W.staff; R.light(S); q = on2(t); tk = ease(q, 2.35, 2.8); R.put(S, pull=1., warm=1., take=tk > .1); fill(S, (1.7, 1.7, -1.6), (.45, .42, .42), 1.8)
    if t > 1.6: v = ease(q, 1.6, 2.2); z = lerp((1.36, 1.22, -1.92), (1.60, .885, -2.24), v) if tk <= 0 else lerp((1.60, .885, -2.24), (1.34, 1.25, -1.88), tk); X = tr(*z) @ rot('y', .7) @ rot('x', 2.35); S.put(W.otis.hands['hold'], X @ sc(1.05)); S.put(W.cuffm, X @ sc(.92)); (S.put(W.hall.bulb, X @ tr(.0, .075, .045) @ rot('z', 1.2), glow=.02), S.air(W.hall.cone, S.facing((X @ [0, .10, .05, 1])[:3], .34), (1., .62, .30), .8, 0, (2.,))) if tk > .1 else None


@shot
def warm(S, t, d, G):
    a, b = L('warm', G - t), L('whyme', G - t); q = on2(t); S.cam(lerp((1.12, 1.50, -.15), (1.10, 1.50, -.25), t / d), (1.05, 1.44, -1.55), 30); R = W.staff; R.light(S, .75); S.put(quad(9, 3.4, '#e6bd88'), tr(0, 1.7, 3.45) @ rot('y', PI)); S.cam(lerp((.35, 1.50, -2.55), (.42, 1.50, -2.45), t / d), (1.35, 1.46, -1.25), 34); R.put(S, pull=1.); o = Pose(x=1.38, z=-1.20, yaw=PI + .62, face=face(q, (0, 'puzzled'), (a[0] - .2, 'awe'), (b[0] - .3, 'tender')), look=key(q, (0, (0, -.5)), (b[0] - .5, (0, -.5)), (b[0] - .15, (-.5, .1)), (b[1] + .4, (-.5, .1))), head=key(q, (0, (0, .10, 0)), (b[0] - .5, (0, .10, 0)), (b[0] - .1, (-.25, -.02, 0))), hr=(-.27, 1.16, .38), hl=(.16, .98, .36), pr='hold', pl='relax', nr=(.2, .2, 1), dr=(0, 1, .25)); alive('otis', o, G, ('warm', 'whyme')); r = W.otis.draw(S, o); p = (r['M'] @ [-.27, 1.30, .43, 1])[:3]; S.put(W.hall.bulb, tr(*p) @ rot('z', -.5) @ tr(0, -.02, 0) @ sc(1.25), glow=.55); S.air(W.hall.cone, S.facing(p + [0, .07, 0], .32), (1., .62, .30), .60 * (.9 + .1 * np.sin(q * 3)), 0, (2.,)); S.lamp(p + [-.05, .12, -.05], (.85, .62, .42), 1.3); fill(S, (.5, 1.7, -2.3), (.26, .25, .30), 2.4)


@shot
def pract(S, t, d, G):
    a = L('pract', G - t); q = on2(t); S.cam(lerp((1.02, 1.42, -.85), (1.08, 1.41, -.95), ease(t, 0, d)), (2.02, 1.36, -1.75), 27); R = W.staff; R.light(S); R.put(S, pull=1., swing=.02); fill(S, (1.1, 1.7, -.6), (.42, .40, .42), 2.6); m = Pose(x=2.02, z=-1.75, yaw=-.88, wear=('hat', 'pencil'), face=face(q, (0, 'dry'), (a[0] - .5, 'soft'), (a[1] + .3, 'tender'), d=.4), look=key(q, (0, (0, .1)), (.4, (.2, -.4)), (a[0] - .15, (.2, -.4)), (a[0] + .1, (0, .1)), (a[1] + .9, (0, .1)), (a[1] + 1.2, (-.3, -.4)))); alive('maud', m, G, ('pract',), nod=.5); W.maud.draw(S, m)


# ==================================================================== 5 the weekend
@shot
def jacket_(S, t, d, G):
    """A uniform. The sleeves are too short."""
    q = on2(t); S.cam(lerp((.2, 1.40, 2.9), (.2, 1.42, 2.6), t / d), (.1, 1.18, 0), 40); R = W.staff; R.light(S); R.put(S, swing=.02); fill(S, (.3, 1.8, 2.0), (.50, .46, .48), 3.2); u = ease(q, .5, .9); o = Pose(x=.15, z=.25, wear=('over',) if t > .55 else (), face=face(q, (0, 'puzzled'), (1.3, 'sheep'), (2.4, 'soft')), look=key(q, (0, (0, -.2)), (1.2, (-.4, -.6)), (2.1, (.4, -.6)), (2.6, (0, .1)))); al = ease(q, 1.0, 1.35) * (1 - ease(q, 2.6, 3.)); o.hr = lerp((-.30, .82, .12), (-.52, 1.16, .30), al); o.hl = lerp((.30, .82, .12), (.52, 1.16, .30), al); o.pl = o.pr = 'flat'; o.squash = 1 + .02 * np.sin(PI * lin(q, .5, .85)); alive('otis', o, G); W.otis.draw(S, o)
    m = Pose(x=.98, z=.05, yaw=-1.15, wear=('hat', 'pencil'), face=face(q, (0, 'dry'), (2.4, 'soft'))); br = lin(q, 1.7, 2.6); m.hr = lerp((-.25, .8, .12), (-.02, 1.46, .55 + .03 * np.sin(q * 16)), ease(q, 1.5, 1.8) * (1 - ease(q, 2.7, 3.))); m.pr = 'flat'; alive('maud', m, G); W.maud.draw(S, m); l = Pose(x=-1.15, z=-.55, yaw=.75, wear=('over',), face='dry', look=(.2, 0)); cl = abs(np.sin(q * 7)) * (q > 2.5); l.hr = (-.16 + .10 * cl, 1.12, .45); l.hl = (.16 - .10 * cl, 1.12, .45); alive('lobster', l, G); W.lob.draw(S, l)


@shot
def ladder_(S, t, d, G):
    """His turn on the stepladder."""
    q = on2(t); S.cam((-4.75, 2.75, -1.95), (-6.78, 2.52, -4.15), 36); h = W.hall; h.light(S, at=(-7, 1.5, -3), size=10); got = t > 2.35; h.put(S, ladder=tr(-6.62, 0, -3.14) @ rot('y', PI + .2), lamps={4: ('off', 'none' if got else 'off')}, near=False); fill(S, (-6.0, 2.9, -1.9), (.62, .58, .58), 4.); w = np.sin(q * 8) * .05 * (not got); u = ease(q, 2.35, 2.8); o = Pose(x=-6.70, z=-3.40, y=1.20, yaw=PI + .12, wear=('over',), face='sheep', head=(-.35 * u, -.28 * (1 - u), w)); o.hr = lerp((-.14 + w, 1.90, .42), (-.42, 1.34, .30), u); o.hl = (.16, 1.62, .42); o.pr = o.pl = 'hold'; alive('otis', o, G); r = W.otis.draw(S, o)
    if got: S.put(h.lampg['#ff9fb6'], r['hr'] @ tr(0, .08, .05) @ rot('x', .3) @ sc(.85))


def arrival(S, t, d, G, n, who, line, bell, wears, prop=None, cam=0., pose=None, pface='puzzled', night=0):
    """Another booth, another day: a door opens on somebody who is still here."""
    a, b = L(line, G - t), L(bell, G - t); q = on2(t); x, _, z = BOOTHS[n - 1]; h = W.hall; S.cam((x + .85 + cam, 1.42, z + 3.35), (x + .10, 1.42, z), 36); h.light(S, at=(x, 1, z + 1), size=9, key=((-.30, -.62, .74), (.1, -.6, .8), (.35, -.6, .7))[night]); fill(S, (x + .9, 2.0, z + 3.), (.62, .57, .57), 4.2); op = back(t, b[1] - .15, b[1] + .10, .8) if t > b[1] - .15 else 0; fl = np.exp(-t * 6)
    h.put(S, door={n: op}, lamps={n: ('on' if t < .5 else 'off', 'none')}, flash={n: fl}, near=False); j = ease(q, b[1], b[1] + .3); p = W.x[who]; o = Pose(x=x, z=z + .05 + 1.0 * j, y=.13 * (1 - ease(q, b[1] + .12, b[1] + .3)) + .07 * np.sin(PI * j), wear=wears, face=face(q, (0, 'beam'), (b[1] + .28, 'shock'), (a[0] - .1, pface)), look=key(q, (b[1] + .3, (0, 0)), (b[1] + .5, (.6, 0)), (a[0], (.2, .1)), (a[1] + .3, (.2, .1)), (a[1] + .5, (-.3, 0)))); u = 1 - ease(q, b[1] + .45, b[1] + .75); pose(o, u, q); alive(who, o, G, (line,)); r = p.draw(S, o); prop and prop(S, r, o, q); return r


@shot
def vegas(S, t, d, G):
    def pose(o, u, q): o.hr = lerp((-.30, .95, .25), (-.60, 1.55, .25), u); o.hl = (.34, 1.03, .32); o.pr = 'open'; o.pl = 'flat'; o.nl = (0, 1, 0); o.dl = (-.7, 0, .7)
    def prop(S, r, o, q): S.put(W.rabbit, r['M'] @ tr(.27, 1.07, .36) @ rot('y', -.2 + .15 * np.sin(q * 2)))
    arrival(S, t, d, G, 5, 'magician', 'vegas', 'arr2', ('tophat',), prop, pose=pose)


@shot
def sauna(S, t, d, G):
    def pose(o, u, q): sh = .012 * np.sin(q * 38) * (1 - u); o.x += sh; o.hr = lerp((.10, 1.12, .33), (-.45, 1.30, .22), u); o.hl = lerp((-.08, 1.02, .36), (.45, 1.30, .22), u); o.pl = o.pr = 'flat' if u < .5 else 'open'; o.squash = 1 - .03 * (1 - u)
    arrival(S, t, d, G, 9, 'sauna', 'sauna', 'arr3', ('towel',), None, pose=pose, night=1)


@shot
def church(S, t, d, G):
    """The groom. And somebody in the doorway who was going to a church as well."""
    a = L('church', G - t)
    def pose(o, u, q): o.hr = lerp((-.12, 1.18, .30), (-.40, 1.30, .22), u); o.hl = (.28, .82, .12); o.pr = 'relax' if u < .5 else 'open'
    arrival(S, t, d, G, 10, 'groom', 'church', 'arr4', (), None, pose=pose, night=2)


@shot
def band(S, t, d, G):
    """The staff room, with everybody in it. The tune from the loudspeaker has got some players."""
    q = on2(t); bt = G * 2.0; sw = np.sin(bt * PI); S.cam(lerp((.45, 1.75, 5.0), (.05, 1.62, 4.3), ease(t, 0, d)), (.05, 1.12, -1), 46); R = W.staff; R.light(S); R.put(S, swing=.05); pl = dict(mouth=(.12, 0, 1.))
    ex = dict(bass=dict(head=(0, .1, .08 * sw), hr=(-.05 + .05 * sw, .95, .42), face='soft'), trumpet=dict(play=1, x=1.75, z=-1.05, yaw=-.25, hr=(-.05, 1.36, .42), hl=(.07, 1.33, .46), pr='hold', pl='hold', blink=1., head=(0, -.08 + .04 * sw, 0), squash=1 + .01 * sw, mouth=(.10, 0, 1.)), lobster=dict(x=-.55, z=-1.30, hr=(-.20 + .08 * sw, 1.12 + .08 * abs(sw), .42), hl=(.20 - .08 * sw, 1.12 + .08 * abs(sw), .42), face='soft', head=(0, .04, .08 * sw), wag=sw * 2), diver=dict(head=(0, .05 * sw, .06 * sw), face='soft'), skier=dict(x=-3.9, z=-.2, yaw=.9, head=(0, .06 * abs(sw), 0), face='happy'))
    if t > d - 2.9:
        S.cam((1.25, 1.52, 1.75), (2.55, 1.32, .25), 36); fill(S, (1.5, 1.9, 1.6), (.44, .42, .44), 3.); o = Pose(x=2.25, z=.42, yaw=PI + 1.9, wear=('over',), face='soft', head=(.1, .05 * abs(sw), .06 * sw), hr=(-.08, 1.02, .36), hl=(.12, 1.0, .34), pr='hold', pl='hold', look=(-.3, 0)); m = Pose(x=2.95, z=.10, yaw=PI + 2.25, wear=('hat', 'pencil'), face='soft', head=(0, .04 * abs(sw), .04 * sw), hr=(-.08, 1.08, .36), hl=(.12, 1.06, .34), pr='hold', pl='hold')
        for p, q_, c in ((W.otis, o, '#39b6b0'), (W.maud, m, '#e8437f')): alive('otis' if p is W.otis else 'maud', q_, G); r = p.draw(S, q_); S.put(W.mug[c], tr(*(r['hr'] @ [0, .05, .035, 1])[:3]) @ tr(0, -.04, 0))
        return
    ex['trumpet'].update(x=1.35, z=-1.45, yaw=-.15); ex['bass'].update(x=2.45)
    crew(S, G, skip=('bride', 'skier'), extra=ex); X = tr(1.35, 0, -1.45) @ rot('y', -.15); S.put(W.trumpet, X @ tr(0, 1.415, .22) @ rot('x', .02 * sw))
    th = G * .62; cx, cz = -2.05 + .25 * np.sin(th * .7), .15; f = lambda s: (cx + s * .30 * np.sin(th), cz + s * .30 * np.cos(th)); g = Pose(x=f(-1)[0], z=f(-1)[1], yaw=th, wear=('over',), face='soft'); step(g, G * .35, .5, arms=0); g.hl = (.42, 1.22, .40); g.hr = (-.18, 1.02, .48); g.pr = 'flat'; g.pl = 'hold'; alive('groom', g, G); W.x['groom'].draw(S, g); b = Pose(x=f(1)[0], z=f(1)[1], yaw=th + PI, wear=('veil', 'over'), face='soft', blink=1. if t > 2.4 else 0.); b.hr = (-.42, 1.22, .20); b.hl = (.20, 1.24, .42); b.pl = 'flat'; b.pr = 'hold'; b.head = (0, .08, .10); W.x['bride'].draw(S, b)
    m = Pose(x=3.35, z=-.10, yaw=-.75, hip=-.26, sit=True, fr=(-.1, 0, .40), fl=(.1, 0, .40), wear=('tophat', 'over'), face='soft', hr=(-.05, .92, .36), hl=(.10, .90, .36), pr='flat', pl='flat'); alive('magician', m, G); W.x['magician'].draw(S, m); S.put(W.rabbit, tr(3.12, .62, .18) @ rot('y', -.5) @ sc(1, 1 + .04 * abs(sw), 1)); u = Pose(x=.42, z=-1.55, yaw=-.1, wear=('towel', 'over'), face='happy', hr=(-.1, 1.10, .36), hl=(.12, 1.06, .34), pr='hold', pl='hold', head=(0, 0, .06 * sw)); alive('sauna', u, G); r = W.x['sauna'].draw(S, u); S.put(W.mug['#e8437f'], tr(*(r['hr'] @ [0, .05, .035, 1])[:3]) @ tr(0, -.04, 0))


# ==================================================================== 6 Sunday
def put_slice(S, M, k=1., lean=0., wob=0., s=.92):
    """A slice of cake on its dish, in a frame whose origin is the dish. k: 0 tall, 1 sunk."""
    soften(W.slice, k, lean, wob); W.E.renew(W.slice); S.put(W.dish, M); S.put(W.slice, M @ tr(0, .012, -.13 * s) @ sc(s))


def with_dish(q, y=1.04, z=.42): q.hr = (-.12, y, z); q.hl = (.12, y, z); q.pr = q.pl = 'flat'; q.dr = (.55, 0, .8); q.dl = (-.55, 0, .8); q.nr = q.nl = (0, 1, 0); q.er = (-.8, -.6, -.2); q.el = (.8, -.6, -.2); return q
DUO = dict(a=(-.78, -2.35), b=(.78, -2.35))
def duo_a(**k): return Pose(**{'x': DUO['a'][0], 'z': DUO['a'][1], 'yaw': 1.15, 'wear': ('over',), **k})          # the one who stayed
def duo_b(**k): return Pose(**{'x': DUO['b'][0], 'z': DUO['b'][1], 'yaw': -1.15, 'wear': ('paper',), **k})          # the one from the Moon
def duo_hall(S, size=9, desk=True): h = W.hall; h.light(S, at=(0, 1, -2.4), size=size); h.put(S, door={7: 1.}, lamps={7: ('off', 'none'), 4: ('off', 'none')}, crty=2.75, plants=False); fill(S, (0, 2.0, -.7), (.80, .74, .74), 4.2)


@shot
def sunday(S, t, d, G):
    a = L('arr5', G - t); q = on2(t); on = a[0] - 1.1; fl = np.exp(-max(t - on, 0) * 3.) * (t >= on); S.cam(lerp((6.05, 1.70, 3.75), (5.65, 1.66, 3.3), t / d), (1.75, 1.36, -2.2), 32); h = W.hall; h.light(S, at=(3, 1, 0), size=16, key=(.30, -.62, .74)); h.put(S, door={7: 0.}, lamps={7: ('on' if t > on else 'off', 'none')}, flash={7: fl}, crty=.25, moon=((9, 34, -90), 8.2)); up = ease(q, on + .1, on + .35); o = lean_hands(Pose(x=4.05, z=1.98, yaw=PI, wear=('over',)), .16, 1.17, .34, 'relax'); o.face = 'soft' if t < on else 'awe'; o.look = (0, .1 * up - .5 * (1 - up)); o.head = (.36 * up, .22 * (1 - up), 0); o.squash = 1 + .02 * up; dr = lin(q, .6, on - .6); o.hr = lerp(o.hr, (-.16 + .02 * np.sin(q * 9), 1.17, .40 + .02 * np.cos(q * 9)), 1. if 0 < dr < 1 else 0.); o.pr = 'pen'; alive('otis', o, G); r = W.otis.draw(S, o); S.put(W.pen_, r['hr'] @ tr(.02, .07, .03) @ rot('x', 2.3)); paper(S, 'cross', 4.12, 1.46, .30, .205, .05); S.put(W.q, tr(5.18, 1.30, 1.40) @ rot('y', .22) @ rot('x', -.2) @ sc(.34, .26, 1), tex=W.t_sun, cast=False); S.put(box(.36, .29, .02, .004, '#5b3a6e'), tr(5.18, 1.135, 1.385) @ rot('y', .22) @ rot('x', -.2))


@shot
def cakein(S, t, d, G):
    a, b = L('taller', G - t), L('gravity2', G - t); q = on2(t); h = W.hall
    if t > b[0] - .30:
        S.cam((.42, 1.55, -3.75), (-.42, 1.48, -1.9), 28); h.light(S, at=(0, 1, -2), size=9); fill(S, (.5, 1.9, -3.6), (.56, .52, .54), 3.4); h.put(S, booths=False, crty=2.75); o = Pose(x=-.42, z=-1.95, yaw=PI - .25, wear=('over',), face=face(q, (0, 'awe'), (b[0], 'soft')), look=key(q, (0, (0, -.45)), (b[0], (0, -.45)), (b[0] + .25, (.1, .05)))); alive('otis', o, G, ('gravity2',)); W.otis.draw(S, o); return
    S.cam(lerp((.62, 1.34, -1.35), (.55, 1.36, -1.55), t / d), (0, 1.36, -4.3), 34); h.light(S, at=(0, 1, -3), size=10); op = back(t, .05, .35, .8) if t > .05 else 0; h.put(S, door={7: op}, lamps={7: ('off', 'none')}, near=False); fill(S, (.8, 1.8, -1.6), (.60, .54, .54), 4.); p, dist, go = path(q, .45, (0, -4.5), 1.0, (0, -3.3)); fp = 2.35; k = back(t, fp, fp + .42, 1.9) if t > fp else 0.; w = .05 * np.sin(t * 11) * ease(t, .5, 1.6) * (1 - k * .9) if t < fp + .6 else .02 * np.sin(t * 22) * np.exp(-(t - fp - .6) * 5)
    o = with_dish(Pose(x=p[0], z=p[1], y=.13 * (1 - lin(q, .8, 1.05)), wear=('paper',), face=face(q, (0, 'soft'), (fp + .15, 'shock'), (a[0] - .25, 'sheep')), look=key(q, (0, (0, .1)), (fp, (0, .1)), (fp + .2, (0, -.6)), (a[1], (0, -.6)), (a[1] + .15, (-.4, .1))))); step(o, dist, .7, carry=True) if go else None; o.head = (0, .16 * ease(q, fp, fp + .3), 0); alive('otis', o, G, ('taller',)); r = W.otis.draw(S, o); put_slice(S, r['M'] @ tr(0, 1.075, .50), k, lean=.10 * k + .02 * w, wob=w)


@shot
def mirror(S, t, d, G):
    """The same man twice, being polite to himself."""
    a, b, c = L('how_a', G - t), L('trip', G - t), L('nothing', G - t); q = on2(t); S.cam(lerp((0, 1.50, 1.35), (0, 1.48, 1.0), t / d), (0, 1.32, -2.4), 34); duo_hall(S); tie = ease(q, .45, .75) * (1 - ease(q, 1.15, 1.45)); go = ease(q, a[1] - .75, a[1] - .5) * (1 - ease(q, a[1] + .3, a[1] + .6)); fc = face(q, (0, 'sheep'), (.5, 'puzzled'), (a[0], 'sheep')); lk = key(q, (0, (0, .1)), (.45, (0, .1)), (.6, (0, -.5)), (1.2, (0, -.5)), (1.4, (0, .1)))
    A, B = duo_a(face=fc, look=lk), duo_b(face=fc, look=lk)
    for o, s in ((A, 1), (B, -1)):          # the inner hand does the same thing at the same time
        x = dict(hl=lerp(lerp((.29, .78, .06), (.05, 1.32, .30), tie), (.34, 1.10, .45), go)) if s > 0 else dict(hr=lerp(lerp((-.29, .78, .06), (-.05, 1.32, .30), tie), (-.34, 1.10, .45), go)); o.__dict__.update(x); setattr(o, 'pl' if s > 0 else 'pr', 'hold' if tie > .3 else 'open' if go > .4 else 'relax'); setattr(o, 'nl' if s > 0 else 'nr', (0, 1, .4) if go > .4 else None)
    B.hl = (.12, 1.04, .40); B.pl = 'flat'; B.dl = (-.6, 0, .8); B.nl = (0, 1, 0); alive('otis', A, G, ('how_b', 'trip')); alive('otis', B, G, ('how_a', 'nothing')); A.blink = B.blink = blink('otis', G); W.otis.draw(S, A); r = W.otis.draw(S, B); put_slice(S, r['M'] @ tr(.06, 1.075, .47), 1., .10)


@shot
def glance(S, t, d, G):
    q = on2(t); h = W.hall; cut = 1.35
    if t < cut: S.cam((.20, 1.54, -3.7), (-.30, 1.47, -2.0), 27); h.light(S, at=(0, 1, -2), size=9); fill(S, (.3, 1.9, -3.5), (.60, .56, .58), 3.4); h.put(S, booths=False, crty=1.2); u = ease(q, .60, .85); o = Pose(x=-.28, z=-2.0, yaw=PI - .1, wear=('over',), face=face(q, (0, 'soft'), (.25, 'calm'), (.7, 'puzzled')), look=(.75 * u, .0), head=(.10 * u, 0, 0)); alive('otis', o, G); o.blink = 0; W.otis.draw(S, o); return
    S.cam((3.15, 1.50, .10), (4.0, 1.38, 1.95), 27); h.light(S, at=(4, 1, 1.5), size=10); fill(S, (3.3, 1.9, .3), (.44, .40, .40), 3.); h.put(S, crty=2.75, mon=False); m = maud_desk(at_counter('maud'), face=face(q, (0, 'dry'), (cut + .30, 'dryup')), look=(.55, .05), head=(.18, 0, 0)); alive('maud', m, G); m.blink = 0; W.maud.draw(S, m)


def close_b(S, t, d, q, k=.12): S.cam(lerp((-.80, 1.55, -1.45), (-.70, 1.54, -1.55), t / d), (.72, 1.49, -2.36), 27); duo_hall(S, 7)
def close_a(S, t, d, q, k=.12): S.cam(lerp((.80, 1.55, -1.45), (.70, 1.54, -1.55), t / d), (-.72, 1.49, -2.36), 27); duo_hall(S, 7)


@shot
def reads(S, t, d, G):
    a, b, c = L('reads', G - t), L('allof', G - t), L('page41', G - t); q = on2(t)
    if b[0] - .35 < t < b[1] + .22:
        S.cam((3.05, 1.50, .15), (4.0, 1.36, 1.95), 28); h = W.hall; h.light(S, at=(4, 1, 1.5), size=10); fill(S, (3.3, 1.9, .3), (.42, .38, .38), 3.); h.put(S, crty=2.75, mon=False); m = maud_desk(at_counter('maud'), face=face(q, (0, 'dry'), (b[0] - .15, 'awe')), look=(-.2, -.4) if t < b[0] - .15 else (.25, .1), head=(0, .18, 0) if t < b[0] - .15 else (.2, -.04, 0)); alive('maud', m, G, ('allof',)); m.pr = 'pen'; r = W.maud.draw(S, m); S.put(W.pen_, r['hr'] @ tr(.02, .07, .03) @ rot('x', 2.3)); return
    S.cam(lerp((-1.62, 1.62, -1.30), (-1.50, 1.60, -1.40), t / d), (.45, 1.40, -2.36), 32); duo_hall(S, 8); B = with_dish(duo_b(face=face(q, (0, 'happy'), (a[1] - 1.1, 'soft'), (c[0] + 1.0, 'soft'), (c[1] - 1.6, 'tender')), look=key(q, (0, (.05, .1)), (a[1] - 1.2, (.05, .1)), (a[1] - .9, (0, -.4)), (c[0] - .1, (0, -.4)), (c[0] + .2, (.05, .1)), (c[1] - 1.5, (.05, .1)), (c[1] - 1.1, (0, -.45))))); alive('otis', B, G, ('reads', 'page41')); r = W.otis.draw(S, B); put_slice(S, r['M'] @ tr(0, 1.075, .50), 1., .10); A = duo_a(face='calm', yaw=1.25); alive('otis', A, G + 9); W.otis.draw(S, A)


@shot
def slice_(S, t, d, G):
    a = L('slice', G - t); q = on2(t); S.cam(lerp((0, 1.42, -.45), (0, 1.40, -.70), t / d), (0, 1.26, -2.4), 36); duo_hall(S, 8); u = ease(q, a[0] + .2, a[0] + .75); v = ease(q, a[1] + .55, a[1] + 1.05); w = ease(q, a[1] + 1.25, a[1] + 1.75)
    B = duo_b(yaw=-1.35, face=face(q, (0, 'soft'), (a[1] + .4, 'tender')), look=(0, -.1)); A = duo_a(yaw=1.35, face=face(q, (0, 'calm'), (a[1] - .5, 'awe'), (a[1] + .7, 'tender')), look=key(q, (0, (0, .1)), (a[0] + .5, (0, .1)), (a[0] + .8, (0, -.5)))); z = .42 + .20 * u; with_dish(B, 1.04 + .03 * u, z); B.lean = .10 * u * (1 - w); K = DUO
    if v > 0: with_dish(A, 1.07, .62 - .16 * w); A.hr = lerp((-.25, .80, .12), A.hr, v); A.hl = lerp((.25, .80, .12), A.hl, v); A.lean = .08 * v * (1 - w)
    if w > 0: B.hr = lerp(B.hr, (-.25, .80, .12), w); B.hl = lerp(B.hl, (.25, .80, .12), w)
    alive('otis', B, G, ('slice',)); alive('otis', A, G + 5); rb, ra = W.otis.draw(S, B), W.otis.draw(S, A); pb, pa = (rb['M'] @ [0, 1.075 + .03 * u, z + .08, 1])[:3], (ra['M'] @ [0, 1.105, .62 - .16 * w + .08, 1])[:3]; p = lerp(pb, pa, w) if v >= 1 or w > 0 else pb; put_slice(S, tr(*p) @ rot('y', -1.35 + 2.7 * w), 1., .10)


@shot
def wish2(S, t, d, G):
    a, b = L('wish2', G - t), L('two', G - t); q = on2(t)
    if t < b[0] - .30: close_a(S, t, d, q); A = with_dish(duo_a(face='tender', look=key(q, (0, (0, -.5)), (a[0] - .3, (0, -.5)), (a[0] - .05, (0, .1))))); alive('otis', A, G, ('wish2',)); r = W.otis.draw(S, A); put_slice(S, r['M'] @ tr(0, 1.075, .50), 1., .10); return
    if t < b[1] + .55: close_b(S, t, d, q); B = duo_b(face=face(q, (0, 'soft'), (b[1] - .6, 'sheep')), look=key(q, (b[0], (.3, .2)), (b[0] + .5, (0, .1)))); alive('otis', B, G, ('two',)); W.otis.draw(S, B); return
    S.cam((0, 1.44, -.45), (0, 1.32, -2.4), 32); duo_hall(S, 8); h = t - b[1] - .55; la = np.exp(-max(h - .5, 0) * 1.6) * ease(h, .35, .6); sh = .010 * la * np.sin(q * 26)
    for o, s in ((with_dish(duo_a(yaw=1.3)), 0), (duo_b(yaw=-1.3), 1)): o.face = face(h, (0, 'soft'), (.35, 'happy'), (1.5, 'tender')); o.look = (0, .1) if h < 1.3 else (0, -.3); o.head = (0, -.05 * la, 0); o.squash = 1 + sh; o.mouth = (.25 + .2 * np.sin(q * 26), .6, 0) if la > .4 else None; o.blink = blink('otis', G); r = W.otis.draw(S, o); (put_slice(S, r['M'] @ tr(0, 1.075, .50), 1., .10) if not s else None)


@shot
def which(S, t, d, G):
    """Maud passes behind them with the stepladder."""
    a, b = L('which', G - t), L('yes2', G - t); q = on2(t); S.cam((0, 1.44, -.40), (0, 1.32, -2.4), 34); duo_hall(S, 8); A, B = with_dish(duo_a(yaw=1.3)), duo_b(yaw=-1.3); mid = (b[0] + b[1]) / 2; v = 1.35; x = 0.35 - (q - mid) * v; tw = ease(q, b[0] - .1, b[0] + .15)
    A.face = 'puzzled'; B.face = face(q, (0, 'afraid'), (b[1] + .1, 'awe'), (b[1] + .6, 'soft')); B.look = (0, .1); wd = lambda o, yaw: (toward((o.x, o.z), (x, -3.25)) - yaw + PI) % (2 * PI) - PI
    for o, yw in ((A, 1.3), (B, -1.3)): w_ = float(np.clip(wd(o, yw), -1.2, 1.2)); o.look = (np.clip(w_, -.8, .8) * tw + 0., .1); o.head = (w_ * .45 * tw, 0, 0)
    alive('otis', B, G, ('which',)); alive('otis', A, G + 5); r = W.otis.draw(S, A); put_slice(S, r['M'] @ tr(0, 1.075, .50), 1., .10); W.otis.draw(S, B)
    if abs(x) < 4.5: m = Pose(x=x, z=-3.25, yaw=-PI / 2, wear=('hat', 'pencil'), face='dry', head=(.55 * (b[0] - .2 < q < b[1] + .2), 0, 0)); step(m, max(4.5 - x, 0), .62); m.hl = (.24, 1.02, .16); m.pl = 'fist'; alive('maud', m, G, ('yes2',)); W.maud.draw(S, m); S.put(W.hall.ladder, tr(x + .55, 1.02, -3.02) @ rot('z', PI / 2 - .06) @ rot('y', PI / 2) @ tr(0, -.35, -.2))


@shot
def turn(S, t, d, G):
    a, b, c, e = (L(k, G - t) for k in ('turn', 'ferry', 'three', 'takesme')); q = on2(t)
    if t < a[1] + .35 or c[0] - .25 < t < c[1] + .20: close_b(S, t, d, q); B = duo_b(face=face(q, (0, 'soft'), (a[1] - .2, 'happy'), (c[0] - .2, 'puzzled')), look=(0, .1)); alive('otis', B, G, ('turn', 'three')); W.otis.draw(S, B); return
    close_a(S, t, d, q); u = ease(q, a[1] + .95, a[1] + 1.3) * (1 - ease(q, b[0] - .45, b[0] - .2)); k = ease(t, e[0] - .4, d); S.cam(lerp((.72, 1.545, -1.53), (.42, 1.53, -1.73), k), (-.74, 1.49, -2.36), 27); A = with_dish(duo_a(face=face(q, (0, 'awe'), (a[1] + 1.0, 'calm'), (b[0] - .2, 'soft'), (e[0], 'soft'), (e[1] - .1, 'happy')), look=(.75 * u, .1), head=(.55 * u, 0, 0))); alive('otis', A, G, ('ferry', 'takesme')); r = W.otis.draw(S, A); put_slice(S, r['M'] @ tr(0, 1.075, .50), 1., .10)


@shot
def oh(S, t, d, G):
    a = L('oh', G - t); q = on2(t); S.cam(lerp((.25, 1.52, -1.35), (.38, 1.52, -1.55), ease(t, 0, d)), (.70, 1.47, -2.6), 31); duo_hall(S, 8); e, w = ease(q, .7, 1.0), ease(q, 1.25, 1.75); B = Pose(x=.78, z=-2.35, yaw=-.45, wear=('paper',), face=face(q, (0, 'soft'), (.75, 'puzzled'), (1.35, 'awe'), (a[1] + .1, 'afraid')), look=(-.8 * e, .1), head=(-.62 * w, -.02, 0), twist=-.55 * w); alive('otis', B, G, ('oh',), nod=.2); W.otis.draw(S, B)


@shot
def leave(S, t, d, G):
    """He goes home on foot."""
    q = on2(t); S.cam((.05, 1.55, 5.6), (-1.05, 2.05, -4), 46); h = W.hall; h.light(S, at=(-1, 1, 0), size=22, key=(.30, -.62, .74)); h.put(S, door={7: 1.}, lamps={7: ('off', 'none'), 4: ('off', 'none')}, crty=2.75, moon=((4, 39, -90), 8.2)); fill(S, (-3.2, 2.0, 2.6), (.80, .74, .74), 5.); fill(S, (0, 2.0, 0), (.70, .66, .66), 4.); st, go2 = 2.15, 4.05
    p, dist, go = path(min(q, st), -.9, (-.6, -2.0), 1.35, (-9, 1.4)); 
    if q > go2: p2, d2, _ = path(q, go2, p, 1.35, (-9, 1.4)); dist += d2; p = p2; go = True
    yw = toward((-.6, -2.0), (-9, 1.4)); tn = ease(q, st - .1, st + .3) * (1 - ease(q, go2 - .3, go2)); W_ = ease(q, st + .35, st + .6) * (1 - ease(q, go2 - .6, go2 - .3)); wv = .10 * np.sin(q * 11) * W_; B = Pose(x=p[0], z=p[1], yaw=yw + tn * (2.35 + (yw < 0) * 0) + (0 if yw > 0 else tn * 0), wear=('paper',), face='soft'); (step(B, dist, .92) if q < st or q > go2 else None); A = Pose(x=.75, z=-1.75, yaw=yw + .25, wear=('over',), face='soft')
    for o in (A, B): o.hr = lerp((-.29, .78, .06), (-.46 - wv, 1.52, .22), W_) if W_ > 0 else o.hr; o.pr = 'open' if W_ > .3 else 'relax'; o.nr = (0, .2, 1) if W_ > .3 else None; o.dr = (-.1 - wv * 3, 1, .1) if W_ > .3 else None
    A.hl = (.10, 1.04, .40); A.pl = 'flat'; A.dl = (-.55, 0, .8); A.nl = (0, 1, 0); alive('otis', A, G); alive('otis', B, G); r = W.otis.draw(S, A); put_slice(S, r['M'] @ tr(.03, 1.075, .47), 1., .10); W.otis.draw(S, B); W.maud.draw(S, alive('maud', maud_desk(at_counter('maud'), face='dry', look=(0, -.5), head=(0, .22, 0)), G))


# ==================================================================== 7 the cake
CAKE_AT = tr(4.02, 1.135, 1.32)
def eaten(S, k, M=CAKE_AT): put_slice(S, M @ rot('y', PI), 1., .10, s=.92 - .20 * k)
def put_fork(S, H, head, up):
    """The fork points at the cake, and then at the mouth."""
    p = (H @ [0, .05, .03, 1])[:3]; m = (head @ [0, -.10, .20, 1])[:3]; c = (CAKE_AT @ [0, .10, 0, 1])[:3]; S.put(W.fork, frame(p, lerp(norm(c - p), norm(m - p), up)) @ tr(0, -.03, 0) @ sc(1.1))
def eater(who, q, t0, G, x, bites, stop=1e9):
    """Fork to the cake, fork to the mouth, chew."""
    o = Pose(x=x, z=1.98, yaw=PI, face='soft', wear=('hat', 'pencil') if who == 'maud' else ('over',)); sc_ = .9 if who == 'maud' else 1.; my = (1.30 if who == 'maud' else 1.42); up = 0; chew = 0
    for b in bites: up = max(up, ease(q, b, b + .45) * (1 - ease(q, b + .75, b + 1.15))); chew = max(chew, float(b + .7 < q < b + 2.3 and q < stop))
    side = -1 if who == 'otis' else 1; o.up = up; rest = np.array([side * .20, 1.19 / sc_, .50 / sc_]); h = lerp(rest, (side * .17, 1.235, .36), up)
    if side < 0: o.hr = h; o.hl = (.18, 1.17, .34); o.pr = 'pen'; o.dr = lerp((.7, .25, .4), (.55, .8, .1), up)
    else: o.hl = h; o.hr = (-.18, 1.28, .34); o.pl = 'pen'; o.dl = lerp((-.7, .25, .4), (-.55, .8, .1), up)
    if chew: o.mouth = (.10 + .08 * np.sin(q * 15), .3 * np.sin(q * 7.5), .25); o.skew = .004 * np.sin(q * 7.5)
    return o


@shot
def eat(S, t, d, G):
    a = {k: L(k, G - t) for k in ('good', 'taller2', 'myturn', 'atwhat', 'theSea')}; q = on2(t); S.cam(lerp((4.02, 1.46, -1.55), (4.02, 1.43, -1.10), t / d), (4.02, 1.28, 1.95), 26); h = W.hall; h.light(S, at=(4, 1, 1.6), size=9, moon=.8); fill(S, (4.0, 1.9, .2), (.55, .50, .50), 3.4); h.put(S, desk=False, chair=False, mon=False); sea = a['theSea']
    if t > sea[1] - .25: S.cam(lerp((4.20, 1.40, .20), (4.24, 1.39, .36), lin(t, sea[1] - .25, d)), (4.42, 1.31, 1.95), 27)          # she has stopped chewing
    o = eater('otis', q, 0, G, 3.62, [a['good'][1] - .5, a['taller2'][1] + .1, d - 1.6]); m = eater('maud', q, 0, G, 4.42, [-.9, a['taller2'][0] - .2, a['atwhat'][1] - .35], stop=sea[1] + .2); o.face = face(q, (0, 'soft'), (a['taller2'][1] - .4, 'happy'), (a['myturn'][0] - .3, 'calm'), (sea[0], 'tender')); m.face = face(q, (0, 'soft'), (a['atwhat'][0] - .1, 'dryup'), (sea[1] - .1, 'awe'), (sea[1] + 1.1, 'tender'))
    o.look = key(q, (0, (0, -.4)), (a['taller2'][0], (0, -.4)), (a['myturn'][0] - .5, (-.1, .1)), (a['myturn'][0] - .2, (.75, .05)), (sea[1] + .4, (.75, .05)), (sea[1] + .8, (0, -.4))); o.head = (.30 * ease(q, a['myturn'][0] - .4, a['myturn'][0] - .1) * (1 - ease(q, sea[1] + .5, sea[1] + .9)), .06, 0); m.look = key(q, (0, (0, -.4)), (a['atwhat'][0] - .3, (0, -.4)), (a['atwhat'][0], (-.75, .05)), (sea[1], (-.75, .05)), (sea[1] + .5, (0, .3))); m.head = (-.28 * ease(q, a['atwhat'][0] - .3, a['atwhat'][0]) * (1 - ease(q, sea[1] + .1, sea[1] + .6)), .05 - .08 * ease(q, sea[1], sea[1] + .5), 0)
    alive('otis', o, G, ('taller2', 'myturn', 'theSea')); alive('maud', m, G, ('good', 'atwhat')); r, s = W.otis.draw(S, o), W.maud.draw(S, m); [put_fork(S, z['h' + k], z['head'], y.up) for z, k, y in ((r, 'r', o), (s, 'l', m))]; eaten(S, .35 * t / d)


@shot
def lisbon(S, t, d, G):
    def pose(o, u, q): o.hr = lerp((-.24, .74, .10), (-.62, 1.45, .25), u); o.hl = lerp((.22, 1.02, .30), (.55, 1.48, .25), u); o.pr = 'open' if u > .5 else 'relax'; o.pl = 'fist'
    def prop(S, r, o, q): S.put(W.flowers, tr(*(r['hl'] @ [0, .06, .03, 1])[:3]) @ rot('z', -.25) @ tr(0, -.12, 0)); S.put(W.suitcase, tr(r['M'][0, 3] - .52, 0 if o.z > -3.9 else .13, r['M'][2, 3] - .05) @ rot('y', .3))
    arrival(S, t, d, G, 4, 'lisbon', 'lisbon', 'arr6', ('sunhat',), prop, pose=pose, night=1)


@shot
def cake_(S, t, d, G):
    a = L('cake', G - t); q = on2(t); h = W.hall
    if t < 2.35:                                       # the form comes out, and the cake goes on top of it
        S.cam((4.02, 1.98, .24), (4.02, 1.12, 1.12), 36); h.light(S, at=(4, 1, 1), size=6); fill(S, (4.0, 2.0, .3), (.40, .36, .36), 2.4); h.put(S, crty=1.1, desk=False, chair=False); u = ease(q, .15, .65); v = ease(q, 1.0, 1.5); paper(S, 'form', 4.06, 1.62 - .62 * u, a=PI - .03); m = Pose(x=4.42, z=1.98, yaw=PI, wear=('hat', 'pencil'), face='dry'); bk = ease(q, .8, 1.1); m.hr = lerp((.30, 1.285, .55 + .62 * u), (-.05, 1.27, .40), bk); m.pr = 'flat'; m.dr = (0, -.05, 1); m.nr = (0, -1, 0); W.maud.draw(S, m); D = tr(*lerp((3.62, 1.36, 1.42), (4.06, 1.143, 1.02), v)) if v < 1 else tr(4.06, 1.143, 1.02); D[1, 3] += .10 * np.sin(PI * v); eaten(S, .45, D); o = Pose(x=3.62, z=1.98, yaw=PI, wear=('over',), face='soft'); p = D[:3, 3]; ho = ease(q, 1.7, 2.0); o.hr = lerp((-(p[0] - 3.62) - .12, p[1] + .02, 1.98 - p[2] - .02), (-.15, 1.17, .4), ho); o.hl = (.15, 1.17, .38); o.pr = 'flat'; o.dr = (-.6, 0, .7); o.nr = (0, 1, 0); W.otis.draw(S, o); return
    if t < a[1] + .55:
        S.cam(lerp((3.95, 1.48, -.50), (3.90, 1.46, -.25), lin(t, 2.3, a[1])), (3.78, 1.36, 1.95), 30); h.light(S, at=(4, 1, 1.6), size=9); fill(S, (3.8, 1.9, .4), (.55, .50, .50), 3.); h.put(S, crty=1.1, desk=False, chair=False, mon=False); o = lean_hands(Pose(x=3.62, z=1.98, yaw=PI, wear=('over',)), .17, 1.17, .36); o.face = face(q, (0, 'soft'), (a[1] - 1.2, 'happy')); o.look = (.05, .05); f = ease(q, a[1] - 1.2, a[1] - .8); o.hr = lerp(o.hr, (-.26, 1.24, .52), f); o.pr = 'pen' if f > .2 else 'flat'; o.dr = (.2, 1, .4) if f > .2 else o.dr; alive('otis', o, G, ('cake',)); r = W.otis.draw(S, o); (S.put(W.fork, r['hr'] @ tr(.02, .055, .03) @ rot('x', .2) @ sc(1.1)) if f > .2 else None); m = maud_desk(Pose(x=4.42, z=1.98, yaw=PI, wear=('hat', 'pencil')), face=face(q, (0, 'dryup'), (a[0] + .9, 'soft')), look=key(q, (0, (-.7, .1)), (a[1] - .4, (-.7, .1)), (a[1] - .1, (0, .1)))); alive('maud', m, G); W.maud.draw(S, m); eaten(S, .45, tr(4.06, 1.143, 1.02)); paper(S, 'form', 4.06, 1.0, a=PI - .03); return
    u = lin(t, a[1] + .55, d); S.cam(lerp((3.3, 1.75, 5.6), (2.6, 2.7, 7.1), sm(u)), lerp((2.4, 1.75, -2), (1.7, 2.9, -4), sm(u)), 44); h.light(S, at=(2, 1, 0), size=20, key=(.30, -.62, .74)); h.put(S, door={4: 1.}, lamps={7: ('off', 'none'), 4: ('off', 'none')}, crty=2.0, moon=((1, 39, -90), 8.4), desk=False); fill(S, (2.6, 2.1, 2.9), (.45, .42, .44), 5.); fill(S, (-1, 2.0, -.6), (.75, .70, .72), 5.); p, dist, go = path(q, a[1] - 1.2, (-3.2, -2.6), 1.05, (3.4, .10)); l = Pose(x=p[0], z=p[1], yaw=toward((-3.2, -2.6), (3.4, .1)) if go else .4, wear=('sunhat',), face='soft'); (step(l, dist, .8) if go else None); l.hl = (.20, 1.02, .30); l.pl = 'fist'; r = W.x['lisbon'].draw(S, l); S.put(W.flowers, tr(*(r['hl'] @ [0, .06, .03, 1])[:3]) @ tr(0, -.12, 0)); S.put(W.suitcase, tr(p[0], .28, p[1]) @ rot('y', l.yaw + PI / 2) @ tr(0, 0, -.42)); W.otis.draw(S, alive('otis', lean_hands(Pose(x=3.62, z=1.98, yaw=PI, wear=('over',)), .2, 1.17, .36), G)); W.maud.draw(S, alive('maud', maud_desk(Pose(x=4.42, z=1.98, yaw=PI, wear=('hat', 'pencil'))), G)); eaten(S, .45, tr(4.06, 1.143, 1.02))


# ==================================================================== 8 a year later
@shot
def desk(S, t, d, G):
    q = on2(t); S.cam(lerp((4.30, 1.55, -.55), (4.25, 1.52, -.30), t / d), (4.10, 1.40, 1.95), 38); h = W.hall; h.light(S, at=(4, 1, 1.5), size=10); fill(S, (4.4, 1.9, .2), (.52, .47, .47), 3.4); h.put(S, crty=-.3, desk=False, chair=False, pc2=False); S.put(W.q, tr(4.62, 1.31, 1.05) @ rot('y', PI + .18) @ rot('x', -.10) @ sc(.66, .36, 1), tex=W.t_gone, cast=False); S.put(box(.69, .385, .02, .004, '#8a4a2e'), tr(4.62, 1.115, 1.062) @ rot('y', PI + .18) @ rot('x', -.10)); o = Pose(x=3.92, z=1.98, yaw=PI, wear=('over',), face=face(q, (0, 'dry'), (2.6, 'dryup'), (3.7, 'soft')), look=key(q, (0, (.1, -.6)), (2.5, (.1, -.6)), (2.7, (.4, .4)), (3.4, (.4, .4)), (3.7, (.1, -.6))), head=(0, key(q, (0, .22), (2.5, .22), (2.7, -.05), (3.4, -.05), (3.7, .22)), 0), wag=np.sin(q)); o.hr = (-.16 + .03 * np.sin(q * 8) * (q > 3.7), 1.22, .52); o.hl = (.26, 1.18, .40); alive('lobster', o, G); r = W.lob.draw(S, o); S.put(W.pencil, r['hr'] @ tr(.03, .22, .02) @ rot('x', 2.2) @ tr(0, -.10, 0)); paper(S, 'cross', 4.00, 1.38, .36, .246, .05)


@shot
def sand(S, t, d, G):
    q = on2(t); b = W.beach; b.light(S); b.put(S, tide=.30 * np.sin(t * .9 + 2.2)); S.cam(lerp((.05, .34, 1.75), (.0, .30, 1.60), t / d), (.18, .13, -.6), 34); S.near = 1.6; y = b.hf(-.2, .15)
    for x, z, a in ((-.42, .20, .25), (-.24, .12, -.12)): S.put(W.flops, tr(x, b.hf(x, z) - .004, z) @ rot('y', PI + a) @ sc(1 if a > 0 else -1, 1, 1))
    p, dist, go = path(q, .2, (.42, .35), .55, (.30, -2.4)); m = Pose(x=p[0], z=p[1], y=b.hf(p[0], p[1]) if p[1] > -1.4 else -.02, yaw=PI + .05, face='soft'); step(m, dist, .56, lift=.09); W.maud.parts['shoe'], s0 = W.barefoot, W.maud.parts['shoe']; W.maud.draw(S, m); W.maud.parts['shoe'] = s0


@shot
def sea(S, t, d, G):
    """Everybody is where they wanted to be, or on the way there."""
    q = on2(t); b = W.beach; b.light(S); td = .22 * np.sin(t * .8); mo = (5.5, 41, -110); b.put(S, moon=mo, r=9.5, tide=td); u = ease(t, .2, d); S.cam(lerp((.7, 1.05, 3.3), (.55, 1.25, 4.1), u), lerp((.15, 1.65, -3), (.35, 2.35, -4), u), 40); w = ease(q, 5.6, 6.1) * (1 - ease(q, 8.6, 9.2)); m = Pose(x=-.35, z=-1.75, y=-.045, yaw=PI - .25, face='soft', head=(.10, -.18 * ease(q, 2.2, 3.), 0), hr=(-.27, .80, .10), hl=lerp((.27, .80, .10), (.44 + .07 * np.sin(q * 8), 1.55, .16), w)); m.pl = 'open' if w > .4 else 'relax'; m.dl = (.1 + .5 * np.sin(q * 8) * w, 1, .1) if w > .4 else None; m.nl = (0, 0, 1) if w > .4 else None; alive('maud', m, G); W.maud.parts['shoe'], s0 = W.barefoot, W.maud.parts['shoe']; W.maud.draw(S, m); W.maud.parts['shoe'] = s0
    for r, a in ((.30, .8), (.55, .5)): S.air(W.hall.cone, tr(-.35, .018, -1.75) @ rot('x', -PI / 2) @ sc(r * (1.3 + .1 * np.sin(t * 2)), r * .9, 1), (.75, .85, 1.), a, 4, (.90,))
    v = lin(t, .6, d + 2.5); p = lerp((-34, 1.5, -108), (mo[0] - 7.4, mo[1] - 3.2, -108), sm(v) * .96); p[1] += 9 * np.sin(PI * v) ** 1.5; tr_ = [];          # the ferry: a slow light, climbing
    for k in range(16): vv = max(v - k * .010, 0); g = lerp((-34, 1.5, -108), (mo[0] - 7.4, mo[1] - 3.2, -108), sm(vv) * .96); g[1] += 9 * np.sin(PI * vv) ** 1.5; S.air(W.hall.cone, S.facing(g, .9 * (1 - k / 17)), (1., .82, .50), .32 * (1 - k / 16), 0, (1.4,))
    S.air(W.hall.cone, S.facing(p, 3.4), (1., .80, .45), .9 + .15 * np.sin(t * 6), 0, (3.,)); S.air(W.hall.cone, S.facing(p, .75), (1., .97, .88), 1.6, 0, (1.2,))


@shot
def ferry_(S, t, d, G):
    """He is practising."""
    q = on2(t); f = W.ferry; f.light(S); f.put(S, earth=(-17 + .25 * t, -4 - .15 * t, -60), r=13.5 - .12 * t); fill(S, (.9, 1.7, 1.6), (.50, .47, .50), 3.4); S.cam(lerp((.55, 1.42, 2.45), (.42, 1.42, 2.15), t / d), (.02, 1.26, -.8), 38); s = ease(q, 2.2, 2.6) * (1 - ease(q, 3.9, 4.2)); o = Pose(x=.05, z=-.42, hip=-.27, sit=True, fr=(-.11, 0, .42), fl=(.11, 0, .42), yaw=.12, face=face(q, (0, 'soft'), (2.1, 'happy'), (4.2, 'sheep'), (4.9, 'soft')), look=key(q, (0, (-.7, .1)), (1.5, (-.7, .1)), (1.8, (0, .1)), (4.2, (0, .1)), (4.6, (0, -.5))), head=(-.45 * (1 - ease(q, 1.5, 1.9)), .10 * ease(q, 4.3, 4.7), 0), hr=(-.16, .92, .42), hl=lerp((.16, .92, .42), (.42, 1.22, .32), s), pr='flat', pl='open' if s > .4 else 'flat', nr=(0, -1, 0), nl=(0, .1, 1) if s > .4 else (0, -1, 0)); o.mouth = (abs(np.sin(q * 7)) * .55, .2, .2) if 2.3 < q < 3.9 else None; alive('otis', o, G); r = W.otis.draw(S, o); S.put(W.gift, r['M'] @ tr(0, .62, .44) @ rot('y', .1)); S.roll = .008 * np.sin(t * .7)


def dock_wall(S, op):
    """A round-cornered doorway in a dark wall, with two halves that slide apart."""
    S.put(W.dockw, tr(0, 0, 3.35)); [S.put(W.dockp, tr(s * (.44 + .90 * op), 0, 3.30) @ sc(s, 1, 1)) for s in (-1, 1)]


@shot
def dock(S, t, d, G):
    a = L('ages', G - t); q = on2(t); R = W.moon; R.light(S)
    if t < a[0] - .30: op = ease(t, 1.15, 2.3); S.cam((-.10, 1.40, 8.1), (-.02, 1.36, 0), 31); R.put(S, candles=9); dock_wall(S, op); S.lights[0]['d'] = norm((.30, -1., -.55)); S.put(W.dockf, tr(0, -.02, 0)); o = Pose(x=.42, z=4.75, yaw=PI + .12, squash=1 + .012 * ease(q, 1.2, 1.5)); hold_gift(o, W.otis, S); W.mina.draw(S, alive('mina', Pose(x=-.22, z=1.55, face='stern', wear=('paper',), hr=(-.20, .47, .02), hl=(.20, .47, .02), er=(-1, 0, .1), el=(1, 0, .1), pr='fist', pl='fist'), G)); W.otis.draw(S, alive('otis', Pose(x=-1.05, z=.35, yaw=.35, face='soft', wear=('paper',)), G + 3)); S.lamp((0, 1.6, 2.7), np.array([.9, .8, .8]) * op, 2.6); return
    S.cam(lerp((.10, .98, 3.05), (.08, .96, 2.85), lin(t, a[0] - .3, d)), (0, .88, 1.25), 34); R.put(S, candles=9); fill(S, (.3, 1.4, 3.0), (.42, .38, .42), 3.); m = Pose(x=0, z=1.25, face=face(q, (0, 'stern'), (a[1] + .1, 'soft'), (a[1] + .5, 'happy')), wear=('paper',), look=(0, .45), head=(0, -.16, .05), hr=(-.20, .47, .02), hl=(.20, .47, .02), er=(-1, 0, .1), el=(1, 0, .1), pr='fist', pl='fist'); alive('mina', m, G, ('ages',)); W.mina.draw(S, m); W.otis.draw(S, alive('otis', Pose(x=-1.05, z=.35, yaw=.35, face='soft', wear=('paper',)), G + 3))


@shot
def iknow(S, t, d, G):
    a = L('iknow', G - t); q = on2(t); S.cam(lerp((.28, 1.22, 2.55), (.24, 1.26, 2.75), t / d), (0, 1.47, 4.75), 32); S.sun((-.25, -.55, 1.), (.78, .68, .62), at=(0, 1, 4.5), size=8, depth=30); S.sky = (.50, .46, .66); S.ground = (.50, .38, .52); S.fogc = (.05, .05, .11); S.ink = (.08, .04, .12); S.near = 2.4; S.put(W.dockb, tr(0, 0, 0)); fill(S, (.4, 1.7, 3.0), (.42, .36, .38), 3.4); S.put(W.dockf, tr(0, -.02, 0)); o = Pose(x=0, z=4.75, yaw=PI, face=face(q, (0, 'awe'), (.6, 'tender'), (a[0] + 1.0, 'soft'), (a[1] - .5, 'happy'), d=.35), look=(.05, -.35), head=(0, .10, 0)); alive('otis', o, G, ('iknow',)); hold_gift(o, W.otis, S, y=.98)


@shot
def hug(S, t, d, G):
    """One sixth of the weight: there is time to look at everything."""
    q = on2(t); R = W.moon; R.light(S); R.put(S, chairs=False, candles=9); S.cam(lerp((.10, 1.20, 5.9), (.42, 1.45, 5.1), ease(t, 0, d)), lerp((.02, 1.30, .9), (.62, 1.50, 1.2), ease(t, 0, d)), 38); fill(S, (.2, 1.9, 4.2), (.50, .46, .50), 5.); T0, T1 = .7, 3.7; g, gq = lin(t, T0, T1), lin(q, T0, T1); up = ease(q, .9, 1.7); hu = ease(q, T1 - .55, T1 + .1); ox, oz = 1.05, 1.75
    o = Pose(x=ox, z=oz, yaw=-PI / 2 + .30, face=face(q, (0, 'happy'), (1.5, 'awe'), (T1 - .2, 'tender'), d=.35), hr=lerp((-.20, 1.0, .32), lerp((-.46, 1.44, .40), (-.12, 1.16, .40), hu), up), hl=lerp((.20, 1.0, .32), lerp((.40, 1.02, .50), (.14, 1.00, .42), hu), up), pr='open' if hu < .6 else 'flat', pl='open' if hu < .6 else 'flat', nr=(0, .1, 1) if hu < .6 else (1, 0, 0), nl=(0, .1, 1) if hu < .6 else (-1, 0, 0), head=(0, -.14 * up * (1 - hu) + .10 * hu, .16 * hu), blink=1. if q > T1 + .35 else 0., lean=-.06 * hu, wear=('paper',) if q > 5.75 else ()); alive('otis', o, G)
    e = np.array([ox - .36, oz + .10]); p0 = np.array([-1.35, 1.25]); s_ = sm(gq) * .35 + gq * .65; p = lerp(p0, e, s_); y = 4 * 1.02 * s_ * (1 - s_) + .56 * s_ ** 1.5; n = Pose(x=p[0], z=p[1], y=y, yaw=PI / 2 - .10, face=face(q, (0, 'happy'), (T0, 'beam'), (T1 + .1, 'soft')), wear=('paper',), lean=.42 * np.sin(PI * gq) * (gq < 1), hr=lerp(lerp((-.20, .55, .1), (-.26, .92, .22), ease(q, T0 - .1, T0 + .5)), (-.20, .72, .32), hu), hl=lerp((.20, .55, .1), (.24, .94, .22), ease(q, T0 - .1, T0 + .5)), pr='open', pl='open', fr=(-.06, .04 * np.sin(PI * gq), -.26 * np.sin(PI * min(gq * 1.1, 1)) ** .7), fl=(.06, .02, -.12 * np.sin(PI * min(gq * 1.1, 1)) - .04 * gq), ar=.9 * np.sin(PI * min(gq * 1.1, 1)), al=.6 * np.sin(PI * min(gq * 1.1, 1)), blink=1. if q > T1 + .3 else 0., head=(0, -.10 * (1 - hu), -.16 * hu)); cr = ease(q, .25, .55) * (1 - ease(q, .62, .8)); n.hip = -.10 * cr; n.lean += .25 * cr; alive('mina', n, G); W.mina.draw(S, n); r = W.otis.draw(S, o)
    f = lin(t, 1.15, 5.6); a0 = (r['M'] @ [0, .93, .44, 1])[:3]; gx = lerp(a0, (ox + .55, .0, oz + .75), f); gx[1] = a0[1] * (1 - f ** 2) + .20 * np.sin(PI * f); S.put(W.gift, tr(*gx) @ rot('y', o.yaw + 1.3 * f) @ rot('z', .55 * np.sin(PI * f)))
    p2, dist, go = path(q, 3.9, (-1.95, .55), 1.15, (.12, 1.05)); B = Pose(x=p2[0], z=p2[1], yaw=1.25, face='soft', wear=('paper',), look=(0, .1)); (step(B, dist, .75) if go else None); hh = ease(q, 5.15, 5.6) * (1 - ease(q, 5.85, 6.3)); B.hl = lerp((.29, .80, .10), (.10, 1.86, .74), hh); B.pl = 'hold' if hh > .2 else 'relax'; B.blink = blink('otis', G + 4); r2 = W.otis.draw(S, B)
    if 4.9 < q <= 5.75: S.put(R.hat, tr(*(r2['hl'] @ [0, .06, 0, 1])[:3]) @ tr(.10, -.19, 0) @ rot('y', .5))
    S.fade = ease(t, d - 1.1, d - .05); S.fadec = (.045, .03, .075)


@shot
def sting(S, t, d, G):
    """Another one."""
    a, b = L('arr7', G - t), L('evening2', G - t); q = on2(t); x, _, z = BOOTHS[1]; h = W.hall; S.cam((x + .15, 1.48, z + 5.0), (x + .05, 1.36, z), 36); h.light(S, at=(x, 1, z + 1.5), size=10); fill(S, (x + .4, 2.1, z + 3.8), (.62, .57, .57), 4.6); op = back(t, a[1] - .1, a[1] + .15, .8) if t > a[1] - .1 else 0; h.put(S, door={2: op}, lamps={2: ('on' if t < .5 else 'off', 'none')}, flash={2: np.exp(-t * 6)}, near=False); j = ease(q, a[1] + .15, a[1] + .5)
    n = Pose(x=x + .45 * j, z=z + .05 + 1.35 * j, y=.13 * (1 - ease(q, a[1] + .3, a[1] + .45)), yaw=-.75 * ease(q, a[1] + .7, a[1] + .95), face=face(q, (0, 'beam'), (a[1] + .5, 'shock'), (b[1] + .5, 'awe')), look=key(q, (0, (0, 0)), (a[1] + .5, (0, 0)), (a[1] + .7, (-.6, 0))), wag=np.sin(q * 3)); u = 1 - ease(q, a[1] + .6, a[1] + .9); wv = ease(q, b[1] + .85, b[1] + 1.05); s = .10 * np.sin(q * 12) * wv; n.hr = lerp(lerp((-.30, .85, .2), (-.60, 1.35, .25), u), (-.40 + s, 1.38, .30), wv); n.hl = lerp((.30, .85, .2), (.60, 1.35, .25), u); alive('lob2', n, G); W.lob.draw(S, n)
    o = Pose(x=x - .95, z=z + 1.55, yaw=1.05, wear=('over',), face=face(q, (0, 'dry'), (a[1] + .5, 'awe'), (b[1], 'soft'), (b[1] + .7, 'happy')), look=(.1, 0), wag=np.sin(q * 3 + 1), hr=(-.28, .85, .2), hl=(.28, .85, .2)); w2 = ease(q, b[1] + .45, b[1] + .65); o.hl = lerp(o.hl, (.40 - .10 * np.sin(q * 12) * w2, 1.38, .30), w2); alive('lobster', o, G, ('evening2',)); W.lob.draw(S, o)
