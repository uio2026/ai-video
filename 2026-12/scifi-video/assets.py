"""Fetch every third-party input, record its author and licence in build/credits.json and make working copies.

Sources: Wikimedia Commons (prints, paintings, photographs, magazine covers and film), Solar System Scope maps and Google Fonts."""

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
UA = "HistoryFilm/1.0 (local production)"
BROWSER = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"
PICTURES = json.loads(Path("assets.json").read_text(encoding="utf8"))
LONGEST = 8192  # working copies are no wider or taller than this: the GPU's mipmaps do the rest
GF = "https://raw.githubusercontent.com/google/fonts/main/ofl/"
FILES = {
    "fonts/Spectral-ExtraLight.ttf": GF + "spectral/Spectral-ExtraLight.ttf",
    "fonts/Spectral-Light.ttf": GF + "spectral/Spectral-Light.ttf",
    "fonts/Spectral-LightItalic.ttf": GF + "spectral/Spectral-LightItalic.ttf",
    "fonts/Spectral-Regular.ttf": GF + "spectral/Spectral-Regular.ttf",
    "fonts/PlexSans.ttf": GF + "ibmplexsans/IBMPlexSans%5Bwdth,wght%5D.ttf",
    "fonts/NotoSerifSC.ttf": GF + "notoserifsc/NotoSerifSC%5Bwght%5D.ttf",
    "fonts/NotoSansSC.ttf": GF + "notosanssc/NotoSansSC%5Bwght%5D.ttf",
    "fonts/IMFellEnglish-Regular.ttf": GF + "imfellenglish/IMFeENrm28P.ttf",
    "fonts/IMFellEnglish-Italic.ttf": GF + "imfellenglish/IMFeENit28P.ttf",
    "fonts/BodoniModa.ttf": GF + "bodonimoda/BodoniModa%5Bopsz,wght%5D.ttf",
    "fonts/BodoniModa-Italic.ttf": GF + "bodonimoda/BodoniModa-Italic%5Bopsz,wght%5D.ttf",
    "fonts/PlayfairDisplay.ttf": GF + "playfairdisplay/PlayfairDisplay%5Bwght%5D.ttf",
    "fonts/Limelight-Regular.ttf": GF + "limelight/Limelight-Regular.ttf",
    "fonts/AlfaSlabOne-Regular.ttf": GF + "alfaslabone/AlfaSlabOne-Regular.ttf",
    "fonts/Michroma-Regular.ttf": GF + "michroma/Michroma-Regular.ttf",
    "fonts/VT323-Regular.ttf": GF + "vt323/VT323-Regular.ttf",
    "fonts/MaShanZheng-Regular.ttf": GF + "mashanzheng/MaShanZheng-Regular.ttf",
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
    if path.suffix.lower() in (".webm", ".ogv", ".part") and Path(str(path).replace(".part", "")).suffix.lower() in (".webm", ".ogv"):
        return subprocess.run(["ffprobe", "-v", "error", str(path)]).returncode == 0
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
            # Commons refuses many full-size downloads from scripts; thumbnails at its standard widths are dependable.
            step = next((w for w in (3840, 1920, 1280, 960, 500) if w < info["width"]), None)
            if step:
                a, b, name = urllib.parse.urlparse(info["url"]).path.split("/")[-3:]
                url = f"https://upload.wikimedia.org/wikipedia/commons/thumb/{a}/{b}/{name}/{step}px-{name}"
                if name.lower().endswith((".tif", ".tiff")):
                    url += ".jpg"
            else:
                url = info["url"].split("?")[0]
            found[back.get(p["title"], p["title"])[5:]] = {
                "page": info["descriptionurl"], "url": url,
                "author": clean(meta.get("Attribution") or meta.get("Artist", "unknown")),
                "license": meta["LicenseShortName"].replace("No restrictions", "No known copyright restrictions"),
                "license_url": meta.get("LicenseUrl", ""),
            }
        time.sleep(3)
    return found


def videos(titles):
    """For each Commons video: its page, author, licence and the best rendering no larger than 1080p."""
    found = {}
    for t in titles:
        query = urllib.parse.urlencode({"action": "query", "format": "json", "prop": "videoinfo", "titles": "File:" + t,
                                        "viprop": "url|size|extmetadata|derivatives"})
        p = next(iter(json.loads(get("https://commons.wikimedia.org/w/api.php?" + query))["query"]["pages"].values()))
        info = p["videoinfo"][0]
        meta = {k: v["value"] for k, v in info["extmetadata"].items()}
        best = [d for d in info.get("derivatives", []) if d.get("height", 9999) <= 1080 and d["type"].startswith("video/webm")]
        best.sort(key=lambda d: d.get("height", 0))
        url = (best[-1]["src"] if best else info["url"]).split("?")[0]  # Commons refuses scripted downloads of many originals
        found[t] = {"page": info["descriptionurl"], "url": url,
                    "author": clean(meta.get("Attribution") or meta.get("Artist", "NASA")),
                    "license": meta["LicenseShortName"], "license_url": meta.get("LicenseUrl", "")}
        time.sleep(3)
    return found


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


def footage(name, raw, p):
    """A working copy of the clip at 30 frames a second, no wider than 1920, with a keyframe every half second."""
    out = Path(f"build/video/{name}.mp4")
    if out.exists():
        return
    out.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(p["start"]), "-t", str(p["length"]), "-i", str(raw), "-an",
                    "-vf", "fps=30,scale='min(1920,iw)':-2:flags=lanczos,format=yuv420p", "-c:v", "libx264", "-preset", "slow",
                    "-crf", "14", "-g", "15", str(out)], check=True)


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
    wanted = [p["video"] for k, p in PICTURES.items() if "video" in p and k not in known]
    if wanted:
        found = videos(wanted)
        for k, p in PICTURES.items():
            if "video" in p and k not in known:
                known[k] = found[p["video"]]
    for k, p in PICTURES.items():
        if k not in known and "sss" in p:
            known[k] = {"page": "https://www.solarsystemscope.com/textures/", "url": SSS + p["sss"], "author": "Solar System Scope (INOVE)",
                        "license": "CC BY 4.0", "license_url": "https://creativecommons.org/licenses/by/4.0/"}
    for k, p in PICTURES.items():  # a still taken from a clip shares the clip's source and terms
        if "frame" in p and p["frame"] in known:
            known[k] = known[p["frame"]]
    store.write_text(json.dumps(known, ensure_ascii=False, indent=1), encoding="utf8")
    for k, p in PICTURES.items():
        if "frame" in p:
            continue
        c = known[k]
        suffix = Path(urllib.parse.urlparse(c["url"]).path).suffix.lower().replace(".jpeg", ".jpg")
        raw = Path("build/raw", k + suffix)
        if "video" in p:
            if not raw.exists():
                fetch(c["url"], raw, curl=True, referer=c["page"])
            if p.get("length"):
                footage(k, raw, p)
            continue
        if path_of(k).exists():
            continue
        fetch(c["url"], raw, curl="sss" in p, referer=c["page"] if "sss" in p else None)
        if "commons" in p:
            time.sleep(2)
        working(k, raw)


def stills():
    """Single frames taken from the downloaded clips."""
    for k, p in PICTURES.items():
        out = Path(f"build/pictures/{k}.png")
        if "frame" not in p or out.exists():
            continue
        raw = next(Path("build/raw").glob(p["frame"] + ".*"))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(p["at"]), "-i", str(raw), "-frames:v", "1", str(out)], check=True)


if __name__ == "__main__":
    main()
    stills()
