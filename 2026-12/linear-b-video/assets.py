"""Fetch the typefaces and the sound font into build/. Files that are there already are left alone; a file that another film has fetched is copied."""
import shutil, time, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
HERE = Path(__file__).resolve().parent; B = HERE / 'build'; UA = {'User-Agent': 'film-build/1.0'}
GF = 'https://raw.githubusercontent.com/google/fonts/main/ofl/'; SF = 'https://ftp.osuosl.org/pub/musescore/soundfont/MuseScore_General/'
FILES = {'fonts/LinearB.ttf': GF + 'notosanslinearb/NotoSansLinearB-Regular.ttf', 'fonts/Hand.ttf': GF + 'caveat/Caveat%5Bwght%5D.ttf', 'fonts/Grotesk.ttf': GF + 'schibstedgrotesk/SchibstedGrotesk%5Bwght%5D.ttf', 'fonts/Type.ttf': GF + 'cutivemono/CutiveMono-Regular.ttf', 'fonts/NotoSansSC.ttf': GF + 'notosanssc/NotoSansSC%5Bwght%5D.ttf',
         'sf/MuseScore_General.sf3': SF + 'MuseScore_General.sf3', 'sf/MuseScore_General_License.md': SF + 'MuseScore_General_License.md'}
def fetch(url):
    for k in range(6):
        try: return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=180).read()
        except (urllib.error.URLError, TimeoutError) as e: print(url, e, flush=True); time.sleep(10 + 10 * k)
    raise SystemExit(f'{url}: no answer; run this again later')
def get(name, url):
    f = B / name
    if f.exists(): return
    f.parent.mkdir(parents=True, exist_ok=True)
    for other in HERE.parent.glob(f'*/build/{name}'):
        if name.split('/')[0] == 'sf' or name.endswith('NotoSansSC.ttf'): shutil.copy(other, f); return
    f.write_bytes(fetch(url))
if __name__ == '__main__':
    with ThreadPoolExecutor(4) as ex: list(ex.map(lambda kv: get(*kv), FILES.items()))
    print('assets ready')
