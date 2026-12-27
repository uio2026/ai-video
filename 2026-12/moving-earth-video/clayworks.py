"""The clay workshop: a globe and a relief under one lamp, a board to paint shapes on, and captions."""
import bisect, json, math
from pathlib import Path
import cv2, moderngl, numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = Path(__file__).resolve().parent; W, H, FPS = 1920, 1080, 30; BW, BH, K = 1280, 720, 1.5
lerp = lambda a, b, u: a + (b - a) * u
def ss(a, b, x): u = min(max((x - a) / (b - a), 0.), 1.); return u * u * (3 - 2 * u)
def keys(t, *k):
    if t <= k[0][0]: return np.asarray(k[0][1], 'f8') * 1.
    for (a, x), (b, y) in zip(k, k[1:]):
        if t <= b: return lerp(np.asarray(x, 'f8'), np.asarray(y, 'f8'), ss(a, b, t))
    return np.asarray(k[-1][1], 'f8') * 1.
def rgb(h): return tuple(((int(h[i:i + 2], 16) / 255) ** 2.2) for i in (0, 2, 4))
C = {k: rgb(v) for k, v in dict(sea='2f7fa8', deep='1d4c74', land='a9b35a', green='7d9a45', india='d2552f', rust='a8492c', ochre='d8983f', cream='efe2c0', pale='f2e9d2', white='f7f3ea', grey='8c8a86', dark='4a4440', black='2a2624', red='d63a22', pink='e79a8c', skin='e8b08c', brown='7a4a2c', wood='a87445', night='2c3a58', paper='f1e9d6', ink='2e2b2a', blue='3a5fa8', lava='f07a22', sky='9cc3cf', yellow='f0c445', purple='7a5a8c').items()}
FONTS = {'slab': ('Bitter.ttf', 650), 'body': ('Bitter.ttf', 560), 'form': ('Bitter.ttf', 480), 'big': ('Shrikhand.ttf', None), 'hand': ('Caveat.ttf', 650), 'zh': ('NotoSansSC.ttf', 520), 'zhbig': ('KuaiLe.ttf', None)}; _f = {}
def font(f, z):
    k = f, round(z)
    if k not in _f: n, w = FONTS[f]; x = ImageFont.truetype(str(HERE / 'build/fonts' / n), k[1]); w and x.set_variation_by_axes([w]); _f[k] = x
    return _f[k]
