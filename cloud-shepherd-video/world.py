"""The engine: a small GPU world of solids and clouds, and helpers to pose them."""
import math, os
from pathlib import Path
import numpy as np
import moderngl
HERE = Path(__file__).resolve().parent; FPS = 30
V = lambda *a: np.array(a, 'f8'); lerp = lambda a, b, u: a + (b - a) * u
def ss(a, b, x): u = min(max((x - a) / (b - a), 0.), 1.); return u * u * (3 - 2 * u)
def keys(t, *k):
    """Smooth value between (time, value) keys."""
    if t <= k[0][0]: return np.asarray(k[0][1], 'f8') * 1.
    for (a, x), (b, y) in zip(k, k[1:]):
        if t <= b: return lerp(np.asarray(x, 'f8'), np.asarray(y, 'f8'), ss(a, b, t))
    return np.asarray(k[-1][1], 'f8') * 1.

# the ground, as in solid.glsl
def _hash(x, y): q = np.array([x, y, x]) * .1031 % 1.; q = q + q @ (q[[1, 2, 0]] + 33.33); return (q[0] + q[1]) * q[2] % 1.
def noi(x, y):
    i, j = math.floor(x), math.floor(y); f, g = x - i, y - j; f = f ** 3 * (f * (f * 6 - 15) + 10); g = g ** 3 * (g * (g * 6 - 15) + 10)
    return lerp(lerp(_hash(i, j), _hash(i + 1, j), f), lerp(_hash(i, j + 1), _hash(i + 1, j + 1), f), g)
def ground(x, z, place=0):
    n = noi(x * .35, z * .35) * .5 + noi(x * .9 + 7, z * .9 + 7) * .18
    if place == 0: a = max(abs(z + math.sin(x * .09) * 2) - 3.6, 0); return n * .6 - .25 - a ** 1.45 * .2 + (noi(x * .16 + 3, z * .16 + 3) - .5) * a * .35
    u = min(max((math.hypot(x * .8, z) - 16) / 44, 0), 1); b = n * .16 - .08 + u * u * (3 - 2 * u) * 6 * (.3 + 1.1 * noi(x * .05 + 2, z * .05 + 2))
    q = math.hypot((x - 1.05) * .8, (z - .35) * 1.25); return b * (1 - ss(2.6, 1.3, q)) - .10 * ss(1.35, .2, q)

LIGHT = {  # sun azimuth and height in degrees; sun, ambient, zenith, horizon, glow, mountain, lit mountain; bounce, stars
    'predawn': (28, 1.5, (.55, .30, .24), (.20, .24, .38), (.07, .11, .26), (.62, .42, .44), (.75, .34, .18), (.09, .11, .20), (.22, .20, .30), .3, .35),
    'morning': (28, 13, (3.2, 2.0, 1.1), (.34, .43, .68), (.11, .25, .56), (.80, .56, .42), (1.1, .62, .30), (.16, .20, .33), (.50, .42, .42), 1., 0.),
    'day': (34, 27, (2.55, 1.95, 1.25), (.36, .46, .66), (.09, .27, .62), (.60, .66, .70), (.6, .46, .30), (.20, .25, .36), (.52, .50, .48), 1., 0.),
    'dry': (152, 34, (3.0, 2.3, 1.5), (.46, .47, .52), (.16, .33, .60), (.80, .64, .46), (.8, .55, .3), (.42, .29, .22), (.72, .52, .37), 1.2, 0.),
    'rain': (152, 30, (1.5, 1.25, 1.05), (.52, .57, .66), (.25, .36, .50), (.74, .70, .64), (.4, .3, .2), (.32, .27, .26), (.50, .42, .36), .9, 0.),
    'dusk': (200, 5, (2.5, 1.05, .55), (.34, .30, .46), (.13, .16, .38), (.98, .50, .38), (1.1, .42, .20), (.17, .14, .25), (.45, .27, .30), .7, .1),
    'night': (60, 36, (.20, .27, .46), (.055, .075, .14), (.012, .022, .065), (.055, .085, .17), (.03, .05, .09), (.022, .032, .065), (.05, .07, .12), .4, 1.)}
def light(a, b=None, u=0.):
    A = LIGHT[a]; B = LIGHT[b or a]; g = [lerp(np.array(x, 'f8'), np.array(y, 'f8'), u) for x, y in zip(A, B)]; az, el = np.radians(g[0]), np.radians(g[1])
    return dict(sun=V(math.cos(az) * math.cos(el), math.sin(el), math.sin(az) * math.cos(el)), cSun=g[2], cAmb=g[3], cZen=g[4], cHor=g[5], cGlow=g[6], cMount=g[7], cMountLit=g[8], cBounce=float(g[9]), stars=float(g[10]))

