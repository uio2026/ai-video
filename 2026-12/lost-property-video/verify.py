"""Decode the film and check streams, motion, sound, covers and picture quality, side by side."""
import json, os, subprocess as sp
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import cv2, numpy as np
from PIL import Image, JpegImagePlugin
os.chdir(Path(__file__).resolve().parent)
from film import N, SUDDEN, frame, SHOTS
M = 'out/Lost-Property.mp4'; run = lambda *a: sp.run(['ffmpeg', '-hide_banner', '-threads', '3', *a], capture_output=True, check=True)
def covers():
    for n, size in (('out/cover.jpg', (1920, 1080)), ('out/cover-vertical.jpg', (1080, 1920)), ('out/cover-4x3.jpg', (1440, 1080)), ('out/cover-3x4.jpg', (1080, 1440))):
        with Image.open(n) as im: im.load(); assert im.size == size and JpegImagePlugin.get_sampling(im) == 0, n
    return 'covers: sizes right, 4:4:4'
def streams():
    v, a = json.loads(sp.check_output(['ffprobe', '-v', 'error', '-show_streams', '-of', 'json', M]))['streams']; assert (v['width'], v['height'], v['pix_fmt'], v['color_space'], int(v['nb_frames'])) == (1920, 1080, 'yuv420p', 'bt709', N), v['nb_frames']
    assert a['channels'] == 2 and a['sample_rate'] == '48000' and abs(float(a['duration']) - float(v['duration'])) < .05; return f"{Path(M).stat().st_size / 1e6:.0f} MB, {N} frames, {float(v['duration']):.2f} s"
def motion():
    g = np.frombuffer(run('-i', M, '-an', '-vf', 'scale=160:90:flags=area,format=gray', '-f', 'rawvideo', '-').stdout, 'u1').reshape(-1, 14400).astype('f4'); assert len(g) == N; d = np.abs(np.diff(g, axis=0)).mean(1); cuts = {round(a * 30) for _, a in SHOTS}
    still = [round(i / 30, 1) for i in range(0, len(d) - 45, 15) if d[i:i + 45].max() < .02]; jump = [(round((i + 1) / 30, 2), round(float(d[i]), 1)) for i in range(2, len(d) - 2) if i + 1 not in cuts and not any(-.05 < (i + 1) / 30 - s < .11 for s in SUDDEN) and d[i] > 2 and d[i] > 3.5 * np.median(d[max(i - 6, 0):i + 7])]
    assert not still, still; assert not jump, jump; return 'no frozen stretch, no jump inside a shot except the lightning and the window'
def sound():
    pcm = lambda p: np.frombuffer(run('-i', p, '-vn', '-ac', '1', '-ar', '8000', '-f', 'f32le', '-').stdout, 'f4'); a, b = pcm(M), pcm('build/mix.wav'); c = [np.corrcoef(a[i:i + 40000], b[i:i + 40000])[0, 1] for i in range(0, min(len(a), len(b)) - 40000, 40000)]; assert min(c) > .97, min(c); return f'sound lines up with the mix (lowest correlation {min(c):.3f})'
def loudness():
    e = run('-i', M, '-vn', '-af', 'ebur128=peak=true', '-f', 'null', '-').stderr.decode(); e = e[e.rindex('Summary:'):]; q = {k: float(e.split(k + ':')[1].split()[0]) for k in ('I', 'LRA', 'Peak')}; assert -19 < q['I'] < -14 and q['Peak'] < -1, q; return f'loudness: {q}'
def fidelity():
    g = lambda x: cv2.GaussianBlur(x, (11, 11), 1.5); out = []; fs = [int(x) for x in np.linspace(60, N - 60, 16)]
    with ThreadPoolExecutor(4) as ex: got = list(ex.map(lambda f: np.frombuffer(run('-ss', f'{(f - .5) / 30:.4f}', '-i', M, '-frames:v', '1', '-vf', 'scale=in_color_matrix=bt709:in_range=tv,format=gray', '-f', 'rawvideo', '-').stdout, 'u1').reshape(1080, 1920).astype('f4'), fs))
    for f, a in zip(fs, got): b = frame(f / 30)[..., :3].astype('f4') @ np.array([.2126, .7152, .0722], 'f4'); a, b = g(a), g(b); ma, mb = g(a), g(b); va, vb, vc = g(a * a) - ma * ma, g(b * b) - mb * mb, g(a * b) - ma * mb; out.append(float((((2 * ma * mb + 6.5) * (2 * vc + 58.5)) / ((ma * ma + mb * mb + 6.5) * (va + vb + 58.5))).mean()))
    assert np.mean(out) > .97 and min(out) > .94, (np.mean(out), min(out)); return f'against frames drawn again, film grain smoothed away: SSIM {np.mean(out):.4f}, lowest {min(out):.4f}'
if __name__ == '__main__':
    ok = True
    with ThreadPoolExecutor(4) as ex: jobs = [(f, ex.submit(f)) for f in (covers, streams, motion, sound, loudness)]; jobs.append((fidelity, ex.submit(fidelity)))
    for j, f in jobs:
        try: print('ok  ', f.result(), flush=True)
        except Exception as e: ok = False; print('FAIL', j.__name__, repr(e)[:600], flush=True)
    raise SystemExit(0 if ok else 1)
