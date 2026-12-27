"""The play: python film.py ... shows it. The pen is always in front of everybody, and it is always right."""
from cutouts import *
T = timeline()['by']
def say(s, u, who):
    """How far somebody's mouth is open."""
    t = s.start + u; l = next((l for l in s.lines if l.get('who') == who and l['start'] - .05 <= t <= l['end']), None)
    if not l: return 0.
    w = next((w for w in l['words'] if w[1] - .02 <= t <= w[2] + .02), None); return .35 + .65 * abs(math.sin(u * 13)) if w else 0.
def house(st, t, op=1., back=None, year=None, floor=True, yat=(-640, -345), **k):
    st.sheet(20, arch, 'arch', ang=.5, amb=.50); st.sheet(-20, apron, 'apron', ang=0., amb=.34); st.sheet(-24, lambda P: flames(P, t), plain=1, cast=0, edge=0, amb=1.7 * st.foot ** .5 + .02, foot=0); st.sheet(60, lambda P: curtain(P, op), ang=1.5); floor and st.sheet(620, boards, 'boards', ang=0.); back and st.sheet(700, back, back.__name__, **{**dict(ang=.35, line=7.), **k}); sc = st.zoom * F_ / (F_ + 105.); year and st.sheet(105, lambda P: yearboard(P, *year, st.cam[0] + yat[0] / sc, st.cam[1] + yat[1] / sc, .92 / sc), ang=.8)
def lower(k): return -620 * (1 - out(k)) + 16 * math.sin(k * 9) * (1 - k) if k < 1 else 0.
def stand(P, x, f, y=850, k=1., up=0., face=1, hang=(-30, 30), top=-600): P.push(x, y + up, k, 0, face); hang and wires(P, hang, top); f(P); P.pop()
def pen(st, x, y, t, r=.52, z=-90): st.sheet(z, lambda P: quill(P, x + 4 * math.sin(t * 2.1), y + 4 * math.sin(t * 2.7), r), ang=1.0, cast=.4, amb=.6, line=6.)
def fly_pen(st, u, a, b, p0, p1, t, rest=None):
    """Comes down before a, writes from p0 to p1 until b, and goes away again."""
    if a - 1.0 < u < b + 1.0: q = ss(a - 1., a - .05, u); w = ss(b + .1, b + 1., u); x = lerp(p0[0], p1[0], clamp((u - a) / max(b - a, .01))); y = lerp(p0[1], p1[1], clamp((u - a) / max(b - a, .01))); wob = 8 * math.sin(u * 40) if a < u < b else 0; pen(st, x + 160 * (1 - q) + 200 * w, y + wob - 900 * (1 - q) - 950 * w, t)
def shake(u, a, k=14): q = u - a; return (k * math.exp(-q * 7) * math.sin(q * 60), k * .7 * math.exp(-q * 7) * math.cos(q * 47)) if 0 <= q < 1 else (0, 0)
# ------------------------------------------------------------------
def mother(st, s, u, t):
    a = s.e(1) + .55; up = s.c(2) + .75; dn = s.e(2) + .75; k = ss(0., 1.6, u); z = lerp(1., 1.32, ss(1.2, 3.6, u)); near = s.c(0, 1) - .1 < u < s.c(1) - .2 or s.c(3) - .15 < u < s.e(3) + .3; st.begin((880, 345) if near else (960, 540 - 20 * (z - 1) * 3), 2.3 if near else z, t); house(st, t, k, palace, (1812, 1819, ss(s.c(2) - .15, s.c(2) + .35, u)) if u > s.c(1, 1) - .5 else None); st.sheet(420, mirror, 'mirror')
    new = u > dn - .1; y = -760 * ss(up, up + .55, u) ** 1.3 if not new else lower((u - dn) / .75); st_ = clamp((u - a) / 1.0); lk = 0 if u < a - .8 else -.2; g = say(s, u, 'diva')
    def f(P): P.push(860, 850 + y, 1); wires(P, (-30, 30), -590); (diva(P, 'plume', 2.0, 1.0, .5 - .5 * ss(s.c(3), s.c(3) + .4, u), -.9, .2, .35, .7, g, t, '5b2a4a') if new else diva(P, 'crown', 2.2, 1.2, *((.9, -.6) if u < s.c(0, 1) else (.4, -1.0)), lk, .30 if u < a - .8 else .05, .6, g, t, tilt=.03 * math.sin(u * 30) * (up < u))); st_ > 0 and not new and strike(P, st_); P.pop()
    st.sheet(260, f, ang=.9); fly_pen(st, u, a, a + 1., (670, 290), (1050, 810), t) if u < a + .5 else fly_pen(st, u, a, a + 1., (1050, 310) if u < a + .5 else (1240, 310), (670, 810), t)
