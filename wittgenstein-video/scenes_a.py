"""Scenes from the poker to proposition seven. Each function draws one shot at t seconds after it starts."""
import math
import ink as I, cast as C
from ink import *
from cast import *

FLOOR = 860


# ---------- Room H3, by firelight ----------
def set_room(lit=1., bottle_=True, moon=True, dawn=0., poker_=True, curt=True):
    vgrad(-300, -300, W + 600, FLOOR + 300, '#5b3826', '#4a2c1e'); 
    if dawn: vgrad(-300, -300, W + 600, FLOOR + 300, '#b98a63', '#a5714e', dawn)
    for i in range(34): line([(-280 + i * 74, -300), (-280 + i * 74, FLOOR - 120)], 2, '#3a2218', .55, amp=0, raw=True)
    vgrad(-300, FLOOR - 126, W + 600, 126, '#3a2217', '#2c1a12'); line([(-300, FLOOR - 126), (W + 300, FLOOR - 126)], 5)
    vgrad(-300, FLOOR, W + 600, 600, '#6a4029', '#20120c'); line([(-300, FLOOR), (W + 300, FLOOR)], 6)
    if dawn: vgrad(-300, FLOOR, W + 600, 600, '#a06a44', '#5b3823', dawn)
    window(180, 170, 250, 400, '#1d2b42' if not dawn else '#f2c58e', moon)
    if curt:
        for x, s in ((96, 1), (392, 2)): curtain(x, 130, 130, 640, seed=s)
        line([(70, 126), (550, 126)], 12, '#b98a3c')
    fireplace(1290, FLOOR + 6, 1.12, lit)
    if bottle_: bottle(1480, 374, .24)
    # a clock and two books on the mantel
    shape([(1100, 372), (1100, 300), (1140, 262), (1180, 300), (1180, 372)], '#7a4a2a', 4); shape(ell(1140, 318, 25), '#f3e6cf', 3)
    line([(1140, 318), (1140, 300)], 3, 'line'); a = now * .1 + 2; line([(1140, 318), (1140 + 14 * math.cos(a), 318 + 14 * math.sin(a))], 3)
    if poker_: poker(1622, 660, math.pi / 2, .62)
def shade(k=1.): glow(1290, 780, 1300, '#ff9a4a', (.17 + .02 * noise(now * 6)) * k); vignette()
def vignette(a=.62):
    q = skia.Paint(Shader=skia.GradientShader.MakeRadial((W / 2, H * .46), 1180, [skia.Color(0, 0, 0, 0), skia.Color(6, 2, 0, int(60 * a)), skia.Color(6, 2, 0, int(255 * a))], [0, .55, 1])); I.c.drawRect(skia.Rect.MakeXYWH(-600, -600, 3200, 2400), q)
def audience(y=1010, k=1., n=9, x0=60, dx=225, skip=()):
    for i in range(n):
        if i not in skip: back_of_head(x0 + i * dx, y + 14 * math.sin(i * 2.3) + 2 * math.sin(now * 1.1 + i), k, i)

def flight(t, x, y, r=60, s=0): return x + r * (noise(t * 1.3, s) + .5 * noise(t * 3.1, s + 1)), y + r * .7 * (noise(t * 1.5, s + 2) + .5 * noise(t * 2.7, s + 3))

def room(S, t):
    k = lerp(1.02, 1.14, ease(t, 0, S.dur))
    with cam(k, lerp(960, 1010, ease(t, 2, S.dur)), lerp(540, 575, ease(t, 0, S.dur))):
        set_room(poker_=True)
        tk = S.talk(t, 1) if t > S.cue('talk') else 0
        person(700, 868, .96, 'popper', hands=((104, -262), (84, -248)), talk=tk, held=lambda x, y: shape([(x - 8, y - 56), (x + 58, y - 66), (x + 64, y + 14), (x - 2, y + 20)], '#f5ecd8', 3, smooth=False), seed=2)
        chair(960, 880, .98, 1, '#6d4a2f'); person(960, 880, .92, 'russell', sit=True, hands=((70, -270), (62, -262)), f=-1, seed=3)
        chair(1735, 890, 1., -1, '#7a3f2c'); person(1735, 886, .95, 'w', sit=True, f=-1, hands=((90, -262), (60, -250)), brow=.8 if t > S.cue('real') else .3, seed=1)
        shade()
        # the fly comes in from the window and settles on the poker
        a = S.cue('problems')
        if t < a:
            p, q = flight(t, 0, 0, 90); u = ease(t, 0, a); x, y = lerp(430, 1610, u) + p * (1 - u), lerp(420, 700, u) + q * (1 - u) - 160 * math.sin(u * 3.14); fly(x, y, .62, math.atan2(q, 60) * .4)
        else: fly(1622, 730, .62, -1.57, on=False, walk=1)
        audience(1050, 1.02)
    if t < 2.2: I.c.drawColor(col('#000000', 1 - ease(t, .3, 2.2), True))
    a = bump(t, 2.3, 8.2); text('25 October 1946', 110, 130, 42, '#fbf0da', a, 'ital', 'l', raw=True); text("Room H3, King's College", 110, 176, 28, '#e3c79a', a, 'serif', 'l', raw=True)

