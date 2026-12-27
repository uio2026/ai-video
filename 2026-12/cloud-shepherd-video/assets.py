"""Fetch the typefaces into build/. python assets.py"""
import hashlib, pathlib, sys, time, urllib.error, urllib.request
sys.stdout.reconfigure(encoding='utf8'); B = pathlib.Path(__file__).parent / 'build'; UA = {'User-Agent': 'Mozilla/5.0'}
GF = 'https://raw.githubusercontent.com/google/fonts/main/ofl/'
FONTS = {'Fraunces.ttf': 'fraunces/Fraunces%5BSOFT,WONK,opsz,wght%5D.ttf', 'WenKai.ttf': 'lxgwwenkaitc/LXGWWenKaiTC-Regular.ttf'}


def fetch(url, f):
    if f.exists(): return False
    f.parent.mkdir(parents=True, exist_ok=True)
    for k in range(5):
        try: d = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120).read(); f.write_bytes(d); print('got', f.name, len(d), hashlib.sha256(d).hexdigest()[:16], flush=True); return True
        except (urllib.error.URLError, TimeoutError) as e:
            if getattr(e, 'code', 429) not in (429, 500, 502, 503): raise
            time.sleep(10 * 2 ** k)
    raise SystemExit(f'{f.name}: the server keeps refusing; run this again later')
def main():
    for n, u in FONTS.items(): fetch(GF + u, B / 'fonts' / n)
    print('assets ready')


if __name__ == '__main__': main()
