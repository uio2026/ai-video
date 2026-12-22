"""The weather map: one stepped relief of the month's stories in ModernGL, with sea, cloud, rain and lightning.

The ground is a height field drawn by marching a ray for every pixel, so the edges of the steps stay sharp however
close the camera comes. Each frame is the average of several passes that move the pixel, the lens and the cloud
samples a little: smooth edges, a shallow depth of field like a studio model, and clouds without grain.
World units: x to the east, z to the south, y up; the map is 36 by 24. Labels are drawn over the picture by Skia.
"""
import hashlib, math
from pathlib import Path
import numpy as np, skia
from scipy.ndimage import gaussian_filter, zoom
from look import *
from weather import REGIONS
SX, SZ, VS, LEVELS = 36., 24., 2.6, 16                 # size of the map, height of a story with 4,000 points, steps


# ---- the ground
def _noise(n, cells, seed):
    """Smooth noise from 0 to 1 on an n x n grid."""
    g = np.random.default_rng(seed).random((cells + 3, cells + 3)); return np.clip(zoom(g, n / cells, order=3)[:n, :n], 0, 1)
def _grid(n): a = (np.arange(n) + .5) / n; return np.meshgrid((a - .5) * SX, (a - .5) * SZ)
def relief(peaks, size=1024):
    """Heights as float32, 0 at sea level: low land under every region and a mountain for every story."""
    X, Z = _grid(size); wob = sum((_noise(size, c, c) - .5) * k for c, k in ((9, 1.5), (22, .8), (60, .35)))
    d = np.min([np.hypot(X - g['centre'][0], (Z - g['centre'][1]) * 1.12) - g['radius'] * 1.12 for g in REGIONS.values()], axis=0) + wob
    k = np.clip(-d / .5 + .1, 0, 1); land = (.055 * k * k * (3 - 2 * k)); h = land.copy()
    for p in peaks:
        w = .17 + .34 * p.height; r = w * 3.2; i = np.searchsorted(X[0], (p.x - r, p.x + r)); j = np.searchsorted(Z[:, 0], (p.z - r, p.z + r)); s = (slice(*j), slice(*i))
        dx, dz = X[s] - p.x, Z[s] - p.z; q = np.hypot(dx, dz); a = np.arctan2(dz, dx); e = int(p.id) % 97
        ridge = 1 + (.13 * np.sin(3 * a + e) + .09 * np.sin(5 * a + 2 * e) + .05 * np.sin(9 * a + 3 * e)) * np.clip(q / w, 0, 1)
        h[s] = np.maximum(h[s], p.height * np.minimum(1, 1.10 * np.exp(-(q / w / ridge) ** 1.5)))
    return h.astype('f4')
def _clouds(peaks, n=512):
    """Where it storms: cover, and the height of the ground below it, from every story with a comment per vote or more."""
    X, Z = _grid(n); c, base, dark = np.zeros((n, n)), np.zeros((n, n)), np.zeros((n, n))
    for p in peaks:
        if p.ratio < 1.: continue
        r = .42 + .30 * min(1.2, p.ratio - 1.) + .45 * p.height; g = np.exp(-((X - p.x) ** 2 + (Z - p.z) ** 2) / r ** 2) * min(1.2, .30 + .42 * p.ratio + .35 * p.height); base = np.where(g > c, p.height, base); dark = np.where(g > c, min(1, max(0, p.ratio - .95) * 1.6), dark); c = np.maximum(c, g)
    return np.dstack([c, gaussian_filter(base, 6), gaussian_filter(dark, 5)]).astype('f4')


