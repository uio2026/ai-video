"""Fetch the film's archive pictures into build/assets and its fonts into build/fonts.

Every picture is listed in assets.json with its source page, author, date and
licence. Most come from Wikimedia Commons, which refuses many scripted
downloads of original files; this script therefore asks only for thumbnails
at Commons' standard widths (3840, 1920, 1280, 960 or 500 pixels, below the
original's width), waits a minute between files and backs off when told to.
A first run takes about an hour; files already present are kept.

Fields the renderers read from each entry: "uses" lists the script lines a
picture serves ({"line", "group", "figure"}, figure being the number printed on
an Owen Jones plate); "display" says how to show it: "plate_zoom" means show
the whole plate, then zoom into the numbered figure (the figure alone is too
small for a full frame), "framed" means a scan below 1280 px, shown framed on
part of the frame rather than full-screen. Entries without "display" may fill
the frame.

    python assets.py            download what is missing, then check sizes
    python assets.py --check    only check that every picture is present
    python assets.py --meta     (maintainers) refresh url, author, date,
                                licence and width in assets.json from Commons
"""
import datetime
import email.utils
import html
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from PIL import Image

import fonts

HERE = Path(__file__).resolve().parent
LIST = HERE / "assets.json"
OUT = HERE / "build" / "assets"
UA = "wallpaper-groups-film/1.0 (educational film build script)"
STEPS = (3840, 1920, 1280, 960, 500)  # Commons' standard thumbnail widths
PAUSE = 60  # seconds between files from Commons
MIN_WIDTH = {"portrait": 500}  # every other kind needs 1280
API = "https://commons.wikimedia.org/w/api.php?"
Image.MAX_IMAGE_PIXELS = None


def load():
    return json.loads(LIST.read_text(encoding="utf8"))


def retry_after(value, fallback):
    """Seconds to wait from a Retry-After header: a number of seconds or an HTTP date; else the fallback."""
    if not value:
        return fallback
    try:
        return max(0, int(value))
    except ValueError:
        pass
    try:
        when = email.utils.parsedate_to_datetime(value)
        if when.tzinfo is None:
            when = when.replace(tzinfo=datetime.timezone.utc)
        return max(0, round((when - datetime.datetime.now(datetime.timezone.utc)).total_seconds()))
    except (TypeError, ValueError, IndexError, OverflowError):
        return fallback


def get(url, tries=8):
    """Bytes at url, waiting as long as the server asks after HTTP 429 or 503."""
    for trial in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=300) as r:
                data, size = r.read(), r.getheader("Content-Length")
            if size and int(size) != len(data):
                raise OSError("short read")
            return data
        except urllib.error.HTTPError as ex:
            if ex.code not in (429, 500, 502, 503, 504):
                raise
            wait = retry_after(ex.headers.get("Retry-After"), 60 * (trial + 1))
            print(f"  HTTP {ex.code}, waiting {wait} s", flush=True)
            time.sleep(min(wait, 900) + 2)
        except OSError as ex:
            print(f"  {ex}, retrying", flush=True)
            time.sleep(20 * (trial + 1))
    raise SystemExit(f"could not fetch {url}")


def clean(s):
    s = " ".join(html.unescape(re.sub("<[^>]+>", " ", s or "")).split())
    s = re.sub(r"\s*date QS:\S+", "", s)  # Wikidata date residue
    s = re.sub(r"(\d+) (st|nd|rd|th) century", r"\1\2 century", s)
    half = len(s) // 2  # "Unknown author Unknown author"
    if len(s) % 2 == 1 and s[:half] == s[half + 1:]:
        s = s[:half]
    return s.strip(' "')


def target_width(item, original):
    """The largest standard width below the original, capped by the item's own limit."""
    cap = item.get("max_width", 3840)
    for w in STEPS:
        if w <= cap and w < original:
            return w
    return None  # smaller than every step: the original itself


