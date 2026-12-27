"""The house: a row of four windows with wooden lattices, and the frost on their panes. python lattice.py -> build/wood.npy, build/frost.npy
Window 0 is the calendar: five panes by three, the middle three made one. The others lie to its left, 2160 units apart."""
import math
from pathlib import Path
import cv2, moderngl, numpy as np
HERE = Path(__file__).resolve().parent; STEP = 2160; X0, Y0, X1, Y1 = -7680, -700, 1200, 700; PX = 2      # frost has two texels a unit
def pane(i):
    """The middle of a zodiac pane, clockwise from the top: rat, ox, tiger ..."""
    c, r = [(2, 0), (3, 0), (4, 0), (4, 1), (4, 2), (3, 2), (2, 2), (1, 2), (0, 2), (0, 1), (0, 0), (1, 0)][i]; return -768 + 384 * c, -360 + 360 * r
def bars(n):
    """Lines (x0, y0, x1, y1, half width) of window n, around its middle."""
    B = [(-960, -540, 960, -540, 30), (-960, 540, 960, 540, 30), (-960, -540, -960, 540, 30), (960, -540, 960, 540, 30)]; w = 11; q = 7
    if n == 0:
        B += [(-960, y, 960, y, w) for y in (-180, 180)] + [(x, a, x, b, w) for x in (-576, 576) for a, b in ((-540, 540),)] + [(x, a, x, b, w) for x in (-192, 192) for a, b in ((-540, -180), (180, 540))]
        for sx in (-1, 1):
            for sy in (-1, 1): B += [(sx * 576, sy * 128, sx * 516, sy * 128, q), (sx * 516, sy * 128, sx * 516, sy * 180, q)]
    if n == 1:      # steps: rectangles inside one another
        for k, (a, b) in enumerate(((800, 420), (520, 230))): B += [(-a, -b, a, -b, w), (-a, b, a, b, w), (-a, -b, -a, b, w), (a, -b, a, b, w)]
        B += [(x, s * 420, x, s * 540, q) for x in (-400, 0, 400) for s in (-1, 1)] + [(s * 800, y, s * 960, y, q) for y in (-160, 160) for s in (-1, 1)] + [(x, s * 230, x, s * 420, q) for x in (-260, 260) for s in (-1, 1)] + [(s * 520, 0, s * 800, 0, q) for s in (-1, 1)]
    if n == 2:      # cracked ice
        r = np.random.default_rng(12); P = np.c_[r.uniform(-1300, 1300, 60), r.uniform(-800, 800, 60)]
        for _ in range(6):
            g = np.stack(np.meshgrid(np.arange(-1300, 1301, 25), np.arange(-800, 801, 25)), -1).reshape(-1, 2); o = ((g[:, None] - P[None]) ** 2).sum(-1).argmin(1); P = np.array([lerp_(P[i], g[o == i].mean(0) if (o == i).any() else P[i], .55) for i in range(len(P))])
        sd = cv2.Subdiv2D((-2000, -2000, 4000, 4000)); [sd.insert((float(x), float(y))) for x, y in P]; F, _ = sd.getVoronoiFacetList([])
        for f in F:
            for a, b in zip(f, np.roll(f, -1, 0)):
                if max(abs(a[0]), abs(b[0])) < 1500: B.append((*a, *b, q + 1))
    if n == 3:      # lantern pattern: one large pane with a border of small ones
        B += [(-960, y, 960, y, w) for y in (-380, 380)] + [(x, -540, x, 540, w) for x in (-740, 740)] + [(x, s * 380, x, s * 540, q) for x in (-500, -250, 0, 250, 500) for s in (-1, 1)] + [(s * 740, y, s * 960, y, q) for y in (-190, 0, 190) for s in (-1, 1)]
    return B
