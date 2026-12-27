"""Ink on paper: brushstrokes as ribbons on the graphics card, then the water does its work.

Everything is painted on a sheet of 1920 x 1080 units, y down. A stroke has a density (how much ink), a dryness
(the hairs of the brush begin to show) and a wetness (the ink runs into the paper).
"""
import json, math
from pathlib import Path
import cv2, moderngl, numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = Path(__file__).resolve().parent; W, H, FPS = 1920, 1080, 30
lerp = lambda a, b, u: a + (b - a) * u
def ss(a, b, x): u = min(max((x - a) / (b - a), 0.), 1.); return u * u * (3 - 2 * u)
def keys(t, *k):
    if t <= k[0][0]: return np.asarray(k[0][1], 'f8') * 1.
    for (a, x), (b, y) in zip(k, k[1:]):
        if t <= b: return lerp(np.asarray(x, 'f8'), np.asarray(y, 'f8'), ss(a, b, t))
    return np.asarray(k[-1][1], 'f8') * 1.
def curve(P, n=40):
    """A smooth line through a few points."""
    P = np.asarray(P, 'f8')
    if len(P) == 2: return P[0] + (P[1] - P[0]) * np.linspace(0, 1, n)[:, None]
    Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); m = len(P) - 1; u = np.linspace(0, m - 1e-6, n); i = u.astype(int); f = (u - i)[:, None]; a, b, c, d = Q[i], Q[i + 1], Q[i + 2], Q[i + 3]
    return .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f ** 2 + (3 * b - a - 3 * c + d) * f ** 3)
class Sheet:
    """What has been painted so far, as ribbons of triangles."""
    def __init__(s, seed=0): s.v, s.n, s.seed, s.st, s.texts = [], 0, seed, [(np.eye(2), np.zeros(2), 1.)], []
    def at(s, pos=(0, 0), k=1., rot=0., flip=False): M, o, z = s.st[-1]; c, q = math.cos(rot) * k, math.sin(rot) * k; A = np.array([[c * (-1 if flip else 1), -q], [q * (-1 if flip else 1), c]]); s.st.append((M @ A, o + M @ np.asarray(pos, 'f8'), z * k)); return s
    def __enter__(s): return s
    def __exit__(s, *a): s.st.pop()
    def ribbon(s, A, B, dark, dry=0., wet=.3, kind=0, cover=0., hue=0., show=1., grow=0., hair=1.):
        """Between two edges. kind 0: a brushstroke; 1: a wash that fades from A to B; 2: a flat wash; show: how much of its length has been painted."""
        M, o, z = s.st[-1]; A, B = np.asarray(A, 'f8') @ M.T + o, np.asarray(B, 'f8') @ M.T + o; n = len(A); s.n += 1; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff((A + B) / 2, axis=0), axis=1))]; w = np.median(np.linalg.norm(A - B, axis=1)); u = L / max(L[-1], 1e-6); sd = (s.n * 7.31 + s.seed * .618) % 97
        if show <= 0: return
        d = np.broadcast_to(np.asarray(dark, 'f8'), n); y = np.broadcast_to(np.asarray(dry, 'f8'), n); f = np.empty((2 * n, 12), 'f4'); f[0::2, :2], f[1::2, :2] = A, B; f[:, 2] = np.repeat(u, 2); f[0::2, 3], f[1::2, 3] = 0, 1; f[:, 4] = np.repeat(d, 2); f[:, 5] = np.repeat(y, 2); f[:, 6] = wet; f[:, 7] = kind + min(cover, .99) * .5; f[:, 8] = hue; f[:, 9] = sd; f[:, 10] = show * 1.02; f[:, 11] = np.repeat(L / max(w, 6.), 2) * hair
        i = np.arange(n - 1) * 2; s.v.append(f[np.stack([i, i + 1, i + 2, i + 1, i + 3, i + 2], 1).ravel()])
    def stroke(s, P, w, dark=1., n=0, **k):
        """w: half width, one number or a few along the stroke (it swells and thins between them)."""
        P = curve(P, n or max(12, 10 * len(P))); g = np.gradient(P, axis=0); g /= np.linalg.norm(g, axis=1, keepdims=True) + 1e-9; N = np.c_[-g[:, 1], g[:, 0]]; u = np.linspace(0, 1, len(P)); ww = np.interp(u, np.linspace(0, 1, np.size(w)), np.atleast_1d(w))[:, None] if np.size(w) > 1 else (w * np.minimum(1, np.minimum(u / .08 + .35, (1 - u) / .10 + .25)))[:, None]
        dd = np.interp(u, np.linspace(0, 1, np.size(dark)), np.atleast_1d(dark)); k['dry'] = np.interp(u, np.linspace(0, 1, np.size(k.get('dry', 0.))), np.atleast_1d(k.get('dry', 0.))); s.ribbon(P - N * ww, P + N * ww, dd, **k)
    def dot(s, x, y, r, dark=1., ry=None, rot=0., **k):
        a = np.linspace(-math.pi / 2, math.pi / 2, 14); ry = r if ry is None else ry; c, q = math.cos(rot), math.sin(rot); R = np.array([[c, -q], [q, c]]); X = r * np.sin(a); Y = ry * np.cos(a); k.setdefault('kind', 2); s.ribbon(np.c_[X, -Y] @ R.T + (x, y), np.c_[X, Y] @ R.T + (x, y), dark, **k)
    def text(s, tx, x, y, size, font='MaShan', dark=1.2, show=1., vertical=True, gap=1.06, wet=.25, hue=0.): s.texts.append((tx, x, y, size, font, dark, show, vertical, gap, wet, hue))
