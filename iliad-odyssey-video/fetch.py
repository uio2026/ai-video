"""Download the public-domain sources into assets/raw/ (skips files already there).

  - Piroli's engravings after Flaxman (Iliad 1793, Odyssey 1793), Bibliothèque nationale de France copy
    on Wikimedia Commons, pages 10-74 of 82, as 3840-pixel renditions
  - Reveil's re-engravings after Flaxman (Paris, c. 1835), two PDFs on Wikimedia Commons; the pages used
    are extracted to assets/raw/reveil/
  - Natural Earth 1:10m land and minor islands (public domain)
"""

import hashlib
import json
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

RAW = Path("assets/raw")
API = "https://commons.wikimedia.org/w/api.php"
UA = {"User-Agent": "film-asset-fetch/1.0 (educational film; low request rate)"}
BNF = ("File:The Iliad of Homer - engraved by Thomas Piroli, from the ; from the composition of John Flaxman, "
       "sculptor - btv1b8457384b ({:02d} of 82).jpg")
REVEIL = {
    "il": "L'Iliade d'Homère gravé par Reveil d'après les compositions de John Flaxman.pdf",
    "od": "L'Odissée d'Homère gravée par Reveil d'après les compositions de John Flaxman.pdf",
}
REVEIL_PAGES = {"il": [8, 10, 16, 34, 80], "od": [5, 9, 33, 41]}  # zero-based PDF page numbers
NATURAL_EARTH = "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/{}"


def get(url, tries=8):
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=180) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            wait = 15 * (k + 1)
            if e.code == 429:
                wait = max(wait, min(int(e.headers.get("retry-after") or 0), 120))
            print("  waiting", wait, "s after HTTP", e.code, flush=True)
            time.sleep(wait)
        except Exception as e:  # network hiccup
            print("  retry:", e, flush=True)
            time.sleep(10 * (k + 1))
    raise SystemExit(f"could not download {url}")


def commons_original(title):
    name = title.split(":", 1)[1].replace(" ", "_")
    h = hashlib.md5(name.encode("utf-8")).hexdigest()
    return f"https://upload.wikimedia.org/wikipedia/commons/{h[0]}/{h[:2]}/{urllib.parse.quote(name)}"


def bnf_plates():
    out = RAW / "bnf"
    out.mkdir(parents=True, exist_ok=True)
    pages = list(range(10, 75))
    missing = [n for n in pages if not (out / f"{n:02d}.jpg").exists()]
    if not missing:
        return
    urls = {}
    for i in range(0, len(missing), 40):
        q = dict(action="query", titles="|".join(BNF.format(n) for n in missing[i:i + 40]), prop="imageinfo",
                 iiprop="url", iiurlwidth=3840, format="json")
        data = json.loads(get(API + "?" + urllib.parse.urlencode(q)))
        for p in data["query"]["pages"].values():
            urls[int(p["title"].split("(")[-1].split(" ")[0])] = p["imageinfo"][0]["thumburl"]
    for n in missing:
        (out / f"{n:02d}.jpg").write_bytes(get(urls[n]))
        print("BnF page", n, flush=True)
        time.sleep(2)


def reveil():
    import pymupdf
    out = RAW / "reveil"
    out.mkdir(parents=True, exist_ok=True)
    for tag, title in REVEIL.items():
        pdf = RAW / f"reveil_{tag}.pdf"
        if not pdf.exists():
            pdf.write_bytes(get(commons_original("File:" + title)))
            print("Reveil", tag, flush=True)
        doc = pymupdf.open(pdf)
        for p in REVEIL_PAGES[tag]:
            dst = out / f"{tag}{p:02d}.jpeg"
            if not dst.exists():
                img = doc.extract_image(doc[p].get_images()[0][0])
                dst.write_bytes(img["image"])


def natural_earth():
    out = RAW / "geo"
    out.mkdir(parents=True, exist_ok=True)
    for name in ("ne_10m_land.geojson", "ne_10m_minor_islands.geojson"):
        if not (out / name).exists():
            (out / name).write_bytes(get(NATURAL_EARTH.format(name)))
            print("Natural Earth", name, flush=True)


if __name__ == "__main__":
    bnf_plates()
    reveil()
    natural_earth()
    print("sources ready")
