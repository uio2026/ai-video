"""A drawing engine for things that are written on: bone, bronze, bamboo, stone, paper, lead type, wood and screens.

Skia draws four layers for each frame: `body` (the outline of the object), `cut` (red is carved away, green stands
up, blue is hot), `ink` (colour on the surface) and `top` (captions and labels). A shader then makes them one
material under a raking light. Letterforms are distance fields, so one can turn into another.
"""
import json, math, pathlib, re
from functools import lru_cache
import numpy as np, skia
HERE = pathlib.Path(__file__).parent; W, H, FPS = 1920, 1080, 30
INK = dict(black='#17130f', red='#b3261e', blue='#22385c', gold='#c9973c', white='#fbf5e6', paper='#efe4c9', cream='#f3e9d2', brown='#5b3a21', grey='#77706a', green='#4d6b4a', night='#0d0f14', jade='#5f9c86', sky='#9fc4cf')
L, BUF, c, now = {}, {}, None, 0.


# ---------- numbers ----------
def clamp(x, a=0., b=1.): return a if x < a else b if x > b else x
def lerp(a, b, k): return a + (b - a) * k
def ramp(t, a, b): return clamp((t - a) / (b - a)) if b > a else float(t >= a)
def ease(t, a=0., b=1.): k = ramp(t, a, b); return k * k * (3 - 2 * k)
def out(t, a=0., b=1.): return 1 - (1 - ramp(t, a, b)) ** 3
def inn(t, a=0., b=1.): return ramp(t, a, b) ** 3
def pop(t, a=0., d=.4): k = ramp(t, a, a + d); return 0. if k <= 0 else 1 + 2.4 * (k - 1) ** 3 + 1.4 * (k - 1) ** 2
def bump(t, a, b, f=.25): return ease(t, a, a + f) * (1 - ease(t, b - f, b))
@lru_cache(None)
def rnd(*k): return float(np.random.default_rng([int(abs(x) * 1000) + (x < 0) for x in k]).random())
def noise(x, s=0): i = math.floor(x); f = x - i; f = f * f * (3 - 2 * f); return lerp(rnd(i, s), rnd(i + 1, s), f) * 2 - 1


# ---------- layers, colour, paths ----------
@lru_cache(None)
def rgb(h): h = INK.get(h, h).lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def col(h, a=1.): return skia.Color(*rgb(h), int(255 * clamp(a)))
class on:
    """Draw on another layer: with on('cut'): ..."""
    def __init__(s, n): s.n = n
    def __enter__(s): global c; s.old = c; c = L[s.n].getCanvas(); s.name = cur[0]; cur[0] = s.n; c.save(); c.setMatrix(s.old.getTotalMatrix())
    def __exit__(s, *a): global c; c.restore(); c = s.old; cur[0] = s.name
cur = ['ink']
def paint(color, a=1.):
    """On `cut`, the colours are 'carve', 'raise' and 'heat', and they add up."""
    if color in ('carve', 'raise', 'heat'): v = int(255 * clamp(a)); return skia.Paint(AntiAlias=True, Color=skia.Color(*[v if color == k else 0 for k in ('carve', 'raise', 'heat')], 255), BlendMode=skia.BlendMode.kPlus)
    return skia.Paint(AntiAlias=True, Color=col(color, a))
class at:
    def __init__(s, x=0, y=0, k=1., r=0., f=1, px=0, py=0, sx=1., sy=1.): s.a = (x, y, k, r, f, px, py, sx, sy)
    def __enter__(s): x, y, k, r, f, px, py, sx, sy = s.a; c.save(); c.translate(x, y); c.translate(px, py); c.rotate(math.degrees(r)); c.scale(k * f * sx, k * sy); c.translate(-px, -py)
    def __exit__(s, *a): c.restore()
