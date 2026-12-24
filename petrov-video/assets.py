"""Fetch the typefaces, the sound font and the coastlines into build/. python assets.py"""
from fetch import fetch, GF, SOUNDFONT
if __name__ == '__main__': fetch({'fonts/PlexSans.ttf': GF + 'ibmplexsans/IBMPlexSans%5Bwdth,wght%5D.ttf', 'fonts/NotoSansSC.ttf': GF + 'notosanssc/NotoSansSC%5Bwght%5D.ttf', 'coast.geojson': 'https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_110m_coastline.geojson', **SOUNDFONT})