FULL = '#version 430\nout vec2 uv; void main(){ uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2); gl_Position=vec4(uv*2.-1.,0,1); }'
BVS = '''#version 430
in vec2 p; in vec4 a; in vec4 b; in vec2 c; uniform vec3 view; out vec4 A; out vec4 B; out vec2 C; void main(){ A=a; B=b; C=c; vec2 q=(p-view.xy)*view.z; gl_Position=vec4(q.x/960.,-q.y/540.,0,1); }'''
NOI = 'float h(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); } float noi(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y); } float fbm(vec2 p){ return noi(p)*.5+noi(p*2.1+7.)*.27+noi(p*4.3+3.)*.15+noi(p*8.9+1.)*.08; }\n'
# a: u, v, dark, dry   b: wet, kind+cover, hue, seed   c: show, length measured in widths
BFS = '#version 430\nin vec4 A; in vec4 B; in vec2 C; out vec4 o; ' + NOI + '''
void main(){ float u=A.x,v=clamp(A.y,0.,1.),dry=A.w,wet=B.x,k=floor(B.y),cov=fract(B.y)*2.,sd=B.w; float e=min(v,1.-v)*2.; float x=C.y; float d,m;
 float tip=smoothstep(C.x,C.x-.02-.03*noi(vec2(v*9.,sd)),u); 
 if(k<.5){ float hairs=noi(vec2(v*34.+sd*3.,x*.35+sd))*.65+noi(vec2(v*90.+sd,x*.9))*.35; float edge=smoothstep(0.,.10+.30*wet,e-(.16*noi(vec2(x*1.9+sd,v>.5?3.:8.))));
  float dr=clamp(dry*(.55+.75*u)+.0,0.,1.); float w_=smoothstep(dr*1.05-.12,dr*1.05+.10,hairs); m=edge*mix(1.,w_,step(.001,dry)); d=m*(.80+.35*noi(vec2(x*.8+sd,v*3.)))*(1.+.35*(1.-e)*(1.-dry)); }
 else if(k<1.5){ float f=pow(clamp(1.-v,0.,1.),1.25); float n=fbm(vec2(x*1.6+sd,v*4.+sd)); m=smoothstep(0.,.02,v+.03*noi(vec2(x*5.,sd))); d=m*f*(.55+.9*n)+m*.55*smoothstep(.10,.0,v)*(.6+.6*noi(vec2(x*3.+sd,2.))); float ends=smoothstep(0.,.30,u+.05*(noi(vec2(v*6.,sd))-.5))*smoothstep(0.,.30,1.-u+.05*(noi(vec2(v*6.,sd+5.))-.5)); d*=ends; m*=f*ends; }
 else { float n=fbm(vec2(x*1.3+sd,v*2.3+sd*2.)); m=smoothstep(0.,.05+.12*wet,e*sqrt(clamp(min(u,1.-u)*14.,0.,1.)+.02)); d=m*(.62+.75*n); if(dry>0.) d*=smoothstep(dry-.25,dry+.25,noi(vec2(v*30.+sd,x*2.))+.25); }
 d*=A.z*tip; m*=tip; o=vec4(B.z>0.?0.:d,wet*max(d,.0)+wet*m*.02,B.z>0.?d*B.z:0.,cov*m); }'''