def title(st, s, u, t):
    st.begin((960, 520), 1.06 + .01 * u, t); house(st, t, 1 - ss(0, .8, u) if u < 6 else 0, palace, None); y = lower((u - .6) / .9) if u > .6 else -900; w = clamp((u - 2.5) / 1.5)
    def f(P):
        P.push(0, y); wires(P, (640, 1280), 270); slip(P, 960, 450, 1180, 420); P.text('Es war einmal', 960, 460, 170); P.text('从前', 780, 590, 74, f='NotoSerifSC', wt=700)
        if w > 0: P.c.save(); P.c.clipRect(skia.Rect.MakeLTRB(300, 260, 1000 + 520 * w, 800)); P.text('(verbessert)', 1215, 560, 84, 'c81e1e', 'Pen'); P.text('（修订版）', 1130, 648, 58, 'c81e1e', 'NotoSerifSC', 600); P.c.restore()
        P.pop()
    st.sheet(36, f, ang=.6, line=7., amb=.62); fly_pen(st, u, 2.5, 4.0, (1000, 545), (1440, 545), t)
def brothers(st, s, u, t):
    q = s.c(1); r_ = s.c(1, 1) - .35; w = s.c(2) - .4; z = lerp(1.10, 1.30, ss(0, 4, u)) if u < q - .3 else 1.22 if u < w else lerp(1.35, 1.5, ss(w, w + 3, u)); st.begin((960 if u < w else 1010, 520 if u < w else 560), z, t); yr = 1812 if u < r_ else 1819 if u < s.c(2, 1) else int(lerp(1819, 1857, ss(s.c(2, 1), s.e(2), u))); house(st, t, ss(0, .7, u), study, (yr, yr, 0)); g = ss(s.c(0, 1), s.c(0, 1) + .5, u); hold = ss(w + .8, w + 1.4, u)
    st.sheet(300, lambda P: (stand(P, 740, lambda P: man(P, '3a4a63', '5a4632', 2.0, 1.0, 1.1, 1.9, .5, t), hang=None), stand(P, 985, lambda P: man(P, '6a4a3a', '3a2a20', 2.0, 1.4 - .3 * math.sin(t * 6) * hold, 1.1 - 1.4 * hold, 1.9 - 2.9 * hold, -.4 + .9 * hold, t), hang=None), None)[2]); st.sheet(240, desk, 'desk')
    if g > 0 and u < q: st.sheet(180, lambda P: [slip(P, x, y - 500 * (1 - ss(.0, 1, clamp(g * 1.6 - .1 * i))), 90, 54, .2 * math.sin(i * 2.)) or P.text(tx, x, y + 9 - 500 * (1 - ss(.0, 1, clamp(g * 1.6 - .1 * i))), 30, f='OldStandard') for i, (x, y, tx) in enumerate(((560, 470, 'vgl.'), (640, 560, 'Anm.'), (880, 300, 'S. 238'), (1130, 520, 'ebd.'), (1190, 610, 'cf.'), (770, 340, 'Nr. 12')))] and None)
    fam = s.c(0, 2) - .2
    if u > fam: m = out((u - fam) / 1.2); st.sheet(160, lambda P: [stand(P, x + 900 * (1 - m), f, 868, k_, 7 * abs(math.sin(t * 6 + x)) * (1 - m), hang=None) for x, k_, f in ((1240, .62, lambda P: girl(P, False, -.6, gown=GREEN, hair='7a4a2a')), (1340, .72, lambda P: child(P, True, t, -.6)), (1420, .66, lambda P: child(P, False, t, -.6)), (1520, .62, lambda P: granny(P, t)))] and None)
    if u > q - .2 and u < w + .3: y0 = lower((u - q + .2) / .7); st.sheet(130, lambda P: (P.push(0, y0 - 700 * ss(r_, r_ + .4, u)), wires(P, (800, 1120), 215), words(P, ['„Nichts für Kinder!“'], 1010, 262, 74), P.pop(), None)[4])
    if u > r_ + .2 and u < w + .9: y1 = lower((u - r_ - .2) / .7) - 700 * ss(w, w + .5, u); st.sheet(120, lambda P: (P.push(0, y1), wires(P, (640, 1280), 200), words(P, ['jeden für das Kinderalter nicht passenden Ausdruck', 'in dieser neuen Auflage sorgfältig gelöscht'], 1040, 270, 47), P.pop(), None)[4])
    if u > w: q_ = ss(w, w + .9, u); pen(st, lerp(1300, 1012, q_) + 16 * math.sin(u * 7) * ss(w + 1.2, w + 1.5, u), lerp(-500, 628, q_) + 5 * math.sin(u * 13) * ss(w + 1.2, w + 1.5, u), t, .50, 200)
