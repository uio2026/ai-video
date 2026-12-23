"""Pen, ink and paper. Some of it is printed on the page. What gets up from the page stands on a layer of its own and throws a shadow."""
import json, math
from pathlib import Path
import cv2, moderngl, numpy as np, skia
from PIL import Image
HERE = Path(__file__).resolve().parent; W, H, FPS = 1920, 1080, 30; lerp = lambda a, b, u: a + (b - a) * u; pi = math.pi; sin, cos = math.sin, math.cos
def ss(a, b, x): u = min(max((x - a) / (b - a), 0.), 1.); return u * u * (3 - 2 * u)
hop = lambda u: max(sin(pi * min(max(u, 0), 1)), 0); r_ = lambda *a: np.random.default_rng([abs(int(v)) % 99991 for v in a])
C = dict(ink='17130f', rust='b2401f', white='fbf5e6', grey='77706a', pale='cfc4ae', paper='f4ead2'); RGB = {k: tuple(int(v[i:i + 2], 16) for i in (0, 2, 4)) for k, v in C.items()}; _tf, _k = {}, []
def tface(n, w=None):
    if (n, w) not in _tf:
        t = skia.Typeface.MakeFromFile(str(HERE / f'build/fonts/{n}.ttf'))
        if w: a = skia.FontArguments(); c = skia.FontArguments.VariationPosition.Coordinates([skia.FontArguments.VariationPosition.Coordinate(int.from_bytes(b'wght', 'big'), w)]); a.setVariationDesignPosition(skia.FontArguments.VariationPosition(c)); _k.append((a, c)); t = t.makeClone(a)
        _tf[n, w] = t
    return _tf[n, w]
FT = dict(rm=('Fell', None), it=('FellItalic', None), sc=('FellSC', None), zh=('MaShan', None), hand=('Reenie', None), cap=('Vollkorn', 560), capzh=('NotoSerifSC', 640))
def curve(P, n=None, close=False, k=1.):
    """A smooth line through the points, evenly spaced along its length."""
    P = np.asarray(P, float)
    if len(P) == 2: m = n or max(int(np.hypot(*(P[1] - P[0])) / 14), 3); return P[0] + (P[1] - P[0]) * np.linspace(0, 1, m)[:, None]
    Q = np.concatenate([P[-1:], P, P[:2]]) if close else np.concatenate([[2 * P[0] - P[1]], P, [2 * P[-1] - P[-2]]]); u = np.linspace(0, 1, 9)[:-1, None]; o = [.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u ** 2 + (3 * b - a - 3 * c + d) * u ** 3) for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:])]; X = np.concatenate(o + [P[:1] if close else P[-1:]]); L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(X, axis=0).T))]); m = n or int(min(max(L[-1] * k / 7, 14), 170)); s = np.linspace(0, L[-1], m); return np.stack([np.interp(s, L, X[:, 0]), np.interp(s, L, X[:, 1])], 1)
