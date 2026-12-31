"""python verify.py [check ...]   The finished film: decoded, measured, and compared with frames drawn again. The checks run side by side."""
import difflib, json, os, re, subprocess as sp, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import cv2, numpy as np
from PIL import Image, JpegImagePlugin
os.chdir(Path(__file__).resolve().parent)
from look import timeline, FPS, HERE
from film import total
from script import NAME, SHOTS, EXTRA
import checks
M = f'out/{NAME}.mp4'; TL = timeline(); CAPS = [q for s in TL['shots'] for l in s['lines'] for q in l['caps']]; N = total()
def run(*a): return sp.run(['ffmpeg', '-hide_banner', '-threads', '3', *a], capture_output=True, check=True)
def covers():
    for n, size in (('out/cover.jpg', (1920, 1080)), ('out/cover-vertical.jpg', (1080, 1920)), ('out/cover-4x3.jpg', (1440, 1080)), ('out/cover-3x4.jpg', (1080, 1440))):
        with Image.open(n) as im: im.load(); assert im.size == size and JpegImagePlugin.get_sampling(im) == 0, n
    return 'covers: sizes right, 4:4:4'
def captions():
    from fontTools.ttLib import TTFont
    for k, f in (('en', 'Archivo'), ('zh', 'NotoSansSC')): cm = TTFont(f'build/fonts/{f}.ttf').getBestCmap(); bad = {ch for q in CAPS for ch in q[k] if ord(ch) not in cm}; assert not bad, bad
    for a, b in zip(CAPS, CAPS[1:]): assert a['end'] <= b['start'] + .01, (a['en'], b['en'])
    for x in ('en', 'zh', 'en-zh'): assert Path(f'out/subtitles/{NAME}.{x}.srt').read_text('utf8').count('-->') == len(CAPS)
    fast = [(round(len(q['zh']) / (q['end'] - q['start']), 1), q['zh']) for q in CAPS if len(q['zh']) / (q['end'] - q['start']) > 11]; assert not fast, fast; return f'captions: {len(CAPS)}, every letter has a glyph, none overlap, none too fast'
def streams():
    v, a = json.loads(sp.check_output(['ffprobe', '-v', 'error', '-show_streams', '-of', 'json', M]))['streams']; assert (v['width'], v['height'], v['pix_fmt'], v['color_space'], int(v['nb_frames'])) == (1920, 1080, 'yuv420p', 'bt709', N), (v['nb_frames'], N)
    t = sorted(int(x.strip(',')) for x in sp.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'packet=pts', '-of', 'csv=p=0', M], text=True).split()); assert t == list(range(0, N * 1000, 1000)), 'time stamps are not even'
    assert a['channels'] == 2 and a['sample_rate'] == '48000' and abs(float(a['duration']) - float(v['duration'])) < .05; return f"streams: {Path(M).stat().st_size / 1e6:.0f} MB, {N} frames, {float(v['duration']):.2f} s"
def flashes(m, big=20.):
    """Pairs of opposite changes in brightness, each of at least 20 levels of 255, in the worst second: (how many, when)."""
    turn, last, way = [], m[0], 0
    for i, v in enumerate(m):
        if way >= 0 and v < last - big: turn.append(i); last, way = v, -1
        elif way <= 0 and v > last + big: turn.append(i); last, way = v, 1
        elif way and (v - last) * way > 0: last = v
    return max(((sum(a <= x < a + FPS for x in turn) / 2, round(a / FPS, 1)) for a in turn), default=(0, 0))
