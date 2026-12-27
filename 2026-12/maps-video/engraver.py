"""An engraver's bench: real coastlines on any projection, the lines of water along the shore, hatching, hand colouring and old paper."""
import json, math
from pathlib import Path
import cv2, moderngl, numpy as np, skia
from PIL import Image
HERE = Path(__file__).resolve().parent; W, H, FPS = 1920, 1080, 30; lerp = lambda a, b, u: a + (b - a) * u; pi = math.pi; sin, cos = math.sin, math.cos; rad = math.radians
def ss(a, b, x): u = min(max((x - a) / (b - a), 0.), 1.); return u * u * (3 - 2 * u)
hop = lambda u: max(sin(pi * min(max(u, 0), 1)), 0); r_ = lambda *a: np.random.default_rng([abs(int(v)) % 99991 for v in a])
C = dict(ink='2a211c', red='b8402c', green='7d9a5b', yellow='d9b24c', pink='d99a86', blue='7fa3ab', orange='dd8a3a', ochre='c08d4a', paper='efe2c6', white='f8f0dc', grey='a79b88', violet='a58aa0', brown='8a6242', skin='e8c4a0')
RGB = {k: tuple(int(v[i:i + 2], 16) for i in (0, 2, 4)) for k, v in C.items()}; _tf, _k = {}, []
def tface(n, w=None):
    if (n, w) not in _tf:
        t = skia.Typeface.MakeFromFile(str(HERE / f'build/fonts/{n}.ttf'))
        if w: a = skia.FontArguments(); c = skia.FontArguments.VariationPosition.Coordinates([skia.FontArguments.VariationPosition.Coordinate(int.from_bytes(b'wght', 'big'), w)]); a.setVariationDesignPosition(skia.FontArguments.VariationPosition(c)); _k.append((a, c)); t = t.makeClone(a)
        _tf[n, w] = t
    return _tf[n, w]
FT = dict(rm=('Fell', None), it=('FellItalic', None), sc=('FellSC', None), zh=('XiaoWei', None), cap=('Vollkorn', 560), capzh=('NotoSansSC', 540))
# ------------------------------------------------------------ projections: longitude, latitude and the middle of the cell, in radians, to x (right), y (up), z (towards us)
def merc(l, p, lc, pc): p = np.clip(p, rad(-58), rad(80)); return l, np.log(np.tan(pi / 4 + p / 2)) - .55, 0 * l
def plate(l, p, lc, pc): return l, p, 0 * l
def peters(l, p, lc, pc): return l * .7071, np.sin(p) * 1.4142, 0 * l
_R = np.array([[1, 0], [.9986, .062], [.9954, .124], [.99, .186], [.9822, .248], [.973, .31], [.96, .372], [.9427, .434], [.9216, .4958], [.8962, .5571], [.8679, .6176], [.835, .6769], [.7986, .7346], [.7597, .7903], [.7186, .8435], [.6732, .8936], [.6213, .9394], [.5722, .9761], [.5322, 1]])
def robin(l, p, lc, pc): d = np.abs(np.degrees(p)); g = np.arange(0, 91, 5); return .8487 * np.interp(d, g, _R[:, 0]) * l, 1.3523 * np.interp(d, g, _R[:, 1]) * np.sign(p), 0 * l
def heart(l, p, lc, pc): r = np.maximum(pi / 2 - p, 1e-6); e = l * np.cos(p) / r; return r * np.sin(e), 1.25 - r * np.cos(e), 0 * l
def _moll(p):
    q = p.copy()
    for _ in range(8): q = q - (2 * q + np.sin(2 * q) - pi * np.sin(p)) / np.maximum(2 + 2 * np.cos(2 * q), 1e-3)
    return np.clip(q, -pi / 2, pi / 2)