lerp_ = lambda a, b, u: a + (b - a) * u
def wood():
    """Signed distance to the nearest edge of the wood, positive inside it, one texel for two units."""
    k = 2; W, H = (X1 - X0) * k // 2, (Y1 - Y0) * k // 2; k = 1; m = np.zeros((Y1 - Y0, X1 - X0), 'u1')
    for n in range(4):
        cx = -STEP * n; m[:, max(cx - 1080 - X0, 0):cx + 1080 - X0] = 255; m[-510 - Y0:510 - Y0, cx - 930 - X0:cx + 930 - X0] = 0
        c = np.zeros_like(m)
        for x0, y0, x1, y1, w in bars(n): u = np.array([x1 - x0, y1 - y0], 'f8'); u /= np.linalg.norm(u); v = np.array([-u[1], u[0]]) * w; u = u * w; p = np.array([[x0, y0] - u - v, [x1, y1] + u - v, [x1, y1] + u + v, [x0, y0] - u + v]) + [cx - X0, -Y0]; cv2.fillPoly(c, [np.round(p * 16).astype('i4')], 255, cv2.LINE_8, 4)
        c[:, :max(cx - 1000 - X0, 0)] = 0; c[:, cx + 1000 - X0:] = 0; m |= c
    d = cv2.distanceTransform(m, cv2.DIST_L2, 5) - cv2.distanceTransform(255 - m, cv2.DIST_L2, 5); return cv2.resize(d, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA).astype('f2')
def silhouette(names_and_places, w, h, k, cx, cy, r):
    """A mask of paper figures, r units wider than they are."""
    import skia; from zodiac import CAST; from paper import Sheet, circ
    a = np.zeros((h, w, 4), 'u1'); sf = skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(w, h, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType), a); c = sf.getCanvas(); c.scale(k, k); c.translate(cx, cy); b = Sheet(c)
    for f in names_and_places: f(b)
    sf.flushAndSubmit(); m = cv2.morphologyEx(a[..., 3], cv2.MORPH_CLOSE, np.ones((13, 13), 'u1')); return cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * round(r * k) + 1,) * 2)) > 90
GAP = (-384 + 6, 360 + 22, .86)      # where the Goat belongs, and its size
def prints(n):
    """Hoofprints of somebody leaving to the left, in units around the middle of window n."""
    P = [] ; x = -470. if n == 0 else 1000.; y = 470. if n == 0 else 150.
    if n == 0: path = [(-430, 498), (-610, 470), (-800, 400), (-900, 230), (-1000, 150)]
    elif n == 1: path = [(1000, 150), (700, 60), (300, -40), (-200, 60), (-700, 130), (-1000, 40)]
    elif n == 2: path = [(1000, 40), (600, 120), (100, 30), (-400, -60), (-1000, 60)]
    else: path = [(1000, 60), (760, 160), (560, 250)]
    from paper import curve
    L = sum(math.dist(a, b) for a, b in zip(path, path[1:])); X, T = curve(path, int(L / 46)); return [(x + 13 * (-1) ** i * -t[1], y + 13 * (-1) ** i * t[0], math.atan2(t[1], t[0])) for i, ((x, y), t) in enumerate(zip(X, T))]
def hoofprint(b, x, y, a):
    from paper import drop
    with b.push(x, y, a): [b.part(drop(13, s * 4.6, -25, 9.5, 0)) for s in (-1, 1)]
