"""Check the exports of The Seventeen: python verify.py

Streams (1920x1080, 30 fps, H.264 + AAC 48 kHz stereo), lengths (every stream
within a frame of the timeline), loudness (-16 LUFS, true peak <= -1.5 dBTP),
black frames (blackdetect, no stretch longer than 0.5 s, even one carrying a caption),
frozen picture (freezedetect, none longer than 8 s except the planned holds),
the caption files, the covers (size and 4:4:4) and the compressed copy
(frames, duration and audio equal to the master, sampled SSIM >= 0.98).
Prints what it measured, runs every check, and exits non-zero at the end if any failed.
"""

import json
import os
import re
import subprocess as sp
import sys
from pathlib import Path

from PIL import Image, JpegImagePlugin

os.chdir(Path(__file__).resolve().parent)
sys.path.insert(0, ".")
import timeline  # noqa: E402

NAME = "out/The-Seventeen"
FPS = timeline.FPS
FRAMES = round(timeline.TOTAL * FPS)
FRAME = 1 / FPS
FAILED = []


def ok(cond, what):
    print(("  ok    " if cond else "  FAIL  ") + what, flush=True)
    if not cond:
        FAILED.append(what)


def probe(path):
    return json.loads(sp.check_output(["ffprobe", "-v", "error", "-count_frames", "-show_streams", "-show_format",
                                       "-of", "json", path]))


def planned_holds():
    """Spans where the picture is meant to stand still: title cards, chapter cards and the quiz photographs
    (a question, a pause to think, then the answer). Each is (start, end, why)."""
    import shots

    holds = []
    for s, (a, b) in zip(shots.SHOTS, shots.spans()):
        if s.kind == "title":
            holds.append((a, b, f"card {s.start}"))
        elif s.kind == "archive" and s.params.get("mode") == "quiz":
            holds.append((a, b, f"quiz {s.start}"))
    return holds


def streams(path):
    info = probe(path)
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    a = next(s for s in info["streams"] if s["codec_type"] == "audio")
    print(f"{path}: {int(info['format']['size']) / 1e6:.0f} MB, {float(info['format']['duration']):.3f} s, "
          f"{int(info['format']['bit_rate']) / 1e6:.2f} Mb/s, title {info['format'].get('tags', {}).get('title')!r}")
    ok((v["codec_name"], v["width"], v["height"], v["pix_fmt"]) == ("h264", 1920, 1080, "yuv420p"),
       f"video h264 1920x1080 yuv420p ({v['codec_name']} {v['width']}x{v['height']} {v['pix_fmt']})")
    tags = tuple(v.get(k) for k in ("color_space", "color_primaries", "color_transfer"))
    ok(tags == ("bt709",) * 3, f"colour tags bt709 (space, primaries, transfer: {tags})")
    ok(v["r_frame_rate"] == "30/1" and v["avg_frame_rate"] == "30/1", f"30 fps ({v['avg_frame_rate']})")
    ok(int(v["nb_read_frames"]) == FRAMES, f"{v['nb_read_frames']} frames, timeline {FRAMES}")
    ok((a["codec_name"], int(a["sample_rate"]), a["channels"]) == ("aac", 48000, 2),
       f"audio aac 48 kHz stereo ({a['codec_name']} {a['sample_rate']} {a['channels']} ch, "
       f"{int(a.get('bit_rate', 0)) / 1000:.0f} kb/s)")
    vd, ad = float(v["duration"]), float(a["duration"])
    ok(abs(vd - timeline.TOTAL) <= FRAME and abs(ad - vd) <= FRAME,
       f"durations video {vd:.3f} s, audio {ad:.3f} s, timeline {timeline.TOTAL:.3f} s (within a frame)")
    return v, a


def loudness(path):
    log = sp.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"],
                 capture_output=True, text=True).stderr
    s = log[log.rindex("Summary:"):]
    i = float(re.search(r"I:\s+(-?[\d.]+) LUFS", s).group(1))
    lra = float(re.search(r"LRA:\s+(-?[\d.]+) LU", s).group(1))
    tp = float(re.search(r"Peak:\s+(-?[\d.]+) dBFS", s).group(1))
    ok(abs(i + 16) <= 0.5 and tp <= -1.5, f"{path}: ebur128 I {i} LUFS, LRA {lra} LU, true peak {tp} dBTP")
    return i, lra, tp


