"""The two voices, invented from written descriptions by Qwen3-TTS. One good take of each then speaks all of its lines.

python voice.py        three takes of the voice, the best one chosen, then every line that is missing, with the time of each word
python voice.py lay    only lays the film out again (after changing a pause)
The models are looked for in build/models or in the folder that QWEN_MODELS names. They run on the processor, in the Python that
QWEN_PYTHON names, or in the environment that the film You Have Arrived set up.
"""
import difflib, hashlib, json, os, pathlib, re, subprocess, sys
import numpy as np, soundfile as sf
from script import SHOTS, SAY, VOICE, CAST, EXTRA, ECHO
HERE = pathlib.Path(__file__).resolve().parent; V = HERE / 'build/voice'; C = HERE / 'build/clips'; SR = 48000; ARRIVED = HERE.parent / 'you-have-arrived-video/build'

def models():
    for p in (os.environ.get('QWEN_MODELS'), HERE / 'build/models', ARRIVED / 'models'):
        if p and (pathlib.Path(p) / 'Qwen3-TTS-12Hz-1.7B-Base').exists(): return pathlib.Path(p)
    raise SystemExit('The Qwen3-TTS models are missing; see README.md')
def spoken(en):
    """The words as the voice has to read them."""
    en = re.sub('[“”]', '', en.replace(' | ', ' '))
    return re.sub('|'.join(r'(?<!\w)' + re.escape(k) + r'(?!\w)' for k in sorted(SAY, key=len, reverse=True)), lambda m: SAY[m[0]], en)
WHO = {L[0]: L[3]['who'] for _, _, X, _ in SHOTS for L in X if 'who' in L[3]}                 # the lines of the second voice
def voice_of(text): return CAST[WHO[text]] if text in WHO else VOICE
def file(text, take=0): return V / (f'{WHO.get(text, "n")}-' + hashlib.sha1(f'{voice_of(text)}{spoken(text)}{take}'.encode()).hexdigest()[:12] + '.wav')
def ref(who): return V / ('ref.wav' if who == 'n' else f'ref-{who}.wav')
ALL = {'n': VOICE, **CAST}
def lines(): return [(L[0], L[3].get('take', 0)) for _, _, X, _ in SHOTS for L in X if 'clip' not in L[3] and L[0] not in ECHO] + [(t, 0) for t in EXTRA.values()]

# ---------------------------------------------------------------- in the Python that has the speech models
_m = {}
def model(kind):
    import gc, torch
    from qwen_tts import Qwen3TTSModel
    if kind not in _m:
        _m.clear(); gc.collect(); torch.set_num_threads(int(os.environ.get('THREADS', 6)))
        _m[kind] = Qwen3TTSModel.from_pretrained(str(models() / f'Qwen3-TTS-12Hz-1.7B-{kind}'), device_map='cpu', dtype=torch.float32)
    return _m[kind]
def cast():
    import torch
    for k, (desc, text, _) in ALL.items():
        if ref(k).exists() or (V / f'take-{k}-0.wav').exists(): continue
        torch.manual_seed(11); w, sr = model('VoiceDesign').generate_voice_design(text=[text] * 3, language=['English'] * 3, instruct=[desc] * 3, max_new_tokens=int(60 + len(text) * 2.2))
        for i, x in enumerate(w): sf.write(V / f'take-{k}-{i}.wav', np.asarray(x, 'f4'), sr)