WIN = box(846, 300, 228, 266, 60)
def rapunzel(st, s, u, t):
    p, c1, c2, c3, c4, c5, c6 = s.c(0, 1), *(s.c(i) for i in range(1, 7)); re = s.c(3, 1) - .1; n = 0 if u < c1 - .3 else 1 if u < c2 - .2 else 2 if u < c5 - .3 else 3 if u < c6 - .3 else 4; cam, z = [((960, 540), 1.12), ((985, 470), 1.42), ((1040, 500), 1.20), ((1400, 420), 1.9), ((965, 440), 2.0)][n]; st.begin(cam, z + .012 * min(u, 9), t); house(st, t, ss(0, .7, u), sky, (1812, 1819, ss(re, re + .5, u)), yat=(-640, -60)); st.sheet(430, tower, 'tower'); late = u > re + .6; eng = s.w(1, 'eng'); big = (0. if late else ss(.5, eng, u))
    st.sheet(426, lambda P: (P.clip(WIN), P.push(960, 706, .93), girl(P, False, .8 if u > c1 - .5 and n < 4 else 0, say(s, u, 'kind'), 2.2, .9, .9, 2.2, t, 'c46a7a', big), P.pop(), P.pop(), P.form(box(828, 556, 264, 26, 4), 'c9b99a', 6, 3.4), None)[6], amb=.55); st.sheet(410, lambda P: girl_braid(P, t), ang=1.2)
    if n == 0 and u > p - .2:
        k = (u - p + .2) * 1.15; y = lerp(800, 470, .5 - .5 * math.cos(k * 2 * math.pi / 1.05)); st.sheet(395, lambda P: stand(P, 800, lambda P: (man(P, 'a8342a', 'b98a4a', -1.2, -1.5, -.9, -1.3, .6, t), hat(P, 'crown', 0, -486, .6))[0], y + 40, .52, hang=None))
    b = clamp((u - eng) / 1.0)
    if 0 < b < 1: st.sheet(380, lambda P: P.form(oval(985 + 330 * b, 500 - 260 * b + 520 * b * b, 11), GOLD, 4, 3))
    gx = 1470 - 60 * (1 - ss(.4, 1.2, u)) * 0 + 500 * (1 - ss(p + .5, c1 - .1, u)); g = say(s, u, 'diva'); shock = ss(c2 - .15, c2 + .1, u) * (1 - ss(c3, c3 + .5, u)); of = ss(c5 - .1, c5 + .15, u)
    st.sheet(260, lambda P: stand(P, gx, lambda P: diva(P, 'hood', lerp(2.2, 3.6, shock), lerp(1.2, 4.4, shock), lerp(.9, -.5, shock) + .2 * of, lerp(-.6, -1.4, shock) + 2.4 * of, -.6, .05 if shock > .3 or of > .3 else .35, 1.1 * max(shock, of), g, t, '4a5a48', tilt=.05 * of)), ang=.9)
    old = u < c4 - 1.0 + .4 and u > c1 - .1; sa = s.e(2) + .45; sb = c3 + .1 + .9
    if u > c1 - .1 and u < c4 - .4: y = lower((u - c1 + .1) / .6) + 900 * max(u - (c4 - .9), 0) ** 2 * 3; st.sheet(120, lambda P: (P.push(0, y), wires(P, (760, 1160), 196), words(P, ['meine Kleiderchen werden mir so eng', 'und wollen nicht mehr passen'], 830, 215, 48, struck=clamp((u - sa) / 1.6)), P.pop(), None)[4])
    fly_pen(st, u, sa, sa + 1.6, (480, 195), (1150, 250), t)
    if u > c4 - .7 and n < 4: y2 = lower((u - c4 + .7) / .6); st.sheet(118, lambda P: (P.push(0, y2), wires(P, (760, 1160), 196), words(P, ['Sie wird mir viel schwerer heraufzuziehen', 'als der junge König'], 830, 215, 48), P.pop(), None)[4])
