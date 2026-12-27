"""Fetch the pictures, the early recordings, the typefaces and the sound font into build/. Files that are there already are left alone.

Wikimedia Commons refuses many downloads in a row, so the pictures come at a standard width, one after another, and a refusal is waited out.
"""
import hashlib, json, sys, time, urllib.error, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
B = Path(__file__).resolve().parent / 'build'; UA = {'User-Agent': 'film-build/1.0'}
GF = 'https://raw.githubusercontent.com/google/fonts/main/ofl/'; SF = 'https://ftp.osuosl.org/pub/musescore/soundfont/MuseScore_General/'; IA = 'https://archive.org/download/'
FONTS = {'Archivo': 'archivo/Archivo%5Bwdth,wght%5D.ttf', 'Jost': 'jost/Jost%5Bwght%5D.ttf', 'LeagueGothic': 'leaguegothic/LeagueGothic%5Bwdth%5D.ttf', 'Abril': 'abrilfatface/AbrilFatface-Regular.ttf', 'Limelight': 'limelight/Limelight-Regular.ttf',
         'Shrikhand': 'shrikhand/Shrikhand-Regular.ttf', 'SpaceMono': 'spacemono/SpaceMono-Bold.ttf', 'Monoton': 'monoton/Monoton-Regular.ttf', 'Unbounded': 'unbounded/Unbounded%5Bwght%5D.ttf', 'Righteous': 'righteous/Righteous-Regular.ttf',
         'Playfair': 'playfairdisplay/PlayfairDisplay-Italic%5Bwght%5D.ttf', 'JetBrainsMono': 'jetbrainsmono/JetBrainsMono%5Bwght%5D.ttf', 'NotoSansSC': 'notosanssc/NotoSansSC%5Bwght%5D.ttf', 'NotoSerifSC': 'notoserifsc/NotoSerifSC%5Bwght%5D.ttf'}
FILES = {**{f'fonts/{k}.ttf': GF + v for k, v in FONTS.items()}, 'sf/MuseScore_General.sf3': SF + 'MuseScore_General.sf3', 'sf/MuseScore_General_License.md': SF + 'MuseScore_General_License.md',
         'rec/edison-ad.flac': IA + 'iamed1906/iamed1906.flac', 'rec/johnson-1903.mp3': IA + 'loc-jukebox-239311-the-laughing-song/jukebox-239311_the-laughing-song.mp3'}
# name: (file on Wikimedia Commons, width; 0 = the file itself)
COMMONS = {'rec/clair-2008.ogg': ('Au Clair de la Lune (1860).ogg', 0), 'rec/clair-2009.ogg': ('1860-Scott-Au-Clair-de-la-Lune-05-09.ogg', 0), 'rec/caruso.opus': ('E lucevan le stelle (1902).opus', 0),
           'pic/scott.jpg': ('Edouard-Léon Scott de Martinville.jpg', 250), 'pic/phonautograph.jpg': ('Phonautograph 1859.jpg', 960), 'pic/guitar.png': ('The phonautogram of Notes played on a guitar.png', 1280), 'pic/edison.jpg': ('Edison and phonograph edit2.jpg', 1920),
           'pic/johnson.jpg': ('George W. Johnson, 1898.jpg', 500), 'pic/johnson-recording.jpg': ('George W. Johnson recording.jpg', 500), 'pic/berliner.jpg': ('Emile Berliner with phonograph.jpg', 1920), 'pic/caruso.jpg': ('Enrico Caruso II.png', 960),
           'pic/nipper-phonograph.jpg': ('OriginalNipper.jpg', 1920), 'pic/nipper-gramophone.jpg': ("His Master's Voice.jpg", 960), 'pic/theatrophone.jpg': ('Theâtrophone - affiche - Jules Chéret - btv1b9015455g.jpg', 1280),
           'pic/wilson.jpg': ('Pres. Wilson addressing 50,000 people, San Diego Stadium, Sept. 19, 1919 LCCN2007661940.jpg', 3840), 'pic/rice-kellogg.jpg': ('Edward Kellogg & Chester Rice with cone speaker 1925.jpg', 500), 'pic/crosby.jpg': ('Bing Crosby, 1942.jpg', 1280),
           'pic/sigsaly.jpg': ('SIGSALY receiver terminal.jpg', 960), 'pic/operator.jpg': ('RX 1914 tranchée.jpg', 500), 'pic/ibm.jpg': ('IBM Electronic Data Processing Machine - GPN-2000-001881.jpg', 1920), 'pic/pits.jpg': ('CD-ROM pressed pits.jpg', 960)}
def commons(name, width):
    n = name.replace(' ', '_'); h = hashlib.md5(n.encode()).hexdigest(); q = urllib.parse.quote(n); base = 'https://upload.wikimedia.org/wikipedia/commons/'
    return f'{base}thumb/{h[0]}/{h[:2]}/{q}/{width}px-{q}' if width else f'{base}{h[0]}/{h[:2]}/{q}'
def get(name, url, tries=8):
    f = B / name
    if f.exists(): return
    f.parent.mkdir(parents=True, exist_ok=True)
    for k in range(tries):
        try: d = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=180).read(); break
        except (urllib.error.URLError, TimeoutError) as e:
            code = getattr(e, 'code', 429); print(name, code, flush=True)
            if code not in (429, 500, 502, 503, 504): raise SystemExit(f'{url}: {code}')
            time.sleep(20 + 20 * k)
    else: raise SystemExit(f'{url}: the server keeps refusing; run this again later')
    f.write_bytes(d); print('got', name, len(d), flush=True)
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf8')
    def polite():
        for n, (c, w) in COMMONS.items():
            if not (B / n).exists(): get(n, commons(c, w)); time.sleep(3)
    with ThreadPoolExecutor(5) as ex:
        jobs = [ex.submit(polite)] + [ex.submit(get, n, u) for n, u in FILES.items()]
        for j in jobs: j.result()
    print('assets ready')
