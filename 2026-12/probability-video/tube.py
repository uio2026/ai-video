"""A television of 1974: the studio is drawn with Skia, 1440 by 1080, and then goes through tape, aerial and picture tube."""
import json, math
from pathlib import Path
import cv2, moderngl, numpy as np, skia
from PIL import Image
HERE = Path(__file__).resolve().parent; W, H, FPS = 1920, 1080, 30; PW, PH = 1440, 1080; lerp = lambda a, b, u: a + (b - a) * u; pi = math.pi; sin, cos = math.sin, math.cos
def ss(a, b, x): u = min(max((x - a) / (b - a), 0.), 1.); return u * u * (3 - 2 * u)
def back(a, b, x): u = min(max((x - a) / (b - a), 0.), 1.); return 1 + 2.2 * (u - 1) ** 3 + 1.2 * (u - 1) ** 2      # a little too far, and back
hop = lambda u: max(sin(pi * min(max(u, 0), 1)), 0); r_ = lambda *a: np.random.default_rng([abs(int(v)) % 99991 for v in a])
C = dict(orange='f07818', rust='b84414', brown='5a2c16', dark='2c160e', cream='fbe9c4', mustard='f2b21c', yellow='ffd84a', avocado='7c8c2c', green='3f9a4e', teal='1c8a8a', blue='3a78c8', navy='22345e', purple='8a4aa8', pink='f08aa8', magenta='d03a78', red='d8301e', white='fff8ea', grey='9a8e84', black='1c1210', skin='f0b080', silver='d6d2cc', tan='c89a62')
RGB = {k: tuple(int(v[i:i + 2], 16) for i in (0, 2, 4)) for k, v in C.items()}; _tf, _k = {}, []
def tface(n, w=None):
    if (n, w) not in _tf:
        t = skia.Typeface.MakeFromFile(str(HERE / f'build/fonts/{n}.ttf'))
        if w: a = skia.FontArguments(); c = skia.FontArguments.VariationPosition.Coordinates([skia.FontArguments.VariationPosition.Coordinate(int.from_bytes(b'wght', 'big'), w)]); a.setVariationDesignPosition(skia.FontArguments.VariationPosition(c)); _k.append((a, c)); t = t.makeClone(a)
        _tf[n, w] = t
    return _tf[n, w]
FT = dict(big=('Shrikhand', None), disp=('Righteous', None), zh=('KuaiLe', None), cap=('Bree', None), capzh=('NotoSansSC', 560)); _fz = None
def fuzz():
    """Felt: short fibres, lighter and darker than the cloth."""
    global _fz
    if _fz is None:
        g = np.random.default_rng(5); n = 512; a = g.normal(0, 1, (n, n)); x = np.zeros((n, n))
        for q in (.2, 1.1, 1.9, 2.7): K = np.zeros((9, 9), 'f4'); cv2.line(K, (int(4 - 4 * cos(q)), int(4 - 4 * sin(q))), (int(4 + 4 * cos(q)), int(4 + 4 * sin(q))), 1); x += cv2.filter2D(np.roll(a, int(q * 90)), -1, K / K.sum(), borderType=cv2.BORDER_WRAP if False else cv2.BORDER_REFLECT)
        x = x / x.std(); v = np.clip(226 + 20 * x, 120, 255).astype('u1'); im = np.dstack([v, v, v, np.full_like(v, 255)]).copy(); _fz = skia.Image.fromarray(im, colorType=skia.kRGBA_8888_ColorType).makeShader(skia.TileMode.kRepeat, skia.TileMode.kRepeat)
    return _fz
