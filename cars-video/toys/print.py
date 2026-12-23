"""The print shop: everything that is printed on tin before it is bent. Drawn with Skia.

python toys/print.py [name ...]   car sheets, factory walls, faces and floors into build/print
"""
import math, random, sys
from pathlib import Path
import numpy as np, skia
sys.path.insert(0, str(Path(__file__).parent))
from cars import CARS
ROOT = Path(__file__).resolve().parents[1]; OUT = ROOT / 'build/print'; OUT.mkdir(parents=True, exist_ok=True)
W, H = 4096, 2048; R, P = skia.Rect, skia.Point


def col(c, a=1.): return skia.Color(int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16), round(255 * a))
def shade(c, k):
    v = [int(c[i:i + 2], 16) for i in (1, 3, 5)]; v = [x * k if k <= 1 else 255 - (255 - x) * (2 - k) for x in v]
    return '#' + ''.join(f'{round(max(0, min(255, x))):02x}' for x in v)
def fill(c, a=1.): return skia.Paint(Color=col(c, a), AntiAlias=True)
def line(c, w, a=1.): return skia.Paint(Color=col(c, a), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join)
def poly(p): q = skia.Path(); q.addPoly([P(*a) for a in p], True); return q
def rounded(paint, r): p = skia.Paint(paint); p.setPathEffect(skia.CornerPathEffect.Make(r)); return p
def save(s, name): s.makeImageSnapshot().save(str(OUT / f'{name}.png'), skia.kPNG)
_f = {}
def font(name, size, wght=None):
    k = (name, wght)
    if k not in _f:
        t = skia.Typeface.MakeFromFile(str(ROOT / f'build/fonts/{name}.ttf'))
        if wght: a = skia.FontArguments(); a.setVariationDesignPosition(skia.FontArguments.VariationPosition(skia.FontArguments.VariationPosition.Coordinates([skia.FontArguments.VariationPosition.Coordinate(int.from_bytes(b'wght', 'big'), float(wght))]))); t = t.makeClone(a)
        _f[k] = t
    return skia.Font(_f[k], size)
def text(cv, s, x, y, f, paint, align='c', gap=0.):
    w = f.measureText(s) + gap * (len(s) - 1); x -= w / 2 if align == 'c' else w if align == 'r' else 0
    if not gap: cv.drawString(s, x, y, f, paint); return w
    for ch in s: cv.drawString(ch, x, y, f, paint); x += f.measureText(ch) + gap
    return w


def hermite(pts):
    p = np.array(pts, float); x, y = p[:, 0], p[:, 1]; d = np.diff(y) / np.diff(x); m = np.concatenate([[d[0]], np.where(d[:-1] * d[1:] > 0, 2 * d[:-1] * d[1:] / (d[:-1] + d[1:] + 1e-12), 0), [d[-1]]])
    def f(q):
        q = min(max(q, x[0]), x[-1]); i = min(max(int(np.searchsorted(x, q, 'right')) - 1, 0), len(x) - 2); h = x[i + 1] - x[i]; t = (q - x[i]) / h
        return (2 * t ** 3 - 3 * t * t + 1) * y[i] + (t ** 3 - 2 * t * t + t) * h * m[i] + (3 * t * t - 2 * t ** 3) * y[i + 1] + (t ** 3 - t * t) * h * m[i + 1]
    return f


