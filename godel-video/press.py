"""The printing press: flat shapes on four ink plates, laid over each other slightly out of register.

A colour is an amount of ink on each plate (black, red, blue, ochre). Everything is drawn on all four plates,
so a shape knocks out what lies under it, and the plates' small shifts leave the thin gaps of a real poster.
"""
import json, math, pathlib, re
from functools import lru_cache
import numpy as np, skia
HERE = pathlib.Path(__file__).parent; W, H, FPS = 1920, 1080, 30; PIC = 860
INK = dict(paper=(0, 0, 0, 0), black=(1, 0, 0, 0), red=(0, 1, 0, 0), blue=(0, 0, 1, 0), gold=(0, 0, 0, 1), orange=(0, .62, 0, .9), green=(0, 0, .85, 1), plum=(.12, .8, 1, 0), night=(.55, 0, 1, 0), grey=(.34, 0, 0, 0), pale=(.10, 0, 0, .10),
           skin=(0, .20, 0, .34), sky=(0, 0, .34, 0), rose=(0, .36, 0, 0), sand=(0, 0, 0, .42), mint=(0, 0, .3, .34), slate=(.42, 0, .5, 0))


def clamp(x, a=0., b=1.): return a if x < a else b if x > b else x
def lerp(a, b, k): return a + (b - a) * k
def ramp(t, a, b): return clamp((t - a) / (b - a)) if b > a else float(t >= a)
def ease(t, a=0., b=1.): k = ramp(t, a, b); return k * k * (3 - 2 * k)
def out(t, a=0., b=1.): return 1 - (1 - ramp(t, a, b)) ** 3
def inn(t, a=0., b=1.): return ramp(t, a, b) ** 3
def pop(t, a=0., d=.4): k = ramp(t, a, a + d); return 0. if k <= 0 else 1 + 2.4 * (k - 1) ** 3 + 1.4 * (k - 1) ** 2
def bump(t, a, b, f=.25): return ease(t, a, a + f) * (1 - ease(t, b - f, b))
def rnd(*k): return float(np.random.default_rng([int(abs(x) * 1000) + (x < 0) for x in k]).random())


# ---------- plates ----------
BUF = SURF = C = None
def setup(w=W, h=H):
    global W, H, BUF, SURF, C, _gpu
    W, H = w, h; BUF = np.zeros((4, H, W), np.uint8); _gpu = None
    SURF = [skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(W, H, skia.kGray_8_ColorType, skia.kOpaque_AlphaType), BUF[k], W) for k in range(4)]
    C = [s.getCanvas() for s in SURF]
def tint(c, k=1.):
    """A colour by name or as four amounts."""
    c = INK[c] if isinstance(c, str) else c; return tuple(v * k for v in c)
def draw(fn, color, a=1., over=False, **kw):
    """Draw with fn(canvas, paint) on every plate; over=True prints on top without knocking out."""
    if a <= .003: return
    for k, v in enumerate(tint(color)):
        if over and v <= 0: continue
        g = int(round(255 * clamp(v))); p = skia.Paint(AntiAlias=True, Color=skia.Color(g, g, g, int(255 * clamp(a))), **kw)
        if over: p.setBlendMode(skia.BlendMode.kLighten)
        fn(C[k], p)
class at:
    """with at(x, y, rot, sx, sy): draws around that point; rot in degrees."""
    def __init__(s, x=0, y=0, rot=0, sx=1, sy=None): s.q = x, y, rot, sx, sx if sy is None else sy
    def __enter__(s):
        x, y, r, sx, sy = s.q
        for c in C: c.save(); c.translate(x, y); c.rotate(r); c.scale(sx or 1e-4, sy or 1e-4)
    def __exit__(s, *e): [c.restore() for c in C]
class clip:
    def __init__(s, x, y, w, h): s.r = skia.Rect.MakeXYWH(x, y, w, h)
    def __enter__(s): [(c.save(), c.clipRect(s.r, skia.ClipOp.kIntersect, True)) for c in C]
    def __exit__(s, *e): [c.restore() for c in C]


