"""Write translation.md, the whole script side by side: python translate.py"""
from pathlib import Path
from script import SHOTS
NAMES = dict(hook='A dream', title='Title', who='Who he was', kun='The fish and the bird', tree='The useless tree', ding='The cook', bridge='On the bridge', turtle='The turtle', wife='The bowl', grave='The axe', dream='The butterfly', credit='Credit')
out = ['# Who Is Dreaming? · 谁在做梦', '', "The script side by side, as spoken and as subtitled. Zhuangzi's own words are in **bold**. The English is a new translation, kept short enough to read as a subtitle.", '']
for sid, _, L, _ in SHOTS:
    if L:
        out += [f'## {NAMES[sid]}', '', '| 中文 | English |', '|---|---|']
        for zh, en, _ in L:
            Z, E = zh.split(' | '), en.split(' | '); all_ = Z[0].startswith('※')
            z = ''.join(f"**{q.replace('※', '')}**" if '※' in q or all_ else q for q in Z); out.append(f"| {z.replace('****', '')} | {' '.join(E)} |")
        out.append('')
Path(__file__).with_name('translation.md').write_text('\n'.join(out), 'utf8')
