"""The engraver: a small renderer that draws solid objects the way a banknote does, with nothing but lines.

Objects are distance fields. Every surface carries sets of parallel lines that belong to the object, so they bend with
its form and move when it moves. Where the light falls the lines are thin or missing; in shadow they swell, and a second
and a third set cross them. The spacing on screen stays the same at every distance: lines split in two as you come near.
"""
import json, math, pathlib, re
from functools import lru_cache
import numpy as np, skia
HERE = pathlib.Path(__file__).parent; W, H, FPS = 1920, 1080, 30
NX, NY, NW, NH = 96, 66, 1728, 816                       # the picture on the note
SS = 2                                                   # samples across a pixel


def clamp(x, a=0., b=1.): return a if x < a else b if x > b else x
def lerp(a, b, k): return a + (b - a) * k
def ramp(t, a, b): return clamp((t - a) / (b - a)) if b > a else float(t >= a)
def ease(t, a=0., b=1.): k = ramp(t, a, b); return k * k * (3 - 2 * k)
def out(t, a=0., b=1.): return 1 - (1 - ramp(t, a, b)) ** 3
def bump(t, a, b, f=.25): return ease(t, a, a + f) * (1 - ease(t, b - f, b))
def mix(a, b, k): return tuple(lerp(x, y, k) for x, y in zip(a, b))
def rnd(*k): return float(np.random.default_rng([int(abs(x) * 1000) + (x < 0) for x in k]).random())


# ---------- type ----------
FONT = dict(head='Playfair.ttf@800', num='Playfair.ttf@900', body='Playfair.ttf@600', sc='CinzelDecorative.ttf', cap='SourceSerif.ttf@600', it='SourceSerif-Italic.ttf@500', mono='CourierPrime.ttf', zh='NotoSerifSC.ttf@700')
@lru_cache(None)
def face(n):
    f, _, w = FONT[n].partition('@'); t = skia.Typeface.MakeFromFile(str(HERE / 'build/fonts' / f)); assert t, f
    if w: A = skia.FontArguments; p = A.VariationPosition(A.VariationPosition.Coordinates([A.VariationPosition.Coordinate(int.from_bytes(b'wght', 'big'), float(w))])); a = A(); a.setVariationDesignPosition(p); t = t.makeClone(a)
    return t
@lru_cache(4000)
def font(n, s): f = skia.Font(face(n), s); f.setSubpixel(True); f.setEdging(skia.Font.Edging.kAntiAlias); f.setHinting(skia.FontHinting.kNone); return f
def tw(s, size, f='head', sp=0.): return font(f, size).measureText(s) + sp * max(len(s) - 1, 0)


