"""Everything that is cut into the stone. Each function returns a map of heights. Above .60 a thing is white, from .30 to .60 honey, below that it lies in the dark."""
from look import *

def plain(): return np.full((PH, PW), .985, 'f4')
def at_(P, x, y, s, flip=False): return [((-q[0] if flip else q[0]) * s + x, q[1] * s + y, *q[2:]) for q in P]

# ---------------------------------------------------------------- the Empress, in profile, looking to the right; the height of her face is three units
FACE = [(0.42, 2.42), (0.8, 2.16), (1.02, 1.8), (1.09, 1.45), (1.085, 1.24), (1.02, 1.07), (1.1, 0.9), (1.25, 0.68), (1.42, 0.46), (1.49, 0.33), (1.44, 0.22), (1.3, 0.17), (1.155, 0.135), (1.135, 0.05), (1.2, -0.035), (1.245, -0.1), (1.19, -0.165), (1.105, -0.185), (1.175, -0.225), (1.2, -0.3), (1.13, -0.385),
        (1.055, -0.46), (1.1, -0.58), (1.155, -0.72), (1.1, -0.88), (0.92, -1.0), (0.66, -1.03), (0.46, -1.087), (0.3, -1.205), (0.2, -1.398), (0.17, -1.649), (0.3, -1.901), (0.68, -2.138), (1.18, -2.389), (1.55, -2.789), (1.7, -3.529), (-2.6, -3.529), (-2.5, -2.641), (-1.95, -2.16), (-1.32, -1.79), (-1.04, -1.383), (-0.98, -0.9), (-1.0, -0.2), (-0.9, 0.9), (-0.5, 1.9)]
HAIR = [(.60, 2.34), (.28, 2.78), (-.30, 3.05), (-.98, 2.98), (-1.58, 2.58), (-1.94, 1.95), (-2.02, 1.22), (-1.86, .50), (-1.52, -.02), (-1.10, -.22), (-.72, -.05), (-.46, .28), (-.30, .62), (-.02, .78), (.10, 1.10), (.34, 1.50), (.52, 1.92)]
FRONT = [(.60, 2.30), (.50, 1.92), (.33, 1.50), (.10, 1.10), (-.04, .78), (-.32, .60), (-.50, .26), (-.78, -.04), (-1.08, -.18)]
def along(P, u): u = clamp(u) * (len(P) - 1); i = min(int(u), len(P) - 2); return np.array(P[i][:2]) + (np.array(P[i + 1][:2]) - np.array(P[i][:2])) * (u - i)
def strands(R, x, y, s, flip, n=40, seed=3):
    """Hair combed back from the face to the knot at the back of the head, as fine ridges and grooves."""
    G = np.random.default_rng(seed); back = [(-.30, 3.00), (-.95, 2.92), (-1.52, 2.52), (-1.84, 1.95), (-1.92, 1.35), (-1.80, .78), (-1.56, .30), (-1.34, .0)]
    for i in range(n):
        u = (i + .5) / n; a, b = along(FRONT, u), along(back, u); d = b - a; m = np.array((-d[1], d[0])) * (.10 - .34 * u) * -1; w = [a + d * v + m * math.sin(math.pi * v) + G.normal(0, .010, 2) for v in (0, .2, .4, .6, .8, 1)]
        R.line(spline(at_([tuple(q) for q in w], x, y, s, flip), False), (.070 + .03 * G.random()) * s, -.034 if i % 2 else .022)
def leaf(x, y, l, a): return placed(spline([(0, 0, 1), (.34, .17), (.72, .15), (1, 0, 1), (.72, -.13), (.34, -.16)]), x, y, l, a)
def bump(R, x, y, w, h, high, rot=0.):
    """Flesh: a soft rise or hollow without an edge."""
    r = 1.9 * max(w, h); x0, x1, y0, y1 = (int(clamp(v, 0, m)) for v, m in (((x - r + MW / 2) * K, PW), ((x + r + MW / 2) * K, PW), ((y - r + MH / 2) * K, PH), ((y + r + MH / 2) * K, PH)))
    if x1 - x0 < 2 or y1 - y0 < 2: return
    yy, xx = np.mgrid[y0:y1, x0:x1].astype('f4'); xx, yy = xx / K - MW / 2 - x, yy / K - MH / 2 - y; c, n = math.cos(math.radians(rot)), math.sin(math.radians(rot)); R.h[y0:y1, x0:x1] += high * np.exp(-2. * (((xx * c + yy * n) / w) ** 2 + ((yy * c - xx * n) / h) ** 2))
def features(nose=0., chin=0., brow=0., hook=0., lips=0., jaw=0.):
    """Another person's profile: the same points, pushed out or in."""
    o = []
    for a, b in FACE: g = lambda m, w: math.exp(-((b - m) / w) ** 2) * ss(.55, 1.0, a); o.append((round(a + nose * g(.36, .22) + hook * g(.78, .2) + chin * g(-.74, .2) + brow * g(1.4, .22) + lips * g(-.16, .14), 3), round(b - .10 * max(nose, 0) * g(.3, .15) - jaw * math.exp(-((b + 1.0) / .2) ** 2) * ss(.1, .5, a), 3)))
    return o
def head(R, x, y, s, flip=False, F=FACE, lo=.615, hi=.80, puff=.07, amp=1., ear=True, old=0.):
    """A face with everything in it, without hair. amp: how deep the modelling goes."""
    q = lambda P: at_(P, x, y, s, flip); X = lambda a, b: q([(a, b)])[0]; sg = -1 if flip else 1; A = amp; dot = lambda a, b, w, h, top, rot=0., **k: R.dome(oval(*X(a, b), w * s, h * s, rot * sg), top * (1 if k else A), **k); sw = lambda a, b, w, h, top, rot=0.: bump(R, *X(a, b), w * s, h * s, top * A, rot * sg); ln = lambda P, w, top: R.line(spline(q(P), False), w * s, top * A)
    R.dome(spline(q(F)), hi, lo, r=.95 * s); R.dome(spline(q(F)), puff); nx = max(a for a, b in F if .2 < b < .5) - 1.49
    sw(.56, .22, .44, .50, .075, 12); sw(.90, -.72, .24, .22, .050); sw(.78, 1.66, .34, .42, .040); sw(.30, -.55, .45, .30, .030); sw(.98, .0, .14, .30, -.022); sw(.30, 1.22, .22, .34, -.030)            # cheek, chin, forehead, jaw, upper lip, temple
    ln([(.62, 1.17), (.82, 1.26), (1.04, 1.22)], .17, .030); sw(.86, .95, .20, .14, -.085, -8); dot(.88, .93, .125, .085, .062, -6); ln([(.68, .93), (.82, 1.045), (.985, .985)], .045, .038); ln([(.70, .89), (.84, .845), (.96, .875)], .030, .020); ln([(.70, .975), (.82, 1.095), (.97, 1.045)], .020, -.030); dot(.945, .945, .024, .040, -.045)
    dot(1.245 + nx * .7, .30, .115, .095, .034, 20); ln([(1.13 + nx * .5, .40), (1.10 + nx * .4, .28), (1.17 + nx * .5, .19)], .030, -.034); dot(1.30 + nx * .8, .195, .050, .020, -.040, 14)
    ln([(.90, -.155), (1.00, -.185), (1.12, -.178)], .028, -.050); dot(1.11, -.105, .10, .040, .024, -14); dot(1.10, -.265, .095, .050, .026, 10); sw(.875, -.155, .05, .06, -.030)
    ln([(.99, .24), (.90, .04), (.84, -.12)], .060, -.012 - .02 * old); ln([(.08, -1.25), (-.10, -1.55), (-.22, -1.9)], .22, .020)
    if old: ln([(.66, .76), (.80, .70), (.94, .74)], .03, -.02); [ln([(.62, 1.52 + .13 * k), (.84, 1.56 + .13 * k), (1.02, 1.52 + .13 * k)], .022, -.018) for k in range(3)]; [ln([(.62, .96), (.50, 1.0 + .07 * k)], .02, -.018) for k in (-1, 0, 1)]
    if ear: dot(-.06, .36, .17, .27, .045, 10); ln([(-.16, .50), (-.02, .60), (.07, .44), (.02, .22), (-.06, .12)], .040, .030); dot(-.02, .36, .05, .10, -.045, 8)
    return q, X, sg, dot, ln
WHITE, AMBER, DARK_ = (.615, .80, .07, 1.), (.37, .50, .045, .8), (.145, .225, .030, .62)           # lo, hi, puff, amp of a face in each layer
def hairdo(R, q, P, s, lo, hi, n=0, a=-.03, G=None):
    """A mass of hair, cloth or fur: cut down to its level, rounded, and combed from its first point to its middle one."""
    p = spline(q(P)); R.press(p, lo + .02, .03); R.dome(p, hi, lo, r=.30 * s)
    for i in range(n):
        u = (i + .5) / n; m = len(P) // 2; A_, B_ = P[:m + 1], P[m:] + P[:1]; f, g = along(A_, u), along(B_, 1 - u); k = (f + g) / 2; R.line(spline([tuple(v) for v in np.array(q([tuple(f * .94 + k * .06), tuple(k + (G.normal(0, .03, 2) if G is not None else 0)), tuple(g * .94 + k * .06)]))], False), .07 * s, a if i % 2 else -a * .6)