def person(cv, x, y, s, coat, seed=0, tall=True):
    """A passenger the way tin printers drew them: flat, cheerful, looking straight ahead."""
    skin = ('#e9b48f', '#c98d63', '#8d5a3b', '#f0c4a2')[seed % 4]
    cv.drawOval(R.MakeXYWH(x - .60 * s, y + .30 * s, 1.2 * s, 1.5 * s), fill(coat)); cv.drawCircle(x, y, .40 * s, fill(skin))
    cv.drawCircle(x + .16 * s, y + .10 * s, .09 * s, fill('#d9775f', .6)); cv.drawCircle(x + .17 * s, y - .07 * s, .045 * s, fill('#221a16'))
    if seed % 2: cv.drawOval(R.MakeXYWH(x - .52 * s, y - .36 * s, 1.08 * s, .16 * s), fill('#3a2b22')); cv.drawRoundRect(R.MakeXYWH(x - .32 * s, y - (.62 if tall else .52) * s, .64 * s, (.36 if tall else .24) * s), .1 * s, .1 * s, fill('#3a2b22' if tall else '#5b5146'))
    else: cv.drawPath(poly([(x - .42 * s, y + .12 * s), (x - .44 * s, y - .28 * s), (x - .1 * s, y - .50 * s), (x + .34 * s, y - .34 * s), (x + .22 * s, y - .16 * s), (x - .16 * s, y - .14 * s), (x - .2 * s, y + .2 * s)]), rounded(fill('#5a3320'), .12 * s))


def sheet(name, c, color=None, out=None):
    """The flat sheet of a car: its side in the lower half, its top in the upper half."""
    x0, x1 = c['top'][0][0], c['top'][-1][0]; zt = max(z for _, z in c['top']); hm = max(h for _, h in c['half']); body, trim = color or c['color'], c['trim']; dark = shade(body, .42); roof = hermite(c['top'])
    s = skia.Surface(W, H); cv = s.getCanvas(); cv.clear(col(body)); X = lambda x: (x - x0) / (x1 - x0) * W; Z = lambda z: H - z / zt * H / 2; k = W / (x1 - x0); kz = H / 2 / zt
    cv.save(); cv.clipRect(R.MakeXYWH(0, H / 2, W, H / 2))
    cv.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeLinear([P(0, H / 2), P(0, H)], [col(shade(body, 1.16)), col(body), col(shade(body, .72))], [0, .55, 1])))
    low = min(z for _, z in c['base'])
    if c.get('two') and not color: cv.drawRect(R.MakeLTRB(0, H / 2, W, Z(c['two'][1])), fill(c['two'][0]))
    for a, b, z in c.get('strip', []): cv.drawLine(X(a), Z(z), X(b), Z(z), line(shade(trim, .55), .045 * kz)); cv.drawLine(X(a), Z(z) - 2, X(b), Z(z) - 2, line(trim, .03 * kz))
    for a, z0, w, z1 in c.get('doors', []):
        r = R.MakeLTRB(X(a), Z(z1), X(a + w), Z(z0)); cv.drawRoundRect(r, .07 * k, .07 * k, line(dark, .013 * k)); r.offset(3, 3); cv.drawRoundRect(r, .07 * k, .07 * k, line(shade(body, 1.35), .006 * k)); cv.drawRoundRect(R.MakeXYWH(X(a) + .05 * k, Z(z1 - .10), .13 * k, .03 * k), 8, 8, fill('#f2efe8'))
    lo = c['belt']
    for w in c['win']:
        b0, t0, t1, b1 = w; tops = [(t0 + (t1 - t0) * i / 6, roof(t0 + (t1 - t0) * i / 6) - .115) for i in range(7)]; pts = [(b0, lo)] + tops + [(b1, lo)]; hi = max(z for _, z in tops)
        p = poly([(X(x), Z(z)) for x, z in pts]); r = .05 * k
        cv.drawPath(p, rounded(line(dark, .07 * k), r)); cv.drawPath(p, rounded(line(trim, .042 * k), r)); cv.drawPath(p, rounded(skia.Paint(Shader=skia.GradientShader.MakeLinear([P(0, Z(zt)), P(0, Z(lo))], [col('#d6e8ea'), col('#86acb6')]), AntiAlias=True), r)); cv.save(); cv.clipPath(p, True)
        for j, (px, coat) in enumerate(c.get('people', [])): person(cv, X(px), Z(lo + (hi - lo) * .52), (hi - lo) * kz * .62, coat, j + len(name), name in ('electric', 'model_t', 'sedan20', 'seven'))
        cv.drawPath(poly([(X(b0 + .02), Z(hi)), (X(b0 + .16), Z(hi)), (X(b0 - .02), Z(lo)), (X(b0 - .16), Z(lo))]), fill('#ffffff', .30)); cv.restore()
    for ax in c['axles']: cv.drawCircle(X(ax), Z(c['r']), c['r'] * 1.16 * k, line(shade(trim, .8), .02 * k)); cv.drawOval(R.MakeLTRB(X(ax - c['r'] * 1.13), Z(c['r'] * 2.13), X(ax + c['r'] * 1.13), Z(-.2)), fill('#191512'))
    cv.drawRect(R.MakeLTRB(0, Z(low + .035), W, H), fill(dark)); cv.restore()
    cv.save(); cv.clipRect(R.MakeXYWH(0, 0, W, H / 2)); Y = lambda y: H / 4 - y / hm * H / 4
    cv.drawRect(R.MakeWH(W, H / 2), fill(body)); g = c.get('glass', [])
    if g: cv.drawRect(R.MakeLTRB(X(g[-1][1] - .05), 0, X(g[0][0] + .05), H / 2), fill((c.get('roof') if not color else None) or shade(body, 1.10)))
    cv.drawLine(X(g[0][1]) if g else 0, Y(0), W, Y(0), line(shade(body, .62), .012 * k))
    for a, b in g:
        r = R.MakeLTRB(X(a), Y(hm * .80), X(b), Y(-hm * .80)); cv.drawRoundRect(r, .05 * k, .05 * k, line(trim, .05 * k)); cv.drawRoundRect(r, .05 * k, .05 * k, skia.Paint(Shader=skia.GradientShader.MakeLinear([P(X(a), 0), P(X(b), 0)], [col('#d6e8ea'), col('#86acb6')]), AntiAlias=True))
        cv.save(); cv.clipRect(r); cv.drawPath(poly([(X(a), Y(-.1)), (X(a), Y(-.26)), (X(b), Y(.10)), (X(b), Y(.26))]), fill('#ffffff', .28)); cv.restore()
        if c['square'] > 6: cv.drawLine(X(a), Y(0), X(b), Y(0), line(trim, .02 * k))
    cv.restore(); save(s, out or name)


