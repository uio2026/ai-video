"""The pictures that Blender takes of the eggs: python studio.py [name ...] takes what is missing (all, or the names that begin so).
Each one becomes build/studio/NAME.npz with the light (c), the distance (z) and the way from the room to the picture (m)."""
import json, math, os, shutil, subprocess as sp, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; OUT = HERE / 'build/studio'
# the plaster behind each egg, and the sun, which goes from morning to evening while the film goes from 1418 to 1618: direction, height, strength, warmth
WALL = {1: '#d9694a', 2: '#e3c4b4', 3: '#7fa66a', 4: '#8fa3ad', 5: '#2f6b4f', 6: '#2c56a8', 7: '#dcb66a', 8: '#a89b90', 9: '#cf8f9d', 10: '#d8a92c', 11: '#9fc7bb', 12: '#1d2a52', 13: '#7a4a2c'}
SUN = {i: (-62 + 9.6 * (i - 1), 24 + 30 * math.sin(math.pi * (i - .2) / 13.4), 3.4 - .9 * math.sin(math.pi * (i - .2) / 13.4) + (.5 if i > 11 else 0), (1. if i == 1 else .25 + .75 * max(i - 8, 0) / 5 if i > 7 else .9 - .1 * i)) for i in range(1, 14)}
BIG = (2560, 1440); NEAR = dict(az=0, el=5, d=.47, lens=95, to=(-.026, 0, .019), f=14.)
CAMS = {1: NEAR, 2: NEAR, 3: dict(az=4, el=24, d=.47, lens=92, to=(-.004, 0, .010), f=14.), 4: dict(NEAR, d=.50, to=(-.030, .02, .062), el=3), 5: dict(NEAR, to=(-.032, 0, .020)), 6: NEAR, 7: dict(az=-4, el=17, d=.50, lens=85, to=(-.022, -.006, .012), f=14.), 8: NEAR, 9: dict(NEAR, d=.53, to=(-.030, 0, .028)), 10: dict(NEAR, d=.60, to=(-.022, 0, .032), el=9), 11: dict(az=4, el=18, d=.46, lens=95, to=(-.030, 0, .020), f=14.), 12: NEAR, 13: dict(NEAR, to=(-.026, 0, .012), el=7)}
TRAY = dict(az=-9, el=47, d=1.12, lens=82, to=(.0, -.012, .006), f=16.); S1 = dict(wall=WALL[1], sun=SUN[1])
LEAN = lambda u: 1.571 * min(max(u, 0), 1) ** 2.6
def wobble(u): return .16 * math.exp(-u * 2.6) * math.cos(u * 11.) if u < 2.2 else 0.
SHOTS = {
 'lie': dict(S1, lie=(0, 0, 66), cam=dict(az=0, el=6, d=.50, lens=95, to=(.022, 0, .016), f=12.), size=BIG, spp=160),
 **{f'e{i:02d}': dict(wall=WALL[i], sun=SUN[i], egg=i, turn={9: 10, 10: 20, 13: 118}.get(i, 0), cam=CAMS[i], size=BIG, spp=160) for i in range(1, 14)},
 'stand': dict(S1, egg=1, turn=0, cam=dict(az=0, el=4, d=.50, lens=95, to=(.022, 0, .022), f=12.), size=BIG, spp=160),
 **{f'b{n:02d}': dict(wall=WALL[max(n, 1)], sun=SUN[max(n, 1)], tray=n, cam=TRAY, size=BIG, spp=128) for n in (0, 1, 8, 10, 11, 12)},
 'b13': dict(wall=WALL[13], sun=SUN[13], tray=12, extra=True, cam=dict(TRAY, to=(.040, -.012, .006), d=1.34), size=BIG, spp=128),
 **{f'fall{i:02d}': dict(S1, lean=LEAN(i / 27), cam=dict(az=0, el=4, d=.50, lens=95, to=(.022, 0, .022), f=12.), spp=64) for i in range(28)},
 **{f'beat{i:02d}': dict(wall=WALL[11], sun=SUN[11], egg=11, beat=1. + .55 * math.sin(math.pi * i / 8) ** 2, cam=dict(az=3, el=26, d=.34, lens=95, to=(0, -.006, .034), f=11.), spp=72) for i in range(8)},
 **{f'bal{i:02d}': dict(S1, lean=wobble(i / 15), sky=.6, cam=dict(az=0, el=4, d=.50, lens=95, to=(-.022, 0, .022), f=12.), spp=64) for i in range(34)},
 'cov43': dict(S1, egg=1, cam=dict(az=0, el=5, d=.50, lens=72, to=(.0, 0, .036), f=14.), size=(1920, 1440), spp=200),
 'cov34': dict(S1, egg=1, cam=dict(az=0, el=5, d=.56, lens=72, to=(0, 0, .030), f=14.), size=(1440, 1920), spp=200),
 'cov916': dict(S1, egg=1, cam=dict(az=0, el=5, d=.62, lens=58, to=(0, 0, .030), f=14.), size=(1440, 2560), spp=200),
}
def blender(): return os.environ.get('BLENDER') or shutil.which('blender') or next((str(p) for d in ('/program', '/Program Files') for p in Path(d).glob('**/blender.exe')), None) or sys.exit('Blender 5 is needed on PATH or in the variable BLENDER')
def develop(f):
    import OpenEXR
    with OpenEXR.File(str(f.with_suffix('.exr')), separate_channels=True) as e: C = {k.split('.', 1)[1]: np.array(v.pixels) for p in e.parts for k, v in p.channels.items()}
    c = np.stack([C['Combined.' + k] for k in 'RGB'], -1); z = C['Depth.Z']
    np.savez(f.with_suffix('.npz'), c=c.astype('f2'), z=np.minimum(z, 60.).astype('f4'), m=np.array(json.loads(f.with_suffix('.json').read_text()))); f.with_suffix('.exr').unlink(); f.with_suffix('.json').unlink()
