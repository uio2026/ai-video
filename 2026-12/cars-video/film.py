"""Draw the film from its pictures (shots.py), captions and notes.

python film.py clips          cut the archive film into build/clips, straightened, enlarged and slowed where needed
python film.py render [n]     draw every missing part (one minute each), n side by side, and join them into build/picture.mkv
python film.py part N ...     draw these parts again
python film.py still S ...    single frames into build/look;  python film.py sheet N ...  contact sheets of parts
"""
import json, math, os, subprocess as sp, sys
from bisect import bisect_right
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from functools import lru_cache
from pathlib import Path
import cv2, numpy as np
os.chdir(Path(__file__).resolve().parent); cv2.setNumThreads(2)
import cards
from shots import plan
W, H, FPS, PART = 1920, 1080, 30, 1800
P, JOBS, TOTAL = plan(); T0 = [p[0] for p in P]; T = json.loads(Path('build/timeline.json').read_text('utf8')); CAPS = [q for s in T['shots'] for l in s['lines'] for q in l['caps']]; C0 = [q['start'] for q in CAPS]; N = math.ceil(TOTAL * FPS)
SIGNS = [s for s in T['shots'] if s['id'].endswith('.sign')]; FILMS = json.loads(Path('archive.json').read_text('utf8')); PHOTOS = json.loads(Path('photos.json').read_text('utf8')); COLOUR = {'dreaming', 'corvair', 'freeway', 'suburbs', 'styling'}
HD = {'handsall': 'https://archive.org/download/masterhandscomplete4kh264/Master_Hands_complete_4K_h264.mov', 'freeway': 'https://archive.org/download/202248_Freeway_Driving/202248_Freeway_Driving_master.intros.mov'}      # big scans, read from where they are: only the seconds needed
SLOW = {'market1906': .8, 'fordcars': .8, 'visit': .8, 'highland': .85, 't_line': .85}                             # filmed at 16 to 18 frames a second, transferred at 24 or 30
ease = cards.ease; STRICT = False


# ------------------------------------------------------------------ archive film
def clip_spec(p, dur):
    k, _, r = p[2:].partition('@'); s, _, y = r.partition('/'); return k, float(s), float(y or .42), round(dur + .5, 2)
def clip_path(p): return Path('build/clips') / (p[2:].replace('@', '_').replace('/', '_') + '.mp4')
def cut(job):
    p, dur = job; out = clip_path(p); k, s, y, d = clip_spec(p, dur)
    if out.exists() and float(sp.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(out)], capture_output=True, text=True).stdout or 0) >= d - .15: return
    src = HD.get(k) or str(next(Path('build/archive').glob(k + '.*'))); v = SLOW.get(k, 1.); base = 'yadif=deint=interlaced,' if k not in HD else ''; crop = f'crop=iw*.965:iw*.965*9/16:iw*.0175:(ih-iw*.965*9/16)*{y},'
    look = 'normalize=smoothing=40:independence=0:strength=.75,' if k not in COLOUR else 'normalize=smoothing=40:independence=0.15:strength=.45,'
    if k in ('look1', 'look2'): crop = 'crop=iw*.87:iw*.87*9/16:iw*.065:(ih-iw*.87*9/16)*.5,'
    sharp = 'hqdn3d=1.5:1.5:4:4,scale=1920:1080:flags=lanczos,unsharp=7:7:.55,' if k not in HD else 'scale=1920:1080:flags=lanczos,'
    f = f"{base}{crop}setpts=(PTS-STARTPTS)/{v},framerate=fps=30,{look}{sharp}{'' if k in COLOUR else 'hue=s=0,'}format=yuv420p"; out.parent.mkdir(parents=True, exist_ok=True); tmp = out.with_suffix('.tmp.mp4')
    seek = ['-i', src, '-ss', str(s)] if src.lower().endswith(('.mpeg', '.mpg')) else ['-ss', str(s), '-i', src]          # an MPEG program stream cannot be trusted to jump, so it is read from the start
    if seek[0] == '-i': f = f'trim=start={s}:duration={d + 1},' + f; seek = ['-i', src]
    r = sp.run(['ffmpeg', '-v', 'error', '-y', '-threads', '3', *seek, '-an', '-vf', f, '-t', str(d), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '12', '-colorspace', 'bt709', str(tmp)], capture_output=True, text=True)
    if r.returncode: print('BAD', p, r.stderr[-300:], flush=True); return
    tmp.replace(out); print('cut', out.name, flush=True)
