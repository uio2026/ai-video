"""python verify.py [check ...]   The finished film: decoded, measured, and compared with frames drawn again. The checks run side by side."""
import difflib, json, math, os, re, subprocess as sp, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image, JpegImagePlugin
os.chdir(Path(__file__).resolve().parent)
from look import *
from film import total, jobs
from script import NAME, SHOTS
M = f'out/{NAME}.mp4'; TL = timeline(); CAPS = [q for s in TL['shots'] for l in s['lines'] for q in l['caps']]; N = total()
def run(*a): return sp.run(['ffmpeg', '-hide_banner', '-threads', '3', *a], capture_output=True, check=True)
def covers():
    for n, size in (('out/cover.jpg', (1920, 1080)), ('out/cover-vertical.jpg', (1080, 1920)), ('out/cover-4x3.jpg', (1440, 1080)), ('out/cover-3x4.jpg', (1080, 1440))):
        with Image.open(n) as im: im.load(); assert im.size == size and JpegImagePlugin.get_sampling(im) == 0, n
    return 'covers: sizes right, 4:4:4'
def captions():
    from fontTools.ttLib import TTFont
    for k, f in (('en', 'Inter'), ('zh', 'NotoSansSC')): cm = TTFont(f'build/fonts/{f}.ttf').getBestCmap(); bad = {ch for q in CAPS for ch in q[k] if ord(ch) not in cm}; assert not bad, bad
    for a, b in zip(CAPS, CAPS[1:]): assert a['end'] <= b['start'] + .01, (a['en'], b['en'])
    fast = [(round(len(q['zh']) / (q['end'] - q['start']), 1), q['zh']) for q in CAPS if len(q['zh']) / (q['end'] - q['start']) > 11]; assert not fast, fast; return f'captions: {len(CAPS)}, every letter has a glyph, none overlap, none too fast'
def streams():
    v, a = json.loads(sp.check_output(['ffprobe', '-v', 'error', '-show_streams', '-of', 'json', M]))['streams']; assert (v['width'], v['height'], v['pix_fmt'], v['color_space'], int(v['nb_frames'])) == (1920, 1080, 'yuv420p', 'bt709', N), (v['nb_frames'], N)
    t = sorted(int(x.strip(',')) for x in sp.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'packet=pts', '-of', 'csv=p=0', M], text=True).split()); assert t == list(range(0, N * 1000, 1000)), 'time stamps are not even'
    assert a['channels'] == 2 and a['sample_rate'] == '48000' and abs(float(a['duration']) - float(v['duration'])) < .05; return f"streams: {Path(M).stat().st_size / 1e6:.0f} MB, {N} frames, {float(v['duration']):.2f} s"
def flashes(m, big=20.):
    turn, last, way = [], m[0], 0
    for i, v in enumerate(m):
        if way >= 0 and v < last - big: turn.append(i); last, way = v, -1
        elif way <= 0 and v > last + big: turn.append(i); last, way = v, 1
        elif way and (v - last) * way > 0: last = v
    return max(((sum(a <= x < a + FPS for x in turn) / 2, round(a / FPS, 1)) for a in turn), default=(0, 0))
def motion():
    g = np.frombuffer(run('-i', M, '-an', '-vf', 'scale=160:90:flags=area,format=gray', '-fps_mode', 'passthrough', '-f', 'rawvideo', '-').stdout, 'u1').reshape(-1, 14400); assert len(g) == N, len(g); d = np.array([np.abs(g[i + 1].astype('i2') - g[i]).mean() for i in range(N - 1)]); still = []; i = 15
    while i < N - 180:
        j = i
        while j < N - 170 and d[j] < .002: j += 1
        if j - i > 120: still.append((round(i / FPS, 1), round((j - i) / FPS, 1)))
        i = j + 1
    jump = [(round((i + 1) / FPS, 2), at((i + 1) / FPS).id, round(float(d[i]), 1)) for i in range(2, len(d) - 2) if d[i] > 5 and d[i] > 5 * np.median(d[max(i - 6, 0):i + 7])]; fl = flashes(g.mean(1)); assert not still and fl[0] <= 3, f'still: {still}; {fl[0]} flashes in the second after {fl[1]}'; return f'motion: no frozen stretch, at most {fl[0]:.1f} flashes in a second; cuts at {[(a, b) for a, b, _ in jump]}'
