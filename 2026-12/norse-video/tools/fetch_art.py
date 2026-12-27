"""Download the artworks in art/catalog.json from Wikimedia Commons and prepare them for the renderer.

    python tools/fetch_art.py            download (cached) + prepare
    python tools/fetch_art.py --prep     prepare only (after editing crop rectangles)

Writes
  build/art_src/<id>.<ext>          the downloaded file (cached; never re-downloaded)
  build/art/<id>.jpg                main picture, at most MAIN px on its long side
  build/art/<id>__d<k>.jpg          high-resolution detail crops (catalog `details`)
  build/art/<id>__t<k>.jpg          vertical strips of very wide pictures (the handscroll)
  web/art.js                        sizes, file names, wall-label text and credits for the page
  art/credits.json, CREDITS.md      author, licence and source page of every picture (from Commons)

Then runs tools/check_art.py and fails if any picture does not pass it.
"""
import html, json, os, re, sys, time, urllib.error, urllib.parse, urllib.request
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "build", "art_src")
DST = os.path.join(ROOT, "build", "art")
UA = "NorseMythFilmBuilder/1.0 (offline educational video render)"
API = "https://commons.wikimedia.org/w/api.php"
MAIN = 2400          # long side of main pictures
DETAIL = 2600        # long side of detail crops
SCROLL_H = 1100      # height of the handscroll strips
TILE_W = 4000
for d in (SRC, DST):
    os.makedirs(d, exist_ok=True)


def http(url, binary=False):
    for a in range(10):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=300) as r:
                data = r.read()
            return data if binary else json.loads(data)
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503, 504):
                raise
            wait = 30 * (a + 1)
            print(f"  HTTP {e.code}, waiting {wait}s")
            time.sleep(wait)
    raise SystemExit("giving up on " + url)


def strip_html(s):
    s = re.sub(r"<[^>]+>", "", s or "")
    return re.sub(r"\s+", " ", html.unescape(s)).strip()


with open(os.path.join(ROOT, "art", "catalog.json"), encoding="utf-8") as f:
    works = json.load(f)["works"]

# ------------------------------------------------------------------ metadata + download
cred_path = os.path.join(ROOT, "art", "credits.json")
credits = json.load(open(cred_path, encoding="utf-8")) if os.path.exists(cred_path) else {}
if "--prep" not in sys.argv:
    for w in works:
        have = [f for f in os.listdir(SRC) if os.path.splitext(f)[0] == w["id"]]
        if have and w["id"] in credits and credits[w["id"]]["file"] == w["file"]:
            continue
        for f in have:
            os.remove(os.path.join(SRC, f))
        q = {"action": "query", "format": "json", "titles": "File:" + w["file"], "prop": "imageinfo",
             "iiprop": "url|size|extmetadata", "iiextmetadatafilter": "Artist|LicenseShortName|LicenseUrl|Credit|ObjectName"}
        if w.get("dl"):
            q["iiurlwidth"] = w["dl"]
        d = http(API + "?" + urllib.parse.urlencode(q))
        page = next(iter(d["query"]["pages"].values()))
        if "imageinfo" not in page:
            raise SystemExit(f"{w['id']}: no such file on Commons: {w['file']}")
        ii = page["imageinfo"][0]
        md = ii.get("extmetadata", {})
        url = ii.get("thumburl") or ii["url"]
        ext = os.path.splitext(urllib.parse.urlparse(url).path)[1].lower() or ".jpg"
        print(f"{w['id']}: {ii['width']}x{ii['height']} -> {url[-60:]}")
        data = http(url, binary=True)
        with open(os.path.join(SRC, w["id"] + ext), "wb") as f:
            f.write(data)
        credits[w["id"]] = {
            "file": w["file"], "page": ii["descriptionurl"],
            "author": strip_html(md.get("Artist", {}).get("value", "")),
            "license": strip_html(md.get("LicenseShortName", {}).get("value", "")),
            "license_url": md.get("LicenseUrl", {}).get("value", ""),
            "credit": strip_html(md.get("Credit", {}).get("value", "")),
            "original_size": [ii["width"], ii["height"]],
        }
        with open(cred_path, "w", encoding="utf-8") as f:
            json.dump(credits, f, ensure_ascii=False, indent=1)
        time.sleep(6)   # upload.wikimedia.org rate-limits fast downloads
    for w in works:
        if w.get("hires") and not any(os.path.splitext(f)[0] == w["id"] + "_hi" for f in os.listdir(SRC)):
            q = {"action": "query", "format": "json", "titles": "File:" + w["file"], "prop": "imageinfo", "iiprop": "url|size"}
            ii = next(iter(http(API + "?" + urllib.parse.urlencode(q))["query"]["pages"].values()))["imageinfo"][0]
            print(f"{w['id']}: full resolution {ii['width']}x{ii['height']}, {ii['size'] / 1e6:.0f} MB")
            ext = os.path.splitext(urllib.parse.urlparse(ii["url"]).path)[1].lower()
            with open(os.path.join(SRC, w["id"] + "_hi" + ext), "wb") as f:
                f.write(http(ii["url"], binary=True))
            time.sleep(2)