def jobs(names=()): return [dict(j, out=str(OUT / n)) for n, j in SHOTS.items() if (not names or any(n.startswith(x) for x in names)) and not (OUT / f'{n}.npz').exists()]
def take(J, show=False):
    if not J: return print('all pictures are there')
    OUT.mkdir(parents=True, exist_ok=True); q = OUT / f'jobs-{os.getpid()}.json'; q.write_text(json.dumps(J), 'utf8'); p = sp.Popen([blender(), '-b', '--factory-startup', '-P', 'studio.blend.py', '--', str(q)], cwd=HERE, stdout=sp.PIPE, stderr=sp.STDOUT, text=True, encoding='utf8', errors='replace'); tail = []
    for l in p.stdout:
        tail = (tail + [l])[-40:]
        if l.startswith('PIC'): print(l.strip(), flush=True); develop(OUT / l.split()[2])
    q.unlink(); assert p.wait() == 0 and not any('Traceback' in x for x in tail), ''.join(tail)
if __name__ == '__main__':
    if sys.argv[1:2] == ['try']:            # small and quick, to look at: build/check/eggs.jpg
        from PIL import Image
        o = OUT.parent / 'try'; o.mkdir(parents=True, exist_ok=True); J = [dict(j, out=str(o / n), size=(640, 360) if j.get('size', BIG) in (BIG, (1920, 1080)) else tuple(v // 4 for v in j['size']), spp=24) for n, j in SHOTS.items() if any(n.startswith(x) for x in sys.argv[2:])]; OUT = o; take(J); s = Image.new('RGB', (4 * 644, -(-len(J) // 4) * 364))
        for i, j in enumerate(J): c = np.load(j['out'] + '.npz')['c'].astype('f4'); c = np.clip(c * (1 + c * .10) / (1 + c * .30) * 1.19, 0, 1) ** (1 / 2.2) * 255; im = Image.fromarray(c.astype('u1')); im.thumbnail((640, 360)); s.paste(im, (i % 4 * 644, i // 4 * 364))
        (HERE / 'build/check').mkdir(exist_ok=True); s.save(HERE / 'build/check/eggs.jpg', quality=90); print('build/check/eggs.jpg')
    else: take(jobs(sys.argv[1:]))
