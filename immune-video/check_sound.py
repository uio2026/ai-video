"""Levels per shot, in dB: voice, music and effects as mixed, and the narration recognised from the full mix."""
import re, subprocess, sys, difflib
from concurrent.futures import ProcessPoolExecutor
import numpy as np, soundfile as sf, poster as I
from script import SHOTS
db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-7)
def levels():
    r = lambda n: sf.read(f'build/{n}.wav', always_2d=True)[0]; m, f, x = r('music'), r('fx'), r('mix')
    for s in I.shots(): a, b = int(s.start * 48000), int(s.end * 48000); print(f'{s.id:10} music {db(m[a:b]*1.55):6.1f}  fx {db(f[a:b]*.75):6.1f}  mix {db(x[a:b]):6.1f}  peak {np.abs(x[a:b]).max():.2f}')
N = lambda t: re.sub(r"[^a-z ]", '', t.lower().replace('-', ' ').replace('’', '')).split()
def hear(a):
    """Recognise one stretch of the film, whole shots at a time."""
    from faster_whisper import WhisperModel
    path, t0, t1 = a; pcm = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t0), '-t', str(t1 - t0), '-i', path, '-vn', '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return ' '.join(x.text for x in WhisperModel('small.en', compute_type='int8', cpu_threads=3).transcribe(np.frombuffer(pcm, 'f4').copy(), beam_size=1)[0])
def words():
    S = I.shots(); path = sys.argv[2] if len(sys.argv) > 2 else 'build/mix.wav'; cuts = [S[i].start for i in range(0, len(S), 9)] + [S[-1].end]
    with ProcessPoolExecutor(4) as ex: got = N(' '.join(ex.map(hear, [(path, a, b) for a, b in zip(cuts, cuts[1:])])))
    want = N(' '.join(en.replace('|', ' ') for _, _, L, _ in SHOTS for en, _, _ in L)); q = difflib.SequenceMatcher(None, want, got, autojunk=False); print(f'{sum(b.size for b in q.get_matching_blocks()) / len(want):.1%} of the words recognised')
    for op, a, b, c, d in q.get_opcodes():
        if op != 'equal': print(op, want[a:b], '->', got[c:d])
if __name__ == '__main__': {'levels': levels, 'words': words}[sys.argv[1]]()