CS = '''#version 430
layout(local_size_x=16,local_size_y=16) in;
layout(rg32f,binding=0) uniform image2D S; layout(rgba32f,binding=1) uniform image2D A; layout(r32f,binding=2) uniform image2D Q; layout(rg32f,binding=3) uniform image2D O; layout(rg32f,binding=4) readonly uniform image2D C; layout(r32f,binding=5) uniform image2D Z;
uniform int pass,stepn; uniform float dt,eps,dl,K,noi; const float dx=.03,J=6.,tau=.0003,al=.9,ga=10.; ivec2 N; ivec2 w(ivec2 p){ return clamp(p,ivec2(0),N-1); }
float h(vec3 q){ q=fract(q*.1031); q+=dot(q,q.zyx+31.32); return fract((q.x+q.y)*q.z); }
void main(){ N=imageSize(S); ivec2 p=ivec2(gl_GlobalInvocationID.xy); if(any(greaterThanEqual(p,N))) return; vec2 c=imageLoad(S,p).rg,e=imageLoad(S,w(p+ivec2(1,0))).rg,v=imageLoad(S,w(p-ivec2(1,0))).rg,n=imageLoad(S,w(p+ivec2(0,1))).rg,s=imageLoad(S,w(p-ivec2(0,1))).rg;
 if(pass==0){ vec2 g=vec2(e.r-v.r,n.r-s.r)/(2.*dx); float th=length(g)>1e-6?atan(g.y,g.x)-imageLoad(Q,p).r:0.; float E=eps*(1.+dl*cos(J*th)),D=-eps*dl*J*sin(J*th); imageStore(A,p,vec4(E*D*g.x,E*D*g.y,E*E,0.)); return; }
 vec4 ae=imageLoad(A,w(p+ivec2(1,0))),aw=imageLoad(A,w(p-ivec2(1,0))),an=imageLoad(A,w(p+ivec2(0,1))),as=imageLoad(A,w(p-ivec2(0,1))),a0=imageLoad(A,p); vec2 cd=imageLoad(C,p).rg;
 float lap=(e.r+v.r+n.r+s.r-4.*c.r)/(dx*dx); float div=a0.z*lap+((ae.z-aw.z)*(e.r-v.r)+(an.z-as.z)*(n.r-s.r))/(4.*dx*dx); float cr=(an.x-as.x)/(2.*dx)-(ae.y-aw.y)/(2.*dx);
 float m=al/3.14159265*atan(ga*(cd.x-c.g))-(1.-cd.x)*.30; float r=c.r*(1.-c.r); float dp=(div+cr+r*(c.r-.5+m)+noi*r*(h(vec3(p,stepn%977))-.5))/tau*dt; float f=clamp(c.r+dp,0.,1.)*cd.y; dp=f-c.r;
 float T=c.g+dt*(e.g+v.g+n.g+s.g-4.*c.g)/(dx*dx)+K*dp; imageStore(O,p,vec4(f,T,0,0));
 if(f>.5&&imageLoad(Z,p).r==0.) imageStore(Z,p,vec4(float(stepn)));
 if(c.r<.02){ float b=0.,q=0.; for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){ ivec2 k=w(p+ivec2(x,y)); float u=imageLoad(S,k).r; if(u>b){ b=u; q=imageLoad(Q,k).r; } } if(b>.02) imageStore(Q,p,vec4(q+(h(vec3(p,3.))-.47)*.012)); } }'''
