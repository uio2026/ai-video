"""python film.py sheet NAME t0 t1 step | at NAME t t ... | still t [file] | render [shot ...] | join | rough"""
import subprocess as sp, sys, time
import numpy as np
from PIL import Image, ImageDraw
from timing import *
from window import Stage, HERE, W, H
N = round(END * FPS); _s = {}
def stage(w=W, h=H):
    if (w, h) not in _s: _s[w, h] = Stage(w, h)
    return _s[w, h]
def frame(t, w=W, h=H, sub=None):
    from scenes import scene, FAST
    return stage(w, h).draw(scene, t, sub or FAST.get(shot(t), -2))
ENC = ['-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'slow', '-crf', '19', '-tune', 'film', '-profile:v', 'high', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-x264-params', 'keyint=300:aq-mode=3', '-threads', '4']
def part(job):
    """One stretch of the film, encoded straight at delivery quality."""
    a, b, w, h, d = job; f = HERE / f'build/{d}/{a:05d}.mkv'; tmp = f.with_suffix('.tmp.mkv'); p = sp.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-r', str(FPS), '-i', '-', *ENC, str(tmp)], stdin=sp.PIPE)
    for i in range(a, b): p.stdin.write(frame(i / FPS, w, h, 1 if d == 'rough' else None).tobytes())
    p.stdin.close(); assert p.wait() == 0; tmp.replace(f); return a
def jobs(only=(), w=W, h=H, d='parts', longest=150):
    out = []
    for (n, a), (_, b) in zip(SHOTS, [*SHOTS[1:], ('', END)]):
        a, b = round(a * FPS), round(b * FPS); k = -(-(b - a) // longest); e = [a + (b - a) * i // k for i in range(k + 1)]; out += [(n, x, y, w, h, d) for x, y in zip(e, e[1:])]
    return [j[1:] for j in out if not only or j[0] in only], [j[1] for j in out]
def render(only=(), w=W, h=H, d='parts', workers=3):
    from concurrent.futures import ProcessPoolExecutor
    (HERE / 'build' / d).mkdir(parents=True, exist_ok=True); todo, _ = jobs(only, w, h, d); t0 = time.time()
    with ProcessPoolExecutor(workers) as ex:
        for i, a in enumerate(ex.map(part, todo)): print(f'{i + 1}/{len(todo)} from frame {a}, {time.time() - t0:.0f} s', flush=True)
    join(d)
def join(d='parts'):
    names = [f'{a:05d}.mkv' for a in jobs()[1]]; miss = [n for n in names if not (HERE / f'build/{d}' / n).exists()]
    if miss: print('not rendered yet:', len(miss)); return
    (HERE / f'build/{d}/list.txt').write_text(''.join(f"file '{n}'\n" for n in names)); sp.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-i', str(HERE / f'build/{d}/list.txt'), '-c', 'copy', str(HERE / f"build/{'picture' if d == 'parts' else d}.mkv")], check=True)
def sheet(ts, out, cols=4, w=480):
    h = w * 9 // 16; o = Image.new('RGB', (w * cols, h * -(-len(ts) // cols))); (HERE / 'build/check').mkdir(exist_ok=True, parents=True)
    for k, t in enumerate(ts): im = Image.fromarray(frame(t, 960, 540, 1)).resize((w, h), Image.LANCZOS); ImageDraw.Draw(im).text((6, 4), f'{t:.2f}', fill=(255, 255, 0)); o.paste(im, (w * (k % cols), h * (k // cols)))
    o.save(HERE / f'build/check/{out}.jpg', quality=88)
if __name__ == '__main__':
    c, *a = sys.argv[1:]
    if c == 'render': render(a)
    elif c == 'rough': render(a, 960, 540, 'rough', 3)
    elif c == 'join': join(*a)
    elif c == 'still': Image.fromarray(frame(float(a[0]))).save(HERE / 'build/check' / (a[1] if len(a) > 1 else 'still.jpg'), quality=92)
    elif c == 'at': sheet([float(x) for x in a[1:]], a[0])
    else: t0, t1, st = map(float, a[1:4]); sheet(list(np.arange(t0, t1, st)), a[0])
