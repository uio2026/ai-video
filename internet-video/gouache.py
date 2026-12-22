"""Flat paint on paper: shapes drawn by Skia, then the brush, the pigment and the paper added on the graphics card."""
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
C = dict(sky='a9cfd3', dusk='f0c9a0', cream='f4e8cf', white='fbf6ea', paper='efe0c2', ochre='dda544', yellow='f0c13f', orange='e07f3a', brick='b9523b', red='cf3f33', pink='e9a79b', skin='e9b48c', brown='7c4d33', dark='3a2b2b', ink='2a2530', soil='8f6244', soil2='6f4a37', stone='9a9386', olive='8c9348', green='5f8f58', teal='2f7f80', sea='2b7f94', deep='1b4f6d', abyss='143a56', navy='26406b', blue='3f78b5', sand='e8cf98', grey='b9b3a7', plum='6d4a70', lamp='ffe9a8', mint='bfdcc3')
COL = lambda c, a=1.: skia.Color(*(int(C.get(c, c)[i:i + 2], 16) for i in (0, 2, 4)), int(255 * a)); _tf = {}
def tface(n, w=None):
    if (n, w) not in _tf: t = skia.Typeface.MakeFromFile(str(HERE / f'build/fonts/{n}.ttf')); c = skia.FontArguments.VariationPosition.Coordinates([skia.FontArguments.VariationPosition.Coordinate(int.from_bytes(b'wght', 'big'), w)]) if w else None; _tf[n, w] = (t.makeClone(_keep(skia.FontArguments(), c)) if w else t)
    return _tf[n, w]
_k = []
def _keep(a, c): a.setVariationDesignPosition(skia.FontArguments.VariationPosition(c)); _k.append((a, c)); return a
FT = dict(en=('Grandstander', 700), zh=('KuaiLe', None), cap=('Grandstander', 600), capzh=('NotoSansSC', 560))
class Brush:
    def __init__(s, cv): s.c = cv
    def p(s, c, a=1., w=0): q = skia.Paint(AntiAlias=True, Color=COL(c, a)); w and (q.setStyle(skia.Paint.kStroke_Style), q.setStrokeWidth(w), q.setStrokeCap(skia.Paint.kRound_Cap), q.setStrokeJoin(skia.Paint.kRound_Join)); return q
    def box(s, x, y, w, h, c, r=6, a=1., rot=0, line=0):
        if rot: s.c.save(); s.c.rotate(math.degrees(rot), x + w / 2, y + h / 2)
        s.c.drawRoundRect(skia.Rect.MakeXYWH(x, y, w, h), r, r, s.p(c, a, line)); rot and s.c.restore()
    def oval(s, x, y, rx, ry, c, a=1., rot=0., line=0):
        if rot: s.c.save(); s.c.rotate(math.degrees(rot), x, y)
        s.c.drawOval(skia.Rect.MakeLTRB(x - rx, y - ry, x + rx, y + ry), s.p(c, a, line)); rot and s.c.restore()
    def path(s, P, close=False, smooth=False):
        q = skia.Path(); P = [tuple(map(float, v)) for v in P]; q.moveTo(*P[0])
        if smooth: [q.quadTo(*P[i], (P[i][0] + P[i + 1][0]) / 2, (P[i][1] + P[i + 1][1]) / 2) for i in range(1, len(P) - 1)]; q.lineTo(*P[-1])
        else: [q.lineTo(*v) for v in P[1:]]
        close and q.close(); return q
    def poly(s, P, c, a=1., smooth=False): s.c.drawPath(s.path(P, True, smooth), s.p(c, a))
    def line(s, P, c, w=6, a=1., smooth=False): s.c.drawPath(s.path(P, False, smooth), s.p(c, a, w))
    def text(s, tx, x, y, z, c='ink', f='en', an='m', a=1., rot=0.):
        ft = skia.Font(tface(*FT[f]), z); L = ft.measureText(tx); x -= {'l': 0, 'm': L / 2, 'r': L}[an]
        if rot: s.c.save(); s.c.rotate(math.degrees(rot), x + L / 2, y)
        s.c.drawString(tx, x, y, ft, s.p(c, a)); rot and s.c.restore(); return L
    def both(s, en, zh, x, y, z, c='ink', an='m', a=1.): s.text(en, x, y, z, c, 'en', an, a); s.text(zh, x, y + z * .95, z * .8, c, 'zh', an, a)
