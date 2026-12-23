"""The kiln: a small renderer for glazed porcelain under studio light. The painting on it is a texture that is drawn anew twelve times a second.

Every picture is the average of many quick ones. Each of them moves the lamp, the lens and one ray of the sky a little, so soft shadows and depth of field come out by themselves."""
import json, math
from pathlib import Path
import cv2, moderngl, numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = Path(__file__).resolve().parent; W, H, FPS = 1920, 1080, 30; V = lambda *a: np.array(a, 'f8'); lerp = lambda a, b, u: a + (b - a) * u
def ss(a, b, x): u = min(max((x - a) / (b - a), 0.), 1.); return u * u * (3 - 2 * u)
def keys(t, *k):
    if t <= k[0][0]: return np.asarray(k[0][1], 'f8') * 1.
    for (a, x), (b, y) in zip(k, k[1:]):
        if t <= b: return lerp(np.asarray(x, 'f8'), np.asarray(y, 'f8'), ss(a, b, t))
    return np.asarray(k[-1][1], 'f8') * 1.
unit = lambda v: np.asarray(v, 'f8') / np.linalg.norm(v); rgb = lambda h: np.array([(int(h[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)])
C = {k: rgb(v) for k, v in dict(red='c8281e', blue='2358c4', gold='e6a21c', green='2f9a58', violet='8a3fb8', pearl='efe6d2', maple='d9a566', walnut='4a2a18', brass='d8a848', steel='b9bcc4', black='17130f', ivory='f3ead6', wig='e9e4da', skin='e8b48e', coat='3a4a7c', wine='6e1a24', felt='1c4038', paper='f1e6cb', grey='8d877e', dark='2a211b', rose='d9849a', wax='a01c1c').items()}
def ry(a): c, s = math.cos(a), math.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def rx(a): c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def rz(a): c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
I3 = np.eye(3)
# ---- shapes. A rounded box is a ball that has been pulled apart at the corners; everything else is turned on a lathe.
def _box(n=5):
    P, T = [], []
    for ax in range(3):
        for sg in (-1, 1):
            g = np.linspace(-1, 1, 2 * n + 2); g[n] = -1e-4; g[n + 1] = 1e-4; b = len(P)
            for i, u in enumerate(g):
                for v in g: q = np.zeros(3); q[ax] = sg; q[(ax + 1) % 3] = math.tan(u * math.pi / 4); q[(ax + 2) % 3] = math.tan(v * math.pi / 4); P.append(q / np.linalg.norm(q))
            m = len(g)
            for i in range(m - 1):
                for j in range(m - 1): a, c = b + i * m + j, b + (i + 1) * m + j; T += [(a, c, c + 1), (a, c + 1, a + 1)] if sg > 0 else [(a, c + 1, c), (a, a + 1, c + 1)]
    P = np.array(P); return np.c_[P, np.sign(P), P].astype('f4'), np.array(T, 'i4')
def _lathe(prof, seg=40):
    """prof: (radius, height) from the bottom up; a point given twice is a sharp edge."""
    p = np.array(prof, 'f8'); n = len(p); N = np.zeros((n, 2))
    for i in range(n):
        d = [p[j + 1] - p[j] for j in (i - 1, i) if 0 <= j < n - 1 and np.linalg.norm(p[j + 1] - p[j]) > 1e-6]; e = sum(x / np.linalg.norm(x) for x in d) if d else V(0, 1); N[i] = V(e[1], -e[0]) / (np.linalg.norm(e) + 1e-9)
    P = []; T = []
    for k in range(seg + 1): a = 2 * math.pi * k / seg; c, s = math.cos(a), math.sin(a); P += [(r * c, y, r * s, 0, 0, 0, nx * c, ny, nx * s) for (r, y), (nx, ny) in zip(p, N)]
    for k in range(seg):
        for i in range(n - 1): a, b = k * n + i, (k + 1) * n + i; T += [(a, a + 1, b + 1), (a, b + 1, b)]
    return np.array(P, 'f4'), np.array(T, 'i4')
def _smooth(pts, k=6):
    from scipy.interpolate import PchipInterpolator
    p = np.array(pts, 'f8'); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; return PchipInterpolator(t, p)(np.linspace(0, t[-1], len(p) * k))
VASE_H, PANEL = 3.2, (.80, 2.40); CYL = [(0, -1), (.94, -1), (.94, -1), (1, -.97), (1, -.97), (1, .97), (1, .97), (.94, 1), (.94, 1), (0, 1)]
VASE = [(0, .04), (.90, .04), (.94, 0), (1.0, 0), (1.0, 0), *_smooth([(1.0, .02), (1.04, .14), (1.30, .50), (1.46, .85), (1.50, 1.30), (1.50, 1.75), (1.46, 2.20), (1.30, 2.55), (.98, 2.80), (.70, 2.92)], 8), *_smooth([(.68, 2.94), (.66, 3.02), (.68, 3.12), (.74, 3.17)]), (.74, 3.20), (.68, 3.20), (.62, 3.10), (.60, 2.9), (0, 2.6)]
PLATE = [(0, -.10), (.70, -.10), (.70, -.16), (.76, -.16), (.76, -.10), *_smooth([(.80, -.09), (1.12, -.02), (1.36, .10), (1.50, .14)]), (1.51, .16), (1.50, .175), *_smooth([(1.49, .175), (1.34, .135), (1.12, .03), (.95, -.02), (.6, -.03), (0, -.03)])]
CUP = [(0, .05), (.20, .05), (.22, 0), (.26, 0), (.26, 0), *_smooth([(.27, .02), (.27, .07), (.42, .17), (.56, .38), (.63, .62), (.66, .74)]), (.655, .755), (.64, .74), *_smooth([(.63, .72), (.60, .60), (.52, .38), (.38, .19), (0, .10)])]
POT = [(0, .03), (.30, .03), (.32, 0), (.38, 0), (.38, 0), *_smooth([(.39, .02), (.40, .06), (.62, .24), (.72, .48), (.66, .72), (.44, .88), (.30, .93)]), *_smooth([(.31, .94), (.28, .99), (.10, 1.05)]), *_smooth([(.05, 1.06), (.045, 1.10), (.09, 1.15), (.07, 1.21), (0, 1.235)])]
MESH = dict(box=_box(), cyl=_lathe(CYL), vase=_lathe(VASE, 160), plate=_lathe(PLATE, 128), cup=_lathe(CUP, 96), pot=_lathe(POT, 96))
MAT = dict(wood=0, metal=1, glass=2, lacquer=3, cloth=4, print=5, glow=6, table=7, vase=8, plate=9, cup=10, tea=11)
def row(pos, half, color, rot=I3, r=0., mat='wood', rough=.45, glow=0., tex=0.): return [*pos, *np.asarray(rot).T.reshape(-1), *half, r, *(C[color] if isinstance(color, str) else color), MAT[mat], rough, glow, tex, 0.]
class Set:
    def __init__(s): s.rows = {k: [] for k in MESH}; s.blocks = []; s.pages = []
    def add(s, mesh, *a, **k): s.rows[mesh].append(row(*a, **k)); return s
    def box(s, pos, half, color, rot=I3, r=.02, **k): return s.add('box', pos, half, color, rot, min(r, *half), **k)
    def ball(s, pos, r, color, rot=I3, mat='glass', rough=.05, **k): return s.add('box', pos, (r, r, r), color, rot, r, mat=mat, rough=rough, **k)
    def cyl(s, pos, r, h, color, rot=I3, **k): return s.add('cyl', pos, (r, h, r), color, rot, **k)
    def rod(s, a, b, r, color, **k):
        a, b = np.asarray(a, 'f8'), np.asarray(b, 'f8'); d = b - a; L = max(np.linalg.norm(d), 1e-6); d = d / L; u = np.cross(d, V(0, 0, 1) if abs(d[2]) < .9 else V(1, 0, 0)); u /= np.linalg.norm(u); return s.add('cyl', (a + b) / 2, (r, L / 2, r), color, np.stack([u, d, np.cross(u, d)], 1), **k)
    def page(s, img):
        for i, x in enumerate(s.pages):
            if x is img: return i
        s.pages.append(img); return len(s.pages) - 1
    def card(s, pos, w, h, img, rot=I3, d=.008, color='paper', **k): return s.add('box', pos, (w / 2, h / 2, d), color, rot, .004, mat='print', tex=float(s.page(img)), **k)
    def block(s, mesh, arr): s.blocks.append((mesh, arr))
    def arrays(s):
        o = {k: [np.array(v, 'f4')] if v else [] for k, v in s.rows.items()}
        for m, a in s.blocks: o[m].append(a.astype('f4'))
        return {k: np.concatenate(v) for k, v in o.items() if v}
_pg = {}
def print_(key, w, h, fn):
    """Draw a page once: fn(draw, w, h)."""
    if key not in _pg: im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); fn(ImageDraw.Draw(im), w, h); _pg[key] = np.asarray(im.resize((1024, 1024), Image.LANCZOS))
    return _pg[key]
FONTS = {'brush': ('Brush', None), 'en': ('Text', None), 'zh': ('NotoSerifSC', 700), 'text': ('Vollkorn', 560)}; _f = {}
def font(f, z):
    k = f, round(z)
    if k not in _f: n, w = FONTS[f]; x = ImageFont.truetype(str(HERE / f'build/fonts/{n}.ttf'), k[1]); w and x.set_variation_by_axes([w]); _f[k] = x
    return _f[k]
VS = """#version 430
in vec3 a_p,a_s,a_n; in vec3 i_pos; in mat3 i_rot; in vec4 i_half; in vec3 i_col; in vec4 i_mat; in float i_x; uniform mat4 vp; uniform int lathe; out vec3 wp,nn,ln,col; out vec4 mt; out vec2 uv; out vec3 lp;
void main(){ vec3 l,n; if(lathe==1){ l=a_p*i_half.xyz; n=normalize(a_n/i_half.xyz); } else { l=a_p*i_half.w+a_s*(i_half.xyz-i_half.w); n=a_p; } lp=l; vec3 w=i_pos+i_rot*l; wp=w; nn=i_rot*n; ln=n; col=i_col; mt=i_mat; uv=l.xy/i_half.xy*.5+.5; if(int(i_mat.x)!=5) uv=l.xz; gl_Position=vp*vec4(w,1.); }"""
FS = """#version 430
in vec3 wp,nn,ln,col; in vec4 mt; in vec2 uv; in vec3 lp; out vec4 o; uniform sampler2DArray ink; uniform vec3 slot; uniform sampler2DShadow sm,dm; uniform sampler2DArray pg; uniform mat4 lvp,dvp; uniform vec3 L,Lc,D,Dc,eye,bg; uniform float fog,warm;
float h(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); } float n2(vec2 p){ vec2 a=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(a),h(a+vec2(1,0)),f.x),mix(h(a+vec2(0,1)),h(a+vec2(1,1)),f.x),f.y); }
float n3(vec3 p){ return mix(n2(p.xy+floor(p.z)*17.),n2(p.xy+floor(p.z)*17.+17.),smoothstep(0.,1.,fract(p.z))); }
float sh(sampler2DShadow s,mat4 m,vec3 p,float b){ vec4 q=m*vec4(p,1.); vec3 c=q.xyz*.5+.5; if(any(lessThan(c.xy,vec2(0)))||any(greaterThan(c.xy,vec2(1)))||c.z>1.) return 1.; return texture(s,vec3(c.xy,c.z-b)); }
// cobalt under glaze: thin paint is pale, thick paint is nearly black, and it gathers at the edge of a stroke
float dens(vec3 q){ float d=texture(ink,q).r; float l=textureLod(ink,q,3.5).r; return clamp(d+.30*clamp(d-l,-.1,1.),0.,1.); }
vec3 cobalt(float d,vec3 p){ float m=n3(p*5.)*.6+n3(p*17.)*.4,sp=smoothstep(.66,.86,n3(p*46.)); d*=.78+.40*m; d=clamp(d+sp*.35*smoothstep(.3,.8,d),0.,1.15); vec3 g=vec3(.70,.765,.80)*(.97+.05*n3(p*2.)); vec3 c=mix(vec3(.20,.33,.66),vec3(.010,.028,.150),smoothstep(.22,1.,d)); return mix(g,c,smoothstep(.02,.34,d)); }
vec3 env(vec3 d,float r){ float y=d.y; vec3 c=mix(vec3(.10,.075,.055),vec3(.20,.21,.24),smoothstep(-.4,.8,y)); float s=mix(.03,.55,r);
 vec2 a=vec2(dot(d,normalize(vec3(.55,.0,.6))),d.y-.62); c+=vec3(5.2,4.6,3.8)*smoothstep(.34+s,.34-s,abs(a.x-.25))*smoothstep(.17+s,.17-s,abs(a.y))*mix(1.,.30,r); vec2 b=vec2(dot(d,normalize(vec3(-.7,0,.5))),d.y-.35); c+=vec3(1.5,1.9,2.6)*smoothstep(.12+s,.12-s,abs(b.x-.55))*smoothstep(.45+s,.45-s,abs(b.y))*mix(1.,.35,r); return c; }
void main(){ vec3 n=normalize(nn),v=normalize(eye-wp),al=col; int m=int(mt.x+.5); float ro=mt.y,sp=.04,gl=mt.z; vec3 F0=vec3(.04); if(dot(n,v)<0.) n=-n;
 if(m==0){ float g=n2(vec2(ln.y*3.+uv.x*2.2,uv.y*26.+n2(uv*3.)*4.)); al*=.80+.34*g; } else if(m==1){ F0=al; al*=.08; } else if(m==3){ float g=n2(vec2(uv.x*3.,uv.y*60.)); al*=.90+.16*g; F0=vec3(.05); }
 else if(m==5){ vec4 t=texture(pg,vec3(uv.x,1.-uv.y,mt.w)); vec3 tc=pow(t.rgb,vec3(2.2)); if(ln.z>.5) al=mix(al,tc,t.a); ro=.8; } else if(m==4){ al*=.85+.25*h(floor(wp.xy*190.)+floor(wp.z*190.)); ro=.95; }
 else if(m==8){ float a=atan(lp.x,lp.z)/6.2831853*3.+.5; float k=mod(floor(a),3.),tu=fract(a),v=lp.y/3.2; float d=dens(vec3(tu,1.-v,0.)); float L=k<.5?slot.x:k<1.5?slot.y:slot.z; vec2 q=vec2((tu-.5)/.8+.5,(lp.y-.8)/1.6); if(L>.5&&q.x>0.&&q.x<1.&&q.y>0.&&q.y<1.) d=max(d,dens(vec3(q.x,1.-q.y,L))); al=cobalt(d,lp); if(length(lp.xz)<.655&&lp.y>2.7) al=vec3(.70,.765,.80); F0=vec3(.05); ro=.10; }
 else if(m==9){ float d=lp.y>-.09*mt.w?dens(vec3(lp.x/3.04/mt.w+.5,lp.z/3.04/mt.w+.5,3.)):0.; al=cobalt(d,lp); F0=vec3(.05); ro=.10; }
 else if(m==10){ float a=atan(lp.x,lp.z)/6.2831853*mt.w+.5; float in_=dot(ln.xz,lp.xz); float d=in_>0.?dens(vec3(fract(a),1.-clamp(lp.y/(mt.w>2.5?1.3:.78),0.,1.),mt.w>2.5?5.:4.)):0.; al=cobalt(d,lp*1.7); F0=vec3(.05); ro=.09; }
 else if(m==11){ F0=vec3(.03); ro=.04; }
 else if(m==7){ vec2 p=wp.xz; float g=n2(p*70.)*.5+n2(p*vec2(9.,140.))*.5; al*=.86+.22*g+.10*n2(p*.8); F0=vec3(.012); ro=.75; }
 float nl=max(dot(n,L),0.),bs=.0016; float s=sh(sm,lvp,wp+n*.006,bs); float d=sh(dm,dvp,wp+n*.010,.003); vec3 c=vec3(0);
 vec3 hv=normalize(L+v); float a2=max(ro*ro,.02); a2*=a2; float nh=max(dot(n,hv),0.),dn=nh*nh*(a2-1.)+1.; float nv=max(dot(n,v),.02); vec3 fr=F0+(max(vec3(1.-ro),F0)-F0)*pow(1.-nv,5.); vec3 rf=reflect(-v,n);
 float amb=max(dot(n,D),0.)*d*2.;
 if(m==2){ float sw=n3(ln*2.3+vec3(3.)); float band=smoothstep(.42,.52,n3(ln*vec3(1.6,3.2,1.6)+7.))*smoothstep(.70,.58,n3(ln*vec3(1.6,3.2,1.6)+7.)); vec3 in_=mix(al*.55,al*1.5+.02,sw); in_=mix(in_,al*1.6+vec3(.10),band*.55); float back=pow(max(dot(-normalize(n*.75-v*.1),L),0.),2.); c=in_*(Lc*(nl*.30*s+back*.75*mix(.35,1.,s))+Dc*(amb*.75+.10)); fr=vec3(.04)+vec3(.96)*pow(1.-nv,4.); c+=env(rf,.02)*fr*1.2; c+=Lc*min(a2/(3.14*dn*dn),60.)*.05*s*nl; }
 else { c=al*(Lc*nl*s+Dc*amb); c+=env(rf,ro)*fr*(m==1?1.25:m==7?.30:.9)*mix(.35,1.,d); c+=Lc*fr*min(a2/(3.14*dn*dn),30.)*nl*s*.25; }
 if(m==6) c=al*(1.+gl); else c+=al*gl*2.6+gl*vec3(.30,.22,.12)*.5; float dist=length(eye-wp); c=mix(bg,c,exp(-pow(dist*fog,2.))); o=vec4(min(c,vec3(20.)),1.); }"""
QV = '#version 430\nout vec2 uv; void main(){ uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2); gl_Position=vec4(uv*2.-1.,0,1); }'
COPY = '#version 430\nin vec2 uv; out vec4 o; uniform sampler2D i; uniform float k; void main(){ o=vec4(texture(i,uv).rgb*k,1.); }'
BLUR = '#version 430\nin vec2 uv; out vec4 o; uniform sampler2D i; uniform vec2 d; void main(){ vec3 c=vec3(0); float w=0.; for(int k=-12;k<=12;k++){ float g=exp(-float(k*k)/50.); c+=min(texture(i,uv+d*float(k)).rgb,vec3(6.))*g; w+=g; } o=vec4(c/w,1.); }'
POST = """#version 430
in vec2 uv; out vec4 o; uniform sampler2D i,b; uniform float fade,expo,fr; float h(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
vec3 aces(vec3 x){ return clamp(x*(2.51*x+.03)/(x*(2.43*x+.59)+.14),0.,1.); }
void main(){ vec3 c=texture(i,uv).rgb; vec3 g=texture(b,uv).rgb; c+=max(g-.95,0.)*.22; vec2 q=uv-.5; c*=expo*(1.-.85*dot(q,q)); c=pow(aces(c),vec3(1./2.2)); c=mix(c,c*c*(3.-2.*c),.12); c*=fade; o=vec4(c+(h(gl_FragCoord.xy+mod(fr,50.)*3.7)-.5)*.007,1.); }"""
def look(eye, at): f = unit(at - eye); r = unit(np.cross(f, V(0, 1, 0) if abs(f[1]) < .999 else V(1, 0, 0))); u = np.cross(r, f); M = np.eye(4); M[0, :3], M[1, :3], M[2, :3] = r, u, -f; M[:3, 3] = -M[:3, :3] @ eye; return M
def persp(fov, asp, n=.05, f=160.): t = 1 / math.tan(math.radians(fov) / 2); return np.array([[t / asp, 0, 0, 0], [0, t, 0, 0], [0, 0, (f + n) / (n - f), 2 * f * n / (n - f)], [0, 0, -1, 0]])
def ortho(r, n, f): return np.array([[1 / r, 0, 0, 0], [0, 1 / r, 0, 0], [0, 0, 2 / (n - f), (f + n) / (n - f)], [0, 0, 0, 1]])
class Stage:
    def __init__(s, w=W, h=H, sub=14):
        s.w, s.h, s.sub = w, h, sub; s.g = g = moderngl.create_standalone_context(require=430); P = lambda v, f: g.program(vertex_shader=v, fragment_shader=f); s.main = P(VS, FS); s.dep = P(VS, '#version 430\nin vec3 wp,nn,ln,col; in vec4 mt; in vec2 uv; void main(){}'); s.copy, s.blur, s.post = P(QV, COPY), P(QV, BLUR), P(QV, POST); s.q = {p: g.vertex_array(p, []) for p in (s.copy, s.blur, s.post)}
        s.mesh = {k: (g.buffer(v.tobytes()), g.buffer(i.tobytes()), len(i) * 3) for k, (v, i) in MESH.items()}; s.ib = {k: g.buffer(reserve=600 * 96, dynamic=True) for k in MESH}; s.va = {}
        F3 = '3f 9f 4f 3f 4f 1f/i'
        for k, (v, i, n) in s.mesh.items():
            for p in (s.main, s.dep):
                have = [a for a in ('a_p', 'a_s', 'a_n') if a in p]; fmt = ' '.join('3f' if a in p else '12x' for a in ('a_p', 'a_s', 'a_n')); names = ['i_pos', 'i_rot', 'i_half', 'i_col', 'i_mat', 'i_x']; sizes = ['3f', '9f', '4f', '3f', '4f', '1f']; f2 = ' '.join(z if a in p else f'{4 * int(z[:-1])}x' for a, z in zip(names, sizes)) + '/i'; s.va[k, p] = g.vertex_array(p, [(v, fmt, *have), (s.ib[k], f2, *[a for a in names if a in p])], i)
        T = lambda w, h, d='f2': g.texture((w, h), 4, dtype=d); s.a, s.acc, s.b1, s.b2, s.out = T(w, h), T(w, h, 'f4'), T(w // 4, h // 4), T(w // 4, h // 4), T(w, h, 'f1'); s.fa = g.framebuffer([s.a], g.depth_renderbuffer((w, h))); s.F = {q: g.framebuffer([q]) for q in (s.acc, s.b1, s.b2, s.out)}
        for q in (s.acc, s.b1, s.b2): q.repeat_x = q.repeat_y = False
        s.sm, s.dm = g.depth_texture((2560, 2560)), g.depth_texture((1536, 1536))
        for q in (s.sm, s.dm): q.compare_func = '<='; q.repeat_x = q.repeat_y = False
        s.ink = g.texture_array((2048, 1536, 6), 1, dtype='f1'); s.ink.anisotropy = 8.; s.ink.repeat_y = False; s.has = {}; s.fs, s.fd = g.framebuffer(depth_attachment=s.sm), g.framebuffer(depth_attachment=s.dm); s.pg = None; s.pgk = None
    def pages(s, P):
        k = tuple(id(p) for p in P)
        if s.pgk == k and s.pg: return
        s.pg and s.pg.release(); s.pg = s.g.texture_array((1024, 1024, max(len(P), 1)), 4, np.stack(P).tobytes() if P else np.zeros((1024, 1024, 4), 'u1').tobytes()); s.pg.build_mipmaps(); s.pg.anisotropy = 8.; s.pgk = k
    def paint(s, layers):
        new = False
        for k, a in layers.items():
            if s.has.get(k) is not a: s.ink.write(np.ascontiguousarray(a).tobytes(), viewport=(0, 0, k, 2048, 1536, 1)); s.has[k] = a; new = True
        new and s.ink.build_mipmaps()
    def fill(s, A):
        s.count = {}
        for k, a in A.items():
            b = a.astype('f4').tobytes()
            if len(b) > s.ib[k].size: raise SystemExit(f'too many {k}: {len(a)}')
            s.ib[k].write(b); s.count[k] = len(a)
    def things(s, p):
        for k, n in s.count.items():
            if 'lathe' in p: p['lathe'].value = int(k != 'box')
            s.va[k, p].render(instances=n)
    def set(s, p, **d):
        for k, v in d.items():
            if k in p: v = np.asarray(v); p[k].write(v.astype('f4').tobytes()) if v.ndim else setattr(p[k], 'value', v.item())
    def draw(s, state, frame=0):
        """state(offset) -> (Set, view). view: eye, at, fov, focus (point), lens, near things: size and centre of the lit area."""
        g = s.g; n = s.sub; s.F[s.acc].use(); g.clear(0, 0, 0, 0); g.enable(moderngl.DEPTH_TEST); blur = 4; last = -1; R = np.random.default_rng(12); J = [(((i + .5) / n), ((i * 5 + 2) % n + .5) / n, ((i * 3 + 1) % n + .5) / n) for i in range(n)]
        for i in range(n):
            k = i * blur // n
            if k != last: S, v = state((k / blur - .5) * .36 / FPS); s.fill(S.arrays()); s.pages(S.pages); s.paint(v['ink']); last = k
            a, b, c = J[i]; eye, at = np.asarray(v['eye'], 'f8'), np.asarray(v['at'], 'f8'); f = np.asarray(v.get('focus', at), 'f8'); cen, rad = np.asarray(v.get('centre', at), 'f8'), float(v.get('radius', 3.2)); f0 = unit(at - eye); r_ = unit(np.cross(f0, V(0, 1, 0))); u_ = np.cross(r_, f0); ang, rr = 2.399963 * i, math.sqrt(a) * v.get('lens', .03); off = (r_ * math.cos(ang) + u_ * math.sin(ang)) * rr; e2 = eye + off; fd = (f - eye) @ f0; at2 = eye + f0 * fd
            M = persp(v.get('fov', 34), s.w / s.h); M[0, 2] += (b - .5) * 2 / s.w * -1; M[1, 2] += (c - .5) * 2 / s.h * -1; view = look(eye, at); sh = np.eye(4); vp = M @ _lens(view, off @ r_, off @ u_, fd)
            Ld = unit(np.asarray(v.get('sun', (.55, 1.05, .62)), 'f8') + (V(1, 0, -.6) * math.cos(ang * 1.7 + 1) + V(0, 1, 0) * math.sin(ang * 1.7 + 1)) * math.sqrt(c) * v.get('soft', .16)); lvp = ortho(rad, .1, rad * 8) @ look(cen + Ld * rad * 4, cen); z = b; q = math.sqrt(max(1 - z * z, 0)); an = 2 * math.pi * ((i * .61803) % 1.); Dd = unit(V(q * math.cos(an), z * .98 + .02, q * math.sin(an))); dvp = ortho(rad, .1, rad * 8) @ look(cen + Dd * rad * 4, cen)
            g.disable(moderngl.BLEND); g.enable(moderngl.DEPTH_TEST)
            for fb, m in ((s.fs, lvp), (s.fd, dvp)): fb.use(); fb.clear(depth=1.); s.set(s.dep, vp=m.T); s.things(s.dep)
            bg = np.asarray(v.get('bg', (.33, .135, .045)), 'f8'); s.fa.use(); g.clear(*bg, 1., depth=1.); s.sm.use(0); s.dm.use(1); s.pg.use(2); s.ink.use(3); sky = lerp(V(.62, .52, .42), V(.95, 1.0, 1.12), Dd[1]) * v.get('amb', .42); s.set(s.main, ink=3, slot=np.asarray(v.get('slot', (0, 0, 0)), 'f8'), vp=vp.T, sm=0, dm=1, pg=2, lvp=lvp.T, dvp=dvp.T, L=Ld, Lc=np.asarray(v.get('key', (3.1, 2.62, 2.0)), 'f8') * .82, D=Dd, Dc=sky, eye=eye, bg=bg, fog=v.get('fog', .035)); s.things(s.main)
            s.F[s.acc].use(); g.disable(moderngl.DEPTH_TEST); g.enable(moderngl.BLEND); g.blend_func = moderngl.ONE, moderngl.ONE; s.a.use(0); s.set(s.copy, i=0, k=1. / n); s.q[s.copy].render(vertices=3)
        g.disable(moderngl.BLEND)
        for x, y, d in ((s.acc, s.b1, (4 / s.w, 0)), (s.b1, s.b2, (0, 4 / s.h))): s.F[y].use(); x.use(0); s.set(s.blur, i=0, d=V(*d)); s.q[s.blur].render(vertices=3)
        s.F[s.out].use(); s.acc.use(0); s.b2.use(1); s.set(s.post, i=0, b=1, fade=float(v.get('fade', 1.)), expo=float(v.get('expo', 1.)), fr=float(frame)); s.q[s.post].render(vertices=3); return np.frombuffer(s.F[s.out].read(components=4), 'u1').reshape(s.h, s.w, 4)[::-1].copy()
def _lens(view, dx, dy, fd):
    """Look through another point of the lens; what lies at the focus distance stays where it is."""
    S = np.eye(4); S[0, 2], S[1, 2] = -dx / fd, -dy / fd; S[0, 3], S[1, 3] = -dx, -dy; return S @ view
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
            a = min((t - q['start']) / .1, (q['end'] - t) / .1, 1); k = q['en'], im.shape[0]
            if k not in _cap:
                if len(_cap) > 6: _cap.clear()
                h, w = im.shape[:2]; z = h / 1080; o = Image.new('RGBA', (w, h)); d = ImageDraw.Draw(o)
                for tx, f, size, y, c in ((q['en'], 'text', 41, 985, (255, 249, 236)), (q['zh'], 'zh', 34, 1035, (244, 208, 132))): L = font(f, size * z).getlength(tx); d.text((w / 2, y * z), tx, font=font(f, size * z * min(1, 1660 * z / L)), fill=(*c, 255), anchor='ms')
                o = np.asarray(o).astype('f4'); m = o[..., 3] / 255; sh = np.clip(cv2.GaussianBlur(m, (0, 0), 8 * z) * 2.2 + cv2.GaussianBlur(m, (0, 0), 26 * z) * 2.0, 0, .70); _cap[k] = m[..., None], o[..., :3], sh[..., None]
            m, c, sh = _cap[k]; y0 = int(im.shape[0] * .83); x = im[y0:, :, :3].astype('f4') * (1 - sh[y0:] * a); x += (c[y0:] - x) * m[y0:] * a; im[y0:, :, :3] = np.clip(x + .5, 0, 255)
    return im
