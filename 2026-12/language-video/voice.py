"""Voices that belong to nobody: each is invented from a written description by Qwen3-TTS, and one good take of it then speaks every line.

python voice.py cast   three takes of every voice, and the one that is clearest and nearest to its pitch is kept (build/voice/ref-NAME.wav)
python voice.py        speaks the lines that are not there yet, finds the time of every word with Whisper, and lays the film out
python voice.py lay    only lays it out again
The models are looked for in build/models or in the folder that QWEN_MODELS names. They run on the processor, in the Python that QWEN_PYTHON names.
"""
import difflib, hashlib, json, os, pathlib, re, subprocess, sys
import numpy as np, soundfile as sf
from script import SHOTS, SAY, CAST, LANG
HERE = pathlib.Path(__file__).resolve().parent; V = HERE / 'build/voice'; SR = 48000; LANGUAGE = {'en': 'English', 'de': 'German', 'zh': 'Chinese'}[LANG]
def models():
    for p in (os.environ.get('QWEN_MODELS'), HERE / 'build/models', HERE.parent / 'you-have-arrived-video/build/models'):
        if p and (pathlib.Path(p) / 'Qwen3-TTS-12Hz-1.7B-Base').exists(): return pathlib.Path(p)
    raise SystemExit('The Qwen3-TTS models are missing; see README.md')
def who(L): return (L[3] if len(L) > 3 else {}).get('who') or next(iter(CAST))
def said(en): return re.sub('|'.join(r'' + ('' if LANG == 'zh' else r'(?<!\w)') + re.escape(k) + ('' if LANG == 'zh' else r'(?!\w)') for k in sorted(SAY, key=len, reverse=True)) or '(?!)', lambda m: SAY[m[0]], re.sub('[“”„]', '', en.replace(' | ', '' if LANG == 'zh' else ' ')))
def file(L): return V / (who(L) + '-' + hashlib.sha1(f'{CAST[who(L)]}{said(L[0])}{(L[3] if len(L) > 3 else {}).get("take", 0)}'.encode()).hexdigest()[:12] + '.wav')
def lines(): return [L for _, _, X, _ in SHOTS for L in X]
_m = {}
def model(kind):
    import gc, torch; from qwen_tts import Qwen3TTSModel
    if kind not in _m: _m.clear(); gc.collect(); torch.set_num_threads(int(os.environ.get('THREADS', 6))); _m[kind] = Qwen3TTSModel.from_pretrained(str(models() / f'Qwen3-TTS-12Hz-1.7B-{kind}'), device_map='cpu', dtype=torch.float32)
    return _m[kind]
def f0(x, sr):
    n, h, o = int(.04 * sr), int(.02 * sr), []; e = np.sqrt((x ** 2).mean()) * .5
    for i in range(0, len(x) - 2 * n, h):
        s = x[i:i + 2 * n]
        if np.sqrt((s ** 2).mean()) < e: continue
        c = np.fft.irfft(np.abs(np.fft.rfft(s - s.mean(), 4 * n)) ** 2)[:n]; a, b = int(sr / 450), int(sr / 55); k = a + int(np.argmax(c[a:b])); c[k] > .45 * c[0] and o.append(sr / k)
    return float(np.median(o)) if len(o) > 3 else 0.
