"""The voices. Each is designed from a written description (nobody real is copied), then used again for every line.
python voice.py cast | takes [line ...] | pick | all"""
import sys, json, re, gc, pathlib
import numpy as np, soundfile as sf
from script import LINES, BY, captions
HERE = pathlib.Path(__file__).resolve().parent; V = HERE / 'build/voice'; MD = HERE / 'build/models'
SR = 48000; FPS = 24

WHO = dict(
    otis='A man in his early forties with a warm, soft baritone voice and a gentle London accent. Kind, a little shy, slightly breathless. Natural film acting, conversational, close to the microphone.',
    maud='A woman in her late sixties with a low, dry, slightly gravelly voice and a Northern English accent. Deadpan, unhurried, tired but not unkind, like somebody who has worked behind the same counter for thirty years. Natural film acting, understated.',
    booth='A woman of about forty with a smooth mezzo voice of medium pitch, the recorded announcer of an airline in the nineteen seventies. Cheerful, smiling, crisp and musical, a little too friendly, polished British accent. An adult voice, never squeaky.',
    mina='A nine-year-old girl with a clear, small, high child voice and a light London accent. Indignant and affectionate, natural.',
    lobster='A man in his fifties with a very deep, slow, resonant bass voice and an educated English accent. Weary, dignified, melancholy, completely serious.',
    magician='A theatrical showman in his fifties with a rich rolling baritone and a grand English stage accent, suddenly deflated and confused.',
    sauna='A polite, stout elderly man with a light, high, slightly shivering tenor voice and a Scandinavian accent, puzzled and cold.',
    groom='A nervous young man in his twenties with a soft voice and a Nigerian English accent, anxious and puzzled.',
    lisbon='A lively woman in her thirties with a warm bright alto voice and a Caribbean English accent, bursting with joy and then confused.')
MOOD = {   # speaker: mood: (words of the reference take, how they are said)
    'otis': dict(plain=("Hello. Yes. I'm sorry to trouble you. I think there has been some kind of mistake, and I wasn't sure who I should ask.", 'polite, puzzled, quiet'),
                 low=("I didn't know. Nobody told me. I just kept thinking about her face, and what she would say.", 'very quiet, tender, hushed, almost a whisper, moved'),
                 joy=("Oh, that's wonderful! It's her birthday, you know. She'll be so happy. I can't wait to see her!", 'joyful, excited, louder, smiling')),
    'maud': dict(dry=("Good evening, sir. The form is on the counter. You'll find the pen next to it. There's no hurry.", 'flat, dry, bored, polite office routine'),
                 soft=("It was a long time ago. You get used to it, love. You do what you can, and then you put the kettle on.", 'quiet, gentle, sincere, a little fond')),
    'booth': dict(bright=("Welcome to Elsewhere! We are delighted to have you with us today. Please step inside and mind the door!", 'cheerful and smiling, in a comfortable medium pitch')),
    'mina': dict(plain=("I've been waiting and waiting. You said three days and I counted all of them, every single one.", 'indignant and delighted')),
    'lobster': dict(plain=("It was supposed to be one evening. I had a taxi booked for midnight. One adapts, I find.", 'very deep, slow, weary, dignified'))}
HOW = {l[0]: l[4] for l in LINES}
LOW = {'whoami', 'wish', 'wish2', 'warm', 'whyme', 'nosound', 'iknow', 'prac3', 'takesme', 'theSea', 'slice', 'page41', 'turn'}
JOY = {'prac2', 'birthd', 'moon'}
SOFT = {'nosound', 'thirty', 'polite', 'million', 'pract', 'allof', 'good', 'yes2', 'once', 'seaside'}
PITCH = dict(otis=(85, 165), maud=(130, 215), booth=(185, 310), mina=(215, 380), lobster=(60, 115))
who = lambda i: 'otis' if BY[i]['who'] == 'otis2' else BY[i]['who']


def mood(i):
    w = who(i)
    if w == 'otis': return 'low' if i in LOW else 'joy' if i in JOY else 'plain'
    if w == 'maud': return 'soft' if i in SOFT else 'dry'
    return {'booth': 'bright', 'mina': 'plain', 'lobster': 'plain'}.get(w)


_m = {}
def model(kind):
    import torch
    from qwen_tts import Qwen3TTSModel
    if kind not in _m: _m.clear(); gc.collect(); torch.set_num_threads(6); _m[kind] = Qwen3TTSModel.from_pretrained(str(MD / f'Qwen3-TTS-12Hz-1.7B-{kind}'), device_map='cpu', dtype=torch.float32)
    return _m[kind]


def design(text, instruct, seed, **k):
    import torch
    torch.manual_seed(seed); w, sr = model('VoiceDesign').generate_voice_design(text=text, language='English', instruct=instruct, max_new_tokens=int(40 + len(text) * 2.2), **k); return np.asarray(w[0], 'f4'), sr


