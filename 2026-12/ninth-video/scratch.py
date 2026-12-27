"""Light scratched into black film: lines drawn by Skia, and a shader for the emulsion, the dyes, the glow and the dust."""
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
C = dict(white='fff6e2', amber='ffb545', red='ff4a36', rose='ff8f9c', cyan='58dcea', blue='5b86ff', green='6fe08a', violet='b98aff', gold='ffd970', dim='8a7f70', black='000000', skin='ffd9b0')
COL = lambda c, a=1.: skia.Color(*(int(C.get(c, c)[i:i + 2], 16) for i in (0, 2, 4)), int(255 * a)); _tf = {}
def tface(n, w=None):
    if (n, w) not in _tf: t = skia.Typeface.MakeFromFile(str(HERE / f'build/fonts/{n}.ttf')); c = skia.FontArguments.VariationPosition.Coordinates([skia.FontArguments.VariationPosition.Coordinate(int.from_bytes(b'wght', 'big'), w)]) if w else None; _tf[n, w] = (t.makeClone(_keep(skia.FontArguments(), c)) if w else t)
    return _tf[n, w]
_k = []
def _keep(a, c): a.setVariationDesignPosition(skia.FontArguments.VariationPosition(c)); _k.append((a, c)); return a
FT = dict(en=('RockSalt', None), hand=('ReenieBeanie', None), zh=('LongCang', None), cap=('Vollkorn', 560), capzh=('NotoSansSC', 540))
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
FS = """#version 330
in vec2 uv; out vec4 o; uniform sampler2D ink,glow1,glow2,trk; uniform float fr,fade,amt,strip,shake; uniform vec3 dye1,dye2; uniform vec2 res;
float h(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
float n(vec2 p){ vec2 a=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(a),h(a+vec2(1,0)),f.x),mix(h(a+vec2(0,1)),h(a+vec2(1,1)),f.x),f.y); }
float fbm(vec2 p){ float a=.5,s=0.; for(int i=0;i<4;i++){ s+=a*n(p); p=mat2(1.6,1.2,-1.2,1.6)*p+7.; a*=.5; } return s/.9375; }
void main(){ vec2 s=vec2(uv.x*1920.,(1.-uv.y)*1080.); vec2 weave=(vec2(h(vec2(fr,1.)),h(vec2(fr,2.)))-.5)*vec2(1.6,3.)*(1.+shake*9.); vec2 q=s+weave; vec2 P=vec2(1920.,1080.);
 vec2 e=(vec2(n(q*.11+fr*3.1),n(q*.11+40.+fr*2.7))-.5)*2.6; vec4 L=texture(ink,(q+e)/P); float flake=smoothstep(.16,.40,n(q*vec2(.34,.30)+fr*7.)+.30*n(q*.9)); vec3 line=L.rgb*mix(.62,1.,flake);
 vec3 g=texture(glow1,q/P).rgb*.55+texture(glow2,q/P).rgb*.95;                                       // light spreads inside the emulsion
 float d1=fbm(q*.0021+vec2(fr*.013,3.)),d2=fbm(q*.0026+vec2(20.,-fr*.011)); vec3 dye=dye1*smoothstep(.45,.85,d1)+dye2*smoothstep(.48,.88,d2); dye*=amt*(.75+.5*fbm(q*vec2(.02,.004)));      // dyes brushed on by hand
 vec3 c=vec3(.020,.017,.022)+dye*.42+g*.62+line*1.15;
 float sx=floor(q.x/3.); float vs=step(.9972,h(vec2(sx,floor(fr/5.))))*smoothstep(.3,.7,n(vec2(sx,q.y*.004+fr))); c+=vs*vec3(.20,.19,.15); vec2 dc=floor(q/38.); vec2 dp=vec2(h(dc+fr),h(dc+fr+9.)); float dust=step(.9955,h(dc*1.7+fr*3.3))*smoothstep(3.4,1.2,length((fract(q/38.)-dp)*38.*vec2(1.,.6+dp.x))); c+=dust*.5;
 if(strip>0.){ float x=s.x+weave.x; float in_=step(x,96.); float w=texture(trk,vec2(.5,1.-uv.y)).r; float a=smoothstep(1.6,0.,abs(x-50.)-(1.4+w*40.)); vec3 t=vec3(.012)+vec3(1.,.93,.78)*a*.92; c=mix(c,t,in_); c*=1.-.8*smoothstep(3.,0.,abs(x-99.)); }
 vec2 v=uv-.5; c*=1.-.55*dot(v,v); c=c/(1.+max(c-.75,0.)*.55); c+=(h(s+mod(fr,40.)*3.)-.5)*.010; c*=.985+.03*h(vec2(fr,5.)); o=vec4(pow(clamp(c*fade,0.,1.),vec3(1./1.12)),1.); }"""
