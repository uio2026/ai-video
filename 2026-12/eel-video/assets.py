"""Fetch the typefaces and the sound font into build/. Files that are there already are left alone; a sound font that another film has fetched is copied."""
import shutil, time, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
HERE = Path(__file__).resolve().parent; B = HERE / 'build'; UA = {'User-Agent': 'film-build/1.0'}
GF = 'https://raw.githubusercontent.com/google/fonts/main/ofl/'; SF = 'https://ftp.osuosl.org/pub/musescore/soundfont/MuseScore_General/'
FILES = {'fonts/Newsreader.ttf': GF + 'newsreader/Newsreader%5Bopsz%2Cwght%5D.ttf', 'fonts/NewsreaderItalic.ttf': GF + 'newsreader/Newsreader-Italic%5Bopsz%2Cwght%5D.ttf', 'fonts/NotoSerifSC.ttf': GF + 'notoserifsc/NotoSerifSC%5Bwght%5D.ttf',
         'land.geojson': 'https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_110m_land.geojson',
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
