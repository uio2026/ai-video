"""A woodblock press: one block for the black lines, five for the colours, and paper that has seen a few New Years."""
import json, math
from pathlib import Path
import cv2, moderngl, numpy as np, skia
from PIL import Image, ImageDraw, ImageFont
HERE = Path(__file__).resolve().parent; W, H, FPS = 1920, 1080, 30; lerp = lambda a, b, u: a + (b - a) * u
def ss(a, b, x): u = min(max((x - a) / (b - a), 0.), 1.); return u * u * (3 - 2 * u)
def keys(t, *k):
    if t <= k[0][0]: return float(k[0][1])
    for (a, x), (b, y) in zip(k, k[1:]):
        if t <= b: return lerp(x, y, ss(a, b, t))
    return float(k[-1][1])
INKS = ['red', 'yellow', 'green', 'blue', 'pink']; HEX = dict(red='c4322a', yellow='eaa62e', green='4c8c56', blue='2f5c90', pink='ea9d92'); RGB = {k: tuple(int(v[i:i + 2], 16) for i in (0, 2, 4)) for k, v in HEX.items()}
_tf, _k = {}, []
def tface(n, w=None):
    if (n, w) not in _tf:
        t = skia.Typeface.MakeFromFile(str(HERE / f'build/fonts/{n}.ttf'))
        if w: a = skia.FontArguments(); c = skia.FontArguments.VariationPosition.Coordinates([skia.FontArguments.VariationPosition.Coordinate(int.from_bytes(b'wght', 'big'), w)]); a.setVariationDesignPosition(skia.FontArguments.VariationPosition(c)); _k.append((a, c)); t = t.makeClone(a)
        _tf[n, w] = t
    return _tf[n, w]