def batch(kind, texts, seed, instructs=None, prompts=None):
    """Several lines at once, which a processor does much faster than one after the other."""
    import torch
    torch.manual_seed(seed); m = model(kind); k = dict(text=texts, language=['English'] * len(texts), max_new_tokens=int(40 + max(map(len, texts)) * 2.3))
    w, sr = m.generate_voice_design(instruct=instructs, **k) if kind == 'VoiceDesign' else m.generate_voice_clone(voice_clone_prompt=prompts, **k); return [np.asarray(x, 'f4') for x in w], sr


def f0(x, sr):
    """Median pitch and its spread in semitones, by autocorrelation of the voiced frames."""
    n = int(.04 * sr); h = int(.01 * sr); o = []; e0 = np.sqrt((x ** 2).mean()) * .5
    for i in range(0, len(x) - n * 2, h):
        s = x[i:i + n * 2]; 
        if np.sqrt((s ** 2).mean()) < e0: continue
        s = s - s.mean(); c = np.fft.irfft(np.abs(np.fft.rfft(s, n * 4)) ** 2)[:n]; a, b = int(sr / 450), int(sr / 55); k = a + int(np.argmax(c[a:b])); 
        if c[k] > .45 * c[0]: o.append(sr / k)
    if len(o) < 4: return 0., 0.
    o = np.array(o); m = np.median(o); return float(m), float(np.std(12 * np.log2(np.clip(o / m, .5, 2))))


_w = None
def hear(p):
    """What a recogniser hears, with the times of the words."""
    global _w
    if _w is None: from faster_whisper import WhisperModel; _w = WhisperModel('small.en', device='cpu', compute_type='int8', cpu_threads=8)
    s, _ = _w.transcribe(str(p), word_timestamps=True, beam_size=5, initial_prompt='Elsewhere. Otis, Mina, Maud. The receipt.'); return [w for q in s for w in q.words]


NUM = {'41': 'forty one', '31': 'thirty one', '7': 'seven', '2': 'two', '1': 'one', '3': 'three', '3rd': 'third', '11': 'eleven', '11000000': 'eleven million', "lamp": 'lamp'}
def plain(s): s = re.sub(r"[^a-z0-9 ]", '', s.lower().replace('-', ' ').replace(',000,000', ' million')); return ' '.join(NUM.get(w, w) for w in s.split()).split()
def match(a, b):
    from difflib import SequenceMatcher
    return SequenceMatcher(None, ''.join(plain(a)), ''.join(plain(b))).ratio()


def cast():
    """Several designs for each voice and mood. One main reference, then the moods that sound most like it."""
    V.mkdir(parents=True, exist_ok=True)
    todo = [(V / f'ref-{w}-{m}-{s}.wav', tx, f'{WHO[w]} Here: {how}.') for w, ms in MOOD.items() for m, (tx, how) in ms.items() for s in range(4 if m == list(ms)[0] else 5)]; run_(todo, 6, 100)


def run_(todo, size, seed, R=None):
    """Records what isn't there yet, lines of a similar length together. todo: (file, text, description or reference)."""
    import time
    todo = sorted([t for t in todo if not t[0].exists()], key=lambda t: len(t[1]))
    for k in range(0, len(todo), size):
        c = todo[k:k + size]; t0 = time.time(); tx = [t[1] for t in c]; xs, sr = batch('VoiceDesign', tx, seed + k, instructs=[t[2] for t in c]) if R is None else batch('Base', tx, seed + k, prompts=[R[t[2]] for t in c])
        for t, x in zip(c, xs): sf.write(t[0], x, sr)
        print(f'{k + len(c)}/{len(todo)}', c[0][0].stem, '..', c[-1][0].stem, f'{sum(map(len, xs)) / sr:.0f}s of speech in {time.time() - t0:.0f}s', flush=True)


def embed(paths):
    b = model('Base'); return [np.asarray(b.create_voice_clone_prompt(ref_audio=str(p), x_vector_only_mode=True)[0].ref_spk_embedding.float().cpu()).ravel() for p in paths]
cos = lambda a, b: float(a @ b / np.linalg.norm(a) / np.linalg.norm(b))


