"""Speak every line with Kokoro and lay the film out in time.

Writes build/voice.wav (48 kHz mono) and build/timeline.json: shots, lines, captions and words in seconds.
Lines are cached in build/voice by their text, so only changed lines are spoken again. python voice.py lay   lays out again without speaking
"""
import hashlib, json, os, pathlib, re, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np, soundfile as sf
from script import SHOTS, SAY, VOICE, SPEED
HERE = pathlib.Path(__file__).resolve().parent; CACHE = HERE / 'build/voice'; SR = 48000; _p = None
def who(line): return line[3] if len(line) > 3 else {}
def said(en): return re.sub('|'.join(r'(?<!\w)' + re.escape(k) + r'(?!\w)' for k in sorted(SAY, key=len, reverse=True)) or '(?!)', lambda m: SAY[m[0]], ' '.join(re.sub('[“”]', '', p) for p in en.split(' | ')))
def key(en, o): return hashlib.sha1(f"{o.get('voice', VOICE)}{o.get('speed', SPEED)}{said(en)}{en.count(' | ')}".encode()).hexdigest()[:16]
def speak(job):
    global _p
    en, o = job; f = CACHE / key(en, o)
    if f.with_suffix('.json').exists(): return
    from kokoro import KPipeline
    v = o.get('voice', VOICE)
    if _p is None: import torch; torch.set_num_threads(2); _p = {}
    if v[0] not in _p: _p[v[0]] = KPipeline(lang_code=v[0], repo_id='hexgrad/Kokoro-82M')
    audio, toks, off = [], [], 0.
    for r in _p[v[0]](said(en), voice=v, speed=o.get('speed', SPEED)):
        a = r.audio.numpy(); toks += [(t.text, None if t.start_ts is None else t.start_ts + off, None if t.end_ts is None else t.end_ts + off) for t in r.tokens]; audio.append(a); off += len(a) / 24000
    a = np.concatenate(audio); loud = np.abs(a) > .008; i = max(0, np.argmax(loud) - 700); j = len(a) - max(0, np.argmax(loud[::-1]) - 1900); a = a[i:j]; cut = i / 24000
    say = [re.sub(r'\[([^\]]+)\]\([^)]*\)', r'\1', said(p)) for p in en.split(' | ')]; ends = np.cumsum([len(re.sub(r'\s', '', p)) for p in say]); starts = [0.] + [None] * (len(say) - 1); words, n = [], 0      # match tokens to captions by counting letters
    for tx, s, e in toks:
        k = int(np.searchsorted(ends, n, side='right'))
        if s is not None and re.search(r'\w', tx):
            words.append((tx, round(max(0, s - cut), 3), round((e or s) - cut, 3)))
            if k < len(starts) and starts[k] is None: starts[k] = max(0, s - cut)
        n += len(re.sub(r'\s', '', tx))
    assert None not in starts, (en, toks); sf.write(f.with_suffix('.wav'), a, 24000); f.with_suffix('.json').write_text(json.dumps(dict(starts=starts, words=words, dur=len(a) / 24000)), 'utf8')
def lay():
    from scipy.signal import resample_poly
    t, shots, clips = 0., [], []
    for sid, lead, lines, tail in SHOTS:
        s = dict(id=sid, start=t, lines=[]); t += lead
        for L in lines:
            en, zh, pause = L[:3]; o = who(L); f = CACHE / key(en, o); d = json.loads(f.with_suffix('.json').read_text('utf8')); a, _ = sf.read(f.with_suffix('.wav')); E, Z = en.split(' | '), zh.split(' | '); assert len(E) == len(Z), en; clips.append((t, a * o.get('gain', 1.))); st = d['starts'] + [d['dur']]
            s['lines'].append(dict(start=t, end=t + d['dur'], who=o.get('who', ''), words=[(w, t + p, t + q) for w, p, q in d['words']], caps=[dict(en=E[i], zh=Z[i], start=t + st[i] - (.06 if i else .1), end=t + st[i + 1] - (.06 if i < len(E) - 1 else -.25)) for i in range(len(E))])); t += d['dur'] + pause
        t += tail; s['end'] = t; shots.append(s)
    caps = [q for s in shots for l in s['lines'] for q in l['caps']]
    for q, r in zip(caps, caps[1:]): q['end'] = min(q['end'], r['start'])
    t = np.ceil(t * 30) / 30; shots[-1]['end'] = t; out = np.zeros(int((t + 1) * SR))
    for st, a in clips: b = resample_poly(a, 2, 1); i = int(st * SR); out[i:i + len(b)] += b
    sf.write(HERE / 'build/voice.wav', out, SR, subtype='PCM_24'); (HERE / 'build/timeline.json').write_text(json.dumps(dict(duration=t, shots=shots), ensure_ascii=False, indent=1), 'utf8')
    fast = [(round(len(q['zh']) / (q['end'] - q['start']), 1), q['zh']) for q in caps if len(q['zh']) / (q['end'] - q['start']) > 8.5]; print(f'{t:.1f} s ({int(t // 60)}:{t % 60:04.1f}), {len(caps)} captions; too fast to read: {fast}'); print('  '.join(f"{s['id']} {s['start']:.1f}+{s['end'] - s['start']:.1f}" for s in shots))
if __name__ == '__main__':
    CACHE.mkdir(parents=True, exist_ok=True); todo = list({key(L[0], who(L)): (L[0], who(L)) for _, _, X, _ in SHOTS for L in X if not (CACHE / key(L[0], who(L))).with_suffix('.json').exists()}.values())
    if todo and sys.argv[1:] != ['lay']:
        with ProcessPoolExecutor(min(int(os.environ.get('VOICES', 4)), len(todo))) as ex: list(ex.map(speak, todo))
    lay()
