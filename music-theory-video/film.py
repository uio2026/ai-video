"""Draw the film. Usage:
  python film.py                 render every frame into build/picture.mp4 (parallel; WORKERS processes)
  python film.py still T [T...]  draw single frames at T seconds into build/check/still_T.png
  python film.py sheet           three frames of every step into build/check/sheet_<scene>.png
  python film.py covers          draw cover.jpg and cover-vertical.jpg
"""
import math
import os
import subprocess
import sys
import time
from multiprocessing import Process

import numpy as np
import skia

import stage
from stage import *  # noqa
from clock import Ctx
import scenes1 as S1
import scenes2 as S2

OUT = os.path.join(HERE, "out")
CHECK = os.path.join(B, "check")
DRAW = {"open": S1.draw_open, "sound": S1.draw_sound, "harmonic": S1.draw_harmonic, "keys": S1.draw_keys,
        "staff": S1.draw_staff, "intervals": S1.draw_intervals, "scales": S1.draw_scales, "circle": S2.draw_circle,
        "chords": S2.draw_chords, "harmony": S2.draw_harmony, "rhythm": S2.draw_rhythm, "melody": S2.draw_melody,
        "modes": S2.draw_modes, "tension": S2.draw_tension, "beyond": S2.draw_beyond, "close": S2.draw_close}


def frame(c, t, X):
    background(c)
    sc = X.scene_at(t)
    A = ramp(t, sc["t0"], sc["t0"] + 0.45) * (1 - ramp(t, sc["t1"] - 0.45, sc["t1"]))
    if sc["id"] == "close":
        A = ramp(t, sc["t0"], sc["t0"] + 0.45)
    layer = A < 0.999
    if layer:
        c.saveLayerAlpha(None, int(255 * A))
    card = S1.card_of(sc)
    if card is not None:
        S1.draw_card(c, t, card)
        S1.header(c, t, sc, card)
    DRAW[sc["id"]](c, t, X, sc)
    if layer:
        c.restore()
    cue, ca = X.cue_at(t)
    if cue is not None and ca > 0:
        draw_caption(c, cue, ca)


def render_range(i0, i1, path, wid):
    X = Ctx()
    surf = skia.Surface(W, H)
    c = surf.getCanvas()
    buf = np.empty((H, W, 4), np.uint8)
    info = skia.ImageInfo.Make(W, H, skia.kBGRA_8888_ColorType, skia.kPremul_AlphaType)
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "14", "-pix_fmt", "yuv420p",
           "-x264-params", "keyint=60:min-keyint=60", path]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    t_start = time.time()
    for i in range(i0, i1):
        t = i / FPS
        c.clear(skia.ColorBLACK)
        frame(c, t, X)
        surf.readPixels(info, buf, W * 4, 0, 0)
        ff.stdin.write(buf.data)
        if (i - i0) % 300 == 0 and wid == 0:
            done = i - i0 + 1
            el = time.time() - t_start
            print(f"  worker 0: {done}/{i1 - i0} frames, {done / max(el, 1e-6):.1f} fps", flush=True)
    ff.stdin.close()
    if ff.wait() != 0:
        raise RuntimeError("ffmpeg failed for " + path)


def render_all():
    X = Ctx()
    n = int(round(X.total * FPS))
    workers = int(os.environ.get("WORKERS", "8"))
    seg_dir = os.path.join(B, "segments")
    os.makedirs(seg_dir, exist_ok=True)
    for f in os.listdir(seg_dir):
        os.remove(os.path.join(seg_dir, f))
    bounds = [round(n * k / workers) for k in range(workers + 1)]
    # align segment boundaries to the GOP so the joined stream is clean
    bounds = [b - b % 60 if 0 < b < n else b for b in bounds]
    procs = []
    paths = []
    for k in range(workers):
        p = os.path.join(seg_dir, f"seg{k:02d}.mp4")
        paths.append(p)
        pr = Process(target=render_range, args=(bounds[k], bounds[k + 1], p, k))
        pr.start()
        procs.append(pr)
    for pr in procs:
        pr.join()
        if pr.exitcode != 0:
            raise SystemExit("a render worker failed")
    lst = os.path.join(seg_dir, "list.txt")
    with open(lst, "w") as f:
        for p in paths:
            f.write(f"file '{os.path.basename(p)}'\n")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy",
                    os.path.join(B, "picture.mp4")], check=True)
    print(f"picture: {n} frames")


def still(times):
    X = Ctx()
    os.makedirs(CHECK, exist_ok=True)
    surf = skia.Surface(W, H)
    c = surf.getCanvas()
    for t in times:
        c.clear(skia.ColorBLACK)
        frame(c, t, X)
        surf.makeImageSnapshot().save(os.path.join(CHECK, f"still_{t:08.2f}.png"), skia.kPNG)