# ---------- shapes ----------
def fill(color): draw(lambda c, p: c.drawRect(skia.Rect.MakeXYWH(-50, -50, W + 100, PIC + 50), p), color)
def rect(x, y, w, h, color, a=1., r=0., over=False): draw(lambda c, p: c.drawRoundRect(skia.Rect.MakeXYWH(x, y, w, h), r, r, p), color, a, over)
def dot(x, y, r, color, a=1., over=False): draw(lambda c, p: c.drawCircle(x, y, max(r, 0), p), color, a, over)
def oval(x, y, rx, ry, color, a=1.): draw(lambda c, p: c.drawOval(skia.Rect.MakeXYWH(x - rx, y - ry, 2 * rx, 2 * ry), p), color, a)
def ring(x, y, r, w, color, a=1.): draw(lambda c, p: c.drawCircle(x, y, max(r, 0), p), color, a, Style=skia.Paint.kStroke_Style, StrokeWidth=w)
def pie(x, y, r, a0, a1, color, a=1.): draw(lambda c, p: c.drawArc(skia.Rect.MakeXYWH(x - r, y - r, 2 * r, 2 * r), a0, a1 - a0, True, p), color, a)
def arc(x, y, r, a0, a1, w, color, a=1.): draw(lambda c, p: c.drawArc(skia.Rect.MakeXYWH(x - r, y - r, 2 * r, 2 * r), a0, a1 - a0, False, p), color, a, Style=skia.Paint.kStroke_Style, StrokeWidth=w)
def poly(pts, color, a=1., over=False):
    q = skia.Path(); q.addPoly([skia.Point(*p) for p in pts], True); draw(lambda c, p: c.drawPath(q, p), color, a, over)
def line(pts, w, color, a=1., prog=1., smooth=False, cap=True):
    """A stroke through the points; prog draws only the first part of it."""
    if prog <= 0 or len(pts) < 2: return
    q = skia.Path(); q.moveTo(*pts[0])
    if smooth and len(pts) > 2:
        for i in range(1, len(pts) - 1): m = ((pts[i][0] + pts[i + 1][0]) / 2, (pts[i][1] + pts[i + 1][1]) / 2) if i < len(pts) - 2 else pts[-1]; q.quadTo(*pts[i], *m)
    else: [q.lineTo(*p) for p in pts[1:]]
    if prog < 1: m = skia.PathMeasure(q, False); d = skia.Path(); m.getSegment(0, m.getLength() * prog, d, True); q = d
    draw(lambda c, p: c.drawPath(q, p), color, a, Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap if cap else skia.Paint.kButt_Cap, StrokeJoin=skia.Paint.kRound_Join)
def arrow(pts, w, color, a=1., prog=1., smooth=True, head=3.2):
    line(pts, w, color, a, prog, smooth)
    if prog > .97: (x0, y0), (x, y) = pts[-2], pts[-1]; t = math.atan2(y - y0, x - x0); s = w * head; poly([(x + s * math.cos(t), y + s * math.sin(t)), (x + s * .75 * math.cos(t + 2.2), y + s * .75 * math.sin(t + 2.2)), (x + s * .75 * math.cos(t - 2.2), y + s * .75 * math.sin(t - 2.2))], color, a)


# ---------- type ----------
FONT = dict(head=('Jost.ttf', 700), heavy=('Jost.ttf', 850), body=('Jost.ttf', 500), cap=('Jost.ttf', 500), light=('Jost.ttf', 350), zh=('NotoSansSC.ttf', 500), zhb=('NotoSansSC.ttf', 800))
@lru_cache(None)
def face(n):
    f, w = FONT[n]; t = skia.Typeface.MakeFromFile(str(HERE / 'build/fonts' / f)); a = skia.FontArguments(); q = skia.FontArguments.VariationPosition.Coordinates([skia.FontArguments.VariationPosition.Coordinate(int.from_bytes(b'wght', 'big'), float(w))])
    a.setVariationDesignPosition(skia.FontArguments.VariationPosition(q)); return t.makeClone(a)
@lru_cache(4000)
def font(n, s): f = skia.Font(face(n), s); f.setSubpixel(True); f.setEdging(skia.Font.Edging.kAntiAlias); f.setHinting(skia.FontHinting.kNone); return f
def tw(s, size, f='head', sp=0.): return font(f, size).measureText(s) + sp * max(len(s) - 1, 0)
def text(s, x, y, size, color='black', a=1., f='head', al='c', sp=0.):
    if a <= .003 or size < 1 or not s: return
    w = tw(s, size, f, sp); x -= w / 2 if al == 'c' else w if al == 'r' else 0; fo = font(f, round(size, 1))
    if not sp: draw(lambda c, p: c.drawString(s, x, y, fo, p), color, a); return
    for ch in s: draw(lambda c, p: c.drawString(ch, x, y, fo, p), color, a); x += fo.measureText(ch) + sp


