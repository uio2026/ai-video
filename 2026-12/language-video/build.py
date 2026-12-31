"""Build everything: python build.py [step ...]. Finished downloads, speech and stretches of the film are reused."""
import json, os, subprocess as sp, sys
from pathlib import Path
os.chdir(Path(__file__).resolve().parent); os.environ['PYTHONUTF8'] = '1'
from script import NAME, TITLE, LANG, STEPS
def subtitles():
    ts = lambda t: (lambda ms: f'{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}')(max(0, round(t * 1000))); T = json.loads(Path('build/timeline.json').read_text('utf8')); caps = [q for s in T['shots'] for l in s['lines'] for q in l['caps']]
    tr = {'en': lambda q: q['tr']} if LANG != 'en' and any(q.get('tr') for q in caps) else {}      # an English translation, if the script has one
    o = 'en' if LANG == 'zh' else 'zh'      # the second language
    for n, f in {LANG: lambda q: q['en'], o: lambda q: q['zh'], f'{LANG}-{o}': lambda q: q['en'] + '\n' + q['zh'], **tr}.items(): Path(f'out/subtitles/{NAME}.{n}.srt').write_text('\n'.join(f"{i}\n{ts(q['start'])} --> {ts(q['end'])}\n{f(q)}\n" for i, q in enumerate(caps, 1)), 'utf8', newline='\n')
def export():
    """The picture is already at delivery quality; it is only joined with the sound."""
    Path('out/subtitles').mkdir(parents=True, exist_ok=True); subtitles(); tmp = Path('build/picture.mp4'); sp.run(['ffmpeg', '-v', 'error', '-y', '-i', 'build/picture.mkv', '-c', 'copy', '-video_track_timescale', '30000', str(tmp)], check=True)
    sp.run(['ffmpeg', '-v', 'error', '-y', '-i', str(tmp), '-i', 'build/mix.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-bsf:v', 'setts=pts=round(PTS/1000)*1000:dts=round(DTS/1000)*1000:duration=1000', '-video_track_timescale', '30000', '-c:a', 'aac', '-b:a', '256k', '-metadata', f'title={TITLE}', '-metadata', 'artist=Uio and Claude', '-metadata:s:a:0', 'language=' + {'en': 'eng', 'de': 'deu', 'zh': 'zho'}[LANG], '-shortest', '-movflags', '+faststart', f'out/{NAME}.mp4'], check=True); tmp.unlink()
if __name__ == '__main__':
    for step in sys.argv[1:] or list(STEPS):
        print('==', step, flush=True)
        if step == 'export': export()
        else: sp.run([sys.executable, *STEPS[step]], check=True)
