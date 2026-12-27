"""A cathode-ray tube with one beam.

A scene is a list of lines. The beam runs along them, one after another, at a fixed speed, and starts again when it gets to the end.
What it touches lights up and fades. When there is more to draw than it can manage in a thirtieth of a second, the oldest lines are
already going dark while the newest are drawn: that flicker is not an effect, it is arithmetic (beam.py writes down how it goes)."""
import moderngl
from cues import *
from gpu import GPU
SEG_VS = """#version 430
in vec4 seg; in vec2 w; uniform vec2 res; out vec2 p; flat out vec4 s; flat out vec2 g; uniform float sig;
void main(){ vec2 a=seg.xy,b=seg.zw,d=b-a; float l=length(d); d=l>1e-4?d/l:vec2(1,0); vec2 n=vec2(-d.y,d.x); float r=sig*4.+1.; vec2 c=vec2(gl_VertexID&1,(gl_VertexID>>1)&1)*2.-1.; vec2 q=(c.x<0.?a:b)+d*c.x*r+n*c.y*r; p=q; s=seg; g=w; gl_Position=vec4(q/res*2.-1.,0,1); gl_Position.y=-gl_Position.y; }"""
SEG_FS = """#version 430
in vec2 p; flat in vec4 s; flat in vec2 g; out vec4 o; uniform float sig;
float cdf(float x){ float t=1./(1.+.3275911*abs(x)*.70710678); float e=1.-(((((1.061405429*t-1.453152027)*t)+1.421413741)*t-.284496736)*t+.254829592)*t*exp(-x*x*.5); return .5+.5*sign(x)*e; }
void main(){ vec2 d=s.zw-s.xy; float l=length(d); float k; if(l<.05){ vec2 q=p-s.xy; k=exp(-dot(q,q)/(2.*sig*sig))*g.y; } else { d/=l; vec2 q=p-s.xy; float x=dot(q,d),y=dot(q,vec2(-d.y,d.x)); k=exp(-y*y/(2.*sig*sig))*(cdf(x/sig)-cdf((x-l)/sig)); } o=vec4(k*g.x,k*g.x,0,0); }"""
FADE = '#version 430\nin vec2 uv; out vec4 o; layout(binding=0) uniform sampler2D P; uniform vec2 k; void main(){ vec4 c=textureLod(P,uv,0.); o=vec4(c.rg*k,0,0); }'
FACE = """#version 430
// Phosphor, glass, and very little light in the room
in vec2 uv; out vec4 o; layout(binding=0) uniform sampler2D P; uniform vec2 res; uniform float seed,room,bend; uniform vec3 slowC,fastC;
float h(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
float vn(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y); }
void main(){ vec2 c=(uv-.5)*vec2(res.x/res.y,1.); float r2=dot(c,c); vec2 q=c*(1.+bend*(r2-.25)); vec2 u=q/vec2(res.x/res.y,1.)+.5; vec2 P_=textureLod(P,u,0.).rg; vec2 px=uv*res/res.y*1080.; float grain=.86+.28*vn(px/1.6); vec3 col=(P_.r*slowC+P_.g*fastC)*grain;
 vec2 e=abs(q)-vec2(res.x/res.y*.5,.5)+.035; float edge=length(max(e,0.))-.035; float in_=smoothstep(.004,-.006,edge); vec3 glass=vec3(.0040,.0085,.0062)*(1.-.8*r2)*room+vec3(.006,.009,.008)*exp(-pow((c.x+c.y*.6+.62)/.10,2.))*smoothstep(.5,-.4,c.y)*.35*room; float dust=step(.9992,h(floor(px/2.)))*.012*room; col=col*in_+glass*in_+dust*in_+vec3(.0016,.0018,.0017)*(1.-in_); o=vec4(col,1.); }"""
SLOW, FAST = .24, .030                                                                # how long green and white take to fade, in seconds
class Tube(GPU):
    def __init__(s, w, h):
        super().__init__(w, h); g = s.g; s.seg = g.program(vertex_shader=SEG_VS, fragment_shader=SEG_FS); s.buf = g.buffer(reserve=24 * 60000, dynamic=True); s.sva = g.vertex_array(s.seg, [(s.buf, '4f 2f/i', 'seg', 'w')]); s.program('fade', FADE); s.program('face', FACE); s.ph = [s.target(w, h, 2, 'f4') for _ in '12']; s.reset()
    def reset(s): [f.clear() for _, f in s.ph]
    def step(s, segs, w):
        """A thirtieth of a second: everything fades, and the beam draws these segments (in the units of a picture 1920 wide)."""
        s.ph.reverse(); s.run('fade', s.ph[1][1], (s.ph[0][0],), k=(math.exp(-1 / FPS / SLOW), math.exp(-1 / FPS / FAST)))
        if len(segs):
            z = s.w / 1920; a = np.zeros((len(segs), 6), 'f4'); a[:, :4] = segs * z; a[:, 4] = w; a[:, 5] = 1.6; s.buf.write(a[:60000].tobytes()); s.ph[1][1].use(); s.g.enable(moderngl.BLEND); s.g.blend_func = moderngl.ONE, moderngl.ONE; s.seg['res'].value = (s.w, s.h); s.seg['sig'].value = 1.15 * z; s.sva.render(moderngl.TRIANGLE_STRIP, 4, instances=min(len(a), 60000)); s.g.disable(moderngl.BLEND)
    def show(s, i, room=1., expo=1., bend=.035, bloom=1.6): s.shoot(lambda f, j: s.run('face', f, (s.ph[1][0],), res=(s.w, s.h), seed=float(i % 61), room=room, bend=bend, slowC=(.012, .125, .042), fastC=(.18, .62, .34)), 1); return s.develop(i, focus=1., aper=0., expo=expo, vign=.5, bloom=bloom, grain=.007, sat=1.)
