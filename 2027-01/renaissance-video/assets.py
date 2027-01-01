"""Fetch everything that others made: the pictures named in pictures.json, the typefaces, the sound font and two small networks.

Files that are there already are left alone, and a file that another film has fetched is copied. Wikimedia Commons asks clients to use its
standard sizes and to be patient, so the pictures come one after the other. python assets.py [key ...] fetches only these pictures.
"""
import hashlib, json, shutil, sys, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path
HERE = Path(__file__).resolve().parent; B = HERE / 'build'; UA = {'User-Agent': 'film-build/1.0'}
GF = 'https://raw.githubusercontent.com/google/fonts/main/ofl/'; SF = 'https://ftp.osuosl.org/pub/musescore/soundfont/MuseScore_General/'
FILES = {'fonts/EBGaramond.ttf': GF + 'ebgaramond/EBGaramond%5Bwght%5D.ttf', 'fonts/EBGaramond-Italic.ttf': GF + 'ebgaramond/EBGaramond-Italic%5Bwght%5D.ttf', 'fonts/NotoSerifSC.ttf': GF + 'notoserifsc/NotoSerifSC%5Bwght%5D.ttf',
         'sf/MuseScore_General.sf3': SF + 'MuseScore_General.sf3', 'sf/MuseScore_General_License.md': SF + 'MuseScore_General_License.md',
         'depth.onnx': 'https://huggingface.co/onnx-community/depth-anything-v2-small/resolve/main/onnx/model.onnx', 'enlarge.onnx': 'https://huggingface.co/SceneWorks/real-esrgan-onnx/resolve/main/real_esrgan_x4.onnx'}
PICTURES = json.loads((HERE / 'pictures.json').read_text('utf8'))
def fetch(url, tries=14):
    for k in range(tries):
        try: return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=180).read()
        except urllib.error.HTTPError as e:
            if e.code in (400, 404): raise
            wait = min(int(e.headers.get('Retry-After') or 20 + 15 * k), 300)
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e: wait = 10 + 10 * k
        print('   waiting', wait, url[-60:], flush=True); time.sleep(wait)
    raise SystemExit(f'{url}: no answer; run this again later')
def get(name, url):
    f = B / name
    if f.exists(): return
    f.parent.mkdir(parents=True, exist_ok=True)
    for other in HERE.parents[1].glob(f'20*/*/build/{name}'):
        if name.split('/')[0] == 'sf' or name.endswith(('.onnx', 'NotoSansSC.ttf')): shutil.copy(other, f); return
    f.write_bytes(fetch(url))
def path(k): return B / f'pictures/{k}.jpg' if not PICTURES[k]['file'].lower().endswith('.png') else B / f'pictures/{k}.png'
def address(p, most=3840):
    """Where Commons keeps a picture at the largest of its standard widths that is smaller than the original; a small picture is fetched as it is."""
    n = p['file'].replace(' ', '_'); h = hashlib.md5(n.encode()).hexdigest(); q = urllib.parse.quote(n); w = next((w for w in (3840, 1920, 1280, 960) if w < p['size'][0] and w <= most), None); tif = n.lower().endswith(('.tif', '.tiff')); base = 'https://upload.wikimedia.org/wikipedia/commons/'
    return f"{base}thumb/{h[0]}/{h[:2]}/{q}/{'lossy-page1-' if tif else ''}{w}px-{q}{'.jpg' if tif else ''}" if w else f'{base}{h[0]}/{h[:2]}/{q}'
def picture(k):
    f = path(k)
    if f.exists(): return False
    f.parent.mkdir(parents=True, exist_ok=True); p = PICTURES[k]; d = None
    for most in (3840, 1920, 1280, 960):
        try: d = fetch(address(p, most)); break
        except urllib.error.HTTPError as e: print('  ', k, e.code, 'at', most, flush=True)
    assert d, k; t = f.with_suffix('.part'); t.write_bytes(d); t.replace(f); print(k, round(len(d) / 1e6, 1), 'MB', flush=True); return True
def cut():
    """Blender needs the letters of one weight for the words on the second egg."""
    f = B / 'fonts/EBGaramond-Static.ttf'
    if f.exists(): return
    from fontTools.ttLib import TTFont
    from fontTools.varLib.instancer import instantiateVariableFont
    instantiateVariableFont(TTFont(B / 'fonts/EBGaramond.ttf'), {'wght': 600}).save(f)
if __name__ == '__main__':
    for kv in FILES.items() if not sys.argv[1:] else (): get(*kv)
    cut()
    for k in sys.argv[1:] or PICTURES: k in PICTURES and picture(k) and time.sleep(3)
    print('assets ready')
