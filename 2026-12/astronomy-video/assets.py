"""Fetch every third-party input, record its author and licence in build/credits.json and make working copies.

Sources: Wikimedia Commons, the ESO, ESA/Webb, ESA/Hubble and NOIRLab archives (CC BY 4.0), ESA, Solar System Scope textures,
the HYG star database, d3-celestial constellation lines and Google Fonts."""

import html
import http.client
import json
import os
import re
import subprocess
import time
import urllib.parse
import urllib.request
from pathlib import Path

from PIL import Image

os.chdir(Path(__file__).resolve().parent)
Image.MAX_IMAGE_PIXELS = None
UA = "ScienceFilm/1.0 (local production)"
BROWSER = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"
PICTURES = json.loads(Path("assets.json").read_text(encoding="utf8"))
LONGEST = 8192  # working copies are no wider or taller than this: the GPU's mipmaps do the rest
GF = "https://raw.githubusercontent.com/google/fonts/main/ofl/"
FILES = {
    "fonts/Cormorant.ttf": GF + "cormorantgaramond/CormorantGaramond%5Bwght%5D.ttf",
    "fonts/Cormorant-Italic.ttf": GF + "cormorantgaramond/CormorantGaramond-Italic%5Bwght%5D.ttf",
    "fonts/PlexSans.ttf": GF + "ibmplexsans/IBMPlexSans%5Bwdth,wght%5D.ttf",
    "fonts/NotoSerifSC.ttf": GF + "notoserifsc/NotoSerifSC%5Bwght%5D.ttf",
    "fonts/NotoSansSC.ttf": GF + "notosanssc/NotoSansSC%5Bwght%5D.ttf",
    "data/hyg.csv": "https://raw.githubusercontent.com/astronexus/HYG-Database/main/hyg/CURRENT/hygdata_v41.csv",
    "data/lines.json": "https://raw.githubusercontent.com/ofrohn/d3-celestial/master/data/constellations.lines.json",
}
ARCHIVES = {  # archive: (image page, working file, author's usual prefix)
    "eso": ("https://www.eso.org/public/images/{}/", "https://cdn.eso.org/images/large/{}.jpg"),
    "webb": ("https://esawebb.org/images/{}/", "https://cdn.esawebb.org/archives/images/large/{}.jpg"),
    "hubble": ("https://esahubble.org/images/{}/", "https://cdn.esahubble.org/archives/images/large/{}.jpg"),
    "noirlab": ("https://noirlab.edu/public/images/{}/", "https://noirlab.edu/public/media/archives/images/large/{}.jpg"),
}
SSS = "https://www.solarsystemscope.com/textures/download/"


def clean(s):
    return " ".join(html.unescape(re.sub("<[^>]+>", " ", s)).split())


def get(url, browser=False, referer=None):
    head = {"User-Agent": BROWSER if browser else UA}
    if referer:
        head["Referer"] = referer
    for trial in range(8):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=head), timeout=300) as f:
                data, size = f.read(), f.getheader("Content-Length")
            if size and int(size) != len(data):
                raise OSError("short read")
            return data
        except (OSError, http.client.HTTPException) as ex:
            wait = int((getattr(ex, "headers", None) or {}).get("Retry-After") or 15 * (trial + 1))
            print("retry", url[-60:], ex, wait, flush=True)
            time.sleep(min(wait, 900) + 2)
    raise SystemExit(f"could not fetch {url}")


def curl_program():
    """curl, preferring a build that tolerates servers that close TLS abruptly (Git for Windows ships one)."""
    import shutil

    found = shutil.which("curl") or "curl"
    if "Schannel" in subprocess.run([found, "--version"], capture_output=True, text=True).stdout:
        for alt in (os.environ.get("CURL", ""), r"C:\Program Files\Git\mingw64\bin\curl.exe"):
            if alt and Path(alt).exists():
                return alt
    return found


def readable(path):
    try:
        with Image.open(path) as im:
            im.load()
        return True
    except Exception:
        return False