def goode(l, p, lc, pc):
    """The interrupted homolosine: equal areas, and the cuts are in the sea."""
    d = np.degrees(lc); c = np.where(pc > 0, np.where(d < -40, -100, 30), np.where(d < -100, -160, np.where(d < -20, -60, np.where(d < 80, 20, 140)))); c = np.radians(c.astype(float)); q = _moll(p); near = np.abs(p) < rad(40.737)
    return np.where(near, c + (l - c) * np.cos(p), c + .9003 * (l - c) * np.cos(q)), np.where(near, p, 1.4142 * np.sin(q) - .0528 * np.sign(p)), 0 * l
def gores(l, p, lc, pc): c = np.radians(np.floor(np.degrees(lc) / 30) * 30 + 15); return c + (l - c) * np.cos(p), p, 0 * l
def globe(lon=0., lat=0., r=1.4, roll=0.):
    def f(l, p, lc, pc):
        a = l - rad(lon); x = np.cos(p) * np.sin(a); y = np.sin(p); z = np.cos(p) * np.cos(a); s, c = sin(rad(lat)), cos(rad(lat)); y, z = y * c - z * s, y * s + z * c; s, c = sin(roll), cos(roll); return r * (x * c - y * s), r * (x * s + y * c), r * z
    return f
def mix(f, g, u, lift=0.):
    if u <= 0: return f
    if u >= 1: return g
    def h(*a): A, B = f(*a), g(*a); X, Y, Z = (p + (q - p) * u for p, q in zip(A, B)); return X, Y, Z + lift * min(u * 3, 1)
    return h
class Place:
    """A projection laid on the paper: middle, size, turn and bend."""
    def __init__(s, f, x=1040, y=478, k=225, rot=0., bend=None, tint=1., seam=1.): s.f, s.x, s.y, s.k, s.rot, s.bend, s.tint, s.seam = f, x, y, k, rot, bend, tint, seam
    def xy(s, l, p, lc=None, pc=None):
        l, p = np.asarray(l, float), np.asarray(p, float); X, Y, Z = s.f(l, p, l if lc is None else lc, p if pc is None else pc)
        if s.bend: X, Y = s.bend(X, Y)
        a, b = cos(s.rot), sin(s.rot); return s.x + s.k * (X * a - Y * b), s.y - s.k * (X * b + Y * a), Z
    def deg(s, lon, lat): x, y, z = s.xy(np.radians([lon]), np.radians([lat])); return float(x[0]), float(y[0]), float(z[0])
# ------------------------------------------------------------ the coastlines
CONT = {'Africa': 'yellow', 'Europe': 'pink', 'Asia': 'green', 'North America': 'ochre', 'South America': 'green', 'Oceania': 'pink', 'Antarctica': 'white', 'Seven seas (open ocean)': 'ochre'}; _land = {}
def shapes():
    """Rings of longitude and latitude by country; New Zealand is kept apart, as it so often is."""
    if not _land:
        g = json.loads((HERE / 'build/countries.geojson').read_text('utf8'))['features']; _land['all'] = [(f['properties']['NAME'], f['properties']['CONTINENT'], [np.array(p[0], float) for p in (f['geometry']['coordinates'] if f['geometry']['type'] == 'MultiPolygon' else [f['geometry']['coordinates']])]) for f in g]
    return _land['all']
def raster(nz=False, w=8192):
    f = HERE / f'build/land{int(nz)}.png'
    if not f.exists():
        h = w // 2; im = np.zeros((h, w, 4), 'u1'); S = 16
        for n, c, R in shapes():
            if n == 'New Zealand' and not nz: continue
            for r in R: q = np.round(np.stack([(r[:, 0] + 180) / 360 * w, (90 - r[:, 1]) / 180 * h], 1) * S).astype(np.int32); cv2.fillPoly(im, [q], (*[int(v) for v in RGB[CONT[c]]], 255), cv2.LINE_AA, 4)
        im[:int(h * .28), int(w * (240 / 360)):, :3][im[:int(h * .28), int(w * (240 / 360)):, 3] > 0] = RGB['green']; im[: int(h * .20), :int(w * 14 / 360), :3] = RGB['green']        # beyond the Urals the colour is Asia's
        m = im[..., 3] > 127; rgb = im[..., :3].copy()        # let the tint run out under the sea so that it never fades at the shore
        for _ in range(6): d = cv2.dilate(rgb, np.ones((5, 5), 'u1')); rgb = np.where(m[..., None], rgb, d)
        im[..., :3] = rgb; Image.fromarray(im).save(f, compress_level=1)
    return np.asarray(Image.open(f))
