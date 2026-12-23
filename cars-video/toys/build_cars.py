"""Assemble a car from its numbers. `make(name)` returns the root object and its moving parts."""
import math, sys
from pathlib import Path
import bpy
sys.path.insert(0, str(Path(__file__).parent))
from tin import *
from cars import CARS
ROOT = Path(__file__).resolve().parents[1]


def fender(parent, x, y, r, wide, mat, s, sweep=0.):
    """A pressed mudguard: a quarter of a squashed barrel over the wheel."""
    n, m = 30, 12; V, F = [], []
    for i in range(n + 1):
        a = math.pi * (-.02 + 1.04 * i / n); f = 1 + sweep * (a / math.pi)
        for j in range(m + 1):
            b = math.pi / 2 * j / m; o = r * (.76 + .24 * math.cos(b) ** .8)
            V.append((x + o * f * math.cos(a), s * (y + wide * math.sin(b)), .30 + (o * .98) * max(0, math.sin(a)) ** .9))
    F = [(i * (m + 1) + j, i * (m + 1) + j + 1, (i + 1) * (m + 1) + j + 1, (i + 1) * (m + 1) + j) for i in range(n) for j in range(m)]
    o = obj('fender', V, F if s < 0 else [f[::-1] for f in F], mat, parent=parent); q = o.modifiers.new('tin', 'SOLIDIFY'); q.thickness = .018
    return o


def shade(c, k):
    v = [int(c[i:i + 2], 16) for i in (1, 3, 5)]; return '#' + ''.join(f'{round(max(0, min(255, x * k))):02x}' for x in v)


