"""python film.py sheet NAME=shot,shot ... | at NAME shot:seconds ... | still SECONDS ... | render [shots ...]"""
import subprocess, sys
from concurrent.futures import ProcessPoolExecutor
from scenes import *
S = timeline()['S']; _s = {}; _last = {}; _cap = {}; ON = 12      # twelve drawings a second
def total(): return round(timeline()['duration'] * FPS)
def cfont(n, z, w=None):
    k = n, round(z)
    if k not in _cap: f = ImageFont.truetype(str(HERE / f'build/fonts/{n}.ttf'), k[1]); w and f.set_variation_by_axes([w]); _cap[k] = f
    return _cap[k]
def captions(im, t):
    """Chinese, which is spoken, over English, both in ink on a patch of bare paper."""
    s = next((s for s in S if s.start <= t < s.end + .3), None)
    for l in s.lines if s else ():
        for q in l['caps']:
            if not q['start'] < t < q['end']: continue
            a = min((t - q['start']) / .12, (q['end'] - t) / .12, 1); k = q['zh'], im.shape[0]
            if k not in _cap:
                h, w = im.shape[:2]; z = h / 1080; o = Image.new('RGBA', (w, h)); d = ImageDraw.Draw(o)
                for tx, f, size, y, c, wt in ((q['zh'], 'NotoSerifSC', 43, 984, (30, 27, 26), 650), (q['en'], 'Cormorant', 38, 1036, (92, 44, 28), 700)): L = cfont(f, size * z, wt).getlength(tx); d.text((w / 2, y * z), tx, font=cfont(f, size * z * min(1, 1660 * z / L), wt), fill=(*c, 255), anchor='ms')
                o = np.asarray(o).astype('f4'); m = o[..., 3] / 255; sh = np.clip(cv2.GaussianBlur(m, (0, 0), 9 * z) * 2.4 + cv2.GaussianBlur(m, (0, 0), 30 * z) * 2.6, 0, .90); _cap[k] = m[..., None], o[..., :3], sh[..., None]
            m, c, sh = _cap[k]; y0 = int(im.shape[0] * .83); x = im[y0:, :, :3].astype('f4'); x += (np.array([233, 226, 208], 'f4') - x) * sh[y0:] * a; x += (c[y0:] - x) * m[y0:] * a; im[y0:, :, :3] = np.clip(x + .5, 0, 255)
    return im
def picture(s, t, w, h):
    if (w, h) not in _s: _s[w, h] = Stage(w, h)
    k = int(t * ON + 1e-4); T = k / ON; sh = Sheet(k % 3); v = SCENES[s.id](s, T, sh) or {}; f = v.get('fade_ink', 1.)
    if f < 1:
        for a in sh.v: a[:, 4] *= f
        sh.texts = [(*x[:5], x[5] * f, *x[6:]) for x in sh.texts]
    G = s.start + t; fade = round(ss(0, 1.2, G) * (1 - ss(S[-1].end - 1.6, S[-1].end - .15, G)), 3); return _s[w, h].draw(sh, v.get('view', (960, 540, 1.)), k % 5, fade, v.get('run', 0.))
def frame(t, w=W, h=H, caps=True):
    i = next((i for i, s in enumerate(S) if s.start <= t < s.end), len(S) - 1); s = S[i]; u = t - s.start; X = .7; g = int(t * FPS + .5)
    key = i, int(u * ON + 1e-4), w, u < X and g, t < 1.3 and g, t > S[-1].end - 1.8 and g
    if _last.get('k') != key:
        im = picture(s, u, w, h)
        if i and u < X: b = picture(S[i - 1], S[i - 1].dur - 1 / ON, w, h).astype('f4'); im = np.clip(b + (im.astype('f4') - b) * ss(0, X, u), 0, 255).astype('u1')      # the next sheet is laid over the last one
        _last['im'], _last['k'] = im, key
    return captions(_last['im'].copy(), t) if caps else _last['im'].copy()
def _part(a):
    i, f0, f1 = a; out = HERE / f'build/parts/{i:04}.mkv'; tmp = out.with_suffix('.tmp.mkv')
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'slow', '-crf', '18', '-profile:v', 'high', '-threads', '3', '-x264-params', 'keyint=300:aq-mode=3', '-tune', 'film', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', str(tmp)], stdin=subprocess.PIPE)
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
