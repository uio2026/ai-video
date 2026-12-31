"""Inspect complete picture and sound, timing, covers and decoded audio alignment."""

import json
import subprocess as sp
import wave
from pathlib import Path

import numpy as np
from PIL import Image, JpegImagePlugin
from scipy import signal

with wave.open("out/Glasswing.wav") as src:
    assert (src.getnframes(), src.getframerate(), src.getnchannels()) == (7680000, 48000, 2)
    orig = np.frombuffer(src.readframes(src.getnframes()), "<i2").reshape(-1, 2).astype("f").mean(1)
    assert np.max(abs(orig)) < 32500
for f, size in [("out/cover.jpg", (1920, 1080)), ("out/cover-vertical.jpg", (1080, 1920))]:
    with Image.open(f) as im:
        assert im.size == size and JpegImagePlugin.get_sampling(im) == 0
        im.load()
for f in ("out/Glasswing.mp3", "out/Glasswing.mp4", "out/Glasswing-compact.mp4"):
    info = json.loads(sp.check_output(["ffprobe", "-v", "error", "-show_streams", "-of", "json", f]))
    sound = info["streams"][-1]
    assert (
        sound["channels"] == 2
        and int(sound["sample_rate"]) == 48000
        and abs(float(sound["duration"]) - 160) < 0.06
    )
    audio = np.frombuffer(
        sp.check_output(
            ["ffmpeg", "-v", "error", "-xerror", "-i", f, "-vn", "-ac", "1", "-f", "f32le", "-"]
        ),
        "f",
    )
    for pos in (3, 80, 109, 152):
        p = pos * 48000
        a = audio[p : p + 24000]
        b = orig[p : p + 24000]
        lag = np.argmax(signal.correlate(a, b)) - len(b) + 1
        assert abs(lag) < 10 and np.corrcoef(a, b)[0, 1] > 0.93
    print(f, round(Path(f).stat().st_size / 1e6, 1), "MB, audio in sync", flush=True)
    if f.endswith("mp3"):
        continue
    v = info["streams"][0]
    assert (
        v["width"] == 1920
        and v["height"] == 1080
        and int(v["nb_frames"]) == 4800
        and v["avg_frame_rate"] == "30/1"
    )
    raw = sp.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-xerror",
            "-i",
            f,
            "-vf",
            "scale=128:72,format=gray",
            "-f",
            "rawvideo",
            "-",
        ]
    )
    frames = np.frombuffer(raw, "u1").reshape(4800, -1).astype("f")
    light = frames.mean(axis=1)
    change = abs(np.diff(frames, axis=0)).mean(axis=1)
    print(
        "Luma percentiles",
        np.percentile(light, [1, 50, 99]),
        "motion",
        np.percentile(change, [1, 50, 99]),
        flush=True,
    )
    assert light[30:-60].min() > 1 and change[30:-60].min() > 0.01
    assert light[0] < 2 and light[-1] < 2
print("Verified both films and both audio files.")
