"""The renderer. Stage collects what is on set for one frame; Engine draws it as shapes, light, ink and glow."""
import numpy as np, moderngl, pathlib, weakref
import shapes as sh

HERE = pathlib.Path(__file__).resolve().parent
SHADERS = HERE / 'shaders'
QUADV = '#version 430\nin vec2 in_p; out vec2 uv; void main(){ uv=in_p*.5+.5; gl_Position=vec4(in_p,0,1); }'
ID3 = np.eye(4)[:3]


def norm(v): v = np.asarray(v, 'f8'); return v / (np.linalg.norm(v) + 1e-12)


def look(eye, at, roll=0.):
    f = norm(np.subtract(at, eye)); r = norm(np.cross(f, [0, 1, 0] if abs(f[1]) < .999 else [0, 0, -1])); u = np.cross(r, f); c, s = np.cos(roll), np.sin(roll); r, u = r * c + u * s, u * c - r * s
    M = np.eye(4); M[0, :3] = r; M[1, :3] = u; M[2, :3] = -f; M[:3, 3] = -M[:3, :3] @ np.asarray(eye, 'f8'); return M


def persp(fov, asp, n=.05, f=400., shift=(0, 0)):
    t = np.tan(np.radians(fov) / 2); return np.array([[1 / (t * asp), 0, shift[0], 0], [0, 1 / t, shift[1], 0], [0, 0, (f + n) / (n - f), 2 * f * n / (n - f)], [0, 0, -1, 0]])


def ortho(w, h, n, f): return np.array([[2 / w, 0, 0, 0], [0, 2 / h, 0, 0], [0, 0, -2 / (f - n), -(f + n) / (f - n)], [0, 0, 0, 1.]])


class Stage:
    """One frame: camera, light, look, and a list of things."""
    def __init__(s, t=0.):
        s.t = t; s.items = []; s.fx = []; s.lights = []; s.n = 1; s.cam()
        s.sky = (.34, .40, .62); s.ground = (.24, .24, .42); s.fogc = (.10, .16, .30); s.fog = (0, 0); s.rim = (0, 0, 1, 0); s.rimc = (1, 1, 1); s.shade = (1, 1, 1); s.ink = (.055, .05, .11); s.pen = 3.4; s.near = 3.2
        s.hatch = 1.; s.wet = 0.; s.mirror = False; s.ao = .28; s.grade = (1.06, 1., .07, 0); s.gain = (1, 1, 1); s.lift = (0, 0, 0); s.bloom = .9; s.vig = .22; s.fade = 0.; s.fadec = (0, 0, 0); s.shake = (0, 0); s.crt = 0.

    def cam(s, eye=(0, 1.5, 5), at=(0, 1, 0), fov=35, roll=0., shift=(0, 0)): s.eye = np.asarray(eye, 'f8'); s.at = np.asarray(at, 'f8'); s.fov = fov; s.roll = roll; s.shift = shift

    def put(s, m, M=None, tint=None, glow=0., bend=None, face=None, tex=None, kind=-1., cast=True, group=None, ref=(1, 0, 0), twist=0., clip=-1e9):
        """Adds a mesh. bend: four points (x, y, z, thickness). group: parts with the same group share their line ids."""
        U = np.zeros((10, 4), 'f4'); U[:3] = ID3 if M is None else np.asarray(M)[:3]; U[3, :3] = (1, 1, 1) if tint is None else sh.col(tint)
        if group is None: group = s.n; s.n += 1
        U[4] = group * 16., 0 if bend is None else 1, kind, glow
        if bend is not None: B = np.asarray(bend, 'f4'); U[5:9, :B.shape[1]] = B; U[9, :3] = ref; U[9, 3] = twist
        if bend is not None and np.asarray(bend).shape[1] == 3: U[5:9, 3] = 1
        s.items.append((m, U.tobytes(), None if face is None else np.asarray(face, 'f4').tobytes(), tex, cast, clip)); return group

    def group(s): s.n += 1; return s.n - 1

    def sun(s, d, c=(1, 1, 1), at=(0, 0, 0), size=12., shadow=True, gloss=60., depth=60.): s.lights.append(dict(t=0, d=norm(d), c=c, at=np.asarray(at, 'f8'), size=size, sh=shadow, g=gloss, depth=depth))
    def spot(s, p, at, c=(1, 1, 1), deg=50, soft=.1, range=12., shadow=True, gloss=60.): s.lights.append(dict(t=2, p=np.asarray(p, 'f8'), d=norm(np.subtract(at, p)), c=c, deg=deg, soft=soft, r=range, sh=shadow, g=gloss))
    def lamp(s, p, c=(1, 1, 1), range=4., gloss=60.): s.lights.append(dict(t=1, p=np.asarray(p, 'f8'), d=(0, -1, 0), c=c, r=range, sh=False, g=gloss))

    def air(s, m, M=None, c=(1, 1, 1), a=1., kind=0, p=(2., 0.), tex=None, solid=0.):
        U = np.zeros((10, 4), 'f4'); U[:3] = ID3 if M is None else np.asarray(M)[:3]; U[3, :3] = sh.col(c); U[4] = 0, 0, -1, solid
        s.fx.append((m, U.tobytes(), (kind, p[0], p[1] if len(p) > 1 else 0., a), tex))

    def facing(s, p, w, h=None, roll=0.):
        """A matrix for a card at p that faces the camera."""
        V = look(s.eye, s.at, s.roll)[:3, :3].T; M = np.eye(4); M[:3, :3] = V; M = M @ sh.rot('z', roll) @ sh.sc(w, h or w, 1); M[:3, 3] = p; return M