QUAD = '#version 430\nin vec2 q; out vec2 uv; void main(){ uv=q*.5+.5; gl_Position=vec4(q,0,1); }'
GROUND = '''#version 430
in vec2 uv; uniform sampler2D hm; uniform float peak; const vec2 S=vec2(36.,24.); const float VS=2.6, N=16.;
float hash(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
float vn(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x),f.y); }
float hraw(vec2 p){ return textureLod(hm,p/S+.5,0.).r; }
const float RW=.13;                                                           // the part of each step that is wall
float terr(float h){ float a=h*N, f=fract(a); return (floor(a)+smoothstep(1.-RW,1.,f))/N; }
'''
BAKE = GROUND + '''out vec4 o; uniform vec3 sun; uniform float batch; uniform float batches;
float hit(vec3 p, vec3 d, float far){ float t=.03; for(int i=0;i<44;i++){ vec3 q=p+d*t; if(q.y>VS*peak*1.05||t>far) return 1.; float g=q.y-VS*terr(hraw(q.xz)); if(g<0.) return 0.; t+=max(.028,g*.22); } return 1.; }
void main(){ vec2 w=(uv-.5)*S; float h=hraw(w); vec3 p=vec3(w.x,VS*terr(h)+.012,w.y); float s=0.,a=0.; vec3 u=normalize(cross(sun,vec3(0,1,0))), v=cross(u,sun);
 for(int i=0;i<6;i++){ vec2 r=vec2(hash(gl_FragCoord.xy+vec2(batch*7.3,float(i)*3.1)),hash(gl_FragCoord.yx+vec2(float(i)*5.7,batch*2.9))); float R=sqrt(r.x), t=6.2832*r.y;
  s+=hit(p,normalize(sun+(u*cos(t)+v*sin(t))*R*.16),9.); vec3 d=vec3(R*cos(t),sqrt(1.-r.x),R*sin(t)); a+=hit(p,d,1.6); }
 o=vec4(s,a,0,6.)/6./batches; }'''