# ------------------------------------------------------------------ factory walls, floors
ERAS = {     # wall, dado, frame, glass outside, floor a, floor b, accent
 'workshop': ('#b98a5c', '#7a4d30', '#4a2f20', '#f3dfae', '#8a6844', '#7c5b3a', '#c8442c'), 'crystal': ('#e9dfc2', '#7f9a86', '#5f7568', '#d8e6df', '#a9a48c', '#9a957d', '#c23b27'),
 'deco': ('#e4d3a2', '#274a5c', '#1f3645', '#f2c877', '#8f8a78', '#7d7867', '#d08a2c'), 'dark': ('#6d6f6b', '#3c4040', '#2a2d2e', '#a9b3ae', '#5b5c58', '#50514e', '#a8332a'),
 'olive': ('#8d8f6e', '#4f553c', '#363b29', '#d3d2b0', '#6d6d55', '#61614b', '#c9a32f'), 'jet': ('#9fd3cc', '#f0a7a0', '#f7f1e2', '#fdf3d6', '#f3e9d2', '#e58f8a', '#e0533f'),
 'mustard': ('#d3a03c', '#7a4a26', '#5a3418', '#f4e2b0', '#a5773e', '#946834', '#d2582b'), 'andon': ('#e6ebe4', '#4f8f74', '#8fa79a', '#f7fbf5', '#c3cbc2', '#b4bdb4', '#e23b2e'),
 'grey': ('#a3abb0', '#5e676d', '#495157', '#cfd6d9', '#868d91', '#7a8185', '#3f6fa3'), 'white': ('#eef2f4', '#c9d6de', '#aebfca', '#ffffff', '#dfe6ea', '#d2dbe0', '#2f8fc4'), 'night': ('#16202b', '#0e151d', '#22303d', '#1d3040', '#121a22', '#0f161d', '#2f8fc4')}


