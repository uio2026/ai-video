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
C = {k: rgb(v) for k, v in dict(red='b5382c', wine='6e1f24', green='2f6b52', pine='1f4a3c', brass='d9a441', gold='e8b84a', steel='b9bcc2', dark='2a2422', black='15120f', cream='efe3c8', white='f6f1e6', wood='8a5530', walnut='5a3420', table='7a4526', yellow='f2c230', blue='2d63b0', coral='e0563f', paper='f0e6cf', skin='f4ead8', grey='77736e', navy='22304f', tan='b78a58', leaf='6a9a4a', lampshade='f6d9a0', orange='e8862e').items()}
FONTS = {'slab': ('Bitter.ttf', 650), 'mono': ('CourierPrime.ttf', None), 'deco': ('Limelight.ttf', None), 'zh': ('NotoSerifSC.ttf', 600), 'hand': ('Caveat.ttf', 650)}; _f = {}
def font(f, z):
    k = f, round(z)
    if k not in _f: n, w = FONTS[f]; x = ImageFont.truetype(str(HERE / 'build/fonts' / n), k[1]); w and x.set_variation_by_axes([w]); _f[k] = x
    return _f[k]
def ry(a): c, s = math.cos(a), math.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def rx(a): c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def rz(a): c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
MAT = dict(plain=0, wood=1, leather=2, cloth=3, wet=4, metal=5, print=6, gloss=7, window=8, paper=9, glow=10); KIND = dict(box=0, cone=1, ball=2, arch=3, rod=4, horn=5, tin=6, ring=7)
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
# ---- the passengers
def eyes(s, pos, look=(0, 0), k=1., gap=.085, blink=0., r=.052, tilt=0.):
    """Two googly eyes. look: right and up, from -1 to 1."""
    for sd in (-1, 1):
        x, y, z = pos; s.add('ball', (x + sd * gap * k, y, z), (r * k, r * k * max(1 - blink, .12), r * k * .8), 'white', mat='gloss'); 
        if blink < .6: a, b = np.clip(look, -1, 1) * .62; d = V(a, b, math.sqrt(max(1 - a * a - b * b, .1))); s.add('ball', V(x + sd * gap * k, y, z) + d * V(1, 1, .8) * r * k * .72, (r * k * .5, r * k * .5, r * k * .42), 'black', mat='gloss')
def arm(s, a, b, color, r=.018, bend=.12, side=1, hand='white', grip=.042):
    a, b = np.array(a, 'f8'), np.array(b, 'f8'); m = (a + b) / 2 + V(side * bend * .5, -bend, .02); s.rod(a, m, r, color, mat='cloth'); s.rod(m, b, r, color, mat='cloth'); s.add('ball', b, (grip, grip, grip), hand, mat='cloth')
def alice(s, pos, yaw=0., look=(0, 0), blink=0., hop=0., hands=None, lean=0., k=1.):
    """A small red suitcase with a hat."""
    with s.at(np.array(pos) + V(0, hop - .05 * k, 0), ry(yaw) @ rz(lean), k):
        s.add('box', (0, .30, 0), (.27, .235, .115), 'red', r=.045, mat='leather', rough=.42); s.add('box', (0, .30, 0), (.275, .24, .008), 'dark', r=.006)
        for x in (-.24, .24):
            for y in (.095, .505): s.add('ball', (x, y, .085), (.045, .045, .045), 'brass', mat='metal', rough=.3)
        for x in (-.15, .15): s.add('box', (x, .30, 0), (.022, .243, .122), 'wine', r=.008, mat='leather'); s.add('box', (x, .44, .124), (.030, .022, .010), 'brass', r=.005, mat='metal', rough=.28)
        s.add('box', (0, .185, .114), (.075, .034, .012), 'cream', r=.008); eyes(s, (0, .355, .112), look, blink=blink); s.add('arch', (0, .545, 0), (.062, .015, .013), 'dark', mat='leather')
        with s.at((.03, .585, 0), rz(-.14)): s.add('cone', (0, 0, 0), (.20, .010, .19), 'navy', r=.008, mat='cloth'); s.add('cone', (0, .055, 0), (.125, .055, .10), 'navy', r=.03, mat='cloth'); s.add('cone', (0, .022, 0), (.128, .014, .126), 'gold', r=.004, mat='cloth'); s.rod((.10, .03, .07), (.17, .20, .03), .010, 'coral', mat='cloth')
        if hands:
            for h, sd in zip(hands, (-1, 1)):
                if h is not None: arm(s, (sd * .27, .30, .02), h, 'wine', side=sd)
