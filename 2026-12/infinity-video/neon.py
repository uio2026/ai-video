"""Neon: bent tubes drawn by Skia, and shaders for the gas, the glow, the brick wall behind it and the wet car park in front."""
import json, math
from pathlib import Path
import cv2, moderngl, numpy as np, skia
from PIL import Image
HERE = Path(__file__).resolve().parent; W, H, FPS = 1920, 1080, 30; lerp = lambda a, b, u: a + (b - a) * u; pi = math.pi; sin, cos = math.sin, math.cos; GROUND = 846
def ss(a, b, x): u = min(max((x - a) / (b - a), 0.), 1.); return u * u * (3 - 2 * u)
def keys(t, *k):
    if t <= k[0][0]: return float(k[0][1])
    for (a, x), (b, y) in zip(k, k[1:]):
        if t <= b: return lerp(x, y, ss(a, b, t))
    return float(k[-1][1])
hop = lambda u: max(sin(pi * min(max(u, 0), 1)), 0); r_ = lambda *a: np.random.default_rng([abs(int(v)) % 99991 for v in a])
C = dict(pink='ff2f7d', red='ff3420', orange='ff7a1c', amber='ffb52e', yellow='ffe04a', green='38ff7a', mint='7dffd0', cyan='28d8ff', blue='3f74ff', violet='a35cff', white='fff1dc', rose='ff8fb4')
RGB = {k: tuple(int(v[i:i + 2], 16) for i in (0, 2, 4)) for k, v in C.items()}; _tf, _k = {}, []
def tface(n, w=None):
    if (n, w) not in _tf:
        t = skia.Typeface.MakeFromFile(str(HERE / f'build/fonts/{n}.ttf'))
        if w: a = skia.FontArguments(); c = skia.FontArguments.VariationPosition.Coordinates([skia.FontArguments.VariationPosition.Coordinate(int.from_bytes(b'wght', 'big'), w)]); a.setVariationDesignPosition(skia.FontArguments.VariationPosition(c)); _k.append((a, c)); t = t.makeClone(a)
        _tf[n, w] = t
    return _tf[n, w]
