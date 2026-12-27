"""A coloured shadow theatre. Puppets of dyed leather are drawn on layers; every layer has a distance from the cloth, and one lamp behind
them all throws its shadow: the farther a puppet is from the cloth, the larger and softer it falls. The genie is smoke in the same light."""
import json, math
from pathlib import Path
import cv2, moderngl, numpy as np, skia
from PIL import Image
HERE = Path(__file__).resolve().parent; W, H, FPS = 1920, 1080, 30; NL = 8; lerp = lambda a, b, u: a + (b - a) * u; APRON = 888
def ss(a, b, x): u = min(max((x - a) / (b - a), 0.), 1.); return u * u * (3 - 2 * u)
def keys(t, *k):
    if t <= k[0][0]: return float(k[0][1])
    for (a, x), (b, y) in zip(k, k[1:]):
        if t <= b: return lerp(x, y, ss(a, b, t))
    return float(k[-1][1])
def back(a, b, x, o=1.6): u = min(max((x - a) / (b - a), 0.), 1.) - 1; return 1 + u * u * ((o + 1) * u + o)      # arrives with a little overshoot
def osc(t, f, p=0.): return math.sin(2 * math.pi * f * t + p)
def rnd(i, k=0): x = math.sin(i * 127.1 + k * 311.7 + 7.3) * 43758.5453; return x - math.floor(x)
C = dict(white='ffffff', ink='170b06', dark='2c150b', wood='7a4420', bark='54301a', brown='9a5a2b', skin='f3b67c', tan='d98f55', straw='f7d274', amber='f0a22e', orange='e5701d', red='cf2a1c', crimson='961c22', rose='ee9080', green='3b8f4b', leaf='86b03c', teal='2a9a96', blue='3f6fc0', indigo='33408f', plum='7d3473', grey='9b8d80', cream='ffeccb', sausage='c4482a', snow='dfe6f2')
def rgb(c): c = C.get(c, c); return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))
COL = lambda c, a=1.: skia.Color(*rgb(c), int(255 * min(max(a, 0), 1))); _tf = {}; _k = []
def tface(n, w=None):
    if (n, w) not in _tf:
        t = skia.Typeface.MakeFromFile(str(HERE / f'build/fonts/{n}.ttf'))
        if w: c = skia.FontArguments.VariationPosition.Coordinates([skia.FontArguments.VariationPosition.Coordinate(int.from_bytes(b'wght', 'big'), w)]); a = skia.FontArguments(); a.setVariationDesignPosition(skia.FontArguments.VariationPosition(c)); _k.append((a, c)); t = t.makeClone(a)
        _tf[n, w] = t
    return _tf[n, w]
FT = dict(en=('GrenzeGotisch', 700), lab=('GrenzeGotisch', 560), zh=('XiaoWei', None), cap=('Vollkorn', 520), capzh=('NotoSerifSC', 600))
def _leather():
    """Mottled hide, used as a tint inside every dyed part, so that the grain moves with the puppet."""
    f = HERE / 'build/leather.png'
    if not f.exists():
        r = np.random.default_rng(3); x = np.zeros((512, 512)); q = [cv2.GaussianBlur(np.tile(r.normal(0, 1, (512, 512)), (3, 3)), (0, 0), s)[512:1024, 512:1024] for s in (1.2, 4, 14, 45)]
        for k, w in zip(q, (.18, .24, .32, .26)): x += k / k.std() * w
        Image.fromarray(np.uint8(np.clip(.885 + .085 * x, .55, 1) * 255)).convert('RGBA').save(f)
    return skia.Image.fromarray(np.array(Image.open(f)))
_hide, _dyed = None, {}
def hide(c):
    global _hide
    if _hide is None: _hide = _leather().makeShader(skia.TileMode.kRepeat, skia.TileMode.kRepeat, skia.SamplingOptions(skia.FilterMode.kLinear))
    if c not in _dyed: _dyed[c] = skia.Shaders.Blend(skia.BlendMode.kModulate, skia.Shaders.Color(COL(c)), _hide)      # made once: making one takes far longer than drawing with it
    return _dyed[c]
_dp = {}
def dyed(c, a=1.):
    """The paint for dyed leather. Making one takes longer than using it, so each is kept."""
    k = c, round(a * 32)
    if k not in _dp: q = skia.Paint(AntiAlias=True, Color=COL('white', k[1] / 32), BlendMode=skia.BlendMode.kMultiply); q.setShader(hide(c)); _dp[k] = q
    return _dp[k]