VS = '#version 330\nout vec2 uv; void main(){ uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2); gl_Position=vec4(uv*2.-1.,0,1); }'
FS = '''#version 330
in vec2 uv; out vec4 o; uniform sampler2D i; uniform float cx,zm,fr,fade; uniform vec2 foc;
float h(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); } float n(vec2 p){ vec2 a=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(a),h(a+vec2(1,0)),f.x),mix(h(a+vec2(0,1)),h(a+vec2(1,1)),f.x),f.y); }
void main(){ vec2 s=vec2(uv.x*1920.,(1.-uv.y)*1080.); vec2 w=(s-foc)/zm+vec2(cx,foc.y); vec2 d=vec2(n(w*.045)-.5,n(w*.045+30.)-.5)*3.6+vec2(n(w*.21)-.5,n(w*.21+9.)-.5)*2.2; vec2 q=vec2(uv.x,1.-uv.y)+d*zm/vec2(1920.,1080.); vec3 c=texture(i,q).rgb; vec2 e=1.6/vec2(1920.,1080.);
 vec3 b=(texture(i,q+vec2(e.x*2.,0.)).rgb+texture(i,q-vec2(e.x*2.,0.)).rgb+texture(i,q+vec2(0.,e.y*2.)).rgb+texture(i,q-vec2(0.,e.y*2.)).rgb)*.25; float ed=dot(abs(c-b),vec3(1.)); c*=1.-.35*min(ed,.5);
 float st=n(vec2(w.x*.012+n(w*.01)*3.,w.y*.16))*.6+n(vec2(w.x*.03,w.y*.40)+7.)*.4; float bl=n(w*.007+3.); float gr=n(w*.62); c*=.90+.13*st+.09*bl+.035*(gr-.5); c=mix(c,c*c*1.05+.02,.10*bl); vec2 v=uv-.5; c*=1.-.30*dot(v,v)*1.7; c*=vec3(1.02,1.,.965); c*=fade; o=vec4(c+(h(s+mod(fr,60.)*3.1)-.5)*.006,1.); }'''
class Stage:
    def __init__(s, w=W, h=H): s.w, s.h = w, h; s.g = g = moderngl.create_standalone_context(); s.p = g.program(vertex_shader=VS, fragment_shader=FS); s.va = g.vertex_array(s.p, []); s.t = g.texture((w, h), 4); s.t.swizzle = 'BGRA'; s.t.repeat_x = s.t.repeat_y = False; s.o = g.texture((w, h), 4); s.f = g.framebuffer([s.o]); s.a = np.zeros((h, w, 4), 'u1')
    def draw(s, fn, cx, zoom=1., foc=(960, 540), fr=0, fade=1.):
        """fn paints the world; cx is the place in the world that stands at the focus."""
        sf = skia.Surface.MakeRasterDirect(skia.ImageInfo.MakeN32Premul(s.w, s.h), s.a); cv = sf.getCanvas(); cv.save(); k = s.w / 1920; cv.scale(k, k); cv.translate(*foc); cv.scale(zoom, zoom); cv.translate(-cx, -foc[1]); fn(Brush(cv), cx - foc[0] / zoom - 60, cx + (1920 - foc[0]) / zoom + 60); cv.restore(); sf.flushAndSubmit(); del cv, sf
        s.t.write(s.a.tobytes()); s.f.use(); s.t.use(0)
        for n, v in dict(i=0, cx=float(cx), zm=float(zoom), fr=float(fr), fade=float(fade), foc=foc).items():
            if n in s.p: s.p[n].value = v
        s.va.render(vertices=3); return np.frombuffer(s.o.read(), 'u1').reshape(s.h, s.w, 4)[::-1].copy()
class Shot:
    def __init__(s, d): s.id, s.start, s.end, s.lines = d['id'], d['start'], d['end'], d['lines']; s.dur = s.end - s.start
    def c(s, l, k=0): return s.lines[l]['caps'][k]['start'] - s.start
    def e(s, l): return s.lines[l]['end'] - s.start
    def w(s, l, word, n=0): return [a for x, a, _ in s.lines[l]['words'] if x.lower().strip('.,?!"') == word.lower()][n] - s.start
_t = None
def timeline():
    global _t
    if _t is None: _t = json.loads((HERE / 'build/timeline.json').read_text('utf8')); _t['S'] = [Shot(d) for d in _t['shots']]
    return _t
_cap = {}
def captions(im, t):
    s = next((s for s in timeline()['S'] if s.start <= t < s.end + .3), None)
    for l in s.lines if s else ():
        for q in l['caps']:
            if not q['start'] < t < q['end']: continue
            a = min((t - q['start']) / .1, (q['end'] - t) / .1, 1); k = q['en'], im.shape[0]
            if k not in _cap:
                if len(_cap) > 6: _cap.clear()
                h, w = im.shape[:2]; z = h / 1080; b = np.zeros((h, w, 4), 'u1'); sf = skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(w, h, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType), b); cv = sf.getCanvas(); B = Brush(cv)
                for tx, f, size, y, c in ((q['en'], 'cap', 39, 985, 'fff8ec'), (q['zh'], 'capzh', 33, 1034, 'f8d482')): L = skia.Font(tface(*FT[f]), size * z).measureText(tx); B.text(tx, w / 2, y * z, size * z * min(1, 1640 * z / L), c, f)
                sf.flushAndSubmit(); del cv, sf, B; o = b.astype('f4'); m = o[..., 3:] / 255; col = o[..., :3] / np.maximum(m, 1e-3); g = m[..., 0]; sh = np.clip(cv2.GaussianBlur(g, (0, 0), 8 * z) * 2.2 + cv2.GaussianBlur(g, (0, 0), 26 * z) * 2.2, 0, .74); _cap[k] = m, col, sh[..., None]
            m, c, sh = _cap[k]; y0 = int(im.shape[0] * .83); x = im[y0:, :, :3].astype('f4') * (1 - sh[y0:] * a); x += (c[y0:] - x) * m[y0:] * a; im[y0:, :, :3] = np.clip(x + .5, 0, 255)
    return im
