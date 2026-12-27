"""The sound of an edition: python tools/hn-weather/score.py 2026-12/hn-2026-11-video writes build/mix.wav (48 kHz stereo).

A small bossa nova band plays the weather. A storm blows it off course: time and tuning sway, wind and thunder take
over, and afterwards the band finds its place again. The edition's sound.py says which mood each shot has (MUSIC) and
which noises belong to it (effects). The tunes are original; a sound font plays them.
"""
import importlib.util, json, math, re, subprocess, sys
from pathlib import Path
import numpy as np, soundfile as sf
from scipy.ndimage import maximum_filter1d, uniform_filter1d
from scipy.signal import butter, fftconvolve, sosfilt, sosfiltfilt
HERE = Path(__file__).resolve().parent; SR = 48000; sys.path.insert(0, str(HERE))
N = {k: i for i, k in enumerate(('C', 'C#', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'Ab', 'A', 'Bb', 'B'))} | {'Db': 1, 'D#': 3, 'Gb': 6, 'G#': 8, 'A#': 10}
def midi(s): m = re.match(r'([A-G][b#]?)(\d)', s); return N[m[1]] + 12 * int(m[2]) + 12
CH = {'': (0, 4, 7), '6': (0, 4, 7, 9), 'M7': (0, 4, 7, 11), '7': (0, 4, 7, 10), 'm7': (0, 3, 7, 10), 'm6': (0, 3, 7, 9), 'm': (0, 3, 7)}
def chord(s): m = re.match(r'([A-G][b#]?)(.*)', s); return N[m[1]], CH[m[2]]
# instrument: channel, bank, program, pan
BAND = dict(flute=(0, 0, 73, 52), ep=(1, 0, 4, 76), guit=(2, 0, 24, 40), bass=(3, 0, 32, 64), vibes=(4, 0, 11, 84), clar=(5, 0, 71, 46), strs=(6, 0, 48, 64), pizz=(7, 0, 45, 54), kit=(9, 128, 40, 64), horn=(10, 0, 60, 60), whistle=(11, 0, 78, 70))
EV, DRIFT = [], []                                       # (time, instrument, key, velocity, length); stretches where the band sways
def note(t, ins, k, v, d): EV.append((t, ins, midi(k) if isinstance(k, str) else int(k), int(max(1, min(127, v))), d))

# C5 lasts one beat, C5.5 a half, C5.1.5 one and a half, r is a rest. Bars are parted by |; a comma parts a bar's chords.
TUNES = dict(
    fair=('G4.1.5 E5.2.5|D5.1.5 B4.1.5 r|A4.1.5 C5.5 E5 G5|F#5.3 r|F5.1.5 D5.2.5|E5.1.5 C5.1.5 A4|D5.1.5 E5.5 F5 B4|C5.3 r', 'CM7 Em7 Am7 D7 Dm7 CM7,Am7 Dm7,G7 C6'),
    breeze=('E5.1.5 D5.5 E5 C5|A4.3 r|D5.1.5 C5.5 D5 B4|G4.3 r|C5.1.5 B4.5 C5 E5|A5.2 G5.2|F5.1.5 E5.5 D5 B4|C5.3 r', 'FM7 Dm7 G7 CM7 Am7 Dm7 G7 C6'),
    grey=('E4.1.5 A4.2.5|G4.1.5 E4.1.5 r|F4.1.5 A4.5 C5 D5|B4.3 r|A4.1.5 D5.2.5|C5.1.5 A4.1.5 r|B4.1.5 C5.5 B4 G#4|A4.3 r', 'Am7 Em7 FM7 E7 Dm7 Am7 E7 Am6'))
# mood: tunes in turn, lead instruments (name, octave, louder), beats a minute, how loud, who plays along
MOODS = dict(
    title=(('fair',), (('flute', 0, 0), ('vibes', 0, -10), ('strs', 0, -26)), 138, 92, 'guit ep bass kit'),
    sun=(('fair', 'breeze'), (('flute', 0, 0),), 130, 72, 'guit bass kit ep'),
    vibes=(('breeze', 'fair'), (('vibes', 0, 4),), 124, 68, 'guit bass kit'),
    soft=(('breeze',), (('guit', 0, 6),), 112, 54, 'ep bass'),
    grey=(('grey',), (('clar', 0, 0),), 116, 64, 'guit bass kit'),
    sneak=(('grey',), (('pizz', 0, 8),), 108, 62, 'bass kit'),
    pad=(('grey',), (), 92, 50, 'ep bass'),
    storm=(('grey',), (('clar', 1, 0), ('flute', 0, -6)), 126, 74, 'guit bass kit ep'),
    off=((), (), 100, 0, ''))
