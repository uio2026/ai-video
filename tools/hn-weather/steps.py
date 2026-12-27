"""What a step needs, and which step makes it. A missing file ends with one line that names the next thing to do."""
import calendar, re, runpy
from pathlib import Path
RUN = 'python tools/hn-weather/'
COVERS = (('cover.jpg', (1920, 1080), 'wide'), ('cover-vertical.jpg', (1080, 1920), 'tall'), ('cover-4x3.jpg', (1440, 1080), 'wide_4x3'), ('cover-3x4.jpg', (1080, 1440), 'tall_3x4'))   # file, size, function in the edition's covers.py
LATER = ('cover-4x3.jpg', 'cover-3x4.jpg')   # asked for since 2027; November 2026 was finished without them
MADE = {'stories.json': RUN + 'fetch.py {month} {folder}', 'summary.json': RUN + 'weather.py {folder}', 'regions.json': 'give every story with 200 points or more a region in it', 'facts.json': 'record the claims and their sources in it',
        'script.py': RUN + 'new_edition.py {month}', 'scenes.py': 'write the scenes', 'sound.py': 'write the moods and noises', 'covers.py': 'write the covers', 'build/timeline.json': 'run the build step voice', 'build/voice.wav': 'run the build step voice',
        'build/mix.wav': 'run the build step sound', 'build/picture.mkv': 'run the build step picture', 'fonts/Overpass.ttf': 'run the build step assets', 'sf/MuseScore_General.sf3': 'run the build step assets'}


def need(edition, *files):
    e = Path(edition).resolve(); m = re.search(r'20\d\d-\d\d', e.name)
    folder = f'{e.parent.name}/{e.name}' if re.fullmatch(r'20\d\d-\d\d', e.parent.name) else e.name
    for f in files:
        base = Path(__file__).resolve().parent / 'build' if f.startswith(('fonts/', 'sf/')) else e
        if not (base / f).exists(): raise SystemExit(f"{f} is missing. Next: {MADE[f].format(month=m[0] if m else 'YYYY-MM', folder=folder)}")
def script(edition):
    """The edition's script.py as a dictionary."""
    need(edition, 'script.py'); s = runpy.run_path(str(Path(edition) / 'script.py'))
    if not s.get('SHOTS'): raise SystemExit('script.py has no SHOTS yet. Next: write the narration')
    return s
def month_names(month):
    """2026-12 as the calendar page and the channel's sign write it."""
    y, m = month.split('-'); n = calendar.month_name[int(m)].upper(); return dict(page=n, page_zh=f'{int(m)}月', sign=f'{n[:3]} {y}')
