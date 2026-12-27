"""Speak every line with Kokoro (bm_lewis) and lay the film out in time.

Writes build/voice.wav (48 kHz mono) and build/timeline.json: shots, lines and captions in seconds.
Lines are cached in build/voice by their text, so only changed lines are spoken again.
"""
import hashlib, json, os, pathlib, re, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np, soundfile as sf
from script import SHOTS, SAY
HERE = pathlib.Path(__file__).parent
CACHE = HERE / 'build/voice'
VOICE, SPEED, SR = 'bm_lewis', .95, 48000
_p = None


def key(en): return hashlib.sha1(f'{VOICE}{SPEED}{en}{sorted(SAY.items())}'.encode()).hexdigest()[:16]


def speak(en):
    global _p
    f = CACHE / key(en)
    if f.with_suffix('.json').exists(): return
    if _p is None:
        import torch; torch.set_num_threads(2)
        from kokoro import KPipeline
        _p = KPipeline(lang_code='b', repo_id='hexgrad/Kokoro-82M')
    phrases = [re.sub('[“”]', '', p) for p in en.split(' | ')]
    text = ' '.join(phrases)
    say = re.sub('|'.join(sorted(map(re.escape, SAY), key=len, reverse=True)), lambda m: SAY[m[0]], text)
    audio, toks, off = [], [], 0.
    for r in _p(say, voice=VOICE, speed=SPEED):
        a = r.audio.numpy()
        for t in r.tokens:
            toks.append((t.text, None if t.start_ts is None else t.start_ts + off, None if t.end_ts is None else t.end_ts + off))
        audio.append(a); off += len(a) / 24000
    a = np.concatenate(audio)
    # trim the silence Kokoro leaves at both ends
    env = np.abs(a) > .008; i = max(0, np.argmax(env) - 700); j = len(a) - max(0, np.argmax(env[::-1]) - 1900)
    a = a[i:j]; cut = i / 24000
    # match tokens to phrases by counting letters
    ends = np.cumsum([len(re.sub(r'\s', '', p)) for p in phrases]); starts = [0.] + [None] * (len(phrases) - 1)
    words, n = [], 0
    for tx, s, e in toks:
        k = int(np.searchsorted(ends, n, side='right'))
        if s is not None and re.search(r'\w', tx):
            words.append((tx, round(max(0, s - cut), 3), round((e or s) - cut, 3)))
            if k < len(starts) and starts[k] is None: starts[k] = max(0, s - cut)
        n += len(re.sub(r'\s', '', tx))
    assert None not in starts, (en, toks)
    sf.write(f.with_suffix('.wav'), a, 24000)
    f.with_suffix('.json').write_text(json.dumps(dict(starts=starts, words=words, dur=len(a) / 24000)), 'utf8')


def main():
    CACHE.mkdir(parents=True, exist_ok=True)
    todo = [en for _, _, L, _ in SHOTS for en, *_ in L if not (CACHE / key(en)).with_suffix('.json').exists()]
    if todo:
        with ProcessPoolExecutor(min(int(os.environ.get('VOICES', 6)), len(todo))) as ex: list(ex.map(speak, todo))
    from scipy.signal import resample_poly
    t, shots, clips = 0., [], []
    for sid, lead, lines, tail in SHOTS:
        s = dict(id=sid, start=t, lines=[]); t += lead
        for en, zh, pause, *at in lines:
            if at: assert s['start'] + at[0] > t - .02, (sid, en, 'comes too early: the line before ends at', round(t - s['start'], 2)); t = s['start'] + at[0]
            d = json.loads((CACHE / key(en)).with_suffix('.json').read_text('utf8'))
            a, _ = sf.read((CACHE / key(en)).with_suffix('.wav')); clips.append((t, a))
            E, Z = en.split(' | '), zh.split(' | '); st = d['starts'] + [d['dur']]
            s['lines'].append(dict(start=t, end=t + d['dur'], words=[(w, t + a_, t + b_) for w, a_, b_ in d['words']],
                caps=[dict(en=E[i], zh=Z[i], start=t + st[i] - (.06 if i else .1), end=t + st[i + 1] - (.06 if i < len(E) - 1 else -.25)) for i in range(len(E))]))
            t += d['dur'] + pause
        caps = [q for l in s['lines'] for q in l['caps']]
        for q, r in zip(caps, caps[1:]): q['end'] = min(q['end'], r['start'])
        t += tail; s['end'] = t; shots.append(s)
    out = np.zeros(int((t + 1) * SR))
    for st, a in clips:
        b = resample_poly(a, 2, 1); i = int(st * SR); out[i:i + len(b)] += b
    sf.write(HERE / 'build/voice.wav', out, SR, subtype='PCM_24')
    (HERE / 'build/timeline.json').write_text(json.dumps(dict(duration=t, shots=shots), ensure_ascii=False, indent=1), 'utf8')
    print(f'{t:.1f} s'); [print(f"{s['id']:10}{s['start']:7.1f}{s['end'] - s['start']:6.1f}") for s in shots]


if __name__ == '__main__': main()
