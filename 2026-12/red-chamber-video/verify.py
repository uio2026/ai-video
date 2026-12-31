"""python verify.py [check ...]   The finished film: decoded, measured, and compared with frames drawn again. The checks run side by side."""
import difflib, json, os, re, subprocess as sp, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import cv2, numpy as np
from PIL import Image, JpegImagePlugin
os.chdir(Path(__file__).resolve().parent)
from cues import timeline, FPS, CAPTIONS
from film import total
from script import NAME, SHOTS, LANG
import checks                                              # what only this film can check, and the cuts inside its shots
EXTRA, CUTS, HOLD = checks.EXTRA, checks.CUTS, getattr(checks, 'HOLD', 1)      # HOLD: for how many frames a drawing stands
M = f'out/{NAME}.mp4'; T = timeline(); CAPS = [q for s in T['shots'] for l in s['lines'] for q in l['caps']]; N = total(); run = lambda *a: sp.run(['ffmpeg', '-hide_banner', '-threads', '3', *a], capture_output=True, check=True)
def pick(frames, w=1920, h=1080, pix='gray'):
    """Frames of the film by number; seeking by time can be a frame out."""
    f = sorted(set(frames)); r = run('-i', M, '-an', '-vf', 'select=' + '+'.join(f'eq(n\\,{i})' for i in f) + f',scale={w}:{h}:flags=area:in_color_matrix=bt709:in_range=tv,format={pix}', '-fps_mode', 'passthrough', '-f', 'rawvideo', '-').stdout; a = np.frombuffer(r, 'u1').reshape(len(f), h, w, -1); return dict(zip(f, a.squeeze(-1) if pix == 'gray' else a))
def covers():
    for n, size in (('out/cover.jpg', (1920, 1080)), ('out/cover-vertical.jpg', (1080, 1920)), ('out/cover-4x3.jpg', (1440, 1080)), ('out/cover-3x4.jpg', (1080, 1440))):
        with Image.open(n) as im: im.load(); assert im.size == size and JpegImagePlugin.get_sampling(im) == 0, n
    return 'covers: sizes right, 4:4:4'
def captions():
    from fontTools.ttLib import TTFont
    for k in ('en', 'zh'):
        cm = TTFont(f'build/fonts/{CAPTIONS[k][0]}.ttf').getBestCmap(); bad = {ch for q in CAPS for ch in q[k] if ord(ch) not in cm}; assert not bad, bad
    for a, b in zip(CAPS, CAPS[1:]): assert a['end'] <= b['start'] + .01, (a['en'], b['en'])
    o = 'en' if LANG == 'zh' else 'zh'
    for x in (LANG, o, f'{LANG}-{o}'): assert Path(f'out/subtitles/{NAME}.{x}.srt').read_text('utf8').count('-->') == len(CAPS)
    return f'captions: {len(CAPS)}, every letter has a glyph, none overlap'
def streams():
    v, a = json.loads(sp.check_output(['ffprobe', '-v', 'error', '-show_streams', '-of', 'json', M]))['streams']; assert (v['width'], v['height'], v['pix_fmt'], v['color_space'], int(v['nb_frames'])) == (1920, 1080, 'yuv420p', 'bt709', N), (v['nb_frames'], N)
    assert a['channels'] == 2 and a['sample_rate'] == '48000' and abs(float(a['duration']) - float(v['duration'])) < .05; return f"{Path(M).stat().st_size / 1e6:.0f} MB, {N} frames, {float(v['duration']):.2f} s"
def flashes(m, big=20.):
    """Pairs of opposite changes in brightness, each of at least 20 levels of 255, in the worst second: (how many, when)."""
    turn, last, way = [], m[0], 0
    for i, v in enumerate(m):
        if way >= 0 and v < last - big: turn.append(i); last, way = v, -1
        elif way <= 0 and v > last + big: turn.append(i); last, way = v, 1
        elif way and (v - last) * way > 0: last = v
    return max(((sum(a <= x < a + FPS for x in turn) / 2, round(a / FPS, 1)) for a in turn), default=(0, 0))
def motion():
    g = np.frombuffer(run('-i', M, '-an', '-vf', 'scale=160:90:flags=area,format=gray', '-f', 'rawvideo', '-').stdout, 'u1').reshape(-1, 14400).astype('f4'); assert len(g) == N; d = np.abs(np.diff(g, axis=0)).mean(1); known = {round(c * FPS) + k for c in [s['start'] for s in T['shots']] + [q[x] for q in CAPS for x in ('start', 'end')] + [t for t in CUTS] for k in range(-2, 5)}
    still = [round(i / 30, 1) for i in range(15, len(d) - 90, 15) if d[i:i + 45].max() < .02 and g[i].mean() > 6 and not any(a <= i / 30 <= b for a, b in getattr(checks, 'STILL', []))]      # STILL: where a picture is meant to stand
    K = np.arange(len(g)) if HOLD == 1 else np.r_[0, np.where(d > .12)[0] + 1]; e = np.abs(np.diff(g[K], axis=0)).mean(1); jump = [(round(K[i + 1] / 30, 2), round(float(e[i]), 1)) for i in range(2, len(e) - 2) if not {int(K[i + 1]) - q for q in range(HOLD)} & known and e[i] > 4 * HOLD ** .5 and e[i] > 4 * np.median(e[max(i - 6, 0):i + 7])]
    fl = flashes(g.mean(1)); assert not still, f'still: {still}'; assert not jump, f'jumps: {jump}'; assert fl[0] <= 3, f'{fl[0]} flashes in the second after {fl[1]}'; return f'motion: no frozen stretch, no jump inside a shot, at most {fl[0]:.1f} flashes in any second'
