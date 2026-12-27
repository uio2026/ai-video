"""Speak every line with the Chinese Kokoro model, one voice for each character, and lay the film out in time.

Writes build/voice.wav (48 kHz mono) and build/timeline.json: shots, lines and captions in seconds.
The model gives no word times, so Whisper listens to each line and the characters it hears are matched with the script.
Lines are cached in build/voice by their text, so only changed lines are spoken again.
"""
import difflib, hashlib, json, os, pathlib, re
from concurrent.futures import ProcessPoolExecutor
import numpy as np, soundfile as sf
from script import SHOTS
HERE = pathlib.Path(__file__).parent; CACHE = HERE / 'build/voice'; SR = 48000
VOICES = dict(n=('zm_058', .92), p=('zm_014', .93), m=('zm_095', 1.0), t=('zm_056', .88), s=('zm_009', .92), g=('zf_001', .84), w=('zm_025', .74))
SAY = {'Uio': '优爱欧', 'Claude': '克劳德', '鼋': '元', '一泡尿': '一泡尿', '粘破': '沾破', '一匹白马': '一匹白马'}
HAN = lambda s: re.sub(r'[^\u4e00-\u9fff]', '', s); _m = {}
def said(zh):
    zh = zh.replace(' | ', '')
    for a, b in SAY.items(): zh = zh.replace(a, b)
    return zh
def key(who, zh): return hashlib.sha1(f'{VOICES[who]}{said(zh)}'.encode()).hexdigest()[:16]
def speak(a):
    who, zh = a; f = CACHE / key(who, zh)
    if f.with_suffix('.json').exists(): return
    if not _m:
        import torch; torch.set_num_threads(2); from kokoro import KModel, KPipeline; from faster_whisper import WhisperModel
        R = 'hexgrad/Kokoro-82M-v1.1-zh'; en = KPipeline(lang_code='a', repo_id=R, model=False); _m['p'] = KPipeline(lang_code='z', repo_id=R, model=KModel(repo_id=R).eval(), en_callable=lambda t: next(en(t)).phonemes); _m['w'] = WhisperModel('small', compute_type='int8', cpu_threads=2)
    v, sp = VOICES[who]; x = np.concatenate([r.audio.numpy() for r in _m['p'](said(zh), voice=v, speed=sp)]); env = np.abs(x) > .008; i = max(0, np.argmax(env) - 700); j = len(x) - max(0, np.argmax(env[::-1]) - 1900); x = x[i:j]; sf.write(f.with_suffix('.wav'), x, 24000)
    seg, _ = _m['w'].transcribe(str(f.with_suffix('.wav')), language='zh', word_timestamps=True, initial_prompt='以下是普通话的句子。'); H, T = '', []
    for s in seg:
        for w in s.words:
            c = HAN(w.word)
            for k, ch in enumerate(c): H += ch; T.append(w.start + (w.end - w.start) * k / len(c))
    full = HAN(said(zh)); at = np.full(len(full) + 1, np.nan); at[0] = 0; at[-1] = len(x) / 24000
    for a_, b_, n in difflib.SequenceMatcher(None, full, H, autojunk=False).get_matching_blocks():
        for k in range(n): at[a_ + k] = T[b_ + k]
    at[0] = 0; ok = ~np.isnan(at); at = np.maximum.accumulate(np.interp(np.arange(len(at)), np.arange(len(at))[ok], at[ok]))
    # a caption begins in the quietest moment near the place where its first character was heard
    e = np.convolve(x ** 2, np.ones(960) / 960, 'same'); starts, n = [0.], 0
    for q in zh.split(' | ')[:-1]:
        n += len(HAN(said(q))); c = int(at[n] * 24000); a_, b_ = max(c - 9600, 0), min(c + 4800, len(x) - 1); lo = a_ + int(np.argmin(e[a_:b_])); z = lo
        while z < len(x) - 1 and e[z] < 4e-5: z += 120
        starts.append(z / 24000)
    f.with_suffix('.json').write_text(json.dumps(dict(starts=starts, chars=[round(float(q), 3) for q in at], text=full, heard=H, dur=len(x) / 24000), ensure_ascii=False), 'utf8')
def main():
    CACHE.mkdir(parents=True, exist_ok=True); L_ = [(w, zh) for _, _, L, _ in SHOTS for w, zh, _, _ in L]; todo = [a for a in dict.fromkeys(L_) if not (CACHE / key(*a)).with_suffix('.json').exists()]
    if todo:
        with ProcessPoolExecutor(min(int(os.environ.get('VOICES', 5)), len(todo))) as ex: list(ex.map(speak, todo))
    from scipy.signal import resample_poly
    t, shots, clips = 0., [], []
    for sid, lead, lines, tail in SHOTS:
        s = dict(id=sid, start=t, lines=[]); t += lead
        for who, zh, en, pause in lines:
            d = json.loads((CACHE / key(who, zh)).with_suffix('.json').read_text('utf8')); a, _ = sf.read((CACHE / key(who, zh)).with_suffix('.wav')); a = a / np.sqrt((a[np.abs(a) > .01] ** 2).mean()) * .11; clips.append((t, a)); E, Z = en.split(' | '), zh.split(' | '); st = d['starts'] + [d['dur']]; assert len(E) == len(Z), zh
            s['lines'].append(dict(who=who, start=t, end=t + d['dur'], text=d['text'], chars=[t + c for c in d['chars']], caps=[dict(en=E[i], zh=Z[i], start=t + st[i] - (.06 if i else .1), end=t + st[i + 1] - (.06 if i < len(E) - 1 else -.3)) for i in range(len(E))])); t += d['dur'] + pause
        caps = [q for l in s['lines'] for q in l['caps']]
        for q, r in zip(caps, caps[1:]): q['end'] = min(q['end'], r['start'])
        t += tail; s['end'] = t; shots.append(s)
    out = np.zeros(int((t + 1) * SR))
    for st, a in clips: b = resample_poly(a, 2, 1); i = int(st * SR); out[i:i + len(b)] += b
    sf.write(HERE / 'build/voice.wav', out, SR, subtype='PCM_24'); (HERE / 'build/timeline.json').write_text(json.dumps(dict(duration=t, shots=shots), ensure_ascii=False, indent=1), 'utf8')
    print(f'{t:.1f} s'); [print(f"{s['id']:10}{s['start']:7.1f}{s['end'] - s['start']:6.1f}") for s in shots]
if __name__ == '__main__': main()
