"""Water: a rasterizer for solid bodies, bodies of glass and points of light, in a sea that takes the colours away one after another."""
import json, math
from pathlib import Path
import cv2, moderngl, numpy as np, skia
from PIL import Image
HERE = Path(__file__).resolve().parent; W, H, FPS = 1920, 1080, 30; lerp = lambda a, b, u: a + (b - a) * u; pi = math.pi; sin, cos = math.sin, math.cos; F = 1 / math.tan(math.radians(25))
def ss(a, b, x): u = min(max((x - a) / (b - a), 0.), 1.); return u * u * (3 - 2 * u)
hop = lambda u: max(sin(pi * min(max(u, 0), 1)), 0); r_ = lambda *a: np.random.default_rng([abs(int(v)) % 99991 for v in a]); A = lambda *a: np.array(a, 'f8')
def rgb(h): return np.array([(int(h[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)])
def rot(yaw=0., pitch=0., roll=0.):
    """Turn a body that looks along +x: yaw about the vertical, pitch nose up, roll about its own axis."""
    a, b, c = yaw, pitch, roll; Y = np.array([[cos(a), 0, sin(a)], [0, 1, 0], [-sin(a), 0, cos(a)]]); P = np.array([[cos(b), -sin(b), 0], [sin(b), cos(b), 0], [0, 0, 1]]); R = np.array([[1, 0, 0], [0, cos(c), -sin(c)], [0, sin(c), cos(c)]]); return Y @ P @ R
class Sea:
    """Everything in one frame. Solid bodies hide each other, glass only adds light, points are lamps and snow."""
    def __init__(s, cam, look=(0., 0.), D=0.): s.cam, s.look, s.D = np.asarray(cam, float), look, D; s.solid, s.glass, s.pts, s.lights = [], [], [], []; s.lamp = 0.; s.sun = None; s.snow = 0.; s.level = 9.; s.dim = 1.; s.T = 0.; s.fog = .035; s.rock = 0.; s.M, s.P = np.eye(3), np.zeros(3)
    def at(s, pos, k=1., R=None): s.M, s.P = (np.eye(3) if R is None else R) * k, np.asarray(pos, float); return s
    def world(s, V): return V @ s.M.T + s.P
    def surf(s, V, alb, emi=(0, 0, 0), glass=None, close=False):
        """A sheet of points (n, m, 3) becomes a surface. glass: how strongly its rim shines, in what colour (alb)."""
        V = s.world(np.asarray(V, float)); n, m = V.shape[:2]
        if close: V = np.concatenate([V, V[:, :1]], 1); m += 1
        du, dv = np.gradient(V, axis=0), np.gradient(V, axis=1)
        if close: d = (V[:, 1] - V[:, -2]) / 2; dv[:, 0] = dv[:, -1] = d
        N = np.cross(dv, du); N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-12
        full = lambda c: np.broadcast_to(np.concatenate([c, c[:, :1]], 1) if close and np.ndim(c) == 3 and c.shape[1] == m - 1 else c, (n, m, 3))
        i = np.arange((n - 1) * m).reshape(n - 1, m)[:, :-1].ravel(); I = np.stack([i, i + 1, i + m, i + 1, i + m + 1, i + m], 1).ravel(); X = np.concatenate([V, N, full(np.asarray(alb, float)), full(np.asarray(emi, float))], 2).reshape(-1, 12).astype('f4'); (s.solid if glass is None else s.glass).append((X, I, glass or 0.))
    def tube(s, P, rx, ry=None, alb=(1, 1, 1), emi=(0, 0, 0), glass=None, m=14, up=(0, 1, 0)):
        """An ellipse carried along a line of points."""
        P = np.asarray(P, float); n = len(P); rx = np.broadcast_to(np.asarray(rx, float), n); ry = rx if ry is None else np.broadcast_to(np.asarray(ry, float), n); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; S = np.cross(T, up); S /= np.linalg.norm(S, axis=1, keepdims=True) + 1e-9; U = np.cross(S, T); q = np.linspace(0, 2 * pi, m, endpoint=False); s.surf(P[:, None] + S[:, None] * (np.cos(q)[None, :, None] * rx[:, None, None]) + U[:, None] * (np.sin(q)[None, :, None] * ry[:, None, None]), alb, emi, glass, True)
    def ball(s, c, r, alb=(1, 1, 1), emi=(0, 0, 0), glass=None, n=12, m=16): r = np.broadcast_to(np.asarray(r, float), 3); a = np.linspace(0, pi, n)[:, None]; q = np.linspace(0, 2 * pi, m, endpoint=False)[None]; V = np.stack([np.sin(a) * np.cos(q) * r[0], np.cos(a) * r[1] * np.ones_like(q), -np.sin(a) * np.sin(q) * r[2]], 2) + np.asarray(c, float); s.surf(V, alb, emi, glass, True)
    def dots(s, P, c, size=.03, g=1.):
        P = s.world(np.atleast_2d(np.asarray(P, float))); n = len(P); s.pts.append(np.concatenate([P, np.broadcast_to(np.asarray(c, float), (n, 3)) * np.broadcast_to(np.asarray(g, float).reshape(-1, 1), (n, 1)), np.broadcast_to(np.asarray(size, float).reshape(-1, 1), (n, 1)) * np.linalg.norm(s.M[0])], 1).astype('f4'))
    def light(s, p, c): s.lights.append((s.world(np.asarray(p, float)), np.asarray(c, float)))
def sunlight(D):
    """What is left of daylight at a depth of D metres, colour by colour: red goes first and blue goes last."""
    return np.array([math.exp(-D / 8.5), math.exp(-D / 62.), math.exp(-D / 150.)]) * 1.15 + np.array([0., .05, .16]) * math.exp(-D / 330.) * ss(0, 60, D)
VQ = '#version 330\nout vec2 uv; void main(){ uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2); gl_Position=vec4(uv*2.-1.,0,1); }'
COM = """uniform vec3 cam,sun,lpos[8],lcol[8]; uniform vec2 look; uniform float asp,lamp,fogk; uniform int nl;
vec3 view(vec3 p){ p-=cam; float a=look.x,b=look.y; p=vec3(p.x*cos(a)+p.z*sin(a),p.y,-p.x*sin(a)+p.z*cos(a)); return vec3(p.x,p.y*cos(b)+p.z*sin(b),-p.y*sin(b)+p.z*cos(b)); }
vec3 water(float dy){ return sun*vec3(.05,.30,.42)*(.55+.75*clamp(dy+.25,0.,1.2)); }
vec3 thru(vec3 c,float d,float dy){ vec3 k=exp(-d*fogk*vec3(1.5,1.05,.95)); return c*k+water(dy)*(1.-k); }"""
VM = '#version 330\nin vec3 p,n,a,e; out vec3 P,N,Al,Em; ' + COM + ' void main(){ P=p; N=n; Al=a; Em=e; vec3 v=view(p); gl_Position=vec4(v.x*%f/asp,v.y*%f,(-v.z-.05)/60.*(-v.z)*0.+(-v.z*1.0017-.1),-v.z); }' % (F, F)
FM = '#version 330\nin vec3 P,N,Al,Em; out vec4 o; uniform float glass,rock,T,level; uniform vec2 vp; ' + COM + """
float h(vec3 q){ q=fract(q*.3183+.1); q*=17.; return fract(q.x*q.y*q.z*(q.x+q.y+q.z)); } float n3(vec3 x){ vec3 i=floor(x),f=fract(x); f=f*f*(3.-2.*f); return mix(mix(mix(h(i),h(i+vec3(1,0,0)),f.x),mix(h(i+vec3(0,1,0)),h(i+vec3(1,1,0)),f.x),f.y),mix(mix(h(i+vec3(0,0,1)),h(i+vec3(1,0,1)),f.x),mix(h(i+vec3(0,1,1)),h(i+vec3(1,1,1)),f.x),f.y),f.z); }
void main(){ if(level<1.3&&P.y<.012*sin(P.x*5.+T*2.)){ vec2 s=(gl_FragCoord.xy/vp*2.-1.)*vec2(asp,1.); if(s.y>level+.035*sin(s.x*2.2+T*1.3)+.018*sin(s.x*5.1-T*1.9)+.008*sin(s.x*11.+T*3.1)) discard; } vec3 V=cam-P; float d=length(V); V/=d; vec3 n=normalize(N); float nv=dot(n,V); if(nv<0.){ n=-n; nv=-nv; } vec3 al=Al; if(rock>.5){ float f=n3(P*1.7)*.5+n3(P*4.3)*.3+n3(P*11.)*.2; vec3 g=vec3(n3(P*4.3+vec3(.1,0,0)),n3(P*4.3+vec3(0,.1,0)),n3(P*4.3+vec3(0,0,.1)))-n3(P*4.3); n=normalize(n-g*2.2); al*=.55+.9*f; }
 float up=.45+.55*n.y; vec3 li=sun*(.22+.95*max(up,0.)); vec3 lp=cam+vec3(.5,.9,.2); vec3 L=lp-P; float ld=length(L); L/=ld; vec3 lamp_=vec3(1.,.95,.86)*lamp*7./(1.+ld*ld*.32)*exp(-ld*.05); float sp=pow(max(dot(n,normalize(L+V)),0.),28.); li+=lamp_*max(dot(n,L),0.)*.9; vec3 spec=lamp_*sp*.25+sun*pow(max(dot(n,normalize(vec3(.1,1.,.3)+V)),0.),24.)*.6;
 for(int i=0;i<nl;i++){ vec3 q=lpos[i]-P; float r=dot(q,q); float dd=sqrt(r); li+=lcol[i]*(.25+.75*max(dot(n,q/dd),0.))/(.08+r*1.6); spec+=lcol[i]*pow(max(dot(n,normalize(q/dd+V)),0.),30.)/(.2+r*2.); }
 if(glass<=0.){ vec3 c=al*li+spec*.5+Em+al*pow(1.-nv,3.)*(li*.6+.0); o=vec4(thru(c,d,-V.y),1.); }
 else { float f=pow(1.-nv,2.2); vec3 c=(al*(li*.8+.0)+Em)*(.07+f)*glass+spec*.3*glass; vec3 k=exp(-d*fogk*vec3(1.5,1.05,.95)); o=vec4(c*k,0.); } }"""
VP = '#version 330\nin vec3 p,c; in float s; out vec3 C; ' + COM + ' uniform float ph,foc; void main(){ vec3 v=view(p); float z=max(-v.z,.02); gl_Position=vec4(v.x*%f/asp,v.y*%f,z*1.0017-.1,z); float px=s*%f*ph*.5/z; float bl=abs(1./z-1./foc)*ph*.018; float r=sqrt(px*px+bl*bl); float q=max(r,1.1); gl_PointSize=clamp(q*4.,2.,200.); C=c*(px*px)/(q*q)*exp(-z*fogk*1.05)*smoothstep(.5,2.2,z); }' % (F, F, F)
FP = '#version 330\nin vec3 C; out vec4 o; void main(){ vec2 q=gl_PointCoord*2.-1.; float r=dot(q,q); if(r>1.) discard; o=vec4(C*(exp(-r*7.)*1.6+exp(-r*2.6)*.10*(1.-r)),0.); }'
BG = '#version 330\nin vec2 uv; out vec4 o; uniform float level,T,D,ph; ' + COM + """
float h(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); } float n(vec2 p){ vec2 a=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(a),h(a+vec2(1,0)),f.x),mix(h(a+vec2(0,1)),h(a+vec2(1,1)),f.x),f.y); }
void main(){ vec2 s=(uv*2.-1.)*vec2(asp,1.); float dy=s.y/%f+look.y; vec3 c=water(dy); float ne=exp(-D/22.);
 float a=atan(s.x-.3,2.6-s.y); float ray=n(vec2(a*26.+T*.15,T*.12))*.6+n(vec2(a*61.-T*.2,3.))*.4; c+=sun*vec3(.10,.30,.34)*pow(ray,3.)*smoothstep(-1.3,1.2,s.y)*(.25+ne)*1.1*exp(-D/60.);
 c+=sun*vec3(.5,.8,.85)*exp(-pow(max(0.,1.25-s.y+D*.05),2.)*5.)*ne*(.5+.9*n(vec2(s.x*7.+T,s.y*20.-T*1.3)))*step(level,-1.)*.0;
 float w=level+.035*sin(s.x*2.2+T*1.3)+.018*sin(s.x*5.1-T*1.9)+.008*sin(s.x*11.+T*3.1); float up=s.y-w;
 if(up>0.){ float hz=max(-look.y*2.1445,level-.2); float sk=clamp((s.y-hz)/1.6,0.,1.); vec3 sky=mix(vec3(.95,.80,.62),vec3(.22,.48,.78),pow(sk,.55)); float sd=length(s-vec2(1.05,level+.62)); sky+=vec3(1.,.8,.5)*(exp(-sd*sd*60.)*3.+exp(-sd*3.)*.35); float cl=smoothstep(.52,.8,n(vec2(s.x*1.4+T*.01,s.y*6.))*.6+n(vec2(s.x*4.,s.y*15.))*.4); sky=mix(sky,vec3(1.,.93,.86),cl*.5*sk); vec3 sea=mix(vec3(.04,.20,.28),vec3(.55,.62,.60),pow(clamp(1.-(hz-s.y)/.30,0.,1.),2.))+.25*pow(n(vec2(s.x*9./(.05+hz-s.y)*.12+T*.4,(1./(hz-s.y+.02))*1.6-T)),6.)*vec3(1.,.9,.7); c=s.y>hz?sky:sea; }
 float m=exp(-abs(up)*90.); c=mix(c,vec3(.75,.92,.95),m*.55*step(-3.,level)*step(level,3.)); o=vec4(c,1.); }""" % F
BL = '#version 330\nin vec2 uv; out vec4 o; uniform sampler2D i; uniform vec2 d; void main(){ vec4 c=vec4(0); float w=0.; for(int k=-10;k<=10;k++){ float g=exp(-float(k*k)/36.); c+=texture(i,uv+d*float(k))*g; w+=g; } o=c/w; }'
FS = """#version 330
in vec2 uv; out vec4 o; uniform sampler2D i,b1,b2,b3; uniform float fr,fade,dim; float h(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
void main(){ vec3 c=texture(i,uv).rgb; c+=texture(b1,uv).rgb*.16+texture(b2,uv).rgb*.16+texture(b3,uv).rgb*.13; vec2 e=uv-.5; c*=1.-.9*dot(e,e); c*=dim; c=c*(2.51*c+.03)/(c*(2.43*c+.59)+.14); c=pow(clamp(c,0.,1.),vec3(1./2.2)); c=mix(c,vec3(0.),1.-fade); c+=vec3(.012,.014,.020)*fade; o=vec4(c+(h(gl_FragCoord.xy+mod(fr,60.)*2.3)-.5)*.007,1.); }"""
class Stage:
    def __init__(s, w=W, h=H):
        s.w, s.h = w, h; s.g = g = moderngl.create_standalone_context(); P = lambda v, f: g.program(vertex_shader=v, fragment_shader=f); s.pm, s.pp, s.pb, s.bl, s.fs = P(VM, FM), P(VP, FP), P(VQ, BG), P(VQ, BL), P(VQ, FS); s.q = {p: g.vertex_array(p, []) for p in (s.pb, s.bl, s.fs)}; T = lambda w, h, d='f2': g.texture((w, h), 4, dtype=d)
        s.ms = g.framebuffer([g.renderbuffer((w, h), 4, samples=4, dtype='f2')], g.depth_renderbuffer((w, h), samples=4)); s.hd = T(w, h); s.b1, s.b2, s.b3 = [(T(w // k, h // k), T(w // k, h // k)) for k in (2, 6, 20)]; s.o = T(w, h, 'f1'); s.Fb = {t: g.framebuffer([t]) for t in (s.hd, *s.b1, *s.b2, *s.b3, s.o)}; s.vb, s.ib, s.pv = g.buffer(reserve=48 * 1000000, dynamic=True), g.buffer(reserve=4 * 5000000, dynamic=True), g.buffer(reserve=28 * 400000, dynamic=True); s.vm = g.vertex_array(s.pm, [(s.vb, '3f 3f 3f 3f', 'p', 'n', 'a', 'e')], s.ib); s.vp = g.vertex_array(s.pp, [(s.pv, '3f 3f 1f', 'p', 'c', 's')]); s.land = {}
        for t in (s.hd, *s.b1, *s.b2, *s.b3): t.repeat_x = t.repeat_y = False
    def uni(s, p, **d):
        for k, v in d.items():
            if k in p: p[k].value = v
    def terrain(s, name, X, I): s.land[name] = s.g.vertex_array(s.pm, [(s.g.buffer(X.astype('f4').tobytes()), '3f 3f 3f 3f', 'p', 'n', 'a', 'e')], s.g.buffer(I.astype('i4').tobytes()))
    def pass_(s, S):
        g = s.g; s.ms.use(); s.ms.clear(0, 0, 0, 1, depth=1.); sun = sunlight(S.D) if S.sun is None else S.sun; L = sorted(S.lights, key=lambda q: np.linalg.norm(q[0] - S.cam))[:8]; pad = [(0., 0., 0.)] * (8 - len(L)); com = dict(cam=tuple(S.cam), look=tuple(S.look), asp=s.w / s.h, sun=tuple(float(v) for v in sun), lamp=float(S.lamp), fogk=float(S.fog), nl=len(L), lpos=[tuple(q[0]) for q in L] + pad, lcol=[tuple(q[1]) for q in L] + pad, T=float(S.T))
        g.disable(moderngl.DEPTH_TEST); g.disable(moderngl.BLEND); s.uni(s.pb, level=float(S.level), D=float(S.D), ph=float(s.h), **com); s.q[s.pb].render(vertices=3); g.enable(moderngl.DEPTH_TEST); s.uni(s.pm, glass=0., rock=1., level=float(S.level), vp=(float(s.w), float(s.h)), **com); [s.land[n].render() for n in S.ground if n in s.land] if hasattr(S, 'ground') else None; s.uni(s.pm, rock=0.); g.enable(moderngl.PROGRAM_POINT_SIZE)
        def go(items):
            if not items: return
            off = np.cumsum([0] + [len(x) for x, _, _ in items]); V = np.concatenate([x for x, _, _ in items]); I = np.concatenate([i + o for (_, i, _), o in zip(items, off)]).astype('i4'); s.vb.orphan(); s.vb.write(V.tobytes()); s.ib.orphan(); s.ib.write(I.tobytes()); a = 0
            for (x, i, gl) in items if items[0][2] else [(V, I, 0.)]: s.uni(s.pm, glass=float(gl)); s.vm.render(vertices=len(i), first=a); a += len(i)
        go(S.solid); s.ms.depth_mask = False; g.enable(moderngl.BLEND); g.blend_func = moderngl.ONE, moderngl.ONE; go(S.glass)
        if S.pts: P = np.concatenate(S.pts)[:400000]; s.pv.orphan(); s.pv.write(P.tobytes()); s.uni(s.pp, ph=float(s.h), foc=7., **com); s.vp.render(moderngl.POINTS, vertices=len(P))
        g.disable(moderngl.BLEND); s.ms.depth_mask = True; g.disable(moderngl.DEPTH_TEST)
    def draw(s, seas, fr=0, fade=1.):
        """One or several moments, averaged: that is the motion blur."""
        for k, S in enumerate(seas):
            s.pass_(S)
            if len(seas) == 1: s.g.copy_framebuffer(s.Fb[s.hd], s.ms)
            else:
                if not hasattr(s, 'tmp'): s.tmp = s.g.texture((s.w, s.h), 4, dtype='f2'); s.ft = s.g.framebuffer([s.tmp]); s.cp = s.g.program(vertex_shader=VQ, fragment_shader='#version 330\nin vec2 uv; out vec4 o; uniform sampler2D i; uniform float k; void main(){ o=texture(i,uv)*k; }'); s.cq = s.g.vertex_array(s.cp, [])
                s.g.copy_framebuffer(s.ft, s.ms); s.Fb[s.hd].use(); k == 0 and s.Fb[s.hd].clear(); s.g.enable(moderngl.BLEND); s.g.blend_func = moderngl.ONE, moderngl.ONE; s.tmp.use(0); s.cp['k'].value = 1 / len(seas); s.cq.render(vertices=3); s.g.disable(moderngl.BLEND)
        W_, H_ = s.w, s.h
        for (x, y), src, m in ((s.b1, s.hd, 1.4), (s.b2, s.b1[1], 5.), (s.b3, s.b2[1], 16.)):
            for to, frm, d in ((x, src, (m / W_ * W_ / 1920, 0.)), (y, x, (0., m / H_ * H_ / 1080))): s.Fb[to].use(); frm.use(0); s.uni(s.bl, i=0, d=(d[0] * 1. , d[1] * 1.)); s.q[s.bl].render(vertices=3)
        s.Fb[s.o].use(); [t.use(i) for i, t in enumerate((s.hd, s.b1[1], s.b2[1], s.b3[1]))]; s.uni(s.fs, i=0, b1=1, b2=2, b3=3, fr=float(fr), fade=float(fade), dim=float(seas[0].dim)); s.q[s.fs].render(vertices=3); return np.frombuffer(s.Fb[s.o].read(components=4), 'u1').reshape(s.h, s.w, 4)[::-1].copy()
_tf, _k = {}, []
def tface(n, w=None):
    if (n, w) not in _tf:
        t = skia.Typeface.MakeFromFile(str(HERE / f'build/fonts/{n}.ttf'))
        if w: a = skia.FontArguments(); c = skia.FontArguments.VariationPosition.Coordinates([skia.FontArguments.VariationPosition.Coordinate(int.from_bytes(b'wght', 'big'), w)]); a.setVariationDesignPosition(skia.FontArguments.VariationPosition(c)); _k.append((a, c)); t = t.makeClone(a)
        _tf[n, w] = t
    return _tf[n, w]
def paint(im, fn, box):
    """Draw on a part of a finished frame."""
    z = im.shape[0] / 1080; x0, y0, x1, y1 = [int(v * z) for v in box]; b = np.zeros((y1 - y0, x1 - x0, 4), 'u1'); sf = skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(x1 - x0, y1 - y0, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType), b); cv = sf.getCanvas(); cv.scale(z, z); cv.translate(-box[0], -box[1]); fn(cv); sf.flushAndSubmit(); del cv, sf; o = b.astype('f4'); x = im[y0:y1, x0:x1, :3].astype('f4'); im[y0:y1, x0:x1, :3] = np.clip(x * (1 - o[..., 3:] / 255) + o[..., :3] + .5, 0, 255); return im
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
    s = next((s for s in timeline()['S'] if s.start <= t < s.end + .3), None)
    for l in s.lines if s else ():
        for q in l['caps']:
            if not q['start'] < t < q['end']: continue
            a = min((t - q['start']) / .12, (q['end'] - t) / .12, 1); k = q['en'], im.shape[0]
            if k not in _cap:
                if len(_cap) > 6: _cap.clear()
                h, w = im.shape[:2]; z = h / 1080; b = np.zeros((h, w, 4), 'u1'); sf = skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(w, h, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType), b); cv = sf.getCanvas()
                for tx, f, size, y, c in ((q['en'], ('SairaMedium', None), 43, 968, (246, 250, 252)), (q['zh'], ('NotoSansSC', 480), 34, 1022, (158, 214, 232))): ft = skia.Font(tface(*f), size * z); L = ft.measureText(tx); ft.setSize(size * z * min(1, 1700 * z / L)); L = ft.measureText(tx); cv.drawString(tx, (w - L) / 2, y * z, ft, skia.Paint(AntiAlias=True, Color=skia.Color(*c)))
                sf.flushAndSubmit(); del cv, sf; o = b.astype('f4'); m = o[..., 3:] / 255; g = m[..., 0]; sh = np.clip(cv2.GaussianBlur(g, (0, 0), 6 * z) * 1.7 + cv2.GaussianBlur(g, (0, 0), 24 * z) * 1.3, 0, .62); _cap[k] = m, o[..., :3] / np.maximum(m, 1e-3), sh[..., None]
            m, c, sh = _cap[k]; y0 = int(im.shape[0] * .83); x = im[y0:, :, :3].astype('f4') * (1 - sh[y0:] * a); x += (c[y0:] - x) * m[y0:] * a; im[y0:, :, :3] = np.clip(x + .5, 0, 255)
    return im
