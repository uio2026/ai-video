"""A little machinery round OpenGL: shaders from files, floating-point pictures, soft edges, and a lens at the end."""
from pathlib import Path
import moderngl, numpy as np
HERE = Path(__file__).resolve().parent
VS = '#version 430\nout vec2 uv; void main(){ uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2); gl_Position=vec4(uv*2.-1.,0,1); }'
BLUR = '#version 430\nin vec2 uv; out vec4 c; layout(binding=0) uniform sampler2D img; uniform vec2 d; uniform float cut; void main(){ c=vec4(0); float w=0.; for(int i=-12;i<=12;i++){ float k=exp(-float(i*i)/60.); vec3 x=min(textureLod(img,uv+d*float(i),cut>0.?2.:0.).rgb,vec3(14.)); if(cut>0.) x*=smoothstep(cut*.5,cut*1.6,max(x.r,max(x.g,x.b))); c.rgb+=x*k; w+=k; } c/=w; }'
COPY = '#version 430\nin vec2 uv; out vec4 c; layout(binding=0) uniform sampler2D img; uniform float k; void main(){ c=texture(img,uv)*k; }'
POST = """#version 430
// The lens: what is out of focus, the glow round lights, the tone, a little grain. Alpha is the distance.
in vec2 uv; layout(location=0) out vec4 col; layout(binding=0) uniform sampler2D img; layout(binding=1) uniform sampler2D glow1; layout(binding=2) uniform sampler2D glow2; uniform vec2 res; uniform float focus,aper,expo,fade,frame,vign,sat,bloom,grain,gamma,maxblur; uniform vec3 fadeC;
float h(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
vec3 tone(vec3 x){ x*=.92; return clamp((x*(2.35*x+.04))/(x*(2.20*x+.62)+.13),0.,1.); }
float coc(float z){ return min(aper*abs(1./focus-1./max(z,1e-3))*focus*res.y,maxblur*res.y/1080.); }
void main(){ vec4 c0=textureLod(img,uv,0.); vec3 c=c0.rgb; float rad=aper>0.?maxblur*res.y/1080.:0.;
 if(rad>.7){ vec3 s=c; float w=1.; float me=coc(c0.a); for(int i=0;i<56;i++){ float a=float(i)*2.39996,q=sqrt((float(i)+.5)/56.)*rad; vec2 o=vec2(cos(a),sin(a))*q/res; vec4 t=textureLod(img,uv+o,clamp(log2(max(me,1.)/4.),0.,3.)); float cr=coc(t.a); if(t.a>c0.a) cr=min(cr,me*1.6+.5); float ww=smoothstep(q-.8,q+.8,cr)/(1.+cr*cr*.05); s+=t.rgb*ww; w+=ww; } c=s/w; }
 vec3 g1=textureLod(glow1,uv,0.).rgb,g2=textureLod(glow2,uv,0.).rgb; c+=(g1*.10+g2*.085)*bloom; vec2 v=(uv-.5)*vec2(1.,.82); c*=1.-vign*dot(v,v)*1.5; c*=expo; c=tone(c); c=pow(c,vec3(1./gamma)); float l=dot(c,vec3(.3,.6,.1)); c=mix(vec3(l),c,sat); c=mix(fadeC,c,fade); c+=(h(gl_FragCoord.xy+mod(frame,64.)*vec2(3.7,9.1))-.5)*grain; col=vec4(c,1.); }"""
