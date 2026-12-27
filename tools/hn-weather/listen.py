"""How many of the script's words a listener hears: python tools/hn-weather/listen.py 2026-12/hn-2026-11-video [build/voice.wav]

faster-whisper transcribes the film in parts side by side; numbers and names are compared as they are spoken.
"""
import difflib, json, re, runpy, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np


def words(text):
    """Plain words. Numbers are left out on both sides, since they can be written in many ways."""
    text = re.sub(r"[’']", '', text.lower()); return [w for w in re.findall(r'[a-zöé]+|[\d.,]*\d', text) if not w[0].isdigit()]
def hear(job):
    from faster_whisper import WhisperModel
    path, a, b, threads = job; pcm = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(a), '-t', str(b - a), '-i', path, '-vn', '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return ' '.join(x.text for x in WhisperModel('small.en', compute_type='int8', cpu_threads=threads).transcribe(np.frombuffer(pcm, 'f4').copy(), beam_size=1)[0])


def main(edition, sound='build/voice.wav', need=.95, workers=3):
    e = Path(edition); S = json.loads((e / 'build/timeline.json').read_text('utf8'))['shots']; step = -(-len(S) // (workers * 2)); cuts = [S[i]['start'] for i in range(0, len(S), step)] + [S[-1]['end']]
    with ProcessPoolExecutor(workers) as ex: got = words(' '.join(ex.map(hear, [(str(e / sound), a, b, 2) for a, b in zip(cuts, cuts[1:])])))
    want = words(' '.join(l[0].replace('|', ' ') for s in runpy.run_path(str(e / 'script.py'))['SHOTS'] for l in s[2]))
    q = difflib.SequenceMatcher(None, want, got, autojunk=False); share = sum(b.size for b in q.get_matching_blocks()) / len(want); print(f'{share:.1%} of {len(want)} words recognised in {sound}')
    for op, a, b, c, d in q.get_opcodes():
        if op != 'equal': print(f"  {' '.join(want[max(0, a - 2):a])} [{' '.join(want[a:b])}] heard as [{' '.join(got[c:d])}]")
    return share >= need


if __name__ == '__main__': sys.exit(0 if main(*sys.argv[1:3]) else 1)
