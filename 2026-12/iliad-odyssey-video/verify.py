"""Check the exported film: streams, duration, loudness, a decoded frame from every shot, and the covers."""

import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

FILM = Path(sys.argv[1] if len(sys.argv) > 1 else "out/Iliad-Odyssey.mp4")
TL = json.loads(Path("build/timeline.json").read_text(encoding="utf-8"))
problems = []


def probe():
    out = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_streams", "-show_format",
                                              "-of", "json", str(FILM)]))
    v = next(s for s in out["streams"] if s["codec_type"] == "video")
    a = next(s for s in out["streams"] if s["codec_type"] == "audio")
    dur = float(out["format"]["duration"])
    print(f"video {v['codec_name']} {v['width']}x{v['height']} {v['r_frame_rate']} {v.get('pix_fmt')} "
          f"{v.get('color_primaries')}; audio {a['codec_name']} {a['sample_rate']} Hz {a['channels']} ch; "
          f"{dur / 60:.2f} min")
    if (v["width"], v["height"]) != (1920, 1080):
        problems.append("frame size")
    if abs(dur - TL["duration"]) > 1.5:
        problems.append(f"duration {dur:.1f} s against timeline {TL['duration']:.1f} s")


def loudness():
    err = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(FILM), "-af", "ebur128=peak=true", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    tail = err[err.rindex("Summary:"):]
    i = float(tail.split("I:")[1].split("LUFS")[0])
    peak = float(tail.split("Peak:")[1].split("dBFS")[0])
    print(f"loudness {i:.1f} LUFS, true peak {peak:.1f} dBFS")
    if not -17.5 < i < -14.5:
        problems.append(f"loudness {i}")
    if peak > -1.0:
        problems.append(f"true peak {peak}")


def frames():
    tiles = []
    for s in TL["shots"]:
        t = (s["start"] + s["end"]) / 2
        raw = subprocess.check_output(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", str(FILM), "-frames:v", "1",
                                       "-f", "rawvideo", "-pix_fmt", "rgb24", "-"])
        im = np.frombuffer(raw, np.uint8).reshape(1080, 1920, 3)
        mean = im.mean()
        if mean < 4:
            problems.append(f"shot {s['index']} looks black at {t:.1f} s")
        tiles.append(Image.fromarray(im).resize((384, 216)))
    cols = 8
    sheet = Image.new("RGB", (cols * 384, -(-len(tiles) // cols) * 216))
    for i, im in enumerate(tiles):
        sheet.paste(im, ((i % cols) * 384, (i // cols) * 216))
    sheet.save("build/frames/verify.jpg", quality=85)
    print(f"{len(tiles)} shots decoded; contact sheet build/frames/verify.jpg")


def covers():
    for name, size in [("out/cover.jpg", (1920, 1080)), ("out/cover-vertical.jpg", (1080, 1920))]:
        im = Image.open(name)
        factors = [(c[1], c[2]) for c in im.layer]  # JPEG sampling factors; 4:4:4 is 1x1 for every component
        print(name, im.size, "sampling", factors)
        if im.size != size or any(f != (1, 1) for f in factors):
            problems.append(f"{name}: {im.size} sampling {factors}")


if __name__ == "__main__":
    Path("build/frames").mkdir(parents=True, exist_ok=True)
    probe()
    loudness()
    frames()
    covers()
    if problems:
        print("PROBLEMS:", *problems, sep="\n  ")
        sys.exit(1)
    print("all checks passed")
