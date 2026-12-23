"""Clockwork: a small renderer for brass, enamel and jewels under studio light.

Every picture is the average of many quick ones. Each of them moves the lamp, the lens and one ray of the sky a little, so soft shadows, contact shadows, depth of field and motion blur come out by themselves."""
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
C = {k: rgb(v) for k, v in dict(red='c8281e', blue='2358c4', gold='e6a21c', green='2f9a58', violet='8a3fb8', pearl='efe6d2', maple='d9a566', walnut='4a2a18', brass='d8a848', steel='b9bcc4', black='17130f', ivory='f3ead6', wig='e9e4da', skin='e8b48e', coat='3a4a7c', wine='6e1a24', felt='1c4038', paper='f1e6cb', grey='8d877e', dark='2a211b', rose='d9849a', wax='a01c1c', enamel='1d4f9c', cream='f4ead2', jewel='c01038', blued='24408c', copper='c87848', dough='e0a050', cheese='f2c14a', tomato='b82a18', sea='2a6ea8', leaf='4f8a4a').items()}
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
def _gear(n, spokes=5):
    """A wheel with n teeth, one unit in radius and as thick as it is told to be."""
    P, T = [], []
    def quad(a, b, c, d, nn): k = len(P); [P.append((*q, 0, 0, 0, *nn)) for q in (a, b, c, d)]; T.extend([(k, k + 1, k + 2), (k, k + 2, k + 3)])
    h = min(.16, 3.6 / n); O = []
    for i in range(n):
        for f, r in ((0., 1 - h), (.22, 1 - h), (.36, 1.), (.62, 1.), (.78, 1 - h)): a = 2 * math.pi * (i + f) / n; O.append((r * math.cos(a), r * math.sin(a), a))
    ri = .76 if n > 14 else .60; m = len(O)
    for i in range(m):
        (x0, z0, a0), (x1, z1, a1) = O[i], O[(i + 1) % m]; i0, i1 = (ri * math.cos(a0), ri * math.sin(a0)), (ri * math.cos(a1), ri * math.sin(a1)); quad((x0, 1, z0), (i0[0], 1, i0[1]), (i1[0], 1, i1[1]), (x1, 1, z1), (0, 1, 0)); quad((x0, -1, z0), (x1, -1, z1), (i1[0], -1, i1[1]), (i0[0], -1, i0[1]), (0, -1, 0)); d = np.array([z1 - z0, 0, -(x1 - x0)]); d = d / (np.linalg.norm(d) + 1e-9); d = d if d[0] * x0 + d[2] * z0 > -.2 else -d; quad((x0, -1, z0), (x0, 1, z0), (x1, 1, z1), (x1, -1, z1), d); quad((*i0[:1], -1, i0[1]), (i1[0], -1, i1[1]), (i1[0], 1, i1[1]), (i0[0], 1, i0[1]), (-math.cos(a0), 0, -math.sin(a0)))
    for k in range(spokes):
        a = 2 * math.pi * k / spokes; c, s = math.cos(a), math.sin(a); w = .075; f = lambda r, y, q: (r * c - q * s, y * .8, r * s + q * c)
        for y in (1, -1): quad(f(.1, y, -w), f(.1, y, w), f(ri + .02, y, w * .8), f(ri + .02, y, -w * .8), (0, y, 0))
        for q in (1, -1): quad(f(.1, -1, q * w), f(.1, 1, q * w), f(ri + .02, 1, q * w * .8), f(ri + .02, -1, q * w * .8), (-s * q, 0, c * q))
    b, t = _lathe([(0, -1.3), (.2, -1.3), (.2, -1.3), (.2, 1.3), (.2, 1.3), (0, 1.3)], 24); k = len(P); return np.concatenate([np.array(P, 'f4'), b]), np.concatenate([np.array(T, 'i4'), t + k])
def _tube(path, r, m=8):
    """A wire along a line of points."""
    p = np.array(path, 'f8'); n = len(p); d = np.gradient(p, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); u = np.cross(d, [0, 1, 0]); u /= np.linalg.norm(u, axis=1, keepdims=True) + 1e-9; w = np.cross(d, u); q = np.linspace(0, 2 * math.pi, m, endpoint=False); N = u[:, None] * np.cos(q)[None, :, None] + w[:, None] * np.sin(q)[None, :, None]; X = p[:, None] + N * r; T = [(i * m + j, (i + 1) * m + j, (i + 1) * m + (j + 1) % m) for i in range(n - 1) for j in range(m)] + [(i * m + j, (i + 1) * m + (j + 1) % m, i * m + (j + 1) % m) for i in range(n - 1) for j in range(m)]; return np.concatenate([X, 0 * X, N], 2).reshape(-1, 9).astype('f4'), np.array(T, 'i4')
