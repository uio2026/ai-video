"""Download everything the film borrows into build/: photographs, typefaces, piano music and the piano itself.

Files already there are kept. Wikimedia Commons limits how fast a script may ask, so the photographs take a few minutes.
"""
import hashlib, json, pathlib, shutil, tarfile, time, urllib.error, urllib.parse, urllib.request
HERE = pathlib.Path(__file__).parent; B = HERE / 'build'
UA = {'User-Agent': 'FilmAssetFetcher/1.0 (educational film; generic client)'}
GF = 'https://raw.githubusercontent.com/google/fonts/main/ofl/'
FONTS = {'SourceSerif4.ttf': 'sourceserif4/SourceSerif4%5Bopsz,wght%5D.ttf', 'NotoSerifSC.ttf': 'notoserifsc/NotoSerifSC%5Bwght%5D.ttf',
         **{f'Spectral-{w}.ttf': f'spectral/Spectral-{w}.ttf' for w in ('Regular', 'Italic', 'Light')}}
MUTOPIA = 'https://www.mutopiaproject.org/ftp/'
MIDI = ['SchubertF/D780/MomentsNo3', 'BrahmsJ/O39/waltz-op39-15', 'SchubertF/D550/forelle', 'SchubertF/D899/SchubertF-D899-1-Impromptu', 'SchubertF/D899/SchubertF-D899-3-Impromptu',
        'SchubertF/D935/SchubertF-D935-2-Impromptu', 'SchubertF/D817/Ungarische', 'SchubertF/D733/SchubertF-D733-1-TroisMarches', 'SchubertF/D764/SchubertF-D764-DerMusensohn',
        'BrahmsJ/O118/intermezzo', 'SchubertF/D257/SchubertF-D257-Heidenroeslein']
PIANO = 'https://archive.org/download/SalamanderGrandPianoV3/SalamanderGrandPianoV3_44.1khz16bit.tar.bz2'
LAYERS = ('v3', 'v6', 'v9', 'v12')


def get(url, out):
    out.parent.mkdir(parents=True, exist_ok=True); tmp = out.with_name(out.name + '.part')
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90) as r, open(tmp, 'wb') as f:
        shutil.copyfileobj(r, f, 1 << 18); n = r.getheader('Content-Length')
        assert n is None or f.tell() == int(n), f'{out.name}: incomplete download'
    tmp.replace(out); print('ok', out.name, out.stat().st_size, flush=True)
def photographs():
    for a in json.loads((HERE / 'assets.json').read_text('utf8'))['pictures']:
        f = B / 'img' / (a['id'] + '.jpg')
        if f.exists(): continue
        name = a['title'].replace(' ', '_'); q = urllib.parse.quote(name); h = hashlib.md5(name.encode()).hexdigest(); base = 'https://upload.wikimedia.org/wikipedia/commons/'
        url = f'{base}thumb/{h[0]}/{h[:2]}/{q}/{a["width"]}px-{q}' if a['width'] else f'{base}{h[0]}/{h[:2]}/{q}'
        for _ in range(12):
            try: get(url, f); time.sleep(8); break
            except urllib.error.HTTPError as e:
                if e.code != 429: raise
                print(a['id'], 'asked to wait', flush=True); time.sleep(45)
        else: raise SystemExit(f'could not download {a["id"]}; run this again later')
def piano():
    out = B / 'piano'; out.mkdir(parents=True, exist_ok=True)
    if len(list(out.glob('*.wav'))) >= 30 * len(LAYERS): return
    tar = B / 'piano.tar.bz2'
    if not tar.exists(): get(PIANO, tar)
    with tarfile.open(tar) as t:
        for m in t:
            n = pathlib.PurePosixPath(m.name).name       # only the file name is used, so nothing can land outside build/piano
            if m.isfile() and n[0] in 'ABCDEFG' and n.endswith(tuple(v + '.wav' for v in LAYERS)):
                with open(out / n, 'wb') as f: shutil.copyfileobj(t.extractfile(m), f)
    tar.unlink(); print('piano', len(list(out.glob('*.wav'))), 'samples')
def main():
    for n, u in FONTS.items():
        if not (B / 'fonts' / n).exists(): get(GF + u, B / 'fonts' / n)
    for m in MIDI:
        n = m.split('/')[-1]
        if not (B / 'midi' / (n + '.mid')).exists(): get(f'{MUTOPIA}{m}/{n}.mid', B / 'midi' / (n + '.mid'))
    photographs(); piano()
if __name__ == '__main__': main()
