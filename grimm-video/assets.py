"""Fetch the typefaces and the sound font into build/. The voices need two models as well: see README.md. python assets.py"""
from fetch import fetch, GF, SOUNDFONT
if __name__ == '__main__': fetch({'fonts/OldStandard.ttf': GF + 'oldstandardtt/OldStandard-Regular.ttf', 'fonts/OldStandardItalic.ttf': GF + 'oldstandardtt/OldStandard-Italic.ttf', 'fonts/Fraktur.ttf': GF + 'unifrakturmaguntia/UnifrakturMaguntia-Book.ttf', 'fonts/Pen.ttf': GF + 'petitformalscript/PetitFormalScript-Regular.ttf', 'fonts/NotoSerifSC.ttf': GF + 'notoserifsc/NotoSerifSC%5Bwght%5D.ttf', **SOUNDFONT})
