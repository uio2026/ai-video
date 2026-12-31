"""Assemble the picture of The Seventeen: every shot, 0.5 s crossfades and
burned-in captions, piped as raw RGB to FFmpeg (libx264, CRF 12, yuv420p,
BT.709), into build/picture.mp4.  No sound: score.py and build.py add it.

    python film.py                      # the whole film (4 parallel parts, then joined)
    python film.py --jobs 1             # in one process
    python film.py --from 600 --to 640  # a preview of that span -> build/preview.mp4
    python film.py --png 12.5,640,903   # single frames -> build/frames/t0012.50.png
    python film.py covers               # out/cover.jpg and out/cover-vertical.jpg
"""
import argparse
import math
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import timeline  # noqa: E402

FPS = timeline.FPS
W, H = 1920, 1080
BUILD = HERE / "build"


def encoder(out):
    return ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
            "-r", str(FPS), "-i", "-",
            "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,"
            "setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv",
            "-c:v", "libx264", "-preset", "medium", "-crf", "12", "-pix_fmt", "yuv420p",
            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
            "-movflags", "+faststart", str(out)]


class Film:
    """Frame n of the film as uint8 RGB."""

    def __init__(self):
        import shots
        self.shots = shots
        self.p = shots.Painter()
        self.spans = shots.spans()
        self.starts = [a for a, _ in self.spans]
        import subtitles
        self.subs = subtitles

    def index(self, t):
        import bisect
        return max(0, min(len(self.spans) - 1, bisect.bisect_right(self.starts, t) - 1))

    def picture(self, t):
        i = self.index(t)
        a, b = self.spans[i]
        half = self.shots.FADE / 2
        if i + 1 < len(self.spans) and t > b - half:
            j, u = i + 1, (t - (b - half)) / self.shots.FADE
        elif i > 0 and t < a + half:
            i, j, u = i - 1, i, (t - (a - half)) / self.shots.FADE
        else:
            return self.p.frame(i, t)
        u = self.shots.ease(u)
        f0 = self.p.frame(i, t)
        f1 = self.p.frame(j, t)
        return f0 * (1 - u) + f1 * u

    def frame(self, n):
        t = n / FPS
        f = self.picture(t)
        if n < FPS * 0.5:                               # a short fade in from black
            f = f * (n / (FPS * 0.5))
        f = np.clip(f + 0.5, 0, 255).astype(np.uint8)
        self.subs.draw(f, t)
        return f


def total_frames():
    return int(round(timeline.TOTAL * FPS))


def render(n0, n1, out, report=True):
    film = Film()
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_name(out.stem + ".part" + out.suffix)
    ff = subprocess.Popen(encoder(tmp), stdin=subprocess.PIPE)
    t0 = time.time()
    try:
        for n in range(n0, n1):
            ff.stdin.write(film.frame(n).tobytes())
            if report and (n - n0) % 300 == 0:
                done = n - n0 + 1
                el = time.time() - t0
                print(f"{out.name}: frame {n} ({done}/{n1 - n0}), {done / max(el, 1e-6):.1f} fps", flush=True)
    finally:
        ff.stdin.close()
        ff.wait()
        film.p.close()
    if ff.returncode:
        raise RuntimeError(f"ffmpeg failed on {out}")
    tmp.replace(out)
    print(f"{out.name}: {n1 - n0} frames in {time.time() - t0:.0f} s", flush=True)


def render_all(jobs):
    n = total_frames()
    out = BUILD / "picture.mp4"
    if jobs <= 1:
        render(0, n, out)
        return
    parts_dir = BUILD / "parts"
    parts_dir.mkdir(parents=True, exist_ok=True)
    cuts = [round(n * k / jobs) for k in range(jobs + 1)]
    procs, parts = [], []
    t0 = time.time()
    for k in range(jobs):
        part = parts_dir / f"part{k}.mp4"
        parts.append(part)
        log = open(parts_dir / f"part{k}.log", "w")
        procs.append((subprocess.Popen([sys.executable, str(HERE / "film.py"), "--frames", f"{cuts[k]}:{cuts[k + 1]}",
                                        "--out", str(part)], stdout=log, stderr=subprocess.STDOUT), log))
    bad = False
    for p, log in procs:
        p.wait()
        log.close()
        bad |= p.returncode != 0
    if bad:
        raise RuntimeError("a part failed; see build/parts/*.log")
    lst = parts_dir / "list.txt"
    lst.write_text("".join(f"file '{p.name}'\n" for p in parts), encoding="utf8")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy",
                    "-movflags", "+faststart", str(out)], check=True)
    got = int(subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries",
                              "stream=nb_read_packets", "-of", "csv=p=0", str(out)],
                             capture_output=True, text=True, check=True).stdout.strip())
    if got != n:
        raise RuntimeError(f"picture.mp4 has {got} frames, expected {n}")
    print(f"picture.mp4: {n} frames, {timeline.TOTAL:.2f} s, built in {time.time() - t0:.0f} s", flush=True)


