"""A stained-glass window: panes and lead are drawn by Skia, and a shader puts the sun behind them and a stone sill in front."""
import json, math
from pathlib import Path
import cv2, moderngl, numpy as np, skia
from PIL import Image
HERE = Path(__file__).resolve().parent; W, H, FPS = 1920, 1080, 30; lerp = lambda a, b, u: a + (b - a) * u; pi = math.pi; sin, cos = math.sin, math.cos; X0, Y0, X1, Y1 = 60, 36, 1860, 916
def ss(a, b, x): u = min(max((x - a) / (b - a), 0.), 1.); return u * u * (3 - 2 * u)
def keys(t, *k):
    if t <= k[0][0]: return float(k[0][1])
    for (a, x), (b, y) in zip(k, k[1:]):
        if t <= b: return lerp(x, y, ss(a, b, t))
    return float(k[-1][1])
hop = lambda u: max(sin(pi * min(max(u, 0), 1)), 0)
G = dict(amber='f0a010', honey='f7c64a', gold='ffd873', straw='fff0b8', orange='ec6f14', ruby='b8101c', rose='e86a78', blue='1c4fb4', sky='6fb2ec', pale='cfe6f4', ice='a9d3f0', navy='12245c', green='1f7a3c', leaf='6fb43a', moss='3d5c1e', violet='5a2a90', lilac='a98ad8', brown='6b3410', bark='47260f', umber='8a5a24', clear='f4f2e4', grey='9a9aa0', soot='2c2a2c', skin='f2c49a', teal='17807c', night='0c1636')
RGB = {k: np.array([int(v[i:i + 2], 16) for i in (0, 2, 4)], float) for k, v in G.items()}
def mix(a, b, u): A = RGB[a] if isinstance(a, str) else np.asarray(a, float); B_ = RGB[b] if isinstance(b, str) else np.asarray(b, float); return A + (B_ - A) * u
_tf, _k = {}, []
def tface(n, w=None):
    if (n, w) not in _tf:
        t = skia.Typeface.MakeFromFile(str(HERE / f'build/fonts/{n}.ttf'))
        if w: a = skia.FontArguments(); c = skia.FontArguments.VariationPosition.Coordinates([skia.FontArguments.VariationPosition.Coordinate(int.from_bytes(b'wght', 'big'), w)]); a.setVariationDesignPosition(skia.FontArguments.VariationPosition(c)); _k.append((a, c)); t = t.makeClone(a)
        _tf[n, w] = t
    return _tf[n, w]