_N = np.random.default_rng(77).normal(0, 1, (4096,)); _S = np.convolve(_N, [.1, .25, .3, .25, .1], 'same')
class Sheet:
    """page: printed or drawn on the paper. up: has got up. The same tools work on both; use on('up') or on('page')."""
    def __init__(s, page, up, t): s.page, s.stand, s.t = page, up, t; s.c = page; s.i = 0; s.boil = int(t * 7) % 5; s.k = 1.; s.lift = 1.; s.dark = 0.; s.seq = None; s.a = 1.; s.wob = 1.
    def on(s, w): s.c = s.stand if w == 'up' else s.page; return s
    def at(s, x=0, y=0, k=1., sy=None, rot=0.): s.c.save(); s.c.translate(x, y); s.c.rotate(math.degrees(rot)); s.c.scale(k, abs(k) if sy is None else sy); s._st = getattr(s, '_st', []) + [(s.c, s.k)]; s.k *= abs(k); return s
    def __enter__(s): return s
    def __exit__(s, *a): c, k = s._st.pop(); c.restore(); s.k = k
    def drawn(s, t0, dt=.03, dur=.35): s.seq = [t0, dt, dur]; return s
    def done(s): s.seq = None; return s
    def col(s, c, a=1.): return skia.Color(*(RGB[c] if isinstance(c, str) else c), int(255 * min(max(a * s.a, 0), 1)))
    def path(s, P, close=True, smooth=True):
        if isinstance(P, skia.Path): return P
        X = curve(P, close=close, k=s.k) if smooth and len(P) > 2 else np.asarray(P, float); q = skia.Path(); q.addPoly([skia.Point(float(x), float(y)) for x, y in X], close); return q
    def pen(s, P, w=3.2, c='ink', smooth=True, close=False, a=1., u=1., taper=1., n=None):
        """One stroke: it swells in the middle, trembles a little, and is drawn anew seven times a second."""
        s.i += 1
        if s.seq: u = min(u, min(max((s.t - s.seq[0]) / s.seq[2], 0), 1)); s.seq[0] += s.seq[1]
        if u <= 0: return
        X = curve(P, n, close, s.k) if smooth else np.concatenate([curve(np.array([p, q])) for p, q in zip(P, P[1:])]); m = len(X)
        if u < 1: m = max(int(m * u), 2); X = X[:m]
        j = (s.i * 131 + s.boil * 997) % 3700; j2 = (s.i * 131) % 3700; am = .75 * s.wob / max(s.k, .3); v = np.linspace(0, 1, m); X = X + np.stack([np.interp(v * m / 5, np.arange(180), _S[j:j + 180]), np.interp(v * m / 5, np.arange(180), _S[j + 9:j + 189])], 1) * am; T = np.gradient(X, axis=0); T /= np.hypot(*T.T)[:, None] + 1e-9; N = np.stack([-T[:, 1], T[:, 0]], 1); prof = (1 - taper) + taper * np.clip(np.sin(pi * np.clip(v, .015, .985)), 0, 1) ** .45 if not close else np.ones(m); wd = w * .5 * prof * (1 + .22 * np.interp(v * m / 7, np.arange(180), _S[j2 + 20:j2 + 200])); wd = np.maximum(wd, .35 / max(s.k, .3)); A = np.concatenate([X + N * wd[:, None], (X - N * wd[:, None])[::-1]]); q = skia.Path(); q.addPoly([skia.Point(float(x), float(y)) for x, y in A], True); s.c.drawPath(q, skia.Paint(AntiAlias=True, Color=s.col(c, a)))
    def fill(s, P, c='white', a=1., smooth=True, close=True): s.c.drawPath(s.path(P, True, smooth), skia.Paint(AntiAlias=True, Color=s.col(c, a)))
    def shape(s, P, w=3.2, c='white', smooth=True, line='ink'):
        """Paper cut out and inked round the edge."""
        if s.seq and s.t < s.seq[0]: s.seq[0] += s.seq[1]; s.i += 1; return
        s.fill(P, c, smooth=smooth); s.pen(P if smooth else list(P) + [P[0]], w, line, smooth, smooth, taper=.0 if smooth else .3)
    def hatch(s, P, ang=.8, gap=9., w=1.6, c='ink', cross=False, a=1., smooth=True, u=1., inset=0.):
        """Lines of shade across a shape."""
        q = s.path(P, True, smooth); b = q.getBounds(); r = math.hypot(b.width(), b.height()) / 2 + 4; cx, cy = b.centerX(), b.centerY(); s.c.save(); s.c.clipPath(q, skia.ClipOp.kIntersect, True)
        for an in ((ang, ang + 1.15) if cross else (ang,)):
            d, m = np.array([cos(an), sin(an)]), np.array([-sin(an), cos(an)]); n = int(r / gap)
            for i in range(-n, n + 1): g = _N[(s.i * 7 + i * 13) % 4000]; o = np.array([cx, cy]) + m * (i * gap + g * gap * .14); L = r * (1 + .0 * g); s.pen([o - d * L, o + m * g * 1.2, o + d * L], w, c, a=a, u=u, n=9)
        s.c.restore()
    def scrib(s, P, w=2.2, c='ink', turns=9, amp=1., a=1.):
        """A scribble along a line: hair, tails, smoke, bushes."""
        X = curve(P, turns * 8); T = np.gradient(X, axis=0); T /= np.hypot(*T.T)[:, None] + 1e-9; N = np.stack([-T[:, 1], T[:, 0]], 1); q = np.linspace(0, turns * 2 * pi, len(X)); s.pen(X + N * (np.sin(q) * amp)[:, None] + T * (np.cos(q) * amp * .8)[:, None], w, c, a=a, n=len(X))
    def oval(s, x, y, rx, ry=None, a0=0., n=14): ry = ry or rx; return [(x + rx * cos(q + a0), y + ry * sin(q + a0)) for q in np.linspace(0, 2 * pi, n + 1)[:-1]]
    def dot(s, x, y, r, c='ink'): s.c.drawCircle(x, y, r, skia.Paint(AntiAlias=True, Color=s.col(c)))
    def text(s, tx, x, y, z, c='ink', f='rm', a=1., an='m', rot=0., halo=None):
        ft = skia.Font(tface(*FT[f]), z); assert 0 not in ft.textToGlyphs(tx), (tx, f); L = ft.measureText(tx); x -= {'l': 0, 'm': L / 2, 'r': L}[an]; s.c.save(); rot and s.c.rotate(math.degrees(rot), x + L / 2, y)
        if halo: s.c.drawString(tx, x, y, ft, skia.Paint(AntiAlias=True, Color=s.col(halo, a), Style=skia.Paint.kStroke_Style, StrokeWidth=z * .22, StrokeJoin=skia.Paint.kRound_Join))
        s.c.drawString(tx, x, y, ft, skia.Paint(AntiAlias=True, Color=s.col(c, a))); s.c.restore(); return L
    def printed(s, lines, x, y, w, z=30, lead=38, c='ink', a=1., bend=None, wave=None, f='rm'):
        """Lines of print, set to the full width. bend(x, y) lifts the letters, so that a paragraph can be a landscape."""
        ft = skia.Font(tface(*FT[f]), z); p = skia.Paint(AntiAlias=True, Color=s.col(c, a))
        for i, tx in enumerate(lines):
            W_ = ft.getWidths(ft.textToGlyphs(tx)); sp = (w - sum(W_)) / max(tx.count(' '), 1); X = x; Y = y + i * lead
            if bend is None and abs(sp) < 60:
                for word in tx.split(' '): s.c.drawString(word, X, Y, ft, p); X += ft.measureText(word) + ft.measureText(' ') + sp
                continue
            for ch, cw in zip(tx, W_):
                if ch != ' ': d, r = bend(X + cw / 2, Y); s.c.save(); s.c.translate(X + cw / 2, Y + d); s.c.rotate(math.degrees(r)); s.c.drawString(ch, -cw / 2, 0, ft, p); s.c.restore()
                X += cw + (sp if ch == ' ' else 0)
