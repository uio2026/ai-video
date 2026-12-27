"""The stage: a small renderer for a paper pop-up book on a desk, drawn on the graphics card with ModernGL.

Every frame is the average of many passes. Each pass moves the lens, the lamp and one light of the soft sky a
little, so depth of field, soft shadows, contact shade and smooth edges all come from the same sum.
Cards (cut paper) are drawn by skia into one texture atlas and drawn together as thin stacks of layers.
World units are about a centimetre: x right, y up, z towards the reader. The page lies at y = PAGE.
"""
import math, pathlib
import moderngl, numpy as np, skia
HERE = pathlib.Path(__file__).parent
W, H, FPS, PAGE, PPU = 1920, 1080, 30, 1.5, 72      # PPU: texture pixels per world unit
ATLAS, LAYERS, SHELLS = 8192, 2, 5


# ---- matrices (row vectors are never used: M @ [x, y, z, 1])
def T(x=0, y=0, z=0): m = np.eye(4); m[:3, 3] = x, y, z; return m
def S(x, y=None, z=None): return np.diag([x, x if y is None else y, x if z is None else z, 1.])
def R(ax, deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a); m = np.eye(4); i, j = {'x': (1, 2), 'y': (2, 0), 'z': (0, 1)}[ax]
    m[i, i] = m[j, j] = c; m[i, j], m[j, i] = -s, s; return m
def mul(*ms):
    r = ms[0]
    for m in ms[1:]: r = r @ m
    return r
def look(eye, target, up=(0, 1, 0)):
    eye = np.asarray(eye, float); f = np.asarray(target, float) - eye; f /= np.linalg.norm(f); s = np.cross(f, up); s /= np.linalg.norm(s); u = np.cross(s, f)
    m = np.eye(4); m[0, :3], m[1, :3], m[2, :3] = s, u, -f; m[:3, 3] = -m[:3, :3] @ eye; return m, s, u, f
def persp(fov, asp, n, f):
    t = 1 / math.tan(math.radians(fov) / 2); m = np.zeros((4, 4)); m[0, 0], m[1, 1] = t / asp, t; m[2, 2], m[2, 3], m[3, 2] = (f + n) / (n - f), 2 * f * n / (n - f), -1; return m
def ortho(r, n, f): m = np.eye(4); m[0, 0] = m[1, 1] = 1 / r; m[2, 2], m[2, 3] = -2 / (f - n), -(f + n) / (f - n); return m


# ---- colour and easing
def rgb(h): h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
def lin(h): return tuple(((c + .055) / 1.055) ** 2.4 if c > .04045 else c / 12.92 for c in (rgb(h) if isinstance(h, str) else h))
def mix(a, b, k): return a + (b - a) * k
def mixc(a, b, k): return '#' + ''.join(f'{round(255 * mix(x, y, k)):02x}' for x, y in zip(rgb(a), rgb(b)))
def ramp(t, a, b): return min(1., max(0., (t - a) / (b - a))) if b != a else float(t >= a)
def ease(t, a=0., b=1.): k = ramp(t, a, b); return k * k * k * (k * (6 * k - 15) + 10)
def out(t, a=0., b=1.): return 1 - (1 - ramp(t, a, b)) ** 3
def spring(t, a=0., dur=.9, over=.22):
    """0 to 1 with one or two soft bounces, as card does when it stands up."""
    k = (t - a) / dur
    if k <= 0: return 0.
    return 1 - math.exp(-5.2 * k) * math.cos(9.5 * k) * (1 + 0 * over) if k < 2.4 else 1.


# ---- shaders
COMMON = '''
float hash(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
float vnoise(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x),f.y); }
'''
CARD_V = '''#version 430
in vec3 q; in vec4 m0; in vec4 m1; in vec4 m2; in vec4 uvr; in vec4 geo; in vec4 tint;
uniform mat4 VP; out vec2 uv; out vec3 wp; out vec3 nr; flat out float layer; flat out vec4 tn; out vec2 lp; flat out float shell; flat out float emi;
void main(){ vec2 l=(q.xy-vec2(0,0))*geo.xy; vec4 p=vec4(l,(q.z-.5)*geo.z,1); wp=vec3(dot(m0,p),dot(m1,p),dot(m2,p)); nr=normalize(vec3(m0.z,m1.z,m2.z));
 uv=mix(uvr.xy,uvr.zw,vec2(q.x,1.-q.y)); layer=floor(geo.w+.001); emi=fract(geo.w)*2.; tn=tint; lp=l+uvr.xy*97.; shell=q.z; gl_Position=VP*vec4(wp,1); }'''
