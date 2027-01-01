"""Writes translation.md, the script in three languages, from script.py."""
import re
from pathlib import Path
from script import SHOTS
NAMES = dict(burned='The portrait that is gone', title='The title: Екатерина Великая в десяти портретах · Catherine the Great in Ten Portraits · 叶卡捷琳娜大帝：十幅肖像', fike='2. Fike', bride='3. The bride', pair='4. The couple', horse='5. On horseback', mirror='6. In front of the mirror', profile='7. In profile', pretender='8. The pretender', goddess='9. The goddess', walk='10. The walk', sum='Which one is real', epitaph='The epitaph', credit='Credit')
t = lambda s: re.sub(r'\{([^|}]*)\|[^}]*\}', r'\1', s).replace(' | ', ' ')
o = ['# Catherine the Great in Ten Portraits: the script in three languages', '', 'The film is spoken in Russian and shows Russian and Chinese captions. Lines marked ♛ are her own words and are read by the second voice. An English subtitle file lies in `out/subtitles/`. This file is written by `python translation.py` from [script.py](script.py).', '']
for sid, _, X, _ in SHOTS:
    o += [f'## {NAMES[sid]}', '']
    if X: o += ['| Русский | English | 中文 |', '|---|---|---|'] + [f"| {'♛ ' if L[4].get('who') == 'kat' else ''}{t(L[0])} | {t(L[2])} | {t(L[1])} |" for L in X] + ['']
Path(__file__).with_name('translation.md').write_text('\n'.join(o), 'utf8', newline='\n'); print('translation.md')
