"""python verify.py [story strokes covers streams motion sound loudness fidelity]
The story in the timing table, and then the finished film: decoded, measured and compared with frames drawn again."""
import json, os, subprocess as sp, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import cv2, numpy as np
from PIL import Image, JpegImagePlugin
os.chdir(Path(__file__).resolve().parent)
from timing import *
M = 'out/The-Goat-Is-Late.mp4'; N = round(END * FPS); run = lambda *a: sp.run(['ffmpeg', '-hide_banner', '-threads', '3', *a], capture_output=True, check=True)
def pick(frames, w, h):
    """Frames of the film by number. Seeking by time is a frame out in some versions of FFmpeg."""
    f = sorted(set(frames)); r = [(i, next(j for j in range(i, N + 9) if j + 1 not in f)) for i in f if i - 1 not in f]; a = np.frombuffer(run('-i', M, '-an', '-vf', 'select=' + '+'.join(f'between(n\\,{i}\\,{j})' for i, j in r) + f',scale={w}:{h}:flags=area:in_color_matrix=bt709:in_range=tv,format=gray', '-fps_mode', 'passthrough', '-f', 'rawvideo', '-').stdout, 'u1').reshape(-1, h, w); assert len(a) == len(f); return dict(zip(f, a))
def story():
    assert all((t / BEAT) % 1 == 0 for _, t in SHOTS), 'a shot is off the beat'
    assert len(STROKES) == 12 and STROKES == sorted(STROKES) and WHO == [RING[(7 + k) % 12] for k in range(1, 13)] and WHO[-1] == 'goat', 'the clock is wrong'
    assert all(t < STROKES[-1] for t in EATEN.values()), 'something is eaten too late'; from zodiac import HOLES; assert set(HOLES) == set(EATEN), 'what it ate and its holes differ'; assert eaten(STROKES[-1]) == frozenset(HOLES)
    import skia; from paper import Sheet; from zodiac import goat      # every hole can be seen in the drawn Goat, and none before its time
    def paper(e): a = np.zeros((600, 700, 4), 'u1'); s = skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(700, 600, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType), a); c = s.getCanvas(); c.translate(380, 330); c.scale(1.8, 1.8); goat(Sheet(c), eaten=e); s.flushAndSubmit(); return a[..., 3] > 128
    whole = paper(()); [(_ for _ in ()).throw(AssertionError(k)) for k in HOLES if (whole & ~paper((k,))).sum() < 900]; return f'story: 12 strokes from the Monkey to the Goat, {len(HOLES)} things eaten and {len(HOLES)} holes'
def panes():
    """The moment at which each stroke is heard, and the moment at which the picture gets brighter. At strokes 3 to 5 the pane that lights up is out of the frame."""
    h, _ = np.frombuffer(run('-i', 'build/stem-hours.wav', '-ac', '1', '-ar', '6000', '-f', 'f32le', '-').stdout, 'f4'), 0; out = []; G = pick([round(s * FPS) + i for s in STROKES for i in range(-6, 7)], 192, 108)
    for k, s in enumerate(STROKES):
        a = np.abs(h[int((s - .4) * 6000):int((s + .4) * 6000)]); base = a[:1500].max() + 1e-6; on = s - .4 + int(np.argmax(a > max(base * 1.8, a.max() * .12))) / 6000
        g = np.array([G[round(s * FPS) + i].mean() for i in range(-6, 7)]); d = np.diff(g); j = int(np.argmax(d)) - 5; see = s + j / FPS; out.append((round(on - s, 3), round(see - s, 3), round(float(d.max()), 1)))
    bad = [(k + 1, *o) for k, o in enumerate(out) if abs(o[0]) > .034 or (k not in (2, 3, 4) and (o[2] < .5 or abs(o[1]) > .034))]; assert not bad, bad; return f'strokes: sound within {max(abs(o[0]) for o in out) * 1000:.0f} ms, light within {max(abs(o[1]) for k, o in enumerate(out) if k not in (2, 3, 4)) * 1000:.0f} ms of the table'
def covers():
    for n, size in (('out/cover.jpg', (1920, 1080)), ('out/cover-vertical.jpg', (1080, 1920)), ('out/cover-4x3.jpg', (1440, 1080)), ('out/cover-3x4.jpg', (1080, 1440))):
        with Image.open(n) as im: im.load(); assert im.size == size and JpegImagePlugin.get_sampling(im) == 0, n
    return 'covers: sizes right, 4:4:4'