def key_background(im):
    """Make the flat backdrop around a fragment transparent (only regions connected to the border)."""
    import numpy as np
    from scipy import ndimage
    a = np.asarray(im, dtype=np.float32)
    border = np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]])
    bg = np.median(border, axis=0)
    dist = np.sqrt(((a - bg) ** 2).sum(axis=2))
    lab, _ = ndimage.label(dist < 26)
    edge_labels = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    outside = np.isin(lab, list(edge_labels))
    outside = ndimage.binary_opening(outside, iterations=2)
    alpha = ndimage.gaussian_filter((~outside).astype(np.float32), 1.2)
    out = np.dstack([a, alpha * 255]).clip(0, 255).astype(np.uint8)
    return Image.fromarray(out, "RGBA")


TONES = {   # gradient maps for monochrome plates: shadow -> highlight, chosen to sit with the oil paintings
    "ember": [(0, (12, 7, 4)), (0.35, (88, 38, 18)), (0.7, (196, 122, 62)), (1, (248, 226, 186))],
    "gold": [(0, (14, 11, 8)), (0.35, (84, 62, 34)), (0.7, (198, 160, 98)), (1, (250, 238, 204))],
    "frost": [(0, (7, 10, 15)), (0.35, (40, 56, 74)), (0.7, (138, 158, 174)), (1, (234, 236, 234))],
}


def tone(im, name):
    """Map a monochrome picture's tones onto a colour ramp (after stretching its levels)."""
    import numpy as np
    from PIL import ImageOps
    g = ImageOps.autocontrast(im.convert("L"), cutoff=(0.4, 0.4))
    x = np.asarray(g, dtype=np.float32) / 255
    stops = TONES[name]
    pos = [p for p, _ in stops]
    out = np.stack([np.interp(x, pos, [c[k] for _, c in stops]) for k in range(3)], axis=2)
    return Image.fromarray(out.clip(0, 255).astype(np.uint8), "RGB")


def uploader(file):
    q = {"action": "query", "format": "json", "titles": "File:" + file, "prop": "imageinfo", "iiprop": "user", "iilimit": 50}
    ii = next(iter(http(API + "?" + urllib.parse.urlencode(q))["query"]["pages"].values()))["imageinfo"]
    return ii[-1]["user"]


for w in works:   # a photo credited to the painter ("Own work") is really by the person who uploaded it
    c = credits[w["id"]]
    if not re.search(r"public domain|^pd|cc0", c["license"], re.I) and c["author"].strip() == w["artist"]["en"] and "photographer" not in c:
        c["photographer"] = uploader(w["file"])
        with open(cred_path, "w", encoding="utf-8") as f:
            json.dump(credits, f, ensure_ascii=False, indent=1)


def credit_line(w, c):
    lic = c["license"]
    if re.search(r"public domain|^pd|cc0", lic, re.I):
        return "Wikimedia Commons · " + ("CC0" if "CC0" in lic else "Public domain")
    who = c.get("photographer") or c["author"] or c.get("credit") or "unknown"   # CC BY needs a name: fall back to Commons' credit line
    who = re.sub(r"\s*\(talk\)|\s*\(.*?contribs.*?\)", "", who)[:60]
    return f"Photo: {who} · {lic} · Wikimedia Commons"


