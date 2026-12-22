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
C = {k: rgb(v) for k, v in dict(red='b5382c', wine='6e1f24', green='2f6b52', pine='1f4a3c', brass='d9a441', gold='e8b84a', steel='b9bcc2', dark='2a2422', black='15120f', cream='efe3c8', white='f6f1e6', wood='8a5530', walnut='5a3420', table='7a4526', yellow='f2c230', blue='2d63b0', coral='e0563f', paper='f0e6cf', skin='f4ead8', grey='77736e', navy='22304f', tan='b78a58', leaf='6a9a4a', lampshade='f6d9a0', orange='e8862e', coat='8a8378', brain='e9ddd0', bone='a39a8b', desk='5c4a3a').items()}
FONTS = {'slab': ('Bitter.ttf', 650), 'noir': ('PlayfairSC.ttf', None), 'mono': ('CourierPrime.ttf', None), 'type': ('Typewriter.ttf', None), 'zh': ('NotoSerifSC.ttf', 600), 'hand': ('Caveat.ttf', 650)}; _f = {}
def font(f, z):
    k = f, round(z)
    if k not in _f: n, w = FONTS[f]; x = ImageFont.truetype(str(HERE / 'build/fonts' / n), k[1]); w and x.set_variation_by_axes([w]); _f[k] = x
    return _f[k]
def ry(a): c, s = math.cos(a), math.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def rx(a): c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def rz(a): c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
MAT = dict(plain=0, wood=1, leather=2, cloth=3, wet=4, metal=5, print=6, gloss=7, bone=8, paper=9, glow=10); KIND = dict(box=0, cone=1, ball=2, arch=3, rod=4, horn=5, tin=6, ring=7, brain=8)
class Set:
    """Everything that stands on the stage for one frame. at() opens a place whose children move with it."""
    def __init__(s): s.p, s.st, s.pages = [], [(V(0, 0, 0), np.eye(3), 1.)], []
    def at(s, pos=(0, 0, 0), rot=None, k=1.): o, M, z = s.st[-1]; s.st.append((o + M @ np.array(pos, 'f8') * z, M @ (np.eye(3) if rot is None else rot), z * k)); return s
    def __enter__(s): return s
    def __exit__(s, *a): s.st.pop()
    def add(s, kind, pos, size, color, rot=None, r=.01, mat='plain', rough=.55, page=0.):
        o, M, z = s.st[-1]; c = C[color] if isinstance(color, str) else np.asarray(color); R = M @ (np.eye(3) if rot is None else rot); q = o + M @ np.array(pos, 'f8') * z; sx, sy, sz = np.array(size, 'f8') * z
        b = {'box': math.sqrt(sx * sx + sy * sy + sz * sz), 'cone': math.hypot(max(sx, sz), sy), 'ball': max(sx, sy, sz), 'arch': math.hypot(sx, max(sy, sx)) + sz, 'rod': sx + sy, 'horn': math.hypot(max(sx, sz) + r * z, sy), 'tin': math.hypot(sx, sy), 'ring': sx + sz, 'brain': max(sx, sy, sz) * 1.05}[kind] + 1e-3; s.p.append([*q, KIND[kind], *R[:, 0], sx, *R[:, 1], sy, *R[:, 2], sz, *c, rough, MAT[mat], page, r * z, b]); return s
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
# ---- helpers for figures
def eyes(s, pos, look=(0, 0), k=1., gap=.085, blink=0., r=.052, tilt=0.):
    """Two googly eyes. look: right and up, from -1 to 1."""
    for sd in (-1, 1):
        x, y, z = pos; s.add('ball', (x + sd * gap * k, y, z), (r * k, r * k * max(1 - blink, .12), r * k * .8), 'white', mat='gloss'); 
        if blink < .6: a, b = np.clip(look, -1, 1) * .62; d = V(a, b, math.sqrt(max(1 - a * a - b * b, .1))); s.add('ball', V(x + sd * gap * k, y, z) + d * V(1, 1, .8) * r * k * .72, (r * k * .5, r * k * .5, r * k * .42), 'black', mat='gloss')
def arm(s, a, b, color, r=.018, bend=.12, side=1, hand='white', grip=.042):
    a, b = np.array(a, 'f8'), np.array(b, 'f8'); m = (a + b) / 2 + V(side * bend * .5, -bend, .02); s.rod(a, m, r, color, mat='cloth'); s.rod(m, b, r, color, mat='cloth'); s.add('ball', b, (grip, grip, grip), hand, mat='cloth')