def person(R, kind, x, y, s, flip=False, layer=WHITE, seed=0, F=None, hair=None):
    """wig, hat (a tricorne on a wig), beard, scarf, cossack, girl, short. The hair lies a layer deeper than the face."""
    G = np.random.default_rng(seed + 50); lo, hi, puff, amp = layer; hl, hh = hair or ((.40, .565) if layer is WHITE else (.17, .27) if layer is AMBER else (.135, .215)); f = hh / .565 if layer is WHITE else .55
    F = F or features(*(G.uniform(-.09, .16), G.uniform(-.10, .10), G.uniform(-.03, .05), G.uniform(-.04, .09), G.uniform(-.05, .05), G.uniform(0, .10)) if kind != 'girl' else (-.10, -.05, .0, -.08, .02, -.02)); q, X, sg, dot, ln = head(R, x, y, s, flip, F, lo, hi, puff, amp, ear=kind not in ('scarf', 'wig', 'hat'), old=.0 if kind in ('girl', 'wig') else G.uniform(.3, 1.)); H_ = lambda P, n=0, a=-.03, l=hl, h=hh: hairdo(R, q, P, s, l, h, n, a * f, G)
    if kind in ('wig', 'hat'):
        H_([(.62, 2.28), (.20, 2.72), (-.45, 2.86), (-1.08, 2.55), (-1.42, 1.85), (-1.42, 1.0), (-1.15, .30), (-.62, .10), (-.18, .22), (.02, .70), (.10, 1.25), (.36, 1.85)], 16)
        for k in range(3): dot(-.38, .42 + .36 * k, .52, .17, hh + .035 * f, 0, base=hl); dot(.06, .42 + .36 * k, .09, .09, -.05)
        H_([(-1.05, .35), (-1.30, -.3), (-1.34, -1.2), (-1.16, -1.9), (-.98, -1.2), (-.84, -.2)], 5); dot(-1.12, .12, .30, .16, hi * .96, 30, base=lo)
    if kind == 'hat': R.dome(spline(q([(1.28, 2.10, 1), (.60, 2.55), (.10, 3.25), (-.60, 3.35), (-1.40, 2.75), (-2.00, 2.35, 1), (-1.10, 2.16), (-.20, 2.05), (.60, 2.02)])), hi + .06 * f, lo, r=.28 * s); ln([(1.20, 2.12), (.50, 2.30), (-.50, 2.34), (-1.86, 2.36)], .09, .05)
    if kind in ('beard', 'cossack'):
        H_([(.66, 2.22), (.20, 2.66), (-.50, 2.78), (-1.15, 2.35), (-1.42, 1.5), (-1.36, .6), (-1.10, .1), (-.55, .2), (-.28, .7), (-.02, .95), (.20, 1.4), (.46, 1.85)], 14)
        H_([(.10, .30), (.52, -.02), (.92, .06), (1.16, .10), (1.05, -.14), (1.18, -.34), (1.34, -.80), (1.18, -1.55), (.70, -1.95), (.25, -1.50), (-.02, -.70), (-.06, -.1)], 12)
    if kind == 'cossack': H_([(1.0, 2.06), (.98, 3.1), (.55, 3.65), (-.35, 3.72), (-1.10, 3.35), (-1.42, 2.55), (-1.38, 1.85), (-.4, 1.95)], 18, -.045, hl, hh + .05 * f)
    if kind == 'scarf':
        H_([(.78, 2.16), (.30, 2.66), (-.42, 2.80), (-1.12, 2.45), (-1.50, 1.70), (-1.55, .80), (-1.40, -.1), (-1.30, -1.0), (-.70, -1.42), (.20, -1.48), (.62, -1.16), (.36, -.72), (.22, -.1), (.20, .7), (.34, 1.4), (.56, 1.85)], 0)
        for P in ([(.50, 1.95), (-.10, 1.75), (-.80, 1.2), (-1.3, .4)], [(.30, 1.2), (-.2, .9), (-.8, .3), (-1.2, -.5)], [(.30, -.2), (-.1, -.5), (-.6, -.8), (-1.1, -.9)], [(.45, -.95), (0., -1.1), (-.6, -1.2)]): ln(P, .09, -.045)
    if kind == 'girl':
        H_(HAIR, 24); dot(-1.72, 1.9, .52, .50, hh + .02, 0, base=hl); [ln([(-1.72 + .42 * math.cos(k), 1.9 + .40 * math.sin(k)), (-1.72 + .16 * math.cos(k + 1.2), 1.9 + .15 * math.sin(k + 1.2))], .06, -.03) for k in np.arange(0, 6.2, .7)]; ln([(.50, 2.20), (-.30, 2.45), (-1.25, 2.25)], .10, .10)
    if kind == 'short': H_([(.62, 2.25), (.15, 2.68), (-.50, 2.78), (-1.10, 2.40), (-1.36, 1.6), (-1.28, .8), (-1.05, .1), (-.62, .0), (-.30, .5), (.02, 1.0), (.30, 1.6)], 16)
    return q, X
def empress(x=-3.2, y=.02, s=1.27, flip=False, crown=True, ground=FLOOR, R=None):
    R = R or Relief(ground); q, X, sg, dot, ln = head(R, x, y, s, flip); dot(-.05, -.06, .065, .095, .90, base=.70)
    R.press(spline(q(HAIR)), .47, .03); R.dome(spline(q(HAIR)), .575, .42); strands(R, x, y, s, flip)
    for P, w in (([(-1.30, .10), (-1.52, -.38), (-1.40, -.92), (-1.56, -1.44)], .46), ([(-.96, .0), (-1.10, -.46), (-.94, -.98), (-1.06, -1.66)], .42)):        # two long curls, twisted like a rope
        for j in range(13):
            u = j / 12; c = along(P, u); k = w * (1 - .45 * u) * (.8 + .2 * math.sin(math.pi * min(u * 3, .5))); l = oval(*X(*c), k * .56 * s, .135 * s, (24 if not flip else -24)); R.press(l, .47, .02); R.dome(l, .585, .42); R.line(placed(spline([(-.8, .05), (0, -.06), (.8, .05)], False), *X(*c), k * .5 * s, 24 if not flip else -24), .022 * s, -.02)
    for i in range(13):                                                                                                                # laurel
        u = i / 12; m = np.array((lerp(.52, -1.78, u), 2.02 + .74 * math.sin(math.pi * min(u * 1.06, 1)) * (1 - .25 * u) - 1.0 * u * u)); a = math.degrees(math.atan2(.74 * math.pi * math.cos(math.pi * u), -2.3)) + 180
        for o in (34, -30): l = leaf(0, 0, .58 * s, 0); R.dome(placed(l, *X(*m), 1., (a + o) * sg if not flip else 180 - (a + o)), .74, .60, r=.07 * s); R.line(placed(spline([(.06, 0), (.5, .01), (.92, 0)], False), *X(*m), .58 * s, (a + o) if not flip else 180 - (a + o)), .018 * s, -.035)
    if crown:
        c = [(-.95, 2.92, 1), (-1.02, 3.42), (-.86, 3.72), (-.58, 3.66), (-.42, 3.86), (-.24, 3.62), (.04, 3.58), (.12, 3.28), (.02, 2.90, 1), (-.45, 3.02)]; R.dome(spline(q(c)), .84, .62, r=.12 * s); R.line(spline(q([(-.97, 3.03), (-.46, 3.14), (.04, 3.00)]), False), .10 * s, .05)
        for i in range(6): dot(-.88 + .17 * i, 3.09 + .07 * math.sin(math.pi * i / 5), .05, .05, .05)
        R.line(spline(q([(-.45, 3.12), (-.40, 3.5), (-.42, 3.84)]), False), .07 * s, .05); dot(-.42, 3.95, .075, .075, .92, base=.70)
    return R
def _tube(P, w): p = skia.Path(); pen(w).getFillPath(spline(P, False), p); return p
def portrait(): return empress().done()
KINDS = {'deputies': ('wig', 'hat', 'beard', 'cossack', 'wig', 'short', 'hat', 'beard', 'wig', 'short'), 'people': ('beard', 'scarf', 'short', 'scarf', 'beard', 'scarf', 'scarf', 'beard', 'short', 'scarf')}
@lru_cache(None)
def sitter(kind, layer, seed):
    """One person alone, as a small map with a mask, so that the nearer can stand in front of the farther."""
    R = Relief(0.); person(R, kind, 0., 0., 1., False, layer, seed); m = (R.h > .02).astype('f4'); y, x = np.where(m > 0); a = slice(y.min() - 6, int((-2.35 + MH / 2) * K) * 0 + y.max() + 6), slice(x.min() - 6, x.max() + 6); return R.h[a].copy(), cv2.GaussianBlur(m[a], (0, 0), 1.2), (x.min() - 6) / K - MW / 2, (y.min() - 6) / K - MH / 2
