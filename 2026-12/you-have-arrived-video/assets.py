"""Fetches what the film needs from outside: the voice models, the sound font and the typefaces."""
import pathlib, sys, urllib.request
HERE = pathlib.Path(__file__).resolve().parent; B = HERE / 'build'
G = 'https://raw.githubusercontent.com/google/fonts/main/ofl/'
FONTS = {'Righteous.ttf': G + 'righteous/Righteous-Regular.ttf', 'Jost.ttf': G + 'jost/Jost%5Bwght%5D.ttf', 'Kalam.ttf': G + 'kalam/Kalam-Regular.ttf', 'SpecialElite.ttf': 'https://raw.githubusercontent.com/google/fonts/main/apache/specialelite/SpecialElite-Regular.ttf',
         'NotoSansSC.ttf': G + 'notosanssc/NotoSansSC%5Bwght%5D.ttf', 'ZCOOLKuaiLe.ttf': G + 'zcoolkuaile/ZCOOLKuaiLe-Regular.ttf'}
SF = 'https://ftp.osuosl.org/pub/musescore/soundfont/MuseScore_General/'
MODELS = ('Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign', 'Qwen/Qwen3-TTS-12Hz-1.7B-Base')


def fetch(url, to):
    to = pathlib.Path(to)
    if to.exists() and to.stat().st_size > 1000: return to
    to.parent.mkdir(parents=True, exist_ok=True); print('fetching', to.name, flush=True)
    with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'film-build/1.0'}), timeout=120) as r: to.write_bytes(r.read())
    return to


def main(voices=True):
    for n, u in FONTS.items(): fetch(u, B / 'fonts' / n)
    for n in ('MuseScore_General.sf3', 'MuseScore_General_License.md'): fetch(SF + n, B / 'sf' / n)
    if voices:
        from huggingface_hub import snapshot_download
        for r in MODELS: snapshot_download(r, local_dir=B / 'models' / r.split('/')[1], max_workers=2)


if __name__ == '__main__': main('novoice' not in sys.argv)
