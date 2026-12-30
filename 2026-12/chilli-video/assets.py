"""Fetch the typefaces, the sound font and the 3D models into build/. Files that are there already are left alone; a file that another film has fetched is copied."""
import json, shutil, time, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
HERE = Path(__file__).resolve().parent; B = HERE / 'build'; UA = {'User-Agent': 'film-build/1.0'}
GF = 'https://raw.githubusercontent.com/google/fonts/main/ofl/'; SF = 'https://ftp.osuosl.org/pub/musescore/soundfont/MuseScore_General/'
FILES = {'fonts/Inter.ttf': GF + 'inter/Inter%5Bopsz%2Cwght%5D.ttf', 'fonts/CaveatBrush.ttf': GF + 'caveatbrush/CaveatBrush-Regular.ttf', 'fonts/KuaiLe.ttf': GF + 'zcoolkuaile/ZCOOLKuaiLe-Regular.ttf', 'fonts/NotoSansSC.ttf': GF + 'notosanssc/NotoSansSC%5Bwght%5D.ttf',
         'models/human.zip': 'https://download.blender.org/demo/asset-bundles/human-base-meshes/human-base-meshes-bundle-v1.4.1.zip', 'sf/MuseScore_General.sf3': SF + 'MuseScore_General.sf3', 'sf/MuseScore_General_License.md': SF + 'MuseScore_General_License.md'}
HAVEN = {'street_rat': '1k'}                                  # models from Poly Haven (CC0)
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
def human():
    """The head and the hand out of the Blender file, with one step of refinement (needs Blender 5)."""
    if (B / 'raw.npz').exists(): return
    import os, subprocess, zipfile
    if not (B / 'models/human').exists(): zipfile.ZipFile(B / 'models/human.zip').extractall(B / 'models/human')
    b = os.environ.get('BLENDER') or shutil.which('blender') or next((str(p) for p in Path('/').glob('*rogram*/**/blender.exe')), None); assert b, 'Blender 5 is needed on PATH or in the variable BLENDER'
    subprocess.run([b, '-b', '--factory-startup', '-P', str(HERE / 'human.blend.py')], check=True, cwd=HERE); assert (B / 'raw.npz').exists()
if __name__ == '__main__':
    with ThreadPoolExecutor(5) as ex: list(ex.map(lambda kv: get(*kv), FILES.items())); list(ex.map(lambda kv: haven(*kv), HAVEN.items()))
    human(); print('assets ready')