CARD_S = '''#version 430
in vec2 uv; flat in float layer; uniform sampler2DArray atlas; void main(){ if(textureLod(atlas,vec3(uv,layer),1.).a<.5) discard; }'''
MESH_V = '''#version 430
in vec3 p; in vec3 n; in vec3 c; in vec2 t; uniform mat4 VP; uniform mat4 M; out vec3 wp; out vec3 nr; out vec3 col; out vec2 uv; out vec3 op;
void main(){ vec4 w=M*vec4(p,1); wp=w.xyz; nr=mat3(M)*n; col=c; uv=t; op=p; gl_Position=VP*w; }'''
LIT = COMMON + '''
uniform mat4 KVP; uniform mat4 DVP; uniform sampler2DShadow keymap; uniform sampler2DShadow domemap; uniform vec3 keydir; uniform vec3 domedir; uniform vec3 keycol; uniform vec3 domecol; uniform vec3 fill;
uniform vec3 eye; uniform float seed; uniform vec3 lampc; uniform float spot;
float sh(sampler2DShadow m, mat4 vp, vec3 p, vec3 n, vec3 l, float r){ vec4 q=vp*vec4(p+n*.045+l*.02,1); vec3 s=q.xyz*.5+.5; if(any(lessThan(s,vec3(0)))||any(greaterThan(s,vec3(1)))) return 1.;
 float a=6.283*hash(gl_FragCoord.xy+seed*17.); vec2 o=vec2(cos(a),sin(a))*r*sqrt(hash(gl_FragCoord.yx+seed*31.)); return texture(m,vec3(s.xy+o,s.z-.0006)); }
vec3 shade(vec3 alb, vec3 p, vec3 n, float thin, float gloss){
 float nk=dot(n,keydir), nd=dot(n,domedir); vec3 nn=n*sign(nk==0.?1.:nk);
 float k=max(nk,0.)+thin*max(-nk,0.); float vis=sh(keymap,KVP,p,nk>0.?n:-n,keydir,.0012);
 float pool=mix(1.,smoothstep(spot*1.9,spot*.5,length(p.xz-lampc.xz)),.8);
 float d=max(nd,0.)+thin*max(-nd,0.); float dv=sh(domemap,DVP,p,nd>0.?n:-n,domedir,.004);
 vec3 c=alb*(keycol*k*vis*pool+domecol*2.*d*dv+fill);
 if(gloss>0.){ vec3 v=normalize(eye-p), h=normalize(v+keydir); c+=keycol*vis*pool*gloss*pow(max(dot(n,h),0.),70.)*step(0.,nk); c+=domecol*gloss*.5*dv*pow(1.-max(dot(n,v),0.),4.); }
 return c; }
'''
CARD_F = '''#version 430
in vec2 uv; in vec3 wp; in vec3 nr; flat in float layer; flat in vec4 tn; in vec2 lp; flat in float shell; flat in float emi; uniform sampler2DArray atlas; out vec4 o;
''' + LIT + '''
void main(){ vec4 a=texture(atlas,vec3(uv,layer)); if(a.a<.5) discard; vec3 c=a.rgb/max(a.a,.001); c=pow(c,vec3(2.2))*tn.rgb;
 vec3 n=normalize(nr); vec3 v=normalize(eye-wp); bool back=dot(n,v)<0.; if(back) n=-n;
 if(shell<.99&&!back || shell>.01&&back) c=mix(c,vec3(.86,.82,.74),.55*tn.a);          // the cut edge shows the paper's core
 else if(back) c=mix(c,vec3(.80,.76,.68),.95*tn.a);
 float f=vnoise(lp*vec2(26.,30.))*.6+vnoise(lp*vec2(90.,75.))*.4; c*=1.+(f-.5)*.085; n=normalize(n+(vec3(vnoise(lp*31.),vnoise(lp*31.+9.),vnoise(lp*31.+19.))-.5)*.10);
 o=vec4(mix(shade(c,wp,n,.22,0.),c*2.2,emi),1); }'''
