"""Put the shots together. python film.py sheet [ids...] | still SECONDS... | render [ids...]"""
import math, pathlib, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import engrave as T
from engrave import W, H, FPS, ease, ramp
HERE = pathlib.Path(__file__).parent


def film():
    import scenes
    return [(s, scenes.SCENES[s.id]) for s in T.shots()]
def captions(g, t):
    """The words stand in the plain margin under the note."""
    for s in T.shots():
        if not s.start - 1 < t < s.end + 1: continue
        for l in s.lines:
            for i, q in enumerate(l['caps']):
                a = ramp(t, q['start'], q['start'] + .08) * (1 - ramp(t, q['end'] - (.05 if i < len(l['caps']) - 1 else .2), q['end']))
                if a <= 0: continue
                for s_, y, z, f in ((q['en'], 970, 46, 'cap'), (q['zh'], 1030, 38, 'zh')): g.text(s_, W / 2, y, min(z, z * 1760 / T.tw(s_, z, f)), a, f, tuple(x * .72 for x in g.ink), halo=0)
def frame(t, caps=True):
    import scenes, note
    F = film(); i = next((i for i, x in enumerate(F) if x[0].start <= t < x[0].end), len(F) - 1); s, fn = F[i]; u = t - s.start; im = fn(s, u, t); n = note.Note.last; k = (u + 1 / FPS) / .55
    if i and k < 1:                                      # each new note comes out of the press from the left
        x = int(W * ease(k)); old = note.under(n.theme); im[:, x:] = old[:, x:]; im[:, max(0, x - 5):x, :3] = n.ink[::-1]
    if caps: captions(n, t)
    return im


def total(): return round(T.timeline()['duration'] * FPS)
def _part(a):
    i, f0, f1 = a; out = HERE / f'build/parts/{i:03}.mkv'
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'slow', '-crf', '24', '-profile:v', 'high', '-threads', '3', '-x264-params', 'keyint=300:aq-mode=3:chroma-qp-offset=-4', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', str(out)], stdin=subprocess.PIPE)
    for f in range(f0, f1): p.stdin.write(frame(f / FPS).tobytes())
    p.stdin.close(); assert p.wait() == 0; print(f'part {i} done', flush=True); return out
def render(only=None, workers=4):
    (HERE / 'build/parts').mkdir(parents=True, exist_ok=True); F = film(); n = total(); cuts = [round(s.start * FPS) for s, *_ in F] + [n]; jobs = [(i, cuts[i], cuts[i + 1]) for i in range(len(F))]
    todo = sorted((j for j in jobs if not only or F[j[0]][0].id in only), key=lambda j: j[1] - j[2])
    with ProcessPoolExecutor(workers) as ex: list(ex.map(_part, todo))
    (HERE / 'build/parts/list.txt').write_text(''.join(f"file '{j[0]:03}.mkv'\n" for j in jobs))
    if not all((HERE / f'build/parts/{j[0]:03}.mkv').exists() for j in jobs): print('some shots are not rendered yet, so the film is not joined'); return
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-i', str(HERE / 'build/parts/list.txt'), '-c', 'copy', str(HERE / 'build/picture.mkv')], check=True)
def sheet(ids, n=6, out='sheet'):
    from PIL import Image
    ts = [(s.start + s.dur * (i + .5) / n) for s, *_ in film() if s.id in ids for i in range(n)]; im = Image.new('RGB', (1920, 360 * math.ceil(len(ts) / 3)))
    for i, t in enumerate(ts): im.paste(Image.fromarray(frame(t)[..., [2, 1, 0]].copy()).resize((640, 360), Image.LANCZOS), (i % 3 * 640, i // 3 * 360))
    (HERE / 'build/check').mkdir(exist_ok=True, parents=True); im.save(HERE / f'build/check/{out}.jpg', quality=88)


if __name__ == '__main__':
    cmd, *a = sys.argv[1:] or ['render']
    if cmd == 'sheet': [sheet(x.split('=')[1].split(','), out=x.split('=')[0]) for x in a] if '=' in ''.join(a) else sheet(a)
    if cmd == 'still':
        from PIL import Image
        (HERE / 'build/check').mkdir(exist_ok=True, parents=True)
        for x in a: Image.fromarray(frame(float(x))[..., [2, 1, 0]].copy()).save(HERE / f'build/check/{x}.png')
    if cmd == 'render': render(a)