def outline(name, big=1):
    """The largest rings of a country, as longitude and latitude."""
    R = [r for n, c, R in shapes() if n == name for r in R]; return sorted(R, key=lambda r: -np.prod(np.ptp(r, 0)))[:big]
def carry(ring, dlon, dlat, about):
    """Slide a piece of the globe over the globe, the way you'd slide a cap: its size on the ball stays the same."""
    l, p = np.radians(ring[:, 0] - about[0]), np.radians(ring[:, 1]); v = np.stack([np.cos(p) * np.cos(l), np.cos(p) * np.sin(l), np.sin(p)], 1); a = rad(dlat); x, z = v[:, 0] * cos(a) - v[:, 2] * sin(a), v[:, 0] * sin(a) + v[:, 2] * cos(a); return np.degrees(np.arctan2(v[:, 1], x)) + about[0] + dlon, np.degrees(np.arcsin(np.clip(z, -1, 1)))
class Bench:
    """wash: hand colouring that also covers what lies below; ink: the burin; tone: how dark to hatch, and in which direction."""
    def __init__(s, wash, ink, tone): s.wash, s.ink, s.tone, s.all = wash, ink, tone, (wash, ink, tone)
    def at(s, x=0, y=0, k=1., sy=None, rot=0.):
        for q in s.all: q.save(); q.translate(x, y); q.rotate(math.degrees(rot)); q.scale(k, abs(k) if sy is None else sy)
        return s
    def __enter__(s): return s
    def __exit__(s, *a): [q.restore() for q in s.all]
    def path(s, P, close=False, smooth=True):
        if isinstance(P, skia.Path): return P
        q = skia.Path(); P = [tuple(map(float, v)) for v in P]; m = lambda a, b: ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        if smooth and close and len(P) > 3: q.moveTo(*m(P[-1], P[0])); [q.quadTo(*P[i], *m(P[i], P[(i + 1) % len(P)])) for i in range(len(P))]; q.close(); return q
        q.moveTo(*P[0])
        if smooth and len(P) > 2: [q.quadTo(*P[i], *m(P[i], P[i + 1])) for i in range(1, len(P) - 1)]; q.lineTo(*P[-1])
        else: [q.lineTo(*v) for v in P[1:]]
        close and q.close(); return q
    def fill(s, P, c='white', tone=0., ang=.25, line=2.6, a=1., smooth=True, lc='ink'):
        """A closed shape: colour, hatching of a darkness and direction (0..1 is half a turn), and an outline."""
        q = s.path(P, True, smooth); rgb = RGB[c] if isinstance(c, str) else c
        if a > 0: s.wash.drawPath(q, skia.Paint(AntiAlias=True, Color=skia.Color(*rgb, int(255 * a)))); s.ink.drawPath(q, skia.Paint(AntiAlias=True, BlendMode=skia.BlendMode.kDstOut, Color=skia.Color(0, 0, 0, int(255 * a)))); s.tone.drawPath(q, skia.Paint(AntiAlias=True, Color=skia.Color(int(255 * tone), int(255 * (ang % 1)), 0, 255)))
        if line: s.ink.drawPath(q, s._pen(line, lc))
    def _pen(s, w, c='ink', a=1.): return skia.Paint(AntiAlias=True, Color=skia.Color(*(RGB[c] if isinstance(c, str) else c), int(255 * a)), Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join)
    def line(s, P, w=2.6, c='ink', a=1., smooth=True, close=False): s.ink.drawPath(s.path(P, close, smooth), s._pen(w, c, a))
    def shade(s, P, tone=.5, ang=.25, smooth=True): s.tone.drawPath(s.path(P, True, smooth), skia.Paint(AntiAlias=True, Color=skia.Color(int(255 * tone), int(255 * (ang % 1)), 0, 255)))
    def ell(s, x, y, rx, ry=None, c='white', tone=0., ang=.25, line=2.6, a=1., lc='ink'): ry = ry or rx; q = skia.Path(); q.addOval(skia.Rect.MakeLTRB(x - rx, y - ry, x + rx, y + ry)); s.fill(q, c, tone, ang, line, a, lc=lc)
    def ring(s, x, y, rx, ry=None, w=2.6, c='ink', a=1.): ry = ry or rx; q = skia.Path(); q.addOval(skia.Rect.MakeLTRB(x - rx, y - ry, x + rx, y + ry)); s.ink.drawPath(q, s._pen(w, c, a))
    def dot(s, x, y, r, c='ink', a=1.): s.ink.drawCircle(x, y, r, skia.Paint(AntiAlias=True, Color=skia.Color(*RGB[c], int(255 * a))))
    def limb(s, P, w, c, tone=.3, ang=.55):
        q = s.path(P); s.ink.drawPath(q, s._pen(w + 4.4)); s.wash.drawPath(q, s._pen(w, c)); e = s._pen(w); e.setBlendMode(skia.BlendMode.kDstOut); s.ink.drawPath(q, e); e = s._pen(w); e.setColor(skia.Color(int(255 * tone), int(255 * (ang % 1)), 0, 255)); s.tone.drawPath(q, e)
    def ground(s, P, y, c='green', tone=.2, ang=.2, line=2.6):
        """A hill: smooth on top, and as low as y."""
        q = skia.Path(); m = lambda a, b: ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); q.moveTo(P[0][0], y); q.lineTo(*P[0]); [q.quadTo(*P[i], *m(P[i], P[i + 1])) for i in range(1, len(P) - 1)]; q.lineTo(*P[-1]); q.lineTo(P[-1][0], y); q.close(); s.fill(q, c, tone, ang, line)
    def clip(s): [q.clipRect(skia.Rect.MakeLTRB(75, 65, 1845, 899)) for q in s.all]
    def text(s, tx, x, y, z, c='ink', f='rm', a=1., an='m', rot=0., halo=0.):
        ft = skia.Font(tface(*FT[f]), z); assert 0 not in ft.textToGlyphs(tx), (tx, f); L = ft.measureText(tx); x -= {'l': 0, 'm': L / 2, 'r': L}[an]; s.ink.save(); rot and s.ink.rotate(math.degrees(rot), x + L / 2, y); halo and s.ink.drawString(tx, x, y, ft, s._pen(z * .2, 'white', halo * a)); s.ink.drawString(tx, x, y, ft, skia.Paint(AntiAlias=True, Color=skia.Color(*RGB[c], int(255 * a)))); s.ink.restore(); return L