def meta():
    """Fill url, page, author, date, licence and width of every Commons item."""
    items = load()
    commons = [i for i in items if "commons" in i]
    for k in range(0, len(commons), 20):
        batch = commons[k:k + 20]
        q = urllib.parse.urlencode({
            "action": "query", "format": "json", "prop": "imageinfo",
            "iiprop": "url|size|extmetadata",
            "titles": "|".join("File:" + i["commons"] for i in batch)})
        data = json.loads(get(API + q))["query"]
        back = {n["to"]: n["from"] for n in data.get("normalized", [])}
        found = {}
        for p in data["pages"].values():
            if "imageinfo" not in p:
                raise SystemExit("not on Commons: " + p["title"])
            found[back.get(p["title"], p["title"])[5:]] = p["imageinfo"][0]
        for i in batch:
            info = found[i["commons"]]
            m = {key: v["value"] for key, v in info["extmetadata"].items()}
            w = target_width(i, info["width"])
            if w:
                a, b, name = urllib.parse.urlparse(info["url"]).path.split("/")[-3:]
                url = f"https://upload.wikimedia.org/wikipedia/commons/thumb/{a}/{b}/{name}/{w}px-{name}"
                if name.lower().endswith((".tif", ".tiff", ".pdf", ".djvu")):
                    url += ".jpg"
                width = w
            else:
                url, width = info["url"], info["width"]
            i["url"] = url
            i["page"] = info["descriptionurl"]
            i["width"] = width
            # "credit" and "made" are hand-written corrections and win over Commons' fields
            i["author"] = i.get("credit") or clean(m.get("Artist")) or "unknown"
            i["date"] = i.get("made") or clean(m.get("DateTimeOriginal")) or "unknown"
            lic = clean(m.get("LicenseShortName"))
            i["licence"] = i.get("licence_override") or lic
            i["licence_url"] = m.get("LicenseUrl", "")
        time.sleep(3)
    LIST.write_text(json.dumps(items, ensure_ascii=False, indent=1) + "\n", encoding="utf8", newline="\n")
    print(f"updated {len(commons)} items in {LIST.name}")


def path_of(item):
    found = sorted(OUT.glob(item["id"] + ".*"))
    return found[0] if found else None


def download():
    OUT.mkdir(parents=True, exist_ok=True)
    todo = [i for i in load() if not path_of(i)]
    print(f"{len(todo)} pictures to fetch", flush=True)
    for n, item in enumerate(todo):
        suffix = Path(urllib.parse.urlparse(item["url"]).path).suffix.lower().replace(".jpeg", ".jpg")
        out = OUT / (item["id"] + suffix)
        part = out.with_name(out.name + ".part")
        print(f"[{n + 1}/{len(todo)}] {item['id']}", flush=True)
        part.write_bytes(get(item["url"]))
        with Image.open(part) as im:
            im.load()
        part.replace(out)
        if n + 1 < len(todo) and "wikimedia.org" in item["url"]:
            time.sleep(PAUSE)


def check():
    bad = []
    for item in load():
        p = path_of(item)
        if not p:
            bad.append(f"{item['id']}: missing")
            continue
        with Image.open(p) as im:
            w = im.width
        # a few period scans exist only below 1280 px; their entries say so in "why"
        need = item.get("min_width") or MIN_WIDTH.get(item.get("kind"), 1280)
        if w < need:
            bad.append(f"{item['id']}: {w} px wide, needs {need}")
        if not item.get("licence"):
            bad.append(f"{item['id']}: no licence")
    for b in bad:
        print("PROBLEM", b)
    print("all pictures present and wide enough" if not bad else f"{len(bad)} problems")
    return not bad


if __name__ == "__main__":
    if "--meta" in sys.argv:
        meta()
        sys.exit()
    if "--check" not in sys.argv:
        for f in fonts.fetch():
            print("font", Path(f).name)
        download()
    sys.exit(0 if check() else 1)