def seat(R, kind, x, y, s, flip, layer, seed, down=0., gap=.10, neck=None):
    """Put a person into the relief: a narrow cut round the outline, then the person in place of whatever was there."""
    h, m, ox, oy = sitter(kind, layer, seed)
    if neck is not None: k = int((neck - oy) * K); h, m, oy = h[k:], m[k:], oy + k / K            # only the head and the neck
    size = max(int(h.shape[1] * s), 4), max(int(h.shape[0] * s), 4); h, m = cv2.resize(h, size, interpolation=cv2.INTER_AREA), cv2.resize(m, size, interpolation=cv2.INTER_AREA)
    if layer is DARK_: h = np.minimum(h, .285)            # nobody here reaches the honey
    if flip: h, m, ox = h[:, ::-1], m[:, ::-1], -ox - size[0] / K / s
    g = int(gap * K) + 2; h, m = np.pad(h, g), np.pad(m, g); x0, y0 = int((x + ox * s + MW / 2) * K) - g, int((y + oy * s + MH / 2) * K) - g; a, b = max(-x0, 0), max(-y0, 0); c, d = min(h.shape[1], PW - x0), min(h.shape[0], PH - y0)
    if c - a < 4 or d - b < 4: return
    h, m = h[b:d, a:c], m[b:d, a:c]; q = slice(y0 + b, y0 + d), slice(x0 + a, x0 + c); lo = layer[0]; wide = cv2.GaussianBlur(cv2.dilate(m, np.ones((2 * g - 3, 2 * g - 3), 'u1')), (0, 0), g * .35); R.h[q] = R.h[q] * (1 - wide * .9) + np.minimum(R.h[q], max(lo - (.20 if layer is WHITE else .055), .07)) * wide * .9; k = np.clip(m * 1.6 - .3, 0, 1); R.h[q] = R.h[q] * (1 - k) + (h - down) * k
def crowd(R, who, layer, seed, xs, flip, y=-2.0, dy=1.5, s=(.62, .86), rows=3, step=1.95):
    """Rows of people one behind the other, the farther the higher and smaller."""
    G = np.random.default_rng(seed); Q = KINDS[who]; last = -1
    for r in range(rows - 1, -1, -1):
        k = lerp(s[0], s[1], 1 - r / max(rows - 1, 1)); n = int((xs[1] - xs[0]) / (step * k)) + 1; X = [xs[0] + (i + .5 * (r % 2)) * step * k + G.uniform(-.12, .12) for i in range(n)]
        for x in (X if flip else X[::-1]):            # the one in front of whom somebody looks is farther away
            i = int(G.integers(len(Q))); i = (i + 1) % len(Q) if i == last else i; last = i; seat(R, Q[i], x, y + dy * r + G.uniform(-.14, .14), k, flip, layer, i, (.03 if layer is WHITE else .010) * r)
    return R
def deputies():
    """Five hundred and sixty-four of them. She stands on the left and has her back to nobody."""
    R = crowd(Relief(), 'deputies', WHITE, 4, (-1.5, 11.6), True, -1.35, 2.05, (.72, .98), 3, 2.05); return empress(-7.3, .02, 1.27, R=R).done()
def people(R=None, seed=9):
    """Those who carry it all: they fill the dark layer from edge to edge."""
    R = crowd(R or Relief(.10), 'people', DARK_, seed, (-11.4, -2.4), False, -1.25, 2.35, (.92, 1.16), 3, 2.1); return crowd(R, 'people', DARK_, seed + 2, (-.9, 11.8), True, -1.25, 2.35, (.92, 1.16), 3, 2.1)
def dark(): return empress(R=people()).done()
def rat(R=None, x=-1.2, y=2.9, s=1.):
    """Hanged by sentence of a court martial."""
    R = R or Relief(); q = lambda P: [(x + a * s, y + b * s, *c) for a, b, *c in P]
    R.dome(_tube(q([(-.32, -3.55), (-.62, -4.35), (-.10, -5.0), (-.45, -5.75)]), .15 * s), .66, .44, r=.07 * s); R.dome(spline(q([(.05, -.35), (.52, -.75), (.72, -1.5), (.98, -2.4), (.86, -3.2), (.30, -3.72), (-.35, -3.65), (-.86, -3.15), (-.92, -2.3), (-.62, -1.45), (-.50, -.8)])), .90, .62, r=.62 * s)
    for P, w in (([(.55, -1.55), (.86, -1.95), (.80, -2.3)], .20), ([(-.50, -1.55), (-.80, -1.95), (-.72, -2.3)], .20), ([(.60, -3.2), (.86, -3.75), (1.12, -3.98)], .26), ([(-.60, -3.2), (-.82, -3.75), (-1.06, -3.95)], .26)): R.dome(_tube(q(P), w * s), .88, .60, r=.09 * s); [R.line(spline(q([P[-1], (P[-1][0] + .13 * (1 if P[-1][0] > 0 else -1), P[-1][1] - .10 + .1 * k)]), False), .05 * s, .09) for k in (-1, 0, 1)]
    h = [(-.42, .02), (-.05, .32), (.45, .22), (.98, -.18), (1.34, -.50), (1.30, -.66), (.90, -.72), (.30, -.72), (-.25, -.52)]; R.dome(spline(q(h)), .97, .70, r=.34 * s); R.dome(oval(x + .02 * s, y + .22 * s, .30 * s, .33 * s, 20), .99, .74, r=.16 * s); R.dome(oval(x + .04 * s, y + .20 * s, .17 * s, .20 * s, 20), -.10); R.dome(oval(x + 1.33 * s, y - .56 * s, .09 * s, .08 * s), .99, .8)
    R.line(spline(q([(.56, -.14), (.70, -.28)]), False), .07 * s, -.12); R.line(spline(q([(.70, -.14), (.56, -.28)]), False), .07 * s, -.12); [R.line(spline(q([(1.12, -.50), (1.45, -.28 - .24 * k), (1.72, -.24 - .32 * k)]), False), .022 * s, .30) for k in range(3)]
    G = np.random.default_rng(1)
    for _ in range(150): a, b = G.uniform(-.7, .75), G.uniform(-3.5, -.8); R.line(spline(q([(a, b), (a * 1.06, b - .24)]), False), .045 * s, -.022)
    R.dome(_tube(q([(-.05, 3.6), (-.05, .3)]), .10 * s), .74, .5, r=.05 * s); [R.line(spline(q([(-.10, .4 + .16 * k), (.0, .47 + .16 * k)]), False), .03 * s, -.06) for k in range(20)]; R.dome(_tube(q([(-.50, -.36), (.05, -.62), (.52, -.40)]), .13 * s), .99, .8, r=.06 * s); return R
def soldier(R, x, y, s, flip=False, lo=.615, hi=.86):
    f = -1 if flip else 1; q = lambda P: [(x + f * a * s, y + b * s, *c) for a, b, *c in P]; R.dome(box(x - .55 * s, y - .12 * s, x + .55 * s, y + .05 * s, .05 * s), hi - .1, lo - .1, r=.06 * s)
    for P in ([(-.22, .05, 1), (-.24, 1.0), (.0, 1.05), (-.02, .05, 1)], [(.06, .05, 1), (.02, 1.0), (.26, 1.0), (.26, .05, 1)], [(-.34, .95), (-.36, 1.9), (-.20, 2.22), (.20, 2.22), (.34, 1.9), (.36, .95), (.0, .88)]): R.dome(spline(q(P)), hi, lo, r=.14 * s)
    R.dome(oval(x + f * .02 * s, y + 2.48 * s, .20 * s, .25 * s), hi, lo, r=.15 * s); R.dome(spline(q([(-.25, 2.58, 1), (-.20, 3.20), (.05, 3.42), (.28, 2.60, 1)])), hi, lo, r=.1 * s); R.line(spline(q([(-.33, 2.1), (.30, 1.05)]), False), .09 * s, .05); R.dome(_tube(q([(.30, 1.95), (.44, 1.45), (.30, 1.15)]), .15 * s), hi + .03, lo, r=.07 * s); R.dome(_tube(q([(.42, .9), (.42, 3.3)]), .07 * s), hi + .05, lo, r=.03 * s)
def fortress(R, x0, x1, y0, y1, lo=.36, hi=.50):
    w = (x1 - x0) / 11; R.dome(box(x0, y0, x1, y1), hi, lo, r=.08); [R.dome(box(x0 + 2 * k * w, y1 - .1, x0 + (2 * k + 1) * w, y1 + .48), hi, lo, r=.08) for k in range(6)]; [R.dome(box(x0 + (k + .35) * (x1 - x0) / 4, y0 + .3, x0 + (k + .65) * (x1 - x0) / 4, y0 + 1.25, .3), -.14, r=.04) for k in range(4)]; R.line(spline([(x0, y1 - .35), (x1, y1 - .35)], False), .07, -.05)
