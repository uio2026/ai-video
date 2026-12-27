"""Fetch every third-party input and record its author and licence in build/credits.json."""

import concurrent.futures as cf
import html
import json
import os
import re
import subprocess as sp
import time
import urllib.parse
import urllib.request
from pathlib import Path

os.chdir(Path(__file__).resolve().parent)
UA = "TravelFilm/1.0 (local production)"
ASSETS = json.loads(Path("assets.json").read_text(encoding="utf8"))
TILE_ZOOM = 9
TILES = [(x, y) for x in range(236, 284) for y in range(162, 194)]
FILES = {
    "fonts/Bricolage.ttf": "https://raw.githubusercontent.com/google/fonts/main/ofl/bricolagegrotesque/BricolageGrotesque%5Bopsz%2Cwdth%2Cwght%5D.ttf",
    "depth.onnx": "https://huggingface.co/onnx-community/depth-anything-v2-small/resolve/main/onnx/model.onnx",
}
for layer in ("admin_0_countries", "lakes", "rivers_lake_centerlines"):
    FILES[f"ne/{layer}.geojson"] = (
        "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/"
        f"ne_10m_{layer}.geojson"
    )


def fetch(url, path):
    path = Path(path)
    if path.exists() and path.stat().st_size:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    for trial in range(8):
        try:
            with urllib.request.urlopen(
                urllib.request.Request(url, headers={"User-Agent": UA}), timeout=120
            ) as f:
                data = f.read()
            part = path.with_name(path.name + ".part")
            part.write_bytes(data)
            part.replace(path)
            return
        except OSError as ex:
            print("retry", path.name, ex, flush=True)
            time.sleep(10 * (trial + 1))
    raise SystemExit(f"could not fetch {path}")


def seconds(path):
    """Length of the picture, or 0 when a dropped connection left an unusable file."""
    probe = ["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v", "-show_entries"]
    r = sp.run(
        [*probe, "stream=nb_read_packets,avg_frame_rate", "-of", "csv=p=0", str(path)],
        capture_output=True, text=True,
    ).stdout.strip().split(",")
    if len(r) != 2 or not r[1].isdigit():
        return 0
    a, b = map(int, r[0].split("/"))
    return int(r[1]) * b / a


def lookup(titles):
    """Original URL, size, author and licence of each Commons file."""
    found = {}
    for i in range(0, len(titles), 20):
        query = urllib.parse.urlencode(
            {
                "action": "query",
                "format": "json",
                "prop": "imageinfo",
                "iiprop": "url|size|extmetadata",
                "iiurlwidth": 3840,
                "titles": "|".join("File:" + t for t in titles[i : i + 20]),
            }
        )
        tmp = Path(f"build/api{i}.json")
        tmp.unlink(missing_ok=True)
        fetch("https://commons.wikimedia.org/w/api.php?" + query, tmp)
        data = json.loads(tmp.read_text(encoding="utf8"))["query"]
        tmp.unlink()
        for p in data["pages"].values():
            info = p["imageinfo"][0]
            meta = {k: v["value"] for k, v in info["extmetadata"].items()}
            clean = lambda s: " ".join(html.unescape(re.sub("<[^>]+>", " ", s)).split())
            found[p["title"][5:]] = {
                "title": p["title"][5:],
                "page": info["descriptionurl"],
                "url": info["url"].split("?")[0],
                "thumb": (info["thumburl"] if info["width"] > 3840 else info["url"]).split("?")[0],
                "author": clean(meta.get("Attribution") or meta.get("Artist", "unknown")),
                "license": meta["LicenseShortName"],
                "license_url": meta.get("LicenseUrl", ""),
            }
    return found


def main():
    Path("build").mkdir(exist_ok=True)
    for name, url in FILES.items():
        fetch(url, "build/" + name)
    with cf.ThreadPoolExecutor(8) as pool:
        base = "https://s3.amazonaws.com/elevation-tiles-prod/terrarium"
        jobs = [
            pool.submit(
                fetch, f"{base}/{TILE_ZOOM}/{x}/{y}.png", f"build/terrain/{x}_{y}.png"
            )
            for x, y in TILES
        ]
        for j in jobs:
            j.result()
    credit = Path("build/credits.json")
    titles = list(
        dict.fromkeys([*ASSETS["photos"].values(), *(c[0] for c in ASSETS["clips"].values())])
    )
    known = json.loads(credit.read_text(encoding="utf8")) if credit.exists() else {}
    if set(titles) - set(known):
        known = lookup(titles)
        credit.write_text(json.dumps(known, ensure_ascii=False, indent=1), encoding="utf8")
    assert not set(titles) - set(known), set(titles) - set(known)
    for name, title in ASSETS["photos"].items():
        path = Path(f"build/photos/{name}.jpg")
        if not path.exists():
            fetch(known[title]["thumb"], path)
            time.sleep(1.5)
    Path("build/clips").mkdir(exist_ok=True)
    for name, (title, start, length, *whole) in ASSETS["clips"].items():
        path = Path(f"build/clips/{name}.mkv")
        if path.exists():
            continue
        print("clip", name, flush=True)
        part = path.with_suffix(".part.mkv")
        url = known[title]["url"]
        if whole:  # short files arrive more reliably in one piece
            local = Path("build/clips/source") / (name + ".webm")
            fetch(url, local)
            url = str(local)
        agent = [] if whole else ["-user_agent", UA]
        cmd = ["ffmpeg", "-v", "error", "-y", *agent, "-ss", str(start)]
        cmd += ["-i", url, "-t", str(length)]
        cmd += ["-vf", "scale='min(2560,iw)':-2", "-c:v", "libx264", "-preset", "fast"]
        cmd += ["-crf", "12", "-c:a", "pcm_s16le", str(part)]
        for trial in range(4):
            if sp.run(cmd).returncode == 0 and seconds(part) > length - 0.5:
                break
            # Commons answers a busy client with "retry after 600 seconds".
            time.sleep(660)
        else:
            raise SystemExit("could not fetch clip " + name)
        part.replace(path)
        time.sleep(60)


if __name__ == "__main__":
    main()