_cir = lambda n=97: [(math.cos(a), 0, math.sin(a)) for a in np.linspace(0, 2 * math.pi, n)]
CYL = [(0, -1), (.94, -1), (.94, -1), (1, -.97), (1, -.97), (1, .97), (1, .97), (.94, 1), (.94, 1), (0, 1)]
KING = [(0, 0), (.40, 0), (.40, 0), *_smooth([(.40, .02), (.42, .10), (.36, .17), (.37, .22), (.30, .28), (.20, .46), (.155, .72), (.15, .98)]), *_smooth([(.27, 1.0), (.27, 1.05), (.17, 1.09), (.24, 1.28), (.27, 1.40)]), (.27, 1.40), (.16, 1.47), (.05, 1.50), (0, 1.50)]
PEG = [(0, 0), (.30, 0), (.30, 0), *_smooth([(.31, .02), (.32, .12), (.29, .40), (.22, .72), (.13, .88), (.10, .94)]), (0, .96)]
BISHOP = [(0, 0), (.36, 0), (.36, 0), *_smooth([(.37, .02), (.38, .09), (.32, .16), (.26, .24), (.16, .50), (.13, .84)]), *_smooth([(.23, .86), (.23, .90), (.14, .94), (.21, 1.08), (.17, 1.24), (.05, 1.34)]), (.05, 1.35), (.05, 1.42), (0, 1.44)]
BELL = [(0, 1), (.2, .98), (.42, .86), (.5, .5), (.62, .12), (.86, 0), (.80, 0), (.55, .14), (.42, .5), (.34, .8), (0, .9)]
MESH = dict(box=_box(), cyl=_lathe(CYL), king=_lathe(KING, 56), peg=_lathe(PEG, 48), bishop=_lathe(BISHOP, 48), cone=_lathe([(0, 0), (1, 0), (1, 0), (0, 1)]), bell=_lathe(BELL, 40), gear12=_gear(12, 3), gear24=_gear(24, 4), gear48=_gear(48, 5), gear80=_gear(80, 6), hoop=_tube(_cir(), .012), wire=_tube(_cir(), .0045, 6), spring=_tube([(math.cos(a) * (.10 + .90 * a / 44), 0, math.sin(a) * (.10 + .90 * a / 44)) for a in np.linspace(0, 44, 420)], .010, 6))
MAT = dict(wood=0, metal=1, glass=2, lacquer=3, cloth=4, print=5, glow=6, table=7)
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
FONTS = {'cap': ('Cinzel', 650), 'script': ('Script', None), 'zh': ('NotoSerifSC', 700), 'text': ('Vollkorn', 560)}; _f = {}
def font(f, z):
    k = f, round(z)
    if k not in _f: n, w = FONTS[f]; x = ImageFont.truetype(str(HERE / f'build/fonts/{n}.ttf'), k[1]); w and x.set_variation_by_axes([w]); _f[k] = x
    return _f[k]