def court():
    """The cardboard fortress, the company drawn up, and the delinquent."""
    R = Relief(); fortress(R, -8.9, -3.6, -3.4, -.1); [soldier(R, -8.1 + 1.45 * k, .42, .62) for k in (0, 2)]; [soldier(R, 2.2 + 1.55 * k, -2.75 + .05 * (k % 2), .98, True) for k in range(5)]
    R.dome(box(-2.35, -3.4, -1.95, 5.15, .05), .54, .38, r=.1); R.dome(box(-2.9, 4.55, 1.9, 4.98, .05), .55, .38, r=.1); R.dome(_tube([(-2.1, 3.1), (-.7, 4.7)], .30), .53, .37, r=.1); return rat(R, .35, 1.55, .92).done()
def ending():
    """The finished cameo with a place for an inscription that nobody has cut."""
    R = people(); R.press(box(1.9, -1.55, 8.9, .95, .22), .125, .08); R.dome(box(1.9, -1.55, 8.9, .95, .22), .93, .62, r=.10); R.h = np.minimum(R.h, .95); return empress(R=R).done()
# ---------------------------------------------------------------- bodies, horses and things
def taper(P, w0, w1, n=26):
    """A limb: a smooth line that is w0 wide where it begins and w1 where it ends."""
    m = skia.PathMeasure(spline(P, False), False); L = m.getLength(); A, B = [], []
    for k in range(n + 1): (pt, tg) = m.getPosTan(L * k / n); w = lerp(w0, w1, ss(0, 1, k / n)) / 2; A.append((pt.x() - tg.y() * w, pt.y() + tg.x() * w)); B.append((pt.x() + tg.y() * w, pt.y() - tg.x() * w))
    o = skia.Path(); o.addPoly([skia.Point(*q) for q in A + B[::-1]], True)
    for e in (oval(*P[0][:2], w0 / 2, w0 / 2), oval(*P[-1][:2], w1 / 2, w1 / 2)): o = skia.Op(o, e, skia.PathOp.kUnion_PathOp) or o
    return o
def horse(R, x, y, s, flip=False, pose='stand', lo=.615, hi=.86, mane=.56):
    f = -1 if flip else 1; q = lambda P: [(x + f * a * s, y + b * s, *c) for a, b, *c in P]; D = lambda P, t=hi, b=lo, r=.34: R.dome(spline(q(P)), t, b, r=r * s); T_ = lambda P, a, b, t=hi, r=.16: R.dome(taper(q(P), a * s, b * s), t, lo, r=r * s)
    far = {'stand': ([(.72, .5), (.74, -.4), (.70, -1.25), (.84, -1.38)], [(-1.0, .7), (-.70, .0), (-1.02, -.55), (-.94, -1.25), (-.80, -1.38)]), 'run': ([(.9, .5), (1.60, .30), (2.15, -.20), (2.32, -.14)], [(-1.1, .7), (-1.55, .1), (-2.2, -.25), (-2.45, -.62)])}[pose]
    near = {'stand': ([(.98, .5), (1.02, -.4), (1.00, -1.28), (1.16, -1.40)], [(-1.20, .75), (-.98, .0), (-1.32, -.58), (-1.24, -1.28), (-1.08, -1.40)]), 'run': ([(1.0, .5), (1.75, .62), (1.95, .02), (2.10, -.08)], [(-1.2, .75), (-1.40, .0), (-1.95, -.50), (-2.05, -.95)])}[pose]
    for g, k in ((far, .80), (near, 1.)):
        T_(g[0], .44 * k, .17, hi - (.06 if k < 1 else 0)); T_(g[1], .62 * k, .18, hi - (.06 if k < 1 else 0)); [R.dome(oval(*q([v[-1]])[0], .15 * s, .10 * s), mane, .40) for v in g]
        if k < 1: D([(.80, 1.60), (.30, 1.40), (-.30, 1.40), (-1.00, 1.55), (-1.45, 1.28), (-1.55, .80), (-1.20, .42), (-.60, .26), (.20, .14), (.95, .28), (1.32, .70), (1.30, 1.20)], hi + .03, lo, .62); D([(.55, 1.50), (1.05, 2.15), (1.58, 2.80), (1.86, 2.74), (2.04, 2.10), (1.62, 1.55), (1.32, .80), (.90, .80)], hi + .02, lo, .36)
    D([(1.56, 2.78), (1.86, 2.84), (2.16, 2.50), (2.50, 2.02), (2.60, 1.80), (2.44, 1.64), (2.20, 1.74), (1.94, 2.02), (1.64, 2.18)], hi + .05, lo + .04, .20); [D([(1.60 + d, 2.72, 1), (1.62 + d, 3.10, 1), (1.78 + d, 2.78, 1)], hi + .07, lo, .06) for d in (0, .13)]; R.dome(oval(*q([(2.06, 2.40)])[0], .07 * s, .055 * s), -.10); R.dome(oval(*q([(2.50, 1.84)])[0], .035 * s, .05 * s), -.07)
    wind = .5 if pose == 'run' else 0.
    for k in range(11): u = k / 10; a = (lerp(1.68, .62, u), lerp(2.86, 1.60, u)); R.dome(taper(q([a, (a[0] - .22 - wind * .5, a[1] + .02), (a[0] - .34 - wind, a[1] - .34 + wind * .3)]), .17 * s, .05 * s), mane + .01, .41, r=.06 * s)
    for k in range(6): R.dome(taper(q([(-1.42, 1.30), (-1.80 - wind * .5, 1.20 - .10 * k * (wind > 0)), (-1.95 - .07 * k - wind * 1.3, .40 + wind * (1 - .12 * k)), (-1.80 - .05 * k - wind * 2.4, -.50 + wind * 2.4 - .10 * k)]), .17 * s, .05 * s), mane + .01, .41, r=.06 * s)
    return q
def figure(R, x, y, s, kind='short', flip=False, seed=0, arm=((.15, 1.9), (.75, 1.35), (1.30, 1.55)), walk=.0, layer=WHITE, skirt=False):
    """A whole person, about four units high, standing on y; the head is one of the sitters."""
    f = -1 if flip else 1; q = lambda P: [(x + f * a * s, y + b * s, *c) for a, b, *c in P]; lo, hi = layer[0], layer[1] + .03; T_ = lambda P, a, b, t=hi, l=lo: R.dome(taper(q(P), a * s, b * s), t, l, r=.14 * s)
    if skirt: R.dome(spline(q([(-.26, 1.55), (-.75, .6), (-.95, .0, 1), (.85, .0, 1), (.62, .7), (.28, 1.55)])), hi, lo, r=.3 * s); [R.line(spline(q([(.02 + .1 * k, 1.4), (.0 + .26 * k, .1)]), False), .07 * s, -.03) for k in (-2, -1, 1, 2)]
    else: [T_([(.0, 1.35), (.10 + d, .70), (d * 1.15 - .06, .08)], .40, .20, hi - (.05 if d < 0 else 0)) or T_([(d * 1.15 - .08, .07), (d * 1.15 + .22, .05)], .17, .13, .56, .40) for d in ((-.16 - walk), (.16 + walk))]
    T_(arm[:1] + tuple((a + .10, b + .06) for a, b in arm[1:]), .28, .15, hi - .06); R.dome(spline(q([(-.34, 2.15), (-.48, 1.5), (-.46, .78, 1), (.40, .78, 1), (.40, 1.5), (.36, 2.12), (.02, 2.36)])), hi, lo, r=.26 * s); R.line(spline(q([(.22, 2.1), (.30, .85)]), False), .05 * s, -.04); T_(arm, .30, .16, hi + .05); seat(R, kind, x + f * .06 * s, y + 2.98 * s, .36 * s, flip, layer, seed, 0., .03, -1.45)
def rider():
    """28 June 1762: at the head of the regiments, in a borrowed coat."""
    R = Relief(); [seat(R, KINDS['deputies'][(k * 3) % 10] if k % 2 else 'hat', -9.0 + 1.35 * k, -1.5, .62, False, WHITE, k % 6) for k in range(5)]; [R.dome(_tube([(-9.5 + 1.1 * k, -1.), (-9.1 + 1.1 * k, 3.1 + .2 * (k % 3))], .085), .74, .5, r=.04) for k in range(6)]
    x, y, s = 2.4, -.95, 1.34; q = horse(R, x, y, s, False, 'run'); R.dome(spline(q([(-.45, 1.62), (.55, 1.66), (.60, 1.18), (.10, .72), (-.52, 1.05)])), .575, .42, r=.1 * s); R.dome(taper(q([(.0, 1.62), (.52, 1.15), (.30, .55)]), .44 * s, .26 * s), .93, .66, r=.13 * s); R.dome(taper(q([(.30, .62), (.24, .12), (.52, .0)]), .27 * s, .16 * s), .565, .40, r=.1 * s)
    R.dome(spline(q([(-.22, 1.52), (-.34, 2.05), (-.24, 2.58), (.02, 2.76), (.28, 2.56), (.34, 2.0), (.26, 1.52)])), .92, .64, r=.22 * s); R.dome(taper(q([(-.30, 1.62), (-.55, 1.30), (-.62, .95)]), .30 * s, .42 * s), .88, .62, r=.1 * s); R.line(spline(q([(-.18, 2.6), (.02, 2.1), (.24, 1.62)]), False), .13 * s, .05)
    seat(R, 'hat', x + .02 * s, y + 3.10 * s, .33 * s, False, WHITE, 77, 0., .03, -1.45); R.dome(taper(q([(.06, 2.46), (.52, 2.60), (.92, 3.05)]), .24 * s, .13 * s), .96, .7, r=.1 * s); R.dome(taper(q([(.90, 2.98), (1.20, 3.62), (1.72, 4.10)]), .075 * s, .03 * s), .97, .72, r=.03 * s); R.line(spline(q([(2.35, 1.86), (1.5, 1.72), (.45, 1.70)]), False), .05 * s, .06); return R.done()