VS = '#version 330\nout vec2 uv; void main(){ uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2); gl_Position=vec4(uv*2.-1.,0,1); }'
MV = '#version 330\nin vec3 p; in vec2 g; out vec2 ll; out float z; uniform vec2 P; void main(){ ll=g; z=p.z; gl_Position=vec4(p.x/P.x*2.-1.,1.-p.y/P.y*2.,-p.z*.05,1.); }'
MF = '#version 330\nin vec2 ll; in float z; layout(location=0) out vec4 a; layout(location=1) out vec4 b; layout(location=2) out vec4 c; uniform sampler2D land; uniform float tint; void main(){ if(z<-.001) discard; vec2 q=vec2(ll.x/360.+.5,.5-ll.y/180.); vec4 t=texture(land,q); a=vec4(t.a,1.,0.,1.); b=vec4(t.rgb,tint); c=vec4(ll,z,1.); }'
FS = """#version 330
in vec2 uv; out vec4 o; uniform sampler2D A,B,L,D,wash,ink,tone; uniform vec2 res; uniform float fr,seam,nib,grat,fade,sea; uniform vec3 seac; uniform vec4 box;
float h(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); } float n(vec2 p){ vec2 a=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(a),h(a+vec2(1,0)),f.x),mix(h(a+vec2(0,1)),h(a+vec2(1,1)),f.x),f.y); } float fbm(vec2 p){ return n(p)*.5+n(p*2.1+7.)*.27+n(p*4.3+3.)*.15+n(p*8.6)*.08; }
float hat(vec2 s,float d,float an,float sp){ float a=an*3.14159; vec2 u=vec2(cos(a),sin(a)); float x=dot(s,vec2(-u.y,u.x))/sp+.5*n(s*.02)+.10*n(s*.11); float w=d*.86; float f=abs(fract(x)-.5)*2.; return smoothstep(1.-w-.34,1.-w+.34,f)*step(.03,d); }
void main(){ vec2 P=vec2(1920.,1080.),s=vec2(uv.x*P.x,(1.-uv.y)*P.y); vec2 t=vec2(uv.x,1.-uv.y); vec2 px=P/res;
 float f1=fbm(s*.004),f2=fbm(s*.02+9.); vec3 pap=vec3(.962,.912,.800); pap*=1.-.10*f1-.05*f2-.035*smoothstep(.45,.5,abs(fract(s.x/31.)-.5))-.012*sin(s.y*1.9); float ed=min(min(s.x,P.x-s.x),min(s.y,P.y-s.y)); pap*=1.-.20*exp(-ed/70.)*(.6+.8*fbm(s*.012+4.)); float fox=smoothstep(.70,.80,n(s*.021+3.))*.10+smoothstep(.80,.9,n(s*.05))*.10; pap=mix(pap,vec3(.70,.50,.30),fox);
 float in_=step(box.x,s.x)*step(s.x,box.z)*step(box.y,s.y)*step(s.y,box.w); vec4 a=texture(A,uv)*in_; float cov=a.g,m=a.r; vec4 q=texture(B,uv); vec4 l=texture(L,uv); vec4 d=texture(D,t); vec3 c=pap; float blot=.72+.5*fbm(s*.013+2.);
 float inkm=0.;
 if(cov>.5){ float din=d.g,dout=d.r; float isl=smoothstep(.35,.65,m); vec3 tint=mix(vec3(1.),q.rgb*1.06,(.30+.50*exp(-din/16.))*blot*isl*q.a); tint=mix(tint,seac,(1.-isl)*(.30+.55*exp(-dout/26.))*blot*sea); c*=tint;
  float w=max(fwidth(m),.02); inkm=max(inkm,1.-smoothstep(.55,1.5,abs(m-.5)/w)); 
  float k=pow(max(dout-1.,0.)/3.3,.74); float dk=.74/3.3*pow(max(dout-1.,.4)/3.3,-.26); float wl=abs(fract(k)-.5); wl=.5-wl; float lp=wl/dk; inkm=max(inkm,(1.-isl)*(1.-smoothstep(.18,1.0,lp))*exp(-dout/34.)*.95*step(1.5,dout)*step(dout,95.));
  vec2 g=l.xy/15.; vec2 fw=fwidth(g); vec2 gl=(.5-abs(fract(g)-.5))/max(fw,1e-5); float gg=1.-smoothstep(.2,1.1,min(fw.x<.3?gl.x:9.,fw.y<.3?gl.y:9.)); inkm=max(inkm,gg*grat*mix(.55,.20,isl)*step(abs(l.y),89.)); inkm=max(inkm,isl*.55*exp(-din/5.)*hat(s,.55,.92,5.)*1.0); }
 inkm=max(inkm,d.b*seam*in_);
 vec4 wa=texture(wash,t); vec3 wc=wa.rgb/max(wa.a,.003); float mott=.80+.32*fbm(s*.03+21.); vec3 lay=pap*mix(vec3(1.),wc*1.08,.92*mott); c=mix(c,lay,wa.a); inkm*=1.-wa.a;
 vec4 to=texture(tone,t); float dk_=to.r*to.a; float ha=hat(s,min(dk_*1.15,.8),to.g,5.6); if(dk_>.55) ha=max(ha,hat(s,(dk_-.45)*1.1,to.g+.36,5.6)); inkm=max(inkm,ha*.9);
 vec4 ik=texture(ink,t); vec3 ic=ik.rgb/max(ik.a,.003); float press=.80+.24*n(s*.9)+.06*f2; c=mix(c,vec3(.165,.128,.108),clamp(inkm*press*.92,0.,1.)); c=mix(c,ic*(.92+.16*n(s*.7)),clamp(ik.a*press,0.,1.)*.97);
 c*=.985+.03*n(s*.35); c*=fade; o=vec4(c+(h(gl_FragCoord.xy+mod(fr,40.)*1.7)-.5)*.010,1.); }"""