def refs():
    """Chooses the references: pitch in range, read back correctly, moods alike."""
    f = V / 'refs.json'; out = json.loads(f.read_text()) if f.exists() else {}
    for w, ms in MOOD.items():
        if w in out: continue
        c = []; lo, hi = PITCH[w]
        for m, (tx, _) in ms.items():
            for p in sorted(V.glob(f'ref-{w}-{m}-*.wav')): x, sr = sf.read(p); pi, sp = f0(x, sr); ok = match(' '.join(q.word for q in hear(p)), tx); c.append([m, p, pi, sp, ok])
        E = embed([q[1] for q in c]); best = None; main = list(ms)[0]
        for i, q in enumerate(c):
            if q[0] != main: continue
            pen = 0 if lo <= q[2] <= hi else .5; pick = {main: i}; sc = q[4] - pen + .015 * min(q[3], 4)
            for m in list(ms)[1:]: g = [(cos(E[i], E[j]) + .5 * r[4] - (0 if lo * .85 <= r[2] <= hi * 1.35 else .3), j) for j, r in enumerate(c) if r[0] == m]; z = max(g); pick[m] = z[1]; sc += z[0]
            if best is None or sc > best[0]: best = (sc, pick)
        out[w] = {m: dict(file=c[j][1].name, text=ms[m][0]) for m, j in best[1].items()}; print(w, f'{best[0]:.2f}', {m: (c[j][1].name, f'{c[j][2]:.0f} Hz', f'heard {c[j][4]:.2f}', f'like main {cos(E[j], E[best[1][main]]):.2f}') for m, j in best[1].items()}, flush=True)
    f.write_text(json.dumps(out, indent=1)); return out


def takes(ids=None, n=4):
    """Every line several times: with its voice from the reference, or designed on the spot for people with one line."""
    ids = [i for i in (ids or [l[0] for l in LINES]) if i == 'arr1' or not i.startswith('arr')]; R = refs(); f = lambda i, s: V / f'take-{i}-{s}.wav'
    if any(who(i) in MOOD and not f(i, s).exists() for i in ids for s in range(n)):
        b = model('Base'); P = {(w, m): b.create_voice_clone_prompt(ref_audio=str(V / r['file']), ref_text=r['text'])[0] for w, ms in R.items() for m, r in ms.items()}
        run_([(f(i, s), BY[i]['say'], (who(i), mood(i))) for s in range(n) for i in ids if who(i) in MOOD], 8, 1000, P)
    T_ = []
    for i in ids:
        if who(i) in MOOD: continue
        ws = [who(i)] if who(i) != 'staff' else ['magician', 'groom', 'lisbon', 'sauna']
        T_ += [(f(i, s), BY[i]['say'], f'{WHO[ws[s % len(ws)]]} Here: {HOW[i]}.' if who(i) != 'staff' else f'{WHO[ws[s % len(ws)]].split(",")[0]}. A tired, friendly greeting to a colleague.') for s in range(n)]
    run_(T_, 6, 300)


def trim(x, sr, a=.03, b=.10):
    e = np.sqrt(np.convolve(x ** 2, np.ones(int(.01 * sr)) / (.01 * sr), 'same')); k = np.where(e > max(e.max() * .025, .0016))[0]
    if not len(k): return x
    x = x[max(k[0] - int(a * sr), 0):k[-1] + int(b * sr)].copy(); n = int(.012 * sr); x[:n] *= np.linspace(0, 1, n); m = int(.05 * sr); x[-m:] *= np.linspace(1, 0, m); return x


def lips(x, sr):
    """Open, wide and round for every picture, from loudness and from where the energy sits."""
    n = int(np.ceil(len(x) / sr * FPS)); o = []; e = []
    for i in range(n):
        s = x[max(int((i / FPS - .012) * sr), 0):int((i / FPS + .050) * sr)]
        if len(s) < 64: e.append(0); o.append((0, 0)); continue
        s = s * np.hanning(len(s)); F = np.abs(np.fft.rfft(s, 4096)) ** 2; f = np.fft.rfftfreq(4096, 1 / sr); lo = F[(f > 200) & (f < 1000)].sum(); mid = F[(f > 1000) & (f < 3200)].sum(); hi = F[f > 4200].sum(); e.append(np.sqrt((s ** 2).mean())); o.append((np.log10((mid + 1e-12) / (lo + 1e-12)), hi / (lo + mid + hi + 1e-12)))
    e = np.array(e); r = np.percentile(e, 92) + 1e-9; w = np.array([q[0] for q in o]); v = e > .15 * r; w = (w - np.median(w[v])) / (np.std(w[v]) + 1e-6) if v.sum() > 3 else w * 0; out = []
    for i in range(n): op = np.clip((e[i] / r) ** .8 * 1.05 - .06, 0, 1.1); sib = o[i][1] > .35; out.append((round(float(op * (.25 if sib else 1)), 3), round(float(np.clip(w[i] * .7 + (.8 if sib else 0), -1, 1)), 3), round(float(np.clip(-w[i] * .55 - .1, 0, .9)), 3)))
    return out