def pngs(times):
    from PIL import Image
    film = Film()
    d = BUILD / "frames"
    d.mkdir(parents=True, exist_ok=True)
    for t in times:
        n = int(round(t * FPS))
        path = d / f"t{n / FPS:07.2f}.png"
        Image.fromarray(film.frame(n)).save(path)
        print(path.relative_to(HERE))
    film.p.close()


# ================================================================== covers
def covers():
    """out/cover.jpg (1920x1080) and out/cover-vertical.jpg (1080x1920), 4:4:4 JPEG."""
    from PIL import Image

    import patterns
    from shots import GOLD, IVORY, TEAL, put_text

    def make(w, h, title_xy, sizes, anchor, field):
        r = patterns.Renderer(w, h)
        g = "p6m"
        gd = patterns.group_data(g)
        mc = gd["B"] @ gd["mf"]
        f = r.frame(g, t=1.5, grow=1.0, overlay=0.7, band=0.0, safe=False, anchor=field[0],
                    scale=r.default_scale(g) * field[1], offset=tuple(mc)).astype(np.float32)
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        tx, ty = title_xy
        dist = np.sqrt(((xx - tx) / (0.62 * w)) ** 2 + ((yy - ty - sizes[0] * 0.8) / (0.42 * h)) ** 2)
        f *= (1 - 0.9 * np.clip(1.3 - dist, 0, 1) ** 0.8)[..., None]
        x, y = tx, ty
        put_text(f, "The Seventeen", x, y, sizes[0], IVORY, anchor=anchor)
        put_text(f, "十七种对称", x, y + sizes[0] * 1.35, sizes[1], GOLD, which="zh", anchor=anchor)
        put_text(f, "the symmetry groups of the plane", x, y + sizes[0] * 1.35 + sizes[1] * 1.6, sizes[2], TEAL,
                 anchor=anchor, spacing=2)
        return Image.fromarray(np.clip(f + 0.5, 0, 255).astype(np.uint8))

    a = make(1920, 1080, (120, 330), (128, 70, 34), "la", ((1300, 540), 1.5))
    b = make(1080, 1920, (540, 1250), (112, 64, 30), "ma", ((540, 560), 1.5))
    for im, name in ((a, "out/cover.jpg"), (b, "out/cover-vertical.jpg")):
        (HERE / name).parent.mkdir(exist_ok=True)
        im.save(HERE / name, quality=92, subsampling=0)
        print(name, im.size)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("what", nargs="?", choices=["covers"])
    ap.add_argument("--from", dest="t0", type=float)
    ap.add_argument("--to", dest="t1", type=float)
    ap.add_argument("--frames", help="a:b frame range (end exclusive)")
    ap.add_argument("--out")
    ap.add_argument("--png", help="comma-separated times in seconds")
    ap.add_argument("--jobs", type=int, default=4)
    a = ap.parse_args()
    timeline.require_real()
    import fonts
    fonts.fetch()
    if a.what == "covers":
        covers()
    elif a.png:
        pngs([float(x) for x in a.png.split(",")])
    elif a.frames:
        n0, n1 = (int(x) for x in a.frames.split(":"))
        render(n0, n1, a.out or BUILD / "preview.mp4")
    elif a.t0 is not None or a.t1 is not None:
        n0 = int(math.floor((a.t0 or 0) * FPS))
        n1 = int(math.ceil((a.t1 if a.t1 is not None else timeline.TOTAL) * FPS))
        render(n0, min(n1, total_frames()), a.out or BUILD / "preview.mp4")
    else:
        render_all(a.jobs)


if __name__ == "__main__":
    main()