# ---------- the light, the march and the lines ----------
COMMON = r'''
#version 330
out vec4 o_; uniform vec2 R; uniform vec3 eye, ex, ey, ez; uniform float foc, T, S, ink_; uniform float a[32]; uniform vec4 P[40]; uniform mat3 M[40]; uniform sampler2DArray hm; uniform sampler2D pre; uniform vec3 sun; uniform float coarse;
#define FAR 60.
float hash(vec2 p){ p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); }
float noise(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x),f.y); }
float fbm(vec2 p){ float s=0.,k=.5; for(int i=0;i<4;i++){ s+=k*noise(p); p=p*2.03+7.1; k*=.5; } return s; }
float sph(vec3 p,float r){ return length(p)-r; }
float ell(vec3 p,vec3 r){ float k=length(p/r),k1=length(p/(r*r)); return k*(k-1.)/max(k1,1e-4); }
float box(vec3 p,vec3 b,float r){ vec3 q=abs(p)-b+r; return length(max(q,0.))+min(max(q.x,max(q.y,q.z)),0.)-r; }
float cyl(vec3 p,float r,float h,float e){ vec2 d=vec2(length(p.xy)-r,abs(p.z)-h)+e; return min(max(d.x,d.y),0.)+length(max(d,0.))-e; }
float vcyl(vec3 p,float r,float h,float e){ return cyl(p.xzy,r,h,e); }
float cap(vec3 p,vec3 a_,vec3 b,float r){ vec3 q=p-a_,d=b-a_; return length(q-d*clamp(dot(q,d)/dot(d,d),0.,1.))-r; }
float cone(vec3 p,vec3 a_,vec3 b,float r0,float r1){ vec3 q=p-a_,d=b-a_; float h=clamp(dot(q,d)/dot(d,d),0.,1.); return (length(q-d*h)-mix(r0,r1,h))*.85; }
float smin(float x,float y,float k){ float h=max(k-abs(x-y),0.)/k; return min(x,y)-h*h*k*.25; }
float smax(float x,float y,float k){ return -smin(-x,-y,k); }
vec2 rot(vec2 p,float t){ float c=cos(t),s=sin(t); return vec2(c*p.x-s*p.y,s*p.x+c*p.y); }
vec3 loc(int i,vec3 p){ return M[i]*(p-P[i].xyz); }
float rel(int k,vec2 u){ vec2 q=u*.5+.5; if(any(lessThan(q,vec2(0.)))||any(greaterThan(q,vec2(1.)))) return 0.; return texture(hm,vec3(q.x,1.-q.y,float(k))).r; }
// a stone disc with a hole, chipped by hand; its axis is z
float fei(vec3 p,float r,float w){ float an=atan(p.y,p.x); float r1=r*(1.+.018*sin(an*5.+r*9.)+.012*sin(an*11.+2.)); float th=w*(1.-.35*smoothstep(.2*r,r,length(p.xy))); float d=cyl(p,r1,th,.05*r); d=smax(d,-(length(p.xy)-.17*r),.06*r); vec2 k=p.xy/r; return (d-.007*r*(sin(k.x*13.+sin(k.y*9.)*1.7)+sin(k.y*17.+sin(k.x*11.+2.)*1.5)*.7))*.8; }
// people are chess pawns, everywhere and in every age
float pawn(vec3 p,float s){ p/=s; float d=vcyl(p-vec3(0,.06,0),.27,.06,.03); d=smin(d,cone(p,vec3(0,.1,0),vec3(0,.66,0),.2,.085),.08); d=smin(d,vcyl(p-vec3(0,.68,0),.15,.025,.02),.04); return min(d,sph(p-vec3(0,.86,0),.165))*s; }
struct Mat{ vec3 q; mat3 R; vec3 a1,a2; float u1,u2,tone,red; };
Mat mk(int i,vec3 p,vec3 a1,vec3 a2,float tone){ Mat m; m.R=i<0?mat3(1.):M[i]; m.q=i<0?p:loc(i,p); m.a1=normalize(a1); m.a2=normalize(a2); m.u1=dot(m.q,m.a1); m.u2=dot(m.q,m.a2); m.tone=tone; m.red=0.; return m; }
void rings(inout Mat m,vec3 c){ vec2 q=m.q.xy-c.xy; m.u1=length(q); m.a1=vec3(q/max(m.u1,1e-3),0.); }
'''
MARCH = r'''
vec3 nrm(vec3 p,float e){ vec2 k=vec2(1,-1); return normalize(k.xyy*map(p+k.xyy*e).x+k.yyx*map(p+k.yyx*e).x+k.yxy*map(p+k.yxy*e).x+k.xxx*map(p+k.xxx*e).x); }
float shade(vec3 p,vec3 l){ float r=1.,t=.03; for(int i=0;i<26;i++){ float h=map(p+l*t).x; r=min(r,9.*h/t); t+=clamp(h,.02,.6); if(r<.02||t>14.) break; } return clamp(r,0.,1.); }
float occ(vec3 p,vec3 n){ float s=0.,k=1.; for(int i=1;i<5;i++){ float h=.07*float(i*i)*.5+.02; s+=(h-map(p+n*h).x)*k; k*=.72; } return clamp(1.-1.5*s,0.,1.); }
// one set of lines: u is a number that grows along the surface, g its gradient; dark is the part of the paper to cover
float lines(float u,vec3 g,vec3 n,vec3 rd,float dist,float dark,float S_){
    float nv=dot(n,rd); nv=-max(-nv,.14); vec3 G=g-n*dot(g,rd)/nv; float du=max(length(G),.02)*dist/foc;
    float lk=log2(S_*du),k=floor(lk),fr=lk-k,p0=exp2(k),x=u/p0,id=floor(x+.5),sp=p0/du,w=dark*2.*sp/(2.-fr); if(mod(id,2.)>.5) w*=1.-fr;
    float d=abs(x-id)*sp; return smoothstep(w*.5+.7,w*.5-.7,d)*clamp(w/1.1,0.,1.); }
float flat_(float u,float dark,float S_){ float d=abs(fract(u/S_)-.5)*S_,w=dark*S_; return smoothstep(w*.5+.7,w*.5-.7,d)*clamp(w/1.1,0.,1.); }
void main(){
    vec2 f=gl_FragCoord.xy-.5*R; vec3 rd=normalize(ex*f.x+ey*f.y+ez*foc); float t=.02,near=1e3,tn=0.; vec2 h=vec2(1.); bool hit=false;
    if(coarse>0.){ float c=.75/foc; for(int i=0;i<70;i++){ h=map(eye+rd*t); if(h.x<c*t*1.3||t>FAR) break; t+=h.x-c*t; } o_=vec4(max(t*.985-.03,.02)); return; }
    t=texture(pre,gl_FragCoord.xy/R).r;
    for(int i=0;i<STEPS;i++){ h=map(eye+rd*t); float px=t/foc; if(h.x<px*.6){ hit=true; break; } if(h.x/px<near){ near=h.x/px; tn=t; } t+=h.x; if(t>FAR) break; }
    float A=0.,B=0.;
    if(hit){
        vec3 p=eye+rd*t,n=nrm(p,max(.0012*t,.0008)); Mat m=mat(int(h.y+.5),p,n); vec3 l=normalize(sun); float df=max(dot(n,l),0.),sh=df>0.?shade(p+n*.012,l):0.,ao=occ(p,n);
        float L=m.tone*(AMB*ao*(.65+.35*n.y)+(1.-AMB)*df*sh*1.12)+.10*pow(max(dot(reflect(rd,n),l),0.),14.)*sh; L=light(L,p,n,t); float dark=clamp(1.-L,0.,1.); dark+=.45*pow(1.-max(-dot(n,rd),0.),4.); float fg=fog(t,p); dark=mix(dark,FOGD,fg);
        vec3 nl=m.R*n,rl=m.R*rd; float c1=lines(m.u1,m.a1,nl,rl,t,clamp((dark-.05)*.86,0.,.80),S),c2=lines(m.u2,m.a2,nl,rl,t,clamp((dark-.46)*1.0,0.,.62),S*1.08),c3=lines(m.u1*.7+m.u2*.72,normalize(m.a1*.7+m.a2*.72),nl,rl,t,clamp((dark-.78)*1.9,0.,.7),S*.95);
        A=1.-(1.-c1)*(1.-c2)*(1.-c3); B=A*m.red; A*=1.-m.red;
    } else { vec2 b=back(f,rd); A=b.x; B=b.y; if(near<1.6&&tn<20.) A=max(A,(1.-smoothstep(.7,1.6,near))*(1.-fog(tn,eye+rd*tn))); }
    o_=vec4(A,B,hit?min(t/FAR,1.):1.,1.);
}
'''
DEFAULT = dict(STEPS='110', AMB='.38', FOGD='.0', light='float light(float L,vec3 p,vec3 n,float t){ return L; }', fog='float fog(float t,vec3 p){ return smoothstep(3.6,10.,length(p.xz)); }', back='vec2 back(vec2 f,vec3 rd){ return vec2(0.); }')
QUAD = '#version 330\nin vec2 v; void main(){ gl_Position=vec4(v,0,1); }'
_g = {}
def gpu():
    if not _g:
        import moderngl as mg; g = mg.create_standalone_context(); _g.update(mg=mg, g=g, vb=g.buffer(np.array([-1, -1, 3, -1, -1, 3], 'f4').tobytes()), prog={}, fb={})
        import relief; A = relief.atlas(); t = g.texture_array((A.shape[2], A.shape[1], A.shape[0]), 1, A.tobytes(), alignment=1); t.build_mipmaps(); t.repeat_x = t.repeat_y = False; t.anisotropy = 8.; _g['hm'] = t
    return _g
