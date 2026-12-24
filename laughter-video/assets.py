"""Fetch the typefaces and the sound font into build/. The voices need two models as well: see README.md. python assets.py"""
from fetch import fetch, GF, SOUNDFONT
if __name__ == '__main__': fetch({'fonts/PatrickHand.ttf': GF + 'patrickhand/PatrickHand-Regular.ttf', 'fonts/LXGW.ttf': 'https://github.com/lxgw/LxgwWenKai/raw/v1.522/fonts/TTF/LXGWWenKai-Regular.ttf', **SOUNDFONT})
