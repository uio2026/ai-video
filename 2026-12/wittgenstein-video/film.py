"""Put the shots together. python film.py sheet [ids...] | still SECONDS... | render | covers"""
import math, pathlib, subprocess, sys, os
from concurrent.futures import ProcessPoolExecutor
import skia
import ink as I
from ink import W, H, FPS
HERE = pathlib.Path(__file__).parent
_S = None
def film():
    global _S
    if _S is None:
        import scenes_a; sc = dict(scenes_a.SCENES)
        try: import scenes_b; sc.update(scenes_b.SCENES)
        except ModuleNotFoundError: pass
        _S = [(s, *sc[s.id]) for s in I.shots() if s.id in sc]
    return _S
FADE = {'vienna': .9, 'rhino': .5, 'war': .7, 'quit': .4, 'train': .5, 'cinema': .6, 'end': .9, 'again': .9, 'credit': .6}


def captions(t, world):
    d = I.WORLDS[world]; I.look(world)
    for s, w, _ in film():
        if not s.start - 1 < t < s.end + 1: continue
        for l in s.lines:
            caps = l['caps']
            for i, q in enumerate(caps):
                a = I.ramp(t, q['start'], q['start'] + .12) * (1 - I.ramp(t, q['end'] - (.06 if i < len(caps) - 1 else .2), q['end']))
                if a <= 0: continue
                for s_, y, z, f, k in ((q['en'], 968, 36, 'cap', 'cap'), (q['zh'], 1019, 33, 'zh', 'cap2')):
                    z = min(z, z * 1640 / I.tw(s_, z, f)); x = (W - I.tw(s_, z, f)) / 2; fo = I.font(f, z)
                    if world == 'paper':   # a halo of paper keeps ink legible over drawing
                        I.c.drawString(s_, x, y, fo, skia.Paint(AntiAlias=True, Color=I.col(d['bg'], .92 * a, True), Style=skia.Paint.kStroke_Style, StrokeWidth=9, StrokeJoin=skia.Paint.kRound_Join, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 2.5)))
                    else:
                        for b, v in ((9, .75), (2.5, .85)): I.c.drawString(s_, x, y + 2, fo, skia.Paint(AntiAlias=True, Color=skia.Color(0, 0, 0, int(255 * v * a)), Style=skia.Paint.kStrokeAndFill_Style, StrokeWidth=5, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, b)))
                    I.c.drawString(s_, x, y, fo, skia.Paint(AntiAlias=True, Color=I.col(d[k], a, True)))


def frame(canvas, t, caps=True):
    F = film(); s, w, fn = next((x for x in F if x[0].start <= t < x[0].end), F[-1]); u = t - s.start
    I.begin(canvas, t, w); canvas.save(); fn(s, u); canvas.restore(); I.look(w); I.grain()
    # dips between chapters
    nxt = next((x[0].id for x in F if abs(x[0].start - s.end) < 1e-6), None); k = 0
    if s.id in FADE: k = 1 - I.ease(u, 0, FADE[s.id])
    if nxt in FADE: k = max(k, I.ease(u, s.dur - FADE[nxt] * .8, s.dur))
    if k > 0: canvas.drawColor(I.col('#000000', k, True))
    cw = w
    if s.id == 'gesture': cw = 'paper' if u > s.cue('picture') + .5 else 'cool'
    if s.id == 'cinema' and u > s.cue('then') - .15: cw = 'night'
    if caps and s.id == 'city' and u > s.line(1)[0] - .1:
        canvas.drawRect(skia.Rect.MakeXYWH(0, 840, W, 240), skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, 850), (0, 930)], [I.col('#f3e8cf', 0, True), I.col('#f3e8cf', .9, True)])))
    if caps and cw != 'paper':
        canvas.drawRect(skia.Rect.MakeXYWH(0, 860, W, 220), skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, 860), (0, 985)], [skia.Color(6, 6, 8, 0), skia.Color(6, 6, 8, 165)])))
    if caps: captions(t, cw)


def image(t, caps=True):
    s = skia.Surface(W, H); frame(s.getCanvas(), t, caps); return s.makeImageSnapshot()
def _part(a):
    i, f0, f1 = a; out = HERE / f'build/parts/{i:03}.mkv'
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'medium', '-crf', '15', '-tune', 'animation', '-threads', '2', '-g', '60', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', str(out)], stdin=subprocess.PIPE)
    s = skia.Surface(W, H)
    for f in range(f0, f1): frame(s.getCanvas(), f / FPS); p.stdin.write(s.toarray(colorType=skia.kBGRA_8888_ColorType).tobytes())
    p.stdin.close(); assert p.wait() == 0; print(f'part {i} done', flush=True); return out
def total(): return round(I.timeline()['duration'] * FPS)
def render(only=None, workers=9):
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
    if cmd == 'covers': import covers; covers.main()
