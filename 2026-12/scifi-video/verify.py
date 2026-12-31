"""Decode both exports and check streams, sync, motion, captions and covers."""

import json
import os
import subprocess as sp
from pathlib import Path

import numpy as np
from PIL import Image, JpegImagePlugin

os.chdir(Path(__file__).resolve().parent)
from film import STARTS
from script import LINES
from engine import caption_image, glyphs
from timeline import CAPTIONS, CUES, FPS, TOTAL, stamp

NAME = "out/Tomorrow-Imagined"


def pipe(*args):
    return sp.check_output(["ffmpeg", "-v", "error", "-xerror", *args])


# The renderer itself refuses any letter its fonts cannot draw; captions are checked here by language.
assert not set("".join(c[2] for c in CAPTIONS)) - glyphs("sans")  # the Chinese face falls back to the Latin one for subscripts
assert not set("".join(c[3] for c in CAPTIONS)) - glyphs("hansans") - glyphs("sans")
widest = max(caption_image(c[2], c[3]).shape[1] for c in CAPTIONS)
assert widest < 1700, widest
quick = [c[3] for c in CAPTIONS if len(c[3]) / (c[1] - c[0]) > 9]
brief = [(round(c[1] - c[0], 2), c[2]) for c in CAPTIONS if c[1] - c[0] < 0.9]
print(len(CAPTIONS), "captions, widest", widest, "px; over 9 Chinese characters a second:", quick, "; under 0.9 s:", brief)
for name, size in (("out/cover.jpg", (1920, 1080)), ("out/cover-vertical.jpg", (1080, 1920))):
    with Image.open(name) as im:
        im.load()
        assert im.size == size and JpegImagePlugin.get_sampling(im) == 0
for lang in ("en", "zh", "en-zh"):
    text = Path(f"out/subtitles/scifi.{lang}.srt").read_text(encoding="utf8")
    assert text.count("-->") == len(CAPTIONS) and all(stamp(c[0]) + " -->" in text for c in CAPTIONS), "stale captions: run timeline.py"
source = np.frombuffer(pipe("-i", "out/mix.wav", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"), "f4")
voice = np.frombuffer(pipe("-i", "build/voice_raw.wav", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"), "f4")
for t in CUES:
    i = round(t * 16000)
    assert np.abs(voice[i : i + 8000]).max() > 0.02, t
for tag in ("", "_compressed"):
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
    near = [np.median(change[max(0, i - 8) : i + 9]) for i in range(len(change))]
    jumps = [i for i in range(len(change)) if change[i] > 2.0 and change[i] > 6 * near[i] + 0.5]
    # a freeze is a second of repeated frames; the film's quiet passages (slow stars, a dark sea) still move more than this
    frozen = [i for i in range(60, len(change) - 120) if change[i : i + 30].max() < 0.002]
    print(path, "slowest second: mean change", round(float(min(change[i : i + 30].max() for i in range(60, len(change) - 120, 15))), 4))
    black = [round((i + 90) / FPS, 1) for i in np.where((small[90:-120].mean(1) < 0.6) & (small[90:-120].max(1) < 24))[0][::60]]  # many shots are dark by design; this catches truly black, dropped frames
    print(path, round(Path(path).stat().st_size / 1e6), "MB, sudden changes at", [round((i + 1) / FPS, 2) for i in jumps],
          "frozen", [round(i / FPS, 2) for i in frozen[:5]], "nearly black", black)
    assert not frozen and not black
loud = sp.run(["ffmpeg", "-hide_banner", "-i", NAME + ".mp4", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
tail = loud[loud.rindex("Summary:") :]
print(" ".join(x.strip() for x in tail.splitlines() if x.strip().startswith(("I:", "LRA:", "Peak:"))))
# the compressed copy against the master, on frames sampled through the film
ssim = sp.run(["ffmpeg", "-hide_banner", "-i", NAME + "_compressed.mp4", "-i", NAME + ".mp4", "-lavfi", "[0:v]select='not(mod(n,150))'[a];[1:v]select='not(mod(n,150))'[b];[a][b]ssim", "-f", "null", "-"],
                     capture_output=True, text=True).stderr
score = float(ssim[ssim.rindex("All:") + 4 :].split()[0])
print("compressed copy SSIM", score)
assert score > 0.98
print(len(LINES), "lines,", len(STARTS), "shots, verified")