def pick():
    """The best take of each line: understood word for word, like its voice, alive, and not rushed."""
    import librosa, pyloudnorm
    R = refs(); allp = {i: sorted(V.glob(f'take-{i}-*.wav')) for i in BY}; E = {}
    for w in MOOD: E[w] = embed([V / R[w][m]['file'] for m in R[w]])
    force = json.loads((HERE / 'takes.json').read_text()) if (HERE / 'takes.json').exists() else {}; out = {}; log = []
    for i in BY:
        src = 'arr1' if i.startswith('arr') else i; c = []
        if i.startswith('arr') and i != 'arr1': continue
        ps = allp[src]; em = embed(ps) if who(i) in MOOD else [None] * len(ps)
        for p, z in zip(ps, em):
            x, sr = sf.read(p); y = trim(x, sr); W = hear(p); h = ' '.join(q.word for q in W); a = match(h, BY[i]['say']) if i not in ('birthd', 'lisbon') else .5 + .5 * match(h, BY[i]['say']); pi, sp = f0(y, sr); sim = max(cos(z, q) for q in E[who(i)]) if z is not None else .8; d = len(y) / sr; rate = d / max(len(BY[i]['say'].split()), 1); slow = -abs(np.log(rate / .36)) * .12; score = 2.2 * a + 1.2 * sim + .03 * min(sp, 5) + slow - (.4 if d > 1.2 + .75 * len(BY[i]['say'].split()) else 0); c.append((score, p, y, sr, W, h, a, sim, pi, sp, d))
        k = max(range(len(c)), key=lambda j: c[j][0]) if i not in force else [q[1].name for q in c].index(f'take-{i}-{force[i]}.wav'); q = c[k]; y = librosa.resample(q[2], orig_sr=q[3], target_sr=SR); z = np.tile(y, int(np.ceil(1. * SR / len(y)))) if len(y) < SR else y; y = y * 10 ** ((-20 - pyloudnorm.Meter(SR).integrated_loudness(z)) / 20)
        off = 0
        if i == 'evening':          # everybody at once
            ys = [librosa.resample(r[2], orig_sr=r[3], target_sr=SR) for r in c[:4]]; n = max(len(u) for u in ys) + int(.35 * SR); y = np.zeros(n)
            for j, u in enumerate(ys): a0 = int((0, .11, .19, .31)[j] * SR); y[a0:a0 + len(u)] += u / (np.sqrt((u ** 2).mean()) + 1e-6) * .06
        y = y / max(np.abs(y).max() / .9, 1); cuts = []; caps = captions(i)
        if len(caps) > 1:            # where the next caption starts: the pause nearest to the word that begins it
            tot = [len(plain(e)) for e, _ in caps]; ws = [w for w in q[4]]; t0 = (len(q[2]) and 0); xs = sf.read(q[1])[0]; lead = _lead(xs, q[3])
            for j in range(1, len(caps)): n = sum(tot[:j]); s = ws[min(n, len(ws) - 1)].start - lead; e = ws[min(n, len(ws)) - 1].end - lead; cuts.append(round(float(np.clip(quiet(y, e - .15, s + .15), .2, len(y) / SR - .2)), 3))
        sf.write(V / f'{i}.wav', y, SR); out[i] = dict(dur=round(len(y) / SR, 3), lips=lips(y, SR), cuts=cuts, take=q[1].name); log.append(f'{i:9} {q[1].name:22} heard {q[6]:.2f} like {q[7]:.2f} pitch {q[8]:4.0f} +-{q[9]:.1f} {q[10]:4.1f}s  "{q[5].strip()}"' + ('' if q[6] > .93 else '   <<<')); print(log[-1], flush=True)
    for i in BY:
        if i.startswith('arr') and i != 'arr1': out[i] = out['arr1']; x, sr = sf.read(V / 'arr1.wav'); sf.write(V / f'{i}.wav', x, sr)
    (V / 'lines.json').write_text(json.dumps(out)); (V / 'takes.log').write_text('\n'.join(log), encoding='utf8')


def _lead(x, sr): e = np.sqrt(np.convolve(x ** 2, np.ones(int(.01 * sr)) / (.01 * sr), 'same')); k = np.where(e > max(e.max() * .025, .0016))[0]; return max(k[0] / sr - .03, 0) if len(k) else 0
def quiet(y, a, b):
    """The end of the quietest moment between a and b: a caption changes just before the next word."""
    a = max(a, 0); b = max(b, a + .06); n = int(.02 * SR); s = y[int(a * SR):int(b * SR)]
    if len(s) < n * 2: return a
    e = np.convolve(s ** 2, np.ones(n) / n, 'same'); return a + int(np.argmin(e)) / SR


if __name__ == '__main__':
    c = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if c in ('cast', 'all'): cast()
    if c in ('refs', 'all'): refs()
    if c in ('takes', 'all'): takes(sys.argv[2:] or None)
    if c in ('pick', 'all'): pick()
