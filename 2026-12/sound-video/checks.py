"""What only this film can check: that what the narrator claims about the film is true of the film."""
import inspect, re
import numpy as np, soundfile as sf
from look import HERE, SR, timeline
T = timeline()['by']; db = lambda x: 20 * np.log10(np.sqrt((np.asarray(x, 'f8') ** 2).mean()) + 1e-9)
def cues():
    """Every word that a scene waits for is really in its line."""
    from scenes import SCENES
    n = 0
    for k, f in SCENES.items():
        src, s = inspect.getsource(f), T[k]
        for m in re.finditer(r"s\.w\((\d+), '([^']+)'(?:, (\d))?\)", src): s.w(int(m[1]), m[2], int(m[3] or 0)); n += 1
        for m in re.finditer(r"s\.c\((\d+)(?:, (\d))?\)", src): s.c(int(m[1]), int(m[2] or 0)); n += 1
    return f'cues: {n} moments in the scenes are found in the script'
def mono(M):
    """"Up to now, this film has been in mono." Decoded from the finished film."""
    import subprocess as sp
    sw = T['two'].start + T['two'].c(1, 1); r = sp.run(['ffmpeg', '-v', 'error', '-t', str(sw + 6), '-i', M, '-vn', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True, check=True).stdout; x = np.frombuffer(r, 'f4').reshape(-1, 2); i = int((sw - .05) * 16000); j = int((sw + .4) * 16000)
    before, after = db(x[:i, 0] - x[:i, 1]) - db(x[:i].sum(1)), db(x[j:j + 64000, 0] - x[j:j + 64000, 1]) - db(x[j:j + 64000].sum(1)); assert before < -45 and after > -14, (before, after); return f'mono: for {sw / 60:.1f} minutes the two channels differ by {before:.0f} dB, then by {after:.0f} dB'
def voice12k():
    """"There's nothing in my voice above twelve thousand hertz." And below it there is."""
    x, _ = sf.read(HERE / 'build/voice.wav'); x = x[:len(x) // 4096 * 4096].reshape(-1, 4096); F = (np.abs(np.fft.rfft(x * np.hanning(4096), axis=1)) ** 2).mean(0); f = np.fft.rfftfreq(4096, 1 / SR); q = lambda a, b: 10 * np.log10(F[(f >= a) & (f < b)].mean() / F.max()); assert q(12050, 24000) < -85 and q(9000, 11500) > -60, (q(12050, 24000), q(9000, 11500)); return f'voice: {q(9000, 11500):.0f} dB just below 12,000 Hz, {q(12050, 24000):.0f} dB above'
def sums():
    """The numbers that are said and shown."""
    said = ' '.join(q['en'] for s in T.values() for l in s.lines for q in l['caps'])
    assert 3 * 245 * 60 == 3 * 294 * 50 == 44100 and 2 ** 16 == 65536 and 1860 + 148 == 2008 and 1927 + 66 == 1993 and round(44100 * 32 / 64000) == 22 and round(343 / 20) == 17 and round(343 / 20000 * 1000) == 17
    said = said.replace('’', "'"); assert round(.02 / 101325 * 1e7) == 2 and 45 < 44100 * 32 * 60 / 28800 / 60 < 55 and all(x in said for x in ('44,100', '65,536', '22,050', 'a hundred and forty-eight years', 'sixty-six years', 'two parts in ten million', 'seventeen metres'))
    return 'sums: 44,100 twice over, 65,536 steps, 148 and 66 years, two parts in ten million, 49 minutes for a minute'
def folding():
    """The note that lies: what is in the sound follows the fold that the picture draws."""
    from clips import ALIAS
    x, _ = sf.read(HERE / 'build/clips/alias.wav'); bad = []
    for p in (.1, .25, .4, .6, .75, .9): i = int(p * len(x)); s = x[i - 2048:i + 2048] * np.hanning(4096); f = np.argmax(np.abs(np.fft.rfft(s, 32768))) * SR / 32768; g = ALIAS[0] + (ALIAS[1] - ALIAS[0]) * p; w = g if g < 4000 else 8000 - g; bad.append(abs(f - w))
    assert max(bad) < 60, bad; return f'folding: the sampled note is where it is drawn, to {max(bad):.0f} Hz'
def busy(t):
    """The television picture made of numbers is new four times a second, as it should be."""
    s = T['disc']; return s.start + s.c(1) < t < s.start + s.c(4) + .5
def cuts():
    """Moments inside a shot at which the picture is meant to change at once."""
    return [s.start + (l['caps'][0]['start'] if l['caps'] else l['start']) - s.start + d for s in timeline()['S'] for l in s.lines for d in (-.4, -.3, -.2, -.1, 0, .1)] + [s.start + d for s in timeline()['S'] for d in (.5, .6, .7)]
