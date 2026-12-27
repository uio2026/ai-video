"""Every picture is a knitting chart: drawn by Skia, reduced to 240 x 168 stitches in a few colours of yarn, and knitted by a shader."""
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
C = dict(cream='f3e6cc', white='fbf7ee', red='c8372f', rose='e58a86', pink='f3bdb4', orange='e5813a', gold='e9b23c', yellow='f4d35e', olive='8f9a4a', green='3f8a5b', mint='a9d3b6', teal='2c7f86', sky='9fcbd9', blue='3a6fb0', navy='243b66', plum='6f4272', brown='7a4a30', tan='c99a6b', skin='edbd95', grey='a39d94', dark='4a4348', ink='262329')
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
NX, NY = 240, 168; SS_ = 4      # stitches across and down; Skia draws four times finer
VS = '#version 330\nout vec2 uv; void main(){ uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2); gl_Position=vec4(uv*2.-1.,0,1); }'
FS = """#version 330
in vec2 uv; out vec4 o; uniform sampler2D ch; uniform vec3 view; uniform float fr,fade,wave,T; uniform vec2 res;
float h(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); } float n(vec2 p){ vec2 a=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(a),h(a+vec2(1,0)),f.x),mix(h(a+vec2(0,1)),h(a+vec2(1,1)),f.x),f.y); }
const vec2 N=vec2(240.,168.);
// the height of the yarn at a place given in stitches, and which stitch it belongs to
float knit(vec2 q,out vec2 id,out float al,out float ac){ float best=-1.; id=floor(q); al=0.; ac=0.; vec2 c=floor(q); float u=q.x-c.x-.5; for(int k=-1;k<=1;k++){ float r=c.y+float(k); float v=q.y-r-.5; float jit=(h(vec2(c.x,r))-.5)*.05; float sd=u<0.?-1.:1.; float x=abs(u)-(.255-.20*v)+jit; float y=v/.98; float w=.235*(1.-.35*y*y); float d=1.-(x*x)/(w*w)-y*y*y*y*.9; if(d>0.){ float z=sqrt(d)*.62-.30*v; if(z>best){ best=z; id=vec2(c.x,r); al=y*sd; ac=x/w*sd; } } } return best; }
float H(vec2 q,out vec2 id){ float a,c; float z=knit(q,id,a,c); if(z<-.5) return -.55; float tw=sin((a*3.1+c*1.25)*6.0+h(id)*2.); return z+.055*tw*(1.-c*c)+.03*(n(q*vec2(13.,11.))-.5); }
vec3 one(vec2 px){ vec2 w=(px-vec2(960.,540.))/view.z+view.xy; float big=(n(w*.0042+vec2(0.,T*.05))-.5)*46.+(n(w*.011+9.)-.5)*13.; vec2 q=w/vec2(1920.,1080.)*N; q+=vec2(n(w*.010)-.5,n(w*.010+30.)-.5)*1.1; vec2 id,i2; float e=.045; float z=H(q,id); float zx=H(q+vec2(e,0.),i2),zy=H(q+vec2(0.,e),i2); vec2 g=vec2(zx-z,zy-z)/e*.40; float d=18.; vec2 bg=vec2((n((w+vec2(d,0.))*.0042+vec2(0.,T*.05))-.5)*46.+(n((w+vec2(d,0.))*.011+9.)-.5)*13.-big,(n((w+vec2(0.,d))*.0042+vec2(0.,T*.05))-.5)*46.+(n((w+vec2(0.,d))*.011+9.)-.5)*13.-big)/d*wave; vec3 nn=normalize(vec3(-g-bg*1.5,1.));
 vec3 al=z<-.5?texelFetch(ch,ivec2(clamp(floor(q),vec2(0.),N-1.)),0).rgb*.22:texelFetch(ch,ivec2(clamp(id,vec2(0.),N-1.)),0).rgb; al=pow(al,vec3(2.2)); al*=.86+.26*h(id+3.)*.55+.13*n(q*vec2(30.,7.)); vec3 l=normalize(vec3(-.55,-.62,.62)); float df=max(dot(nn,l),0.); float ao=smoothstep(-.62,.42,z); vec3 c=al*(vec3(2.05,1.90,1.68)*df+vec3(.42,.46,.56))*mix(.16,1.,ao); c+=al*pow(1.-max(nn.z,0.),2.)*.55*vec3(1.1,1.,.9); return c; }
void main(){ vec2 s=vec2(uv.x*1920.,(1.-uv.y)*1080.); vec3 c=vec3(0.); vec2 px=1920./res.x*vec2(1.); for(int i=0;i<6;i++){ vec2 j=vec2(fract(float(i)*.7548+.2)-.5,fract(float(i)*.5698+.1)-.5); c+=one(s+j*px); } c/=6.; float fz=n(s*.75)*n(s*vec2(.09,.6)+5.); c+=c*fz*.10; vec2 v=uv-.5; c*=1.-.62*dot(v,v); c=c*(2.51*c+.03)/(c*(2.43*c+.59)+.14); c=pow(clamp(c,0.,1.),vec3(1./2.2)); o=vec4(c*fade+(h(s+mod(fr,50.)*3.)-.5)*.004,1.); }"""
PAL = np.array([[int(v[i:i + 2], 16) for i in (0, 2, 4)] for v in C.values()], 'u1'); _LAB = cv2.cvtColor(PAL[None].astype('f4') / 255, cv2.COLOR_RGB2LAB)[0]
_q = np.arange(32) * 8 + 4; _G = np.stack(np.meshgrid(_q, _q, _q, indexing='ij'), -1).reshape(1, -1, 3).astype('f4') / 255; LUT = PAL[np.argmin(((cv2.cvtColor(_G, cv2.COLOR_RGB2LAB)[0][:, None] - _LAB[None]) ** 2).sum(-1), 1)].reshape(32, 32, 32, 3)      # the nearest yarn to every colour
class Stage:
    def __init__(s, w=W, h=H): s.w, s.h = w, h; s.g = g = moderngl.create_standalone_context(); s.p = g.program(vertex_shader=VS, fragment_shader=FS); s.va = g.vertex_array(s.p, []); s.t = g.texture((NX, NY), 3); s.t.filter = (moderngl.NEAREST, moderngl.NEAREST); s.o = g.texture((w, h), 4); s.f = g.framebuffer([s.o]); s.a = np.zeros((NY * SS_, NX * SS_, 4), 'u1')
    def chart(s, fn):
        sf = skia.Surface.MakeRasterDirect(skia.ImageInfo.MakeN32Premul(NX * SS_, NY * SS_), s.a); cv = sf.getCanvas(); cv.save(); cv.scale(NX * SS_ / 1920, NY * SS_ / 1080); fn(Brush(cv)); cv.restore(); sf.flushAndSubmit(); del cv, sf; m = s.a.reshape(NY, SS_, NX, SS_, 4)[..., 2::-1].astype('f4').mean((1, 3)).astype('u1') >> 3; return LUT[m[..., 0], m[..., 1], m[..., 2]]
    def draw(s, fn, view=(960, 540, 1.), t=0., fr=0, fade=1., wave=1.):
        s.t.write(s.chart(fn).tobytes()); s.f.use(); s.t.use(0)
        for n, v in dict(ch=0, view=tuple(map(float, view)), fr=float(fr), fade=float(fade), wave=float(wave), T=float(t), res=(float(s.w), float(s.h))).items():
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