def poker_(S, t):
    pick, quote, throw = S.cue('picks'), S.line(2)[0], S.cue('threw')
    wave = ease(t, pick + .7, pick + 1.6)
    k = 1.22 + .1 * ease(t, quote - .3, quote + .5); sh = 9 * math.exp(-max(0, t - throw - .45) * 5) * (t > throw + .45); gone = t > throw + 1.0
    dslam = throw + 2.3; sh += 14 * math.exp(-max(0, t - dslam) * 7) * (t > dslam)
    with cam(k, 1150 + sh * math.sin(t * 70), 560 + sh * math.cos(t * 61)):
        set_room(poker_=t < pick + .5); 
        door(420, 866, 1.1, ease(t, throw + 1.3, throw + 1.9) * (1 - ease(t, dslam - .25, dslam))) if t > throw + .1 else None
        jump = pop(t, quote - .1, .3) if t > quote - .1 else 0
        past = t > throw + 1.45; person(820, 872, .98, 'popper', f=-1 if past else 1, hands=((86 + 20 * jump, -300 - 60 * jump), (84, -248 - 40 * jump)), talk=S.talk(t, 2) if t >= quote else 0, lean=-.06 - .12 * wave * (t < quote) - .15 * bump(t, throw + .8, throw + 1.45, .3), brow=-.8 * wave * (t < quote), mood=1.2 if t > quote + .4 else 0, seed=2, look_=1)
        fr = clamp((t - throw) / 1.7) if t > throw + .55 else 0; wx = lerp(1360, 470, ease(t, throw + .6, dslam - .35)); g = ease(t, dslam - .5, dslam - .3)
        ang = lerp(-1.1, -.5 + .75 * math.sin(t * 7.5) + .25 * math.sin(t * 11), wave)
        rise = ease(t, pick, pick + .6)
        hx, hy = lerp(96, 118 + 22 * math.sin(t * 7.5), wave), lerp(-215, -330 + 40 * math.sin(t * 7.5 + .8), rise)
        inhand = pick + .3 < t < throw + .1
        if g < 1: person(wx, 876, 1.02, 'w', f=-1, a=1 - g, hands=((84, -240), (hx, hy) if t < throw + .3 else (40, -190)), walk=(t - throw) * 11 if t > throw + .6 else None, lean=.05 + .08 * wave, brow=1, talk=S.talk(t) * (pick + 1 < t < S.line(1)[0] + .6) , held=(lambda x, y: poker(x, y, ang, .98, heat=.35)) if inhand else None, seed=1)
        if t >= throw + .1:
            u = clamp((t - throw - .1) / .45); poker(lerp(1240, 1060, u), lerp(560, 884, u * u), lerp(2.2, 9.4, u) if u < 1 else 9.4 + .05 * math.sin(t * 40) * math.exp(-(t - throw - .55) * 6), .98)
        shade()
        fx, fy = flight(t * 1.6, 1180, 330, 130, 4); fly(fx, fy, .6, .4 * noise(t * 3, 8))
        audience(1055, .98, 8, 330, 215)

def versions(S, t):
    """The same minute, three times over."""
    a = [S.line(0)[0] - .15, S.line(1)[0] - .15, S.line(2)[0] - .15]; end = S.line(3)[0] - .2
    ground('night')
    if t < end:
        for j in range(3):
            o = pop(t, a[j], .4)
            if o <= 0: continue
            x0 = 70 + j * 600; dim = 1.
            with at(x0 + 290, 480, o):
                fr = box(-280, -390, 560, 780)
                with clip(fr):
                    vgrad(-300, -400, 600, 660, '#5b3826', '#4a2c1e'); vgrad(-300, 250, 600, 200, '#6a4029', '#38200f'); line([(-300, 250), (300, 250)], 5)
                    u = t - a[j]
                    if j == 0:
                        door(-150, 256, .98, .75); person(lerp(150, 10, ease(u, .3, 4)), 266, .92, 'w', f=-1, walk=u * 5, hands=((70, -330), (62, -300)), lean=.12, brow=-.5, seed=1)
                        text('shh', 110, -250, 34, '#e3c79a', bump(u, .5, 3), 'ital', raw=True)
                    if j == 1:
                        chair(170, 262, .8, -1); person(-130, 262, .92, 'popper', talk=S.talk(t, 1), mood=1, hands=((96, -300 + 12 * math.sin(t * 5)), (76, -250)), seed=2); 
                        line(ell(166, 90, 88, 130), 4, '#e3c79a', .8, dash=(12, 12), closed=True, amp=0, raw=True)
                    if j == 2:
                        cold = ease(t, S.cue('cold') - .15, S.cue('cold') + .15)
                        glow(0, -60, 330, '#ff6a20' if cold < .5 else '#7fc4e8', .55 * abs(1 - 2 * cold)); poker(-190, 60, -.42, 1.35, heat=1 - cold)
                        if cold > .5: 
                            for i in range(6): line([(-30 + i * 34, -10 - i * 15 + 24), (-30 + i * 34, 20 - i * 15 + 24 + 14 * rnd(i, 3))], 6, '#bfe6f5', raw=True)
                shape(fr, None, 9, '#d8b98a', smooth=False, seed=j)
            text(['Witness A', 'Witness B', 'Witnesses C and D'][j], x0 + 290, 912 - 0, 30, '#e3c79a', o, 'ital', raw=True) if o > .9 else None
    else:
        u = t - end; vgrad(0, 0, W, H, '#5b3826', '#2a180f'); glow(960, 1000, 1000, '#ff9a4a', .2)
        things = ['poker', 'umbrella', 'spoon', 'q', 'hot', 'duck', 'poker2']
        for i in range(7):
            x = 160 + i * 266; y = 900 + 18 * math.sin(i * 2); f = 1 if i % 2 == 0 else -1
            person(x, y + 190, 1.08, crowd(i), f=f, brow=.6 * math.sin(i), talk=.7 * abs(math.sin(t * 9 + i * 2)) * (math.sin(t * 2.2 + i * 1.7) > 0), hands=((90, -300 - 30 * math.sin(t * 5 + i)), (60, -250)), seed=10 + i)
            o = pop(t, end + .15 + i * .2, .4)
            if o > 0:
                bx, by = x + 6, 248 + 34 * (i % 2)
                with at(bx, by, o):
                    shape(ell(0, 0, 122, 100, 13), '#fff6e2', 5, raw=True); shape(ell(-8 * f, 122, 17, 13, 8), '#fff6e2', 4, raw=True); shape(ell(0, 152, 9, 7, 7), '#fff6e2', 3.5, raw=True)
                    n = things[i]
                    if n in ('poker', 'poker2'): poker(-58, 34 if n == 'poker' else -30, -.5 if n == 'poker' else .5, .46)
                    if n == 'hot': poker(-58, 34, -.5, .46, heat=1)
                    if n == 'umbrella': shape(arc(0, 0, 66, math.pi, math.tau, 9) + [(33, -12), (0, 0), (-33, -12)], '#3f6f7f', 4, smooth=False); line([(0, 0), (0, 52), (12, 62), (22, 50)], 5)
                    if n == 'spoon': line([(-50, 40), (20, -14)], 9); shape(ell(38, -28, 30, 19, rot=-.65), '#aab4b8', 4)
                    if n == 'q': text('?', 0, 44, 120, '#8d2f2a', f='bold', raw=True)
                    if n == 'duck': duck_rabbit(8, -10, .24, w=14)
        vignette(.5)

