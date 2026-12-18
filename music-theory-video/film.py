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


FX, FY = 960.0, 470.0       # the point of the picture the camera centres on when it is not moving


def cam(t, X):
    """The camera at time t: (scale, focus x, focus y). A picture point (x, y) lands on screen at
    (FX + (x - fx) * s, FY + (y - fy) * s). Each chapter pushes in slowly and drifts; in the keyboard chapter
    the camera moves in close and travels along the keys with the chromatic scale."""
    i = next(k for k, s_ in enumerate(X.scenes) if s_ is X.scene_at(t))
    sc = X.scenes[i]
    u = clamp((t - sc["t0"]) / max(1e-6, sc["t1"] - sc["t0"]))
    e = smooth(u)
    s = 1.0 + 0.035 * e
    fx = FX + (1 if i % 2 else -1) * (e - 0.5) * 24
    fy = FY + (e - 0.5) * 10
    if sc["id"] == "keys":
        import scenes1 as S1_
        ch = X.k("chromatic")
        z = smooth(clamp((t - (ch["t0"] - 1.2)) / 1.2)) * (1 - smooth(clamp((t - (ch["t1"] + 0.6)) / 1.6)))
        if z > 0:
            ns = X.notes("chromatic")[:13]
            xs = [S1_.BIG.center(n["m"])[0] for n in ns]
            ts = [n["t"] for n in ns]
            if t <= ts[0]:
                nx = xs[0]
            elif t >= ts[-1]:
                nx = xs[-1]
            else:
                j = max(k for k in range(len(ts)) if ts[k] <= t)
                nx = lerp(xs[j], xs[j + 1], smooth((t - ts[j]) / (ts[j + 1] - ts[j])))
            nx = min(max(nx, 620.0), 1300.0)
            s = lerp(s, 1.45, z)
            fx = lerp(fx, nx, z)
            fy = lerp(fy, S1_.BIG.y + S1_.BIG.h * 0.45, z)
    return s, fx, fy


def to_screen(x, y, cm):
    s, fx, fy = cm
    return FX + (x - fx) * s, FY + (y - fy) * s


def frame(c, t, X):
    stage.PAPERS.clear()
    background(c)
    sc = X.scene_at(t)
    note_light(c, X.sounding(t), 1.0)
    s_, fx_, fy_ = cam(t, X)
    c.save()
    c.translate(FX, FY)
    c.scale(s_, s_)
    c.translate(-fx_, -fy_)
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
    c.restore()
    caption_shade(c, 0.8)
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
def wheel(c, cx, cy, R, lit=(), a=1.0, names=True, size=44):
    """The circle of fifths as a wheel of the twelve colours; pitch classes in lit glow."""
    RI, RO = R - 52 * R / 272, R + 50 * R / 272
    box_o = skia.Rect.MakeLTRB(cx - RO, cy - RO, cx + RO, cy + RO)
    box_i = skia.Rect.MakeLTRB(cx - RI, cy - RI, cx + RI, cy + RI)
    c.drawCircle(cx, cy + 14, RO + 6, paint((0, 0, 0), a * 0.5, blur=26))
    c.drawCircle(cx, cy, (RO + RI) / 2, paint((40, 22, 14), a, stroke=RO - RI + 8))
    for i in range(12):
        pc = COF[i]
        rgb = PC_RGB[pc]
        on = pc in lit
        seg = skia.Path()
        a0 = -90 + i * 30 - 14.2
        seg.arcTo(box_o, a0, 28.4, True)
        seg.arcTo(box_i, a0 + 28.4, -28.4, False)
        seg.close()
        fill = mix(mix((70, 44, 30), rgb, 0.8), (255, 248, 232), 0.3 if on else 0.0)
        g = skia.Paint(AntiAlias=True)
        g.setShader(skia.GradientShader.MakeRadial((cx, cy), RO, [skia.Color(*mix(fill, (0, 0, 0), 0.25)),
                                                                   skia.Color(*fill)], [RI / RO, 1.0]))
        g.setAlphaf(a)
        c.drawPath(seg, g)
        if on:
            c.drawPath(seg, paint(rgb, a * 0.8, blur=30))
        if names:
            ang = math.radians(-90 + i * 30)
            x, y = cx + R * math.cos(ang), cy + R * math.sin(ang)
            text(c, S2.CIRC[i], x, y + size * 0.34, font("serif", size, 640, soft=100), (34, 18, 12), a, "center")
    c.drawCircle(cx, cy, RI - 2, paint((255, 236, 200), a * 0.3, stroke=1.4))