def wall(era):
    """A factory wall, 24 units long and 8 high, that repeats without a seam."""
    w, dado, frame, glass, _, _, acc = ERAS[era]; WW, HH = 4096, 1365; s = skia.Surface(WW, HH); cv = s.getCanvas(); cv.clear(col(w)); rnd = random.Random(era)
    cv.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeLinear([P(0, 0), P(0, HH)], [col(shade(w, .86)), col(shade(w, 1.08))])))
    if era == 'workshop':
        for j in range(22):
            for i in range(-1, 34): cv.drawRoundRect(R.MakeXYWH(i * 124 + (j % 2) * 62 + 4, j * 50 + 3, 116, 43), 4, 4, fill(shade(w, rnd.uniform(.84, 1.10))))
    n = 8; bw = WW / n; base = HH * .74
    for i in range(n):
        x = i * bw + bw * .10; ww = bw * .80; top = HH * .16; hh = base - top - HH * .10
        if era == 'jet':
            cv.drawRoundRect(R.MakeXYWH(x, top, ww, hh), 70, 70, fill(frame)); cv.drawRoundRect(R.MakeXYWH(x + 16, top + 16, ww - 32, hh - 32), 58, 58, fill(glass)); cx, cy = x + ww * .5, top + hh * (.36 + .1 * (i % 2))
            for k in range(8): a = k * math.pi / 4 + i; cv.drawLine(cx, cy, cx + 105 * math.cos(a), cy + 105 * math.sin(a), line(acc if i % 2 else dado, 6)); cv.drawCircle(cx + 105 * math.cos(a), cy + 105 * math.sin(a), 13, fill(dado if i % 2 else acc))
            cv.drawCircle(cx, cy, 24, fill(acc)); continue
        if era in ('white', 'night', 'andon', 'grey'):
            cv.drawRect(R.MakeXYWH(i * bw + 5, 30, bw - 10, base - 60), fill(shade(w, 1.02 if i % 2 else .97))); cv.drawRect(R.MakeXYWH(i * bw, 0, 6, base), fill(frame, .6))
            if era == 'night': cv.drawRect(R.MakeXYWH(i * bw + bw * .2, HH * .30, bw * .6, 7), fill(acc, .5))
            else: cv.drawRoundRect(R.MakeXYWH(i * bw + bw * .12, HH * .16, bw * .76, HH * .20), 10, 10, fill(glass)); cv.drawRoundRect(R.MakeXYWH(i * bw + bw * .12, HH * .16, bw * .76, HH * .20), 10, 10, line(frame, 6))
            continue
        cv.drawRect(R.MakeXYWH(x - 14, top - 14, ww + 28, hh + 28), fill(frame))
        cv.drawRect(R.MakeXYWH(x, top, ww, hh), skia.Paint(Shader=skia.GradientShader.MakeLinear([P(0, top), P(0, top + hh)], [col(shade(glass, .92)), col(shade(glass, 1.1))])))
        cv.save(); cv.clipRect(R.MakeXYWH(x, top, ww, hh))
        for q in range(4): hx = x + ww * (q * .28 - .04 + .06 * rnd.random()); ht = hh * rnd.uniform(.22, .52); cv.drawRect(R.MakeXYWH(hx, top + hh - ht, ww * .24, ht), fill(shade(dado, 1.35), .45)); cv.drawRect(R.MakeXYWH(hx + ww * .05, top + hh - ht * 1.5, ww * .045, ht), fill(shade(dado, 1.35), .45))
        cv.restore(); m, r_ = (4, 5) if era != 'deco' else (3, 6)
        for q in range(1, m): cv.drawRect(R.MakeXYWH(x + ww * q / m - 5, top, 10, hh), fill(frame))
        for q in range(1, r_): cv.drawRect(R.MakeXYWH(x, top + hh * q / r_ - 4, ww, 8), fill(frame))
        if era == 'deco':
            for q in range(5): cv.drawLine(x + ww / 2, top, x + ww * (q / 4), top + hh * .34, line(frame, 8))
    cv.drawRect(R.MakeXYWH(0, base, WW, HH - base), fill(dado)); cv.drawRect(R.MakeXYWH(0, base - 12, WW, 14), fill(acc)); cv.drawRect(R.MakeXYWH(0, base + 12, WW, 5), fill(shade(dado, 1.4)))
    for i in range(32):
        cx = (i + .5) * WW / 32; cy = base + (HH - base) * .52
        if era in ('white', 'night', 'grey', 'andon'): continue
        cv.drawPath(poly([(cx, cy - 44), (cx + 44, cy), (cx, cy + 44), (cx - 44, cy)]), line(shade(dado, 1.35), 6))
    if era in ('crystal', 'dark', 'olive', 'deco', 'mustard'):
        cv.drawRect(R.MakeXYWH(0, HH * .055, WW, 20), fill(frame))
        for i in range(16): cx = (i + .5) * WW / 16; cv.drawCircle(cx, HH * .062, 34, fill(shade(frame, 1.25))); cv.drawCircle(cx, HH * .062, 12, fill(acc))
    save(s, 'wall_' + era)


