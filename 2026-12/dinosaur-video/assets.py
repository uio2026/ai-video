"""Fetch the typefaces and the sound font into build/. The voice needs two models as well: see README.md. python assets.py"""
from fetch import fetch, GF, SOUNDFONT
if __name__ == '__main__': fetch({'fonts/Fraunces.ttf': GF + 'fraunces/Fraunces%5BSOFT,WONK,opsz,wght%5D.ttf', 'fonts/NotoSansSC.ttf': GF + 'notosanssc/NotoSansSC%5Bwght%5D.ttf', 'fonts/KuaiLe.ttf': GF + 'zcoolkuaile/ZCOOLKuaiLe-Regular.ttf', **SOUNDFONT})
