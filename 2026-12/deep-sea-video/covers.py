"""The four covers: the duck, and what he doesn't know. python covers.py"""
import sys
from dive import *
WANT = lambda k: k in (sys.argv[1:] or [k])     # python covers.py 4x3 3x4 draws only those
FSX = '#version 330\nin vec2 uv; out vec4 o; '
def scene(tall, asp=None):
    """Not a moment of the film: the whole column of water at a glance."""
    S = Sea((0, 0, 0), (0, 0), 30.); S.T = 2.; S.sun = np.array([.0, .0, .0]); S.fog = .012; asp = asp or (1080 / 1920 if tall else 16 / 9); h_ = 10 / F; X = h_ * asp
    P = (lambda x, y: A(x * X, y * h_, -10.)); S.lamp = 0.; S.light(P(.1, .82) + A(0, 2.4, 2.6), (3.2, 3., 2.6)); k = 1.15 if tall else .92
    def lit(fn, g):         # drawn as if a lamp stood next to them
        n = len(S.solid); fn(); S.solid[n:] = [(np.concatenate([X[:, :9], X[:, 6:9] * (g * (.55 + .45 * np.clip(X[:, 4:5] * .8 + X[:, 5:6] * .4 + .1, -1, 1)))], 1).astype('f4'), I, gl) for X, I, gl in S.solid[n:]]
    S.at(P(0 if tall else .52, .66 if tall else .62), 1.35 if tall else 1.5, rot(-.45)); lit(lambda: duck(S, 1.), 1.5)
    S.at(P(-.60 if tall else .36, .02 if tall else .10), k * .85); jelly(S, .75, 1., rgb('4a90ff'), rgb('58b4ff'), ring=1.1, tent=12, seed=1); S.at(P(.62 if tall else .82, -.02 if tall else .02), k * .85, rot(0, 0, .2)); comb(S, .7, 1.4)
    S.at(P(-.22 if tall else .42, -.34 if tall else -.60), (2.5 if tall else 2.3), rot(-.42)); lit(lambda: angler(S, 1., .45, .7), .16)
    S.at(P(.12 if tall else -.60, -.76 if tall else -.74), 2.9 if tall else 2.6, rot(pi + .80) if tall else rot(-.6)); lit(lambda: snailfish(S, 1.), 1.5); z = r_(9).random((700, 3)); S.at((0, 0, 0)); y = 1.1 - 2.2 * z[:, 1]; S.dots(np.stack([(z[:, 0] * 2 - 1) * X * 1.1, y * h_, -8.6 - 4 * z[:, 2]], 1), rgb('cfe4ee'), .022, .4 * np.clip(.1 - y, .0, 1)); return S
def cover(tall, size=None):
    w_, h_ = size or ((1080, 1920) if tall else (1920, 1080)); st = Stage(w_, h_); W_L = .60 if tall else .56; st.pb = st.g.program(vertex_shader=VQ, fragment_shader=FSX + 'uniform float asp; float n(vec2 p){ return fract(sin(dot(floor(p),vec2(12.9,78.2)))*43758.5); } void main(){ float y=uv.y*2.-1.; float wl=%f+.012*sin(uv.x*17.)+.006*sin(uv.x*41.); vec3 sky=mix(vec3(.95,.84,.70),vec3(.24,.52,.80),clamp((y-wl)*2.4,0.,1.)); float d=(wl-y)/(wl+1.); vec3 w=mix(mix(vec3(.02,.36,.48),vec3(.005,.10,.34),smoothstep(0.,.30,d)),vec3(.0,.003,.010),smoothstep(.22,.62,d)); vec3 c=y>wl?sky:w; c=mix(c,vec3(.8,.95,.97),exp(-abs(y-wl)*160.)*.7); o=vec4(c,1.); }' % W_L); st.q[st.pb] = st.g.vertex_array(st.pb, []); return np.ascontiguousarray(st.draw([scene(tall, w_ / h_)])[..., :3])
def words(im, L, box):
    a = np.dstack([im, np.full(im.shape[:2], 255, 'u1')]); z = im.shape[0] / 1080
    def f(cv): [T(cv, tx, x / z, y / z, s / z, ft, (*c_, 255), an) for tx, x, y, s, ft, c_, an in L]
    paint(a, f, (0, 0, im.shape[1] / z, 1080)); return a[..., :3]
if __name__ == '__main__':
    wh, bl = (255, 255, 255), (150, 220, 240); en, zh = ('Saira', None), ('NotoSansSC', 380)
    if WANT('4x3'): a = words(cover(False, (1440, 1080)), [('Eleven', 78, 440, 164, en, wh, 'l'), ('Kilometres Down', 78, 572, 108, en, wh, 'l'), ('一万一千米', 84, 680, 80, zh, bl, 'l'), ('10 898 m', 1376, 1022, 84, ('SairaThin', None), wh, 'r')], None); Image.fromarray(np.ascontiguousarray(a)).save(HERE / 'out/cover-4x3.jpg', quality=94, subsampling=0)
    if WANT('3x4'): a = words(cover(True, (1080, 1440)), [('Eleven', 540, 484, 168, en, wh, 'm'), ('Kilometres Down', 540, 606, 118, en, wh, 'm'), ('一万一千米', 540, 700, 80, zh, bl, 'm'), ('10 898 m', 1020, 1392, 80, ('SairaThin', None), wh, 'r')], None); Image.fromarray(np.ascontiguousarray(a)).save(HERE / 'out/cover-3x4.jpg', quality=94, subsampling=0)
    if not WANT('16x9') and not WANT('9x16'): sys.exit()
    a = words(cover(False), [('Eleven', 110, 450, 190, en, wh, 'l'), ('Kilometres Down', 110, 610, 150, en, wh, 'l'), ('一万一千米', 116, 735, 96, zh, bl, 'l'), ('10 898 m', 1840, 1020, 92, ('SairaThin', None), wh, 'r')], None); Image.fromarray(np.ascontiguousarray(a)).save(HERE / 'out/cover.jpg', quality=94, subsampling=0)
    a = words(cover(True), [('Eleven', 540, 640, 190, en, wh, 'm'), ('Kilometres Down', 540, 780, 128, en, wh, 'm'), ('一万一千米', 540, 890, 92, zh, bl, 'm'), ('10 898 m', 1010, 1860, 92, ('SairaThin', None), wh, 'r')], None); Image.fromarray(np.ascontiguousarray(a)).save(HERE / 'out/cover-vertical.jpg', quality=94, subsampling=0)