# ---------- the press ----------
FRAG = '''#version 330
in vec2 uv; out vec4 o; uniform sampler2DArray P; uniform vec2 R; uniform vec4 show; uniform float fade, seed; uniform vec2 off[4];
float h(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float n(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(h(i), h(i + vec2(1, 0)), f.x), mix(h(i + vec2(0, 1)), h(i + vec2(1, 1)), f.x), f.y); }
float fbm(vec2 p){ return n(p) * .5 + n(p * 2.1 + 7.) * .3 + n(p * 4.3 + 3.) * .2; }
void main(){
  vec2 p = uv * R; vec3 paper = vec3(.945, .905, .815) * (1. - .035 * fbm(p / 260.) - .030 * n(p * vec2(.9, .35)) + .012);
  vec3 ink[4] = vec3[4](vec3(.115, .105, .115), vec3(.875, .245, .145), vec3(.070, .400, .455), vec3(.925, .665, .170)); vec3 c = paper;
  for (int k = 0; k < 4; k++) {
    float v = texture(P, vec3((p + off[k]) / R, k)).r * show[k], m = fbm(p / 3.1 + 40. * k + seed), g = fbm(p / 190. + 9. * k + seed);
    v *= 1. - .10 * smoothstep(.52, .80, m) - .07 * g; vec3 T = ink[k] / vec3(.945, .905, .815); c *= mix(vec3(1), min(T, vec3(1)), v); }
  o = vec4(mix(vec3(.945, .905, .815), c, fade), 1); }'''
class GPU:
    def __init__(s):
        import moderngl; s.g = moderngl.create_standalone_context(); s.p = s.g.program(vertex_shader='#version 330\nin vec2 v; out vec2 uv; void main(){ uv = v * .5 + .5; gl_Position = vec4(v, 0, 1); }', fragment_shader=FRAG)
        s.va = s.g.vertex_array(s.p, [(s.g.buffer(np.array([-1, -1, 3, -1, -1, 3], 'f4').tobytes()), '2f', 'v')]); s.t = s.g.texture_array((W, H, 4), 1, alignment=1); s.t.filter = (moderngl.LINEAR, moderngl.LINEAR); s.t.repeat_x = s.t.repeat_y = False
        s.fb = s.g.framebuffer([s.g.texture((W, H), 4)])
_gpu = None
def begin():
    if C is None: setup()
    BUF[:] = 0; [s.notifyContentWillChange(skia.Surface.kRetain_ContentChangeMode) for s in SURF]
def finish(show=(1, 1, 1, 1), fade=1., seed=1., slip=1., pull=0):
    global _gpu
    if _gpu is None: _gpu = GPU()
    [s.flushAndSubmit() for s in SURF]; g = _gpu; g.t.write(BUF.tobytes()); g.t.use(0); g.fb.use()
    base = np.array([(0, 0), (2.3, -1.5), (-1.9, 1.7), (1.4, 2.5)], 'f4'); wob = np.array([(0, 0)] + [(rnd(seed, k) - .5, rnd(seed, k, 5) - .5) for k in range(3)], 'f4') * 1.4
    wob[1:] += [(rnd(pull, k, 7) - .5, rnd(pull, k, 8) - .5) for k in range(3)]                          # every pull of the press lands a little differently; black, with the captions, stays put
    for k, v in dict(R=(W, H), show=tuple(show), fade=fade, seed=seed % 17 * 3.7).items(): g.p[k].value = v
    g.p['off'].write(((base + wob) * slip).astype('f4').tobytes()); g.va.render(vertices=3); return np.frombuffer(g.fb.read(components=4), np.uint8).reshape(H, W, 4)


# ---------- time ----------
@lru_cache(None)
def timeline(): return json.loads((HERE / 'build/timeline.json').read_text('utf8'))
class Shot:
    def __init__(s, d): s.id, s.start, s.end, s.lines = d['id'], d['start'], d['end'], d['lines']; s.dur = s.end - s.start; s.words = [(re.sub(r"[^\w']", '', w).lower(), a - s.start, b - s.start) for l in s.lines for w, a, b in l['words']]
    def cue(s, w, n=0):
        """When a word is spoken, counted from the start of the shot."""
        q = [a for x, a, _ in s.words if x == w.lower()]; assert len(q) > n, (s.id, w, n, [x[0] for x in s.words]); return q[n]
    def line(s, i): l = s.lines[i]; return l['start'] - s.start, l['end'] - s.start
    def cap(s, i, j): return s.lines[i]['caps'][j]['start'] - s.start
