import json
import subprocess as sp
from pathlib import Path

import numpy as np
from PIL import Image, JpegImagePlugin
from scipy.io import wavfile

from timing import DURATION, FPS, cues

for f, dims in [("out/cover.jpg", (1920, 1080)), ("out/cover-vertical.jpg", (1080, 1920))]:
    with Image.open(f) as im:
        assert im.size == dims and JpegImagePlugin.get_sampling(im) == 0
        im.load()
rate, raw = wavfile.read("out/Ridge.wav")
assert raw.shape == (rate * DURATION, 2)
mono = raw.astype("f").mean(1)
for lang in ["en", "zh"]:
    assert Path("out/subtitles/" + lang + ".srt").read_text(encoding="utf8").count("-->") == len(cues)
for f in ("out/Neuschwanstein.mp4", "out/Neuschwanstein-compact.mp4"):
    v, a = json.loads(sp.check_output(["ffprobe", "-v", "error", "-show_streams", "-of", "json", f]))[
        "streams"
    ]
    assert (v["width"], v["height"], int(v["nb_frames"])) == (1920, 1080, FPS * DURATION)
    assert a["channels"] == 2 and int(a["sample_rate"]) == rate
    for track in (a, v):
        assert abs(float(track["duration"]) - DURATION) < 0.002
    audio = np.frombuffer(
        sp.check_output(
            ["ffmpeg", "-v", "error", "-xerror", "-i", f, "-vn", "-ac", "1", "-f", "f32le", "-"]
        ),
        "f",
    )
    for t in cues:
        start = round(rate * t)
        assert np.corrcoef(audio[start : start + rate], mono[start : start + rate])[0, 1] > 0.94
    frames = (
        np.frombuffer(
            sp.check_output(
                [
                    "ffmpeg",
                    "-v",
                    "error",
                    "-xerror",
                    "-i",
                    f,
                    "-an",
                    "-vf",
                    "scale=144:81,format=gray",
                    "-f",
                    "rawvideo",
                    "-",
                ]
            ),
            "u1",
        )
        .reshape(FPS * DURATION, -1)
        .astype("f")
    )
    assert frames[48:-72].mean(1).min() > 10
    motion = np.abs(np.diff(frames[48:-72], axis=0)).mean(1)
    assert np.convolve(motion, np.ones(6), mode="valid").min() > 0.12
    print(f, round(Path(f).stat().st_size / 1e6, 1), "MB verified")
