"""python film.py sheet NAME=shot,shot ... | at NAME shot:seconds ... | still SECONDS ... | render [shots ...]"""
import subprocess, sys
from concurrent.futures import ProcessPoolExecutor
from scenes import *
S = timeline()['S']; _s = {}; _last = {}
def total(): return round(timeline()['duration'] * FPS)
def frame(t, w=W, h=H, sub=6, caps=True):
    """The office moves on twos; the experiments run at full speed and in exact greys, without grain."""
    if (w, h, sub) not in _s: _s[w, h, sub] = Stage(w, h, sub)
    s = next((s for s in S if s.start <= t < s.end), S[-1]); k = int((t - s.start) * 15 + 1e-4); fade = round(ss(0, .6, t) * (1 - ss(S[-1].end - 1.3, S[-1].end - .15, t)), 3); key = s.id, k, w, sub, fade
    if _last.get('k') != key or _last.get('flat'):
        T0['t'] = s.start; q = SCENES[s.id](s, k / 15)
        if 'flat' in q:
            r = SCENES[s.id](s, t - s.start); q = r if 'flat' in r else q; im = np.clip(q['flat'] + .5, 0, 255).astype('u1'); im = np.dstack([im, np.full(im.shape[:2], 255, 'u1')]); _last['im'] = im if (w, h) == (W, H) else np.asarray(Image.fromarray(im).resize((w, h), Image.LANCZOS)); _last['flat'] = True
        else: _last['im'] = _s[w, h, sub].draw(q, k, fade); _last['flat'] = False
        _last['k'] = key
    return captions(_last['im'].copy(), t) if caps else _last['im'].copy()
def _part(a):
    i, f0, f1 = a; out = HERE / f'build/parts/{i:04}.mkv'; tmp = out.with_suffix('.tmp.mkv')
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'slow', '-crf', '20', '-profile:v', 'high', '-threads', '3', '-x264-params', 'keyint=300:aq-mode=3', '-tune', 'film', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', str(tmp)], stdin=subprocess.PIPE)
    for f in range(f0, f1): p.stdin.write(frame(f / FPS).tobytes())
    p.stdin.close(); assert p.wait() == 0; tmp.replace(out); print('done', i, flush=True)
def render(only=None, workers=4, longest=300):
    """Shots are cut into stretches of ten seconds, drawn side by side and joined without encoding them again."""
    (HERE / 'build/parts').mkdir(parents=True, exist_ok=True); cuts = [round(s.start * FPS) for s in S] + [total()]; jobs = []
    for s, a, b in zip(S, cuts, cuts[1:]): n = -(-(b - a) // longest); e = [a + (b - a) * k // n for k in range(n + 1)]; jobs += [(s.id, x, y) for x, y in zip(e, e[1:])]
    todo = [(a, a, b) for i, a, b in jobs if not only or i in only]
    with ProcessPoolExecutor(workers) as ex: list(ex.map(_part, sorted(todo, key=lambda j: j[1] - j[2])))
    names = [f'{a:04}.mkv' for _, a, _ in jobs]; (HERE / 'build/parts/list.txt').write_text(''.join(f"file '{n}'\n" for n in names)); assert all((HERE / 'build/parts' / n).exists() for n in names), 'some stretches are not rendered yet'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-i', str(HERE / 'build/parts/list.txt'), '-c', 'copy', str(HERE / 'build/picture.mkv')], check=True)
def sheet(ts, out):
    im = Image.new('RGB', (1920, 360 * math.ceil(len(ts) / 3)))
    for i, t in enumerate(ts): im.paste(Image.fromarray(frame(t, 1280, 720, 3)[..., :3]).resize((640, 360), Image.LANCZOS), (i % 3 * 640, i // 3 * 360))
    (HERE / 'build/check').mkdir(exist_ok=True, parents=True); im.save(HERE / f'build/check/{out}.jpg', quality=88)
if __name__ == '__main__':
    cmd, *a = sys.argv[1:] or ['render']; D = {s.id: s for s in S}
    if cmd == 'sheet':
        for x in a: n, ids = x.split('='); ids = ids.split(','); sheet([D[k].start + max(D[k].c(l, c) + .75 * (D[k].lines[l]['caps'][c]['end'] - D[k].lines[l]['caps'][c]['start']), .1) if D[k].lines else 0 for k in ids for l, L in enumerate(D[k].lines) for c in range(len(L['caps']))] + [D[k].start + D[k].dur * v for k in ids if not D[k].lines for v in (.3, .5, .8)], n)
    if cmd == 'at': sheet([D[k].start + float(v) for k, v in (x.split(':') for x in a[1:])], a[0])
    if cmd == 'still':
        for x in a: Image.fromarray(frame(float(x))[..., :3]).save(HERE / f'build/check/{x}.jpg', quality=92)
    if cmd == 'render': render(a)
