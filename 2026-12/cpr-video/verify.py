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
    for k, f in (('en', 'Bricolage'), ('zh', 'NotoSansSC')): cm = TTFont(f'build/fonts/{f}.ttf').getBestCmap(); bad = {ch for q in CAPS for ch in q[k] if ord(ch) not in cm}; assert not bad, bad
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
    """The beat is right in the finished sound, the room is silent when nobody presses, and the ribbon does what the film says."""
    from beats import BEAT, cues, windows, presses, depth, strength
    from cloth import SCALE
    c = cues(); got = []; sr = 8000; x = np.frombuffer(run('-i', M, '-vn', '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-').stdout, 'f4'); z = np.load('build/cloth.npz'); hi = lambda t: float(z['p'][int(t * FPS)][..., 2].mean() / SCALE); far = lambda t: float((z['p'][int(t * FPS)][120:, :, 2].mean()) / SCALE)
    low = np.fft.irfft(np.where(np.fft.rfftfreq(len(x), 1 / sr) < 110, np.fft.rfft(x), 0), len(x)); e = np.sqrt((low[:len(x) // 80 * 80].reshape(-1, 80) ** 2).mean(1)); on = np.maximum(np.diff(e, prepend=0), 0); n = 0; rates = []
    for a, b in windows():
        q = a + .2
        while q + 8 < b:
            w = on[int(q * 100):int((q + 8) * 100)]; w = w - w.mean(); ac = np.correlate(w, w, 'full')[len(w) - 1:]; lag = np.arange(45, 66); k = lag[np.argmax(ac[lag])]; rates.append(6000 / k); q += 4
    assert len(rates) > 20 and min(rates) >= 100 and max(rates) <= 120, (min(rates), max(rates)); got.append(f'the beat measures {min(rates):.0f} to {max(rates):.0f} a minute in {len(rates)} stretches of the finished sound'); g = np.diff(presses()); inside = [d for d, t in zip(g, presses()) if any(a <= t and t + d < b for a, b in windows())]; assert abs(60 / np.mean(inside) - 110) < .1 and max(inside) < BEAT * 1.01
    lv = lambda a, b: 20 * np.log10(np.sqrt((x[int(a * sr):int(b * sr)] ** 2).mean()) + 1e-9); q1 = lv(c['halt'] + 2.5, at(c['halt']).start + at(c['halt']).c(1) - .1); q2 = lv(c['enough'] + 2.8, TL['by']['end'].start); loud = lv(c['enough'] - 9, c['enough'] - 1); assert q1 < loud - 22 and q2 < loud - 22, (q1, q2, loud); got.append(f'the two silences lie {loud - q1:.0f} and {loud - q2:.0f} dB under the music')
    for h in (c['halt'], c['analyse']): assert far(h - .3) > 30 and far(h + 2.2) < 4, (h, far(h - .3), far(h + 2.2))
    up_ = next(t for t in np.arange(c['again'], c['again'] + 30, .1) if far(t) > .6 * far(c['halt'] - .3)); k = sum(c['again'] <= p < up_ for p in presses()); assert k >= 9, k; got.append(f'the ribbon is down 2 seconds after the presses stop and needs {k} presses to come back')
    s = TL['by']['tired']; assert hi(s.start + s.c(2)) < .72 * hi(TL['by']['fears'].start + 15) and far(c['enough'] + 5) > 30; gap = s.start * 0 + (at(c['halt']).start + at(c['halt']).c(1)) - c['halt']; assert 3.2 < gap < 4.8, gap; got.append(f'the pause lasted {gap:.1f} seconds when the narrator says four')
    d = max(depth(p) for p in presses() if strength(p) > .9); assert 5 <= d <= 6, d; got.append(f'the hands go down {d:.1f} cm'); return 'facts: ' + '; '.join(got)
F = dict(covers=covers, captions=captions, streams=streams, motion=motion, holes=holes, sound=sound, loudness=loudness, words=words, fidelity=fidelity, takes=takes, facts=facts)
def one(n):
    try: return True, f'ok   {F[n]()}'
    except Exception as e: return False, f'FAIL {n} {repr(e)[:900]}'
if __name__ == '__main__':
    ok = True; Path('build/check').mkdir(exist_ok=True, parents=True); sys.stdout.reconfigure(encoding='utf8')
    with ProcessPoolExecutor(4) as ex:
        for good, tx in ex.map(one, sys.argv[1:] or F): ok &= good; print(tx, flush=True)
    raise SystemExit(0 if ok else 1)