LENS = dict(focus=10., aper=0., expo=1., fade=1., vign=.6, sat=1., bloom=1., grain=.009, gamma=2.2, maxblur=18., fadeC=(0., 0., 0.))
class GPU:
    def __init__(s, w, h):
        s.w, s.h = w, h; s.g = moderngl.create_standalone_context(require=430); s.p, s.va = {}, {}; [s.program(n, x) for n, x in (('blur', BLUR), ('copy', COPY), ('post', POST))]
        s.hdr = s.target(w, h, 4, 'f2'); s.acc = s.target(w, h, 4, 'f4', True); s.b1 = [s.target(w // 4, h // 4) for _ in '12']; s.b2 = [s.target(w // 16, h // 16) for _ in '12']; s.out = s.target(w, h, 4, 'f1')
    def program(s, name, src=None):
        """A fragment shader from a string or a file next to this one; a line `#include x.glsl` is replaced by that file."""
        src = src or (HERE / f'{name}.glsl').read_text('utf8'); src = '\n'.join((HERE / l.split()[1]).read_text('utf8') if l.startswith('#include') else l for l in src.split('\n')); s.p[name] = s.g.program(vertex_shader=VS, fragment_shader=src); s.va[name] = s.g.vertex_array(s.p[name], [])
    def target(s, w, h, n=4, d='f2', mip=False): t = s.tex(w, h, n, d, mip); return t, s.g.framebuffer([t])
    def tex(s, w, h, n=4, d='f1', mip=False, data=None, wrap=False):
        t = s.g.texture((w, h), n, None if data is None else np.ascontiguousarray(data).tobytes(), dtype=d, alignment=1); t.filter = (moderngl.LINEAR_MIPMAP_LINEAR if mip else moderngl.LINEAR, moderngl.LINEAR); t.repeat_x = t.repeat_y = wrap
        if mip and data is not None: t.build_mipmaps()
        return t
    def run(s, name, fbo, tex=(), **u):
        if name not in s.p: s.program(name)
        p = s.p[name]; fbo.use(); [t.use(i) for i, t in enumerate(tex) if t is not None]
        for k, x in u.items():
            if k not in p: continue
            q = p[k]
            if hasattr(q, 'array_length') and q.array_length > 1: q.write(np.asarray(x, 'i4' if np.asarray(x).dtype.kind == 'i' else 'f4').tobytes())
            else: q.value = tuple(float(v) for v in np.ravel(x)) if hasattr(x, '__len__') else x
        s.va[name].render(vertices=3)
    def shoot(s, draw, n=2):
        """draw(fbo, jitter) paints the scene n times, each a fraction of a pixel apart; the pictures are averaged."""
        t, f = s.acc; f.use(); s.g.clear(0, 0, 0, 0)
        for i in range(n):
            draw(s.hdr[1], ((i + .5) / n - .5, ((i * 7 + 3) % n + .5) / n - .5)); s.g.enable(moderngl.BLEND); s.g.blend_func = moderngl.ONE, moderngl.ONE; s.run('copy', f, (s.hdr[0],), k=1. / n); s.g.disable(moderngl.BLEND)
        t.build_mipmaps()
    def develop(s, frame=0, **lens):
        """Glow, focus, tone and grain; returns the picture as RGB bytes, top row first."""
        a, b, c = s.acc[0], s.b1, s.b2; s.run('blur', b[1][1], (a,), d=(4. / s.w, 0), cut=.75); s.run('blur', b[0][1], (b[1][0],), d=(0, 4. / s.h), cut=0.); s.run('blur', c[1][1], (b[0][0],), d=(16. / s.w, 0), cut=0.); s.run('blur', c[0][1], (c[1][0],), d=(0, 16. / s.h), cut=0.)
        s.run('post', s.out[1], (a, b[0][0], c[0][0]), res=(s.w, s.h), frame=float(frame), **{**LENS, **lens}); return s.read(s.out[1])
    def read(s, fbo): return np.frombuffer(fbo.read(components=3, alignment=1), 'u1').reshape(fbo.height, fbo.width, 3)[::-1].copy()
def look(eye, to, fov=40., aspect=16 / 9, roll=0.):
    """Camera uniforms: position, right, up, forward, and the half sizes of the picture plane."""
    e, a = np.array(eye, 'f8'), np.array(to, 'f8'); F = a - e; F /= np.linalg.norm(F); R = np.cross(F, (0, 1, 0)) if abs(F[1]) < .9999 else np.array((1., 0, 0)); R /= np.linalg.norm(R); U = np.cross(R, F); c, s = np.cos(roll), np.sin(roll); k = np.tan(np.radians(fov) / 2); return dict(ro=e, R=R * c + U * s, U=U * c - R * s, F=F, fov=(k, k / aspect))
