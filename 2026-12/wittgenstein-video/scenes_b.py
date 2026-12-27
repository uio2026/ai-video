"""Scenes from the man who quit to the end credit."""
import math
import ink as I, cast as C
from ink import *
from cast import *
from scenes_a import rule, grid, set_room, shade, vignette, audience, flight, study, FLOOR


def quit_(S, t):
    ground(); grid(.07); g = S.line(1)[0]; al = S.cue('already'); sp = S.cue('spoil')
    if t < g - .1:
        q = S.cue('quit')
        for i in range(7):
            shape(box(330 + i * 126, 330, 96, 96), None, 5, smooth=False); line([(346 + i * 126, 380), (370 + i * 126, 408), (424 + i * 126, 316)], 11, 'accent', prog=ramp(t, .5 + i * .28, .75 + i * .28)); text(str(i + 1), 378 + i * 126, 300, 40, 'soft')
        text('The problems of philosophy', 330, 220, 56, 'text', f='ital', al='l')
        x = lerp(1430, 2100, ease(t, q - .3, q + 2)); person(x, 880, 1.0, 'w', f=-1 if t < q - .3 else 1, walk=t * 9 if t > q - .3 else None, hands=((84, -270), (52, -230)), mood=1, seed=1)
    else:
        u = t - g
        sh = [('sister', 1180), (dict(LOOKS['keynes'], hat=False, coat='#59606b'), 1420), (dict(LOOKS['sister'], coat='#6d7a5c', hair='#7a5a3a'), 1660)]
        for i, (w_, x) in enumerate(sh):
            n = 2 + int(ramp(t, g + 1.2, sp + .5) * 9)
            for j in range(n):
                px = x + 60 + (j % 3 - 1) * 74 - 20; py = 880 - (j // 3) * 62; k = pop(t, g + 1.2 + (j - 2) / 9 * (sp - g - .7) + i * .1, .3) if j > 1 else 1
                with at(px, py, .8 * max(k, .01)): shape([(-38, 0), (-46, -40), (-16, -66), (-24, -84), (24, -84), (16, -66), (46, -40), (38, 0)], '#c9a24a', 4.5); text('K', 0, -16, 38, 'line', f='bold')
            person(x - 60, 880, .92, w_, f=-1, hands=((80, -270), (70, -250)), brow=-.6, mood=1 if t > sp else 0, seed=5 + i)
        th = (t * 1.5) % 1; person(480, 880, 1.0, 'w', hands=((110, -300 + 60 * math.sin(t * 9)), (96, -280 + 60 * math.cos(t * 9))), mood=1.2, seed=1)
        if u < sp - g + .8:
            for j in range(3):
                q = (t * .8 + j / 3) % 1; i = (int(t * .8 + j / 3) + j) % 3; tx = 1120 + i * 240
                with at(lerp(600, tx, q), lerp(590, 640, q) - 330 * math.sin(q * math.pi), .7, q * 5): shape([(-38, 0), (-46, -40), (-16, -66), (-24, -84), (24, -84), (16, -66), (46, -40), (38, 0)], '#c9a24a', 4.5)
    rule('7.1', 'The man who quit', ease(t, .2, 1))

def school(S, t):
    ground(); c_ = S.cue('collapsed'); r = S.cue('resigned')
    vgrad(0, 0, W, FLOOR, '#24323c', '#1d2830'); vgrad(0, FLOOR, W, 300, '#141c22', '#0d1318'); line([(0, FLOOR), (W, FLOOR)], 4)
    shape(box(560, 170, 800, 400), '#131b1f', 7, smooth=False); 
    text('1 + 1 = 2', 960, 330, 76, 'text', .85 * ease(t, .2, 1) * (1 - .7 * ease(t, c_ - .3, c_ + 1)), 'ital'); text('Trattenbach · Puchberg · Otterthal', 960, 450, 34, 'soft', ease(t, .6, 1.4) * (1 - ease(t, c_ - .3, c_ + 1)), 'ital')
    # the light goes from the room; one desk is left empty
    d = ease(t, S.cue('struck') - .2, c_ + .8)
    for i in range(5):
        x = 380 + i * 290; sit = not (i == 2 and t > c_ - .2)
        if sit: 
            L = dict(crowd(i + 2), bald=False, tache=False, spec=False, tie=None, nose=.7); person(x, 890, .62, L, f=-1 if i > 2 else 1, sit=True, hands=((74, -262), (66, -250)), seed=60 + i, a=(1 - ease(t, c_ - .7, c_ - .2)) if i == 2 else 1)
        desk(x + (50 if i <= 2 else -50), 895, 170, .72)
    gone = ease(t, r + .1, r + 1.4)
    if gone < 1: person(180, 880, .98, 'w', f=1 if t < r else -1, hands=((70, -250), (50, -230)) if t > c_ else ((110, -330 + 20 * math.sin(t * 5)), (52, -220)), tilt=.12 * d, brow=.5, a=1 - gone, seed=1)
    fillrect(0, 0, W, H, '#0a0f13', .55 * d); glow(960, 760, 330, '#e8d9b8', .3 * d)

def house(S, t):
    ground(); grid(.12, 60); hd, rd = S.cue('handles') - .5, S.cue('radiators') - .4; n = S.line(1)[0]; r3 = S.cue('raised') - .1; b3 = S.cue('three') - .15
    if t < hd:
        picture('house', 960, 490, 960, a=ease(t, 0, .6), zoom=lerp(1, 1.06, t / 4), crop=(0, 0, 1, .92))
    elif t < n - .1:
        for (t0, cx, lab) in ((hd, 560, '1 year'), (rd, 1360, '1 more year')):
            a = ease(t, t0, t0 + .4)
            if not a: continue
            p = ramp(t, t0, t0 + 1.1)
            if cx == 560:
                shape(box(cx - 60, 240, 120, 440), '#33424c', 5, smooth=False, prog=p); line([(cx, 420), (cx + 60, 420), (cx + 250, 420)], 40, 'line', prog=p, amp=0); line([(cx, 420), (cx + 60, 420), (cx + 250, 420)], 30, '#aab4b8', prog=p, amp=0); line(ell(cx, 420, 30), 4, closed=True, prog=p); line(ell(cx, 570, 13), 4, closed=True, prog=p)
                line([(cx, 730), (cx + 270, 730)], 2.5, 'accent', prog=p, amp=0); [line([(cx + q, 716), (cx + q, 744)], 2.5, 'accent', a, amp=0) for q in (0, 270)]
            else:
                for i in range(9): shape(box(cx - 250 + i * 56, 260, 38, 400), '#4a5862', 5, smooth=False, prog=ramp(t, t0 + i * .07, t0 + .5 + i * .07), a=ease(t, t0 + i * .07, t0 + .2 + i * .07))
                line([(cx - 260, 300), (cx + 250, 300)], 8, prog=p); line([(cx - 260, 620), (cx + 250, 620)], 8, prog=p); line([(cx - 250, 730), (cx + 240, 730)], 2.5, 'accent', prog=p, amp=0); [line([(cx + q, 716), (cx + q, 744)], 2.5, 'accent', a, amp=0) for q in (-250, 240)]
            text(lab, cx + (135 if cx == 560 else 0), 800, 58, 'text', ease(t, t0 + .3, t0 + .8), 'ital')
    else:
        up = 14 * ease(t, r3 + .2, b3 + .3); top = 250 - up; a = ease(t, n - .1, n + .3)
        shape([(330, 860), (330, top), (1590, top), (1590, 860)], '#24323c', 8, smooth=False, a=a); shape(box(300, top - 70, 1320, 70), '#4a5862', 6, smooth=False, a=a)
        for x in (520, 860, 1200): shape(box(x, 380, 130, 400), '#101820', 5, smooth=False, a=a); line([(x + 65, 380), (x + 65, 780)], 4, a=a)
        line([(960, top), (960, top + 60)], 4); dot(960, top + 72, 14, '#ffe3ad'); glow(960, top + 72, 140, '#ffe3ad', .4)
        ef = t < b3 + .3 and t > r3
        for i, x in enumerate((430, 1100, 1450)):
            hh = (top + 6 - 862) / .9
            if r3 - .3 < t < b3 + .7: line([(x + 13, top + 4), (x + 13, 862 - 535 * .9)], 13, 'line', amp=0); line([(x + 13, top + 4), (x + 13, 862 - 535 * .9)], 6, '#b98f5e', amp=0); line([(x - 40, top + 6), (x + 66, top + 6)], 12)
            person(x, 862, .9, 'builder' if i != 1 else 'mate', hands=((40, max(hh, -560)), (-10, max(hh, -560))) if t > r3 - .3 and t < b3 + .7 else ((52, -196), (-14, -186)), f=1 if i < 2 else -1, brow=1 if ef else (.9 if t > b3 + .5 else 0), eyes=.1 if t > b3 + 1.0 else 1, bends=(-1, 1), seed=70 + i)
        person(780, 862, .9, 'w', hands=((84, -330), (60, -260)) if t < b3 + .6 else ((90, -300), (70, -290)), tilt=-.3 if t < b3 + 1 else 0, mood=1.4 if t > b3 + .8 else 0, seed=1)
        if t > b3:
            k = ease(t, b3, b3 + .3); [line([(1650, y), (1740, y)], 3, 'accent', k, amp=0) for y in (250, 236)]; line([(1700, 170), (1700, 230)], 3, 'accent', k, amp=0); line([(1700, 316), (1700, 256)], 3, 'accent', k, amp=0); text('+3 cm', 1700, 390, 64, 'accent', k)

def train(S, t):
    ground(); g = S.cue('god') - .2; met = S.cue('met'); d = S.line(2)[0]
    vgrad(0, 0, W, 760, '#1c2831', '#24323c'); 
    for i in range(7): line([(140 + i * 300, 210), (140 + i * 300, 640)], 14, '#4a5862', amp=0); line(arc(290 + i * 300, 210, 150, math.pi, math.tau, 10, 80), 9, '#4a5862', amp=0)
    x = lerp(2700, 330, out(t, 0, g - .6)); mv = (1 - ramp(t, 0, g - .6)) * 14
    # carriages
    for j in range(3):
        cx = x + 640 + j * 900
        shape(box(cx - 420, 330, 840, 380), '#3d4c57', 6, smooth=False); shape(box(cx - 436, 306, 872, 34), '#55646f', 5, smooth=False)
        for q in range(4):
            if not (j == 0 and q == 1): shape(box(cx - 380 + q * 200, 390, 150, 140), '#e8dcb0', 5, smooth=False, a=.9)
        for q in (-300, -210, 210, 300): shape(ell(cx + q, 740, 44), '#1c262d', 6); line([(cx + q, 740), (cx + q + 40 * math.cos(-x * .02), 740 + 40 * math.sin(-x * .02))], 5)
    with at(x, 0):
        shape([(-360, 700), (-360, 470), (60, 470), (60, 330), (200, 330), (200, 700)], '#2b3841', 6, smooth=False); shape(box(-290, 360, 60, 110), '#2b3841', 6, smooth=False); shape(box(84, 380, 90, 110), '#e8dcb0', 5, smooth=False); shape(arc(-120, 470, 44, math.pi, math.tau, 8), '#55646f', 5)
        for q, r in ((-260, 56), (-110, 56), (60, 70)): shape(ell(q, 730, r), '#1c262d', 6); line([(q, 730), (q + r * .9 * math.cos(-x * .02), 730 + r * .9 * math.sin(-x * .02))], 5)
        for i in range(7):
            q = (t * .5 + i / 7) % 1; dot(-260 + q * 160 + 30 * noise(t + i, i), 330 - q * 260, 26 + q * 70, '#c9cdc6', (1 - q) * .35)
    vgrad(0, 790, W, 300, '#33424c', '#141c22'); line([(0, 790), (W, 790)], 5)
    shape(ell(1700, 240, 84, n=20), '#e8e4d6', 7, raw=True); 
    for q in range(12): line([(1700 + 70 * math.cos(q * math.pi / 6), 240 + 70 * math.sin(q * math.pi / 6)), (1700 + 60 * math.cos(q * math.pi / 6), 240 + 60 * math.sin(q * math.pi / 6))], 4, '#1c2730', raw=True, amp=0)
    line([(1700, 240), (1700 + 40 * math.cos(math.radians(157.5 - 90)), 240 + 40 * math.sin(math.radians(157.5 - 90)))], 8, '#1c2730', raw=True, amp=0); line([(1700, 240), (1760, 240)], 5, '#1c2730', raw=True, amp=0)
    if t > g - .3:
        k = ease(t, g - .1, g + .7); dx = x + 640 - 420 + 40 + 275; fade = 1 - ease(t, d + .4, d + 1.3)
        shape(box(dx - 80, 380, 160, 330), '#fff3d6', 5, smooth=False, raw=True); glow(dx, 560, 560 * k + 1, '#ffe9b8', .8 * k * (.35 + .65 * fade))
        for i in range(12):
            an = i * math.tau / 12 + t * .12; line([(dx + 150 * math.cos(an), 500 + 150 * math.sin(an)), (dx + 520 * math.cos(an), 500 + 520 * math.sin(an))], 12, '#ffe9b8', .22 * k * fade, raw=True, amp=0)
        wx = dx + lerp(0, 60, ease(t, g + .8, g + 1.8)); wy = lerp(740, 886, ease(t, g + .8, g + 1.8)); person(wx, wy, .95, 'w', hands=((60, -210), (-10, -186)), f=1, walk=t * 8 if g + .8 < t < g + 1.8 else None, seed=1, brow=.3)
        shape(box(wx + 26, wy - 200, 100, 74), '#7a5a3a', 5, smooth=False); line(arc(wx + 76, wy - 200, 18, math.pi, math.tau, 6), 5)
        fall = max(0, t - S.cue('doctorate') - .1); hy = wy - 545 + 9 * math.sin(t * 2) * (fall == 0) + min(900, 700 * fall * fall)
        if fall < 1.0: 
            with at(wx + 6, hy, 1, .1 + fall * 3): line(ell(0, 0, 64, 17, 16), 13, '#ffd06a', closed=True, raw=True); line(ell(0, 0, 64, 17, 16), 5, '#fff3d6', closed=True, raw=True); glow(0, 0, 120, '#ffd06a', .5)
    person(1420, 890, .98, 'keynes', f=-1, hands=((90, -300 - 70 * bump(t, g, met + 2)), (54, -220)), talk=S.talk(t, 1), brow=-.5, seed=4)
    rule('7.2', 'God on the 5.15', ease(t, .2, 1))

def viva(S, t):
    ground(); e = S.cue('end') - .2; p = S.line(2)[0]; x2 = S.cue('worry')
    vgrad(0, 0, W, FLOOR, '#24323c', '#1d2830'); vgrad(0, FLOOR, W, 300, '#141c22', '#0d1318'); line([(0, FLOOR), (W, FLOOR)], 4)
    for i in range(5): shape([(150 + i * 380, 560), (150 + i * 380, 230), (225 + i * 380, 150), (300 + i * 380, 230), (300 + i * 380, 560)], '#33424c', 5, a=.7, smooth=False); line([(225 + i * 380, 150), (225 + i * 380, 560)], 3, a=.4)
    u = ease(t, e, e + 1.1); wx = lerp(520, 955, u); pat = max(0, math.sin((t - x2) * 8)) * 22 if x2 - .3 < t < p else 0; con = t > e + .9
    person(1180, 862, .98, 'russell', f=-1, sit=True, hands=((90, -262), (70, -250)), brow=-.9 if con else .2, seed=3, look_=0); 
    if u < .5 or True: person(wx, 868, 1.0, 'w', walk=t * 9 if 0 < u < 1 else None, hands=((180, -330 + pat), (110, -300 + pat)) if con else ((96, -260), (84, -240)), talk=S.talk(t, 1) * (t > x2 - .1), mood=1.2 if con else 0, seed=1, lean=.1 * con)
    person(1500, 862, .98, 'moore', f=-1, sit=True, hands=((90, -262), (70, -250)), brow=-.9 if con else 0, seed=6)
    desk(1270, 890, 720, 1.0); b = S.cue('tractatus') - .3; k = ease(t, b, b + .6); bx, by = lerp(620, 1130, k), lerp(600, 676, k) - 90 * math.sin(k * math.pi)
    shape(box(bx - 60, by - 20, 120, 22), '#d9d6cc', 4, smooth=False, a=ease(t, .1, .4))
    o = pop(t, p - .05, .3)
    if o: 
        with at(560, 300, lerp(1.6, 1, min(1, o)), -.1, a=min(1, o)): shape(box(-270, -88, 540, 176), '#18222b', 11, 'accent', smooth=False); text('PASSED', 0, 42, 122, 'accent', f='bold')

def tear(k, seed=0):
    """A ragged hole that opens across the frame."""
    o = []
    for i in range(44):
        a = i * math.tau / 44; r = k * (1500 + 330 * (rnd(i, 91) - .5) + 130 * (i % 2)); o.append((1180 + r * math.cos(a) * 1.1, 400 + r * math.sin(a) * .85))
    return o
def gesture(S, t):
    ap = S.cue('apart'); fl = S.cue('flicked'); wh = S.cue('what') ; m = S.line(2)[0]; pc = S.cue('picture'); I.torn = ease(t, m - .2, m + .5)
    flick = lambda t0: (lambda u: math.sin(clamp(u / .16) * 1.57) if u < .16 else max(0, 1 - (u - .16) / .5))(max(0, t - t0)) if t > t0 else 0
    f = max(flick(fl + .25), flick(fl + 1.15), flick(wh - .5), flick(m + .1))
    def stage(paper):
        ground(); 
        if not paper: 
            grid(.14)
        w_ = 0 if paper else 1; s0 = S.line(1)[0]; intro = 1 - ease(t, s0 - .2, s0 + .3)
        if intro > 0 and not paper:
            for i in range(7):
                d = max(0, t - ap + .4 - i * .1); text(str(i + 1), 480 + i * 160 + 30 * d * (rnd(i, 5) - .5) * 4, 480 + 420 * d * d, 150, 'accent' if i == 6 else 'text', intro, 'light')
            person(960, 890, .66, 'w', hands=((80, -400), (70, -420)), a=intro, seed=1)
        else:
            a = 1 - intro
            if paper: 
                glow(1180, 420, 700, '#ffd98a', .7, skia.BlendMode.kMultiply)
                for i in range(12): an = i * math.tau / 12 + .1; k = .5 + .5 * math.sin(t * 2 + i); line([(1180 + (330 + 30 * k) * math.cos(an), 400 + (330 + 30 * k) * math.sin(an)), (1180 + (430 + 50 * k) * math.cos(an), 400 + (430 + 50 * k) * math.sin(an))], 15, ['#d1432a', '#e0a52e', '#2f7f6b', '#3f6f9f'][i % 4])
            with at(1160, 1390, 2.05, a=a): person(0, 0, 1, 'sraffa', f=-1, hands=((50, -190), (lerp(40, 122, f), lerp(-352, -372, f))), talk=S.talk(t, 1) * (t > wh - .1), brow=-.7 + .4 * f, tilt=-.12 * f, seed=8)
            person(430, 890, 1.02, 'w', hands=((52, -196), (72, -380)) if t > wh else ((52, -196), (-14, -186)), brow=-1 if t > wh + 1.5 else .5, a=a, seed=1)
            if t < m and not paper: text('What is the logical form of that?', 520, 220, 62, 'text', ease(t, wh, wh + .5), 'ital')
            if f > .3 and a == 1: [line([(985 - q * 20, 610 + (q - 1) * 34), (905 - q * 14, 585 + (q - 1) * 62)], 9, 'accent', f) for q in range(3)]
    k = ease(t, m - .1, m + 1.0) * .13 + ease(t, S.cue('everyone') - .2, S.cue('everyone') + .7) * .22 + ease(t, pc - .1, pc + 1.2) * 1.1
    stage(False)
    if k > .001:
        p = tear(k)
        with at(6, 10): shape(p, '#05080b', 0, smooth=False, raw=True, a=.5, amp=0)
        shape(p, '#fffaf0', 0, smooth=False, raw=True, amp=0, off=False)
        p2 = tear(max(k - .012, .0005))
        with clip(p2): I.look('paper'); stage(True); I.look('cool')


# ---------- the crooked, coloured world ----------
def tools(S, t):
    ground(); rule('§1', 'The toolbox', ease(t, .3, 1)); w1 = S.line(1)[0]; g = S.cue('glue', 1) - .3
    if t < w1 - .15:
        lk = S.cue('look')
        text('word', 520, 520, 150, 'text', ease(t, .4, 1)); k = ease(t, S.cue('stands') - .4, S.cue('stands') + .3); x_ = ease(t, lk - .5, lk - .1)
        line([(700, 480), (1010, 480)], 8, prog=k); line([(975, 450), (1015, 480), (975, 510)], 8, prog=ramp(k, .7, 1)); shape(box(1080, 340, 300, 270), None, 6, smooth=False, prog=k, amp=1); text('?', 1230, 525, 140, 'soft', k)
        line([(690, 350), (1400, 640)], 16, 'accent', prog=x_); line([(1400, 330), (690, 650)], 16, 'accent', prog=ramp(t, lk - .3, lk + .05))
        person(1640, 880, 1.0, 'w', f=-1, hands=((110, -330 + 14 * math.sin(t * 5)), (52, -230)), talk=0, brow=-.4, mood=1, seed=1)
    else:
        u = t - w1
        shape([(430, 880), (400, 560), (1520, 560), (1490, 880)], '#b5523a', 7, smooth=False); 
        its = [('hammer', 560, S.cue('hammer')), ('saw', 850, S.cue('saw')), ('glue', 1180, S.cue('pot')), ('ruler', 1010, S.cue('toolbox')), ('screws', 1400, S.cue('toolbox') + .2)]
        for k_, x, t0 in its:
            o = pop(t, t0 - .2, .5); 
            if o: hop = 16 * max(0, math.sin((t - t0) * 7)) * math.exp(-(t - t0) * 2); tool(k_, x, lerp(640, {'hammer': 400, 'saw': 430, 'glue': 440, 'ruler': 520, 'screws': 500}[k_], o) - hop, 1.05 if k_ != 'glue' else 1.2, {'hammer': -.2, 'saw': -.25, 'ruler': .08, 'glue': .05, 'screws': .15}[k_])
        shape([(410, 660), (1510, 660), (1490, 880), (430, 880)], '#c9623f', 7, smooth=False); line(arc(960, 670, 70, 0, math.pi, 8), 10); text('words', 960, 810, 84, '#fbf0da', f='ital')
        if t > g:
            k = pop(t, g); line([(1240, 400), (1390, 250)], 6, prog=ramp(t, g, g + .3)); shape(box(1420, 110, 330, 280), '#fffaf0', 6, smooth=False, raw=True, a=min(1, k)); 
            for i in range(3): text('?', 1500 + i * 85, 290 + 10 * math.sin(t * 4 + i), 120, ['#d1432a', '#2f7f6b', '#3f6f9f'][i], ease(t, g + .3 + i * .2, g + .5 + i * .2), 'bold')

def slabs(x, y, n):
    for i in range(n): shape([(x - 90, y - i * 34), (x + 90, y - i * 34), (x + 104, y - 12 - i * 34), (x - 76, y - 32 - i * 34)], '#b9b2a4', 4, smooth=False, seed=i); shape(box(x - 90, y - i * 34 - 2, 180, 22), '#9d9689', 4, smooth=False, seed=i)
def slab(S, t):
    ground(); vgrad(0, 868, W, 300, '#d9bd8a', '#e6d5b2'); line([(0, 868), (W, 868)], 5); q = S.line(1)[0]; s1 = S.cue('slab'); br = S.cue('bring'); tp = S.cue('ladder'); ur = S.cue('urgent')
    if t < q - .15:
        for r in range(4):
            for i in range(4 - r % 2): shape(box(150 + i * 104 + (r % 2) * 52, 820 - r * 50, 100, 46), '#c98a62', 4, smooth=False, seed=r * 5 + i)
        slabs(1620, 862, 5); u = ease(t, br - .1, br + 1.7)
        person(700, 880, 1.05, 'builder', hands=((100, -330 - 40 * (s1 < t < s1 + .8)), (80, -250)), talk=1 if s1 < t < s1 + .4 else S.talk(t, 0) * (t > br - .5), brow=.4, seed=80)
        mx = lerp(1440, 930, u); person(mx, 880, 1.0, 'mate', f=1 if t < br - .1 else -1, walk=t * 9 if 0 < u < 1 else None, hands=((110, -230), (100, -210)) if u > 0 else ((52, -196), (-14, -186)), brow=-.6, seed=81)
        if u > 0: slabs(mx - 120, 676, 1)
        k = pop(t, s1 - .05, .25) * (1 - ease(t, br + .2, br + .5)); bubble(880, 210, 'Slab!', 96, (-90, 120), k=k)
    else:
        ladder(560, 880, 900, 190, 7, 90); person(812, 392, .72, 'builder', hands=((120, -300), (60, -260)), talk=1 if tp - 1.6 < t < tp - 1 else 0, brow=-1.1, seed=80)
        f0 = ur - .15; fall = max(0, t - f0); land = .62; y = min(858, 330 + 1400 * fall * fall); hit = f0 + land
        k = pop(t, q + .1, .25); bubble(1090, 150, 'Slab!', 96, (-150, 110), k=k)
        sx = 1180; step = ease(t, hit - .32, hit - .08)
        if fall > 0 or t > q: slabs(sx - 160 * (1 - ease(t, f0 - .3, f0)), y if fall else 330 + 8 * math.sin(t * 9), 1) if t > q + .2 else None
        person(lerp(1180, 1420, step), 880, 1.0, 'mate', f=1 if step == 0 else -1, hands=((52, -196), (-14, -186)) if step == 0 else ((90, -400), (-60, -400)), tilt=-.35 if q + .5 < t < hit - .3 else 0, brow=-1.2 if step else -.2, talk=.9 if step else 0, walk=1.2 if 0 < step < 1 else None, seed=81, bends=(1, 1) if step == 0 else (-1, 1))
        if t > hit: 
            v = t - hit
            for i in range(9): a = math.pi + i * math.pi / 8; d = 60 + 220 * out(v, 0, .7); shape(ell(sx + d * math.cos(a) * 1.3, 866 + d * math.sin(a) * .35, 34 * (1 - v / 1.6) + 1, n=8), '#f7efdc', 4, a=clamp(1.3 - v)) if v < 1.3 else None

def city(S, t):
    ground(); c1 = S.line(1)[0]
    if t < c1 - .1:
        its = [('Bring it here!', 420, 250, 'giving'), ('So this fly walks in…', 1370, 230, 'telling'), ('Thank you.', 330, 560, 'thanking'), ('Blast!', 1560, 540, 'cursing'), ('Amen.', 1330, 780, 'praying')]
        for i, (s, x, y, w_) in enumerate(its): bubble(x, y + 6 * math.sin(t * 2 + i), s, 54 if i != 1 else 46, (90 if x < 900 else -90, 90), k=pop(t, S.cue(w_) - .15, .35), fill=['#f7c65b', '#f4a48a', '#a9d0b6', '#e2715a', '#b7cbe4'][i], f='cap')
        person(960, 890, 1.05, 'w', hands=((130 + 20 * math.sin(t * 6), -340 + 30 * math.cos(t * 5)), (-90, -330 + 20 * math.sin(t * 5))), talk=S.talk(t), mood=1, bends=(1, -1), seed=1)
        k = ease(t, S.cue('language') if ('language', 0) in [(w, 0) for w, *_ in S.words] else S.line(0)[1] - .8, S.line(0)[1]); text('language-games', 960, 200, 84, 'accent', k, 'ital')
    else:
        u = t - c1; z = lerp(2.1, 1.0, ease(t, S.cue('crooked') - .3, S.cue('suburbs') + .6))
        with cam(z, 960, lerp(540, 470, 1)):
            sb = ramp(t, S.cue('straight') - .5, S.cue('suburbs') + 1)
            # straight suburbs
            for i in range(-13, 14):
                for j in range(-8, 9):
                    x, y = 960 + i * 100, 470 + j * 84; d = math.hypot((x - 960) / 1.25, y - 470)
                    if d > 400:
                        k = clamp(sb * 2.4 - (d - 400) / 520); 
                        if k > 0: shape(box(x - 38, y - 30, 76 * k, 60), ['#e3b98a', '#cfd6b8', '#e8cf9a', '#c9b8a8'][(i * 3 + j) % 4], 3.5, smooth=False, amp=.8, seed=i * 20 + j)
            line(ell(960, 470, 470, 372, 22), 12, '#a9824f', closed=True)
            # the old town: rings of crooked houses
            n = 0
            for ring, (r, m) in enumerate(((62, 6), (138, 11), (216, 17), (294, 22), (360, 27))):
                for i in range(m):
                    n += 1; a = i * math.tau / m + .5 * rnd(ring, 3) + .12 * noise(i * 1.7, ring); rr = r + 16 * (rnd(ring, i) - .5); x, y = 960 + rr * 1.22 * math.cos(a), 470 + rr * .96 * math.sin(a)
                    if rnd(ring, i, 4) < .1: continue
                    wv, hv = 25 + 16 * rnd(ring, i, 5), 20 + 11 * rnd(ring, i, 6); rot = a + 1.57 + .5 * (rnd(ring, i, 7) - .5)
                    with at(x, y, 1, rot): shape([(-wv, -hv), (wv * .8, -hv * 1.15), (wv, hv * .9), (-wv * .85, hv)], ['#d1603f', '#c9763f', '#b8503a', '#d98f4f', '#a85a4a'][n % 5], 3.5, smooth=False, seed=n); line([(-wv * .8, 0), (wv * .85, -1)], 2.5, a=.6, seed=n)
            shape([(930, 470), (930, 400), (960, 330), (990, 400), (990, 470)], '#f2e3bd', 5, smooth=False); dot(960, 420, 9)
            fx, fy = flight(t * .9, 960, 470, 260, 14); fly(fx, fy, .9 / z ** .5, noise(t * 1.4, 3))

def _vig(i, u, t):
    """Four games, drawn in a 560 by 330 panel."""
    if i == 0:
        for a in range(6):
            for b in range(4): shape(box(-150 + a * 50, -90 + b * 50, 50, 50), '#f4e2b8' if (a + b) % 2 else '#7a4a35', 0, smooth=False, amp=0)
        shape(box(-150, -90, 300, 200), None, 5, smooth=False); k = ease((t * .6) % 1, .2, .6); 
        for (x, y, c_) in ((-75 + 50 * k, 60 - 100 * k, '#fbf3df'), (75, -40, '#2a211c'), (-25, -40, '#2a211c')): shape([(x - 18, y + 24), (x - 10, y - 6), (x - 18, y - 28), (x + 2, y - 44), (x + 20, y - 26), (x + 10, y - 6), (x + 18, y + 24)], c_, 4)
    if i == 1:
        line([(120, 120), (120, -70), (250, -70), (250, 120)], 9); [line([(120 + q * 26, -70), (120 + q * 26, 120)], 2, a=.5) for q in range(1, 5)]; [line([(120, -70 + q * 32), (250, -70 + q * 32)], 2, a=.5) for q in range(1, 6)]
        k = (t * .7) % 1; person(-170, 128, .42, dict(LOOKS['mate'], coat='#d1432a', cap=False), walk=1.5 + (.8 if k < .2 else 0), hands=((90, -320), (-80, -300)), seed=90, bends=(1, -1))
        x = lerp(-120, 190, ease(k, 0, .6)); y = 100 - 150 * math.sin(ease(k, 0, .6) * 2.4); shape(ell(x, y, 21), '#fffaf0', 5, raw=True); shape(ell(x, y, 7), '#2a211c', 0)
    if i == 2:
        for q in range(5):
            k = 1
            with at(-190 + q * 95, -10 + 14 * math.sin(q * 2), 1, .06 * (q - 2)): shape(box(-38, -58, 76, 116), '#fffaf0', 4.5, smooth=False, raw=True); s = '♠♥♣♦♥'[q]; hh = q in (1, 3, 4); shape([(0, 26), (-22, -4), (-12, -22), (0, -10), (12, -22), (22, -4)] if hh else [(0, -28), (22, 4), (8, 14), (12, 28), (-12, 28), (-8, 14), (-22, 4)], '#d1432a' if hh else '#2a211c', 0, amp=0)
    if i == 3:
        shape(box(170, -150, 60, 290), '#c98a62', 5, smooth=False); [line([(170, -110 + q * 44), (230, -110 + q * 44)], 3, a=.6) for q in range(6)]
        person(-130, 128, .36, dict(LOOKS['sister'], coat='#e0a52e', nose=.6), hands=((100, -330), (80, -320)), mood=1, seed=91)
        k = abs(((t * .8) % 1) * 2 - 1); shape(ell(lerp(-84, 146, 1 - k), lerp(10, -20, 1 - k) - 60 * math.sin(k * math.pi) * .6, 17), '#3f6f9f', 5)
def games(S, t):
    ground(); l2 = S.line(1)[0]; lk = S.cue('look') - .1; names = [S.cue('chess'), S.cue('football'), S.cue('patience'), S.cue('child')]
    text('game', 960, 110, 90, 'accent', ease(t, .2, .7), 'ital')
    z = ease(t, lk, lk + .8)
    for i in range(4):
        x, y = 610 + (i % 2) * 700, 330 + (i // 2) * 380; k = pop(t, names[i] - .2, .4)
        if k:
            with at(x, y, k * (1 + .06 * z * math.sin(t * 3 + i * 1.6))): shape(box(-290, -170, 580, 340), ['#cfe0d4', '#cbdca4', '#f0cfa6', '#cddcec'][i], 6, smooth=False, seed=i); _vig(i, 0, t)
    # the search for a common thread comes up empty
    if t > l2:
        u = ramp(t, l2 + .2, l2 + 2.2); pts = [(610, 330), (1310, 330), (1310, 710), (610, 710), (610, 330)]
        line(pts, 6, 'accent', 1 - ease(t, lk - .2, lk + .2), prog=u, smooth=False, amp=1) if u < 1 else line(pts, 6, 'accent', 1 - ease(t, lk - .2, lk + .2), smooth=False, dash=(18, 16))
        k = pop(t, l2 + 1.0) * (1 - ease(t, lk - .2, lk + .1)); 
        if k > .02:
            with at(960, 520, k): shape(ell(0, 0, 80), '#fffaf0', 6, raw=True); text('?', 0, 40, 120, 'accent', f='bold')
        if z: # a pair of eyes
            with at(960, 520, z):
                for s in (-1, 1): shape(ell(s * 58, 0, 52, 44), '#fffaf0', 7, raw=True); dot(s * 58 + 20 * math.sin(t * 2.6), 20 * math.sin(t * 1.9) * .6, 18)

FAM = [(1.5, 0, 0, 1, 0, 0), (1.5, 1, 0, 0, 0, 1), (.7, 1, 1, 0, 0, 0), (.7, 0, 1, 1, 1, 0), (1.5, 0, 0, 0, 1, 1), (.7, 1, 0, 1, 0, 0), (1.5, 0, 1, 0, 0, 0), (.7, 0, 0, 0, 1, 1)]   # nose, brows, ears, chin, specs, hair
def faces(S, t):
    ground(); n0, b0 = S.cue('nose') - .1, S.cue('eyebrows') - .1; P_ = []; w2 = S.line(1)[0]
    P_ = [(330 + (i % 4) * 420, 260 + (i // 4) * 390) for i in range(8)]
    q = S.cue('crisscrossing') if any(w == 'crisscrossing' for w, *_ in S.words) else S.cue('resemblances') + .4
    for f, cl in ((0, '#d1432a'), (1, '#2f7f6b'), (2, '#3f6f9f'), (4, '#e0a52e')):
        ids = [i for i, m in enumerate(FAM) if (m[f] > 1 if f == 0 else m[f])]
        for j, (a, b) in enumerate(zip(ids, ids[1:])):
            (x0, y0), (x1, y1) = P_[a], P_[b]; d = math.hypot(x1 - x0, y1 - y0); ux, uy = (x1 - x0) / d, (y1 - y0) / d; r = 120
            line([(x0 + ux * r, y0 + uy * r), ((x0 + x1) / 2 + uy * (26 + 14 * f), (y0 + y1) / 2 - ux * (26 + 14 * f)), (x1 - ux * r, y1 - uy * r)], 6, cl, prog=ramp(t, q - .3 + j * .2, q + .5 + j * .2))
    for i, (ns, br, ea, ch, sp, ha) in enumerate(FAM):
        x, y = 330 + (i % 4) * 420, 260 + (i // 4) * 390; k = pop(t, .1 + i * .13, .4)
        if not k: continue
        with at(x, y, k, .02 * math.sin(i * 3 + t)):
            shape(ell(0, 0, 138, 165, 18), ['#cfe0d4', '#f0cfa6', '#cddcec', '#ecc7bd'][i % 4], 12, '#a9742f', seed=i); line(ell(0, 0, 138, 165, 18), 4, closed=True, seed=i)
            L = dict(LOOKS['sraffa'], hair='#a5532e' if ha else '#5a3a26', nose=ns, ear=1.8 if ea else .8, chin=9 if ch else -3, tache=i in (1, 5, 6), spec=bool(sp), bun=i in (3, 7))
            with at(-12, 6, 1.45): 
                head(L, talk=.5 * abs(math.sin(t * 8 + i)) if t > w2 and math.sin(t * 2 + i * 2) > .2 else 0, mood=1 if t > w2 else 0, seed=i + 300)
                if br: line([(2, -34), (22, -42), (44, -33)], 14, L['hair']); line([(2, -34), (22, -42), (44, -33)], 3)
                g = bump(t, n0, b0 + .1, .2); 
                if g and ns > 1: line(ell(60, 0, 34), 6, 'accent', g, closed=True, amp=1)
                g = bump(t, b0, w2 + .2, .2)
                if g and br: line(ell(23, -38, 38, 20), 6, 'accent', g, closed=True, amp=1)

def bx(x, y, k, i, open_=0., glow_=False):
    cl = ['#d1603f', '#3f7f8c', '#e0a52e', '#7f5a8c', '#5c8a56'][i % 5]
    with at(x, y, k):
        shape(box(-70, -96, 140, 100), cl, 5, smooth=False, seed=i); lx = 78
        with at(-74, -96, 1, -1.1 * open_): shape(box(-4, -22, 156, 26), cl, 5, smooth=False, seed=i + 1)
def beetle_(S, t):
    ground(); rule('§2', 'The beetle', ease(t, .2, .8)); su = S.line(1)[0]; pain = S.cue('pain'); yo, mi, em = S.cue('yours'), S.cue('mine'), S.cue('might', 2); ch = S.line(3)[0]; mt = S.cue('meaning')
    if t < su - .1:
        L = LOOKS['w']; with_ = at(960, 560, 3.6); 
        with with_: head(L, talk=.7 if t > pain - .1 else 0, brow=-1, eyes=0 if t > pain - .1 else 1, seed=1)
        k = pop(t, pain - .15, .3); 
        if k: bubble(1450, 250, 'Ow!', 130, (-150, 120), k=k); [line([(700 + q * 60, 170 - 20 * abs(q - 1)), (690 + q * 62, 90 - 24 * abs(q - 1))], 12, 'accent', k) for q in range(3)]
        return
    zoom = ease(t, yo - .4, yo + .3) * (1 - ease(t, ch - .3, ch + .3))
    if zoom < 1:
        for i in range(5):
            x = 270 + i * 345; k = pop(t, su + i * .12, .4); f = 1 if i % 2 == 0 else -1; pk = S.cue('look') - .2 < t < yo and True
            tk = abs(math.sin(t * 9 + i * 2)) * (math.sin(t * 2.4 + i * 1.9) > 0) if t > ch else 0
            person(x, 900, .95 * max(k, .01), ['w', 'russell', 'sister', 'moore', 'sraffa'][i], f=f, hands=((104, -218), (92, -206)), tilt=.42 if pk else 0, talk=tk, mood=1 if t > ch else 0, seed=20 + i)
            bx(x + f * 98, 706, .95 * max(k, .01), i, .7 if pk else 0)
            if t > ch: kk = pop(t, ch + .3 + i * .35, .35); bubble(x + 10, 230 + 60 * (i % 2), 'beetle!' if i % 2 else 'my beetle', 44, (0, 110), k=kk, fill=['#f7c65b', '#f4a48a', '#a9d0b6', '#b7cbe4', '#f0cfa6'][i], f='cap')
        if t > mt - .3:
            k = ease(t, mt - .3, mt + .5); line([(300, 360), (650, 390), (960, 340), (1300, 390), (1640, 350)], 9, 'accent', prog=k); text('meaning', 960, 120, 72, 'accent', k, 'ital')
    if zoom > 0:
        with at(a=zoom) if zoom < 1 else at():
            ground()
            for i, (x, t0, lab) in enumerate(((380, yo, 'yours'), (960, mi, 'mine'), (1540, em, 'hers'))):
                o = ease(t, t0 - .1, t0 + .4); cl = ['#d1603f', '#3f7f8c', '#e0a52e'][i]
                shape(box(x - 230, 380, 460, 400), cl, 7, smooth=False, seed=i); shape(box(x - 200, 410, 400, 340), '#2a211c' if o < .5 else '#fbf0da', 5, smooth=False, seed=i + 5)
                with at(x - 236, 380, 1, -1.0 * o): shape(box(0, -56, 474, 58), cl, 7, smooth=False, seed=i + 9)
                if o > .5:
                    if i == 0: beetle(x + 40 * math.sin(t * 1.2), 610, 1.5, .2 * math.sin(t * 1.5))
                    if i == 1: rhino(x, 742, .52, 1, blink=(t * 1.0) % 2.2 < .15)
                    if i == 2:
                        for q in range(4): line([(x - 200, 410), (x - 200 + 130 * math.cos(q * .52), 410 + 130 * math.sin(q * .52))], 2.5, a=.6)
                        for r in (50, 90, 125): line(arc(x - 200, 410, r, 0, 1.57, 5), 2.5, a=.6)
                text(lab, x, 868, 50, 'text', ease(t, t0 - .1, t0 + .3), 'ital')

def duck(S, t):
    ground(); rule('§3', 'Seeing', ease(t, .2, .8)); d, r = S.cue('duck') - .1, S.cue('rabbit') - .1; nl = S.line(2)[0]; w2 = S.line(3)[0]
    dk = ease(t, d, d + .5) * (1 - ease(t, r - .5, r - .1)); rb = ease(t, r, r + .5) * (1 - ease(t, nl - .2, nl + .3))
    if dk:
        vgrad(0, 640, W, 440, '#8fc0c9', '#cfe3e0', dk * .9); [line([(120 + i * 330 + 20 * math.sin(t + i), 730 + 46 * (i % 3)), (200 + i * 330 + 20 * math.sin(t + i), 718 + 46 * (i % 3)), (280 + i * 330 + 20 * math.sin(t + i), 730 + 46 * (i % 3))], 5, '#3f6f7f', dk) for i in range(6)]
        for i in range(4): x = 210 + i * 56; line([(x, 800), (x + 12 * math.sin(t + i), 470 + 30 * i)], 8, '#5c8a56', dk); shape(ell(x + 12 * math.sin(t + i), 470 + 30 * i, 13, 44), '#7a4a2a', 4, a=dk)
        bubble(1500, 250, 'Quack.', 74, (-170, 90), a=dk, f='ital')
    if rb:
        vgrad(0, 720, W, 360, '#a9c97a', '#d8e0b0', rb * .9)
        for i in range(26): x = 40 + i * 74; line([(x, 800), (x + 8 * math.sin(t * 1.5 + i), 700 + 30 * rnd(i, 2))], 6, '#5c8a56', rb)
        with at(1560, 700, 1.0, .5, a=rb): shape([(-30, -110), (30, -110), (8, 110), (-6, 110)], '#e2792e', 5); [line([(0, -110), (q * 28, -190)], 9, '#5c8a56') for q in (-1, 0, 1)]
        bubble(1500, 230, '…', 90, (-170, 90), a=rb, f='cap')
    duck_rabbit(960, 470, 1.35, prog=ramp(t, .0, 1.0), w=8)
    if t > nl:
        k = 1
        ph = (t - nl) * 1.3; a, b = .5 + .5 * math.cos(ph), .5 - .5 * math.cos(ph)
        text('duck', 330, 520, 100, 'accent', .25 + .75 * a, 'ital'); text('rabbit', 1570, 520, 100, '#2f7f6b', .25 + .75 * b, 'ital')

def bottle_(S, t):
    ground(); glow(960, 300, 900, '#fff6dc', .8, skia.BlendMode.kSoftLight); g = S.line(1)[0]; w_ = S.cue('way', 1) - .2; op = S.cue('open') - .2
    shape(box(-40, 878, 2000, 300), '#e4c594', 6, smooth=False); 
    # what the fly wants: the window
    window(1480, 190, 300, 400, '#bfe0ea', False); dot(1700, 280, 34, '#f7c65b')
    k = 1.22; with_ = at(860, 878, k)
    hits = 1.25; ph = (t % hits) / hits; hx = 860 + lerp(20, 218, ease(ph, 0, .42) if ph < .42 else 1 - ease(ph, .42, 1)); hy = 560 + 90 * noise(t // hits * 3.7 + ph * .8, 2)
    bottle(860, 878, k, front=False); fly(hx, hy, 1.35, .15 * noise(t * 4, 7) + (0 if ph < .5 else .5 * math.sin(ph * 6))); bottle(860, 878, k, back=False)
    if .40 < ph < .58 and t > .3: [line([(1110 + 26 * math.cos(a), hy + 26 * math.sin(a)), (1110 + 58 * math.cos(a), hy + 58 * math.sin(a))], 7, 'accent') for a in (-.7, 0, .7)]
    if g < t < w_ + .6: a = bump(t, g + .4, w_ + .4); line([(hx + 40, hy), (1470, 380)], 4, 'soft', a, dash=(14, 14), amp=0)
    if t > w_:
        a = ease(t, w_, w_ + .5); line([(860, 560), (800, 640), (860, 700), (860, 850)], 8, 'accent', prog=ramp(t, w_, w_ + 1.1)); line([(826, 818), (860, 856), (894, 818)], 8, 'accent', prog=ramp(t, w_ + .9, w_ + 1.2))
        text('way out', 385, 660, 64, 'accent', ease(t, w_ + .4, w_ + .9), 'ital'); line([(400, 690), (560, 850), (820, 862)], 5, 'accent', prog=ramp(t, w_ + .7, w_ + 1.2))

def cinema(S, t):
    ground(); r = S.cue('then') - .15; f = S.cue('front') - .2
    if t < r:
        vgrad(0, 0, W, 870, '#e9d5a8', '#f0e0bd'); vgrad(0, 870, W, 300, '#c49a68', '#e6d5b2'); line([(0, 870), (W, 870)], 5)
        shape(box(1180, 150, 560, 340), '#4b6b62', 8, smooth=False); text('What is a game?', 1460, 330, 58, '#f3ecd8', .9, 'ital', raw=True); [(line([(1130 + i * 190 - 30, 760), (1130 + i * 190 - 34, 880)], 8), line([(1130 + i * 190 + 34, 760), (1130 + i * 190 + 38, 880)], 8), shape(box(1130 + i * 190 - 48, 748, 100, 16), '#a5743a', 4, smooth=False)) for i in range(4)]; 
        x0 = 640
        line([(x0 - 190, 880), (x0 + 120, 640)], 15, '#a5743a'); line([(x0 - 60, 640), (x0 + 210, 880)], 15, '#a5743a'); line([(x0 - 190, 470), (x0 - 40, 760)], 15, '#a5743a')
        shape([(x0 - 190, 466), (x0 - 150, 440), (x0 + 10, 700), (x0 + 130, 640), (x0 + 140, 672), (x0 - 10, 760)], '#d1603f', 5, smooth=False); [line([(x0 - 170 + q * 40, 454 + q * 66), (x0 - 130 + q * 38, 480 + q * 58)], 6, '#fbf0da') for q in range(4)]
        person(x0 + 10, 910, 1.0, 'w', sit=True, lean=-.38, hands=((70, -300), (50, -440)), tilt=.45, brow=1, seed=1)
        n = int(ramp(t, S.cue('silences') - 1.6, S.cue('silences') + .8) * 6.9)
        for i in range(n): dot(560 + i * 40, 210, 8)
        for i in range(4): person(1130 + i * 190, 880, .8, crowd(i + 3), f=-1, sit=True, hands=((74, -262), (66, -250)), eyes=1 if (t + i * .7) % 2.6 > .2 else 0, seed=95 + i)
    else:
        u = t - r; vgrad(0, 0, W, H, '#1d1512', '#0d0908'); fl = .9 + .1 * noise(t * 14)
        with clip(box(260, 70, 1400, 640)):
            vgrad(260, 70, 1400, 640, '#f4e2b8', '#e8b98a'); shape([(200, 720), (200, 520), (420, 520), (430, 380), (560, 380), (580, 540), (900, 560), (1200, 470), (1260, 350), (1400, 350), (1420, 500), (1700, 540), (1700, 720)], '#c9764a', 5); dot(1080, 230, 62, '#fff6dc')
            gx = 260 + ((u * 430 + 60) % 1900) - 250; b = abs(math.sin(t * 9)) * 26
            with at(gx, 650 - b, 1.0):   # a rider
                shape([(-150, -90), (-140, -150), (60, -150), (110, -220), (170, -226), (200, -180), (150, -170), (110, -90), (90, -70), (-130, -70)], '#5a3a26', 5)
                for q, s in enumerate((-120, -90, 70, 100)): a = math.sin(t * 9 + q * 1.4) * .7; line([(s, -80), (s + 50 * math.sin(a), -36), (s + 80 * math.sin(a), 4)], 15, '#5a3a26')
                shape([(-50, -150), (-44, -250), (10, -250), (14, -150)], '#3f6f9f', 5); shape(ell(-14, -280, 27), SKIN, 5); shape([(-70, -292), (-44, -300), (-40, -344), (12, -344), (16, -300), (44, -292)], '#d9b06a', 5, smooth=False); line([(-146, -140), (-190, -90 + 10 * math.sin(t * 8))], 11)
        shape(box(260, 70, 1400, 640), None, 12, smooth=False); glow(960, 500, 1100, '#f4e2b8', .16 * fl)
        for i in range(8): back_of_head(150 + i * 235, 1010, .72, i + 11) if t > r and i != 9 else None
        fillrect(0, 880, W, 200, '#0d0908', .6)
        # in the very front row, far too close
        with at(960, 1395 - 30 * ease(t, f, f + .4), 2.05):
            limb([(0, -370), (0, -396)], 42, SKIN); shape([(-120, -200), (-112, -330), (-60, -366), (60, -366), (112, -330), (120, -200)], LOOKS['w']['coat'], 4)
            for s in (-1, 1): shape(ell(s * 50, -428, 10, 15, 8), SKIN, 3)
            shape([(-50, -420), (-56, -470), (-34, -508), (-10, -504), (10, -520), (36, -506), (56, -466), (50, -416), (30, -386), (0, -380), (-32, -386)], LOOKS['w']['hair'], 4)

def hospital(S, t):
    ground(); vgrad(0, 0, W, 870, '#dfe8e0', '#efe9d6'); vgrad(0, 870, W, 300, '#b9c4b4', '#e6e0cc'); line([(0, 870), (W, 870)], 5); m = S.line(1)[0]; a_ = S.cue('advised') - .1; nt = S.cue('not')
    for x in (300, 1240): window(x, 120, 230, 300, '#bfd6de', False)
    beds = [820, 1480]
    for i, x in enumerate(beds):
        shape(box(x - 190, 700, 420, 100), '#fffaf0', 5, smooth=False, raw=True); line([(x - 190, 640), (x - 190, 870)], 12); line([(x + 230, 700), (x + 230, 870)], 12); shape(ell(x - 130, 690, 66, 30), '#fffaf0', 5, raw=True)
        with at(x - 110, 640, .95, -.12): head(crowd(i + 5), brow=-1.1 if (t > nt - .2 and i == 0) else -.2, talk=.8 if t > nt + .1 and i == 0 else 0, seed=400 + i)
        shape([(x - 90, 720), (x - 60, 690), (x + 120, 690), (x + 232, 712), (x + 232, 806), (x - 90, 806)], ['#8fb3c9', '#d9a08a'][i], 5)
    x = lerp(-150, 560, ease(t, .2, m + .4)); mv = .2 < t < m + .2
    # the trolley, then the whisper
    tx = min(x, 560) - 0
    lean = .16 * ease(t, a_ - .3, a_ + .2)
    with at(tx - 210, 890):
        for q in (-80, 80): line([(q, -20), (q, -230)], 9); shape(ell(q, -14, 15), '#2b2b2e', 4)
        for q in (-230, -120): shape(box(-104, q, 208, 16), '#c9d2cc', 5, smooth=False)
        for q in range(5): shape([(-86 + q * 40, -232), (-86 + q * 40, -270), (-78 + q * 40, -286), (-66 + q * 40, -286), (-58 + q * 40, -270), (-58 + q * 40, -232)], ['#a5532e', '#3f7f8c', '#e0a52e', '#5c8a56', '#7f5a8c'][q], 4, smooth=False)
    sh = math.sin((t - a_) * 9) * 16 if a_ < t < nt + .8 else 0
    person(tx, 890, 1.02, dict(LOOKS['w'], coat='#eef0ea', shirt='#dfe5e0'), walk=t * 8 if mv else None, lean=lean, hands=((110, -262), (118 + sh, -330)) if t > m else ((40, -230), (-60, -250)), talk=.6 * abs(math.sin(t * 9)) if a_ < t < nt + .5 else 0, brow=-.3, seed=1)
    if t > m + .3: 
        with at(lerp(680, 720, 0) , 600 if t < nt else lerp(600, 1100, ramp(t, nt + .3, nt + .8) ** 2)): shape(box(-20, -34, 40, 48), '#a5532e', 4, smooth=False); shape(box(-14, -48, 28, 14), '#fffaf0', 4, smooth=False)
    bubble(880, 330, 'Don’t.', 86, (-170, 130), k=pop(t, nt - .2, .3) , f='ital')

def end(S, t):
    I.look('cool'); I.c.drawPaint(skia.Paint(Color=col('#0d0b0a', 1, True))); I.look('night'); s2, l3 = S.line(1)[0], S.line(2)[0]; q = S.cue('tell') - .1
    a = ease(t, .2, 1.8) * (1 - ease(t, S.dur - .8, S.dur))
    picture('late', 1330, 540, 860, a=a, frame=0, zoom=lerp(1.0, 1.09, t / S.dur), py=.35, melt=(300, 160, 300, 380), crop=(0, 0, 1, .82))
    text('29 April 1951', 150, 400, 56, '#e3c79a', ease(t, 1.5, 2.5) * (1 - ease(t, s2 - .4, s2)), 'ital', 'l', raw=True)
    o = ease(t, s2, s2 + .8) * (1 - ease(t, l3 - .5, l3))
    if o: book(400, 480, 360, 500, '#2f4c56', 'Philosophical\nInvestigations', a=o, r=-.03, size=44, sub='1953'); [text(s, 640, 380 + i * 60, 34, '#a98c66', o * ease(t, S.cue('never') - .3, S.cue('never') + .5) * .0, 'ital', raw=True) for i, s in enumerate(['?'])]
    o = ease(t, q, q + 1); text('“Tell them I’ve had', 140, 470, 84, '#fbf0da', o * a, 'ital', 'l', raw=True); text('a wonderful life.”', 140, 575, 84, '#fbf0da', ease(t, q + 1.0, q + 2) * a, 'ital', 'l', raw=True)

def again(S, t):
    di, st, mk, en = S.cue('diagram') - 1.6, S.cue('stir') - .15, S.cue('point') - .5, S.cue('end') - .15; o2 = S.line(2)[0]
    k = 1.12
    with cam(lerp(1.3, 1.05, ease(t, st - .5, st + .5)), lerp(1450, 1100, ease(t, st - .5, st + .5)), lerp(600, 550, ease(t, st - .5, st + .5))):
        set_room(poker_=t < st, lit=1); shade()
        if t >= st:
            if t < mk: person(1010, 876, 1.0, 'w', lean=.25, hands=((96, -230), (104, -210 + 12 * math.sin(t * 9))), held=lambda x, y: poker(x, y, .28 + .1 * math.sin(t * 9), .9, heat=.8), seed=1)
            elif t < en: person(1010, 876, 1.0, 'w', f=-1, hands=((70, -260), (120, -340 + 26 * math.sin(t * 8))), held=lambda x, y: poker(x, y, -.7 + .3 * math.sin(t * 8), .9, heat=.4), brow=1, talk=.7 * abs(math.sin(t * 9)), seed=1); person(640, 876, .98, 'popper', lean=-.1, brow=-1, hands=((90, -330), (80, -300)), seed=2)
            else:
                v = t - en; door(500, 866, 1.1, .8 * (1 - ease(v, .8, 1.0)))
                poker(1010, 872, .06, .98); 
                if v < .85: person(lerp(760, 520, v / .85), 876, 1.0, 'w', f=-1, walk=t * 11, brow=1, seed=1, a=1 - ease(v, .6, .85))
    if t < o2 + .2:
        a = ease(t, di, di + .5) * (1 - ease(t, o2 - .2, o2 + .2))
        if a > 0:
            I.look('cool')
            with at(a=a) if a < 1 else at():
                ground(); grid(.16); p = ramp(t, di + .2, di + 1.4); 
                line([(560, 470), (1330, 470)], 22, prog=p, amp=0); line([(560, 470), (1330, 470)], 14, '#33424c', prog=p, amp=0); line([(1270, 470), (1290, 535), (1250, 560)], 12, prog=ramp(p, .7, 1), amp=0); shape(ell(500, 470, 74, 28), '#4a5862', 6, prog=p)
                line([(426, 640), (1330, 640)], 3, 'accent', prog=p, amp=0); [line([(x, 620), (x, 660)], 3, 'accent', p, amp=0) for x in (426, 1330)]
                for i, (s, x, y, x1, y1) in enumerate((('a.  handle', 420, 300, 490, 438), ('b.  shaft', 860, 300, 880, 452), ('c.  hook', 1330, 300, 1285, 500))): text(s, x, y, 42, 'text', ramp(p, .3 + i * .2, .5 + i * .2), 'ital'); line([(x + 10, 318), (x1, y1)], 2.5, 'accent', prog=ramp(p, .3 + i * .2, .5 + i * .2), amp=0)
                text('Fig. 1', 960, 780, 40, 'soft', p, 'ital')
            I.look('night')

def way_out(S, t):
    """The fly finds the hole it came in by, and the morning."""
    l2, l3 = S.line(1)[0], S.line(2)[0]; go = S.cue('what') - .3; ex = l3 - .3; dawn = ease(t, l3 - 1.2, l3 + 3)
    z = lerp(3.6, 1.0, ease(t, ex + .2, ex + 3.6))
    B = (1480, 374); k = .24
    # path of the fly, in room coordinates
    if t < go:
        ph = (t % 1.1) / 1.1; q = ease(ph, 0, .42) if ph < .42 else 1 - ease(ph, .42, 1); d = 1 if int(t / 1.1) % 2 else -1
        x, y, r = B[0] + d * 44 * q, B[1] - 78 - 16 * noise(t // 1.1 * 2.3, 4), 0 if d > 0 else math.pi
    else:
        P_ = [(B[0], B[1] - 80, go), (B[0] - 6, B[1] - 62, go + .9), (B[0], B[1] - 40, go + 1.7), (B[0], B[1] - 6, ex), (B[0] - 60, B[1] + 14, ex + .5), (B[0] - 150, B[1] - 90, ex + 1.3), (1000, 200, ex + 2.3), (620, 330, ex + 3.2), (330, 330, ex + 4.2), (310, 300, ex + 5.2)]
        x, y = P_[-1][:2]; r = math.pi
        for (x0, y0, t0), (x1, y1, t1) in zip(P_, P_[1:]):
            if t0 <= t < t1: u = ease(t, t0, t1) if t < ex else ramp(t, t0, t1); x, y = lerp(x0, x1, u), lerp(y0, y1, u); r = math.atan2(y1 - y0, x1 - x0); break
        if t > ex: x += 14 * noise(t * 3, 1); y += 18 * noise(t * 3.3, 2)
    away = ease(t, ex + 3.6, ex + 4.8)
    with cam(z, lerp(B[0] - 20, 960, ease(t, ex + .2, ex + 3.6)), lerp(B[1] - 50, 540, ease(t, ex + .2, ex + 3.6))):
        set_room(bottle_=False, moon=dawn < .4, dawn=dawn, lit=1 - .6 * dawn, poker_=False); poker(1010, 872, .06, .98)
        if dawn: glow(300, 370, 1100, '#ffd9a0', .55 * dawn); shape([(180, 570), (430, 570), (900, 1000), (420, 1000)], '#ffe2ae', 0, smooth=False, a=.25 * dawn, raw=True, amp=0)
        inside = t < ex; bottle(*B, k, front=False)
        if inside: fly(x, y, .30, r)
        bottle(*B, k, back=False)
        if not inside: fly(x, y, lerp(.34, .8, ease(t, ex, ex + 2)) * (1 - .8 * away), r, a=1 - ease(t, ex + 4.6, ex + 5.2))
        vignette(.62 * (1 - .75 * dawn))

def coda(S, t):
    p = S.line(1)[0]; k = lerp(1, 1.9, ease(t, S.line(0)[1] + .1, p + .2))
    with cam(k, lerp(960, 420, ease(t, S.line(0)[1] + .1, p + .2)), lerp(540, 640, ease(t, S.line(0)[1] + .1, p + .2))):
        set_room(bottle_=True, moon=False, dawn=1, lit=.4, poker_=False, curt=False); glow(300, 370, 1100, '#ffd9a0', .55); poker(1010, 872, .06, .98)
        for x, s in ((96, 1),): curtain(x, 130, 130, 640, seed=s)
        # something is standing behind the other curtain
        b = 1 + .05 * math.sin(t * 2.2); rhino(470, 850, .74, 1, blink=(t % 2.4) < .14 or p + .5 < t < p + .75)
        curtain(392, 130, 250, 690, bulge=1.1 * b, seed=2); line([(70, 126), (700, 126)], 12, '#b98a3c')
        vignette(.16)

def credit(S, t):
    ground(); a = ease(t, .2, 1); text('The Fly in the Bottle', 960, 300, 92, 'text', a); text('瓶中之蝇', 960, 385, 50, 'accent', a, 'zh')
    text('Created by Uio and Claude Code', 960, 500, 42, 'text', ease(t, .5, 1.3), 'ital')
    for i, s in enumerate(['Photographs: Moritz Nähr, Johann Horváth, Karl Scherb, William Eccles and others; public domain, via Wikimedia Commons', 'Music: Schubert and Brahms, played on the Salamander Grand Piano by Alexander Holm (CC BY 3.0), from Mutopia Project editions', 'Narration: synthetic voice, Kokoro-82M']): text(s, 960, 640 + i * 48, 28, 'soft', ease(t, 1, 1.8), 'serif')
    # outside the bottle at last, and sitting on it
    bottle(1640, 520, .42); u = ease(t, 1, 4.6); fly(lerp(-60, 1640, u), lerp(420, 222, u) - 130 * math.sin(u * 7) * (1 - u), .95, 0, on=u < 1)
SCENES = dict(quit=('cool', quit_), school=('cool', school), house=('cool', house), train=('cool', train), viva=('cool', viva), gesture=('cool', gesture), tools=('paper', tools), slab=('paper', slab), city=('paper', city), games=('paper', games), faces=('paper', faces), beetle=('paper', beetle_), duck=('paper', duck), bottle=('paper', bottle_), cinema=('paper', cinema), hospital=('paper', hospital), end=('night', end), again=('night', again), way_out=('night', way_out), coda=('night', coda), credit=('paper', credit))
