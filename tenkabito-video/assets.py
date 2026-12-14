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
UA = "HistoryFilm/1.0 (local production)"
PICTURES = json.loads(Path("assets.json").read_text(encoding="utf8"))
NE = "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_10m_"
GF = "https://raw.githubusercontent.com/google/fonts/main/ofl/"
FILES = {
    "fonts/ShipporiMinchoB1-Bold.ttf": GF + "shipporiminchob1/ShipporiMinchoB1-Bold.ttf",
    "fonts/ShipporiMinchoB1-Medium.ttf": GF + "shipporiminchob1/ShipporiMinchoB1-Medium.ttf",
    "fonts/YujiBoku-Regular.ttf": GF + "yujiboku/YujiBoku-Regular.ttf",
    "fonts/NotoSerifSC.ttf": GF + "notoserifsc/NotoSerifSC%5Bwght%5D.ttf",
    "depth.onnx": "https://huggingface.co/onnx-community/depth-anything-v2-small/resolve/main/onnx/model.onnx",
    "ne/admin_0_countries.geojson": NE + "admin_0_countries.geojson",
    "ne/lakes.geojson": NE + "lakes.geojson",
    "ne/admin_1.geojson": NE + "admin_1_states_provinces.geojson",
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
                "license": meta["LicenseShortName"], "license_url": meta.get("LicenseUrl", ""),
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
        assert "public domain" in free or free.startswith(("cc0", "cc by")) and "n" not in free.split("by")[-1], c
        small = c["size"][0] <= 3840 or p.get("full")
        if fetch(c["url"] if small else c["thumb"], path_of(name)):
            print(name, c["size"], c["license"], flush=True)
            time.sleep(12)


if __name__ == "__main__":
    main()