def bob(s, pos, yaw=0., look=(0, 0), blink=0., hop=0., hands=None, lean=0., k=1.):
    """A tall green thermos flask with a cup for a hat."""
    with s.at(np.array(pos) + V(0, hop, 0), ry(yaw) @ rz(lean), k):
        s.add('cone', (0, .30, 0), (.150, .27, .150), 'green', r=.02, rough=.25, mat='gloss'); s.add('cone', (0, .045, 0), (.156, .04, .156), 'steel', r=.01, mat='metal', rough=.3); s.add('cone', (0, .545, 0), (.152, .022, .13), 'steel', r=.01, mat='metal', rough=.3); s.add('cone', (0, .655, 0), (.120, .095, .102), 'cream', r=.02, rough=.35); s.add('arch', (.125, .66, 0), (.05, .02, .014), 'cream', rz(-math.pi / 2))
        for y in (.17, .215): s.add('ring', (0, y, 0), (.150, 0, .008), 'cream')
        eyes(s, (0, .41, .135), look, blink=blink, gap=.068); s.add('box', (0, .315, .148), (.050, .012, .008), 'dark', r=.006)      # a moustache, politely small
        if hands:
            for h, sd in zip(hands, (-1, 1)):
                if h is not None: arm(s, (sd * .15, .30, .02), h, 'pine', side=sd)
def eve(s, pos, yaw=0., look=(0, 0), blink=0., hop=0., hands=None, lean=0., horn=0., k=1., hat=True, coat='tan'):
    """A gramophone horn in a raincoat. horn turns the great ear."""
    with s.at(np.array(pos) + V(0, hop, 0), ry(yaw) @ rz(lean), k):
        s.add('cone', (0, .235, 0), (.215, .235, .135), coat, r=.05, mat='cloth', rough=.9); s.add('box', (0, .23, .150), (.012, .19, .035), coat, rx(-.16), r=.01, mat='cloth', rough=.9)
        for y in (.13, .24, .35): s.add('ball', (.040, y, .205 - y * .19), (.017, .017, .012), 'dark')
        for sd in (-1, 1): s.add('box', (sd * .072, .455, .075), (.070, .040, .016), coat, rz(sd * .5) @ rx(-.5), r=.012, mat='cloth', rough=.9)
        s.add('ball', (0, .555, .01), (.120, .112, .112), 'brass', mat='metal', rough=.34); eyes(s, (0, .565, .098), look, blink=blink, gap=.055, r=.046)
        if hat: s.add('cone', (0, .650, 0), (.185, .009, .180), 'walnut', rx(.08), r=.007, mat='cloth'); s.add('cone', (0, .705, -.005), (.115, .055, .092), 'walnut', r=.03, mat='cloth'); s.add('cone', (0, .670, 0), (.118, .014, .116), 'black', r=.004, mat='cloth')
        with s.at((.08, .59, -.03), ry(horn) @ rz(-1.12)): s.add('horn', (0, .02, 0), (.028, .40, .215), 'brass', r=.007, mat='metal', rough=.26); s.add('ring', (0, .42, 0), (.215, 0, .011), 'gold', mat='metal', rough=.22)
        if hands:
            for h, sd in zip(hands, (-1, 1)):
                if h is not None: arm(s, (sd * .15, .37, .02), h, coat, r=.030, side=sd, hand='dark')
# ---- things
def jar(s, pos, paint, level=.6, k=1., stir=None, tip=0.):
    """A preserving jar, so that everybody can see the colour."""
    with s.at(pos, rz(tip), k):
        h = .235 * level; s.add('cone', (0, .012 + h / 2, 0), (.118, h / 2, .118), paint, r=.012, mat='gloss', rough=.10); s.add('cone', (0, .013 + h, 0), (.112, .006, .112), paint, r=.003, mat='wet')
        for y, r in ((.008, .122), (.262, .112)): s.add('ring', (0, y, 0), (r, 0, .009), 'white', mat='gloss', rough=.08)
        s.add('ring', (0, .238, 0), (.120, 0, .006), 'gold', mat='metal', rough=.2)
        for a in (.5, 1.15, 2.2, 2.75): s.rod((.121 * math.cos(a), .02, .121 * math.sin(a)), (.121 * math.cos(a), .235, .121 * math.sin(a)), .0035, 'white', mat='gloss', rough=.08)
        if stir is not None: s.rod((.05 * math.cos(stir), .04, .05 * math.sin(stir)), (.05 * math.cos(stir) + .05, .46, .05 * math.sin(stir) + .02), .011, 'wood', mat='wood')
