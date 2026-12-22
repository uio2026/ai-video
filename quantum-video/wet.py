"""Watercolour: washes and pen lines drawn by Skia, waves from waves.py, and a shader that lets the paint run, pool and dry on rough paper."""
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
C = dict(paper='f7f1e4', white='ffffff', ink='1f2a44', indigo='4a6396', blue='7fa8d2', sky='c5dcec', teal='6fb0ad', mint='c4e0d2', sap='a3b56a', ochre='e6b757', sun='f8dc8c', orange='ec9a56', ginger='eda35f', red='d8604f', rose='eba9a0', violet='a088b8', brown='a87c5c', skin='f6d3b6', grey='bdbcbd', dark='5b6072', night='53648a')
COL = lambda c, a=1.: skia.Color(*(int(C.get(c, c)[i:i + 2], 16) for i in (0, 2, 4)), int(255 * a)); _tf = {}
def tface(n, w=None):
    if (n, w) not in _tf: t = skia.Typeface.MakeFromFile(str(HERE / f'build/fonts/{n}.ttf')); c = skia.FontArguments.VariationPosition.Coordinates([skia.FontArguments.VariationPosition.Coordinate(int.from_bytes(b'wght', 'big'), w)]) if w else None; _tf[n, w] = (t.makeClone(_keep(skia.FontArguments(), c)) if w else t)
    return _tf[n, w]
