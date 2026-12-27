"""python film.py sheet NAME shot[,shot] [step] | at NAME seconds ... | in NAME shot:seconds ... | render [shot ...] | join"""
import os, subprocess as sp, sys, time
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageDraw
from look import *
from script import WORKERS, CRF
def total(): return round(timeline()['duration'] * FPS)
def frame(t):
    from scenes import picture
    return picture(t)
def part(j):
    """One stretch of the film, encoded straight at delivery quality. Its clock counts in thousandths of a frame, so that the parts join exactly."""
    a, b = j; f = HERE / f'build/parts/{a:05d}.mp4'; tmp = f.with_suffix('.tmp.mp4'); cv2.setNumThreads(1)
    p = sp.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv:flags=bicubic+accurate_rnd,format=yuv420p', '-c:v', 'libx264', '-preset', 'slow', '-crf', str(CRF), '-tune', 'animation', '-profile:v', 'high', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-x264-params', 'keyint=300:aq-mode=3', '-threads', '3', '-video_track_timescale', '30000', str(tmp)], stdin=sp.PIPE)
    for i in range(a, b): p.stdin.write(frame((i + .001) / FPS).tobytes())
    p.stdin.close(); assert p.wait() == 0; tmp.replace(f); return a
def jobs(longest=300):
    S = timeline()['S']; e = [round(s.start * FPS) for s in S] + [total()]; out = []
    for s, a, b in zip(S, e, e[1:]): n = -(-(b - a) // longest); k = [a + (b - a) * i // n for i in range(n + 1)]; out += [(s.id, x, y) for x, y in zip(k, k[1:])]
    return out
def render(only=()):
    """The shots named, or whatever is not there yet."""
    (HERE / 'build/parts').mkdir(parents=True, exist_ok=True); J = jobs(); todo = [(a, b) for i, a, b in J if (i in only if only else not (HERE / f'build/parts/{a:05d}.mp4').exists())]; t0 = time.time(); n = 0; all_ = sum(b - a for a, b in todo)
    with ProcessPoolExecutor(WORKERS) as ex:
        for (a, b), _ in zip(todo, ex.map(part, todo)): n += b - a; print(f'{n}/{all_} frames, {n / (time.time() - t0):.1f} a second', flush=True)
    join()
def join():
    J = jobs(); F = [HERE / f'build/parts/{a:05d}.mp4' for _, a, _ in J]; missing = [f.name for f in F if not f.exists()]; assert not missing, missing; keep = {f.name for f in F}; [f.unlink() for f in (HERE / 'build/parts').glob('*.mp4') if f.name not in keep]
    (HERE / 'build/parts/list.txt').write_text(''.join(f"file '{f.name}'\nduration {(b - a) / FPS:.9f}\n" for f, (_, a, b) in zip(F, J)), 'utf8'); sp.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', str(HERE / 'build/parts/list.txt'), '-c', 'copy', '-video_track_timescale', '30000', '-bsf:v', 'setts=pts=round(PTS/1000)*1000:dts=round(DTS/1000)*1000:duration=1000', str(HERE / 'build/picture.mp4')], check=True); print('joined', len(F))
def _small(t): cv2.setNumThreads(1); return cv2.resize(frame(t), (640, 360), interpolation=cv2.INTER_AREA)
def contact(name, T, cols=3, tags=None):
    with ProcessPoolExecutor(WORKERS) as ex: I = list(ex.map(_small, T))
    s = Image.new('RGB', (cols * 646, -(-len(I) // cols) * 378), 'white'); d = ImageDraw.Draw(s)
    for i, (im, t) in enumerate(zip(I, T)): x, y = i % cols * 646, i // cols * 378; s.paste(Image.fromarray(im), (x, y)); sh = at(t); d.text((x + 4, y + 362), f'{sh.id} {t - sh.start:.1f}  ({t:.1f})', fill='red')
    f = HERE / f'build/check/{name}.jpg'; f.parent.mkdir(parents=True, exist_ok=True); s.save(f, quality=86); print(f, len(I))
if __name__ == '__main__':
    cmd, *a = sys.argv[1:]
    if cmd == 'render': render(a)
    elif cmd == 'join': join()
    elif cmd == 'sheet':
        by = timeline()['by']; st = float(a[2]) if len(a) > 2 else 0; T = []
        for i in a[1].split(','):
            s = by[i]; T += list(np.arange(s.start + .4, s.end, st)) if st else [s.start + .3, s.start + 1.6] + [x for l in s.lines for x in ([q['start'] + (q['end'] - q['start']) * .62 for q in l['caps']] or [(l['start'] + l['end']) / 2])]
        contact(a[0], T)
    elif cmd == 'at': contact(a[0], [float(x) for x in a[1:]])
    elif cmd == 'in': by = timeline()['by']; contact(a[0], [by[x.split(':')[0]].start + float(x.split(':')[1]) for x in a[1:]])
    elif cmd == 'full': Image.fromarray(frame(float(a[1]))).save(HERE / f'build/check/{a[0]}.png')