class Stage:
    def __init__(s, w=W, h=H):
        s.w, s.h = w, h; s.g = g = moderngl.create_standalone_context(); s.p = g.program(vertex_shader=VS, fragment_shader=FS); s.va = g.vertex_array(s.p, []); s.o = g.texture((w, h), 4); s.f = g.framebuffer([s.o]); s.a = np.zeros((1080, 1920, 4), 'u1'); s.t = [g.texture((1920, 1080), 4), g.texture((480, 270), 3, dtype='f4'), g.texture((240, 135), 3, dtype='f4'), g.texture((1, 1080), 1, dtype='f4')]
        for q in s.t: q.repeat_x = q.repeat_y = False
    def draw(s, fn, track=None, fr=0, fade=1.):
        s.a[:] = 0; sf = skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(1920, 1080, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType), s.a); b = Brush(sf.getCanvas()); b.dye = ('red', 'blue', 0.); b.shake = 0.; fn(b); sf.flushAndSubmit(); dye, shake = b.dye, b.shake; del b, sf
        s.t[0].write(s.a.tobytes()); q = cv2.resize(s.a[..., :3], (480, 270), interpolation=cv2.INTER_AREA).astype('f4') / 255; g1 = cv2.GaussianBlur(q, (0, 0), 2.2); g2 = cv2.GaussianBlur(cv2.resize(q, (240, 135), interpolation=cv2.INTER_AREA), (0, 0), 7); s.t[1].write(g1.tobytes()); s.t[2].write(g2.tobytes()); s.t[3].write((np.zeros(1080, 'f4') if track is None else track.astype('f4')).tobytes()); [q.use(i) for i, q in enumerate(s.t)]
        rgb = lambda c: tuple((int(C[c][i:i + 2], 16) / 255) ** 1.6 for i in (0, 2, 4))
        for k, x in dict(ink=0, glow1=1, glow2=2, trk=3, fr=float(fr), fade=float(fade), amt=float(dye[2]), strip=float(track is not None), shake=float(shake), dye1=rgb(dye[0]), dye2=rgb(dye[1]), res=(float(s.w), float(s.h))).items():
            if k in s.p: s.p[k].value = x
        s.f.use(); s.va.render(vertices=3); return np.frombuffer(s.o.read(), 'u1').reshape(s.h, s.w, 4)[::-1].copy()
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
                for tx, f, size, y, c in ((q['en'], 'cap', 40, 985, 'fff8ec'), (q['zh'], 'capzh', 33, 1034, 'f8d482')): L = skia.Font(tface(*FT[f]), size * z).measureText(tx); B.text(tx, w / 2, y * z, size * z * min(1, 1640 * z / L), c, f)
                sf.flushAndSubmit(); del cv, sf, B; o = b.astype('f4'); m = o[..., 3:] / 255; col = o[..., :3] / np.maximum(m, 1e-3); g = m[..., 0]; sh = np.clip(cv2.GaussianBlur(g, (0, 0), 8 * z) * 2.2 + cv2.GaussianBlur(g, (0, 0), 26 * z) * 2.2, 0, .74); _cap[k] = m, col, sh[..., None]
            m, c, sh = _cap[k]; y0 = int(im.shape[0] * .83); x = im[y0:, :, :3].astype('f4') * (1 - sh[y0:] * a); x += (c[y0:] - x) * m[y0:] * a; im[y0:, :, :3] = np.clip(x + .5, 0, 255)
    return im