_mesh = None
def mesh():
    """Two-degree cells in columns of ten, each with its own corners, so that a map may be cut between any two columns."""
    global _mesh
    if _mesh is None:
        lo, la = np.meshgrid(np.arange(-180, 180, 2.), np.arange(-90, 90, 2.)); lo, la = lo.ravel(), la.ravel(); l = np.stack([lo, lo + 2, lo + 2, lo], 1); p = np.stack([la, la, la + 2, la + 2], 1); lc = np.repeat((np.floor(lo / 10) * 10 + 5)[:, None], 4, 1); pc = np.repeat((la + 1)[:, None], 4, 1); n = len(lo); idx = (np.arange(n)[:, None] * 4 + np.array([0, 1, 2, 0, 2, 3])).astype('i4'); _mesh = [np.radians(v.ravel()) for v in (l, p, lc, pc)] + [np.stack([l.ravel(), p.ravel()], 1).astype('f4'), idx]
    return _mesh
class Stage:
    def __init__(s, w=W, h=H, pw=1920, ph=1080):
        s.w, s.h, s.pw, s.ph = w, h, pw, ph; s.g = g = moderngl.create_standalone_context(); s.mp = g.program(vertex_shader=MV, fragment_shader=MF); s.fs = g.program(vertex_shader=VS, fragment_shader=FS.replace('1920.,1080.', f'{pw}.,{ph}.')); s.q = g.vertex_array(s.fs, []); M = mesh(); s.vb = g.buffer(reserve=len(M[0]) * 12, dynamic=True); s.va = g.vertex_array(s.mp, [(s.vb, '3f', 'p'), (g.buffer(M[4].tobytes()), '2f', 'g')], g.buffer(M[5].tobytes())); s.land = {}
        T = lambda c, d: g.texture((w, h), c, dtype=d); s.A, s.B, s.L, s.D = T(4, 'f1'), T(4, 'f1'), T(4, 'f4'), T(4, 'f2'); s.dep = g.depth_renderbuffer((w, h)); s.gb = g.framebuffer([s.A, s.B, s.L], s.dep); s.o = g.framebuffer([T(4, 'f1')]); s.L.filter = moderngl.NEAREST, moderngl.NEAREST
        s.a = [np.zeros((ph, pw, 4), 'u1') for _ in '123']; s.t = [g.texture((pw, ph), 4) for _ in '123']
        for t in (s.A, s.B, s.L, s.D, *s.t): t.repeat_x = t.repeat_y = False
    def chart(s, nz):
        if nz not in s.land: im = raster(nz); t = s.g.texture((im.shape[1], im.shape[0]), 4, im.tobytes()); t.build_mipmaps(); t.anisotropy = 8.; t.repeat_x = True; t.repeat_y = False; s.land[nz] = t
        return s.land[nz]
    def draw(s, fn, fr=0, fade=1.):
        S_ = []
        for a in s.a: a[:] = 0; S_.append(skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(a.shape[1], a.shape[0], skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType), a))
        b = Bench(*[q.getCanvas() for q in S_]); b.maps, b.nz, b.grat, b.sea, b.seam, b.box, b.seac = [], False, 1., 1., 1., (52, 46, 1868, 918), (.76, .89, .89); fn(b); maps = b.maps; v = dict(grat=b.grat, sea=b.sea, seam=b.seam); seac = b.seac; box = b.box; nz = b.nz; [q.flushAndSubmit() for q in S_]; del b, S_; [t.write(a.tobytes()) for t, a in zip(s.t, s.a)]
        s.gb.use(); s.gb.clear(); s.g.enable(moderngl.DEPTH_TEST); M = mesh(); s.chart(nz).use(0); s.mp['land'].value = 0; s.mp['P'].value = (s.pw, s.ph)
        for m in maps: x, y, z = m.xy(*M[:4]); s.vb.write(np.stack([x, y, z], 1).astype('f4').tobytes()); s.mp['tint'].value = m.tint; s.va.render()
        s.g.disable(moderngl.DEPTH_TEST); d = np.zeros((s.h, s.w, 4), 'f2'); k = s.pw / s.w
        if maps:
            a = np.frombuffer(s.gb.read(components=2, attachment=0), 'u1').reshape(s.h, s.w, 2)[::-1]; cov = (a[..., 1] > 127).astype('u1'); sea = ((a[..., 0] < 128) & (cov > 0)).astype('u1'); f = lambda q: cv2.distanceTransform(q, cv2.DIST_L2, 5)
            d[..., 0] = np.minimum(f(1 - (cov & (1 - sea))) * k, 999); d[..., 1] = np.minimum(f(1 - sea) * k, 999); e = cov - cv2.erode(cov, np.ones((3, 3), 'u1')); d[..., 2] = np.clip(cv2.GaussianBlur(e.astype('f4'), (0, 0), .8) * 1.7, 0, 1)
        s.D.write(d.tobytes()); s.o.use(); [t.use(i) for i, t in enumerate((s.A, s.B, s.L, s.D, *s.t))]
        for i, n in enumerate(('A', 'B', 'L', 'D', 'wash', 'ink', 'tone')): s.fs[n].value = i
        for n, q in dict(res=(s.w, s.h), fr=float(fr), fade=float(fade), box=box, seac=seac, **{k_: float(x) for k_, x in v.items()}).items():
            if n in s.fs: s.fs[n].value = q
        s.q.render(vertices=3); return np.frombuffer(s.o.read(components=4), 'u1').reshape(s.h, s.w, 4)[::-1].copy()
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
    """Printed in the margin, under the frame."""
    s = next((s for s in timeline()['S'] if s.start <= t < s.end + .3), None)
    for l in s.lines if s else ():
        for q in l['caps']:
            if not q['start'] < t < q['end']: continue
            a = min((t - q['start']) / .1, (q['end'] - t) / .1, 1); k = q['en'], im.shape[0]
            if k not in _cap:
                if len(_cap) > 6: _cap.clear()
                h, w = im.shape[:2]; z = h / 1080; b = np.zeros((h, w, 4), 'u1'); sf = skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(w, h, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType), b); cv = sf.getCanvas()
                for tx, f, size, y, c in ((q['en'], 'cap', 42, 986, (34, 24, 20)), (q['zh'], 'capzh', 34, 1038, (140, 44, 28))): ft = skia.Font(tface(*FT[f]), size * z); L = ft.measureText(tx); ft.setSize(size * z * min(1, 1740 * z / L)); L = ft.measureText(tx); cv.drawString(tx, (w - L) / 2, y * z, ft, skia.Paint(AntiAlias=True, Color=skia.Color(*c)))
                sf.flushAndSubmit(); del cv, sf; o = b.astype('f4'); m = o[..., 3:] / 255; _cap[k] = m, o[..., :3] / np.maximum(m, 1e-3)
            m, c = _cap[k]; y0 = int(im.shape[0] * .85); x = im[y0:, :, :3].astype('f4'); x += (c[y0:] - x) * m[y0:] * a; im[y0:, :, :3] = np.clip(x + .5, 0, 255)
    return im