FT = dict(en=('Black', 650), zh=('XiaoWei', None), cap=('Vollkorn', 560), capzh=('NotoSansSC', 540))
class Lead:
    """c: the glass; k: the lead between the panes, and the black paint on them."""
    def __init__(s, c, k): s.c, s.k = c, k
    def at(s, x=0, y=0, k=1., sy=None, rot=0.):
        for q in (s.c, s.k): q.save(); q.translate(x, y); q.rotate(math.degrees(rot)); q.scale(k, abs(k) if sy is None else sy)
        return s
    def __enter__(s): return s
    def __exit__(s, *a): s.c.restore(); s.k.restore()
    def path(s, P, close=True, smooth=True):
        if isinstance(P, skia.Path): return P
        q = skia.Path(); P = [tuple(map(float, v)) for v in P]; m = lambda a, b: ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        if smooth and close and len(P) > 3: q.moveTo(*m(P[-1], P[0])); [q.quadTo(*P[i], *m(P[i], P[(i + 1) % len(P)])) for i in range(len(P))]; q.close(); return q
        q.moveTo(*P[0])
        if smooth and len(P) > 2: [q.quadTo(*P[i], *m(P[i], P[i + 1])) for i in range(1, len(P) - 1)]; q.lineTo(*P[-1])
        else: [q.lineTo(*v) for v in P[1:]]
        close and q.close(); return q
    def col(s, c, a=1.): r = RGB[c] if isinstance(c, str) else np.clip(c, 0, 255); return skia.Color(*(int(v) for v in r), int(255 * a))
    def pen(s, w, a=1.): return skia.Paint(AntiAlias=True, Color=skia.Color(0, 0, 0, int(255 * a)), Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join)
    def pane(s, P, c, w=8., smooth=True, a=1.):
        """A piece of glass in its lead. It hides whatever lay under it."""
        q = s.path(P, True, smooth); a >= 1 and s.k.drawPath(q, skia.Paint(AntiAlias=True, BlendMode=skia.BlendMode.kClear)); s.c.drawPath(q, skia.Paint(AntiAlias=True, Color=s.col(c, a))); w and s.k.drawPath(q, s.pen(w))
    def lead(s, P, w=8., a=1., smooth=True, close=False): s.k.drawPath(s.path(P, close, smooth), s.pen(w, a))
    def black(s, P, smooth=True, a=1.): s.k.drawPath(s.path(P, True, smooth), skia.Paint(AntiAlias=True, Color=skia.Color(0, 0, 0, int(255 * a))))
    def oval(s, x, y, rx, ry=None, c=None, w=8., rot=0.):
        ry = ry or rx; q = skia.Path(); q.addOval(skia.Rect.MakeLTRB(-rx, -ry, rx, ry)); m = skia.Matrix(); m.setRotate(math.degrees(rot)); m.postTranslate(x, y); q.transform(m); s.black(q) if c is None else s.pane(q, c, w)
    def rect(s, x, y, w_, h_, c, w=8.): s.pane([(x, y), (x + w_, y), (x + w_, y + h_), (x, y + h_)], c, w, False)
    def text(s, tx, x, y, z, f='en', c=None, an='m', a=1., rot=0.):
        """Letters in black paint, or scratched out of it as light (c)."""
        ft = skia.Font(tface(*FT[f]), z); L = ft.measureText(tx); x -= {'l': 0, 'm': L / 2, 'r': L}[an]
        for q in (s.c, s.k): q.save(); rot and q.rotate(math.degrees(rot), x + L / 2, y)
        if c is None: s.k.drawString(tx, x, y, ft, skia.Paint(AntiAlias=True, Color=skia.Color(0, 0, 0, int(255 * a))))
        else: s.k.drawString(tx, x, y, ft, skia.Paint(AntiAlias=True, BlendMode=skia.BlendMode.kClear)); s.c.drawString(tx, x, y, ft, skia.Paint(AntiAlias=True, Color=s.col(c, a)))
        s.c.restore(); s.k.restore(); return L
    def sign(s, tx, x, y, z=64, c='clear', zh=None):
        """A small pane with writing on it."""
        L = max(skia.Font(tface(*FT['en']), z).measureText(tx), skia.Font(tface(*FT['zh']), z * .72).measureText(zh) if zh else 0) + z * .8; h = z * (1.9 if zh else 1.2); s.pane([(x - L / 2, y - h / 2), (x + L / 2, y - h / 2), (x + L / 2, y + h / 2), (x - L / 2, y + h / 2)], c, 7, False); s.text(tx, x, y + z * (.32 if not zh else -.12), z); zh and s.text(zh, x, y + z * .70, z * .72, 'zh')
VS = '#version 330\nout vec2 uv; void main(){ uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2); gl_Position=vec4(uv*2.-1.,0,1); }'
FS = """#version 330
in vec2 uv; out vec4 o; uniform sampler2D col,key,ksoft; uniform vec3 sun; uniform vec3 sunc,skyc; uniform float fr; uniform vec4 win;
float h(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
float n(vec2 p){ vec2 a=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(a),h(a+vec2(1,0)),f.x),mix(h(a+vec2(0,1)),h(a+vec2(1,1)),f.x),f.y); }
float fbm(vec2 p){ return n(p)*.5+n(p*2.03+7.)*.27+n(p*4.1+3.)*.15+n(p*8.2)*.08; }
void main(){ vec2 P=vec2(1920.,1080.),s=vec2(uv.x*P.x,(1.-uv.y)*P.y); if(s.x<win.x||s.y<win.y||s.x>win.z||s.y>win.w){ o=vec4(0.); return; }
 float hgt=fbm(s*vec2(.012,.045))+.35*fbm(s*.08); vec2 e=vec2(2.,0.); vec2 g=vec2(fbm((s+e.xy)*vec2(.012,.045))-fbm((s-e.xy)*vec2(.012,.045)),fbm((s+e.yx)*vec2(.012,.045))-fbm((s-e.yx)*vec2(.012,.045))); vec2 q=(s+g*26.)/P;
 vec3 c=pow(texture(col,q).rgb,vec3(2.2)); float k=texture(key,s/P).a; vec2 d=(s-sun.xy)+g*340.; float r=length(d); vec3 L=skyc*(.80+.34*fbm(s*.0032+3.))+sunc*sun.z*(1.7*exp(-r*r/42000.)+.75*exp(-r/330.)+.20*exp(-r/900.));
 float str=.80+.42*fbm(s*vec2(.010,.09)+c.rg*40.)-.16*n(s*.35); vec3 t=pow(c,vec3(1.10))*L*str; float bub=smoothstep(.992,1.,h(floor(s/7.)))*smoothstep(3.,1.2,length(fract(s/7.)*7.-3.5)); t*=1.+bub*.8; t+=pow(c,vec3(.6))*sunc*sun.z*.10*exp(-r*r/16000.);
 float a=texture(ksoft,s/P).a; vec2 px=1.5/P; vec2 ng=vec2(texture(ksoft,s/P+vec2(px.x,0)).a-texture(ksoft,s/P-vec2(px.x,0)).a,texture(ksoft,s/P+vec2(0,px.y)).a-texture(ksoft,s/P-vec2(0,px.y)).a); vec3 nl=normalize(vec3(-ng*5.,1.)); float sp=pow(max(dot(nl,normalize(vec3(-.45,-.75,.62))),0.),14.); vec3 lead=vec3(.0065,.0070,.0085)*(1.+n(s*.6)*.7)+vec3(.055,.060,.072)*sp*(.6+.6*n(s*.22)); t*=1.-.42*smoothstep(.0,.55,a); o=vec4(mix(t,lead,k),1.); }"""
