"""Put an edition together: python tools/hn-weather/film.py 2026-12/hn-2026-11-video still SECONDS|SHOT:SECONDS... | sheet [SHOT...] | render [SHOT...]

An edition's scenes.py gives every shot a look (LOOKS: camera, weather, light) and a function that lays cards and
labels over the map (SCENES). The camera and the weather always continue from the shot before, so the whole film is
one flight over one map.
"""
import functools, importlib.util, json, math, os, subprocess, sys
from pathlib import Path
import numpy as np, skia
sys.path.insert(0, str(Path(__file__).resolve().parent))
from look import *
from steps import need
FLY, KEEP = 2.8, ('weather', 'dusk', 'gloom', 'rise', 'expo', 'lens')
BASE = dict(weather=1., dusk=0., gloom=0., rise=1., expo=1., lens=.05)


class Shot:
    def __init__(s, d, prev=None): s.id, s.start, s.end, s.lines, s.prev, s.look = d['id'], d['start'], d['end'], d['lines'], prev, {}; s.next = None; s.dur = s.end - s.start
    def line(s, i): l = s.lines[i]; return dict(start=l['start'] - s.start, end=l['end'] - s.start)
    def cue(s, word, n=0):
        """When a word is spoken, in seconds from the start of the shot; n counts repeats."""
        for l in s.lines:
            for w, a, _ in l['words']:
                if w.lower().strip('.,?!:;"') == word.lower():
                    if n == 0: return a - s.start
                    n -= 1
        raise KeyError((s.id, word))


def _view(s, u):
    """The camera of a shot by itself: (x, y, z, distance, pitch, yaw) between its keys."""
    K = s.look['cam']; a = b = K[0]
    for k, n in zip(K, K[1:] + [K[-1]]):
        if u >= k[0]: a, b = k, n
    k = ease(u, a[0], b[0]) if b[0] > a[0] else 0.; return np.array([mix(p, q, k) for p, q in zip(a[1], b[1])], float)
def _hole(s, u):
    """The opening in the clouds round a peak. It never jumps: the last shot's closes first, or changes size."""
    new = s.look.get('hole'); old = s.prev.look.get('hole') if s.prev else None
    if old and new and old[0] == new[0]: return (new[0], mix(old[1], new[1], ease(u, 0, 2.)))
    if old and u < 1.2: return (old[0], old[1] * (1 - ease(u, 0, 1.2)))
    return (new[0], new[1] * ease(u, 1.2, 2.8)) if new and u > 1.2 else None
def pose(s, u):
    """Everything the map needs at u seconds into a shot, continued from the shot before."""
    v = _view(s, u); st = {**BASE, **{k: x for k, x in s.look.items() if k in KEEP}}; fo = s.look.get('focus'); fk = ramp(u, .8, 2.0); fly = s.look.get('fly', FLY)
    if s.prev and u < max(fly, 2.) and s.prev.look:
        a = pose(s.prev, s.prev.dur); w = a['view']; k = ease(u, 0, fly); go = math.hypot(v[0] - w[0], v[2] - w[2]); v = w + (v - w) * k; v[3] += min(7., go * .42) * math.sin(math.pi * k) ** 2      # rise a little on long flights
        q = ease(u, 0, 2.); st = {i: mix(a[i], st[i], q) for i in KEEP}
        if s.prev.look.get('focus') == fo: fk = 1.
        elif u < .8: fo, fk = s.prev.look.get('focus'), 1 - ramp(u, 0, .7)
    t = s.start + u; x, y, z, d, p, yaw = v; p, yaw = math.radians(p + .5 * math.sin(t * .21)), math.radians(yaw + 1.1 * math.sin(t * .17))
    eye = (x + d * math.cos(p) * math.sin(yaw), y + d * math.sin(p), z + d * math.cos(p) * math.cos(yaw))
    return dict(st, view=v, eye=eye, target=(x, y, z), focus=fo, focusk=fk if fo else 0., hole=_hole(s, u))

def leave(s, u):
    """1 while a shot runs, falling to 0 at its end: cards and lamps go before the next shot begins."""
    d = s.look.get('leave', .4); return 1 - ramp(u, s.dur - d, s.dur) if s.next else 1.


