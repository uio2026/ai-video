"""Fetch the typefaces and the coastlines into build/. python assets.py"""
import hashlib, pathlib, sys, time, urllib.error, urllib.request
sys.stdout.reconfigure(encoding='utf8'); B = pathlib.Path(__file__).parent / 'build'; UA = {'User-Agent': 'Mozilla/5.0'}; GF = 'https://raw.githubusercontent.com/google/fonts/main/ofl/'; NE = 'https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/'
FILES = {'countries.geojson': NE + 'ne_50m_admin_0_countries.geojson', 'fonts/Fell.ttf': GF + 'imfelldoublepica/IMFELLDoublePica-Regular.ttf', 'fonts/FellItalic.ttf': GF + 'imfelldoublepica/IMFELLDoublePica-Italic.ttf', 'fonts/FellSC.ttf': GF + 'imfellfrenchcanonsc/IMFeFCsc28P.ttf', 'fonts/XiaoWei.ttf': GF + 'zcoolxiaowei/ZCOOLXiaoWei-Regular.ttf', 'fonts/NotoSansSC.ttf': GF + 'notosanssc/NotoSansSC%5Bwght%5D.ttf', 'fonts/Vollkorn.ttf': GF + 'vollkorn/Vollkorn%5Bwght%5D.ttf'}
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
    print('assets ready')