BLUR = '#version 330\nin vec2 uv; out vec4 o; uniform sampler2D i; uniform vec2 d; void main(){ vec3 c=vec3(0); float w=0.; for(int k=-12;k<=12;k++){ float g=exp(-float(k*k)/50.); c+=min(texture(i,uv+d*float(k)).rgb,vec3(5.))*g; w+=g; } o=vec4(c/w,1.); }'
POST = """#version 330
in vec2 uv; out vec4 o; uniform sampler2D i,b,b2; uniform float fade,fr; uniform vec4 win; uniform vec3 sun; float h(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); } float n(vec2 p){ vec2 a=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(a),h(a+vec2(1,0)),f.x),mix(h(a+vec2(0,1)),h(a+vec2(1,1)),f.x),f.y); }
void main(){ vec2 P=vec2(1920.,1080.),s=vec2(uv.x*P.x,(1.-uv.y)*P.y); vec3 c; bool in_=s.x>win.x&&s.y>win.y&&s.x<win.z&&s.y<win.w; vec3 g=texture(b,uv).rgb,g2=texture(b2,uv).rgb;
 if(in_) c=texture(i,uv).rgb+min(g,vec3(1.6))*.045+min(g2,vec3(1.2))*.05; else { float st=.55+.30*n(s*.02)+.22*n(s*.11)+.14*n(s*.6); float jt=s.y>win.w?smoothstep(2.,5.,abs(mod(s.x+90.,430.)-215.)):smoothstep(1.,4.,abs(mod(s.y,240.)-120.)); st*=.7+.3*jt; vec3 stone=vec3(.30,.27,.25)*st; vec2 q=uv; float w=0.; if(s.y>win.w){ float v=(s.y-win.w)/(P.y-win.w); q=vec2(uv.x+(uv.x-.5)*.04*v,1.-(win.w-40.-v*620.)/P.y); w=.95-.35*v; c=stone*(vec3(.030,.030,.036)+texture(b2,q).rgb*w*1.35); } else c=stone*(vec3(.022,.022,.027)+g2*.55); float ed=min(min(abs(s.x-win.x),abs(s.x-win.z)),min(abs(s.y-win.y),abs(s.y-win.w))); c*=smoothstep(0.,9.,ed)*.9+.1; }
 c=c*(2.51*c+.03)/(c*(2.43*c+.59)+.14); c=pow(clamp(c,0.,1.),vec3(1./2.2)); c*=fade; o=vec4(c+(h(gl_FragCoord.xy+mod(fr,50.)*2.9)-.5)*.007,1.); }"""
