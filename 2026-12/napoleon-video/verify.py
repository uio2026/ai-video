"""Decode the exports and check streams, sync, motion, captions, fonts, loudness and covers."""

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
from shots import MARK_LIST, SHOT_LIST
from timeline import CAPTIONS, CUES, FPS, TOTAL

NAME = "out/Le-Nom-efface"


def pipe(*args):
    return sp.check_output(["ffmpeg", "-v", "error", "-xerror", *args])


def glyphs(path):
    return set(map(chr, TTFont(path).getBestCmap())) | {" ", "\n"}


have = {k: glyphs(v) for k, v in letters.FACE.items()}
text = lambda rows, key: "".join(r.get(key) or "" for r in rows)
inks = [e for s in SHOT_LIST for e in s.get("ink", ())] + [m for m in MARK_LIST if m["kind"] == "ink"]
need = {"French captions": ("".join(letters.typo(c[2]).replace(" ", " ") for c in CAPTIONS), "serif"), "Chinese captions": ("".join(c[3] for c in CAPTIONS), "han"),
        "notes": ("".join(p["note"] for p in PICTURES.values()) + " · ", "italic"), "lines": (letters.typo(text(MARK_LIST, "line")).replace(" ", " "), "italic"),
        "names": ("".join(m["text"] for m in MARK_LIST if m["kind"] != "ink"), "didot"), "Chinese lines": (text(MARK_LIST, "zh"), "han")}
for face in {e.get("font", "hand") for e in inks}:
    need["ink " + face] = ("".join(e["text"] for e in inks if e.get("font", "hand") == face), face)
for what, (letters_, face) in need.items():
    lost = set(letters_) - have[face]
    assert not lost, (what, lost)
widest = max(letters.caption(c[2], c[3]).shape[1] / 2 for c in CAPTIONS)
assert widest < 1800, widest
fast = [(round(len(c[2]) / (c[1] - c[0]), 1), c[2]) for c in CAPTIONS if len(c[2]) / (c[1] - c[0]) > 21]
fast_zh = [(round(len(c[3]) / (c[1] - c[0]), 1), c[3]) for c in CAPTIONS if len(c[3]) / (c[1] - c[0]) > 9]
print("widest caption", round(widest), "px; quick French", fast, "quick Chinese", fast_zh)
assert all(a[1] <= b[0] + 1e-6 for a, b in zip(CAPTIONS, CAPTIONS[1:]))
for name, size in (("out/cover.jpg", (1920, 1080)), ("out/cover-vertical.jpg", (1080, 1920))):
    with Image.open(name) as im:
        im.load()
        assert im.size == size and JpegImagePlugin.get_sampling(im) == 0, name
for lang in ("fr", "zh", "fr-zh"):
    assert Path(f"out/subtitles/napoleon.{lang}.srt").read_text(encoding="utf8").count("-->") == len(CAPTIONS)
mono = lambda path, *cut: np.frombuffer(pipe("-i", path, *cut, "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"), "f4")
source, voice = mono("out/mix.wav"), mono("build/voice_raw.wav")
for t in CUES:
    i = round(t * 16000)
    assert np.abs(voice[i : i + 8000]).max() > 0.02, t
    assert np.abs(voice[max(0, i - 1600) : max(1, i - 320)]).max() < 0.01, ("speech before its caption", t)
for tag in ("", "-compact"):
    path = NAME + tag + ".mp4"
    v, a = json.loads(sp.check_output(["ffprobe", "-v", "error", "-show_streams", "-of", "json", path]))["streams"][:2]
    assert (v["width"], v["height"], v["pix_fmt"], int(v["nb_frames"])) == (1920, 1080, "yuv420p", round(TOTAL * FPS)), v
    assert a["channels"] == 2 and abs(float(a["duration"]) - float(v["duration"])) < 0.06
    heard = mono(path)
    for t in CUES:
        i = round(t * 16000)
        assert np.corrcoef(heard[i : i + 16000], source[i : i + 16000])[0, 1] > 0.95, t
    small = np.frombuffer(pipe("-i", path, "-an", "-vf", "scale=160:90,format=gray", "-f", "rawvideo", "-"), "u1").reshape(-1, 90 * 160).astype("f4")
    change = np.abs(np.diff(small, axis=0)).mean(1)
    near = np.array([np.median(change[max(0, i - 5) : i + 6]) for i in range(len(change))])
    jumps = [round((i + 1) / FPS, 2) for i in np.where(change > 9)[0] if change[i] > 3 * near[i]]
    still = np.convolve(change < 0.02, np.ones(20), "valid")
    frozen = sorted({int(i / FPS) for i in np.where(still == 20)[0]})
    dark = sorted({int(i / FPS) for i in np.where(small[90:-120].mean(1) < 6)[0]})
    print(path, round(Path(path).stat().st_size / 1e6), "MB; hard changes at", jumps, "; frozen at", frozen, "; near black during seconds", dark)
loud = sp.run(["ffmpeg", "-hide_banner", "-i", NAME + ".mp4", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
print(" ".join(x.strip() for x in loud[loud.rindex("Summary:") :].splitlines() if x.strip().startswith(("I:", "LRA:", "Peak:"))))
print("verified")