def motion():
    from concurrent.futures import ThreadPoolExecutor
    from film import jobs
    J = [a for _, a, _ in jobs()]; e = [J[len(J) * k // 4] for k in range(4)] + [N]      # four stretches side by side; each begins with a part, and so with a key frame
    def small(k): r = run(*(['-ss', f'{e[k] / FPS - .001:.4f}'] if k else []), '-i', M, '-an', '-frames:v', str(e[k + 1] - e[k]), '-vf', 'scale=160:90:flags=area,format=gray', '-fps_mode', 'passthrough', '-f', 'rawvideo', '-').stdout; return np.frombuffer(r, 'u1').reshape(-1, 14400)
    with ThreadPoolExecutor(4) as ex: g = np.concatenate(list(ex.map(small, range(4))))
    assert len(g) == N, len(g); d = np.array([np.abs(g[i + 1].astype('i2') - g[i]).mean() for i in range(N - 1)])
    still = []; i = 15
    while i < N - 90:      # nothing moves for more than four seconds
        j = i
        while j < N - 2 and d[j] < .004: j += 1
        if j - i > 120: still.append((round(i / FPS, 1), round((j - i) / FPS, 1)))
        i = j + 1
    known = {round(c * FPS) + k for c in checks.cuts() + [q[x] for q in CAPS for x in ('start', 'end')] for k in range(-3, 6)}; jump = [(round((i + 1) / FPS, 2), round(float(d[i]), 1)) for i in range(2, len(d) - 2) if i + 1 not in known and not checks.busy(i / FPS) and d[i] > 9 and d[i] > 5 * np.median(d[max(i - 6, 0):i + 7])]
    fl = flashes(g.mean(1)); assert not still and not jump and fl[0] <= 3, f'still: {still}; jumps: {jump}; {fl[0]} flashes in the second after {fl[1]}'; return f'motion: no frozen stretch, no jump inside a scene, at most {fl[0]:.1f} flashes in any second'
def sound():
    pcm = lambda p: np.frombuffer(run('-i', p, '-vn', '-ac', '1', '-ar', '8000', '-f', 'f32le', '-').stdout, 'f4'); a, b = pcm(M), pcm('build/mix.wav'); c = [np.corrcoef(a[i:i + 40000], b[i:i + 40000])[0, 1] for i in range(0, min(len(a), len(b)) - 40000, 40000) if b[i:i + 40000].std() > 1e-4]; assert min(c) > .95, min(c); return f'sound: lines up with the mix (lowest correlation {min(c):.3f})'
def loudness():
    e = run('-i', M, '-vn', '-af', 'ebur128=peak=true', '-f', 'null', '-').stderr.decode(errors='replace'); e = e[e.rindex('Summary:'):]; q = {k: float(e.split(k + ':')[1].split()[0]) for k in ('I', 'LRA', 'Peak')}; assert -17.5 < q['I'] < -14.5 and q['Peak'] < -1, q; return f'loudness: {q}'
NUM = lambda x: re.sub(r"[^\w ]", '', x.lower().replace('-', ' ').replace('’', '').replace("'", '')).split()
def words(part=None):
    """What a speech recogniser understands in the finished mix, against the script. words1 to words3 take a third each, so that they can run together."""
    from faster_whisper import WhisperModel
    from voice import spoken
    S = TL['shots']; k = [0, 6, 12, len(S)]; A = S[k[part - 1]:k[part]]; t0, t1 = A[0]['start'], A[-1]['end']; a = np.frombuffer(run('-ss', str(t0), '-t', str(t1 - t0), '-i', M, '-vn', '-ac', '1', '-ar', '16000', '-f', 'f32le', '-').stdout, 'f4').copy(); ids = {s['id'] for s in A}
    got = NUM(' '.join(x.text for x in WhisperModel('small.en', compute_type='int8', cpu_threads=3).transcribe(a, beam_size=1, language='en', condition_on_previous_text=False)[0])); want = NUM(' '.join(L[0].replace('|', ' ') for i, _, X, _ in SHOTS if i in ids for L in X if 'clip' not in L[3]))
    q = difflib.SequenceMatcher(None, want, got, autojunk=False); r = sum(b.size for b in q.get_matching_blocks()) / len(want); Path(f'build/check/words{part}.txt').write_text('\n'.join(f'{want[a:b]} -> {got[c:d]}' for op, a, b, c, d in q.get_opcodes() if op != 'equal'), 'utf8'); assert r > .86, r; return f'words, part {part}: {r:.1%} recognised in the finished mix (differences in build/check/words{part}.txt)'
def words1(): return words(1)
def words2(): return words(2)
def words3(): return words(3)
def pick(f):
    r = run('-ss', f'{max(f / FPS - .004, 0):.4f}', '-i', M, '-an', '-frames:v', '1', '-vf', 'scale=1920:1080:in_color_matrix=bt709:in_range=tv,format=gray', '-f', 'rawvideo', '-').stdout; return np.frombuffer(r, 'u1').reshape(1080, 1920)
def fidelity():
    from film import frame
    cv2.setNumThreads(2); g = lambda x: cv2.GaussianBlur(x, (11, 11), 1.5); out = []; fs = [int(x) for x in np.linspace(50, N - 60, 18)]
    for f in fs: a = pick(f).astype('f4'); b = frame((f + .001) / FPS).astype('f4') @ np.array([.2126, .7152, .0722], 'f4'); a, b = g(a), g(b); ma, mb = g(a), g(b); va, vb, vc = g(a * a) - ma * ma, g(b * b) - mb * mb, g(a * b) - ma * mb; out.append(float((((2 * ma * mb + 6.5) * (2 * vc + 58.5)) / ((ma * ma + mb * mb + 6.5) * (va + vb + 58.5))).mean()))
    assert np.mean(out) > .965 and min(out) > .93, (np.mean(out), min(out), fs[int(np.argmin(out))] / FPS); return f'fidelity: against frames drawn again SSIM {np.mean(out):.4f}, lowest {min(out):.4f} at {fs[int(np.argmin(out))] / FPS:.1f} s'
def mono(): return checks.mono(M)
F = dict(covers=covers, captions=captions, streams=streams, motion=motion, sound=sound, loudness=loudness, words1=words1, words2=words2, words3=words3, fidelity=fidelity, mono=mono, cues=checks.cues, voice12k=checks.voice12k, sums=checks.sums, folding=checks.folding)
def one(n):
    try: return True, f'ok   {F[n]()}'
    except Exception as e: return False, f'FAIL {n} {repr(e)[:900]}'
if __name__ == '__main__':
    todo = [n for a in sys.argv[1:] or F for n in ([a] if a in F else [k for k in F if k.startswith(a)])]; ok = True; Path('build/check').mkdir(exist_ok=True, parents=True); sys.stdout.reconfigure(encoding='utf8')
    with ProcessPoolExecutor(4) as ex:
        for good, tx in ex.map(one, todo): ok &= good; print(tx, flush=True)
    raise SystemExit(0 if ok else 1)
