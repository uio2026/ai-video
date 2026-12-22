"""Put the film together. python film.py still SECONDS... | sheet SHOT... | render [SHOT...] | join"""
import json, math, os, subprocess, sys, pathlib
import numpy as np, skia
import stage, kit
from stage import *
from script import WORDS
HERE = pathlib.Path(__file__).parent
WIDE = dict(eye=(0, 17.6, 30.4), target=(0, 2.7, -.4), fov=31.5, lens=.16)
LIGHT = dict(dir=(-.62, 1., .46), size=.10, key=(2.05, 1.84, 1.52), dome=(.40, .45, .53), fill=(.035, .035, .04), spot=17., radius=27., centre=(0, 2.5, 0))
TURN = (.12, 1.32)                       # a page turns while a shot begins


class Shot:
    def __init__(s, d, prev): s.id, s.start, s.end, s.lines, s.prev = d['id'], d['start'], d['end'], d['lines'], prev; s.dur = s.end - s.start
    def line(s, i): l = s.lines[i]; return l['start'] - s.start, l['end'] - s.start
    def cue(s, w, n=0):
        """When a word is spoken, in seconds from the start of the shot. n counts repeats."""
        for l in s.lines:
            for x, a, _ in l['words']:
                if x.lower().strip('.,?!') == w.lower():
                    if n == 0: return a - s.start
                    n -= 1
        raise KeyError((s.id, w))
@__import__('functools').lru_cache(None)
def shots():
    r = []
    for d in json.loads((HERE / 'build/timeline.json').read_text('utf8'))['shots']: r.append(Shot(d, r[-1] if r else None))
    return r
def shot(i): return next(s for s in shots() if s.id == i)
def total(): return round(shots()[-1].end * FPS)
def camera(u, keys):
    """Ease between (time, dict) keys; a slight drift keeps it alive."""
    a = b = keys[0]
    for k, n in zip(keys, keys[1:] + [keys[-1]]):
        if u >= k[0]: a, b = k, n
    k = ease(u, a[0], b[0]) if b[0] > a[0] else 0; A, B = {**WIDE, **a[1]}, {**WIDE, **b[1]}
    r = {q: tuple(mix(x, y, k) for x, y in zip(A[q], B[q])) if isinstance(A[q], tuple) else mix(A[q], B[q], k) for q in ('eye', 'target', 'fov', 'lens')}
    r['eye'] = (r['eye'][0] + .22 * math.sin(u * .37 + 1), r['eye'][1] + .14 * math.sin(u * .29), r['eye'][2] + .12 * math.sin(u * .23 + 2)); return r
def desk_state(t):
    """What has changed on the desk by now. Nobody is told until the end."""
    S = lambda i, d=.7: shot(i).start + d
    return dict(mug=2 if t > shots()[-1].end - 2.4 else 1 if t > S('zimbardo') else 0, plant=t > S('house'), duck=t > S('raccoon'), pencil=t > S('raccoon'), wood=ease(t, S('house', 0), S('check', 0)))


def captions(t):
    """The words now being spoken, English over Chinese, as an overlay picture; None when there are none."""
    from script import SHOTS
    im = None
    for s in shots():
        if not s.start - 1 < t < s.end + 1: continue
        for li, l in enumerate(s.lines):
            if s.id == 'words' and l['by'] == 'A' and l['caps'][0]['en'].strip('.') in dict(WORDS): continue      # the cards show these in both languages
            for i, q in enumerate(l['caps']):
                a = ramp(t, q['start'], q['start'] + .10) * (1 - ramp(t, q['end'] - (.05 if i < len(l['caps']) - 1 else .2), q['end']))
                if a <= 0: continue
                if im is None: im = skia.Surface.MakeRasterN32Premul(W, H)
                c = im.getCanvas()
                for tx, y, z, f, h in ((q['en'], 975, 37, 'cap', '#fff8ea'), (q['zh'], 1026, 33, 'zhb', '#f6d58a')):
                    z = min(z, z * 1640 / kit.tw(tx, z, f)); x = (W - kit.tw(tx, z, f)) / 2; fo = kit.font(f, z)
                    for b, v in ((10, .7), (3, .8)): c.drawString(tx, x, y + 2, fo, skia.Paint(AntiAlias=True, Color4f=skia.Color4f(0, 0, 0, v * a), Style=skia.Paint.kStrokeAndFill_Style, StrokeWidth=5, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, b)))
                    c.drawString(tx, x, y, fo, skia.Paint(AntiAlias=True, Color4f=kit.col(h, a)))
    return im