FOOT = 872., 940.                                                                    # between these heights every drawing gives way to the captions
def clip(S, W_, x0=-10., x1=1930., y0=-10., y1=1090.):
    """Only what lies on the screen costs the beam any time."""
    d = S[:, 2:] - S[:, :2]; u0, u1 = np.zeros(len(S)), np.ones(len(S)); ok = np.ones(len(S), bool)
    for k, lo, hi in ((0, x0, x1), (1, y0, y1)):
        p, v = S[:, k], d[:, k]; z = np.abs(v) < 1e-9; ok &= ~(z & ((p < lo) | (p > hi))); w = np.where(z, 1., v); a, b = (lo - p) / w, (hi - p) / w; u0 = np.where(z, u0, np.maximum(u0, np.minimum(a, b))); u1 = np.where(z, u1, np.minimum(u1, np.maximum(a, b)))
    ok &= u1 >= u0; S, d, u0, u1 = S[ok], d[ok], u0[ok, None], u1[ok, None]; return np.concatenate([S[:, :2] + d * u0, S[:, :2] + d * u1], 1).astype('f4'), W_[ok]
def path(lines):
    """Lines as segments with their lengths. A line is (points, brightness)."""
    S, W_ = [], []
    for p, w in lines:
        p = np.asarray(p, 'f4').reshape(-1, 2)
        if len(p) == 1: p = np.repeat(p, 2, 0)
        S.append(np.concatenate([p[:-1], p[1:]], 1)); W_.append(np.full(len(p) - 1, w, 'f4'))
    if not S: return np.zeros((0, 4), 'f4'), np.zeros(0, 'f4'), np.zeros(0, 'f4')
    S, W_ = clip(np.concatenate(S), np.concatenate(W_)); y = (S[:, 1] + S[:, 3]) / 2; n = np.where(np.maximum(S[:, 1], S[:, 3]) > FOOT[0], np.ceil(np.hypot(S[:, 2] - S[:, 0], S[:, 3] - S[:, 1]) / 26).clip(1, 90), 1).astype(int)
    if (n > 1).any():      # lines fade out above the captions, so they are cut into short pieces there
        i = np.repeat(np.arange(len(S)), n); j = np.concatenate([np.arange(k) for k in n]); a, b = S[i, :2], S[i, 2:]; m = n[i][:, None]; S = np.concatenate([a + (b - a) * j[:, None] / m, a + (b - a) * (j[:, None] + 1) / m], 1); W_ = W_[i]; y = (S[:, 1] + S[:, 3]) / 2
    k = np.clip((FOOT[1] - y) / (FOOT[1] - FOOT[0]), 0, 1); W_ = W_ * k * k * (3 - 2 * k); g = W_ > .004; S, W_ = S[g], W_[g]; return S, W_, np.hypot(S[:, 2] - S[:, 0], S[:, 3] - S[:, 1]) + 1.5
def part_of(S, W_, L, a, n):
    """What the beam covers when it starts at a (0 to 1) of the way and gets n of the way round."""
    if n >= 1 or not len(S): return S, W_
    c = np.cumsum(L); tot = c[-1]; a0, a1 = a * tot, (a + n) * tot; lo = c - L; out_ = []
    for x0, x1 in ((a0, min(a1, tot)), (0, a1 - tot)):
        if x1 <= x0: continue
        k = (c > x0) & (lo < x1); s = S[k].copy(); u0 = np.clip((x0 - lo[k]) / L[k], 0, 1)[:, None]; u1 = np.clip((x1 - lo[k]) / L[k], 0, 1)[:, None]; d = s[:, 2:] - s[:, :2]; p = s[:, :2].copy(); s[:, :2] = p + d * u0; s[:, 2:] = p + d * u1; out_.append((s, W_[k]))
    return (np.concatenate([x[0] for x in out_]), np.concatenate([x[1] for x in out_])) if out_ else (S[:0], W_[:0])
