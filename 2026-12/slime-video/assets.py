"""Fetch the typefaces and the sound font into build/. Files that are there already are left alone; a sound font that another film has fetched is copied."""
import shutil, time, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
HERE = Path(__file__).resolve().parent; B = HERE / 'build'; UA = {'User-Agent': 'film-build/1.0'}
GF = 'https://raw.githubusercontent.com/google/fonts/main/ofl/'; SF = 'https://ftp.osuosl.org/pub/musescore/soundfont/MuseScore_General/'
FILES = {'fonts/Figtree.ttf': GF + 'figtree/Figtree%5Bwght%5D.ttf', 'fonts/NotoSansSC.ttf': GF + 'notosanssc/NotoSansSC%5Bwght%5D.ttf', 'map/rail.zip': 'https://naciscdn.org/naturalearth/10m/cultural/ne_10m_railroads.zip',
         **{f'map/9-{x}-{y}.png': f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/9/{x}/{y}.png' for x in range(452, 457) for y in range(199, 204)},
         'sf/MuseScore_General.sf3': SF + 'MuseScore_General.sf3', 'sf/MuseScore_General_License.md': SF + 'MuseScore_General_License.md'}
def get(name, url):
    f = B / name
    if f.exists(): return
    f.parent.mkdir(parents=True, exist_ok=True)
    for other in HERE.parent.glob(f'*/build/{name}'): shutil.copy(other, f); return
    for k in range(6):
        try: f.write_bytes(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=180).read()); return
        except (urllib.error.URLError, TimeoutError) as e: print(name, e, flush=True); time.sleep(10 + 10 * k)
    raise SystemExit(f'{url}: no answer; run this again later')
if __name__ == '__main__':
    with ThreadPoolExecutor(5) as ex: list(ex.map(lambda kv: get(*kv), FILES.items()))
    print('assets ready')
