"""Put the shots together. python film.py sheet [ids...] | still SECONDS... | render [ids...]"""
import math, os, pathlib, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
import skia
import poster as P
from poster import W, H, FPS, clamp, ease, ramp
HERE = pathlib.Path(__file__).parent


def film():
    import scenes
    return [(s, scenes.SCENES[s.id]) for s in P.shots() if s.id in scenes.SCENES]
IRIS = {'wall': (W / 2, 420), 'courier': (900, 420), 'school': (W / 2, 420), 'drill': (W / 2, 420), 'again': (W / 2, 420)}      # shots that open like an old newsreel
REEL = {'title': 1., 'theend': 1.}
QUIET = {'self'}


def captions(t):
    for s, _ in film():
        if not s.start - 1 < t < s.end + 1: continue
        for l in s.lines:
            caps = l['caps']
            for i, q in enumerate(caps):
                a = ramp(t, q['start'], q['start'] + .1) * (1 - ramp(t, q['end'] - (.05 if i < len(caps) - 1 else .2), q['end']))
                if a <= 0: continue
                for s_, y, z, f, k in ((q['en'], 978, 40, 'cap', 'white'), (q['zh'], 1030, 34, 'zh', 'mustard')):
                    z = min(z, z * 1640 / P.tw(s_, z, f)); x = (W - P.tw(s_, z, f)) / 2; fo = P.font(f, z)
                    for b, v in ((8, .7), (2.5, .8)): P.c.drawString(s_, x, y + 2, fo, skia.Paint(AntiAlias=True, Color=P.col('black', v * a), Style=skia.Paint.kStrokeAndFill_Style, StrokeWidth=5, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, b)))
                    P.c.drawString(s_, x, y, fo, P.fill(k, a))


def frame(canvas, t, caps=True):
    F = film(); i = next((i for i, x in enumerate(F) if x[0].start <= t < x[0].end), len(F) - 1); s, fn = F[i]; u = t - s.start; P.begin(canvas, t); canvas.save(); r = REEL.get(s.id, 0)
    if r: canvas.translate(2.2 * P.noise(t * 9, 1), 2.6 * P.noise(t * 11, 2))
    fn(s, u); canvas.restore()
    nxt = F[i + 1][0].id if i + 1 < len(F) else None                    # irises, and a slow fade around the quiet shot
    for sid, k in ((s.id, ease(u, .02, .5)), (nxt, 1 - ease(u, s.dur - .36, s.dur - .02))):
        if sid in IRIS and k < 1: x, y = IRIS[sid]; canvas.save(); canvas.clipPath(P.disc(x, y, 1250 * k), skia.ClipOp.kDifference, True); canvas.drawColor(P.col('black')); canvas.restore()
        if sid in QUIET and k < 1: canvas.drawColor(P.col('black', 1 - k))
    if s.id in QUIET: canvas.drawColor(P.col('black', ease(u, s.dur - .4, s.dur - .03)))
    P.press()
    if r: P.reel(r)
    if caps and s.lines: canvas.drawRect(skia.Rect.MakeXYWH(0, 850, W, 230), skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, 850), (0, 985)], [P.col('black', 0), P.col('black', .72)])))
    if caps: captions(t)


def image(t, caps=True):
    s = skia.Surface(W, H); frame(s.getCanvas(), t, caps); return s.makeImageSnapshot()
def _part(a):
    i, f0, f1 = a; out = HERE / f'build/parts/{i:03}.mkv'
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'slow', '-crf', '20', '-tune', 'animation', '-profile:v', 'high', '-threads', '2', '-x264-params', 'keyint=300:aq-mode=3', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', str(out)], stdin=subprocess.PIPE)
    s = skia.Surface(W, H)
    for f in range(f0, f1): frame(s.getCanvas(), f / FPS); p.stdin.write(s.toarray(colorType=skia.kBGRA_8888_ColorType).tobytes())
    p.stdin.close(); assert p.wait() == 0; print(f'part {i} done', flush=True); return out


def total(): return round(P.timeline()['duration'] * FPS)
def render(only=None, workers=11):
    (HERE / 'build/parts').mkdir(parents=True, exist_ok=True); F = film(); n = total()
    cuts = [round(s.start * FPS) for s, *_ in F] + [n]; jobs = [(i, cuts[i], cuts[i + 1]) for i in range(len(F))]
    todo = sorted((j for j in jobs if not only or F[j[0]][0].id in only), key=lambda j: j[1] - j[2])
    with ProcessPoolExecutor(min(workers, os.cpu_count() or 4)) as ex: list(ex.map(_part, todo))
    (HERE / 'build/parts/list.txt').write_text(''.join(f"file '{j[0]:03}.mkv'\n" for j in jobs))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-i', str(HERE / 'build/parts/list.txt'), '-c', 'copy', str(HERE / 'build/picture.mkv')], check=True)
def _thumb(t):
    from PIL import Image; import numpy as np
    return Image.fromarray(image(t).toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3]).resize((640, 360), Image.LANCZOS)
def sheet(ids, n=6, out='sheet', workers=8):
    from PIL import Image
    ts = [(s.start + s.dur * (i + .5) / n) for s, *_ in film() if s.id in ids for i in range(n)]
    with ProcessPoolExecutor(workers) as ex: ims = list(ex.map(_thumb, ts))
    im = Image.new('RGB', (1920, 360 * math.ceil(len(ims) / 3)))
    for i, x in enumerate(ims): im.paste(x, (i % 3 * 640, i // 3 * 360))
    (HERE / 'build/check').mkdir(exist_ok=True); im.save(HERE / f'build/check/{out}.jpg', quality=88)


if __name__ == '__main__':
    cmd, *a = sys.argv[1:] or ['render']
    if cmd == 'sheet': sheet(a)
    if cmd == 'still':
        (HERE / 'build/check').mkdir(exist_ok=True)
        for x in a: image(float(x)).save(str(HERE / f'build/check/{x}.png'))
    if cmd == 'render': render(a)
