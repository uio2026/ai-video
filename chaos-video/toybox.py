"""The workshop: solids, characters made from luggage, a set, a camera and captions."""
import json, math
from pathlib import Path
import cv2, moderngl, numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = Path(__file__).resolve().parent; W, H, FPS = 1920, 1080, 30
V = lambda *a: np.array(a, 'f8'); lerp = lambda a, b, u: a + (b - a) * u
def ss(a, b, x): u = min(max((x - a) / (b - a), 0.), 1.); return u * u * (3 - 2 * u)
def keys(t, *k):
    if t <= k[0][0]: return np.asarray(k[0][1], 'f8') * 1.
    for (a, x), (b, y) in zip(k, k[1:]):
        if t <= b: return lerp(np.asarray(x, 'f8'), np.asarray(y, 'f8'), ss(a, b, t))
    return np.asarray(k[-1][1], 'f8') * 1.
def rgb(h): return np.array([(int(h[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)])
C = {k: rgb(v) for k, v in dict(red='b5382c', wine='6e1f24', green='2f6b52', pine='1f4a3c', brass='d9a441', gold='e8b84a', steel='b9bcc2', dark='2a2422', black='15120f', cream='efe3c8', white='f6f1e6', wood='8a5530', walnut='5a3420', table='7a4526', yellow='f2c230', blue='2d63b0', coral='e0563f', paper='f0e6cf', skin='f4ead8', grey='77736e', navy='22304f', tan='b78a58', leaf='6a9a4a', lampshade='f6d9a0', orange='e8862e', coffee='3a2010').items()}
FONTS = {'slab': ('Bitter.ttf', 650), 'mono': ('CourierPrime.ttf', None), 'zh': ('NotoSerifSC.ttf', 600), 'hand': ('Caveat.ttf', 650)}; _f = {}
def font(f, z):
    k = f, round(z)
    if k not in _f: n, w = FONTS[f]; x = ImageFont.truetype(str(HERE / 'build/fonts' / n), k[1]); w and x.set_variation_by_axes([w]); _f[k] = x
    return _f[k]
def ry(a): c, s = math.cos(a), math.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def rx(a): c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def rz(a): c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
MAT = dict(plain=0, wood=1, leather=2, cloth=3, wet=4, metal=5, print=6, gloss=7, sheet=8, paper=9, glow=10); KIND = dict(box=0, cone=1, ball=2, arch=3, rod=4, horn=5, tin=6, ring=7)
class Set:
    """Everything that stands on the stage for one frame. at() opens a place whose children move with it."""
    def __init__(s): s.p, s.st, s.pages = [], [(V(0, 0, 0), np.eye(3), 1.)], []
    def at(s, pos=(0, 0, 0), rot=None, k=1.): o, M, z = s.st[-1]; s.st.append((o + M @ np.array(pos, 'f8') * z, M @ (np.eye(3) if rot is None else rot), z * k)); return s
    def __enter__(s): return s
    def __exit__(s, *a): s.st.pop()
    def add(s, kind, pos, size, color, rot=None, r=.01, mat='plain', rough=.55, page=0.):
        o, M, z = s.st[-1]; c = C[color] if isinstance(color, str) else np.asarray(color); R = M @ (np.eye(3) if rot is None else rot); q = o + M @ np.array(pos, 'f8') * z; sx, sy, sz = np.array(size, 'f8') * z
        b = {'box': math.sqrt(sx * sx + sy * sy + sz * sz), 'cone': math.hypot(max(sx, sz), sy), 'ball': max(sx, sy, sz), 'arch': math.hypot(sx, max(sy, sx)) + sz, 'rod': sx + sy, 'horn': math.hypot(max(sx, sz) + r * z, sy), 'tin': math.hypot(sx, sy), 'ring': sx + sz}[kind] + 1e-3; s.p.append([*q, KIND[kind], *R[:, 0], sx, *R[:, 1], sy, *R[:, 2], sz, *c, rough, MAT[mat], page, r * z, b]); return s
    def rod(s, a, b, r, color, **k):
        a, b = np.array(a, 'f8'), np.array(b, 'f8'); d = b - a; L = np.linalg.norm(d); d = d / max(L, 1e-6); u = np.cross(d, V(0, 0, 1) if abs(d[2]) < .9 else V(1, 0, 0)); u /= np.linalg.norm(u); s.add('rod', (a + b) / 2, (r, L / 2, r), color, np.stack([u, d, np.cross(u, d)], 1), **k)
    def page(s, img):
        """A printed picture; returns its number in the stack of textures."""
        for i, x in enumerate(s.pages):
            if x is img: return i
        s.pages.append(img); return len(s.pages) - 1
    def card(s, pos, w, h, img, rot=None, color='paper', d=.012, **k): s.add('box', pos, (w, h, d), color, rot, r=.006, mat='print', page=s.page(img), rough=.8, **k)
    def buf(s): return np.array(s.p, 'f4')
_pg = {}
def print_(key, w, h, fn):
    """Draw a page once: fn(draw, w, h). It is stored square and stretched on its card."""
    if key not in _pg:
        if len(_pg) > 160: _pg.pop(next(iter(_pg)))
        im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); fn(ImageDraw.Draw(im), w, h); _pg[key] = np.asarray(im.resize((1024, 1024), Image.LANCZOS))
    return _pg[key]
# ---- the machine. The paper is 3.2 wide and 1.8 deep, and its picture is 3072 x 1728.
PW, PH, KP = 1.6, .9, 960.
def on(x, y): return V(x / KP - PW, 0, y / KP - PH)
def plotter(s, x, y, down=True, color='black', show=1.):
    """A beam that slides from side to side, and a pen that slides along the beam. x, y: the tip, in paper units."""
    p = on(x, y); px, z = p[0], p[2]
    if show < 1: px += 2.6 * (1 - show)
    s.add('box', (px + .055, .135, 0), (.034, .022, PH + .16), 'steel', r=.008, mat='metal', rough=.35); s.add('box', (px + .055, .162, 0), (.012, .006, PH + .14), 'dark', r=.002)
    for sd in (-1, 1): s.add('box', (px + .055, .075, sd * (PH + .15)), (.085, .075, .05), 'dark', r=.014, rough=.4)
    s.add('box', (px + .035, .150, z), (.070, .038, .062), 'cream', r=.014, rough=.4); h = 0. if down else .045; s.add('cone', (px, .165 + h, z), (.022, .115, .022), color, r=.006, mat='gloss', rough=.25); s.add('cone', (px, .033 + h, z), (.0045, .030, .018), 'steel', r=.002, mat='metal', rough=.3); s.add('ring', (px, .13, z), (.027, 0, .007), 'steel', mat='metal')
def desk(s):
    s.add('box', (0, -.02, 0), (PW, .02, PH), 'white', r=.003, mat='sheet', rough=.8); s.add('box', (0, -.10, 0), (6., .06, 4.), 'walnut', r=.01, mat='wood', rough=.45)
    for sd in (-1, 1): s.add('box', (0, .02, sd * (PH + .15)), (PW + .5, .035, .035), 'steel', r=.012, mat='metal', rough=.4)
def cup(s, x, y, level=.8, k=1., lift=0., steam=0., t=0.):
    p = on(x, y) + V(0, lift, 0)
    with s.at(p, None, k):
        s.add('tin', (0, .115, 0), (.105, .115, .21), 'cream', r=.010, mat='gloss', rough=.15); s.add('ring', (0, .175, 0), (.106, 0, .005), 'navy'); s.add('arch', (.125, .12, 0), (.045, .015, .013), 'cream', rz(-math.pi / 2), mat='gloss', rough=.15); level > .02 and s.add('cone', (0, .03 + .17 * level, 0), (.094, .004, .094), 'coffee', r=.001, mat='wet')
def umbrella(s, x, y, k=1., t=0.):
    with s.at(on(x, y), rz(.12), k): s.rod((0, 0, 0), (0, .55, 0), .010, 'dark'); s.add('cone', (0, .52, 0), (.36, .07, .02), 'red', r=.006, mat='cloth'); s.add('arch', (.03, -.0, 0), (.03, .0, .010), 'dark', rz(math.pi))
class Sheet:
    """What the pen has drawn. Units are those of the paper picture."""
    def __init__(s): s.a = base().copy(); s.ink = {}
    def line(s, P, c='black', w=5., a=1.):
        P = np.asarray(P, 'f8')
        if len(P) < 2: return s
        cv2.polylines(s.a, [np.round(P * 16).astype('i4')], False, (*[int(v) for v in PEN[c]], 255), max(int(round(w)), 1), cv2.LINE_AA, 4); return s
    def text(s, tx, x, y, size, c='black', f='mono', an='ls', show=1., rot=0):
        if show <= 0: return s
        ft = font(f, size); L = ft.getlength(tx); im = Image.new('L', (int(L) + size, int(size * 1.7))); d = ImageDraw.Draw(im); d.text((size / 2, size * 1.2), tx, font=ft, fill=255, anchor='ls'); m = np.asarray(im).copy(); m[:, int(size / 2 + L * show):] = 0; x0 = int(x - size / 2 - {'l': 0, 'm': L / 2, 'r': L}[an[0]]); y0 = int(y - size * 1.2); X, Y = max(x0, 0), max(y0, 0); X2, Y2 = min(x0 + m.shape[1], 3072), min(y0 + m.shape[0], 1728)
        if X2 > X and Y2 > Y: q = s.a[Y:Y2, X:X2]; z = (m[Y - y0:Y2 - y0, X - x0:X2 - x0] / 255.)[..., None]; q[..., :3] = (q[..., :3] * (1 - z) + np.array(PEN[c]) * z).astype('u1'); q[..., 3] = np.maximum(q[..., 3], (z[..., 0] * 255).astype('u1'))
        return s
    def ring(s, x, y, r=104, k=1., seed=1):      # where the cup has been
        g = np.random.default_rng(seed); Y, X = np.mgrid[max(int(y - r - 20), 0):min(int(y + r + 20), 1728), max(int(x - r - 20), 0):min(int(x + r + 20), 3072)]; d = np.hypot(X - x, Y - y); a = np.arctan2(Y - y, X - x); w = .55 + .25 * np.sin(a * 2 + g.random() * 6) + .2 * np.sin(a * 5 + g.random() * 6); m = np.clip(np.exp(-((d - r) / 4.5) ** 2) * w + .35 * np.exp(-((d - r + 9) / 10) ** 2) * w, 0, 1)[..., None] * k * .62; q = s.a[Y[0, 0]:Y[-1, 0] + 1, X[0, 0]:X[0, -1] + 1]; q[..., :3] = (q[..., :3] * (1 - m) + np.array((112, 68, 34)) * m).astype('u1'); return s
PEN = dict(black=(28, 30, 40), red=(196, 40, 34), blue=(28, 74, 168), green=(24, 120, 78), grey=(150, 154, 158), orange=(222, 118, 30))
_base = {}
def base():
    """Continuous paper: pale green bars, and holes down both sides."""
    if 'b' not in _base:
        a = np.zeros((1728, 3072, 4), 'u1'); a[..., :3] = (247, 246, 238)
        for y in range(0, 1728, 144): a[y:y + 72, 118:2954, :3] = (222, 236, 222)
        for x in (117, 2954): a[:, x:x + 2, :3] = (206, 214, 206)
        for y in range(48, 1728, 96): [cv2.circle(a, (x, y), 19, (54, 40, 30, 0), -1, cv2.LINE_AA) for x in (58, 3014)]
        _base['b'] = a
    return _base['b']
VS = '#version 430\nout vec2 uv; void main(){ uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2); gl_Position=vec4(uv*2.-1.,0,1); }'
COPY = '#version 430\nin vec2 uv; layout(location=0) out vec4 c; layout(location=1) out float d; uniform sampler2D i,j; uniform float k; void main(){ c=vec4(min(texture(i,uv).rgb,vec3(9.))*k,1.); d=texture(j,uv).r*k; }'
LENS = '''#version 430
in vec2 uv; out vec4 c; uniform sampler2D i,j; uniform float foc,ap; uniform vec2 res; float coc(float d){ return clamp(abs(1./foc-1./max(d,.1))*ap,0.,1.); }
void main(){ float d=texture(j,uv).r,r0=coc(d); vec3 s=texture(i,uv).rgb; float w=1.; for(int k=1;k<56;k++){ float a=float(k)*2.39996,r=sqrt(float(k)/56.)*15.; vec2 q=uv+vec2(cos(a),sin(a))*r/1080./vec2(res.x/res.y,1.); float e=texture(j,q).r,rr=coc(e)*15.; if(e>d) rr=min(rr,r0*15.); float m=smoothstep(r-1.2,r+1.2,rr); s+=min(texture(i,q).rgb,vec3(5.))*m; w+=m; } c=vec4(s/w,1.); }'''
BLUR = '#version 430\nin vec2 uv; out vec4 c; uniform sampler2D i; uniform vec2 d; void main(){ c=vec4(0); float w=0.; for(int k=-14;k<=14;k++){ float g=exp(-float(k*k)/70.); c+=max(texture(i,uv+d*float(k))-.7,0.)*g; w+=g; } c/=w; }'
POST = '''#version 430
in vec2 uv; out vec4 c; uniform sampler2D i,b; uniform float fr,fade; float h(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
void main(){ vec3 x=texture(i,uv).rgb+texture(b,uv).rgb*.35; vec2 q=uv-.5; x*=1.12*(1.-1.05*dot(q,q)); x=clamp(x*(2.51*x+.03)/(x*(2.43*x+.59)+.14),0.,1.); x=pow(x,vec3(1./2.2)); x=mix(x,x*x*(3.-2.*x),.22)*fade; x+=(h(gl_FragCoord.xy+mod(fr,64.)*7.3)-.5)*.006; c=vec4(x,1.); }'''
class Stage:
    def __init__(s, w=W, h=H, sub=4):
        s.w, s.h, s.sub = w, h, sub; s.g = g = moderngl.create_standalone_context(require=430); P = lambda f: g.program(vertex_shader=VS, fragment_shader=f); s.P = dict(toys=P('#version 430\n' + (HERE / 'toys.glsl').read_text('utf8')), copy=P(COPY), lens=P(LENS), blur=P(BLUR), post=P(POST)); s.va = {k: g.vertex_array(p, []) for k, p in s.P.items()}
        T = lambda n, d, k=1: g.texture((w // k, h // k), n, dtype=d); s.a, s.d, s.A, s.D, s.l, s.b1, s.b2, s.o = T(4, 'f4'), T(1, 'f4'), T(4, 'f4'), T(1, 'f4'), T(4, 'f4'), T(4, 'f2', 4), T(4, 'f2', 4), T(4, 'f1'); s.F = {k: g.framebuffer(v) for k, v in dict(a=[s.a, s.d], A=[s.A, s.D], l=[s.l], b1=[s.b1], b2=[s.b2], o=[s.o]).items()}; s.buf = g.buffer(reserve=400 * 96); s.tex = g.texture_array((1024, 1024, 40), 4); s.tex.build_mipmaps(); s.tex.filter = (moderngl.LINEAR, moderngl.LINEAR); s.up = [None] * 40; s.sheet = g.texture((3072, 1728), 4); s.sheet.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR); s.sheet.anisotropy = 8.; s.pk = None
    def use(s, name, **k):
        p = s.P[name]
        for n, v in k.items():
            if n in p: p[n].value = tuple(float(x) for x in v) if np.ndim(v) else v
        s.va[name].render(vertices=3)
    def draw(s, q, fr=0, fade=1.):
        g = s.g; S = q['set']; b = S.buf(); s.buf.write(b.tobytes()); s.buf.bind_to_storage_buffer(0); assert len(b) <= 400 and len(S.pages) <= 40, (len(b), len(S.pages))
        for i, im in enumerate(S.pages):
            if s.up[i] is not im: s.tex.write(im.tobytes(), viewport=(0, 0, i, 1024, 1024, 1)); s.up[i] = im
        if s.pk is not q['paper']: s.pk = q['paper']; s.sheet.write(s.pk.tobytes()); s.sheet.build_mipmaps()
        n = s.sub; s.F['A'].use(); g.clear(); c = q['cam']; foc = q.get('focus') or 1.
        for j in range(n):
            g.disable(moderngl.BLEND); s.F['a'].use(); s.tex.use(0); s.sheet.use(3); s.use('toys', n=len(b), tex=0, sheet=3, T=q.get('T', 0.), seed=float(j + 1), ride=q.get('ride', 0.), lamp=q.get('lamp', (0, 1.6, .9)), lampC=np.array(q.get('lampC', (4.6, 4.2, 3.6))), winC=np.array(q.get('winC', (.35, .42, .55))), moon=q.get('moon', (2.6, 2.4, -2.2)), amb=q.get('amb', (.105, .11, .125)), fogc=q.get('fogc', (.05, .045, .04)), fogd=q.get('fogd', .05), jit=((j + .5) / n - .5, ((j * 3 + 1) % n + .5) / n - .5), res=(s.w, s.h), **{k: v for k, v in c.items()}); g.finish()
            s.F['A'].use(); g.enable(moderngl.BLEND); g.blend_func = moderngl.ONE, moderngl.ONE; s.a.use(0); s.d.use(1); s.use('copy', i=0, j=1, k=1. / n)
        g.disable(moderngl.BLEND); s.F['l'].use(); s.A.use(0); s.D.use(1); s.use('lens', i=0, j=1, foc=foc, ap=q.get('ap', 1.5), res=(s.w, s.h)); s.F['b1'].use(); s.l.use(0); s.use('blur', i=0, d=(4 / s.w, 0)); s.F['b2'].use(); s.b1.use(0); s.use('blur', i=0, d=(0, 4 / s.h)); s.F['o'].use(); s.l.use(0); s.b2.use(1); s.use('post', i=0, b=1, fr=float(fr), fade=float(fade)); return np.frombuffer(s.o.read(), 'u1').reshape(s.h, s.w, 4)[::-1].copy()
def cam(pos, look, fov=30.):
    pos, look = np.array(pos, 'f8'), np.array(look, 'f8'); f = look - pos; f /= np.linalg.norm(f); r = np.cross(f, (0, 1, 0)); r /= np.linalg.norm(r); return dict(cam=pos, fwd=f, right=r, up=np.cross(r, f), fov=math.tan(math.radians(fov) / 2))
class Shot:
    def __init__(s, d): s.id, s.start, s.end, s.lines = d['id'], d['start'], d['end'], d['lines']; s.dur = s.end - s.start
    def c(s, l, k=0): return s.lines[l]['caps'][k]['start'] - s.start
    def e(s, l): return s.lines[l]['end'] - s.start
    def w(s, l, word, n=0): return [a for x, a, _ in s.lines[l]['words'] if x.lower().strip('.,?!') == word.lower()][n] - s.start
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
                for tx, f, size, y, c in ((q['en'], 'slab', 37, 985, (255, 248, 236)), (q['zh'], 'zh', 33, 1034, (248, 212, 130))):
                    L = font(f, size * z).getlength(tx); d.text((w / 2, y * z), tx, font=font(f, size * z * min(1, 1640 * z / L)), fill=(*c, 255), anchor='ms')
                o = np.asarray(o).astype('f4'); m = o[..., 3] / 255; sh = np.clip(cv2.GaussianBlur(m, (0, 0), 8 * z) * 2. + cv2.GaussianBlur(m, (0, 0), 26 * z) * 2., 0, .78); _cap[k] = m[..., None], o[..., :3], sh[..., None]
            m, c, sh = _cap[k]; y0 = int(im.shape[0] * .83); x = im[y0:, :, :3].astype('f4') * (1 - sh[y0:] * a); x += (c[y0:] - x) * m[y0:] * a; im[y0:, :, :3] = np.clip(x + .5, 0, 255)
    return im