SCENE = GROUND + '''layout(location=0) out vec4 o; layout(location=1) out vec4 air; uniform vec4 hole; uniform sampler2D bake; uniform sampler2D wx; uniform sampler2D reg; uniform sampler3D n3;
uniform mat3 cam; uniform vec3 eye; uniform float fov; uniform float focal; uniform float lens; uniform vec2 jit; uniform vec4 rnd; uniform float t; uniform vec3 sun; uniform vec3 pal[18];
uniform float rise; uniform float weather; uniform float dusk; uniform float gloom; uniform float focus; uniform float dimo; uniform float focusk; uniform vec4 bolt; uniform float clear; uniform vec4 lamps[4];
float fogk(float d){ return 1.-exp(-max(0.,d-20.)*.022); }
vec3 skyc(vec3 d){ float y=clamp(d.y,0.,1.); vec3 a=mix(vec3(.62,.80,.90),vec3(.10,.33,.60),pow(y,.45)); vec3 b=mix(vec3(.95,.42,.22),vec3(.05,.07,.20),pow(y,.38)); return mix(a,b,dusk)*mix(vec3(1.),vec3(.30,.33,.40),gloom); }
float cover(vec2 p, out float base){ vec2 q=p-vec2(t*.05,0.)*0.; vec4 a=textureLod(wx,q/S+.5,0.); base=a.g; float r=textureLod(reg,p/S+.5,0.).r; float f=focus<0.?1.:mix(.45,1.,1.-step(.5,abs(r*255.-focus))); return a.r*weather*f; }
float dens(vec3 p, out float cv, out float lo){ float b; cv=cover(p.xz,b); lo=max(1.0,VS*b*rise+.30); if(hole.w>0.){ vec3 d=normalize(hole.xyz-eye), v=p-eye; float a=dot(v,d); cv*=mix(1.,smoothstep(hole.w*.55,hole.w,length(v-d*a)),step(a,length(hole.xyz-eye)+hole.w*2.)); } cv*=smoothstep(.12,.30,cv); if(cv<.03) return 0.; float th=.40+.95*min(cv,1.1); float y=(p.y-lo)/th; if(y<0.||y>1.) return 0.;
 float shape=cv*1.35*smoothstep(0.,.12,y)*(1.-smoothstep(.30,1.,y)); vec3 q=p*vec3(.30,.36,.30)+vec3(t*.012,-t*.006,t*.004); float n=texture(n3,q).r*.62+texture(n3,q*2.7+.3).r*.27+texture(n3,q*6.9).g*.11;
 return clamp((shape-n*1.02)*7.,0.,1.)*4.6; }
void main(){ vec2 px=(gl_FragCoord.xy+jit-vec2(960.,540.))/540.*tan(fov*.5); vec3 rd=normalize(cam*vec3(px,-1.)); vec3 fp=eye+rd*(focal/dot(rd,-cam[2])); float la=6.2832*rnd.x, lr=sqrt(rnd.y)*lens; vec3 ro=eye+(cam[0]*cos(la)+cam[1]*sin(la))*lr; rd=normalize(fp-ro);
 vec3 sc=mix(vec3(1.62,1.46,1.22),vec3(1.05,.44,.20),dusk), am=mix(vec3(.50,.60,.72),vec3(.17,.19,.34),dusk); sc*=1.-.72*gloom; am*=mix(vec3(1.),vec3(.50,.56,.68),gloom); float T=1e4; vec3 c=skyc(rd); bool ground=false; vec3 P=vec3(0);
 float top=VS*peak*1.03*rise+.01; float t0=ro.y>top?(ro.y-top)/max(-rd.y,1e-4):0.; float t1=rd.y<0.?ro.y/-rd.y:1e4;
 if(rd.y<0.){ float s=t0, prev=t0; for(int i=0;i<150;i++){ vec3 q=ro+rd*s; if(s>t1) break; if(any(greaterThan(abs(q.xz),S*.5))){ s+=.25; prev=s; continue; } float g=q.y-VS*rise*terr(hraw(q.xz)); if(g<0.){ ground=true; break; } prev=s; s+=max(.006+.0006*s,g*.20); }
  if(ground){ float a=prev,b=s; for(int i=0;i<9;i++){ float m=.5*(a+b); vec3 q=ro+rd*m; if(q.y<VS*rise*terr(hraw(q.xz))) b=m; else a=m; } T=b; P=ro+rd*T; if(P.y<.012) ground=false; }
  if(!ground){ T=t1; P=ro+rd*T; } 
  vec2 uvp=P.xz/S+.5; vec2 e=vec2(.012,0); float h=hraw(P.xz); bool inb=all(lessThan(abs(P.xz),S*.5)); vec4 bk=inb?textureLod(bake,uvp,0.):vec4(1,1,0,1); 
  if(ground){ vec2 g=vec2(hraw(P.xz+e.xy)-hraw(P.xz-e.xy),hraw(P.xz+e.yx)-hraw(P.xz-e.yx))/(2.*e.x); float a=h*N, f=fract(a), k=clamp((f-(1.-RW))/RW,0.,1.); float dt=6.*k*(1.-k)/RW; vec3 n=normalize(vec3(-g.x*dt*VS*rise,1.,-g.y*dt*VS*rise)); float wall=1.-smoothstep(.35,.9,n.y);
   vec2 lo=P.xz-normalize(g+1e-5)*.035*wall; vec4 b2=textureLod(bake,lo/S+.5,0.); float sh=mix(1.,mix(bk.r,max(bk.r,b2.r),wall),rise), ao=mix(1.,mix(bk.g,b2.g*.8+.1,wall),rise);
   int L=int(clamp(floor(a)+(wall>.5?1.:0.),0.,17.)); vec3 al=pal[L]; al*=1.+(vn(P.xz*46.)-.5)*.05+(vn(P.xz*9.)-.5)*.05; al*=mix(1.,.80,wall); al*=1.+.10*smoothstep(.07,.0,f)*(1.-wall);
   float cb; float cs=1.-.55*smoothstep(.15,.9,cover(P.xz+sun.xz/sun.y*1.6,cb)); c=al*(sc*max(dot(n,sun),0.)*sh*cs+am*ao*(.65+.35*n.y)); float r=inb?textureLod(reg,uvp,0.).r*255.:0.; float off=focus<0.?0.:step(.5,abs(r-focus)); c=mix(c,mix(vec3(dot(c,vec3(.3,.6,.1))),c,.55)*.62,off*focusk);
  } else { vec2 q=P.xz; float sf=inb?bk.b:0.; vec2 w=vec2(vn(q*2.6+vec2(t*.22,t*.10))-.5,vn(q*2.6+vec2(9.-t*.13,t*.2))-.5)*.10+vec2(vn(q*9.+t*.6)-.5,vn(q*9.+7.-t*.5)-.5)*.05; vec3 n=normalize(vec3(w.x,1.,w.y)); float fr=.03+.97*pow(1.-max(dot(n,-rd),0.),5.);
   vec3 deep=mix(vec3(.006,.045,.10),vec3(.012,.020,.055),dusk), sh=mix(vec3(.03,.25,.31),vec3(.03,.07,.14),dusk); c=mix(deep,sh,smoothstep(.05,.8,sf)); float ring=abs(fract(sf*7.-t*.10)-.5); c+=mix(vec3(.10,.24,.27),vec3(.10,.10,.16),dusk)*smoothstep(.44,.5,ring)*smoothstep(.06,.3,sf)*(1.-smoothstep(.62,.9,sf));
   c*=.45+.55*bk.r*bk.g; vec3 rf=reflect(rd,n); c=mix(c,skyc(vec3(rf.x,abs(rf.y),rf.z)),fr*.75); c+=sc*pow(max(dot(rf,sun),0.),190.)*.22*bk.r; vec2 gl=abs(fract(q/3.)-.5)*3.; c+=vec3(.05,.10,.13)*(1.-dusk)*smoothstep(.02+T*.0006,.0,min(gl.x,gl.y))*.35*(inb?1.:.6); }
  if(clear<.5) for(int i=0;i<4;i++) if(lamps[i].w>0.){ vec3 d=lamps[i].xyz-P; c+=vec3(1.,.56,.20)*lamps[i].w*.34/(.12+dot(d,d)); }
  if(bolt.w>0.){ vec3 d=bolt.xyz-P; c+=vec3(.75,.85,1.)*bolt.w*1.5/(.5+dot(d,d))*(.4+c*2.); }
  c=mix(c,skyc(vec3(rd.x,.02,rd.z)),fogk(T)); }
 // cloud and rain: a short walk through the air above the ground, starting at a random place in every pass
 float tr=1.; vec3 lt=vec3(0); if(weather>0.01){ float hi=4.4; float a=ro.y>hi?(ro.y-hi)/max(-rd.y,1e-4):0., b=rd.y<0.?min(T,ro.y/-rd.y):min(T,(hi-ro.y)/max(rd.y,1e-4)); b=min(b,60.);
  if(b>a){ const int M=40; float ds=(b-a)/float(M), s=a+ds*fract(rnd.z+52.9829189*fract(dot(gl_FragCoord.xy+floor(rnd.w*61.)*5.588,vec2(.06711056,.00583715))));  float ph=mix(.7,1.5,pow(max(dot(rd,sun),0.),6.));
   for(int i=0;i<M&&tr>.02;i++){ vec3 p=ro+rd*s; s+=ds; if(any(greaterThan(abs(p.xz),S*.5-.3))) continue; float cv,lo; float d=dens(p,cv,lo);
    if(d>.01){ float c2,l2; float od=dens(p+sun*.22,c2,l2)*.22+dens(p+sun*.6,c2,l2)*.42; float dark=textureLod(wx,p.xz/S+.5,0.).b; vec3 col=sc*exp(-od*1.25)*ph*mix(1.02,.34,dark)+am*mix(.95,.30,dark)*(.45+.55*clamp((p.y-lo)/1.2,0.,1.)); if(bolt.w>0.){ vec3 e=bolt.xyz+vec3(0,.7,0)-p; col+=vec3(.8,.88,1.)*bolt.w*1.7/(.18+dot(e,e)); } float al=1.-exp(-d*ds*1.6); lt+=tr*al*col; tr*=1.-al; }
    else if(cv>.42&&p.y<lo+.08){ float rn=smoothstep(.42,.95,cv)*step(.0,p.y); vec2 q=vec2(dot(p.xz,cam[0].xz)*24.,p.y*1.9+t*5.2+hash(floor(p.xz*3.))*0.); float st=smoothstep(.62,.95,vn(q+vec2(0.,vn(vec2(q.x*.5,3.))*9.))); float al=1.-exp(-(st*.95+.12)*rn*ds*.85); lt+=tr*al*(am*.95+sc*.12+bolt.w*vec3(.5,.6,.7)); tr*=1.-al; } }
  } }
 o=vec4(min(c,vec3(8.)),1.); air=vec4(min(lt,vec3(8.)),tr); }'''
