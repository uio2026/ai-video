"""Fetch the typefaces and the recordings of 1923 into build/. python assets.py"""
import hashlib, pathlib, sys, time, urllib.error, urllib.request
sys.stdout.reconfigure(encoding='utf8'); B = pathlib.Path(__file__).parent / 'build'; UA = {'User-Agent': 'Mozilla/5.0'}; GF = 'https://raw.githubusercontent.com/google/fonts/main/ofl/'
FILES = {'fonts/RockSalt.ttf': GF.replace('ofl', 'apache') + 'rocksalt/RockSalt-Regular.ttf', 'fonts/ReenieBeanie.ttf': GF + 'reeniebeanie/ReenieBeanie.ttf', 'fonts/LongCang.ttf': GF + 'longcang/LongCang-Regular.ttf', 'fonts/Vollkorn.ttf': GF + 'vollkorn/Vollkorn%5Bwght%5D.ttf', 'fonts/NotoSansSC.ttf': GF + 'notosanssc/NotoSansSC%5Bwght%5D.ttf'}
IA = 'https://archive.org/download/'; REC = {f'sw{i}': IA + f'69607-13-beethoven-9-s-w-iv/69607-13%20Beethoven%209%20S-W%20({r}).flac' for i, r in ((2, 'ii'), (3, 'iii'), (4, 'iv'))} | {f'co{i}': IA + f'd-842-9-beethoven-9th-i/D842-9%20Beethoven%209th%20({r}).flac' for i, r in ((1, 'i'), (2, 'ii'))}
def fetch(url, f):
    if f.exists(): return
    f.parent.mkdir(parents=True, exist_ok=True)
    for k in range(5):
        try: d = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=180).read(); f.write_bytes(d); print('got', f.name, len(d), hashlib.sha256(d).hexdigest()[:16], flush=True); return
        except (urllib.error.URLError, TimeoutError) as e:
            if getattr(e, 'code', 429) not in (429, 500, 502, 503, 504): raise
            time.sleep(10 * 2 ** k)
    raise SystemExit(f'{f.name}: the server keeps refusing; run this again later')
if __name__ == '__main__':
    for n, u in FILES.items(): fetch(u, B / n)
    for n, u in REC.items(): fetch(u, B / f'rec/{n}.flac')
    print('assets ready')
