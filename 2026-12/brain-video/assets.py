"""Fetch the typefaces into build/. python assets.py"""
import hashlib, pathlib, sys, time, urllib.error, urllib.request
sys.stdout.reconfigure(encoding='utf8'); B = pathlib.Path(__file__).parent / 'build'; UA = {'User-Agent': 'Mozilla/5.0'}; GF = 'https://raw.githubusercontent.com/google/fonts/main/ofl/'
FILES = {'fonts/Bitter.ttf': GF + 'bitter/Bitter%5Bwght%5D.ttf', 'fonts/PlayfairSC.ttf': GF + 'playfairdisplaysc/PlayfairDisplaySC-Black.ttf', 'fonts/Typewriter.ttf': GF.replace('ofl/', 'apache/') + 'specialelite/SpecialElite-Regular.ttf', 'fonts/CourierPrime.ttf': GF + 'courierprime/CourierPrime-Bold.ttf', 'fonts/Caveat.ttf': GF + 'caveat/Caveat%5Bwght%5D.ttf', 'fonts/NotoSerifSC.ttf': GF + 'notoserifsc/NotoSerifSC%5Bwght%5D.ttf'}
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