FT = dict(en=('Fell', None), sc=('FellSC', None), zh=('NotoSerifSC', 850), cap=('Vollkorn', 520), capzh=('NotoSerifSC', 640))
class Block:
    """Draws on two sheets at once: flat colours (c) and black lines (k). A new shape hides the lines that lie under it."""
    def __init__(s, c, k): s.c, s.k = c, k; s.box_ = True
    def at(s, x=0, y=0, sx=1., sy=None, rot=0.):
        for q in (s.c, s.k): q.save(); q.translate(x, y); q.rotate(math.degrees(rot)); q.scale(sx, sx if sy is None else sy)
        return s
    def __enter__(s): return s
    def __exit__(s, *a): s.c.restore(); s.k.restore()
    def path(s, P, close=True, smooth=True):
        if isinstance(P, skia.Path): return P
        q = skia.Path(); P = [tuple(map(float, v)) for v in P]
        if smooth and close and len(P) > 3:
            m = lambda a, b: ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); q.moveTo(*m(P[-1], P[0])); [q.quadTo(*P[i], *m(P[i], P[(i + 1) % len(P)])) for i in range(len(P))]; q.close(); return q
        q.moveTo(*P[0])
        if smooth and len(P) > 2: [q.quadTo(*P[i], (P[i][0] + P[i + 1][0]) / 2, (P[i][1] + P[i + 1][1]) / 2) for i in range(1, len(P) - 1)]; q.lineTo(*P[-1])
        else: [q.lineTo(*v) for v in P[1:]]
        close and q.close(); return q
    def _pen(s, w): return skia.Paint(AntiAlias=True, Color=skia.ColorBLACK, Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join)
    def shape(s, P, col=None, w=5., smooth=True):
        q = s.path(P, True, smooth); clr = skia.Paint(AntiAlias=True, BlendMode=skia.BlendMode.kClear); s.k.drawPath(q, clr)
        s.c.drawPath(q, clr if col is None else skia.Paint(AntiAlias=True, Color=skia.Color(*RGB[col]))); w and s.k.drawPath(q, s._pen(w))
    def ink(s, P, w=4., smooth=True, close=False): s.k.drawPath(s.path(P, close, smooth), s._pen(w))
    def solid(s, P, smooth=True): s.k.drawPath(s.path(P, True, smooth), skia.Paint(AntiAlias=True, Color=skia.ColorBLACK))
    def tint(s, P, col, smooth=True): s.c.drawPath(s.path(P, True, smooth), skia.Paint(AntiAlias=True, Color=skia.Color(*RGB[col])))
    def oval(s, x, y, rx, ry=None, col=None, w=5., rot=0., solid=False):
        ry = rx if ry is None else ry; q = skia.Path(); q.addOval(skia.Rect.MakeLTRB(-rx, -ry, rx, ry)); m = skia.Matrix(); m.setRotate(math.degrees(rot)); m.postTranslate(x, y); q.transform(m); s.solid(q) if solid else s.shape(q, col, w)
    def rect(s, x, y, w_, h_, col=None, w=5., r=0): q = skia.Path(); q.addRoundRect(skia.Rect.MakeXYWH(x, y, w_, h_), r, r); s.shape(q, col, w)
    def text(s, tx, x, y, z, f='zh', an='m', col=None, rot=0.):
        """Letters are cut in the black block, or in a colour, or left bare (col='paper')."""
        ft = skia.Font(tface(*FT[f]), z); L = ft.measureText(tx); x -= {'l': 0, 'm': L / 2, 'r': L}[an]; clr = skia.Paint(AntiAlias=True, BlendMode=skia.BlendMode.kClear); cs = [(s.k, skia.Paint(AntiAlias=True, Color=skia.ColorBLACK))] if col is None else [(s.c, clr), (s.k, clr)] if col == 'paper' else [(s.k, clr), (s.c, skia.Paint(AntiAlias=True, Color=skia.Color(*RGB[col])))]
        for c, p in cs: c.save(); rot and c.rotate(math.degrees(rot), x + L / 2, y); c.drawString(tx, x, y, ft, p); c.restore()
        return L
    def label(s, zh, en, x, y, col='red', k=1.):
        """A name on a strip, as old prints have it: the characters run down, the English lies under them."""
        n = len(zh); w, h = 62 * k, (n * 52 + 22) * k; s.rect(x - w / 2, y, w, h, col, 4 * k); s.rect(x - w / 2 + 6 * k, y + 6 * k, w - 12 * k, h - 12 * k, col, 2 * k); [s.text(c, x, y + (56 + 52 * i) * k, 45 * k, 'zh', col='paper') for i, c in enumerate(zh)]
        if en: z = 31 * k; L = skia.Font(tface(*FT['en']), z).measureText(en) + 26 * k; s.rect(x - L / 2, y + h + 6 * k, L, 40 * k, None, 3 * k); s.text(en, x, y + h + 36 * k, z, 'en')
    def seal(s, n, x, y, en=None, k=1., zh=None):
        """The stamp that counts the ordeals."""
        s.rect(x - 86 * k, y - 86 * k, 172 * k, 172 * k, None, 0, 16 * k); s.rect(x - 78 * k, y - 78 * k, 156 * k, 156 * k, 'red', 0, 14 * k); s.rect(x - 66 * k, y - 66 * k, 132 * k, 132 * k, 'red', 0); s.text(str(n), x, y + 31 * k, 82 * k, 'zh', col='paper'); s.text(zh or '难', x, y - 40 * k, 34 * k, 'zh', col='paper'); s.text(en or 'ordeal', x, y + 62 * k, 30 * k, 'en', col='paper')