def socks(s, pos, t, k=1.):
    for i, sd in enumerate((-1, 1)):
        with s.at(np.array(pos) + V(sd * .17 * k, .02 * math.sin(t * 3 + i), 0), rz(sd * .08 + .04 * math.sin(t * 2.2)), k): s.rod((0, .40, 0), (0, .14, 0), .062, 'coral', mat='cloth'); s.rod((0, .11, 0), (sd * .13, .06, .02), .060, 'coral', mat='cloth'); s.add('ball', (sd * .15, .06, .02), (.062, .060, .062), 'gold', mat='cloth'); s.add('ball', (0, .10, -.005), (.066, .064, .066), 'gold', mat='cloth'); [s.add('ring', (0, y, 0), (.056, 0, .012), 'cream', mat='cloth') for y in (.24, .30, .36, .44)]
def tin(s, pos, paint, level=.6, k=1., lid=None, stir=None, tip=0.):
    with s.at(pos, rz(tip), k):
        s.add('tin', (0, .13, 0), (.125, .13, .235), 'steel', r=.006, mat='metal', rough=.33); [s.add('ring', (0, y, 0), (.126, 0, .006), 'steel', mat='metal', rough=.3) for y in (.012, .252)]; s.add('cone', (0, .13, 0), (.1275, .075, .1275), 'cream', r=.002, rough=.7)
        if lid is not None: s.add('cone', (0, .13, 0), (.1283, .040, .1283), lid, r=.002, rough=.6)
        if paint is not None: s.add('cone', (0, .03 + .19 * level, 0), (.117, .012, .117), paint, r=.003, mat='wet')
        if stir is not None: s.rod((.05 * math.cos(stir), .06, .05 * math.sin(stir)), (.05 * math.cos(stir) + .05, .43, .05 * math.sin(stir) + .02), .011, 'wood', mat='wood')
def padlock(s, pos, k=1., open_=0., color='brass', rot=None, face=None):
    with s.at(pos, rot, k): s.add('arch', (0, .13 + .05 * open_, 0), (.062, .05, .017), 'steel', ry(open_ * 1.0), mat='metal', rough=.22); s.add('box', (0, .03, 0), (.105, .095, .042), color, r=.022, mat='metal', rough=.3); (s.add('cone', (0, .045, .040), (.017, .006, .017), 'black', rx(math.pi / 2), r=.001), s.add('box', (0, .018, .041), (.007, .022, .004), 'black', r=.001)) if face is None else s.card((0, .03, .040), .088, .040, face, color='brass', d=.004)
def key(s, a, k=1., rot=None): 
    with s.at(a, rot, k): s.add('ring', (0, .10, 0), (.034, 0, .010), 'gold', rx(math.pi / 2), mat='metal', rough=.25); s.rod((0, .065, 0), (0, -.07, 0), .010, 'gold', mat='metal', rough=.25); s.add('box', (.024, -.055, 0), (.020, .010, .006), 'gold', r=.002, mat='metal'); s.add('box', (.020, -.028, 0), (.016, .008, .006), 'gold', r=.002, mat='metal')
def block(s, pos, ch, k=.1, rot=None, color='wood', ink='#4a2413', fill=None):
    pg = print_(('b', ch, ink, fill), 256, 256, lambda d, w, h: (d.rectangle((0, 0, w, h), fill=fill or (226, 190, 138)), d.rounded_rectangle((14, 14, w - 14, h - 14), 18, outline=ink, width=9), d.text((w / 2, h / 2 + 4), ch, font=font('slab', 150), fill=ink, anchor='mm'))); s.add('box', pos, (k, k, k), color, rot, r=k * .14, mat='print', page=s.page(pg), rough=.6)