def streams():
    v, a = json.loads(sp.check_output(['ffprobe', '-v', 'error', '-show_streams', '-of', 'json', M]))['streams']; assert (v['width'], v['height'], v['pix_fmt'], v['color_space'], int(v['nb_frames'])) == (1920, 1080, 'yuv420p', 'bt709', N), v['nb_frames']
    assert a['channels'] == 2 and a['sample_rate'] == '48000' and abs(float(a['duration']) - float(v['duration'])) < .05; return f"{Path(M).stat().st_size / 1e6:.0f} MB, {N} frames, {float(v['duration']):.2f} s"
CUTS = [t for _, t in SHOTS] + [27.9, 30., 55.5, 57.5, 93., 94.5, 97., 102.5, 105., 107., 116.5, 141.5, 146., 150.4]
def motion():
    from scenes import FIRE
    g = np.frombuffer(run('-i', M, '-an', '-vf', 'scale=160:90:flags=area,format=gray', '-f', 'rawvideo', '-').stdout, 'u1').reshape(-1, 14400).astype('f4'); assert len(g) == N; d = np.abs(np.diff(g, axis=0)).mean(1); known = {round(c * FPS) + k for c in (*CUTS, *STROKES, 153.75, 154.25, 154.5, 155.) for k in range(-1, 4)} | {round(c * FPS) + k for c in FIRE for k in range(12)}      # a firework lights up the whole hill
    still = [round(i / 30, 1) for i in range(15, len(d) - 90, 15) if d[i:i + 45].max() < .02 and g[i].mean() > 6]; jump = [(round((i + 1) / 30, 2), round(float(d[i]), 1)) for i in range(2, len(d) - 2) if i + 1 not in known and d[i] > 3 and d[i] > 3.5 * np.median(d[max(i - 6, 0):i + 7])]
    assert not still, still; assert not jump, jump; f = np.abs(np.diff(g.mean(1))); fl = max(int((f[i:i + 30] > 12).sum()) for i in range(len(f) - 30)); assert fl <= 3, f'{fl} flashes in a second'; return f'no frozen stretch, no jump inside a shot, at most {fl} flashes in any second'
def sound():
    pcm = lambda p: np.frombuffer(run('-i', p, '-vn', '-ac', '1', '-ar', '8000', '-f', 'f32le', '-').stdout, 'f4'); a, b = pcm(M), pcm('build/mix.wav'); c = [np.corrcoef(a[i:i + 40000], b[i:i + 40000])[0, 1] for i in range(0, min(len(a), len(b)) - 40000, 40000)]; assert min(c) > .97, min(c); return f'sound lines up with the mix (lowest correlation {min(c):.3f})'
def loudness():
    e = run('-i', M, '-vn', '-af', 'ebur128=peak=true', '-f', 'null', '-').stderr.decode(); e = e[e.rindex('Summary:'):]; q = {k: float(e.split(k + ':')[1].split()[0]) for k in ('I', 'LRA', 'Peak')}; assert -17.5 < q['I'] < -14.5 and q['Peak'] < -1, q; return f'loudness: {q}'
def fidelity():
    from film import frame
    g = lambda x: cv2.GaussianBlur(x, (11, 11), 1.5); out = []; fs = [int(x) for x in np.linspace(60, N - 80, 20)]
    got = pick(fs, 1920, 1080)
    for f in fs: a = got[f].astype('f4'); b = frame(f / 30).astype('f4') @ np.array([.2126, .7152, .0722], 'f4'); a, b = g(a), g(b); ma, mb = g(a), g(b); va, vb, vc = g(a * a) - ma * ma, g(b * b) - mb * mb, g(a * b) - ma * mb; out.append(float((((2 * ma * mb + 6.5) * (2 * vc + 58.5)) / ((ma * ma + mb * mb + 6.5) * (va + vb + 58.5))).mean()))
    assert np.mean(out) > .97 and min(out) > .94, (np.mean(out), min(out), fs[int(np.argmin(out))] / 30); return f'against frames drawn again: SSIM {np.mean(out):.4f}, lowest {min(out):.4f}'
if __name__ == '__main__':
    F = dict(story=story, strokes=panes, covers=covers, streams=streams, motion=motion, sound=sound, loudness=loudness, fidelity=fidelity); todo = sys.argv[1:] or list(F); ok = True
    with ThreadPoolExecutor(4) as ex:
        for n, f in [(n, ex.submit(F[n])) for n in todo]:
            try: print('ok  ', f.result(), flush=True)
            except Exception as e: ok = False; print('FAIL', n, repr(e)[:600], flush=True)
    raise SystemExit(0 if ok else 1)