def foot(R, x, y, s, flip=False, d=0.):
    f = -1 if flip else 1; q = lambda P: [(x + f * a * s, y + b * s, *c) for a, b, *c in P]; R.dome(spline(q([(-.62, 2.7, 1), (-.60, 1.5), (-.72, .75), (-.80, .28), (-.62, .03), (-.10, .10), (.55, .03), (1.15, .0), (1.62, .03), (1.74, .20), (1.55, .38), (1.05, .52), (.45, .80), (.16, 1.35), (.20, 2.7, 1)])), .90 - d, .62, r=.42 * s); bump(R, *q([(-.22, .82)])[0], .20 * s, .18 * s, .05); R.line(spline(q([(-.1, 1.0), (.4, .62), (1.1, .36)]), False), .07 * s, .018)
    for k in range(5): a = 1.66 - .20 * k; R.dome(oval(*q([(a, .15 + .055 * k)])[0], (.17 - .018 * k) * s, (.145 - .012 * k) * s), .95 - d - .012 * k, .70); R.dome(oval(*q([(a + .05, .21 + .055 * k)])[0], .06 * s, .045 * s), -.025)
def barefoot():
    """Learning by heart, at night, with nothing on her feet."""
    R = Relief(); R.dome(box(-12, -3.6, 12, -1.86), .50, .36, r=.06); [R.line(spline([(-12, -2.2 - .42 * k), (12, -2.2 - .42 * k)], False), .05, -.08) for k in range(3)]; [R.line(spline([(-9 + 3.1 * k + 1.3 * (j % 2), -1.9 - .42 * j), (-9 + 3.1 * k + 1.3 * (j % 2), -2.2 - .42 * j)], False), .05, -.08) for k in range(7) for j in range(3)]
    R.dome(spline([(-9.6, 5.4, 1), (-9.6, 2.2), (-6.0, 1.7), (-1.5, 1.9), (1.6, 1.5), (2.5, 2.3), (2.6, 5.4, 1)]), .84, .62, r=.5); [R.line(spline([(-8.4 + 1.7 * k, 5.3), (-8.1 + 1.72 * k, 3.4), (-8.5 + 1.66 * k, 2.1)], False), .30, -.07) for k in range(7)]; foot(R, -2.1, -1.88, 1.35, d=.07); foot(R, -.1, -1.95, 1.48)
    R.dome(box(5.0, -1.9, 8.7, -1.62, .08), .565, .42, r=.06); R.dome(box(5.15, -1.64, 8.5, -1.36, .06), .88, .62, r=.06); [R.line(spline([(5.2, -1.58 + .06 * k), (8.5, -1.58 + .06 * k)], False), .02, -.04) for k in range(4)]; R.dome(box(5.0, -1.38, 8.65, -1.14, .08), .565, .42, r=.06); R.dome(box(6.55, -1.15, 7.05, 1.0, .08), .92, .64, r=.22); R.dome(box(6.1, -1.16, 7.5, -.98, .06), .57, .44, r=.06); R.dome(spline([(6.8, 1.05), (6.52, 1.45), (6.62, 1.95), (6.84, 2.55, 1), (7.06, 1.9), (7.10, 1.42)]), .98, .70, r=.22); return R.done()
GIRL = features(-.12, -.06, 0., -.10, .03, -.03)
def girl(x=-2.6, y=.1, s=1.45, R=None, flip=False): R = R or Relief(); person(R, 'girl', x, y, s, flip, WHITE, 5, GIRL); return R
def sophie(): return girl().done()
def teachers():
    R = girl(-6.6, -.1, 1.22); [seat(R, k, 1.6 + 3.1 * i, -.55 + .12 * (i % 2), 1.0, True, WHITE, n) for i, (k, n) in enumerate((('beard', 2), ('wig', 1), ('short', 9)))]; return R.done()
def fever_bed():
    """She lies still; the pillow is the only thing that is high."""
    a = Relief(0.); person(a, 'girl', 0., 0., 1.26, False, WHITE, 5, GIRL); R = Relief(); R.dome(spline([(-10.4, -1.9), (-9.6, -.3), (-7.2, .35), (-4.4, .2), (-3.3, -.7), (-3.5, -1.9), (-6.5, -2.5)]), .57, .36, r=1.1); [R.line(spline([(-9.4 + .8 * k, -.6), (-8.4 + .7 * k, -1.2)], False), .16, -.03) for k in range(6)]
    M = cv2.getRotationMatrix2D((PW / 2, PH / 2), -84, 1.); M[:, 2] += (-4.3 * K, .15 * K); h = cv2.warpAffine(a.h, M, (PW, PH)); m = (h > .03).astype('f4'); R.h = R.h * (1 - m) + np.maximum(h, 0) * m
    R.dome(spline([(-3.4, -3.2), (-3.5, -1.1), (-2.2, .55), (.8, .9), (4.5, .45), (8.5, .7), (11.8, .3), (11.9, -3.2)]), .575, .38, r=.9); [R.line(spline([(-1.6 + 1.9 * k, .5), (-1.1 + 1.9 * k, -.8), (-1.9 + 1.9 * k, -2.6)], False), .34, -.05) for k in range(7)]; return R.done()
def priests():
    """Her mother's pastor is turned away. Hers may come in."""
    R = Relief(); seat(R, 'wig', 7.3, 1.75, .95, False, WHITE, 3); seat(R, 'cossack', 2.0, 1.75, .95, True, WHITE, 6); h = fever_bed(); m = cv2.GaussianBlur((h > FLOOR + .05).astype('f4'), (0, 0), 1.2); R.h = R.h * (1 - m) + h * m; return R.done()
def prince(R=None, x=-4.6, y=.0, s=1.25, seed=3): R = R or Relief(); person(R, 'wig', x, y, s, False, WHITE, 8, features(-.02, -.20, .03, -.03, .06, .06)); return R
def toy(): R = prince(); [soldier(R, 1.2 + 2.3 * k, -2.75, 1.35 + .0 * k, True) for k in range(4)]; return R.done()
def crowned():
    R = prince(); q = lambda P: at_(P, -4.6, .0, 1.25); R.dome(spline(q([(-.95, 2.62, 1), (-1.02, 3.12), (-.86, 3.42), (-.58, 3.36), (-.42, 3.56), (-.24, 3.32), (.04, 3.28), (.12, 2.98), (.02, 2.60, 1), (-.45, 2.72)])), .88, .64, r=.15); [R.dome(oval(*q([(-.88 + .17 * i, 2.80 + .07 * math.sin(math.pi * i / 5))])[0], .065, .065), .05) for i in range(6)]; return R.done()
def gone():
    """What was the Emperor is only a hollow in the dark."""
    R = Relief(.20); q = lambda P: at_(P, -4.6, .0, 1.25); R.press(spline(q(features(-.02, -.20, .03, -.03, .06, .06))), .07, .05); return R.done()
def book():
    R = Relief(); R.dome(box(-7.6, -2.6, 7.6, 3.9, .15), .55, .38, r=.14)
    for f in (-1, 1): R.dome(spline([(0, -2.25, 1), (f * 3.4, -1.9), (f * 7.1, -2.3, 1), (f * 7.1, 3.7, 1), (f * 3.4, 4.1), (0, 3.6, 1)]), .90, .74, r=1.6); [R.line(spline([(f * .8, 2.9 - .48 * k), (f * 3.5, 3.15 - .48 * k), (f * lerp(6.4, 4.0, k == 10), 2.95 - .48 * k)], False), .10, -.15) for k in range(1 if f > 0 else 0, 11)]
    R.line(spline([(0, 3.7), (0, -2.3)], False), .12, -.22); return R.done()
def words(*L, y=2.3, size=1.5, step=2.35, level=None):
    """Words cut into the uncut face, down to the dark (or to another level)."""
    R = Relief(.985); [R.press(lettering(w, 0, y - step * i, size, 800), level or .12, .035) for i, w in enumerate(L)]; return R.done()
def titles(): return words('Великая', 'Премудрая', 'Мать Отечества', y=3.35, size=1.75, step=2.45)
def name(): R = Relief(.985); R.press(lettering('Тёмный слой', 0, .95, 2.55, 800), .11, .035); R.press(lettering('深色的那一层', 0, -1.15, 1.25, 700), .45, .03); return R.done()
def steps():
    """The three layers, one beside the other, each cut down to its own face."""
    R = Relief(.985); n = noise()[..., 2] * .05; xx = np.mgrid[:PH, :PW][1].astype('f4') / K - MW / 2 + n; u = lambda a, b: np.clip((xx - a) / (b - a), 0, 1); z = .985 - .485 * u(-3.9, -3.3) - .36 * u(2.6, 3.2); h = people().h; R.h = np.where(xx > 3.2, h * .9, z).astype('f4'); return R.done()
