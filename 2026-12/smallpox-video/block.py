"""A block of wood. What is not cut away prints black. The gouge follows the form, and the deeper the light the wider it cuts. Only the thread is not cut: it is red and smooth, and it lies on top."""
import json, math
from pathlib import Path
import cv2, moderngl, numpy as np, skia
from PIL import Image
HERE = Path(__file__).resolve().parent; W, H, FPS = 1920, 1080, 30; lerp = lambda a, b, u: a + (b - a) * u; pi = math.pi; sin, cos = math.sin, math.cos
def ss(a, b, x): u = min(max((x - a) / (b - a), 0.), 1.); return u * u * (3 - 2 * u)
hop = lambda u: max(sin(pi * min(max(u, 0), 1)), 0); r_ = lambda *a: np.random.default_rng([abs(int(v)) % 99991 for v in a]); _tf, _k = {}, []
def tface(n, w=None):
    if (n, w) not in _tf:
        t = skia.Typeface.MakeFromFile(str(HERE / f'build/fonts/{n}.ttf'))
        if w: a = skia.FontArguments(); c = skia.FontArguments.VariationPosition.Coordinates([skia.FontArguments.VariationPosition.Coordinate(int.from_bytes(b'wght', 'big'), w)]); a.setVariationDesignPosition(skia.FontArguments.VariationPosition(c)); _k.append((a, c)); t = t.makeClone(a)
        _tf[n, w] = t
    return _tf[n, w]
FT = dict(sc=('AlegreyaSC', None), rm=('Alegreya', 700), zh=('XiaoWei', None), cap=('Alegreya', 560), capzh=('NotoSerifSC', 560))
class Block:
    """tone: how much light, and which way the gouge runs. line: clean cuts in white and what is left standing in black. thread: red."""
    def __init__(s, tone, line, thread, t): s.to, s.li, s.th, s.t = tone, line, thread, t; s.all = (tone, line, thread); s.dim = 1.; s.warm = 0.
    def at(s, x=0, y=0, k=1., sy=None, rot=0.):
        for q in s.all: q.save(); q.translate(x, y); q.rotate(math.degrees(rot)); q.scale(k, abs(k) if sy is None else sy)
        return s
    def __enter__(s): return s
    def __exit__(s, *a): [q.restore() for q in s.all]
    def path(s, P, close=True, smooth=True):
        if isinstance(P, skia.Path): return P
        q = skia.Path(); P = [tuple(map(float, v)) for v in P]; m = lambda a, b: ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        if smooth and close and len(P) > 3: q.moveTo(*m(P[-1], P[0])); [q.quadTo(*P[i], *m(P[i], P[(i + 1) % len(P)])) for i in range(len(P))]; q.close(); return q
        q.moveTo(*P[0])
        if smooth and len(P) > 2: [q.quadTo(*P[i], *m(P[i], P[i + 1])) for i in range(1, len(P) - 1)]; q.lineTo(*P[-1])
        else: [q.lineTo(*v) for v in P[1:]]
        close and q.close(); return q
    def _c(s, v, ang): return skia.Color(int(255 * min(max(v * s.dim, 0), 1)), int(255 * ((ang / pi) % 1)), 0, 255)
    def form(s, P, v=.6, ang=.6, to=None, frm=None, v2=None, smooth=True, edge=3.5):
        """A shape with light on it. With v2 the light runs from v at frm to v2 at to. edge leaves a black rim standing."""
        q = s.path(P, True, smooth); s.li.drawPath(q, skia.Paint(AntiAlias=True, BlendMode=skia.BlendMode.kDstOut, Color=skia.Color(0, 0, 0, 255))); p = skia.Paint(AntiAlias=True, Color=s._c(v, ang))
        if v2 is not None: p = skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear(points=[skia.Point(*map(float, frm)), skia.Point(*map(float, to))], colors=[s._c(v, ang), s._c(v2, ang)]))
        s.to.drawPath(q, p); edge and s.li.drawPath(q, s.pen('black', edge * 1.6))
    def pen(s, c, w, a=1.): C = dict(black=(12, 10, 10), white=(246, 240, 226), red=(196, 26, 24)); return skia.Paint(AntiAlias=True, Color=skia.Color(*C[c], int(255 * min(max(a, 0), 1) * (s.dim if c == 'white' else 1))), Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join)
    def cut(s, P, w=4., a=1., close=False, smooth=True): s.li.drawPath(s.path(P, close, smooth), s.pen('white', w, a))
    def ink(s, P, w=4., a=1., close=False, smooth=True): s.li.drawPath(s.path(P, close, smooth), s.pen('black', w, a))
    def solid(s, P, c='black', smooth=True, a=1.): p = s.pen(c, 1, a); p.setStyle(skia.Paint.kFill_Style); q = s.path(P, True, smooth); c == 'black' and s.to.drawPath(q, skia.Paint(AntiAlias=True, Color=skia.Color(0, 0, 0, 255))); s.li.drawPath(q, p)
    def oval(s, x, y, rx, ry=None, a=0.): ry = ry or rx; return [(x + rx * cos(q) * cos(a) - ry * sin(q) * sin(a), y + rx * cos(q) * sin(a) + ry * sin(q) * cos(a)) for q in np.linspace(0, 2 * pi, 17)[:-1]]
    def text(s, tx, x, y, z, f='sc', a=1., an='m', c='white', back=False):
        ft = skia.Font(tface(*FT[f]), z); assert 0 not in ft.textToGlyphs(tx), (tx, f); L = ft.measureText(tx); x -= {'l': 0, 'm': L / 2, 'r': L}[an]; p = s.pen(c, 1, a); p.setStyle(skia.Paint.kFill_Style)
        if back: o = s.pen('black', z * .26, a); s.li.drawString(tx, x, y, ft, o)
        s.li.drawString(tx, x, y, ft, p); return L
    def thread(s, P, w=9., u=1., u0=0.):
        """The red thread, from u0 to u of its length."""
        X = np.asarray(P, float); Q = np.concatenate([[2 * X[0] - X[1]], X, [2 * X[-1] - X[-2]]]); v = np.linspace(0, 1, 13)[:-1, None]; X = np.concatenate([.5 * (2 * b + (c - a) * v + (2 * a - 5 * b + 4 * c - d) * v ** 2 + (3 * b - a - 3 * c + d) * v ** 3) for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:])] + [X[-1:]]); L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(X, axis=0).T))]); i0, i1 = np.searchsorted(L, L[-1] * u0), np.searchsorted(L, L[-1] * u)
        if i1 - i0 < 1: return X[min(i1, len(X) - 1)]
        Y = X[i0:i1 + 1]; q = skia.Path(); q.addPoly([skia.Point(float(a), float(b)) for a, b in Y], False); s.th.drawPath(q, s.pen('red', w)); p = s.pen('white', w * .20, .55); p.setPathEffect(skia.DashPathEffect.Make([w * .9, w * 1.1], 0.)); q2 = skia.Path(); q2.addPoly([skia.Point(float(a), float(b) - w * .16) for a, b in Y], False); s.th.drawPath(q2, p); return Y[-1]