# ---- tracks
SEMI, THICK, WIDE, BALL = .085, .030, .105, .105
class Track:
    """A row of bars for one voice. Position along the track is time, height is pitch."""
    def __init__(s, notes, q, color, lane=0., speed=1.15, base=60, y0=1., place=None, bar='maple', tint=.86, down=True, flip=0., semi=SEMI, foot=None):
        s.n = [(a * q, d * q, p) for a, d, p in notes]; s.speed, s.flip, s.r = speed, flip, BALL; s.color = color; s.y = lambda p: y0 + (p - base) * semi
        s.place = place or (lambda t, y: (V((flip - t if flip else t) * speed, y, lane), I3)); s.on = np.array([a for a, _, _ in s.n]); s.off = np.array([a + d for a, d, _ in s.n]); s.len = s.off[-1]; B, P, col = [], [], lerp(C[bar], C[color] if isinstance(color, str) else color, tint)
        for a, d, p in s.n:
            m = a + d / 2; y = s.y(p); pos, R = s.place(m, y); half = d * speed / 2 - .014; B.append(row(pos, (half, THICK, WIDE), col, R, .018, mat='lacquer', rough=.28))
            if foot is not None: P.append(row((pos[0], (pos[1] + foot(m)) / 2, pos[2]), (.012, (pos[1] - foot(m)) / 2, .012), 'brass', I3, 0., mat='metal', rough=.25))
            elif down: k = max(1, int(half / .35)); [P.append(row((q_[0], (q_[1] - THICK) / 2, q_[2]), (.0075, (q_[1] - THICK) / 2, .0075), 'brass', I3, 0., mat='metal', rough=.25)) for q_ in (s.place(m + (j - (k - 1) / 2) * d / k * .9, y)[0] for j in range(k))]
        s.bars, s.pins = np.array(B, 'f4'), np.array(P, 'f4')
    def block(s, S, t, lit=1., show=None, pins=True, dim=0.):
        """Bars shine while they sound. show hides the bars that lie further than that many seconds from now."""
        b = s.bars.copy(); u = t - s.on; g = np.where((u >= 0) & (t < s.off + .5), np.exp(-np.maximum(u, 0) * 2.2) * .9 + .25 * (t < s.off), 0) * lit; b[:, 21] = g
        if dim: b[:, 16:19] = lerp(b[:, 16:19], .18, dim)
        if show is not None: k = (s.on > t - show[0]) & (s.on < t + show[1]); b = b[k]
        S.block('box', b); pins and len(s.pins) and S.block('cyl', s.pins if show is None else s.pins[(s.pins[:, 0] > (t - show[0]) * s.speed) & (s.pins[:, 0] < (t + show[1]) * s.speed)])
    def at(s, t):
        """Where the marble is: it rolls along the bar and hops to the next one so as to land on time."""
        i = int(np.clip(np.searchsorted(s.on, t, side='right') - 1, 0, len(s.n) - 1)); a, d, p = s.n[i]; y = s.y(p)
        if t < s.on[0]: u = s.on[0] - t; return s.place(t, y + THICK + s.r + min(4.2 * u * u + 0 * u, 6.))[0]
        if i + 1 < len(s.n):
            b = s.n[i + 1]; h = min(.40, d * .82, b[0] - a); g = b[0] - h
            if t > g: u = (t - g) / h; y1 = s.y(b[2]); H_ = .16 * (h / .40) ** 2 + max(y1 - y, 0) * .35 + .02; y = lerp(y, y1, u) + 4 * H_ * u * (1 - u)
        elif t > a + d: y -= 4.5 * (t - a - d) ** 2
        return s.place(t, y + THICK + s.r)[0]
    def marble(s, S, t, color=None, r=None, **k):
        r = r or s.r
        p = s.at(t); S.ball(p, r, color or s.color, rz(-(t if not s.flip else -t) * s.speed / r * .5) @ rx(.5), **({'glow': .10} | k)); return p