def clips(): J = {}; [J.__setitem__(p, max(J.get(p, 0), t1 - t0)) for t0, t1, p, *_ in P if p[0] == 'A']; list(ThreadPoolExecutor(3).map(cut, J.items()))


# ------------------------------------------------------------------ pictures
class Clip:
    def __init__(s): s.p, s.cap, s.at, s.f = None, None, -1, None
    def get(s, p, i):
        if s.p != p: s.p, s.cap, s.at = p, cv2.VideoCapture(str(clip_path(p))), -1; s.n = int(s.cap.get(cv2.CAP_PROP_FRAME_COUNT))
        i = min(i, s.n - 1)
        if i < s.at: s.cap.set(cv2.CAP_PROP_POS_FRAMES, i); s.at = i - 1
        while s.at < i:
            ok, f = s.cap.read(); s.at += 1
            if ok: s.f = f
        return s.f
_c = Clip()
def grade(f, old):
    """Old film gets a trace of warmth."""
    if not old: return f
    return cv2.transform(f, np.array([[.90, 0, 0], [0, .975, 0], [0, 0, 1.0]], 'f4')).clip(0, 255).astype('u1')
FADED = {'smog': .55, 'gas1': .85, 'gas2': .85}                                                                   # slides of 1972 and 1973 whose blue and green have gone
@lru_cache(3)
def photo(k):
    im = cv2.imdecode(np.fromfile(f'build/photos/{k}.jpg', 'u1'), cv2.IMREAD_COLOR)
    if k in FADED: m = np.percentile(im.reshape(-1, 3)[::97], 60, axis=0); im = (im * (1 + FADED[k] * (m.mean() / m - 1))).clip(0, 255).astype('u1')
    if k == 'smog': im = cv2.fastNlMeansDenoisingColored(cv2.GaussianBlur(cv2.medianBlur(im, 3), (0, 0), 1.1), None, 9, 22, 5, 17)   # a coarse scan, and the colour correction made it coarser
    s = 3600 / max(im.shape[:2]); return cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_AREA) if s < 1 else im
def move(spec, u):
    a, _, b = spec.partition('>'); a = [float(x) for x in a.split(',')]; b = [float(x) for x in b.split(',')] if b else a; u = u + (ease(u) - u) * .25; x, y = (p + (q - p) * u for p, q in zip(a[:2], b[:2])); return x, y, 1 / (1 / a[2] + (1 / b[2] - 1 / a[2]) * u)
