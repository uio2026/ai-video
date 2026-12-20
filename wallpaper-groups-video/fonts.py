"""Fetch the film's fonts (both SIL Open Font License 1.1) into build/fonts.

Source Serif 4 and Source Han Serif SC come from Adobe's official GitHub
releases. Files already present are kept. Run `python fonts.py`.
"""
import io
import shutil
import sys
import urllib.request
import zipfile
from pathlib import Path

from style import FONT_EN, FONT_ZH

SOURCES = {
    FONT_EN: ("https://github.com/adobe-fonts/source-serif/releases/download/4.005R/"
              "source-serif-4.005_Desktop.zip", "TTF/SourceSerif4-Regular.ttf"),
    FONT_ZH: ("https://github.com/adobe-fonts/source-han-serif/releases/download/2.003R/"
              "09_SourceHanSerifSC.zip", "SourceHanSerifSC-Regular.otf"),
}


def _download(url):
    print("downloading", url, file=sys.stderr)
    req = urllib.request.Request(url, headers={"User-Agent": "font-fetch"})
    with urllib.request.urlopen(req) as r:
        return io.BytesIO(r.read())


def fetch():
    """Download every missing font; return the list of font paths."""
    for path, (url, member) in SOURCES.items():
        out = Path(path)
        if out.exists() and out.stat().st_size > 0:
            continue
        out.parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(_download(url)) as z:
            names = [n for n in z.namelist() if n.endswith(member)]
            if not names:
                raise FileNotFoundError(f"{member} not in {url}")
            tmp = out.with_suffix(out.suffix + ".part")
            with z.open(sorted(names, key=len)[0]) as src, open(tmp, "wb") as dst:
                shutil.copyfileobj(src, dst)
            tmp.replace(out)
    return list(SOURCES)


if __name__ == "__main__":
    for p in fetch():
        print(p)