def fetch(url, path, curl=False, **kw):
    path = Path(path)
    if path.exists() and path.stat().st_size:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    if curl:  # some hosts drop Python's own client; curl is on every supported system
        part = path.with_name(path.name + ".part")
        head = ["-A", "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"] + (["-e", kw["referer"]] if kw.get("referer") else [])
        for trial in range(10):
            # the texture host often drops the connection; a fresh attempt usually succeeds
            done = subprocess.run([curl_program(), "-sSL", *head, "-o", str(part), url]).returncode == 0
            if done and readable(part):
                break
            time.sleep(3 + 2 * trial)
        else:
            raise SystemExit(f"could not fetch {url}")
        part.replace(path)
        print("fetched", path, path.stat().st_size // 1024, "KB", flush=True)
        return
    data = get(url, **kw)
    part = path.with_name(path.name + ".part")
    part.write_bytes(data)
    part.replace(path)
    print("fetched", path, len(data) // 1024, "KB", flush=True)


def commons(titles):
    """Download URL, author and licence of each Commons file, twenty at a time."""
    found = {}
    for i in range(0, len(titles), 20):
        query = urllib.parse.urlencode({
            "action": "query", "format": "json", "prop": "imageinfo", "iiprop": "url|size|extmetadata", "iiurlwidth": 3840,
            "titles": "|".join("File:" + t for t in titles[i : i + 20])})
        data = json.loads(get("https://commons.wikimedia.org/w/api.php?" + query))["query"]
        back = {n["to"]: n["from"] for n in data.get("normalized", [])}
        for p in data["pages"].values():
            if "imageinfo" not in p:
                raise SystemExit("not on Commons: " + p["title"])
            info = p["imageinfo"][0]
            meta = {k: v["value"] for k, v in info["extmetadata"].items()}
            # Commons refuses many full-size downloads from scripts; its 3840-pixel renderings are dependable.
            url = info["url"] if info["width"] <= 3840 else info["thumburl"]
            found[back.get(p["title"], p["title"])[5:]] = {
                "page": info["descriptionurl"], "url": url,
                "author": clean(meta.get("Attribution") or meta.get("Artist", "unknown")),
                "license": meta["LicenseShortName"].replace("No restrictions", "No known copyright restrictions"),
                "license_url": meta.get("LicenseUrl", ""),
            }
        time.sleep(3)
    return found


def archive(kind, ident):
    page, image = (x.format(ident) for x in ARCHIVES[kind])
    text = get(page, browser=True).decode("utf8", "replace")
    credit = re.search(r'class="credit"[^>]*>(.*?)</div>', text, re.S)
    return {"page": page, "url": image, "author": clean(credit.group(1)) if credit else kind.upper(),
            "license": "CC BY 4.0", "license_url": "https://creativecommons.org/licenses/by/4.0/"}


def working(name, raw):
    """A copy no larger than LONGEST on its longest side, kept as RGB or RGBA."""
    out = Path(f"build/pictures/{name}{'.png' if raw.suffix == '.png' else '.jpg'}")
    if out.exists():
        return
    with Image.open(raw) as im:
        im.load()
        im = im.convert("RGBA" if im.mode in ("RGBA", "LA", "P") and raw.suffix == ".png" else "RGB")
        scale = LONGEST / max(im.size)
        if scale < 1:
            im = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
        if out.suffix == ".png":
            im.save(out)
        else:
            im.save(out, quality=95, subsampling=0)


def path_of(name):
    p = Path(f"build/pictures/{name}.jpg")
    return p if p.exists() else p.with_suffix(".png")


def main():
    Path("build/raw").mkdir(parents=True, exist_ok=True)
    Path("build/pictures").mkdir(parents=True, exist_ok=True)
    for path, url in FILES.items():
        fetch(url, "build/" + path)
    store = Path("build/credits.json")
    known = json.loads(store.read_text(encoding="utf8")) if store.exists() else {}
    wanted = [p["commons"] for k, p in PICTURES.items() if "commons" in p and k not in known]
    if wanted:
        found = commons(wanted)
        for k, p in PICTURES.items():
            if "commons" in p and k not in known:
                known[k] = found[p["commons"]]
    for k, p in PICTURES.items():
        if k in known:
            continue
        if "url" in p:
            known[k] = {x: p[x] for x in ("page", "url", "author", "license", "license_url")}
        elif "sss" in p:
            known[k] = {"page": "https://www.solarsystemscope.com/textures/", "url": SSS + p["sss"], "author": "Solar System Scope (INOVE)",
                        "license": "CC BY 4.0", "license_url": "https://creativecommons.org/licenses/by/4.0/"}
        else:
            kind = next(x for x in ARCHIVES if x in p)
            known[k] = archive(kind, p[kind])
            time.sleep(1)
        store.write_text(json.dumps(known, ensure_ascii=False, indent=1), encoding="utf8")
    store.write_text(json.dumps(known, ensure_ascii=False, indent=1), encoding="utf8")
    for k, p in PICTURES.items():
        c = known[k]
        raw = Path("build/raw", k + Path(urllib.parse.urlparse(c["url"]).path).suffix.lower().replace(".jpeg", ".jpg"))
        fetch(c["url"], raw, curl="sss" in p, browser="commons" not in p, referer=c["page"] if "sss" in p else None)
        if "commons" in p:
            time.sleep(2)
        working(k, raw)


if __name__ == "__main__":
    main()