def girl_braid(P, t): p = [(880 - 26 * v + 10 * math.sin(t * 1.4 + 4 * v) * v, 560 + 250 * v) for v in np.linspace(0, 1, 9)]; P.line(p, None, 41); P.line(p, GOLD, 33); [P.line([(p[i][0] - 14, p[i][1] - 8), (p[i][0] + 14, p[i][1] + 8)], '8a5a1c', 4) for i in range(1, 9)]
def wall(P): P.form(box(1330, 240, 210, 590, 4), 'd8b48a', 12); [P.line([(1330, 300 + 60 * r), (1540, 300 + 60 * r)], '9a6a4a', 3) or P.line([(1400 + 70 * (r % 2), 300 + 60 * r), (1400 + 70 * (r % 2), 360 + 60 * r)], '9a6a4a', 3) for r in range(9)]
def frog_(st, s, u, t):
    c1, c2, c3, c4 = (s.c(i) for i in range(1, 5)); b = s.w(2, 'bratsch') + .08; sx, sy = shake(u, b, 20); n = 0 if u < c1 - .2 else 1 if u < c2 - .2 else 2 if u < c3 - .3 else 3 if u < c4 - .3 else 4 if u < s.c(4, 1) - .2 else 5; cam, z = [((960, 540), 1.12), ((960, 620), 1.85), ((960, 500), 1.12), ((1330, 560), 1.7), ((1150, 500), 1.25), ((1380, 480), 1.55)][n]; st.begin((cam[0] + sx, cam[1] + sy), z + .01 * min(u, 9), t); yr = ss(c4 - .1, c4 + .4, u); house(st, t, ss(0, .7, u), bedroom, (1812, 1857, yr) if u > s.c(2, 1) - .3 else None); st.sheet(430, bed, 'bed'); st.sheet(330, wall, 'wall', ang=.1)
    th = b - .55; k = clamp((u - th) / .55); hit = u >= b; pr = ss(s.e(3) + .15, s.e(3) + .45, u); sl = 90 * ss(b + .5, c4, u); g = say(s, u, 'frosch')
    st.sheet(300, lambda P: stand(P, 640, lambda P: girl(P, True, .7, 0, 2.1, 1.7, lerp(1.1, -.9, ss(th - .7, th - .1, u) * (1 - ss(b, b + .5, u))), lerp(1.5, -1.2, ss(th - .7, th - .1, u) * (1 - ss(b, b + .5, u))), t, 'c46a7a')), ang=.9)
    def fr(P):
        if u < th - .5: P.form(S([(840, 838), (860, 800), (960, 792), (1060, 800), (1080, 838), (960, 856)]), RED, 14); P.push(960, 806); frog(P, 1.05, g, ss(s.c(1, 1) - .1, s.c(1, 1) + .2, u) * (1 - ss(c2 - .1, c2 + .1, u)), t=t); P.pop(); return
        P.form(S([(840, 838), (860, 800), (960, 806), (1060, 800), (1080, 838), (960, 856)]), RED, 14)
        if pr >= 1: return
        q = ss(th - .5, th, u); x, y = (lerp(960, 760, q), lerp(806, 560, q)) if u < th else (lerp(760, 1415, k), lerp(560, 480, k) - 90 * math.sin(math.pi * k)); hit and [P.line([(1415 + 90 * math.cos(v), 430 + 80 * math.sin(v)), (1415 + (170 + 20 * (i % 2)) * math.cos(v), 430 + (150 + 20 * (i % 2)) * math.sin(v))], None, 8, clamp(1 - (u - b) / 1.2)) for i, v in enumerate(np.linspace(0, 2 * math.pi, 14, endpoint=False))]; P.push(x if not hit else 1415, (y if not hit else 490 + sl), 1.05 * (1 - pr), (k * 9 if not hit else -.25)); frog(P, 1., g, crown=u < b, squash=1. if hit else 0., t=t); P.pop()
    st.sheet(250, fr, ang=.8)
    if pr > 0: st.sheet(280, lambda P: stand(P, 1130, lambda P: (man(P, 'a8342a', 'b98a4a', 2.0, 1.4, 1.1, -.4, -.7, t), hat(P, 'crown', 0, -486, .6, .15))[0], k=.96 * out(pr), hang=None), ang=.7)
    rm = s.w(4, 'gestrichen') + .1
    if hit and u < rm + .8: p_ = out((u - b) / .18); st.sheet(115, lambda P: (P.push(1080, 262 - 700 * ss(rm, rm + .6, u), .3 + .7 * p_, -.10), words(P, ['bratsch!'], 0, 0, 112, struck=clamp((u - c4 - .7) / .8)), P.pop(), None)[3]); fly_pen(st, u, c4 + .7, c4 + 1.5, (880, 285), (1270, 235), t)