@lru_cache(None)
def shots(): return [Shot(d) for d in timeline()['shots']]


# ---------- the cast ----------
def hand(x0, y0, x1, y1, w=34, sleeve='paper', skin='skin', band='red', bend=1):
    """An arm from the shoulder to the hand, with an elbow and an armband."""
    dx, dy = x1 - x0, y1 - y0; d = math.hypot(dx, dy) or 1; L = max(d * 1.06, 190); k = math.sqrt(max(L * L - d * d, 0)) / 2 * bend; ex, ey = (x0 + x1) / 2 - dy / d * k, (y0 + y1) / 2 + dx / d * k
    line([(x0, y0), (ex, ey), (x1, y1)], w, sleeve)
    if band: line([(lerp(x0, ex, .52), lerp(y0, ey, .52)), (lerp(x0, ex, .68), lerp(y0, ey, .68))], w + 3, band, cap=False)
    dot(x1, y1, w * .58, skin)
def clerk(x, y, s=1., t=0., look=0., nod=0., L=(-120, 210), R=(120, 210), brow=0., hold=None, up=0.):
    """The clerk from the waist up; (x, y) is the chin. L and R are where the hands are; hold(x, y) draws something in the right one."""
    with at(x, y, 0, s):
        poly([(-92, 250), (-70, 40), (-28, 16), (28, 16), (70, 40), (92, 250)], 'paper'); poly([(-70, 250), (-52, 34), (0, 96), (52, 34), (70, 250)], 'black'); [dot(0, 130 + 34 * i, 5, 'gold') for i in range(3)]
        with at(0, 30): poly([(0, 0), (-26, -13), (-26, 13)], 'red'); poly([(0, 0), (26, -13), (26, 13)], 'red')
        with at(look * 9, nod * 12 - up * 8, look * 3):
            rect(-14, -14, 28, 34, 'skin'); dot(0, -50, 58, 'skin'); dot(-57, -44, 10, 'skin'); dot(57, -44, 10, 'skin')
            poly([(-60, -62), (-52, -92), (-30, -110), (0, -116), (30, -110), (52, -92), (60, -62)], 'black')
            poly([(-72 + look * 14, -62), (-50, -82), (50, -82), (72 + look * 14, -62)], 'green')
            bl = 1 if (t * .37 + .2) % 1 > .035 else .1
            for q in (-1, 1): ring(q * 21 + look * 9, -44, 15, 5, 'black'); oval(q * 21 + look * 14, -44, 4.5, 5.5 * bl, 'black')
            line([(-6 + look * 9, -45), (6 + look * 9, -45)], 5, 'black')
            poly([(look * 9, -25), (-34 + look * 9, -8 - brow * 8), (-12 + look * 9, -12), (look * 9, -16), (12 + look * 9, -12), (34 + look * 9, -8 - brow * 8)], 'black')
        hand(-78, 58, *L, bend=1); hand(78, 58, *R, bend=-1)
        if hold: hold(*R)
def stamp(x, y, s=1., color='red', rot=0.):
    """A rubber stamp; (x, y) is the middle of its handle."""
    with at(x, y, rot, s): poly([(-9, -20), (9, -20), (15, 30), (-15, 30)], 'black'); dot(0, -28, 21, color); rect(-46, 28, 92, 22, 'black', r=4); rect(-42, 50, 84, 9, color)
def mark(word, x, y, size, a=1., rot=-9, color=None):
    """What a stamp leaves behind."""
    color = color or ('blue' if word == 'PROVED' else 'red'); w = tw(word, size, 'heavy', 2)
    with at(x, y, rot):
        draw(lambda c, p: c.drawRoundRect(skia.Rect.MakeXYWH(-w / 2 - size * .3, -size * .78, w + size * .6, size * 1.24), 8, 8, p), color, a, Style=skia.Paint.kStroke_Style, StrokeWidth=size * .11); text(word, 0, size * .2, size, color, a, 'heavy', sp=2)
def hat(x, y, s=1., color='black', rot=0.):
    with at(x, y, rot, s): pie(0, 0, 46, 180, 360, color); rect(-46, -8, 92, 9, 'gold' if color == 'black' else 'black'); rect(-68, -2, 136, 11, color, r=5)