# ------------------------------------------------------------------ prepare
ART = {}
for w in works:
    src = next(os.path.join(SRC, f) for f in os.listdir(SRC) if os.path.splitext(f)[0] == w["id"])
    im = Image.open(src)
    im = im.convert("RGB")
    if w.get("crop"):
        x0, y0, x1, y1 = w["crop"]
        im = im.crop((round(x0 * im.width), round(y0 * im.height), round(x1 * im.width), round(y1 * im.height)))
    if w.get("tone"):
        im = tone(im, w["tone"])
    if w.get("levels"):   # a dark or faded photograph of a painting: stretch its levels without shifting its colours
        import numpy as np
        a = np.asarray(im, dtype=np.float32)
        lum = a.mean(axis=2)
        lo, hi = np.percentile(lum, 0.5), np.percentile(lum, 99.7)
        a = ((a - lo) / max(1, hi - lo)).clip(0, 1) ** 0.9 * 255
        im = Image.fromarray(a.astype(np.uint8), "RGB")
    W, H = im.size
    hi = next((os.path.join(SRC, f) for f in os.listdir(SRC) if os.path.splitext(f)[0] == w["id"] + "_hi"), None)
    entry = {"src": f"../build/art/{w['id']}.jpg", "label": {k: w[k] for k in ("title", "artist", "date", "medium", "place")},
             "credit": credit_line(w, credits[w["id"]])}
    if w.get("scroll"):
        h = SCROLL_H
        sw = round(W * h / H)
        big = im.resize((sw, h), Image.LANCZOS)
        tiles = []
        for k, x in enumerate(range(0, sw, TILE_W)):
            tw = min(TILE_W, sw - x)
            fn = f"{w['id']}__t{k}.jpg"
            big.crop((x, 0, x + tw, h)).save(os.path.join(DST, fn), quality=90)
            tiles.append({"x": x / sw, "w": tw / sw, "src": f"../build/art/{fn}"})
        entry["tiles"] = tiles
        s = MAIN / max(sw, h) * 4
        big.resize((round(sw * s), round(h * s)), Image.LANCZOS).save(os.path.join(DST, w["id"] + ".jpg"), quality=90)
        entry["w"], entry["h"] = sw, h
    else:
        s = min(1.0, w.get("main", MAIN) / max(W, H))
        main = im.resize((round(W * s), round(H * s)), Image.LANCZOS) if s < 1 else im
        if w.get("key"):
            main = key_background(main)
            main.save(os.path.join(DST, w["id"] + ".png"), optimize=True)
            entry["src"] = f"../build/art/{w['id']}.png"
        else:
            main.save(os.path.join(DST, w["id"] + ".jpg"), quality=92)
        entry["w"], entry["h"] = main.size
        # a blurred, mirrored-out copy that fills the frame behind a picture that does not cover it
        from PIL import ImageFilter, ImageOps
        bg = main.convert("RGB")
        bg.thumbnail((420, 420), Image.LANCZOS)
        px, py = bg.width // 2, bg.height // 2
        import numpy as np
        a = np.pad(np.asarray(bg), ((py, py), (px, px), (0, 0)), mode="reflect")
        bg = Image.fromarray(a).filter(ImageFilter.GaussianBlur(radius=max(a.shape[:2]) / 28))
        bg = ImageOps.autocontrast(bg, cutoff=1)
        bg.save(os.path.join(DST, w["id"] + "__bg.jpg"), quality=88)
        entry["bg"] = {"src": f"../build/art/{w['id']}__bg.jpg", "pad": [px / bg.width, py / bg.height]}
    dets = []
    dim = Image.open(hi).convert("RGB") if (hi and w.get("details")) else im
    DW, DH = dim.size
    for k, r in enumerate(w.get("details", [])):
        x0, y0, x1, y1 = r
        crop = dim.crop((round(x0 * DW), round(y0 * DH), round(x1 * DW), round(y1 * DH)))
        cw, ch = crop.size
        s = min(1.0, DETAIL / max(cw, ch))
        if s < 1:
            crop = crop.resize((round(cw * s), round(ch * s)), Image.LANCZOS)
        fn = f"{w['id']}__d{k}.jpg"
        crop.save(os.path.join(DST, fn), quality=92)
        dets.append({"rect": r, "src": f"../build/art/{fn}", "px": [crop.size[0], crop.size[1]]})
    if dets:
        entry["details"] = dets
    ART[w["id"]] = entry
    print(f"{w['id']:11s} {W}x{H} -> main {entry['w']}x{entry['h']}, {len(dets)} details, {credits[w['id']]['license']}")

with open(os.path.join(ROOT, "web", "art.js"), "w", encoding="utf-8") as f:
    f.write("window.ART = " + json.dumps(ART, ensure_ascii=False) + ";\n")

rows = ["# Picture credits", "",
        "Every picture in the film is a public-domain work or a freely licensed photograph from Wikimedia Commons;",
        "their authors and licences are listed below. In the film, each picture's credit is shown in the top-right corner "
        "while it is on screen, and the photographers of the CC-licensed photos are also named on the end card.", "",
        "| Work | Artist | Image author | Licence | Source |", "|---|---|---|---|---|"]
for w in works:
    c = credits[w["id"]]
    lic = f"[{c['license']}]({c['license_url']})" if c["license_url"] else c["license"]
    author = (c.get("photographer") or c["author"] or c.get("credit") or "—").replace("|", "/")[:90]
    note = f"; shown with a {w['tone']} tone" if w.get("tone") else ""
    rows.append(f"| {w['title']['en']} ({w['date']['en']}{note}) | {w['artist']['en']} | {author} | {lic} | [Commons]({c['page']}) |")
with open(os.path.join(ROOT, "CREDITS.md"), "w", encoding="utf-8") as f:
    f.write("\n".join(rows) + "\n")
print("web/art.js, CREDITS.md written")

# every picture must pass the licence, attribution, size and coverage checks before anything uses it
import subprocess
if subprocess.run([sys.executable, os.path.join(ROOT, "tools", "check_art.py")]).returncode:
    sys.exit(1)