def holes():
    """No black spots: a broken number in the shader, spread by the lens, would be a dark disc that is there for one picture only."""
    w, h = 480, 270; pr = sp.Popen(['ffmpeg', '-v', 'error', '-threads', '3', '-i', M, '-an', '-vf', f'scale={w}:{h}:flags=area,format=gray', '-fps_mode', 'passthrough', '-f', 'rawvideo', '-'], stdout=sp.PIPE); bad, a, b = [], None, None
    for i in range(N):
        c = np.frombuffer(pr.stdout.read(w * h), 'u1').reshape(h, w).astype('i2')
        if a is not None and ((b < 9) & (a > b + 16) & (c > b + 16)).sum() >= 3: bad.append(round((i - 1) / FPS, 2))
        a, b = b, c
    assert not bad, bad[:20]; return 'holes: no picture has a black spot that its neighbours have not'
def sound():
    a, b = (Path(f'build/{x}.wav') for x in ('mix', 'voice')); assert a.stat().st_mtime > b.stat().st_mtime, 'the mix is older than the voice'
    pcm = lambda p: np.frombuffer(run('-i', p, '-vn', '-ac', '1', '-ar', '8000', '-f', 'f32le', '-').stdout, 'f4'); a, b = pcm(M), pcm('build/mix.wav'); c = [np.corrcoef(a[i:i + 40000], b[i:i + 40000])[0, 1] for i in range(0, min(len(a), len(b)) - 40000, 40000) if b[i:i + 40000].std() > 1e-4]; assert min(c) > .95, min(c); return f'sound: lines up with the mix (lowest correlation {min(c):.3f})'
def loudness():
    e = run('-i', M, '-vn', '-af', 'ebur128=peak=true', '-f', 'null', '-').stderr.decode(errors='replace'); e = e[e.rindex('Summary:'):]; q = {k: float(e.split(k + ':')[1].split()[0]) for k in ('I', 'LRA', 'Peak')}; assert -17.5 < q['I'] < -14.5 and q['Peak'] < -1, q; return f'loudness: {q}'
NUM = lambda x: re.sub(r"[^\w ]", '', x.lower().replace('-', ' ').replace('’', '').replace("'", '')).split()
def words():
    """What a speech recogniser understands in the finished mix, against the script."""
    from faster_whisper import WhisperModel
    a = np.frombuffer(run('-i', M, '-vn', '-ac', '1', '-ar', '16000', '-f', 'f32le', '-').stdout, 'f4').copy(); got = NUM(' '.join(x.text for x in WhisperModel('base.en', compute_type='int8', cpu_threads=4).transcribe(a, beam_size=1, language='en', condition_on_previous_text=False)[0])); want = NUM(' '.join(L[0].replace('|', ' ') for _, _, X, _ in SHOTS for L in X))
    q = difflib.SequenceMatcher(None, want, got, autojunk=False); r = sum(b.size for b in q.get_matching_blocks()) / len(want); Path('build/check/words.txt').write_text('\n'.join(f'{want[a:b]} -> {got[c:d]}' for op, a, b, c, d in q.get_opcodes() if op != 'equal'), 'utf8'); lost = [' '.join(want[a:b]) for op, a, b, c, e in q.get_opcodes() if op == 'delete' and b - a > 5]; assert r > .84 and not lost, (r, lost); return f'words: {r:.1%} recognised in the finished mix (differences in build/check/words.txt)'
def fidelity():
    import cv2
    from film import frame
    g = lambda x: cv2.GaussianBlur(x, (11, 11), 1.5); out = []; fs = [int(x) for x in np.linspace(50, N - 60, 16)]
    for f in fs:
        a = np.frombuffer(run('-ss', f'{max(f / FPS - .004, 0):.4f}', '-i', M, '-an', '-frames:v', '1', '-vf', 'scale=1920:1080:in_color_matrix=bt709:in_range=tv,format=gray', '-f', 'rawvideo', '-').stdout, 'u1').reshape(1080, 1920).astype('f4'); b = frame((f + .001) / FPS).astype('f4') @ np.array([.2126, .7152, .0722], 'f4'); a, b = g(a), g(b); ma, mb = g(a), g(b); va, vb, vc = g(a * a) - ma * ma, g(b * b) - mb * mb, g(a * b) - ma * mb; out.append(float((((2 * ma * mb + 6.5) * (2 * vc + 58.5)) / ((ma * ma + mb * mb + 6.5) * (va + vb + 58.5))).mean()))
    assert np.mean(out) > .965 and min(out) > .93, (np.mean(out), min(out), fs[int(np.argmin(out))] / FPS); return f'fidelity: against frames drawn again SSIM {np.mean(out):.4f}, lowest {min(out):.4f} at {fs[int(np.argmin(out))] / FPS:.1f} s'
