"""Fetch the typefaces, the sound font and the measured pigments into build/. python assets.py"""
from fetch import fetch, GF, SOUNDFONT
if __name__ == '__main__': fetch({'fonts/Alegreya.ttf': GF + 'alegreya/Alegreya%5Bwght%5D.ttf', 'fonts/NotoSerifSC.ttf': GF + 'notoserifsc/NotoSerifSC%5Bwght%5D.ttf', 'fonts/MaShanZheng.ttf': GF + 'mashanzheng/MaShanZheng-Regular.ttf', 'fonts/CaveatBrush.ttf': GF + 'caveatbrush/CaveatBrush-Regular.ttf', 'fors.zip': 'https://chsopensource.org/download/94363/', **SOUNDFONT})
