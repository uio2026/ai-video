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
    for k, f in (('en', 'Figtree'), ('zh', 'NotoSansSC')): cm = TTFont(f'build/fonts/{f}.ttf').getBestCmap(); other = TTFont('build/fonts/NotoSansSC.ttf').getBestCmap(); bad = {ch for q in CAPS for ch in q[k] if ord(ch) not in cm and ord(ch) not in other}; assert not bad, bad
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
def spot(a, b, c, reach=6):
    """Dark places in picture b that neither neighbour has, not even a few pixels away: what only moves isn't a hole."""
    import cv2
    near = lambda x: cv2.erode(x.astype('f4'), np.ones((2 * reach + 1,) * 2, 'u1')); m = (b < 9) & (a > b + 16) & (c > b + 16); 
    if m.sum() < 4: return 0
    return int(cv2.erode((m & (near(a) > b + 12) & (near(c) > b + 12)).astype('u1'), np.ones((2, 2), 'u1'), borderType=cv2.BORDER_CONSTANT, borderValue=0).sum())                    # solid, not a hair-thin line of an engraving or the edge of the screen
def holes():
    """No black spots: a broken number in the shader would be a dark disc that is there for one picture only. """
    from scenes import all_beats
    B_ = all_beats(); clips_ = [(x['at'] - .2, y['at'] + 1.3) for x, y in zip(B_, B_[1:]) if 'film' in x]            # in real footage wings and legs are dark spots that come and go
    w, h = 480, 270; g = np.full((h, w), 120, 'i2'); big, tiny = g.copy(), g.copy(); big[100:108, 200:208] = 2; tiny[50:53, 60:63] = 2; assert spot(g, big, g) and spot(g, tiny, g), 'the test itself is blind'            # it has to find two artificial ones
    pr = sp.Popen(['ffmpeg', '-v', 'error', '-threads', '4', '-i', M, '-an', '-vf', f'scale={w}:{h}:flags=area,format=gray', '-fps_mode', 'passthrough', '-f', 'rawvideo', '-'], stdout=sp.PIPE); bad, a, b = [], None, None
    for i in range(N):
        c = np.frombuffer(pr.stdout.read(w * h), 'u1').reshape(h, w).astype('i2')
        if a is not None and not any(p <= (i - 1) / FPS <= q for p, q in clips_) and spot(a, b, c): bad.append(round((i - 1) / FPS, 2))
        a, b = b, c
    assert not bad, bad[:20]; return f'holes: no picture has a black spot that its neighbours have not (not judged: the {len(clips_)} stretches of footage)'
def sound():
    a, b = (Path(f'build/{x}.wav') for x in ('mix', 'voice')); assert a.stat().st_mtime > b.stat().st_mtime, 'the mix is older than the voice'
    pcm = lambda p: np.frombuffer(run('-i', p, '-vn', '-ac', '1', '-ar', '8000', '-f', 'f32le', '-').stdout, 'f4'); a, b = pcm(M), pcm('build/mix.wav'); c = [np.corrcoef(a[i:i + 40000], b[i:i + 40000])[0, 1] for i in range(0, min(len(a), len(b)) - 40000, 40000) if b[i:i + 40000].std() > 1e-4]; assert min(c) > .95, min(c); return f'sound: lines up with the mix (lowest correlation {min(c):.3f})'
def loudness():
    e = run('-i', M, '-vn', '-af', 'ebur128=peak=true', '-f', 'null', '-').stderr.decode(errors='replace'); e = e[e.rindex('Summary:'):]; q = {k: float(e.split(k + ':')[1].split()[0]) for k in ('I', 'LRA', 'Peak')}; assert -17.5 < q['I'] < -14.5 and q['Peak'] < -1, q; return f'loudness: {q}'