def floor(era):
    a, b = ERAS[era][4:6]; s = skia.Surface(1024, 1024); cv = s.getCanvas(); cv.clear(col(a))
    for i in range(8):
        for j in range(8):
            if (i + j) % 2: cv.drawRect(R.MakeXYWH(i * 128, j * 128, 128, 128), fill(b))
    for i in range(9): cv.drawLine(i * 128, 0, i * 128, 1024, line(shade(b, .8), 3)); cv.drawLine(0, i * 128, 1024, i * 128, line(shade(b, .8), 3))
    save(s, 'floor_' + era)


def face(name, skin, hair, mood='calm', tash=False, lips='#b5543f', glasses=False, robot=False):
    """A head, unrolled: the face is in the middle of the sheet."""
    s = skia.Surface(1024, 512); cv = s.getCanvas(); cv.clear(col(skin)); cx, cy = 512, 268
    if robot:
        cv.drawRoundRect(R.MakeXYWH(cx - 150, cy - 70, 300, 120), 40, 40, fill('#10222c')); [cv.drawCircle(cx + d, cy - 8, 26, fill('#66e0ff')) for d in (-68, 68)]; [cv.drawRect(R.MakeXYWH(cx - 60 + i * 26, cy + 80, 14, 26), fill('#5b6870')) for i in range(5)]; save(s, 'face_' + name); return
    cv.drawRect(R.MakeXYWH(0, 0, 1024, 178), fill(hair)); cv.drawRect(R.MakeXYWH(0, 0, 300, 330), fill(hair)); cv.drawRect(R.MakeXYWH(724, 0, 300, 330), fill(hair))
    for d in (-1, 1):
        cv.drawOval(R.MakeXYWH(cx + d * 66 - 20, cy - 26, 40, 48), fill('#fbf6ec')); cv.drawCircle(cx + d * 66, cy, 15, fill('#1d1714')); cv.drawCircle(cx + d * 66 + 5, cy - 6, 5, fill('#ffffff'))
        lift = dict(calm=0, glad=-6, worried=0, stern=0)[mood]; tilt = dict(calm=0, glad=-3, worried=12, stern=-14)[mood]
        cv.drawLine(cx + d * 40, cy - 52 + lift - tilt, cx + d * 96, cy - 52 + lift + tilt, line(shade(hair, .8), 11)); cv.drawCircle(cx + d * 108, cy + 46, 28, fill('#d9634d', .45))
        if glasses: cv.drawCircle(cx + d * 66, cy, 44, line('#2a211b', 8))
    if glasses: cv.drawLine(cx - 24, cy, cx + 24, cy, line('#2a211b', 8))
    cv.drawOval(R.MakeXYWH(cx - 15, cy + 14, 30, 44), fill(shade(skin, .84))); p = skia.Path(); up = dict(calm=10, glad=34, worried=-24, stern=-8)[mood]; p.moveTo(cx - 44, cy + 92); p.quadTo(cx, cy + 92 + up, cx + 44, cy + 92); cv.drawPath(p, line(lips, 11))
    if tash: cv.drawPath(poly([(cx - 62, cy + 82), (cx - 18, cy + 58), (cx, cy + 66), (cx + 18, cy + 58), (cx + 62, cy + 82), (cx, cy + 78)]), rounded(fill(hair), 14))
    save(s, 'face_' + name)


