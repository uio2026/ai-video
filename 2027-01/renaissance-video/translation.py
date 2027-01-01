"""Writes translation.md, the script in two languages, from script.py."""
import re
from pathlib import Path
from script import SHOTS
NAMES = dict(egg='1. The egg that won a contract', title='The title: The Renaissance in a Dozen Eggs · 一打鸡蛋里的文艺复兴', box='The box', florence='Why Florence', ovo='2. From the egg', yolk='3. The yolk', hang='4. On a chain', oil='5. Missing', white='6. The white', leda='7. Two shells', columbus='8. The same egg', rome='9. A dome', luther='10. Hatched', open='11. Opened', kepler='12. An orbit', left='13. Left over', end='Credit')
t = lambda s: re.sub(r'\{([^|}]*)\|[^}]*\}', r'\1', s).replace(' | ', ' ')
o = ['# The Renaissance in a Dozen Eggs: the script in two languages', '', 'The film is spoken in English and shows English and Chinese captions. This file is written by `python translation.py` from [script.py](script.py).', '']
for sid, _, X, _ in SHOTS:
    o += [f'## {NAMES[sid]}', '']
    if X: o += ['| English | 中文 |', '|---|---|'] + [f"| {t(L[0])} | {t(L[1])} |" for L in X] + ['']
Path(__file__).with_name('translation.md').write_text('\n'.join(o), 'utf8', newline='\n'); print('translation.md')