class Studio:
    def __init__(s, cv): s.c = cv; s.tape = 0.; s.tint = 1.; s.off = 0.
    def at(s, x=0, y=0, k=1., sy=None, rot=0.): s.c.save(); s.c.translate(x, y); s.c.rotate(math.degrees(rot)); s.c.scale(k, abs(k) if sy is None else sy); return s
    def __enter__(s): return s
    def __exit__(s, *a): s.c.restore()
    def path(s, P, close=False, smooth=True):
        if isinstance(P, skia.Path): return P
        q = skia.Path(); P = [tuple(map(float, v)) for v in P]; m = lambda a, b: ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        if smooth and close and len(P) > 3: q.moveTo(*m(P[-1], P[0])); [q.quadTo(*P[i], *m(P[i], P[(i + 1) % len(P)])) for i in range(len(P))]; q.close(); return q
        q.moveTo(*P[0])
        if smooth and len(P) > 2: [q.quadTo(*P[i], *m(P[i], P[i + 1])) for i in range(1, len(P) - 1)]; q.lineTo(*P[-1])
        else: [q.lineTo(*v) for v in P[1:]]
        close and q.close(); return q
    def col(s, c, a=1.): return skia.Color(*(RGB[c] if isinstance(c, str) else [int(min(max(v, 0), 255)) for v in c]), int(255 * min(max(a, 0), 1)))
    def pen(s, c, w, a=1.): return skia.Paint(AntiAlias=True, Color=s.col(c, a), Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join)
    def fill(s, P, c='white', a=1., smooth=True, felt=False, edge=None, ew=4., shade=True):
        q = s.path(P, True, smooth); s.c.drawPath(q, skia.Paint(AntiAlias=True, Color=s.col(c, a)))
        if felt:
            s.c.save(); s.c.clipPath(q, skia.ClipOp.kIntersect, True); p = skia.Paint(AntiAlias=True, Shader=fuzz(), BlendMode=skia.BlendMode.kMultiply); s.c.drawPaint(p); b = q.getBounds(); r = max(b.width(), b.height())
            if shade: e = s.pen('dark', r * .10, .34); e.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, max(r * .035, .5))); s.c.drawPath(q, e); l = skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(center=(b.centerX() - b.width() * .16, b.top() + b.height() * .24), radius=max(r * .55, 1), colors=[skia.Color(255, 240, 210, 84), skia.Color(255, 240, 210, 0)])); s.c.drawPaint(l)
            s.c.restore()
        edge and s.c.drawPath(q, s.pen(edge, ew))
    def line(s, P, w=4., c='black', a=1., smooth=True, close=False): s.c.drawPath(s.path(P, close, smooth), s.pen(c, w, a))
    def oval(s, x, y, rx, ry=None): ry = ry or rx; q = skia.Path(); q.addOval(skia.Rect.MakeLTRB(x - rx, y - ry, x + rx, y + ry)); return q
    def ell(s, x, y, rx, ry=None, c='white', **k): s.fill(s.oval(x, y, rx, ry), c, **k)
    def ring(s, x, y, rx, ry=None, w=4., c='black', a=1.): s.c.drawPath(s.oval(x, y, rx, ry), s.pen(c, w, a))
    def box(s, x, y, w, h, c='white', r=0., **k): q = skia.Path(); q.addRoundRect(skia.Rect.MakeXYWH(x, y, w, h), r, r); s.fill(q, c, **k)
    def glow(s, x, y, r, c='yellow', a=.6): R, G, B = RGB[c]; s.c.drawCircle(x, y, r, skia.Paint(AntiAlias=True, BlendMode=skia.BlendMode.kPlus, Shader=skia.GradientShader.MakeRadial(center=(x, y), radius=r, colors=[skia.Color(R, G, B, int(255 * a)), skia.Color(R, G, B, 0)])))
    def bulb(s, x, y, r, on=1., c='yellow'): s.ell(x, y, r, c=c if on > .5 else 'brown'); on > .5 and (s.ell(x, y, r * .55, c='white'), s.glow(x, y, r * 3.4, 'mustard', .45))
    def width(s, tx, z, f='disp'): return skia.Font(tface(*FT[f]), z).measureText(tx)
    def text(s, tx, x, y, z, c='white', f='disp', a=1., an='m', rot=0., out=None, ow=.12, drop=None):
        """Lettering with an outline and a drop shadow, as thick as the period demands."""
        ft = skia.Font(tface(*FT[f]), z); assert 0 not in ft.textToGlyphs(tx), (tx, f); L = ft.measureText(tx); x0 = x - {'l': 0, 'm': L / 2, 'r': L}[an]; s.c.save(); rot and s.c.rotate(math.degrees(rot), x0 + L / 2, y - z * .3)
        if drop: [s.c.drawString(tx, x0 + z * .018 * i, y + z * .018 * i, ft, s.pen(drop, z * (ow + .02), a)) for i in range(6, 0, -1)]
        if out: s.c.drawString(tx, x0, y, ft, s.pen(out, z * ow * 2, a))
        s.c.drawString(tx, x0, y, ft, skia.Paint(AntiAlias=True, Color=s.col(c, a))); s.c.restore(); return L
