"""The covers: the bench, nearly finished, and the screw that is left over. python covers.py writes out/cover.jpg and out/cover-vertical.jpg."""
import subprocess, sys
from PIL import Image
import leaflet as T
NEW = next((k for k in sys.argv[1:] if k in ('4x3', '3x4')), None); TALL = 'tall' in sys.argv or NEW == '3x4'     # python covers.py 4x3 3x4 draws only those
if TALL: T.W, T.H = 1080, 1920
if NEW: T.W, T.H = {'4x3': (1440, 1080), '3x4': (1080, 1440)}[NEW]
import scenes_b as S
from leaflet import *


def draw():
    s = Scene(); ox = 0. if TALL else 1.97 if NEW else 2.15; oy = 0.; away = dict(back2=.62, post2=.72)
    B = S.bench(s, At(ox, oy, 0, .25), lambda n: away.get(n, 1.), wob=.05); u = 1.
    S.person(s, 'A', -.6, .1, 0, y=.33, at=B, **(S.SIT | dict(t=u, look=.45, mouth='o', brow=.8, nod=.05, L=(.55, 1.75, .5), R=(-.35, 1.35, .6), tilt=-.05)))
    S.person(s, 'B', .6, .1, 0, y=.33, at=B, **(S.SIT | dict(t=u, look=-.35, mouth='wry', brow=.8, nod=.18, tilt=-.05)))
    if NEW == '4x3': S.screw(s, At(-1.45, .72, 1.9, .5, .0, 1.05), 1.15); cam = Cam(0, 1.62, 0, 5.6, .15)
    elif NEW: S.screw(s, At(-.95, 1.0, 2.7, .6, .0, 1.05), 1.3); cam = Cam(0, 2.18, 0, 8.0, .15)
    elif TALL: S.screw(s, At(-.95, 1.0, 2.7, .6, .0, 1.05), 1.35); cam = Cam(0, 1.80, 0, 8.3, .15)
    else: S.screw(s, At(-1.55, .92, 1.9, .5, .0, 1.05), 1.15); cam = Cam(-.05, 1.66, 0, 5.1, .15)
    p = S.pic(s, cam)
    if NEW == '4x3': [p.text(w, 66, 196 + 103 * i, 90, 1, 'wide', INK, 0) for i, w in enumerate(('SOME', 'ASSEMBLY', 'REQUIRED'))]; p.text('需自行组装', 68, 540, 98, 1, 'zb', RED, 0); p.text('1×', 158, 905, 128, 1, 'head', RED)
    elif NEW: [p.text(w, 540, 178 + 118 * i, 112, 1, 'wide') for i, w in enumerate(('SOME', 'ASSEMBLY', 'REQUIRED'))]; p.text('需自行组装', 540, 1362, 124, 1, 'zb', RED); p.text('1×', 806, 1172, 150, 1, 'head', RED)
    elif TALL:
        [p.text(w, 540, 220 + 134 * i, 126, 1, 'wide') for i, w in enumerate(('SOME', 'ASSEMBLY', 'REQUIRED'))]; p.text('需自行组装', 540, 1800, 160, 1, 'zb', RED); p.text('1×', 850, 1470, 190, 1, 'head', RED)
    else:
        [p.text(w, 84, 216 + 130 * i, 120, 1, 'wide', INK, 0) for i, w in enumerate(('SOME', 'ASSEMBLY', 'REQUIRED'))]; p.text('需自行组装', 86, 630, 116, 1, 'zb', RED, 0); p.text('1×', 270, 930, 170, 1, 'head', RED)
    p.rect(22, 22, T.W - 44, T.H - 44, None, line=7, r=18); return p.im


if __name__ == '__main__':
    if len(sys.argv) > 2: [subprocess.run([sys.executable, __file__, k], check=True) for k in sys.argv[1:]]; sys.exit()
    out_ = f'out/cover-{NEW}.jpg' if NEW else 'out/cover-vertical.jpg' if TALL else 'out/cover.jpg'; im = Image.fromarray(draw()[..., [2, 1, 0]].copy()); im.save(T.HERE / out_, quality=94, subsampling=0); print(out_, im.size)
    if not TALL and not NEW: [subprocess.run([sys.executable, __file__, k], check=True) for k in ('tall', '4x3', '3x4')]