_r = np.random.default_rng(11); SHAPES = []
for c in range(9):  # six lumps each: a broad base and a crown
    o = [(-.62, -.05, .02, .56), (.60, -.08, -.05, .54), (0, 0, .30, .60), (.02, .02, -.34, .55), (-.18, .40, .02, .52), (.30, .32, .06, .42)]
    SHAPES.append(np.array(o) + np.c_[_r.normal(0, .075, (6, 3)), _r.normal(0, .035, 6)])
SMALL = 6; SHAPES[SMALL] = np.array([(-.38, -.04, 0, .52), (.36, -.06, .05, .50), (0, .0, .26, .52), (.0, .30, -.02, .56), (.03, .0, -.26, .48), (-.05, .1, 0, .5)])
SIZES = [1.15, .95, 1.25, 1.0, .88, 1.1, .52, .30, .3]
def cloud(i, p, t=0., squash=0., lean=0., turn=0., size=None, dens=1., bell=True, wob=1., sway=0.):
    """One cloud with its bell. squash > 0 flattens it; lean tips it along x (radians); turn spins it."""
    s = SIZES[i] if size is None else size; p = np.array(p, 'f8'); o = SHAPES[i].copy(); k = np.arange(6) * 1.7 + i * 2.1
    o[:, :3] += wob * .055 * np.c_[np.sin(t * .9 + k), np.sin(t * 1.25 + k * 1.3), np.sin(t * .75 + k * .8)]; o[:, 3] *= 1 + wob * .035 * np.sin(t * 1.1 + k)
    o[:, 1] *= 1 - squash; o[:, [0, 2]] *= 1 + squash * .45; c, q = math.cos(lean), math.sin(lean); x, y = o[:, 0] * c + o[:, 1] * q, o[:, 1] * c - o[:, 0] * q
    c, q = math.cos(turn), math.sin(turn); X, Z = x * c - o[:, 2] * q, x * q + o[:, 2] * c; b = np.c_[X, y, Z, o[:, 3]] * s; b[:, :3] += p
    return dict(i=i, blobs=b, bound=np.r_[p, np.max(np.linalg.norm(b[:, :3] - p, axis=1) + b[:, 3] * 1.28)], dens=dens,
                bell=np.r_[p + V(math.sin(sway) * .3, -.62 * (1 - squash * .7) - .20 / s * .55, 0) * s, .85 if i == SMALL else 1.15] if bell else None)
def herder(p, heading=0., place=0, walk=0., lean=0., sit=0., yaw=0., pitch=0., crook='hold', tip=None, base=None):
    p = V(p[0], ground(p[0], p[-1], place) if len(p) == 2 else p[1], p[-1]); f = V(math.cos(heading), 0, math.sin(heading)); s = V(-f[2], 0, f[0]); free = 0.
    if crook == 'hold': b = p + f * (.36 + .10 * math.sin(walk)) + s * .24; b[1] = ground(b[0], b[2], place) + .07 * max(math.cos(walk), 0); e = b + V(0, 1.72, 0) + f * (.05 + .07 * math.sin(walk))
    elif crook == 'point': b, e = p + f * .12 + s * .22 + V(0, .72, 0), np.array(tip, 'f8')
    elif crook == 'stand': b, e, free = np.array(base, 'f8'), np.array(tip, 'f8'), 1.
    return dict(herd=np.r_[p, heading], pose=(walk, lean, sit, yaw), pose2=(pitch, 0, 1, 0), crook0=np.r_[b, free], crookTip=e)
def cam(pos, look, fov=30., roll=0.):
    pos, look = np.array(pos, 'f8'), np.array(look, 'f8'); f = look - pos; f /= np.linalg.norm(f); r = np.cross(f, V(0, 1, 0)); r /= np.linalg.norm(r); u = np.cross(r, f); c, s = math.cos(roll), math.sin(roll)
    return dict(cam=pos, fwd=f, right=-r * c - u * s, up=u * c - r * s, fov=math.tan(math.radians(fov) / 2))

