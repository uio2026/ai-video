"""Fetch the typefaces, the sound font and the 3D models into build/. Files that are there already are left alone; a file that another film has fetched is copied."""
import json, shutil, time, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
HERE = Path(__file__).resolve().parent; B = HERE / 'build'; UA = {'User-Agent': 'film-build/1.0'}
GF = 'https://raw.githubusercontent.com/google/fonts/main/ofl/'; SF = 'https://ftp.osuosl.org/pub/musescore/soundfont/MuseScore_General/'; KH = 'https://raw.githubusercontent.com/KhronosGroup/glTF-Sample-Assets/main/Models/'
FILES = {'fonts/Fraunces.ttf': GF + 'fraunces/Fraunces%5BSOFT%2CWONK%2Copsz%2Cwght%5D.ttf', 'fonts/NotoSansSC.ttf': GF + 'notosanssc/NotoSansSC%5Bwght%5D.ttf', 'fonts/NotoSerifSC.ttf': GF + 'notoserifsc/NotoSerifSC%5Bwght%5D.ttf',
         'models/shoe.glb': KH + 'MaterialsVariantsShoe/glTF-Binary/MaterialsVariantsShoe.glb', 'sf/MuseScore_General.sf3': SF + 'MuseScore_General.sf3', 'sf/MuseScore_General_License.md': SF + 'MuseScore_General_License.md'}
HAVEN = {'rubber_boots': '2k'}                                  # models from Poly Haven (CC0)
def fetch(url):
    for k in range(6):
        try: return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=180).read()
        except (urllib.error.URLError, TimeoutError) as e: print(url, e, flush=True); time.sleep(10 + 10 * k)
    raise SystemExit(f'{url}: no answer; run this again later')
def get(name, url):
    f = B / name
    if f.exists(): return
    f.parent.mkdir(parents=True, exist_ok=True)
    for other in HERE.parent.glob(f'*/build/{name}'): shutil.copy(other, f); return
    f.write_bytes(fetch(url))
def haven(name, size):
    q = json.loads(fetch(f'https://api.polyhaven.com/files/{name}'))['gltf'][size]['gltf']; get(f'models/{name}/{name}.gltf', q['url'])
    for path, v in q['include'].items(): get(f'models/{name}/{path}', v['url'])
if __name__ == '__main__':
    with ThreadPoolExecutor(5) as ex: list(ex.map(lambda kv: get(*kv), FILES.items())); list(ex.map(lambda kv: haven(*kv), HAVEN.items()))
    print('assets ready')
