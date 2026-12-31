"""Decode both exports, checking motion, streams, duration, covers and master mix."""

import json
import os
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np
from PIL import Image, JpegImagePlugin

from cut import DURATION, FPS

os.chdir(Path(__file__).resolve().parent)
extended = "extended" in sys.argv
if extended:
    from frontier import TIMES

    DURATION = TIMES[-1]
prefix = "Lightspan-Extended" if extended else "Lightspan"
folder = Path("out/extended") if extended else Path("out")
with wave.open("out/Two Shores - Extended.wav" if extended else "out/Two Shores.wav") as f:
    assert f.getnchannels() == 2 and f.getframerate() == 48000
    assert f.getnframes() == round(48000 * DURATION)
    audio = np.frombuffer(f.readframes(f.getnframes()), "<i2").astype(float) / 32768
    assert 0.25 < np.max(abs(audio)) < 0.99
for file, size in [("cover.jpg", (1920, 1080)), ("cover-vertical.jpg", (1080, 1920))]:
    with Image.open(folder / file) as im:
        assert im.size == size and JpegImagePlugin.get_sampling(im) == 0
        im.load()

n = round(FPS * DURATION)
for name in [prefix, prefix + "-compact"]:
    file = Path("out", name + ".mp4")
    info = json.loads(
        subprocess.check_output(["ffprobe", "-v", "error", "-show_streams", "-of", "json", file])
    )
    video, sound = info["streams"]
    assert video["codec_name"] == "h264" and video["pix_fmt"] == "yuv420p"
    assert video["width"] == 1920 and video["height"] == 1080
    assert int(video["nb_frames"]) == n and video["avg_frame_rate"] == str(FPS) + "/1"
    assert sound["codec_name"] == "aac" and sound["channels"] == 2 and sound["sample_rate"] == "48000"
    for track in [video, sound]:
        assert (
            abs(float(track["duration"]) - DURATION) < 0.002
            and abs(float(track["start_time"])) < 0.002
        )
    raw = subprocess.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-xerror",
            "-i",
            file,
            "-map",
            "0:v",
            "-vf",
            "scale=160:90,format=gray",
            "-f",
            "rawvideo",
            "-",
            "-map",
            "0:a",
            "-f",
            "null",
            "-",
        ]
    )
    timestamps = np.fromstring(
        subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-select_streams",
                "v:0",
                "-show_entries",
                "packet=pts_time",
                "-of",
                "csv=p=0",
                file,
            ],
            text=True,
        ),
        sep="\n",
    )
    assert np.allclose(np.sort(timestamps), np.arange(n) / FPS, atol=0.000002, rtol=0)
    frames = np.frombuffer(raw, "u1").reshape(n, -1).astype("f")
    luma = frames.mean(axis=1)
    diff = abs(np.diff(frames, axis=0)).mean(axis=1)
    print(file, round(file.stat().st_size / 1e6, 1), "MB", n, "frames")
    print("Luma range excluding fades", np.round([luma[24:-48].min(), luma.max()], 1))
    print("Strongest frame changes (s)", np.round((np.argsort(diff)[-14:] + 1) / FPS, 3))
    assert luma[24:-48].min() > 5 and diff[24:-48].min() > 0.04
    assert luma[0] < 2 and luma[-1] < 2
print("Verified")