class Engine:
    def __init__(s, w=1920, h=1080, ss=2, ctx=None, share=None):
        s.w, s.h, s.ss = w, h, ss; s.ctx = c = ctx or (share.ctx if share else moderngl.create_standalone_context(require=430)); W, H = w * ss, h * ss; s.W, s.H = W, H
        src = lambda n: (SHADERS / f'{n}.glsl').read_text()
        if share: s.P = share.P; s.vb = share.vb; s.quads = share.quads; s.shadow = share.shadow
        else:
            v = src('vert'); s.P = {n: c.program(vertex_shader=v, fragment_shader=src(n)) for n in ('shape', 'flat', 'fx')}; s.P['dark'] = c.program(vertex_shader=v, fragment_shader='#version 430\nin vec3 vN,vC,vW,vR; flat in float vI; flat in float vK; flat in float vG; void main(){}')
            for n in ('light', 'ao', 'ink', 'post'): s.P[n] = c.program(vertex_shader=QUADV, fragment_shader=src(n))
            q = c.buffer(np.array([-1, -1, 1, -1, -1, 1, 1, 1], 'f4').tobytes()); s.quads = {n: c.vertex_array(s.P[n], [(q, '2f', 'in_p')]) for n in ('light', 'ao', 'ink', 'post')}
            s.vb = {}; s.shadow = []
            for i in range(4): t = c.depth_texture((2048, 2048)); t.compare_func = ''; t.repeat_x = t.repeat_y = False; t.filter = (moderngl.NEAREST,) * 2; s.shadow.append((t, c.framebuffer(depth_attachment=t)))
        T = lambda w, h, n=4, d='f2', f=moderngl.LINEAR: s.tex(w, h, n, d, f)
        N = moderngl.NEAREST
        s.g = [T(W, H, 4, 'f1', N), T(W, H, 4, 'f2', N), T(W, H, 4, 'f4', N), T(W, H, 4, 'f2', N)]; s.gf = c.framebuffer(s.g, c.depth_renderbuffer((W, H)))
        s.lt = [T(W, H), T(W, H)]; s.lf = c.framebuffer(s.lt); s.it = [T(W, H), T(W, H)]; s.if_ = c.framebuffer(s.it)
        s.aot = [T(W // 2, H // 2, 1), T(W // 2, H // 2, 1)]; s.aof = [c.framebuffer([t]) for t in s.aot]
        s.mt = T(w // 2, h // 2); s.mf = c.framebuffer([s.mt], c.depth_renderbuffer((w // 2, h // 2)))
        s.ft = [T(w, h), T(w, h)]; s.ff = c.framebuffer(s.ft); s.f0 = [c.framebuffer([t]) for t in s.ft]
        s.bt = [T(w // 4, h // 4), T(w // 4, h // 4), T(w // 16, h // 16), T(w // 16, h // 16)]; s.bf = [c.framebuffer([t]) for t in s.bt]; s.bs = T(w // 4, h // 4); s.bsf = c.framebuffer([s.bs])
        s.out = T(w, h, 4, 'f1'); s.of = c.framebuffer([s.out])

    def tex(s, w, h, n, d, f): t = s.ctx.texture((w, h), n, dtype=d); t.filter = (f, f); t.repeat_x = t.repeat_y = False; return t

    def picture(s, im, repeat=False):
        """A texture from a PIL image or an array."""
        a = np.asarray(im.convert('RGBA') if hasattr(im, 'convert') else im); t = s.ctx.texture((a.shape[1], a.shape[0]), 4, a.astype('u1').tobytes()); t.build_mipmaps(); t.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR); t.anisotropy = 8; t.repeat_x = t.repeat_y = repeat; return t

    def vao(s, m, prog):
        e = s.vb.get(id(m))
        if e is None or e['m'] is not m:
            a = np.concatenate([m['P'], m['N'], m['C'], m['I'][:, None], m['K'][:, None], m['R']], 1).astype('f4'); e = s.vb[id(m)] = dict(m=m, b=s.ctx.buffer(a.tobytes()), i=s.ctx.buffer(m['F'].astype('i4').tobytes()), v={})
        if prog not in e['v']:
            e['v'][prog] = s.ctx.vertex_array(s.P[prog], [(e['b'], '3f 3f 3f 2f 3f', 'in_pos', 'in_nrm', 'in_col', 'in_ik', 'in_rest')], e['i'], skip_errors=True)
        return e['v'][prog]

    def renew(s, m):
        """Sends a changed mesh to the card again."""
        e = s.vb.get(id(m))
        if e and e['m'] is m: e['b'].write(np.concatenate([m['P'], m['N'], m['C'], m['I'][:, None], m['K'][:, None], m['R']], 1).astype('f4').tobytes())

    def set(s, p, **k):
        P = s.P[p]
        for n, v in k.items():
            if n in P: 
                if isinstance(v, np.ndarray): P[n].write(v.astype('f4').tobytes())
                else: P[n].value = v

    def draw(s, prog, items, casters=False):
        P = s.P[prog]; U = P['U']; F = P['F'] if 'F' in P else None; hp = P['hasPic'] if 'hasPic' in P else None; cl = P['clipY'] if 'clipY' in P else None; last = lc = None
        for m, u, f, tex, cast, clip in items:
            if casters and not cast: continue
            U.write(u)
            if F is not None and f: F.write(f)
            if hp is not None:
                if tex is not None: tex.use(9)
                if (tex is not None) != last: last = tex is not None; hp.value = int(last)
            if cl is not None and clip != lc: cl.value = clip; lc = clip
            s.vao(m, prog).render()

    def full(s, prog, fbo, **k): fbo.use(); s.set(prog, **k); s.quads[prog].render(moderngl.TRIANGLE_STRIP)

    def render(s, S, read=True):
        c = s.ctx; asp = s.w / s.h; V = look(S.eye, S.at, S.roll); PJ = persp(S.fov, asp, shift=S.shift); VP = PJ @ V; tf = float(np.tan(np.radians(S.fov) / 2)); eye = tuple(map(float, S.eye))
        for n in ('shape', 'flat', 'fx'):
            if 'pic' in s.P[n]: s.P[n]['pic'].value = 9
        c.enable(moderngl.DEPTH_TEST); c.disable(moderngl.BLEND); c.disable(moderngl.CULL_FACE)
        # shadows
        Lm = np.zeros((4, 4, 4), 'f4'); k = 0; L = S.lights[:8]; Lp = np.zeros((8, 4), 'f4'); Ld = np.zeros((8, 4), 'f4'); Lc = np.zeros((8, 4), 'f4'); La = np.zeros((8, 4), 'f4')
        for i, l in enumerate(L):
            Ld[i, :3] = l['d']; Lc[i, :3] = l['c']; Lc[i, 3] = l['g']; La[i] = 0, 1, 1, -1
            if l['t']: Lp[i] = *l['p'], l['t']; La[i, 2] = l['r']
            if l['t'] == 2: La[i, :2] = np.cos(np.radians(l['deg'] / 2)), np.cos(np.radians(l['deg'] / 2 * (1 - l['soft'])))
            if l['sh'] and k < 4:
                if l['t'] == 0: vp = ortho(l['size'], l['size'], 0, l['depth']) @ look(l['at'] - l['d'] * l['depth'] / 2, l['at'])
                else: vp = persp(min(l['deg'] + 4, 150), 1, .08, l['r'] * 1.5) @ look(l['p'], l['p'] + l['d'])
                f = s.shadow[k][1]; f.use(); f.clear(depth=1.); s.P['dark']['VP'].write(vp.T.astype('f4').tobytes()); s.draw('dark', S.items, True); Lm[k] = vp.T; La[i, 3] = k; k += 1
        # the floor's mirror
        if S.mirror:
            R = np.diag([1., -1, 1, 1]); s.mf.use(); s.mf.clear(*S.fogc, 1, depth=1.); key = L[0] if L else dict(d=(0, -1, 0), c=(1, 1, 1)); s.P['flat']['VP'].write((VP @ R).T.astype('f4').tobytes())
            s.set('flat', key=tuple(-np.asarray(key['d'])), keyc=tuple(key['c']), sky=tuple(S.sky), ground=tuple(S.ground)); s.draw('flat', S.items)
        # shapes
        s.gf.use(); s.gf.clear(0, 0, 0, 0, depth=1.); s.P['shape']['VP'].write(VP.T.astype('f4').tobytes()); s.set('shape', eye=eye); s.P['shape']['clipY'].value = -1e9; s.draw('shape', S.items)
        c.disable(moderngl.DEPTH_TEST)
        for i, t in enumerate(s.g): t.use(i)
        s.full('ao', s.aof[0], g1=1, g2=2, eye=eye, rad=S.ao, aspect=asp, tanf=tf)
        s.aot[0].use(10); s.full('post', s.aof[1], a=10, mode=1, dir=(1.2 / (s.W // 2) / 2, 0.)); s.aot[1].use(10); s.full('post', s.aof[0], a=10, mode=1, dir=(0., 1.2 / (s.H // 2) / 2))
        s.aot[0].use(4); s.mt.use(5)
        for i in range(4): s.shadow[i][0].use(11 + i)
        s.full('light', s.lf, g0=0, g1=1, g2=2, g3=3, ao=4, mir=5, s0=11, s1=12, s2=13, s3=14, eye=eye, sky=tuple(S.sky), ground=tuple(S.ground), fogc=tuple(S.fogc), fog=tuple(S.fog), rim=(*norm(S.rim[:3]), S.rim[3]), rimc=tuple(S.rimc), shade=tuple(S.shade),
               nL=len(L), Lp=Lp, Ld=Ld, Lc=Lc, La=La, Lm=Lm, hatch=float(S.hatch), wet=float(S.wet if S.mirror else 0), time=float(S.t), pxang=2 * tf / s.h)
        s.lt[0].use(6); s.lt[1].use(7)
        s.full('ink', s.if_, col=6, glow=7, g0=0, g1=1, g2=2, eye=eye, inkc=tuple(S.ink), fogc=tuple(S.fogc), res=(float(s.W), float(s.H)), pen=float(S.pen * s.ss / 2 * s.h / 1080), time=float(S.t), near=float(S.near))
        for a in (0, 1): s.it[a].use(10); s.full('post', s.f0[a], a=10, mode=0, px=(1 / s.W, 1 / s.H))
        # air
        if S.fx:
            s.ff.use(); c.enable(moderngl.BLEND); c.blend_func = moderngl.ONE, moderngl.ONE_MINUS_SRC_ALPHA; s.P['fx']['VP'].write(VP.T.astype('f4').tobytes()); s.set('fx', eye=eye, g2=2, res=(float(s.w), float(s.h)), time=float(S.t)); P = s.P['fx']
            for m, u, X, tex in S.fx:
                P['U'].write(u); P['X'].value = tuple(map(float, X)); P['hasPic'].value = int(tex is not None)
                if tex is not None: tex.use(9)
                s.vao(m, 'fx').render()
            c.disable(moderngl.BLEND)
        # glow
        bt, bf = s.bt, s.bf; s.ft[1].use(10); s.full('post', bf[0], a=10, mode=0, px=(1 / s.w, 1 / s.h)); 
        for i, r in ((0, 1.6), (2, 1.5)):
            if i == 2: bt[0].use(10); s.full('post', bf[2], a=10, mode=0, px=(1 / (s.w // 4), 1 / (s.h // 4)))
            bt[i].use(10); s.full('post', bf[i + 1], a=10, mode=1, dir=(r / bt[i].width, 0.)); bt[i + 1].use(10); s.full('post', bf[i], a=10, mode=1, dir=(0., r / bt[i].height))
        s.bsf.use(); s.bsf.clear(); c.enable(moderngl.BLEND); c.blend_func = moderngl.ONE, moderngl.ONE
        for i in (0, 2): bt[i].use(10); s.full('post', s.bsf, a=10, mode=2)
        c.disable(moderngl.BLEND); s.ft[0].use(6); s.bs.use(7)
        s.full('post', s.of, a=6, b=7, mode=3, grade=tuple(map(float, S.grade)), gain=tuple(S.gain), lift=tuple(S.lift), time=float(S.t), bloom=float(S.bloom), vig=float(S.vig), fade=float(S.fade), fadec=tuple(S.fadec), shake=tuple(S.shake), crt=float(S.crt))
        if read: return np.frombuffer(s.of.read(components=3), 'u1').reshape(s.h, s.w, 3)[::-1]
        return s.out
