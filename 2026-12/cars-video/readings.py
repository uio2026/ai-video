"""A speech recogniser writes down what the voice says, and the words that differ from the script are listed.

python readings.py [file.wav]   default: build/voice.wav; the report goes to build/readings.txt
"""
import difflib, json, re, sys
from pathlib import Path
HERE = Path(__file__).parent
def norm(s): return re.findall(r"[a-z0-9']+", s.lower().replace('’', "'").replace('-', ' ').replace(',', '').replace('é', 'e').replace('ë', 'e').replace('ü', 'u'))
if __name__ == '__main__':
    from faster_whisper import WhisperModel
    m = WhisperModel('small.en', device='cpu', compute_type='int8', cpu_threads=6); src = sys.argv[1] if sys.argv[1:] else str(HERE / 'build/voice.wav')
    segs, _ = m.transcribe(src, beam_size=2, vad_filter=True, condition_on_previous_text=False); heard = [(s.start, s.end, s.text) for s in segs]; T = json.loads((HERE / 'build/timeline.json').read_text('utf8')); rep = []
    for sh in T['shots']:
        for l in sh['lines']:
            a = norm(' '.join(c['en'] for c in l['caps'])); b = norm(' '.join(t for s, e, t in heard if e > l['start'] - .3 and s < l['end'] + .3)); q = difflib.SequenceMatcher(None, a, b, autojunk=False); d = [f"{' '.join(a[i:j])} -> {' '.join(b[k:n])}" for o, i, j, k, n in q.get_opcodes() if o in ('replace', 'delete')]
            if d: rep.append(f"{l['start']:7.1f} {sh['id']:18} " + ' | '.join(d))
    (HERE / 'build/readings.txt').write_text('\n'.join(rep), 'utf8'); print(len(rep), 'lines differ')