FT = dict(tube=('Tube', None), script=('Script', None), zh=('KuaiLe', None), cap=('Vollkorn', 560), capzh=('NotoSansSC', 540))
class Tubes:
    """on: burning gas, off: the glass of tubes that are out, back: painted boards that hide what lies behind."""
    def __init__(s, on, off): s.on, s.off = on, off
    def at(s, x=0, y=0, k=1., sy=None, rot=0.):
        for q in (s.on, s.off): q.save(); q.translate(x, y); q.rotate(math.degrees(rot)); q.scale(k, abs(k) if sy is None else sy)
        return s
    def __enter__(s): return s
    def __exit__(s, *a): s.on.restore(); s.off.restore()
    def path(s, P, close=False, smooth=True):
        if isinstance(P, skia.Path): return P
        q = skia.Path(); P = [tuple(map(float, v)) for v in P]; m = lambda a, b: ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        if smooth and close and len(P) > 3: q.moveTo(*m(P[-1], P[0])); [q.quadTo(*P[i], *m(P[i], P[(i + 1) % len(P)])) for i in range(len(P))]; q.close(); return q
        q.moveTo(*P[0])
        if smooth and len(P) > 2: [q.quadTo(*P[i], *m(P[i], P[i + 1])) for i in range(1, len(P) - 1)]; q.lineTo(*P[-1])
        else: [q.lineTo(*v) for v in P[1:]]
        close and q.close(); return q
    def pen(s, c, w, a=1.): return skia.Paint(AntiAlias=True, Color=skia.Color(*(RGB[c] if isinstance(c, str) else c), int(255 * min(max(a, 0), 1))), Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join)
    def tube(s, P, c='pink', w=8., a=1., close=False, smooth=True):
        """One bent tube; a is how brightly it burns, and below .06 only the glass is left."""
        q = s.path(P, close, smooth)
        if a > .06: s.on.drawPath(q, s.pen(c, w, a))
        if a < .5: s.off.drawPath(q, s.pen((150, 150, 160), w * .9, .8 * (1 - 2 * a)))
    def board(s, P, close=True, smooth=False, a=1.):
        """Black paint on the back of a sign: it hides the tubes behind."""
        q = s.path(P, True, smooth); [c.drawPath(q, skia.Paint(AntiAlias=True, BlendMode=skia.BlendMode.kDstOut, Color=skia.Color(0, 0, 0, int(255 * a)))) for c in (s.on, s.off)]
    def ring(s, x, y, rx, ry=None, c='pink', w=8., a=1., a0=0., a1=2 * pi): ry = ry or rx; full = a1 - a0 > 6.2; n = 28; s.tube([(x + rx * cos(q), y + ry * sin(q)) for q in np.linspace(a0, a1, n, endpoint=not full)], c, w, a, full)
    def rect(s, x, y, w_, h_, c='pink', w=8., a=1., r=16): q = skia.Path(); q.addRoundRect(skia.Rect.MakeXYWH(x, y, w_, h_), r, r); s.tube(q, c, w, a)
    def dot(s, x, y, r, c='white', a=1.):
        if a > .06: s.on.drawCircle(x, y, r, skia.Paint(AntiAlias=True, Color=skia.Color(*(RGB[c] if isinstance(c, str) else c), int(255 * a))))
        else: s.off.drawCircle(x, y, r, s.pen((150, 150, 160), r * .35, .8))
    def text(s, tx, x, y, z, c='pink', f='tube', a=1., an='m', w=None, rot=0.):
        """Letters bent from tube: their outline burns, or for the thin tube face the letter itself."""
        ft = skia.Font(tface(*FT[f]), z); L = ft.measureText(tx); x -= {'l': 0, 'm': L / 2, 'r': L}[an]; w = w or z * .045
        for q in (s.on, s.off): q.save(); rot and q.rotate(math.degrees(rot), x + L / 2, y)
        p = s.pen(c, w, a); f == 'tube' and p.setStyle(skia.Paint.kFill_Style)
        if a > .06: s.on.drawString(tx, x, y, ft, p)
        if a < .5: p = s.pen((150, 150, 160), w * .9, .7 * (1 - 2 * a)); f == 'tube' and p.setStyle(skia.Paint.kFill_Style); s.off.drawString(tx, x, y, ft, p)
        s.on.restore(); s.off.restore(); return L
