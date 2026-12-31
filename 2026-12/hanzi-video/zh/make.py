"""The Chinese edition: python make.py [step ...]. Finished speech and shots are reused.

Steps: voice, sound, picture, covers, export, check. The original film has to be set up first (../build.ps1 assets),
because the typefaces, the letterforms and the sound font are shared. While working on a shot:
    python make.py sheet machine voice      six frames of each shot on a contact sheet in build/check
    python make.py still 101.5              one frame
    python make.py render machine           renders only that shot again and joins the picture
    python make.py clean                    removes what was rendered; the recorded speech stays
"""
import json, os, pathlib, shutil, subprocess as sp, sys
os.environ['PYTHONUTF8'] = '1'
HERE = pathlib.Path(__file__).resolve().parent; NAME = HERE.parent / 'out/Dragon-Bones-zh'; SRT = HERE.parent / 'out/subtitles/Dragon-Bones-zh.srt'
STEPS = ('voice', 'sound', 'picture', 'covers', 'export', 'check')
if len(sys.argv) > 1 and sys.argv[1] in ('sheet', 'still', 'render') or __name__ != '__main__': import edition as E, film      # the processes that draw need the edition too


def export():
    """The shots are already at delivery quality, so the picture is only joined with the sound."""
    import script
    from edition import shown
    ts = lambda t: (lambda ms: f'{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}')(round(t * 1000))
    caps = [q for s in json.loads((HERE / 'build/timeline.json').read_text('utf8'))['shots'] for l in s['lines'] for q in l['caps']]
    SRT.parent.mkdir(parents=True, exist_ok=True); SRT.write_text('\n'.join(f"{i}\n{ts(q['start'])} --> {ts(q['end'])}\n{shown(q['zh'])}\n" for i, q in enumerate(caps, 1)), 'utf8', newline='\n')
    b = HERE / 'build'; tmp = b / 'picture.mp4'; sp.run(['ffmpeg', '-v', 'error', '-y', '-i', str(b / 'picture.mkv'), '-c', 'copy', '-video_track_timescale', '30000', str(tmp)], check=True)
    sp.run(['ffmpeg', '-v', 'error', '-y', '-i', str(tmp), '-i', str(b / 'mix.wav'), '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-bsf:v', 'setts=pts=round(PTS/1000)*1000:dts=round(DTS/1000)*1000:duration=1000', '-video_track_timescale', '30000', '-c:a', 'aac', '-b:a', '256k',
            '-metadata', f'title={script.FILM_TITLE}', '-metadata', 'artist=Uio and Claude', '-metadata:s:a:0', 'language=chi', '-shortest', '-movflags', '+faststart', str(NAME) + '.mp4'], check=True); tmp.unlink()
def clean():
    for f in (*(HERE.parent / 'out/zh' / k for k in ('cover.jpg', 'cover-vertical.jpg', 'cover-4x3.jpg', 'cover-3x4.jpg')), *(HERE / k for k in ('build/picture.mkv', 'build/mix.wav', 'build/premix.wav')), NAME.with_suffix('.mp4'), SRT): f.unlink(missing_ok=True)
    for d in ('build/parts', 'build/check'):
        if (HERE / d).is_dir() and not (HERE / d).is_symlink(): shutil.rmtree(HERE / d)


if __name__ == '__main__':
    cmd, *a = sys.argv[1:] or ['all']
    if cmd == 'sheet': film.sheet(a, out='sheet-' + '-'.join(a)[:40])
    elif cmd == 'still':
        from PIL import Image
        (HERE / 'build/check').mkdir(exist_ok=True, parents=True)
        for x in a: Image.fromarray(film.frame(float(x))[..., :3].copy()).save(HERE / f'build/check/{x}.png')
    elif cmd == 'render': film.render(a, int(os.environ.get('WORKERS', 5)))
    elif cmd == 'clean': clean()
    else:
        for step in STEPS if cmd == 'all' else sys.argv[1:]:
            print('==', step, flush=True)
            if step == 'export': export()
            else: sp.run([sys.executable, *({'picture': [str(HERE / 'make.py'), 'render']}.get(step) or [str(HERE / f'{step}.py')])], check=True)
