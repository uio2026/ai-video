"""Fetch the typefaces and the sound font into build/. The voices need two models as well: see README.md. python assets.py"""
from fetch import fetch, GF, SOUNDFONT
if __name__ == '__main__': fetch({'fonts/NotoSerifSC.ttf': GF + 'notoserifsc/NotoSerifSC%5Bwght%5D.ttf', 'fonts/Alegreya.ttf': GF + 'alegreya/Alegreya%5Bwght%5D.ttf', 'fonts/MaShan.ttf': GF + 'mashanzheng/MaShanZheng-Regular.ttf', **SOUNDFONT})
