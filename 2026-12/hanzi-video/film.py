"""Put the shots together. python film.py sheet [ids...] | still SECONDS... | render [ids...]"""
import math, os, pathlib, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np, skia
import matter as M
from matter import W, H, FPS, ease, ramp
HERE = pathlib.Path(__file__).parent
HARD = {'typing', 'clerk', 'voice'}                      # shots that start on a cut


def film():
    import scenes, scenes_b
    return [(s, scenes.SCENES[s.id]) for s in M.shots() if s.id in scenes.SCENES]
def captions(t, S):
    k = M.L['top'].getCanvas()
    if S.lines: k.drawRect(skia.Rect.MakeXYWH(0, 840, W, 240), skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, 840), (0, 985)], [M.col('#050403', 0), M.col('#050403', .78)])))
    for s in M.shots():
        if not s.start - 1 < t < s.end + 1: continue
        for l in s.lines:
            for i, q in enumerate(l['caps']):
                a = ramp(t, q['start'], q['start'] + .1) * (1 - ramp(t, q['end'] - (.05 if i < len(l['caps']) - 1 else .2), q['end']))
                if a <= 0: continue
                for s_, y, z, f, kk in ((q['en'], 978, 42, 'cap', 'white'), (q['zh'], 1031, 33, 'zh', '#e9c98a')):
                    z = min(z, z * 1640 / M.tw(s_, z, f)); x = (W - M.tw(s_, z, f)) / 2; fo = M.font(f, z)
                    for b, v in ((8, .7), (2.5, .8)): k.drawString(s_, x, y + 2, fo, skia.Paint(AntiAlias=True, Color=M.col('#050403', v * a), Style=skia.Paint.kStrokeAndFill_Style, StrokeWidth=5, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, b)))
                    k.drawString(s_, x, y, fo, M.paint(kk, a))
def frame(t, caps=True):
    F = film(); i = next((i for i, x in enumerate(F) if x[0].start <= t < x[0].end), len(F) - 1); s, fn = F[i]; u = t - s.start; M.begin(t); q = dict(fn(s, u) or {})          # a copy: several shots share one set of settings
    nxt = F[i + 1][0].id if i + 1 < len(F) else ''; last = i == len(F) - 1
    q['fade'] = q.get('fade', 1.) * (1 if s.id in HARD else ease(u, 0, .35)) * (1 if nxt in HARD else 1 - ease(u, s.dur - (.9 if last else .28), s.dur - .02))
    if caps: captions(t, s)
    return M.finish(**q)


def total(): return round(M.timeline()['duration'] * FPS)
def _part(a):
    i, f0, f1 = a; out = HERE / f'build/parts/{i:03}.mkv'
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'slow', '-crf', '19', '-profile:v', 'high', '-threads', '3', '-x264-params', 'keyint=300:aq-mode=3', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', str(out)], stdin=subprocess.PIPE)
    for f in range(f0, f1): p.stdin.write(frame(f / FPS).tobytes())
    p.stdin.close(); assert p.wait() == 0; print(f'part {i} done', flush=True); return out
def render(only=None, workers=5):
    (HERE / 'build/parts').mkdir(parents=True, exist_ok=True); F = film(); n = total(); cuts = [round(s.start * FPS) for s, *_ in F] + [n]; jobs = [(i, cuts[i], cuts[i + 1]) for i in range(len(F))]
    todo = sorted((j for j in jobs if not only or F[j[0]][0].id in only), key=lambda j: j[1] - j[2])
    with ProcessPoolExecutor(workers) as ex: list(ex.map(_part, todo))
    (HERE / 'build/parts/list.txt').write_text(''.join(f"file '{j[0]:03}.mkv'\n" for j in jobs))
    if not all((HERE / f'build/parts/{j[0]:03}.mkv').exists() for j in jobs): print('some shots are not rendered yet, so the film is not joined'); return
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-i', str(HERE / 'build/parts/list.txt'), '-c', 'copy', str(HERE / 'build/picture.mkv')], check=True)
def sheet(ids, n=6, out='sheet'):
    from PIL import Image
    ts = [(s.start + s.dur * (i + .5) / n) for s, *_ in film() if s.id in ids for i in range(n)]; im = Image.new('RGB', (1920, 360 * math.ceil(len(ts) / 3)))
    for i, t in enumerate(ts): im.paste(Image.fromarray(frame(t)[..., :3].copy()).resize((640, 360), Image.LANCZOS), (i % 3 * 640, i // 3 * 360))
    (HERE / 'build/check').mkdir(exist_ok=True, parents=True); im.save(HERE / f'build/check/{out}.jpg', quality=88)


if __name__ == '__main__':
    cmd, *a = sys.argv[1:] or ['render']
    if cmd == 'sheet': [sheet(x.split('=')[1].split(','), out=x.split('=')[0]) for x in a] if '=' in ''.join(a) else sheet(a)
    if cmd == 'still':
        from PIL import Image
        (HERE / 'build/check').mkdir(exist_ok=True, parents=True)
        for x in a: Image.fromarray(frame(float(x))[..., :3].copy()).save(HERE / f'build/check/{x}.png')
    if cmd == 'render': render(a)
