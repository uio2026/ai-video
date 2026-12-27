"""A camera with its shutter open. Everything bright is the trail of a lamp: a soft spot of light, added up along the way it went.

The spot is a bell curve; its sum along a straight piece is known exactly, so pieces join without seams. Where a lamp is slow, the film
gets more light. The ground is wet, and the lamps are drawn a second time below it."""
from cues import *
from gpu import GPU
import moderngl
VERT = """#version 430
in vec4 seg; in vec4 col; in vec2 par; uniform vec2 res; out vec2 q; flat out vec4 c; flat out vec3 k; void main(){ vec2 a=seg.xy,b=seg.zw,d=b-a; float L=max(length(d),1e-4); d/=L; vec2 n=vec2(-d.y,d.x); float r=par.x*3.2+1.5; vec2 e=vec2((gl_VertexID&1)*2-1,(gl_VertexID>>1)*2-1); vec2 p=(e.x<0.?a-d*r:b+d*r)+n*e.y*r; q=vec2(dot(p-a,d),dot(p-a,n)); c=col; k=vec3(L,par.x,par.y); gl_Position=vec4(p/res*vec2(2.,-2.)+vec2(-1.,1.),0,1); }"""
FRAG = """#version 430
in vec2 q; flat in vec4 c; flat in vec3 k; out vec4 o; float erf_(float x){ float s=sign(x); x=abs(x); float t=1./(1.+.47047*x); return s*(1.-t*(.3480242+t*(-.0958798+t*.7478556))*exp(-x*x)); }
void main(){ float s=k.y*1.41421; float v=exp(-q.y*q.y/(s*s))*.5*(erf_(q.x/s)-erf_((q.x-k.x)/s)); float dot_=k.z; o=vec4(c.rgb*c.a*v*mix(1.,k.y*2.5066/max(k.x,1e-3),dot_),0.); }"""
SCENE = """#version 430
// Dusk over a fairground, the dark shapes in front of it, the lamps, and their reflection on wet ground.
in vec2 uv; out vec4 o; layout(binding=0) uniform sampler2D A; layout(binding=1) uniform sampler2D B; layout(binding=2) uniform sampler2D M; uniform vec2 res; uniform float hor,dusk,t,wet,night_;
float h(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); } float vn(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y); } float fbm(vec2 p){ float a=.5,s=0.; for(int i=0;i<5;i++){ s+=a*vn(p); p=p*2.03+5.; a*=.5; } return s; }
vec3 sky(vec2 p){ float y=p.y; vec3 c=mix(vec3(.62,.20,.065)*dusk,vec3(.060,.040,.115)*(.4+.6*dusk)+vec3(.004,.007,.020),smoothstep(.0,.42,y)); c=mix(c,vec3(.006,.010,.032)+vec3(.010,.010,.030)*dusk,smoothstep(.25,1.05,y)); float cl=fbm(vec2(p.x*2.2+t*.006,p.y*9.)); c*=1.-.38*smoothstep(.45,.75,cl)*smoothstep(.7,.05,y); vec2 g=p*vec2(210.,210.); vec2 i=floor(g); float s=h(i+7.); c+=vec3(.8,.85,1.)*smoothstep(.35,.0,length(fract(g)-.5))*step(.9925,s)*smoothstep(.22,.7,y)*(.25+.75*h(i+3.))*(.8+.2*sin(t*3.+s*900.))*(.35+night_); return c; }
void main(){ vec2 p=vec2((uv.x-.5)*res.x/res.y,uv.y-hor); vec3 c; if(uv.y>hor){ vec4 m=textureLod(M,vec2(uv.x,1.-uv.y),0.); c=sky(vec2(p.x,p.y))*(1.-m.a)+m.rgb; c+=textureLod(A,uv,0.).rgb; }
 else { float d=hor-uv.y; float z=.05/(d+.012); vec2 w=vec2(p.x*z*9.,z*13.); float r1=vn(w*vec2(1.,3.)+vec2(0.,t*.35)),r2=vn(w*vec2(2.7,8.)+9.); float pud=smoothstep(.34,.60,fbm(vec2(p.x*z*2.1,z*3.1)+3.)); vec2 off=vec2((r1-.5)*.010+(r2-.5)*.005,(r1-.5)*.030+(r2-.5)*.014)*(.35+d*2.2); vec2 u2=vec2(uv.x,uv.y)+off; float lod=mix(4.2,1.4,pud)+1.5*d; vec3 rf=textureLod(B,clamp(u2,0.,1.),lod).rgb*.6+textureLod(B,clamp(u2+vec2(0,.012),0.,1.),lod+1.).rgb*.4; vec3 sk=sky(vec2(p.x+off.x*4.,d*1.15+.006)); float f=mix(.30,.85,pud)*wet; c=vec3(.0035,.004,.007)+(rf*1.15+sk*.55)*f; vec4 m=textureLod(M,vec2(uv.x,1.-uv.y),0.); c=c*(1.-m.a)+m.rgb; c+=textureLod(A,uv,0.).rgb; }
 o=vec4(c,1.); }"""