VS = '#version 330\nout vec2 uv; void main(){ uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2); gl_Position=vec4(uv*2.-1.,0,1); }'
BL = '#version 330\nin vec2 uv; out vec4 o; uniform sampler2D i; uniform vec2 d; void main(){ vec4 c=vec4(0); float w=0.; for(int k=-10;k<=10;k++){ float g=exp(-float(k*k)/36.); c+=texture(i,uv+d*float(k))*g; w+=g; } o=c/w; }'
FS = """#version 330
in vec2 uv; out vec4 o; uniform sampler2D pg,up,b1,b2; uniform float fr,fade,lift,dark; uniform vec2 res;
float h(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); } float n(vec2 p){ vec2 a=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(a),h(a+vec2(1,0)),f.x),mix(h(a+vec2(0,1)),h(a+vec2(1,1)),f.x),f.y); } float fbm(vec2 p){ return n(p)*.5+n(p*2.1+7.)*.27+n(p*4.3+3.)*.15+n(p*8.6)*.08; }
void main(){ vec2 s=vec2(uv.x,1.-uv.y)*res; vec2 t=vec2(uv.x,1.-uv.y); float f=fbm(s*.006),g=fbm(s*.05+9.); vec3 pap=vec3(1.02,.990,.915)*(1.-.075*f-.045*g); pap*=1.-.025*smoothstep(.5,.95,n(vec2(s.x*.35,s.y*.045)))-.02*sin(s.x*.32); vec2 e=uv-.5; float ed=min(min(s.x,res.x-s.x),min(s.y,res.y-s.y)); pap=mix(pap,pap*vec3(.84,.72,.54),exp(-ed/60.)*(.25+.5*fbm(s*.012+4.))); pap*=1.-.30*dot(e,e); pap=mix(pap,pap*vec3(.9,.8,.62),smoothstep(.80,.90,n(s*.018+5.))*.22);
 vec4 a=texture(pg,t); float bleed=.92+.16*n(s*.8)-.05*n(s*3.); vec3 ic=a.rgb/max(a.a,.004); vec3 c=mix(pap,ic*pap*1.08,clamp(a.a*bleed,0.,1.));
 float sh=texture(b1,t-vec2(12.,15.)*lift/res).a*.36+texture(b2,t-vec2(34.,40.)*lift/res).a*.34; vec4 b=texture(up,t); c*=1.-sh*(1.-b.a)*vec3(.80,.88,1.); vec3 uc=b.rgb/max(b.a,.004); vec3 q=uc*mix(pap*1.05,vec3(1.),.35); c=mix(c,q,b.a);
 c=mix(c,c*vec3(.30,.27,.26)+vec3(.0,.0,.01),dark*(.55+.9*clamp(length((uv-vec2(.5,.46))*vec2(1.5,1.7))-.12,0.,1.))); c*=fade; o=vec4(c+(h(s+mod(fr,40.)*1.9)-.5)*.012,1.); }"""