VS = '#version 330\nout vec2 uv; void main(){ uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2); gl_Position=vec4(uv*2.-1.,0,1); }'
LIN = '#version 330\nin vec2 uv; out vec4 o; uniform sampler2D i; void main(){ vec4 c=texture(i,vec2(uv.x,1.-uv.y)); vec3 l=pow(c.rgb/max(c.a,.002),vec3(2.2))*c.a; o=vec4(l,c.a); }'
BLUR = '#version 330\nin vec2 uv; out vec4 o; uniform sampler2D i; uniform vec2 d; void main(){ vec4 c=vec4(0); float w=0.; for(int k=-12;k<=12;k++){ float g=exp(-float(k*k)/50.); c+=texture(i,uv+d*float(k))*g; w+=g; } o=c/w; }'
FS = """#version 330
in vec2 uv; out vec4 o; uniform sampler2D on_,off_,b1,b2,b3; uniform float gy,fr,amb,fade,rain,T,dawn; uniform vec2 res;
float h(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); } float n(vec2 p){ vec2 a=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(a),h(a+vec2(1,0)),f.x),mix(h(a+vec2(0,1)),h(a+vec2(1,1)),f.x),f.y); } float fbm(vec2 p){ return n(p)*.5+n(p*2.1+7.)*.27+n(p*4.3+3.)*.15+n(p*8.6)*.08; }
vec3 glow(vec2 q){ return texture(b1,q).rgb*1.05+texture(b2,q).rgb*2.3+texture(b3,q).rgb*3.4; }
vec3 scene(vec2 s,bool wall){ vec2 P=vec2(1920.,1080.); vec2 q=vec2(s.x/P.x,1.-s.y/P.y); vec3 g=glow(q); vec3 c=vec3(0);
 if(wall){ vec2 b=vec2(s.x/62.,s.y/22.); float r=floor(b.y); b.x+=.5*mod(r,2.); vec2 f=fract(b); float id=h(vec2(floor(b.x),r)); float mo=smoothstep(.0,.05,f.x)*smoothstep(1.,.95,f.x)*smoothstep(0.,.12,f.y)*smoothstep(1.,.88,f.y); vec3 al=mix(vec3(.020,.019,.022),mix(vec3(.075,.040,.034),vec3(.050,.036,.044),id)*(.65+.7*fbm(s*.05)),mo); vec2 e=vec2(9.,0.)/P; vec3 gx=glow(q+e)-glow(q-e),gy_=glow(q+e.yx*1.8)-glow(q-e.yx*1.8); float ed=(smoothstep(.10,.0,f.y)-smoothstep(.90,1.,f.y)); c=al*(g*3.2+max(dot(gy_,vec3(.33))*ed*2.2,0.)*g+vec3(.10,.11,.18)*amb+vec3(.55,.50,.52)*dawn); }
 vec4 a=texture(on_,q),d=texture(off_,q); float cr=dot(a.rgb,vec3(.33)); c=mix(c,vec3(.030,.030,.036)+g*.35,d.a*.85); c+=g*.40; vec3 core=mix(a.rgb,vec3(a.a),.52*smoothstep(.55,1.,a.a))*2.9; c=c*(1.-.6*a.a)+core; return c; }
void main(){ vec2 P=vec2(1920.,1080.),s=vec2(uv.x*P.x,(1.-uv.y)*P.y); vec3 c;
 if(s.y<gy) c=scene(s,true); else { float v=(s.y-gy)/(P.y-gy); float z=1./(v+.16); vec2 w=vec2((s.x-960.)*z*.010,z*6.); float pud=smoothstep(.42,.60,fbm(w*vec2(.55,.55)+3.)); float rip=(n(w*vec2(3.,9.)+T*.6)-.5)+.6*(n(w*vec2(9.,22.)-T*.9)-.5); vec2 m=vec2(s.x+rip*mix(26.,7.,pud)*(.4+v),gy-(s.y-gy)*1.55-rip*mix(30.,9.,pud)*v); vec2 q=vec2(m.x/P.x,1.-m.y/P.y); vec3 r=texture(b1,q).rgb*1.5+texture(b2,q).rgb*1.3+texture(on_,q).rgb*pud*1.2+texture(b3,q).rgb*1.2; vec3 lit=glow(vec2(s.x/P.x,1.-(gy-20.)/P.y)); float gr=.6+.8*h(floor(s*.8)); c=vec3(.012,.012,.016)*gr*(1.+amb)+r*mix(.18,.62,pud)+lit*.030*gr*exp(-v*2.2)+vec3(.16,.15,.17)*dawn*mix(.35,.9,pud); c*=smoothstep(0.,.03,v)*.85+.15; }
 vec2 e=uv-.5; c*=1.-.75*dot(e,e); c=c*(2.51*c+.03)/(c*(2.43*c+.59)+.14); c=pow(clamp(c,0.,1.),vec3(1./2.2)); c*=fade; o=vec4(c+(h(gl_FragCoord.xy+mod(fr,50.)*2.9)-.5)*.008,1.); }"""