def window(im, x, y, z, w, h):
    """The part of a picture that fills w by h around (x, y); zoom 1 just covers it. Drawn with sub-pixel steps, so that slow moves stay smooth."""
    ih, iw = im.shape[:2]; k = max(w / iw, h / ih) * z; vw, vh = w / k, h / k; cx = min(max(x * iw, vw / 2), iw - vw / 2); cy = min(max(y * ih, vh / 2), ih - vh / 2); M = np.array([[k, 0, w / 2 - cx * k], [0, k, h / 2 - cy * k]], 'f8')
    if k < .75: s = 2 ** -int(math.floor(math.log2(1 / k) + .2)); im = small(id(im), s, im); M[:, :2] /= s
    return cv2.warpAffine(im, M, (w, h), flags=cv2.INTER_CUBIC if k > 1 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
_s = {}
def small(i, s, im):
    if (i, s) not in _s: _s.clear(); _s[i, s] = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
    return _s[i, s]
@lru_cache(8)
def desk(era):
    """The printed factory wall, dimmed, behind a mounted photograph."""
    a = cv2.imread(f'toys/../build/print/wall_{era}.png')[40:1000, 512:2219]; a = cv2.GaussianBlur(cv2.resize(a, (W, H), interpolation=cv2.INTER_AREA), (0, 0), 7); y, x = np.mgrid[0:H, 0:W].astype('f4'); v = (.62 - .42 * (((x - W / 2) / W) ** 2 + ((y - H / 2) / H) ** 2) * 2.2); return (a * v[..., None]).clip(0, 255).astype('u1')
ERA = dict(zip([f'{i:02}' for i in range(15)], ('grey', 'workshop', 'workshop', 'crystal', 'deco', 'dark', 'deco', 'dark', 'olive', 'jet', 'mustard', 'mustard', 'grey', 'grey', 'grey')))
def mounted(im, u, era, full=False):
    """A tall or small photograph, held to the wall by its tin tabs."""
    b = desk(era).copy(); ih, iw = im.shape[:2]; h = 800 * (1 + .035 * u); w = h * iw / ih
    if w > 1320: w = 1320 * (1 + .035 * u); h = w * ih / iw
    cx, cy = W / 2, 452; m = 16; x0, y0, x1, y1 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2; sh = np.zeros((H // 4, W // 4), 'f4'); cv2.rectangle(sh, (int((x0 - m + 10) / 4), int((y0 - m + 16) / 4)), (int((x1 + m + 10) / 4), int((y1 + m + 16) / 4)), 1., -1); sh = cv2.resize(cv2.GaussianBlur(sh, (0, 0), 6), (W, H)); b = (b * (1 - .62 * sh[..., None])).astype('u1')
    q = lambda v: int(round(v * 16)); cv2.rectangle(b, (q(x0 - m), q(y0 - m)), (q(x1 + m), q(y1 + m)), (214, 236, 244), -1, cv2.LINE_AA, 4); k = w / iw; M = np.array([[k, 0, x0], [0, k, y0]]); s = 1.
    if k < .75: s = 2 ** -int(math.floor(math.log2(1 / k) + .2)); im = small(id(im), s, im); M[:, :2] /= s
    a = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_CUBIC if k > 1 else cv2.INTER_LINEAR); mask = np.zeros((H, W), 'u1'); cv2.rectangle(mask, (q(x0), q(y0)), (q(x1), q(y1)), 255, -1, cv2.LINE_AA, 4); m3 = mask[..., None].astype('f4') / 255; b = (b * (1 - m3) + a * m3).astype('u1')
    for x in (x0 - m, x1 + m):
        for y in (y0 + h * .16, y0 + h * .84): cv2.rectangle(b, (q(x - 13), q(y - 25)), (q(x + 13), q(y + 25)), (150, 160, 165), -1, cv2.LINE_AA, 4); cv2.rectangle(b, (q(x - 13), q(y - 25)), (q(x - 8), q(y + 25)), (205, 214, 218), -1, cv2.LINE_AA, 4); cv2.circle(b, (q(x + 1), q(y)), q(4), (90, 98, 102), -1, cv2.LINE_AA, 4)
    return b
def picture(i, t):
    t0, t1, p, nt, nm, job, off = P[i]; age, u = t - t0, min(1, max(0, (t - t0) / (t1 - t0)))
    if p[0] == 'T':
        n = int(round((age + off) * FPS)); f = None
        for q in (n, n - 1, n + 1, n - 2):
            if f is None and os.path.exists(x := f'build/toys/{job}/{max(0, q):05d}.jpg'): f = cv2.imread(x)
        if f is None and STRICT: raise FileNotFoundError(f'{job} {n}')
        return f if f is not None else np.full((H, W, 3), 60, 'u1')
    if p[0] == 'A': return grade(_c.get(p, int(round(age * FPS))), p[2:].split('@')[0] not in COLOUR)
    if p[0] == 'P':
        k, _, m = p[2:].partition('/'); im = photo(k); r = im.shape[1] / im.shape[0]
        return window(im, *move(m, u), W, H) if m else window(im, .5, .48, 1.02 + .14 * u, W, H) if r > 1.42 and im.shape[1] >= 1200 else mounted(im, u, ERA[next(s['id'][:2] for s in reversed(T['shots']) if s['start'] <= t0 + .01)])
    return cards.card(p[2:], age, t1 - t0)


# ------------------------------------------------------------------ the frame
def over(f, a, x, y, k=1.):
    """Lay a premultiplied picture over the frame."""
    h, w = a.shape[:2]; x, y = int(round(x)), int(round(y)); d = f[y:y + h, x:x + w]; al = 255 - (a[..., 3:4].astype('f4') * k); d[:] = (a[..., :3] * k + d * al / 255).clip(0, 255).astype('u1')
_v = None
def finish(f, i):
    """A little darkness at the edges and below, and grain."""
    global _v
    if _v is None:
        y, x = np.mgrid[0:H, 0:W].astype('f4'); v = 1 - .34 * (((x - W / 2) / W) ** 2 + ((y - H * .47) / H) ** 2) * 1.6; low = np.clip((y - H * .77) / (H * .23), 0, 1); v *= 1 - .36 * low ** 1.4; rng = np.random.default_rng(1); _v = (np.repeat((v * 256).astype('u2')[..., None], 3, 2), [np.repeat(rng.normal(0, 2.1, (H, W)).round().astype('i2')[..., None], 3, 2) for _ in range(6)])
    g = _v[1][(i * 5) % 6]; return np.clip(((f.astype('u4') * _v[0]) >> 8).astype('i2') + g, 0, 255).astype('u1')
def black(t):
    """Dark at both ends of the film, and a breath of it before each chapter's sign."""
    k = ease(t / 1.0) * ease((TOTAL - t) / 1.6)
    for s in SIGNS:
        if abs(t - s['start']) < .6: k *= ease((s['start'] - .06 - t) / .42) if t < s['start'] else ease((t - s['start']) / .42)
    return k
def frame(i):
    t = i / FPS; j = max(0, bisect_right(T0, t + 1e-6) - 1); f = finish(picture(j, t), i); t0, t1, p, nt, nm, *_ = P[j]; age = t - t0
    if p[0] == 'P' and not nt: nt = PHOTOS[p[2:].split('/')[0]][1]; first = j == 0 or P[j - 1][2].split('/')[0] != p.split('/')[0]
    else: first = True
    if nt and first: k = ease(age / .4) * ease((min(4.6, t1 - t0) - age) / .4); k > 0 and over(f, cards.note(nt), 56 - 14 * (1 - k), 46, k)
    if nm: a = cards.number(nm); k = ease((age - .35) / .4); k > 0 and over(f, a, W - a.shape[1] - 70, 60 - 26 * (1 - k), k)
    b = black(t)
    if b < 1: f = (f * b).astype('u1')
    c = bisect_right(C0, t) - 1
    if c >= 0 and t < CAPS[c]['end']: q = CAPS[c]; k = min(1, (t - q['start']) / .10, (q['end'] - t) / .10); k > 0 and over(f, cards.caption(q['en'], q['zh']), 0, 868, max(0, k))
    return f
X = ['-c:v', 'libx264', '-preset', 'slow', '-crf', '20', '-tune', 'film', '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-x264-params', 'keyint=300']
def part(n):
    global STRICT; STRICT = True                                                       # a minute is not drawn over a hole
    out = Path(f'build/parts/{n:03d}.mkv'); out.parent.mkdir(parents=True, exist_ok=True); tmp = out.with_suffix('.tmp.mkv'); e = sp.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv:flags=bicubic+accurate_rnd', '-threads', '4', *X, str(tmp)], stdin=sp.PIPE)
    # accurate_rnd: without it red and blue come out two levels too low, a green tint in the greys
    for i in range(n * PART, min(N, (n + 1) * PART)): e.stdin.write(frame(i).tobytes())
    e.stdin.close(); assert e.wait() == 0; tmp.replace(out); return n
def ready(n):
    """Are all the pictures of this part there?"""
    a, b = n * PART / FPS, min(TOTAL, (n + 1) * PART / FPS)
    for t0, t1, p, _, _, job, off in P:
        if t1 <= a or t0 >= b: continue
        if p[0] == 'T' and any(not Path(f'build/toys/{job}/{int((x - t0 + off) * FPS):05d}.jpg').exists() for x in np.arange(max(a, t0), min(b, t1) - .04, .2)): return False
        if p[0] == 'A' and not clip_path(p).exists() or p[0] == 'P' and not Path(f"build/photos/{p[2:].split('/')[0]}.jpg").exists(): return False
    return True
def render(k=3):
    todo = [n for n in range(math.ceil(N / PART)) if not Path(f'build/parts/{n:03d}.mkv').exists()]; go = [n for n in todo if ready(n)]; print(len(todo), 'parts to draw,', len(go), 'ready', flush=True)
    with ProcessPoolExecutor(k) as ex: [print('part', n, flush=True) for n in ex.map(part, go)]
    if len(go) < len(todo): return print('waiting for pictures of', sorted(set(todo) - set(go)))
    Path('build/parts/list.txt').write_text(''.join(f"file '{n:03d}.mkv'\n" for n in range(math.ceil(N / PART)))); sp.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-i', 'build/parts/list.txt', '-c', 'copy', 'build/picture.mkv'], check=True); print('joined')
def small_frame(t): f = cv2.resize(frame(int(t * FPS)), (384, 216), interpolation=cv2.INTER_AREA); cv2.putText(f, f'{t:.0f} {P[max(0, bisect_right(T0, t + 1e-6) - 1)][2][:34]}', (4, 11), 0, .36, (0, 0, 0), 3); cv2.putText(f, f'{t:.0f} {P[max(0, bisect_right(T0, t + 1e-6) - 1)][2][:34]}', (4, 11), 0, .36, (0, 255, 255), 1); return f
def quick(ch):
    """The same without the toys, smaller."""
    a = min(s['start'] for s in T['shots'] if s['id'][:2] == ch); b = max(s['end'] for s in T['shots'] if s['id'][:2] == ch); F = [cv2.resize(small_frame(t0 + (t1 - t0) * .6), (240, 135), interpolation=cv2.INTER_AREA) for t0, t1, p, *_ in P if a - .01 <= t0 < b - .01 and p[0] != 'T' and (p[0] != 'P' or os.path.exists(f"build/photos/{p[2:].split('/')[0]}.jpg"))]; return F
def sheet(ch):
    """The middle of every picture of a chapter."""
    a = min(s['start'] for s in T['shots'] if s['id'][:2] == ch); b = max(s['end'] for s in T['shots'] if s['id'][:2] == ch); ts = [t0 + (t1 - t0) * .6 for t0, t1, *_ in P if a - .01 <= t0 < b - .01]
    F = [small_frame(t) for t in ts]; F += [np.zeros_like(F[0])] * (-len(F) % 5); cv2.imwrite(f'build/look/film_{ch}.jpg', np.vstack([np.hstack(F[i:i + 5]) for i in range(0, len(F), 5)]), [1, 86]); return ch


if __name__ == '__main__':
    c, *a = sys.argv[1:] or ['render']
    if c == 'clips': clips()
    if c == 'render': render(int(a[0]) if a else 3)
    if c == 'part': [ProcessPoolExecutor(3).submit(part, int(n)).result() for n in a]
    if c == 'still': [cv2.imwrite(f'build/look/f_{float(t):07.1f}.jpg', frame(int(float(t) * FPS)), [1, 90]) for t in a]
    if c == 'quick':
        with ProcessPoolExecutor(3) as ex: F = [f for x in ex.map(quick, a) for f in x]
        F += [np.zeros_like(F[0])] * (-len(F) % 8); cv2.imwrite('build/look/quick.jpg', np.vstack([np.hstack(F[i:i + 8]) for i in range(0, len(F), 8)]), [1, 88])
    if c == 'sheet':
        with ProcessPoolExecutor(3) as ex: print(list(ex.map(sheet, a)))
