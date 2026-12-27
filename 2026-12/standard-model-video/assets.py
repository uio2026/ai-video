"""Fetch every third-party input and record its author and licence in build/credits.json."""

import html
import http.client
import json
import os
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path

os.chdir(Path(__file__).resolve().parent)
UA = "ScienceFilm/1.0 (local production)"
PICTURES = json.loads(Path("assets.json").read_text(encoding="utf8"))
GF = "https://raw.githubusercontent.com/google/fonts/main/ofl/"
CMS = "https://opendata.cern.ch/eos/opendata/cms/"
FOUR = CMS + "derived-data/run1-physics-candidates/higgs/13424-v5/"
FILES = {
    "fonts/Spectral-Regular.ttf": GF + "spectral/Spectral-Regular.ttf",
    "fonts/Spectral-Light.ttf": GF + "spectral/Spectral-Light.ttf",
    "fonts/Spectral-Italic.ttf": GF + "spectral/Spectral-Italic.ttf",
    "fonts/PlexMono.ttf": GF + "ibmplexmono/IBMPlexMono-Regular.ttf",
    "fonts/PlexSans.ttf": GF + "ibmplexsans/IBMPlexSans%5Bwdth,wght%5D.ttf",
    "fonts/NotoSerifSC.ttf": GF + "notoserifsc/NotoSerifSC%5Bwght%5D.ttf",
    "fonts/NotoSansSC.ttf": GF + "notosanssc/NotoSansSC%5Bwght%5D.ttf",
    "cms/dimuon.csv": CMS + "Run2010B/Mu/CSV/Apr21ReReco-v1/MuRun2010B.csv",
    "cms/events.ig": FOUR + "Hto4l_120-130GeV.ig",
    **{f"cms/{n}.csv": f"{FOUR}{n}.csv" for n in ("2e2mu_2011", "2e2mu_2012", "4e_2011", "4e_2012", "4mu_2011", "4mu_2012")},
}


def path_of(name):
    return f"build/pictures/{name}{Path(PICTURES[name]['file']).suffix.lower()}"


def fetch(url, path):
    path = Path(path)
    if path.exists() and path.stat().st_size:
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    for trial in range(8):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=180) as f:
                data, size = f.read(), f.getheader("Content-Length")
            if size and int(size) != len(data):
                raise OSError("short read")
            part = path.with_name(path.name + ".part")
            part.write_bytes(data)
            part.replace(path)
            return True
        except (OSError, http.client.HTTPException) as ex:
            # Commons tells a busy client how long to stay away.
            wait = int((getattr(ex, "headers", None) or {}).get("Retry-After") or 15 * (trial + 1))
            print("retry", path.name, ex, wait, flush=True)
            time.sleep(min(wait, 900) + 2)
    raise SystemExit(f"could not fetch {path}")


def lookup(titles):
    """Original URL, size, author and licence of each Commons file."""
    found = {}
    for i in range(0, len(titles), 20):
        query = urllib.parse.urlencode({
            "action": "query", "format": "json", "prop": "imageinfo", "iiprop": "url|size|extmetadata",
            "iiurlwidth": 3840, "titles": "|".join("File:" + t for t in titles[i : i + 20]),
        })
        tmp = Path("build/api.json")
        tmp.unlink(missing_ok=True)
        fetch("https://commons.wikimedia.org/w/api.php?" + query, tmp)
        data = json.loads(tmp.read_text(encoding="utf8"))["query"]
        tmp.unlink()
        back = {n["to"]: n["from"] for n in data.get("normalized", [])}
        clean = lambda s: " ".join(html.unescape(re.sub("<[^>]+>", " ", s)).split())
        for p in data["pages"].values():
            if "imageinfo" not in p:
                raise SystemExit("not on Commons: " + p["title"])
            info = p["imageinfo"][0]
            meta = {k: v["value"] for k, v in info["extmetadata"].items()}
            found[back.get(p["title"], p["title"])[5:]] = {
                "page": info["descriptionurl"], "url": info["url"].split("?")[0], "thumb": info["thumburl"].split("?")[0],
                "size": [info["width"], info["height"]],
                "author": clean(meta.get("Attribution") or meta.get("Artist", "unknown")),
                "license": meta["LicenseShortName"].replace("No restrictions", "No known copyright restrictions"), "license_url": meta.get("LicenseUrl", ""),
            }
        time.sleep(5)
    return found


def main():
    Path("build").mkdir(exist_ok=True)
    for name, url in FILES.items():
        fetch(url, "build/" + name)
    credit = Path("build/credits.json")
    known = json.loads(credit.read_text(encoding="utf8")) if credit.exists() else {}
    missing = [p["file"] for p in PICTURES.values() if p["file"] not in known]
    if missing:
        known.update(lookup(list(dict.fromkeys(missing))))
        credit.write_text(json.dumps(known, ensure_ascii=False, indent=1), encoding="utf8")
    for name, p in PICTURES.items():
        c = known[p["file"]]
        free = c["license"].lower()
        open_terms = ("public domain", "no known copyright restrictions", "attribution", "copyrighted free use", "cc0", "cc by")
        assert free.startswith(open_terms) and "nc" not in free and "nd" not in free, c
        small = c["size"][0] <= 3840 or p.get("full")
        if fetch(c["url"] if small else c["thumb"], path_of(name)):
            print(name, c["size"], c["license"], flush=True)
            time.sleep(12)


if __name__ == "__main__":
    main()
