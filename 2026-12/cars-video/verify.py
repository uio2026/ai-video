"""Decode the film and check streams, motion, sound, captions, covers and the sources. The checks run side by side."""
import json, os, subprocess as sp, sys
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image, JpegImagePlugin
os.chdir(Path(__file__).resolve().parent)
import film
from cards import font
M = 'out/Dont-Stop-the-Line.mp4'; T, N = film.T, film.N; run = lambda *a: sp.run(['ffmpeg', '-hide_banner', '-threads', '3', *a], capture_output=True, check=True)
def covers():
    for n, size in (('out/cover.jpg', (1920, 1080)), ('out/cover-vertical.jpg', (1080, 1920))):
        with Image.open(n) as im: im.load(); assert im.size == size and JpegImagePlugin.get_sampling(im) == 0, n
    return 'covers: sizes right, 4:4:4'
def captions():
    C = film.CAPS
    for q in C:
        for k, f in (('en', 'LibreFranklin'), ('zh', 'NotoSansSC')): bad = [c for c in q[k] if not font(f, 30, 500).unicharToGlyph(ord(c))]; assert not bad, (q[k], bad)
    for a, b in zip(C, C[1:]): assert a['end'] <= b['start'] + .01, (a['en'], b['en'])
    for x in ('en', 'zh', 'en-zh'): assert Path(f'out/subtitles/{Path(M).stem}.{x}.srt').read_text('utf8').count('-->') == len(C)
    fast = [(q['zh'], round(len(q['zh']) / (q['end'] - q['start']), 1)) for q in C if len(q['zh']) / (q['end'] - q['start']) > 9.5]; return f'captions: {len(C)}, every letter has a glyph, none overlap; fast ones: {fast}'
def streams():
    i = json.loads(sp.check_output(['ffprobe', '-v', 'error', '-show_streams', '-show_chapters', '-of', 'json', M])); v, a = i['streams'][:2]; assert (v['width'], v['height'], v['pix_fmt'], v['color_space'], int(v['nb_frames'])) == (1920, 1080, 'yuv420p', 'bt709', N), (v['nb_frames'], N); assert a['channels'] == 2 and a['sample_rate'] == '48000' and abs(float(a['duration']) - float(v['duration'])) < .05 and len(i['chapters']) == 15
    return f"{M}: {Path(M).stat().st_size / 1e6:.0f} MB, {v['nb_frames']} frames, {float(v['duration']) / 60:.2f} min, 15 chapters"
def _motion(k, n=6):
    """A sixth of the film, small and grey: mean change between frames, and brightness."""
    a, b = N * k // n, min(N, N * (k + 1) // n + 1); g = np.frombuffer(run('-ss', f'{max(0, a - .5) / 30:.4f}', '-i', M, '-an', '-frames:v', str(b - a), '-vf', 'scale=160:90:flags=area,format=gray', '-f', 'rawvideo', '-').stdout, 'u1').reshape(-1, 14400).astype('f4'); return a, np.abs(np.diff(g, axis=0)).mean(1), g.mean(1)
def motion():
    with ThreadPoolExecutor(3) as ex: R = list(ex.map(_motion, range(6)))
    d = np.concatenate([r[1] for r in R]); g = np.concatenate([r[2] for r in R]); still = [round(i / 30, 1) for i in range(0, len(d) - 60, 15) if d[i:i + 60].max() < .02]; dark = [round(i / 30, 1) for i in range(60, len(g) - 90, 15) if g[i:i + 30].max() < 9]
    assert not still, still; assert not dark, dark; return 'motion: no frozen and no black stretch'
def sound():
    pcm = lambda p: np.frombuffer(run('-i', p, '-vn', '-ac', '1', '-ar', '8000', '-f', 'f32le', '-').stdout, 'f4'); a, b, v = pcm(M), pcm('build/mix.wav'), pcm('build/voice.wav'); low = 1.
    for s in T['shots']:
        for l in s['lines']: i, j = int(l['start'] * 8000), int(l['end'] * 8000); low = min(low, np.corrcoef(a[i:j], b[i:j])[0, 1]); assert np.abs(v[i:i + 4000]).max() > .02, l
    assert low > .95, low; return f'sound: lines up with the mix at every line (lowest correlation {low:.3f})'
def loudness():
    e = run('-i', M, '-vn', '-af', 'ebur128=peak=true', '-f', 'null', '-').stderr.decode(); e = e[e.rindex('Summary:'):]; q = {k: float(e.split(k + ':')[1].split()[0]) for k in ('I', 'LRA', 'Peak')}; assert -17.5 < q['I'] < -14.5 and q['Peak'] < -1, q; return f'loudness: {q}'
def _same(f):
    """A frame of the film against the same frame drawn again: as it is, and with the grain softened, which the encoder may change freely."""
    import cv2; a = np.frombuffer(run('-ss', f'{(f - .5) / 30:.4f}', '-i', M, '-frames:v', '1', '-vf', 'scale=in_color_matrix=bt709:in_range=tv:flags=bicubic+accurate_rnd+full_chroma_int,format=bgr24', '-f', 'rawvideo', '-').stdout, 'u1').reshape(1080, 1920, 3).astype('f4'); b = film.frame(f).astype('f4'); tint = float(np.abs((a - b).mean((0, 1))).max()); a, b = (x @ np.array([.0722, .7152, .2126], 'f4') for x in (a, b)); g = lambda x: cv2.GaussianBlur(x, (11, 11), 1.5); soft = lambda x: cv2.GaussianBlur(x, (0, 0), 1.2)
    def ssim(a, b): ma, mb = g(a), g(b); va, vb, vc = g(a * a) - ma * ma, g(b * b) - mb * mb, g(a * b) - ma * mb; return float((((2 * ma * mb + 6.5) * (2 * vc + 58.5)) / ((ma * ma + mb * mb + 6.5) * (va + vb + 58.5))).mean())
    return ssim(a, b), ssim(soft(a), soft(b)), tint
def fidelity():
    F = [int(x) for x in np.linspace(60, N - 80, 24)]
    with ProcessPoolExecutor(3) as ex: raw, q, tint = zip(*ex.map(_same, F))
    assert np.mean(q) > .98 and min(q) > .96 and min(raw) > .85 and max(tint) < 1, (np.mean(q), min(q), min(raw), max(tint), F[int(np.argmin(q))] / 30); return f'against frames drawn again: SSIM {np.mean(q):.4f}, lowest {min(q):.4f} at {F[int(np.argmin(q))] / 30:.1f} s; with the grain {np.mean(raw):.3f}; colours within {max(tint):.1f} of 255'
def sources():
    C, Q = (json.loads(Path(p).read_text('utf8')) for p in ('build/credits.json', 'photos.json')); used = {p[2][2:].split('/')[0] for p in film.P if p[2][0] == 'P'}; assert used <= set(C), used - set(C); text = Path('CREDITS.md').read_text('utf8'); miss = [k for k in used if C[k]['title'] not in text]; assert not miss, miss; return f'sources: {len(used)} photographs, all credited'
if __name__ == '__main__':
    jobs = [globals()[n] for n in sys.argv[1:]] or [covers, captions, streams, motion, sound, loudness, fidelity, sources]; ok = True
    with ThreadPoolExecutor(3) as ex:
        for j, f in [(j, ex.submit(j)) for j in jobs]:
            try: print('ok  ', f.result(), flush=True)
            except Exception as e: ok = False; print('FAIL', j.__name__, repr(e)[:500], flush=True)
    raise SystemExit(0 if ok else 1)