FACES = dict(anna=('#eab893', '#5a3320', 'glad'), tom=('#dfa781', '#3a2a20', 'calm', True), sam=('#8d5a3b', '#1d1512', 'calm'), rosa=('#c98d63', '#2a1a14', 'glad'), ken=('#eac19a', '#17130f', 'calm'), boss=('#efc7a6', '#8b8b88', 'stern', True), clerk=('#efc7a6', '#6a4a2c', 'worried', False, '#b5543f', True), joe=('#e3ad86', '#7a4a26', 'worried'), mei=('#edc49c', '#17130f', 'glad'))
PAINTS = {**{f'model_t_{i}': ('model_t', c) for i, c in enumerate(('#a8322a', '#3f6f4a', '#33578a', '#7d8488'))}, **{f'sedan20_{i}': ('sedan20', c) for i, c in enumerate(('#8a9098', '#6b8f5a', '#33578a', '#7a2f4a', '#1d2430'))}, **{f'sedan20c_{i}': ('sedan20', c) for i, c in enumerate(('#2f6fa8', '#8c2f3a', '#3f7d5a', '#d9a03a', '#6d4a8a', '#c9643a'))},
 **{f'fin_{i}': ('fin59', c) for i, c in enumerate(('#4f9fae', '#e0b84a', '#7fb08a', '#c9643a', '#d9577f'))}, 'beetle_army': ('beetle', '#5b6640'), 'lada_red': ('lada', '#8c2f3a'), 'beetle_white': ('beetle', '#e9e4da'), 'sedan55_white': ('sedan55', '#c9ced1')}
def world():
    """A map of the world for the globe, from Natural Earth, as printed on tin."""
    import json; s = skia.Surface(4096, 2048); cv = s.getCanvas(); cv.clear(col('#2f6f8f')); cs = ('#d9b45a', '#c9743a', '#7fa05a', '#b8483a', '#e0c890', '#5a8f7a')
    for i in range(24): cv.drawLine(i * 4096 / 24, 0, i * 4096 / 24, 2048, line('#7fb0c4', 3, .6)); cv.drawLine(0, i * 2048 / 12, 4096, i * 2048 / 12, line('#7fb0c4', 3, .6))
    for i, f in enumerate(json.loads((ROOT / 'build/land.geojson').read_text('utf8'))['features']):
        g = f['geometry']
        for q in (g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]): p = poly([((x + 180) / 360 * 4096, (90 - y) / 180 * 2048) for x, y in q[0]]); cv.drawPath(p, fill(cs[i * 7 % 6])); cv.drawPath(p, line('#3a2b22', 5))
    save(s, 'world')
ALL = {'world': world, **{n: (lambda n=n: sheet(n, CARS[n])) for n in CARS}, **{k: (lambda k=k, n=n, c=c: sheet(n, CARS[n], c, k)) for k, (n, c) in PAINTS.items()}, **{'wall_' + e: (lambda e=e: wall(e)) for e in ERAS}, **{'floor_' + e: (lambda e=e: floor(e)) for e in ERAS}, **{'face_' + n: (lambda n=n, a=a: face(n, *a)) for n, a in FACES.items()}, 'face_robot': lambda: face('robot', '#dfe5e8', '#dfe5e8', robot=True)}
def one(n): ALL[n]()
if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(6) as ex: list(ex.map(one, sys.argv[1:] or ALL))
    print(len(list(OUT.glob('*.png'))), 'sheets')