VS = '#version 330\nout vec2 uv; void main(){ uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2); gl_Position=vec4(uv*2.-1.,0,1); }'
BL = '#version 330\nin vec2 uv; out vec4 o; uniform sampler2D i; uniform vec2 d; void main(){ vec4 c=vec4(0); float w=0.; for(int k=-8;k<=8;k++){ float g=exp(-float(k*k)/24.); c+=texture(i,uv+d*float(k))*g; w+=g; } o=c/w; }'
FS = """#version 330
in vec2 uv; out vec4 o; uniform sampler2D tone,line,red,rb; uniform float fr,fade,seed; uniform vec2 res;
float h(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); } float n(vec2 p){ vec2 a=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(a),h(a+vec2(1,0)),f.x),mix(h(a+vec2(0,1)),h(a+vec2(1,1)),f.x),f.y); } float fbm(vec2 p){ return n(p)*.5+n(p*2.1+7.)*.27+n(p*4.3+3.)*.15+n(p*8.6)*.08; }
void main(){ vec2 s=vec2(uv.x,1.-uv.y)*res,t=vec2(uv.x,1.-uv.y); vec2 wb=vec2(n(s*.05+seed),n(s*.05+19.+seed))-.5; vec4 a=texture(tone,t+wb*1.6/res); float v=a.r,an=a.g*3.14159;
 vec2 u=vec2(cos(an),sin(an)); float al=dot(s,u),ac=dot(s,vec2(-u.y,u.x)); float bend=(fbm(s*.006+seed*.1)-.5)*26.+(n(vec2(al*.018,ac*.05)+seed)-.5)*5.; float x=(ac+bend)/11.; float id=floor(x),f=abs(fract(x)-.5)*2.; float sw=.5+.5*n(vec2(al*.028+id*3.7,id*1.3)); float w=v*1.16*(.72+.42*sw); float brk=smoothstep(.10,.32,n(vec2(al*.020+id*9.1,id*2.7+seed))+v*.9-.22); float g=smoothstep(1.-w-.10,1.-w+.10,f)*step(.03,v)*brk; g=max(g,smoothstep(.90,.99,v));
 vec4 l=texture(line,t+wb*1.4/res); float lw=smoothstep(.10,.90,l.r); g=mix(g,lw,l.a);
 float gr=smoothstep(.62,.80,n(vec2(s.x*.012+n(s*.004)*3.,s.y*.55)))*.5+smoothstep(.72,.86,n(s*.55))*.35; float salt=smoothstep(.80,.93,n(s*.42+31.))*.55; vec3 pap=vec3(.965,.940,.880)*(1.-.05*fbm(s*.01)-.04*n(s*.7)); vec3 ink=vec3(.045,.040,.042)+vec3(.05,.046,.043)*gr*.55+vec3(.10)*salt*.35; vec3 c=mix(ink,pap*(1.-.05*n(s*.3)),clamp(g,0.,1.));
 float ed=min(min(s.x,res.x-s.x),min(s.y,res.y-s.y)); c=mix(vec3(.02,.018,.018),c,smoothstep(0.,26.,ed+8.*(n(s*.06)-.5)));
 float sh=texture(rb,t-vec2(5.,8.)/res).a; vec4 r=texture(red,t); c*=1.-.55*sh*(1.-r.a); c+=vec3(.10,.0,.0)*texture(rb,t).a*(1.-r.a)*.8; vec3 rc=r.rgb/max(r.a,.004); c=mix(c,rc,r.a); c*=fade; o=vec4(c+(h(s+mod(fr,40.))-.5)*.008,1.); }"""