TFS = '#version 430\nin vec2 uv; out vec4 o; uniform sampler2D t; uniform vec4 rect; uniform vec3 view; uniform float dark,show,wet,vert,hue,sd; ' + NOI + 'void main(){ vec2 p=vec2(uv.x*1920.,(1.-uv.y)*1080.); p=(p-vec2(960.,540.))/view.z+view.xy; vec2 q=(p-rect.xy)/rect.zw; if(q.x<0.||q.y<0.||q.x>1.||q.y>1.) discard; float a=texture(t,q).r; float along=vert>.5?q.y:q.x; a*=smoothstep(show,show-.03,along+.02*noi(p*.05)); float d=a*(.78+.45*noi(p*vec2(.05,.012)+sd))*(1.-.55*smoothstep(.62,.80,noi(p*vec2(.22,.05)+sd))); o=vec4(hue>0.?0.:d*dark,wet*d*dark,d*dark*hue,0.); }'
BLUR = '#version 430\nin vec2 uv; out vec4 c; uniform sampler2D i; uniform vec2 d; void main(){ c=vec4(0); float w=0.; for(int k=-9;k<=9;k++){ float g=exp(-float(k*k)/28.); c+=texture(i,uv+d*float(k))*g; w+=g; } c/=w; }'
PAPER = '#version 430\nin vec2 uv; out vec4 c; uniform sampler2D D0,D1,D2; uniform float fr,fade,run,warm; uniform vec3 view; uniform vec3 pap; ' + NOI + '''
void main(){ vec2 s=vec2(uv.x*1920.,(1.-uv.y)*1080.); vec2 p=(s-vec2(960.,540.))/view.z*1.+view.xy; vec2 w=vec2(fbm(p*.035)-.5,fbm(p*.035+40.)-.5)*5.+vec2(noi(p*.32)-.5,noi(p*.32+9.)-.5)*2.2; vec2 q=uv+w*view.z*vec2(1.,-1.)/vec2(1920.,1080.);
 vec4 a=texture(D0,q),b=texture(D1,q),g=texture(D2,uv+w*3.5*vec2(1.,-1.)/vec2(1920.,1080.)); float wt=clamp(b.g/max(b.r+b.b,.03),0.,1.); wt=clamp(wt+run,0.,1.); mat2 r1=mat2(.94,.34,-.34,.94),r2=mat2(.5,-.866,.866,.5); float fib=fbm(r1*p*vec2(.030,.115))*.38+fbm(r2*p*vec2(.028,.10)+20.)*.30+fbm(p*.045+60.)*.32; float gr=noi(p*.9)*.55+noi(p*2.1)*.45;
 float feather=smoothstep(.30,.72,fib+gr*.25); float D=mix(a.r,mix(b.r*(.72+.62*feather),g.r*(.6+.9*feather),clamp(wt*1.35-.45,0.,1.)),wt); D+=clamp(a.r-b.r,0.,1.)*wt*.55+max(b.r-g.r,0.)*wt*.12; D*=mix(1.,.70+.60*gr,.55)*(.86+.28*fib);
 float R=mix(a.b,b.b*(.7+.6*feather),wt*.8); R*=(.8+.4*gr); vec3 P=pap*(1.-.055*(fib-.5)*2.-.030*(gr-.5)); float sp=smoothstep(.985,1.,noi(p*.11)*.6+noi(p*.55)*.4); P*=1.-.05*sp; vec2 v=uv-.5; P*=1.-.34*pow(length(v*vec2(1.05,1.15)),2.6); P*=mix(vec3(1.),vec3(1.02,.985,.93),smoothstep(.2,.75,length(v-vec2(-.25,.2))));
 vec3 col=P*exp(-D*vec3(2.55,2.42,2.22))*exp(-R*vec3(.10,1.45,3.3)); col=mix(col,vec3(.030,.031,.036)*(1.+gr*.4),smoothstep(1.4,3.2,D)*.6); col*=fade; col+=(h(s+mod(fr,64.)*7.3)-.5)*.003; c=vec4(col,1.); }'''