def title(S, t):
    ground(); glow(1380, 520, 900, '#c9713a', .22)
    n = S.line(1)[0]; q1 = S.cue('connect')
    a = 1 - ease(t, n - .5, n)
    if a > 0:
        with at(a=a) if a < 1 else at():
            text('poker', 560, 540, 128, f='serif', prog=ramp(t, .5, 1.1)); poker(1180, 610, -.42, 1.25 * max(.01, pop(t, .7)), heat=.7)
            u = ease(t, q1 - .2, q1 + 1.4)
            line([(770, 505), (900, 455), (1030, 560), (1150, 505)], 5, '#ef7a2c', prog=u, dash=None, raw=True)
            text('?', 960, 430, 90, '#ef7a2c', ease(t, q1 + 1, q1 + 1.5), 'ital', raw=True)
    b = ease(t, n - .1, n + 1.2)
    if b > 0:
        picture('portrait1930', 1440, lerp(520, 505, b), 700, a=b, frame=0, zoom=lerp(1.02, 1.07, ease(t, n, S.dur)), py=.3, melt=(150, 120, 230, 260))
        e = S.line(1)[1] + .35
        text('The Fly in the Bottle', 140, 460, 98, f='serif', al='l', a=ease(t, e, e + .7)); text('瓶中之蝇', 146, 560, 60, '#efc877', f='zh', al='l', a=ease(t, e + .3, e + 1), raw=True)
        text('Ludwig Wittgenstein, 1889–1951', 146, 650, 38, 'soft', f='ital', al='l', a=ease(t, e + .6, e + 1.3))
        u = ease(t, e + .9, e + 2.2); w_ = max(0, t - e - 2.2); x = lerp(1010, 640, u) + min(w_, 1.2) * 60
        fly(x, lerp(200, 373, u) + 40 * math.sin(u * 9) * (1 - u), .95, lerp(2.8, 0, u), on=u < 1, a=ease(t, e + .9, e + 1.1), walk=w_ < 1.2)


# ---------- the ruled world ----------
def rule(n, name, a=1.):
    """The section mark, numbered like the Tractatus."""
    line([(90, 104), (90 + 330 * a, 104)], 2, 'soft', a, amp=0); text(n, 90, 88, 40, 'accent', a, 'serif', 'l'); text(name, 90 + tw(n, 40) + 22, 86, 28, 'soft', a, 'ital', 'l')