def hat(s, tilt=-.10, k=1.):
    with s.at((0, 0, 0), rz(tilt), k): s.add('cone', (0, 0, 0), (.27, .010, .26), 'grey', r=.008, mat='cloth', rough=.9); s.add('cone', (0, .080, -.005), (.172, .082, .135), 'grey', r=.045, mat='cloth', rough=.9); s.add('cone', (0, .030, 0), (.176, .022, .172), 'black', r=.005, mat='cloth')
def detective(s, pos, yaw=0., t=0., hands=None, lean=0., tilt=0., k=1., hat_=True, nod=0.):
    """A brain in a coat. It has no eyes, and that is the point."""
    br = .006 * math.sin(t * 1.9)
    with s.at(pos, ry(yaw) @ rz(lean), k):
        s.add('cone', (0, .20, 0), (.30, .22, .20), 'coat', r=.07, mat='cloth', rough=.95); s.add('box', (0, .25, .185), (.060, .15, .03), 'cream', rx(-.30), r=.02, mat='cloth', rough=.9); s.add('box', (0, .24, .218), (.022, .13, .014), 'black', rx(-.30), r=.010, mat='cloth')
        for sd in (-1, 1): s.add('box', (sd * .115, .355, .125), (.055, .115, .018), 'coat', rz(sd * .42) @ rx(-.38), r=.014, mat='cloth', rough=.95); s.add('box', (sd * .125, .455, .02), (.09, .05, .085), 'coat', rz(sd * .55), r=.02, mat='cloth', rough=.95)
        with s.at((0, .64 + br, .01), rz(tilt) @ rx(nod)):
            s.add('brain', (0, .035, 0), (.285, .235, .265), 'brain', mat='plain', rough=.42); s.add('ball', (0, -.15, -.10), (.13, .07, .10), 'brain', mat='cloth', rough=.5)
            if hat_:
                with s.at((.03, .245, -.02), rz(-.10)): hat(s, k=.72)
        if hands:
            for h, sd in zip(hands, (-1, 1)):
                if h is not None: arm(s, (sd * .22, .37, .02), h, 'coat', r=.045, side=sd, hand='cream', grip=.052, bend=.10)
PIPES = [(-1.95, 1.05), (-1.62, .55), (-1.30, 1.30), (1.30, 1.34), (1.62, .62), (1.95, 1.10), (-1.0, .30), (1.0, .34)]
def office(s, t=0., ticks=(), board=None, lamp_=True, desk=True, swing=0., walls=True):
    """No door, no window. The desk top is at y = 0. ticks: how recently each pipe has ticked, from 1 down to 0."""
    if desk: s.add('box', (0, -.05, 0), (1.45, .05, .55), 'desk', r=.02, mat='wood', rough=.35); [s.add('box', (sd * 1.05, -.62, 0), (.34, .54, .50), 'desk', r=.02, mat='wood', rough=.5) for sd in (-1, 1)]
    if walls: s.add('box', (0, .8, -1.75), (4.5, 2.6, .10), 'bone', r=.02, mat='bone', rough=.9); [s.add('box', (sd * 3.1, .8, 0), (.10, 2.6, 2.2), 'bone', r=.02, mat='bone', rough=.9) for sd in (-1, 1)]; s.add('box', (0, -1.18, 0), (4.5, .04, 3.), 'dark', r=.01, mat='wood', rough=.6)
    for i, (x, y) in enumerate(PIPES):
        if not walls: break
        k = ticks[i] if i < len(ticks) else 0.; z = -1.05 - .12 * (i % 3); s.rod((x, 3.0, z - .2), (x, y + .34, z - .2), .050, 'steel', mat='metal', rough=.4); s.add('ring', (x, y + .62, z - .2), (.052, 0, .018), 'brass', mat='metal'); s.add('ball', (x, y + .30, z - .17), (.075, .075, .075), 'brass', mat='metal', rough=.4)
        with s.at((x, y + .28, z - .12), rx(1.25) @ rz(0)): s.add('horn', (0, 0, 0), (.045, .30, .14), 'brass', r=.008, mat='metal', rough=.35)
        if k > .02: s.add('ring', (x, y + .20 - .03 * (1 - k), z + .22 + .30 * (1 - k)), (.07 + .13 * (1 - k), 0, .010 * k), 'white', rx(1.45), mat='glow'); s.add('ball', (x, y + .19, z + .17), (.030 * k, .030 * k, .030 * k), 'white', mat='glow')
    if board is not None: s.add('box', (0, 1.20, -1.60), (.80, .56, .035), 'walnut', r=.02, mat='wood'); s.card((0, 1.20, -1.555), .74, .50, board, d=.006, color='black')
    if lamp_:
        a = .06 * math.sin(t * 1.1) * swing
        with s.at((0, 3.0, .25), rz(a)): s.rod((0, 0, 0), (0, -1.02, 0), .010, 'black'); s.add('cone', (0, -1.12, 0), (.30, .10, .07), 'dark', r=.01, mat='metal', rough=.5); s.add('ball', (0, -1.20, 0), (.07, .07, .07), 'white', mat='glow')