class Stage:
    def __init__(s, w=W, h=H, pw=1920, ph=1080):
        s.w, s.h, s.pw, s.ph = w, h, pw, ph; s.g = g = moderngl.create_standalone_context(); P = lambda f: g.program(vertex_shader=VS, fragment_shader=f); s.lin, s.bl, s.fs = P(LIN), P(BLUR), P(FS.replace('1920.,1080.', f'{pw}.,{ph}.').replace('s.x-960.', f's.x-{pw // 2}.')); s.q = {p: g.vertex_array(p, []) for p in (s.lin, s.bl, s.fs)}; s.a = [np.zeros((ph, pw, 4), 'u1') for _ in '12']; T = lambda w, h, d='f2': g.texture((w, h), 4, dtype=d); s.t = [g.texture((pw, ph), 4) for _ in '12']; s.on, s.off = T(pw, ph), T(pw, ph); s.p1 = (T(pw // 2, ph // 2), T(pw // 2, ph // 2)); s.p2 = (T(pw // 4, ph // 4), T(pw // 4, ph // 4)); s.p3 = (T(pw // 16, ph // 16 + 1), T(pw // 16, ph // 16 + 1)); s.o = T(w, h, 'f1'); s.F = {q: g.framebuffer([q]) for q in (s.on, s.off, *s.p1, *s.p2, *s.p3, s.o)}
        for q in (*s.t, s.on, s.off, *s.p1, *s.p2, *s.p3): q.repeat_x = q.repeat_y = False
    def go(s, p, to, tex, **d):
        s.F[to].use(); [q.use(i) for i, q in enumerate(tex)]
        for k, v in d.items():
            if k in p: p[k].value = v
        s.q[p].render(vertices=3)
    def draw(s, fn, fr=0, fade=1.):
        S_ = []
        for a in s.a: a[:] = 0; S_.append(skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(a.shape[1], a.shape[0], skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType), a))
        b = Tubes(S_[0].getCanvas(), S_[1].getCanvas()); b.amb, b.dawn, b.gy, b.T = 1., 0., GROUND, 0.; fn(b); v = dict(amb=b.amb, dawn=b.dawn, gy=b.gy, T=b.T); [q.flushAndSubmit() for q in S_]; del b, S_
        [t.write(a.tobytes()) for t, a in zip(s.t, s.a)]; s.go(s.lin, s.on, [s.t[0]], i=0); s.go(s.lin, s.off, [s.t[1]], i=0); W_, H_ = s.pw, s.ph
        for (x, y), src, m in ((s.p1, s.on, 1.1), (s.p2, s.p1[1], 3.4), (s.p3, s.p2[1], 14.)): s.go(s.bl, x, [src], i=0, d=(m / W_, 0.)); s.go(s.bl, y, [x], i=0, d=(0., m / H_))
        s.go(s.fs, s.o, [s.on, s.off, s.p1[1], s.p2[1], s.p3[1]], on_=0, off_=1, b1=2, b2=3, b3=4, fr=float(fr), fade=float(fade), **{k: float(q) for k, q in v.items()}); return np.frombuffer(s.F[s.o].read(components=4), 'u1').reshape(s.h, s.w, 4)[::-1].copy()
class Shot:
    def __init__(s, d): s.id, s.start, s.end, s.lines = d['id'], d['start'], d['end'], d['lines']; s.dur = s.end - s.start
    def c(s, l, k=0): return s.lines[l]['caps'][k]['start'] - s.start
    def e(s, l): return s.lines[l]['end'] - s.start
    def w(s, l, word, n=0): return [a for x, a, _ in s.lines[l]['words'] if x.lower().strip('.,?!":') == word.lower()][n] - s.start
    def talk(s, t): return next((.3 + .7 * abs(sin(t * 15)) for l in s.lines if l['start'] - s.start < t < l['end'] - s.start - .1), 0.)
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
                h, w = im.shape[:2]; z = h / 1080; b = np.zeros((h, w, 4), 'u1'); sf = skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(w, h, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType), b); cv = sf.getCanvas()
                for tx, f, size, y, c in ((q['en'], 'cap', 42, 976, (255, 249, 236)), (q['zh'], 'capzh', 34, 1030, (255, 206, 112))): ft = skia.Font(tface(*FT[f]), size * z); L = ft.measureText(tx); ft.setSize(size * z * min(1, 1740 * z / L)); L = ft.measureText(tx); cv.drawString(tx, (w - L) / 2, y * z, ft, skia.Paint(AntiAlias=True, Color=skia.Color(*c)))
                sf.flushAndSubmit(); del cv, sf; o = b.astype('f4'); m = o[..., 3:] / 255; g = m[..., 0]; sh = np.clip(cv2.GaussianBlur(g, (0, 0), 7 * z) * 2.2 + cv2.GaussianBlur(g, (0, 0), 24 * z) * 1.8, 0, .76); _cap[k] = m, o[..., :3] / np.maximum(m, 1e-3), sh[..., None]
            m, c, sh = _cap[k]; y0 = int(im.shape[0] * .83); x = im[y0:, :, :3].astype('f4') * (1 - sh[y0:] * a); x += (c[y0:] - x) * m[y0:] * a; im[y0:, :, :3] = np.clip(x + .5, 0, 255)
    return im
