"""Build everything: python build.py [step ...]. Finished downloads, speech, sounds and stretches of the film are reused."""
import json, os, subprocess as sp, sys
from pathlib import Path
os.chdir(Path(__file__).resolve().parent); os.environ['PYTHONUTF8'] = '1'
from script import NAME, TITLE, STEPS
def subtitles():
    ts = lambda t: (lambda ms: f'{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}')(max(0, round(t * 1000)))
    caps = [q for s in json.loads(Path('build/timeline.json').read_text('utf8'))['shots'] for l in s['lines'] for q in l['caps']]
    for n, f in {'ru': lambda q: q['ru'], 'zh': lambda q: q['zh'], 'ru-zh': lambda q: q['ru'] + '\n' + q['zh'], 'en': lambda q: q['en']}.items():
        Path(f'out/subtitles/{NAME}.{n}.srt').write_text('\n'.join(f"{i}\n{ts(q['start'])} --> {ts(q['end'])}\n{f(q)}\n" for i, q in enumerate(caps, 1)), 'utf8', newline='\n')
def export():
    """The picture is already at delivery quality; it is only joined with the sound."""
    Path('out/subtitles').mkdir(parents=True, exist_ok=True); subtitles()
    sp.run(['ffmpeg', '-v', 'error', '-y', '-i', 'build/picture.mp4', '-i', 'build/mix.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-video_track_timescale', '30000', '-c:a', 'aac', '-b:a', '256k',
            '-metadata', f'title={TITLE}', '-metadata', 'artist=Uio and Claude', '-metadata:s:a:0', 'language=rus', '-shortest', '-movflags', '+faststart', f'out/{NAME}.mp4'], check=True)
if __name__ == '__main__':
    for step in sys.argv[1:] or list(STEPS):
        print('==', step, flush=True)
        if step == 'export': export()
        else: sp.run([sys.executable, *STEPS[step]], check=True)
