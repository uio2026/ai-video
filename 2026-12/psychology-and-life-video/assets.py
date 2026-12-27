"""Fetch the typefaces, the sound font and the effects into build/, and check each file. python assets.py

The Kokoro voice model is fetched by voice.py the first time it runs.
"""
import hashlib, pathlib, urllib.request
from concurrent.futures import ThreadPoolExecutor
B = pathlib.Path(__file__).parent / 'build'; GF = 'https://raw.githubusercontent.com/google/fonts/main/ofl/'; SF = 'https://ftp.osuosl.org/pub/musescore/soundfont/MuseScore_General/'
FILES = {                                                # path: address, start of its SHA-256
    'fonts/BowlbyOne.ttf': (GF + 'bowlbyone/BowlbyOne-Regular.ttf', 'c46a806d7b51fd49'), 'fonts/Figtree.ttf': (GF + 'figtree/Figtree%5Bwght%5D.ttf', '26ad3db9b31ff7dd'),
    'fonts/KuaiLe.ttf': (GF + 'zcoolkuaile/ZCOOLKuaiLe-Regular.ttf', '812a6fc1fe54b6d7'), 'fonts/NotoSansSC.ttf': (GF + 'notosanssc/NotoSansSC%5Bwght%5D.ttf', 'a3041811a78c361b'),
    'fonts/Zilla-Italic.ttf': (GF + 'zillaslab/ZillaSlab-MediumItalic.ttf', '93bdd2cd25de4432'), 'fonts/Zilla-SemiBold.ttf': (GF + 'zillaslab/ZillaSlab-SemiBold.ttf', 'c337e1d25bffc555'),
    'sf/MuseScore_General.sf3': (SF + 'MuseScore_General.sf3', '5b85b6c2c61d10b2'), 'sf/License.md': (SF + 'MuseScore_General_License.md', '5ad8d737e13c7f01'),
    'sfx/rpg.zip': ('https://opengameart.org/sites/default/files/RPGsounds_Kenney.zip', '3ae398ad63e293f9'),
}


def get(a):
    name, (url, sha) = a; f = B / name; f.parent.mkdir(parents=True, exist_ok=True)
    if f.exists(): return f'have {name}'
    with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'}), timeout=120) as r: d = r.read()
    note = '' if hashlib.sha256(d).hexdigest().startswith(sha) else ' (a different version from the one this film was made with)'; f.write_bytes(d); return f'got  {name}{note}'


if __name__ == '__main__':
    with ThreadPoolExecutor(4) as ex: print('\n'.join(ex.map(get, FILES.items())))