class Stage:
    def __init__(s, w=W, h=H, pw=1920, ph=1080):
        s.w, s.h, s.pw, s.ph = w, h, pw, ph; s.g = g = moderngl.create_standalone_context(); P = lambda f: g.program(vertex_shader=VS, fragment_shader=f); s.bl, s.fs = P(BL), P(FS); s.q = {p: g.vertex_array(p, []) for p in (s.bl, s.fs)}; s.a = [np.zeros((ph, pw, 4), 'u1') for _ in '12']; s.t = [g.texture((pw, ph), 4) for _ in '12']; T = lambda k: g.texture((pw // k, ph // k), 4, dtype='f2'); s.b1, s.b2 = (T(4), T(4)), (T(10), T(10)); s.o = g.texture((w, h), 4); s.F = {t: g.framebuffer([t]) for t in (*s.b1, *s.b2, s.o)}
        for t in (*s.t, *s.b1, *s.b2): t.repeat_x = t.repeat_y = False
    def draw(s, fn, fr=0, fade=1., t=0.):
        S_ = []
        for a in s.a: a[:] = 0; S_.append(skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(s.pw, s.ph, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType), a))
        b = Sheet(S_[0].getCanvas(), S_[1].getCanvas(), t); fn(b); lift, dark = b.lift, b.dark; [q.flushAndSubmit() for q in S_]; del b, S_; [x.write(a.tobytes()) for x, a in zip(s.t, s.a)]
        for (x, y), m, src in ((s.b1, 2.2, s.t[1]), (s.b2, 6.5, s.t[1])):
            for to, fm, d in ((x, src, (m / s.pw, 0.)), (y, x, (0., m / s.ph))): s.F[to].use(); fm.use(0); s.bl['i'].value = 0; s.bl['d'].value = d; s.q[s.bl].render(vertices=3)
        s.F[s.o].use(); [x.use(i) for i, x in enumerate((*s.t, s.b1[1], s.b2[1]))]
        for k, v in dict(pg=0, up=1, b1=2, b2=3, fr=float(fr % 4096), fade=float(fade), lift=float(lift), dark=float(dark), res=(float(s.pw), float(s.ph))).items():
            if k in s.fs: s.fs[k].value = v
        s.q[s.fs].render(vertices=3); im = np.frombuffer(s.F[s.o].read(components=4), 'u1').reshape(s.h, s.w, 4)[::-1].copy(); return im
class Shot:
    def __init__(s, d): s.id, s.start, s.end, s.lines = d['id'], d['start'], d['end'], d['lines']; s.dur = s.end - s.start
    def c(s, l, k=0): return s.lines[l]['caps'][k]['start'] - s.start
    def e(s, l): return s.lines[l]['end'] - s.start
    def has(s, l, word): return any(x.lower().strip('.,?!":') == word.lower() for x, _, _ in s.lines[l]['words'])
    def w(s, l, word, n=0): return [a for x, a, _ in s.lines[l]['words'] if x.lower().strip('.,?!":') == word.lower()][n] - s.start
_t = None
def timeline():
    global _t
    if _t is None: _t = json.loads((HERE / 'build/timeline.json').read_text('utf8')); _t['S'] = [Shot(d) for d in _t['shots']]
    return _t
_cap = {}; NIGHT = {('false', 0), ('hand', 0), ('devils', 0), ('devils', 1), ('devils', 2), ('death', 1), ('death', 2), ('pen', 0), ('pen', 1)}
def captions(im, t):
    s = next((s for s in timeline()['S'] if s.start <= t < s.end + .3), None)
    for li, l in enumerate(s.lines if s else ()):
        nt = (s.id, li) in NIGHT
        for q in l['caps']:
            if not q['start'] < t < q['end']: continue
            a = min((t - q['start']) / .1, (q['end'] - t) / .1, 1); k = q['en'], im.shape[0]
            if k not in _cap:
                if len(_cap) > 6: _cap.clear()
                h, w = im.shape[:2]; z = h / 1080; b = np.zeros((h, w, 4), 'u1'); sf = skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(w, h, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType), b); cv = sf.getCanvas()
                for tx, f, size, y, c in ((q['en'], 'cap', 42, 976, (26, 20, 16) if not nt else (252, 244, 224)), (q['zh'], 'capzh', 34, 1030, (158, 52, 24) if not nt else (238, 176, 128))): ft = skia.Font(tface(*FT[f]), size * z); L = ft.measureText(tx); ft.setSize(size * z * min(1, 1740 * z / L)); L = ft.measureText(tx); cv.drawString(tx, (w - L) / 2, y * z, ft, skia.Paint(AntiAlias=True, Color=skia.Color(*c)))
                sf.flushAndSubmit(); del cv, sf; o = b.astype('f4'); m = o[..., 3:] / 255; g = m[..., 0]; sh = np.clip(cv2.GaussianBlur(g, (0, 0), 9 * z) * 2.4 + cv2.GaussianBlur(g, (0, 0), 24 * z) * 1.6, 0, .93); _cap[k] = m, o[..., :3] / np.maximum(m, 1e-3), sh[..., None]
            m, c, sh = _cap[k]; y0 = int(im.shape[0] * .83); x = im[y0:, :, :3].astype('f4'); x += (np.array([246, 238, 218]) if not nt else np.array([34, 28, 26])) * 0 + ((np.array([246, 238, 218]) if not nt else np.array([34, 28, 26])) - x) * sh[y0:] * a * (1 if not nt else .8); x += (c[y0:] - x) * m[y0:] * a; im[y0:, :, :3] = np.clip(x + .5, 0, 255)
    return im