def path(pts, closed=True, smooth=True):
    p = skia.Path(); n = len(pts)
    if not smooth or n < 3: p.moveTo(*pts[0]); [p.lineTo(*q) for q in pts[1:]]; closed and p.close(); return p
    P = list(pts); g = (lambda i: P[i % n]) if closed else (lambda i: P[min(max(i, 0), n - 1)]); p.moveTo(*P[0])
    for i in range(n if closed else n - 1): a, b, d, e = g(i - 1), g(i), g(i + 1), g(i + 2); p.cubicTo(b[0] + (d[0] - a[0]) / 6, b[1] + (d[1] - a[1]) / 6, d[0] - (e[0] - b[0]) / 6, d[1] - (e[1] - b[1]) / 6, *d)
    return p
def ell(x, y, rx, ry=None, n=16, rot=0.): ry = rx if ry is None else ry; ca, sa = math.cos(rot), math.sin(rot); return [(x + rx * math.cos(i * math.tau / n) * ca - ry * math.sin(i * math.tau / n) * sa, y + rx * math.cos(i * math.tau / n) * sa + ry * math.sin(i * math.tau / n) * ca) for i in range(n)]
def shape(pts, color, a=1., smooth=True): c.drawPath(path(pts, True, smooth), paint(color, a))
def rect(x, y, w, h, color, a=1., r=0.): c.drawRoundRect(skia.Rect.MakeXYWH(x, y, w, h), r, r, paint(color, a))
def dot(x, y, r, color, a=1.): c.drawCircle(x, y, r, paint(color, a))
def line(pts, w=4., color='black', a=1., prog=1., smooth=True, dash=None):
    if prog <= 0 or a <= 0: return
    q = paint(color, a); q.setStyle(skia.Paint.kStroke_Style); q.setStrokeWidth(w); q.setStrokeCap(skia.Paint.kRound_Cap); q.setStrokeJoin(skia.Paint.kRound_Join)
    if prog < .999: q.setPathEffect(skia.TrimPathEffect.Make(0, max(prog, 1e-3)))
    elif dash: q.setPathEffect(skia.DashPathEffect.Make(list(dash), 0))
    c.drawPath(path(pts, False, smooth), q)
def scratch(pts, w=7., a=1., prog=1., smooth=False, layer='cut'):
    """A cut made with a point: carved, and a little darker inside."""
    with on(layer): line(pts, w, 'carve' if layer == 'cut' else 'black', a, prog, smooth)


# ---------- type ----------
FONT = dict(kai='WenKaiTC.ttf', kaib='WenKaiTC-Bold.ttf', zh='NotoSerifSC.ttf@600', tc='NotoSerifTC.ttf@700', head='Cormorant.ttf@700', body='Cormorant.ttf@600', cap='Alegreya-Medium.ttf', pix='DotGothic.ttf')
@lru_cache(None)
def face(n):
    f, _, w = FONT[n].partition('@'); t = skia.Typeface.MakeFromFile(str(HERE / 'build/fonts' / f)); assert t, f
    if w: A = skia.FontArguments; p = A.VariationPosition(A.VariationPosition.Coordinates([A.VariationPosition.Coordinate(int.from_bytes(b'wght', 'big'), float(w))])); a = A(); a.setVariationDesignPosition(p); t = t.makeClone(a)
    return t
@lru_cache(4000)
def font(n, s): f = skia.Font(face(n), s); f.setSubpixel(True); f.setEdging(skia.Font.Edging.kAntiAlias); f.setHinting(skia.FontHinting.kNone); return f
def tw(s, size, f='head'): return font(f, size).measureText(s)
def text(s, x, y, size, color='black', a=1., f='head', al='c'):
    if a <= 0 or size <= 0: return
    w = tw(s, size, f); c.drawString(s, x - (w / 2 if al == 'c' else w if al == 'r' else 0), y, font(f, size), paint(color, a))