def frost(n, steps=7500):
    """Dendrites (Kobayashi 1993) that start at the wood and grow until the glass is no longer cold enough. Each crystal has its own direction, which drifts, so that ferns bend."""
    w, h = 1920 * PX, 1080 * PX; g = moderngl.create_standalone_context(require=430); cs = g.compute_shader(CS); r = np.random.default_rng(5 + n)
    d = cv2.resize(np.load(HERE / 'build/wood.npy').astype('f4')[(-540 - Y0) // 2:(540 - Y0) // 2, (-STEP * n - 960 - X0) // 2:(-STEP * n + 960 - X0) // 2], (w, h)); far = -d
    lo = cv2.resize(r.normal(0, 1, (7, 12)).astype('f4'), (w, h), interpolation=cv2.INTER_CUBIC); lo2 = cv2.resize(r.normal(0, 1, (28, 48)).astype('f4'), (w, h), interpolation=cv2.INTER_CUBIC); cold = 1.02 - np.clip((far - 46 - 26 * lo - 9 * lo2) / 105, 0, 1) * .52; keep = np.ones((h, w), 'f4')
    if n == 0:
        from zodiac import goat; x, y, k = GAP; yy, xx = np.mgrid[0:h, 0:w].astype('f4') / PX; cell = np.maximum(abs(xx - 960 + 384) - 150, abs(yy - 540 - 360) - 140); cold = np.maximum(cold, 1.02 - np.clip(cell / 60, 0, 1) * .5)
        mid = np.maximum(abs(xx - 960) - 400, abs(yy - 540) - 40); cold = np.minimum(cold, .52 + np.clip(mid / 120, 0, 1) * .5)      # the wide pane stays clear enough for a title
        def f(b):
            with b.figure(2, x, y, 0, k): goat(b)
        keep[silhouette([f], w, h, PX, 960, 540, 5)] = 0
    keep[silhouette([lambda b: [hoofprint(b, *p) for p in prints(n)]], w, h, PX, 960, 540, .5)] = 0; keep[d > 1] = 0
    phi = np.zeros((h, w), 'f4'); th = np.zeros((h, w), 'f4'); edge = np.argwhere((far > 1.5) & (far < 3.5) & (cv2.resize(r.random((h // 8, w // 8)).astype('f4'), (w, h), interpolation=cv2.INTER_NEAREST) < .05)); pick = edge[r.choice(len(edge), min(len(edge) // 22, 1100), False)]
    inner = np.argwhere((cold > .96) & (far > 8)); pick = np.vstack([pick, inner[r.choice(len(inner), 90, False)]])
    for y, x in pick: a = r.random() * math.tau / 6; cv2.circle(phi, (int(x), int(y)), 3, 1., -1); cv2.circle(th, (int(x), int(y)), 12, float(a), -1)
    phi *= keep; tx = lambda a, c: g.texture((w, h), c, a.astype('f4').tobytes(), dtype='f4'); S = [tx(np.dstack([phi, np.zeros_like(phi)]), 2), tx(np.zeros((h, w, 2)), 2)]; A = tx(np.zeros((h, w, 4)), 4); Q = tx(th, 1); C = tx(np.dstack([cold, keep]), 2); Z = tx((phi > .5) * 1., 1); A.bind_to_image(1); Q.bind_to_image(2); C.bind_to_image(4, write=False); Z.bind_to_image(5); [cs[k].__setattr__('value', v) for k, v in dict(dt=2e-4, eps=.0062, dl=.065, K=1.58, noi=.6).items()]
    for i in range(steps):
        S[i % 2].bind_to_image(0); S[1 - i % 2].bind_to_image(3); cs['stepn'].value = i + 1
        for p in (0, 1): cs['pass'].value = p; cs.run(w // 16 + 1, h // 16 + 1); g.memory_barrier()
        if i % 50 == 0: g.finish()
    s = np.frombuffer(S[steps % 2].read(), 'f4').reshape(h, w, 2); z = np.frombuffer(Z.read(), 'f4').reshape(h, w); f = s[..., 0]; rib = np.sqrt(np.clip(cv2.distanceTransform(np.uint8(f > .5), cv2.DIST_L2, 5) / 11, 0, 1))      # crystals are thickest along their middle
    # the thinnest frost: a grain of tiny crystals wherever the glass is cold, which the ferns have not used up
    fine = cv2.GaussianBlur(r.normal(0, 1, (h, w)).astype('f4'), (0, 0), 1.3); fine = np.clip(.5 + fine / fine.std() * .22, 0, 1) * np.clip((cold - .62) / .34, 0, 1) * keep; soft = cv2.GaussianBlur(keep, (0, 0), 1.2)
    print('window', n, 'covered', round(float((f > .5).mean()), 3), flush=True); return np.uint8(np.dstack([f * 255, rib * f * 255, fine * soft * 255, z / steps * 255]))
if __name__ == '__main__':
    import sys
    (HERE / 'build').mkdir(exist_ok=True)
    if not (HERE / 'build/wood.npy').exists() or 'wood' in sys.argv: np.save(HERE / 'build/wood.npy', wood()); print('wood', np.load(HERE / 'build/wood.npy').shape, flush=True)
    for n in ([int(a) for a in sys.argv[1:] if a.isdigit()] or range(4)):
        if len(sys.argv) > 1 or not (HERE / f'build/frost{n}.npy').exists(): np.save(HERE / f'build/frost{n}.npy', frost(n))
