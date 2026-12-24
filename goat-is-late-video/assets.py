"""Fetch the typefaces and the recorded gongs into build/. python assets.py"""
import hashlib, io, pathlib, sys, time, urllib.error, urllib.request, zipfile
sys.stdout.reconfigure(encoding='utf8'); B = pathlib.Path(__file__).resolve().parent / 'build'; UA = {'User-Agent': 'film-build/1.0'}
GF = 'https://raw.githubusercontent.com/google/fonts/main/ofl/'
FONTS = {'MaShanZheng.ttf': 'mashanzheng/MaShanZheng-Regular.ttf', 'Chango.ttf': 'chango/Chango-Regular.ttf'}
GONGS = 'https://zenodo.org/api/records/1285212/files/beijing_opera_percussion_instrument_1.0.zip/content', '51dc70d02a06b9d96befadf320a6996f'
SF = 'https://ftp.osuosl.org/pub/musescore/soundfont/MuseScore_General/'; GOATS = 'https://upload.wikimedia.org/wikipedia/commons/b/bc/Herd_of_goats_bleating.ogg'
def fetch(url):
    for k in range(5):
        try: return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=180).read()
        except (urllib.error.URLError, TimeoutError) as e:
            if getattr(e, 'code', 429) not in (429, 500, 502, 503): raise
            time.sleep(10 * 2 ** k)
    raise SystemExit(f'{url}: the server keeps refusing; run this again later')
def main():
    (B / 'fonts').mkdir(parents=True, exist_ok=True)
    for n, u in FONTS.items():
        if not (B / 'fonts' / n).exists(): (B / 'fonts' / n).write_bytes(fetch(GF + u)); print('got', n, flush=True)
    for n, u in {'sf/MuseScore_General.sf3': SF + 'MuseScore_General.sf3', 'sf/MuseScore_General_License.md': SF + 'MuseScore_General_License.md', 'goat/herd.ogg': GOATS}.items():
        if not (B / n).exists(): (B / n).parent.mkdir(exist_ok=True); (B / n).write_bytes(fetch(u)); print('got', n, flush=True)
    d = B / 'gongs'
    if not d.exists():
        z = fetch(GONGS[0]); assert hashlib.md5(z).hexdigest() == GONGS[1], 'the gongs are not the file that was expected'; tmp = B / 'gongs.tmp'; tmp.mkdir(exist_ok=True)
        with zipfile.ZipFile(io.BytesIO(z)) as f:
            for i in f.infolist():
                n = pathlib.PurePosixPath(i.filename).name
                if n.lower().endswith(('.wav', '.txt', '.md', '.pdf')) and not n.startswith('.'): (tmp / n).write_bytes(f.read(i))
        tmp.rename(d); print('got', len(list(d.glob('*.wav'))), 'gong strokes', flush=True)
    print('assets ready')
if __name__ == '__main__': main()