def grid(a=.12, step=60, ox=0):
    for i in range(-1, W // step + 2): line([(i * step + ox, 0), (i * step + ox, H)], 1, 'soft', a, amp=0)
    for i in range(H // step + 1): line([(0, i * step), (W, i * step)], 1, 'soft', a, amp=0)

def vienna(S, t):
    ground(); grid(.07); p = S.cue('grand') - .25; b = S.cue('brahms') - .2; f = S.line(1)[0]
    o = 1 - ease(t, f - .3, f + .2)
    if o > 0:
        picture('infant', 640, 515, 480, a=ease(t, .3, 1.2) * o, r=-.025, zoom=lerp(1, 1.06, t / 8), py=.35)
        text('Vienna', 1010, 420, 110, f='light', al='l', a=ease(t, 1.2, 2) * o); text('26 April 1889', 1016, 490, 40, 'soft', f='ital', al='l', a=ease(t, 1.6, 2.4) * o)
        y = S.cue('youngest')
        for i in range(9):
            k = pop(t, y + i * .09); 
            if k > 0: person(1050 + i * 84, 780, .4 * lerp(1.0, .52, i / 8) * k, dict(LOOKS['w'], coat='#5a6670') if i < 8 else 'w', a=o, seed=20 + i)
    if t > f - .3:
        a = ease(t, f - .1, f + .7); picture('music_room', 960, 500, 1120, a=a, zoom=lerp(1.04, 1.12, ease(t, f, S.dur)), px=.25, py=.75)
        for i in range(7):
            u = clamp((t - p - i * .16) / .32); 
            if u > 0:
                land = p + i * .16 + .32; sq = 1 - .18 * math.exp(-max(0, t - land) * 9) * abs(math.cos((t - land) * 22)) if t > land else 1
                with at(300 + i * 222, 868, 1): I.c.scale(1, sq); piano(0, lerp(-1000, 0, u * u), .66)
        if t > b:
            # Brahms: a beard with a cigar
            with at(1500, lerp(1300, 885, pop(t, b, .5)), 1.05, 0, -1):
                L = dict(LOOKS['keynes'], hat=False, tache=False, hair='#d9d6cc', coat='#3a3f46', fat=1.35, wide=1.2, tie=None); person(0, 0, 1, L, hands=((60, -170), (90, -300)), seed=40)
                shape([(-34, -440), (-30, -380), (-14, -330), (14, -312), (40, -334), (56, -388), (52, -420), (36, -408), (10, -404), (-12, -430)], '#e6e3d8', 4); line([(50, -412), (88, -404)], 9, '#8a5a3a'); dot(90, -404, 5, '#d9452c')
    rule('1', 'The world he was born into', ease(t, .2, 1))

def brothers(S, t):
    ground(); grid(.07); d = S.cue('three'); m = S.line(1)[0]; e = S.cue('ten') - .4
    a = 1 - ease(t, m + 1.9, m + 2.5) 
    # five candles for five brothers
    if t < e:
        k = 1 - ease(t, e - .5, e)
        picture('siblings', 960, 330, 760, a=ease(t, .1, .9) * k, frame=12)
        for i in range(5):
            x = 560 + i * 200; out_ = i in (0, 1, 2) and t > d + .5 + i * .75; tt = t - (d + .5 + i * .75)
            shape(box(x - 17, 740, 34, 130), '#d9d6cc', 4, smooth=False, a=k); line([(x, 740), (x, 722)], 4, a=k); shape(ell(x, 876, 52, 11), '#6d7880', 4, a=k)
            if not out_:
                fl = [(x - 13, 712), (x - 9 + 3 * noise(t * 5, i), 690), (x + 5 * noise(t * 6, i + 9), 662), (x + 11, 692), (x + 12, 714), (x, 724)]
                shape(fl, '#ffd58a', 0, raw=True, a=k); glow(x, 695, 130 if i < 4 or t < S.cue('ordinary') else 210, '#ffb54a', .5 * k)
            elif tt < 5: line([(x + 10 * math.sin(j * .9 + t * 1.4) * j / 8, 716 - j * 14 * min(1, tt)) for j in range(9)], 3, 'soft', .6 * (1 - tt / 5) * k)
    if t > e - .2:
        # the sewing machine, stick by stick
        q = S.line(2)[0]; u = t - e
        sticks = [[(-330, 0), (330, 0)], [(-330, 34), (330, 34)], [(-330, 0), (-330, 34)], [(330, 0), (330, 34)], [(170, 0), (170, -300)], [(250, 0), (250, -340)], [(250, -340), (-210, -340)], [(170, -270), (-210, -270)], [(-210, -340), (-210, -170)], [(-150, -270), (-150, -200)], [(-210, -170), (-150, -200)], [(170, -150), (250, -200)], [(-280, 34), (-300, 110)], [(280, 34), (300, 110)]]
        with at(960, 640, 1.15):
            for i, s in enumerate(sticks): line(s, 15, prog=ramp(u, .2 + i * .14, .55 + i * .14), smooth=False, seed=i); line(s, 8, '#b98f5e', prog=ramp(u, .2 + i * .14, .55 + i * .14), smooth=False, seed=i)
            go = ease(u, 2.4, 2.9); ph = u * 9 * go
            line(ell(300, -230, 74), 9, closed=True, prog=ramp(u, 1.8, 2.4)); 
            if go: [line([(300, -230), (300 + 74 * math.cos(ph + j * 2.09), -230 + 74 * math.sin(ph + j * 2.09))], 5) for j in range(3)]
            ny = 26 * math.sin(ph * 1.5) * go
            if u > 2: line([(-180, -200 + ny), (-180, -30 + ny)], 6, 'accent'); dot(-180, -34 + ny, 5, 'accent')
            if go: line([(-180 - i * 26 - (ph * 4) % 26, -6 + (5 if i % 2 else 0)) for i in range(8)], 4, 'accent')
        with at(1560, 890, .78): person(0, 0, .8, 'w', f=-1, hands=((84, -230), (70, -210)), mood=1.3, seed=1, a=ease(u, .5, 1))

def kite(S, t):
    ground(); p = S.cue('patented') - .3; n = S.line(1)[0]; h = S.line(2)[0]
    if t < p:
        fillrect(0, 0, W, H, 'bg', 0); picture('kite', 560, 470, 760, a=ease(t, 0, .6), r=-.02)
        k = ease(t, .4, 1.4); shape([(900, 1100), (900, 900), (1200, 850), (1550, 872), (1960, 820), (1960, 1100)], '#2c3a40', 5)
        kx, ky = 1620 + 60 * noise(t * .8), 250 + 40 * noise(t * 1.1, 3); lift = 40 + 30 * noise(t * 1.6, 5)
        line([(1300, 700 - lift), (1440, 520), (kx, ky)], 3, a=k)
        with at(kx, ky, 1.1, -.25 + .12 * noise(t * 1.3, 8), a=k):
            shape([(-150, -60), (-20, -90), (150, -70), (120, 0), (150, 70), (-20, 90), (-150, 60), (-120, 0)], '#d9d6cc', 5, smooth=False); line([(-150, -60), (150, 70)], 4); line([(150, -70), (-150, 60)], 4); line([(-60, -84), (-60, 84)], 4)
        person(1270, 878 - lift, .7, 'w', hands=((60, -350), (46, -330)), lean=-.12, walk=t * 9, brow=-1, seed=1, a=k)
    elif t < h - .1:
        k = ease(t, p, p + .4); sp = (t - p) ** 1.5 * 3.2; cx, cy = 960, 470; z = ease(t, n + .8, h)
        with cam(1 + 2.2 * z ** 2, 960, lerp(540, 475, z)):
            grid(.12)
            for j in range(2):
                a = sp + j * math.pi
                with at(cx, cy, k, a):
                    shape([(20, -18), (140, -50), (330, -30), (372, -14), (372, 16), (300, 22), (130, 26), (20, 18)], '#8a969c', 6); line([(60, -4), (366, 0)], 3, 'accent')
                    fl = 70 + 24 * noise(t * 20, j); shape([(360, 12), (374, 12), (374, 30 + fl), (367, 60 + fl), (358, 30 + fl)], '#ff7a2c', 0, raw=True, amp=0); glow(367, 50, 90, '#ff7a2c', .6)
            line(ell(cx, cy, 392, n=40), 2, 'soft', .6 * k, closed=True, dash=(10, 12), amp=0)
            shape(ell(cx, cy, 46 * k), '#4a5862', 6); dot(cx, cy, 14 + 30 * z, '#05080b', raw=True)
            text('Patent 27,087', 1420, 780, 34, 'soft', k * (1 - z), 'ital'); text('1911', 1420, 826, 34, 'soft', k * (1 - z), 'ital')
            e = ease(t, S.cue('mathematics') - .2, S.cue('mathematics') + .4) * (1 - z)
            for i, s in enumerate(['v = ωr', 'T = ½ρAv²', '∂²φ/∂x² = 0', '1 + 1 = 2 ?', '∀x (x = x)', '{x : x ∉ x}']): text(s, [330, 1560, 350, 1540, 300, 1600][i], [250, 230, 700, 660, 480, 440][i], 46, 'text' if i < 3 else 'accent', e if i < 3 else ease(t, S.cue('foundations') - .4, S.cue('foundations')) * (1 - z), 'ital')
    else:
        u = t - h + .1
        for i in range(16, -1, -1):
            r = 1250 * .8 ** ((i - (u * 3.0) % 1)); al = clamp(r / 80); line(ell(960, 470, r, r * .92, 30, rot=i * .4), 3, 'line', .55 * min(1, al), closed=True)
            for j in range(9):
                a = j * math.tau / 9 + (i - int(u * 3)) * .37 + u * .5
                if r < 1100: text('01∀∃⊃¬∈φ∅'[(j * 5 + (i - int(u * 3)) * 3) % 9], 960 + r * .93 * math.cos(a), 470 + r * .85 * math.sin(a), max(6, r * .1), 'soft', .8 * min(1, al))
        dot(960, 470, 46, '#05080b', raw=True)
        s = 1.1 * .55 ** u
        with at(960 + 130 * s * math.cos(u * 2), 470 + 130 * s * math.sin(u * 2), s, u * 2.2): person(0, 250, 1, 'w', hands=((110, -420), (-90, -400)), walk=t * 12, brow=-1.2, talk=.8, bends=(1, -1), seed=1)

def study(lit=1.):
    ground(); vgrad(-200, -200, W + 400, FLOOR + 200, '#24323c', '#1d2830'); vgrad(-200, FLOOR, W + 400, 500, '#141c22', '#0d1318'); line([(-200, FLOOR), (W + 200, FLOOR)], 4)
    for r in range(4):
        y = 250 + r * 130; line([(700, y), (1180, y)], 6)
        x = 712
        for i in range(22):
            w_ = 14 + rnd(r, i) * 12; h_ = 70 + rnd(r, i, 2) * 36
            if x + w_ > 1172: break
            shape(box(x, y - h_, w_, h_), ['#5a4a40', '#7a7a70', '#3d4a52', '#8a8272'][int(rnd(r, i, 3) * 4)], 2.5, smooth=False, amp=0); x += w_ + 2
    line([(700, 130), (700, 650), (1180, 650), (1180, 130), (700, 130)], 6, smooth=False)
    curtain(1660, 110, 190, 760, '#5a6a74', seed=4)

def rhino_(S, t):
    r = S.cue('rhinoceros'); ref = S.line(2)[0]; lk = S.cue('looked'); wr = S.line(4)[0]; no2 = S.cue('rhinoceros', 1)
    study(); door(270, 866, 1.05, ease(t, S.cue('turned') - .3, S.cue('turned') + .3) * (1 - ease(t, 5.4, 5.9)))
    wx = lerp(270, 620, ease(t, S.cue('turned') + .2, S.cue('turned') + 2)); walking = S.cue('turned') + .2 < t < S.cue('turned') + 2
    bend = ease(t, lk - .1, lk + .4) * (1 - ease(t, no2 + .9, no2 + 1.4))
    # the rhinoceros crosses the room behind Russell while he looks under the desk
    cross = ramp(t, lk + .5, no2 + .55)
    if 0 < cross < 1 or t >= no2 + .55: 
        x = lerp(760, 1990, cross)
        if cross < 1: rhino(x, 868, .78, 1, walk=t * 6); curtain(1660, 110, 190, 760, '#5a6a74', seed=4); vgrad(1880, 0, 40, FLOOR, '#24323c', '#1d2830')
    # what the word brings to mind
    o = bump(t, r - .3, lk + .1, .4)
    if o > 0: 
        with at(1030, 300, 1, a=o):
            for q in ((330, 175, 26), (385, 235, 15)): shape(ell(q[0], q[1], q[2], q[2] * .8, 10), '#e8e4d6', 4, raw=True)
            shape(ell(0, 0, 330, 200, 18), '#e8e4d6', 5, raw=True); I.look('paper'); rhino(-14, 128, .82, 1, w=6); text('?', 0, 50, 190, 'accent', ease(t, ref - .1, ref + .2), 'bold'); I.look('cool')
    if t > S.cue('turned') - .3:
        refuse = t > ref; fold = ease(t, ref - .2, ref + .2)
        person(wx, 872, 1.02, 'w', hands=((lerp(52, 36, fold), lerp(-196, -290, fold)), (lerp(-14, 78, fold), lerp(-186, -276, fold))), walk=t * 9 if walking else None, brow=.4 + fold * .8, seed=1, tilt=(.09 * math.sin((t - ref) * 13) if ref < t < ref + 1 or S.line(3)[1] - 1 < t < S.line(3)[1] else 0))
    person(1540, 872, 1.02, 'russell', f=-1, lean=bend * 1.15, hands=((96, -250 + 80 * bend), (80, -240 + 60 * bend)), brow=-.8 if t > no2 else .2, talk=S.talk(t, 1) * (t > S.cue('admit')), seed=3)
    desk(1330, 880, 430); shape(box(1200, 652, 110, 20), '#8a8272', 3, smooth=False); shape(box(1210, 634, 96, 18), '#5a4a40', 3, smooth=False)
    if t > wr - .3:
        a = ease(t, wr - .3, wr + .2); fillrect(0, 0, W, H, '#0c1218', .72 * a)
        with at(960, lerp(620, 470, a), 1, -.02, a=a):
            shape(box(-560, -230, 1120, 440), '#e8e4d6', 4, '#0c1218', smooth=False, raw=True); text('2 November 1911', 490, -150, 32, '#6d7880', f='ital', al='r', raw=True)
            text('My German engineer,', -480, -30, 66, '#1c2730', f='ital', al='l', prog=ramp(t, wr, wr + 1.1), raw=True); text('I think, is a fool.', -480, 70, 66, '#1c2730', f='ital', al='l', prog=ramp(t, S.cue('think') - .1, S.cue('fool') + .4), raw=True)
            text('B. R.', 480, 160, 40, '#1c2730', f='ital', al='r', a=ease(t, S.cue('fool') + .4, S.cue('fool') + .9), raw=True)
    rule('2', 'The rhinoceros', ease(t, .2, 1))

def hippo(S, t):
    ground(); grid(.07); h = S.cue('hippopotamus'); s = S.line(1)[0]
    k = 1 - ease(t, s - .2, s + .2)
    if k > 0:
        m = ease(t, h - .1, h + .7); w_ = .06 * math.sin(m * math.pi * 3) * (1 - m)
        with at(960, 720, 1.5 + w_, a=k): rhino(-20, 0, 1, hippo=m, w=5, blink=(t % 3.1) < .12)
        yr = lerp(1911, 1951, ease(t, .3, h - .2)); text(str(int(yr)), 960, 220, 90, 'text', k, 'light')
        text('Russell’s letter', 480, 212, 34, 'soft', k * (1 - ease(t, 1, 2)), 'ital'); text('Russell’s obituary of him', 1440, 212, 34, 'soft', k * ease(t, h - .6, h), 'ital')
    if t > s - .2:
        a = ease(t, s, s + .5); b = S.cue('step') - .15; u = ease(t, b, b + .7)
        for i, (x, y, w_) in enumerate(((120, 870, 460), (580, 800, 200), (780, 730, 200))): shape([(x, 1200), (x, y), (x + w_, y), (x + w_, 1200)], '#33424c', 5, smooth=False, a=a)
        shape([(980, 1200), (980, 450), (1500, 450), (1500, 1200)], '#41525d', 5, smooth=False, a=a)
        text('philosophy', 1240, 520, 40, 'soft', a, 'ital')
        person(270, 874, .72, 'russell', talk=S.talk(t, 1), hands=((96, -300), (70, -240)), a=a, seed=3); person(440, 874, .7, 'sister', f=-1, a=a, seed=5, brow=-.6)
        x = lerp(800, 1130, u); y = lerp(736, 456, math.sin(u * 1.5708) if u < 1 else 1) 
        person(x, y, .74, 'w', walk=t * 7 if t < b - .4 else (1.2 if u < 1 else None), hands=((90, -300 - 80 * math.sin(u * 3.14)), (40, -200)), seed=1, a=a)
        if u >= 1: [line([(1130 + d * 60, 450 - 6), (1130 + d * 100, 450 - 30)], 5, 'accent', 1 - ease(t, b + .7, b + 1.3)) for d in (-1, 1)]

def war(S, t):
    ground(); p = S.line(1)[0]
    for i in range(6):
        x = 1050 + 800 * rnd(i, 51); f = max(0, math.sin(t * .8 + i * 1.9)) ** 14; glow(x, 640, 420, '#e8d9b8', .45 * f)
    shape([(-50, 1200), (-50, 640), (260, 610), (520, 660), (760, 622), (1060, 668), (1400, 626), (1700, 664), (1980, 630), (1980, 1200)], '#121a20', 4)
    for i in range(9):
        x = 60 + i * 230; line([(x, 700), (x + 14, 590)], 6, a=.7); line([(x + 14, 600), (x + 90, 625 + 12 * math.sin(i)), (x + 150, 640), (x + 238, 598)], 2.4, a=.55)
    shape([(-50, 1200), (-50, 800), (500, 790), (620, 880), (1330, 890), (1450, 790), (1980, 800), (1980, 1200)], '#25323a', 5, smooth=False)
    person(960, 892, .95, dict(LOOKS['w'], coat='#6b7168', leg='#4a5048', shirt='#6b7168', cap=True, curl=False), sit=False, hands=((92, -268), (70 + 8 * math.sin(t * 9) * (t > S.cue('notebook')), -262)), tilt=.16, seed=1, held=None, a=ease(t, .2, 1))
    b = pop(t, S.cue('notebook') - .3)
    if b: 
        with at(1062, 640, b, .12): shape(box(-36, -26, 74, 54), '#d9d6cc', 4, smooth=False); [line([(-26, -12 + i * 12), (24, -12 + i * 12)], 2, '#1c2730', raw=True, prog=ramp(t, p + i * .6, p + i * .6 + .6)) for i in range(3)]
    picture('army', 360, 440, 380, a=ease(t, 1.2, 2.2) * (1 - ease(t, p - .3, p + .3)), r=-.03, crop=(.02, .02, .98, .8))
    text('1914–1918', 1560, 330, 80, 'text', ease(t, .5, 1.4) * (1 - ease(t, p - .3, p + .3)), 'light')
    if t > p:
        a = ease(t, p, p + .7); o = pop(t, S.cue('toys') - .2)
        with at(1500, 380, 1, a=a):
            shape(box(-300, -210, 600, 420), '#e8e4d6', 4, '#0c1218', smooth=False, raw=True); text('Paris', -250, -140, 44, '#1c2730', f='ital', al='l', raw=True); [line([(-250, -100 + i * 30), (250 - 60 * (i % 3 == 2), -100 + i * 30)], 3, '#8a969c', raw=True, prog=ramp(t, p + .3 + i * .15, p + .8 + i * .15)) for i in range(4)]
            if o: 
                with at(0, 120, o): look_ = I.world; I.look('paper'); car(-120, 40, .75, 1, '#d9452c'); car(130, 40, .75, -1, '#5a6a74'); I.look(look_)
    rule('3', 'The picture', ease(t, .2, 1))

def court(S, t):
    ground(); grid(.08); a = [S.cue('toy') - .1, S.cue('doll') - .1, S.cue('order') - .4]; w_ = S.cue('it') - .1; th = S.line(1)[0]
    shape([(260, 800), (1660, 800), (1800, 900), (120, 900)], '#33424c', 5, smooth=False)
    m = ease(t, a[2], a[2] + 1.0); cr = t > a[2] + 1.0; jolt = math.exp(-(t - a[2] - 1) * 5) * 10 * math.sin(t * 60) if cr else 0
    ax, bx = lerp(520, 780, m), lerp(1340, 1075, m)
    # the real street, drawn as a projection above
    for (x, k) in ((ax, ease(t, a[0] + .4, a[0] + 1.1)), (bx, ease(t, a[0] + .4, a[0] + 1.1)), (1450, ease(t, a[1] + .3, a[1] + .9))):
        X = 960 + (x - 960) * 1.35
        for d in (-90, 90): line([(x + d * .5, 760), (X + d * 1.2, 540)], 2, 'accent', .8, prog=k, amp=0, dash=None)
    k = ease(t, a[0] + .7, a[0] + 1.3); 
    line([(100, 545), (1820, 545)], 3, 'soft', k, amp=0)
    car(960 + (ax - 960) * 1.35, 540 + jolt * .4, 1.45, 1, a=k, lines=True); car(960 + (bx - 960) * 1.35, 540, 1.45, -1, a=k, lines=True); doll(960 + (1450 - 960) * 1.35, 540, 1.7, a=ease(t, a[1] + .5, a[1] + 1), lines=True)
    car(ax, 850 + jolt * .3, .8 * max(.01, pop(t, a[0] - .3)), 1, '#d9452c'); car(bx, 850, .8 * max(.01, pop(t, a[0] - .15)), -1, '#8a969c'); doll(1450, 855, .95 * max(.01, pop(t, a[1])), fill='#8a969c')
    if t > w_: text('It was like this.', 960, 250, 84, 'text', ease(t, w_, w_ + .4) * (1 - ease(t, th - .2, th + .2)), 'ital')
    if t > th: text('sentence', 960, 250, 110, 'text', ease(t, th + .3, th + .8), 'serif'); line([(730, 285), (1190, 285)], 4, 'accent', prog=ramp(t, S.cue('sentence') - .2, S.cue('sentence') + .4), amp=0)
    if cr and t < a[2] + 1.6: [line([(927 + 50 * math.cos(g), 780 + 40 * math.sin(g)), (927 + 100 * math.cos(g), 780 + 80 * math.sin(g))], 6, 'accent') for g in (3.6, 4.2, 4.8, 5.4)]

def picture_(S, t):
    ground(); grid(.1); rule('4', 'The sentence', ease(t, 0, .6)); f = S.cue('not') - .1; L = S.line(3)[0]; tr = S.cue('true') - .1; fa = S.cue('false') - .1
    words = [('The fly', 430, S.cue('fly')), ('is on', 850, S.cue('is')), ('the poker.', 1300, S.cue('poker'))]; off = ease(t, f, f + .9)
    fr = box(420, 430, 1080, 400); shape(fr, '#101820', 6, smooth=False, a=ease(t, 0, .4)); poker(640, 730, -.18, 2.1); px, py = 960, 648
    u = max(0, t - f); fx, fy = (px, py) if u <= 0 else (lerp(px, 1330, off) + 40 * noise(u * 2) * off, lerp(py, 520, off) + 30 * noise(u * 2.4, 5) * off)
    fly(fx, fy, 1.9, -.18 if u <= 0 else -.4 + .4 * noise(u * 2, 9), on=u > 0)
    tg = [(fx, fy - 40), ((fx + 980) / 2, (fy + 690) / 2), (1120, 640)]
    for i, (s, x, c0) in enumerate(words):
        k = ease(t, c0 - .1, c0 + .2); ww = tw(s, 72) + 60; shape(box(x - ww / 2, 215, ww, 110), '#22303a', 4, smooth=False, a=k); text(s, x, 293, 72, 'text', k)
        broken = off if i == 1 else 0; ln = [(x, 327), tg[i]]
        line(ln, 3.5, 'accent', ease(t, c0 + .3, c0 + .4) * (1 - .85 * broken), prog=ramp(t, c0 + .3, c0 + .9), amp=0)
        if ramp(t, c0 + .3, c0 + .9) >= 1 and not broken: dot(*tg[i], 7, 'accent')
    for s, t0, t1, cl in (('TRUE', tr, f, 'text'), ('FALSE', fa, L - .1, 'accent')):
        k = pop(t, t0, .3)
        if k and t < t1:
            with at(1660, 640, k, -.12): shape(box(-140, -58, 280, 116), None, 7, cl, smooth=False); text(s, 0, 24, 68, cl, f='bold')
    if t > L: 
        a = ease(t, L - .1, L + .4); line(ell(960, 520, 830, 400, 30), 3, 'accent', a, closed=True, dash=(14, 12), amp=0)

def limits(S, t):
    ground(); rule('5', 'The limits', ease(t, 0, .6)); a = ease(t, 0, 1); r = 330; gd, bt, wh = S.cue('good'), S.cue('beautiful'), S.cue('why'); sh = S.cue('show'); m = S.cue('mattered')
    k = lerp(1, .8, ease(t, 0, S.dur))
    with cam(1 / k * .85, 960, 500):
        glow(960, 470, 1050, '#e8d9b8', .06 + .26 * ease(t, sh - .5, sh + 1.5) + .12 * ease(t, m, m + 1))
        for i in range(90):
            an, d = rnd(i, 81) * math.tau, 380 + rnd(i, 82) * 760; dot(960 + d * 1.3 * math.cos(an), 470 + d * .75 * math.sin(an), 1.5 + 2 * rnd(i, 83), 'text', a * (.25 + .6 * ease(t, sh, sh + 2)) * (.6 + .4 * math.sin(t * 2 + i)))
        with clip(ell(960, 470, r, n=24), True):
            fillrect(960 - r, 470 - r, 2 * r, 2 * r, '#1d2932', 1)
            for i in range(-6, 7): line([(960 + i * 55, 470 - r), (960 + i * 55, 470 + r)], 1.5, 'soft', .4, amp=0); line([(960 - r, 470 + i * 55), (960 + r, 470 + i * 55)], 1.5, 'soft', .4, amp=0)
            car(850, 420, .7); doll(1060, 560, .8, fill='#8a969c'); poker(800, 590, -.3, .7); piano(1090, 350, .5); fly(1000, 480, .8, on=False); doll(980, 330, .5, fill='#8a969c')
        line(ell(960, 470, r, n=24), 6, 'line', closed=True, prog=a)
        text('what can be said', 960, 850, 34, 'soft', ease(t, .5, 1.2), 'ital')
    for s, x, y, t0 in (('good', 300, 330, gd), ('beautiful', 1610, 300, bt), ('why anything?', 1560, 740, wh)):
        q = ease(t, t0 - .15, t0 + .5); g = ease(t, sh - .8, sh); text(s, x, y, 64, 'text', q * (1 - g) + 0, 'ital')
        glow(x, y - 20, 190, '#ffe3ad', .75 * ease(t, sh - .4, sh + .8)); dot(x, y - 20, 7, '#fff3d6', ease(t, sh - .4, sh + .4), raw=True)

TREE = [('1', 0), ('1.1', 1), ('1.11', 2), ('1.12', 2), ('1.13', 2), ('1.2', 1), ('1.21', 2), ('2', 0), ('2.01', 1), ('2.011', 2), ('2.012', 2), ('2.0121', 3), ('2.0122', 3), ('2.0123', 3), ('2.01231', 4)]
def tractatus(S, t):
    o = S.line(1)[0]; e = S.line(2)[0]; ld = S.cue('ladder') - .3; cl = S.cue('climb'); th = S.cue('throw'); sv = S.line(3)[0]
    ground(); grid(.1)
    if t < e:
        a = 1 - ease(t, e - .4, e)
        picture('tractatus', 520, 520, 430, a=ease(t, .2, 1) * a * (1), r=-.02)
        for i, (s, d) in enumerate(TREE):
            q = ease(t, S.cue('numbered') - .3 + i * .13, S.cue('numbered') + i * .13) * a * (1 - ease(t, o - .3, o + .1)); text(s, 900 + d * 110, 190 + i * 46, 38, 'accent' if d == 0 else 'text', q, al='l'); line([(900 + d * 110 + tw(s, 38) + 24, 178 + i * 46), (900 + d * 110 + tw(s, 38) + 24 + 200 + 250 * rnd(i, 7), 178 + i * 46)], 3, 'soft', q * .7, amp=0)
        if t > o - .1:
            q = ease(t, o, o + .4) * a; text('1', 860, 470, 120, 'accent', q, al='l'); text('The world is everything', 980, 440, 62, 'text', q, al='l', prog=ramp(t, o + 1.0, o + 2.0)); text('that is the case.', 980, 520, 62, 'text', q, al='l', prog=ramp(t, o + 2.0, o + 2.9))
    elif t < sv:
        a = ease(t, e, e + .4); ns = 'nonsense'; q = S.cue(ns)
        if t < ld:
            for i, (s, d) in enumerate(TREE):
                f = max(0, t - q + .1 - rnd(i, 12) * .3) ; text(s, 700 + d * 110 + 200 * (rnd(i, 13) - .5) * f, 190 + i * 46 + 900 * f * f, 38, 'accent' if d == 0 else 'text', a, al='l')
        else:
            u = ease(t, cl, th - .15); drop = max(0, t - th - .15); lp = ramp(t, ld, ld + 1)
            shape([(1100, 1200), (1100, 470), (1980, 470), (1980, 1200)], '#33424c', 5, smooth=False)
            ang = min(1.75, drop * drop * 2.6); bx, by = 800, 890; L = 560; a0 = -1.02
            ladder(bx, by, bx + L * math.cos(a0 - ang), by + L * math.sin(a0 - ang), 6, 92, lp, ['1', '2', '3', '4', '5', '6'], '#8a969c', size=40)
            if drop > 0: 
                person(lerp(1190, 1240, ease(drop, 0, .4)), 476, .78, 'w', f=-1, hands=((88, -210), (110, -230)) if drop < .5 else ((52, -196), (-14, -186)), mood=1, seed=1)
            else:
                s = 70 + u * 420; person(bx + s * math.cos(a0) + 14, by + s * math.sin(a0) + 20 - 60 * ease(u, .9, 1), .82, 'w', walk=u * 26, hands=((66, -400 + 30 * math.sin(u * 26)), (60, -380 - 30 * math.sin(u * 26))), seed=1, a=ease(t, ld + .3, ld + .8))
    else:
        fillrect(0, 0, W, H, '#070a0d', ease(t, sv, sv + 1)); 
        text('7', 960, 330, 190, 'accent', ease(t, S.cue('seven') - .2, S.cue('seven') + .3)); s1, s2 = S.cue('whereof'), S.cue('thereof')
        text('Whereof one cannot speak,', 960, 500, 66, 'text', ease(t, s1, s1 + .6), 'ital'); text('thereof one must be silent.', 960, 590, 66, 'text', ease(t, s2, s2 + .6), 'ital')
    rule('6', 'The ladder', ease(t, .2, 1) * (1 - ease(t, sv, sv + .6)))

def silence(S, t):
    """Nobody speaks. The fly has the stage."""
    I.c.drawColor(col('#070a0d', 1, True)); s = S.line(0)[0]
    a = 1 - ease(t, .5, 1.6); text('7', 960, 330, 190, 'accent', max(a, 0)); text('Whereof one cannot speak,', 960, 500, 66, 'text', a, 'ital'); text('thereof one must be silent.', 960, 590, 66, 'text', a, 'ital')
    line([(380, 640), (1540, 640)], 2, 'soft', .5 * ease(t, 1, 2) * (1 - ease(t, s - .3, s)), amp=0)
    # walks in, stops, looks at us, washes its hands, looks round once more, leaves
    if t < s - .1:
        stops = [(1.5, 1540), (3.3, 960), (6.6, 960), (8.3, 360)]
        x = 1540
        for (t0, x0), (t1, x1) in zip(stops, stops[1:]):
            if t >= t0: x = lerp(x0, x1, ease(t, t0, t1))
        mv = 1.5 < t < 3.2 or 6.7 < t; al = ease(t, 1.4, 1.8) * (1 - ease(t, 7.9, 8.3))
        r = math.pi + (.5 * math.sin((t - 3.3) * 2.6) if 3.4 < t < 4.6 else 0)
        glow(x, 622, 220, '#e8e4d6', .13 * al); fly(x, 622, 2.1, r, on=False, a=al, walk=mv)
        if 4.7 < t < 6.4: g = math.sin(t * 22) * 5; [line([(x - 38, 622 + j * 9), (x - 60, 622 + j * 3 + g * j)], 4, a=al) for j in (-1, 1)]
    else: text('7', 960, 580, 190, 'accent', ease(t, s - .1, s + .3))
SCENES = dict(room=('night', room), poker=('night', poker_), versions=('night', versions), title=('night', title), vienna=('cool', vienna), brothers=('cool', brothers), kite=('cool', kite), rhino=('cool', rhino_), hippo=('cool', hippo), war=('cool', war), court=('cool', court), picture=('cool', picture_), limits=('cool', limits), tractatus=('cool', tractatus), silence=('cool', silence))
