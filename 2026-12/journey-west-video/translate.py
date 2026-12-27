"""Write translation.md, the whole script side by side: python translate.py"""
from pathlib import Path
from script import SHOTS
WHO = dict(n='', p='猪八戒 Pigsy: ', m='孙悟空 the Monkey: ', t='唐僧 Tripitaka: ', s='沙和尚 Sandy: ', g='观音 Guanyin: ', w='老鼋 the turtle: ')
NAMES = dict(hook='Three li', monkey='The Monkey', palm='The palm', four='The others', why='Why not fly?', bones='One demon, three times', fan='The fan', road='Fourteen years', temple='The library', count='The books', turtle='The river', band='The honours', real='The real one', end='There', credit='Credit')
out = ['# Are We There Yet? · 到了没有', '', 'The script side by side, as spoken and as subtitled.', '']
for sid, _, L, _ in SHOTS:
    if L: out += [f'## {NAMES[sid]}', '', '| 中文 | English |', '|---|---|', *(f"| {WHO[w].split(' ')[0] + ('：' if WHO[w] else '')}{zh.replace(' | ', '')} | {' '.join(WHO[w].split(' ')[1:])}{en.replace(' | ', ' ')} |" for w, zh, en, _ in L), '']
Path(__file__).with_name('translation.md').write_text('\n'.join(out), 'utf8')