MESH_F = '''#version 430
in vec3 wp; in vec3 nr; in vec3 col; in vec2 uv; in vec3 op; uniform int mat; uniform vec3 tint; uniform sampler2DArray atlas; uniform vec4 uvr; uniform float ulayer; uniform vec4 uvr2; uniform float gloss; out vec4 o;
''' + LIT + '''
void main(){ vec3 n=normalize(nr); vec3 v=normalize(eye-wp); bool back=dot(n,v)<0.; if(back) n=-n; vec3 c=col*tint; float g=gloss, th=0.;
 if(mat==1){ vec4 r=(back&&uvr2.z>0.)?uvr2:uvr; vec2 q=uv; if(back&&uvr2.z>0.) q.x=1.-q.x; vec4 a=texture(atlas,vec3(mix(r.xy,r.zw,q),ulayer)); c=pow(a.rgb,vec3(2.2)); float f=vnoise(wp.xz*vec2(26.,30.))*.6+vnoise(wp.xz*80.)*.4; c*=1.+(f-.5)*.06; th=.12; }
 if(mat==2){ float w=vnoise(vec2(wp.x*.22+3.,wp.z*3.1))*.5+vnoise(vec2(wp.x*.5,wp.z*11.))*.3+vnoise(vec2(wp.x*2.,wp.z*42.))*.2; float pl=fract(wp.z/9.+.5); c*=.80+.42*w; c*=mix(.62,1.,smoothstep(0.,.012,min(pl,1.-pl))); g*=.6+.8*w; }
 if(mat==3){ float e=vnoise(vec2(op.x*2.+op.z*2.,op.y*46.)); c*=.80+.25*e; }        // the edges of a block of pages
 if(mat==4){ c*=.92+.16*vnoise(op.xy*9.+op.z*7.); }
 if(mat==5){ c*=mix(.80,1.05,smoothstep(.42,.6,vnoise(vec2(op.y*7.,atan(op.z,op.x)*1.2)))); }   // the rings of a carrot
 if(mat==6){ vec2 q=wp.xy*vec2(.085,.085); float cell=floor(q.x), fx=abs(fract(q.x)-.5); vec2 b=vec2(fx*7.,fract(q.y+.5*mod(cell,2.))*4.+cell*13.);     // the wall: paper printed with ink blots
  float blot=smoothstep(.60,.64,vnoise(b+3.)*.7+vnoise(b*2.3)*.3+.10-fx*.55-abs(fract(q.y+.5*mod(cell,2.))-.5)*.62); c*=1.-.20*blot; float r=length((wp.xy-vec2(0,12))/vec2(75.,42.)); o=vec4(c*(keycol*.36+domecol*.5)*mix(1.12,.45,smoothstep(0.,1.,r)),1); return; }
 o=vec4(shade(c,wp,n,th,g),1); }'''