def spline(P, close=True, k=.5):
    """A smooth line through points; a point given with a third value 0 stays a corner."""
    n = len(P); q = skia.Path(); q.moveTo(*P[0][:2]); g = lambda i: P[i % n] if close else P[min(max(i, 0), n - 1)]
    for i in range(n if close else n - 1):
        a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2); kb, kc = (k if len(b) < 3 else 0), (k if len(c) < 3 else 0)
        q.cubicTo(b[0] + (c[0] - a[0]) * kb / 3, b[1] + (c[1] - a[1]) * kb / 3, c[0] - (d[0] - b[0]) * kc / 3, c[1] - (d[1] - b[1]) * kc / 3, c[0], c[1])
    if close: q.close()
    return q
def poly(P, close=True): q = skia.Path(); q.moveTo(*P[0]); [q.lineTo(*v) for v in P[1:]]; close and q.close(); return q
def circ(x, y, r, ry=None): q = skia.Path(); q.addOval(skia.Rect.MakeLTRB(x - r, y - (ry or r), x + r, y + (ry or r))); return q
def rect(x, y, w, h, r=0): q = skia.Path(); q.addRoundRect(skia.Rect.MakeXYWH(x, y, w, h), r, r); return q
class Brush:
    """Draws on one layer. part() makes one piece of leather: pieces that overlap darken one another, and holes let the lamp through."""
    def __init__(s, cv): s.c = cv; s.open = 0
    def paint(s, c, a=1., w=0, mode=None):
        q = skia.Paint(AntiAlias=True, Color=COL(c, a)); mode is not None and q.setBlendMode(mode)
        if w: q.setStyle(skia.Paint.kStroke_Style); q.setStrokeWidth(w); q.setStrokeCap(skia.Paint.kRound_Cap); q.setStrokeJoin(skia.Paint.kRound_Join)
        return q
    def push(s, x=0, y=0, rot=0., k=1., ky=None): s.c.save(); s.c.translate(x, y); rot and s.c.rotate(math.degrees(rot)); (k != 1 or ky) and s.c.scale(k, ky or k); return s
    def pop(s): s.c.restore(); return s
    _at = None
    def __enter__(s): return s
    def __exit__(s, *_): s.c.restore()
    def group(s, a=1.):
        """Everything until the end of the with block counts as one sheet; a below 1 makes it paler."""
        s.c.saveLayer(None, skia.Paint(BlendMode=skia.BlendMode.kMultiply, Alphaf=min(max(a, 0.), 1.))); return s
    def part(s, path, c, line=5., holes=None, edge='ink', a=1.):
        """One piece of leather. The holes are taken out of the shape before it is dyed; ink inside it stays inside it."""
        k = None
        if holes:
            k = Cutter(); holes(k)
            if k.cut.countPoints(): path_ = skia.Op(path, k.cut, skia.PathOp.kDifference_PathOp); path_ = path_ if path_ is not None else path
            else: path_ = path
        else: path_ = path
        s.c.drawPath(path_, dyed(c, a))
        if k and k.lines: s.c.save(); s.c.clipPath(path, True); [s.c.drawPath(q, s.paint(cc, a * aa, w, mode=skia.BlendMode.kMultiply)) for q, w, cc, aa in k.lines]; s.c.restore()
        if line: s.c.drawPath(path, s.paint(edge, a, line, mode=skia.BlendMode.kMultiply))
    def hole(s, *paths, w=0, a=1.): [s.c.drawPath(q, s.paint('white', a, w)) for q in paths]
    def ink(s, *paths, w=4., c='ink', a=1.): [s.c.drawPath(q, s.paint(c, a, w, mode=skia.BlendMode.kMultiply)) for q in paths]
    def dots(s, P, r=3.5): [s.c.drawCircle(x, y, r, s.paint('white')) for x, y in P]
    def rod(s, x0, y0, x1, y1, w=5, a=.55): s.c.drawLine(x0, y0, x1, y1, s.paint('bark', a, w, mode=skia.BlendMode.kMultiply))
    def width(s, tx, z, f='en'): return skia.Font(tface(*FT[f]), z).measureText(tx)
    def text(s, tx, x, y, z, c='ink', f='en', an='m', a=1., rot=0., mode=skia.BlendMode.kMultiply):
        ft = skia.Font(tface(*FT[f]), z); ft.setSubpixel(True); L = ft.measureText(tx); x -= {'l': 0, 'm': L / 2, 'r': L}[an]
        if rot: s.c.save(); s.c.rotate(math.degrees(rot), x + L / 2, y)
        s.c.drawString(tx, x, y, ft, s.paint(c, a, mode=mode)); rot and s.c.restore(); return L
    def both(s, en, zh, x, y, z, c='ink', an='m', a=1., gap=.92, zk=.78, f='lab'): s.text(en, x, y, z, c, f, an, a); s.text(zh, x, y + z * gap, z * zk, c, 'zh', an, a)
