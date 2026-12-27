"""mā, má, mǎ, mà. Alone, one syllable is too little for the speech model, so the narrator says each of them twelve times at the end of
three short sentences. The take whose melody is clearest is cut out, and the four are put in front of the rest of the line. voice.py calls this."""
import json, sys
import numpy as np, soundfile as sf
from voice import V, CAST, LANGUAGE, model, file, lines
WORDS, CARRIERS, REST, TAKES = '妈麻马骂', ('下面这个字念，{}。', '听好了：{}。', '我说的是：{}。'), '同一个音，四道不同的坡。', 4
SHAPE = {'妈': ((0, 3.2), (.5, 3.2), (1, 3.)), '麻': ((0, -2.), (.35, -2.2), (1, 4.)), '马': ((0, -2.), (.55, -6.), (1, -3.)), '骂': ((0, 5.5), (.3, 4.), (1, -5.))}      # semitones round the middle of the voice
def line(): return next(L for L in lines() if L[0].startswith('妈，麻，马，骂'))
def record():
    """In the Python of the speech models."""
    import torch
    m = model('Base'); p = m.create_voice_clone_prompt(ref_audio=str(V / 'ref-n.wav'), ref_text=CAST['n'][1])[0]
    for k, (t, c) in enumerate([(q.format(w), f'{w}-{j}') for j, q in enumerate(CARRIERS) for w in WORDS] + [(REST, 'rest')]):
        if (V / (f'four-{c}-{TAKES - 1}.wav' if c == 'rest' else f'four-{c}{TAKES - 1}.wav')).exists(): continue
        torch.manual_seed(300 + k); w, sr = m.generate_voice_clone(text=[t] * TAKES, language=[LANGUAGE] * TAKES, voice_clone_prompt=[p] * TAKES, max_new_tokens=90); [sf.write(V / (f'four-{c}-{i}.wav' if c == 'rest' else f'four-{c}{i}.wav'), np.asarray(x, 'f4'), sr) for i, x in enumerate(w)]; print(c, flush=True)
def contour(x, sr):
    o = []
    for i in range(0, len(x) - int(.05 * sr), sr // 100):
        w = x[i:i + int(.025 * sr)]; c = np.array([(w * x[i + l:i + l + len(w)]).sum() / (np.sqrt((w ** 2).sum() * (x[i + l:i + l + len(w)] ** 2).sum()) + 1e-7) for l in range(sr // 480, min(sr // 90, len(x) - i - len(w)))])
        if not len(c): break
        j = int(np.argmax(c > .92 * c.max())); j = j + int(np.argmax(c[j:j + 14])); o.append(sr / (j + sr // 480) if c.max() > .6 and np.sqrt((w ** 2).mean()) > .015 else np.nan)
    return np.array(o)
def last(x, sr):
    """What comes after the last pause."""
    e = np.convolve(np.abs(x), np.ones(sr // 100) / (sr // 100), 'same') > .012; b = len(x) - int(np.argmax(e[::-1])); q = b; gap = 0
    while q > 0 and gap < int(.07 * sr): q -= 1; gap = 0 if e[q] else gap + 1
    return x[max(q + gap - int(.02 * sr), 0):b + int(.06 * sr)]
def splice():
    f = file(line()); T = {}; mid = np.nanmedian(np.concatenate([contour(*(lambda q: (q[0], q[1]))(sf.read(f))) for w in WORDS for f in sorted(V.glob(f'four-{w}-*.wav'))])); out, words, t = [], [], 0.
    for w in WORDS:
        best = None
        for g in sorted(V.glob(f'four-{w}-*.wav')):
            i = g.stem[-2:]; x, sr = sf.read(g); s = last(x, sr); c = contour(s, sr); k = np.flatnonzero(~np.isnan(c))
            if len(k) < 9 or not .14 < len(s) / sr < .95: print(w, i, 'no', round(len(s) / sr, 2)); continue
            c = 12 * np.log2(np.interp(np.linspace(k[0], k[-1], 21), k, c[k]) / mid); m = np.interp(np.linspace(0, 1, 21), *zip(*SHAPE[w])); q = float(np.sqrt(((c - m)[1:-1] ** 2).mean())) + (.4 * abs(c[-2] - c[1]) if w == '妈' else 0.); print(w, i, f'{len(s) / sr:.2f} s, {c[1]:+.1f} {c[10]:+.1f} {c[-2]:+.1f}, off by {q:.1f}'); best = min(best or (1e9,), (q, i, s), key=lambda v: v[0])
        x = best[2]; x = x / np.sqrt((x[np.abs(x) > .01] ** 2).mean()) * .09; x = x * np.clip(np.arange(len(x)) / (.006 * sr), 0, 1) * np.clip(np.arange(len(x))[::-1] / (.03 * sr), 0, 1); words.append((w, t, t + len(x) / sr)); out += [x, np.zeros(int(.34 * sr))]; t += len(x) / sr + int(.34 * sr) / sr
    from voice import hear, toks, norm
    import difflib
    best = None
    for i in range(TAKES): x, sr = sf.read(V / f'four-rest-{i}.wav'); h = [w for w in hear(x, sr)]; r = difflib.SequenceMatcher(None, toks(REST), [norm(q) for w in h for q in toks(w.word)]).ratio(); print('rest', i, round(r, 2)); best = max(best or (-1,), (r, -i, x), key=lambda v: v[:2])
    x = best[2]; e = np.flatnonzero(np.abs(x) > .012); x = x[max(e[0] - 400, 0):e[-1] + 1500]; x = x / np.sqrt((x[np.abs(x) > .01] ** 2).mean()) * .09; out += [np.zeros(int(.30 * sr)), x]; t += int(.30 * sr) / sr; C = toks(REST); d = len(x) / sr; words += [(c, t + d * i / len(C), t + d * (i + .9) / len(C)) for i, c in enumerate(C)]; sf.write(f, np.concatenate(out).astype('f4'), sr); f.with_suffix('.json').write_text(json.dumps(dict(words=words, heard=1.)), 'utf8'); print('four tones:', f.name, round(t + d, 2), 's')
if __name__ == '__main__': record() if sys.argv[1:] == ['record'] else splice()