NUM = lambda x: re.sub(r'[^\w ]', '', x.lower().replace('-', ' ')).split()
def words(half=0):
    """What a speech recogniser understands in the finished mix, line by line, against the script."""
    import voice
    a = np.frombuffer(run('-i', M, '-vn', '-ac', '1', '-ar', '16000', '-f', 'f32le', '-').stdout, 'f4').copy(); told = [L[0] for _, _, X, _ in SHOTS for L in X]; X = [l for s in TL['shots'] for l in s['lines']]; assert len(told) == len(X); told, X = told[half::2], X[half::2]
    def one_(tx, l, size): want = NUM(voice.spoken(tx)); got = NUM(' '.join(w.word for w in voice.hear(a[int(max(l['start'] - .3, 0) * 16000):int((l['end'] + .3) * 16000)], 16000, size))); return difflib.SequenceMatcher(None, ''.join(want), ''.join(got), autojunk=False).ratio(), len(''.join(want)), ' '.join(want), ' '.join(got)
    R = [one_(tx, l, 'small') for tx, l in zip(told, X)]; again = [i for i, r in enumerate(R) if r[0] < .86]
    for i in again: R[i] = one_(told[i], X[i], 'large-v3-turbo')            # short lines and dates are judged by the stronger recogniser
    Path(f'build/check/words{half}.txt').write_text('\n'.join(f'{r:.2f}  {w}\n      {g}' for r, _, w, g in sorted(R)), 'utf8'); m = sum(r * n for r, n, *_ in R) / sum(n for _, n, *_ in R); low = [(round(r, 2), w[:50], g[:50]) for r, _, w, g in R if r < .70]; assert m > .90 and not low, (m, low); return f'words, half {half + 1}: {m:.1%} of the letters recognised in the finished mix, no line below 70%, {len(again)} of them heard by the stronger recogniser (build/check/words{half}.txt)'
def words2(): return words(1)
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
    gone = [l[0] for l in voice.lines() if not voice.file(*l).exists()]; assert not gone, gone; return f'takes: {len(voice.lines())} lines, all recorded'
def facts():
    """What the plan promised. The numbers agree in both languages, every picture and clip has its note, its licence and its line in the credits, nothing stays longer than eight seconds unless it moves by itself, and everything on the list is both said and shown."""
    import scenes
    from assets import PICTURES, FILMS
    got = []; n = 0; d = lambda x: sorted(k for k in re.findall(r'\d+', re.sub(r'\{([^|}]*)\|[^}]*\}', r'\1', x)) if len(k) > 2)
    for _, _, X, _ in SHOTS:
        for en, zh, *_ in X: a, b = d(en), d(zh); assert all(k in b for k in a), (en, zh); n += len(a)
    got.append(f'{n} years agree'); B = scenes.all_beats(); K = {b['k'] for b in B if b['k']}; FK = {b['film'][0] for b in B if 'film' in b}; text = Path('CREDITS.md').read_text('utf8'); every = {**PICTURES, **FILMS}; gone = [k for k in K | FK if every[k]['file'].replace('[', '(').replace(']', ')') not in text or (k not in scenes.N and k not in QUIZ)]; assert not gone, gone
    free = {every[k]['license'] for k in K | FK}; assert all(re.match(r'Public domain|CC0|CC BY|No restrictions', x) for x in free), free; got.append(f'{len(K)} photographs and plates and {len(FK)} clips, each with a free licence and a line in the credits')
    what = lambda b: b['k'] or (b['film'][0] if 'film' in b else 'plan'); E_ = [y['at'] for y in B[1:]] + [TL['duration']]; still = [(round(e - b['at'], 1), b['sid'], what(b)) for b, e in zip(B, E_) if b['k'] and e - b['at'] > 8]; assert not still, still; short = [(round(e - b['at'], 2), b['sid'], what(b)) for b, e in zip(B, E_) if e - b['at'] < 1.1]; assert not short, short
    change = [B[0]['at']] + [y['at'] for x, y in zip(B, B[1:]) if what(x) != what(y)]; moving = sum(e - b['at'] for b, e in zip(B, E_) if 'film' in b); got.append(f'{len(B)} views, a new picture every {TL["duration"] / len(change):.1f} s on average, no photograph longer than {max(e - b["at"] for b, e in zip(B, E_) if b["k"]):.1f} s, {moving:.0f} s of footage')
    said = ' '.join(re.sub(r'\{([^|}]*)\|[^}]*\}', r'\1', L[0]) for _, _, X, _ in SHOTS for L in X).lower(); shown = K | FK | {'plan'}; miss = [q for q, words_, keys in PROMISED if not all(w_ in said for w_ in words_) or not set(keys) & shown]; assert not miss, miss; got.append(f'all {len(PROMISED)} points of the plan are said and shown'); return 'facts: ' + '; '.join(got)
