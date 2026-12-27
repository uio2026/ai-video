"""Put the shots together. python film.py sheet NAME=shot,shot ... | at NAME shot:seconds ... | still SECONDS ... | render [shots ...]"""
import math, pathlib, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import leaflet as T
from leaflet import W, H, FPS, INK, WHITE, ramp
HERE = pathlib.Path(__file__).parent


def film():
    import scenes, scenes_b
    return [(s, scenes.SCENES[s.id]) for s in T.shots()]
def captions(im, t):
    """The words stand in a box with a black line round it, like a note on the sheet."""
    p = None
    for s in T.shots():
        if not s.start - 1 < t < s.end + 1: continue
        for l in s.lines:
            for i, q in enumerate(l['caps']):
                a = ramp(t, q['start'], q['start'] + .08) * (1 - ramp(t, q['end'] - (.05 if i < len(l['caps']) - 1 else .2), q['end']))
                if a <= 0: continue
                p = p or T.Pen(im); z1, z2 = (min(z, z * 1700 / T.tw(s_, z, f)) for s_, z, f in ((q['en'], 45, 'body'), (q['zh'], 38, 'zh'))); w = max(T.tw(q['en'], z1, 'body'), T.tw(q['zh'], z2, 'zh')) / 2 + 36
                p.rect(W / 2 - w, 916, 2 * w, 134, WHITE, a, 12, 4); p.text(q['en'], W / 2, 970, z1, a, 'body'); p.text(q['zh'], W / 2, 1025, z2, a, 'zh')
    return im
SLIDE = .5
def frame(t, caps=True):
    import scenes
    F = film(); i = next((i for i, x in enumerate(F) if x[0].start <= t < x[0].end), len(F) - 1); s, fn = F[i]; im = np.ascontiguousarray(fn(s, t - s.start, t))
    if i and t - s.start < SLIDE: o, f = F[i - 1]; im = scenes.slide(np.ascontiguousarray(f(o, t - o.start, t)), im, (t - s.start + 1 / FPS) / SLIDE, 'y' if i % 2 else 'x', True)      # the sheet moves on to its next fold
    if caps: im = captions(im, t)
    return im


def total(): return round(T.timeline()['duration'] * FPS)
def _part(a):
    i, f0, f1 = a; out = HERE / f'build/parts/{i:03}.mkv'
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'slow', '-crf', '18', '-profile:v', 'high', '-threads', '3', '-x264-params', 'keyint=300:aq-mode=3:chroma-qp-offset=-4', '-tune', 'animation', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', str(out)], stdin=subprocess.PIPE)
    for f in range(f0, f1): p.stdin.write(frame(f / FPS).tobytes())
    p.stdin.close(); assert p.wait() == 0; print(f'part {i} done', flush=True); return out
def render(only=None, workers=4):
    (HERE / 'build/parts').mkdir(parents=True, exist_ok=True); F = film(); n = total(); cuts = [round(s.start * FPS) for s, *_ in F] + [n]; jobs = [(i, cuts[i], cuts[i + 1]) for i in range(len(F))]
    todo = sorted((j for j in jobs if not only or F[j[0]][0].id in only), key=lambda j: j[1] - j[2])
    with ProcessPoolExecutor(workers) as ex: list(ex.map(_part, todo))
    (HERE / 'build/parts/list.txt').write_text(''.join(f"file '{j[0]:03}.mkv'\n" for j in jobs))
    if not all((HERE / f'build/parts/{j[0]:03}.mkv').exists() for j in jobs): print('some shots are not rendered yet, so the film is not joined'); return
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-i', str(HERE / 'build/parts/list.txt'), '-c', 'copy', str(HERE / 'build/picture.mkv')], check=True)
def sheet(ts, out):
    from PIL import Image
    im = Image.new('RGB', (1920, 360 * math.ceil(len(ts) / 3)))
    for i, t in enumerate(ts): im.paste(Image.fromarray(frame(t)[..., [2, 1, 0]].copy()).resize((640, 360), Image.LANCZOS), (i % 3 * 640, i // 3 * 360))
    (HERE / 'build/check').mkdir(exist_ok=True, parents=True); im.save(HERE / f'build/check/{out}.jpg', quality=88)


if __name__ == '__main__':
    cmd, *a = sys.argv[1:] or ['render']; S = {s.id: s for s in T.shots()}
    if cmd == 'sheet':
        for x in a: n, ids = x.split('='); N = 12 if ',' not in ids else 6; sheet([S[k].start + S[k].dur * (i + .5) / N for k in ids.split(',') for i in range(N)], n)
    if cmd == 'at': sheet([S[k].start + float(v) for k, v in (x.split(':') for x in a[1:])], a[0])
    if cmd == 'still':
        from PIL import Image
        for x in a: Image.fromarray(frame(float(x))[..., [2, 1, 0]].copy()).save(HERE / f'build/check/{x}.png')
    if cmd == 'render': render(a)
