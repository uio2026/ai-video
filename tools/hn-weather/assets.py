"""Fetch the typefaces and the sound font of the series into tools/hn-weather/build, and check each file.

python tools/hn-weather/assets.py. The Kokoro voice model is fetched by voice.py the first time it runs.
"""
import hashlib, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
B = Path(__file__).resolve().parent / 'build'; GF = 'https://raw.githubusercontent.com/google/fonts/main/ofl/'; SF = 'https://ftp.osuosl.org/pub/musescore/soundfont/MuseScore_General/'
FILES = {                                                # path: address, start of its SHA-256
    'fonts/Overpass.ttf': (GF + 'overpass/Overpass%5Bwght%5D.ttf', '970717df17a7f991'),
    'fonts/NotoSansSC.ttf': (GF + 'notosanssc/NotoSansSC%5Bwght%5D.ttf', 'a3041811a78c361b'),
    'fonts/NotoSansMath.ttf': (GF + 'notosansmath/NotoSansMath-Regular.ttf', '3f495fe933c06786'),
    'fonts/NotoEmoji.ttf': (GF + 'notoemoji/NotoEmoji%5Bwght%5D.ttf', 'de6c18832938afc9'),
    'sf/MuseScore_General.sf3': (SF + 'MuseScore_General.sf3', '5b85b6c2c61d10b2'), 'sf/License.md': (SF + 'MuseScore_General_License.md', '5ad8d737e13c7f01'),
}


def get(item):
    name, (url, sha) = item; f = B / name; f.parent.mkdir(parents=True, exist_ok=True)
    if f.exists(): return f'have {name}'
    with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'}), timeout=120) as r: d = r.read()
    h = hashlib.sha256(d).hexdigest(); f.write_bytes(d)
    return f"got  {name} {h[:16]}{'' if h.startswith(sha) else ' (a different version from the one the first edition was made with)'}"


if __name__ == '__main__':
    with ThreadPoolExecutor(4) as ex: print('\n'.join(ex.map(get, FILES.items())))
