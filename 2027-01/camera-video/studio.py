"""The pictures that Blender takes in the studio: python studio.py [name ...] takes what is missing (all, or the names that begin so).
Each one becomes build/studio/NAME.npz with the light (c), the distance (z) and the way from the room to the picture (m)."""
import json, math, os, shutil, subprocess as sp, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; OUT = HERE / 'build/studio'
BLUE, GREY, SUN, NIGHT = '#a9c6cf', '#b9bcbe', '#eeb02c', '#243447'
V = dict(az=38, el=12, d=3.35, lens=72, to=(.58, .03, .105))                       # where one stands to look into the box
IN = dict(az=47, el=9, d=2.3, lens=82, to=(1.02, .03, .165))                      # nearer, at the picture in the box
RB = dict(at=[0, 0], turn=0., gap=.13, step=.055)
BIG = (2560, 1440); LENS = [('box', dict(hole=.036)), ('barrel', {}), ('lens_glass', dict(r=.036, t=.026, at=[.682, 0, .195]))]
ROWS = [('load', dict(k='pocket_watch', at=[-.185, -.36, .083], turn=[-8, 0, 12], scale=2.4)), ('load', dict(k='wooden_stool_02', at=[.20, .95, 0], turn=[0, 0, 14], scale=1.25)), ('load', dict(k='Camera_01', names=['Camera_01'], at=[.20, .93, .2275], turn=[0, 0, 20], scale=1.5, sit=True))]
PHONE = dict(at=[.30, -.42, 0], lean=10., turn=-13.); SIDE = dict(az=13, el=7, d=3.45, lens=74, to=(.53, .0, .110))
WELLZ = .145
def charge(u, n=5, seed=4):
    """Where the electrons are: u from 0 to n fills the buckets, each to its own height; from n on they are handed on to the right."""
    from numpy.random import default_rng
    R = default_rng(seed); nx, ny, w = 8, 5, .11; P = []; fill = np.array([[4 + 18 * math.exp(-((i - 4.2) ** 2 / 5 + (j - 2.2) ** 2 / 2.4)) + 2 * R.random() for j in range(ny)] for i in range(nx)]); hop = max(u - n, 0.); k = int(hop); f = hop - k; g = f * f * (3 - 2 * f)
    for i in range(nx):
        for j in range(ny):
            m = int(round(fill[i, j] * min(u / n, 1.))); S = default_rng(100 + i * 9 + j)
            for e in range(m):
                a, b, c = S.uniform(-.020, .020), S.uniform(-.020, .020), -.072 + .0165 * (e // 5) + S.uniform(0, .004); x = i + k + g + (S.uniform(-.03, .03) if 0 < f < 1 else 0); z = c + (.062 - c) * 4 * g * (1 - g) if f else c
                if x < nx - .2: P.append([(x - nx / 2 + .5) * w + a, (j - ny / 2 + .5) * w + b, z + WELLZ])
    return P or [[0, 0, -9]]
WELL = dict(az=32, el=33, d=2.55, lens=78, to=(.02, -.10, .02))
SHOTS = {
 'empty': dict(boots=None, cam=dict(az=20, el=10, d=3.1, to=(0, 0, .2))),
 'kit': dict(boots=None, things=[('box', dict(hole=.036)), ('barrel', dict(at=[.36, -.33, .0585])), ('lens_glass', dict(r=.036, t=.020, at=[.52, -.40, .037])), ('iris', dict(theta=.34, at=[.66, -.47, .057])), ('glass_plate', dict(at=[.20, -.12, 0], lean=1.2)), ('film_roll', dict(at=[.78, -.56, 0])), ('chip', dict(at=[1.12, -.56, 0], size=(.05, .036)))], cam=dict(az=24, el=27, d=3.0, lens=72, to=(.64, -.38, .02)), size=BIG, spp=96),
 'boots': dict(boots=RB, cam=dict(az=26, el=9, d=2.4, lens=85, to=(.05, 0, .115), f=5.6), size=BIG, spp=96),
 'paper': dict(boots=RB, things=[('paper', dict(at=[.62, .10, 0], turn=-62, w=.40, h=.42))], cam=dict(az=30, el=10, d=2.95, lens=80, to=(.30, .03, .110)), size=BIG),
 'box': dict(boots=RB, things=[('box', dict(hole=.006))], cam=V, size=BIG, spp=96),
 'boxin': dict(boots=RB, things=[('box', dict(hole=.006))], cam=IN, size=BIG),
 'front': dict(boots=None, things=[('box', dict(hole=.006))], cam=dict(az=66, el=10, d=2.4, lens=80, to=(.86, .03, .135)), size=BIG),
 'big': dict(boots=RB, things=[('box', dict(hole=.036))], cam=V, size=BIG, spp=96),
 'bigin': dict(boots=RB, things=[('box', dict(hole=.036))], cam=IN, size=BIG),
 'lens': dict(boots=RB, things=LENS, cam=V, size=BIG, spp=96),
 'lensin': dict(boots=RB, things=LENS, cam=IN, size=BIG),
 'side': dict(boots=RB, things=LENS, cam=SIDE, size=BIG, spp=96),
 'brass': dict(boots=None, things=LENS, cam=dict(az=62, el=8, d=.95, lens=80, to=(.70, .0, .197), f=5.6), size=BIG, spp=96),
 'cov43': dict(boots=RB, things=LENS, cam=dict(V, to=(.57, .03, .13), d=3.3), size=(2160, 1620), spp=96),
 'cov34': dict(boots=None, things=LENS, cam=dict(az=47, el=10, d=3.0, lens=82, to=(.97, .03, .215)), size=(1620, 2160), spp=96),
 'cov916': dict(boots=None, things=LENS, cam=dict(az=47, el=10, d=3.85, lens=82, to=(.97, .03, .20)), size=(1440, 2560), spp=96),
 'eye': dict(boots=RB, things=[('backdrop', dict(at=[-1.5, 0, 0]))], cam=dict(at=[.736, 0, .195], to=(0, 0, .195), lens=28, f=99.), size=(1440, 1080), spp=128),
 'watch': dict(boots=dict(RB, at=[.10, .42]), things=[('load', dict(k='pocket_watch', at=[-.02, -.30, .083], turn=[-8, 0, 10], scale=2.4))], cam=dict(az=8, el=8, d=1.6, lens=80, to=(.03, -.1, .085), focus=1.37, f=2.8), paper=GREY, size=BIG),
 'plate': dict(boots=None, things=[('glass_plate', dict(at=[0, 0, 0], w=.36, h=.27, lean=1.33))], cam=dict(az=-14, el=10, d=1.85, lens=82, to=(.0, .02, .085)), paper=GREY, size=BIG),
 'salt': dict(boots=None, things=[('crystals', {})], cam=dict(az=12, el=40, d=1.25, lens=72, to=(0, .02, .08), f=2.8), paper='#8d6a3c', key=70., size=BIG),
 'saltdev': dict(boots=None, things=[('crystals', dict(developed=True))], cam=dict(az=12, el=40, d=1.25, lens=72, to=(0, .02, .08), f=2.8), paper='#8d6a3c', key=70., size=BIG),
 'leica': dict(boots=dict(RB, at=[.16, .50]), things=[('load', dict(k='Camera_01', at=[-.02, -.25, 0], turn=[0, 0, 22], scale=1.5, sit=True))], cam=dict(az=10, el=10, d=1.42, lens=80, to=(.02, -.1, .068), focus=1.23, f=3.5), paper=GREY, size=BIG),
 'sunboots': dict(boots=RB, cam=dict(az=26, el=9, d=2.4, lens=85, to=(.05, 0, .115), f=5.6), paper=SUN, size=BIG, spp=96),
 'rollchip': dict(boots=None, things=[('film_roll', dict(at=[-.13, -.02, 0])), ('chip', dict(at=[.13, .08, 0], size=(.060, .044)))], cam=dict(az=14, el=26, d=1.0, lens=85, to=(.02, .02, .02), f=5.6), paper=SUN, size=BIG),
 **{f'fill{i}': dict(boots=None, things=[('wells', {}), ('electrons', dict(P=charge(i)))], cam=WELL, paper=SUN) for i in range(6)},
 **{f'hop{i:02d}': dict(boots=None, things=[('wells', {}), ('electrons', dict(P=charge(5 + i / 20)))], cam=WELL, paper=SUN, size=(1440, 810), spp=36) for i in range(1, 61)},
 'inphone': dict(boots=None, things=[('phone_parts', {})], cam=dict(az=33, el=12, d=1.62, lens=85, to=(.06, 0, .118), f=8.), paper=SUN, size=BIG, spp=128),
 'night': dict(boots=dict(RB, at=[-.06, .24]), things=[('phone', PHONE)], cam=dict(az=6, el=7, d=1.85, lens=72, to=(.10, -.10, .135), focus=1.55, f=3.5), paper=NIGHT, key=16., rim=14., sky=.05, size=BIG, spp=128),
 **{f'pull{i:02d}': dict(boots=dict(RB, at=[.02, .10]), things=ROWS, cam=dict(az=0, el=8, d=2.05, lens=80, to=(.02, .0, .095), focus=1.67 + 1.33 * (i / 35) ** 1.25, f=1.0), spp=48) for i in range(36)},
 'small': dict(boots=dict(RB, at=[.02, .10]), things=ROWS, cam=dict(az=0, el=8, d=2.05, lens=80, to=(.02, .0, .095), focus=2.1, f=22.), size=(1920, 1080), spp=64),
 **{f'iris{i:02d}': dict(boots=None, things=[('iris', dict(theta=.64 * i / 29, at=[0, 0, .2], R=.05)), ('turned', dict(name='ring', P=[(-.03, .086), (-.034, .088), (-.034, .100), (-.028, .104), (.03, .104), (.03, .086)], mat='BRASS', at=[0, 0, .2]))], cam=dict(at=[-.52, -.13, .235], to=(0, 0, .2), lens=85, f=8.), sky=.5, spp=40) for i in range(30)},
 **{f'walk{i:02d}': dict(boots=RB, stroll=i / 30, cam=dict(az=8, el=8, d=2.6, lens=66, to=(.30, 0, .105), f=8.), paper=SUN, spp=40) for i in range(96)},
}
def blender(): return os.environ.get('BLENDER') or shutil.which('blender') or next((str(p) for d in ('/program', '/Program Files') for p in Path(d).glob('**/blender.exe')), None) or sys.exit('Blender 5 is needed on PATH or in the variable BLENDER')
def develop(f):
    import OpenEXR
    with OpenEXR.File(str(f.with_suffix('.exr')), separate_channels=True) as e: C = {k.split('.', 1)[1]: np.array(v.pixels) for p in e.parts for k, v in p.channels.items()}
    c = np.stack([C['Combined.' + k] for k in 'RGB'], -1); z = C['Depth.Z']
    np.savez(f.with_suffix('.npz'), c=c.astype('f2'), z=np.minimum(z, 60.).astype('f4'), m=np.array(json.loads(f.with_suffix('.json').read_text()))); f.with_suffix('.exr').unlink(); f.with_suffix('.json').unlink()
def jobs(names=()): return [dict(j, out=str(OUT / n)) for n, j in SHOTS.items() if (not names or any(n.startswith(x) for x in names)) and not (OUT / f'{n}.npz').exists()]
def take(J):
    if not J: return print('all pictures are there')
    OUT.mkdir(parents=True, exist_ok=True); q = OUT / f'jobs-{os.getpid()}.json'; q.write_text(json.dumps(J), 'utf8'); p = sp.Popen([blender(), '-b', '--factory-startup', '-P', 'studio.blend.py', '--', str(q)], cwd=HERE, stdout=sp.PIPE, stderr=sp.STDOUT, text=True, encoding='utf8', errors='replace'); tail = []
    for l in p.stdout:
        tail = (tail + [l])[-30:]
        if l.startswith('PIC'): print(l.strip(), flush=True); develop(OUT / l.split()[2])
    q.unlink(); assert p.wait() == 0 and not any('Traceback' in x for x in tail), ''.join(tail)
if __name__ == '__main__': take(jobs(sys.argv[1:]) if sys.argv[1:] != ['single'] else [j for j in jobs() if not Path(j['out']).name[-2:].isdigit()])