class Cutter:
    """Stands in for the brush inside part(): it collects the holes and the inked lines instead of drawing them."""
    def __init__(s): s.m = [skia.Matrix()]; s.cut = skia.Path(); s.lines = []
    def push(s, x=0, y=0, rot=0., k=1., ky=None): m = skia.Matrix(); m.preConcat(s.m[-1]); m.preTranslate(x, y); rot and m.preRotate(math.degrees(rot)); (k != 1 or ky) and m.preScale(k, ky or k); s.m.append(m); return s
    def pop(s): s.m.pop(); return s
    def _at(s, q): r = skia.Path(); q.transform(s.m[-1], r); return r
    def hole(s, *paths, w=0, a=1.):
        for q in paths:
            if w: r = skia.Path(); skia.Paint(Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join).getFillPath(q, r); q = r
            s.cut.addPath(s._at(q))
    def dots(s, P, r=3.5): [s.cut.addPath(s._at(circ(x, y, r))) for x, y in P]
    def ink(s, *paths, w=4., c='ink', a=1.): [s.lines.append((s._at(q), w, c, a)) for q in paths]

_pics = {}
def still(f):
    """For f(brush, x, y, ...): what it draws is recorded once for each set of arguments and only moved afterwards."""
    def g(b, x=0, y=0, *a, **k):
        if isinstance(b, Cutter): f(b.push(x, y), 0, 0, *a, **k); b.pop(); return
        key = f.__name__, a, tuple(sorted(k.items()))
        if key not in _pics:
            if len(_pics) > 4000: _pics.clear()
            r = skia.PictureRecorder(); f(Brush(r.beginRecording(skia.Rect.MakeLTRB(-3000, -3000, 3000, 3000))), 0, 0, *a, **k); _pics[key] = r.finishRecordingAsPicture()
        b.c.save(); b.c.translate(x, y); b.c.drawPicture(_pics[key]); b.c.restore()
    g.raw = f; return g
