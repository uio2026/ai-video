"""Decode the entire movie, inspect clocks and audio, and measure visible motion."""

import json
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np
from PIL import Image, JpegImagePlugin

movie = "out/The-Day-We-Leave" + ("-compact" if "--compact" in sys.argv else "") + ".mp4"
data = json.loads(
    subprocess.check_output(["ffprobe", "-v", "error", "-show_streams", "-of", "json", movie])
)
v, a = data["streams"]
with wave.open("build/mix.wav", "rb") as f:
    seconds = f.getnframes() / f.getframerate()
assert (v["width"], v["height"], v["avg_frame_rate"], v["pix_fmt"]) == (1920, 1080, "24/1", "yuv420p")
assert int(a["sample_rate"]) == 48000 and a["channels"] == 2
assert max(abs(float(s["duration"]) - seconds) for s in (v, a)) < 0.04
video = subprocess.check_output(
    [
        "ffmpeg",
        "-v",
        "error",
        "-xerror",
        "-i",
        movie,
        "-an",
        "-vf",
        "scale=160:90",
        "-pix_fmt",
        "gray",
        "-f",
        "rawvideo",
        "-",
    ]
)
frames = np.frombuffer(video, np.uint8).reshape(-1, 90, 160)
assert len(frames) == round(seconds * 24)
movement = np.mean(abs(frames[12:-12].astype("f") - frames[:-24]), axis=(1, 2))
assert np.min(movement[12:]) > 0.15
audio = subprocess.check_output(
    ["ffmpeg", "-v", "error", "-xerror", "-i", movie, "-vn", "-f", "f32le", "-"]
)
samples = np.frombuffer(audio, "<f4").reshape(-1, 2)
peak = np.max(abs(samples))
assert 0.25 < peak < 1
timing = json.loads(Path("build/timing.json").read_text(encoding="utf8"))
for lang in ("en", "zh"):
    lines = Path(f"out/subtitles/The-Day-We-Leave.{lang}.srt").read_text(encoding="utf8").strip().split("\n\n")
    assert len(lines) == len(timing)
    for i, c in enumerate(timing):
        assert lines[i].endswith(c[lang]) and 0 < c["start"] < c["end"] < seconds
        assert i == 0 or c["start"] > timing[i - 1]["end"]
        y = samples[round(c["start"] * 48000) : round(c["end"] * 48000)]
        assert np.sqrt(np.mean(y * y)) > 0.04
for file, size in [("out/cover.jpg", (1920, 1080)), ("out/cover-vertical.jpg", (1080, 1920))]:
    with Image.open(file) as im:
        assert im.size == size and JpegImagePlugin.get_sampling(im) == 0
print(
    len(frames),
    "frames,",
    seconds,
    "seconds,",
    len(timing),
    "caption pairs, decoded peak",
    peak,
    "minimum half-second luma change",
    movement[12:].min(),
)