VS = '#version 330\nout vec2 uv; void main(){ uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2); gl_Position=vec4(uv*2.-1.,0,1); }'
BL = '#version 330\nin vec2 uv; out vec4 o; uniform sampler2D i; uniform vec2 d; void main(){ vec4 c=vec4(0); float w=0.; for(int k=-10;k<=10;k++){ float g=exp(-float(k*k)/36.); c+=texture(i,uv+d*float(k))*g; w+=g; } o=c/w; }'
FS = """#version 330
in vec2 uv; out vec4 o; uniform sampler2D i,b1,b2,cab; uniform float fr,fade,tape,tint,offs,T; uniform vec4 box;
float h(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); } float n1(float x){ float a=floor(x),f=fract(x); f=f*f*(3.-2.*f); return mix(h(vec2(a,3.)),h(vec2(a+1.,3.)),f); }
const mat3 YIQ=mat3(.299,.596,.211,.587,-.274,-.523,.114,-.322,.312); const mat3 RGB_=mat3(1.,1.,1.,.956,-.272,-1.106,.621,-.647,1.703);
vec3 tv(vec2 q){ float ln=floor(q.y*486.); float j=(h(vec2(ln,floor(fr*.25)))-.5)*.00022*(1.+tape*56.)+(n1(q.y*5.+fr*.05)-.5)*.0009*(1.+tape*30.); float tr=smoothstep(.985,1.,q.y)*(.02+.03*h(vec2(ln,fr+9.))); q.x+=j+tr; float roll=tape*.22*step(.55,tape)*sin(fr*.9); q.y=fract(q.y+roll);
 float y=dot(texture(i,q).rgb,vec3(.299,.587,.114)); float y1=dot(texture(i,q+vec2(-.0012,0.)).rgb,vec3(.299,.587,.114)); y=y+(y-y1)*.55; vec3 c=vec3(0.); float w=0.; for(int k=-6;k<=6;k++){ float g=exp(-float(k*k)/16.); c+=texture(i,q+vec2(float(k)*.0011+.0016,.0009)).rgb*g; w+=g; } c/=w; vec3 yq=YIQ*c; yq.x=y; yq.yz*=1.16*tint; yq.yz*=1.-tape*.7; vec3 r=RGB_*yq; r+=texture(b1,q).rgb*.10+texture(b2,q).rgb*.13; return r; }
void main(){ vec2 P=vec2(uv.x*1920.,(1.-uv.y)*1080.); vec4 cb=texture(cab,vec2(uv.x,1.-uv.y)); vec2 c=(P-box.xy)/box.zw; vec2 e=c*2.-1.; vec2 e2=e*(1.+vec2(.022,.030)*(e.yx*e.yx)); float rr=.10; vec2 d=abs(e2)-vec2(1.-rr); float edge=length(max(d,0.))+min(max(d.x,d.y),0.)-rr; vec3 col=cb.rgb;
 if(edge<.02){ vec2 q=e2*.5+.5; vec3 v=vec3(0.); if(offs<.001) v=tv(clamp(q,0.,1.)); else { float s=offs; float yy=abs(q.y-.5),xx=abs(q.x-.5); float hh=mix(.5,.003,min(s*2.2,1.)); float wd=mix(.5,.0,clamp((s-.45)*2.4,0.,1.)); if(yy<hh&&xx<wd) v=tv(vec2(q.x,.5+(q.y-.5)*.5/hh))+vec3(min(s*2.5,1.)*1.1); v+=vec3(.8,.9,1.)*exp(-yy*160.*(1.+s))*exp(-xx*8./(1.02-min(s,1.)))*min(s*3.,1.)*(1.-smoothstep(.85,1.,s)); }
  v=max(v,0.)*.93+.028; float sl=.5+.5*cos(q.y*360.*6.28318); v*=1.-.16*sl*(1.-.5*dot(v,vec3(.33))); float gr=h(gl_FragCoord.xy*.5+fr*7.3)-.5; v+=gr*(.013+tape*.5); float hum=smoothstep(0.,.5,abs(fract(q.y*.7-T*.045)-.5)*2.); v*=.985+.03*hum;
  float ln=floor(q.y*243.); float dr=step(.9992-tape*.03,h(vec2(ln,floor(fr))))*step(h(vec2(ln+5.,fr)),q.x)*step(q.x,h(vec2(ln+5.,fr))+.07+.2*tape); v=mix(v,vec3(.95),dr*.8); v*=1.-.34*pow(length(e*vec2(.82,.80)),3.2); v=pow(max(v,0.),vec3(1.02)); float gl=smoothstep(.25,1.,1.-length((e-vec2(-.55,-.72))*vec2(1.1,2.2)))*.045+smoothstep(.0,1.,1.-length((e-vec2(.62,.80))*vec2(1.3,3.)))*.020; v+=gl; col=mix(v,col,smoothstep(-.012,.004,edge)); }
 col*=fade; o=vec4(col+(h(gl_FragCoord.xy+mod(fr,50.))-.5)*.006,1.); }"""