class Board:
    """Clay pressed on clay. Shapes are given in a frame of 1280 x 720; a later shape lies over an earlier one."""
    def __init__(s, color, tick=0): w, h = int(BW * K), int(BH * K); s.h = np.zeros((h, w), 'f4'); s.c = np.empty((h, w, 4), 'f4'); s.c[:] = (*(C.get(color, color)), 1.); s.tick = tick; s.n = 0
    def press(s, m, x0, y0, color, r=12, h=14, base=0., a=1., cut=False, mx=False):
        """m: an antialiased mask at board resolution whose corner is at x0, y0"""
        H_, W_ = s.h.shape; X, Y = max(x0, 0), max(y0, 0); X2, Y2 = min(x0 + m.shape[1], W_), min(y0 + m.shape[0], H_)
        if X2 <= X or Y2 <= Y: return
        d = cv2.distanceTransform((m > 127).astype('u1'), cv2.DIST_L2, 3); d = np.minimum(d / (r * K), 1); p = h * np.sqrt(np.maximum(1 - (1 - d) ** 2, 0)); q = slice(Y, Y2), slice(X, X2); z = slice(Y - y0, Y2 - y0), slice(X - x0, X2 - x0); mm = m[z]; pp = p[z]; on = mm > 127
        if mx: on = on & (base + pp > s.h[q]); mm = np.where(base + pp > s.h[q] - 1.5, mm, 0)
        s.h[q] = np.where(on, base - pp if cut else base + pp, s.h[q]); f = (mm / 255.)[..., None].astype('f4'); s.c[q][..., :3] += (np.asarray(C.get(color, color) if isinstance(color, str) else color, 'f4') - s.c[q][..., :3]) * f; s.c[q][..., 3] = np.where(on, a, s.c[q][..., 3])
    def poly(s, p, color, r=12, h=14, base=0., boil=.7, a=1., cut=False, mx=False):
        s.n += 1; p = np.asarray(p, 'f8'); R = np.random.default_rng((s.n, s.tick)); u = np.arange(len(p)); 
        if boil: p = p + R.normal(0, boil * .5, 2) + boil * .55 * np.c_[np.sin(p[:, 0] * .03 + R.random() * 6), np.sin(p[:, 1] * .03 + R.random() * 6)]
        p = p * K; lo = np.floor(p.min(0)).astype(int) - 3; hi = np.ceil(p.max(0)).astype(int) + 4; lo = np.maximum(lo, -600); hi = np.minimum(hi, [int(BW * K) + 600, int(BH * K) + 600])
        if (hi <= lo).any(): return
        m = np.zeros((hi[1] - lo[1], hi[0] - lo[0]), 'u1'); cv2.fillPoly(m, [np.round((p - lo) * 16).astype('i4')], 255, cv2.LINE_AA, 4); s.press(m, lo[0], lo[1], color, r, h, base, a, cut, mx)
    def oval(s, x, y, rx, ry, color, rot=0., **k): t = np.linspace(0, 2 * np.pi, 40, endpoint=False); c, q = math.cos(rot), math.sin(rot); X, Y = rx * np.cos(t), ry * np.sin(t); s.poly(np.c_[x + X * c - Y * q, y + X * q + Y * c], color, **k)
    def box(s, x, y, bw, bh, color, e=8, rot=0., **k):
        t = np.linspace(0, np.pi / 2, 5); P = np.concatenate([np.c_[cx + e * np.cos(t + o), cy + e * np.sin(t + o)] for cx, cy, o in ((x + bw - e, y + bh - e, 0), (x + e, y + bh - e, np.pi / 2), (x + e, y + e, np.pi), (x + bw - e, y + e, 3 * np.pi / 2))]); c, q = math.cos(rot), math.sin(rot); m = np.array([x + bw / 2, y + bh / 2]); P = (P - m) @ np.array([[c, q], [-q, c]]) + m; s.poly(P, color, **k)
    def coil(s, p, w, color, **k):
        """A rolled string of clay along points; w is its half width, or one for each point."""
        p = np.asarray(p, 'f8'); g = np.gradient(p, axis=0); g /= np.linalg.norm(g, axis=1, keepdims=True) + 1e-9; n = np.c_[-g[:, 1], g[:, 0]] * np.broadcast_to(np.asarray(w, 'f8'), len(p))[:, None]; t = np.linspace(-np.pi / 2, np.pi / 2, 7); wa, wb = np.linalg.norm(n[0]), np.linalg.norm(n[-1])
        a = p[-1] + wb * (np.cos(t)[:, None] * g[-1] - np.sin(t)[:, None] * n[-1] / max(wb, 1e-6)); b = p[0] - wa * (np.cos(t)[:, None] * g[0] - np.sin(t)[:, None] * n[0] / max(wa, 1e-6)); k.setdefault('r', float(np.max(w))); s.poly(np.r_[p + n, a, p - n[:0] if False else (p - n)[::-1], b], color, **k)
    def text(s, tx, x, y, z, color, f='slab', anchor='ms', flat=False, r=5, h=9, base=0., rot=0., gap=0.):
        ft = font(f, z * K); w = sum(ft.getlength(c) + gap * K for c in tx) if gap else ft.getlength(tx); P = int(z * K); im = Image.new('L', (int(w) + 2 * P, int(z * K * 1.7) + P)); d = ImageDraw.Draw(im); by = int(z * K * 1.25) + P // 2
        if gap:
            X = P
            for c in tx: d.text((X, by), c, font=ft, fill=255, anchor='ls'); X += ft.getlength(c) + gap * K
        else: d.text((P, by), tx, font=ft, fill=255, anchor='ls')
        ax = {'l': P, 'm': P + w / 2, 'r': P + w}[anchor[0]]
        if rot: im = im.rotate(-math.degrees(rot), Image.BICUBIC, center=(ax, by))
        m = np.asarray(im); x0, y0 = int(round(x * K - ax)), int(round(y * K - by))
        if flat:
            H_, W_ = s.h.shape; X, Y, X2, Y2 = max(x0, 0), max(y0, 0), min(x0 + m.shape[1], W_), min(y0 + m.shape[0], H_)
            if X2 > X and Y2 > Y: f_ = (m[Y - y0:Y2 - y0, X - x0:X2 - x0] / 255.)[..., None].astype('f4'); q = s.c[Y:Y2, X:X2, :3]; q += (np.asarray(C.get(color, color) if isinstance(color, str) else color, 'f4') - q) * f_
        else: s.press(m, x0, y0, color, r, h, base)
