"""Fetch the typefaces and the sound font into build/. The voices need two models as well: see README.md. python assets.py"""
from fetch import fetch, GF, SOUNDFONT
NE = 'https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/'
if __name__ == '__main__': fetch({'fonts/NotoSansSC.ttf': GF + 'notosanssc/NotoSansSC%5Bwght%5D.ttf', 'fonts/AlegreyaSans.ttf': GF + 'alegreyasans/AlegreyaSans-Medium.ttf', 'fonts/MaShan.ttf': GF + 'mashanzheng/MaShanZheng-Regular.ttf', **SOUNDFONT,
    'geo/land50.geojson': NE + 'ne_50m_land.geojson', 'geo/land10.geojson': NE + 'ne_10m_land.geojson'})
