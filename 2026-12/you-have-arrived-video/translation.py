"""Writes translation.md from the script."""
import pathlib
from script import BY, NOTES, CREDIT, TITLE
from timeline import SHOTS
PARTS = dict(open='The hall · 大厅', isnt='The receipt · 存根', how='How it works · 工作原理', gone='The form · 表格', flip='The staff · 员工', jacket='The weekend · 周末', sunday='Sunday · 星期天', eat='The cake · 蛋糕', desk='A year later · 一年后', credits='After the credits · 片尾之后', same='The receipt · 存根')
WHO = dict(booth=('Booth', '传送舱'), otis=('Otis', '奥蒂斯'), otis2=('Otis, back from the Moon', '从月球回来的奥蒂斯'), maud=('Maud', '莫德'), mina=('Mina', '米娜'), lobster=('A man dressed as a lobster', '扮成龙虾的人'), staff=('The staff', '员工们'), magician=('A magician', '魔术师'), sauna=('A man in a towel', '裹浴巾的人'), groom=('A groom', '新郎'), lisbon=('A woman with flowers', '拿花的女人'))
o = [f'# Script, side by side\n\nThe dialogue of *{TITLE[0]}* ({TITLE[1]}) and its Chinese subtitles, as they appear on the screen. ` / ` marks a new caption.\n']; f = lambda s: s.replace(' | ', ' / ')
N = {s: (e, z) for s, _, _, e, z in NOTES}
for sid, items in SHOTS:
    if sid in PARTS: o.append(f'\n## {PARTS[sid]}\n\n| | English | 中文 |\n|---|---|---|')
    if sid in N: o.append(f'| *in the picture · 画面文字* | {N[sid][0]} | {N[sid][1]} |')
    for i in items:
        if isinstance(i, str): l = BY[i.lstrip('&')]; o.append(f'| {" · ".join(WHO[l["who"]])} | {f(l["en"])} | {f(l["zh"])} |')
o.append(f'\nThe credit on the receipt: {CREDIT[0]} {CREDIT[1]}\n'); pathlib.Path(__file__).with_name('translation.md').write_text('\n'.join(o), encoding='utf8')
