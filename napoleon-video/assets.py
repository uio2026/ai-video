"""Fetch every third-party input and record its author and licence in build/credits.json."""

import html
import http.client
import json
import os
import re
import subprocess as sp
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

os.chdir(Path(__file__).resolve().parent)
UA = "HistoryFilm/1.0 (local production)"
BROWSER = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0 Safari/537.36"
NE = "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_10m_"
PH = "https://dl.polyhaven.org/file/ph-assets/"
GF = "https://raw.githubusercontent.com/google/fonts/main/ofl/"
FILES = {
    "fonts/GFSDidot-Regular.ttf": GF + "gfsdidot/GFSDidot-Regular.ttf",
    "fonts/BodoniModa.ttf": GF + "bodonimoda/BodoniModa%5Bopsz,wght%5D.ttf",
    "fonts/BodoniModa-Italic.ttf": GF + "bodonimoda/BodoniModa-Italic%5Bopsz,wght%5D.ttf",
    "fonts/SourceSerif4.ttf": GF + "sourceserif4/SourceSerif4%5Bopsz,wght%5D.ttf",
    "fonts/MrsSaintDelafield-Regular.ttf": GF + "mrssaintdelafield/MrsSaintDelafield-Regular.ttf",
    "fonts/NotoSerifSC.ttf": GF + "notoserifsc/NotoSerifSC%5Bwght%5D.ttf",
    "depth.onnx": "https://huggingface.co/onnx-community/depth-anything-v2-small/resolve/main/onnx/model.onnx",
    "enlarge.onnx": "https://huggingface.co/SceneWorks/real-esrgan-onnx/resolve/main/real_esrgan_x4.onnx",
    "textures/wood_diff.jpg": PH + "Textures/jpg/4k/dark_wood/dark_wood_diff_4k.jpg",
    "textures/wood_rough.jpg": PH + "Textures/jpg/2k/dark_wood/dark_wood_rough_2k.jpg",
    "textures/wood_nor.jpg": PH + "Textures/jpg/2k/dark_wood/dark_wood_nor_gl_2k.jpg",
    "textures/room.hdr": PH + "HDRIs/hdr/2k/fireplace_2k.hdr",
    "ne/admin_0.geojson": NE + "admin_0_countries.geojson",
    "ne/admin_1.geojson": NE + "admin_1_states_provinces.geojson",
    "ne/lakes.geojson": NE + "lakes.geojson",
    "ne/rivers.geojson": NE + "rivers_lake_centerlines.geojson",
    "ne/rivers_europe.geojson": NE + "rivers_europe.geojson",
}


def fetch(url, path, agent=UA):
    path = Path(path)
    if path.exists() and path.stat().st_size:
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    for trial in range(8):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": agent}), timeout=300) as f:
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


PICTURES = json.loads(Path("assets.json").read_text(encoding="utf8")) if Path("assets.json").exists() else {}
CLIPS = {  # stock footage from mixkit.co, by the number in its address
    "bougie": 48919, "vagues": 48524, "horizon": 38900, "falaise": 3520, "alpes": 51689, "cimes": 4283,
    "plage": 44498, "livre_feu": 21592, "flammes": 52312, "livre": 25185, "galop": 14899, "nuages": 9624,
    "pluie": 28087, "sucre": 12909,
}
SOUNDS = {  # recordings from freesound.org, all CC0, by number
    "plume": 194905, "couteau": 767324, "dechire": 634324, "canon": 486026, "salve": 675623, "tambour": 457210, "marche": 480434, "galop": 527430,
    "foule": 384401, "blizzard": 675701, "mer": 620213, "mer2": 570950, "pions": 569788, "feu": 163996, "gros_feu": 679405, "tonnerre": 827141,
    "pluie": 768870, "cloches": 593663, "bataille": 517112,
}
MUSIC = "Beethoven - Symphony No. 3 in E flat major, Op. 55 'Eroica' - {} (Musopen Symphony).flac"
MOVEMENTS = {"e1": "I. Allegro con brio", "e2": "II. Marcia funebre. Adagio assai", "e3": "III. Scherzo. Allegro vivace", "e4": "IV. Finale. Allegro molto"}
TOP = 3840  # widest picture fetched, in pixels; Commons keeps thumbnails of this size


def raw_path(name):
    ext = Path(PICTURES[name]["file"]).suffix.lower()
    return f"build/pictures/{name}{'.jpg' if ext in ('.tif', '.tiff') else ext}"


def view_path(name):
    """The picture as the film uses it: enlarged by a neural upscaler if the original is small."""
    big = Path(f"build/large/{name}.png")
    if name == "carte":
        return "build/table/europe.png"
    return str(big) if big.exists() else raw_path(name)


def clip_path(name):
    return Path(f"build/clips/{name}.mp4")