def hansel(st, s, u, t):
    c1, c2, c3 = (s.c(i) for i in range(1, 4)); m = s.c(0, 1) - .3; up = s.e(2) + .15; dn = up + 1.0; n = 0 if u < c2 - .2 else 1 if u < c3 - .3 else 2; cam, z = [((960, 530), 1.18), ((1180, 520), 1.6), ((1080, 520), 1.32)][n]; st.begin(cam, z + .012 * min(u, 10), t); house(st, t, ss(0, .7, u), wood_, (1812, 1840, ss(c1 + .3, c1 + .8, u))); st.sheet(200, lambda P: wood_(P, 5, True), 'near', ang=1.3)
    st.sheet(330, lambda P: (stand(P, 640, lambda P: child(P, True, t, .8), k=1.15, hang=(-10, 10), up=-5 * abs(math.sin(t * 3))), stand(P, 760, lambda P: child(P, False, t, .8), k=1.08, hang=(-10, 10), up=-5 * abs(math.sin(t * 3 + 1)))) and None)
    new = u > dn - .05; y = -760 * ss(up, up + .45, u) if not new else lower((u - dn) / .7); x = 1200 + 600 * (1 - ss(m, m + .8, u)); wig = .10 * math.sin(u * 11) * ss(s.c(3, 2) - .1, s.c(3, 2) + .3, u) * (1 - ss(s.e(3), s.e(3) + .5, u)); pn = ss(c1 + .9, c1 + 1.7, u); g = say(s, u, 'diva')
    st.sheet(260, lambda P: stand(P, x, lambda P: diva(P, 'plume' if new else 'scarf', 2.2, 1.3 + wig * 8, lerp(.9, 2.6, ss(m + .8, m + 1.2, u) * (1 - ss(c1, c1 + .4, u))), lerp(-.6, 2.9, ss(m + .8, m + 1.2, u) * (1 - ss(c1, c1 + .4, u))), -.7 if u < c1 else 0, .35 if n != 1 else .5, .6, g, t, '7d5a3c' if not new else '5b2a4a', tilt=wig), up=y), ang=.9)
    if u > m + .6: lb = 'die Mutter' if u < dn else 'die Stiefmutter'; ly = lower((u - m - .6) / .5) if u < dn else 0; st.sheet(130, lambda P: (P.push(850, 300 + ly, 1, wig * .6), words(P, [lb], 0, 0, 64, struck=pn if u < dn else 0), P.pop(), None)[3]); fly_pen(st, u, c1 + .9, c1 + 1.7, (730, 305), (980, 295), t)
def tellers(st, s, u, t):
    a = s.c(1) - .3; d_ = s.c(1, 2) - .3; w = s.c(2) - .2; m = s.c(2, 1) + .2; q = s.c(3); n = 0 if u < a else 1 if u < w else 2 if u < q - .3 else 3; cam, z = [((1080, 540), 1.25), ((960, 540), 1.12), ((1180, 520), 1.4), ((1180, 480), 1.75)][n]; st.begin(cam, z + .012 * min(u, 9), t); house(st, t, ss(0, .7, u), parlour, (1812, 1825, ss(m - .2, m + .3, u)) if u > w - .3 else None); go_ = ss(a, a + .7, u)
    go_ < 1 and (st.sheet(430, lambda P: (P.push(0, -760 * go_), stove(P), P.pop(), None)[3]), st.sheet(300, lambda P: stand(P, 1080 + 900 * go_, lambda P: granny(P, t), k=1.12, hang=None)))
    if u > a: st.sheet(300, lambda P: [stand(P, x - 1100 * (1 - out((u - a - .15 * i) / .9)) if u > a + .15 * i else -900, lambda P: girl(P, False, .5 if n > 1 else .3 * math.sin(t * .9 + i), 0, 2.0, 1.5, 1.1 - .3 * math.sin(t * 2.2 + i * 2), .4 - .5 * math.sin(t * 2.2 + i * 2), t, gw, hair=h_, lid=.1), hang=None) for i, (x, gw, h_) in enumerate(((520, GREEN, '7a4a2a'), (690, 'c98a4a', '3a2a20'), (860, '6a5a8a', '9a6a3a')))] and None, ang=.9)
    if u > d_: st.sheet(270, lambda P: stand(P, lerp(1130, 1130, 1) - 0, lambda P: girl(P, False, .8 if n > 1 else 0, say(s, u, 'kind') if n == 3 else (.4 * abs(math.sin(t * 9)) if w < u < m else 0), 2.0, 1.5, lerp(1.0, -.7, ss(q + .1, q + .6, u)), lerp(.3 + .4 * math.sin(t * 3), -1.1, ss(q + .1, q + .6, u)), t, 'c46a7a', hair='5a3a22'), up=lower((u - d_) / .7)), ang=.9)
    if n == 1: k1 = ss(s.c(1, 1) - .1, s.c(1, 1) + .3, u); k1 > 0 and st.sheet(140, lambda P: (words(P, ['Hassenpflug'], 690, 330 + lower(k1), 56), u > d_ + .4 and words(P, ['Dortchen Wild'], 1160, 330 + lower(clamp((u - d_ - .4) / .5)), 56), None)[2])
    if u > w: st.sheet(280, lambda P: stand(P, 1370 + 500 * (1 - out((u - w) / .9)), lambda P: man(P, '6a4a3a', '3a2a20', lerp(2.0, 2.5, ss(m, m + .4, u)), lerp(1.4, 2.7, ss(m, m + .4, u)), 1.1, 1.9 - .5 * math.sin(t * 8) * (u < m), -.8, t), hang=None), ang=.7)
    if u > m and u < q + 1.2: h_ = out((u - m) / .3); st.sheet(150, lambda P: (P.push(1250, 270, 1.1 * h_ + .001), P.form(S([(0, 60), (-70, -10), (-40, -58), (0, -28), (40, -58), (70, -10)]), RED, 14), P.text('1825', 0, 10, 44, 'fff3d9', 'OldStandard'), P.pop(), None)[4])
    if n == 3: k = ss(q - .3, q + .5, u) - ss(q + .7, q + 1.2, u); pen(st, 1420 + 120 * (1 - k), lerp(-420, 330, k), t)