def scratch():
    """A bare arm and a very small blade."""
    R = Relief(); R.dome(taper([(-11.5, .4), (-6.5, .55), (-1.0, -.15), (3.1, -.55)], 3.3, 1.45), .90, .62, r=1.0); R.dome(spline([(2.6, .25), (4.2, .35), (5.6, .05), (6.5, -.55), (6.2, -1.15), (4.6, -1.55), (2.6, -1.25)]), .88, .63, r=.6); [R.dome(taper([(5.3, .0 - .33 * k), (6.8, .0 - .38 * k), (8.1 - .25 * abs(k - 1), -.28 - .36 * k)], .46, .30), .92 - .01 * k, .66, r=.2) for k in range(4)]; R.dome(taper([(3.6, .2), (4.6, .95), (5.9, 1.12)], .58, .36), .94, .66, r=.24)
    [R.line(spline([(-10.5 + .5 * k, 2.2), (-10.9 + .5 * k, .4), (-10.5 + .5 * k, -1.5)], False), .30, .05) for k in range(6)]; bump(R, -3.4, .95, 1.6, .5, .05); R.line(spline([(-1.15, .46), (-.55, .36)], False), .07, -.22)
    R.dome(taper([(-.60, .55), (.2, 1.5)], .05, .34), .97, .80, r=.1); R.dome(taper([(.15, 1.45), (2.6, 4.3)], .30, .40), .575, .44, r=.14); R.dome(taper([(3.6, 5.6), (2.4, 4.3), (1.0, 2.75)], 1.0, .50), .95, .68, r=.3); R.dome(taper([(4.2, 5.2), (2.9, 3.4), (1.25, 2.25)], .9, .46), .97, .70, r=.3); return R.done()
def waiting():
    """A carriage and fast horses, for somebody else's death."""
    R = Relief(); [horse(R, 1.2 + 3.5 * k, -1.15 + .12 * (k % 2), 1.15) for k in (1, 0)]; R.dome(spline([(-7.6, -.6), (-7.9, 1.4), (-7.2, 2.9), (-3.6, 2.9), (-3.0, 1.4), (-3.4, -.4), (-5.5, -1.0)]), .88, .62, r=.35); R.dome(box(-6.5, .7, -4.3, 2.3, .18), -.20, r=.07); R.dome(box(-7.5, 2.75, -3.3, 3.1, .15), .56, .42, r=.1)
    for a, r in ((-7.0, 1.28), (-3.5, 1.02)): c = oval(a, -2.78 + r, r, r); R.dome(c, .565, .40, r=.18); R.press(oval(a, -2.78 + r, r * .76, r * .76), FLOOR + .01, .05); [R.dome(_tube([(a, -2.78 + r), (a + r * .8 * math.cos(k * math.pi / 4), -2.78 + r + r * .8 * math.sin(k * math.pi / 4))], .11), .54, .36, r=.05) for k in range(8)]; R.dome(oval(a, -2.78 + r, .2, .2), .58, .40)
    R.line(spline([(-3.1, .1), (-.7, .1)], False), .09, .42); return R.done()
def medal():
    R = Relief(); R.dome(oval(0, .95, 4.05, 4.05), .80, .62, r=.2); R.dome(oval(0, .95, 3.72, 3.72), -.06, r=.1); c = 'СОБОЮ ПОДАЛА ПРИМЕР'
    for i, ch in enumerate(c): a = math.radians(158 - 136 * i / (len(c) - 1)); R.dome(placed(lettering(ch, 0, -.18, .56, 700), 3.18 * math.cos(a), .95 + 3.18 * math.sin(a), 1., math.degrees(a) - 90), .11, r=.05)
    seat(R, 'beard', 0, 0, .001, False, WHITE, 1) if False else empress(-.05, .05, .74, crown=False, R=R); return R.done()
def baskets():
    """Four men, two baskets made for firewood, and less than half of the collection."""
    R = Relief(); R.dome(box(-12, -3.6, 12, -2.45), .34, .31, r=.05)
    for c, sd in ((-4.7, 0), (4.5, 4)):
        figure(R, c - 2.75, -2.5, 1.42, 'beard', False, 1 + sd % 3, ((.1, 1.95), (.55, 1.35), (1.10, 1.05)), .12); figure(R, c + 2.75, -2.5, 1.42, 'short', True, 5 + sd, ((.1, 1.95), (.55, 1.35), (1.10, 1.05)), .12); R.dome(spline([(c - 1.45, -.95, 1), (c - 1.2, -2.25), (c, -2.42), (c + 1.2, -2.25), (c + 1.45, -.95, 1)]), .565, .40, r=.16)
        for i in range(5): [R.line(spline([(c - 1.3 + .1 * i + .46 * k, -1.1 - .27 * i), (c - 1.08 + .1 * i + .46 * k, -1.02 - .27 * i), (c - .86 + .1 * i + .46 * k, -1.1 - .27 * i)], False), .10, .05) for k in range(6 - (i > 2))]
        G = np.random.default_rng(sd + 2); [R.dome(oval(c + G.uniform(-1.15, 1.15) * (1 - .14 * r_), -.82 + .30 * r_, .30, .24, G.uniform(-30, 30)), .90 if G.random() < .6 else .55, .66 if G.random() < .6 else .40, r=.1) for r_ in range(5) for _ in range(6 - r_)]
    return R.done()
@lru_cache(None)
def gem(k):
    """One of ten thousand."""
    R = Relief(0.); R.dome(oval(0, .6, 3.5, 4.3), .22, .10, r=.15); 
    if k == 0: seat(R, 'girl', -.2, -.1, 1.35, False, WHITE, 5)
    elif k == 1: horse(R, -.2, .2, 1.18)
    elif k == 2: rat(R, -.1, 1.9, .9)
    elif k < 7: seat(R, ('cossack', 'hat', 'scarf', 'beard')[k - 3], 0, -.3, 1.3, k % 2 > 0, WHITE, k)
    else: [R.dome(leaf(0, .9 + .4 * j - 1.2, 1.9, a), .90, .62, r=.2) for j in range(4) for a in (35, 145)]
    m = np.zeros((PH, PW), 'f4'); q = Relief(0.); q.dome(oval(0, .6, 3.5, 4.3), 1., 1., r=.01); R.h *= q.h > .5; R.dome(oval(0, .6, 3.5, 4.3), 0., r=.1); x0, x1, y0, y1 = (int(v) for v in ((-3.6 + MW / 2) * K, (3.6 + MW / 2) * K, (-3.8 + MH / 2) * K, (5. + MH / 2) * K)); return R.h[y0:y1, x0:x1], q.h[y0:y1, x0:x1]
def pick(G, last):
    """Which gem comes next: never one of the last three, and only now and then the rat."""
    while True:
        k = int(G.choice(8, p=(.17, .15, .03, .13, .13, .13, .13, .13)))
        if k not in last[-3:]: last.append(k); return k
def cabinet(nx=13, seed=3):
    """The collection, as far as the eye reaches."""
    R = Relief(.335); G = np.random.default_rng(seed); w = 22.4 / nx; last = []
    for j in range(-3, 6):
        for i in range(nx + 1):
            k_ = pick(G, last); h, m = gem(k_); s = (int(w * .88 * K), int(w * .88 * K * h.shape[0] / h.shape[1])); h, m = cv2.resize(h, s, interpolation=cv2.INTER_AREA), cv2.resize(m, s, interpolation=cv2.INTER_AREA); x0, y0 = int((-11.2 + (i - .5 * (j % 2)) * w + MW / 2) * K), int((-.3 + j * w * 1.06 + MH / 2) * K)
            a, b, c, d = max(-x0, 0), max(-y0, 0), min(s[0], PW - x0), min(s[1], PH - y0)
            if c - a < 4 or d - b < 4: continue
            q = slice(y0 + b, y0 + d), slice(x0 + a, x0 + c); R.h[q] = R.h[q] * (1 - m[b:d, a:c]) + h[b:d, a:c] * m[b:d, a:c]
    return R.done()
def house(R, x, y, s, lo, hi, roof=.56):
    R.dome(box(x - s, y, x + s, y + 1.35 * s), hi, lo, r=.05); R.dome(spline([(x - 1.25 * s, y + 1.3 * s, 1), (x, y + 2.35 * s, 1), (x + 1.25 * s, y + 1.3 * s, 1)]), roof, roof - .15, r=.07); [R.dome(box(x + d * s - .17 * s, y + .5 * s, x + d * s + .17 * s, y + .95 * s), -.20, r=.03) for d in (-.5, .5)]; R.dome(box(x - .17 * s, y, x + .17 * s, y + .72 * s), -.16, r=.03); [R.line(spline([(x - s, y + .27 * s * k), (x + s, y + .27 * s * k)], False), .03, -.03) for k in range(1, 5)]
