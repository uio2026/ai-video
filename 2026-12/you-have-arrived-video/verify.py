"""Checks the exported film: streams, motion, sound against picture, captions, covers, and the picture against a fresh drawing. The checks run side by side."""
import json, pathlib, subprocess as sp, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image, JpegImagePlugin
from timeline import T, FPS
HERE = pathlib.Path(__file__).resolve().parent; NAME = HERE / 'out/You-Have-Arrived'; M = f'{NAME}.mp4'; B = HERE / 'build'
TOTAL = sum(int(round((b - a) * FPS)) for a, b in T['shots'].values())
run = lambda *a: sp.run(['ffmpeg', '-hide_banner', '-threads', '3', *a], capture_output=True, check=True)


def covers():
    for n, size in (('out/cover.jpg', (1920, 1080)), ('out/cover-vertical.jpg', (1080, 1920)), ('out/cover-4x3.jpg', (1440, 1080)), ('out/cover-3x4.jpg', (1080, 1440))):
        with Image.open(HERE / n) as im: im.load(); assert im.size == size and JpegImagePlugin.get_sampling(im) == 0, n
    return 'covers: sizes right, 4:4:4'


def captions():
    from film import CAPS; from sets import font
    for a, b, e, z in CAPS:
        for q, f in ((e, font('Jost.ttf', 39, 500)), (z, font('NotoSansSC.ttf', 33, 500))):
            bad = [c for c in q if c != ' ' and not f.unicharToGlyph(ord(c))]; assert not bad, (q, bad); assert f.measureText(q) < 1640, q
    for p, q in zip(CAPS, CAPS[1:]): assert p[1] <= q[0] + .001, (p, q)
    for x in ('en', 'zh', 'en-zh'): assert (HERE / f'out/subtitles/{pathlib.Path(NAME).name}.{x}.srt').read_text('utf8').count('-->') == len(CAPS)
    fast = [z for a, b, e, z in CAPS if len(z) / (b - a) > 9]; return f'captions: {len(CAPS)}, every letter has a glyph, none overlap, all fit; over 9 Chinese characters a second: {fast}'


def streams():
    v, a = json.loads(sp.check_output(['ffprobe', '-v', 'error', '-show_streams', '-of', 'json', M]))['streams']; n = int(v['nb_frames'])
    assert (v['width'], v['height'], v['pix_fmt'], v['color_space'], v['r_frame_rate'], n) == (1920, 1080, 'yuv420p', 'bt709', f'{FPS}/1', TOTAL), (v['nb_frames'], TOTAL)
    assert a['channels'] == 2 and a['sample_rate'] == '48000' and abs(float(a['duration']) - TOTAL / FPS) < .06, a['duration']
    return f"streams: {pathlib.Path(M).stat().st_size / 1e6:.0f} MB, {n} pictures, {int(TOTAL / FPS // 60)}:{TOTAL / FPS % 60:05.2f}"


def motion():
    g = np.frombuffer(run('-i', M, '-an', '-vf', 'scale=160:90:flags=area,format=gray', '-f', 'rawvideo', '-').stdout, 'u1').reshape(-1, 14400).astype('f4'); assert len(g) == TOTAL, len(g)
    d = np.abs(np.diff(g, axis=0)).mean(1); still = [round(i / FPS, 1) for i in range(0, len(d) - 36, 12) if d[i:i + 36].max() < .004]; dark = [round(i / FPS, 1) for i in range(0, len(g) - 24, 12) if g[i:i + 24].mean(1).max() < 14]
    c0 = T['shots']['credits'][0]; bad = [t for t in dark if not T['shots']['hug'][1] - 1 < t < c0 + 2]; assert not bad, bad
    ok = [t for t in still if not (T['shots']['title'][0] < t < T['shots']['title'][1] or c0 < t < T['shots']['credits'][1] or T['shots']['how'][0] < t < T['shots']['how'][1])]; assert not ok, ok
    return f'motion: nothing frozen, dark only at the fade before the credits {dark}'


def sound():
    pcm = lambda p: np.frombuffer(run('-i', str(p), '-vn', '-ac', '1', '-ar', '8000', '-f', 'f32le', '-').stdout, 'f4'); a, b, v = pcm(M), pcm(B / 'mix.wav'), pcm(B / 'stem-voice.wav'); low = 1.
    for i, (s, e, _) in T['lines'].items():
        x, y = int(s * 8000), int(e * 8000); low = min(low, float(np.corrcoef(a[x:y], b[x:y])[0, 1])); assert np.abs(v[x:y]).max() > .02, i
    assert low > .95, low; return f'sound: lines up with the mix at every line (lowest correlation {low:.3f})'


