"""Fetch the typefaces and the sound font into build/, and check each file. python assets.py

The Kokoro voice model is fetched by voice.py the first time it runs.
"""
import hashlib, pathlib, urllib.request
from concurrent.futures import ThreadPoolExecutor
B = pathlib.Path(__file__).parent / 'build'; GF = 'https://raw.githubusercontent.com/google/fonts/main/'; SF = 'https://ftp.osuosl.org/pub/musescore/soundfont/MuseScore_General/'
FILES = {                                                # path: address, start of its SHA-256
    'fonts/LeagueGothic.ttf': (GF + 'ofl/leaguegothic/LeagueGothic%5Bwdth%5D.ttf', '3b0e998c9a003422'),
    'fonts/HuangYou.ttf': (GF + 'ofl/zcoolqingkehuangyou/ZCOOLQingKeHuangYou-Regular.ttf', '54f0c0df4308cd74'),
    'fonts/SpecialElite.ttf': (GF + 'apache/specialelite/SpecialElite-Regular.ttf', 'a776fcb4ceb8bdf0'),
    'fonts/Barlow-Medium.ttf': (GF + 'ofl/barlow/Barlow-Medium.ttf', 'f8906f762cb73dca'),
    'fonts/Barlow-SemiBold.ttf': (GF + 'ofl/barlow/Barlow-SemiBold.ttf', '86577cb32f8abe36'),
    'fonts/NotoSansSC.ttf': (GF + 'ofl/notosanssc/NotoSansSC%5Bwght%5D.ttf', 'a3041811a78c361b'),
    'sf/MuseScore_General.sf3': (SF + 'MuseScore_General.sf3', '5b85b6c2c61d10b2'), 'sf/License.md': (SF + 'MuseScore_General_License.md', '5ad8d737e13c7f01'),
}


def get(a):
    name, (url, sha) = a; f = B / name; f.parent.mkdir(parents=True, exist_ok=True)
    if f.exists(): return f'have {name}'
    with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'}), timeout=120) as r: d = r.read()
    h = hashlib.sha256(d).hexdigest(); note = '' if h.startswith(sha) else ' (a different version from the one this film was made with)'; f.write_bytes(d); return f'got  {name} {h[:16]}{note}'


if __name__ == '__main__':
    with ThreadPoolExecutor(4) as ex: print('\n'.join(ex.map(get, FILES.items())))
