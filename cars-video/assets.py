"""Fetch every third-party input: archive films, photographs, fonts, light maps, sounds. Writes build/credits.json.

python assets.py [archive|photos|misc]   finished downloads are kept. Commons serves thumbnails of a few widths without complaint, so
each photograph is taken at the largest of those that is smaller than the original, one at a time.
"""
import html, json, os, re, sys, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
os.chdir(Path(__file__).resolve().parent); UA = 'HistoryFilm/1.0 (local production)'
GF = 'https://raw.githubusercontent.com/google/fonts/main/ofl/'; PH = 'https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/2k/'
MISC = {**{f'fonts/{n}.ttf': GF + u for n, u in dict(Oswald='oswald/Oswald%5Bwght%5D.ttf', LibreFranklin='librefranklin/LibreFranklin%5Bwght%5D.ttf', AlfaSlabOne='alfaslabone/AlfaSlabOne-Regular.ttf', NotoSansSC='notosanssc/NotoSansSC%5Bwght%5D.ttf').items()}, 'light/studio_small_09.hdr': PH + 'studio_small_09_2k.hdr',
        'land.geojson': 'https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_110m_land.geojson'}


def get(url, path, tries=10):
    path = Path(path)
    if path.exists() and path.stat().st_size: return
    path.parent.mkdir(parents=True, exist_ok=True); part = path.with_name(path.name + '.part')
    for t in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': UA}), timeout=120) as r, open(part, 'wb') as w:
                n, size = 0, int(r.headers.get('Content-Length') or 0)
                while b := r.read(1 << 20): w.write(b); n += len(b)
            if size and n != size: raise OSError('short read')
            part.replace(path); return
        except Exception as e:
            wait = max(45 if '429' in str(e) else 0, min(300, int((getattr(e, 'headers', None) or {}).get('Retry-After') or 6 * (t + 1))))      # knocking again at once only makes Commons stricter; print('waiting', wait, path.name, str(e)[:60], flush=True); time.sleep(wait)
    print('MISSING', path.name, flush=True)


def archive():
    A = json.loads(Path('archive.json').read_text('utf8'))
    with ThreadPoolExecutor(5) as ex: list(ex.map(lambda k: get(f'https://archive.org/download/{A[k][0]}/{urllib.parse.quote(A[k][1])}', f'build/archive/{k}{Path(A[k][1]).suffix.lower()}'), A))
def api(**p):
    for t in range(8):
        try:
            r = json.load(urllib.request.urlopen(urllib.request.Request('https://commons.wikimedia.org/w/api.php?' + urllib.parse.urlencode(dict(p, format='json', action='query')), headers={'User-Agent': UA}), timeout=30))
            if 'query' in r: return r['query']
        except Exception: pass
        time.sleep(3 * (t + 1))
    return {}
def photos():
    P = json.loads(Path('photos.json').read_text('utf8')); C = json.loads(Path('build/credits.json').read_text('utf8')) if Path('build/credits.json').exists() else {}
    for k, (title, note) in P.items():
        out = Path(f'build/photos/{k}.jpg')
        if out.exists() and k in C and C[k]['title'].startswith(title.rstrip('*')[:40]): continue
        if title.endswith('*'): title = api(list='allimages', aiprefix=title[:-1].replace(' ', '_'), ailimit=1).get('allimages', [{}])[0].get('title', 'File:' + title)[5:]
        i = next(iter(api(titles='File:' + title, prop='imageinfo', iiprop='size|extmetadata|url').get('pages', {'': {}}).values())).get('imageinfo')
        if not i: print('NO SUCH PICTURE', k, title, flush=True); continue
        i = i[0]; m = i['extmetadata']; g = lambda n: html.unescape(re.sub('<[^>]+>', '', str(m.get(n, {}).get('value', '')))).strip(); w = next((x for x in (3840, 1920, 1280, 960, 500) if x < i['width']), None)
        u = i['url'].split('?')[0]; f = u.rsplit('/', 1)[1]; url = u if not w else u.replace('/commons/', '/commons/thumb/') + f'/{w}px-{f}' + ('.jpg' if f.lower().endswith(('.tif', '.tiff')) else '.png' if f.lower().endswith('.svg') else '')
        out.unlink(missing_ok=True); get(url, out, 4)
        for x in (1920, 1280, 960):                                  # some sizes are refused whatever one does; a smaller one is usually served
            if not out.exists() and w and x < w: w = x; get(u.replace('/commons/', '/commons/thumb/') + f'/{w}px-{f}', out, 4)
        if not out.exists(): continue
        C[k] = dict(title=title, note=note, author=' '.join(g('Artist').split())[:120], licence=g('LicenseShortName'), date=g('DateTimeOriginal')[:40], page=i['descriptionurl'], width=w or i['width']); Path('build/credits.json').write_text(json.dumps(C, ensure_ascii=False, indent=1), 'utf8'); print('ok', k, w or i['width'], C[k]['licence'], flush=True); time.sleep(4)
def misc():
    with ThreadPoolExecutor(4) as ex: list(ex.map(lambda k: get(MISC[k], 'build/' + k), MISC))
    from sounds import fetch; fetch(get)


if __name__ == '__main__':
    for s in sys.argv[1:] or ('archive', 'photos', 'misc'): dict(archive=archive, photos=photos, misc=misc)[s]()