_w = None
def hear(x, sr):
    global _w
    if _w is None: from faster_whisper import WhisperModel; _w = WhisperModel('small.en' if LANG == 'en' else 'medium' if LANG == 'de' else 'small', compute_type='int8', cpu_threads=6)
    from scipy.signal import resample_poly; from math import gcd; g = gcd(16000, sr); return [w for s in _w.transcribe(resample_poly(x, 16000 // g, sr // g).astype('f4'), language=LANG, word_timestamps=True, beam_size=2, condition_on_previous_text=False, initial_prompt='以下是普通话的句子。' if LANG == 'zh' else None)[0] for w in s.words]
def toks(s):
    """Words, or in Chinese characters and numbers."""
    return re.findall(r'[A-Za-z0-9]+|[^\W_]', s) if LANG == 'zh' else s.split()
norm = lambda s: re.sub(r'[^\w]', '', s.lower())
def cast():
    """In the Python of the speech models: three takes of every voice."""
    import torch
    for k, (desc, text, pitch) in CAST.items():
        if (V / f'ref-{k}.wav').exists() or all((V / f'take-{k}-{i}.wav').exists() for i in range(3)): continue
        torch.manual_seed(7); w, sr = model('VoiceDesign').generate_voice_design(text=[text] * 3, language=[LANGUAGE] * 3, instruct=[desc] * 3, max_new_tokens=int(60 + len(text) * 2.2)); [sf.write(V / f'take-{k}-{i}.wav', np.asarray(x, 'f4'), sr) for i, x in enumerate(w)]
def choose():
    for k, (desc, text, pitch) in CAST.items():
        if (V / f'ref-{k}.wav').exists(): continue
        best = None
        for f in sorted(V.glob(f'take-{k}-*.wav')): x, sr = sf.read(f); h = [norm(q) for w in hear(x, sr) for q in toks(w.word)]; ok = difflib.SequenceMatcher(None, [norm(w) for w in toks(text)], h).ratio(); p = f0(x, sr); s = ok - abs(np.log2(max(p, 40) / pitch)) * .35; print(f.stem, f'heard {ok:.0%}, pitch {p:.0f}', flush=True); best = max(best or (-9,), (s, str(f)))
        x, sr = sf.read(best[1]); sf.write(V / f'ref-{k}.wav', x, sr); print(k, '->', pathlib.Path(best[1]).stem)
def speak():
    """In the Python of the speech models: every line that is missing, lines of similar length together."""
    import torch
    for k in CAST:
        todo = sorted({file(L): said(L[0]) for L in lines() if who(L) == k and not file(L).exists()}.items(), key=lambda t: len(t[1]))
        if not todo: continue
        m = model('Base'); p = m.create_voice_clone_prompt(ref_audio=str(V / f'ref-{k}.wav'), ref_text=CAST[k][1])[0]
        for i in range(0, len(todo), 4):
            c = todo[i:i + 4]; torch.manual_seed(100 + i); w, sr = m.generate_voice_clone(text=[t for _, t in c], language=[LANGUAGE] * len(c), voice_clone_prompt=[p] * len(c), max_new_tokens=int(50 + max(len(t) for _, t in c) * 2.4)); [sf.write(f, np.asarray(x, 'f4'), sr) for (f, _), x in zip(c, w)]; print(k, i + len(c), 'of', len(todo), flush=True)
def times(L):
    """Trims a take and finds when each word is said."""
    f = file(L); j = f.with_suffix('.json'); x, sr = sf.read(f); loud = np.convolve(np.abs(x), np.ones(240) / 240, 'same') > .012; a = max(int(np.argmax(loud)) - int(.03 * sr), 0); b = len(x) - max(int(np.argmax(loud[::-1])) - int(.10 * sr), 0); x = x[a:b]
    if not j.exists():
        W_ = [w for p in L[0].split(' | ') for w in toks(p)]; S_ = [said(w) for w in W_]; flat = [(i, norm(q)) for i, s in enumerate(S_) for q in s.replace('-', ' ').split() if norm(q)]; H = [(norm(q), w.start + (w.end - w.start) * i / max(len(Q), 1), w.start + (w.end - w.start) * (i + 1) / max(len(Q), 1)) for w in hear(x, sr) for Q in [toks(w.word.replace('-', ' '))] for i, q in enumerate(Q) if norm(q)]; m = difflib.SequenceMatcher(None, [q for _, q in flat], [h[0] for h in H], autojunk=False); t = [[None, None] for _ in W_]
        for op, i0, i1, j0, j1 in m.get_opcodes():
            if op in ('equal', 'replace') and j1 > j0:
                for n in range(i0, i1): h = H[min(j0 + (n - i0) * (j1 - j0) // (i1 - i0), j1 - 1)]; i = flat[n][0]; t[i][0] = h[1] if t[i][0] is None else t[i][0]; t[i][1] = h[2]
        t[0][0] = 0. if t[0][0] is None else min(t[0][0], .15); t[0][1] = t[0][1] or t[0][0] + .2; known = [(i, *v) for i, v in enumerate(t) if v[0] is not None]
        for i, v in enumerate(t):
            if v[0] is None: lo = max([k for k in known if k[0] < i], default=(0, 0., 0.)); hi = min([k for k in known if k[0] > i], default=(len(t), len(x) / sr, 0)); v[0] = lo[2] + (hi[1] - lo[2]) * (i - lo[0] - 1 + .001) / max(hi[0] - lo[0] - 1, 1); v[1] = v[0] + .2
        j.write_text(json.dumps(dict(words=[(w, float(p), float(q)) for w, (p, q) in zip(W_, t)], heard=round(m.ratio(), 3))), 'utf8')
    return x, sr, json.loads(j.read_text('utf8'))
def lay():
    from scipy.signal import resample_poly
    t, shots, clips = 0., [], []
    for sid, lead, X, tail in SHOTS:
        s = dict(id=sid, start=t, lines=[]); t += lead
        for L in X:
            x, sr, d = times(L); d['heard'] < .8 and print('listen again:', d['heard'], L[0][:70], file(L).name); x = x / np.sqrt((x[np.abs(x) > .01] ** 2).mean()) * .1; clips.append((t, resample_poly(x, SR // 1000, sr // 1000) * (L[3] if len(L) > 3 else {}).get('gain', 1.))); E, Z = L[0].split(' | '), L[1].split(' | '); X_ = (L[3] if len(L) > 3 else {}).get('en', '').split(' | '); X_ = X_ if len(X_) == len(E) else [''] * len(E); assert len(E) == len(Z), L[0]; dur = len(x) / sr; n = np.cumsum([0] + [len(toks(p)) for p in E]); st = [0.] + [d['words'][i][1] for i in n[1:-1]] + [dur]
            s['lines'].append(dict(start=t, end=t + dur, who=who(L), words=[(w, t + p, t + q) for w, p, q in d['words']], caps=[dict(en=E[i], zh=Z[i], tr=X_[i], start=t + st[i] - (.06 if i else .1), end=t + st[i + 1] - (.06 if i < len(E) - 1 else -.25)) for i in range(len(E))])); t += dur + L[2]
        t += tail; s['end'] = t; shots.append(s)
    caps = [q for s in shots for l in s['lines'] for q in l['caps']]
    for q, r in zip(caps, caps[1:]): q['end'] = min(q['end'], r['start'])
    t = float(np.ceil(t * 30) / 30); shots[-1]['end'] = t; o = np.zeros(int((t + 1) * SR))
    for a, x in clips: i = int(a * SR); o[i:i + len(x)] += x
    sf.write(HERE / 'build/voice.wav', o, SR, subtype='PCM_24'); (HERE / 'build/timeline.json').write_text(json.dumps(dict(duration=t, shots=shots), ensure_ascii=False, indent=1), 'utf8'); fast = [] if LANG == 'zh' else [(round(len(q['zh']) / (q['end'] - q['start']), 1), q['zh']) for q in caps if len(q['zh']) / (q['end'] - q['start']) > 8.5]; print(f'{t:.1f} s ({int(t // 60)}:{t % 60:04.1f}), {len(caps)} captions; too fast to read: {fast}'); print('  '.join(f"{s['id']} {s['start']:.1f}+{s['end'] - s['start']:.1f}" for s in shots))
def there(step, script='voice.py'):
    """Runs a step in the Python that has the speech models."""
    py = os.environ.get('QWEN_PYTHON') or next((str(p) for p in (HERE / 'build/venv/Scripts/python.exe', HERE / 'build/venv/bin/python', HERE.parent / 'you-have-arrived-video/build/venv/Scripts/python.exe') if p.exists()), sys.executable); subprocess.run([py, str(HERE / script), step], check=True, cwd=HERE)
if __name__ == '__main__':
    V.mkdir(parents=True, exist_ok=True); a = sys.argv[1:]
    if a == ['_cast']: cast()
    elif a == ['_speak']: speak()
    elif a == ['lay']: lay()
    else:
        if any(not (V / f'ref-{k}.wav').exists() for k in CAST): there('_cast'); choose()
        if a != ['cast']:
            if any(not file(L).exists() for L in lines()): there('_speak')
            if not (V / 'four-骂-23.wav').exists(): there('record', 'four.py'); subprocess.run([sys.executable, str(HERE / 'four.py')], check=True, cwd=HERE)      # the four tones
            lay()
