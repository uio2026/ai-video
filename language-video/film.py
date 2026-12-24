"""python film.py sheet NAME shot,shot | at NAME seconds ... | in NAME shot:seconds ... | still seconds ... | render [shot ...] | join"""
import os, subprocess as sp, sys, time
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageDraw
from cues import *
from script import WORKERS, CRF
def total(): return round(timeline()['duration'] * FPS)
def frame(t, w=W, h=H, caps=True):
    from scenes import picture
    im = picture(t, w, h); return captions(im, t) if caps else im
def part(j):
    """One stretch of the film, encoded straight at delivery quality."""
    a, b = j; f = HERE / f'build/parts/{a:05d}.mkv'; tmp = f.with_suffix('.tmp.mkv')
    p = sp.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv:flags=bicubic+accurate_rnd,format=yuv420p', '-c:v', 'libx264', '-preset', 'slow', '-crf', str(CRF), '-tune', 'film', '-profile:v', 'high', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-x264-params', 'keyint=300:aq-mode=3', '-threads', '4', str(tmp)], stdin=sp.PIPE)
    for i in range(a, b): p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); assert p.wait() == 0; tmp.replace(f); return a
def jobs(longest=240):
    S = timeline()['S']; e = [round(s.start * FPS) for s in S] + [total()]; out = []
    for s, a, b in zip(S, e, e[1:]): n = -(-(b - a) // longest); k = [a + (b - a) * i // n for i in range(n + 1)]; out += [(s.id, x, y) for x, y in zip(k, k[1:])]
    return out
def render(only=()):
    """The shots named, or whatever is not there yet."""
    (HERE / 'build/parts').mkdir(parents=True, exist_ok=True); J = jobs(); todo = [(a, b) for i, a, b in J if (i in only if only else not (HERE / f'build/parts/{a:05d}.mkv').exists())]; t0 = time.time()
    with ProcessPoolExecutor(WORKERS) as ex:
        for n, a in enumerate(ex.map(part, todo)): print(f'{n + 1}/{len(todo)} from frame {a}, {time.time() - t0:.0f} s', flush=True)
    join()
def join():
    names = [f'{a:05d}.mkv' for _, a, _ in jobs()]; miss = [n for n in names if not (HERE / 'build/parts' / n).exists()]
    if miss: print('not rendered yet:', len(miss)); return
    (HERE / 'build/parts/list.txt').write_text(''.join(f"file '{n}'\n" for n in names)); sp.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-i', str(HERE / 'build/parts/list.txt'), '-c', 'copy', str(HERE / 'build/picture.mkv')], check=True); print('joined')
def small(t): im = Image.fromarray(frame(t, 960, 540)).resize((640, 360), Image.LANCZOS); d = ImageDraw.Draw(im); d.text((7, 5), f'{t:.1f} {at(t).id}', fill=(0, 0, 0)); d.text((6, 4), f'{t:.1f} {at(t).id}', fill=(255, 255, 0)); return im
def sheet(ts, name, cols=4):
    ims = [small(t) for t in ts]; o = Image.new('RGB', (640 * cols, 360 * -(-len(ims) // cols))); [o.paste(im, (640 * (i % cols), 360 * (i // cols))) for i, im in enumerate(ims)]; (HERE / 'build/check').mkdir(exist_ok=True, parents=True); o.save(HERE / f'build/check/{name}.jpg', quality=87)
def moments(ids):
    """A moment in every caption, and three in a shot without words."""
    out = []
    for i in ids: s = timeline()['by'][i]; out += [q['start'] + .7 * (q['end'] - q['start']) for l in s.lines for q in l['caps']] if s.lines else [s.start + s.dur * u for u in (.3, .6, .85)]
    return out
if __name__ == '__main__':
    c, *a = sys.argv[1:] or ['render']; (HERE / 'build/check').mkdir(exist_ok=True, parents=True)
    if c == 'render': render(a)
    if c == 'join': join()
    if c == 'sheet': sheet(moments(a[1].split(',') if len(a) > 1 else [s.id for s in timeline()['S']]), a[0])
    if c == 'at': sheet([float(x) for x in a[1:]], a[0])
    if c == 'in': sheet([timeline()['by'][k].start + float(v) for k, v in (x.split(':') for x in a[1:])], a[0])
    if c == 'still': [Image.fromarray(frame(float(x))).save(HERE / f'build/check/{float(x):.2f}.jpg', quality=93) for x in a]
