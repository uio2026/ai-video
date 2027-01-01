"""Writes translation.md, the script in two languages, from script.py."""
import re
from pathlib import Path
from script import SHOTS
NAMES = dict(street='A street in Paris', title='The title: Hold Still: How the Camera Works and Where It Came From · 别动！相机的原理与历史', plan='The plan', boots='The model', hole='The dark box', old='The room', bright='Bright or sharp', lens='The lens', window='The memory', silver='Silver', portrait='Portraits', race='The race', shutter='The shutter', horse='The horse', bill='Three ways to pay', button='The button', grey='What is missing', potato='Potatoes', number='Numbers', phone='The phone', far='Far away', plate='The plate', end='Credit')
t = lambda s: re.sub(r'\{([^|}]*)\|[^}]*\}', r'\1', s).replace(' | ', ' ')
o = ['# Hold Still: the script in two languages', '', 'The film is spoken in English and shows English and Chinese captions. This file is written by `python translation.py` from [script.py](script.py).', '']
for sid, _, X, _ in SHOTS:
    o += [f'## {NAMES[sid]}', '']
    if X: o += ['| English | 中文 |', '|---|---|'] + [f"| {t(L[0])} | {t(L[1])} |" for L in X] + ['']
Path(__file__).with_name('translation.md').write_text('\n'.join(o), 'utf8', newline='\n'); print('translation.md')