def typewriter(s, pos, rot=None, k=1., page=None, up=1., strike=-1, carriage=0.):
    with s.at(pos, rot, k):
        s.add('box', (0, .09, 0), (.30, .09, .26), 'black', r=.05, mat='gloss', rough=.25); s.add('box', (0, .17, -.10), (.28, .09, .14), 'black', r=.05, mat='gloss', rough=.25); s.rod((-.36 + carriage, .27, -.10), (.36 + carriage, .27, -.10), .042, 'dark'); [s.add('cone', (sd * .38 + carriage, .27, -.10), (.055, .025, .055), 'steel', rz(math.pi / 2), r=.01, mat='metal') for sd in (-1, 1)]
        for r_ in range(3):
            for i in range(9): h = -.022 if strike == r_ * 9 + i else 0; s.add('cone', ((i - 4) * .056 + .012 * r_, .185 - .035 * r_ + h, .07 + .065 * r_), (.022, .010, .022), 'cream', r=.004, rough=.4)
        if page is not None: s.card((carriage, .27 + .27 * up, -.14), .25, .27 * up + .02, page, rx(-.10), d=.004)
VS = '#version 430\nout vec2 uv; void main(){ uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2); gl_Position=vec4(uv*2.-1.,0,1); }'
COPY = '#version 430\nin vec2 uv; layout(location=0) out vec4 c; layout(location=1) out float d; uniform sampler2D i,j; uniform float k; void main(){ c=vec4(min(texture(i,uv).rgb,vec3(9.))*k,1.); d=texture(j,uv).r*k; }'
LENS = '''#version 430
in vec2 uv; out vec4 c; uniform sampler2D i,j; uniform float foc,ap; uniform vec2 res; float coc(float d){ return clamp(abs(1./foc-1./max(d,.1))*ap,0.,1.); }
void main(){ float d=texture(j,uv).r,r0=coc(d); vec3 s=texture(i,uv).rgb; float w=1.; for(int k=1;k<56;k++){ float a=float(k)*2.39996,r=sqrt(float(k)/56.)*15.; vec2 q=uv+vec2(cos(a),sin(a))*r/1080./vec2(res.x/res.y,1.); float e=texture(j,q).r,rr=coc(e)*15.; if(e>d) rr=min(rr,r0*15.); float m=smoothstep(r-1.2,r+1.2,rr); s+=min(texture(i,q).rgb,vec3(5.))*m; w+=m; } c=vec4(s/w,1.); }'''
BLUR = '#version 430\nin vec2 uv; out vec4 c; uniform sampler2D i; uniform vec2 d; void main(){ c=vec4(0); float w=0.; for(int k=-14;k<=14;k++){ float g=exp(-float(k*k)/70.); c+=max(texture(i,uv+d*float(k))-.7,0.)*g; w+=g; } c/=w; }'
POST = '''#version 430
in vec2 uv; out vec4 c; uniform sampler2D i,b; uniform float fr,fade; float h(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
void main(){ vec3 x=texture(i,uv).rgb+texture(b,uv).rgb*.35; vec2 q=uv-.5; x*=1.12*(1.-.95*dot(q,q)); x=clamp(x*(2.51*x+.03)/(x*(2.43*x+.59)+.14),0.,1.); x=pow(x,vec3(1./2.2)); x=mix(x,x*x*(3.-2.*x),.42); x=vec3(dot(x,vec3(.36,.50,.14)))*vec3(1.,.992,.975)*fade; x+=(h(gl_FragCoord.xy+mod(fr,64.)*7.3)-.5)*.012; c=vec4(x,1.); }'''
class Stage:
    def __init__(s, w=W, h=H, sub=4):
        s.w, s.h, s.sub = w, h, sub; s.g = g = moderngl.create_standalone_context(require=430); P = lambda f: g.program(vertex_shader=VS, fragment_shader=f); s.P = dict(toys=P('#version 430\n' + (HERE / 'toys.glsl').read_text('utf8')), copy=P(COPY), lens=P(LENS), blur=P(BLUR), post=P(POST)); s.va = {k: g.vertex_array(p, []) for k, p in s.P.items()}
        T = lambda n, d, k=1: g.texture((w // k, h // k), n, dtype=d); s.a, s.d, s.A, s.D, s.l, s.b1, s.b2, s.o = T(4, 'f4'), T(1, 'f4'), T(4, 'f4'), T(1, 'f4'), T(4, 'f4'), T(4, 'f2', 4), T(4, 'f2', 4), T(4, 'f1'); s.F = {k: g.framebuffer(v) for k, v in dict(a=[s.a, s.d], A=[s.A, s.D], l=[s.l], b1=[s.b1], b2=[s.b2], o=[s.o]).items()}; s.buf = g.buffer(reserve=400 * 96); s.tex = g.texture_array((1024, 1024, 40), 4); s.tex.build_mipmaps(); s.tex.filter = (moderngl.LINEAR, moderngl.LINEAR); s.up = [None] * 40
    def use(s, name, **k):
        p = s.P[name]
        for n, v in k.items():
            if n in p: p[n].value = tuple(float(x) for x in v) if np.ndim(v) else v
        s.va[name].render(vertices=3)
    def draw(s, q, fr=0, fade=1.):
        g = s.g; S = q['set']; b = S.buf(); s.buf.write(b.tobytes()); s.buf.bind_to_storage_buffer(0); assert len(b) <= 400 and len(S.pages) <= 40, (len(b), len(S.pages))
        for i, im in enumerate(S.pages):
            if s.up[i] is not im: s.tex.write(im.tobytes(), viewport=(0, 0, i, 1024, 1024, 1)); s.up[i] = im
        n = s.sub; s.F['A'].use(); g.clear(); c = q['cam']; foc = q.get('focus') or 1.
        for j in range(n):
            g.disable(moderngl.BLEND); s.F['a'].use(); s.tex.use(0); s.use('toys', n=len(b), tex=0, T=q.get('T', 0.), seed=float(j + 1), smoke=q.get('smoke', .035), lamp=q.get('lamp', (0, 1.6, .9)), lampC=np.array(q.get('lampC', (3.6, 3.4, 3.1))), winC=np.array(q.get('winC', (.0, .0, .0))), moon=q.get('moon', (-1.3, 1.9, -1.0)), amb=q.get('amb', (.060, .060, .066)), fogc=q.get('fogc', (.004, .004, .005)), fogd=q.get('fogd', .05), jit=((j + .5) / n - .5, ((j * 3 + 1) % n + .5) / n - .5), res=(s.w, s.h), **{k: v for k, v in c.items()}); g.finish()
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
                for tx, f, size, y, c in ((q['en'], 'slab', 37, 985, (255, 248, 236)), (q['zh'], 'zh', 33, 1034, (196, 194, 188))):
                    L = font(f, size * z).getlength(tx); d.text((w / 2, y * z), tx, font=font(f, size * z * min(1, 1640 * z / L)), fill=(*c, 255), anchor='ms')
                o = np.asarray(o).astype('f4'); m = o[..., 3] / 255; sh = np.clip(cv2.GaussianBlur(m, (0, 0), 8 * z) * 2. + cv2.GaussianBlur(m, (0, 0), 26 * z) * 2., 0, .78); _cap[k] = m[..., None], o[..., :3], sh[..., None]
            m, c, sh = _cap[k]; y0 = int(im.shape[0] * .83); x = im[y0:, :, :3].astype('f4') * (1 - sh[y0:] * a); x += (c[y0:] - x) * m[y0:] * a; im[y0:, :, :3] = np.clip(x + .5, 0, 255)
    return im
