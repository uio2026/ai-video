"""The narration recognised from the full mix: python check_sound.py [file]. score.py prints the levels."""
import json, re, subprocess, sys, difflib
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from script import SHOTS
N = lambda t: re.sub(r"[^a-z ]", '', t.lower().replace('-', ' ').replace('’', '')).split()
def hear(a):
    """Recognise one stretch of the film, whole shots at a time."""
    from faster_whisper import WhisperModel
    path, t0, t1 = a; pcm = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t0), '-t', str(t1 - t0), '-i', path, '-vn', '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return ' '.join(x.text for x in WhisperModel('small.en', compute_type='int8', cpu_threads=3).transcribe(np.frombuffer(pcm, 'f4').copy(), beam_size=1)[0])
def words():
    S = json.load(open('build/timeline.json', encoding='utf8'))['shots']; path = sys.argv[1] if len(sys.argv) > 1 else 'build/mix.wav'; cuts = [S[i]['start'] for i in range(0, len(S), 6)] + [S[-1]['end']]
    with ProcessPoolExecutor(2) as ex: got = N(' '.join(ex.map(hear, [(path, a, b) for a, b in zip(cuts, cuts[1:])])))
    want = N(' '.join(en.replace('|', ' ') for _, _, L, _ in SHOTS for en, _, _ in L)); q = difflib.SequenceMatcher(None, want, got, autojunk=False); print(f'{sum(b.size for b in q.get_matching_blocks()) / len(want):.1%} of the words recognised')
    for op, a, b, c, d in q.get_opcodes():
        if op != 'equal': print(op, want[a:b], '->', got[c:d])
if __name__ == '__main__': words()
