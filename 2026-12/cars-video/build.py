"""Build everything: python build.py [step ...]. Finished downloads, speech and toy frames are reused, so a stopped build goes on where it was."""
import json, os, subprocess as sp, sys
from pathlib import Path
os.chdir(Path(__file__).resolve().parent); os.environ['PYTHONUTF8'] = '1'; PY = sys.executable; NAME = 'out/Dont-Stop-the-Line'
STEPS = {'assets': [['assets.py']], 'voice': [['voice.py']], 'print': [['toys/print.py'], ['toys/labels.py'], ['shots.py']], 'toys': [['toys/film_toys.py', os.environ.get('WORKERS', '2')]], 'clips': [['film.py', 'clips']], 'sound': [['score.py']], 'picture': [['film.py', 'render', '3']], 'covers': [['cover.py']], 'export': None, 'verify': [['verify.py']]}
def subtitles():
    def ts(t): ms = max(0, round(t * 1000)); return f'{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}'
    caps = [q for s in json.loads(Path('build/timeline.json').read_text('utf8'))['shots'] for l in s['lines'] for q in l['caps']]
    for lang, f in (('en', lambda q: q['en']), ('zh', lambda q: q['zh']), ('en-zh', lambda q: q['en'] + '\n' + q['zh'])): Path(f'out/subtitles/{Path(NAME).name}.{lang}.srt').write_text('\n'.join(f"{i}\n{ts(q['start'])} --> {ts(q['end'])}\n{f(q)}\n" for i, q in enumerate(caps, 1)), 'utf8', newline='\n')
def chapters():
    """Chapter marks, for players that show them."""
    T = json.loads(Path('build/timeline.json').read_text('utf8')); M = [(0., 'The cord')] + [(s['start'], s['title']) for s in T['shots'] if s['id'].endswith('.sign')] + [(T['duration'], None)]; Path('build/chapters.txt').write_text(';FFMETADATA1\ntitle=Don’t Stop the Line\nartist=Uio and Claude\n' + ''.join(f'[CHAPTER]\nTIMEBASE=1/1000\nSTART={round(a * 1000)}\nEND={round(b * 1000)}\ntitle={t}\n' for (a, t), (b, _) in zip(M, M[1:])), 'utf8')
def export():
    """The picture is already at delivery quality; it is only joined with the sound."""
    Path('out/subtitles').mkdir(parents=True, exist_ok=True); subtitles(); chapters(); tmp = Path('build/picture.mp4'); sp.run(['ffmpeg', '-v', 'error', '-y', '-i', 'build/picture.mkv', '-c', 'copy', '-video_track_timescale', '30000', str(tmp)], check=True)
    sp.run(['ffmpeg', '-v', 'error', '-y', '-i', str(tmp), '-i', 'build/mix.wav', '-i', 'build/chapters.txt', '-map', '0:v', '-map', '1:a', '-map_metadata', '2', '-c:v', 'copy', '-bsf:v', 'setts=pts=round(PTS/1000)*1000:dts=round(DTS/1000)*1000:duration=1000', '-video_track_timescale', '30000', '-c:a', 'aac', '-b:a', '224k', '-metadata:s:a:0', 'language=eng', '-shortest', '-movflags', '+faststart', NAME + '.mp4'], check=True); tmp.unlink()
if __name__ == '__main__':
    for step in sys.argv[1:] or STEPS:
        print('==', step, flush=True)
        if step == 'export': export()
        else: [sp.run([PY, *c], check=True) for c in STEPS[step]]