MESH_S = '#version 430\nvoid main(){}'
QUAD_V = '#version 430\nin vec2 q; out vec2 uv; void main(){ uv=q*.5+.5; gl_Position=vec4(q,0,1); }'
ADD_F = '#version 430\nin vec2 uv; uniform sampler2D src; uniform float w; out vec4 o; void main(){ o=vec4(min(texture(src,uv).rgb,vec3(6.)),1.)*w; }'
POST_F = '''#version 430
in vec2 uv; uniform sampler2D src; uniform sampler2D over; uniform float frame; uniform float dim; uniform float expo; uniform vec3 grade; uniform float shadeb; uniform vec2 px; out vec4 o;
''' + COMMON + '''
vec3 tone(vec3 x){ return (x*(1.18*x+.10))/(x*(1.10*x+.62)+.10); }
void main(){ vec2 st=vec2(uv.x,uv.y); vec3 c=texture(src,st).rgb*expo*grade; vec2 d=(uv-.5)*vec2(1.05,1.); c*=1.-.62*smoothstep(.12,.62,dot(d,d)*1.55);
 float l=dot(c,vec3(.2126,.7152,.0722)); c=tone(max(mix(vec3(l),c,1.04),0.)); c=pow(clamp(c,0.,1.),vec3(1./2.2)); float l2=dot(c,vec3(.3,.59,.11)); c=mix(vec3(l2),c,1.03); c*=1.-shadeb*.62*smoothstep(.20,.03,uv.y); c*=dim;
 c+=(hash(gl_FragCoord.xy+frame*7.13)+hash(gl_FragCoord.yx+frame*3.77)-1.)*.011; vec4 t=texture(over,vec2(uv.x,1.-uv.y)); o=vec4(mix(c,t.rgb/max(t.a,.001),t.a),1); }'''


def halton(i, b):
    f, r = 1., 0.
    while i: f /= b; r += f * (i % b); i //= b
    return r


class Mesh:
    """Triangles with position, normal, colour and uv; build once, draw anywhere."""
    def __init__(self, v, n, c, uv, idx):
        self.data = np.hstack([v, n, c, uv]).astype('f4'); self.idx = np.asarray(idx, 'i4').reshape(-1); self.vao = {}
    def bind(self, ctx, P):
        if not self.vao:
            self.vb, self.ib = ctx.buffer(self.data.tobytes()), ctx.buffer(self.idx.tobytes())
            self.vao = {'m': ctx.vertex_array(P['mesh'], [(self.vb, '3f 3f 3f 2f', 'p', 'n', 'c', 't')], self.ib), 's': ctx.vertex_array(P['meshs'], [(self.vb, '3f 32x', 'p')], self.ib)}
        return self.vao