VS = '#version 430\nout vec2 uv; void main(){ uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2); gl_Position=vec4(uv*2.-1.,0,1); }'
NOISE = """float h(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
float n(vec2 p){ vec2 a=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(a),h(a+vec2(1,0)),f.x),mix(h(a+vec2(0,1)),h(a+vec2(1,1)),f.x),f.y); }
float fbm(vec2 p){ float a=.5,s=0.; for(int i=0;i<5;i++){ s+=a*n(p); p=mat2(1.6,1.2,-1.2,1.6)*p+7.; a*=.5; } return s/.96875; }
"""
FS1 = '#version 430\nin vec2 uv; out vec4 o; ' + ''.join(f'layout(binding={i}) uniform sampler2D l{i};\n' for i in range(NL)) + 'uniform float rad[%d],pale[%d]; uniform int cnt; uniform vec2 lamp; uniform vec3 light; uniform float time,reach,breeze;\nuniform vec4 g0,g1,g2,eye; uniform vec3 gcol;\n' % (NL, NL) + NOISE + """
vec3 lin(vec3 c){ return pow(c,vec3(2.2)); }
vec3 soft(sampler2D lay,vec2 px,float r){ vec2 P=vec2(1920.,1080.); if(r<.7) return lin(textureLod(lay,px/P,0.).rgb);
 vec3 s=vec3(0.); float l=max(log2(r/2.6),0.); const int N=44; float a0=0.; for(int k=0;k<N;k++){ float a=a0+float(k)*2.39996,q=sqrt((float(k)+.5)/float(N))*r; s+=lin(textureLod(lay,(px+vec2(cos(a)*.86,sin(a)*1.16)*q)/P,l).rgb); } return s/float(N); }
float seg(vec2 p,vec2 a,vec2 b,float ra,float rb){ vec2 d=b-a; float u=clamp(dot(p-a,d)/dot(d,d),0.,1.); return length(p-a-d*u)-mix(ra,rb,u); }
float smin(float a,float b,float k){ float q=max(k-abs(a-b),0.)/k; return min(a,b)-q*q*k*.25; }
// the genie: g0 = spout x,y, head x,y; g1 = size, amount, lean, arms; g2 = hands x,y,x,y; eye = open, look x, look y, smile
float genie(vec2 p,out float hole){ float z=g1.x; vec2 H=g0.zw; float t=time; hole=0.;
 vec2 w=vec2(fbm(p/z*2.1+vec2(0.,t*.42)),fbm(p/z*2.1+vec2(9.,t*.38)))-.5; float far=clamp(length((p-H)/z),0.,2.6); vec2 q=p+w*z*(.13+.30*smoothstep(.5,2.4,far));
 vec2 S=g0.xy,B=H+vec2(0.,z*1.22),M=mix(S,B,.45)+vec2(g1.z*z+sin(t*.7)*z*.16,0.);
 float d=length((q-H)*vec2(1.,.86))-z*.50; d=smin(d,seg(q,H+vec2(0.,z*.5),H+vec2(0.,z*.75),z*.22,z*.30),z*.3);
 d=smin(d,length((q-H-vec2(0.,z*1.12))*vec2(.62,1.))-z*.44,z*.4); d=smin(d,seg(q,B,M,z*.42,z*.22),z*.35); d=smin(d,seg(q,M,S,z*.22,z*.035),z*.30);
 d=smin(d,seg(q,H-vec2(0.,z*.45),H-vec2(z*.10,z*.86),z*.13,z*.05),z*.18);                                  // a twist of hair
 if(g1.w>0.){ vec2 a=H+vec2(-z*.62,z*1.02),b=H+vec2(z*.62,z*1.02); vec2 ea=mix(a,g2.xy,.5)+vec2(-z*.12,z*.22),eb=mix(b,g2.zw,.5)+vec2(z*.12,z*.22); d=smin(d,min(seg(q,a,ea,z*.20,z*.15),seg(q,ea,g2.xy,z*.15,z*.12)),z*.18); d=smin(d,min(seg(q,b,eb,z*.20,z*.15),seg(q,eb,g2.zw,z*.15,z*.12)),z*.18); }
 float e=smoothstep(z*.10,-z*.22,d); float body=e*(.80+.95*fbm(p/z*3.2+w*3.+vec2(0.,t*.55)))+.16*smoothstep(z*.5,0.,d)*fbm(p/z*2.6+vec2(3.,t*.6));
 for(int k=-1;k<2;k+=2){ vec2 c=(p-H)/z-vec2(.205*float(k)+eye.y*.05,-.06+eye.z*.05); c.x*=float(k); float op=eye.x; float up=.128*op-(c.x*c.x)*4.4+.12*c.x, lo=-.085*op*(1.-1.5*eye.w)+(c.x*c.x)*3.0*(1.-1.2*eye.w)+.10*c.x; float m=smoothstep(-.012,.012,min(up+c.y,-lo-c.y+0.)); float pu=smoothstep(.040,.050,length(c-vec2(eye.y*.045*float(k),eye.z*.03))); hole=max(hole,m*smoothstep(.02,.08,op)*mix(1.,pu,.93)); }
 return body; }
void main(){ vec2 px=vec2(uv.x*1920.,(1.-uv.y)*1080.); vec2 r=(vec2(n(px*.004+vec2(time*.25,0.)),n(px*.004+vec2(5.,time*.22)))-.5)*(2.+breeze*22.); vec2 q=px+r; vec3 T=vec3(1.);
""" + ''.join(f' if(cnt>{i}) T*=mix(soft(l{i},q,rad[{i}]),vec3(1.),pale[{i}]);\n' for i in range(NL)) + """ if(g1.y>0.){ float ho; float d=genie(q,ho); vec3 t=exp(-d*gcol*3.0*g1.y); T*=mix(t,vec3(1.),ho*g1.y); }
 float f=length((px-lamp)*vec2(.86,1.))/reach; vec3 E=light*pow(vec3(1.02,.93,.78),vec3(f*f*1.5))*(1.+.35*exp(-f*f*9.))/pow(1.+f*f,1.35); o=vec4(E*T,1.); }"""
