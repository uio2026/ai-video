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
    for k, f in (('en', 'Figtree'), ('zh', 'NotoSansSC')): cm = TTFont(f'build/fonts/{f}.ttf').getBestCmap(); bad = {ch for q in CAPS for ch in q[k] if ord(ch) not in cm}; assert not bad, bad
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
    while i < N - 180:                                                # at the very end the lamp is out, and nothing is meant to move
        j = i
        while j < N - 170 and d[j] < .004: j += 1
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
    """The slime is measured: that it is one simulation without a break, what is left in the maze, what becomes of the two ways, the network on the map, and the cut."""
    import itertools, networkx as nx
    from look import grown, food, TOWNS
    from slime import moments
    g = grown(); P, E, Le, t = g['P'], g['E'], g['L'], g['t']; f = food(); by = TL['by']; c = lambda i, k, j=0: by[i].start + by[i].c(k, j); D = lambda x: (g['D'][int(np.searchsorted(t, x))] / 65535.) ** 4 * 1.4; X = (P[E[:, 0], 0] + P[E[:, 1], 0]) / 2; Y = (P[E[:, 0], 1] + P[E[:, 1], 1]) / 2; assert len(TOWNS) == 36
    # one simulation: from the first picture to the last, without a gap, and nothing but the cut makes a tube vanish at once
    assert t[0] == 0 and t[-1] > TL['duration'] - .5 and np.diff(t).max() < .26; W = (g['D'] / 65535.) ** 4 * 1.4; lost = np.array([(np.maximum(W[i] - W[i + 1] - .35, 0) > 0).sum() for i in range(len(t) - 1)]); when = t[:-1][lost > 0]; assert len(when) and all(abs(w - f['cut']) < .5 for w in when), when
    def graph(x, m, low): d = D(x); m = m & (d > low); G = nx.Graph(); G.add_nodes_from(range(40)); [G.add_edge(int(a), int(b), w=float(l)) for a, b, l in zip(E[m, 0], E[m, 1], Le[m])]; return G
    whole = nx.Graph(); [whole.add_edge(int(a), int(b), w=float(l)) for (a, b), l in zip(E, Le)]; mz = (X > 13.4) & (X < 23.6)
    # the maze: filled, then one way, and the shortest one
    inside = (P[:, 0] > 14) & (P[:, 0] < 23); full = float((g['born'][inside] <= f['both']).mean()); assert full > .97, full
    x = c('maze', 4, 1); G = graph(x, mz, .06); H = G.subgraph(nx.node_connected_component(G, 1)).copy()
    while True:
        k = [n for n in H if H.degree(n) <= 1 and n not in (1, 2)]
        if not k: break
        H.remove_nodes_from(k)
    way = nx.shortest_path_length(H, 1, 2, 'w'); best = nx.shortest_path_length(whole, 1, 2, 'w'); extra = sum(w for *_, w in H.edges(data='w')) / way; assert way / best < 1.05 and extra < 1.15, (way / best, extra)
    # the fork: two ways at first, one at the end
    fk = (X > 25) & (X < 27); up, dn = (float(max(D(c('how', 2, 1))[fk & (Y > 0)].max(), 0)), float(D(c('how', 2, 1))[fk & (Y < 0)].max())), (float(D(by['how'].end)[fk & (Y > 0)].max()), float(D(by['how'].end)[fk & (Y < 0)].max())); assert up[1] > .05 and dn[1] < .02 * dn[0], (up, dn)
    # the network, by the three measures of the paper of 2010, against the shortest net between the same towns
    T_ = list(range(4, 40)); mp = (P[E[:, 0], 0] > 31.2) & (P[E[:, 1], 0] > 31.2); K_ = nx.Graph(); [K_.add_edge(a, b, w=float(np.hypot(*(P[a] - P[b])))) for a, b in itertools.combinations(T_, 2)]; K_ = nx.minimum_spanning_tree(K_, weight='w'); size = lambda G: sum(w for *_, w in G.edges(data='w')); mean = lambda G: np.mean([v for a in T_ for b, v in nx.single_source_dijkstra_path_length(G, a, weight='w').items() if b in T_ and b != a])
    def net(x):
        G = graph(x, mp, .02); G = G.subgraph([n for n in G if n > 3]).copy()
        while True:
            k = [n for n in G if G.degree(n) <= 1 and n not in T_]
            if not k: break
            G.remove_nodes_from(k)
        assert all(nx.has_path(G, 4, n) for n in T_), x; return size(G) / size(K_), mean(G) / mean(K_), sum(G[a][b]['w'] for a, b in nx.bridges(G)) / size(G)
    n1 = net(by['rail'].end); assert 1.3 < n1[0] < 2.6 and .75 < n1[1] < .95 and n1[2] < .35, n1
    # the cut goes through a strong tube, and the ends find each other again before the narrator says so
    q = g['cut'][:2]; near = np.hypot(X - q[0], Y - q[1]); a = float(D(f['cut'] - .4)[near < .25].max()); b = float(D(f['cut'] + .5)[near < .25].max()); ring = (near > .35) & (near < .8); ends = np.nonzero(ring & (D(f['cut'] + .5) > .2))[0]; x = c('cut', 4); G = graph(x, mp & (near < 3.), .05); S_ = {nx.node_connected_component(G, int(E[k, 0])).__len__() for k in ends if G.has_node(int(E[k, 0]))}; assert a > .3 and b < 1e-3 and len(S_) == 1, (a, b, S_)
    return f'facts: one simulation of {t[-1]:.0f} s without a break; the maze {full:.0%} filled, then one way, {way / best:.3f} of the shortest; at the fork the longer way falls from {up[1] / up[0]:.0%} to {dn[1] / dn[0]:.1%} of the other; the network at the end of the comparison: length {n1[0]:.2f}, directness {n1[1]:.2f}, {n1[2]:.0%} cut off by one break (paper, slime: 1.75, 0.85, 14 %); the cut tube is joined again'
F = dict(covers=covers, captions=captions, streams=streams, motion=motion, holes=holes, sound=sound, loudness=loudness, words=words, fidelity=fidelity, takes=takes, facts=facts)
def one(n):
    try: return True, f'ok   {F[n]()}'
    except Exception as e: return False, f'FAIL {n} {repr(e)[:900]}'
if __name__ == '__main__':
    ok = True; Path('build/check').mkdir(exist_ok=True, parents=True); sys.stdout.reconfigure(encoding='utf8')
    with ProcessPoolExecutor(4) as ex:
        for good, tx in ex.map(one, sys.argv[1:] or F): ok &= good; print(tx, flush=True)
    raise SystemExit(0 if ok else 1)