class Stage:
    def __init__(s, w=W, h=H, ss_=2):
        s.w, s.h = w, h; s.g = g = moderngl.create_standalone_context(require=430); P = lambda v, f: g.program(vertex_shader=v, fragment_shader=f); s.br = P(BVS, BFS); s.P = {k: P(FULL, f) for k, f in dict(text=TFS, blur=BLUR, paper=PAPER).items()}; s.va = {k: g.vertex_array(p, []) for k, p in s.P.items()}
        T = lambda k, d='f2', n=4: g.texture((w // k, h // k), n, dtype=d); s.ms = g.framebuffer([g.renderbuffer((w, h), 4, samples=8, dtype='f2')]); s.D = [T(1), T(2), T(4), T(4), T(8), T(8)]; s.F = [g.framebuffer([t]) for t in s.D]; s.o = T(1, 'f1'); s.fo = g.framebuffer([s.o]); s.big = 1 << 22; s.buf = g.buffer(reserve=s.big); s.vao = g.vertex_array(s.br, [(s.buf, '2f 4f 4f 2f', 'p', 'a', 'b', 'c')]); s.tx = {}
        for t in s.D: t.repeat_x = t.repeat_y = False
    def use(s, name, **k):
        p = s.P[name]
        for n, v in k.items():
            if n in p: p[n].value = tuple(float(x) for x in v) if np.ndim(v) else v
        s.va[name].render(vertices=3)
    def glyphs(s, tx, size, font, vertical, gap):
        k = tx, size, font, vertical
        if k not in s.tx:
            z = 2; ft = ImageFont.truetype(str(HERE / f'build/fonts/{font}.ttf'), int(size * z)); ad = int(size * gap * z); n = len(tx); im = Image.new('L', (int(size * z * 1.3), ad * n + int(size * .3 * z)) if vertical else (int(ft.getlength(tx) + size * z), int(size * z * 1.6))); d = ImageDraw.Draw(im)
            if vertical: [d.text((im.width / 2, ad * i + size * z * .6), c, font=ft, fill=255, anchor='mm') for i, c in enumerate(tx)]
            else: d.text((im.width / 2, im.height / 2), tx, font=ft, fill=255, anchor='mm')
            t = s.g.texture(im.size, 1, im.tobytes()); t.build_mipmaps(); s.tx[k] = t, im.width / z, im.height / z
        return s.tx[k]
    def draw(s, sh, view=(960, 540, 1.), fr=0, fade=1., run=0., pap=(.925, .895, .825)):
        g = s.g; s.ms.use(); g.clear(0, 0, 0, 0); g.enable(moderngl.BLEND); g.blend_func = moderngl.ONE, moderngl.ONE_MINUS_SRC_ALPHA
        if sh.v:
            f = np.concatenate(sh.v); f = np.c_[f[:, :6], f[:, 6:10], f[:, 10:12]].astype('f4'); assert f.nbytes <= s.big, f.nbytes; s.buf.write(f.tobytes()); s.br['view'].value = tuple(float(x) for x in view); s.vao.render(moderngl.TRIANGLES, vertices=len(f))
        for i, (tx, x, y, size, font, dark, show, vert, gap, wet, hue) in enumerate(sh.texts): t, w, h = s.glyphs(tx, size, font, vert, gap); t.use(0); s.use('text', t=0, rect=(x - w / 2, y if vert else y - h / 2, w, h), view=view, dark=dark, show=show * 1.05, wet=wet, vert=float(vert), hue=hue, sd=float(i))
        g.copy_framebuffer(s.F[0], s.ms); g.disable(moderngl.BLEND); src = s.D[0]
        s.F[1].use(); src.use(0); s.use('blur', i=0, d=(1.2 / s.w, 0)); s.F[2].use(); s.D[1].use(0); s.use('blur', i=0, d=(0, 1.8 / s.h)); s.F[3].use(); s.D[2].use(0); s.use('blur', i=0, d=(1.2 / s.w, 0)); s.F[4].use(); s.D[3].use(0); s.use('blur', i=0, d=(5 / s.w, 0)); s.F[5].use(); s.D[4].use(0); s.use('blur', i=0, d=(0, 5 / s.h))
        s.fo.use(); s.D[0].use(0); s.D[3].use(1); s.D[5].use(2); s.use('paper', D0=0, D1=1, D2=2, fr=float(fr), fade=float(fade), run=float(run), view=view, pap=pap); return np.frombuffer(s.fo.read(components=4), 'u1').reshape(s.h, s.w, 4)[::-1].copy()