QUIZ = ('foxglove', 'datura2', 'hazel', 'centropogon', 'sunhead', 'plumeria')
PROMISED = (('the crowd in a daisy', ('hundred flowers',), ('daisy',)), ('sepals', ('sepals',), ('poppybud',)), ('length of night', ('measure the night',), ('chrys',)), ('cold', ('count the cold',), ('greenwheat',)), ('the signal from the leaf', ('florigen',), ('chrysleaf',)), ('bees and ultraviolet', ('ultraviolet',), ('mimulus',)), ('birds and red', ('hummingbird',), ('hummer3', 'carib')), ('moths and night', ('hawk moth',), ('hawk', 'hawk2')), ('bats', ('a bat',), ('evenia',)), ('flies and meat', ('dead-horse arum',), ('arumflies',)), ('cheats', ('male bee',), ('beeorchid',)), ('Darwin and the moth', ('madagascar',), ('moth',)), ('grass and wind', ('wind can\'t see',), ('grassflower',)), ('pollen in portraits', ('electron microscope',), ('sem1',)), ('tricks', ('lever',), ('sage2',)), ('avoiding oneself', ('primroses',), ('pin',)), ('the pollen tube', ('grows a tube',), ('tubes',)), ('seed and grain', ('packed lunch',), ('wheatears',)), ('the apple', ('apple',), ('applecut',)), ('the mystery', ('abominable mystery',), ('darwin',)), ('the oldest fossils', ('hundred and thirty million',), ('montsechia', 'archae')), ('the first flower', ('hundreds of living kinds',), ('first',)), ('families in threes', ('lilies',), ('lily',)), ('families in fives', ('rose family', 'peas'), ('dogrose', 'pea')), ('the daisies', ('thirty thousand kinds',), ('zinnia',)), ('eaten: broccoli, saffron, grain', ('broccoli', 'saffron', 'maize'), ('florets', 'saffron')), ('vanilla', ('edmond albius',), ('albius',)), ('changed: double roses', ('used to be stamens',), ('centifolia',)), ('said', ('carnations',), ('carnation', 'mural')), ('the bouquet to read', ('five flowers',), ('foxglove',)))
def legible(part=0):
    """The subtitles stand out from what is behind them: for each one the contrast of its letters with the picture under them, in the middle of its time, without the help of their shadow."""
    from scenes import picture_at
    lum = lambda x: ((x / 255) ** 2.2) @ np.array([.2126, .7152, .0722]); bad, low = [], 99.
    for q in CAPS[part::4]:
        t = (q['start'] + q['end']) / 2
        a, b = picture_at(t, False).astype('f4'), picture_at(t).astype('f4'); w = min(width(q['en'], 40, 600), 1700); x0, x1 = int(W / 2 - w / 2), int(W / 2 + w / 2); box = lum(a[930:970, x0:x1]); d = np.abs(b - a)[930:970, x0:x1].mean(2); ink = lum(b[930:970, x0:x1])[d >= np.percentile(d, 97)].mean(); c = np.array([(max(ink, v) + .05) / (min(ink, v) + .05) for v in np.percentile(box, (20, 50, 80))]); k = float(np.sort(c)[1]); assert k == k, q['en']; low = min(low, k)
        if k < 2.6: bad.append((round(t, 1), round(k, 1), q['en'][:40]))
    return bad, low
def contrast():
    with ProcessPoolExecutor(3) as ex: R_ = list(ex.map(legible, range(4)))
    bad = sorted(b for r in R_ for b in r[0]); assert not bad, bad; return f'contrast: every subtitle stands out from its picture, the weakest by {min(r[1] for r in R_):.1f} to 1'
F = dict(covers=covers, captions=captions, streams=streams, motion=motion, holes=holes, sound=sound, loudness=loudness, words=words, words2=words2, fidelity=fidelity, takes=takes, facts=facts, contrast=contrast)
def one(n):
    try: return True, f'ok   {F[n]()}'
    except Exception as e: return False, f'FAIL {n} {repr(e)[:900]}'
if __name__ == '__main__':
    ok = True; Path('build/check').mkdir(exist_ok=True, parents=True); sys.stdout.reconfigure(encoding='utf8')
    L = [n for n in sys.argv[1:] or F if n != 'contrast']
    with ProcessPoolExecutor(4) as ex:
        for good, tx in ex.map(one, L): ok &= good; print(tx, flush=True)
    if 'contrast' in (sys.argv[1:] or F): good, tx = one('contrast'); ok &= good; print(tx, flush=True)            # it has workers of its own
    raise SystemExit(0 if ok else 1)