_k = []
def _keep(a, c): a.setVariationDesignPosition(skia.FontArguments.VariationPosition(c)); _k.append((a, c)); return a
FT = dict(en=('CaveatBrush', None), zh=('MaShanZheng', None), cap=('Alegreya', 640), capzh=('NotoSansSC', 560))
class Brush:
    def __init__(s, cv, mode=None): s.c = cv; s.m = mode
    def p(s, c, a=1., w=0): q = skia.Paint(AntiAlias=True, Color=COL(c, a)); s.m is not None and q.setBlendMode(s.m); w and (q.setStyle(skia.Paint.kStroke_Style), q.setStrokeWidth(w), q.setStrokeCap(skia.Paint.kRound_Cap), q.setStrokeJoin(skia.Paint.kRound_Join)); return q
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
VS = '#version 430\nout vec2 uv; void main(){ uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2); gl_Position=vec4(uv*2.-1.,0,1); }'
FS = """#version 430
in vec2 uv; out vec4 o; layout(binding=0) uniform sampler2D wash; layout(binding=1) uniform sampler2D pen; layout(binding=2) uniform sampler2D wav; layout(binding=3) uniform sampler2D dry;
uniform vec3 view; uniform vec4 at; uniform float fr,fade,rev,gain,wet,seed; uniform vec2 res; uniform vec3 pa,pb;
float h(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
float n(vec2 p){ vec2 a=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(a),h(a+vec2(1,0)),f.x),mix(h(a+vec2(0,1)),h(a+vec2(1,1)),f.x),f.y); }
float fbm(vec2 p){ float a=.5,s=0.; for(int i=0;i<4;i++){ s+=a*n(p); p=mat2(1.6,1.2,-1.2,1.6)*p+7.; a*=.5; } return s/.9375; }
float paper(vec2 p){ return .55*fbm(p*.16)+.30*n(p*.42)+.15*n(p*.95+3.); }
vec3 dens(sampler2D t,vec2 u,float l){ return -log(clamp(textureLod(t,u,l).rgb,.02,1.)); }
void main(){ vec2 px=vec2(uv.x*1920.,(1.-uv.y)*1080.); vec2 s=(px-vec2(960.,540.))/view.z+view.xy; vec2 P=vec2(1920.,1080.);
 float ph=paper(s); vec2 g=vec2(paper(s+vec2(1.2,0.)),paper(s+vec2(0.,1.2)))-ph; vec2 S=s+seed*37.;
 vec2 w1=(vec2(fbm(S*.011),fbm(S*.011+40.))-.5)*20.+(vec2(n(S*.05),n(S*.05+20.))-.5)*7.+(vec2(n(S*.21),n(S*.21+9.))-.5)*2.6;
 vec2 u=(s+w1)/P; float soft=smoothstep(.55,.75,fbm(S*.006+90.));                       // here and there the paper was still wet
 vec3 d0=mix(dens(wash,u,.6),dens(wash,u,4.2),soft*.55); vec3 dm=dens(wash,u,2.6),d3=dens(wash,u,4.6);
 vec3 rim=max(dm-d3,0.)*1.15+max(d0-dm,0.)*.35; float pool=.62+.76*fbm(S*.0042+vec2(5.,2.)); float back=smoothstep(.03,.0,abs(fbm(S*.005+60.)-.52))*.20;       // pools, and a tide mark where a wetter wash ran back
 vec3 D=(d0*.80*pool+rim)*(1.+back)+d0*back*.3; D*=1.+(.5-ph)*1.25;                               // pigment settles in the hollows of the paper
 float R=smoothstep(-.10,.10,rev*1.24-.12-(.75*fbm(S*.0035+11.)+.25*n(S*.02))); vec3 T=D*R;
 if(gain>0.){ vec2 q=(s-at.xy)/at.zw+(vec2(n(s*.045),n(s*.045+8.))-.5)*.0032; if(q.x>0.&&q.x<1.&&q.y>0.&&q.y<1.){ vec2 v=texture(wav,q).rg; float m=v.r; float ed=min(min(q.x,1.-q.x),min(q.y,1.-q.y)); m*=smoothstep(0.,.03,ed); float a=pow(m,1.25); float c=smoothstep(.25,.75,v.g); float front=smoothstep(.02,.06,m)*(1.-smoothstep(.06,.16,m));
   vec3 da=-log(pa),db=-log(pb); vec3 W=mix(da,db,c)*a*(1.35+.35*c)+da*front*.10; W*=(.72+.56*fbm(s*.006+3.))*(1.+(.5-ph)*.9); T+=W*gain; } }
 T+=dens(dry,(s+w1*.25)/P,0.)*(1.+(.5-ph)*.7);
 vec3 base=vec3(.972,.948,.900)*(1.+.02*(fbm(s*.004)-.5)); vec3 c=base*exp(-T);
 float lt=1.+dot(g,vec2(-1.,-1.2))*.40; c*=lt;                                                   // light across the paper's grain
 float wm=wet*smoothstep(.04,.5,max(T.r,max(T.g,T.b))); if(wm>0.){ vec2 e=vec2(3.,0.); float a0=n(s*.02+fr*.004),a1=n((s+e.xy*3.)*.02+fr*.004),a2=n((s+e.yx*3.)*.02+fr*.004); vec3 N=normalize(vec3((a1-a0)*1.6-g.x*.8,(a2-a0)*1.6-g.y*.8,.42)); float sp=pow(max(dot(N,normalize(vec3(-.42,-.55,.72))),0.),42.); c+=sp*wm*.30; c*=1.-.05*wm; }
 vec2 lw=(vec2(n(s*.03),n(s*.03+50.))-.5)*5.+(vec2(n(s*.16),n(s*.16+5.))-.5)*1.6; vec4 L=textureLod(pen,(s+lw)/P,0.); float grain=smoothstep(.10,.42,L.a*1.12-(ph-.42)*.75); float Rl=smoothstep(-.06,.06,rev*1.2-.08-n(S*.006+30.)); vec3 lc=L.a>0.?L.rgb/L.a:vec3(0.); c=mix(c,lc*(.9+.25*ph),L.a*grain*.93*Rl);
 vec2 v=uv-.5; c*=1.-.20*dot(v,v); o=vec4(mix(vec3(.965,.94,.89),clamp(c,0.,1.),fade)+(h(s+mod(fr,50.)*3.)-.5)*.004,1.); }"""
_wv = {}
def wavefile(k):
    if k not in _wv: _wv[k] = np.load(HERE / f'build/waves/{k}.npy', mmap_mode='r'), np.load(HERE / f'build/waves/{k}_total.npy')
    return _wv[k]