def sheet(only=None):
    """For each scene, a contact sheet of frames taken in the middle of every step."""
    X = Ctx()
    os.makedirs(CHECK, exist_ok=True)
    surf = skia.Surface(W, H)
    c = surf.getCanvas()
    for sc in X.scenes:
        if only and sc["id"] not in only:
            continue
        times = []
        for st in sc["steps"]:
            for u in (0.15, 0.6, 0.95):
                times.append(st["t0"] + u * (st["t1"] - st["t0"]))
        cols = 4
        rows = math.ceil(len(times) / cols)
        tw, th = W // 4, H // 4
        big = skia.Surface(tw * cols, th * rows)
        bc = big.getCanvas()
        bc.clear(skia.ColorBLACK)
        for i, t in enumerate(times):
            c.clear(skia.ColorBLACK)
            frame(c, t, X)
            img = surf.makeImageSnapshot()
            bc.drawImageRect(img, skia.Rect.MakeXYWH((i % cols) * tw, (i // cols) * th, tw, th),
                             skia.SamplingOptions(skia.FilterMode.kLinear))
            text(bc, f"{t:.1f}", (i % cols) * tw + 8, (i // cols) * th + 22, font("sans", 18, 600), (255, 255, 0))
        big.makeImageSnapshot().save(os.path.join(CHECK, f"sheet_{sc['id']}.png"), skia.kPNG)
        print("  sheet", sc["id"], len(times))


# ------------------------------------------------------------------ covers
def covers():
    from PIL import Image
    for name, (w, h) in (("cover.jpg", (1920, 1080)), ("cover-vertical.jpg", (1080, 1920))):
        surf = skia.Surface(w, h)
        c = surf.getCanvas()
        p = skia.Paint()
        p.setShader(skia.GradientShader.MakeRadial((w * 0.5, h * 0.42), max(w, h) * 0.75,
                                                   [skia.Color(*BG1), skia.Color(*BG0)], [0.0, 1.0]))
        c.drawRect(skia.Rect(0, 0, w, h), p)
        vertical = h > w
        s = 1.0
        # circle of fifths, glowing, as the backdrop
        cx, cy = (w * 0.5, 470) if vertical else (w * 0.74, h * 0.44)
        R = 290 if vertical else 300
        for i in range(12):
            ang = -math.pi / 2 + i * math.pi / 6
            x, y = cx + R * math.cos(ang), cy + R * math.sin(ang)
            pc = COF[i]
            lit = pc in (0, 4, 7)
            c.drawCircle(x, y, 60 if lit else 0, paint(PC_RGB[pc], 0.4, blur=24))
            c.drawCircle(x, y, 40, paint(BG0, 1))
            c.drawCircle(x, y, 40, paint(PC_RGB[pc], 0.95 if lit else 0.45, stroke=3))
            text(c, S2.CIRC[i], x, y + 12, font("sans", 34, 650), PC_RGB[pc], 1.0 if lit else 0.6, "center")
        # harmonic-series strings through the middle of the circle
        for n in range(1, 7):
            x0, x1 = cx - R * 0.62, cx + R * 0.62
            yy = cy + 150 - n * 50
            pts = [(x0 + (x1 - x0) * u / 200, yy - 16 * math.sin(n * math.pi * u / 200)) for u in range(201)]
            polyline(c, pts, PC_RGB[COF[[0, 0, 1, 0, 4, 1][n - 1]]], 0.85, 2.4)
        # keyboard with a C major chord
        if vertical:
            kb = Keyboard(90, 1310, 900, 48, 72, h=230)
        else:
            kb = Keyboard(120, 760, 1000, 48, 72, h=220)
        kb.draw(c, {60: (PC_RGB[0], 1.0), 64: (PC_RGB[4], 1.0), 67: (PC_RGB[7], 1.0), 48: (PC_RGB[0], 0.8)}, 1.0)
        # title
        if vertical:
            text(c, "Music Theory,", w / 2, 975, font("serif", 118, 380, soft=100, wonk=1), INK, 1, "center",
                 glow=((255, 225, 180), 0.18, 22))
            text(c, "Heard", w / 2, 1105, font("serif", 118, 380, soft=100, wonk=1), INK, 1, "center",
                 glow=((255, 225, 180), 0.18, 22))
            text(c, "听见乐理", w / 2, 1225, font("zh-serif", 76, 600), GOLD, 1, "center")
            text(c, "pitch · scales · chords · rhythm · form · tuning", w / 2, 1680, font("sans", 30, 500),
                 (190, 196, 210), 1, "center")
            text(c, "音高 · 音阶 · 和弦 · 节奏 · 曲式 · 律制", w / 2, 1740, font("zh", 32, 500), (210, 190, 150), 1, "center")
        else:
            text(c, "Music Theory,", 120, 330, font("serif", 124, 380, soft=100, wonk=1), INK, 1, "left",
                 glow=((255, 225, 180), 0.18, 22))
            text(c, "Heard", 120, 470, font("serif", 124, 380, soft=100, wonk=1), INK, 1, "left",
                 glow=((255, 225, 180), 0.18, 22))
            text(c, "听见乐理", 124, 590, font("zh-serif", 72, 600), GOLD, 1, "left")
            text(c, "every idea played as it is shown  ·  每个概念，边看边听", 124, 670, font("sans", 28, 500),
                 (190, 196, 210), 1, "left")
        arr = surf.toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3]
        Image.fromarray(arr).save(os.path.join(HERE, name), quality=92, subsampling=0)
        print("  wrote", name)


if __name__ == "__main__":
    args = sys.argv[1:]
    if not args:
        render_all()
    elif args[0] == "still":
        still([float(x) for x in args[1:]])
    elif args[0] == "sheet":
        sheet(args[1:] or None)
    elif args[0] == "covers":
        covers()
