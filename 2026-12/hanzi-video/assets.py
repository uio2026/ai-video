"""Fetch the ancient letterforms, the typefaces and the sound font into build/. python assets.py

The letterforms are vector drawings from Wikimedia Commons, traced from published inscriptions and all marked as
being in the public domain. Commons limits quick downloads, so the first run takes a while; finished files are kept.
"""
import hashlib, pathlib, sys, time, urllib.error, urllib.parse, urllib.request
sys.stdout.reconfigure(encoding='utf8'); B = pathlib.Path(__file__).parent / 'build'; UA = {'User-Agent': 'Mozilla/5.0'}
GF = 'https://raw.githubusercontent.com/google/fonts/main/ofl/'; SF = 'https://ftp.osuosl.org/pub/musescore/soundfont/MuseScore_General/'
GLYPHS = [f'{c}-{k}' for k, cs in {
    'oracle': '龜馬魚人木林森日月山休來雨卜貞水女子羊目自王', 'bronze': '龜馬日魚', 'seal': '龜馬日月山水雨木', 'silk': '馬', 'silk-2': '馬', 'slip': '馬', 'ancient': '馬',
    'bronze-warring': '馬', 'bronze-warring-2': '馬', 'bronze-warring-3': '馬'}.items() for c in cs]
FONTS = {'WenKaiTC.ttf': ('lxgwwenkaitc/LXGWWenKaiTC-Regular.ttf', ''), 'WenKaiTC-Bold.ttf': ('lxgwwenkaitc/LXGWWenKaiTC-Bold.ttf', ''), 'NotoSerifSC.ttf': ('notoserifsc/NotoSerifSC%5Bwght%5D.ttf', ''), 'NotoSerifTC.ttf': ('notoseriftc/NotoSerifTC%5Bwght%5D.ttf', ''),
         'Cormorant.ttf': ('cormorantgaramond/CormorantGaramond%5Bwght%5D.ttf', ''), 'DotGothic.ttf': ('dotgothic16/DotGothic16-Regular.ttf', ''), 'Alegreya-Medium.ttf': ('alegreyasans/AlegreyaSans-Medium.ttf', '')}


def fetch(url, f):
    """One file, waiting longer each time the server asks for patience."""
    if f.exists(): return False
    f.parent.mkdir(parents=True, exist_ok=True)
    for k in range(7):
        try: d = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120).read(); f.write_bytes(d); print('got', f.name, len(d), hashlib.sha256(d).hexdigest()[:16], flush=True); return True
        except urllib.error.HTTPError as e:
            if e.code != 429: raise
            time.sleep(max(int(e.headers.get('Retry-After') or 0), min(90, 20 * 1.6 ** k)))
    raise SystemExit(f'{f.name}: the server keeps refusing; run this again later')
def main():
    for n, (u, _) in FONTS.items(): fetch(GF + u, B / 'fonts' / n)
    for n in ('MuseScore_General.sf3', 'MuseScore_General_License.md'): fetch(SF + n, B / 'sf' / n)
    for g in GLYPHS:                                        # Commons limits originals, so ask for its ready-made 960-pixel pictures, slowly
        if (B / 'glyphs' / f'{g}.svg').exists(): continue
        name = urllib.parse.quote(f'{g}.svg'); h = hashlib.md5(f'{g}.svg'.encode()).hexdigest()
        if fetch(f'https://upload.wikimedia.org/wikipedia/commons/thumb/{h[0]}/{h[:2]}/{name}/960px-{name}.png', B / 'glyphs' / f'{g}.png'): time.sleep(20)
    print(len(GLYPHS), 'letterforms ready')


if __name__ == '__main__': main()
