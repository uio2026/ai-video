"""The narration recognised from the full mix, compared sign by sign with the script: python check_sound.py [file]"""
import difflib, json, re, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
N = lambda t: re.sub(r'[^\u4e00-\u9fff]', '', t)
def hear(a):
    from faster_whisper import WhisperModel
    path, t0, t1 = a; pcm = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t0), '-t', str(t1 - t0), '-i', path, '-vn', '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return ''.join(x.text for x in WhisperModel('small', compute_type='int8', cpu_threads=3).transcribe(np.frombuffer(pcm, 'f4').copy(), beam_size=2, language='zh', initial_prompt='以下是普通话的句子，简体字。')[0])
if __name__ == '__main__':
    S = json.load(open('build/timeline.json', encoding='utf8'))['shots']; path = sys.argv[1] if len(sys.argv) > 1 else 'build/mix.wav'; cuts = [S[i]['start'] for i in range(0, len(S), 4)] + [S[-1]['end']]
    with ProcessPoolExecutor(3) as ex: got = N(''.join(ex.map(hear, [(path, a, b) for a, b in zip(cuts, cuts[1:])])))
    want = N(''.join(q['zh'] for s in S for l in s['lines'] for q in l['caps'])); q = difflib.SequenceMatcher(None, want, got, autojunk=False); print(f'{sum(b.size for b in q.get_matching_blocks()) / len(want):.1%} of the characters recognised (sound-alikes count as wrong)')
    print('  '.join(f'{want[a:b]}→{got[c:d]}' for op, a, b, c, d in q.get_opcodes() if op != 'equal'))
