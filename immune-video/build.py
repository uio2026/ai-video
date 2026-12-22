"""Build everything: python build.py [step ...]. Finished downloads and speech are reused."""
import os, subprocess as sp, sys
from pathlib import Path
os.chdir(Path(__file__).resolve().parent); os.environ['PYTHONUTF8'] = '1'
NAME = 'out/A-Very-Small-Cut'
STEPS = {'assets': ['assets.py'], 'voice': ['voice.py'], 'sound': ['score.py'], 'picture': ['film.py', 'render'], 'covers': ['covers.py'], 'export': None, 'verify': ['verify.py']}


def subtitles():
    import json
    def ts(t): ms = round(t * 1000); return f'{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}'
    caps = [q for s in json.loads(Path('build/timeline.json').read_text('utf8'))['shots'] for l in s['lines'] for q in l['caps']]
    for lang, f in (('en', lambda q: q['en']), ('zh', lambda q: q['zh']), ('en-zh', lambda q: q['en'] + '\n' + q['zh'])):
        Path(f'{NAME}.{lang}.srt').write_text('\n'.join(f"{i}\n{ts(q['start'])} --> {ts(q['end'])}\n{f(q)}\n" for i, q in enumerate(caps, 1)), 'utf8')
def export():
    """The shots are already at delivery quality, so the picture is only joined with the sound."""
    Path('out').mkdir(exist_ok=True); subtitles()
    sp.run(['ffmpeg', '-v', 'error', '-y', '-i', 'build/picture.mkv', '-i', 'build/mix.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-metadata', 'title=A Very Small Cut',
            '-metadata', 'artist=Uio and Claude', '-metadata:s:a:0', 'language=eng', '-shortest', '-movflags', '+faststart', NAME + '.mp4'], check=True)


if __name__ == '__main__':
    for step in sys.argv[1:] or STEPS:
        print('==', step, flush=True)
        if step == 'export': export()
        else: sp.run([sys.executable, *STEPS[step]], check=True)
