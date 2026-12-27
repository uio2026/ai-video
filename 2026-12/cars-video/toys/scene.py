"""What every toy scene stands on: a clock, a camera, the line, and the things that move.

A scene is a function that gets S and builds itself; S.every(f) registers f(t), called before each frame with the time in seconds.
S.D is the length of the scene; S.cue holds the times at which its captions begin, so that things happen on the word.
"""
import math, random, sys
from pathlib import Path
import bpy
sys.path.insert(0, str(Path(__file__).parent))
from stage import *; from props import *; from build_cars import make


def ease(x): x = min(1., max(0., x)); return x * x * x * (x * (6 * x - 15) + 10)
def out(x): x = min(1., max(0., x)); return 1 - (1 - x) ** 3
def ramp(t, a, b): return ease((t - a) / max(1e-6, b - a))
def lerp(a, b, u): return tuple(p + (q - p) * u for p, q in zip(a, b)) if isinstance(a, tuple) else a + (b - a) * u
def spring(t, f=2.2, d=3.): return 0. if t < 0 else 1 - math.exp(-d * t) * math.cos(TAU * f * t)      # arrives with a wobble


MOOD = {      # world strength, key light, key colour, fill, fill colour, back
 'workshop': (.42, 520, (1, .86, .66), 160, (.85, .9, 1)), 'crystal': (.60, 560, (1, .94, .84), 220, (.82, .92, 1)), 'deco': (.50, 560, (1, .88, .68), 220, (.75, .85, 1)), 'dark': (.22, 330, (1, .86, .68), 120, (.6, .75, 1)), 'olive': (.36, 430, (1, .93, .78), 150, (.75, .85, 1)),
 'jet': (.70, 560, (1, .95, .88), 280, (.85, .95, 1)), 'mustard': (.46, 520, (1, .88, .68), 180, (.8, .88, 1)), 'andon': (.68, 480, (1, .98, .94), 260, (.88, .95, 1)), 'grey': (.34, 330, (.92, .95, 1), 150, (.7, .82, 1)), 'white': (.74, 470, (1, .99, .97), 280, (.86, .94, 1)), 'night': (.05, 60, (.5, .75, 1), 40, (.4, .6, 1))}
LINE = {'workshop': ('#8a5a34', '#d9b45a'), 'crystal': ('#b23a2a', '#e8c65a'), 'deco': ('#274a5c', '#e8c65a'), 'dark': ('#4a4f52', '#b8a14a'), 'olive': ('#56603f', '#d9c15a'), 'jet': ('#e0533f', '#fbf3df'), 'mustard': ('#7a4a26', '#f0c04a'), 'andon': ('#3f7f66', '#f2f2ea'), 'grey': ('#55606a', '#c9ced2'), 'white': ('#e6ecef', '#2f8fc4'), 'night': ('#1c2831', '#2f8fc4')}