# ---------- letterforms as distance fields ----------
G = 384
@lru_cache(None)
def field(n):
    """Signed distance (inside is positive) of a form: 馬-oracle from a drawing, 馬@kai from a font. In units of the box."""
    from scipy.ndimage import distance_transform_edt as edt
    f = HERE / 'build/fields' / f'{n}.npy'
    if f.exists(): return np.load(f)
    q = G * 2; s = skia.Surface(q, q); k = s.getCanvas(); k.clear(0)
    if '@' in n:
        ch, fo = n.split('@'); ft = font(fo, q * .86); p = ft.getPath(ft.textToGlyphs(ch)[0]); b = p.getBounds(); p.offset(q / 2 - b.centerX(), q / 2 - b.centerY()); k.drawPath(p, skia.Paint(AntiAlias=True, Color=0xFFFFFFFF))
    elif (g := HERE / f'build/glyphs/{n}.png').exists(): k.drawImageRect(skia.Image.open(str(g)), skia.Rect.MakeWH(q, q), skia.SamplingOptions(skia.CubicResampler.Mitchell()))
    else:
        svg = (HERE / f'build/glyphs/{n}.svg').read_bytes(); d = skia.SVGDOM.MakeFromStream(skia.MemoryStream(svg)); z = d.containerSize(); k.save(); k.scale(q / z.width(), q / z.height()); d.render(k); k.restore()
    m = s.toarray()[..., 3] > 127; ys, xs = np.where(m); assert len(ys), n
    if '@' not in n: w = max(np.ptp(ys), np.ptp(xs)) + 1; o = np.zeros((q, q), bool); z = q * .84 / w; import cv2; M = np.float32([[z, 0, q / 2 - z * (xs.min() + xs.max()) / 2], [0, z, q / 2 - z * (ys.min() + ys.max()) / 2]]); m = cv2.warpAffine((m * 255).astype('u1'), M, (q, q), flags=cv2.INTER_AREA) > 127
    d = (edt(m) - edt(~m)).astype('f4').reshape(G, 2, G, 2).mean((1, 3)) / q; f.parent.mkdir(exist_ok=True, parents=True); np.save(f, d); return d
@lru_cache(None)
def order(n):
    """0 to 1: when each point of a form is reached by a hand that starts at the top left and follows the shape."""
    import heapq
    f = HERE / 'build/fields' / f'{n}.order.npy'
    if f.exists(): return np.load(f)
    from scipy.ndimage import label, distance_transform_edt as edt
    q = 96; d = field(n).reshape(q, 4, q, 4).max((1, 3)); m = d > -.004; lab, k = label(m, np.ones((3, 3))); T = np.full((q, q), np.inf); t0 = 0.
    firsts = sorted(range(1, k + 1), key=lambda i: min(y * 1.6 + x for y, x in zip(*np.where(lab == i))))
    for i in firsts:
        ys, xs = np.where(lab == i); j = np.argmin(ys * 1.6 + xs); h = [(t0, ys[j], xs[j])]; T[ys[j], xs[j]] = t0
        while h:
            t, y, x = heapq.heappop(h)
            if t > T[y, x]: continue
            for dy, dx, w in ((0, 1, 1), (0, -1, 1.35), (1, 0, 1), (-1, 0, 1.5), (1, 1, 1.41), (1, -1, 1.41), (-1, 1, 1.6), (-1, -1, 1.9)):
                Y, X = y + dy, x + dx
                if 0 <= Y < q and 0 <= X < q and lab[Y, X] == i and t + w < T[Y, X]: T[Y, X] = t + w; heapq.heappush(h, (t + w, Y, X))
        t0 = T[lab == i].max() + 3
    iy, ix = edt(~m, return_distances=False, return_indices=True); T = T[iy, ix] / max(t0, 1); import cv2; T = cv2.resize(T.astype('f4'), (G, G), interpolation=cv2.INTER_LINEAR); np.save(f, T); return T
@lru_cache(60)
def fine(n, q, when=False):
    """The field of a form (or its writing order) at q points a side, so that a large form has smooth edges."""
    import cv2
    d = order(n) if when else field(n); return d if q == G else cv2.resize(cv2.GaussianBlur(d, (0, 0), .8) if not when else d, (q, q), interpolation=cv2.INTER_LINEAR if when else cv2.INTER_CUBIC)
