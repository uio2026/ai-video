"""The Mandarin narrator: a voice invented from a written description by Qwen3-TTS. One good take of it then speaks every line.

python voice.py        three takes of the voice, the best one chosen, every line that is missing, then the timeline
python voice.py lay    only lays the film out again, for example after changing a pause
DRAFT=1 python voice.py lay    lays it out with guessed lengths, so that shots can be drawn before the voice exists
Writes build/voice.wav and build/timeline.json. The models are looked for in build/models or in the folder that QWEN_MODELS
names. They run on the processor, in the Python that QWEN_PYTHON names, or in what the film You Have Arrived set up.
"""
import difflib, hashlib, json, os, pathlib, re, subprocess, sys
import numpy as np, soundfile as sf
from script import SHOTS, SAY, VOICE
HERE = pathlib.Path(__file__).resolve().parent; V = HERE / 'build/voice'; SR = 48000; ARRIVED = HERE.parent.parent / 'you-have-arrived-video/build'
CARRIER = '以上就是我想说的全部内容，谢谢大家。'          # a line of three characters may come out silent, so it is spoken with this after it and cut out
RETAKE = json.loads((HERE / 'retakes.json').read_text('utf8')) if (HERE / 'retakes.json').exists() else {}      # line: seed of the take that was kept


def models():
    for p in (os.environ.get('QWEN_MODELS'), HERE / 'build/models', ARRIVED / 'models'):
        if p and (pathlib.Path(p) / 'Qwen3-TTS-12Hz-1.7B-Base').exists(): return pathlib.Path(p)
    raise SystemExit('The Qwen3-TTS models are missing; see README.md')
def bare(q): return re.sub(r'\{[^}]*\}', '', q)
def spoken(q): return re.sub('|'.join(sorted(map(re.escape, SAY), key=len, reverse=True)), lambda m: SAY[m[0]], re.sub('[“”]', '', bare(q).replace(' | ', '')))
def short(q): return len(re.findall(r'\w', spoken(q))) <= 3
def file(q): return V / ('n-' + hashlib.sha1(f'{VOICE}{spoken(q)}{RETAKE.get(bare(q), 0)}'.encode()).hexdigest()[:12] + '.wav')
def lines(): return [L[0] for _, _, X, _ in SHOTS for L in X]


# ---------- in the Python that has the speech models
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
    torch.manual_seed(48); desc, text, _ = VOICE
    w, sr = model('VoiceDesign').generate_voice_design(text=[text] * 3, language=['Chinese'] * 3, instruct=[desc] * 3, max_new_tokens=int(60 + len(text) * 4))
    for i, x in enumerate(w): sf.write(V / f'take-{i}.wav', np.asarray(x, 'f4'), sr)