BOX = (214., 22., 1382., 1036.)
def cabinet(w=1920, h=1080):
    """The set: walnut veneer, a loudspeaker, two knobs, and a name."""
    g = np.random.default_rng(9); y, x = np.mgrid[0:h, 0:w].astype('f4'); nz = lambda sx, sy, s: cv2.resize(g.random((max(int(h / sy), 2) + 2, max(int(w / sx), 2) + 2)).astype('f4'), (w, h), interpolation=cv2.INTER_CUBIC) * s; q = (x * .035 + nz(180, 520, 9.) + nz(14, 260, 1.1)); a = .5 + .5 * np.sin(q * 2.2); a = a * .5 + nz(3, 160, .5); b = np.stack([86 + 74 * a, 44 + 42 * a, 20 + 22 * a], 2); b *= (1 - .45 * np.abs(x / w * 2 - 1) ** 3)[..., None] * (1.02 - .25 * (y / h))[..., None]; im = np.dstack([np.clip(b, 0, 255).astype('u1'), np.full((h, w), 255, 'u1')]).copy(); sf = skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(w, h, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType), im); s = Studio(sf.getCanvas()); bx, by, bw, bh = BOX
    s.box(bx - 34, by - 16, bw + 68, bh + 32, (28, 18, 14), 120); s.box(bx - 26, by - 9, bw + 52, bh + 18, (62, 54, 48), 112); s.box(bx - 14, by - 2, bw + 28, bh + 6, (14, 10, 10), 104); X = 1786
    for Y, r, v in ((210, 76, '3'), (420, 62, '')): s.ell(X, Y, r + 12, c=(190, 180, 160)); s.ell(X, Y, r + 6, c=(40, 32, 28)); [s.line([(X + (r - 4) * cos(i * pi / 6), Y + (r - 4) * sin(i * pi / 6)), (X + (r + 3) * cos(i * pi / 6), Y + (r + 3) * sin(i * pi / 6))], 3, (220, 210, 190)) for i in range(12)]; s.ell(X, Y, r * .66, c=(202, 192, 172)); s.ell(X, Y, r * .56, c=(150, 140, 124)); s.box(X - 6, Y - r * .56, 12, r * .62, (240, 232, 214), 5)
    [s.box(X - 74, 560 + i * 26, 148, 12, (30, 18, 12), 6) for i in range(13)]; s.text('ORACLE', X, 960, 34, (226, 206, 160), 'disp'); s.text('COLOUR', X, 992, 18, (226, 206, 160), 'disp'); [s.box(44, 120 + i * 60, 92, 26, (46, 24, 14), 13, a=.5) for i in range(0)]; sf.flushAndSubmit(); del s, sf; return im
