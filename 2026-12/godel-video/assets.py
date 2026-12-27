"""Fetch the typefaces and the sound font into build/. python assets.py"""
import hashlib, pathlib, sys, time, urllib.error, urllib.request
sys.stdout.reconfigure(encoding='utf8'); B = pathlib.Path(__file__).parent / 'build'; UA = {'User-Agent': 'Mozilla/5.0'}
GF = 'https://raw.githubusercontent.com/google/fonts/main/ofl/'; SF = 'https://ftp.osuosl.org/pub/musescore/soundfont/MuseScore_General/'
FONTS = {'Jost.ttf': 'jost/Jost%5Bwght%5D.ttf', 'NotoSansSC.ttf': 'notosanssc/NotoSansSC%5Bwght%5D.ttf'}


def fetch(url, f):
    if f.exists(): return
    f.parent.mkdir(parents=True, exist_ok=True)
    for k in range(5):
        try: d = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120).read(); f.write_bytes(d); print('got', f.name, len(d), hashlib.sha256(d).hexdigest()[:16], flush=True); return
        except urllib.error.URLError as e:
            if getattr(e, 'code', 429) not in (429, 503): raise
            time.sleep(10 * 2 ** k)
    raise SystemExit(f'{f.name}: the server keeps refusing; run this again later')
def main():
    for n, u in FONTS.items(): fetch(GF + u, B / 'fonts' / n)
    for n in ('MuseScore_General.sf3', 'MuseScore_General_License.md'): fetch(SF + n, B / 'sf' / n)
    print('assets ready')


if __name__ == '__main__': main()