RIM = (0., 1.5, 3., 5., 6.5)                             # the two-bar pattern of a bossa nova


def parse(s):
    out = []
    for tok in s.replace('|', ' ').split(): m = re.match(r'(r|[A-G][b#]?\d)(?:\.(.+))?$', tok); out.append((m[1], 1. if not m[2] else .5 if m[2] == '5' else float(m[2])))
    return out
def segments(shots, music):
    """The film's moods in order as (start, end, mood, key); one mood in one key goes on over a cut."""
    marks = [(a + u, mood, tr) for i, a, _ in shots for u, mood, tr in music[i]]; out = []
    for (a, mood, tr), b in zip(marks, [m[0] for m in marks[1:]] + [shots[-1][2]]):
        if out and out[-1][2:] == (mood, tr): out[-1] = (out[-1][0], b, mood, tr)
        else: out.append((a, b, mood, tr))
    return out
def play_mood(mood, t0, t1, tr=0):
    names, lead, bpm, v, who = MOODS[mood]; who = who.split()
    if mood == 'storm': DRIFT.append((t0, t1))
    if not names: return
    bars = max(1, round((t1 - t0) * bpm / 240)); beat = (t1 - t0) / bars / 4                             # ends on a bar line
    for n in range(0, bars, 8):
        tune, cs = TUNES[names[n // 8 % len(names)]]; T = t0 + n * 4 * beat; b = 0.
        for k, d in parse(tune):
            t = T + b * beat
            if k != 'r' and t < t1 - .1: [note(t, ins, midi(k) + tr + 12 * o, v + dv + 5 * (b % 4 == 0), min(d * beat * .92, t1 - t)) for ins, o, dv in lead]
            b += d
        for i, bar in enumerate(cs.split()):
            if n + i < bars: _bar(T + i * 4 * beat, beat, bar.split(','), n + i, v - 12, tr, who)
def _bar(t, beat, q, i, v, tr, who):
    at = lambda x: chord(q[min(len(q) - 1, int(x * len(q) / 4))]); low = lambda r: 33 + (r + tr - 9) % 12
    if 'bass' in who:
        for x, up, d in ((0, 0, 1.4), (1.5, 7, .45), (2, 7, 1.4), (3.5, 0, .45)): r, _ = at(x); k = low(r) + up; note(t + x * beat, 'bass', k - 12 * (k > 47), v + 14 - 10 * (d < 1), d * beat * .95)
    hits = [x - 4 * (i % 2) for x in RIM if 4 * (i % 2) <= x < 4 * (i % 2) + 4]
    for ins, xs, d, dv in (('guit', hits, .8, 0), ('ep', (0,) if i % 2 else (0, 2.5), 1.6, -8)):
        if ins in who:
            for x in xs: r, ch = at(x); [note(t + x * beat + .006 * j, ins, k, v + dv, d * beat) for j, k in enumerate(sorted(52 + (r + tr + c - 4) % 12 for c in ch))]
    if 'kit' in who:
        [note(t + x * beat, 'kit', 37, v - 6, .1) for x in hits]; [note(t + x * beat / 2, 'kit', 42, v - 22 + 8 * (x % 2), .05) for x in range(8)]; [note(t + x * beat, 'kit', 36, v - 14, .1) for x in (0, 2)]
def sway(t):
    """How far off course the band is at t: 0 in fair weather, about 1 at the height of a storm."""
    for a, b in DRIFT:
        if a <= t <= b: return math.sin(math.pi * (t - a) / (b - a)) ** .6 * math.sin(2.3 * (t - a)) if a < t < b else 0.
    return 0.


def play(total):
    """Play all notes with the sound font; in a storm they come early or late and bend out of tune."""
    import tinysoundfont as tsf
    y = tsf.Synth(samplerate=SR); f = y.sfload(str(HERE / 'build/sf/MuseScore_General.sf3'))
    for c, bank, p, pan in BAND.values(): y.program_select(c, f, bank, p, bank == 128); y.control_change(c, 10, pan)
    ev = []
    for t, i, k, v, d in EV: c = BAND[i][0]; t = max(0, t + .075 * sway(t)); ev += [(t, 1, c, k, v), (t + max(.04, d), 0, c, k, 0)]
    for a, b in DRIFT: ev += [(t, 2, c, int(8192 + 1500 * sway(t) * (1 if c % 2 else -.8)), 0) for t in np.arange(a, b, .04) for c, bank, *_ in BAND.values() if bank == 0] + [(b, 2, c, 8192, 0) for c, *_ in BAND.values()]
    ev.sort(); out, n = [], 0
    for t, on, c, k, v in ev + [(total, 0, 0, 0, 0)]:
        m = min(int(t * SR), int(total * SR))
        while m > n: q = min(m - n, 48000); out.append(np.frombuffer(y.generate(q), 'f4').copy().reshape(-1, 2)); n += q
        y.pitchbend(c, k) if on == 2 else y.noteon(c, k, v) if on else y.noteoff(c, k)
    return np.concatenate(out)


# ---- noises, all made here
rng = np.random.default_rng(11); tt = lambda d: np.arange(int(d * SR)) / SR
def band(x, a, b, o=2): return sosfilt(butter(o, (a, b), 'band', fs=SR, output='sos'), x)
def hiss(d, a, b): return band(rng.normal(size=int(d * SR)), a, b)
def edge(t, d, a=.1, b=.3): return np.clip(np.minimum(t / a, (d - t) / b), 0, 1)
def thunk(f=70): t = tt(.35); return np.sin(2 * np.pi * (f * t + 14 * (1 - np.exp(-t * 40)))) * np.exp(-t * 16) + .5 * hiss(.35, 300, 2600) * np.exp(-t * 60)
def stamp(): t = tt(.35); return thunk(84) + .9 * hiss(.35, 900, 4200) * np.exp(-t * 90)
def pop(f=420): t = tt(.12); return np.sin(2 * np.pi * (f * t + f * 5.4 * t * t)) * np.exp(-t * 38) * np.minimum(1, t * 900)
def click(): t = tt(.05); return hiss(.05, 1600, 7000) * np.exp(-t * 130)
def paper(d=.28): t = tt(d); return hiss(d, 1200, 8000) * np.exp(-((t - d * .3) / (d * .2)) ** 2) * (.6 + .4 * np.sin(t * 190))
def whoosh(d=.6): t = tt(d); return hiss(d, 250, 2200) * np.sin(np.pi * t / d) ** 2
def ding(f=1760): t = tt(1.4); return sum(a * np.sin(2 * np.pi * f * m * t) * np.exp(-t * d) for a, m, d in ((.6, 1, 4), (.3, 2.76, 8), (.15, 5.4, 14)))
def creak(d=.9): t = tt(d); f = 230 + 90 * np.sin(2 * np.pi * 1.1 * t); return (np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * .22 + .2 * hiss(d, 400, 2500)) * (np.sin(2 * np.pi * 21 * t) > -.2) * np.sin(np.pi * t / d)
def button(up=False): t = tt(.12); return hiss(.12, 700, 5200) * np.exp(-t * 95) + (.9 if not up else .4) * np.sin(2 * np.pi * (180 if not up else 260) * t) * np.exp(-t * 48)
def rumble(d): t = tt(d); return (band(rng.normal(size=len(t)), 35, 240) * 2.2 + .5 * hiss(d, 400, 2600)) * edge(t, d, .7, .5) * (.8 + .2 * np.sin(t * 31))
def thunder(d=3.4):
    """A crack, then a long roll that comes and goes."""
    t = tt(d); r = band(rng.normal(size=len(t)), 32, 190) * 3.0; e = np.exp(-t * 1.15) * (.55 + .45 * np.interp(t, np.linspace(0, d, 26), rng.random(26))); k = hiss(d, 700, 6500) * np.exp(-t * 17) * (rng.random(len(t)) > .3); return r * e * np.minimum(1, t * 40) + .75 * k
def wind(d): t = tt(d); g = np.interp(t, np.arange(0, d + 1.2, .9), rng.random(len(np.arange(0, d + 1.2, .9)))); f = .5 + .5 * g; return (hiss(d, 180, 620) * f + hiss(d, 620, 1500) * f ** 3 * .8) * edge(t, d, 1.2, 1.5)
def rain(d): t = tt(d); return (hiss(d, 1800, 9000) * .5 + hiss(d, 900, 9000) * (rng.random(len(t)) > .996) * 4) * edge(t, d, .8, 1.2)
def ball(d):
    """A roulette ball that slows down and rattles into its place."""
    t = tt(d); ph = np.cumsum(26 * np.exp(-t * 1.05) + 2.2) / SR; return hiss(d, 1500, 6000) * np.exp(-(ph % 1) * 13) * edge(t, d, .05, .1)


def load(edition):
    from film import Film
    from steps import need
    need(edition, 'sound.py', 'build/voice.wav', 'sf/MuseScore_General.sf3'); f = Film(edition); spec = importlib.util.spec_from_file_location('sound', Path(edition) / 'sound.py'); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return f, m
def noises(f, sound, total):
    from film import pose
    buf = np.zeros((int((total + 4) * SR), 2))
    def put(t, x, g=.3, pan=0.):
        i = int(t * SR); a = (pan + 1) * math.pi / 4; n = min(len(x), len(buf) - i)
        if i >= 0 and n > 0: buf[i:i + n] += g * x[:n, None] * [math.cos(a), math.sin(a)]
    for a, b in zip(f.shots, f.shots[1:]):                                                                 # the longer the flight, the longer the sweep
        go = math.dist(pose(a, a.dur)['view'][:3:2], pose(b, b.dur)['view'][:3:2]); b.look.get('dusk') or put(b.start - .1, whoosh(.5 + min(1.8, go * .16)), .10 + min(.10, go * .012), .3 if b.look['cam'][0][1][0] > a.look['cam'][-1][1][0] else -.3)
    sound.effects(put, f); return buf[:round(total * SR)]


def main(edition):
    f, sound = load(edition); B = Path(edition) / 'build'; v, r = sf.read(B / 'voice.wav'); assert r == SR; total = f.total / 30; n = round(total * SR); v = np.pad(v, (0, max(0, n - len(v))))[:n]; v = sosfiltfilt(butter(2, 75, 'high', fs=SR, output='sos'), v)
    EV.clear(); DRIFT.clear(); music = {s.id: sound.MUSIC[s.id](s) if callable(sound.MUSIC[s.id]) else [(0., sound.MUSIC[s.id], 0)] for s in f.shots}
    for a, b, mood, tr in segments([(s.id, s.start, s.end) for s in f.shots], music): play_mood(mood, a + .05, b, tr)
    sound.extra(note, f); m = np.pad(play(total), ((0, 2), (0, 0)))[:n]; fx = noises(f, sound, total)
    t = tt(1.3); ir = rng.normal(size=(len(t), 2)) * np.exp(-t * 5.5)[:, None]; ir = sosfilt(butter(1, (250, 5200), 'band', fs=SR, output='sos'), ir, axis=0); ir /= np.sqrt((ir ** 2).sum(0)); room = lambda x, g: x + g * np.stack([fftconvolve(x[:, c], ir[:, c])[:n] for c in (0, 1)], 1)
    act = np.abs(v) > .012; k = int(.05 * SR); env = np.convolve(act.astype('f4'), np.ones(k) / k, 'same') > .02; sm = lambda x, s: sosfiltfilt(butter(1, 1 / s, 'low', fs=SR, output='sos'), x); duck = np.clip(sm(np.where(env, 1., 0.), .55) * 1.35, 0, 1)      # the band steps back while someone speaks
    m *= .056 / np.sqrt((m[np.abs(m).max(1) > .002] ** 2).mean()); w = room(m, .16) * (1.3 - .88 * duck)[:, None]; x = room(fx, .07) * (.90 - .42 * duck)[:, None]
    y = v[:, None] + w + x; y *= np.minimum(1, np.minimum(np.arange(n) / (.05 * SR), (n - np.arange(n)) / (.9 * SR)))[:, None]
    sf.write(B / 'premix.wav', y.astype('f4'), SR, subtype='FLOAT'); e = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(B / 'premix.wav'), '-af', 'ebur128', '-f', 'null', '-'], capture_output=True).stderr.decode(); I = float(e[e.rindex('Summary:'):].split('I:')[1].split()[0]); y *= 10 ** ((-16 - I) / 20)
    q = int(.004 * SR); gain = uniform_filter1d(np.minimum(1, .80 / np.maximum(maximum_filter1d(np.abs(y).max(1), 2 * q + 1), 1e-6)), 2 * q + 1); y *= gain[:, None]; (B / 'premix.wav').unlink()
    sf.write(B / 'mix.wav', y, SR, subtype='PCM_24'); print(f'{len(EV)} notes, {I:.1f} LUFS before gain, peak {np.abs(y).max():.2f}, least gain {gain.min():.2f}'); R = lambda z: 20 * np.log10(np.sqrt((z ** 2).mean()) + 1e-6) if len(z) else -99
    for s in f.shots: i, j = int(s.start * SR), int(s.end * SR); a = act[i:j]; print(f'{s.id:12} voice {R(v[i:j][a]):6.1f}  music under it {R(w[i:j][a]):6.1f}  noises under it {R(x[i:j][a]):6.1f}  bed alone {R((w + x)[i:j][~a]):6.1f}')


if __name__ == '__main__': main(sys.argv[1])