POST = '''#version 430
in vec2 uv; uniform sampler2D src; uniform sampler2D airt; uniform float passes; uniform sampler2D over; uniform float expo; uniform float frame; uniform float shade; uniform float vig; out vec4 o;
float hash(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
vec3 tone(vec3 x){ return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.); }
void main(){ vec3 c=texture(src,uv).rgb/passes; vec4 a=vec4(0); float ws=0.; for(int y=-3;y<=3;y++) for(int x=-3;x<=3;x++){ float g=exp(-float(x*x+y*y)/5.); a+=g*texelFetch(airt,clamp(ivec2(gl_FragCoord.xy)+ivec2(x,y),ivec2(0),ivec2(1919,1079)),0); ws+=g; } a/=ws*passes; c=(c*a.a+a.rgb)*expo; vec2 d=(uv-.5)*vec2(1.1,1.); c*=1.-vig*.42*smoothstep(.16,.75,dot(d,d)*1.6); c=tone(c*.78); float l=dot(c,vec3(.2126,.7152,.0722)); c=mix(vec3(l),c,1.02); c=pow(clamp(c,0.,1.),vec3(1./2.2)); c*=1.-shade*.55*smoothstep(.22,.02,uv.y);
 c+=(hash(gl_FragCoord.xy+frame*7.13)+hash(gl_FragCoord.yx+frame*3.77)-1.)*.0045; vec4 t=texture(over,vec2(uv.x,1.-uv.y)); o=vec4(mix(c,t.rgb,t.a),1); }'''