class Stage:
    def __init__(s, w=W, h=H, pw=PW, ph=PH, cab=None, box=BOX):
        s.w, s.h, s.pw, s.ph, s.box = w, h, pw, ph, box; s.g = g = moderngl.create_standalone_context(); P = lambda f: g.program(vertex_shader=VS, fragment_shader=f); s.bl, s.fs = P(BL), P(FS.replace('uv.x*1920.,(1.-uv.y)*1080.', f'uv.x*{w * 1080 // min(w, h) if min(w, h) != 1080 else w}.,(1.-uv.y)*{h * 1080 // min(w, h) if min(w, h) != 1080 else h}.')); s.q = {p: g.vertex_array(p, []) for p in (s.bl, s.fs)}; s.a = np.zeros((ph, pw, 4), 'u1'); s.t = g.texture((pw, ph), 4); s.b1 = [g.texture((pw // 4, ph // 4), 4, dtype='f2') for _ in '12']; s.b2 = [g.texture((pw // 12, ph // 12), 4, dtype='f2') for _ in '12']; c = cabinet() if cab is None else cab; s.cab = g.texture((c.shape[1], c.shape[0]), 4, c.tobytes()); s.o = g.texture((w, h), 4); s.F = {t: g.framebuffer([t]) for t in (*s.b1, *s.b2, s.o)}
        for t in (s.t, *s.b1, *s.b2, s.cab): t.repeat_x = t.repeat_y = False
    def draw(s, fn, fr=0, fade=1., T=0.):
        s.a[:] = 0; sf = skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(s.pw, s.ph, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType), s.a); b = Studio(sf.getCanvas()); fn(b); v = dict(tape=b.tape, tint=b.tint, offs=b.off); sf.flushAndSubmit(); del b, sf; s.t.write(s.a.tobytes()); src = s.t
        for (x, y), m in ((s.b1, 3.), (s.b2, 12.)):
            for to, fm, d in ((x, src, (m / s.pw, 0.)), (y, x, (0., m / s.ph))): s.F[to].use(); fm.use(0); s.bl['i'].value = 0; s.bl['d'].value = d; s.q[s.bl].render(vertices=3)
            src = y
        s.F[s.o].use(); [t.use(i) for i, t in enumerate((s.t, s.b1[1], s.b2[1], s.cab))]
        for k, q in dict(i=0, b1=1, b2=2, cab=3, fr=float(fr % 4096), fade=float(fade), T=float(T), box=s.box, **{k: float(x) for k, x in v.items()}).items():
            if k in s.fs: s.fs[k].value = q
        s.q[s.fs].render(vertices=3); return np.frombuffer(s.F[s.o].read(components=4), 'u1').reshape(s.h, s.w, 4)[::-1].copy()
class Shot:
    def __init__(s, d): s.id, s.start, s.end, s.lines = d['id'], d['start'], d['end'], d['lines']; s.dur = s.end - s.start
    def c(s, l, k=0): return s.lines[l]['caps'][k]['start'] - s.start
    def e(s, l): return s.lines[l]['end'] - s.start
    def w(s, l, word, n=0): return [a for x, a, _ in s.lines[l]['words'] if x.lower().strip('.,?!":') == word.lower()][n] - s.start
    def talk(s, t): return next((.25 + .75 * abs(sin(t * 13.)) for l in s.lines if l['start'] - s.start < t < l['end'] - s.start - .1), 0.)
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
                h, w = im.shape[:2]; z = h / 1080; b = np.zeros((h, w, 4), 'u1'); sf = skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(w, h, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType), b); cv = sf.getCanvas(); X = (BOX[0] + BOX[2] / 2) * z
                for tx, f, size, y, c in ((q['en'], 'cap', 42, 940, (255, 250, 232)), (q['zh'], 'capzh', 34, 992, (255, 216, 92))): ft = skia.Font(tface(*FT[f]), size * z); L = ft.measureText(tx); ft.setSize(size * z * min(1, 1240 * z / L)); L = ft.measureText(tx); cv.drawString(tx, X - L / 2, y * z, ft, skia.Paint(AntiAlias=True, Color=skia.Color(*c)))
                sf.flushAndSubmit(); del cv, sf; o = b.astype('f4'); m = o[..., 3:] / 255; g = m[..., 0]; sh = np.clip(cv2.GaussianBlur(g, (0, 0), 4 * z) * 2.6 + cv2.GaussianBlur(g, (0, 0), 18 * z) * 1.6, 0, .84); _cap[k] = m, o[..., :3] / np.maximum(m, 1e-3), sh[..., None]
            m, c, sh = _cap[k]; y0 = int(im.shape[0] * .81); x = im[y0:, :, :3].astype('f4') * (1 - sh[y0:] * a); x += (c[y0:] - x) * m[y0:] * a; im[y0:, :, :3] = np.clip(x + .5, 0, 255)
    return im