def dark(P): P.fill(box(-240, -135, 2400, 1100), '4a4450'); P.form(box(-240, 700, 2400, 200), '3a3238', 12)
def book(P): P.form(box(850, 560, 230, 290, 5), '6a3a2c', 22, 5); P.form(box(1062, 566, 26, 278), 'e8dcb8', 6, 3); P.line(box(876, 588, 170, 234, 3), GOLD, 4); P.form(box(884, 610, 154, 122, 3), 'f0deb0', 5, 3); P.text('Kinder- und', 961, 656, 31); P.text('Haus-Märchen', 961, 694, 29); P.form(box(916, 752, 92, 54, 3), 'f0deb0', 4, 3); P.text('II.', 961, 794, 44, f='OldStandard')
def stayed(st, s, u, t):
    c1, c2 = s.c(1) - .4, s.c(2) - .4; n = 0 if u < c1 else 1 if u < c2 else 2; light = 1. if n == 0 else lerp(1., .5, ss(c1, c1 + 1., u)) if n == 1 else lerp(.5, .26, ss(c2, c2 + 1.2, u)); st.begin([(960, 530), (960, 540), (965, 600)][n], [1.14, 1.3, 1.45][n] + .012 * (u - (0, c1, c2)[n]), t, foot=light, amb=.35 + .65 * light); house(st, t, ss(0, .7, u), dark, None)
    if n == 0: a = s.c(0, 1); fl = s.e(0) + .3; y = lower((u - a + .4) / .7) + (1400 * max(u - fl, 0) ** 2); u > a - .4 and st.sheet(150, lambda P: (P.push(0, y), wires(P, (700, 1220), 330) if u < fl else None, words(P, ['Wie Kinder Schlachtens', 'mit einander gespielt haben'], 960, 430, 74, r=.25 * max(u - fl, 0), struck=clamp((u - s.c(0, 2) + .3) / 1.0)), P.pop(), None)[4]); fly_pen(st, u, s.c(0, 2) - .3, s.c(0, 2) + .7, (560, 395), (1370, 480), t)
    if n == 1: v = u - c1; fall = ss(s.w(1, 'tot') - .1, s.w(1, 'tot') + .7, u); hop = abs(math.sin(v * 4.6)) * (1 - fall); st.sheet(300, lambda P: (P.push(960 + 60 * math.sin(v * 2.3) * (1 - fall), 846 - 40 * hop, 1, (.14 * math.sin(v * 4.6)) * (1 - fall) + 1.45 * fall), diva(P, 'crown', 2.6 + .5 * math.sin(v * 5), 3.6, .5 - .5 * math.sin(v * 5), -.5, 0, .1 + .9 * fall, .9, 0, t), [(P.form(S([(sx * 46 - 30, -6), (sx * 46 - 16, -36), (sx * 46 + 16, -36), (sx * 46 + 52, -2), (sx * 46 + 48, 10), (sx * 46 - 28, 10)]), 'e0502a', 7, 3)) for sx in (-1, 1)], P.pop(), None)[4], ang=.9); st.sheet(298, lambda P: [P.fill(oval(960 + 60 * math.sin(v * 2.3) * (1 - fall) + sx * 46 + 1. * fall * 20, 846 - 40 * hop, 62, 34), 'ff5a1c', .55 * (1 - fall), 20) for sx in (-1, 1)] and None, plain=1, cast=0, edge=0, amb=1.4, foot=0)
    if n == 2: v = u - c2; st.sheet(300, book, 'book', ang=.8, amb=1.15, foot=1.5); e = s.e(2); k = ss(1.0, 2.4, v) - ss(e + .6, e + 1.9, u); pen(st, 1090 + 60 * (1 - k), lerp(-520, 500, k), t, .50, 220)