def halton(i, b):
    f, r = 1., 0.
    while i: f /= b; r += f * (i % b); i //= b
    return r


def veil(fn, k):
    """fn drawn as a whole with opacity k."""
    def f(c): c.saveLayerAlpha(None, round(255 * k)); fn(c); c.restore()
    return f


class Map:
    """Draw with draw(); labels, symbols and anything given to over() before it are laid on top of that frame."""
    FOV = 34.
    def __init__(self, peaks, passes=10, size=3072, cache=None):
        import moderngl
        self.peaks = {p.id: p for p in peaks}; self.passes = passes; c = self.ctx = moderngl.create_standalone_context(require=430)
        full = c.buffer(np.array([-1, -1, 3, -1, -1, 3], 'f4').tobytes()); self.P = {k: c.program(vertex_shader=QUAD, fragment_shader=f) for k, f in (('bake', BAKE), ('scene', SCENE), ('post', POST))}
        self.q = {k: c.vertex_array(p, [(full, '2f', 'q')]) for k, p in self.P.items()}; h = relief(peaks, size); self.h = h; high = max(1., float(h.max())); self.P['bake']['peak'] = self.P['scene']['peak'] = high; self.cache = cache and Path(cache)
        self.sun = np.array([-.52, .74, -.43]); self.sun /= np.linalg.norm(self.sun); self.t_h = self._tex(h, 1); X, Z = _grid(512)
        d = np.array([np.hypot(X - g['centre'][0], Z - g['centre'][1]) - g['radius'] for g in REGIONS.values()]); self.t_reg = c.texture((512, 512), 1, d.argmin(0).astype('u1').tobytes()); self.t_reg.filter = (c.NEAREST, c.NEAREST)
        self.t_wx = self._tex(_clouds(peaks), 3); self.t_n = self._noise3(); self.t_bake = self._bake(h)
        self.acc = c.texture((W, H), 4, dtype='f4'); self.air = c.texture((W, H), 4, dtype='f4'); self.facc = c.framebuffer([self.acc, self.air]); self.fin = c.texture((W, H), 4); self.ffin = c.framebuffer([self.fin]); self.t_over = c.texture((W, H), 4)
        self.surf = skia.Surface.MakeRasterN32Premul(W, H); self.staying = set(); self.todo = []
    def _tex(self, a, n): t = self.ctx.texture(a.shape[1::-1], n, a.astype('f4').tobytes(), dtype='f4'); t.filter = (self.ctx.LINEAR, self.ctx.LINEAR); t.repeat_x = t.repeat_y = False; return t
    def _noise3(self, n=64):
        r = np.random.default_rng(4); f = lambda s: gaussian_filter(r.random((n, n, n)), s, mode='wrap'); u = lambda a: (np.argsort(np.argsort(a.ravel())).reshape(a.shape) / a.size).astype('f4')
        a = np.stack([u(f(5) * 9 + f(2.4) * 1.6), u(f(1.6))], -1); t = self.ctx.texture3d((n, n, n), 2, a.tobytes(), dtype='f4'); t.filter = (self.ctx.LINEAR, self.ctx.LINEAR); return t
    def _bake(self, h, n=2048, batches=12):
        """Soft sunlight, open sky and the shallow sea around the coast, once for the whole map, in small tiles."""
        c, p = self.ctx, self.P['bake']; t = c.texture((n, n), 4, dtype='f4'); t.filter = (c.LINEAR, c.LINEAR); f = self.cache and self.cache / f"light-{hashlib.sha1(h.tobytes() + BAKE.encode()).hexdigest()[:12]}.npy"
        if f and f.exists(): t.write(np.load(f).tobytes()); return t
        stored = f; f = c.framebuffer([t]); f.use(); f.clear(); self.t_h.use(0); p['hm'] = 0; p['sun'] = tuple(self.sun); p['batches'] = batches; c.enable(c.BLEND); c.blend_func = c.ONE, c.ONE
        for b in range(batches):
            p['batch'] = float(b)
            for k in range(16): f.scissor = (k % 4 * n // 4, k // 4 * n // 4, n // 4, n // 4); self.q['bake'].render(); c.finish()
        f.scissor = None; c.disable(c.BLEND); a = np.frombuffer(t.read(), 'f4').reshape(n, n, 4).copy(); land = (h > .012).astype('f4'); s = len(h) // 1024; land = land[::s, ::s]
        shelf = np.clip(sum(gaussian_filter(land, (r * 1.5, r)) for r in (8, 18, 34)) / 1.5, 0, 1); a[..., 2] = zoom(shelf, n / len(shelf), order=1); a[..., :2] = gaussian_filter(a[..., :2], (.8, .55, 0)); t.write(a.astype('f4').tobytes())
        if stored: stored.parent.mkdir(parents=True, exist_ok=True); np.save(stored, a.astype('f4'))
        return t

    # ---- where things are
    def ground(self, x, z): n = len(self.h); return float(self.h[int(np.clip((z / SZ + .5) * n, 0, n - 1)), int(np.clip((x / SX + .5) * n, 0, n - 1))]) * VS
    def top(self, pid): p = self.peaks[pid]; return p.x, p.height * VS, p.z
    def _camera(self, eye, target):
        e, g = np.asarray(eye, float), np.asarray(target, float); f = g - e; dist = np.linalg.norm(f); f /= dist; s = np.cross(f, (0, 1, 0)); s /= np.linalg.norm(s); u = np.cross(s, f); self.eye, self.basis, self.dist = e, np.array([s, u, -f]), dist
    def project(self, p):
        """Screen position and size of one world unit there; None behind the camera. Only valid while a frame is drawn."""
        q = self.basis @ (np.asarray(p, float) - self.eye); k = 540 / math.tan(math.radians(self.fov) / 2)
        return None if q[2] > -.1 else (960 + q[0] / -q[2] * k, 540 - q[1] / -q[2] * k, k / -q[2])

    # ---- over the picture
    def over(self, fn, stay=False):
        """Draw fn(canvas) over the picture; what stays is not faded at the end of a shot."""
        self.todo.append(fn); stay and self.staying.add(fn)
    def fade(self, k): self.todo = [f if k >= 1 or f in self.staying else veil(f, k) for f in self.todo]
    def label(self, title, zh, pid, k=1., dx=0, dy=-120, size=34, align=.5, points=True, limit=560):
        """A headline tied to its mountain; k runs from 0 (hidden) to 1."""
        if k > 0: self.todo.append(lambda c: self._label(c, title, zh, pid, k, dx, dy, size, align, points, limit))
    def _label(self, c, title, zh, pid, k, dx, dy, size, align, points, limit):
        q = self.project(self.top(pid))
        if not q: return
        p = self.peaks[pid]; hue = heat(p.height); x, y = q[0] + dx, q[1] + dy; lines = wrap(title, size, 800, limit); lh = size * 1.12; zs = size * .74; num = f'{round(p.height ** 2 * 4000):,}' if points else ''
        nw = width(num, size * .92, 900) + 34 if points else 14; w = max([width(l, size, 800) for l in lines] + [width(zh, zs, 700) if zh else 0]) + nw + 46; h = lh * len(lines) + (zs * 1.38 if zh else 0) + 26; a = ramp(k, 0, .35); g = ease(k, .15, 1)
        X = min(max(40, x - w * align), W - 40 - w); Y = max(124 if X < 440 or X + w > W - 500 else 36, y - h); ex = min(max(q[0], X + 24), X + w - 24); c.drawLine(q[0], q[1], mix(q[0], ex, a), mix(q[1], Y + h, a), pen('#000000', 7, .28 * a)); c.drawLine(q[0], q[1], mix(q[0], ex, a), mix(q[1], Y + h, a), pen(CREAM, 3, a)); c.drawCircle(q[0], q[1], 7 * a, fill(CREAM)); c.drawCircle(q[0], q[1], 4 * a, fill(hue))
        c.save(); c.clipRect(skia.Rect.MakeXYWH(X - 30, Y - 30, (w + 60) * g, h + 70)); r = skia.Rect.MakeXYWH(X, Y, w, h); c.drawRect(r.makeOffset(4, 8), shadow(9, .42)); c.drawRect(r, fill(NAVY, .94)); c.drawRect(skia.Rect.MakeXYWH(X, Y, nw, h), fill(hue))
        if points: text(c, num, X + nw / 2, Y + h / 2 + size * .33, size * .92, fill(NAVY if p.height < .72 else '#ffffff'), 900, .5)
        for i, l in enumerate(lines): text(c, l, X + nw + 22, Y + 13 + lh * (i + .80), size, fill(CREAM), 800)
        if zh: text(c, zh, X + nw + 22, Y + 13 + lh * len(lines) + zs * 1.02, zs, fill(GOLD), 700)
        c.restore()
    def lightning(self, x, z, k, seed=0):
        """A bolt from the cloud to the ground; k is how bright it is."""
        if k > .02: self.todo.append(lambda c: self._bolt(c, x, z, k, seed))
    def _bolt(self, c, x, z, k, seed):
        r = np.random.default_rng(seed); y0 = self.ground(x, z); n = 11; off = np.cumsum(r.normal(0, .085, (n, 2)), 0); off -= np.linspace(0, 1, n)[:, None] * off[-1]
        q = [self.project((x + o[0], y0 + 1.25 * (1 - i / (n - 1)), z + o[1])) for i, o in enumerate(off)]
        if None in q: return
        p = skia.Path(); [p.lineTo(a[0], a[1]) if i else p.moveTo(a[0], a[1]) for i, a in enumerate(q)]; j = r.integers(3, 6); p.moveTo(*q[j][:2]); [p.lineTo(q[j][0] + (i + 1) * q[0][2] * .07 * r.choice((.7, 1.1)), q[j][1] + (i + 1) * q[0][2] * .09) for i in range(3)]
        for w, b, a, h in ((.030, .030, .8, '#9db8ff'), (.012, 0, 1, '#ffffff')):
            e = pen(h, max(2, w * q[0][2]), min(1, a * k))
            if b: e.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, b * q[0][2]))
            c.drawPath(p, e)
    def symbol(self, kind, x, z, k=1., size=1., lift=.55):
        """An enamel weather pin standing on the ground."""
        if k > 0: self.todo.append(lambda c: self._symbol(c, kind, x, z, k, size, lift))
    def _symbol(self, c, kind, x, z, k, size, lift):
        y = self.ground(x, z); a, b = self.project((x, y, z)), self.project((x, y + lift * size + .001, z))
        if not a or not b: return
        s = b[2] * .40 * size * k; c.drawOval(skia.Rect.MakeXYWH(a[0] - s * .55, a[1] - s * .16, s * 1.1, s * .32), shadow(s * .10, .45)); c.drawLine(a[0], a[1], b[0], b[1], pen('#f4ead6', max(2, s * .10))); icon(c, kind, b[0], b[1] - s * .75, s)

    def draw(self, t, eye, target, focus=None, weather=1., rise=1., dusk=0., gloom=0., flash=None, fov=None, lens=.055, expo=1., lamps=(), caption=0., focusk=1., hole=None, passes=None, tile=None):
        """One finished frame, 1080 x 1920 x 3. flash is (x, z, strength); focus is a region that stays bright;
        hole is (story, radius): no cloud between the camera and that mountain; tile shifts the frame by whole pixels, for pictures larger than a frame."""
        c, p = self.ctx, self.P['scene']; self.fov = fov or self.FOV; self._camera(eye, target)
        for i, (n, x) in enumerate((('hm', self.t_h), ('bake', self.t_bake), ('wx', self.t_wx), ('reg', self.t_reg), ('n3', self.t_n))): x.use(i); p[n] = i
        p['cam'].write(self.basis.astype('f4').tobytes()); p['eye'] = tuple(self.eye); p['fov'] = math.radians(self.fov); p['focal'] = self.dist; p['lens'] = lens * self.dist / 9; p['t'] = t; p['rise'] = max(rise, .001); p['weather'] = weather; p['dusk'] = dusk; p['gloom'] = gloom; sun = self.sun if dusk < .01 else self.sun * (1, 1 - .55 * dusk, 1); p['sun'] = tuple(sun / np.linalg.norm(sun))
        p['pal'].write(np.array([lin(x) for x in HEAT], 'f4').tobytes()); p['focus'] = float(list(REGIONS).index(focus)) if focus else -1.; p['focusk'] = focusk; p['hole'] = (*self.top(hole[0]), hole[1]) if hole else (0, 0, 0, 0); p['bolt'] = (flash[0], self.ground(*flash[:2]) + 1., flash[1], flash[2]) if flash else (0, 0, 0, 0)
        L = np.zeros((4, 4), 'f4')
        for i, l in enumerate(lamps): L[i] = l
        p['lamps'].write(L.tobytes()); n = passes or self.passes; self.facc.use(); self.facc.clear(); c.enable(c.BLEND); c.blend_func = c.ONE, c.ONE
        for i in range(n): j = [halton(i + 1, b) for b in (2, 3, 5, 7)]; p['jit'] = (j[0] - .5 + (tile or (0, 0))[0], j[1] - .5 + (tile or (0, 0))[1]); p['rnd'] = (j[2], j[3], (i + .5) / n, (i * .618 + t * 7.3) % 1); self.q['scene'].render()
        c.disable(c.BLEND); cv = self.surf.getCanvas(); cv.clear(0)
        for fn in self.todo: fn(cv)
        self.todo = []; self.staying = set(); self.t_over.write(self.surf.toarray(colorType=skia.kRGBA_8888_ColorType).tobytes()); self.acc.use(0); self.t_over.use(1); self.air.use(2); o = self.P['post']; o['src'] = 0; o['over'] = 1; o['airt'] = 2; o['passes'] = float(n); o['expo'] = expo; o['frame'] = float(round(t * FPS) % 997); o['shade'] = caption; o['vig'] = 0. if tile else 1.
        self.ffin.use(); self.q['post'].render(); return np.frombuffer(self.ffin.read(components=3, alignment=1), 'u1').reshape(H, W, 3)[::-1]


