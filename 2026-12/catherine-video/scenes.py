"""What is cut when. A beat is one set-up of the camera: a relief that is being cut into another, where the camera stands, and the light."""
from art import *
HIGH = dict(light=(-.48, .36, .86), key=.98)            # for small things, whose shadows would be too long
DAY, LOW = dict(), dict(light=(-.86, .30, .26), key=1.5, amb=.70)
def beat(t, b, a='plain', cut=None, kind='out', cam=((0, 10.8, 0, 0),), light=DAY, mark=None, **o): return dict(t=t, a=a, b=b, cut=cut, kind=kind, cam=cam, light=light, mark=mark, **o)
def push(s, t, v0, v1, x0, y0, x1=None, y1=None, d=9.): return ((t, v0, x0, y0), (t + d, v1, x0 if x1 is None else x1, y0 if y1 is None else y1))
@lru_cache(None)
def plan(sid):
    s = timeline()['by'][sid]; c, e, w = s.c, s.e, s.w; W0 = push(s, 0, 10.8, 10.3, 0, .05, d=14)
    near = lambda t, v, x, y, d=8., k=.94: ((t, v, x, y), (t + d, v * k, x, y))
    if sid == 'order':
        def m(t): return [(drawing('face'), ss(c(0) + .3, w(0, 'профиль') + 1.2, t)), (drawing('hair'), ss(c(0) + 1.8, w(0, 'профиль') + 1.6, t)), (drawing('order'), ss(c(0, 1), e(0) + .3, t))]
        return [beat(0, 'half', cut=(c(1) - .2, c(1, 1) + 1.0), cam=W0, mark=m), beat(c(2) - .25, 'half', cam=near(c(2), 7.2, 1.9, .5), mark=m), beat(c(2, 1) - .2, 'half', cam=near(c(2, 1), 3.5, -1.9, .95), mark=m)]
    if sid == 'title': return [beat(0, 'name', cut=(.1, 2.7), kind='sweep', cam=push(s, 0, 11.2, 10.5, 0, .05, d=6))]
    if sid == 'stone': return [beat(0, 'steps', cut=(w(0, 'Под') - 1.2, w(0, 'тёмный') + .3), kind='sweep', cam=((c(0, 1), 10.8, 0, .05), (w(0, 'Запомните') + 1.6, 6.4, 5.9, .75)))]
    if sid == 'sophie':
        def m(t): return [(drawing('cat'), ss(c(0) + .1, c(0) + 1.5, t) * (t < c(1) - .1)), (drawing('strike'), ss(e(0) - 2.0, e(0) - 1.3, t) * (t < c(1) - .1)), (drawing('sophie'), ss(c(1), c(1) + 2.3, t))]
        n = c(7) - .3
        return [beat(0, 'sophie_half', cut=(.1, c(0, 1) + .6), cam=W0, mark=m), beat(c(2) - .3, 'teachers', cut=(c(2) - .5, c(2) + 2.2), kind='sweep', cam=push(s, c(2), 10.8, 10.3, 0, .05)), beat(c(3) - .3, 'barefoot', cut=(c(3) - .6, w(3, 'Босиком') - .2), kind='at', at=(6.8, 1.5), cam=((c(3), 10.8, 0, .05), (w(3, 'Босиком') + 1.2, 6.6, -.4, -.05)), light=dict(light=(.72, .38, .52), key=.92, amb=.8)),
                beat(c(4) - .3, 'fever_bed', cut=(c(4) - .7, c(4) + 2.0), cam=push(s, c(4), 10.8, 9.6, 0, .05, -.8, -.1), light=dict(light=(-.5, .7, .45), key=.85, amb=.9)), beat(c(5) - .3, 'priests', cut=(c(5) - .8, c(5) + 1.6), cam=push(s, c(5), 10.8, 10.2, 0, .05)), beat(c(6) - .3, 'fever_bed', cam=near(c(6), 5.0, -6.0, .25)),
                beat(n, 'renamed', a='sophie_half', cut=(c(7, 1) - .1, c(7, 1) + 1.6), kind='sweep', cam=push(s, n, 10.8, 10.2, 0, .05), mark=lambda t: [(drawing('cat'), ss(c(7), c(7, 1) - .1, t))])]
    if sid == 'rat':
        sw = lambda a, k=.3: lambda t: 7.5 * math.exp(-k * max(t - a, 0)) * math.cos((t - a) * 2.5) + 1.2 * math.sin(t * 2.1)
        return [beat(0, 'toy', cut=(.1, c(0, 1) + .8), kind='sweep', cam=W0), beat(c(1) - .3, 'court_bare', cut=(c(1) - .9, c(1, 1) - .2), kind='at', at=(.3, 2.), cam=((c(1), 8.6, .6, .75), (c(1, 1), 8.6, .6, .75), (c(1, 1) + 1.6, 9.7, .5, .30)), swing=sw(c(1, 1) - .6)), beat(c(2) - .3, 'court_bare', cam=near(c(2), 6.6, -5.7, .55), swing=sw(c(1, 1) - .6)), beat(c(3) - .3, 'court_bare', cam=push(s, c(3), 10.8, 10.3, 0, .05), swing=sw(c(3))),
                beat(c(4) - .3, 'sophie', cam=near(c(4), 5.4, -1.9, .9)), beat(c(4, 1) - .2, 'court_bare', cam=near(c(4, 1), 3.9, 1.0, 1.55), swing=sw(c(4, 1), .5)), beat(c(5) - .3, 'sophie', cam=push(s, c(5), 9.4, 8.6, 1.0, .05, .7, .1))]
    if sid == 'uniform': return [beat(0, 'crowned', cut=(.1, c(0) + 2.2), cam=W0), beat(c(1) - .3, 'rider', cut=(c(1) - .6, c(1, 1) - .3), kind='sweep', cam=push(s, c(1), 11.2, 10.0, .2, .15)), beat(c(2) - .3, 'gone', a='crowned', cut=(c(2, 0) + 1.6, c(2, 1) + .3), kind='sweep', cam=push(s, c(2), 10.8, 9.8, 0, .05, -.8, .05), light=dict(light=(-.80, .36, .40), key=1.1, amb=.8)), beat(c(3) - .3, 'portrait', cut=(c(3) - .5, c(3, 1) + .2), cam=push(s, c(3), 10.8, 10.2, 0, .05))]
    if sid == 'law':
        n = c(3); T = [n - .1, w(3, 'Премудрая') - .2, w(3, 'Мать') - .2]
        return [beat(0, 'book', cut=(.1, c(0) + 1.8), kind='sweep', cam=W0), beat(c(0, 1) - .2, 'deputies', cut=(c(0, 1) - .5, e(0) + .4), kind='sweep', cam=push(s, c(0, 1), 10.8, 10.2, 0, .05)), beat(c(1) - .3, 'deputies', cam=((c(1), 6.6, 1.2, .6), (c(1, 1), 6.3, 5.6, .9))), beat(c(1, 1) - .1, 'dark', cam=near(c(1, 1), 6.2, 5.0, .6), light=LOW), beat(c(2) - .3, 'deputies', cam=near(c(2), 5.6, -.2, -.1)),
                beat(n - .5, 'titles', cut=(T[0], T[2] + .9), kind='rows', rows=T, cam=push(s, n - .5, 10.9, 10.4, 0, .05)), beat(c(4) - .3, 'portrait', cam=near(c(4), 6.2, -1.4, .55)), beat(c(5) - .3, 'word', cut=(c(5, 1) - .2, c(5, 1) + 1.5), kind='sweep', cam=push(s, c(5), 10.8, 9.9, 0, .05))]
    if sid == 'scratch': return [beat(0, 'pocked', a='empire.0', cut=(c(0) + .8, c(0, 1) + 1.0), kind='at', at=(1., -1.), cam=push(s, 0, 10.8, 9.4, 0, .05, 1.2, .1, 10)), beat(c(1) - .3, 'scratch', cut=(c(1) - .7, c(1, 1) - .2), kind='sweep', cam=((c(1), 10.8, 0, .05), (c(1, 1), 10.6, 0, .05), (c(1, 1) + 2.6, 5.4, -.4, .8))), beat(c(2) - .3, 'waiting', cut=(c(2) - .7, c(2, 1) + .2), kind='sweep', cam=push(s, c(2), 10.8, 10.2, 0, .05)), beat(c(3) - .5, 'waiting', cam=near(c(3) - .5, 4.6, 6.4, 1.2)), beat(c(4) - .3, 'medal', cut=(c(4) - .7, c(4) + 2.0), cam=push(s, c(4), 10.8, 8.6, 0, .05, 0, .6, 7))]
    if sid == 'fever': return [beat(0, 'teachers', cam=near(0, 6.4, -4.9, .8)), beat(c(0, 1) - .2, 'pictures', cut=(c(0, 1) - .6, c(0, 1) + 2.2), kind='sweep', cam=push(s, c(0, 1), 9.6, 11.2, 0, .3, 0, .3, 7), light=HIGH), beat(c(1) - .3, 'cabinet', cam=((c(1), 2.7, -1.25, 1.45), (c(1, 1) + 2.2, 7.4, 0, .5)), light=HIGH), beat(c(2) - .3, 'baskets', cut=(c(2) - .7, c(2) + 2.2), kind='sweep', cam=push(s, c(2), 10.8, 10.2, 0, .05)), beat(c(3) - .3, 'baskets', cam=near(c(3), 4.4, -4.7, -.3)), beat(c(4) - .3, 'cabinet', cam=((c(4) - .3, 3.0, 2.6, 1.3), (e(4), 11.8, 0, .35)), light=HIGH)]
    if sid == 'dark': return [beat(0, 'dark', a='portrait', cut=(c(0, 1) - .3, e(0) + 1.6), kind='at', at=(-3., 0.), cam=push(s, 0, 10.8, 10.2, 0, .05, d=12), fall=(c(0, 1) - 1.2, e(0) + 1.)), beat(c(1) - .4, 'dark', cam=((c(1), 6.6, 2.6, .5), (e(3), 6.3, 6.4, .75)), light=LOW), beat(c(4) - .4, 'pretender', cut=(c(4) - .8, c(4) + 2.6), kind='sweep', cam=push(s, c(4), 10.8, 10., 0, .05), light=LOW), beat(c(5) - .3, 'gallows', cam=push(s, c(5), 10.8, 10., 0, .05, .5, .05), light=LOW), beat(c(6) - .5, 'dark', cam=near(c(6) - .5, 3.6, 8.15, .25), light=LOW), beat(c(7) - .5, 'dark', cam=push(s, c(7), 7.4, 10.8, -1.6, .5, 0, .05, 8), light=LOW)]
    if sid == 'map': return [beat(0, 'empire.1', a='empire.0', cut=(w(0, 'юг') - .2, c(0, 1) - .2), kind='at', at=(2., -2.), cam=W0), beat(c(1) - .6, 'empire.2', a='empire.1', cut=(c(0, 1) + .2, c(1) + 2.6), kind='at', at=(-2.2, 2.4), cam=push(s, c(1) - .6, 10.3, 8.4, 0, .05, -1.6, .2, 8)), beat(c(2) - .3, 'town', cut=(c(2) - .7, c(2) + 2.0), kind='sweep', cam=push(s, c(2), 10.8, 10.2, 0, .05)), beat(c(2, 1) - .2, 'village', cut=(c(2, 1) - .6, c(2, 1) + 2.0), kind='sweep', cam=push(s, c(2, 1), 10.8, 10.2, 0, .05)), beat(c(3, 1) - .2, 'village', cam=near(c(3, 1), 5.2, -4.4, .2)), beat(c(4) - .3, 'town', cam=push(s, c(4), 10.8, 10.3, 0, .05)), beat(c(4, 1) - .1, 'village', cam=near(c(4, 1), 7.6, 3.2, .6))]
    if sid == 'posterity': return [beat(0, 'together', cut=(.1, c(0, 1) + .8), cam=W0), beat(c(1) - .3, 'together', cam=near(c(1), 7.0, 0, .75)), beat(c(2) - .4, 'ending', cut=(c(2) - 1.0, c(2) + 1.4), cam=push(s, c(2), 10.8, 10.3, 0, .05), light=LOW), beat(c(3) - .3, 'pale', a='ending', cut=(c(3) + .4, c(3, 0) + 2.6), kind='sweep', cam=push(s, c(3), 10.8, 10.4, 0, .05)), beat(c(3, 1) - .1, 'night', a='ending', cut=(c(3, 1) + .3, c(3, 1) + 2.6), kind='sweep', cam=push(s, c(3, 1), 10.8, 10.4, 0, .05), light=LOW), beat(c(4) - .6, 'ending', cam=((c(4), 10.6, 0, .05), (e(4) + 2.6, 6.6, 4.0, .35)), light=LOW)]
    if sid == 'credit': return [beat(0, 'ending', cam=((0, 6.6, 4.0, .35), (8, 6.3, 4.3, .30)), light=LOW)]
    return [beat(0, 'portrait')]
