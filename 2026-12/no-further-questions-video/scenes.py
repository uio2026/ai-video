"""What happens on each morning, and when. plan() is the one place that knows it: the pictures and the sounds both ask there."""
from look import *
from hall import DAYS, SWING, MOVES
F = 1 / FPS; HOLD = .42                                           # so long does the door stand open
@lru_cache(None)
def plan(i):
    """go: the hall is empty from here; shut: the door falls into its lock; lace, off, drop, cars (start, length, direction), kettle (starts, clicks)."""
    s = timeline()['by'][i]; n = len(s.lines) - 1; p = dict(cars=(), go=None)
    if i in DAYS and i != 'd30': p['go'] = {'d1': lambda: s.e(2) + 3.0, 'd3': lambda: s.e(0) + 1.5, 'd61': lambda: s.e(0) - .72, 'd66': lambda: 1.15}.get(i, lambda: min(s.e(n) + 1.15, s.dur - 1.15))()
    if p['go']: p['shut'] = p['go'] + HOLD + len(SWING) * F; p['off'] = p['go'] - .32; p['lace'] = p['go'] - {'d1': 2.1, 'd66': .8, 'd61': 1.2}.get(i, 1.5)
    if i == 'd31': p['shut'] = .45
    if i == 'd21': p['drop'] = s.e(2) + 1.15
    if i == 'd30': p['drop'] = s.e(4) + .85
    if i == 'sun': p['open'] = s.e(1) + 1.5
    p['cars'] = {'d1': ((5.2, 3.4, 1),), 'title': ((.7, 3.0, -1),), 'd16': ((1.2, 3.2, -1),), 'd30': ((s.c(1) + .4 if i == 'd30' else 0, 3.6, 1),)}.get(i, ())
    p['kettle'] = {'d1': (2.6, 0), 'd8': (.0, 1.7), 'd30': (.0, 2.2), 'd2': (0., 0), 'd5': (0., s.dur * .5), 'd12': (0., 1.5), 'd16': (0., 3.), 'd21': (0., 2.)}.get(i); return p
def cars(i, t):
    """The headlights of a passing car: eight places on the road, one after the other."""
    out = []
    for a, d, way in plan(i)['cars']:
        u = (t - a) / d
        if 0 < u < 1: x = 7 * (u if way > 0 else 1 - u); f = math.sin(math.pi * u) ** .6; out += [(f"{ {'title': 'E0'}.get(i, i)}-car{k}", np.array((1., .92, .78)) * UNIT['car'] * .75 * f * max(1 - abs(x - k), 0)) for k in range(8)]
    return out
def lit(name, w, kit, sunday=None):
    """The layers of one state of the hall."""
    L = [(f'{name}-sky', w['sky']), *([(f'{name}-glow', w['glow'])] if w['glow'].max() > 0 else [])] + ([(f'{name}-lamp', w['lamp'])] if w['lamp'].max() > 0 and name[:2] != 'E2' else [])
    if w['sun'].max() > 0: L.append((f'{name}-sun{sunday}' if sunday else f'{name}-sun', w['sun']))
    return L + ([(f'{name}-kitchen', w['kitchen'] * kit)] if kit > 0 else [])
def fadein(A, B, u): return [(n, w * (1 - u)) for n, w in A] * (u < 1) + [(n, w * u) for n, w in B] * (u > 0)
def morning_(i, t):
    s = timeline()['by'][i]; day, _, gone, rain = DAYS[i]; w = weights(day, rain); p = plan(i); w = {k: v * (1 + .018 * math.sin(t * .7 + day) + .012 * math.sin(t * 1.9)) if k in ('sky', 'glow', 'sun') else v for k, v in w.items()}
    kit = 1. + .012 * math.sin(t * 7.) * math.sin(t * 2.3); go = p['go']
    if i == 'd1': kit *= ss(2.25, 2.33, t)
    if go: kit *= (1 - .62 * bump(t, p['lace'] - .5, p['lace'] + .35, .22)) * (1 - ss(p['off'], p['off'] + .07, t))
    name = i
    if 'drop' in p and t >= p['drop']: k = int((t - p['drop']) * FPS); name = f'L-{min(k, 16):02d}'
    if go is None or t < go: return lit(name, w, kit) + cars(i, t)
    k = int((t - go - HOLD) * FPS); f = lambda a: lit(f'{gone}-{a:02d}', w, 0, day if day > 47 else None); return fadein(lit(name, w, 0), f(min(max(k, 0), len(SWING) - 1)), ss(go, go + .24, t))
def layers(i, t):
    s = timeline()['by'][i]; p = plan(i)
    if i in DAYS: return morning_(i, t)
    if i == 'title': return lit('E0-11', weights(1), 0) + cars(i, t)
    if i == 'd31':
        w = weights(31); k = int((t - p['shut']) * FPS) + len(SWING); return lit(f'E0-{min(max(k, 0), 11):02d}', w, 0)
    if i == 'sun':
        k = (t - p['open']) * FPS; w = weights(66); a = lit('E2-11', w, 0, 66); return a if k < -6 else fadein(a, [('O-00', np.ones(3))], ss(-6, 0, k)) if k < 0 else [(f'O-{min(int(k), 25):02d}', np.ones(3))]
    u = ss(.35, .75, t); x = MOVES * (.5 - .5 * math.cos(math.pi * clamp((t - 1.0) / 11.))); k = min(int(x), MOVES - 1); M_ = [(f'M-{k:03d}', np.ones(3) * (1 - x + k)), (f'M-{k + 1:03d}', np.ones(3) * (x - k))]; return fadein([('O-25', np.ones(3))], M_, u)
def picture(t):
    s = at(t); q = t - s.start; i = s.id; S = timeline()['S']; k = S.index(s); L = layers(i, q)
    if 0 < k and q < .2 and i not in ('title', 'sun', 'end'): L = fadein(layers(S[k - 1].id, S[k - 1].dur - 1e-3), L, ss(-.02, .2, q))
    text, ink, dust = None, 0., .5
    if i[0] == 'd': n = int(i[1:]); text = morning(n); ink = (ss(.12, .4, q) if i != 'd1' else ss(2.25, 2.4, q)) * (1 - ss(s.dur - .15, s.dur, q)) if i != 'd66' else ss(.12, .4, q)
    if i == 'title': text = TITLE; ink = ss(1.0, 2.1, q) * (1 - ss(s.dur - .5, s.dur - .1, q))
    if i == 'sun': text = morning(66); ink = 1 - ss(.6, 2.6, q)
    expo = 1.; opened = 0.
    if i == 'sun': opened = ss(plan(i)['open'], plan(i)['open'] + 1.6, q)
    if i == 'end': opened = 1.
    fade = ss(0, .8, t) * (1 - ss(s.dur - .7, s.dur - .1, q) if i == 'end' else 1); rain = {'d3': 1., 'd34': .9}.get(i, 0.)
    if rain and plan(i)['go'] and plan(i)['go'] < q < plan(i)['shut']: rain = 0.
    return caption(mixed(L, text, ink, t, rain, dust * (1 - .35 * opened) * (0 if rain else 1), fade, lerp(1., .40, opened), lerp(.78, .26, opened)), t)