VS = """#version 430
in vec3 a_p,a_s,a_n; in vec3 i_pos; in mat3 i_rot; in vec4 i_half; in vec3 i_col; in vec4 i_mat; in float i_x; uniform mat4 vp; uniform int lathe; out vec3 wp,nn,ln,col; out vec4 mt; out vec2 uv;
void main(){ vec3 l,n; if(lathe==1){ l=a_p*i_half.xyz; n=normalize(a_n/i_half.xyz); } else { l=a_p*i_half.w+a_s*(i_half.xyz-i_half.w); n=a_p; } vec3 w=i_pos+i_rot*l; wp=w; nn=i_rot*n; ln=n; col=i_col; mt=i_mat; uv=l.xy/i_half.xy*.5+.5; if(int(i_mat.x)!=5) uv=l.xz; gl_Position=vp*vec4(w,1.); }"""
FS = """#version 430
in vec3 wp,nn,ln,col; in vec4 mt; in vec2 uv; out vec4 o; uniform sampler2DShadow sm,dm; uniform sampler2DArray pg; uniform mat4 lvp,dvp; uniform vec3 L,Lc,D,Dc,eye,bg; uniform float fog,warm;
float h(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); } float n2(vec2 p){ vec2 a=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(a),h(a+vec2(1,0)),f.x),mix(h(a+vec2(0,1)),h(a+vec2(1,1)),f.x),f.y); }
float n3(vec3 p){ return mix(n2(p.xy+floor(p.z)*17.),n2(p.xy+floor(p.z)*17.+17.),smoothstep(0.,1.,fract(p.z))); }
float sh(sampler2DShadow s,mat4 m,vec3 p,float b){ vec4 q=m*vec4(p,1.); vec3 c=q.xyz*.5+.5; if(any(lessThan(c.xy,vec2(0)))||any(greaterThan(c.xy,vec2(1)))||c.z>1.) return 1.; return texture(s,vec3(c.xy,c.z-b)); }
vec3 env(vec3 d,float r){ float y=d.y; vec3 c=mix(vec3(.10,.075,.055),vec3(.20,.21,.24),smoothstep(-.4,.8,y)); float s=mix(.03,.55,r);
 vec2 a=vec2(dot(d,normalize(vec3(.55,.0,.6))),d.y-.62); c+=vec3(5.2,4.6,3.8)*smoothstep(.34+s,.34-s,abs(a.x-.25))*smoothstep(.17+s,.17-s,abs(a.y))*mix(1.,.30,r); vec2 b=vec2(dot(d,normalize(vec3(-.7,0,.5))),d.y-.35); c+=vec3(1.5,1.9,2.6)*smoothstep(.12+s,.12-s,abs(b.x-.55))*smoothstep(.45+s,.45-s,abs(b.y))*mix(1.,.35,r); return c; }
void main(){ vec3 n=normalize(nn),v=normalize(eye-wp),al=col; int m=int(mt.x+.5); float ro=mt.y,sp=.04,gl=mt.z; if(m==5&&gl<-.5){ if(ln.z<.5||length(uv-.5)>.4955||texture(pg,vec3(uv.x,1.-uv.y,mt.w)).a<.5) discard; gl=0.; } vec3 F0=vec3(.04); if(dot(n,v)<0.) n=-n;
 if(m==0){ float g=n2(vec2(ln.y*3.+uv.x*2.2,uv.y*26.+n2(uv*3.)*4.)); al*=.80+.34*g; } else if(m==1){ F0=al; al*=.08; } else if(m==3){ float g=n2(vec2(uv.x*3.,uv.y*60.)); al*=.90+.16*g; F0=vec3(.05); }
 else if(m==5){ vec4 t=texture(pg,vec3(uv.x,1.-uv.y,mt.w)); vec3 tc=pow(t.rgb,vec3(2.2)); if(ln.z>.5) al=mix(al,tc,t.a); ro=.8; } else if(m==4){ al*=.85+.25*h(floor(wp.xy*190.)+floor(wp.z*190.)); ro=.95; }
 else if(m==7){ vec2 p=wp.xz; float pl=floor(p.y/.62); float g=n2(vec2(p.x*.7+pl*7.,p.y*15.+n2(p*vec2(.6,2.))*5.)); al*=.62+.55*g+.12*h(vec2(pl,3.)); al*=mix(.55,1.,smoothstep(.0,.03,abs(fract(p.y/.62)-.5)*-1.+.5)); F0=vec3(.020); ro=.30+.15*g; }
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
        s.w, s.h, s.sub = w, h, sub; s.g = g = moderngl.create_standalone_context(require=430); P = lambda v, f: g.program(vertex_shader=v, fragment_shader=f); s.main = P(VS, FS); s.dep = P(VS, '#version 430\nin vec3 wp,nn,ln,col; in vec4 mt; in vec2 uv; void main(){ if(mt.x>4.5&&mt.x<5.5&&mt.z<-.5) discard; }'); s.copy, s.blur, s.post = P(QV, COPY), P(QV, BLUR), P(QV, POST); s.q = {p: g.vertex_array(p, []) for p in (s.copy, s.blur, s.post)}
        s.mesh = {k: (g.buffer(v.tobytes()), g.buffer(i.tobytes()), len(i) * 3) for k, (v, i) in MESH.items()}; s.ib = {k: g.buffer(reserve=4096 * 96, dynamic=True) for k in MESH}; s.va = {}
        F3 = '3f 9f 4f 3f 4f 1f/i'
        for k, (v, i, n) in s.mesh.items():
            for p in (s.main, s.dep):
                have = [a for a in ('a_p', 'a_s', 'a_n') if a in p]; fmt = ' '.join('3f' if a in p else '12x' for a in ('a_p', 'a_s', 'a_n')); names = ['i_pos', 'i_rot', 'i_half', 'i_col', 'i_mat', 'i_x']; sizes = ['3f', '9f', '4f', '3f', '4f', '1f']; f2 = ' '.join(z if a in p else f'{4 * int(z[:-1])}x' for a, z in zip(names, sizes)) + '/i'; s.va[k, p] = g.vertex_array(p, [(v, fmt, *have), (s.ib[k], f2, *[a for a in names if a in p])], i)
        T = lambda w, h, d='f2': g.texture((w, h), 4, dtype=d); s.a, s.acc, s.b1, s.b2, s.out = T(w, h), T(w, h, 'f4'), T(w // 4, h // 4), T(w // 4, h // 4), T(w, h, 'f1'); s.fa = g.framebuffer([s.a], g.depth_renderbuffer((w, h))); s.F = {q: g.framebuffer([q]) for q in (s.acc, s.b1, s.b2, s.out)}
        for q in (s.acc, s.b1, s.b2): q.repeat_x = q.repeat_y = False
        s.sm, s.dm = g.depth_texture((2560, 2560)), g.depth_texture((1536, 1536))
        for q in (s.sm, s.dm): q.compare_func = '<='; q.repeat_x = q.repeat_y = False
        s.fs, s.fd = g.framebuffer(depth_attachment=s.sm), g.framebuffer(depth_attachment=s.dm); s.pg = None; s.pgk = None
    def pages(s, P):
        k = tuple(id(p) for p in P)
        if s.pgk == k and s.pg: return
        s.pg and s.pg.release(); s.pg = s.g.texture_array((1024, 1024, max(len(P), 1)), 4, np.stack(P).tobytes() if P else np.zeros((1024, 1024, 4), 'u1').tobytes()); s.pg.build_mipmaps(); s.pg.anisotropy = 8.; s.pgk = k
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
            if k != last: S, v = state((k / blur - .5) * .36 / FPS); s.fill(S.arrays()); s.pages(S.pages); last = k
            a, b, c = J[i]; eye, at = np.asarray(v['eye'], 'f8'), np.asarray(v['at'], 'f8'); f = np.asarray(v.get('focus', at), 'f8'); cen, rad = np.asarray(v.get('centre', at), 'f8'), float(v.get('radius', 3.2)); f0 = unit(at - eye); r_ = unit(np.cross(f0, V(0, 1, 0))); u_ = np.cross(r_, f0); ang, rr = 2.399963 * i, math.sqrt(a) * v.get('lens', .03); off = (r_ * math.cos(ang) + u_ * math.sin(ang)) * rr; e2 = eye + off; fd = (f - eye) @ f0; at2 = eye + f0 * fd
            M = persp(v.get('fov', 34), s.w / s.h); M[0, 2] += (b - .5) * 2 / s.w * -1; M[1, 2] += (c - .5) * 2 / s.h * -1; view = look(eye, at); sh = np.eye(4); vp = M @ _lens(view, off @ r_, off @ u_, fd)
            Ld = unit(np.asarray(v.get('sun', (.55, 1.05, .62)), 'f8') + (V(1, 0, -.6) * math.cos(ang * 1.7 + 1) + V(0, 1, 0) * math.sin(ang * 1.7 + 1)) * math.sqrt(c) * v.get('soft', .16)); lvp = ortho(rad, .1, rad * 8) @ look(cen + Ld * rad * 4, cen); z = b; q = math.sqrt(max(1 - z * z, 0)); an = 2 * math.pi * ((i * .61803) % 1.); Dd = unit(V(q * math.cos(an), z * .98 + .02, q * math.sin(an))); dvp = ortho(rad, .1, rad * 8) @ look(cen + Dd * rad * 4, cen)
            g.disable(moderngl.BLEND); g.enable(moderngl.DEPTH_TEST)
            for fb, m in ((s.fs, lvp), (s.fd, dvp)): fb.use(); fb.clear(depth=1.); s.set(s.dep, vp=m.T); s.things(s.dep)
            bg = np.asarray(v.get('bg', (.030, .042, .050)), 'f8'); s.fa.use(); g.clear(*bg, 1., depth=1.); s.sm.use(0); s.dm.use(1); s.pg.use(2); sky = lerp(V(.62, .52, .42), V(.95, 1.0, 1.12), Dd[1]) * v.get('amb', .42); s.set(s.main, vp=vp.T, sm=0, dm=1, pg=2, lvp=lvp.T, dvp=dvp.T, L=Ld, Lc=np.asarray(v.get('key', (3.1, 2.62, 2.0)), 'f8') * .82, D=Dd, Dc=sky, eye=eye, bg=bg, fog=v.get('fog', .035)); s.things(s.main)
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
