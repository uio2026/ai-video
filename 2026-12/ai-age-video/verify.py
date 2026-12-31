"""Decode both exports and check streams, sync, motion, captions, loudness and covers. Writes build/verify.log."""

import json
import os
import subprocess as sp
import sys
from pathlib import Path

import numpy as np
from PIL import Image, JpegImagePlugin

os.chdir(Path(__file__).resolve().parent)
from engine import caption, charset
from film import STARTS
from timeline import CAPTIONS, CUES, FPS, TOTAL, stamp

NAME = "out/the-age-of-ai"
report = []


def say(*a):
    line = " ".join(str(x) for x in a)
    print(line, flush=True)
    report.append(line)


def pcm(path, rate=16000):
    return np.frombuffer(sp.check_output(["ffmpeg", "-v", "error", "-i", path, "-vn", "-ac", "1", "-ar", str(rate), "-f", "f32le", "-"]), "f4")


# captions: every character has a glyph, every line fits, nothing flashes past
en_chars = set("".join(c[2] for c in CAPTIONS)) - {" "}
zh_chars = set("".join(c[3] for c in CAPTIONS)) - {" "}
assert not en_chars - charset("Inter"), en_chars - charset("Inter")
assert not zh_chars - charset("NotoSansSC") - charset("Inter"), zh_chars - charset("NotoSansSC")
widest = max(caption(c[2], c[3]).shape[1] for c in CAPTIONS)
assert widest <= 1640 + 40, widest
fast = [(round(len(c[3]) / (c[1] - c[0]), 1), c[3]) for c in CAPTIONS if len(c[3]) / (c[1] - c[0]) > 9]
short = [(round(c[1] - c[0], 2), c[2]) for c in CAPTIONS if c[1] - c[0] < 1.0]
say(len(CAPTIONS), "captions; widest", widest, "px; Chinese over 9 characters a second:", fast, "; under 1 s:", short)
for lang in ("en", "zh", "en-zh"):
    text = Path(f"out/subtitles/the-age-of-ai.{lang}.srt").read_text(encoding="utf8")
    assert text.count("-->") == len(CAPTIONS) and all(stamp(c[0]) + " -->" in text for c in CAPTIONS), "stale captions: run timeline.py"

# covers
for name, size in (("out/cover.jpg", (1920, 1080)), ("out/cover-vertical.jpg", (1080, 1920))):
    with Image.open(name) as im:
        im.load()
        assert im.size == size and JpegImagePlugin.get_sampling(im) == 0, (name, im.size)
say("covers: 1920x1080 and 1080x1920, 4:4:4")

# the narration is where the timeline says it is
mix = pcm("out/mix.wav")
voice = pcm("build/voice_raw.wav")
for t in CUES:
    i = round(t * 16000)
    assert np.abs(voice[i:i + 8000]).max() > 0.02, ("no speech at", t)
    assert np.abs(voice[max(0, i - 1600):i - 320]).max() < 0.02 or t < 1, ("speech before its cue", t)
say(len(CUES), "lines start on their cues")

for tag in ("", "-compact"):
    path = NAME + tag + ".mp4"
    info = json.loads(sp.check_output(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", path]))
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    a = next(s for s in info["streams"] if s["codec_type"] == "audio")
    frames = int(v.get("nb_frames", 0))
    assert (v["width"], v["height"], v["pix_fmt"]) == (1920, 1080, "yuv420p"), v
    assert abs(frames - round(TOTAL * FPS)) <= 1, (frames, round(TOTAL * FPS))
    assert a["channels"] == 2 and int(a["sample_rate"]) == 48000
    assert abs(float(a["duration"]) - float(v["duration"])) < 0.1, (a["duration"], v["duration"])
    heard = pcm(path)
    worst = 1.0
    for t in CUES:
        i = round(t * 16000)
        r = np.corrcoef(heard[i:i + 16000], mix[i:i + 16000])[0, 1]
        worst = min(worst, r)
        assert r > 0.95, ("audio out of step at", t, r)
    small = np.frombuffer(sp.check_output(["ffmpeg", "-v", "error", "-i", path, "-an", "-vf", "scale=160:90,format=gray", "-f", "rawvideo", "-"]), "u1")
    small = small.reshape(-1, 90 * 160).astype("f4")
    change = np.abs(np.diff(small, axis=0)).mean(1)
    frozen = [round(i / FPS, 1) for i in range(60, len(change) - 150) if change[i:i + 45].max() < 0.02]
    black = [round(i / FPS, 1) for i in range(45, len(small) - 150, 15) if small[i].mean() < 1.0]
    near = np.array([np.median(change[max(0, i - 10):i + 11]) for i in range(len(change))])
    jumps = [round((i + 1) / FPS, 2) for i in range(len(change)) if change[i] > 3.0 and change[i] > 6 * near[i] + 0.5]
    say(f"{path}: {v['width']}x{v['height']} {frames} frames {float(v['duration']):.2f} s, {Path(path).stat().st_size / 1e6:.0f} MB;",
        f"audio sync worst r={worst:.3f}; frozen {frozen[:6]}; nearly black {black[:6]}; sudden jumps {jumps[:12]}")
    assert not frozen and not black

loud = sp.run(["ffmpeg", "-hide_banner", "-i", NAME + ".mp4", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
tail = loud[loud.rindex("Summary:"):]
say("loudness:", " ".join(x.strip() for x in tail.splitlines() if x.strip().startswith(("I:", "LRA:", "Peak:"))))
say(len(STARTS), "shots, verified")
Path("build/verify.log").write_text("\n".join(report) + "\n", encoding="utf8")
