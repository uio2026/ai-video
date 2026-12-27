"""Fetch the typefaces and the sound font into build/. python assets.py"""
from fetch import fetch, GF, SOUNDFONT
if __name__ == '__main__': fetch({'fonts/GrenzeGotisch.ttf': GF + 'grenzegotisch/GrenzeGotisch%5Bwght%5D.ttf', 'fonts/Alegreya.ttf': GF + 'alegreya/Alegreya%5Bwght%5D.ttf', 'fonts/NotoSerifSC.ttf': GF + 'notoserifsc/NotoSerifSC%5Bwght%5D.ttf', **SOUNDFONT})