# ---- weather symbols, about two units wide, drawn as enamel pins
def _cloud(x=0., y=0., s=1.):
    p = skia.Path(); p.addRoundRect(skia.Rect.MakeXYWH(x - .62 * s, y - .02 * s, 1.24 * s, .40 * s), .2 * s, .2 * s)
    for a, b, r in ((-.28, -.02, .28), (.08, -.16, .36), (.38, .06, .22)): q = skia.Path(); q.addCircle(x + a * s, y + b * s, r * s); p = skia.Op(p, q, skia.kUnion_PathOp)
    return p
def _wind(c, w, h=CREAM):
    for y, a, b, r in ((-.24, -.62, .30, .17), (.02, -.70, .52, .20), (.28, -.46, .16, .15)):
        p = skia.Path(); p.moveTo(a, y); p.lineTo(b, y); p.arcTo(skia.Rect.MakeXYWH(b - r, y - 2 * r, 2 * r, 2 * r), 90, -250, False); c.drawPath(p, pen(h, w))
def icon(c, kind, x, y, s, back=True):
    c.save(); c.translate(x, y); c.scale(s, s); face_ = {'calm': '#2f86c5', 'breeze': '#3c78b5', 'wind': '#4a6a9c', 'storm': '#46457f', 'rain': '#4a6a9c', 'hurricane': '#9c2447'}[kind]
    if back: c.drawCircle(.05, .10, 1.04, shadow(.10, .45)); c.drawCircle(0, 0, 1.04, fill('#f7efdc')); c.drawCircle(0, 0, .93, fill(face_)); c.save(); q = skia.Path(); q.addCircle(0, 0, .93); c.clipPath(q, True); c.drawCircle(-.25, -.55, .95, fill('#ffffff', .10)); c.restore()
    def sun(a, b, r):
        for i in range(8): u = i * math.pi / 4 + .2; c.drawLine(a + math.cos(u) * r * 1.38, b + math.sin(u) * r * 1.38, a + math.cos(u) * r * 1.85, b + math.sin(u) * r * 1.85, pen(GOLD, r * .26))
        c.drawCircle(a, b, r, fill(GOLD))
    if kind == 'calm': sun(0, 0, .36)
    if kind == 'breeze': sun(.24, -.26, .25); c.drawPath(_cloud(-.08, .16, .92), fill(CREAM))
    if kind == 'wind': _wind(c, .115)
    if kind == 'rain': c.drawPath(_cloud(0, -.14, 1.0), fill('#dfe3ee')); [c.drawLine(x, .34, x - .10, .62, pen('#7cc4ef', .09)) for x in (-.26, .04, .34)]
    if kind == 'storm':
        c.drawPath(_cloud(0, -.16, 1.0), fill('#dfe3ee')); p = skia.Path(); [p.lineTo(*q) if i else p.moveTo(*q) for i, q in enumerate(((.10, .10), (-.20, .50), (.0, .50), (-.10, .84), (.28, .38), (.07, .38), (.22, .10)))]; p.close(); c.drawPath(p, fill(GOLD))
    if kind == 'hurricane':
        for a in (0, 180): c.save(); c.rotate(a); p = skia.Path(); p.moveTo(.42, .02); p.cubicTo(.46, -.55, -.05, -.78, -.52, -.62); p.cubicTo(-.10, -.60, -.02, -.42, -.10, -.30); p.close(); c.drawPath(p, fill(CREAM)); c.restore()
        c.drawCircle(0, 0, .42, fill(CREAM)); c.drawCircle(0, 0, .17, fill(face_))
    c.restore()