def loudness():
    e = run('-i', M, '-vn', '-af', 'ebur128=peak=true', '-f', 'null', '-').stderr.decode(); e = e[e.rindex('Summary:'):]; q = {k: float(e.split(k + ':')[1].split()[0]) for k in ('I', 'LRA', 'Peak')}; assert -17 < q['I'] < -15 and q['Peak'] < -1, q; return f'loudness: {q}'


def words():
    """What a listener hears: the finished mix, transcribed in pieces cut at the silences, its words sorted by time and compared with the script."""
    from voice import match; from script import BY; from faster_whisper import WhisperModel
    import soundfile as sf; from scipy.signal import resample_poly
    x, sr = sf.read(B / 'mix.wav'); x = resample_poly(x.mean(1), 1, 3).astype('f4'); m = WhisperModel('small.en', device='cpu', compute_type='int8', cpu_threads=3, num_workers=2); L = sorted((a, b, i) for i, (a, b, _) in T['lines'].items() if i != 'how_b'); C = [[]]
    for l in L: (C.append([]) if C[-1] and l[1] - C[-1][0][0] > 27 else None); C[-1].append(l)
    def one(c):
        t0 = max(c[0][0] - .4, 0); s, _ = m.transcribe(x[int(t0 * 16000):int((c[-1][1] + .5) * 16000)], beam_size=5, word_timestamps=True, condition_on_previous_text=False, initial_prompt='Otis, Mina, Maud.'); W = [(t0 + (w.start + w.end) / 2, w.word) for q in s for w in q.words]
        return [(match(' '.join(w for t, w in W if a - .35 < t < b + .35), BY[i]['say']), i, ' '.join(w.strip() for t, w in W if a - .35 < t < b + .35)) for a, b, i in c]
    with ThreadPoolExecutor(2) as ex: r = sorted(q for c in ex.map(one, C) for q in c)
    return f'words: {len(r)} lines, heard {np.mean([q[0] for q in r]):.3f} of the script on average; least clear: ' + '; '.join(f'{i} {q:.2f} "{h}"' for q, i, h in r[:12])


def fidelity():
    """Pictures of the film against the same pictures drawn again. The company film has random grain, which no encoder keeps exactly, so it has a limit of its own."""
    from film import Film; from scipy.ndimage import gaussian_filter as g
    f = Film(); fs = [int(x) for x in np.linspace(50, TOTAL - 30, 24)]; q = []; S = []; n = 0
    for i in T['order']: k = int(round((T['shots'][i][1] - T['shots'][i][0]) * FPS)); S.append((n, k, T['shots'][i][0])); n += k
    def film_(k): return np.frombuffer(run('-ss', f'{(k - .5) / FPS:.4f}', '-i', M, '-frames:v', '1', '-vf', 'scale=in_color_matrix=bt709:in_range=tv,format=gray', '-f', 'rawvideo', '-').stdout, 'u1').reshape(1080, 1920).astype('f4')
    with ThreadPoolExecutor(4) as ex: A = list(ex.map(film_, fs))
    for k, a in zip(fs, A):
        n0, _, t0 = next(s for s in S if s[0] <= k < s[0] + s[1]); b = f.frame(t0 + (k - n0 + 1e-4) / FPS).astype('f4') @ np.array([.2126, .7152, .0722], 'f4'); G = lambda x: g(x, 1.5); ma, mb = G(a), G(b); va, vb, vc = G(a * a) - ma * ma, G(b * b) - mb * mb, G(a * b) - ma * mb; q.append(float((((2 * ma * mb + 6.5) * (2 * vc + 58.5)) / ((ma * ma + mb * mb + 6.5) * (va + vb + 58.5))).mean()))
    a, b = (t * FPS for t in T['shots']['how']); grain = [x for x, k in zip(q, fs) if a <= k < b]; rest = [(x, k) for x, k in zip(q, fs) if not a <= k < b]; low = min(rest); assert np.mean([x for x, _ in rest]) > .98 and low[0] > .95 and min(grain) > .90, (low, grain)
    return f'picture: SSIM {np.mean([x for x, _ in rest]):.4f} against a fresh drawing, lowest {low[0]:.4f} at {low[1] / FPS:.1f} s; in the grainy company film {np.mean(grain):.4f}'


if __name__ == '__main__':
    J = [covers, captions, streams, motion, sound, loudness, words]; J = [j for j in J + [fidelity] if len(sys.argv) < 2 or j.__name__ in sys.argv[1:]]; ok = True
    with ThreadPoolExecutor(4) as ex:
        F = [(j, ex.submit(j)) for j in J if j is not fidelity]
        if fidelity in J:
            try: print('ok  ', fidelity(), flush=True)          # the graphics card stays in this thread
            except AssertionError as e: ok = False; print('FAIL', 'fidelity', e, flush=True)
        for j, r in F:
            try: print('ok  ', r.result(), flush=True)
            except AssertionError as e: ok = False; print('FAIL', j.__name__, e, flush=True)
    sys.exit(not ok)
