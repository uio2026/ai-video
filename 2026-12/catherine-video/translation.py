"""Writes translation.md, the script in three languages, from script.py."""
import re
from pathlib import Path
from script import SHOTS
NAMES = dict(order='The order', title='The title: Тёмный слой · The Dark Layer · 深色的那一层', stone='The stone', sophie='Sophie', rat='The rat', uniform='The uniform', law='The law book', scratch='The scratch', fever='Cameo fever', dark='The dark layer', map='The map', posterity='Posterity', credit='Credit')
t = lambda s: re.sub(r'\{([^|}]*)\|[^}]*\}', r'\1', s).replace(' | ', ' ')
o = ['# The Dark Layer: the script in three languages', '', 'The film is spoken in Russian and shows Russian and Chinese captions. An English subtitle file lies in `out/subtitles/`. This file is written by `python translation.py` from [script.py](script.py).', '']
for sid, _, X, _ in SHOTS:
    o += [f'## {NAMES[sid]}', '']
    if X: o += ['| Русский | English | 中文 |', '|---|---|---|'] + [f'| {t(r)} | {t(e)} | {t(z)} |' for r, z, e, *_ in X] + ['']
Path(__file__).with_name('translation.md').write_text('\n'.join(o), 'utf8', newline='\n'); print('translation.md')