def village():
    """What the story says: fronts of houses on boards, and what holds them up."""
    R = Relief(); R.dome(box(-12, -3.6, 12, -2.2), .36, .31, r=.06)
    for x, s in ((-6.9, 1.55), (-2.6, 1.25), (1.6, 1.7), (6.4, 1.4)): R.dome(_tube([(x + 1.0 * s, -2.2 + 1.9 * s), (x + 2.1 * s, -2.2)], .15), .50, .36, r=.06); house(R, x, -2.25, s, .62, .76)
    R.dome(box(3.95, -2.25, 4.75, 1.5), .76, .62, r=.06); R.dome(spline([(3.85, 1.45), (3.75, 2.2), (4.35, 3.3, 1), (4.95, 2.2), (4.85, 1.45)]), .565, .42, r=.2); R.dome(box(4.3, 3.2, 4.4, 4.0), .9, .7, r=.03); R.dome(box(4.12, 3.62, 4.58, 3.72), .9, .7, r=.03); return R.done()
def town():
    """What was there: ships, stone houses, a harbour."""
    R = Relief(); R.dome(box(-12, -3.6, .6, -1.95), .40, .32, r=.06); [house(R, -9.6 + 2.35 * k, -2.0, (1.0, 1.15, .95, 1.1)[k], .62, .86) for k in range(4)]; [house(R, -8.6 + 2.5 * k, -.1 + .1 * (k % 2), .85, .58, .74) for k in range(4)]; R.dome(box(-3.6, -2.0, -1.9, 2.9), .84, .62, r=.08); R.dome(spline([(-3.9, 2.8, 1), (-3.7, 3.7), (-2.75, 4.35), (-1.8, 3.7), (-1.6, 2.8, 1)]), .56, .42, r=.3)
    for x, s in ((7.35, .74), (3.7, .98)):
        R.dome(spline([(x - 2.1 * s, -1.2, 1), (x - 1.7 * s, -2.35), (x + 1.5 * s, -2.35), (x + 2.35 * s, -1.0, 1), (x, -1.45)]), .565, .40, r=.25 * s); [R.dome(_tube([(x + d * s, -1.4), (x + d * s, 3.3 * s)], .10), .58, .40, r=.05) for d in (-1.1, .1, 1.2)]
        for d, t in ((-1.1, 2.6), (.1, 3.0), (1.2, 2.5)): [R.dome(spline([(x + (d - .48) * s, (t - .95 * k) * s - .1, 1), (x + (d + .50) * s, (t - .95 * k) * s - .1, 1), (x + (d + .72) * s, (t - .95 * k - .45) * s - .1), (x + (d + .52) * s, (t - .95 * k - .85) * s - .1, 1), (x + (d - .50) * s, (t - .95 * k - .85) * s - .1, 1)]), .92, .64, r=.22 * s) for k in range(3)]
    [R.line(spline([(.4 + .2 * k, -2.5 - .28 * k), (3 + k, -2.38 - .28 * k), (6, -2.52 - .28 * k), (9, -2.38 - .28 * k), (12, -2.5 - .28 * k)], False), .10, .05) for k in range(3)]; return R.done()
def together():
    """Side by side, after thirty-four years."""
    R = Relief(); R.dome(oval(0, .95, 6.9, 4.25), .33, .30, r=.12); R.press(oval(0, .95, 6.55, 3.95), .13, .05); a = Relief(0.); person(a, 'wig', -2.75, .05, .93, False, WHITE, 8, features(-.02, -.20, .03, -.03, .06, .06)); empress(2.75, .05, .93, True, R=a); m = ((a.h > .02) & (np.hypot((np.mgrid[:PH, :PW][1] / K - MW / 2) / 6.5, (np.mgrid[:PH, :PW][0] / K - MH / 2 - .95) / 3.9) < 1)).astype('f4'); m = cv2.GaussianBlur(m, (0, 0), 1.2); R.h = R.h * (1 - m) + a.h * m; return R.done()
def uncut(h, x, w=.55):
    """Leave everything to the right of x as it was."""
    u = noise()[..., 2] * .07 + np.mgrid[:PH, :PW][1].astype('f4') / K - MW / 2; k = np.clip((u - x) / w, 0, 1); k = k * k * (3 - 2 * k); return np.maximum(h, .985 * k + h * (1 - k)).astype('f4')
def half(): R = Relief(); R.h = uncut(empress().h, .15); return R.done()
def sophie_half(): R = Relief(); R.h = uncut(girl(-4.6, .0, 1.38).h, -.9); return R.done()
def renamed(): R = Relief(); R.h = uncut(girl(-4.6, .0, 1.38).h, -.9); R.press(lettering('Екатерина', .15, .55, 1.55, 800, 0.), .12, .035); return R.done()
def pocked():
    """Smallpox: pits in the face of the country."""
    R = Relief(); R.h = empire(0).copy(); G = np.random.default_rng(6); w = regions()['before']
    for _ in range(330):
        x, y = G.uniform(-4, 11.5), G.uniform(-3.5, 6.5); i, j = int((y + MH / 2) * K), int((x + MW / 2) * K)
        if w[i, min(j, PW - 1)] > .5: r = G.uniform(.07, .17); R.press(oval(x, y, r, r * .9), .36, .05); R.line(oval(x, y, r * 1.5, r * 1.4), .07, .03)
    return R.done()
def pictures():
    """Bought by the hundred, hung from floor to ceiling."""
    R = Relief(); G = np.random.default_rng(8); x = -10.6; cols, seen = [], []
    while x < 10.6: w = G.uniform(2.3, 3.7); cols.append((x, w)); x += w + .28
    for x, w in cols:
        y = -2.75
        while y < 6.4:
            h_ = G.uniform(1.7, 2.9); R.dome(box(x, y, x + w, y + h_, .05), .57, .38, r=.10); R.press(box(x + .2, y + .2, x + w - .2, y + h_ - .2), .16, .03); h, m = gem(pick(G, seen)); s = min((w - .5) / 7.2, (h_ - .5) / 8.8) * 1.05; z = (int(h.shape[1] * s), int(h.shape[0] * s)); h = cv2.resize(h, z, interpolation=cv2.INTER_AREA); k = (h > .30).astype('f4'); k = cv2.GaussianBlur(k, (0, 0), .8); x0, y0 = int((x + w / 2 + MW / 2) * K - z[0] / 2), int((y + h_ / 2 + MH / 2) * K - z[1] / 2); a, b = max(-x0, 0), max(-y0, 0); c, d = min(z[0], PW - x0), min(z[1], PH - y0)
            if c - a > 4 and d - b > 4: q = slice(y0 + b, y0 + d), slice(x0 + a, x0 + c); R.h[q] = R.h[q] * (1 - k[b:d, a:c]) + h[b:d, a:c] * k[b:d, a:c]
            y += h_ + .26
    return R.done()
def pretender():
    """A Cossack who says that he is the dead Emperor: cut from the dark layer, like the people who believe him."""
    R = Relief(.10); crowd(R, 'people', DARK_, 31, (1.6, 12.), True, -1.35, 2.3, (.80, 1.0), 3, 2.1); person(R, 'cossack', -4.3, -.35, 1.35, False, AMBER, 6, features(.06, .04, .03, .03, 0, .05)); return R.done()
def gallows():
    """Both sides used them."""
    R = Relief(.10); R.dome(spline([(-12.5, -3.6, 1), (-12.5, -1.9), (-5, -2.3), (1, -2.0), (7, -2.35), (12.5, -1.9), (12.5, -3.6, 1)]), .22, .15, r=.5)
    for x, f, s in ((-6.3, 1, 1.), (-1.2, -1, .78), (3.0, 1, .70), (7.2, -1, .95)):
        y = -2.3; R.dome(box(x - .14 * s, y, x + .14 * s, y + 6.2 * s), .285, .17, r=.07); R.dome(box(x - f * .5 * s, y + 5.75 * s, x + f * 2.3 * s, y + 6.05 * s), .285, .17, r=.07); R.dome(_tube([(x, y + 4.5 * s), (x + f * 1.2 * s, y + 5.8 * s)], .2 * s), .28, .17, r=.07); R.dome(_tube([(x + f * 1.85 * s, y + 5.8 * s), (x + f * 1.85 * s, y + 4.5 * s)], .07), .28, .19, r=.03); R.line(oval(x + f * 1.85 * s, y + 4.15 * s, .24 * s, .36 * s), .07, .15)
    R.h = np.minimum(R.h, .285); return R.done()
def pale(): """Without the dark: white on white."""; R = Relief(); h = ending(); R.h = np.maximum(h, .83 + (h - .1) * .03); return R.done()
def night(): """Without the white."""; R = Relief(); h = ending(); R.h = np.where(h > .36, .115 + (h - .36) * .05, np.minimum(h, .27)).astype('f4'); return R.done()
def court_bare(): R = Relief(); _stage(R); return R.done()
def _stage(R): fortress(R, -8.9, -3.6, -3.4, -.1); [soldier(R, -8.1 + 1.45 * k, .42, .62) for k in (0, 2)]; [soldier(R, 2.9 + 1.5 * k, -2.75 + .05 * (k % 2), .98, True) for k in range(5)]; R.dome(box(-2.35, -3.4, -1.95, 5.15, .05), .54, .38, r=.1); R.dome(box(-2.9, 4.55, 1.9, 4.98, .05), .55, .38, r=.1); R.dome(_tube([(-2.1, 3.1), (-.7, 4.7)], .30), .53, .37, r=.1)
@lru_cache(1)
def _hung(): return rat(Relief(0.), .35, 1.55, .92)
def delinquent(): return np.clip(cv2.GaussianBlur(_hung().h, (0, 0), .9), 0, 1).astype('f4')