def rows(T, span):
    """Three lines of words, each cut when it is said."""
    y = np.mgrid[:PH, :PW][0].astype('f4') / K - MH / 2; x = np.mgrid[:PH, :PW][1].astype('f4') / K - MW / 2; a, b = span; o = np.zeros((PH, PW), 'f4')
    for i, t in enumerate(T): m = (y < 5.6 - 2.45 * i) & (y >= 5.6 - 2.45 * (i + 1)) if i < 2 else y < .7; o[m] = ((t - a) / (b - a) + .22 * np.clip(x / 16 + .5, 0, 1))[m]
    return np.clip(o + noise()[..., 2] * .01, 0, 1).astype('f4')
def order_of(B):
    k = B['kind']
    if k == 'rows': return tex('o.rows', lambda: rows(B['rows'], B['cut']))
    return tex(f"o.{k}.{B['b']}.{B.get('at')}", lambda: order(relief(B['b']), {'at': 'from'}.get(k, k), B.get('at', (0., 0.))))
def current(t): s = at(t); u = t - s.start; return s, u, [b for b in plan(s.id) if b['t'] <= u][-1]
_live = {}
def live(key, a, n=1, d='f4'):
    """A map that changes with every frame."""
    g = gl(); a = np.ascontiguousarray(a)
    if key not in _live: t = _live[key] = g['c'].texture((a.shape[1], a.shape[0]), n, a.tobytes(), dtype=d); t.repeat_x = t.repeat_y = False
    else: _live[key].write(a.tobytes())
    return _live[key]
