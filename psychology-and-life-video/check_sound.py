"""Listen to the finished film with Whisper and compare what it hears with the script. python check_sound.py [file]"""
import difflib, re, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from film import shots
from script import SHOTS
N = lambda t: re.sub(r'[^a-z0-9 ]', '', t.lower().replace('-', ' ').replace('’', '').replace("'", '')).split()
def hear(a):
    """Recognise one stretch of the film, whole shots at a time."""
    from faster_whisper import WhisperModel
    path, t0, t1 = a; pcm = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t0), '-t', str(t1 - t0), '-i', path, '-vn', '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return ' '.join(x.text for x in WhisperModel('small.en', compute_type='int8', cpu_threads=3).transcribe(np.frombuffer(pcm, 'f4').copy(), beam_size=1)[0])


if __name__ == '__main__':
    S = shots(); path = sys.argv[1] if len(sys.argv) > 1 else 'build/mix.wav'; cuts = [S[i].start for i in range(0, len(S), 3)] + [S[-1].end]
    with ProcessPoolExecutor(3) as ex: got = N(' '.join(ex.map(hear, [(path, a, b) for a, b in zip(cuts, cuts[1:])])))
    want = N(' '.join(en.replace('|', ' ') for _, _, L, _ in SHOTS for _, en, _, _ in L)); q = difflib.SequenceMatcher(None, want, got, autojunk=False); print(f'{sum(b.size for b in q.get_matching_blocks()) / len(want):.1%} of {len(want)} words recognised')
    for op, a, b, c, d in q.get_opcodes():
        if op != 'equal': print(op, want[a:b], '->', got[c:d])