# ---------------------------------------------------------------- the map: pieced together from modern regions, simplified
def project(lon, lat, lon0=35., lat0=54.2, km=282., y0=.95):
    """Equal areas round a point in the middle of European Russia; one unit is 282 kilometres."""
    a, b, c, d = np.radians(lon) - math.radians(lon0), np.radians(lat), math.radians(lat0), 6371. / km; k = np.sqrt(2 / (1 + math.sin(c) * np.sin(b) + math.cos(c) * np.cos(b) * np.cos(a))); return d * k * np.cos(b) * np.sin(a), d * k * (math.cos(c) * np.sin(b) - math.sin(c) * np.cos(b) * np.cos(a)) + y0
SOUTH = {'Autonomous Republic of Crimea', 'Sevastopol', 'Kherson', 'Mykolaiv', 'Zaporizhzhia', 'Odessa', 'Krasnodar Krai', 'Stavropol Krai'}
WEST = {'Zhytomyr', 'Vinnytsia', 'Khmelnytskyi', 'Rivne', 'Volyn', 'Cherkasy'}
NOT_YET = {'Kaliningrad', 'Republic of Adygea', 'Karachay-Cherkess Republic', 'Kabardino-Balkaria', 'Republic of North Ossetia-Alania', 'Republic of Ingushetia', 'Chechen Republic', 'Republic of Dagestan'}
BEFORE = {'Chernihiv', 'Poltava', 'Sumy', 'Kharkiv', 'Luhansk', 'Donetsk', 'Dnipropetrovsk', 'Kirovohrad'}
def whose(admin, name, lon, lat):
    """before: in the empire in 1762. south, west: added by 1796. None: neither."""
    if admin in ('Russia', 'Ukraine', 'Crimea') and name in SOUTH: return 'south'
    if admin == 'Russia': return None if name in NOT_YET else 'before'
    if admin == 'Ukraine': return 'before' if name in BEFORE or (name == 'Kyiv' and abs(lon - 30.52) < .12 and abs(lat - 50.43) < .12) else 'west' if name in WEST or name == 'Kyiv' else None
    if admin == 'Belarus': return 'west'
    if admin == 'Estonia': return 'before'
    if admin == 'Latvia': return 'before' if lat > 56.72 and 23.9 < lon < 27.6 and not (lat < 56.95 and lon > 26.3) else 'west'
    if admin == 'Lithuania': return None if name in ('Klaipėda', 'Marijampolė') else 'west'
    return 'south' if admin == 'Moldova' and name == 'Transnistria' else None
@lru_cache(1)
def regions():
    load = lambda n: json.loads((HERE / f'build/ne/{n}.geojson').read_text('utf8'))['features']; rings = lambda g: [r for P in (g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]) for r in P]; P = {k: skia.Path() for k in ('land', 'before', 'south', 'west')}
    def put_(k, R_):
        for r in R_:
            a = np.array(r, 'f8')[:, :2]
            if a[:, 0].max() < -14 or a[:, 0].min() > 88 or a[:, 1].max() < 32: continue
            a[:, 0] = np.clip(a[:, 0], -40, 110); x, y = project(a[:, 0], a[:, 1]); P[k].addPoly([skia.Point(float(u), float(v)) for u, v in zip(x, y)], True)
    for f in load('admin_0'): put_('land', rings(f['geometry']))
    for f in load('admin_1'):
        p = f['properties']
        if p.get('admin') not in ('Russia', 'Ukraine', 'Crimea', 'Belarus', 'Estonia', 'Latvia', 'Lithuania', 'Moldova'): continue
        R_ = rings(f['geometry']); big = np.array(max(R_, key=len))[:, :2]; k = whose(p['admin'], p.get('name_en') or p.get('name') or '', *big.mean(0)); k and put_(k, R_)
    M_ = {}
    for k, q in P.items(): a = np.zeros((PH, PW, 4), 'u1'); c = skia.Surface(a, colorType=skia.kRGBA_8888_ColorType).getCanvas(); c.scale(K, K); c.translate(MW / 2, MH / 2); c.drawPath(q, fill()); c.drawPath(q, pen(.012)); M_[k] = cv2.morphologyEx((a[..., 3] > 110).astype('u1'), cv2.MORPH_CLOSE, np.ones((5, 5), 'u1')).astype('f4')
    yy, xx = np.mgrid[:PH, :PW].astype('f4'); dx, dy = project(np.array([30.22, 29.1]), np.array([46.1, 47.9])); X, Y = xx / K - MW / 2, yy / K - MH / 2; side = (X - dx[0]) * (dy[1] - dy[0]) - (Y - dy[0]) * (dx[1] - dx[0]); M_['south'] *= side > 0          # the Budjak, west of the Dniester, came later
    M_['before'] *= M_['south'] < .5; M_['west'] *= (M_['south'] < .5) & (M_['before'] < .5); return M_
def empire(stage=2):
    """0: as she found it. 1: with the south. 2: with the lands of Poland and Lithuania."""
    M_ = regions(); R = Relief(.10); R.mass(M_['land'], .215, .15, .09); R.mass(M_['before'], .90, .62, .16)
    if stage > 0: R.mass(M_['south'], .56, .36, .10)
    if stage > 1: R.mass(M_['west'], .56, .36, .10)
    return R.done()

def pencil(paths, w=.055, size=(PW // 2, PH // 2)):
    """Coral wax on the face of the stone. paths: (path, how much of it is drawn)."""
    a = np.zeros((size[1], size[0], 4), 'u1'); c = skia.Surface(a, colorType=skia.kRGBA_8888_ColorType).getCanvas(); c.scale(size[0] / MW, size[1] / MH); c.translate(MW / 2, MH / 2)
    for p, u in paths:
        if u <= 0: continue
        if u < 1:
            q, L = skia.Path(), []; m = skia.PathMeasure(p, False)
            while True:
                L.append(m.getLength())
                if not m.nextContour(): break
            left = sum(L) * u; m = skia.PathMeasure(p, False)
            for l in L:
                if left <= 0: break
                m.getSegment(0, min(l, left), q, True); left -= l; m.nextContour()
            p = q
        c.drawPath(p, pen(w, CORAL))
    n = cv2.resize(noise()[..., 3], size); a[..., 3] = np.clip(a[..., 3] * np.clip(.86 + n * .30, 0, 1), 0, 255).astype('u1'); a[..., :3] = hexc(CORAL); return a
@lru_cache(None)
def drawing(k):
    q = lambda P: at_(P, -3.2, .02, 1.27); L = lambda tx, x, y, s: lettering(tx, x, y, s, 600, 0.)
    return {'face': lambda: spline(q(FACE)), 'hair': lambda: spline(q(HAIR)), 'order': lambda: _sum(L('Екатерина', 1.55, .35, 1.25), L('Великая', 1.55, -1.05, 1.25)), 'cat': lambda: L('Екатерина', .15, .55, 1.6), 'strike': lambda: spline([(-.1, .85), (3, 1.30), (6, .95), (8.9, 1.4)], False), 'sophie': lambda: _sum(L('София', .1, 2.55, 1.25), L('Августа', .1, .95, 1.25), L('Фредерика', .1, -.65, 1.25))}[k]()
def _sum(*P):
    o = skia.Path(); [o.addPath(p) for p in P]; return o
def relief(key):
    """A relief by name, from build/maps when it has been cut before."""
    f = HERE / f'build/maps/{key}.npy'
    if f.exists(): return np.load(f).astype('f4')
    n, *a = key.split('.'); m = {'word': lambda: words('Великая', y=.15, size=2.9), 'empire': lambda: empire(int(a[0]))}.get(n, globals().get(n))(); f.parent.mkdir(parents=True, exist_ok=True); np.save(f, m.astype('f2')); return m
ALL = 'plain half name steps sophie sophie_half renamed teachers barefoot fever_bed priests toy court_bare delinquent crowned gone rider portrait book deputies titles word pocked scratch waiting medal pictures cabinet baskets dark pretender gallows empire.0 empire.1 empire.2 village town together ending pale night'.split()

if __name__ == '__main__':
    import sys, time; from concurrent.futures import ProcessPoolExecutor
    t0 = time.time(); todo = sys.argv[1:] or [k for k in ALL if not (HERE / f'build/maps/{k}.npy').exists()]; [(HERE / f'build/maps/{k}.npy').unlink(missing_ok=True) for k in todo]
    with ProcessPoolExecutor(3) as ex: list(ex.map(relief, todo))
    print(len(todo), 'reliefs in', round(time.time() - t0), 's')
