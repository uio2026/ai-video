"""Build an edition: python tools/hn-weather/build.py 2026-12/hn-2026-11-video [assets voice sound picture covers export verify | clean]

Without steps it runs all of them (not clean). Finished downloads and speech are used again. The stories are frozen in
the edition's folder, so fetching them is not a build step.
"""
import json, os, runpy, shutil, subprocess as sp, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
STEPS = dict(assets=['assets.py'], voice=['voice.py', '@'], sound=['score.py', '@'], picture=['film.py', '@', 'render'], covers=['covers.py', '@'], export=None, verify=['verify.py', '@'])


def info(edition): return runpy.run_path(str(Path(edition) / 'edition.py'))
def clock(t): ms = round(t * 1000); return f'{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}'
def subtitles(timeline):
    caps = [q for s in timeline['shots'] for l in s['lines'] for q in l['caps']]
    return {lang: '\n'.join(f"{i}\n{clock(q['start'])} --> {clock(q['end'])}\n{f(q)}\n" for i, q in enumerate(caps, 1)) for lang, f in (('en', lambda q: q['en']), ('zh', lambda q: q['zh']), ('en-zh', lambda q: q['en'] + '\n' + q['zh']))}
def export(edition):
    """The shots are already at delivery quality, so the picture is only joined with the sound."""
    from steps import need
    need(edition, 'build/timeline.json', 'build/picture.mkv', 'build/mix.wav'); e, q = Path(edition), info(edition); B, N = e / 'build', e / 'out' / q['FILE']; S = e / 'out/subtitles'; S.mkdir(parents=True, exist_ok=True); tmp = B / 'picture.mp4'
    for lang, s in subtitles(json.loads((B / 'timeline.json').read_text('utf8'))).items(): (S / f'{N.name}.{lang}.srt').write_text(s, 'utf8', newline='\n')
    sp.run(['ffmpeg', '-v', 'error', '-y', '-i', str(B / 'picture.mkv'), '-c', 'copy', '-video_track_timescale', '30000', str(tmp)], check=True)      # a fine clock, so that every frame can sit exactly on its thirtieth of a second
    sp.run(['ffmpeg', '-v', 'error', '-y', '-i', str(tmp), '-i', str(B / 'mix.wav'), '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-bsf:v', 'setts=pts=round(PTS/1000)*1000:dts=round(DTS/1000)*1000:duration=1000', '-video_track_timescale', '30000', '-c:a', 'aac', '-b:a', '256k',
            '-metadata', 'title=' + q['TITLE'], '-metadata', 'artist=Uio and Claude', '-metadata:s:a:0', 'language=eng', '-shortest', '-movflags', '+faststart', f'{N}.mp4'], check=True); tmp.unlink()
def clean(edition, name=None):
    """Remove rendered output. The stories, the script, downloads and recorded speech stay."""
    from steps import COVERS
    e = Path(edition); name = name or info(edition)['FILE']
    for f in [*(c[0] for c in COVERS), f'out/{name}.mp4', *(f'out/subtitles/{name}.{x}.srt' for x in ('en', 'zh', 'en-zh')), 'build/picture.mkv', 'build/picture.mp4', 'build/mix.wav', 'build/premix.wav', *(str(p.relative_to(e)) for p in (e / 'build').glob('light-*.npy'))]: (e / f).unlink(missing_ok=True)
    for d in ('build/parts', 'build/check'):
        if (e / d).is_dir() and not (e / d).is_symlink(): shutil.rmtree(e / d)


if __name__ == '__main__':
    edition, *steps = sys.argv[1:]; os.environ['PYTHONUTF8'] = '1'; edition = str(Path(edition).resolve())
    for step in steps or STEPS:
        print('==', step, flush=True)
        if step == 'export': export(edition)
        elif step == 'clean': clean(edition)
        else:
            code = sp.run([sys.executable, str(HERE / STEPS[step][0]), *(edition if a == '@' else a for a in STEPS[step][1:])]).returncode
            if code: sys.exit(code)                                        # the step has already said why
