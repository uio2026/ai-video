"""Which mornings there are, what stands in the hall on each, and the pictures that Blender has to make: one for each light, so that look.py can mix any morning from them.
python hall.py [name ...]   renders what is missing (all, or the pictures whose names begin so) into build/hall"""
import json, os, shutil, subprocess as sp, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; HALL = HERE / 'build/hall'
# the morning: (day of the year, what is in the hall, the hall when somebody has gone, rain)
DAYS = {'d1': (1, dict(shoes=0), 'E0', 0), 'd2': (2, dict(shoes=1), 'E0', 0), 'd3': (3, dict(shoes=2), 'E1', 1), 'd5': (5, dict(shoes=3, umb='wet', wet=True, mud=.015), 'E0', 0), 'd8': (8, dict(shoes=4, mud=.0), 'E0', 0), 'd12': (12, dict(shoes=5), 'E0', 0), 'd16': (16, dict(shoes=1, mud=.02), 'E0', 0),
        'd21': (21, dict(shoes=0, mud=.005), 'E3', 0), 'd30': (30, dict(shoes=0, mud=.005), None, 0), 'd34': (34, dict(shoes=2, mud=.02), 'E1', 1), 'd38': (38, dict(shoes=3, umb='wet', wet=True, mud=.03), 'E0', 0), 'd41': (41, dict(shoes=4, mud=.01), 'E0', 0), 'd45': (45, dict(shoes=5, mud=.0), 'E0', 0),
        'd49': (49, dict(shoes=1, mud=.01), 'E0', 0), 'd53': (53, dict(shoes=0, mud=.02), 'E0', 0), 'd57': (57, dict(shoes=2, mud=.0), 'E2', 0), 'd61': (61, dict(shoes=3, mud=.01), 'E2', 0), 'd66': (66, dict(shoes=4, mud=.0), 'E2', 0)}
GONE = {'E0': dict(shoes=None, coat=False), 'E1': dict(shoes=None, coat=False, umb=None), 'E2': dict(shoes=None), 'E3': dict(shoes=None, coat=False, letters=1)}
SWING = (34, 32.5, 30, 26.5, 22.5, 18, 13.5, 9.2, 5.4, 2.4, .6, 0)            # the door falls shut, one picture after the other
BACK = dict(shoes=1, mud=.028); OPEN = 84.
def drop(i, n=16):
    """The letter comes through the flap, tips and falls on the mat."""
    a = i / (n - 1); u = min(a / .45, 1); v = max((a - .45) / .55, 0); y = 3.06 - .26 * u - .18 * v; z = .82 - .02 * u - .772 * v ** 1.9; return dict(drop=(-.27 + .07 * v, y, z, -.10 - 1.0 * v * (1 - v) * 2.2, .25 * v * (1 - v) * 4, .35 * v), flap_=38 * min(a / .2, 1) * (1 - max(min((a - .5) / .15, 1), 0)))
def dolly(u):
    """The only time the camera moves: down to the shoes."""
    s = u * u * (3 - 2 * u); L = lambda a, b: a + (b - a) * s; return dict(p=(L(.10, .20), L(-.06, .44), L(.275, .225)), lens=33., shift=(L(0., -.045), L(.030, -.012)), focus=L(1.5, .98), f=L(7., 4.5))
MOVES = 130
def lights(day): return ['sky'] + ['glow'] * (day > 20) + ['lamp'] * (day < 45) + ['sun'] * (day > 47)
def jobs():
    J = {}
    def put(name, light, state, day=66, **k): J[name] = dict(out=str(HALL / f'{name}.npy'), light=light, state=state, day=day, **k)
    for d, (day, st, gone, _) in DAYS.items():
        for l in lights(day) + ['kitchen']: put(f'{d}-{l}', l, st, day)
    for g, st in GONE.items():
        for i, a in enumerate(SWING):
            small = dict(size=(960, 540), spp=40) if a else {}                 # while the door moves, half the size is enough
            for l in ('sky', 'glow') + (('lamp',) if g != 'E2' else ()): put(f'{g}-{i:02d}-{l}', l, dict(st, door=a), **small)
            for d, (day, _, gone, _) in DAYS.items():
                if gone == g and day > 47: put(f'{g}-{i:02d}-sun{day}', 'sun', dict(st, door=a), day, **small)
    for l in ('sky', 'glow', 'lamp', 'kitchen'): put(f'L-16-{l}', l, dict(DAYS['d21'][1], letters=1))
    for i in range(16):
        for l in ('sky', 'glow', 'lamp', 'kitchen'): put(f'L-{i:02d}-{l}', l, dict(DAYS['d21'][1], **drop(i)), base=str(HALL / f'L-16-{l}.npy'), part=(.19, .10, .53, .90), spp=40)
    for n, st in (('d1', DAYS['d1'][1]), ('E0', GONE['E0']), ('d16', DAYS['d16'][1]), ('d30', DAYS['d30'][1])):
        for i in range(8): put(f'{n}-car{i}', f'car{i}', st, spp=40, size=(960, 540))
    from look import weights
    w = {k: list(v) for k, v in weights(66).items() if k in ('sky', 'glow', 'sun')}
    for i in range(26): u = i / 25; put(f'O-{i:02d}', 'day', dict(GONE['E2'], door=OPEN * (1 - (1 - u) ** 2.2) if i else 0.), weights=w, spp=40)
    for i in range(MOVES + 1): put(f'M-{i:03d}', 'day', dict(BACK, door=OPEN), weights=w, cam=dolly(i / MOVES), spp=36)
    return J
def blender(): return os.environ.get('BLENDER') or shutil.which('blender') or next((str(p) for p in Path('/').glob('*rogram*/**/blender.exe')), None) or sys.exit('Blender 5 is needed on PATH or in the variable BLENDER')
def draw(J):
    """Let Blender make these pictures, if they aren't there yet."""
    HALL.mkdir(parents=True, exist_ok=True); J = [j for j in J if not Path(j['out']).exists()]
    if not J: print('the hall is complete'); return
    f = HERE / f'build/jobs-{os.getpid()}.json'; f.write_text(json.dumps(J), 'utf8'); sp.run([blender(), '-b', '--factory-startup', '-P', str(HERE / 'hall.blend.py'), '--', str(f)], check=True); f.unlink(); gone = [j['out'] for j in J if not Path(j['out']).exists()]; assert not gone, gone[:5]
if __name__ == '__main__': draw([j for n, j in jobs().items() if not sys.argv[1:] or any(n.startswith(o) for o in sys.argv[1:])])