VS = '#version 430\nout vec2 uv; void main(){ uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2); gl_Position=vec4(uv*2.-1.,0,1); }'
BLUR = '#version 430\nin vec2 uv; out vec4 c; uniform sampler2D img; uniform vec2 d; void main(){ c=vec4(0); float w=0.; for(int i=-12;i<=12;i++){ float k=exp(-float(i*i)/50.); c+=min(texture(img,uv+d*float(i)),vec4(6.))*k; w+=k; } c/=w; }'
MIX = '''#version 430
in vec2 uv; out vec4 col; uniform sampler2D solid,depth,cl; uniform vec2 res; uniform int nd; uniform vec4 drop[80]; uniform float dropA; uniform vec3 dropC;
void main(){ vec4 s=texture(solid,uv); float d=texture(depth,uv).r; vec2 px=1./vec2(textureSize(cl,0)); vec4 a=vec4(0); float w=0.;
 for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){ vec2 q=uv+vec2(x,y)*px*.75; float k=exp(-float(x*x+y*y)*.9)/(1e-3+abs(log(max(texture(depth,q).r,.05)/max(d,.05)))*6.+.03); a+=texture(cl,q)*k; w+=k; } a/=w; vec3 c=s.rgb*a.a+a.rgb;
 vec2 p=gl_FragCoord.xy; for(int i=0;i<nd;i++){ vec2 u=drop[i].xy,v=drop[i].zw,e=v-u; float h=clamp(dot(p-u,e)/dot(e,e),0.,1.); float k=smoothstep(res.y*.0021,0.,length(p-u-e*h)); c=mix(c,dropC,k*dropA*(.35+.65*h)); } col=vec4(c,1.); }'''