def end(st, s, u, t):
    c1, c2, c3 = (s.c(i) for i in range(1, 4)); n = 0 if u < c1 - .3 else 1 if u < c3 - .3 else 2; cam, z = [((960, 560), 1.12), ((960, 540), 1.12), ((830, 430), 1.9)][n]; st.begin(cam, z + .008 * min(u, 12), t); house(st, t, ss(0, .7, u), study, (1812, 1857, ss(.8, 1.3, u)))
    st.sheet(330, lambda P: (stand(P, 420, lambda P: granny(P, t), k=.96, hang=None), stand(P, 1260, lambda P: man(P, '3a4a63', '5a4632', look=-.4, t=t), hang=None), stand(P, 1430, lambda P: man(P, '6a4a3a', '3a2a20', 2.0, 1.4, 1.1, 1.9, -.5, t), hang=None)) and None)
    hat2 = s.e(3) + .35; g = say(s, u, 'diva'); drop = out((u - hat2) / .25) if u > hat2 else 0
    st.sheet(260, lambda P: (stand(P, 580, lambda P: child(P, True, t, .4), hang=(-10, 10)), stand(P, 680, lambda P: child(P, False, t, .4), hang=(-10, 10)), stand(P, 850, lambda P: diva(P, 'plume', 2.2, 1.2, lerp(.9, -.9, ss(c3 - .1, c3 + .3, u) * (1 - ss(hat2, hat2 + .3, u))), lerp(-.6, -1.6, ss(c3 - .1, c3 + .3, u) * (1 - ss(hat2, hat2 + .3, u))), 0, .35 + .6 * (u > hat2) * (1 - ss(hat2 + .5, hat2 + .8, u)), .5, g, t, '5b2a4a')), stand(P, 1060, lambda P: girl(P, False, -.3, t=t, gown='c46a7a')), stand(P, 1560, lambda P: frog(P, .9, t=t), hang=None)) and None, ang=.9)
    if u > hat2 - .4: st.sheet(250, lambda P: stand(P, 850, lambda P: hat(P, 'crown', 14, -648 - 420 * (1 - drop), .95, .12), hang=None))
    a = s.e(1) + .7; w = clamp((u - a) / .5); v = clamp((u - a - .7) / 1.0); y = lower((u - c1 + .3) / .7) if u > c1 - .3 else -900
    def f(P):
        P.push(0, y + 350); wires(P, (420, 1500), 190); slip(P, 960, 250, 1130, 170); fo = font('Fraktur', 62); tx = 'Die wahre Geschichte der Brüder Grimm'; W_ = fo.measureText(tx); x0 = 960 - W_ / 2; P.text(tx, 960, 290, 62); xa, xb = x0 + fo.measureText('Die '), x0 + fo.measureText('Die wahre'); w > 0 and P.line([(lerp(xa - 6, xb + 6, q), 272 + 5 * math.sin(q * 19)) for q in np.linspace(0, w, 8)], 'c81e1e', 9)
        if v > 0: P.c.save(); P.c.clipRect(skia.Rect.MakeLTRB(0, 100, xa - 60 + 380 * v, 400)); P.text('verbesserte', xa - 40, 222, 54, 'c81e1e', 'Pen', align=0.); P.c.restore()
        P.pop()
    n < 2 and st.sheet(118, f, ang=.6, amb=.55); n < 2 and (fly_pen(st, u, a, a + 1.7, (530, 620), (900, 565), t))
