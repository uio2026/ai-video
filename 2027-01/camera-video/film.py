"""python film.py sheet NAME shot[,shot] [step] | at NAME seconds ... | in NAME shot:seconds ... | full NAME seconds | render [shot ...] | join"""
import subprocess as sp, sys, time
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageDraw
from look import *
from script import WORKERS, CRF
def total(): return round(timeline()['duration'] * FPS)
def frame(t):
    from scenes import picture_at
    return picture_at(t)
def part(j):
    """One stretch of the film, encoded straight at delivery quality. Its clock counts in thousandths of a frame, so that the parts join exactly."""
    a, b = j; f = HERE / f'build/parts/{a:05d}.mp4'; tmp = f.with_suffix('.tmp.mp4')
    p = sp.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv:flags=bicubic+accurate_rnd,format=yuv420p', '-c:v', 'libx264', '-preset', 'slow', '-crf', str(CRF), '-tune', 'film', '-profile:v', 'high', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-x264-params', 'keyint=300:aq-mode=3', '-threads', '6', '-video_track_timescale', '30000', str(tmp)], stdin=sp.PIPE)
    for i in range(a, b): p.stdin.write(frame((i + .001) / FPS).tobytes())
    p.stdin.close(); assert p.wait() == 0; tmp.replace(f); return a
def closing():
    """The frame on which the shutter has closed: everything before it falls on the plate."""
    from scenes import all_beats
    return math.ceil(next(b['at'] for b in all_beats() if b.get('sum')) * FPS)
def jobs(longest=300):
    S = timeline()['S']; e = [round(s.start * FPS) for s in S] + [total()]; out = []; z = closing()
    for s, a, b in zip(S, e, e[1:]):
        for a, b in ([(a, z), (z, b)] if a < z < b else [(a, b)]): n = -(-(b - a) // longest); k = [a + (b - a) * i // n for i in range(n + 1)]; out += [(s.id, x, y) for x, y in zip(k, k[1:])]
    return out
def render(only=()):
    """The shots named, or whatever is not there yet."""
    (HERE / 'build/parts').mkdir(parents=True, exist_ok=True); J = jobs(); z = closing(); todo = [(a, b) for i, a, b in J if (i in only if only else not (HERE / f'build/parts/{a:05d}.mp4').exists())]; t0 = time.time(); n = 0; before = [j for j in todo if j[0] < z]; after = [(a, b) for i, a, b in J if z <= a and (i == 'plate' or (a, b) in todo)] if before else [j for j in todo if j[0] >= z]; all_ = len(before) and sum(b - a for a, b in before); m = sum(b - a for a, b in after)
    for what in (before, after):
        if what is after and before: add_up()
        with ProcessPoolExecutor(WORKERS) as ex:
            for (a, b), _ in zip(what, ex.map(part, what)): n += b - a; print(f'{n}/{all_ + m} frames, {n / (time.time() - t0):.1f} a second', flush=True)
    join()
def lay(j):
    """The sum of the pictures in one stretch of the film, and how many there are."""
    f, w, h = j; p = sp.Popen(['ffmpeg', '-v', 'error', '-threads', '3', '-i', str(f), '-vf', f'scale={w}:{h}:flags=area+accurate_rnd:in_color_matrix=bt709:in_range=tv,format=rgb24', '-f', 'rawvideo', '-'], stdout=sp.PIPE); o = np.zeros((h, w, 3), 'f8'); n = 0
    while True:
        b = p.stdout.read(w * h * 3 * 30)
        if not b: break
        a = np.frombuffer(b, 'u1').reshape(-1, h, w, 3); o += a.sum(0, dtype='f8'); n += len(a)
    assert p.wait() == 0; return o, n
def add_up():
    """Every picture of the film up to the moment when the shutter closes, added up and divided by their number. This is the plate that is developed at the end."""
    z = closing(); F = [HERE / f'build/parts/{a:05d}.mp4' for _, a, _ in jobs() if a < z]; assert all(f.exists() for f in F)
    with ProcessPoolExecutor(WORKERS) as ex: R = list(ex.map(lay, [(f, 960, 540) for f in F]))
    n = sum(k for _, k in R); assert n == z, (n, z); a = sum(o for o, _ in R) / n; np.save(HERE / 'build/sum.npy', a.astype('f4')); print(f'{n} pictures added up; from {a.min():.1f} to {a.max():.1f}', flush=True)
def join():
    J = jobs(); F = [HERE / f'build/parts/{a:05d}.mp4' for _, a, _ in J]; missing = [f.name for f in F if not f.exists()]; assert not missing, missing; keep = {f.name for f in F}; [f.unlink() for f in (HERE / 'build/parts').glob('*.mp4') if f.name not in keep]
    (HERE / 'build/parts/list.txt').write_text(''.join(f"file '{f.name}'\nduration {(b - a) / FPS:.9f}\n" for f, (_, a, b) in zip(F, J)), 'utf8'); sp.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', str(HERE / 'build/parts/list.txt'), '-c', 'copy', '-video_track_timescale', '30000', '-bsf:v', 'setts=pts=round(PTS/1000)*1000:dts=round(DTS/1000)*1000:duration=1000', str(HERE / 'build/picture.mp4')], check=True); print('joined', len(F))
def contact(name, T, cols=5):
    s = Image.new('RGB', (cols * 390, -(-len(T) // cols) * 236), 'white'); d = ImageDraw.Draw(s)
    for i, t in enumerate(T): x, y = i % cols * 390, i // cols * 236; s.paste(Image.fromarray(frame(t)).resize((384, 216), Image.LANCZOS), (x, y)); sh = at(t); d.text((x + 4, y + 218), f'{sh.id} {t - sh.start:.1f}  ({t:.1f})', fill='red')
    f = HERE / f'build/check/{name}.jpg'; f.parent.mkdir(parents=True, exist_ok=True); s.save(f, quality=86); print(f, len(T))
if __name__ == '__main__':
    cmd, *a = sys.argv[1:]
    if cmd == 'render': render(a)
    elif cmd == 'join': join()
    elif cmd == 'sum': add_up()
    elif cmd == 'sheet':
        by = timeline()['by']; st = float(a[2]) if len(a) > 2 else 0; T = []
        for i in a[1].split(','): s = by[i]; T += [float(x) for x in np.arange(s.start + .4, s.end, st)] if st else [s.start + 1.] + [q['start'] + (q['end'] - q['start']) * .75 for l in s.lines for q in l['caps']]
        contact(a[0], T)
    elif cmd == 'at': contact(a[0], [float(x) for x in a[1:]])
    elif cmd == 'in': by = timeline()['by']; contact(a[0], [by[x.split(':')[0]].start + float(x.split(':')[1]) for x in a[1:]])
    elif cmd == 'full': Image.fromarray(frame(float(a[1]))).save(HERE / f'build/check/{a[0]}.png')
