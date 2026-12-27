"""Decode an edition and check streams, motion, sound, captions, covers and picture: python tools/hn-weather/verify.py 2026-12/hn-2026-11-video"""
import json, os, subprocess as sp, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image, JpegImagePlugin
from scipy.ndimage import gaussian_filter
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import info
from film import FPS, Film
from look import face_for
from steps import COVERS, LATER
E = Path(sys.argv[1] if len(sys.argv) > 1 else '.').resolve(); N = E / 'out' / info(E)['FILE']; M = f'{N}.mp4'; F = Film(E); TL = json.loads((E / 'build/timeline.json').read_text('utf8')); CAPS = [q for s in TL['shots'] for l in s['lines'] for q in l['caps']]
run = lambda *a: sp.run(['ffmpeg', '-hide_banner', '-threads', '3', *map(str, a)], capture_output=True, check=True)


def covers():
    for n, size, _ in COVERS:
        if n in LATER and not (E / n).exists(): continue
        with Image.open(E / n) as im: im.load(); assert im.size == size and JpegImagePlugin.get_sampling(im) == 0, n
    return 'covers: sizes right, 4:4:4'
def captions():
    bad = {ch for q in CAPS for ch in q['en'] + q['zh'] if not face_for(ch)}; assert not bad, bad
    for a, b in zip(CAPS, CAPS[1:]): assert a['end'] <= b['start'] + .01, (a['en'], b['en'])
    for x in ('en', 'zh', 'en-zh'): assert Path(f'{N}.{x}.srt').read_text('utf8').count('-->') == len(CAPS)
    fast = [q['zh'] for q in CAPS if len(q['zh']) / (q['end'] - q['start']) > 9]; return f'captions: {len(CAPS)}, every letter has a glyph, none overlap; over 9 Chinese characters a second: {fast}'
def streams():
    v, a = json.loads(sp.check_output(['ffprobe', '-v', 'error', '-show_streams', '-of', 'json', M]))['streams']
    assert (v['width'], v['height'], v['pix_fmt'], v['color_space'], v['r_frame_rate'], int(v['nb_frames'])) == (1920, 1080, 'yuv420p', 'bt709', '30/1', F.total), (v['r_frame_rate'], v['nb_frames'], F.total)
    assert a['channels'] == 2 and a['sample_rate'] == '48000' and abs(float(a['duration']) - float(v['duration'])) < .05
    return f"streams: {Path(M).stat().st_size / 1e6:.0f} MB, {v['nb_frames']} frames, {float(v['duration']):.2f} s"
def motion():
    g = np.frombuffer(run('-i', M, '-an', '-vf', 'scale=160:90:flags=area,format=gray', '-f', 'rawvideo', '-').stdout, 'u1').reshape(-1, 14400).astype('f4')
    assert len(g) == F.total, len(g); d = np.abs(np.diff(g, axis=0)).mean(1); cut = {round(s.start * FPS) - 1 for s in F.shots}
    still = [round(i / 30, 1) for i in range(0, len(d) - 45, 15) if d[i:i + 45].max() < .01]; dark = [round(i / 30, 1) for i in range(0, len(g) - 30, 15) if g[i:i + 15].mean(1).max() < 17]
    jump = [(s, round(float(d[i]), 1)) for s in F.shots[1:] for i in [round(s.start * FPS) - 1] if d[i] > 6]; assert not still and not dark and not jump, (still, dark, [(s.id, x) for s, x in jump])
    flash = sorted(((round(float(x), 1), round(i / 30, 1)) for i, x in enumerate(d) if x > 12 and i not in cut), reverse=True)[:6]; return f'motion: no frozen or black stretch, no jump between shots; strongest changes (lightning) {flash}'
def sound():
    pcm = lambda p: np.frombuffer(run('-i', p, '-vn', '-ac', '1', '-ar', '8000', '-f', 'f32le', '-').stdout, 'f4')
    a, b, v = pcm(M), pcm(E / 'build/mix.wav'), pcm(E / 'build/voice.wav'); low = 1.
    for s in TL['shots']:
        for l in s['lines']:
            i, j = int(l['start'] * 8000), int(l['end'] * 8000); low = min(low, np.corrcoef(a[i:j], b[i:j])[0, 1]); assert np.abs(v[i:i + 4000]).max() > .02, l
    assert low > .95, low; return f'sound: lines up with the mix at every line (lowest correlation {low:.3f})'
def loudness():
    e = run('-i', M, '-vn', '-af', 'ebur128=peak=true', '-f', 'null', '-').stderr.decode(); e = e[e.rindex('Summary:'):]; q = {k: float(e.split(k + ':')[1].split()[0]) for k in ('I', 'LRA', 'Peak')}
    assert -17 < q['I'] < -15 and q['Peak'] < -1, q; return f'loudness: {q}'
def ssim(a, b):
    g = lambda x: gaussian_filter(x, 1.5); ma, mb = g(a), g(b); va, vb, vc = g(a * a) - ma * ma, g(b * b) - mb * mb, g(a * b) - ma * mb
    return float((((2 * ma * mb + 6.5) * (2 * vc + 58.5)) / ((ma * ma + mb * mb + 6.5) * (va + vb + 58.5))).mean())
def fidelity(count=24):
    """Frames of the film against the same frames drawn again."""
    luma = np.array([.2126, .7152, .0722], 'f4'); fs = [int(x) for x in np.linspace(40, F.total - 40, count)]; got = lambda f: np.frombuffer(run('-ss', f'{(f - .5) / 30:.4f}', '-i', M, '-frames:v', '1', '-vf', 'scale=in_color_matrix=bt709:in_range=tv,format=rgb24', '-f', 'rawvideo', '-').stdout, 'u1').reshape(1080, 1920, 3).astype('f4') @ luma
    q = [ssim(got(f), F.frame(f / 30).astype('f4') @ luma) for f in fs]; i = int(np.argmin(q)); assert np.mean(q) >= .98 and min(q) > .95, (np.mean(q), q[i], fs[i] / 30)
    return f'picture: against frames drawn again SSIM {np.mean(q):.4f}, lowest {q[i]:.4f} at {fs[i] / 30:.1f} s'


if __name__ == '__main__':
    ok = True
    def say(name, f):
        global ok
        try: print('ok  ', f(), flush=True)
        except Exception as x: ok = False; print('FAIL', name, repr(x)[:500], flush=True)
    with ThreadPoolExecutor(3) as ex:
        jobs = [(j.__name__, ex.submit(j)) for j in (covers, captions, streams, motion, sound, loudness)]; say('fidelity', fidelity)             # the map can be drawn only in this thread
        for n, j in jobs: say(n, j.result)
    raise SystemExit(0 if ok else 1)
