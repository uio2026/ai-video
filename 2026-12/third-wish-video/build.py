"""Build everything: python build.py [step ...]. Finished downloads and speech are reused; the sound is made while the picture renders."""
import os, subprocess as sp, sys
from pathlib import Path
os.chdir(Path(__file__).resolve().parent); os.environ['PYTHONUTF8'] = '1'
NAME = 'out/The-Third-Wish'
STEPS = {'assets': ['assets.py'], 'voice': ['voice.py'], 'sound': ['score.py'], 'picture': ['film.py', 'render'], 'covers': ['covers.py'], 'export': None, 'verify': ['verify.py']}


def subtitles():
    import json
    def ts(t): ms = round(t * 1000); return f'{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}'
    caps = [q for s in json.loads(Path('build/timeline.json').read_text('utf8'))['shots'] for l in s['lines'] for q in l['caps']]
    for lang, f in (('en', lambda q: q['en']), ('zh', lambda q: q['zh']), ('en-zh', lambda q: q['en'] + '\n' + q['zh'])):
        Path(f'out/subtitles/{Path(NAME).name}.{lang}.srt').write_text('\n'.join(f"{i}\n{ts(q['start'])} --> {ts(q['end'])}\n{f(q)}\n" for i, q in enumerate(caps, 1)), 'utf8')
def export():
    """The shots are already at delivery quality, so the picture is only joined with the sound."""
    Path('out/subtitles').mkdir(parents=True, exist_ok=True); subtitles(); tmp = Path('build/picture.mp4')
    sp.run(['ffmpeg', '-v', 'error', '-y', '-i', 'build/picture.mkv', '-c', 'copy', '-video_track_timescale', '30000', str(tmp)], check=True)      # a fine clock, so that every frame can sit exactly on its thirtieth of a second
    sp.run(['ffmpeg', '-v', 'error', '-y', '-i', str(tmp), '-i', 'build/mix.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-bsf:v', 'h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1,setts=pts=round(PTS/1000)*1000:dts=round(DTS/1000)*1000:duration=1000', '-video_track_timescale', '30000', '-c:a', 'aac', '-b:a', '256k', '-metadata', 'title=The Third Wish',
            '-metadata', 'artist=Uio and Claude', '-metadata:s:a:0', 'language=eng', '-shortest', '-movflags', '+faststart', NAME + '.mp4'], check=True); tmp.unlink()


if __name__ == '__main__':
    todo = sys.argv[1:] or list(STEPS); side = None
    for step in todo:
        print('==', step, flush=True)
        if step == 'export':
            if side: assert side.wait() == 0, 'sound failed'; side = None
            export()
        elif step == 'sound' and 'picture' in todo: side = sp.Popen([sys.executable, *STEPS[step]])
        else: sp.run([sys.executable, *STEPS[step]], check=True)
    if side: assert side.wait() == 0, 'sound failed'
