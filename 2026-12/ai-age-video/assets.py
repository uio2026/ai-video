"""Fetch every third-party input into build/ and record where it came from and on what terms.

Pictures come from Wikimedia Commons (licence read from the file page and checked here),
type from Google Fonts, the world outline from Natural Earth, handwritten digits from MNIST
and one protein structure from the AlphaFold Protein Structure Database.
"""

import gzip
import html
import json
import os
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path

os.chdir(Path(__file__).resolve().parent)
UA = "FilmAssetFetcher/1.0 (educational film; local build)"
PICTURES = json.loads(Path("assets.json").read_text(encoding="utf8"))
GF = "https://raw.githubusercontent.com/google/fonts/main/ofl/"
FILES = {
    "fonts/Inter.ttf": GF + "inter/Inter%5Bopsz,wght%5D.ttf",
    "fonts/Newsreader.ttf": GF + "newsreader/Newsreader%5Bopsz,wght%5D.ttf",
    "fonts/Newsreader-Italic.ttf": GF + "newsreader/Newsreader-Italic%5Bopsz,wght%5D.ttf",
    "fonts/NotoSansSC.ttf": GF + "notosanssc/NotoSansSC%5Bwght%5D.ttf",
    "fonts/NotoSerifSC.ttf": GF + "notoserifsc/NotoSerifSC%5Bwght%5D.ttf",
    "fonts/JetBrainsMono.ttf": GF + "jetbrainsmono/JetBrainsMono%5Bwght%5D.ttf",
    "data/ne_110m_land.geojson": "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_110m_land.geojson",
    "data/mnist-t10k-images.gz": "https://ossci-datasets.s3.amazonaws.com/mnist/t10k-images-idx3-ubyte.gz",
    "data/AF-P42212-F1.pdb": "https://alphafold.ebi.ac.uk/files/AF-P42212-F1-model_v6.pdb",
}
OPEN = ("public domain", "pd", "cc0", "cc by", "attribution", "no known copyright restrictions")


def picture_path(name):
    return Path("build/pictures") / (name + Path(PICTURES[name]["file"]).suffix.lower())


def fetch(url, path):
    path = Path(path)
    if path.exists() and path.stat().st_size:
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    for trial in range(8):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=120) as f:
                data = f.read()
            tmp = path.with_name(path.name + ".part")
            tmp.write_bytes(data)
            tmp.replace(path)
            return True
        except OSError as ex:
            wait = int((getattr(ex, "headers", None) or {}).get("Retry-After") or 10 * (trial + 1))
            print("retry", path.name, ex, wait, flush=True)
            time.sleep(min(wait, 300) + 1)
    raise SystemExit(f"could not fetch {url}")


def lookup(titles):
    """Original URL, a 2400 px rendition, size, author and licence of each Commons file."""
    q = urllib.parse.urlencode({"action": "query", "format": "json", "prop": "imageinfo", "iiprop": "url|size|extmetadata",
                                "iiurlwidth": 2400, "titles": "|".join("File:" + t for t in titles)})
    with urllib.request.urlopen(urllib.request.Request("https://commons.wikimedia.org/w/api.php?" + q, headers={"User-Agent": UA}), timeout=60) as f:
        data = json.load(f)["query"]
    back = {n["to"]: n["from"] for n in data.get("normalized", [])}
    clean = lambda s: " ".join(html.unescape(re.sub("<[^>]+>", " ", s)).split())
    found = {}
    for p in data["pages"].values():
        if "imageinfo" not in p:
            raise SystemExit("not on Commons: " + p["title"])
        info = p["imageinfo"][0]
        meta = {k: v["value"] for k, v in info["extmetadata"].items()}
        found[back.get(p["title"], p["title"])[5:]] = {
            "page": info["descriptionurl"], "url": info["url"], "thumb": info.get("thumburl", info["url"]),
            "size": [info["width"], info["height"]], "author": clean(meta.get("Artist", "unknown")),
            "license": meta.get("LicenseShortName", "?"), "license_url": meta.get("LicenseUrl", ""),
        }
    return found


def main():
    for name, url in FILES.items():
        if fetch(url, "build/" + name):
            print("fetched", name, flush=True)
    raw = Path("build/data/mnist-t10k-images.gz")
    if not raw.with_suffix(".bin").exists():
        raw.with_suffix(".bin").write_bytes(gzip.decompress(raw.read_bytes()))
    record = Path("build/credits.json")
    known = json.loads(record.read_text(encoding="utf8")) if record.exists() else {}
    missing = [p["file"] for p in PICTURES.values() if p["file"] not in known]
    if missing:
        known.update(lookup(missing))
        record.write_text(json.dumps(known, ensure_ascii=False, indent=1), encoding="utf8")
    for name, p in PICTURES.items():
        c = known[p["file"]]
        terms = c["license"].lower()
        assert terms.startswith(OPEN) and "-nc" not in terms and " nc" not in terms and "nd" not in terms.split(), (name, c["license"])
        big = max(c["size"]) > 2600
        if fetch(c["thumb"] if big else c["url"], picture_path(name)):
            print("fetched", name, c["size"], c["license"], flush=True)
            time.sleep(3)


if __name__ == "__main__":
    main()
