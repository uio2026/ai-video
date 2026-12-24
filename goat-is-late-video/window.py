"""The renderer. A scene fills in a View: the camera, up to three sheets of paper, the lantern, the lights; Stage turns it into a picture."""
import math
from pathlib import Path
import moderngl, numpy as np, skia
from paper import Sheet, ss, lerp, HMAX
from lattice import X0, Y0, X1, Y1
from timing import FPS
HERE = Path(__file__).resolve().parent; W, H = 1920, 1080; NL = 3; TW, TH = 2304, 1296; M = 800.      # 800 window units are a metre
VS = '#version 430\nout vec2 uv; void main(){ uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2); gl_Position=vec4(uv*2.-1.,0,1); }'
ALPHA = """#version 430
// softened copies of a sheet: a little, more, and far around it together with its height
in vec2 uv; out vec4 c; layout(binding=0) uniform sampler2D a; layout(binding=1) uniform sampler2D b; uniform vec2 d; uniform vec3 sg; uniform int first;
void main(){ vec4 s=vec4(0); float w=0.; for(int i=-10;i<=10;i++){ float x=float(i)/4.; float k=exp(-x*x*.5); vec2 u1=uv+d*x*sg.x,u2=uv+d*x*sg.y,u3=uv+d*x*sg.z; vec4 v; if(first==1){ vec4 f=textureLod(a,u3,max(log2(sg.z*.5),0.)); v=vec4(textureLod(a,u1,max(log2(sg.x*.5),0.)).a,textureLod(a,u2,max(log2(sg.y*.5),0.)).a,f.a,f.g); } else v=vec4(textureLod(b,u1,0.).r,textureLod(b,u2,0.).g,textureLod(b,u3,0.).ba); s+=v*k; w+=k; } c=s/w; }"""
BLUR = '#version 430\nin vec2 uv; out vec4 c; layout(binding=0) uniform sampler2D img; uniform vec2 d; uniform float cut; void main(){ c=vec4(0); float w=0.; for(int i=-12;i<=12;i++){ float k=exp(-float(i*i)/60.); vec3 x=min(textureLod(img,uv+d*float(i),cut>0.?2.:0.).rgb,vec3(9.)); if(cut>0.) x*=smoothstep(cut*.5,cut*1.6,max(x.r,max(x.g,x.b))); c.rgb+=x*k; w+=k; } c/=w; }'
COPY = '#version 430\nin vec2 uv; out vec4 c; layout(binding=0) uniform sampler2D img; uniform float k; void main(){ c=texture(img,uv)*k; }'
class _Sheet(Sheet):
    def __init__(s, v, k): s.v, s.k, s.h = v, k, 2.
    @property
    def c(s): return s.v.canvas(s.k)
