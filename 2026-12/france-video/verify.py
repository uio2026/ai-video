"""Decode both exports and check streams, sync, motion, captions and covers."""

import json
import os
import subprocess as sp
from pathlib import Path

import numpy as np
from fontTools.ttLib import TTFont
from PIL import Image, JpegImagePlugin

os.chdir(Path(__file__).resolve().parent)
import signs
from plan import LINES, SIGNS
from timeline import CUES, FPS, SHOT_LIST, TOTAL

NAME = "out/Twelve-Days-in-France"


def pipe(*args):
    return sp.check_output(["ffmpeg", "-v", "error", "-xerror", *args])


han = set(map(chr, TTFont(os.environ.get("CHINESE", signs.HAN)).getBestCmap()))
latin = set(map(chr, TTFont(signs.LATIN).getBestCmap()))
assert not set("".join(x[1] for x in LINES) + "".join(s["zh"] for s in SIGNS)) - han
assert not set("".join(x[0] for x in LINES) + "".join(s["top"] + s["main"] for s in SIGNS)) - latin
for name, size in (("out/cover.jpg", (1920, 1080)), ("out/cover-vertical.jpg", (1080, 1920))):
    with Image.open(name) as im:
        im.load()
        assert im.size == size and JpegImagePlugin.get_sampling(im) == 0
for lang in ("en", "zh"):
    assert Path(f"out/subtitles/france.{lang}.srt").read_text(encoding="utf8").count("-->") == len(LINES)
source = np.frombuffer(pipe("-i", "out/waltz_mix.wav", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"), "f4")
for tag in ("", "-compact"):
    path = NAME + tag + ".mp4"
    info = json.loads(sp.check_output(["ffprobe", "-v", "error", "-show_streams", "-of", "json", path]))
    v, a = info["streams"]
    assert (v["width"], v["height"], v["pix_fmt"], int(v["nb_frames"])) == (1920, 1080, "yuv420p", round(TOTAL * FPS))
    assert a["channels"] == 2 and abs(float(a["duration"]) - float(v["duration"])) < 0.05
    heard = np.frombuffer(pipe("-i", path, "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"), "f4")
    for t in CUES:
        i = round(t * 16000)
        assert np.corrcoef(heard[i : i + 16000], source[i : i + 16000])[0, 1] > 0.95, t
    small = np.frombuffer(
        pipe("-i", path, "-an", "-vf", "scale=160:90,format=gray", "-f", "rawvideo", "-"), "u1"
    ).reshape(-1, 90 * 160).astype("f4")
    change = np.abs(np.diff(small, axis=0)).mean(1)
    cuts = {round(s["t0"] * FPS) - 1 for s in SHOT_LIST}
    # A cut is one sudden frame. Fast pans, such as the passing train, change many in a row.
    near = [np.median(change[max(0, i - 5) : i + 6]) for i in range(len(change))]
    jumps = [i for i in np.where(change > 14)[0] if i not in cuts and change[i] > 3 * near[i]]
    frozen = [i for i in range(30, len(change) - 60) if change[i : i + 12].max() < 0.02]
    assert small[45:-60].mean(1).min() > 12
    print(path, round(Path(path).stat().st_size / 1e6), "MB, unplanned cuts at",
          [round((i + 1) / FPS, 2) for i in jumps], "frozen at", [round(i / FPS, 2) for i in frozen[:5]])
    assert not jumps and not frozen
print("verified")
