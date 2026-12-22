"""How November 2026 sounds: a mood of the band for every shot, and the noises that go with the pictures."""
import math
from scenes import CALL
from stage import at, end
from score import ball, button, click, creak, ding, paper, pop, rain, rumble, stamp, thunder, thunk, whoosh, wind

MUSIC = dict(
    open=lambda s: [(0., 'sun', 0), (end(s, 2) - .25, 'storm', 0)], title='title', rules='vibes',
    nv_letter=lambda s: [(0., 'soft', 0), (at(s, 3) + .1, 'storm', 0)], nv_argue='storm', nv_back=lambda s: [(0., 'grey', 0), (at(s, 2), 'sun', 0)],
    an_disclose=lambda s: [(0., 'soft', 5)], an_ipo=lambda s: [(0., 'grey', 5), (at(s, 4), 'storm', 5)], an_email=lambda s: [(0., 'vibes', 5)], an_sabotage='pad', an_study='pad',
    race_astra=lambda s: [(0., 'sun', 2)], race_models=lambda s: [(0., 'vibes', 2)],
    math_day=lambda s: [(0., 'soft', -2)], math_check=lambda s: [(0., 'vibes', -2)], math_more=lambda s: [(0., 'vibes', -2), (at(s, 2), 'storm', -2), (at(s, 3), 'sneak', -2), (at(s, 4), 'sun', -2)],
    sec_star=lambda s: [(0., 'sneak', 0)], sec_rest=lambda s: [(0., 'grey', 0), (at(s, 4), 'sun', 0)], dev=lambda s: [(0., 'grey', 2)], make=lambda s: [(0., 'sun', 5)], ship=lambda s: [(0., 'sun', 5)],
    bye='off', next=lambda s: [(0., 'vibes', 0), (at(s, 3, 1), 'title', 0)], end='title')


def extra(note, f):
    """The farewells have no tune: one chord, held from the first name to the last."""
    s = f.shot('bye'); a = s.start + at(s, 1) - .6
    for i, k in enumerate(('F3', 'C4', 'G4', 'A4', 'E5')): note(a + .5 * i, 'strs', k, 44, s.end - a - .5 * i - 1.4)
    s = f.shot('end'); [note(s.start + s.dur - 1.6 + .05 * i, 'vibes', k, 70, 1.4) for i, k in enumerate(('C5', 'E5', 'A5', 'D6'))]