def first(x, sr):
    """What was said before the first real pause."""
    e = np.convolve(np.abs(x), np.ones(sr // 50) / (sr // 50), 'same') > .010; a = int(np.argmax(e)); n = int(.14 * sr); i = a + int(.18 * sr)
    while i < len(x) - n and e[i:i + n].any(): i += sr // 200
    return x[:i + n // 2]
def speak():
    import torch
    todo = sorted({file(q): (spoken(q), RETAKE.get(bare(q), 0), short(q)) for q in lines() if not file(q).exists()}.items(), key=lambda t: (t[1][1], len(t[1][0])))
    if not todo: return
    m = model('Base'); p = m.create_voice_clone_prompt(ref_audio=str(V / 'ref.wav'), ref_text=VOICE[1])[0]
    for i in range(0, len(todo), 4):
        c = todo[i:i + 4]; torch.manual_seed(100 + i + 1000 * c[0][1][1]); T = [t + (CARRIER if s else '') for _, (t, _, s) in c]
        w, sr = m.generate_voice_clone(text=T, language=['Chinese'] * len(c), voice_clone_prompt=[p] * len(c), max_new_tokens=int(60 + max(map(len, T)) * 4))
        for (f, (_, _, s)), x in zip(c, w): sf.write(f, first(np.asarray(x, 'f4'), sr) if s else np.asarray(x, 'f4'), sr)
        print(i + len(c), 'of', len(todo), flush=True)
def there(step):
    py = os.environ.get('QWEN_PYTHON') or next((str(p) for p in (HERE / 'build/venv/Scripts/python.exe', HERE / 'build/venv/bin/python', ARRIVED / 'venv/Scripts/python.exe') if p.exists()), sys.executable)
    subprocess.run([py, str(HERE / 'voice.py'), step], check=True, cwd=HERE)


# ---------- listening to the takes: Whisper writes homophones, so everything is compared by sound
_w = None
def hear(x, sr):
    """The syllables Whisper hears: (sound, character, start, end)."""
    global _w
    from math import gcd
    from scipy.signal import resample_poly
    if _w is None:
        from faster_whisper import WhisperModel
        _w = WhisperModel('medium', compute_type='int8', cpu_threads=6)
    g = gcd(16000, sr); y = resample_poly(x, 16000 // g, sr // g).astype('f4'); out = []
    for s in _w.transcribe(y, language='zh', word_timestamps=True, beam_size=3, condition_on_previous_text=False, initial_prompt='以下是普通话的句子。')[0]:
        for w in s.words:
            Q = units(w.word); out += [(sound(q), q, w.start + (w.end - w.start) * i / len(Q), w.start + (w.end - w.start) * (i + 1) / len(Q)) for i, q in enumerate(Q)]
    return out
DIGIT = dict(zip('0123456789', '零一二三四五六七八九'))
def units(q): return [DIGIT.get(c, c) for c in re.findall(r'[A-Za-z]+|\d|[^\W\d_]', q)]
def sound(q):
    from pypinyin import lazy_pinyin
    return q.lower() if q.isascii() else lazy_pinyin(q)[0]
def pitch(x, sr):
    n, h, o = int(.04 * sr), int(.02 * sr), []; e = np.sqrt((x ** 2).mean()) * .5
    for i in range(0, len(x) - 2 * n, h):
        s = x[i:i + 2 * n]
        if np.sqrt((s ** 2).mean()) < e: continue
        c = np.fft.irfft(np.abs(np.fft.rfft(s - s.mean(), 4 * n)) ** 2)[:n]; a, b = int(sr / 450), int(sr / 55); q = a + int(np.argmax(c[a:b]))
        if c[q] > .45 * c[0]: o.append(sr / q)
    return float(np.median(o)) if len(o) > 3 else 0.
def choose():
    _, text, want = VOICE; best = (-9, None)
    for f in sorted(V.glob('take-?.wav')):
        x, sr = sf.read(f); ok = difflib.SequenceMatcher(None, [sound(q) for q in units(text)], [h[0] for h in hear(x, sr)]).ratio(); p = pitch(x, sr)
        print(f.stem, f'heard {ok:.0%}, pitch {p:.0f} Hz, {len(x) / sr:.1f} s', flush=True); best = max(best, (ok - abs(np.log2(max(p, 40) / want)) * .35, str(f)))
    x, sr = sf.read(best[1]); sf.write(V / 'ref.wav', x, sr); print('chosen:', pathlib.Path(best[1]).stem)
def times(q):
    """A take without the silence round it, and when each of its syllables begins."""
    f = file(q); j = f.with_suffix('.json'); x, sr = sf.read(f); loud = np.convolve(np.abs(x), np.ones(240) / 240, 'same') > .012
    a = max(int(np.argmax(loud)) - int(.03 * sr), 0); b = len(x) - max(int(np.argmax(loud[::-1])) - int(.10 * sr), 0); x = x[a:b]; U = units(spoken(q))
    if not j.exists():
        H = hear(x, sr); m = difflib.SequenceMatcher(None, [sound(u) for u in U], [h[0] for h in H], autojunk=False); t = [None] * len(U)
        for op, i0, i1, j0, j1 in m.get_opcodes():
            if op == 'equal' or op == 'replace' and i1 - i0 == j1 - j0:
                for n in range(i1 - i0): t[i0 + n] = H[j0 + n][2]
        known = [(-1, 0.)] + [(i, v) for i, v in enumerate(t) if v is not None] + [(len(U), len(x) / sr)]
        for i, v in enumerate(t):
            if v is None: lo = max(k for k in known if k[0] < i); hi = min(k for k in known if k[0] > i); t[i] = lo[1] + (hi[1] - lo[1]) * (i - lo[0]) / (hi[0] - lo[0])
        t[0] = 0.; j.write_text(json.dumps(dict(at=t, heard=round(m.ratio(), 3), text=''.join(h[1] for h in H)), ensure_ascii=False), 'utf8')
    return x, sr, json.loads(j.read_text('utf8'))


# ---------- the timeline
def guess(q):
    U = units(spoken(q)); sr = 24000; n = len(U) / 4.6 + .22 * len(re.findall('[，。：？！]', q)); return np.full(int(n * sr), .02), sr, dict(at=[n * i / len(U) for i in range(len(U))], heard=1.)
def after_pause(x, sr, t):
    """Where the voice really starts again: the end of the pause nearest to t, if there is one."""
    e = np.convolve(np.abs(x), np.ones(sr // 100) / (sr // 100), 'same') > .010; n = int(.07 * sr); best = None
    for i in range(max(int((t - .5) * sr), n), min(int((t + .5) * sr), len(x) - 1)):
        if e[i] and not e[i - n:i].any() and (best is None or abs(i / sr - t) < abs(best - t)): best = i / sr
    return t if best is None else best
def doubled(x, sr):
    """At 48 kHz, with a filter so steep that no mirror image is left above the 12,000 hertz where the voice ends."""
    from scipy.signal import firwin, resample_poly
    assert sr * 2 == SR; return resample_poly(x, 2, 1, window=firwin(801, 11850, fs=SR, window=('kaiser', 9.)))
def lay():
    t, shots, clips, doubt, draft = 0., [], [], [], bool(os.environ.get('DRAFT'))
    for sid, lead, X, tail in SHOTS:
        s = dict(id=sid, start=t, lines=[]); t += lead
        for q, pause in X:
            x, sr, d = guess(q) if draft else times(q); dur = len(x) / sr; x = x / np.sqrt((x[np.abs(x) > .01] ** 2).mean()) * .1; clips.append((t, doubled(x, sr))); P = q.split(' | '); at = d['at'] + [dur]
            if d['heard'] < .9: doubt.append((d['heard'], bare(q), d.get('text', '')))
            fix = lambda i: at[i] if draft or i in (0, len(d['at'])) else after_pause(x, sr, at[i])
            n = np.cumsum([0] + [len(units(spoken(p))) for p in P]); st = [fix(int(i)) for i in n[:-1]] + [dur]
            cues = [(m[1], len(units(spoken(q[:m.start()])))) for m in re.finditer(r'\{([^}]*)\}', q)]
            words = [(w, t + (fix(i) if i and re.search(r'[，。：？！]\W*$', bare(q[:q.index('{' + w + '}')])) else at[i]), t + at[i] + .2) for w, i in cues]
            caps = [dict(zh=bare(p), start=t + st[i] - (.06 if i else .1), end=t + st[i + 1] - (.06 if i < len(P) - 1 else -.25)) for i, p in enumerate(P)]
            s['lines'].append(dict(start=t, end=t + dur, words=words, caps=caps)); t += dur + pause
        t += tail; s['end'] = t; shots.append(s)
    caps = [q for s in shots for l in s['lines'] for q in l['caps']]
    for q, r in zip(caps, caps[1:]): q['end'] = min(q['end'], r['start'])
    o = np.zeros(int((t + 1) * SR))
    for a, x in clips: i = int(a * SR); o[i:i + len(x)] += x
    sf.write(HERE / 'build/voice.wav', o, SR, subtype='PCM_24'); (HERE / 'build/timeline.json').write_text(json.dumps(dict(duration=t, shots=shots), ensure_ascii=False, indent=1), 'utf8')
    print(f'{t:.1f} s ({int(t // 60)}:{t % 60:04.1f}), {len(caps)} captions'); print('  '.join(f"{s['id']} {s['start']:.0f}+{s['end'] - s['start']:.1f}" for s in shots)); [print('listen again:', *d) for d in sorted(doubt)]


if __name__ == '__main__':
    V.mkdir(parents=True, exist_ok=True); a = sys.argv[1:]
    if a == ['_cast']: cast()
    elif a == ['_speak']: speak()
    else:
        if a != ['lay']:
            if not (V / 'ref.wav').exists():
                if not (V / 'take-0.wav').exists(): there('_cast')
                choose()
            if any(not file(q).exists() for q in lines()): there('_speak')
        lay()