FS2 = '#version 430\nin vec2 uv; out vec4 o; layout(binding=0) uniform sampler2D lit; layout(binding=1) uniform sampler2D wood; layout(binding=2) uniform sampler2D front; uniform vec2 lamp; uniform float time,fade,frame,fr,apron; uniform vec3 light,flame; uniform vec4 glow;\n' + NOISE + """
void main(){ vec2 px=vec2(uv.x*1920.,(1.-uv.y)*1080.); vec2 u=vec2(uv.x,1.-uv.y); vec2 uf=vec2(uv.x,uv.y);
 vec3 L=textureLod(lit,uf,0.).rgb; vec3 b=textureLod(lit,uf,3.).rgb*.07+textureLod(lit,uf,5.).rgb*.055+textureLod(lit,uf,7.).rgb*.035;
 float th=.5+.5*sin(px.x*2.05+n(px*vec2(.02,.004))*7.), tv=.5+.5*sin(px.y*2.05+n(px*vec2(.004,.02))*7.); float weave=1.+.035*(th*tv-.25)+.05*(n(px*vec2(.012,.42))-.5)+.05*(n(px*vec2(.42,.012))-.5)+.05*(fbm(px*.006+3.)-.5);
 float fold=.035*sin(px.x*.0072+1.3+.5*sin(px.y*.002))+.02*sin(px.x*.017+.6); vec3 c=(L*.92+b)*weave*(1.+fold);
 vec4 F=textureLod(wood,u,0.); vec3 spill=textureLod(lit,vec2(clamp(uv.x,.06,.94),clamp(uv.y,.24,.92)),6.).rgb*.9+textureLod(lit,vec2(.5),9.).rgb*.35;
 float m=max(F.a*frame,smoothstep(apron-1.,apron+1.,px.y)); float nearE=F.r; vec3 wd=vec3(.30,.155,.075)*(F.g*1.25)*(spill*(.10+.75*nearE)+.018)*(.8+.4*fbm(px*vec2(.004,.05)));
 c=mix(c,wd,m);
 vec4 A=textureLod(front,u,0.); vec3 ac=A.a>0.?pow(A.rgb/max(A.a,.001),vec3(2.2)):vec3(0.); c=mix(c,ac,A.a);
 if(glow.w>0.){ float d=length((px-glow.xy)*vec2(1.,.92)); c+=flame*glow.w*(.55*exp(-d/glow.z)+.16*exp(-d/(glow.z*4.))+.04*exp(-d/(glow.z*13.))); }
 c*=fade*fade; c=1.-exp(-1.62*c); c=mix(c,c*c*(3.-2.*c),.35); vec2 v=uv-.5; c*=1.-.42*dot(v,v); c=pow(max(c,0.),vec3(1./2.2));
 c+=(h(px+mod(fr,61.)*vec2(3.1,7.7))-.5)*.0085; o=vec4(c,1.); }"""
def _wood():
    """The carved frame: red = nearness to the light, green = carving, alpha = where the wood is."""
    f = HERE / 'build/wood.png'
    if not f.exists():
        y, x = np.mgrid[0:H, 0:W].astype('f4'); s = 58.; top = 50.; r = 130.; pi_ = math.pi
        dx = np.maximum(np.maximum(s + r - x, x - (W - s - r)), 0); dy = np.maximum(top + r - y, 0); d = np.where((dx > 0) & (dy > 0), np.hypot(dx, dy) - r, np.maximum(np.maximum(s - x, x - (W - s)), top - y))
        xm = np.minimum(x, W - x); th = np.arctan2(top + r - y, s + r - xm); along = np.where(xm > s + r, s + r - xm, np.where(y > top + r, r * pi_ / 2 + y - top - r, r * (pi_ / 2 - th))); d += 9 * np.abs(np.sin(along * pi_ / 54)) - 6; wood = np.clip(d + .5, 0, 1); ap = np.clip(y - APRON + .5, 0, 1); d2 = np.maximum(d, y - APRON); nearE = np.exp(-np.maximum(d2, 0) / 16.)
        d = np.where(y > APRON, 0, d); carve = 1 + .55 * np.sin(np.maximum(d, 0) / 5.5) * (d > 9) * (d < 40); u = x % 96 - 48; v = y - (APRON + 26); leaf = np.abs(np.hypot(u, v * 1.5) - 25) < 3.2; carve += np.where((y > APRON + 6) & (y < APRON + 46) & leaf, 1.1, 0); carve += np.where((np.abs(y - APRON - 50) < 2) | (np.abs(y - APRON - 5) < 1.6), .9, 0); nearE = np.maximum(nearE, np.where(y > APRON, np.exp(-(y - APRON) / 30.) * .85, 0))
        im = np.stack([nearE, np.clip(carve / 2.4, 0, 1), np.zeros_like(x), np.maximum(wood, ap * 0)], -1); im = cv2.GaussianBlur(im, (0, 0), .8); Image.fromarray(np.uint8(np.clip(im, 0, 1) * 255), 'RGBA').save(f)
    return np.array(Image.open(f))