def compartment(s, t=0., seats=True):
    """The table is the stage: its top is at y = 0 and the window is behind it."""
    s.add('box', (0, -.06, 0), (1.75, .06, .62), 'table', r=.03, mat='wood', rough=.32); s.add('box', (0, -.062, .605), (1.755, .03, .022), 'brass', r=.012, mat='metal', rough=.3); s.add('box', (0, .55, -1.32), (4.2, 2.2, .06), 'pine', mat='paper', rough=.9)
    s.add('box', (0, .86, -1.27), (1.24, .74, .05), 'walnut', r=.05, mat='wood', rough=.35); s.add('box', (0, .86, -1.235), (1.13, .63, .03), 'navy', r=.01, mat='window'); s.add('box', (0, .20, -1.20), (1.30, .035, .09), 'walnut', r=.02, mat='wood', rough=.35); [s.add('box', (sd * 1.36, .92, -1.16), (.15, .84, .05), 'wine', r=.045, mat='cloth', rough=.95) for sd in (-1, 1)]; [s.add('box', (sd * (1.27 + .085 * i), .92, -1.10), (.028, .83, .03), 'wine', r=.026, mat='cloth', rough=.95) for sd in (-1, 1) for i in range(3)]; s.rod((-1.65, 1.80, -1.13), (1.65, 1.80, -1.13), .022, 'brass', mat='metal', rough=.3)
    if seats: [(s.add('box', (sd * 2.15, .25, -.35), (.30, 1.05, .85), 'wine', r=.12, mat='leather', rough=.5), s.add('box', (sd * 1.95, -.55, -.2), (.55, .20, .9), 'wine', r=.1, mat='leather', rough=.5)) for sd in (-1, 1)]
    s.add('box', (0, -1.6, 0), (6, .05, 6), 'dark', rough=.8)
def lamp(s, pos, k=1.):
    with s.at(pos, None, k): s.add('cone', (0, .02, 0), (.10, .02, .085), 'brass', r=.01, mat='metal', rough=.3); s.rod((0, .02, 0), (0, .36, 0), .012, 'brass', mat='metal', rough=.3); s.add('cone', (0, .43, 0), (.150, .085, .085), 'lampshade', r=.01, mat='glow')
VS = '#version 430\nout vec2 uv; void main(){ uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2); gl_Position=vec4(uv*2.-1.,0,1); }'
COPY = '#version 430\nin vec2 uv; layout(location=0) out vec4 c; layout(location=1) out float d; uniform sampler2D i,j; uniform float k; void main(){ c=vec4(min(texture(i,uv).rgb,vec3(9.))*k,1.); d=texture(j,uv).r*k; }'
LENS = '''#version 430
in vec2 uv; out vec4 c; uniform sampler2D i,j; uniform float foc,ap; uniform vec2 res; float coc(float d){ return clamp(abs(1./foc-1./max(d,.1))*ap,0.,1.); }
void main(){ float d=texture(j,uv).r,r0=coc(d); vec3 s=texture(i,uv).rgb; float w=1.; for(int k=1;k<56;k++){ float a=float(k)*2.39996,r=sqrt(float(k)/56.)*15.; vec2 q=uv+vec2(cos(a),sin(a))*r/1080./vec2(res.x/res.y,1.); float e=texture(j,q).r,rr=coc(e)*15.; if(e>d) rr=min(rr,r0*15.); float m=smoothstep(r-1.2,r+1.2,rr); s+=min(texture(i,q).rgb,vec3(5.))*m; w+=m; } c=vec4(s/w,1.); }'''
BLUR = '#version 430\nin vec2 uv; out vec4 c; uniform sampler2D i; uniform vec2 d; void main(){ c=vec4(0); float w=0.; for(int k=-14;k<=14;k++){ float g=exp(-float(k*k)/70.); c+=max(texture(i,uv+d*float(k))-.7,0.)*g; w+=g; } c/=w; }'
POST = '''#version 430
in vec2 uv; out vec4 c; uniform sampler2D i,b; uniform float fr,fade; float h(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
void main(){ vec3 x=texture(i,uv).rgb+texture(b,uv).rgb*.35; vec2 q=uv-.5; x*=1.12*(1.-.95*dot(q,q)); x=clamp(x*(2.51*x+.03)/(x*(2.43*x+.59)+.14),0.,1.); x=pow(x,vec3(1./2.2)); x=mix(x,x*x*(3.-2.*x),.22)*fade; x+=(h(gl_FragCoord.xy+mod(fr,64.)*7.3)-.5)*.009; c=vec4(x,1.); }'''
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
            g.disable(moderngl.BLEND); s.F['a'].use(); s.tex.use(0); s.use('toys', n=len(b), tex=0, T=q.get('T', 0.), seed=float(j + 1), ride=q.get('ride', 0.), lamp=q.get('lamp', (0, 1.6, .9)), lampC=np.array(q.get('lampC', (3.4, 2.35, 1.35))), winC=np.array(q.get('winC', (.22, .30, .55))), moon=q.get('moon', (-1.3, 1.9, -1.0)), amb=q.get('amb', (.10, .095, .12)), fogc=q.get('fogc', (.012, .010, .012)), fogd=q.get('fogd', .05), jit=((j + .5) / n - .5, ((j * 3 + 1) % n + .5) / n - .5), res=(s.w, s.h), **{k: v for k, v in c.items()}); g.finish()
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