def takes():
    """Every line has really been spoken: a missing one would be laid out as silence."""
    import voice
    gone = [t for t, k in voice.lines() if not voice.file(t, k).exists()]; assert not gone, gone; return f'takes: {len(voice.lines())} lines, all recorded'
def facts():
    """The camera is right: the colours are measured and turned back into degrees. The chilli is at 21 in every shot, and at the end nothing on the table is warm."""
    import scenes as S; by = TL['by']; got = []
    def look(i, t):
        q = S.SCENES[i](by[i], t); k = dict(q.k); return q, shoot(q.cam, q.things, seed=1., **k)
    def at_(q, im, p): x, y = q.cam.see(p); x, y = int(x), int(y); assert 8 < x < W - 8 and 8 < y < H - 8, (x, y); return reading(im[y - 5:y + 6, x - 5:x + 6].reshape(-1, 3).mean(0))
    n = 0
    for i, t in (('cold', 1.), ('cold', by['cold'].c(2)), ('help', 1.), ('taste', 1.), ('taste', by['taste'].c(1) + .2), ('taste', by['taste'].c(3) + .4), ('end', by['end'].c(1, 1) + .8), ('end', by['end'].dur - 1.)):
        q, im = look(i, t); d = next(x for x in q.things if x['name'].startswith(('chilli', 'half'))); v = arr(d['name'])[0]; o = d['I'][0]; mid = np.array([v[:, 0].mean(), np.interp(v[:, 0].mean(), v[:, 0][np.argsort(v[:, 0])], v[:, 1][np.argsort(v[:, 0])]), 0]); mid[1] = v[np.abs(v[:, 0] - mid[0]) < .3, 1].mean(); T_ = at_(q, im, o[:3] + qrot(o[4:8], mid) + (0, 0, .3)); assert abs(T_ - COLD) < .45, (i, round(t, 1), T_); n += 1
    got.append(f'the chilli measures 21 degrees in {n} pictures'); q, im = look('cold', 1.); a = at_(q, im, (-16.5, 1.0, 4.2)); q2, im2 = look('end', by['end'].c(1) + .5); hot = np.percentile(im2.reshape(-1, 3).astype(int).sum(1), 100); w = max(reading(c) for c in im2[::40, ::40].reshape(-1, 3)); assert a > 48 and w < 25, (a, w); got.append(f'the cup is at {a:.0f} at first, and nothing is above {w:.1f} at the end')
    for i, t, want in (('mint', by['mint'].w(1, 'thirtyfour') + .1, 34.), ):
        q, im = look(i, t); T_ = at_(q, im, (-.5, -20., -4.2)); assert abs(T_ - want) < 1.2, (i, T_); got.append(f'the breath measures {T_:.0f}')
    P = S.plan('face'); a = S.head_T(0, 0); b = S.head_T(1, 1); v = arr('head')[0]; m = (np.abs(v[:, 0]) < .8) & (v[:, 1] < -11.6); f = (v[:, 2] > 8.2) & (v[:, 2] < 9.4) & (np.abs(v[:, 0]) < 4) & (v[:, 1] < -6); assert b[m].mean() - a[m].mean() > 4 and a[f].mean() - b[f].mean() > 1.5; back = [abs(reading([c * 255 for c in LUT[int(T_ / 82 * 2047)]]) - T_) for T_ in np.arange(8, 60, .7)]; assert max(back) < .1; got.append('the nose gets warmer, the forehead cooler'); return 'facts: ' + '; '.join(got)
F = dict(covers=covers, captions=captions, streams=streams, motion=motion, holes=holes, sound=sound, loudness=loudness, words=words, fidelity=fidelity, takes=takes, facts=facts)
def one(n):
    try: return True, f'ok   {F[n]()}'
    except Exception as e: return False, f'FAIL {n} {repr(e)[:900]}'
if __name__ == '__main__':
    ok = True; Path('build/check').mkdir(exist_ok=True, parents=True); sys.stdout.reconfigure(encoding='utf8')
    with ProcessPoolExecutor(4) as ex:
        for good, tx in ex.map(one, sys.argv[1:] or F): ok &= good; print(tx, flush=True)
    raise SystemExit(0 if ok else 1)
