"""python film.py sheet [t0 t1 step] | still t [file] | render [shot ...]"""
import subprocess as sp, sys
from PIL import Image, ImageDraw, ImageFont
from scenes import *
N = round(TOTAL * FPS); FONT = {'en': 'build/fonts/Fraunces.ttf', 'zh': 'build/fonts/WenKai.ttf'}
def text(w, h, items):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); k = min(w, h) / 1080
    for s, f, size, y, sp_ in items:
        ft = ImageFont.truetype(HERE / FONT[f], round(size * k))
        if f == 'en': ft.set_variation_by_axes([72, 540, 60, 0])
        W = sum(ft.getlength(c) + sp_ * k for c in s) - sp_ * k; x = (w - W) / 2
        for c in s: d.text((x, y * h), c, font=ft, fill=(255, 250, 240, 255), anchor='ls'); x += ft.getlength(c) + sp_ * k
    return np.asarray(im).astype('f4')
CARDS = [(34.5, 39.6, [('The Cloud Shepherd', 'en', 104, .27, 2), ('牧云人', 'zh', 58, .355, 26)]), (128.2, 134.2, [('This video was created by Uio and Claude.', 'en', 46, .20, .6), ('Thanks for watching!', 'en', 46, .265, .6)])]
_c = {}
def over(im, t):
    for a, b, items in CARDS:
        if a < t < b:
            h, w = im.shape[:2]; key = (a, w, h)
            if key not in _c:
                import cv2; m = text(w, h, items)[..., 3]; _c[key] = m / 255, cv2.GaussianBlur(m, (0, 0), 14 * h / 1080) / 255
            m, g = _c[key]; k = ss(a, a + .9, t) * (1 - ss(b - .8, b, t)); x = im[..., :3].astype('f4'); x *= 1 - (.42 * np.minimum(g * 1.6, 1) * k)[..., None]; x += (np.array([255, 250, 240], 'f4') - x) * (m * k)[..., None]; im = im.copy(); im[..., :3] = np.clip(x + .5, 0, 255)
    return im
_s = {}
def frame(t, w=1920, h=1080, sub=6):
    if (w, h, sub) not in _s: _s[w, h, sub] = Stage(w, h, sub)
    f = scene(t); return over(_s[w, h, sub].draw(lambda o: f(t + o), round(t * FPS)), t)
ENC = ['-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'slow', '-crf', '19', '-tune', 'film', '-profile:v', 'high', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-x264-params', 'keyint=300', '-threads', '4']
def part(job):
    """One stretch of the film, encoded straight at delivery quality."""
    a, b = job; f = HERE / f'build/parts/{a:05d}.mkv'; tmp = f.with_suffix('.tmp.mkv'); p = sp.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', '1920x1080', '-r', str(FPS), '-i', '-', *ENC, str(tmp)], stdin=sp.PIPE)
    for i in range(a, b): p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); assert p.wait() == 0; tmp.replace(f); return f.name
def render(only=()):
    """All shots, or the named ones, side by side; then joined without encoding them again."""
    from concurrent.futures import ProcessPoolExecutor
    (HERE / 'build/parts').mkdir(parents=True, exist_ok=True); jobs = [(round(a * FPS), round(b * FPS)) for (n, a), (_, b) in zip(SHOTS, SHOTS[1:]) if not only or n in only]
    with ProcessPoolExecutor(3) as ex:
        for f in ex.map(part, sorted(jobs, key=lambda j: j[0] - j[1])): print(f, flush=True)
    names = [f'{round(a * FPS):05d}.mkv' for _, a in SHOTS[:-1]]; (HERE / 'build/parts/list.txt').write_text(''.join(f"file '{n}'\n" for n in names)); sp.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-i', str(HERE / 'build/parts/list.txt'), '-c', 'copy', str(HERE / 'build/picture.mkv')], check=True)
if __name__ == '__main__':
    c = sys.argv[1]
    if c == 'render': render(sys.argv[2:])
    elif c == 'still': Image.fromarray(frame(float(sys.argv[2]))[..., :3]).save(HERE / 'build' / (sys.argv[3] if len(sys.argv) > 3 else 'still.jpg'), quality=92)
    else:
        a, b, st = map(float, sys.argv[2:5]); ts = np.arange(a, b, st); cols = 4; W, H = 480, 270; o = Image.new('RGB', (W * cols, H * -(-len(ts) // cols)))
        for k, t in enumerate(ts): im = Image.fromarray(frame(t, 960, 540, 3)[..., :3]).resize((W, H)); ImageDraw.Draw(im).text((6, 4), f'{t:.2f}', fill=(255, 0, 0)); o.paste(im, (W * (k % cols), H * (k // cols)))
        o.save(HERE / 'build/sheet.jpg', quality=88)