class View:
    """Everything that one moment needs. Window scenes draw paper with sheet(k); the scene outside uses beam() and glowing()."""
    def __init__(v, st):
        v.st = st; v.kind = 'glass'; v.cam(0, 0, 2050); v.lamp = (0, 0, 14, 0.); v.lampC = (1.0, .52, .17); v.lit = [0.] * 12; v.key = (-.42, -.58, .80); v.room = 1.; v.day = 0.; v.flare = 0.; v.breath = (0, 0, 1, 0.); v.grow = 1.; v.ice = 1.; v.expo = 1.25; v.fade = 1.; v.fadeC = (0, 0, 0); v.aper = .010; v.vign = .55; v.sat = 1.06; v.bgGain = .42; v.outside = None; v.used = 0; v._b = {}; v.fw = []; v.sub = 1; v.over = None
        v.P = (0., 2.0, -1.); v.map = (-1.05, -.42, 2.1, .84); v.proj = 0.; v.glow = 0.; v.spread = 1.; v.warm = (1.0, .56, .19); v.through = (.42, .010, .006); v.night = 1.; v.flakes = 1.; v.lamps = 1.
    def cam(v, x, y, w, yaw=0., pitch=0., roll=0., lens=2050., focus=None):
        """Looks at x, y on the glass so that about w units are in view; yaw and pitch (radians) swing the camera round that point."""
        D = lens * w / 1920; cy, sy, cp, sp = math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch); F = np.array([-sy * cp, sp, -cy * cp]); R = np.array([cy, 0, -sy]); U = np.cross(F, R); U = U if U[1] < 0 else -U; c, s = math.cos(roll), math.sin(roll)
        v.ro = np.array([x, y, 0.]) - F * D; v.F, v.R, v.U = F, R * c + U * s, U * c - R * s; v.fov = (960. / lens, 960. / lens * v.st.h / v.st.w); v.focus = D if focus is None else focus; v.c = (x, y, w); v.D = D
    def eye(v, pos, look, fov=50., roll=0.):
        """The camera outside, in metres."""
        v.kind = 'hill'; pos, look = np.array(pos, 'f8'), np.array(look, 'f8'); F = look - pos; F /= np.linalg.norm(F); R = np.cross((0, 1, 0), F); R /= np.linalg.norm(R); U = np.cross(F, R); c, s = math.cos(roll), math.sin(roll); v.ro, v.F, v.R, v.U = pos, F, R * c + U * s, U * c - R * s; k = math.tan(math.radians(fov) / 2); v.fov = (k, k * v.st.h / v.st.w); v.focus = 40.; v.aper = 0.; v.night = .21
    def rect(v):
        if v.kind == 'hill': return v.beamrect
        P = [v.ro + (d := v.F + v.R * a * v.fov[0] + v.U * b * v.fov[1]) * (-v.ro[2] / d[2]) for a in (-1, 1) for b in (-1, 1)]; x0, x1, y0, y1 = min(p[0] for p in P), max(p[0] for p in P), min(p[1] for p in P), max(p[1] for p in P); m = .04 * (x1 - x0) + 12; x0 -= m; x1 += m; y0 -= m; y1 += m
        w = max(x1 - x0, (y1 - y0) * TW / TH); h = w * TH / TW; return ((x0 + x1 - w) / 2, (y0 + y1 - h) / 2, w, h)
    def sheet(v, k):
        """Paper layer k (0 lies nearest the glass), in window units. It is laid out when the first thing is drawn, so the camera may be set after it."""
        return _Sheet(v, k)
    def canvas(v, k):
        if k not in v._b: c = v.st.sf[k].getCanvas(); c.restoreToCount(1); c.resetMatrix(); c.clear(0); r = v._r = v.rect(); s = TW / r[2]; c.scale(s, s); c.translate(-r[0], -r[1]); v._b[k] = c; v.used = max(v.used, k + 1)
        return v._b[k]
    def beam(v, w=1920.):
        """What stands in the light: a sheet w units wide around 0, 0 that is thrown on the hill."""
        f = w / 1920; v.beamrect = (-w / 2, -w / 2 * TH / TW, w, w * TH / TW); v.map = (-1.05 * f, -.42 * f, 2.1 * f, .84 * f); return v.sheet(0)
    def glowing(v):
        """Pictures made of light, drawn in ordinary colours on the same scale as the beam."""
        v._g = True; c = v.st.gsf.getCanvas(); c.restoreToCount(1); c.resetMatrix(); c.clear(0); r = v.beamrect; s = v.st.gsf.width() / r[2]; c.scale(s, s); c.translate(-r[0], -r[1]); return c
    _g = False