def glyph(n, x, y, size, color='black', a=1., to=None, k=0., prog=1., bold=0., part=None):
    """Draw form n centred on (x, y), a fraction k of the way to form `to`, written up to prog, or only a part (x0, y0, x1, y1)."""
    if a <= 0 or size <= 1 or prog <= 0: return
    q = G if size <= 300 else 768 if size <= 680 else 1152; d = fine(n, q) if to is None or k <= 0 else fine(to, q) if k >= 1 else fine(n, q) * (1 - k) + fine(to, q) * k - .010 * math.sin(math.pi * k); v = np.clip(.5 + (d + bold) * max(min(size, q), 60) * .9, 0, 1)
    if prog < 1: v = v * np.clip((prog * 1.04 - fine(n, q, True)) * 40, 0, 1)
    if part: m = np.zeros_like(v); x0, y0, x1, y1 = [int(z * q) for z in part]; m[y0:y1, x0:x1] = 1; v = v * m
    v = (v * 255 * (clamp(a) if color in ('carve', 'raise', 'heat') else 1)).astype('u1'); r = skia.Rect.MakeXYWH(x - size / 2, y - size / 2, size, size); so = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)
    if color in ('carve', 'raise', 'heat'): z = np.zeros_like(v); im = np.dstack([v if color == q else z for q in ('carve', 'raise', 'heat')] + [np.full_like(v, 255)]); p = skia.Paint(BlendMode=skia.BlendMode.kPlus)
    else: R = rgb(color); im = np.dstack([np.full_like(v, q) for q in R] + [v]); p = skia.Paint(Alphaf=clamp(a))
    c.drawImageRect(skia.Image.fromarray(im.copy(), colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kUnpremul_AlphaType if color not in ('carve', 'raise', 'heat') else skia.kOpaque_AlphaType, copy=True), r, so, p)
def carve(n, x, y, size, a=1., stain=.55, **k):
    """A form cut into the surface, with a little dirt left in it."""
    with on('cut'): glyph(n, x, y, size, 'carve', a, **k)
    if stain: glyph(n, x, y, size, '#3a2414', stain * a, **k)