def compose(t):
    """Fill the stage with everything at time t; returns the camera, the light and the finishing options."""
    import scenes
    s = next((x for x in shots() if x.start <= t < x.end), shots()[-1]); u = t - s.start; sc = scenes.SCENES[s.id]; G = kit.G; G.begin(); st = desk_state(t); extra = {}
    if sc.get('own'): return sc['fn'](s, u, st, t)
    kit.desk(st, t); art, prev = sc['art'], s.prev and scenes.SCENES[s.prev.id].get('art'); k = ease(u, *TURN)
    if sc.get('turn', True) and u < TURN[1] and prev:
        kit.book(art, k, prev, 1.)
        if u < .75: scenes.SCENES[s.prev.id]['fn'](s.prev, s.prev.dur + u, 1 - ease(u, 0, .62))
    else: kit.book(art, open_=sc['open'](s, u) if 'open' in sc else 1.)
    q = sc['fn'](s, u, 1.) if u > .7 or not sc.get('turn', True) else None
    if isinstance(q, dict): extra = q
    L = dict(LIGHT); L.update(extra.get('light', {})); return camera(u, sc['cam'](s)), L, {a: b for a, b in extra.items() if a in ('dim', 'expo', 'grade')}
def tag(im, s, zh, h, k):
    """A paper tag in the corner of the picture: THEN or NOW."""
    im = im or skia.Surface.MakeRasterN32Premul(W, H); c = im.getCanvas(); c.save(); c.translate(250, 150); c.rotate(-3); c.scale(k, k); r = skia.Rect.MakeXYWH(-180, -98, 360, 196)
    c.drawRoundRect(r.makeOffset(6, 12), 14, 14, skia.Paint(AntiAlias=True, Color4f=skia.Color4f(0, 0, 0, .45), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 9))); c.drawRoundRect(r, 14, 14, kit.fill(h)); c.drawRoundRect(r.makeInset(9, 9), 9, 9, kit.pen(kit.CREAM, 3, .55)); kit.text(c, s, 0, 14, 96, kit.CREAM, 'big'); kit.text(c, zh, 0, 76, 56, kit.CREAM, 'zh'); c.restore(); return im
def frame(t, passes=None, caps=True):
    cam, L, o = compose(t); im = captions(t) if caps else None; g = o.pop('tag', None); im = tag(im, *g) if g else im; o['expo'] = 1.16 * o.get('expo', 1.)
    return kit.G.render(cam, L, over=im.toarray(colorType=skia.kRGBA_8888_ColorType).tobytes() if im else None, frame=round(t * FPS), passes=passes, shade=1. if caps else 0., **o)


def start(passes=40): kit.G = Stage(passes); return kit.G
def save(a, f):
    from PIL import Image
    (HERE / 'build/check').mkdir(exist_ok=True); Image.fromarray(a.copy()).save(HERE / f'build/check/{f}', quality=90)
def sheet(ids, n=9, passes=10):
    from PIL import Image
    start(passes)
    for i in ids:
        kit.G.reset(); s = shot(i); im = Image.new('RGB', (1920, 360 * math.ceil(n / 3)))
        for k in range(n): im.paste(Image.fromarray(frame(s.start + s.dur * (k + .5) / n).copy()).resize((640, 360), Image.LANCZOS), (k % 3 * 640, k // 3 * 360))
        im.save(HERE / f'build/check/{i}.jpg', quality=88)
def part(ids, passes=40):
    """Render whole shots, one file each."""
    G = start(passes); (HERE / 'build/parts').mkdir(parents=True, exist_ok=True)
    for i in ids:
        G.reset(); s = shot(i); a, b = round(s.start * FPS), round(s.end * FPS)
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p', '-c:v', 'libx264', '-preset', 'medium', '-crf', '14', '-tune', 'film', '-threads', '4', '-g', '60', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', str(HERE / f'build/parts/{i}.mkv')], stdin=subprocess.PIPE)
        for f in range(a, b): p.stdin.write(np.ascontiguousarray(frame(f / FPS)).tobytes())
        p.stdin.close(); assert p.wait() == 0; print('done', i, b - a, flush=True)
def render(ids=None, workers=3):
    """Share the shots among a few processes, longest first, then join them."""
    todo = sorted(ids or [s.id for s in shots()], key=lambda i: -shot(i).dur); jobs = [[] for _ in range(min(workers, len(todo)))]
    for i in todo: min(jobs, key=lambda j: sum(shot(x).dur for x in j)).append(i)
    ps = [subprocess.Popen([sys.executable, __file__, 'part', *j]) for j in jobs]
    assert not any([p.wait() for p in ps]); join()
def join():
    (HERE / 'build/parts/list.txt').write_text(''.join(f"file '{s.id}.mkv'\n" for s in shots()))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-i', str(HERE / 'build/parts/list.txt'), '-c', 'copy', str(HERE / 'build/picture.mkv')], check=True)


if __name__ == '__main__':
    cmd, *a = sys.argv[1:] or ['render']
    if cmd == 'still':
        start(int(os.environ.get('PASSES', 40)))
        for x in a:
            if ':' in x: i, d = x.split(':'); t = shot(i).start + float(d)
            else: t = float(x)
            save(frame(t), f"{x.replace(':', '_')}.jpg")
    if cmd == 'sheet': sheet(a)
    if cmd == 'part': part(a)
    if cmd == 'render': render(a)
    if cmd == 'join': join()