class Stage:
    def __init__(self, passes=40, w=W, h=H):
        self.w, self.h, self.passes = w, h, passes; c = self.ctx = moderngl.create_standalone_context(require=430); c.enable(c.DEPTH_TEST)
        P = self.P = {k: c.program(vertex_shader=v, fragment_shader=f) for k, v, f in (('card', CARD_V, CARD_F), ('cards', CARD_V, CARD_S), ('mesh', MESH_V, MESH_F), ('meshs', MESH_V, MESH_S), ('add', QUAD_V, ADD_F), ('post', QUAD_V, POST_F))}
        self.atlas = c.texture_array((ATLAS, ATLAS, LAYERS), 4); self.atlas.filter = (c.LINEAR_MIPMAP_LINEAR, c.LINEAR); self.atlas.anisotropy = 8
        self.reset(); self.full = c.buffer(np.array([-1, -1, 3, -1, -1, 3], 'f4').tobytes()); self.q = {k: c.vertex_array(P[k], [(self.full, '2f', 'q')]) for k in ('add', 'post')}
        self.pic = c.texture((w, h), 4, dtype='f2'); self.fb = c.framebuffer([self.pic], c.depth_renderbuffer((w, h)))
        self.sum = c.texture((w, h), 4, dtype='f4'); self.fsum = c.framebuffer([self.sum]); self.fin = c.texture((w, h), 4); self.ffin = c.framebuffer([self.fin]); self.over = c.texture((w, h), 4)
        self.sm = []
        for n in (2048, 1024):
            t = c.depth_texture((n, n)); t.compare_func = '<='; t.filter = (c.LINEAR, c.LINEAR); self.sm.append((t, c.framebuffer(depth_attachment=t)))
        z = np.linspace(0, 1, SHELLS); v = [(x, y, k) for k in z for x, y in ((0, 0), (1, 0), (1, 1), (0, 0), (1, 1), (0, 1))]
        self.unit = c.buffer(np.array(v, 'f4').tobytes()); self.inst = c.buffer(reserve=96 * 4096)
        fm = [(self.unit, '3f', 'q'), (self.inst, '4f 4f 4f 4f 4f 4f/i', 'm0', 'm1', 'm2', 'uvr', 'geo', 'tint')]
        self.cv = c.vertex_array(P['card'], fm); self.cs = c.vertex_array(P['cards'], [fm[0], (self.inst, '4f 4f 4f 4f 4f 16x/i', 'm0', 'm1', 'm2', 'uvr', 'geo')])
        self.jit = [[halton(i + 1, b) for b in (2, 3, 5, 7, 11, 13, 17, 19)] for i in range(256)]
    def reset(self): self.slots, self.x, self.y, self.row, self.lay, self.dirty = {}, 0, 0, 0, 0, True

    # ---- textures
    def tex(self, key, w, h, draw, ppu=PPU):
        """A picture w x h world units, drawn once by draw(canvas) in units of 1/100 world unit, y down."""
        s = self.slots.get(key)
        if s: return s
        pw, ph = max(2, round(w * ppu)), max(2, round(h * ppu)); pad = 24
        if self.x + pw + pad > ATLAS: self.x, self.y, self.row = 0, self.y + self.row, 0
        if self.y + ph + pad > ATLAS: self.lay += 1; self.x = self.y = self.row = 0
        assert self.lay < LAYERS, f'atlas full at {key}'
        sf = skia.Surface.MakeRasterN32Premul(pw + pad, ph + pad); c = sf.getCanvas(); c.translate(pad / 2, pad / 2); c.scale(pw / w / 100, ph / h / 100); draw(c)
        a = sf.toarray(colorType=skia.kRGBA_8888_ColorType); al = a[..., 3:4].astype('f4') / 255; pm = a.copy(); pm[..., :3] = (a[..., :3] * al + .5).astype('u1')
        self.atlas.write(np.ascontiguousarray(pm).tobytes(), viewport=(self.x, self.y, self.lay, pw + pad, ph + pad, 1)); self.dirty = True
        x, y = self.x + pad / 2, self.y + pad / 2; s = self.slots[key] = dict(uv=(x / ATLAS, y / ATLAS, (x + pw) / ATLAS, (y + ph) / ATLAS), layer=self.lay, w=w, h=h)
        self.x += pw + pad; self.row = max(self.row, ph + pad); return s

    # ---- one frame
    def begin(self): self.cards, self.meshes = [], []
    def card(self, s, M, ax=.5, ay=0., tint=(1, 1, 1), thick=.05, glow=0., sx=1., core=1.):
        """A cut-out standing in the xy plane of M with its anchor (ax, ay from the bottom left) at the origin."""
        m = M @ T(-ax * s['w'] * sx, -ay * s['h']); self.cards.append((*m[0], *m[1], *m[2], *s['uv'], s['w'] * sx, s['h'], thick, s['layer'] + min(.499, glow / 2), *tint, core))
    def mesh(self, me, M, tint=(1, 1, 1), mat=0, gloss=0., tex=None, tex2=None, shadow=True): self.meshes.append((me, M.astype('f4'), tint, mat, gloss, tex, tex2, shadow))
    def render(self, cam, light, over=None, frame=0, dim=1., expo=1., grade=(1, 1, 1), shade=0., passes=None, raw=False):
        """cam: eye, target, fov, focus (distance or None for the target), lens (radius). light: dir, size, key, dome, fill, spot, centre."""
        c, P = self.ctx, self.P; n = passes or self.passes
        if self.dirty: self.atlas.build_mipmaps(max_level=5); self.dirty = False
        self.atlas.use(0); a = np.array(self.cards, 'f4').reshape(-1, 24); assert len(a) <= 4096; self.inst.write(a.tobytes()); nc = len(a)
        eye, tgt = np.array(cam['eye'], float), np.array(cam['target'], float); _, s, u, f = look(eye, tgt); foc = cam.get('focus') or np.linalg.norm(tgt - eye); lens = cam.get('lens', .1)
        L = np.array(light['dir'], float); L /= np.linalg.norm(L); a1 = np.cross(L, (0, 1, 0)); a1 /= np.linalg.norm(a1); a2 = np.cross(a1, L); ctr = np.array(light.get('centre', (0, 3, 0)), float); rad = light.get('radius', 27.)
        for k in ('card', 'mesh'):
            p = P[k]; p['keycol'], p['domecol'], p['fill'], p['lampc'], p['spot'], p['atlas'], p['keymap'], p['domemap'] = tuple(light['key']), tuple(light['dome']), tuple(light['fill']), tuple(ctr), light.get('spot', 60.), 0, 1, 2
        P['cards']['atlas'] = 0; self.fsum.use(); self.fsum.clear()
        for me, *_ in self.meshes: me.bind(c, P)
        col = lambda m: m.T.astype('f4').tobytes()
        for i in range(n):
            j = self.jit[i]; r, t = math.sqrt(j[0]), 6.2832 * j[1]; kd = L + light.get('size', .12) * r * (math.cos(t) * a1 + math.sin(t) * a2); kd /= np.linalg.norm(kd)
            ph, y = 6.2832 * j[2], math.sqrt((i + j[3]) / n * .96 + .04); dd = np.array([math.cos(ph) * math.sqrt(1 - y * y), y, math.sin(ph) * math.sqrt(1 - y * y)])
            VPs = []
            for (tx, fb), d in zip(self.sm, (kd, dd)):
                vp = ortho(rad, 1, 130) @ look(ctr + d * 70, ctr, (0, 0, -1) if abs(d[1]) > .95 else (0, 1, 0))[0]; VPs.append(vp); fb.use(); fb.clear(depth=1.)
                P['meshs']['VP'].write(col(vp)); P['cards']['VP'].write(col(vp))
                for me, M, *q in self.meshes:
                    if q[-1]: P['meshs']['M'].write(M.T.tobytes()); me.vao['s'].render()
                if nc: self.cs.render(instances=nc)
            r, t = math.sqrt(j[4]) * lens, 6.2832 * j[5]; e = eye + s * r * math.cos(t) + u * r * math.sin(t); V, *_ = look(e, eye + f * foc, u)
            pr = persp(cam.get('fov', 30), self.w / self.h, 1., 400.); pr[0, 2] = (j[6] - .5) * 2.2 / self.w; pr[1, 2] = (j[7] - .5) * 2.2 / self.h; vp = pr @ V
            self.fb.use(); self.fb.clear(*light.get('bg', (.02, .02, .025)), 1., depth=1.); self.sm[0][0].use(1); self.sm[1][0].use(2)
            for k in ('card', 'mesh'):
                p = P[k]; p['VP'].write(col(vp)); p['KVP'].write(col(VPs[0])); p['DVP'].write(col(VPs[1])); p['keydir'], p['domedir'], p['eye'], p['seed'] = tuple(kd), tuple(dd), tuple(e), float(i)
            p = P['mesh']
            for me, M, tint, mat, gloss, tx, tx2, _ in self.meshes:
                p['M'].write(M.T.tobytes()); p['tint'], p['mat'], p['gloss'] = tuple(tint), mat, gloss
                if tx: p['uvr'], p['ulayer'], p['uvr2'] = tx['uv'], float(tx['layer']), tx2['uv'] if tx2 else (0, 0, 0, 0)
                me.vao['m'].render()
            if nc: self.cv.render(instances=nc)
            self.fsum.use(); c.disable(c.DEPTH_TEST); c.enable(c.BLEND); c.blend_func = c.ONE, c.ONE; self.pic.use(3); P['add']['src'], P['add']['w'] = 3, 1 / n; self.q['add'].render(); c.disable(c.BLEND); c.enable(c.DEPTH_TEST)
        p = P['post']; self.ffin.use(); self.sum.use(3); self.over.write(over if over is not None else bytes(self.w * self.h * 4)); self.over.use(4); p['src'], p['over'], p['frame'], p['dim'], p['expo'], p['grade'], p['shadeb'] = 3, 4, float(frame % 997), dim, expo, tuple(grade), shade
        c.disable(c.DEPTH_TEST); self.q['post'].render(); c.enable(c.DEPTH_TEST)
        return self.ffin.read(components=3, alignment=1) if raw else np.frombuffer(self.ffin.read(components=3, alignment=1), 'u1').reshape(self.h, self.w, 3)[::-1]
