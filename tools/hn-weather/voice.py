"""Speak every line with Kokoro and lay the film out in time: python tools/hn-weather/voice.py hn-2026-11-video

Writes build/voice.wav (48 kHz mono) and build/timeline.json in the edition: shots, lines, words and captions in
seconds. Lines are cached in build/voice by text, so only changed lines are spoken again.
The forecaster is the same in every edition: af_heart, a woman (coin flip of December 2026).
"""
import hashlib, json, re, runpy, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np, soundfile as sf
SR, VOICE, SPEED = 48000, 'af_heart', .97
_pipe = None


def spoken(en, say):
    """The text for the voice, with pronunciations from SAY; names may hold digits, dots and accents."""
    keys = sorted(say, key=len, reverse=True)
    if not keys: return en
    return re.sub(r"(?<![\w])(" + '|'.join(map(re.escape, keys)) + r")(?![\w])", lambda m: say[m[0]], en)
def key(text): return hashlib.sha1(f'{VOICE}{SPEED}{text}'.encode()).hexdigest()[:16]


def speak(job):
    global _pipe
    en, say, cache = job; text = spoken(en.replace(' | ', ' '), say); f = Path(cache) / key(text + str(en.count(' | ')))
    if f.with_suffix('.json').exists(): return
    if _pipe is None:
        import torch; torch.set_num_threads(2)
        from kokoro import KPipeline
        _pipe = KPipeline(lang_code='a', repo_id='hexgrad/Kokoro-82M')
    phrases = en.split(' | '); audio, toks, off = [], [], 0.
    for r in _pipe(text, voice=VOICE, speed=SPEED):
        x = r.audio.numpy(); at = lambda s: None if s is None else s + off
        toks += [(k.text, at(k.start_ts), at(k.end_ts)) for k in r.tokens]; audio.append(x); off += len(x) / 24000
    x = np.concatenate(audio); loud = np.abs(x) > .008          # trim the silence Kokoro leaves at both ends
    i = max(0, np.argmax(loud) - 700); j = len(x) - max(0, np.argmax(loud[::-1]) - 1900); x = x[i:j]; cut = i / 24000
    letters = lambda s: len(re.sub(r'\s', '', s))
    ends = np.cumsum([letters(p) for p in phrases]); starts = [0.] + [None] * (len(phrases) - 1); words, n = [], 0
    for tx, s, e in toks:                                       # match tokens to phrases by counting letters
        k = int(np.searchsorted(ends, n, side='right'))
        if s is not None and re.search(r'\w', tx):
            words.append((tx, round(max(0, s - cut), 3), round((e or s) - cut, 3)))
            if k < len(starts) and starts[k] is None: starts[k] = max(0, s - cut)
        n += letters(tx)
    assert None not in starts, (en, toks)
    sf.write(f.with_suffix('.wav'), x, 24000); f.with_suffix('.json').write_text(json.dumps(dict(starts=starts, words=words, dur=len(x) / 24000)), 'utf8')


def layout(shots, clips):
    """Place every clip in time; returns the timeline and [(start, line)] for the mix."""
    t, out, at = 0., [], []
    for sid, lead, lines, tail in shots:
        s = dict(id=sid, start=t, lines=[]); t += lead
        for en, zh, pause, _ in lines:
            d = clips[en]; E, Z, st = en.split(' | '), zh.split(' | '), d['starts'] + [d['dur']]; at.append((t, en)); last = len(E) - 1
            s['lines'].append(dict(start=t, end=t + d['dur'], words=[(w, t + a, t + b) for w, a, b in d['words']],
                caps=[dict(en=E[i], zh=Z[i], start=t + st[i] - (.06 if i else .1), end=t + st[i + 1] - (.06 if i < last else -.25)) for i in range(len(E))]))
            t += d['dur'] + pause
        caps = [q for l in s['lines'] for q in l['caps']]
        for q, r in zip(caps, caps[1:]): q['end'] = min(q['end'], r['start'])
        t += tail; s['end'] = t; out.append(s)
    return dict(duration=t, shots=out), at


def main(edition, workers=2):
    from scipy.signal import resample_poly
    edition = Path(edition); cache = edition / 'build/voice'; cache.mkdir(parents=True, exist_ok=True)
    script = runpy.run_path(str(edition / 'script.py')); shots, say = script['SHOTS'], script['SAY']
    lines = [l[0] for s in shots for l in s[2]]
    file = lambda en: cache / key(spoken(en.replace(' | ', ' '), say) + str(en.count(' | ')))
    todo = [(en, say, str(cache)) for en in dict.fromkeys(lines) if not file(en).with_suffix('.json').exists()]
    if todo:
        with ProcessPoolExecutor(min(workers, len(todo))) as ex: list(ex.map(speak, todo, chunksize=4))
    tl, at = layout(shots, {en: json.loads(file(en).with_suffix('.json').read_text('utf8')) for en in lines})
    wav = {en: sf.read(file(en).with_suffix('.wav'))[0] for en in lines}
    loud = np.concatenate([a[np.abs(a) > .02] for a in wav.values()]); gain = .12 / np.sqrt((loud ** 2).mean())
    out = np.zeros(int((tl['duration'] + 1) * SR))
    for t, en in at: b = resample_poly(wav[en], 2, 1) * gain; i = int(t * SR); out[i:i + len(b)] += b
    sf.write(edition / 'build/voice.wav', out * .97 / max(.97, np.abs(out).max()), SR, subtype='PCM_24')
    (edition / 'build/timeline.json').write_text(json.dumps(tl, ensure_ascii=False, indent=1), 'utf8')
    print(f"{tl['duration']:.1f} s"); [print(f"{s['id']:12}{s['start']:7.1f}{s['end'] - s['start']:6.1f}") for s in tl['shots']]


if __name__ == '__main__': main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 2)