def card(x, y, words, w=230, h=150, size=44, walk=None, t=0., hatc='black', ticket=None, s=1., tilt=0., color='paper', arms=None, marks=None, tcol='black', lift=0., f='head', legs=1., hatup=0.):
    """A sentence, waiting: a card with legs and a hat. (x, y) is the floor under it. walk is the distance walked."""
    leg = 92 * legs; ph = 0 if walk is None else walk / 46; bob = 0 if walk is None else abs(math.sin(ph)) * 7
    with at(x, y, 0, s):
        for q in (-1, 1):
            if leg < 6: break
            sw = 0 if walk is None else math.sin(ph + (q > 0) * math.pi) * 30; up = 0 if walk is None else max(0, math.cos(ph + (q > 0) * math.pi)) * 16
            tap = max(0, math.sin(t * 6.5)) * 9 if q > 0 and lift else 0
            line([(q * w * .17, -leg - 6), (q * w * .17 + sw * .4, -leg * .45 - up * .5), (q * w * .17 + sw, -8 - up)], 11, 'black'); poly([(q * w * .17 + sw - 11, -up), (q * w * .17 + sw - 11, -15 - up), (q * w * .17 + sw + 12, -15 - up - tap * .3), (q * w * .17 + sw + 31, -4 - up - tap), (q * w * .17 + sw + 31, -up - tap)], 'black')
        with at(0, -leg - bob, tilt):
            for q, (ax, ay) in zip((-1, 1), arms or ((-w / 2 - 26, -h * .12), (w / 2 + 26, -h * .12))):
                line([(q * w / 2, -h * .55), (q * w / 2 + (ax - q * w / 2) * .5 + q * 16, (ay - h * .55) / 2 + 12), (ax, ay)], 10, 'black', smooth=True); dot(ax, ay, 9, 'black')
            rect(-w / 2, -h, w, h, color, r=9); rect(-w / 2 + 8, -h + 8, w - 16, 4, tcol); rect(-w / 2 + 8, -12, w - 16, 4, tcol)
            L = words if isinstance(words, (list, tuple)) else [words]
            for i, z in enumerate(L): text(z, 0, -h / 2 + size * .34 + (i - (len(L) - 1) / 2) * size * 1.12, min(size, size * (w - 34) / tw(z, size, f)), tcol, f=f)
            if marks: marks()
            hat(0, -h - 2 - hatup, max(.8, w / 270), hatc)
            if ticket:
                ax, ay = (arms or ((0, 0), (w / 2 + 26, -h * .12)))[1]
                with at(ax + 4, ay - 26, 8): rect(-26, -36, 52, 64, 'blue', r=4); text(ticket, 0, 8, 38, 'paper', f='heavy')
def person(x, y, s=1., coat='black', skin='skin', hair='black', glasses=False, look=0., beard=None, hatc=None, arms=None, t=0.):
    """A plain figure from the chest up; (x, y) is the bottom of the chest."""
    with at(x, y, 0, s):
        poly([(-86, 0), (-78, -92), (-40, -122), (40, -122), (78, -92), (86, 0)], coat); poly([(-22, -124), (0, -78), (22, -124)], 'paper'); poly([(-6, -112), (6, -112), (8, -60), (0, -46), (-8, -60)], 'red' if coat != 'red' else 'black')
        rect(-13, -142, 26, 28, skin); dot(look * 3, -180, 50, skin)
        if hair: pie(look * 3, -188, 52, 180, 360, hair); rect(look * 3 - 52, -190, 13, 24, hair); rect(look * 3 + 39, -190, 13, 24, hair)
        if beard: poly([(look * 8 - 26, -158), (look * 8 + 26, -158), (look * 8 + 12, -118), (look * 8 - 12, -118)], beard)
        bl = 1 if (t * .31 + x * .001) % 1 > .035 else .1
        for q in (-1, 1):
            if glasses: ring(q * 19 + look * 11, -176, 14, 4.5, 'black')
            oval(q * 19 + look * 15, -176, 4.2, 5 * bl, 'black')
        if glasses: line([(-5 + look * 11, -177), (5 + look * 11, -177)], 4, 'black')
        if hatc: rect(look * 3 - 82, -214, 164, 12, hatc, r=6); poly([(look * 3 - 50, -212), (look * 3 - 42, -258), (look * 3 + 42, -258), (look * 3 + 50, -212)], hatc); rect(look * 3 - 50, -222, 100, 11, 'black')
        for q, p in zip((-1, 1), arms or (None, None)):
            if p: hand(q * 68, -84, *p, w=30, sleeve=coat, skin=skin, band=None, bend=-q)
def counter(y=640, color='blue', top='black', x0=-50, x1=1970): rect(x0, y, x1 - x0, 24, top); rect(x0, y + 24, x1 - x0, PIC - y - 24, color)