class Scene:
    def __init__(s, name, dur, cue):
        s.name, s.D, s.cue, s.fns, s.rnd = name, dur, (cue or [0.]) + [dur] * 12, [], random.Random(name); s.pos = lambda t: 0.; s.lights = []
    def every(s, f): s.fns.append(f); return f
    def set(s, era, speed=.55, line=True, pos=None, light=1., wide=2.5, wall=True, turn=1.2):
        """The hall and its line. speed in units a second; pos(t), when given, says how far the line has run."""
        w, k, kc, f, fc = MOOD[era]; s.era, s.line = era, line; s.world = world(strength=w * light, turn=turn, back='#20262a'); s.pos = pos or (lambda t: speed * t)
        s.lights = [area((-4, -7.5, 7), (0, 0, .5), (5, 3.5), k * light, kc), area((6.5, 3.8, 5.6), (0, 0, .6), (3.5, 3), f * light, fc), area((0, 2.5, 6.6), (0, 5, 2), (16, 2), k * .35 * light, kc)]
        if wall: room(era)
        if line: run = conveyor(*LINE[era], wide=wide); s.every(lambda t: run(s.pos(t)))
    def cam(s, a, b=None, look=(0, 0, .9), look2=None, lens=50, lens2=None, stop=5.6, soft=.35, focus=None):
        lens, lens2 = lens * .74, (lens2 or lens) * .74; look = (*look[:2], look[2] - .10); look2 = (*look2[:2], look2[2] - .10) if look2 else look      # room for the captions
        c, l = camera(a, look, lens, stop=stop, focus=focus); b = b or a
        def f(t): u = t / s.D; u = u + (ease(u) - u) * soft; c.location, l.location, c.data.lens = lerp(tuple(a), tuple(b), u), lerp(tuple(look), tuple(look2), u), lerp(float(lens), float(lens2), u)
        s.every(f); s.camera, s.look = c, l; return c, l
    def car(s, name, x=0., y=0., rot=0., ride=True, z=0., turn=1.6, loop=0., **kw):
        """A car on the line (ride) or beside it. Its key always turns."""
        c = make(name, **kw); r = c['root']; r.location = (x, y, z); r.rotation_euler[2] = rot; c.update(x=x, y=y, z=z)
        def f(t):
            if ride: q = x + s.pos(t); r.location.x = (q + loop / 2) % loop - loop / 2 if loop else q
            if c['key']: c['key'].rotation_euler[0] = turn * t
        s.every(f); return c
    def roll(s, c, path):
        """Drive a car along path(t) -> (x, y, heading); its wheels turn by the distance."""
        last = [None, 0.]
        def f(t):
            x, y, h = path(t); c['root'].location.x, c['root'].location.y = x, y; c['root'].rotation_euler[2] = h
            x0, y0, _ = path(0); d = math.hypot(x - x0, y - y0) * (1 if x >= x0 else -1)
            for w in c['wheels']: w.rotation_euler[1] = d / c['r']
        s.every(f)
    def worker(s, x, y=2.05, rot=0., i=0, act='hammer', era=None, rate=1.6, z=None, size=1.06, **kw):
        if z is None: z = -.34 if s.line and y > 1.4 else -.7          # behind the line they stand on a step, to be seen over the cars
        look = dict(WORK[era or s.era][i % len(WORK[era or s.era])], **kw); p = figure((x, y, z), rot=rot, size=size, **look); ph = s.rnd.random() * 6; p['act'] = act
        def f(t):
            a = p['act']; w = math.sin(rate * TAU * t + ph) if a != 'still' else 0.
            p['head'].rotation_euler = (.05 * w, 0, .22 * math.sin(.7 * t + ph))
            if a == 'hammer': p['right'].rotation_euler[0] = -.75 - .45 * max(w, -.4); p['left'].rotation_euler[0] = -.55; p['body'].rotation_euler[0] = .05 * w
            if a == 'turn': p['right'].rotation_euler = (-.75, 0, .35 * w); p['left'].rotation_euler = (-.75, 0, -.35 * w); p['body'].rotation_euler[2] = .10 * w
            if a == 'still': p['right'].rotation_euler[0] = p['left'].rotation_euler[0] = .10
            if a == 'wave': p['right'].rotation_euler = (-2.5, .35 * w, 0); p['left'].rotation_euler[0] = .1
            if a == 'point': p['right'].rotation_euler = (-1.25 + .04 * w, 0, -.2); p['left'].rotation_euler[0] = .1
            if a == 'reach': p['right'].rotation_euler[0] = -2.75
        s.every(f); return p
    def label(s, key, at, w, rot=(0, 0, 0), parent=None, px=None, **kw):
        from PIL_size import size; key = key if key.startswith(('sign_', 'title')) else 'L_' + key; a, b = size(ROOT / f'build/print/{key}.png'); return printed('label', key, (w, w * b / a), at, parent, rot, **kw)
    def hang(s, key, at, w, drop=None, swing=.02, chain=2.6, **kw):
        """A plate on two chains. drop: the time at which it comes down."""
        e = empty('hang', (at[0], at[1], at[2] + chain)); p = s.label(key, (0, 0, -chain), w, parent=e, **kw); m = bare()
        for d in (-.38, .38):
            for i in range(int(chain / .12)): o = lathe('link', [(.032, -.010), (.042, 0), (.032, .010), (.022, 0), (.032, -.010)], m, (d * w, .02, -chain + .25 + i * .12), 'Y' if i % 2 else 'X', 10, e); o.scale = (1, 1, 1.5)
        def f(t): e.rotation_euler = (swing * math.sin(1.9 * t), 0, 0); e.location.z = at[2] + chain + (0 if drop is None else 6 * (1 - spring(t - drop, 1.4, 4.5)) if t > drop else 40)   # far off until it comes, or its shadow shows on the wall
        s.every(f); return e
    def electric(s, x=0., y=-2.35, rot=-.35, on=None, z=-.7, blink=()):
        """The car that has been waiting since 1900. on(t) is how brightly its lamps burn."""
        c = s.car('electric', x, y, rot, ride=False, z=z); ms = []
        for l in c['lamps']: m = principled(f'lens e{len(bpy.data.materials)}', color=(1, .95, .82), emit=(1, .82, .48), glow=0., rough=.12, coat=1.); l.data.materials[0] = m; ms.append(m)
        L = bpy.data.lights.new('beam', 'POINT'); L.color = (1, .82, .5); L.shadow_soft_size = .1; o = bpy.data.objects.new('beam', L); bpy.context.collection.objects.link(o); o.parent = c['root']; o.location = (1.5, 0, 1.15)
        def f(t):
            k = on(t) if on else 0.
            for b in blink: k = max(k, 1. if 0 <= t - b < .16 or .30 <= t - b < .5 else 0.)
            for m in ms: m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 14 * k
            L.energy = 42 * k; hop = sum(.07 * abs(math.sin(TAU * 1.6 * (t - b))) * math.exp(-3.5 * (t - b)) for b in blink if t > b); c['root'].location.z = z + hop
        s.every(f); return c


def render(fn, name, dur, cue, still=None, use=None, scale=100, samples=10, fps=30, part=(0, 1)):
    """still: times to draw into build/look; otherwise all frames of part i of n go to build/toys/<name>."""
    clear(); st = settings(samples, scale, fps); s = Scene(name, dur, cue); fn(s); d = ROOT / f'build/toys/{name}'
    def at(t, path):
        for f in s.fns: f(t)
        bpy.context.view_layer.update(); st.render.filepath = str(path); bpy.ops.render.render(write_still=True)
    if still is not None:
        for t in still: at(t, ROOT / f'build/look/{name}_{t:05.1f}.jpg')
        return
    d.mkdir(parents=True, exist_ok=True); n = math.ceil(dur * fps) + 1; i, k = part; want = []
    for f in range(n * i // k, n * (i + 1) // k):
        if use and not any(a <= f / fps <= b + .04 for a, b in use): continue          # the film is looking at something else
        p = d / f'{f:05d}.jpg'
        if not p.exists() or p.stat().st_size < 2000: want.append(f)
    bpy.app.handlers.frame_change_pre.clear(); bpy.app.handlers.frame_change_pre.append(lambda sc, *_: [f(sc.frame_current / fps) for f in s.fns])
    while want:                                                                        # frames in a row are drawn as one animation, which spares Blender a new start for each
        j = 1
        while j < len(want) and want[j] == want[j - 1] + 1: j += 1
        st.frame_start, st.frame_end = want[0], want[j - 1]; st.render.filepath = str(d / '#####'); bpy.ops.render.render(animation=True); want = want[j:]
