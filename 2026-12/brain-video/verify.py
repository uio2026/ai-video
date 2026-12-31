"""Decode the film and check streams, motion, sound, captions and covers. The checks run side by side."""
import json, os, subprocess as sp
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image, JpegImagePlugin
os.chdir(Path(__file__).resolve().parent)
import toybox as I
from film import frame, total
NAME = 'out/The-Room-with-No-Windows'; M = NAME + '.mp4'; TL = I.timeline()
run = lambda *a: sp.run(['ffmpeg', '-hide_banner', '-threads', '3', *a], capture_output=True, check=True)


def covers():
    for n, size in (('out/cover.jpg', (1920, 1080)), ('out/cover-vertical.jpg', (1080, 1920)), ('out/cover-4x3.jpg', (1440, 1080)), ('out/cover-3x4.jpg', (1080, 1440))):
        with Image.open(n) as im: im.load(); assert im.size == size and JpegImagePlugin.get_sampling(im) == 0, n
    return 'covers: sizes right, 4:4:4'
def captions():
    from fontTools.ttLib import TTFont
    cmap = {k: TTFont(f'build/fonts/{n}.ttf').getBestCmap() for k, n in (('en', 'Bitter'), ('zh', 'NotoSerifSC'))}; caps = [q for s in TL['shots'] for l in s['lines'] for q in l['caps']]
    for q in caps:
        for k in ('en', 'zh'): bad = [ch for ch in q[k] if ord(ch) not in cmap[k]]; assert not bad, (q[k], bad)
    for a, b in zip(caps, caps[1:]): assert a['end'] <= b['start'] + .01, (a['en'], b['en'])
    for x in ('en', 'zh', 'en-zh'): assert Path(f'out/subtitles/{Path(NAME).name}.{x}.srt').read_text('utf8').count('-->') == len(caps)
    fast = [q['zh'] for q in caps if len(q['zh']) / (q['end'] - q['start']) > 9]; return f'captions: {len(caps)}, every letter has a glyph, none overlap; over 9 Chinese characters a second: {fast}'
def streams(path):
    info = json.loads(sp.check_output(['ffprobe', '-v', 'error', '-show_streams', '-of', 'json', path])); v, a = info['streams']
    assert (v['width'], v['height'], v['pix_fmt'], v['color_space'], int(v['nb_frames'])) == (1920, 1080, 'yuv420p', 'bt709', total()), (v['nb_frames'], total())
    assert a['channels'] == 2 and a['sample_rate'] == '48000' and abs(float(a['duration']) - float(v['duration'])) < .05
    return f"{path}: {Path(path).stat().st_size / 1e6:.0f} MB, {v['nb_frames']} frames, {float(v['duration']):.2f} s"
def motion(path):
    g = np.frombuffer(run('-i', path, '-an', '-vf', 'scale=160:90:flags=area,format=gray', '-f', 'rawvideo', '-').stdout, 'u1').reshape(-1, 14400).astype('f4')
    assert len(g) == total(), len(g); d = np.abs(np.diff(g, axis=0)).mean(1)
    test = [(s.start, s.end) for s in TL['S'] if s.id in ('hole', 'shadow', 'motion', 'colour')]      # the experiments have to hold still
    still = [round(i / 30, 1) for i in range(0, len(d) - 45, 15) if d[i:i + 45].max() < .01 and not any(x - 2 < i / 30 < y for x, y in test)]; dark = [round(i / 30, 1) for i in range(45, len(g) - 45, 15) if g[i:i + 15].mean(1).max() < 17]
    assert not still, still; return f'{path}: no frozen stretch; darkest moments (chapter dips) at {dark}'
def sound(path):
    pcm = lambda p: np.frombuffer(run('-i', p, '-vn', '-ac', '1', '-ar', '8000', '-f', 'f32le', '-').stdout, 'f4')
    a, b, v = pcm(path), pcm('build/mix.wav'), pcm('build/voice.wav'); low = 1.
    for s in TL['shots']:
        for l in s['lines']:
            i, j = int(l['start'] * 8000), int(l['end'] * 8000); low = min(low, np.corrcoef(a[i:j], b[i:j])[0, 1]); assert np.abs(v[i:i + 4000]).max() > .02, l['en']
    assert low > .95, low; return f'{path}: sound lines up with the mix at every line (lowest correlation {low:.3f})'
def loudness():
    e = run('-i', M, '-vn', '-af', 'ebur128=peak=true', '-f', 'null', '-').stderr.decode(); e = e[e.rindex('Summary:'):]; q = {k: float(e.split(k + ':')[1].split()[0]) for k in ('I', 'LRA', 'Peak')}
    assert -17.5 < q['I'] < -14 and q['Peak'] < -1, q; return f'loudness: {q}'
def _same(f):
    """One frame of the film against the same frame drawn again."""
    import cv2
    a = np.frombuffer(run('-ss', f'{(f - .5) / 30:.4f}', '-i', M, '-frames:v', '1', '-vf', 'scale=in_color_matrix=bt709:in_range=tv,format=gray', '-f', 'rawvideo', '-').stdout, 'u1').reshape(1080, 1920).astype('f4')
    b = frame(f / 30)[..., :3].astype('f4') @ np.array([.2126, .7152, .0722], 'f4'); g = lambda x: cv2.GaussianBlur(x, (11, 11), 1.5)
    ma, mb = g(a), g(b); va, vb, vc = g(a * a) - ma * ma, g(b * b) - mb * mb, g(a * b) - ma * mb; return float((((2 * ma * mb + 6.5) * (2 * vc + 58.5)) / ((ma * ma + mb * mb + 6.5) * (va + vb + 58.5))).mean())
def fidelity():
    from concurrent.futures import ProcessPoolExecutor
    fs = [int(x) for x in np.linspace(40, total() - 40, 24)]
    with ProcessPoolExecutor(4) as ex: q = list(ex.map(_same, fs))
    assert np.mean(q) > .97 and min(q) > .93, (np.mean(q), min(q), fs[int(np.argmin(q))] / 30); return f'against frames drawn again: SSIM {np.mean(q):.4f}, lowest {min(q):.4f} at {fs[int(np.argmin(q))] / 30:.1f} s'


if __name__ == '__main__':
    jobs = [(covers,), (captions,), (streams, M), (motion, M), (sound, M), (loudness,), (fidelity,)]; ok = True
    with ThreadPoolExecutor(4) as ex:
        for j, f in [(j, ex.submit(*j)) for j in jobs]:
            try: print('ok  ', f.result(), flush=True)
            except Exception as e: ok = False; print('FAIL', j[0].__name__, *j[1:], repr(e)[:400], flush=True)
    raise SystemExit(0 if ok else 1)
