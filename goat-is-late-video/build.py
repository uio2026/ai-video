"""Build everything: python build.py [step ...]. Finished downloads and the frost are reused."""
import os, subprocess as sp, sys
from pathlib import Path
os.chdir(Path(__file__).resolve().parent); os.environ['PYTHONUTF8'] = '1'
OUT = 'out/The-Goat-Is-Late.mp4'; STEPS = {'assets': ['assets.py'], 'frost': ['lattice.py'], 'sound': ['score.py'], 'covers': ['covers.py'], 'picture': ['film.py', 'render'], 'export': None, 'verify': ['verify.py']}
def export():
    """The shots are already at delivery quality, so the picture is only joined with the sound."""
    Path('out').mkdir(exist_ok=True); tmp = Path('build/picture.mp4'); sp.run(['ffmpeg', '-v', 'error', '-y', '-i', 'build/picture.mkv', '-c', 'copy', '-video_track_timescale', '30000', str(tmp)], check=True)
    sp.run(['ffmpeg', '-v', 'error', '-y', '-i', str(tmp), '-i', 'build/mix.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-bsf:v', 'setts=pts=round(PTS/1000)*1000:dts=round(DTS/1000)*1000:duration=1000', '-video_track_timescale', '30000', '-c:a', 'aac', '-b:a', '256k',
            '-metadata', 'title=The Goat Is Late', '-metadata', 'artist=Uio and Claude', '-shortest', '-movflags', '+faststart', OUT], check=True); tmp.unlink()
if __name__ == '__main__':
    for step in sys.argv[1:] or list(STEPS):
        print('==', step, flush=True)
        if step == 'export': export()
        else: sp.run([sys.executable, *STEPS[step]], check=True)
