"""Fetch the typefaces and the sound font into build/. Kokoro fetches its own model. python assets.py"""
from fetch import fetch, GF, SOUNDFONT
if __name__ == '__main__': fetch({'fonts/Jost.ttf': GF + 'jost/Jost%5Bwght%5D.ttf', 'fonts/NotoSansSC.ttf': GF + 'notosanssc/NotoSansSC%5Bwght%5D.ttf', 'fonts/Limelight.ttf': GF + 'limelight/Limelight-Regular.ttf', 'fonts/Hand.ttf': GF + 'reeniebeanie/ReenieBeanie.ttf', 'fonts/HandSC.ttf': GF + 'longcang/LongCang-Regular.ttf', **SOUNDFONT})