# ---------- the shader ----------
MAT = dict(bone=0, bronze=1, bamboo=2, stone=3, paper=4, lead=5, wood=6, screen=7)
FRAG = '''#version 330
uniform sampler2D body, cut, ink, top, soft; uniform vec2 R; uniform float T, seed, matA, matB, mixk, thick, fade, bgk; uniform vec4 cam; uniform vec3 light, lcol, bg; in vec2 uv; out vec4 o;
float h1(vec2 p){ p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); }
float vn(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+vec2(1,1)),f.x),f.y); }
float fbm(vec2 p){ float a=.5,s=0.; for(int i=0;i<5;i++){ s+=a*vn(p); p=mat2(1.6,1.2,-1.2,1.6)*p+7.1; a*=.5; } return s; }
float micro(vec2 p, float m){                       // the grain of each material, as height
  if(m<.5) return .35*fbm(p*vec2(.012,.05)+seed)+.10*vn(p*vec2(.05,.35))-.35*smoothstep(.80,.92,vn(p*vec2(.05,.16)+3.));
  if(m<1.5) return .55*fbm(p*.022+seed)+.20*vn(p*.18);
  if(m<2.5) return .22*vn(p*vec2(.9,.018)+seed)+.12*vn(p*vec2(.35,.01));
  if(m<3.5) return .5*fbm(p*.05+seed)+.25*vn(p*.4);
  if(m<4.5) return .10*fbm(p*vec2(.06,.10)+seed)+.06*vn(p*.7);
  if(m<5.5) return .10*vn(p*.6+seed)+.06*vn(p*vec2(.02,1.4));
  if(m<6.5) return .30*vn(p*vec2(.012,.32)+2.*fbm(p*.004+seed))+.10*vn(p*vec2(.03,1.1));
  return 0.; }
float height(vec2 p){ vec2 q=p/R; vec4 s=texture(soft,q); vec3 k=texture(cut,q).rgb; float m=mixk>.5?matB:matA; return s.a*thick - 10.*(.35*k.r+.65*s.r) + 15.*(.3*k.g+.7*s.g) + micro(p,m); }
vec3 base(vec2 p, float m, out float gloss, out float metal){
  gloss=.15; metal=0.; float f=fbm(p*.006+seed), g=fbm(p*.03+seed*2.);
  if(m<.5){ gloss=.28; vec3 k=mix(vec3(.90,.81,.62),vec3(.68,.50,.29),smoothstep(.35,.75,f)); return k*mix(.80,1.06,g)*(1.-.25*smoothstep(.80,.92,vn(p*vec2(.05,.16)+3.))); }
  if(m<1.5){ gloss=.85; metal=.8; vec3 k=mix(vec3(.38,.27,.13),vec3(.20,.17,.10),g); float v=smoothstep(.50,.68,f+.25*(g-.5)); gloss*=1.-.8*v; metal*=1.-v; return mix(k,vec3(.26,.46,.37)*(.7+.6*g),v); }
  if(m<2.5){ gloss=.30; return mix(vec3(.74,.60,.36),vec3(.56,.40,.20),.6*f+.5*vn(p*vec2(.5,.012)))*(.86+.2*g); }
  if(m<3.5){ gloss=.12; return vec3(.12,.115,.11)*(.65+.9*g); }
  if(m<4.5){ gloss=.04; float fi=smoothstep(.72,.9,vn(p*vec2(.03,.4)+9.))*.05; return vec3(.93,.87,.74)*(.94+.10*f)-fi; }
  if(m<5.5){ gloss=.75; metal=.7; return vec3(.44,.45,.47)*(.7+.5*g); }
  if(m<6.5){ gloss=.35; return mix(vec3(.36,.18,.085),vec3(.17,.075,.035),.5*f+.6*vn(p*vec2(.012,.30)+2.*fbm(p*.004+seed))); }
  gloss=0.; return vec3(.025,.035,.05); }
void main(){
  vec2 p0=vec2(uv.x,1.-uv.y)*R; vec3 ro=vec3(R*.5+cam.xy,1500./cam.w), rd=normalize(vec3((p0-R*.5)*1.,-1500.)); float ca=cos(cam.z),sa=sin(cam.z); // cam: slide, tilt, zoom
  rd=vec3(rd.x, rd.y*ca+rd.z*sa, -rd.y*sa+rd.z*ca); ro.y+=ro.z*sa/ca; float t=(ro.z-14.)/-rd.z; vec3 q=ro+rd*t; float st=20./-rd.z/14.;
  for(int i=0;i<14;i++){ if(q.z<height(q.xy)) break; q+=rd*st; } vec2 p=q.xy, u=p/R; float bod=texture(body,u).r; vec4 s=texture(soft,u);
  float e=1.2; vec3 n=normalize(vec3(height(p-vec2(e,0))-height(p+vec2(e,0)),height(p-vec2(0,e))-height(p+vec2(0,e)),2.*e*1.6));
  float m=matA; if(mixk>0.&&mixk<1.){ float b=fbm(p*.008+3.)*.9+.05; if(b<mixk*1.1) m=matB; } else if(mixk>=1.) m=matB;
  float gl,me; vec3 a=base(p,m,gl,me); vec3 ct=texture(cut,u).rgb; vec4 ik=texture(ink,u); if(m>2.5&&m<3.5){ a=mix(a,vec3(.86,.83,.76),smoothstep(.25,.75,ct.r)); }    // a rubbing: what is carved stays white
  float bleed=(m>3.5&&m<4.5||m>1.5&&m<2.5)?.86+.22*vn(p*.25):1.; a=mix(a,a*.12+ik.rgb/max(ik.a,.001)*.88,ik.a*clamp(bleed,0.,1.)); if(ik.a>.5){ me*=.3; gl*=.6; }
  vec3 lp=vec3(light.xy*R,light.z*600.), l=normalize(lp-vec3(p,0.)), v=normalize(ro-vec3(p,0.)), hv=normalize(l+v); float nl=max(dot(n,l),0.), at=1./(1.+.26*pow(length(lp.xy-p)/900.,2.));
  float sh=1.; float h0=height(p); for(int i=1;i<9;i++){ vec2 pp=p+l.xy*float(i)*3.2; sh=min(sh,1.-.16*clamp(height(pp)-h0-l.z*float(i)*3.2,0.,5.)); }
  float ao=clamp(1.-.30*s.r+.0*s.g,.45,1.); vec3 c=a*(1.-.6*me)*(.30*ao+1.10*nl*at*sh)*lcol; float sp=pow(max(dot(n,hv),0.),mix(10.,70.,gl)); c+=(gl*.55*sp*mix(vec3(1),a*3.2,me)*at*sh+me*a*.7*pow(max(n.y*-.5+.6,0.),2.))*lcol;
  if(m>6.5){ vec2 g=fract(p/4.); float px=smoothstep(0.,.25,g.x)*smoothstep(1.,.75,g.x)*smoothstep(0.,.25,g.y)*smoothstep(1.,.75,g.y); vec3 gg=ik.rgb; c=vec3(.012,.018,.03)+gg*(.72+.55*px)+textureLod(ink,u,4.).rgb*.22; }
  c+=vec3(1.9,.55,.10)*pow(s.b,1.5)*(1.-.35*vn(p*.08+T*2.))+vec3(1.,.8,.5)*pow(ct.b,3.)*.8;
  // the table behind, with the object's shadow
  vec2 pb=p0/R; vec2 sd=(vec2(.5)-light.xy)*.05; float shd=textureLod(soft,pb+sd*vec2(-1.,-1.)-vec2(0.,cam.z*.06),3.).a; float bl=.5+.7*exp(-2.2*length((p0/R-light.xy)*vec2(1.4,1.))); vec3 b=bg*(.78+.45*fbm(p0*.01))*(.92+.12*vn(p0*vec2(.9,.12)))*bl*(1.-.72*shd*bgk);
  float k=smoothstep(.35,.65,bod); c=mix(b*lcol,c,k); c*=1.-.30*pow(length((p0/R-.5)*vec2(1.25,1.05)),2.6)*1.6; c=c*(1.+.10*c)/(1.+.22*c); c=pow(max(c,0.),vec3(.88)); c+=(h1(p0+fract(T)*97.)-.5)*.022;
  vec4 tp=texture(top,vec2(uv.x,1.-uv.y)); c=c*fade*(1.-tp.a)+tp.rgb; o=vec4(c,1.); }'''