VS = '#version 430\nout vec2 uv; void main(){ uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2); gl_Position=vec4(uv*2.-1.,0,1); }'
COPY = '#version 430\nin vec2 uv; out vec4 c; uniform sampler2D i; uniform float k; void main(){ c=vec4(texture(i,uv).rgb*k,1.); }'
POST = '''#version 430
in vec2 uv; out vec4 col; uniform sampler2D i; uniform float fr,fade,vg; float h(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
void main(){ vec3 c=texture(i,uv).rgb; vec2 q=uv-.5; c*=1.-vg*dot(q,q); c*=.84; c=clamp(c*(2.51*c+.03)/(c*(2.43*c+.59)+.14),0.,1.); c=pow(c,vec3(1./2.2)); c=mix(c,c*c*(3.-2.*c),.18)*fade; c+=(h(gl_FragCoord.xy+mod(fr,64.)*7.3)-.5)*.014; col=vec4(c,1.); }'''
class Stage:
    def __init__(s, w=W, h=H, sub=6):
        s.w, s.h, s.sub = w, h, sub; s.g = g = moderngl.create_standalone_context(require=430); P = lambda f: g.program(vertex_shader=VS, fragment_shader=f); rd = lambda n: '#version 430\n' + (HERE / n).read_text('utf8'); s.P = dict(globe=P(rd('clay.glsl')), relief=P(rd('relief.glsl')), copy=P(COPY), post=P(POST)); s.va = {k: g.vertex_array(p, []) for k, p in s.P.items()}
        T = lambda n, d: g.texture((w, h), n, dtype=d); s.a, s.d, s.acc, s.o = T(4, 'f4'), T(1, 'f4'), T(4, 'f4'), T(4, 'f1'); s.fa, s.fr, s.fc, s.fo = (g.framebuffer(x) for x in ([s.a, s.d], [s.a], [s.acc], [s.o])); s.ht, s.pt = g.texture((int(BW * K), int(BH * K)), 1, dtype='f4'), g.texture((int(BW * K), int(BH * K)), 4, dtype='f4'); s.lt = {}; s.maps = {}
        s.pins = g.texture((2160, 1080), 4, quakes().tobytes(), dtype='f4'); s.pins.repeat_x = True; s.last = None
    def use(s, name, **k):
        p = s.P[name]
        for n, v in k.items():
            if n in p: p[n].value = tuple(float(x) for x in v) if np.ndim(v) else v
        s.va[name].render(vertices=3); s.g.finish()
    def land(s, name, i):
        if name not in s.maps: s.maps[name] = np.load(HERE / f'build/{name}.npy', mmap_mode='r')
        m = s.maps[name]; i = min(i, len(m) - 1); k = name, i
        if k not in s.lt:
            if len(s.lt) > 24: s.lt.pop(next(iter(s.lt))).release()
            t = s.g.texture((m.shape[2], m.shape[1]), 2, np.ascontiguousarray(m[i]).tobytes(), dtype='f2'); t.repeat_x, t.repeat_y = True, False; s.lt[k] = t
        return s.lt[k]
    def draw(s, q, fr=0, fade=1.):
        g = s.g; n = s.sub; J = [((i + .5) / n - .5, ((i * 5 + 2) % n + .5) / n - .5) for i in range(n)]; s.fc.use(); g.clear()
        if 'board' in q and q['board'] is not s.last: b = s.last = q['board']; s.ht.write(cv2.GaussianBlur(b.h, (0, 0), .9).tobytes()); s.pt.write(np.ascontiguousarray(b.c).tobytes())
        for j in J:
            g.disable(moderngl.BLEND)
            if 'board' in q: s.fr.use(); s.ht.use(0); s.pt.use(1); s.use('relief', hgt=0, pnt=1, view=q.get('view', (640, 360, 1)), slant=q.get('slant', (0, .10)), key=q.get('key', (160, -260, 560)), glow=q.get('glow', 0.), dim=q.get('dim', 1.), T=0., jit=j, res=(s.w, s.h))
            else: i = q['age'] / q.get('step', 2); a = int(i); s.fa.use(); s.land(q.get('map', 'land'), a).use(0); s.land(q.get('map', 'land'), a + 1).use(1); s.pins.use(2); s.use('globe', landA=0, landB=1, pins=2, landU=i - a, spin=math.radians(270 - q['lon']), tilt=q.get('tilt', .2), relief=1., pinA=q.get('pins', 0.), indA=q.get('india', 0.), key=q.get('key', (-3.2, 3.6, -3.4)), jit=j, res=(s.w, s.h), **q['cam'])
            s.fc.use(); g.enable(moderngl.BLEND); g.blend_func = moderngl.ONE, moderngl.ONE; s.a.use(0); s.use('copy', i=0, k=1. / n)
        g.disable(moderngl.BLEND); s.fo.use(); s.acc.use(0); s.use('post', i=0, fr=float(fr), fade=float(fade), vg=.5); return np.frombuffer(s.o.read(), 'u1').reshape(s.h, s.w, 4)[::-1].copy()