class Page:
    """One moment of the show. at(z) gives the brush for puppets at distance z from the cloth (0 touches it, 1 is the lamp)."""
    def __init__(s, st, t): s.st = st; s.t = t; s.z = []; s.b = []; s.L = [960., 470.]; s.light = (1.0, .74, .40); s.power = 1.12; s.reach = 1050.; s.size = 82.; s.view = (960., 480., 1.); s.frame = 1.; s.fade = 1.; s.genie = None; s.glow = None; s.flame = (1., .62, .25); s.breeze = 0.; s.lift = 0.; s.pale = []; s.fb = None; s.apron = APRON
    def at(s, z=0., pale=0.):
        """pale lets the light through, 0 to 1. While the whole picture is lifted off the cloth, every layer is farther away and paler."""
        z = round(max(z, 0.) + .30 * s.lift, 3) + round(pale, 2) * 1e-6
        if z not in s.z:
            assert len(s.z) < NL, 'too many layers'; cv = s.st.sf[len(s.z)].getCanvas(); cv.restoreToCount(1); cv.resetMatrix(); cv.clear(0xffffffff); cv.scale(s.st.k, s.st.k); k = 1 / (1 - min(z, .93)); x, y, v = s.view
            cv.translate(s.L[0], s.L[1]); cv.scale(k, k); cv.translate(-s.L[0], -s.L[1]); cv.translate(960, 480); cv.scale(v, v); cv.translate(-x, -y); s.z.append(z); s.pale.append(1 - (1 - pale) * (1 - s.lift) ** 1.5); s.b.append(Brush(cv))
        return s.b[s.z.index(z)]
    @property
    def front(s):
        if s.fb is None: s.fb = Brush(s.st.sf[NL].getCanvas()); s.fb.c.restoreToCount(1); s.fb.c.resetMatrix(); s.fb.c.clear(0); s.fb.c.scale(s.st.k, s.st.k)
        return s.fb