def sound():
    pcm = lambda p: np.frombuffer(run('-i', p, '-vn', '-ac', '1', '-ar', '8000', '-f', 'f32le', '-').stdout, 'f4'); a, b = pcm(M), pcm('build/mix.wav'); c = [np.corrcoef(a[i:i + 40000], b[i:i + 40000])[0, 1] for i in range(0, min(len(a), len(b)) - 40000, 40000) if b[i:i + 40000].std() > 1e-4]; assert min(c) > .95, min(c); return f'sound: lines up with the mix (lowest correlation {min(c):.3f})'
def loudness():
    e = run('-i', M, '-vn', '-af', 'ebur128=peak=true', '-f', 'null', '-').stderr.decode(); e = e[e.rindex('Summary:'):]; q = {k: float(e.split(k + ':')[1].split()[0]) for k in ('I', 'LRA', 'Peak')}; assert -17.5 < q['I'] < -14.5 and q['Peak'] < -1, q; return f'loudness: {q}'
def words():
    """What a speech recogniser understands in the finished film, against the script; Chinese is compared by its sounds."""
    from faster_whisper import WhisperModel
    norm = (lambda x: __import__('pypinyin').lazy_pinyin(re.sub(r'[^\u4e00-\u9fff]', '', x))) if LANG == 'zh' else (lambda x: re.sub(r"[^\w ]", '', x.lower().replace('-', ' ').replace('’', '')).split()); a = np.frombuffer(run('-i', M, '-vn', '-ac', '1', '-ar', '16000', '-f', 'f32le', '-').stdout, 'f4').copy()
    got = norm(' '.join(x.text for x in WhisperModel('small.en' if LANG == 'en' else 'small', compute_type='int8', cpu_threads=5).transcribe(a, beam_size=1, language=LANG, condition_on_previous_text=False)[0])); want = norm(' '.join(L[0].replace('|', ' ') for _, _, X, _ in SHOTS for L in X)); q = difflib.SequenceMatcher(None, want, got, autojunk=False); r = sum(b.size for b in q.get_matching_blocks()) / len(want)
    Path('build/check/words.txt').write_text('\n'.join(f'{want[a:b]} -> {got[c:d]}' for op, a, b, c, d in q.get_opcodes() if op != 'equal'), 'utf8'); assert r > .88, r; return f'words: {r:.1%} recognised in the finished mix (differences in build/check/words.txt)'
def fidelity():
    from film import frame
    g = lambda x: cv2.GaussianBlur(x, (11, 11), 1.5); out = []; fs = [int(x) for x in np.linspace(50, N - 60, 16)]; got = pick(fs)
    for f in fs: a = got[f].astype('f4'); b = frame(f / FPS).astype('f4') @ np.array([.2126, .7152, .0722], 'f4'); a, b = g(a), g(b); ma, mb = g(a), g(b); va, vb, vc = g(a * a) - ma * ma, g(b * b) - mb * mb, g(a * b) - ma * mb; out.append(float((((2 * ma * mb + 6.5) * (2 * vc + 58.5)) / ((ma * ma + mb * mb + 6.5) * (va + vb + 58.5))).mean()))
    assert np.mean(out) > .965 and min(out) > .93, (np.mean(out), min(out), fs[int(np.argmin(out))] / FPS); return f'fidelity: against frames drawn again SSIM {np.mean(out):.4f}, lowest {min(out):.4f} at {fs[int(np.argmin(out))] / FPS:.1f} s'
if __name__ == '__main__':
    F = dict(covers=covers, captions=captions, streams=streams, motion=motion, sound=sound, loudness=loudness, words=words, fidelity=fidelity, **EXTRA); todo = sys.argv[1:] or list(F); ok = True; Path('build/check').mkdir(exist_ok=True)
    with ThreadPoolExecutor(4) as ex:
        for n, f in [(n, ex.submit(F[n])) for n in todo]:
            try: print('ok  ', f.result(), flush=True)
            except Exception as e: ok = False; print('FAIL', n, repr(e)[:700], flush=True)
    raise SystemExit(0 if ok else 1)