def credit(st, s, u, t):
    st.begin((960, 520), 1.06 + .008 * u, t); house(st, t, 1 - ss(0, .8, u), study, None); y = lower((u - .5) / .9) if u > .5 else -900; w = clamp((u - 2.0) / .5); v = clamp((u - 2.8) / .9)
    def f(P):
        P.push(0, y); wires(P, (640, 1280), 230); slip(P, 960, 460, 1160, 510); P.text('Ende', 780, 370, 150); w > 0 and P.line([(lerp(650, 920, q), 330 + 7 * math.sin(q * 17)) for q in np.linspace(0, w, 9)], 'c81e1e', 13)
        if v > 0: P.c.save(); P.c.clipRect(skia.Rect.MakeLTRB(940, 200, 960 + 460 * v, 460)); P.text('vorläufig', 1170, 366, 92, 'c81e1e', 'Pen'); P.c.restore()
        P.text('Von Uio und Claude', 960, 500, 72); P.text('由 Uio 和 Claude 制作', 960, 558, 38, f='NotoSerifSC', wt=600); P.text('Danke fürs Zuschauen', 960, 636, 54); P.text('谢谢观看', 960, 688, 38, f='NotoSerifSC', wt=600); P.pop()
    st.sheet(36, f, ang=.6, line=7., amb=.62); fly_pen(st, u, 2.0, 3.8, (660, 335), (1370, 345), t)
def strokes():
    """When the pen writes: (from, to). The band falls silent, and the paper scratches."""
    A = lambda k, f, d: (T[k].start + f(T[k]), T[k].start + f(T[k]) + d); return dict(mother=A('mother', lambda s: s.e(1) + .55, 1.), title=(T['title'].start + 2.5, T['title'].start + 4.), rapunzel=A('rapunzel', lambda s: s.e(2) + .45, 1.6), frog=A('frog', lambda s: s.c(4) + .7, .8), hansel=A('hansel', lambda s: s.c(1) + .9, .8), stayed=A('stayed', lambda s: s.c(0, 2) - .3, 1.), end=A('end', lambda s: s.e(1) + .7, 1.7), credit=(T['credit'].start + 2., T['credit'].start + 3.8))
SCENES = dict(mother=mother, title=title, brothers=brothers, rapunzel=rapunzel, frog=frog_, hansel=hansel, tellers=tellers, stayed=stayed, end=end, credit=credit); _s = {}
def heads(P, s, u, t):
    """The front row: children in the dark. The captions stand on their backs."""
    R = np.random.default_rng(8); jump = 26 * math.exp(-3 * max(u - s.w(2, 'bratsch') - .1, 0)) * abs(math.sin((u - s.w(2, 'bratsch')) * 11)) if s.id == 'frog' and u > s.w(2, 'bratsch') + .1 else 0; hush = 14 if s.id == 'stayed' and u > s.c(2) - .4 else 0; P.fill(box(-240, 972, 2400, 400), '0c0807')
    for i in range(15):
        x = -40 + 143 * i + R.uniform(-22, 22); w = R.uniform(40, 56); y = 966 + R.uniform(-14, 12) + 3.5 * math.sin(t * R.uniform(.5, 1.1) + 5 * i) - jump * R.uniform(.5, 1.2) + hush; lean = 5 * math.sin(t * R.uniform(.3, .7) + 3 * i); P.fill(oval(x + lean, y, w, w * 1.08), '0c0807'); P.fill(S([(x - w * 1.9, 1100), (x - w * 1.4, y + w * 1.5), (x + lean, y + w * .8), (x + w * 1.4, y + w * 1.5), (x + w * 1.9, 1100)]), '0c0807'); kind = i % 5
        if kind == 1: [P.fill(oval(x + lean + q * w * 1.15, y + 4, w * .3, w * .42), '0c0807') for q in (-1, 1)]
        if kind == 2: P.fill(S([(x + lean - w, y - w * .5), (x + lean - w * .2, y - w * 1.35), (x + lean + w * .8, y - w * 1.1), (x + lean + w * 1.3, y - w * .5)]), '0c0807')
        if kind == 4: P.fill(S([(x + lean - 6, y - w * .9), (x + lean - w * .7, y - w * 1.5), (x + lean, y - w * 1.15), (x + lean + w * .7, y - w * 1.5), (x + lean + 6, y - w * .9)]), '0c0807')
def picture(t, w=W, h=H):
    if (w, h) not in _s: _s[w, h] = Stage(w, h)
    st = _s[w, h]; s = at(t); u = t - s.start; SCENES[s.id](st, s, u, t); st.front = lambda P: heads(P, s, u, t); D = timeline()['duration']; return st.shot(round(t * FPS), fade=ss(0, .8, t) * (1 - ss(D - 1.2, D - .1, t)))