# A frame is black when 98 % of its pixels are below 2 % luma: a dropped shot still carries its burned-in
# caption (about 2 % of the frame), so the check must not need the whole picture dark. The film's near-black
# indigo ground and its sparse Manim diagrams sit above 2 %, so no designed shot (nor the opening fade) trips it.
BLACK = "blackdetect=d=0.5:pix_th=0.02:pic_th=0.98"
FREEZE = "freezedetect=n=-60dB:d=8"


def detect(path, end=None):
    """(black spans, frozen spans) of a video, in one decoding pass."""
    log = sp.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-an", "-vf", f"{BLACK},{FREEZE}",
                  "-f", "null", "-"], capture_output=True, text=True).stderr
    blacks = [(float(a), float(b)) for a, b in re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", log)]
    starts = [float(x) for x in re.findall(r"freeze_start: ([\d.]+)", log)]
    ends = [float(x) for x in re.findall(r"freeze_end: ([\d.]+)", log)]
    ends += [end if end is not None else float("inf")] * (len(starts) - len(ends))  # a freeze to the end has no end line
    return blacks, list(zip(starts, ends))


def motion(path):
    blacks, freezes = detect(path, timeline.TOTAL)
    ok(not blacks, f"no black stretch over 0.5 s ({BLACK}; found {blacks})")
    holds = planned_holds()
    planned, unplanned = [], []
    for a, b in freezes:
        why = [w for s, e, w in holds if a >= s - 0.6 and b <= e + 0.6]  # crossfades are 0.5 s
        (planned if why else unplanned).append((round(a, 2), round(b, 2), why[0] if why else ""))
    for a, b, w in planned:
        print(f"        planned hold {a:8.2f}-{b:8.2f} ({b - a:4.1f} s): {w}")
    ok(not unplanned, f"no frozen picture over 8 s outside planned holds (unplanned: {unplanned})")


def captions():
    for lang in ("en", "zh", "en-zh"):
        path = Path(f"out/subtitles/seventeen.{lang}.srt")
        text = path.read_text(encoding="utf8") if path.exists() else ""
        caps = timeline.CAPTIONS
        good = text.count("-->") == len(caps) and all(f"{timeline.stamp(c[0])} --> {timeline.stamp(c[1])}" in text
                                                      for c in caps)
        ok(good, f"{path}: {text.count('-->')} captions, timeline {len(caps)}")
    last = timeline.CAPTIONS[-1]
    ok(last[2] == "This video was created by Uio and Claude. Thanks for watching!",
       f"closing caption {last[2]!r} at {last[0]:.2f} s")


def covers():
    for name, size in (("out/cover.jpg", (1920, 1080)), ("out/cover-vertical.jpg", (1080, 1920))):
        with Image.open(name) as im:
            im.load()
            sampling = JpegImagePlugin.get_sampling(im)
            ok(im.format == "JPEG" and im.size == size and sampling == 0,
               f"{name}: {im.size[0]}x{im.size[1]}, subsampling {sampling} (0 = 4:4:4)")


def audio_md5(path):
    return sp.check_output(["ffmpeg", "-v", "error", "-i", path, "-map", "0:a", "-c", "copy", "-f", "md5", "-"], text=True).strip()


def compressed(master_v):
    path = NAME + "_compressed.mp4"
    v, _ = streams(path)
    ok(v["nb_read_frames"] == master_v["nb_read_frames"], "compressed copy has the master's frame count")
    ok(audio_md5(path) == audio_md5(NAME + ".mp4"), "compressed copy's audio stream is the master's, copied")
    log = sp.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-i", NAME + ".mp4", "-lavfi",
                  "[0:v]select='not(mod(n,150))'[a];[1:v]select='not(mod(n,150))'[b];[a][b]ssim", "-f", "null", "-"],
                 capture_output=True, text=True).stderr
    score = float(log[log.rindex("All:") + 4:].split()[0])
    ok(score >= 0.98, f"compressed copy SSIM against the master {score:.4f} (every 150th frame)")
    m, c = Path(NAME + ".mp4").stat().st_size, Path(path).stat().st_size
    print(f"        master {m / 1e6:.0f} MB, compressed {c / 1e6:.0f} MB ({c / m:.0%})")


def main():
    timeline.require_real()
    print("== master")
    v, _ = streams(NAME + ".mp4")
    loudness(NAME + ".mp4")
    motion(NAME + ".mp4")
    print("== compressed copy")
    compressed(v)
    loudness(NAME + "_compressed.mp4")
    print("== captions and covers")
    captions()
    covers()
    if FAILED:
        sys.exit(f"{len(FAILED)} checks failed")
    print("all checks passed")


if __name__ == "__main__":
    main()