@lru_cache(1)
def _rat(): return relief('delinquent')
def picture(t, size=(W, H), samples=4, words_=True):
    s, u, B = current(t); v, x, y = keys(u, *((q[0], q[1:]) for q in B['cam'])); p = ease(*B['cut'], u) * .35 + .65 * ss(*B['cut'], u) if B['cut'] else 1.; A, T = tex(B['a'], lambda: relief(B['a'])), tex(B['b'], lambda: relief(B['b'])); o = dict(B['light'])
    if 'fall' in B: k = ss(*B['fall'], u); o = dict(light=tuple(lerp(i, j, k) for i, j in zip((-.70, .40, .50), LOW['light'])), key=lerp(1., 1.5, k), amb=lerp(1., .7, k))
    L = np.array(o.get('light', (-.70, .40, .50))); a = .10 * math.sin(t * .23); o['light'] = (L[0] * math.cos(a) - L[1] * math.sin(a), L[1] * math.cos(a) + L[0] * math.sin(a), L[2])          # the lamp is never quite still
    if 'swing' in B: M = cv2.getRotationMatrix2D(((.304 + MW / 2) * K, (4.86 + MH / 2) * K), B['swing'](u), 1.); h = cv2.warpAffine(_rat(), M, (PW, PH)); b = relief_(B['b']); m = np.clip((h - .02) * 12, 0, 1); T = live('rat', b * (1 - m) + np.maximum(h, b) * m)
    mk = None
    if B['mark']:
        P = B['mark'](u); key = tuple(round(q, 3) for _, q in P)
        if _live.get('mark key') != (s.id, key): _live['mark'] = live('mark tex', pencil(P), 4, 'f1'); _live['mark key'] = (s.id, key)
        mk = _live['mark']
    f = v / 10.8; im = shoot(A, T, order_of(B) if B['cut'] else tex('zero', lambda: np.zeros((PH, PW), 'f4')), p, pan=(x, y), view=v, mark=mk, markA=1. if mk else 0., ledge=y - 3.0 * f, lw=1.15 * f, size=size, samples=samples, **o)
    end = timeline()['duration']; d = ss(0, .6, t) * (1 - ss(end - 1.0, end - .1, t)); im = im if d >= 1 else (im * d).astype('u1'); return caption(im, t) if words_ and size == (W, H) else im
@lru_cache(3)
def relief_(k): return relief(k)