class Darkroom(GPU):
    def __init__(s, w, h):
        super().__init__(w, h); s.k = w / 1920; s.lp = s.g.program(vertex_shader=VERT, fragment_shader=FRAG); s.program('scene', SCENE); s.A, s.B = s.target(w, h, 4, 'f2', True), s.target(w // 2, h // 2, 4, 'f2', True); s.vb = s.g.buffer(reserve=60000 * 40, dynamic=True); s.vl = s.g.vertex_array(s.lp, [(s.vb, '4f 4f 2f/i', 'seg', 'col', 'par')]); s.a, s.sf = surface(w, h); s.c = s.sf.getCanvas(); s.m = s.tex(w, h, 4, 'f1', True)
    def begin(s, eye=(0, 2.6, 17.), to=(0, 4.6, 0), f=50., t=0., dusk=.8, wet=1., night_=0.):
        e, a = np.array(eye, 'f8'), np.array(to, 'f8'); F = a - e; F /= np.linalg.norm(F); R = np.cross(F, (0, 1, 0)); R /= np.linalg.norm(R); U = np.cross(R, F); s.eye, s.F, s.R, s.U, s.z = e, F, R, U, 960 / math.tan(math.radians(f) / 2); s.S = [[], []]; s.env = dict(t=t, dusk=dusk, wet=wet, night_=night_); s.hy = 540 - s.z * (-F[1]) / max(math.hypot(F[0], F[2]), 1e-6); s.c.restoreToCount(1); s.c.resetMatrix(); s.c.clear(0); s.c.scale(s.k, s.k); return s
    def px(s, p, mirror=False):
        """World to picture; p is (n, 3), y up, the ground is y = 0."""
        q = np.asarray(p, 'f8') * ((1, -1, 1) if mirror else (1, 1, 1)) - s.eye; z = np.maximum(q @ s.F, .004); return np.stack([960 + s.z * (q @ s.R) / z, 540 - s.z * (q @ s.U) / z], 1), z
    def trail(s, p, col, amp=1., w=1.6, halo=.10, hw=11., gain=None, flat=False, near=17.):
        """The way of a lamp: p (n, 3), or (n, 2) in the picture if flat. gain: light at every point."""
        p = np.asarray(p, 'f8'); col = np.array([int(col[i:i + 2], 16) / 255 for i in (0, 2, 4)]) ** 2.2 if isinstance(col, str) else np.asarray(col)
        for m in ((0,) if flat else (0, 1)):
            q, z = (p, None) if flat else s.px(p, m); sc = np.ones(len(q)) if flat else np.clip(near / z, .15, 6); a, b = q[:-1], q[1:]; n = len(a); g = np.ones(n) if gain is None else np.asarray(gain)[:n]; ok = (np.abs(a[:, 0] - 960) < 2600) & (np.abs(b[:, 0] - 960) < 2600) & (np.abs(a[:, 1] - 540) < 2400) & (g > 1e-4)
            for ww, aa in ((w, amp), (hw, amp * halo)) if halo else ((w, amp),):
                r = np.zeros((n, 10), 'f4'); r[:, :2], r[:, 2:4] = a, b; r[:, 4:7] = col; r[:, 7] = aa * g; r[:, 8] = ww * np.clip(sc[:-1], .55, 2.2); s.S[m].append(r[ok])
    def bulbs(s, p, col, amp=1., w=2.2, halo=.12, hw=14., gain=None, flat=False, near=17.):
        """Lamps that stand still."""
        p = np.asarray(p, 'f8').reshape(-1, 2 if flat else 3); col = np.array([int(col[i:i + 2], 16) / 255 for i in (0, 2, 4)]) ** 2.2 if isinstance(col, str) else np.asarray(col)
        for m in ((0,) if flat else (0, 1)):
            q, z = (p, None) if flat else s.px(p, m); sc = np.ones(len(q)) if flat else np.clip(near / z, .15, 6); g = np.ones(len(q)) if gain is None else np.asarray(gain)
            for ww, aa in ((w, amp), (hw, amp * halo)) if halo else ((w, amp),): r = np.zeros((len(q), 10), 'f4'); r[:, :2] = q; r[:, 2:4] = q + (.5, 0); r[:, 4:7] = col; r[:, 7] = aa * g; r[:, 8] = ww * np.clip(sc, .4, 2.2); r[:, 9] = 1; s.S[m].append(r[g > 1e-4])
    def shape(s, p, col='05060b', a=1.):
        """A dark shape before the sky, and upside down on the ground."""
        q, z = s.px(p); o = skia.Path(); o.moveTo(*q[0]); [o.lineTo(*v) for v in q[1:]]; o.close(); s.c.drawPath(o, skia.Paint(AntiAlias=True, Color=hexc(col, a)))
    def shoot_(s, frame, fade=1., expo=1., **lens):
        for m, (tx, fb) in enumerate((s.A, s.B)):
            fb.use(); s.g.clear(0, 0, 0, 0); d = np.concatenate(s.S[m]) if s.S[m] else np.zeros((0, 10), 'f4')
            for i in range(0, len(d), 60000): x = d[i:i + 60000]; s.vb.orphan(); s.vb.write(x.tobytes()); s.lp['res'].value = (1920., 1080.); s.g.enable(moderngl.BLEND); s.g.blend_func = moderngl.ONE, moderngl.ONE; s.vl.render(moderngl.TRIANGLE_STRIP, vertices=4, instances=len(x)); s.g.disable(moderngl.BLEND)
            tx.build_mipmaps()
        s.sf.flushAndSubmit(); s.m.write(s.a); s.m.build_mipmaps(); s.shoot(lambda f, j: s.run('scene', f, (s.A[0], s.B[0], s.m), res=(s.w, s.h), hor=1 - s.hy / 1080, **s.env), 1); return s.develop(frame, **{**dict(focus=1., aper=0., vign=.45, bloom=1.35, grain=.014, expo=1.25 * expo, fade=fade, sat=1.05), **lens})