BLUR = '''#version 330
uniform sampler2D s, s2; uniform vec2 d; uniform int first; in vec2 uv; out vec4 o;
void main(){ vec4 a=vec4(0); float w=0.; for(int i=-9;i<=9;i++){ float k=exp(-float(i*i)/18.); vec2 q=uv+d*float(i); a+=k*(first==1?vec4(texture(s,q).rgb,texture(s2,q).r):texture(s,q)); w+=k; } o=a/w; }'''
_g = None
class GPU:
    def __init__(s):
        import moderngl as gl
        s.x = x = gl.create_standalone_context(); vs = '#version 330\nin vec2 p; out vec2 uv; void main(){ uv=p*.5+.5; gl_Position=vec4(p,0,1); }'; vb = x.buffer(np.array([-1, -1, 3, -1, -1, 3], 'f4').tobytes())
        s.main, s.blur = x.program(vertex_shader=vs, fragment_shader=FRAG), x.program(vertex_shader=vs, fragment_shader=BLUR); s.va, s.vb = x.vertex_array(s.main, [(vb, '2f', 'p')]), x.vertex_array(s.blur, [(vb, '2f', 'p')])
        s.tex = {k: x.texture((W, H), 4) for k in ('body', 'cut', 'ink', 'top')}; s.f = [x.texture((W // 2, H // 2), 4, dtype='f2') for _ in range(2)]; s.fb = [x.framebuffer([t]) for t in s.f]; s.out = x.framebuffer([x.texture((W, H), 4)])
        for t in (*s.tex.values(), *s.f): t.repeat_x = t.repeat_y = False; t.filter = (gl.LINEAR_MIPMAP_LINEAR if t in (s.tex['ink'], s.tex['body'], s.f[1]) else gl.LINEAR, gl.LINEAR)      # only these get mipmaps
        for i, k in enumerate(('body', 'cut', 'ink', 'top')): s.main[k].value = i
        s.main['soft'].value = 4; s.blur['s'].value = 5; s.blur['s2'].value = 6; s.main['R'].value = (W, H)
    def render(s, q):
        import moderngl as gl
        for k, t in s.tex.items(): t.write(BUF[k]); k in ('ink', 'body') and t.build_mipmaps()
        s.x.disable(gl.BLEND)
        for i in (0, 1):
            s.fb[i].use(); (s.tex['cut'] if i == 0 else s.f[0]).use(5); s.tex['body'].use(6); s.blur['first'].value = int(i == 0); s.blur['d'].value = (1.5 / W, 0) if i == 0 else (0, 1.5 / H); s.vb.render()
        s.f[1].build_mipmaps(); s.out.use(); [t.use(i) for i, t in enumerate(s.tex.values())]; s.f[1].use(4)
        for k, v in q.items():
            if k in s.main: s.main[k].value = v
        s.va.render(); return np.frombuffer(s.out.read(components=4), 'u1').reshape(H, W, 4)[::-1]


def begin(t):
    global c, now
    now = t; cur[0] = 'ink'
    for k in ('body', 'cut', 'ink', 'top'):
        if k not in L: BUF[k] = np.zeros((H, W, 4), 'u1'); L[k] = skia.Surface(BUF[k], colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kPremul_AlphaType)      # Skia draws straight into the array that goes to the graphics card
        z = L[k].getCanvas(); z.restoreToCount(1); z.resetMatrix(); z.clear(skia.ColorBLACK if k in ('body', 'cut') else 0)
    c = L['ink'].getCanvas()
def finish(mat='bone', to=None, mix=0., light=(.25, .2, .55), lcol=(1.12, 1., .84), bg=(.115, .085, .070), cam=(0, 0, .10, 1.), thick=16., fade=1., seed=1., shadow=1.):
    """Turn the layers into a picture. cam: slide x, slide y, tilt, zoom. light: x, y (0 to 1) and height."""
    global _g
    if _g is None: _g = GPU()
    for s in L.values(): s.flushAndSubmit()
    return _g.render(dict(T=now, seed=float(seed), matA=float(MAT[mat]), matB=float(MAT[to or mat]), mixk=float(mix), thick=float(thick), fade=float(fade), bgk=float(shadow), cam=tuple(map(float, cam)), light=tuple(map(float, light)), lcol=tuple(map(float, lcol)), bg=tuple(map(float, bg))))


# ---------- time ----------
@lru_cache(None)
def timeline(): return json.loads((HERE / 'build/timeline.json').read_text('utf8'))
class Shot:
    def __init__(s, d): s.id, s.start, s.end, s.lines = d['id'], d['start'], d['end'], d['lines']; s.dur = s.end - s.start; s.words = [(re.sub(r"[^\w']", '', w).lower(), a - s.start, b - s.start) for l in s.lines for w, a, b in l['words']]
    def cue(s, w, n=0):
        """When a word is spoken, counted from the start of the shot."""
        q = [a for x, a, _ in s.words if x == w.lower()]; assert len(q) > n, (s.id, w, n, [x[0] for x in s.words]); return q[n]
    def line(s, i): l = s.lines[i]; return l['start'] - s.start, l['end'] - s.start
    def cap(s, i, j): return s.lines[i]['caps'][j]['start'] - s.start
@lru_cache(None)
def shots(): return [Shot(d) for d in timeline()['shots']]
