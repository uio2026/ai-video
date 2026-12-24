"""Downloads, one after another, into build/. Files that are there already are left alone."""
import hashlib, pathlib, sys, time, urllib.error, urllib.request
sys.stdout.reconfigure(encoding='utf8'); B = pathlib.Path(__file__).resolve().parent / 'build'; UA = {'User-Agent': 'film-build/1.0'}
GF = 'https://raw.githubusercontent.com/google/fonts/main/ofl/'; SF = 'https://ftp.osuosl.org/pub/musescore/soundfont/MuseScore_General/'
SOUNDFONT = {'sf/MuseScore_General.sf3': SF + 'MuseScore_General.sf3', 'sf/MuseScore_General_License.md': SF + 'MuseScore_General_License.md'}
def get(url):
    for k in range(6):
        try: return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=180).read()
        except (urllib.error.URLError, TimeoutError) as e:
            if getattr(e, 'code', 429) not in (429, 500, 502, 503, 504): raise
            time.sleep(10 * 2 ** k)
    raise SystemExit(f'{url}: the server keeps refusing; run this again later')
def fetch(files, pause=0.):
    for n, u in files.items():
        f = B / n
        if f.exists(): continue
        f.parent.mkdir(parents=True, exist_ok=True); d = get(u); f.write_bytes(d); print('got', n, len(d), hashlib.sha256(d).hexdigest()[:16], flush=True); time.sleep(pause)
    print('assets ready')