def program(name):
    G = gpu()
    if name not in G['prog']:
        import worlds; w = {**DEFAULT, **worlds.WORLDS[name]}; src = COMMON + f"#define STEPS {w['STEPS']}\n#define AMB {w['AMB']}\n#define FOGD {w['FOGD']}\n" + w['map'] + w['mat'] + w['fog'] + w['light'] + '\nfloat flat_(float u,float dark,float S_);\n' + w['back'] + MARCH
        p = G['g'].program(vertex_shader=QUAD, fragment_shader=src); G['prog'][name] = p, G['g'].vertex_array(p, [(G['vb'], '2f', 'v')])
    return G['prog'][name]
def euler(yaw=0., pitch=0., roll=0.):
    """The matrix that takes a point of the room to a point of the object."""
    c, s = math.cos, math.sin; Y = np.array([[c(yaw), 0, s(yaw)], [0, 1, 0], [-s(yaw), 0, c(yaw)]]); X = np.array([[1, 0, 0], [0, c(pitch), -s(pitch)], [0, s(pitch), c(pitch)]]); Z = np.array([[c(roll), -s(roll), 0], [s(roll), c(roll), 0], [0, 0, 1]]); return (Y @ X @ Z).T
def cut(name, cam, t=0., objs=(), a=(), sun=(.5, .8, .35), size=None, spacing=6.2):
    """Engrave one world. cam is (eye, target, field of view, roll). objs is a list of (x, y, z, size, yaw, pitch, roll); a is a list of numbers.
    Returns how much of each point is covered by the first and the second ink, and the distance, as (h, w, 3) bytes."""
    G = gpu(); g = G['g']; p, va = program(name); size = size or (NW, NH); w, h = size[0] * SS, size[1] * SS
    if (w, h) not in G['fb']: tx = g.texture((w // 8, h // 8), 1, dtype='f4'); tx.filter = G['mg'].NEAREST, G['mg'].NEAREST; G['fb'][w, h] = g.framebuffer([g.texture((w, h), 4)]), g.framebuffer([tx]), tx
    fb, lo, pre = G['fb'][w, h]; eye, at, fov, roll = (*cam, 0.)[:4]; eye, at = np.array(eye, float), np.array(at, float); ez = at - eye; ez /= np.linalg.norm(ez); ex = np.cross(ez, (math.sin(roll), math.cos(roll), 0)); ex /= np.linalg.norm(ex); ey = np.cross(ex, ez); foc = h / 2 / math.tan(math.radians(fov) / 2)
    P, M = np.zeros((40, 4), 'f4'), np.tile(np.eye(3, dtype='f4'), (40, 1, 1))
    for i, o in enumerate(objs): o = (*o, *(0, 0, 0, 1., 0., 0., 0.)[len(o):]); P[i] = o[:4]; M[i] = euler(*o[4:]).T          # column by column
    A = np.zeros(32, 'f4'); A[:len(a)] = a
    for k, v in dict(R=(w, h), eye=tuple(eye), ex=tuple(ex), ey=tuple(ey), ez=tuple(ez), foc=foc, T=t, S=spacing * SS, sun=tuple(sun), hm=0, pre=1).items():
        if k in p: p[k].value = v
    for k, v in dict(a=A, P=P, M=M).items():
        if k in p: n = p[k].array_length; p[k].write(v[:n].tobytes())
    G['hm'].use(0); g.disable(G['mg'].BLEND); lo.use(); p['coarse'].value = 8.; p['R'].value = w // 8, h // 8; p['foc'].value = foc / 8; [setattr(p[k], 'value', tuple(v)) for k, v in (('ex', ex), ('ey', ey))]; va.render(vertices=3)
    fb.use(); pre.use(1); p['coarse'].value = 0.; p['R'].value = w, h; p['foc'].value = foc; va.render(vertices=3); cut.cam = eye, ex, ey, ez, foc / SS, size
    raw = np.frombuffer(fb.read(components=3, alignment=1), np.uint8).reshape(h, w, 3)
    import cv2; return cv2.resize(raw[::-1], (w // SS, h // SS), interpolation=cv2.INTER_AREA)
def spot(p):
    """Where a point of the last world is on the page."""
    eye, ex, ey, ez, foc, (w, h) = cut.cam; q = np.array(p, float) - eye; z = q @ ez; return NX + w / 2 + q @ ex / z * foc, NY + h / 2 - q @ ey / z * foc, z


# ---------- time ----------
@lru_cache(None)
def timeline(): return json.loads((HERE / 'build/timeline.json').read_text('utf8'))
class Shot:
    def __init__(s, d): s.id, s.start, s.end, s.lines = d['id'], d['start'], d['end'], d['lines']; s.dur = s.end - s.start; s.words = [(re.sub(r"[^\w']", '', w).lower(), a - s.start, b - s.start) for l in s.lines for w, a, b in l['words']]
    def cue(s, w, n=0):
        """When a word is spoken, counted from the start of the shot."""
        q = [a for x, a, _ in s.words if x == w.lower()]; assert len(q) > n, (s.id, w, n, [x[0] for x in s.words]); return q[n]
    def line(s, i): l = s.lines[i]; return l['start'] - s.start, l['end'] - s.start
    def cap(s, i, j): return s.lines[i]['caps'][j]['start'] - s.start
@lru_cache(None)
def shots(): return [Shot(d) for d in timeline()['shots']]
