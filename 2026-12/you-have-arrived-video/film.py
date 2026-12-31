"""Draws the film. python film.py sheet a,b,c [n]  |  still 74.5  |  render [shot,shot]  |  join"""
import sys, subprocess, pathlib, time
import numpy as np, skia
from PIL import Image
import shots
from shots import SHOT, World, Stage, Engine
from sets import font, ck, pen, text
from timeline import T, FPS, cues
from script import TITLE, CREDIT, NOTES
import howto, cards

HERE = pathlib.Path(__file__).resolve().parent; B = HERE / 'build'; OUT = HERE / 'out'
W, H = 1920, 1080


def captions():
    c = []
    for i, (a, b, s) in T['lines'].items():
        if i == 'how_b': continue
        c += [(x, max(y, x + .75), e, z) for x, y, e, z in cues(i)]
    for s, x, y, e, z in NOTES: a, b = T['shots'][s]; c.append((a + x, a + y, e, z))
    c.sort(); out = []
    for k, (x, y, e, z) in enumerate(c): out.append((x, min(y + .22, c[k + 1][0] - .02) if k + 1 < len(c) else y + .22, e, z))
    return out


CAPS = captions(); _cap = {}


def caption(e, z):
    """The two lines of a caption as a strip with its own alpha."""
    if (e, z) not in _cap:
        s = skia.Surface(W, 190); c = s.getCanvas(); c.clear(0)
        for q, y, f, h in ((e, 78, font('Jost.ttf', 39, 500), '#fff6e6'), (z, 134, font('NotoSansSC.ttf', 33, 500), '#f6cf7c')):
            x = W / 2 - f.measureText(q) / 2; p = skia.Paint(Color=skia.Color(14, 10, 26, 255), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=7, StrokeJoin=skia.Paint.kRound_Join); g = skia.Paint(p); g.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 6)); g.setAlpha(150); c.drawString(q, x, y + 2, f, g); c.drawString(q, x, y, f, p); c.drawString(q, x, y, f, pen(h))
        a = s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType).astype('f4') / 255; _cap[e, z] = a
    return _cap[e, z]


def put_caption(im, t):
    for a, b, e, z in CAPS:
        if a - .04 <= t < b:
            k = min((t - a + .08) / .10, (b - t) / .10, 1); q = caption(e, z); y = H - 190 - 6; r = im[y:y + 190].astype('f4'); A = q[..., 3:] * max(k, 0); im[y:y + 190] = np.clip(r * (1 - A) + q[..., :3] * 255 * A, 0, 255).astype('u1')
    return im


class Film:
    def __init__(s): s.E = Engine(W, H, 2); shots.W = World(s.E)
    def frame(s, G, caps=True):
        sid = next((i for i in T['order'] if T['shots'][i][0] - 1e-6 <= G < T['shots'][i][1] - 1e-6), T['order'][-1]); a, b = T['shots'][sid]; t = G - a
        if sid == 'how': im = howto.draw(t)
        elif sid in cards.CARD: im = cards.CARD[sid](t, b - a)
        else: S = Stage(G); r = SHOT[sid](S, t, b - a, G); im = s.E.render(S); im = r(im) if callable(r) else im
        im = np.array(im); return put_caption(im, G) if caps else im


def sheet(f, ids, n=4, name=None):
    ims = []
    for i in ids:
        a, b = T['shots'][i]; k = [a + (b - a) * (j + .5) / n for j in range(n)] if isinstance(n, int) else [a + x for x in n]; ims.append([np.array(Image.fromarray(f.frame(g)).resize((W // 3, H // 3), Image.LANCZOS)) for g in k])
    p = B / 'check'; p.mkdir(exist_ok=True); q = p / f"{name or ids[0]}.jpg"; Image.fromarray(np.concatenate([np.concatenate(r, 1) for r in ims])).save(q, quality=88); return q


ENC = ['-c:v', 'libx264', '-preset', 'slow', '-crf', '18', '-tune', 'animation', '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-x264-params', 'keyint=240', '-threads', '4']
frames = lambda i: int(round((T['shots'][i][1] - T['shots'][i][0]) * FPS))


def draw(ids):
    """Draws some shots, each straight into its own small file."""
    f = Film(); p = B / 'parts'; p.mkdir(parents=True, exist_ok=True)
    for i in ids:
        t0 = time.time(); a = T['shots'][i][0]; n = frames(i); q = p / f'{i}.tmp.mp4'; e = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p', *ENC, str(q)], stdin=subprocess.PIPE)
        for k in range(n): e.stdin.write(np.ascontiguousarray(f.frame(a + (k + 1e-4) / FPS)).tobytes())
        e.stdin.close(); assert e.wait() == 0, i; q.replace(p / f'{i}.mp4'); print(f'{i:9} {n:4} pictures {time.time() - t0:5.1f}s', flush=True)


def render(ids=None, workers=3):
    """Several processes, the long shots first."""
    ids = ids or list(T['order']); L = [[] for _ in range(min(workers, len(ids)))]
    for i in sorted(ids, key=lambda i: -frames(i)): min(L, key=lambda l: sum(map(frames, l))).append(i)
    P = [subprocess.Popen([sys.executable, __file__, 'draw', ','.join(l)]) for l in L]; assert not any([p.wait() for p in P])


NAME = 'You-Have-Arrived'
def srt():
    ts = lambda t: f'{int(t // 3600):02}:{int(t // 60) % 60:02}:{int(t) % 60:02},{int(round(t % 1 * 1000)) % 1000:03}'
    for x in ('en', 'zh', 'en-zh'): (OUT / 'subtitles' / f'{NAME}.{x}.srt').write_text('\n'.join(f'{k + 1}\n{ts(a)} --> {ts(b)}\n' + dict(en=e, zh=z).get(x, f'{e}\n{z}') + '\n' for k, (a, b, e, z) in enumerate(CAPS)), encoding='utf8')


def join():
    """The parts one after the other, with the sound. The picture isn't encoded again."""
    (OUT / 'subtitles').mkdir(parents=True, exist_ok=True); srt(); l = B / 'parts.txt'; l.write_text(''.join(f"file 'parts/{i}.mp4'\n" for i in T['order']))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', str(l), '-i', str(B / 'mix.wav'), '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', '-metadata', 'title=You Have Arrived', str(OUT / f'{NAME}.mp4')], check=True); print(OUT / f'{NAME}.mp4')


if __name__ == '__main__':
    c = sys.argv[1]
    if c == 'draw': draw(sys.argv[2].split(','))
    if c == 'render': render(sys.argv[2].split(',') if len(sys.argv) > 2 else None)
    if c == 'join': join()
    if c in ('sheet', 'at'): f = Film()
    if c == 'sheet': ids = sys.argv[2].split(','); print(sheet(f, ids, int(sys.argv[3]) if len(sys.argv) > 3 else 4))
    if c == 'at':
        for q in sys.argv[2:]: i, x = q.split(':'); (B / 'check').mkdir(exist_ok=True); Image.fromarray(f.frame(T['shots'][i][0] + float(x))).save(B / 'check' / f'{i}-{x}.png')