class Stage:
    def __init__(s, w=W, h=H, pw=1920, ph=1080):
        s.w, s.h, s.pw, s.ph = w, h, pw, ph; s.g = g = moderngl.create_standalone_context(); P = lambda f: g.program(vertex_shader=VS, fragment_shader=f); s.bl, s.fs = P(BL), P(FS); s.q = {p: g.vertex_array(p, []) for p in (s.bl, s.fs)}; s.a = [np.zeros((ph, pw, 4), 'u1') for _ in '123']; s.t = [g.texture((pw, ph), 4) for _ in '123']; s.b = [g.texture((pw // 3, ph // 3), 4, dtype='f2') for _ in '12']; s.o = g.texture((w, h), 4); s.F = {t: g.framebuffer([t]) for t in (*s.b, s.o)}
        for t in (*s.t, *s.b): t.repeat_x = t.repeat_y = False
    def draw(s, fn, fr=0, fade=1., t=0., seed=0.):
        S_ = []
        for a in s.a: a[:] = 0; S_.append(skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(s.pw, s.ph, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType), a))
        b = Block(*[q.getCanvas() for q in S_], t); fn(b); [q.flushAndSubmit() for q in S_]; del b, S_; [x.write(a.tobytes()) for x, a in zip(s.t, s.a)]
        for to, fm, d in ((s.b[0], s.t[2], (2.0 / s.pw, 0.)), (s.b[1], s.b[0], (0., 2.0 / s.ph))): s.F[to].use(); fm.use(0); s.bl['i'].value = 0; s.bl['d'].value = d; s.q[s.bl].render(vertices=3)
        s.F[s.o].use(); [x.use(i) for i, x in enumerate((*s.t, s.b[1]))]
        for k, v in dict(tone=0, line=1, red=2, rb=3, fr=float(fr % 4096), fade=float(fade), seed=float(seed), res=(float(s.pw), float(s.ph))).items():
            if k in s.fs: s.fs[k].value = v
        s.q[s.fs].render(vertices=3); return np.frombuffer(s.F[s.o].read(components=4), 'u1').reshape(s.h, s.w, 4)[::-1].copy()
class Shot:
    def __init__(s, d): s.id, s.start, s.end, s.lines = d['id'], d['start'], d['end'], d['lines']; s.dur = s.end - s.start
    def c(s, l, k=0): return s.lines[l]['caps'][k]['start'] - s.start
    def e(s, l): return s.lines[l]['end'] - s.start
    def w(s, l, word, alt=None, n=0): L = [a for x, a, _ in s.lines[l]['words'] if x.lower().strip('.,?!":\'') == word.lower()]; return L[n] - s.start if len(L) > n else alt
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
            a = min((t - q['start']) / .15, (q['end'] - t) / .15, 1); k = q['en'], im.shape[0]
            if k not in _cap:
                if len(_cap) > 6: _cap.clear()
                h, w = im.shape[:2]; z = h / 1080; b = np.zeros((h, w, 4), 'u1'); sf = skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(w, h, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType), b); cv = sf.getCanvas()
                for tx, f, size, y, c in ((q['en'], 'cap', 45, 976, (250, 246, 236)), (q['zh'], 'capzh', 34, 1030, (226, 214, 190))): ft = skia.Font(tface(*FT[f]), size * z); L = ft.measureText(tx); ft.setSize(size * z * min(1, 1740 * z / L)); L = ft.measureText(tx); cv.drawString(tx, (w - L) / 2, y * z, ft, skia.Paint(AntiAlias=True, Color=skia.Color(*c)))
                sf.flushAndSubmit(); del cv, sf; o = b.astype('f4'); m = o[..., 3:] / 255; g = m[..., 0]; sh = np.clip(cv2.GaussianBlur(g, (0, 0), 7 * z) * 2.6 + cv2.GaussianBlur(g, (0, 0), 22 * z) * 1.8, 0, .92); _cap[k] = m, o[..., :3] / np.maximum(m, 1e-3), sh[..., None]
            m, c, sh = _cap[k]; y0 = int(im.shape[0] * .83); x = im[y0:, :, :3].astype('f4') * (1 - sh[y0:] * a); x += (c[y0:] - x) * m[y0:] * a; im[y0:, :, :3] = np.clip(x + .5, 0, 255)
    return im