def make(name, color=None, print_as=None, key_on=True):
    """color: repaint in one colour (needs its own sheet, print_as)."""
    c = dict(CARS[name], **({'color': color} if color else {})); tag = print_as or name; root = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(root)
    img = ROOT / f'build/print/{tag}.png'; m = litho('print ' + tag, str(img), seed=len(bpy.data.objects) % 7); hm = max(h for _, h in c['half']); zt = max(z for _, z in c['top'])
    body = shell('body', c['top'][0][0], c['top'][-1][0], curve(c['top']), curve(c['base']), curve(c['half']), m, root, square=c['square'], tuck=c['tuck'])
    solid = body.modifiers.new('tin', 'SOLIDIFY'); solid.thickness = .015
    pm = paint('paint ' + tag, c['color'])
    for s, i in ((c['top'][0][0], 0), (c['top'][-1][0], -1)):          # the ends
        nv = 36; vs = [body.data.vertices[(0 if i == 0 else len(body.data.vertices) - nv) + j].co for j in range(nv)]
        obj('end', vs, [tuple(range(nv)) if i == 0 else tuple(range(nv))[::-1]], pm, parent=root, smooth=False)
    box('floor', (c['top'][-1][0] - c['top'][0][0] - .3, hm * 1.5, .02), (0, 0, min(z for _, z in c['base']) + .06), bare(), root, r=0)
    wm = paint('wheel ' + name, c['wheel']); hub = brass() if c['hub'] == 'brass' else bare(); wheels = []
    for ax in c['axles']:
        for s in (1, -1): wheels.append(wheel(root, (ax, s * c['track'], c['r']), c['r'], c['w'], wm, c.get('style', 'disc'), hub, tyre=None))
        if c.get('white'):
            for s in (1, -1): lathe('white wall', [(c['r'] * .70, s * c['w'] * .53), (c['r'] * .90, s * c['w'] * .53)], principled('white wall', color='#efe9dc', rough=.5), axis='Y', parent=[w for w in wheels][-1 if s < 0 else -2], n=48)
    for x, y, wide in c.get('fenders', []):
        for s in (1, -1): fender(root, x, y, c['r'] * 1.34, wide, pm, s)
    if c.get('guards'):
        for ax in c['axles']:
            for s in (1, -1):
                r = c['r'] * 1.14; o = lathe('guard', [(r, -c['w'] * .75), (r * 1.03, 0), (r, c['w'] * .75)], pm, (ax, s * c['track'], c['r']), 'Y', 48, root)
                import bmesh as B; b = B.new(); b.from_mesh(o.data); B.ops.delete(b, geom=[v for v in b.verts if v.co.z < r * .25], context='VERTS'); b.to_mesh(o.data); b.free(); q = o.modifiers.new('tin', 'SOLIDIFY'); q.thickness = .02
    if c.get('board'):
        a, b, y = c['board']
        for s in (1, -1): box('board', (b - a, .22, .03), ((a + b) / 2, s * y, .33), paint('board', '#3b3833'), root, r=.01)
    if c.get('fins'):
        a, b, z, y = c['fins']; T = curve(c['top'])
        for s in (1, -1):
            n = 24; V = []
            for i in range(n + 1):
                x = a + (b - a) * i / n; k = (1 - i / n) ** 1.6; lo = float(T(x)) - .10; hi = lo + .08 + (z - .82) * k
                V += [(x - .10 * k, s * (y + .035), lo), (x - .10 * k, s * (y - .06), lo), (x - .16 * k, s * (y + .02 + .02 * k), hi), (x - .16 * k, s * (y + .005 + .02 * k), hi)]
            F = []
            for i in range(n): q = i * 4; F += [(q, q + 2, q + 6, q + 4), (q + 1, q + 5, q + 7, q + 3), (q + 2, q + 3, q + 7, q + 6)]
            F.append((0, 1, 3, 2)); obj('fin', V, F if s > 0 else [f[::-1] for f in F], pm, parent=root)
            for d in (-.05, .06): lathe('tail lamp', [(.05, 0), (.045, .06), (0, .16)], principled('tail', color='#c81f14', emit='#ff3010', glow=.6, rough=.1, coat=1.), (a - .12, s * (y - .01), .96 + d), 'X', 20, root).rotation_euler = (0, 0, math.pi)
    lamps = []
    if c.get('lamps'):
        x, y, z, r, *n = c['lamps']
        for s in (1, -1):
            for i in range(n[0] if n else 1): lamps.append(lamp(root, (x, s * (y - i * r * 2.3), z), r))
    for x, y, z in c.get('bumpers', []):
        d = 1 if x > 0 else -1; tube('bumper', [(x - .28 * d, -y - .04, z), (x - .06 * d, -y * .75, z), (x, 0, z), (x - .06 * d, y * .75, z), (x - .28 * d, y + .04, z)], .045, bare(), root, n=12)
    if c.get('grille'):
        x, y, z0, z1 = c['grille']
        for i in range(4): box('grille', (.03, y * 2, .018), (x + .015, 0, z0 + (z1 - z0) * i / 3), bare(), root, r=.006)
        for i in range(17): box('grille', (.02, .014, z1 - z0), (x + .01, -y + 2 * y * i / 16, (z0 + z1) / 2), bare(), root, r=.004)
    if c.get('rad'):                                                   # an upright brass or nickel radiator
        x, y, z0, z1 = c['rad']; box('radiator', (.07, y * 2.15, z1 - z0 + .06), (x, 0, (z0 + z1) / 2), hub, root, r=.03); box('core', (.03, y * 1.8, z1 - z0 - .08), (x + .035, 0, (z0 + z1) / 2 - .02), principled('core', color='#1b1a18', rough=.6), root, r=.01); lathe('cap', [(0, .10), (.05, .09), (.05, 0)], hub, (x, 0, z1 + .03), 'Z', 16, root)
        for i in range(9): box('fin', (.012, .010, z1 - z0 - .10), (x + .055, -y * .8 + i * y * .2, (z0 + z1) / 2 - .02), hub, root, r=0)
    if c.get('collar'): x, y, z, h = c['collar']; o = tube('collar', [(x + .03, 0, z - h * .5), (x + .05, y, z - h * .28), (x + .05, y, z + h * .28), (x + .03, 0, z + h * .5), (x + .05, -y, z + h * .28), (x + .05, -y, z - h * .28)], .042, bare(), root, n=12, closed=True)
    if c.get('dome'): z = zt; lathe('dome', [(.17, 0), (.17, .16), (.13, .22), (0, .24)], principled('dome', color='#20262b', rough=.12, coat=1.), (-.3, 0, z - .02), 'Z', 32, root); lathe('ring', [(.172, .05), (.178, .06), (.178, .10), (.172, .11)], principled('ring', color='#58c7f0', emit='#58c7f0', glow=2.5), (-.3, 0, z - .02), 'Z', 32, root)
    if c.get('bed'):
        a, b, y, z = c['bed']; bm = paint('bed ' + tag, shade(c['color'], .86)); box('bed', (b - a, 2 * y, .07), ((a + b) / 2, 0, z), bm, root); box('chassis', (3.9, .5, .14), (-.2, 0, z - .16), principled('chassis', color='#222222', rough=.6), root)
        for s_ in (1, -1): box('side', (b - a, .05, .42), ((a + b) / 2, s_ * y, z + .22), bm, root); [box('post', (.06, .03, .44), (a + (b - a) * q / 5, s_ * (y + .035), z + .22), paint('trim ' + tag, c['trim']), root, r=.008) for q in range(6)]
        box('tail', (.05, 2 * y, .42), (a, 0, z + .22), bm, root)
    k = None if not key_on else key(root, (c.get('key', -.1), -hm * .93, (min(z for _, z in c['base']) + zt * .30)), (0, 0, -math.pi / 2), 1.15)
    return dict(name=name, root=root, wheels=wheels, key=k, lamps=lamps, r=c['r'], half=hm, height=zt, length=c['top'][-1][0] - c['top'][0][0])
