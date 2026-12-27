"""Start a month: python tools/hn-weather/new_edition.py 2026-12 makes the folder hn-2026-12-video, with its empty files, in the folder of the month we are in now."""
import calendar, json, re, shutil, sys
from datetime import date
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; LIKE = ROOT / '2026-12/hn-2026-11-video'
SCRIPT = '''"""The words of {name}. See tools/hn-weather/README.md for the rules.

SHOTS holds (id, seconds before, [(English, Chinese, pause after, [fact ids])], seconds after); | parts the captions.
SAY tells the voice how to pronounce a word.
"""
SAY = {{}}
SHOTS = []
'''
SCENES = '''"""What each shot of {name} shows. LOOKS holds camera, weather and light, SCENES one function(shot, seconds, map) each."""
from pathlib import Path
from stage import *
ZH = {{}}                                                   # story id: its headline in Chinese
head, sign, date = studio(Path(__file__).parent, ZH)
LOOKS = {{}}
SCENES = {{}}
'''
SOUND = '''"""How {name} sounds.

MUSIC gives every shot a mood from MOODS in score.py, or a function(shot) returning [(seconds, mood, key)].
"""
from stage import at, end
from score import *
MUSIC = {{}}


def extra(note, film): """Single notes: note(time, instrument, key, loudness, length)."""
def effects(put, film): """Noises: put(time, noise, loudness, side from -1 to 1)."""
'''
COVERS = '''"""The covers of {name}: each function gets the map and returns a PIL image."""
def wide(m): raise SystemExit('covers.py: draw the wide cover, 1920 x 1080')
def tall(m): raise SystemExit('covers.py: draw the vertical cover, 1080 x 1920')
def wide_4x3(m): raise SystemExit('covers.py: draw the 4:3 cover, 1440 x 1080')
def tall_3x4(m): raise SystemExit('covers.py: draw the 3:4 cover, 1080 x 1440')
'''
EDITION = '''"""The names of this edition."""
FILE = 'The-Hacker-News-Weather-{month}'
TITLE = 'The Hacker News Weather: {name}'
'''


def new_edition(month, root=None):
    if not re.fullmatch(r'20\d\d-(0[1-9]|1[0-2])', month): raise ValueError(f'a month looks like 2026-12, not {month!r}')
    d = Path(root or ROOT / f'{date.today():%Y-%m}') / f'hn-{month}-video'; d.parent.mkdir(exist_ok=True); d.mkdir()   # FileExistsError when the month was begun before
    for f in ('build.ps1', 'build.sh', 'clean.ps1', 'clean.sh'): shutil.copy(LIKE / f, d / f)
    q = dict(month=month, name=f'{calendar.month_name[int(month[5:])]} {month[:4]}')
    for f, s in (('script.py', SCRIPT), ('scenes.py', SCENES), ('sound.py', SOUND), ('covers.py', COVERS), ('edition.py', EDITION)): (d / f).write_text(s.format(**q), 'utf8')
    for f, x in (('regions.json', {}), ('facts.json', [])): (d / f).write_text(json.dumps(x) + '\n', 'utf8')
    return d


if __name__ == '__main__': d = new_edition(sys.argv[1]); print('made', f'{d.parent.name}/{d.name}', '- next: tools/hn-weather/README.md')