class Film:
    def __init__(self, edition):
        need(edition, 'stories.json', 'build/timeline.json', 'scenes.py', 'fonts/Overpass.ttf'); self.dir = Path(edition); spec = importlib.util.spec_from_file_location('scenes', self.dir / 'scenes.py'); self.shots = []
        for d in json.loads((self.dir / 'build/timeline.json').read_text('utf8'))['shots']: self.shots.append(Shot(d, self.shots[-1] if self.shots else None))
        for a, b in zip(self.shots, self.shots[1:]): a.next = b
        self.scenes = importlib.util.module_from_spec(spec); sys.modules['scenes'] = self.scenes; spec.loader.exec_module(self.scenes)
        missing = {s.id for s in self.shots} ^ set(self.scenes.SCENES)
        if missing: raise ValueError(f'scenes and script differ: {sorted(missing)}')
        for s in self.shots: s.look = self.scenes.LOOKS[s.id](s) if callable(self.scenes.LOOKS[s.id]) else self.scenes.LOOKS[s.id]
    @functools.cached_property
    def map(self):
        from map import Map
        from weather import load
        return Map(load(self.dir), passes=int(os.environ.get('PASSES', 12)), cache=self.dir / 'build')
    def shot(self, i): return next(s for s in self.shots if s.id == i)
    @property
    def total(self): return round(self.shots[-1].end * FPS)
    def captions(self, t):
        """The words now being spoken, English over Chinese."""
        for s in self.shots:
            if not s.start - 1 < t < s.end + 1: continue
            caps = [q for l in s.lines for q in l['caps']]
            for i, q in enumerate(caps):
                a = ramp(t, q['start'], q['start'] + .10) * (1 - ramp(t, q['end'] - .10, q['end']))
                if a > 0: self.map.over(lambda c, q=q, a=a: caption(c, q['en'], q['zh'], a))
    def frame(self, t, caps=True):
        s = next((x for x in self.shots if x.start <= t < x.end), self.shots[-1]); u = t - s.start; q = pose(s, u); q.pop('view'); q['caption'] = 1. if caps else 0.
        q.update(self.scenes.SCENES[s.id](s, u, self.map) or {}); k = leave(s, u); self.map.fade(k)
        if q.get('lamps'): q['lamps'] = [(*l[:3], l[3] * k) for l in q['lamps']]
        if caps: self.captions(t)
        return self.map.draw(t, **q)


def caption(c, en, zh, a):
    for s, y, z, w, h in ((en, 985, 35, 700, '#fff8ea'), (zh, 1032, 32, 700, '#ffd98a')):
        z = min(z, z * 1640 / width(s, z, w))
        for b, v in ((9, .75), (3, .8)): p = shadow(b, v * a); p.setStyle(skia.Paint.kStrokeAndFill_Style); p.setStrokeWidth(5); text(c, s, W / 2, y + 2, z, p, w, .5)
        text(c, s, W / 2, y, z, fill(h, a), w, .5)


def sheet(f, ids, n=9):
    from PIL import Image
    out = f.dir / 'build/check'; out.mkdir(parents=True, exist_ok=True)
    for i in ids or [s.id for s in f.shots]:
        s = f.shot(i); im = Image.new('RGB', (1920, 360 * math.ceil(n / 3)))
        for k in range(n): im.paste(Image.fromarray(f.frame(s.start + s.dur * (k + .5) / n)).resize((640, 360), Image.LANCZOS), (k % 3 * 640, k // 3 * 360))
        im.save(out / f'{i}.jpg', quality=88)
def still(f, at):
    from PIL import Image
    (f.dir / 'build/check').mkdir(parents=True, exist_ok=True)
    for x in at: i, _, d = x.partition(':'); t = f.shot(i).start + float(d) if d else float(x); Image.fromarray(f.frame(t)).save(f.dir / f"build/check/{x.replace(':', '_')}.jpg", quality=93)
def part(f, ids):
    """Encode whole shots once, at delivery quality; they are joined later without encoding again."""
    d = f.dir / 'build/parts'; d.mkdir(parents=True, exist_ok=True)
    for i in ids:
        s = f.shot(i); a, b = round(s.start * FPS), round(s.end * FPS); tmp = d / f'{i}.part.mkv'
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p', '-c:v', 'libx264', '-preset', 'slow', '-crf', '20', '-tune', 'film', '-threads', '4', '-g', '60', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', str(tmp)], stdin=subprocess.PIPE)
        for k in range(a, b): p.stdin.write(np.ascontiguousarray(f.frame(k / FPS)).tobytes())
        p.stdin.close(); assert p.wait() == 0; tmp.replace(d / f'{i}.mkv'); print('done', i, b - a, flush=True)
def render(f, ids, workers=2):
    """Share the shots among a few processes, longest first, then join them."""
    todo = sorted(ids or [s.id for s in f.shots], key=lambda i: -f.shot(i).dur); jobs = [[] for _ in range(min(workers, len(todo)))]
    for i in todo: min(jobs, key=lambda j: sum(f.shot(x).dur for x in j)).append(i)
    ps = [subprocess.Popen([sys.executable, __file__, str(f.dir), 'part', *j]) for j in jobs]
    if any([p.wait() for p in ps]): raise SystemExit('a part of the picture failed')
    join(f)
def join(f):
    l = f.dir / 'build/parts/list.txt'; l.write_text(''.join(f"file '{s.id}.mkv'\n" for s in f.shots))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-i', str(l), '-c', 'copy', str(f.dir / 'build/picture.mkv')], check=True)


if __name__ == '__main__':
    edition, cmd, *a = sys.argv[1:]; f = Film(edition)
    if cmd == 'join': join(f)
    else: dict(still=still, sheet=sheet, part=part, render=render)[cmd](f, a)