class Stage:
    def __init__(s, w=W, h=H):
        s.w, s.h = w, h; s.g = g = moderngl.create_standalone_context(); P = lambda f: g.program(vertex_shader=VS, fragment_shader=f); s.p, s.bl, s.po = P(FS), P(BLUR), P(POST); s.q = {p: g.vertex_array(p, []) for p in (s.p, s.bl, s.po)}; s.a = [np.zeros((1080, 1920, 4), 'u1') for _ in '12']; T = lambda w, h, d='f2': g.texture((w, h), 4, dtype=d); s.t = [g.texture((1920, 1080), 4) for _ in '123']; s.m, s.b1, s.b2, s.c1, s.c2, s.o = T(w, h), T(w // 4, h // 4), T(w // 4, h // 4), T(w // 16, h // 16), T(w // 16, h // 16), T(w, h, 'f1'); s.F = {q: g.framebuffer([q]) for q in (s.m, s.b1, s.b2, s.c1, s.c2, s.o)}
        for q in (*s.t, s.m, s.b1, s.b2, s.c1, s.c2): q.repeat_x = q.repeat_y = False
    def go(s, p, to, tex, **d):
        s.F[to].use(); [q.use(i) for i, q in enumerate(tex)]
        for k, v in d.items():
            if k in p: p[k].value = v
        s.q[p].render(vertices=3)
    def draw(s, fn, fr=0, fade=1.):
        S_ = []
        for a in s.a: a[:] = 0; S_.append(skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(1920, 1080, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType), a))
        b = Lead(S_[0].getCanvas(), S_[1].getCanvas()); b.sun = (1500, 200, 1.); b.sunc = (1., .84, .58); b.sky = (.95, 1., 1.08)
        for q in (b.c, b.k): q.save(); q.clipRect(skia.Rect.MakeLTRB(X0, Y0, X1, Y1))
        fn(b); b.c.restore(); b.k.restore(); b.k.drawRect(skia.Rect.MakeLTRB(X0 + 5, Y0 + 5, X1 - 5, Y1 - 5), b.pen(18)); sun, sunc, sky = b.sun, b.sunc, b.sky; [q.flushAndSubmit() for q in S_]; del b, S_
        s.t[0].write(s.a[0].tobytes()); s.t[1].write(s.a[1].tobytes()); k = cv2.GaussianBlur(s.a[1][..., 3], (0, 0), 3.2); z = np.zeros_like(s.a[1]); z[..., 3] = k; s.t[2].write(z.tobytes()); win = (float(X0), float(Y0), float(X1), float(Y1)); sun = tuple(map(float, sun))
        s.go(s.p, s.m, s.t, col=0, key=1, ksoft=2, sun=sun, sunc=tuple(map(float, sunc)), skyc=tuple(map(float, sky)), fr=float(fr), win=win)
        for x, y, src, m in ((s.b1, s.b2, s.m, 4), (s.c1, s.c2, s.b2, 16)): s.go(s.bl, x, [src], i=0, d=(m / s.w, 0.)); s.go(s.bl, y, [x], i=0, d=(0., m / s.h))
        s.go(s.po, s.o, [s.m, s.b2, s.c2], i=0, b=1, b2=2, fade=float(fade), fr=float(fr), win=win, sun=sun); return np.frombuffer(s.F[s.o].read(components=4), 'u1').reshape(s.h, s.w, 4)[::-1].copy()
class Shot:
    def __init__(s, d): s.id, s.start, s.end, s.lines = d['id'], d['start'], d['end'], d['lines']; s.dur = s.end - s.start
    def c(s, l, k=0): return s.lines[l]['caps'][k]['start'] - s.start
    def e(s, l): return s.lines[l]['end'] - s.start
    def w(s, l, word, n=0): return [a for x, a, _ in s.lines[l]['words'] if x.lower().strip('.,?!":') == word.lower()][n] - s.start
_t = None
def timeline():
    global _t
    if _t is None: _t = json.loads((HERE / 'build/timeline.json').read_text('utf8')); _t['S'] = [Shot(d) for d in _t['shots']]
    return _t
_cap = {}
def captions(im, t):
    """The words stand on the sill."""
    s = next((s for s in timeline()['S'] if s.start <= t < s.end + .3), None)
    for l in s.lines if s else ():
        for q in l['caps']:
            if not q['start'] < t < q['end']: continue
            a = min((t - q['start']) / .1, (q['end'] - t) / .1, 1); k = q['en'], im.shape[0]
            if k not in _cap:
                if len(_cap) > 6: _cap.clear()
                h, w = im.shape[:2]; z = h / 1080; b = np.zeros((h, w, 4), 'u1'); sf = skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(w, h, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType), b); cv = sf.getCanvas()
                for tx, f, size, y, c in ((q['en'], 'cap', 42, 986, (255, 249, 236)), (q['zh'], 'capzh', 34, 1040, (255, 214, 120))): ft = skia.Font(tface(*FT[f]), size * z); L = ft.measureText(tx); ft.setSize(size * z * min(1, 1780 * z / L)); L = ft.measureText(tx); cv.drawString(tx, (w - L) / 2, y * z, ft, skia.Paint(AntiAlias=True, Color=skia.Color(*c)))
                sf.flushAndSubmit(); del cv, sf; o = b.astype('f4'); m = o[..., 3:] / 255; g = m[..., 0]; sh = np.clip(cv2.GaussianBlur(g, (0, 0), 7 * z) * 2.2 + cv2.GaussianBlur(g, (0, 0), 22 * z) * 1.6, 0, .72); _cap[k] = m, o[..., :3] / np.maximum(m, 1e-3), sh[..., None]
            m, c, sh = _cap[k]; y0 = int(im.shape[0] * .85); x = im[y0:, :, :3].astype('f4') * (1 - sh[y0:] * a); x += (c[y0:] - x) * m[y0:] * a; im[y0:, :, :3] = np.clip(x + .5, 0, 255)
    return im
