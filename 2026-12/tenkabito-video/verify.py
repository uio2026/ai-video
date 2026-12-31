"""Decode both exports and check streams, sync, motion, captions, fonts and covers."""

import json
import os
import subprocess as sp
from pathlib import Path

import numpy as np
from fontTools.ttLib import TTFont
from PIL import Image, JpegImagePlugin

os.chdir(Path(__file__).resolve().parent)
import letters
from assets import PICTURES
from script import LINES
from shots import MARKS
from timeline import CAPTIONS, CUES, FPS, SHOT_LIST, TOTAL

NAME = "out/Tenkabito"


def pipe(*args):
    return sp.check_output(["ffmpeg", "-v", "error", "-xerror", *args])


def glyphs(path):
    return set(map(chr, TTFont(path).getBestCmap())) | {" ", "　", "\n"}


han, mincho, brush = glyphs(letters.HAN), glyphs(letters.MINCHO), glyphs(letters.BRUSH)
need = {
    "Chinese captions": ("".join(c[3] for c in CAPTIONS), han),
    "Japanese captions": ("".join(c[2] for c in CAPTIONS), mincho),
    "notes": ("".join(p["note"] for p in PICTURES.values()) + "勢力範囲と旧国の境は概略　地形：Terrain Tiles", mincho),
    "chinese slips": ("".join(m.get("zh", "") for m in MARKS) + "".join(k["zh"] for s in SHOT_LIST for k in s.get("spots", ())), han),
    "slips": ("".join(m["ja"] for m in MARKS if m["kind"] == "slip") + "".join(k["ja"] for s in SHOT_LIST for k in s.get("spots", ())), mincho),
    "brush": ("".join(m["ja"] for m in MARKS if m["kind"] in ("poem", "title", "name")) + "伝承史料", brush),
}
for name, (text, have) in need.items():
    assert not set(text) - have, (name, set(text) - have)
for x in LINES:
    assert x["ja"].count("|") == x["zh"].count("|"), x["key"]
widest = max(letters.caption(c[2], c[3]).shape[1] / 2 for c in CAPTIONS)
assert widest < 1760, widest
fast = [(round(len(c[3]) / (c[1] - c[0]), 1), c[3]) for c in CAPTIONS if len(c[3]) / (c[1] - c[0]) > 8]
print("widest caption", round(widest), "px; faster than 8 characters a second:", fast)
for name, size in (("out/cover.jpg", (1920, 1080)), ("out/cover-vertical.jpg", (1080, 1920))):
    with Image.open(name) as im:
        im.load()
        assert im.size == size and JpegImagePlugin.get_sampling(im) == 0
for lang in ("zh", "ja", "ja-zh"):
    assert Path(f"out/subtitles/tenkabito.{lang}.srt").read_text(encoding="utf8").count("-->") == len(CAPTIONS)
source = np.frombuffer(pipe("-i", "out/mix.wav", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"), "f4")
voice = np.frombuffer(pipe("-i", "build/voice_raw.wav", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"), "f4")
for t in CUES:
    i = round(t * 16000)
    assert np.abs(voice[i : i + 8000]).max() > 0.02, t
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
    small = np.frombuffer(pipe("-i", path, "-an", "-vf", "scale=160:90,format=gray", "-f", "rawvideo", "-"), "u1")
    small = small.reshape(-1, 90 * 160).astype("f4")
    change = np.abs(np.diff(small, axis=0)).mean(1)
    cuts = {round(s["t0"] * FPS) - 1 for s in SHOT_LIST}
    near = [np.median(change[max(0, i - 5) : i + 6]) for i in range(len(change))]
    jumps = [i for i in np.where(change > 9)[0] if i not in cuts and change[i] > 3 * near[i]]
    frozen = [i for i in range(30, len(change) - 60) if change[i : i + 15].max() < 0.01]
    dark = [round(i / FPS, 1) for i in np.where(small[60:-70].mean(1) < 9)[0][::30]]
    print(path, round(Path(path).stat().st_size / 1e6), "MB, unplanned jumps", [round((i + 1) / FPS, 2) for i in jumps],
          "frozen", [round(i / FPS, 2) for i in frozen[:5]], "very dark", dark)
    assert not jumps and not frozen and not dark
loud = sp.run(["ffmpeg", "-hide_banner", "-i", NAME + ".mp4", "-af", "ebur128=peak=true", "-f", "null", "-"],
              capture_output=True, text=True).stderr
tail = loud[loud.rindex("Summary:") :]
print(" ".join(x.strip() for x in tail.splitlines() if x.strip().startswith(("I:", "LRA:", "Peak:"))))
print("verified")