class Stage:
    def __init__(s, w=W, h=H, k=1):
        """k draws the puppets on a finer grid, for a cover that is cut out of the picture."""
        s.w, s.h, s.k = w, h, k; s.g = g = moderngl.create_standalone_context(require=430); s.p1 = g.program(vertex_shader=VS, fragment_shader=FS1); s.p2 = g.program(vertex_shader=VS, fragment_shader=FS2); s.v1, s.v2 = g.vertex_array(s.p1, []), g.vertex_array(s.p2, [])
        KW, KH = round(W * k), round(H * k); info = skia.ImageInfo.Make(KW, KH, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType); s.tx, s.sf, s.a = [], [], []
        for i in range(NL + 1): t = g.texture((KW, KH), 4); t.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR); t.repeat_x = t.repeat_y = False; s.tx.append(t); s.a.append(np.zeros((KH, KW, 4), 'u1')); s.sf.append(skia.Surface.MakeRasterDirect(info, s.a[-1]))
        s.tx[NL].filter = (moderngl.LINEAR, moderngl.LINEAR); s.tx[NL].write(s.a[NL]); s.dirty = False
        s.lit = g.texture((KW, KH), 4, dtype='f2'); s.lit.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR); s.lit.repeat_x = s.lit.repeat_y = False; s.f1 = g.framebuffer([s.lit]); s.out = g.texture((w, h), 4); s.f2 = g.framebuffer([s.out]); s.wood = g.texture((W, H), 4, _wood().tobytes()); s.wood.filter = (moderngl.LINEAR, moderngl.LINEAR)
    def draw(s, fn, t=0., fade=1.):
        p = Page(s, t); flick = 1 + .018 * osc(t, 1.7) + .014 * osc(t, 3.9, 1.) + .010 * osc(t, 7.3, 2.); fn(p); n = len(p.z)
        for i in range(n): s.tx[i].write(s.a[i]); s.tx[i].build_mipmaps(); s.tx[i].use(i)
        if p.fb or s.dirty:
            if not p.fb: s.a[NL][:] = 0
            s.tx[NL].write(s.a[NL]); s.dirty = bool(p.fb)
        G = p.genie or {}; L = p.L; q = p.lift; p.light = tuple(lerp(a, c, q) for a, c in zip(p.light, (1.0, .74, .40))); p.power = lerp(p.power, 1.12, q)      # every picture comes from the same light and goes back to it
        k1 = dict(cnt=n, pale=(p.pale + [0.] * NL)[:NL], rad=[(p.size * z / (1 - min(z, .93)) if i < n else 0.) for i, z in enumerate((p.z + [0.] * NL)[:NL])], lamp=(L[0] + 3 * osc(t, 1.1), L[1] + 3 * osc(t, 1.6)), light=tuple(c * p.power * flick for c in p.light), time=t, reach=p.reach, breeze=p.breeze,
            g0=(*G.get('spout', (0, 0)), *G.get('head', (0, 0))), g1=(G.get('size', 100.), G.get('a', 1.) * (1 - q) ** 1.5 if G else 0., G.get('lean', 0.), 1. if 'hands' in G else 0.), g2=tuple(v for q in G.get('hands', ((0, 0), (0, 0))) for v in q), eye=(G.get('open', 1.), *G.get('look', (0., 0.)), G.get('smile', 0.)), gcol=G.get('col', (1.15, .62, .34)))
        for k, x in k1.items():
            if k in s.p1: s.p1[k].value = tuple(map(float, x)) if isinstance(x, tuple) else x
        s.f1.use(); s.v1.render(vertices=3); s.lit.build_mipmaps(); s.lit.use(0); s.wood.use(1); s.tx[NL].use(2); gl = p.glow or (0, 0, 1, 0)
        for k, x in dict(lamp=tuple(L), time=t, fade=fade * p.fade, frame=p.frame, fr=t * FPS, light=p.light, flame=tuple(p.flame), glow=(*gl[:3], gl[3] * flick), apron=float(p.apron)).items():
            if k in s.p2: s.p2[k].value = tuple(map(float, x)) if isinstance(x, tuple) else float(x)
        s.f2.use(); s.v2.render(vertices=3); im = np.frombuffer(s.out.read(), 'u1').reshape(s.h, s.w, 4)[::-1].copy(); return im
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
                h, w = im.shape[:2]; z = h / 1080; b = np.zeros((h, w, 4), 'u1'); sf = skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(w, h, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType), b); B = Brush(sf.getCanvas())
                for tx, f, size, y, c in ((q['en'], 'cap', 38, 987, 'fff3dc'), (q['zh'], 'capzh', 31, 1036, 'efc36a')): L = skia.Font(tface(*FT[f]), size * z).measureText(tx); B.text(tx, w / 2, y * z, size * z * min(1, 1660 * z / L), c, f, mode=skia.BlendMode.kSrcOver)
                sf.flushAndSubmit(); del sf, B; o = b.astype('f4'); m = o[..., 3:] / 255; col = o[..., :3] / np.maximum(m, 1e-3); g = m[..., 0]; sh = np.clip(cv2.GaussianBlur(g, (0, 0), 5 * z) * 1.9 + cv2.GaussianBlur(g, (0, 0), 16 * z) * 1.3, 0, .82); y0 = int(h * .85); _cap[k] = m[y0:], col[y0:], sh[y0:, :, None], y0
            m, c, sh, y0 = _cap[k]; x = im[y0:, :, :3].astype('f4'); x *= 1 - sh * a; x += (c - x) * m * a; im[y0:, :, :3] = np.clip(x + .5, 0, 255)
    return im
