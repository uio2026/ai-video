"""python film.py sheet NAME=shot,shot ... | at NAME shot:seconds ... | still SECONDS ... | render [shots ...]"""
import subprocess, sys
from concurrent.futures import ProcessPoolExecutor
from scenes import *
S = timeline()['S']; _s = {}; RAW = {'behind': (0, 1)}                     # shots that begin or end with their own transition
def total(): return round(timeline()['duration'] * FPS)
def frame(t, w=W, h=H, caps=True):
    if (w, h) not in _s: _s[w, h] = Stage(w, h)
    s = next((s for s in S if s.start <= t < s.end), S[-1]); u = t - s.start
    def go(p):
        a, b = RAW.get(s.id, (s is not S[0], s is not S[-1]))
        if a: p.lift = max(p.lift, 1 - ss(0, .42, u))
        if b: p.lift = max(p.lift, ss(s.dur - .30, s.dur, u))
        SCENES[s.id](s, u, p)
    im = _s[w, h].draw(go, t); return captions(im, t) if caps else im
def _part(a):
    i, f0, f1 = a; out = HERE / f'build/parts/{i:05}.mkv'; tmp = out.with_suffix('.tmp.mkv')
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'slow', '-crf', '19', '-profile:v', 'high', '-threads', '3', '-x264-params', 'keyint=300:aq-mode=3', '-tune', 'film', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', str(tmp)], stdin=subprocess.PIPE)
    for f in range(f0, f1): p.stdin.write(frame(f / FPS + 1e-6).tobytes())
    p.stdin.close(); assert p.wait() == 0; tmp.replace(out); print('done', i, flush=True)
def join(jobs):
    """Each stretch is listed with its exact length: the files count in milliseconds, and 61 rounded lengths add up to a frame."""
    (HERE / 'build/parts/list.txt').write_text(''.join(f"file '{a:05}.mkv'\nduration {(b - a) / FPS:.9f}\n" for _, a, b in jobs))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-i', str(HERE / 'build/parts/list.txt'), '-c', 'copy', str(HERE / 'build/picture.mkv')], check=True)
def cut(longest=300):
    cuts = [round(s.start * FPS) for s in S] + [total()]; jobs = []
    for s, a, b in zip(S, cuts, cuts[1:]): n = -(-(b - a) // longest); e = [a + (b - a) * k // n for k in range(n + 1)]; jobs += [(s.id, x, y) for x, y in zip(e, e[1:])]
    return jobs
def render(only=None, workers=6):
    """Shots are cut into stretches of ten seconds, drawn side by side and joined without encoding them again."""
    (HERE / 'build/parts').mkdir(parents=True, exist_ok=True); jobs = cut()
    todo = [(a, a, b) for i, a, b in jobs if not only or i in only]
    with ProcessPoolExecutor(workers) as ex: list(ex.map(_part, sorted(todo, key=lambda j: j[1] - j[2])))
    assert all((HERE / f'build/parts/{a:05}.mkv').exists() for _, a, _ in jobs), 'some stretches are not rendered yet'; join(jobs)
def sheet(ts, out):
    im = Image.new('RGB', (1920, 360 * math.ceil(len(ts) / 3)))
    for i, t in enumerate(ts): im.paste(Image.fromarray(frame(t, 1280, 720)[..., :3]).resize((640, 360), Image.LANCZOS), (i % 3 * 640, i // 3 * 360))
    (HERE / 'build/check').mkdir(exist_ok=True, parents=True); im.save(HERE / f'build/check/{out}.jpg', quality=88)
if __name__ == '__main__':
    cmd, *a = sys.argv[1:] or ['render']; D = {s.id: s for s in S}
    if cmd == 'sheet':
        for x in a: n, ids = x.split('='); ids = ids.split(','); sheet([D[k].start + max(D[k].c(l, c) + .75 * (D[k].lines[l]['caps'][c]['end'] - D[k].lines[l]['caps'][c]['start']), .1) if D[k].lines else 0 for k in ids for l, L in enumerate(D[k].lines) for c in range(len(L['caps']))] + [D[k].start + D[k].dur * v for k in ids if not D[k].lines for v in (.3, .5, .8)], n)
    if cmd == 'at': sheet([D[k].start + float(v) for k, v in (x.split(':') for x in a[1:])], a[0])
    if cmd == 'still':
        for x in a: Image.fromarray(frame(float(x))[..., :3]).save(HERE / f'build/check/{x}.jpg', quality=92)
    if cmd == 'render': render(a)
