"""Writes translation.md, the script in two languages, from script.py."""
import re
from pathlib import Path
from script import SHOTS
NAMES = dict(daisy='How many flowers?', title='The title: Flowers, from the Outside In · 花：从外向里看', plan='Four rings', sepals='The first ring: when?', petals='The second ring: for whom?', stamens='The third ring: how do you meet?', carpels='The fourth ring: what comes of it?', origin='Where they came from', families='The families, by counting', used='What we have made of them', quiz='Five flowers', back='The daisy', end='Credit')
t = lambda s: re.sub(r'\{([^|}]*)\|[^}]*\}', r'\1', s).replace(' | ', ' ')
o = ['# Flowers, from the Outside In: the script in two languages', '', 'The film is spoken in English and shows English and Chinese captions. This file is written by `python translation.py` from [script.py](script.py).', '']
for sid, _, X, _ in SHOTS:
    o += [f'## {NAMES[sid]}', '']
    if X: o += ['| English | 中文 |', '|---|---|'] + [f"| {t(L[0])} | {t(L[1])} |" for L in X] + ['']
Path(__file__).with_name('translation.md').write_text('\n'.join(o), 'utf8', newline='\n'); print('translation.md')