def covers():
    from PIL import Image
    chord = {48: 0.9, 60: 1.0, 64: 1.0, 67: 1.0}
    for name, (w, h) in (("cover.jpg", (1920, 1080)), ("cover-vertical.jpg", (1080, 1920))):
        surf = skia.Surface(w, h)
        c = surf.getCanvas()
        vertical = h > w
        stage._BG.pop((w, h), None)
        c.drawImage(stage._as_image(stage.wood_ground(w, h, lamp=(0.5, 0.3) if vertical else (0.62, 0.4))), 0, 0)
        # the chord's colours on the wood
        p = skia.Paint()
        p.setBlendMode(skia.BlendMode.kPlus)
        for m, (x, y) in zip((60, 64, 67), ([(w * 0.3, h * 0.25), (w * 0.7, h * 0.3), (w * 0.5, h * 0.55)] if vertical
                                            else [(w * 0.55, h * 0.3), (w * 0.85, h * 0.25), (w * 0.72, h * 0.62)])):
            rgb = pc_rgb(m)
            p.setShader(skia.GradientShader.MakeRadial((x, y), 620, [skia.Color(*rgb, 90), skia.Color(*rgb, 0)], [0, 1]))
            c.drawRect(skia.Rect(0, 0, w, h), p)
        if vertical:
            wheel(c, w * 0.5, 520, 300, lit=(0, 4, 7), size=46)
            # a vibrating string across the middle
            pts = [(80 + 920 * u / 300, 980 - 22 * math.sin(math.pi * u / 300) * math.cos(0.4)) for u in range(301)]
            S1.string_line(c, pts, GOLD, 1.0, 5)
            S1.bridge(c, 80, 980, 1.0, 4)
            S1.bridge(c, 1000, 980, 1.0, 4)
            text(c, "Music Theory,", w / 2, 1160, font("serif", 124, 420, soft=100, wonk=1), INK, 1, "center",
                 glow=((255, 225, 180), 0.25, 24))
            text(c, "Heard", w / 2, 1290, font("serif", 124, 420, soft=100, wonk=1), INK, 1, "center",
                 glow=((255, 225, 180), 0.25, 24))
            text(c, "听见乐理", w / 2, 1400, font("zh-serif", 78, 600), GOLD, 1, "center")
            kb = Keyboard(110, 1560, 860, 48, 72, h=250)
        else:
            wheel(c, 1440, 430, 280, lit=(0, 4, 7), size=42)
            pts = [(110 + 780 * u / 300, 700 - 20 * math.sin(math.pi * u / 300)) for u in range(301)]
            S1.string_line(c, pts, GOLD, 1.0, 5)
            S1.bridge(c, 110, 700, 1.0, 4)
            S1.bridge(c, 890, 700, 1.0, 4)
            text(c, "Music Theory,", 110, 300, font("serif", 132, 420, soft=100, wonk=1), INK, 1, "left",
                 glow=((255, 225, 180), 0.25, 24))
            text(c, "Heard", 110, 445, font("serif", 132, 420, soft=100, wonk=1), INK, 1, "left",
                 glow=((255, 225, 180), 0.25, 24))
            text(c, "听见乐理", 116, 575, font("zh-serif", 76, 600), GOLD, 1, "left")
            kb = Keyboard(110, 840, 1700, 36, 84, h=200)
        kb.draw(c, {m: (pc_rgb(m), k) for m, k in chord.items()}, 1.0)
        arr = surf.toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3]
        Image.fromarray(arr).save(os.path.join(HERE, name), quality=93, subsampling=0)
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