def quakes():
    """Every earthquake of magnitude 5.8 or more since 1990 as a small pin; green says when it is stuck in (0 to 1)."""
    f = HERE / 'build/pins.npy'
    if not f.exists():
        import csv; a = np.zeros((1080, 2160, 4), 'f4'); R = list(csv.DictReader(open(HERE / 'build/data/quakes.csv', encoding='utf8'))); y, x = np.mgrid[-14:15, -40:41]
        for i, r in enumerate(R):
            la, lo = float(r['latitude']), float(r['longitude']); cx, cy = int((lo + 180) * 6), int((90 - la) * 6); q = max(math.cos(math.radians(la)), .2); d = np.sqrt((x * q) ** 2 + y ** 2) / 3.1; v = np.sqrt(np.maximum(1 - d ** 2, 0)); ys = np.clip(cy + y[:, 0], 0, 1079); xs = (cx + x[0]) % 2160; o = a[np.ix_(ys, xs)]; m = v > o[..., 0]; o[m, 0] = v[m]; o[m, 1] = np.minimum(np.where(o[m, 1] > 0, o[m, 1], 1), i / len(R) + 1e-4); a[np.ix_(ys, xs)] = o
        np.save(f, a)
    return np.load(f)
def cam(pos, look=(0, -.06, 0), fov=36):
    pos, look = np.array(pos, 'f8'), np.array(look, 'f8'); f = look - pos; f /= np.linalg.norm(f); r = np.cross((0, 1, 0), f); r /= np.linalg.norm(r); return dict(cam=pos, fwd=f, right=r, up=np.cross(f, r), fov=math.tan(math.radians(fov) / 2))
class Shot:
    def __init__(s, d): s.id, s.start, s.end, s.lines = d['id'], d['start'], d['end'], d['lines']; s.dur = s.end - s.start
    def c(s, l, k=0): return s.lines[l]['caps'][k]['start'] - s.start      # when a caption begins, inside the shot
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
                for tx, f, size, y, c in ((q['en'], 'body', 38, 985, (255, 248, 236)), (q['zh'], 'zh', 33, 1034, (248, 212, 130))):
                    ft = font(f, size * z); L = ft.getlength(tx); ft = font(f, size * z * min(1, 1640 * z / L)); d.text((w / 2, y * z), tx, font=ft, fill=(*c, 255), anchor='ms')
                o = np.asarray(o).astype('f4'); m = o[..., 3] / 255; sh = np.clip(cv2.GaussianBlur(m, (0, 0), 8 * z) * 2.2 + cv2.GaussianBlur(m, (0, 0), 26 * z) * 2.4, 0, .80); _cap[k] = m[..., None], o[..., :3], sh[..., None]
            m, c, sh = _cap[k]; y0 = int(im.shape[0] * .83); x = im[y0:, :, :3].astype('f4') * (1 - sh[y0:] * a); x += (c[y0:] - x) * m[y0:] * a; im[y0:, :, :3] = np.clip(x + .5, 0, 255)
    return im
