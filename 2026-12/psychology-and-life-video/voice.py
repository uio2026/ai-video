"""Speak every line with Kokoro and lay the film out in time.

Writes build/voice.wav (48 kHz mono) and build/timeline.json: shots, lines, words and captions in seconds.
Lines are cached in build/voice by speaker and text, so only changed lines are spoken again.
The narrator is a man (coin flip). At the eye test a second man takes over, which the film admits near the end.
"""
import hashlib, json, pathlib, re
from concurrent.futures import ProcessPoolExecutor
import numpy as np, soundfile as sf
from script import SHOTS, SAY
HERE = pathlib.Path(__file__).parent; CACHE = HERE / 'build/voice'; SR = 48000
VOICES = {'A': ('am_michael', .97), 'B': ('am_fenrir', .92), '1': ('af_bella', .95), '2': ('bm_george', .95), '3': ('am_onyx', .95), '4': ('bf_emma', .95), '5': ('am_puck', .85)}
_p = {}


def key(sp, en): return hashlib.sha1(f'{VOICES[sp]}{en}{sorted(SAY.items())}'.encode()).hexdigest()[:16]
def speak(a):
    sp, en = a; f = CACHE / key(sp, en); voice, speed = VOICES[sp]
    if f.with_suffix('.json').exists(): return
    if voice[0] not in _p:
        import torch; torch.set_num_threads(2)
        from kokoro import KPipeline
        _p[voice[0]] = KPipeline(lang_code=voice[0], repo_id='hexgrad/Kokoro-82M')
    phrases = [re.sub('[“”]', '', p) for p in en.split(' | ')]
    say = re.sub(r"[A-Za-z]+(?:'s)?", lambda m: SAY.get(m[0], m[0]), ' '.join(phrases)); audio, toks, off = [], [], 0.
    for r in _p[voice[0]](say, voice=voice, speed=speed):
        x = r.audio.numpy()
        for t in r.tokens: toks.append((t.text, None if t.start_ts is None else t.start_ts + off, None if t.end_ts is None else t.end_ts + off))
        audio.append(x); off += len(x) / 24000
    x = np.concatenate(audio); env = np.abs(x) > .008   # trim the silence Kokoro leaves at both ends
    i = max(0, np.argmax(env) - 700); j = len(x) - max(0, np.argmax(env[::-1]) - 1900); x = x[i:j]; cut = i / 24000
    ends = np.cumsum([len(re.sub(r'\s', '', p)) for p in phrases]); starts = [0.] + [None] * (len(phrases) - 1); words, n = [], 0
    for tx, s, e in toks:                               # match tokens to phrases by counting letters
        k = int(np.searchsorted(ends, n, side='right'))
        if s is not None and re.search(r'\w', tx):
            words.append((tx, round(max(0, s - cut), 3), round((e or s) - cut, 3)))
            if k < len(starts) and starts[k] is None: starts[k] = max(0, s - cut)
        n += len(re.sub(r'\s', '', tx))
    assert None not in starts, (en, toks)
    sf.write(f.with_suffix('.wav'), x, 24000); f.with_suffix('.json').write_text(json.dumps(dict(starts=starts, words=words, dur=len(x) / 24000)), 'utf8')


def main():
    CACHE.mkdir(parents=True, exist_ok=True)
    todo = sorted({(sp, en) for _, _, L, _ in SHOTS for sp, en, _, _ in L if not (CACHE / key(sp, en)).with_suffix('.json').exists()})
    if todo:
        with ProcessPoolExecutor(min(5, len(todo))) as ex: list(ex.map(speak, todo))
    from scipy.signal import resample_poly
    t, shots, clips, level = 0., [], [], {}
    for sid, lead, lines, tail in SHOTS:
        s = dict(id=sid, start=t, lines=[]); t += lead
        for sp, en, zh, pause in lines:
            d = json.loads((CACHE / key(sp, en)).with_suffix('.json').read_text('utf8')); a, _ = sf.read((CACHE / key(sp, en)).with_suffix('.wav'))
            clips.append((t, a, sp)); level.setdefault(sp, []).append(a)
            E, Z, st = en.split(' | '), zh.split(' | '), d['starts'] + [d['dur']]
            s['lines'].append(dict(by=sp, start=t, end=t + d['dur'], words=[(w, t + a_, t + b_) for w, a_, b_ in d['words']],
                caps=[dict(en=E[i], zh=Z[i], start=t + st[i] - (.06 if i else .1), end=t + st[i + 1] - (.06 if i < len(E) - 1 else -.25)) for i in range(len(E))]))
            t += d['dur'] + pause
        caps = [q for l in s['lines'] for q in l['caps']]
        for q, r in zip(caps, caps[1:]): q['end'] = min(q['end'], r['start'])
        t += tail; s['end'] = t; shots.append(s)
    out = np.zeros(int((t + 1) * SR)); rms = {k: np.sqrt((np.concatenate([x[np.abs(x) > .02] for x in v]) ** 2).mean()) for k, v in level.items()}
    for st, a, sp in clips:                             # everyone equally loud
        b = resample_poly(a, 2, 1) * .12 / rms[sp]; i = int(st * SR); out[i:i + len(b)] += b
    sf.write(HERE / 'build/voice.wav', out * .97 / max(.97, np.abs(out).max()), SR, subtype='PCM_24')
    (HERE / 'build/timeline.json').write_text(json.dumps(dict(duration=t, shots=shots), ensure_ascii=False, indent=1), 'utf8')
    print(f'{t:.1f} s'); [print(f"{s['id']:10}{s['start']:7.1f}{s['end'] - s['start']:6.1f}") for s in shots]


if __name__ == '__main__': main()