class Page:
    """One moment of a picture. w paints washes, which darken one another; l is the pen; d is paint that has dried as dots."""
    def __init__(s, w, l, d): s.wc, s.lc, s.dc = w, l, d; s.w = Brush(w, skia.BlendMode.kMultiply); s.l = Brush(l); s.d = Brush(d, skia.BlendMode.kMultiply); s.white = Brush(w); s.rub = Brush(l, skia.BlendMode.kDstOut); s.view = (960, 540, 1.); s.wave = None; s.gain = 0.; s.at = (0, 0, 1920, 1080); s.wet = 0.; s.rev = 1.; s.seed = 0; s.cols = ('indigo', 'teal')
    def on(s, x=0, y=0, k=1., rot=0.): [(c.save(), c.translate(x, y), c.rotate(math.degrees(rot)), c.scale(*((k, k) if not isinstance(k, tuple) else k))) for c in (s.wc, s.lc)]; return s
    def off(s): s.wc.restore(); s.lc.restore()
    def spare(s, kind, *a, **k): getattr(s.white, kind)(*a, 'white', **k); getattr(s.rub, kind)(*a, 'white', **k)      # keep the paper clean for something that stands in front
    def show(s, name, f, gain=1., at=None, cols=None): n = len(wavefile(name)[0]); s.wave = name, min(max(int(f), 0), n - 1); s.gain = gain; s.at = at or s.at; s.cols = cols or s.cols
class Stage:
    def __init__(s, w=W, h=H):
        s.w, s.h = w, h; s.g = g = moderngl.create_standalone_context(require=430); s.p = g.program(vertex_shader=VS, fragment_shader=FS); s.va = g.vertex_array(s.p, []); s.o = g.texture((w, h), 4); s.f = g.framebuffer([s.o]); s.a = [np.zeros((1080, 1920, 4), 'u1') for _ in '123']; s.t = [g.texture((1920, 1080), 4) for _ in '123']; s.wv = g.texture((480, 270), 2)
        s.t[0].filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR); [setattr(q, 'repeat_x', False) or setattr(q, 'repeat_y', False) for q in (*s.t, s.wv)]
    def draw(s, fn, t=0., fr=0, fade=1.):
        info = skia.ImageInfo.Make(1920, 1080, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType); s.a[0][:] = 255; s.a[1][:] = 0; s.a[2][:] = 255; sf = [skia.Surface.MakeRasterDirect(info, a) for a in s.a]; p = Page(*(q.getCanvas() for q in sf)); fn(p); [q.flushAndSubmit() for q in sf]; v = p.view, p.at, p.wet, p.rev, p.gain, p.wave, p.cols, p.seed; del p, sf
        view, at, wet, rev, gain, wave, cols, seed = v
        for i in range(3): s.t[i].write(s.a[i].tobytes()); s.t[i].use((0, 1, 3)[i])
        s.t[0].build_mipmaps()
        if wave and gain > 0: s.wv.write(np.ascontiguousarray(wavefile(wave[0])[0][wave[1]]).tobytes()); s.wv.use(2)
        rgb = lambda c: tuple(int(C[c][i:i + 2], 16) / 255 for i in (0, 2, 4))
        for k, x in dict(view=tuple(map(float, view)), at=tuple(map(float, at)), wet=float(wet), rev=float(rev), gain=float(gain if wave else 0), fr=float(fr), fade=float(fade), seed=float(seed), res=(float(s.w), float(s.h)), pa=rgb(cols[0]), pb=rgb(cols[1])).items():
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
                for tx, f, size, y, c in ((q['en'], 'cap', 43, 985, '1d2743'), (q['zh'], 'capzh', 33, 1034, '9c3f33')): L = skia.Font(tface(*FT[f]), size * z).measureText(tx); B.text(tx, w / 2, y * z, size * z * min(1, 1640 * z / L), c, f)
                sf.flushAndSubmit(); del cv, sf, B; o = b.astype('f4'); m = o[..., 3:] / 255; col = o[..., :3] / np.maximum(m, 1e-3); g = m[..., 0]; sh = np.clip(cv2.GaussianBlur(g, (0, 0), 8 * z) * 2.2 + cv2.GaussianBlur(g, (0, 0), 26 * z) * 2.2, 0, .90); _cap[k] = m, col, sh[..., None]
            m, c, sh = _cap[k]; y0 = int(im.shape[0] * .83); x = im[y0:, :, :3].astype('f4'); x += (np.array((246, 240, 228), 'f4') - x) * sh[y0:] * a; x += (c[y0:] - x) * m[y0:] * a; im[y0:, :, :3] = np.clip(x + .5, 0, 255)
    return im