CARRIER = 'And that is all there is to say about it for the moment.'      # two or three words alone may come out silent: a line with take=1 is spoken with this after it
def first(x, sr):
    """What was said before the first real pause."""
    e = np.convolve(np.abs(x), np.ones(sr // 50) / (sr // 50), 'same') > .010; a = int(np.argmax(e)); n = int(.16 * sr); i = a + int(.18 * sr)
    while i < len(x) - n and e[i:i + n].any(): i += sr // 200
    if i > 1.4 * sr:                                                               # it ran on without a pause: cut at the quietest moment of the first second
        w = sr // 16; g = np.convolve(np.abs(x[:int(1.05 * sr)]), np.ones(w) / w, 'same'); i = int(.38 * sr) + int(np.argmin(g[int(.38 * sr):int(.98 * sr)])); y = x[:i].copy(); k = int(.03 * sr); y[-k:] *= np.linspace(1, 0, k); return y
    return x[:i + n // 2]
def speak():
    import torch
    for k, (_, said, _) in ALL.items():
        todo = sorted({file(*l): spoken(l[0]) + (f' {CARRIER}' if l[1] else '') for l in lines() if WHO.get(l[0], 'n') == k and not file(*l).exists()}.items(), key=lambda t: len(t[1]))
        if not todo: continue
        m = model('Base'); p = m.create_voice_clone_prompt(ref_audio=str(ref(k)), ref_text=said)[0]
        for i in range(0, len(todo), 4):
            c = todo[i:i + 4]; torch.manual_seed(100 + i)
            w, sr = m.generate_voice_clone(text=[t for _, t in c], language=['English'] * len(c), voice_clone_prompt=[p] * len(c), max_new_tokens=int(50 + max(len(t) for _, t in c) * 2.4))
            for (f, t), x in zip(c, w): sf.write(f, first(np.asarray(x, 'f4'), sr) if t.endswith(CARRIER) else np.asarray(x, 'f4'), sr)
            print(k, i + len(c), 'of', len(todo), flush=True)
def there(step):
    py = os.environ.get('QWEN_PYTHON') or next((str(p) for p in (HERE / 'build/venv/Scripts/python.exe', HERE / 'build/venv/bin/python', ARRIVED / 'venv/Scripts/python.exe') if p.exists()), sys.executable)
    subprocess.run([py, str(HERE / 'voice.py'), step], check=True, cwd=HERE)

# ---------------------------------------------------------------- listening to the takes
def pitch(x, sr):
    n, h, o = int(.04 * sr), int(.02 * sr), []; e = np.sqrt((x ** 2).mean()) * .5
    for i in range(0, len(x) - 2 * n, h):
        s = x[i:i + 2 * n]
        if np.sqrt((s ** 2).mean()) < e: continue
        c = np.fft.irfft(np.abs(np.fft.rfft(s - s.mean(), 4 * n)) ** 2)[:n]; a, b = int(sr / 450), int(sr / 55); q = a + int(np.argmax(c[a:b]))
        if c[q] > .45 * c[0]: o.append(sr / q)
    return float(np.median(o)) if len(o) > 3 else 0.
_w = None
def hear(x, sr):
    """The words Whisper hears, with their times."""
    global _w
    from math import gcd
    from scipy.signal import resample_poly
    if _w is None:
        from faster_whisper import WhisperModel
        _w = WhisperModel('small.en', compute_type='int8', cpu_threads=4)
    g = gcd(16000, sr); y = resample_poly(x, 16000 // g, sr // g).astype('f4')
    return [w for s in _w.transcribe(y, language='en', word_timestamps=True, beam_size=2, condition_on_previous_text=False)[0] for w in s.words]
norm = lambda s: re.sub(r'[^\w]', '', s.lower())
def choose():
    for k, (desc, text, want) in ALL.items():
        if ref(k).exists(): continue
        best = (-9, None)
        for f in sorted(V.glob(f'take-{k}-?.wav')):
            x, sr = sf.read(f); h = [norm(q) for w in hear(x, sr) for q in w.word.split()]; ok = difflib.SequenceMatcher(None, [norm(w) for w in text.split()], h).ratio(); p = pitch(x, sr)
            print(f.stem, f'heard {ok:.0%}, pitch {p:.0f} Hz, {len(x) / sr:.1f} s', flush=True); best = max(best, (ok - abs(np.log2(max(p, 40) / want)) * .35, str(f)))
        x, sr = sf.read(best[1]); sf.write(ref(k), x, sr); print('chosen:', pathlib.Path(best[1]).stem)
def times(text, take=0):
    """A take without the silence round it, and when each word of the text is said."""
    f = file(ECHO[text][0]) if text in ECHO else file(text, take); j = f.with_name(f'echo-{f.stem}.json') if text in ECHO else f.with_suffix('.json'); x, sr = sf.read(f); x = x[int(ECHO[text][1] * sr):] if text in ECHO else x; loud = np.convolve(np.abs(x), np.ones(240) / 240, 'same') > .012
    a = max(int(np.argmax(loud)) - int(.03 * sr), 0); b = len(x) - max(int(np.argmax(loud[::-1])) - int(.10 * sr), 0); x = x[a:b]
    if not j.exists():
        W = [w for p in text.split(' | ') for w in p.split()]; flat = [(i, norm(q)) for i, w in enumerate(W) for q in spoken(w).replace('-', ' ').split() if norm(q)]; H = []
        def add(words, t0):
            for w in words:
                Q = [norm(q) for q in w.word.replace('-', ' ').split() if norm(q)]
                H.extend((q, t0 + w.start + (w.end - w.start) * i / len(Q), t0 + w.start + (w.end - w.start) * (i + 1) / len(Q)) for i, q in enumerate(Q))
        add(hear(x, sr), 0.)
        while H and H[-1][2] < len(x) / sr - 1.2:      # after a long pause Whisper may stop listening: play it the rest
            n0, t0 = len(H), H[-1][2] + .1; add(hear(x[int(t0 * sr):], sr), t0)
            if len(H) == n0: break
        m = difflib.SequenceMatcher(None, [q for _, q in flat], [h[0] for h in H], autojunk=False); t = [[None, None] for _ in W]
        for op, i0, i1, j0, j1 in m.get_opcodes():
            if op in ('equal', 'replace') and j1 > j0:
                for n in range(i0, i1):
                    h = H[min(j0 + (n - i0) * (j1 - j0) // (i1 - i0), j1 - 1)]; i = flat[n][0]; t[i][0] = h[1] if t[i][0] is None else t[i][0]; t[i][1] = h[2]
        t[0][0] = 0. if t[0][0] is None else min(t[0][0], .15); t[0][1] = t[0][1] or t[0][0] + .2; known = [(i, *v) for i, v in enumerate(t) if v[0] is not None]
        for i, v in enumerate(t):
            if v[0] is None:
                lo = max([q for q in known if q[0] < i], default=(0, 0., 0.)); hi = min([q for q in known if q[0] > i], default=(len(t), len(x) / sr, 0))
                v[0] = lo[2] + (hi[1] - lo[2]) * (i - lo[0] - .999) / max(hi[0] - lo[0] - 1, 1); v[1] = v[0] + .2
        heard = ' '.join(h[0] for h in H); j.write_text(json.dumps(dict(words=[(w, float(p), float(q)) for w, (p, q) in zip(W, t)], heard=round(m.ratio(), 3), text=heard)), 'utf8')
    return x, sr, json.loads(j.read_text('utf8'))

# ---------------------------------------------------------------- the timeline
def guess(text):
    """A line that hasn't been spoken yet, as long as it will probably be: enough to draw by."""
    W = text.replace(' | ', ' ').split(); n = [len(spoken(w)) + 1.5 for w in W]; e = np.cumsum([0] + n) / 16.; sr = 24000; return np.full(int((e[-1] + .1) * sr), .02), sr, dict(words=[(w, a, b) for w, a, b in zip(W, e, e[1:])], heard=1.)
def doubled(x, sr):
    """At 48 kHz, with a filter so steep that no mirror image is left above the 12,000 hertz where the voice ends."""
    from scipy.signal import firwin, resample_poly
    assert sr * 2 == SR; return resample_poly(x, 2, 1, window=firwin(801, 11850, fs=SR, window=('kaiser', 9.)))
def lay():
    t, shots, clips, doubt = 0., [], [], []
    for sid, lead, X, tail in SHOTS:
        s = dict(id=sid, start=t, lines=[]); t += lead
        for en, zh, pause, o in X:
            E, Z = en.split(' | '), zh.split(' | '); assert len(E) == len(Z), en
            if 'clip' in o:
                f = C / (o['clip'] + '.wav'); dur = sf.info(f).duration if f.exists() else 3.; words = []; st = [dur * i / len(E) for i in range(len(E))] + [dur]
                m = f.with_suffix('.json')
                if m.exists() and len(E) > 1: st = [0.] + json.loads(m.read_text('utf8'))['cuts'] + [dur]
            else:
                x, sr, d = times(en, o.get('take', 0)) if (en in ECHO or file(en, o.get('take', 0)).exists()) and not os.environ.get('DRAFT') else guess(en); dur = len(x) / sr; x = x / np.sqrt((x[np.abs(x) > .01] ** 2).mean()) * .1; clips.append((t, doubled(x, sr)))
                if d['heard'] < .86: doubt.append((d['heard'], en[:60], d.get('text', '')[:90], file(en).name))
                words = [(w, t + p, t + q) for w, p, q in d['words']]; n_ = np.cumsum([len(p.split()) for p in E])[:-1]; st = [0.] + [d['words'][i][1] for i in n_] + [dur]
            caps = [dict(en=E[i].replace("'", '’'), zh=Z[i], start=t + st[i] - (.06 if i else .1), end=t + st[i + 1] - (.06 if i < len(E) - 1 else -.25)) for i in range(len(E)) if E[i]]
            s['lines'].append(dict(start=t, end=t + dur, clip=o.get('clip'), words=words, caps=caps)); t += dur + pause
        t += tail; s['end'] = t; shots.append(s)
    caps = [q for s in shots for l in s['lines'] for q in l['caps']]
    for q, r in zip(caps, caps[1:]): q['end'] = min(q['end'], r['start'])
    t = float(np.ceil(t * 30) / 30); shots[-1]['end'] = t; o = np.zeros(int((t + 1) * SR))
    for a, x in clips: i = int(a * SR); o[i:i + len(x)] += x
    sf.write(HERE / 'build/voice.wav', o, SR, subtype='PCM_24'); (HERE / 'build/timeline.json').write_text(json.dumps(dict(duration=t, shots=shots), ensure_ascii=False, indent=1), 'utf8')
    print(f'{t:.1f} s ({int(t // 60)}:{t % 60:04.1f}), {len(caps)} captions'); print('  '.join(f"{s['id']} {s['start']:.0f}+{s['end'] - s['start']:.0f}" for s in shots)); [print('listen again:', *d) for d in sorted(doubt)]
if __name__ == '__main__':
    V.mkdir(parents=True, exist_ok=True); a = sys.argv[1:]
    if a == ['_cast']: cast()
    elif a == ['_speak']: speak()
    else:
        if a != ['lay']:
            if not all(ref(k).exists() for k in ALL):
                there('_cast'); choose()
            if a != ['cast'] and any(not file(*l).exists() for l in lines()): there('_speak')
        if a != ['cast']: lay()