class Stage:
    def __init__(s, w=1920, h=1080, sub=4, half=2):
        s.w, s.h, s.sub = w, h, sub; s.g = g = moderngl.create_standalone_context(require=430); src = lambda n: '#version 430\n' + (HERE / n).read_text('utf8').replace('#include common', (HERE / 'common.glsl').read_text('utf8'))
        P = lambda f: g.program(vertex_shader=VS, fragment_shader=f); s.solid, s.cloud, s.mix, s.blur, s.post = P(src('solid.glsl')), P(src('cloud.glsl')), P(MIX), P(BLUR), P(src('post.glsl')); s.vao = {p: g.vertex_array(p, []) for p in (s.solid, s.cloud, s.mix, s.blur, s.post)}
        T = lambda w, h, n=4, d='f2': g.texture((w, h), n, dtype=d); s.a, s.d, s.c, s.m = T(w, h), T(w, h, 1, 'f4'), T(w // half, h // half), T(w, h); s.acc = T(w, h, 4, 'f4'); s.b1, s.b2 = T(w // 4, h // 4), T(w // 4, h // 4); s.out = T(w, h, 4, 'f1')
        F = lambda *t: g.framebuffer(list(t)); s.fa, s.fc, s.fm, s.facc, s.f1, s.f2, s.fo = F(s.a, s.d), F(s.c), F(s.m), F(s.acc), F(s.b1), F(s.b2), F(s.out); s.copy = P('#version 430\nin vec2 uv; out vec4 c; uniform sampler2D img; uniform float k; void main(){ c=vec4(texture(img,uv).rgb*k,1.); }'); s.vao[s.copy] = g.vertex_array(s.copy, []); s.noise()
    def noise(s, n=96):
        f = HERE / 'build/noise.npy'
        if not f.exists():
            r = np.random.default_rng(3); g = np.stack(np.meshgrid(*[np.arange(n) / n] * 3, indexing='ij'), -1).astype('f4'); from scipy.spatial import cKDTree
            def worley(m): c = (np.stack(np.meshgrid(*[np.arange(m)] * 3, indexing='ij'), -1).reshape(-1, 3) + r.random((m ** 3, 3))) / m; d = cKDTree(c % 1., boxsize=1.).query(g.reshape(-1, 3), workers=-1)[0].reshape(n, n, n) * m; return np.clip(1 - d, 0, 1)
            a = worley(5) * .60 + worley(10) * .27 + worley(20) * .13; b = worley(9) * .55 + worley(18) * .30 + worley(32) * .15; q = lambda x: (x - x.min()) / (x.max() - x.min()); f.parent.mkdir(exist_ok=True); np.save(f, (np.stack([q(a), q(b)], -1) * 255).astype('u1'))
        s.nz = s.g.texture3d((n, n, n), 2, np.load(f).tobytes()); s.nz.repeat_x = s.nz.repeat_y = s.nz.repeat_z = True; s.nz.build_mipmaps(); s.nz.filter = (moderngl.LINEAR, moderngl.LINEAR)
    def set(s, p, d):
        for k, v in d.items():
            if k in p:
                u = p[k]; v = np.asarray(v)
                if u.array_length > 1 or v.dtype.kind == 'f' and v.ndim: u.write(v.astype('f4').tobytes())
                else: u.value = v.item() if v.ndim == 0 else tuple(v.tolist())
    def draw(s, state, frame=0):
        """state(t_offset) gives the scene at a moment; the sub-frames blur motion and smooth edges."""
        g = s.g; s.facc.use(); g.clear(0, 0, 0, 0); n = s.sub; J = [((i + .5) / n - .5, ((i * 2 + 1) % n + .5 * (i * 2 >= n)) / n - .4) for i in range(n)]; last = None
        for i in range(n):
            q = state((i / n - .5) * .5 / FPS); u = pack(q, s.w, s.h); g.disable(moderngl.BLEND)
            s.fa.use(); s.set(s.solid, u | dict(res=V(s.w, s.h), jit=V(*J[i]))); s.vao[s.solid].render(vertices=3); g.finish()
            s.fc.use(); s.d.use(0); s.nz.use(1); s.set(s.cloud, u | dict(res=V(s.w, s.h), jit=V(*J[i]), seed=float(i + (frame % 8) * n), depth=0, nz=1)); s.vao[s.cloud].render(vertices=3); g.finish()
            s.fm.use(); s.a.use(0); s.d.use(1); s.c.use(2); s.set(s.mix, u | dict(res=V(s.w, s.h), solid=0, depth=1, cl=2)); s.vao[s.mix].render(vertices=3)
            s.facc.use(); g.enable(moderngl.BLEND); g.blend_func = moderngl.ONE, moderngl.ONE; s.m.use(0); s.set(s.copy, dict(img=0, k=1. / n)); s.vao[s.copy].render(vertices=3); last = q
        g.disable(moderngl.BLEND); s.f1.use(); s.acc.use(0); s.set(s.blur, dict(img=0, d=V(4 / s.w, 0))); s.vao[s.blur].render(vertices=3); s.f2.use(); s.b1.use(0); s.set(s.blur, dict(img=0, d=V(0, 4 / s.h))); s.vao[s.blur].render(vertices=3)
        s.fo.use(); s.acc.use(0); s.b2.use(1); s.set(s.post, dict(img=0, blr=1, frame=float(frame), res=V(s.w, s.h), fade=float(last.get('fade', 1.)), fadeCol=V(*last.get('fadeCol', (0, 0, 0))), vign=.9, expo=float(last.get('expo', 1.)))); s.vao[s.post].render(vertices=3)
        return np.frombuffer(s.fo.read(components=4), 'u1').reshape(s.h, s.w, 4)[::-1].copy()
def project(q, p, w, h):
    v = np.array(p) - q['cam']; z = v @ q['fwd']; return (V(v @ q['right'], v @ q['up']) / z / q['fov'] * h / 2 + V(w / 2, h / 2)) if z > .05 else V(-999, -999)
def pack(q, w, h):
    u = dict(place=0, green=0., puddle=0., wind=1., T=0., shadeAmt=.75, stars=0., herd=V(0, -99, 0, 0), pose=V(0, 0, 0, 0), pose2=V(0, 0, 0, 0), crook0=V(0, 0, 0, 0), crookTip=V(0, 1, 0), dropA=.55, hang=1., petal=V(0, 0, 0, 0), dropC=V(.8, .86, .95)); u.update({k: v for k, v in q.items() if k not in ('clouds', 'flowers', 'bells', 'ripples', 'drops', 'fade', 'expo', 'fadeCol')})
    B, D, S = np.zeros((54, 4)), np.zeros(9), np.zeros((9, 4)); bells = []
    for n, c in enumerate(q.get('clouds', [])): B[n * 6:n * 6 + 6] = c['blobs']; S[n] = c['bound']; D[n] = c['dens']; bells += [c['bell']] if c['bell'] is not None else []
    bells += [np.array(b, 'f8') for b in q.get('bells', [])]; L = np.zeros((9, 4)); F, G, R, E = np.zeros((24, 4)), np.zeros((24, 4)), np.zeros((6, 4)), np.zeros((80, 4))
    for i, b in enumerate(bells): L[i] = b
    for i, f in enumerate(q.get('flowers', [])): F[i], G[i] = f[:4], (*f[4:7], 0)
    for i, r in enumerate(q.get('ripples', [])): R[i] = r
    ds = q.get('drops', [])[:80]
    for i, (a, b) in enumerate(ds): E[i] = np.r_[project(q, a, w, h), project(q, b, w, h)]
    return u | dict(blob=B, bound=S, dens=D, bell=L, flower=F, flower2=G, nf=len(q.get('flowers', [])), ripple=R, drop=E, nd=len(ds)) | {k: float(u[k]) for k in ('green', 'puddle', 'wind', 'T', 'stars', 'shadeAmt', 'fov', 'dropA', 'hang')}