def effects(put, f):
    T = lambda i, line, cap=0: f.shot(i).start + at(f.shot(i), line, cap); E = lambda i, line: f.shot(i).start + end(f.shot(i), line)
    wrong = lambda t: put(t, stamp(), .85); card = lambda t, p=0.: put(t, paper(), .5, p)
    t = E('open', 2) - .25; [card(T('open', 1, i), -.5 + .5 * i) for i in range(len(CALL))]; put(t, wind(6.5), .30); put(t + .2, rumble(2.2), .16)
    for i in range(3): wrong(t + .36 + i * .42); put(t + .3 + i * .42, thunder(), .34, -.6 + .5 * i)
    put(f.shot('title').start + .12, thunder(4.2), .55); put(f.shot('title').start, rain(4.), .07)
    r = T('rules', 0, 1); [put(r + .55 * i, pop(360 + 80 * i), .3, -.4 + .4 * i) for i in range(3)]; [put(T('rules', 1) + .035 * i, click(), .12, -.7 + .035 * (i % 40)) for i in range(38)]; [put(T('rules', 1, 1) + .045 * i, pop(420 + 9 * i), .06, .5) for i in range(30)]; [put(T('rules', 2, 1) + .25 * i, pop(300 + 50 * i), .2, .6) for i in range(5)]; put(T('rules', 3, 1), wind(4.6), .22, -.3); card(T('rules', 4))
    card(T('nv_letter', 0)); wrong(T('nv_letter', 1) + .26); put(T('nv_letter', 1) + .2, paper(), .4, -.6); t = T('nv_letter', 3); put(t + .1, thunder(4.4), .62, -.2); put(t, wind(6.), .24); put(t, paper(), .4, -.6)
    t = f.shot('nv_argue').start; put(t, wind(f.shot('nv_argue').dur + 1.), .34); [put(t + 1.6 + 1.5 * i, whoosh(.9), .24, .8 * (-1) ** i) for i in range(4)]; card(T('nv_argue', 2), .5)
    wrong(T('nv_back', 0) + .06); [put(q + .3, ding(1560 + 180 * i), .10, .4) for i, q in enumerate((T('nv_back', 1) + .3, T('nv_back', 1, 1), T('nv_back', 1, 2)))]; put(T('nv_back', 3, 1), creak(1.7), .13, .1); put(T('nv_back', 3, 1) + 1.8, thunk(60), .5, .4)
    put(T('an_disclose', 0, 1), paper(.4), .6); wrong(T('an_ipo', 0) + 1.26); t = f.shot('an_ipo').start; put(t, wind(5.), .18); [put(q, pop(f_), .25, .5) for q, f_ in ((T('an_ipo', 2, 1), 640), (T('an_ipo', 2, 1) + 1.9, 480), (T('an_ipo', 3, 1), 300))]
    t = T('an_ipo', 4); put(t, wind(8.), .36); put(t + .5, rain(7.), .10); [put(q, thunder(), g, p) for q, g, p in ((t + .2, .6, .3), (T('an_ipo', 4, 1), .4, -.5), (T('an_ipo', 4, 2), .5, .5))]
    t = T('an_email', 0, 2) - .2; [put(t + .85 * i, pop(330 + 45 * i), .3, -.5 + .16 * i) for i in range(int((T('an_email', 1) - t) / .85) + 1)]; put(T('an_email', 2), whoosh(.4), .3); put(T('an_email', 2) + .22, thunk(120), .4)
    [card(T('an_sabotage', i, j), p) for i, j, p in ((1, 0, -.4), (1, 1, .4), (1, 2, .4), (2, 0, -.4), (2, 2, .4), (3, 0, -.4))]; put(f.shot('an_sabotage').start, wind(8.), .16)
    card(T('an_study', 0, 1), .5); [put(q, thunk(140 - 30 * i), .3, -.1) for i, q in enumerate((T('an_study', 2) + .8, T('an_study', 2) + 2.6, T('an_study', 2, 1)))]
    wrong(T('race_astra', 1) - .04); [put(T('race_astra', 1, 1) + .11 * i, click(), .16, .5) for i in range(40)]; put(T('race_astra', 1, 2) + .5, ding(1980), .16, .5); [put(T('race_astra', 2, 1) + .5 + .06 * i, pop(320 + 22 * i), .10, .5) for i in range(20)]
    for row, n in enumerate((3, 2, 3)): [put(T('race_models', 1, row) + j * (1.35 if row < 2 else 1.5), pop(380 + 60 * (row * 3 + j)), .34, -.5 + .5 * j) for j in range(n)]
    put(T('race_models', 3) + .1, ball(5.), .42); [put(T('race_models', 2) + .12 * i, ding(1400 + 90 * i), .05, -.6 + .17 * i) for i in range(8)]
    [put(T('math_day', 1, 1) - .9 + 3. * (p / 98) ** .8, pop(300 + 9 * p), .13, -.8 + p / 60) for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97)]; wrong(T('math_day', 2, 1) + .06); put(T('math_day', 2) + .95, paper(), .5, -.2); put(T('math_day', 2, 1) + .2, paper(), .5, .3); [put(T('math_day', 3, 1) + .05 * i, click(), .13, -.5) for i in range(52)]; [put(T('math_day', 4, 1) + .11 * i, paper(.12), .30, .5) for i in range(16)]
    [put(T('math_check', 0, 1) - .7 + .35 * i, ding(1500 + 190 * i), .11, .5) for i in range(4)]; put(T('math_check', 1, 1) - .3, whoosh(1.7), .30); [put(T('math_check', 3) + 1. + .8 * i, creak(.35), .12, .5) for i in range(3)]; [put(T('math_check', 4, i) + .5 + .6 * j, ding(1650) if i == j else thunk(150), .11 if i == j else .22, .2 + .3 * j) for i in (0, 1) for j in (0, 1)]
    [put(T('math_more', 1, 1) + .22 + .42 * i, thunk(110), .5, -.3 + .6 * (i % 2)) for i in range(4)]; t = T('math_more', 2); put(t, wind(6.2), .36); put(t + .1, thunder(4.4), .70); put(t + 1., rain(5.), .09); [put(T('math_more', 3) + .3 + .03 * i, click(), .13, -.5 + .03 * i) for i in range(36)]; [put(T('math_more', 3, 2) + .2 + .055 * i, pop(420 + 12 * i), .10, -.5 + .03 * i) for i in range(36)]; put(T('math_more', 3, 2) + 2., ding(1980), .15)
    [put(q, thunk(120), .3, p) for q, p in ((T('math_more', 4) + .3, -.4), (T('math_more', 4, 1), 0.), (T('math_more', 5) + .8, .4))]; put(T('math_more', 5) + .8, rain(3.), .07)
    wrong(T('sec_star', 1, 1) + .06); [put(T('sec_star', 1, 2) + .3 + i * .17, click(), .30, .5) for i in range(int((T('sec_star', 2) - T('sec_star', 1, 2) - .6) / .17))]; put(T('sec_star', 2) + .1, ding(1400), .15, .2); put(T('sec_star', 2, 2), ding(1400), .15, .7); put(T('sec_star', 3), ding(2100), .16, .5); put(T('sec_star', 3, 1), creak(1.2), .24, .4); put(T('sec_star', 5) + .15, paper(), .5, .5)
    [card(T('sec_rest', i) + .1, -.2) for i in (0, 1, 2)]; put(T('sec_rest', 3) - .2, whoosh(2.4), .26, -.4); put(T('sec_rest', 3, 1), thunk(55), .7); put(T('sec_rest', 4) + .8, whoosh(2.2), .30, .4)
    wrong(T('dev', 1) + .26); t = T('dev', 1, 1); put(t + .3, whoosh(1.3), .16, .5); [put(T('dev', 2) + 1. + .1 * i, click(), .16, .5) for i in range(26)]; put(T('dev', 4, 1) - .2, thunk(90), .55, .5); put(T('dev', 4, 1) - .1, pop(180), .4, .5); t = T('dev', 5) + .6; b = T('dev', 5, 2) + .9; [put(t + .5 * i, click(), .30, .5) for i in range(int((b - t) / .5))]; put(b, ding(1760), .20, .5)
    for q in (T('make', 3, 1) + .15, E('make', 3) + .55): put(q - .07, button(), .95, .4); put(q + .09, button(True), .7, .4)
    [put(T('make', 4) + .3 + .55 * i, whoosh(1.1), .20, -.7 + .28 * i) for i in range(6)]
    a, b = T('ship', 0, 1) - .3, T('ship', 0, 2) + .5; put(a, rumble(b - a + .3), .42, .4); put(b - .05, thunk(48), 1.0, .4); put(b + .05, creak(.6), .12, .4); put(b + .15, ding(880), .12, .4)
    s = f.shot('bye'); put(s.start, wind(s.dur + 1.), .035)                                              # only the evening air
    s = f.shot('next'); put(T('next', 0, 1), paper(), .5); [card(q, p) for q, p in ((T('next', 1), -.4), (T('next', 1, 1), .4), (T('next', 1, 2), -.4), (T('next', 2), .4))]; put(T('next', 3), wind(s.end - T('next', 3) + 5.), .22); put(T('next', 3) + 1.4, thunder(4.), .34, -.4); put(T('next', 3, 1) - .1, whoosh(.35), .6); put(T('next', 3, 1) + .05, thunk(150), .45); put(T('next', 3, 1) + .6, rain(6.), .10)
