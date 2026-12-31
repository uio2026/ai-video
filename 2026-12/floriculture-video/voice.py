"""Make and cache a performance per breath group. Break captions at spoken words."""
import json, re, hashlib, os
from pathlib import Path

import numpy as np
import soundfile as sf

os.chdir(Path(__file__).resolve().parent)
VOICE, SPEED = 'am_michael', .935
FPS, RATE = 24, 24000
SAY = {'Ambrosius Bosschaert':'Ambroseeyus Boss Hart', 'hanami':'hah nah mee',
       'Ueno':'Oo eh no', 'floriculture':'flory culture'}
CACHE = Path('assets/voice')
CACHE.mkdir(parents=True, exist_ok=True)


def read_script():
    for group in Path('script.txt').read_text(encoding='utf8').strip().split('\n\n'):
        head, en, zh = [s for s in group.splitlines() if not s.startswith('#')]
        key, pause = head.split()
        parts = [s.strip() for s in en.split('|')]
        cn = [s.strip() for s in zh.split('|')]
        assert len(parts) == len(cn), key
        read = '|'.join(parts)
        for word, sound in SAY.items():
            read = read.replace(word, sound)
        yield key, float(pause), parts, cn, read.split('|')


def record(key, parts):
    sig = hashlib.sha256(str((VOICE, SPEED, parts)).encode()).hexdigest()[:12]
    path = CACHE / (key + '-' + sig + '.wav')
    if not path.is_file() or not path.with_suffix('.json').is_file():
        global pipe
        if 'pipe' not in globals():
            import torch
            torch.set_num_threads(5)
            from kokoro import KPipeline
            pipe = KPipeline(lang_code='a', repo_id='hexgrad/Kokoro-82M')
        spoken = ' '.join(parts)
        result, = list(pipe(spoken, speed=SPEED, voice=VOICE))
        raw = result.audio.numpy()
        loud = np.flatnonzero(abs(raw) > .004)
        a = max(0, loud[0] - 1300)
        sound = raw[a:loud[-1] + 3000].copy()
        sound[-900:] *= np.linspace(1, 0, 900)
        t = [0.]
        offset = 0
        words = []
        for tok in result.tokens:
            if tok.text.strip() and tok.start_ts is not None:
                pos = spoken.find(tok.text, offset)
                if pos >= 0:
                    words.append((pos, tok.start_ts, tok.text))
                    offset = pos + len(tok.text)
        for i in range(1, len(parts)):
            x = len(' '.join(parts[:i])) + 1
            j, ts, word = next(w for w in words if w[0] >= x)
            assert j == x, (key, words, parts[i])
            t.append(round(ts - a/RATE, 4))
        sf.write(path, sound, RATE)
        path.with_suffix('.json').write_text(json.dumps(t))
    return path, json.loads(path.with_suffix('.json').read_text())


def stamp(x):
    m, ms = divmod(round(1000*x), 60000)
    return f'00:{m:02}:{ms//1000:02},{ms%1000:03}'


def timeline():
    cues, starts, lines = [], {}, []
    time = 1.35
    for key, gap, en, zh, spoken in read_script():
        wav, split = record(key, spoken)
        length = sf.info(wav).duration
        starts[key] = time
        lines.append((time, wav))
        split.append(length + min(.28, gap*.55))
        for j, (e, z) in enumerate(zip(en, zh)):
            a, b = time + split[j] - .08, time + split[j+1] - .08
            assert b - a > .78, (e, b-a)
            cues.append((a, b, e, z))
        print(f'{key:12} {time:6.2f} +{length:5.2f}', flush=True)
        time += length + gap
    starts['credit'] = time
    starts['end'] = int(np.ceil(time + 6))
    Path('out/subtitles').mkdir(parents=True, exist_ok=True)
    Path('out/subtitles/flower-calendar.srt').write_text(''.join(
        f'{i}\n{stamp(a)} --> {stamp(b)}\n{en}\n{zh}\n\n'
        for i,(a,b,en,zh) in enumerate(cues,1)), encoding='utf-8-sig')
    Path('build').mkdir(exist_ok=True)
    Path('build/timeline.json').write_text(json.dumps([starts, cues, [(t,str(w)) for t,w in lines]], indent=2))
    print(starts['end'], 'seconds')


if __name__ == '__main__':
    timeline()
