"""Speak every line with Kokoro and lay the film out in time.

Writes build/voice.wav (48 kHz mono) and build/timeline.json: shots, lines, captions and words in seconds.
Lines are cached in build/voice by their text, so only changed lines are spoken again.
python voice.py lay   only lays out again what has been spoken
"""
import hashlib, json, os, re, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np, soundfile as sf
from script import SAY, load
HERE = Path(__file__).parent; CACHE = HERE / 'build/voice'
VOICE, SPEED, SR = 'bm_george', .96, 48000
LINE, SHOT, SIGN, OPEN = .42, .55, 4.4, 1.2        # silence after a line and a shot, a chapter's sign, the start
_p = None


def spoken(E): return re.sub(r'\b(?:' + '|'.join(sorted(map(re.escape, SAY), key=len, reverse=True)) + r')\b', lambda m: SAY[m[0]], ' '.join(E))
def key(E): return hashlib.sha1(f'{VOICE}{SPEED}{spoken(E)}{len(E)}'.encode()).hexdigest()[:16]


def speak(E):
    global _p
    f = CACHE / key(E)
    if f.with_suffix('.json').exists(): return
    if _p is None:
        import torch; torch.set_num_threads(2)
        from kokoro import KPipeline
        _p = KPipeline(lang_code=VOICE[0], repo_id='hexgrad/Kokoro-82M')
    audio, toks, off = [], [], 0.
    for r in _p(spoken(E), voice=VOICE, speed=SPEED):
        a = r.audio.numpy()
        for t in r.tokens: toks.append((t.text, None if t.start_ts is None else t.start_ts + off, None if t.end_ts is None else t.end_ts + off))
        audio.append(a); off += len(a) / 24000
    a = np.concatenate(audio); env = np.abs(a) > .008; i = max(0, np.argmax(env) - 700); j = len(a) - max(0, np.argmax(env[::-1]) - 1900); a = a[i:j]; cut = i / 24000
    say = [re.sub(r'\[([^\]]+)\]\([^)]*\)', r'\1', spoken([p])) for p in E]                 # match tokens to captions by counting letters
    ends = np.cumsum([len(re.sub(r'\s', '', p)) for p in say]); starts = [0.] + [None] * (len(E) - 1); words, n = [], 0
    for tx, s, e in toks:
        k = int(np.searchsorted(ends, n, side='right'))
        if s is not None and re.search(r'\w', tx):
            words.append((tx, round(max(0, s - cut), 3), round((e or s) - cut, 3)))
            if k < len(starts) and starts[k] is None: starts[k] = max(0, s - cut)
        n += len(re.sub(r'\s', '', tx))
    assert None not in starts, (E, toks)
    sf.write(f.with_suffix('.wav'), a, 24000); f.with_suffix('.json').write_text(json.dumps(dict(starts=starts, words=words, dur=len(a) / 24000)), 'utf8')


def lay():
    from scipy.signal import resample_poly
    t, shots, clips = OPEN, [], []
    for c, title, zh, years, S in load():
        if c != '00': shots.append(dict(id=c + '.sign', start=t, end=t + SIGN, lines=[], title=title, zh=zh, years=years)); t += SIGN
        for name, L, hold in S:
            s = dict(id=f'{c}.{name}', start=t, lines=[])
            for E, Z, P in L:
                d = json.loads((CACHE / key(E)).with_suffix('.json').read_text('utf8')); a, _ = sf.read((CACHE / key(E)).with_suffix('.wav'))
                st = d['starts'] + [d['dur']]; at, caps, words = t, [], []
                for i, (e, z, p) in enumerate(zip(E, Z, P)):                                          # a caption at a time, so that a silence can stand inside a line
                    lo, hi = st[i], st[i + 1]; piece = a[max(0, int((lo - (.03 if i else 0)) * 24000)):int((hi - (.03 if i < len(E) - 1 else 0)) * 24000)].copy(); m = min(200, len(piece) // 4)
                    piece[:m] *= np.linspace(0, 1, m); piece[-m:] *= np.linspace(1, 0, m); clips.append((at, piece))
                    caps.append(dict(en=e, zh=z, start=round(at - .05, 3), end=round(at + hi - lo + (.30 if p or i == len(E) - 1 else 0), 3))); words += [(w, round(at + x - lo, 3), round(at + y - lo, 3)) for w, x, y in d['words'] if lo - .001 <= x < hi - .001]
                    at += hi - lo + p
                s['lines'].append(dict(start=round(t, 3), end=round(at, 3), caps=caps, words=words)); t = at + LINE
            t += hold + SHOT - LINE if L else hold; s['end'] = round(t, 3); shots.append(s)
    caps = [q for s in shots for l in s['lines'] for q in l['caps']]
    for q, r in zip(caps, caps[1:]): q['end'] = min(q['end'], r['start'])
    out = np.zeros(int((t + 1) * SR), 'f4')
    for at, a in clips: b = resample_poly(a, 2, 1); i = int(at * SR); out[i:i + len(b)] += b
    sf.write(HERE / 'build/voice.wav', out, SR, subtype='PCM_24'); shots[0]['start'] = 0.
    (HERE / 'build/timeline.json').write_text(json.dumps(dict(duration=round(t, 3), shots=shots), ensure_ascii=False, indent=1), 'utf8')
    ch = {}
    for s in shots: ch[s['id'][:2]] = ch.get(s['id'][:2], 0) + s['end'] - s['start']
    print(f'{t / 60:.1f} min', {k: round(v) for k, v in ch.items()})


if __name__ == '__main__':
    CACHE.mkdir(parents=True, exist_ok=True)
    if sys.argv[1:] != ['lay']:
        todo = [E for c in load() for _, L, _ in c[4] for E, _, _ in L if not (CACHE / key(E)).with_suffix('.json').exists()]; print(len(todo), 'lines to speak', flush=True)
        if todo:
            with ProcessPoolExecutor(min(int(os.environ.get('VOICES', 4)), len(todo))) as ex: list(ex.map(speak, todo))
    lay()
