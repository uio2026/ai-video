"""Recorded sounds from freesound.org, all CC0, by number. `python assets.py misc` fetches them; build/sounds/credits.json names their makers."""
import html, json, re, time, urllib.request
from pathlib import Path
SOUNDS = dict(crank=395042, cadillac=438042, hooves=549882, crowd=834339, jet=721250, chain=453383, clockwork=586150, bell=532751, stamp=470710, typewriter=720629, workshop=26798, forge=254371, highway=659259, wind=343448, servo=875419, wrench=349398, tin=109436, motor=676747, horn=252865, register=475915, door=505818, hammer=496264)
SF = 'https://ftp.osuosl.org/pub/musescore/soundfont/MuseScore_General/MuseScore_General.sf3'; UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0 Safari/537.36'
def read(u, tries=8):
    for t in range(tries):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': UA}), timeout=60).read()
        except OSError as e: print('again', u[-30:], str(e)[:50], flush=True); time.sleep(3 * (t + 1))
    raise SystemExit('could not fetch ' + u)
def fetch(get):
    get(SF, 'build/sf/MuseScore_General.sf3'); d = Path('build/sounds'); d.mkdir(parents=True, exist_ok=True); book = d / 'credits.json'; K = json.loads(book.read_text('utf8')) if book.exists() else {}
    for name, n in SOUNDS.items():
        out = d / f'{name}.mp3'
        if out.exists() and K.get(name, {}).get('n') == n: continue
        t = html.unescape(read(f'https://freesound.org/s/{n}/').decode('utf8', 'ignore')); assert 'publicdomain/zero' in t or 'Creative Commons 0' in t, n
        u = re.search(r"https://[^\"']+/previews/[^\"']+?" + str(n) + r"[^\"']+?-hq\.mp3", t)[0]; out.unlink(missing_ok=True); out.write_bytes(read(u))
        K[name] = dict(n=n, title=re.search(r'property="og:title" content="([^"]+)"', t)[1], author=re.search(r'/people/([^/"]+)/sounds/' + str(n), t)[1]); book.write_text(json.dumps(K, ensure_ascii=False, indent=1), 'utf8'); print('sound', name, flush=True); time.sleep(1)