VS = '#version 330\nout vec2 uv; void main(){ uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2); gl_Position=vec4(uv*2.-1.,0,1); }'
FS = """#version 330
in vec2 uv; out vec4 o; uniform sampler2D col,key; uniform vec3 pal[5]; uniform vec2 off[5]; uniform float on_[5]; uniform float fr,fade,seed,frame; uniform vec2 res;
float h(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
float n(vec2 p){ vec2 a=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(a),h(a+vec2(1,0)),f.x),mix(h(a+vec2(0,1)),h(a+vec2(1,1)),f.x),f.y); }
float fbm(vec2 p){ return n(p)*.5+n(p*2.1+7.)*.27+n(p*4.3+3.)*.15+n(p*8.9)*.08; }
float cov(int i,vec2 q){ vec4 c=texture(col,q); return c.a*(1.-smoothstep(.10,.30,distance(c.rgb/max(c.a,.01),pal[i]))); }
void main(){ vec2 s=vec2(uv.x*1920.,(1.-uv.y)*1080.),P=vec2(1920.,1080.); vec3 paper=vec3(.945,.875,.735); paper*=.955+.06*fbm(s*.004+2.)+.025*(n(s*vec2(.9,.07))-.5)+.03*(n(s*vec2(.05,.8)+9.)-.5)+.02*(h(floor(s))-.5);
 vec2 e=abs(s-P*.5)/P*2.; paper*=1.-.13*smoothstep(.80,1.05,max(e.x,e.y)+.06*fbm(s*.006)); float fleck=step(.9988,h(floor(s/3.)+3.)); paper*=1.-.18*fleck; vec3 c=paper;
 bool inside=s.y<930.; 
 for(int i=0;i<5;i++){ if(on_[i]<=0.) continue; vec2 w=(vec2(n(s*.05+float(i)*9.),n(s*.05+float(i)*9.+40.))-.5)*2.2; vec2 q=(s+off[i]+w)/P; float a=cov(i,q); if(a<=.003) continue; vec2 u=2.2/P; float b=(cov(i,q+vec2(u.x,0))+cov(i,q-vec2(u.x,0))+cov(i,q+vec2(0,u.y))+cov(i,q-vec2(0,u.y)))*.25; float rim=clamp((a-b)*2.,0.,1.);
  float grain=.5+.5*sin((s.y+14.*fbm(s*vec2(.0016,.012)+float(i)*5.))*.52); float m=fbm(s*.030+float(i)*17.+seed); float salt=n(s*.55+float(i)*31.+seed); float ink=.80+.16*m+.05*grain; ink*=1.-.75*smoothstep(.70,.92,salt*.72+.42*(1.-m)); ink=clamp(ink+rim*.20,0.,1.); c*=mix(vec3(1.),pal[i]/vec3(.945,.875,.735)*1.02,a*ink*on_[i]); }
 vec2 w=(vec2(n(s*.09+3.),n(s*.09+50.))-.5)*2.4; float k=texture(key,(s+w)/P).a; float dry=smoothstep(.78,.95,n(s*.42+seed*3.)*.75+.35*n(s*.045+9.)); c=mix(c,vec3(.115,.095,.085),k*(.95-.55*dry));
 c*=mix(vec3(0.),vec3(1.),fade); o=vec4(c+(h(s+mod(frame,50.)*2.7)-.5)*.004,1.); }"""