def standard(c):
    """The largest of the thumbnail sizes that Commons asks clients to use, or the file itself if it is small."""
    wide = next((w for w in (3840, 1920, 1280, 960) if w < c["size"][0]), 0)
    if not wide or (wide == 960 and c["size"][0] < 1280):
        return c["url"]
    head, name = c["url"].replace("/commons/", "/commons/thumb/", 1), c["url"].rsplit("/", 1)[1]
    return f"{head}/{'lossy-page1-' if name.lower().endswith(('.tif', '.tiff')) else ''}{wide}px-{name}" + (".jpg" if name.lower().endswith((".tif", ".tiff")) else "")


def lookup(titles):
    """Original address, size, author and licence of each Commons file."""
    found = {}
    for i in range(0, len(titles), 20):
        query = urllib.parse.urlencode({
            "action": "query", "format": "json", "prop": "imageinfo", "iiprop": "url|size|extmetadata",
            "iiurlwidth": TOP, "titles": "|".join("File:" + t for t in titles[i : i + 20])})
        tmp = Path("build/api.json")
        tmp.unlink(missing_ok=True)
        fetch("https://commons.wikimedia.org/w/api.php?" + query, tmp)
        data = json.loads(tmp.read_text(encoding="utf8"))["query"]
        tmp.unlink()
        back = {n["to"]: n["from"] for n in data.get("normalized", [])}
        clean = lambda v: " ".join(html.unescape(re.sub("<[^>]+>", " ", v)).split())
        for p in data["pages"].values():
            if "imageinfo" not in p:
                print("NOT ON COMMONS", p["title"], flush=True)
                continue
            info = p["imageinfo"][0]
            meta = {k: v["value"] for k, v in info["extmetadata"].items()} if isinstance(info["extmetadata"], dict) else {}
            found[back.get(p["title"], p["title"])[5:]] = {
                "page": info["descriptionurl"], "url": info["url"].split("?")[0], "thumb": info.get("thumburl", info["url"]).split("?")[0],
                "size": [info["width"], info["height"]], "author": clean(meta.get("Attribution") or meta.get("Artist", "unknown")),
                "license": meta.get("LicenseShortName", "see page"), "license_url": meta.get("LicenseUrl", "")}
        time.sleep(4)
    return found


def sounds():
    """The public preview of each sound (MP3, 128 kbit/s), with its title and author."""
    book = Path("build/sounds.json")
    known = json.loads(book.read_text(encoding="utf8")) if book.exists() else {}
    for name, number in SOUNDS.items():
        if name not in known:
            page = Path("build/sounds/page.html")
            page.unlink(missing_ok=True)
            fetch(f"https://freesound.org/s/{number}/", page, BROWSER)
            text = html.unescape(page.read_text(encoding="utf8", errors="ignore"))
            assert "publicdomain/zero" in text or "Creative Commons 0" in text, number
            known[name] = {"url": re.search(r"https://[^\"']+/previews/[^\"']+?" + str(number) + r"[^\"']+?-hq\.mp3", text)[0],
                           "title": re.search(r'property="og:title" content="([^"]+)"', text)[1], "page": f"https://freesound.org/s/{number}/",
                           "author": re.search(r"/people/([^/\"]+)/sounds/" + str(number), text)[1]}
            book.write_text(json.dumps(known, ensure_ascii=False, indent=1), encoding="utf8")
            time.sleep(2)
        if fetch(known[name]["url"], f"build/sounds/{name}.mp3", BROWSER):
            print("sound", name, flush=True)


def main():
    if "sounds" in sys.argv:
        return sounds()
    for name, url in FILES.items():
        fetch(url, "build/" + name)
    for key, part in MOVEMENTS.items():
        fetch("https://commons.wikimedia.org/wiki/Special:FilePath/" + urllib.parse.quote(MUSIC.format(part)), f"build/music/{key}.flac")
    for name, number in CLIPS.items():
        raw = f"build/clips/{name}.raw.mp4"
        if not clip_path(name).exists():
            for lines in (2160, 1080, 720):  # the largest size the site gives out
                address = f"https://assets.mixkit.co/videos/{number}/{number}-{lines}.mp4"
                try:
                    urllib.request.urlopen(urllib.request.Request(address, headers={"User-Agent": BROWSER}), timeout=60).close()
                    break
                except OSError:
                    continue
            fetch(address, raw, BROWSER)
            sp.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-t", "45", "-an", "-vf", "fps=30,scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos,crop=1920:1080",
                    "-c:v", "libx264", "-crf", "14", "-g", "30", "-pix_fmt", "yuv420p", str(clip_path(name))], check=True)
            print("clip", name, flush=True)
    sounds()
    credit = Path("build/credits.json")
    known = json.loads(credit.read_text(encoding="utf8")) if credit.exists() else {}
    wanted = {k: p for k, p in PICTURES.items() if "file" in p}
    missing = [p["file"] for p in wanted.values() if p["file"] not in known]
    if missing:
        known.update(lookup(list(dict.fromkeys(missing))))
        credit.write_text(json.dumps(known, ensure_ascii=False, indent=1), encoding="utf8")
    for name, p in wanted.items():
        c = known.get(p["file"])
        if not c:
            continue
        if fetch(standard(c), raw_path(name)):
            print(name, c["size"], c["license"], flush=True)
            time.sleep(5)
    print("ASSETS DONE")


if __name__ == "__main__":
    main()
