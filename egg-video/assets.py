"""Fetch the typefaces and the sound font into build/. Kokoro fetches its own model. python assets.py"""
from fetch import fetch, GF, SOUNDFONT
if __name__ == '__main__': fetch({'fonts/IMFell.ttf': GF + 'imfellenglish/IMFeENrm28P.ttf', 'fonts/IMFellItalic.ttf': GF + 'imfellenglish/IMFeENit28P.ttf', 'fonts/IMFellCaps.ttf': GF + 'imfellenglishsc/IMFeENsc28P.ttf', 'fonts/NotoSerifSC.ttf': GF + 'notoserifsc/NotoSerifSC%5Bwght%5D.ttf', **SOUNDFONT})