class Stage:
    def __init__(s, w=W, h=H):
        s.w, s.h = w, h; s.g = g = moderngl.create_standalone_context(); s.p = g.program(vertex_shader=VS, fragment_shader=FS); s.va = g.vertex_array(s.p, []); s.o = g.texture((w, h), 4); s.f = g.framebuffer([s.o]); s.a = [np.zeros((1080, 1920, 4), 'u1') for _ in '12']; s.t = [g.texture((1920, 1080), 4) for _ in '12']
        for q in s.t: q.repeat_x = q.repeat_y = False
    def draw(s, fn, fr=0, fade=1., seed=0):
        S_ = []
        for a in s.a: a[:] = 0; S_.append(skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(1920, 1080, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType), a))
        b = Block(S_[0].getCanvas(), S_[1].getCanvas()); b.plates = (1,) * 5; b.slip = 1.
        for q in (b.c, b.k): q.save(); q.clipRect(skia.Rect.MakeLTRB(44, 40, 1876, 922))
        fn(b); b.c.restore(); b.k.restore(); b.k.drawRect(skia.Rect.MakeLTRB(44, 40, 1876, 922), b._pen(7)); b.k.drawRect(skia.Rect.MakeLTRB(33, 29, 1887, 933), b._pen(2.5)); plates, slip = b.plates, b.slip; [q.flushAndSubmit() for q in S_]; del b, S_
        [t.write(a.tobytes()) for t, a in zip(s.t, s.a)]; [t.use(i) for i, t in enumerate(s.t)]; R = np.random.default_rng([seed, 5]); J = np.random.default_rng([seed, fr, 6]); off = (R.uniform(-1, 1, (5, 2)) * 3.6 + J.normal(0, .45, (5, 2))) * slip
        for k, x in dict(col=0, key=1, fade=float(fade), seed=float(seed % 17), frame=float(fr), res=(float(s.w), float(s.h))).items():
            if k in s.p: s.p[k].value = x
        s.p['pal'].write(np.array([RGB[i] for i in INKS], 'f4').__truediv__(255).astype('f4').tobytes()); s.p['off'].write(off.astype('f4').tobytes()); s.p['on_'].write(np.array(plates, 'f4').tobytes())
        s.f.use(); s.va.render(vertices=3); return np.frombuffer(s.o.read(), 'u1').reshape(s.h, s.w, 4)[::-1].copy()
class Shot:
    def __init__(s, d): s.id, s.start, s.end, s.lines = d['id'], d['start'], d['end'], d['lines']; s.dur = s.end - s.start
    def c(s, l, k=0): return s.lines[l]['caps'][k]['start'] - s.start
    def e(s, l): return s.lines[l]['end'] - s.start
    def w(s, l, word): i = s.lines[l]['text'].index(word); return s.lines[l]['chars'][i] - s.start
    def talk(s, t, who):
        """How far the mouth of somebody is open."""
        return next((.35 + .65 * abs(math.sin(t * 17)) for l in s.lines if l['who'] == who and l['start'] - s.start < t < l['end'] - s.start), 0.)
_t = None
def timeline():
    global _t
    if _t is None: _t = json.loads((HERE / 'build/timeline.json').read_text('utf8')); _t['S'] = [Shot(d) for d in _t['shots']]
    return _t
_cap = {}
def captions(im, t):
    """The words stand in the margin under the picture, where a printer would put them."""
    s = next((s for s in timeline()['S'] if s.start <= t < s.end + .3), None)
    for l in s.lines if s else ():
        for q in l['caps']:
            if not q['start'] < t < q['end']: continue
            a = min((t - q['start']) / .1, (q['end'] - t) / .1, 1); k = q['zh'] + q['en'], im.shape[0]
            if k not in _cap:
                if len(_cap) > 6: _cap.clear()
                h, w = im.shape[:2]; z = h / 1080; b = np.zeros((h, w, 4), 'u1'); sf = skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(w, h, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType), b); cv = sf.getCanvas()
                for tx, f, size, y, c in ((q['zh'], 'capzh', 44, 990, (30, 22, 20)), (q['en'], 'cap', 38, 1044, (140, 30, 24))): ft = skia.Font(tface(*FT[f]), size * z); L = ft.measureText(tx); ft.setSize(size * z * min(1, 1780 * z / L)); L = ft.measureText(tx); cv.drawString(tx, (w - L) / 2, y * z, ft, skia.Paint(AntiAlias=True, Color=skia.Color(*c)))
                sf.flushAndSubmit(); del cv, sf; o = b.astype('f4'); m = o[..., 3:] / 255; _cap[k] = m, o[..., :3] / np.maximum(m, 1e-3)
            m, c = _cap[k]; y0 = int(im.shape[0] * .87); x = im[y0:, :, :3].astype('f4'); x += (c[y0:] - x) * m[y0:] * a; im[y0:, :, :3] = np.clip(x + .5, 0, 255)
    return im