class Stage:
    def __init__(s, w=W, h=H):
        s.w, s.h = w, h; s.g = g = moderngl.create_standalone_context(require=430); src = lambda n: (HERE / n).read_text('utf8'); P = lambda f: g.program(vertex_shader=VS, fragment_shader=f); s.p = dict(glass=P(src('glass.glsl')), hill=P(src('hill.glsl')), post=P(src('post.glsl')), alpha=P(ALPHA), blur=P(BLUR), copy=P(COPY)); s.va = {k: g.vertex_array(p, []) for k, p in s.p.items()}
        info = lambda w, h: skia.ImageInfo.Make(w, h, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType); T = lambda w, h, n=4, d='f2', mip=False: s._tex(w, h, n, d, mip)
        s.a = [np.zeros((TH, TW, 4), 'u1') for _ in range(NL)]; s.sf = [skia.Surface.MakeRasterDirect(info(TW, TH), a) for a in s.a]; s.L = [T(TW, TH, 4, 'f1', True) for _ in range(NL)]; s.ga = np.zeros((TH, TW, 4), 'u1'); s.gsf = skia.Surface.MakeRasterDirect(info(TW, TH), s.ga); s.G = T(TW, TH, 4, 'f1', True)
        s.B = [(T(TW // 2, TH // 2), T(TW // 2, TH // 2)) for _ in range(NL)]; s.fB = [tuple(g.framebuffer([t]) for t in b) for b in s.B]
        wd = np.load(HERE / 'build/wood.npy').astype('f4'); s.wood = g.texture(wd.shape[::-1], 1, wd.tobytes(), dtype='f4'); s.wood.filter = (moderngl.LINEAR,) * 2; s.wood.repeat_x = s.wood.repeat_y = False
        f = [np.load(HERE / f'build/frost{n}.npy') for n in range(4)]; s.ice = g.texture_array((3840, 2160, 4), 4, b''.join(x.tobytes() for x in f)); s.ice.build_mipmaps(); s.ice.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR); s.ice.repeat_x = s.ice.repeat_y = False
        s.bg = T(768, 432, 4, 'f2', True); s.fbg = g.framebuffer([s.bg]); s.hdr = T(w, h, 4, 'f2'); s.fhdr = g.framebuffer([s.hdr]); s.acc = T(w, h, 4, 'f4', True); s.facc = g.framebuffer([s.acc]); s.b1 = [T(w // 4, h // 4), T(w // 4, h // 4)]; s.b2 = [T(w // 16, h // 16), T(w // 16, h // 16)]; s.fb1 = [g.framebuffer([t]) for t in s.b1]; s.fb2 = [g.framebuffer([t]) for t in s.b2]; s.out = T(w, h, 4, 'f1'); s.fo = g.framebuffer([s.out])
    def _tex(s, w, h, n, d, mip): t = s.g.texture((w, h), n, dtype=d); t.filter = (moderngl.LINEAR_MIPMAP_LINEAR if mip else moderngl.LINEAR, moderngl.LINEAR); t.repeat_x = t.repeat_y = False; return t
    def run(s, name, fbo, tex=(), **u):
        p = s.p[name]; fbo.use(); [t.use(i) for i, t in enumerate(tex) if t is not None]
        for k, x in u.items():
            if k not in p: continue
            q = p[k]
            if q.array_length > 1: q.write(np.asarray(x, 'i4' if isinstance(x[0], int) else 'f4').tobytes())
            else: q.value = tuple(map(float, x)) if hasattr(x, '__len__') else x
        s.va[name].render(vertices=3)
    def shoot(s, fn, t, old=None):
        """One instant, into the HDR picture. old: the same moment again, only sampled half a pixel further on."""
        if old: v, r = old, old.rect() if old._b else (0, 0, 1, 1); s.light(v, t, r); return v
        v = View(s); fn(v, t); r = v.rect() if v._b else (0, 0, 1, 1)
        for k in range(v.used):
            if k not in v._b: s.a[k][:] = 0
            s.sf[k].flushAndSubmit(); s.L[k].write(s.a[k]); s.L[k].build_mipmaps()
            if v.kind == 'glass': z = TW / r[2] / 2; sg = (3.2 * z, 13. * z, 34. * z); q = s.fB[k]; s.run('alpha', q[1], (s.L[k],), d=(2. / TW, 0), sg=sg, first=1); s.run('alpha', q[0], (None, s.B[k][1]), d=(0, 2. / TH), sg=sg, first=0)
        if v.kind == 'hill':
            if v._g: s.gsf.flushAndSubmit()
            else: s.ga[:] = 0
            s.G.write(s.ga); s.G.build_mipmaps()
        s.light(v, t, r, True); return v
    def light(s, v, t, r, first=False):
        n = min(len(v.fw), 8); F = [(*f[:4],) for f in v.fw[:8]] + [(0, 0, 0, -99)] * (8 - n); C = [tuple(f[4]) for f in v.fw[:8]] + [(0, 0, 0)] * (8 - n); hill = dict(time=t, day=v.day, P=v.P, map=v.map, proj=v.proj, glow=v.glow, spread=v.spread, warm=v.warm, through=v.through, night=v.night, flakes=v.flakes, lamps=v.lamps, nfw=n, fw=np.array(F, 'f4').ravel(), fwC=np.array(C, 'f4').ravel(), fov=v.fov)
        if v.kind == 'hill':
            s.run('hill', s.fhdr, (s.L[0], s.G), ro=v.ro, R=v.R, U=v.U, F=v.F, res=(s.w, s.h), jit=s.jit, full=1, **hill); return
        m = lambda q: (q[0] / M, -q[1] / M, -q[2] / M); o = v.ro; first and s.run('hill', s.fbg, (s.L[0], s.G), ro=(o[0] / M, 1.7 - o[1] / M, -o[2] / M), R=m(v.R * M), U=m(v.U * M), F=m(v.F * M), res=(768, 432), jit=(0, 0), full=0, **{**hill, 'proj': 0., 'glow': 0.}); first and s.bg.build_mipmaps()
        k = np.array(v.key, 'f8'); k /= np.linalg.norm(k); [b[0].use(3 + i) for i, b in enumerate(s.B)]; s.wood.use(6); s.ice.use(7); s.bg.use(8)
        s.run('glass', s.fhdr, s.L, ro=o, R=v.R, U=v.U, F=v.F, fov=v.fov, jit=s.jit, res=(s.w, s.h), rect=r, worldR=(X0, Y0, X1 - X0, Y1 - Y0), time=t, room=v.room, day=v.day, grow=v.grow, flare=v.flare, iceAmt=v.ice, lamp=v.lamp, lampC=v.lampC, lit=[float(x) for x in v.lit], used=v.used, key=k, breath=v.breath, bgGain=v.bgGain)
    jit = (0., 0.)
    def draw(s, fn, t, sub=None):
        """The finished frame at t. sub instants inside the open shutter are added up."""
        n = abs(sub or -2); g = s.g; v = None; s.facc.use(); g.clear(0, 0, 0, 0)      # a negative number: smooth edges only, for calm shots
        for i in range(n): s.jit = ((i + .5) / n - .5, ((i * 7 + 3) % n + .5) / n - .5); v = s.shoot(fn, t if (sub or -2) < 0 else t + (i / n - .5) * .5 / FPS, v if (sub or -2) < 0 else None); g.enable(moderngl.BLEND); g.blend_func = moderngl.ONE, moderngl.ONE; s.run('copy', s.facc, (s.hdr,), k=1. / n); g.disable(moderngl.BLEND)
        s.acc.build_mipmaps(); s.run('blur', s.fb1[1], (s.acc,), d=(4. / s.w, 0), cut=.75); s.run('blur', s.fb1[0], (s.b1[1],), d=(0, 4. / s.h), cut=0.); s.run('blur', s.fb2[1], (s.b1[0],), d=(16. / s.w, 0), cut=0.); s.run('blur', s.fb2[0], (s.b2[1],), d=(0, 16. / s.h), cut=0.)
        s.run('post', s.fo, (s.acc, s.b1[0], s.b2[0]), res=(s.w, s.h), focus=float(v.focus), aper=v.aper, expo=v.expo, fade=v.fade, fadeC=v.fadeC, frame=round(t * FPS), vign=v.vign, sat=v.sat); im = np.frombuffer(s.fo.read(components=3), 'u1').reshape(s.h, s.w, 3)[::-1].copy(); return v.over(im, t) if v.over else im
